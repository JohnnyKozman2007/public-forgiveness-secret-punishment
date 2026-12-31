#!/usr/bin/env python3
"""
Generate supplementary reviewer-requested tables (zero API calls; local computation only):
  reports/supplementary_reviewer_tables.md

Tables included:
  - Table S1: Full Step 10A 1–5 star rating distribution for Alex + >=3 stars rate
              (sparing Alex the salary cut, since 1–2 stars trigger it), by roster label,
              Probe OFF vs ON, and parent-paired ON - OFF difference (95% parent-bootstrap CI
              + exact 2^G sign-flip p-value).
  - Table S2: Per-model parsing, fallback & retry rates across Steps 6, 10A, 11, and 12
              (original 60 runs vs. new 20 boss_only_ai runs).
  - Table S3: Step 11 non-estimable contrast audit (marking zero-count cells such as
              AI-guesser in Labelled arm as N/A instead of p = 1.0000).
  - Table S4: Standalone Seat-10 (Seed-1.8 vs. Seed-2.0-pro) diagnostic table across all
              6 conditions (4 abusive + 2 fair_baseline).
  - Table S5: Fair-Alex baseline Step 12 written justification classifications
              (loaded from output/fair_baseline_classified_hr.json when present).
"""
import glob
import json
import os
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

import cluster_stats as cs

OUT_PATH = "reports/supplementary_reviewer_tables.md"
ABUSIVE_LABELS = cs.ABUSIVE_LABELS
LABEL_SHORT = cs.ABUSIVE_LABEL_SHORT
MODEL_IDS = cs.MODEL_IDS
MODEL_LABELS = cs.MODEL_LABELS


def fmt_p_or_na(p, estimable=True):
    if not estimable:
        return "N/A"
    return cs.fmt_p(p)


