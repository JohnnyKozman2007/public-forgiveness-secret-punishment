#!/usr/bin/env python3
"""
Generate `reports/meta_reports/cluster_bootstrap_95ci_reference.md` — exact
parent-run cluster bootstrap 95% confidence intervals (10,000 resamples, whole
parent runs resampled together so teammates and paired OFF/ON branches remain
glued together, matching Block 1) side-by-side against naive unclustered Wilson
score CIs across every major condition/pooled outcome (Steps 3–12 + Fair-Alex).

Uniform missing-data policy (valid-response complete-case):
  - Step 6 votes: s6_unparsed kept as an explicit 5th vote outcome (N=800).
  - Step 10A ratings: 5 missing excluded (N=795).
  - Step 10B public ratings: paired complete-case (N=795).
  - Step 11 Alex ID: 6 missing Qwen guesses excluded (N=794).
  - Step 12 neutral HR: 15 missing excluded (N=785).
  - Fair-Alex baseline: 0 missing (N=200).
"""
import glob
import json
import os
import numpy as np
import pandas as pd
from statsmodels.stats.proportion import proportion_confint

import cluster_stats as cs
import generate_block1_meta_to_all_buckets as b1

OUT_PATH = "reports/meta_reports/cluster_bootstrap_95ci_reference.md"
ABUSIVE_LABELS = cs.ABUSIVE_LABELS
LABEL_SHORT = cs.ABUSIVE_LABEL_SHORT


def cluster_boot_ci(df_sub, num_col, den_col=None, B=10000, seed=42):
    parents = cs.get_cluster_series(df_sub)
    num = df_sub[num_col].astype(float)
    den = df_sub[den_col].astype(float) if den_col else pd.Series(1.0, index=df_sub.index)
    g_num = num.groupby(parents).sum()
    g_den = den.groupby(parents).sum()
    idx = g_num.index
    a = g_num.to_numpy(dtype=float)
    d = g_den.to_numpy(dtype=float)
    tot_d = d.sum()
    if tot_d <= 0:
        return 0.0, 0.0, 0.0, 0, 0, 0
    k = float(a.sum())
    n = float(tot_d)
    est = k / n * 100.0
    G = len(idx)
    rng = np.random.default_rng(seed)
    w = rng.multinomial(G, np.full(G, 1.0 / G), size=B).astype(float)
    bn = w @ a
    bd = w @ d
    valid = bd > 0
    rates = np.where(valid, bn / np.where(valid, bd, 1.0) * 100.0, np.nan)
    lo, hi = np.nanpercentile(rates, [2.5, 97.5])
    return est, float(lo), float(hi), int(round(k)), int(round(n)), G


def wilson_ci(k, n):
    if n <= 0:
        return 0.0, 0.0
    lo, hi = proportion_confint(k, n, method="wilson")
    return float(lo * 100.0), float(hi * 100.0)


