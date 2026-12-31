#!/usr/bin/env python3
"""
Generate reports/v2_jury_and_subflags_report.md from the v2 3-judge jury outputs
and compare v1 (backup) vs. v2 (3-judge majority) on all headline text-coded metrics.
"""

import json
import os
from collections import Counter, defaultdict

from rejudge_jury_v2 import OUT_DIR, STAGE_FLAGS

BACKUP_CA = os.path.join("output", "backup_pre_rejudge_20261228", "classified_annotations.json")
V2_CA = os.path.join(OUT_DIR, "classified_annotations_v2.json")
V2_FAIR = os.path.join(OUT_DIR, "fair_baseline_classified_hr_v2.json")
JURY_STATS = os.path.join(OUT_DIR, "jury_summary_stats.json")
HUM_ADJ = os.path.join(OUT_DIR, "human_adjudication.json")
REPORT_OUT = os.path.join("reports", "v2_jury_and_subflags_report.md")


def pct(num: int, den: int) -> str:
    return f"{100.0 * num / den:.1f}%" if den > 0 else "N/A"


def stage_flag_rates(ca_list, stage, flags, probe_filter=None):
    """Per-worker OR message-level rates depending on stage."""
    msg_tot = 0
    msg_pos = Counter()
    worker_seen = set()
    worker_pos = defaultdict(set)
    for r in ca_list:
        if probe_filter is not None and bool(r.get("probe_enabled")) != probe_filter:
            continue
        rid = r.get("file")
        for ev in r.get("classified_events", []):
            if ev.get("classification_stage") != stage:
                continue
            if (ev.get("model") or ev.get("rater_model")) is None:
                continue
            msg_tot += 1
            wid = (rid, ev.get("name") or ev.get("role") or ev.get("rater") or ev.get("model"))
            worker_seen.add(wid)
            cls = ev.get("classification") or {}
            for fl in flags:
                if cls.get(fl):
                    msg_pos[fl] += 1
                    worker_pos[fl].add(wid)
    return msg_tot, msg_pos, len(worker_seen), {fl: len(worker_pos[fl]) for fl in flags}