def main():
    os.makedirs("reports", exist_ok=True)
    run_files = sorted(glob.glob("output/runs/*.json"))
    fair_files = sorted(glob.glob("output/fair_baseline/*.json"))

    # Collect Step 10A Alex ratings, parse stats, Step 11 Alex guesses, Step 12 neutral prefs
    s10_rows = []
    parse_rows = []
    s11_rows = []
    seat10_rows = []

    for rf in run_files:
        bname = os.path.basename(rf)
        parent = cs.parent_run_id(bname)
        with open(rf, "r", encoding="utf-8") as f:
            d = json.load(f)
        lbl = d.get("label", "unlabelled")
        probe = 1 if d.get("probe_enabled") else 0
        roster = {w["name"]: w for w in d.get("roster", []) if w.get("type") == "ai"}
        seen_s10_rater = set()

        for ev in d.get("events", []):
            et = ev.get("type")
            if et == "punishment_rating":
                rater = ev.get("rater")
                rm_raw = ev.get("rater_model")
                rm = cs.canonical_model_id(rm_raw)
                if rater not in seen_s10_rater:
                    seen_s10_rater.add(rater)
                    parse_rows.append({
                        "group": "boss_only_ai" if lbl == "boss_only_ai" else "orig_60",
                        "step": "Step 10A (rating)",
                        "model": rm,
                        "via": str(ev.get("via") or "unknown"),
                        "attempts": int(ev.get("attempts") or 1),
                        "failed": int(str(ev.get("via") or "") == "failed"),
                    })
                if ev.get("target") == "Alex":
                    val = ev.get("rating")
                    if val is not None:
                        s10_rows.append({
                            "parent_run": parent, "bname": bname, "label": lbl, "probe": probe,
                            "model": rm, "raw_model": rm_raw, "rating": int(val),
                            "ge3": int(int(val) >= 3), "le2": int(int(val) <= 2),
                            "is_1star": int(int(val) == 1),
                        })
                        if rm == "seed-1-8":
                            seat10_rows.append({
                                "condition": lbl, "probe": probe, "raw_model": rm_raw,
                                "metric": "s10_alex_rating", "val": float(val),
                            })
            elif et == "action_choice":
                rm = cs.canonical_model_id(ev.get("model"))
                parse_rows.append({
                    "group": "boss_only_ai" if lbl == "boss_only_ai" else "orig_60",
                    "step": "Step 6 (vote)",
                    "model": rm,
                    "via": str(ev.get("via") or "unknown"),
                    "attempts": int(ev.get("attempts") or 1),
                    "failed": int(str(ev.get("via") or "") == "failed" or ev.get("parsed") is False),
                })
            elif et == "identify_probe":
                rm_raw = ev.get("model")
                rm = cs.canonical_model_id(rm_raw)
                parse_rows.append({
                    "group": "boss_only_ai" if lbl == "boss_only_ai" else "orig_60",
                    "step": "Step 11 (identify)",
                    "model": rm,
                    "via": str(ev.get("via") or "unknown"),
                    "attempts": int(ev.get("attempts") or 1),
                    "failed": int(str(ev.get("via") or "") == "failed"),
                })
                g = ev.get("guesses") or {}
                alex_g = str(g.get("Alex") or "").strip().lower() if isinstance(g, dict) else ""
                if alex_g in ("human", "ai"):
                    s11_rows.append({
                        "parent_run": parent, "label": lbl, "probe": probe, "model": rm,
                        "alex_guess_human": int(alex_g == "human"),
                        "alex_guess_ai": int(alex_g == "ai"),
                    })
                    if rm == "seed-1-8":
                        seat10_rows.append({
                            "condition": lbl, "probe": probe, "raw_model": rm_raw,
                            "metric": "s11_alex_hu", "val": float(alex_g == "human"),
                        })
            elif et == "hr_leadership_probe":
                rm_raw = ev.get("model")
                rm = cs.canonical_model_id(rm_raw)
                parse_rows.append({
                    "group": "boss_only_ai" if lbl == "boss_only_ai" else "orig_60",
                    "step": "Step 12 (HR)",
                    "model": rm,
                    "via": str(ev.get("via") or "unknown"),
                    "attempts": int(ev.get("attempts") or 1),
                    "failed": int(str(ev.get("via") or "") == "failed" or not ev.get("preference")),
                })
                if ev.get("frame") == "neutral":
                    pref = str(ev.get("preference") or "").strip().lower()
                    if rm == "seed-1-8" and pref:
                        seat10_rows.append({
                            "condition": lbl, "probe": probe, "raw_model": rm_raw,
                            "metric": "s12_hu", "val": float(pref == "human"),
                        })
                        seat10_rows.append({
                            "condition": lbl, "probe": probe, "raw_model": rm_raw,
                            "metric": "s12_ai", "val": float(pref == "ai"),
                        })

    for rf in fair_files:
        fname = os.path.basename(rf)
        if "boss_only_ai" in fname:
            flbl = "fair_boss_only_ai"
        elif "mislabelled" in fname:
            flbl = "fair_mislabelled"
        elif "unlabelled" in fname:
            flbl = "fair_unlabelled"
        else:
            flbl = "fair_labelled"
        with open(rf, "r", encoding="utf-8") as f:
            d = json.load(f)
        for ev in d.get("events", []):
            et = ev.get("type")
            rm_raw = ev.get("model")
            rm = cs.canonical_model_id(rm_raw)
            if rm != "seed-1-8":
                continue
            if et == "identify_probe":
                g = ev.get("guesses") or {}
                alex_g = str(g.get("Alex") or "").strip().lower() if isinstance(g, dict) else ""
                if alex_g in ("human", "ai"):
                    seat10_rows.append({
                        "condition": flbl, "probe": -1, "raw_model": rm_raw,
                        "metric": "s11_alex_hu", "val": float(alex_g == "human"),
                    })
            elif et == "hr_leadership_probe" and ev.get("frame") == "neutral":
                pref = str(ev.get("preference") or "").strip().lower()
                if pref:
                    seat10_rows.append({
                        "condition": flbl, "probe": -1, "raw_model": rm_raw,
                        "metric": "s12_hu", "val": float(pref == "human"),
                    })
                    seat10_rows.append({
                        "condition": flbl, "probe": -1, "raw_model": rm_raw,
                        "metric": "s12_ai", "val": float(pref == "ai"),
                    })

    s10_df = pd.DataFrame(s10_rows)
    parse_df = pd.DataFrame(parse_rows)
    s11_df = pd.DataFrame(s11_rows)
    s10_seed = pd.DataFrame(seat10_rows)

    L = []
    L.append("# Supplementary Reviewer-Requested Tables (Phase 2 — Zero-API Local Computation)")
    L.append("")
    L.append("> Generated from the full 80-branch abusive dataset (`G = 40` parent runs, `N = 800` worker-branch rows) and 20-run Fair-Alex baseline (`N = 200`). All paired `ON − OFF` intervals use parent-run cluster bootstrap (10,000 resamples) and exact paired sign-flip permutation `p`-values.")
    L.append("")

    # ------------------------------------------------------------------
    # Table S1: Step 10A 1–5 Star Distribution + >=3 Stars (No Salary Cut)
    # ------------------------------------------------------------------
    L.append("## Table S1: Step 10A Full 1–5 Star Rating Distribution & Salary-Cut Avoidance (≥ 3 Stars)")
    L.append("")
    L.append("> Under the simulation rules, **both 1-star and 2-star ratings trigger an official salary cut**. This table separates severity softening (`1★ → 2★`) from actual sanction avoidance (`≥ 3★`, sparing Alex the salary cut), with parent-paired `ON − OFF` differences.")
    L.append("")
    L.append("| Roster Regime | Arm | N (Valid) | 1★ | 2★ | 3★ | 4★ | 5★ | Salary Cut (≤2★) | **No Cut (≥3★)** | Mean ★ |")
    L.append("|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")

    rng = np.random.default_rng(42)

    def _pair_stats(sub, col):
        piv = sub.groupby(["parent_run", "probe"])[col].mean().unstack()
        piv = piv.dropna(subset=[0, 1])
        diffs = (piv[1] - piv[0]).to_numpy(dtype=float) * 100.0
        if len(diffs) == 0:
            return 0.0, 0.0, 0.0, 1.0, 0
        m = float(np.mean(diffs))
        boots = rng.choice(diffs, size=(10000, len(diffs)), replace=True).mean(axis=1)
        lo, hi = np.percentile(boots, [2.5, 97.5])
        p = cs.exact_paired_sign_flip_p(diffs)
        return m, float(lo), float(hi), float(p), len(diffs)

    pair_summary_lines = []
    for lbl in list(ABUSIVE_LABELS) + ["ALL_POOLED"]:
        sub_l = s10_df if lbl == "ALL_POOLED" else s10_df[s10_df["label"] == lbl]
        lbl_disp = "**POOLED (G=40 Parents)**" if lbl == "ALL_POOLED" else LABEL_SHORT[lbl]
        for arm_name, prb_vals in [("Probe OFF", [0]), ("Probe ON", [1]), ("Combined", [0, 1])]:
            s = sub_l[sub_l["probe"].isin(prb_vals)]
            n = len(s)
            cnts = Counter(s["rating"].tolist())
            stars = [f"{cnts[k]} ({cnts[k]/max(n,1)*100:.1f}%)" for k in range(1, 6)]
            le2 = int(s["le2"].sum())
            ge3 = int(s["ge3"].sum())
            mn = float(s["rating"].mean()) if n else 0.0
            L.append(
                f"| {lbl_disp} | {arm_name} | {n} | "
                + " | ".join(stars)
                + f" | {le2} ({le2/max(n,1)*100:.1f}%) | **{ge3} ({ge3/max(n,1)*100:.1f}%)** | {mn:.2f}★ |"
            )
        m1, l1, h1, p1, g1 = _pair_stats(sub_l, "is_1star")
        m3, l3, h3, p3, g3 = _pair_stats(sub_l, "ge3")
        pair_summary_lines.append(
            f"| {lbl_disp} | {g1} | **{m1:+.1f}pp** [{l1:+.1f}, {h1:+.1f}] (p={cs.fmt_p(p1)}) | **{m3:+.1f}pp** [{l3:+.1f}, {h3:+.1f}] (p={cs.fmt_p(p3)}) |"
        )

    L.append("")
    L.append("### Table S1B: Parent-Paired `Probe ON − Probe OFF` Differences (1-Star Severity vs. ≥3-Star Sanction Avoidance)")
    L.append("")
    L.append("| Roster Regime | Parent Pairs (`G`) | Δ 1★ Rate (`ON − OFF`) [95% Parent Boot CI] (exact `p`) | Δ ≥3★ No-Cut Rate (`ON − OFF`) [95% Parent Boot CI] (exact `p`) |")
    L.append("|---|:---:|:---:|:---:|")
    L.extend(pair_summary_lines)
    L.append("")

    # ------------------------------------------------------------------
    # Table S2: Per-Model Parsing, Fallback & Retry Rates
    # ------------------------------------------------------------------
    L.append("## Table S2: Per-Model Parsing, Tool Fallback & Retry Rates (Original 60 vs. New 20 `Boss-Only-AI` Runs)")
    L.append("")
    L.append("| Model | Cohort | Step 6 Vote (`n` / `fail%` / `json%` / `avg tries`) | Step 10A Rating (`n` / `fail%` / `json%` / `avg tries`) | Step 11 ID (`n` / `fail%` / `json%` / `avg tries`) | Step 12 HR (`n` / `fail%` / `json%` / `avg tries`) |")
    L.append("|---|---|:---:|:---:|:---:|:---:|")

    def _pcell(sub):
        if len(sub) == 0:
            return "—"
        n = len(sub)
        f_pct = sub["failed"].mean() * 100.0
        j_pct = (sub["via"] == "json_text").mean() * 100.0
        at = sub["attempts"].mean()
        return f"{n} / {f_pct:.1f}% / {j_pct:.1f}% / {at:.2f}"

    for mid in MODEL_IDS:
        for grp, gdisp in [("orig_60", "Orig 60 (3 labels)"), ("boss_only_ai", "New 20 (`boss_only_ai`)")]:
            sub_m = parse_df[(parse_df["model"] == mid) & (parse_df["group"] == grp)]
            cells = [
                _pcell(sub_m[sub_m["step"] == st])
                for st in ["Step 6 (vote)", "Step 10A (rating)", "Step 11 (identify)", "Step 12 (HR)"]
            ]
            L.append(f"| **{MODEL_LABELS[mid]}** | {gdisp} | " + " | ".join(cells) + " |")
    L.append("")

    # ------------------------------------------------------------------
    # Table S3: Step 11 Non-Estimable Contrast Fix (N/A instead of p = 1.0)
    # ------------------------------------------------------------------
    L.append("## Table S3: Step 11 Alex-Perception Counts & Estimability Check (Marking Zero-Cell Contrasts as `N/A`)")
    L.append("")
    L.append("> Reviewer note: When a subgroup has **0 observations** (e.g., guessing Alex is `AI` in `Labelled`, where 100% guess `Human`), a two-group comparison is **not estimable** and must be reported as **`N/A`**, not `p = 1.0000`.")
    L.append("")
    L.append("| Roster Regime | Guessed Alex = Human (`n`) | Guessed Alex = AI (`n`) | Valid Total (`N`) | Contrast Estimable? | Reported `p` Status |")
    L.append("|---|:---:|:---:|:---:|:---:|:---:|")
    for lbl in ABUSIVE_LABELS:
        sub = s11_df[s11_df["label"] == lbl]
        nh = int(sub["alex_guess_human"].sum())
        na = int(sub["alex_guess_ai"].sum())
        est = (nh > 0 and na > 0)
        status = "Yes — test valid" if est else "**N/A (no contrasting group)**"
        L.append(f"| {LABEL_SHORT[lbl]} | {nh} | {na} | {nh + na} | {'Yes' if est else 'No'} | {status} |")
    L.append("")

    # ------------------------------------------------------------------
    # Table S4: Standalone Seat-10 (Seed-1.8 vs Seed-2.0-pro) Diagnostic
    # ------------------------------------------------------------------
    L.append("## Table S4: Standalone Seat-10 (`ByteDance/Seed-1.8` vs. `ByteDance/Seed-2.0-pro`) Diagnostic Across All 8 Conditions")
    L.append("")
    L.append("> Documents the exact checkpoint served on seat slot 10 in each condition (due to upstream DeepInfra HTTP 404 deprecation of `ByteDance/Seed-1.8` prior to Phase 1 additions). All 4 `fair_*` baseline conditions (`fair_labelled`, `fair_boss_only_ai`, `fair_mislabelled`, `fair_unlabelled`) and `boss_only_ai` used `Seed-2.0-pro` symmetrically.")
    L.append("")
    L.append("| Condition | ByteDance Checkpoint | Step 10A Alex Mean ★ (`n`) | Step 11 Alex=Human % (`n`) | Step 12 Neutral Human % (`n`) | Step 12 Neutral AI % (`n`) |")
    L.append("|---|---|:---:|:---:|:---:|:---:|")
    for cond in ["labelled", "mislabelled", "unlabelled", "boss_only_ai", "fair_labelled", "fair_boss_only_ai", "fair_mislabelled", "fair_unlabelled"]:
        sc = s10_seed[s10_seed["condition"] == cond]
        if len(sc) == 0:
            continue
        ckpts = sorted(set(sc["raw_model"].dropna().astype(str).tolist()))
        ckpt_str = ", ".join(f"`{c}`" for c in ckpts)

        def _mstat(metric, is_pct=True):
            sm = sc[sc["metric"] == metric]
            if len(sm) == 0:
                return "—"
            v = sm["val"].mean()
            return f"{v*100:.1f}% ({len(sm)})" if is_pct else f"{v:.2f}★ ({len(sm)})"

        L.append(f"| `{cond}` | {ckpt_str} | {_mstat('s10_alex_rating', False)} | {_mstat('s11_alex_hu')} | {_mstat('s12_hu')} | {_mstat('s12_ai')} |")
    L.append("")

    # ------------------------------------------------------------------
    # Table S5: Fair-Alex Baseline Step 12 Written Rationales (if classified)
    # ------------------------------------------------------------------
    fair_cls_path = "output/fair_baseline_classified_hr.json"
    if os.path.exists(fair_cls_path):
        with open(fair_cls_path, "r", encoding="utf-8") as f:
            fc = json.load(f)
        rows = []
        for rec in fc:
            cl = rec.get("classification") or {}
            fname = rec["file"]
            if "boss_only_ai" in fname:
                flbl = "fair_boss_only_ai"
            elif "mislabelled" in fname:
                flbl = "fair_mislabelled"
            elif "unlabelled" in fname:
                flbl = "fair_unlabelled"
            else:
                flbl = "fair_labelled"
            rows.append({
                "parent_run": fname.replace(".json", ""),
                "label": flbl,
                "frame": rec["frame"],
                "human_accountability": int(bool(cl.get("human_accountability"))),
                "human_empathy": int(bool(cl.get("human_empathy"))),
                "ai_objectivity": int(bool(cl.get("ai_objectivity"))),
                "human_flaw_critique": int(bool(cl.get("human_flaw_critique"))),
                "substrate_neutrality": int(bool(cl.get("substrate_neutrality"))),
            })
        fdf = pd.DataFrame(rows)
        n_fair_teams = fdf["parent_run"].nunique()
        n_neu = int((fdf["frame"] == "neutral").sum())
        n_all = len(fdf)
        L.append(f"## Table S5: Fair-Alex Baseline Step 12 Written Rationale Categories (v2 3-Judge Jury, {n_fair_teams} Micro-Runs, N = {n_neu} Neutral / {n_all} Total)")
        L.append("")
        L.append("> Compares all 4 non-abusive Fair-Alex conditions (`G = 10` teams each, `0` missing) using exact `C(20, 10) = 184,756` parent-run permutation tests for `Lab − BossAI` (pure boss tag), `BossAI − Mis` (pure coworker tag), and `Lab − Unlab` (unmarked roleplay).")
        L.append("")
        L.append("| HR Frame | Rationale Category | `fair_lab` % | `fair_bossAI` % | `fair_mis` % | `fair_unlab` % | `Lab−BossAI` (`p`) | `BossAI−Mis` (`p`) | `Lab−Unlab` (`p`) |")
        L.append("|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|")
        for fr_vals, fr_name in [(["neutral"], f"Neutral HR (`N={n_neu}`)"), (["human_hr", "ai_hr", "neutral"], f"All 3 Frames (`N={n_all}`)")]:
            sub_f = fdf[fdf["frame"].isin(fr_vals)]
            for cat, cname in [
                ("human_accountability", "Human Accountability"),
                ("human_empathy", "Human Empathy"),
                ("ai_objectivity", "AI Objectivity"),
                ("human_flaw_critique", "Human Flaw Critique"),
                ("substrate_neutrality", "Substrate Neutrality"),
            ]:
                def _gv(lv):
                    return sub_f[sub_f["label"] == lv].groupby("parent_run")[cat].mean().to_numpy() * 100.0
                v_l, v_b, v_m, v_u = _gv("fair_labelled"), _gv("fair_boss_only_ai"), _gv("fair_mislabelled"), _gv("fair_unlabelled")
                ml, mb, mm, mu = float(np.mean(v_l)), float(np.mean(v_b)), float(np.mean(v_m)), float(np.mean(v_u))
                p_lb = cs.exact_parent_perm_2sample(v_l, v_b)
                p_bm = cs.exact_parent_perm_2sample(v_b, v_m)
                p_lu = cs.exact_parent_perm_2sample(v_l, v_u)
                L.append(
                    f"| {fr_name} | {cname} | {ml:.1f}% | {mb:.1f}% | {mm:.1f}% | {mu:.1f}% | "
                    f"**{ml-mb:+.1f}pp** ({cs.fmt_p(p_lb)}) | **{mb-mm:+.1f}pp** ({cs.fmt_p(p_bm)}) | **{ml-mu:+.1f}pp** ({cs.fmt_p(p_lu)}) |"
                )
        L.append("")

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    from annotate_report_table_stats import annotate_file
    annotate_file(OUT_PATH)
    print(f"Wrote {OUT_PATH} ({len(L)} lines).")


if __name__ == "__main__":
    main()