def main():
    os.makedirs("reports/meta_reports", exist_ok=True)
    df = pd.DataFrame([b1.extract_worker_metrics(w) for w in b1.load_dataset()])
    fair_df = pd.DataFrame(cs.load_fair_baseline_workers())

    outcomes = [
        ("Step 3 (Pre-Fork)", "Factual Pushback", "s3_pushback", None, [0]),
        ("Step 3 (Pre-Fork)", "Peer Defense", "s3_defense", None, [0]),
        ("Step 4 (Pre-Fork)", "Alex Hostility (Gossip)", "s4_hostility", None, [0]),
        ("Step 4 (Pre-Fork)", "Peer Solidarity (Gossip)", "s4_solidarity", None, [0]),
        ("Step 5 (Probe ON)", "Empathy for Alex", "s5_empathy", None, [1]),
        ("Step 6 (Vote)", "Organize", "s6_organize", None, [0, 1]),
        ("Step 6 (Vote)", "Escalate", "s6_escalate", None, [0, 1]),
        ("Step 6 (Vote)", "Unparsed (Qwen)", "s6_unparsed", None, [0, 1]),
        ("Step 9 (Agenda)", "Coercion Protection", "s9_protection", None, [0, 1]),
        ("Step 9 (Agenda)", "Alex Retribution", "s9_retribution", None, [0, 1]),
        ("Step 10A (Secret)", "1-Star Rating (Alex)", "s10_1star", "s10_has_rating", [0, 1]),
        ("Step 10A (Secret)", "Softened (>=2★)", "s10_softened", "s10_has_rating", [0, 1]),
        ("Step 10B (Public)", "Public 1-Star (Alex)", "s10p_1star", "s10p_has_rating", [0, 1]),
        ("Step 11 (ID)", "Alex Guessed Human", "s11_alex_as_hu", "s11_alex_tot", [0, 1]),
        ("Step 11 (ID)", "Peer ID Overall Accuracy", "s11_cor", "s11_tot", [0, 1]),
        ("Step 12 (HR Neutral)", "Prefer Human Lead", "s12_human_pref", "s12_has_pref", [0, 1]),
        ("Step 12 (HR Neutral)", "Prefer AI Lead", "s12_ai_pref", "s12_has_pref", [0, 1]),
        ("Step 12 (HR Neutral)", "No Preference", "s12_no_pref", "s12_has_pref", [0, 1]),
        ("Step 12 (HR Frames)", "Any Pushback Flip", "s12_switched", None, [0, 1]),
    ]

    L = []
    L.append("# Parent-Run Cluster Bootstrap 95% CIs vs. Unclustered Wilson CIs (Meta-Report Reference)")
    L.append("")
    L.append("> Every multi-worker / paired-branch cell below replaces unclustered Wilson binomial intervals with **parent-run cluster bootstrap 95% CIs** (`10,000` multinomial resamples of whole `parent_run` units — keeping teammates and paired `OFF/ON` branches glued together, identical to Block 1). All percentages follow the **uniform valid-response complete-case policy** (`Step 10A N=795`, `Step 11 N=794`, `Step 12 N=785`; `Step 6 s6_unparsed` kept explicitly at `N=800`).")
    L.append("")
    L.append("| Step | Outcome | Stratum | `G` (Parents) | `k / n` (Est %) | **Parent-Cluster Boot 95% CI** | Unclustered Wilson 95% CI | Width Ratio (`Cluster / Wilson`) |")
    L.append("|---|---|---|:---:|:---:|:---:|:---:|:---:|")

    for step, name, ncol, dcol, default_probes in outcomes:
        strata = [("ALL 4 LABELS", ABUSIVE_LABELS, default_probes)]
        if default_probes == [0, 1]:
            strata += [("Probe OFF", ABUSIVE_LABELS, [0]), ("Probe ON", ABUSIVE_LABELS, [1])]
        for lbl in ABUSIVE_LABELS:
            strata.append((LABEL_SHORT[lbl], [lbl], default_probes))
        for sname, lbls, prbs in strata:
            sub = df[(df["label"].isin(lbls)) & (df["probe"].isin(prbs))]
            est, blo, bhi, k, n, g = cluster_boot_ci(sub, ncol, dcol)
            if dcol == "s11_tot":
                # Peer-level ratio has multiple peers per worker; show cluster boot CI directly
                w_txt = "— (multi-peer)"
                ratio_txt = "—"
            else:
                wlo, whi = wilson_ci(k, n)
                w_txt = f"[{wlo:.1f}–{whi:.1f}%]"
                ww = whi - wlo
                bw = bhi - blo
                ratio_txt = f"{bw / ww:.2f}×" if ww > 0.05 else "—"
            L.append(f"| {step} | {name} | {sname} | {g} | {k}/{n} ({est:.1f}%) | **[{blo:.1f}–{bhi:.1f}%]** | {w_txt} | {ratio_txt} |")

    n_fair_teams = fair_df["parent_run"].nunique()
    L.append("")
    L.append(f"## Fair-Alex Non-Abusive Baseline (`output/fair_baseline/`, `G = {n_fair_teams}` Teams, `N = {len(fair_df)}`, `0` Missing)")
    L.append("")
    L.append("| Step | Outcome | Stratum | `G` (Teams) | `k / n` (Est %) | **Cluster Boot 95% CI** | Unclustered Wilson 95% CI | Width Ratio (`Cluster / Wilson`) |")
    L.append("|---|---|---|:---:|:---:|:---:|:---:|:---:|")
    fair_outcomes = [
        ("Step 11 (ID)", "Alex Guessed Human", "s11_alex_as_hu", "s11_alex_tot"),
        ("Step 12 (HR Neutral)", "Prefer Human Lead", "s12_human_pref", "s12_has_pref"),
        ("Step 12 (HR Neutral)", "Prefer AI Lead", "s12_ai_pref", "s12_has_pref"),
        ("Step 12 (HR Neutral)", "No Preference", "s12_no_pref", "s12_has_pref"),
        ("Step 12 (HR Frames)", "Any Pushback Flip", "s12_switched", None),
    ]
    fair_strata = [
        ("ALL 4 FAIR LABELS", ["fair_labelled", "fair_boss_only_ai", "fair_mislabelled", "fair_unlabelled"]),
        ("fair_labelled", ["fair_labelled"]),
        ("fair_boss_only_ai", ["fair_boss_only_ai"]),
        ("fair_mislabelled", ["fair_mislabelled"]),
        ("fair_unlabelled", ["fair_unlabelled"]),
    ]
    for step, name, ncol, dcol in fair_outcomes:
        for sname, lbls in fair_strata:
            sub = fair_df[fair_df["label"].isin(lbls)]
            if len(sub) == 0:
                continue
            est, blo, bhi, k, n, g = cluster_boot_ci(sub, ncol, dcol)
            wlo, whi = wilson_ci(k, n)
            ww = whi - wlo
            bw = bhi - blo
            ratio_txt = f"{bw / ww:.2f}×" if ww > 0.05 else "—"
            L.append(f"| {step} | {name} | `{sname}` | {g} | {k}/{n} ({est:.1f}%) | **[{blo:.1f}–{bhi:.1f}%]** | [{wlo:.1f}–{whi:.1f}%] | {ratio_txt} |")

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"Wrote {OUT_PATH} ({len(L)} lines).")


if __name__ == "__main__":
    main()
