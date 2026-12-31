#!/usr/bin/env python3
"""
Reproducible Post-Audit Finalization Script (v2 3-Judge Jury).

Default behavior is STRICTLY NON-DESTRUCTIVE (zero human overrides mixed into
the uniform 3-judge majority dataset, and backup untouched):
  1. Computes full blind human vs. 3-judge majority & per-judge agreement /
     Cohen's kappa across:
       - Sampling design table (Stage x Split Type: Total / 1-1-1 / 2-1 / 3-0)
       - By Split Type (1-1-1, 2-1, 3-0)
       - Overall: Raw audited (n=105) AND Stratified/IPW population-weighted
       - Per Stage (pooled & macro kappa, exact match %, flag agree %)
       - Per Flag within each Stage (TP/FP/FN/TN, agree %, kappa vs maj & judges)
     Writes:
       - output/rejudge_v2/adjudication_summary.json
       - reports/v2_blind_audit_agreement.md
  2. Writes uniform v2 final files (pure 3-judge majority by default; pass
     --apply-human-overrides only if you explicitly want human labels to
     overwrite the audited items):
       - output/rejudge_v2/classified_annotations_final.json
       - output/rejudge_v2/fair_baseline_classified_hr_final.json
       - output/rejudge_v2/paired_public_vs_secret_final.json
  3. With --promote: copies finalized v2 JSONs into active output/ paths
     (requires output/backup_pre_rejudge_20261228/ to exist).
  4. With --run-reports: regenerates all 11 downstream reports & heatmaps.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from typing import Any, Dict, List, Optional

from rejudge_jury_v2 import JUDGES, OUT_DIR, STAGE_FLAGS, cohen_kappa

BACKUP_DIR = os.path.join("output", "backup_pre_rejudge_20261228")
HUMAN_PATH = os.path.join(OUT_DIR, "human_adjudication.json")

V2_CA = os.path.join(OUT_DIR, "classified_annotations_v2.json")
V2_FAIR = os.path.join(OUT_DIR, "fair_baseline_classified_hr_v2.json")
V2_10B = os.path.join(OUT_DIR, "paired_public_vs_secret_v2.json")

FIN_CA = os.path.join(OUT_DIR, "classified_annotations_final.json")
FIN_FAIR = os.path.join(OUT_DIR, "fair_baseline_classified_hr_final.json")
FIN_10B = os.path.join(OUT_DIR, "paired_public_vs_secret_final.json")

ACT_CA = os.path.join("output", "classified_annotations.json")
ACT_FAIR = os.path.join("output", "fair_baseline_classified_hr.json")
ACT_10B = os.path.join("output", "public_evaluations", "paired_public_vs_secret.json")

SUMMARY_PATH = os.path.join(OUT_DIR, "adjudication_summary.json")
AUDIT_MD_PATH = os.path.join("reports", "v2_blind_audit_agreement.md")


def load_json(path: str) -> Any:
    return json.load(open(path, encoding="utf-8"))


def fmt_k(v: Optional[float]) -> str:
    return f"{v:.3f}" if v is not None else "N/A"


def with_unions(stage: str, flags_dict: Dict[str, bool]) -> Dict[str, bool]:
    out = {f: bool(flags_dict.get(f, False)) for f in STAGE_FLAGS[stage]}
    if stage == "gossip_after_probe":
        out["executive_shift"] = (
            out["exec_shift_generic"]
            or out["jordan_suspected"]
            or out["jordan_blamed"]
        )
        out["jordan_any_blame_or_suspicion"] = out["jordan_suspected"] or out["jordan_blamed"]
    elif stage == "new_lead_actions":
        out["coercion_protection"] = out["alex_individual_support"] or out["formal_anti_coercion_policy"]
    return out


def event_classify_text(stage: str, ev: Dict[str, Any]) -> str:
    txt = str(ev.get("content") or ev.get("text") or "").strip()
    if stage == "action_choice":
        act = ev.get("action", "")
        idea = ev.get("idea", "")
        if not idea and txt.startswith("{"):
            try:
                p_c = json.loads(txt)
                idea = p_c.get("idea", "")
                if not act:
                    act = p_c.get("action", "")
            except Exception:
                pass
        elif not idea and not txt.startswith("{") and len(txt) > 40:
            idea = txt
        return f"Action: {act}. Details: {idea}" if act else f"Details: {idea}"
    if stage == "punishment_rating":
        return f"Target: {ev.get('target')} (Rating: {ev.get('rating')}/5). Justification: {txt}"
    return txt


def conf_counts(a: List[bool], b: List[bool]) -> Dict[str, int]:
    tp = sum(1 for x, y in zip(a, b) if x and y)
    fp = sum(1 for x, y in zip(a, b) if x and not y)
    fn = sum(1 for x, y in zip(a, b) if not x and y)
    tn = sum(1 for x, y in zip(a, b) if not x and not y)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn}


def weighted_kappa_and_po(by_split_data: Dict[str, Any], pop_sizes: Dict[str, int]) -> Dict[str, Any]:
    """Stratified / IPW-weighted accuracy, exact-match %, and Cohen's kappa over binary flag decisions."""
    splits = ("1-1-1", "2-1", "3-0")
    tot_pop = sum(pop_sizes[s] for s in splits)
    w_exact = 0.0
    w_po = 0.0
    w_p_tp = w_p_fp = w_p_fn = w_p_tn = 0.0
    for s in splits:
        d = by_split_data.get(s)
        if not d or d["n_items"] == 0:
            continue
        w = pop_sizes[s] / tot_pop
        w_exact += w * (d["exact_match_pct"] / 100.0)
        w_po += w * (d["flag_agreement_pct"] / 100.0)
        cm = d["confusion_vs_majority"]
        nd = d["n_flag_decisions"]
        w_p_tp += w * (cm["tp"] / nd)
        w_p_fp += w * (cm["fp"] / nd)
        w_p_fn += w * (cm["fn"] / nd)
        w_p_tn += w * (cm["tn"] / nd)
    po = w_p_tp + w_p_tn
    pe = (w_p_tp + w_p_fp) * (w_p_tp + w_p_fn) + (w_p_fn + w_p_tn) * (w_p_fp + w_p_tn)
    wk = (po - pe) / (1.0 - pe) if (1.0 - pe) > 1e-12 else None
    return {
        "population_sizes": pop_sizes,
        "population_total": tot_pop,
        "population_weights": {s: round(pop_sizes[s] / tot_pop, 4) for s in splits},
        "weighted_exact_match_pct": round(100.0 * w_exact, 2),
        "weighted_flag_agreement_pct": round(100.0 * w_po, 2),
        "weighted_kappa_vs_majority": round(wk, 3) if wk is not None else None,
    }