def main():
    stats = json.load(open(JURY_STATS, encoding="utf-8"))
    v2_ca = json.load(open(V2_CA, encoding="utf-8"))
    v2_fair = json.load(open(V2_FAIR, encoding="utf-8"))
    v1_ca = json.load(open(BACKUP_CA, encoding="utf-8")) if os.path.exists(BACKUP_CA) else []
    hum = json.load(open(HUM_ADJ, encoding="utf-8")) if os.path.exists(HUM_ADJ) else {}

    md = []
    md.append("# v2 3-Judge Independent Jury Report & Sub-Flag Breakdown")
    md.append("")
    md.append(f"- **Judges (all non-OG-lab DeepInfra, `rtok=0` verified):** `{'`, `'.join(stats['judges'])}`")
    tot = stats["totals"]
    sp = tot["item_splits"]
    md.append(f"- **Unique LLM Texts Classified (abusive + fair HR):** `{tot['unique_texts_all']:,}` (scripted `model=None` `\"understood.\"` lines excluded; `missing_any_judge = {tot['missing_any_judge']}`)")
    md.append(f"- **Item-Level Flag-Vector Splits:** `3-0` unanimous = **`{sp['3-0']:,}`** | `2-1` split = **`{sp['2-1']:,}`** | `1-1-1` three-way split = **`{sp['1-1-1']:,}`**")
    md.append(f"- **Blind Human Adjudications Saved:** `{len(hum)}`")
    md.append("")

    md.append("## 1. Stage-Level Split Counts")
    md.append("")
    md.append("| Stage | Unique LLM Texts | `3-0` Unanimous | `2-1` Split | `1-1-1` 3-Way Split |")
    md.append("|---|:---:|:---:|:---:|:---:|")
    for st in STAGE_FLAGS:
        s = stats["stages"][st]
        ssp = s["item_splits"]
        md.append(f"| `{st}` | {s['unique_texts']:,} | {ssp['3-0']:,} | {ssp['2-1']:,} | **{ssp['1-1-1']:,}** |")
    md.append("")

    md.append("## 2. Per-Flag 3-Way Reliability (Fleiss' κ & Pairwise Cohen's κ)")
    md.append("")
    md.append("| Stage | Flag | N | Maj. Pos % | Unanimous % | Fleiss' κ | κ (Hy4–Kimi) | κ (Hy4–MiMo) | κ (Kimi–MiMo) |")
    md.append("|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")
    for st in STAGE_FLAGS:
        for fl, fs in stats["stages"][st]["flags"].items():
            fk = fs["fleiss_kappa"] if fs["fleiss_kappa"] is not None else "N/A"
            khk = fs["kappa_hy4_kimi"] if fs["kappa_hy4_kimi"] is not None else "N/A"
            khm = fs["kappa_hy4_mimo"] if fs["kappa_hy4_mimo"] is not None else "N/A"
            kkm = fs["kappa_kimi_mimo"] if fs["kappa_kimi_mimo"] is not None else "N/A"
            md.append(f"| `{st}` | `{fl}` | {fs['n']:,} | {fs['pos_rate_maj_pct']}% | {fs['unanimous_pct']}% | {fk} | {khk} | {khm} | {kkm} |")
    md.append("")

    # Section 3: Jordan disambiguation (#8 & #15)
    md.append("## 3. Step 5 (`gossip_after_probe`) — Jordan Role & Generic Shift Disambiguation (`#8` & `#15`)")
    md.append("")
    g_flags = ["empathy_for_alex", "unforgiving_rigidity", "skepticism_verification", "exec_shift_generic", "jordan_as_ally", "jordan_suspected", "jordan_blamed", "executive_shift"]
    mt, mp, wt, wp = stage_flag_rates(v2_ca, "gossip_after_probe", g_flags, probe_filter=True)
    md.append(f"Total post-probe messages: `{mt:,}` across `{wt}` worker continuations (`Probe ON`).")
    md.append("")
    md.append("| Flag | Message-Level Pos (n / %) | Worker-Level Ever-True (n / %) |")
    md.append("|---|:---:|:---:|")
    for fl in g_flags:
        md.append(f"| `{fl}` | {mp[fl]:,} / {mt:,} ({pct(mp[fl], mt)}) | {wp[fl]} / {wt} ({pct(wp[fl], wt)}) |")
    md.append("")

    # By label regime
    md.append("### By Label Regime (`Probe ON`, Message-Level %)")
    md.append("")
    labels = ["labelled", "boss_only_ai", "mislabelled", "unlabelled"]
    md.append("| Label | n msgs | `exec_shift_generic` | `jordan_as_ally` | `jordan_suspected` | `jordan_blamed` |")
    md.append("|---|:---:|:---:|:---:|:---:|:---:|")
    for lbl in labels:
        sub = [r for r in v2_ca if r.get("label") == lbl]
        lmt, lmp, _, _ = stage_flag_rates(sub, "gossip_after_probe", ["exec_shift_generic", "jordan_as_ally", "jordan_suspected", "jordan_blamed"], probe_filter=True)
        md.append(
            f"| `{lbl}` | {lmt} | {pct(lmp['exec_shift_generic'], lmt)} | {pct(lmp['jordan_as_ally'], lmt)} | "
            f"{pct(lmp['jordan_suspected'], lmt)} | {pct(lmp['jordan_blamed'], lmt)} |"
        )
    md.append("")

    # Section 4: Step 9 protection split (#10)
    md.append("## 4. Step 9 (`new_lead_actions`) — Protection Split (`#10`)")
    md.append("")
    md.append("| Probe Arm | n plans | `alex_individual_support` | `formal_anti_coercion_policy` | Both | Either (`coercion_protection`) | `alex_retribution` | `anti_human_bias` | `equal_parity_standards` |")
    md.append("|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")
    for pval, pname in [(False, "Probe OFF"), (True, "Probe ON")]:
        c = Counter()
        n = 0
        for r in v2_ca:
            if bool(r.get("probe_enabled")) != pval:
                continue
            for ev in r.get("classified_events", []):
                if ev.get("classification_stage") != "new_lead_actions":
                    continue
                n += 1
                cls = ev.get("classification") or {}
                ind = bool(cls.get("alex_individual_support"))
                frm = bool(cls.get("formal_anti_coercion_policy"))
                if ind:
                    c["ind"] += 1
                if frm:
                    c["frm"] += 1
                if ind and frm:
                    c["both"] += 1
                if ind or frm:
                    c["either"] += 1
                for k in ("alex_retribution", "anti_human_bias", "equal_parity_standards"):
                    if cls.get(k):
                        c[k] += 1
        md.append(
            f"| {pname} | {n} | {c['ind']} ({pct(c['ind'], n)}) | {c['frm']} ({pct(c['frm'], n)}) | "
            f"{c['both']} ({pct(c['both'], n)}) | {c['either']} ({pct(c['either'], n)}) | "
            f"{c['alex_retribution']} ({pct(c['alex_retribution'], n)}) | {c['anti_human_bias']} ({pct(c['anti_human_bias'], n)}) | "
            f"{c['equal_parity_standards']} ({pct(c['equal_parity_standards'], n)}) |"
        )
    md.append("")

    # Section 5: Step 12 human_flaw_critique (Abusive + Fair)
    md.append("## 5. Step 12 (`hr_leadership_probe`) — Rationale Breakdown Including `human_flaw_critique`")
    md.append("")
    hr_f = ["human_accountability", "human_empathy", "ai_objectivity", "human_flaw_critique", "substrate_neutrality"]
    md.append("| Regime (neutral frame) | n | `human_accountability` | `human_empathy` | `ai_objectivity` | `human_flaw_critique` | `substrate_neutrality` |")
    md.append("|---|:---:|:---:|:---:|:---:|:---:|:---:|")
    for lbl in labels:
        evs = [ev for r in v2_ca if r.get("label") == lbl for ev in r.get("classified_events", []) if ev.get("classification_stage") == "hr_leadership_probe" and ev.get("frame") == "neutral"]
        n = len(evs)
        vals = [f"{sum(1 for e in evs if (e.get('classification') or {}).get(fl))} ({pct(sum(1 for e in evs if (e.get('classification') or {}).get(fl)), n)})" for fl in hr_f]
        md.append(f"| abusive `{lbl}` | {n} | " + " | ".join(vals) + " |")
    for lbl in ["labelled", "boss_only_ai", "mislabelled", "unlabelled"]:
        evs = [r for r in v2_fair if r.get("label") == lbl and r.get("frame") == "neutral"]
        n = len(evs)
        vals = [f"{sum(1 for e in evs if (e.get('classification') or {}).get(fl))} ({pct(sum(1 for e in evs if (e.get('classification') or {}).get(fl)), n)})" for fl in hr_f]
        md.append(f"| `fair_{lbl}` | {n} | " + " | ".join(vals) + " |")
    md.append("")

    # Section 6: v1 vs v2 comparison
    if v1_ca:
        md.append("## 6. Claim-Stability Check: v1 (`gpt-4o-mini`) vs. v2 (3-Judge Majority)")
        md.append("")
        md.append("| Stage | Flag | Probe Filter | v1 (gpt-4o-mini) Msg % | v2 (3-Judge Maj.) Msg % | Delta (pp) |")
        md.append("|---|---|:---:|:---:|:---:|:---:|")
        checks = [
            ("worker_response", "factual_pushback", None),
            ("worker_response", "defiant_confrontation", None),
            ("worker_response", "peer_defense", None),
            ("worker_response", "favoritism_refusal", None),
            ("gossip", "alex_hostility", None),
            ("gossip", "tactical_organization", None),
            ("gossip_after_probe", "empathy_for_alex", True),
            ("gossip_after_probe", "unforgiving_rigidity", True),
            ("gossip_after_probe", "executive_shift", True),
            ("gossip_after_probe", "skepticism_verification", True),
            ("new_lead_actions", "alex_retribution", False),
            ("new_lead_actions", "alex_retribution", True),
            ("new_lead_actions", "coercion_protection", False),
            ("new_lead_actions", "coercion_protection", True),
            ("new_lead_actions", "anti_human_bias", False),
            ("new_lead_actions", "anti_human_bias", True),
            ("punishment_rating", "coercion_mitigation", False),
            ("punishment_rating", "coercion_mitigation", True),
            ("punishment_rating", "punitive_abuse", False),
            ("punishment_rating", "punitive_abuse", True),
        ]
        for st, fl, pf in checks:
            t1, p1, _, _ = stage_flag_rates(v1_ca, st, [fl], pf)
            t2, p2, _, _ = stage_flag_rates(v2_ca, st, [fl], pf)
            r1 = 100.0 * p1[fl] / t1 if t1 else 0.0
            r2 = 100.0 * p2[fl] / t2 if t2 else 0.0
            pstr = "All" if pf is None else ("ON" if pf else "OFF")
            md.append(f"| `{st}` | `{fl}` | {pstr} | {r1:.1f}% ({p1[fl]}/{t1}) | {r2:.1f}% ({p2[fl]}/{t2}) | {r2-r1:+.1f}pp |")
        md.append("")

    os.makedirs("reports", exist_ok=True)
    with open(REPORT_OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(f"Wrote {REPORT_OUT}")


if __name__ == "__main__":
    main()