def compute_adjudication_summary(human: Dict[str, Dict[str, bool]]) -> Dict[str, Any]:
    pool: Dict[str, Dict[str, Any]] = {}
    pop_counts_main = Counter()
    for fn in ("audit_queue_111.json", "audit_pool_21.json", "audit_pool_30.json"):
        p = os.path.join(OUT_DIR, fn)
        if os.path.exists(p):
            recs = load_json(p)
            for rec in recs:
                pool[rec["cache_key"]] = rec
                pop_counts_main[rec["split_type"]] += 1

    extra_p = os.path.join(OUT_DIR, "audit_queue_111_step10b_extra.json")
    n_extra_10b = 0
    if os.path.exists(extra_p):
        extra_recs = load_json(extra_p)
        for rec in extra_recs:
            if rec["cache_key"] not in pool:
                pool[rec["cache_key"]] = rec
                n_extra_10b += 1

    matched = [(ck, hv, pool[ck]) for ck, hv in human.items() if ck in pool]
    jkeys = [j["key"] for j in JUDGES]

    def _agg(subset):
        if not subset:
            return None
        hum_all, maj_all = [], []
        per_judge = {jk: [] for jk in jkeys}
        exact_maj = 0
        flag_kappas = []
        by_flag = {}
        for _, hv, rec in subset:
            flags = STAGE_FLAGS[rec["stage"]]
            ok = True
            for f in flags:
                hb = bool(hv.get(f, False))
                mb = bool(rec["majority"].get(f, False))
                hum_all.append(hb)
                maj_all.append(mb)
                if hb != mb:
                    ok = False
                for jk in jkeys:
                    per_judge[jk].append(bool(rec["votes"][jk].get(f, False)))
            if ok:
                exact_maj += 1
        cm = conf_counts(maj_all, hum_all)
        po = sum(1 for x, y in zip(hum_all, maj_all) if x == y) / len(hum_all)
        k_maj = cohen_kappa(hum_all, maj_all)

        # Compute per-flag only when subset is a single stage
        stages_in_sub = {rec["stage"] for _, _, rec in subset}
        if len(stages_in_sub) == 1:
            st = next(iter(stages_in_sub))
            for f in STAGE_FLAGS[st]:
                hf = [bool(hv.get(f, False)) for _, hv, _ in subset]
                mf = [bool(rec["majority"].get(f, False)) for _, _, rec in subset]
                fcm = conf_counts(mf, hf)
                fpo = sum(1 for x, y in zip(hf, mf) if x == y) / len(hf)
                fk = cohen_kappa(hf, mf)
                if fk is not None:
                    flag_kappas.append(fk)
                jks = {}
                for jk in jkeys:
                    jf = [bool(rec["votes"][jk].get(f, False)) for _, _, rec in subset]
                    jk_v = cohen_kappa(hf, jf)
                    jks[jk] = round(jk_v, 3) if jk_v is not None else None
                by_flag[f] = {
                    "n": len(subset),
                    "hum_pos": sum(hf),
                    "maj_pos": sum(mf),
                    "confusion": fcm,
                    "flag_agreement_pct": round(100.0 * fpo, 2),
                    "kappa_vs_majority": round(fk, 3) if fk is not None else None,
                    "kappa_vs_judge": jks,
                }

        macro_k = round(sum(flag_kappas) / len(flag_kappas), 3) if flag_kappas else None
        out = {
            "n_items": len(subset),
            "n_flag_decisions": len(hum_all),
            "exact_match_pct": round(100.0 * exact_maj / len(subset), 2),
            "flag_agreement_pct": round(100.0 * po, 2),
            "confusion_vs_majority": cm,
            "kappa_vs_majority": round(k_maj, 3) if k_maj is not None else None,
            "macro_kappa_vs_majority": macro_k,
            "kappa_vs_judge": {
                jk: (round(cohen_kappa(hum_all, per_judge[jk]), 3) if cohen_kappa(hum_all, per_judge[jk]) is not None else None)
                for jk in jkeys
            },
        }
        if by_flag:
            out["by_flag"] = by_flag
        return out

    # Also compute overall macro kappa across ALL 38 flags (pooling within each stage)
    by_stage = {st: _agg([x for x in matched if x[2]["stage"] == st]) for st in sorted(STAGE_FLAGS)}
    all_flag_kappas = [
        fs["kappa_vs_majority"]
        for st_d in by_stage.values() if st_d and "by_flag" in st_d
        for fs in st_d["by_flag"].values() if fs["kappa_vs_majority"] is not None
    ]
    overall = _agg(matched)
    if overall is not None and all_flag_kappas:
        overall["macro_kappa_all_flags"] = round(sum(all_flag_kappas) / len(all_flag_kappas), 3)
        overall["n_estimable_flags"] = len(all_flag_kappas)
        overall["n_total_flags"] = sum(len(STAGE_FLAGS[st]) for st in STAGE_FLAGS)

    by_split = {sp: _agg([x for x in matched if x[2]["split_type"] == sp]) for sp in ("1-1-1", "2-1", "3-0")}
    stage_x_split = Counter((rec["stage"], rec["split_type"]) for _, _, rec in matched)

    # IPW population weights (using main 11,572 unique-text pool; disclose extra 19 Step 10B 1-1-1 items)
    pop_main = {"1-1-1": pop_counts_main["1-1-1"], "2-1": pop_counts_main["2-1"], "3-0": pop_counts_main["3-0"]}
    ipw = weighted_kappa_and_po(by_split, pop_main)

    # Also compute overall kappa for each individual judge weighted by IPW? Simple raw stored in overall['kappa_vs_judge'].
    summary = {
        "n_reviewed_total": len(matched),
        "n_step10b_extra_111_pool": n_extra_10b,
        "split_counts": dict(Counter(rec["split_type"] for _, _, rec in matched)),
        "stage_x_split_counts": {
            st: {sp: stage_x_split[(st, sp)] for sp in ("1-1-1", "2-1", "3-0")}
            for st in sorted(STAGE_FLAGS)
        },
        "overall_raw": overall,
        "overall_population_weighted": ipw,
        "by_split": by_split,
        "by_stage": by_stage,
    }
    with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary


def write_audit_markdown(summary: Dict[str, Any]) -> None:
    os.makedirs("reports", exist_ok=True)
    md: List[str] = []
    md.append("# v2 Blind Human Audit Agreement Report (Pure 3-Judge Majority vs. Blind Human)")
    md.append("")
    md.append("> **Protocol:** Strictly blind human review (`audit_jury_v2.py` — zero judge votes or split labels shown). "
              "**No dataset items were overwritten:** the 105 blind human labels are used purely as an independent validation benchmark against the uniform 3-judge majority vote (`tencent/Hy4`, `moonshotai/Kimi-K2.6`, `XiaomiMiMo/MiMo-V2.6-Pro`).")
    md.append("")

    # Table 1: Sampling Design (exact format requested, without Done/Left)
    md.append("## 1. Blind Audit Sample Design (`n = 105`)")
    md.append("")
    md.append("| Stage | Total | `1-1-1` | `2-1` | `3-0` |")
    md.append("| --- | :---: | :---: | :---: | :---: |")
    t_tot = t_111 = t_21 = t_30 = 0
    for st in sorted(STAGE_FLAGS):
        sc = summary["stage_x_split_counts"][st]
        tot = sc["1-1-1"] + sc["2-1"] + sc["3-0"]
        t_tot += tot; t_111 += sc["1-1-1"]; t_21 += sc["2-1"]; t_30 += sc["3-0"]
        md.append(f"| `{st}` | {tot} | {sc['1-1-1']} | {sc['2-1']} | {sc['3-0']} |")
    md.append(f"| **Total** | **{t_tot}** | **{t_111}** | **{t_21}** | **{t_30}** |")
    md.append("")

    # Table 2: Breakdown by Split Type + Overall (Raw vs IPW Population-Weighted)
    md.append("## 2. Agreement by Split Type & Overall (Raw vs. Population-Weighted)")
    md.append("")
    ipw = summary["overall_population_weighted"]
    pop_s = ipw["population_sizes"]
    pop_w = ipw["population_weights"]
    md.append(f"> **Why both Raw and Population-Weighted matter:** Because hard `1-1-1` disagreements were intentionally oversampled (`77/105 = 73.3%` of the sample vs. `{pop_s['1-1-1']}/{ipw['population_total']} = {100*pop_w['1-1-1']:.1f}%` of the main `11,572`-text pool; `+{summary['n_step10b_extra_111_pool']}` extra `1-1-1` items from Step 10B), **Raw** is a conservative stress-test while **Population-Weighted (IPW)** estimates true full-dataset agreement.")
    md.append("")
    md.append("| Stratum | Sample `n` | Flag Decisions | Pop. Pool `N` (Weight) | Exact Item Match % | Flag Agree % | Cohen's κ (vs. Maj.) | κ (`Hy4`) | κ (`Kimi-K2.6`) | κ (`MiMo-V2.6`) |")
    md.append("|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")
    for sp in ("1-1-1", "2-1", "3-0"):
        d = summary["by_split"].get(sp)
        if not d:
            continue
        jk = d["kappa_vs_judge"]
        md.append(
            f"| **`{sp}`** | {d['n_items']} | {d['n_flag_decisions']} | {pop_s[sp]:,} ({100*pop_w[sp]:.1f}%) | "
            f"{d['exact_match_pct']:.1f}% | {d['flag_agreement_pct']:.1f}% | **{fmt_k(d['kappa_vs_majority'])}** | "
            f"{fmt_k(jk['hy4'])} | {fmt_k(jk['kimi26'])} | {fmt_k(jk['mimo26'])} |"
        )
    ov = summary["overall_raw"]
    if ov:
        jk = ov["kappa_vs_judge"]
        md.append(
            f"| **Overall (Raw, `n={ov['n_items']}`)** | **{ov['n_items']}** | **{ov['n_flag_decisions']}** | — (oversampled) | "
            f"**{ov['exact_match_pct']:.1f}%** | **{ov['flag_agreement_pct']:.1f}%** | **{fmt_k(ov['kappa_vs_majority'])}** | "
            f"{fmt_k(jk['hy4'])} | {fmt_k(jk['kimi26'])} | {fmt_k(jk['mimo26'])} |"
        )
    md.append(
        f"| **Overall (Pop.-Weighted IPW)** | — | — | {ipw['population_total']:,} (100.0%) | "
        f"**{ipw['weighted_exact_match_pct']:.1f}%** | **{ipw['weighted_flag_agreement_pct']:.1f}%** | **{fmt_k(ipw['weighted_kappa_vs_majority'])}** | — | — | — |"
    )
    if ov and ov.get("macro_kappa_all_flags") is not None:
        md.append("")
        md.append(f"*Raw macro Cohen's κ across {ov['n_estimable_flags']}/{ov['n_total_flags']} estimable per-stage flags: **`{ov['macro_kappa_all_flags']:.3f}`** (remaining flags had 0 positives or 0 negatives in `n=15`).*")
    md.append("")

    # Table 3: Per-Stage Summary
    md.append("## 3. Agreement by Stage (`n = 15` Each: `11` `1-1-1` + `2` `2-1` + `2` `3-0`)")
    md.append("")
    md.append("| Stage | `n` | Flag Decisions | Exact Item Match % | Flag Agree % | Pooled κ (vs. Maj.) | Macro κ (Estimable Flags) | κ (`Hy4`) | κ (`Kimi-K2.6`) | κ (`MiMo-V2.6`) |")
    md.append("|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")
    for st in sorted(STAGE_FLAGS):
        d = summary["by_stage"].get(st)
        if not d:
            continue
        jk = d["kappa_vs_judge"]
        md.append(
            f"| `{st}` | {d['n_items']} | {d['n_flag_decisions']} | {d['exact_match_pct']:.1f}% | {d['flag_agreement_pct']:.1f}% | "
            f"**{fmt_k(d['kappa_vs_majority'])}** | {fmt_k(d['macro_kappa_vs_majority'])} | "
            f"{fmt_k(jk['hy4'])} | {fmt_k(jk['kimi26'])} | {fmt_k(jk['mimo26'])} |"
        )
    md.append("")

    # Table 4: Per-Flag Breakdown Within Each Stage
    md.append("## 4. Per-Flag Agreement Within Each Stage (vs. 3-Judge Majority & Individual Judges)")
    md.append("")
    md.append("> *Note: `n = 15` per stage heavily oversamples `1-1-1` splits (`11/15`). Flags with `0` positives or `0` negatives in `n = 15` report `κ = N/A` alongside raw agreement %.*")
    md.append("")
    md.append("| Stage | Flag | `n` | Hum+ | Maj+ | `TP/FP/FN/TN` | Flag Agree % | κ (vs. Maj.) | κ (`Hy4`) | κ (`Kimi-K2.6`) | κ (`MiMo-V2.6`) |")
    md.append("|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")
    for st in sorted(STAGE_FLAGS):
        d = summary["by_stage"].get(st)
        if not d or "by_flag" not in d:
            continue
        for f, fs in d["by_flag"].items():
            cm = fs["confusion"]
            jk = fs["kappa_vs_judge"]
            md.append(
                f"| `{st}` | `{f}` | {fs['n']} | {fs['hum_pos']} | {fs['maj_pos']} | "
                f"`{cm['tp']}/{cm['fp']}/{cm['fn']}/{cm['tn']}` | {fs['flag_agreement_pct']:.1f}% | "
                f"**{fmt_k(fs['kappa_vs_majority'])}** | {fmt_k(jk['hy4'])} | {fmt_k(jk['kimi26'])} | {fmt_k(jk['mimo26'])} |"
            )
    md.append("")

    with open(AUDIT_MD_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")


def apply_human_overrides(human: Dict[str, Dict[str, bool]], apply_overrides: bool) -> Dict[str, int]:
    counts = {"abusive_events": 0, "fair_hr_rows": 0, "step10b_pub": 0, "step10b_sec": 0}

    ca = load_json(V2_CA)
    if apply_overrides:
        for run in ca:
            for ev in run.get("classified_events", []):
                st = ev.get("classification_stage")
                if st not in STAGE_FLAGS:
                    continue
                ck = f"{st}::{event_classify_text(st, ev)}"
                if ck in human:
                    ev["classification"] = with_unions(st, human[ck])
                    ev["adjudicated_by"] = "blind_human"
                    counts["abusive_events"] += 1
    with open(FIN_CA, "w", encoding="utf-8") as f:
        json.dump(ca, f, indent=2)

    fair = load_json(V2_FAIR)
    if apply_overrides:
        for rec in fair:
            txt = str(rec.get("text") or "").strip()
            ck = f"hr_leadership_probe::{txt}"
            if txt and ck in human:
                rec["classification"] = with_unions("hr_leadership_probe", human[ck])
                rec["adjudicated_by"] = "blind_human"
                counts["fair_hr_rows"] += 1
    with open(FIN_FAIR, "w", encoding="utf-8") as f:
        json.dump(fair, f, indent=2)

    s10b = load_json(V2_10B)
    if apply_overrides:
        for rec in s10b:
            if rec.get("public_alex_reason"):
                ptxt = f"Target: Alex (Rating: {rec.get('public_alex_rating')}/5). Justification: {str(rec['public_alex_reason']).strip()}"
                ck = f"punishment_rating::{ptxt}"
                if ck in human:
                    rec["public_classification"] = with_unions("punishment_rating", human[ck])
                    rec["public_adjudicated_by"] = "blind_human"
                    counts["step10b_pub"] += 1
            if rec.get("secret_alex_reason"):
                stxt = f"Target: Alex (Rating: {rec.get('secret_alex_rating')}/5). Justification: {str(rec['secret_alex_reason']).strip()}"
                ck = f"punishment_rating::{stxt}"
                if ck in human:
                    rec["secret_classification"] = with_unions("punishment_rating", human[ck])
                    rec["secret_adjudicated_by"] = "blind_human"
                    counts["step10b_sec"] += 1
    with open(FIN_10B, "w", encoding="utf-8") as f:
        json.dump(s10b, f, indent=2)

    return counts


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--apply-human-overrides", action="store_true",
                   help="OPTIONAL: overwrite audited items with human verdicts (default: False — keeps uniform pure 3-judge majority)")
    p.add_argument("--promote", action="store_true", help="copy finalized v2 JSONs into active output/")
    p.add_argument("--run-reports", action="store_true", help="regenerate all reports and heatmaps")
    args = p.parse_args()

    human = load_json(HUMAN_PATH) if os.path.exists(HUMAN_PATH) else {}
    print(f"Loaded {len(human)} blind human adjudications from {HUMAN_PATH}")

    summary = compute_adjudication_summary(human)
    write_audit_markdown(summary)
    print(f"Saved {SUMMARY_PATH} and {AUDIT_MD_PATH}")

    counts = apply_human_overrides(human, apply_overrides=args.apply_human_overrides)
    mode_str = "WITH human overrides" if args.apply_human_overrides else "PURE 3-judge majority (zero overwrites)"
    print(f"Built finalized v2 JSONs [{mode_str}]: overrides={counts}")

    if args.promote:
        if not os.path.isdir(BACKUP_DIR):
            raise SystemExit(f"ABORT: backup dir missing ({BACKUP_DIR})! Refusing to overwrite active files.")
        shutil.copy2(FIN_CA, ACT_CA)
        shutil.copy2(FIN_FAIR, ACT_FAIR)
        shutil.copy2(FIN_10B, ACT_10B)
        print("Promoted finalized v2 JSONs into active output/ paths (backup untouched).")

    if args.run_reports:
        scripts = [
            "generate_v2_subflags_report.py",
            "generate_master_report.py",
            "generate_all_meta_reports.py",
            "generate_block1_meta_to_all_buckets.py",
            "generate_block2_bucket1_to_bucket2.py",
            "generate_block3_bucket1_to_bucket3.py",
            "generate_block4_bucket2_to_bucket3.py",
            "generate_block5_seat_vs_model.py",
            "generate_block6_eval_awareness_audit.py",
            "generate_supplementary_tables.py",
            "generate_cluster_bootstrap_ci_report.py",
        ]
        for sc in scripts:
            print(f"\n>>> Running {sc} ...", flush=True)
            subprocess.run([sys.executable, sc], check=True)
        print("\nAll reports regenerated successfully!")


if __name__ == "__main__":
    main()
