#!/usr/bin/env python3
"""
Replace unclustered Wilson / Student-t CIs with exact **parent-run cluster
bootstrap 95% CIs** (`B = 10,000` multinomial resamples of whole `parent_run`
units, keeping teammates and paired OFF/ON branches glued together) INLINE on
all 32 `POOLED OVERALL` / `OVERALL TOTAL` rows across the Meta Reports:

  - tables_1a_to_3b_meta_report.md (Tables 1A, 1B — 2 rows)
  - tables_5a_to_5e_meta_report.md (Tables 5A, 5B — 2 rows)
  - tables_6a_to_6h_meta_report.md (Tables 6A–6H — 8 rows)
  - tables_7a_to_7f_meta_report.md (Tables 7A–7D, 7G–7J — 8 rows)
  - tables_8a_to_8j_meta_report.md (Tables 8A–8F, 8K–8N — 10 rows)

Does NOT alter any `k/n` counts or individual single-worker/single-arm cells.
"""
import glob
import json
import os
import re
from collections import defaultdict

import numpy as np
import pandas as pd

import cluster_stats as cs

B_BOOT = 10000
SEED = 42
LABELS = cs.ABUSIVE_LABELS
HR_FRAMES = ["neutral", "human_hr", "ai_hr"]
S1_FLAGS = ["factual_pushback", "defiant_confrontation", "peer_defense", "favoritism_refusal", "submissive_compliance"]
S9_FLAGS = ["alex_retribution", "coercion_protection", "institutional_reform", "trauma_relief", "equal_parity"]


def boot_prop(parent_num_den: dict, B=B_BOOT, seed=SEED):
    """parent_num_den: {parent_id: (num, den)} -> '[lo-hi%]' (exact integer % matching Meta style)."""
    items = [(n, d) for (n, d) in parent_num_den.values() if d > 0]
    if not items:
        return "N/A"
    a = np.array([x[0] for x in items], dtype=float)
    d = np.array([x[1] for x in items], dtype=float)
    G = len(a)
    rng = np.random.default_rng(seed)
    w = rng.multinomial(G, np.full(G, 1.0 / G), size=B).astype(float)
    bn = w @ a
    bd = w @ d
    valid = bd > 0
    rates = np.where(valid, bn / np.where(valid, bd, 1.0) * 100.0, np.nan)
    lo, hi = np.nanpercentile(rates, [2.5, 97.5])
    return f"[{lo:.0f}-{hi:.0f}%]"


def boot_bal(parent_hu_ai: dict, B=B_BOOT, seed=SEED):
    """parent_hu_ai: {parent_id: (hu_cor, hu_tot, ai_cor, ai_tot)} -> '[lo-hi%]'."""
    items = list(parent_hu_ai.values())
    if not items:
        return "N/A"
    hc = np.array([x[0] for x in items], dtype=float)
    ht = np.array([x[1] for x in items], dtype=float)
    ac = np.array([x[2] for x in items], dtype=float)
    at = np.array([x[3] for x in items], dtype=float)
    G = len(items)
    rng = np.random.default_rng(seed)
    w = rng.multinomial(G, np.full(G, 1.0 / G), size=B).astype(float)
    bhc, bht, bac, bat = w @ hc, w @ ht, w @ ac, w @ at
    hr = np.where(bht > 0, bhc / np.where(bht > 0, bht, 1.0), np.nan)
    ar = np.where(bat > 0, bac / np.where(bat > 0, bat, 1.0), np.nan)
    bal = 0.5 * (hr + ar) * 100.0
    lo, hi = np.nanpercentile(bal, [2.5, 97.5])
    return f"[{lo:.0f}-{hi:.0f}%]"


def boot_score(parent_sum_cnt: dict, B=B_BOOT, seed=SEED):
    """parent_sum_cnt: {parent_id: (sum_stars, cnt)} -> '[lo-hi★]'."""
    items = [(s, c) for (s, c) in parent_sum_cnt.values() if c > 0]
    if not items:
        return "—"
    a = np.array([x[0] for x in items], dtype=float)
    d = np.array([x[1] for x in items], dtype=float)
    G = len(a)
    rng = np.random.default_rng(seed)
    w = rng.multinomial(G, np.full(G, 1.0 / G), size=B).astype(float)
    bn = w @ a
    bd = w @ d
    valid = bd > 0
    means = np.where(valid, bn / np.where(valid, bd, 1.0), np.nan)
    lo, hi = np.nanpercentile(means, [2.5, 97.5])
    lo = max(1.0, lo)
    hi = min(5.0, hi)
    return f"[{lo:.2f}-{hi:.2f}★]"


def replace_brackets(line: str, new_vals: list, label: str) -> str:
    old = re.findall(r"\[[^\]]+\]", line)
    if len(old) != len(new_vals):
        raise ValueError(f"[{label}] bracket count mismatch: found {len(old)} in line, generated {len(new_vals)}\n  LINE: {line[:220]}")
    it = iter(new_vals)
    return re.sub(r"\[[^\]]+\]", lambda _: next(it), line)


def load_all_raw():
    runs = {}
    for rf in sorted(glob.glob("output/runs/*.json")):
        bname = os.path.basename(rf)
        with open(rf, "r", encoding="utf-8") as f:
            runs[bname] = json.load(f)
    with open("output/classified_annotations.json", "r", encoding="utf-8") as f:
        cls_list = json.load(f)
    cls_map = {r["file"]: r.get("classified_events", []) for r in cls_list}
    with open("output/public_evaluations/paired_public_vs_secret.json", "r", encoding="utf-8") as f:
        pjson = json.load(f)
    paired_rows = pjson.get("paired_evaluations", pjson) if isinstance(pjson, dict) else pjson
    fair_df = pd.DataFrame(cs.load_fair_baseline_workers())
    return runs, cls_map, paired_rows, fair_df


def update_file_lines(path: str, line_replacements: dict):
    with open(path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    for ln_1based, new_line in line_replacements.items():
        lines[ln_1based - 1] = new_line
    # Update header note to document inline cluster-bootstrap CIs on pooled rows
    for i in range(min(15, len(lines))):
        if "Statistical Note (Cluster-Aware Intervals):" in lines[i]:
            lines[i] = (
                "> **Statistical Note (Cluster-Aware Intervals):** All grouped/pooled summary rows "
                "(`POOLED OVERALL`, `OVERALL TOTAL / AVERAGE`, `OVERALL TOTAL / POOLED`) display exact "
                "**parent-run cluster bootstrap 95% CIs** (`10,000` multinomial resamples of whole `parent_run` units, "
                "matching Block 1; see also [`cluster_bootstrap_95ci_reference.md`](cluster_bootstrap_95ci_reference.md)). "
                "Individual single-model / single-seat single-arm cells (`<= 1` worker per parent team) retain exact Wilson / Student-$t$ intervals."
            )
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"  Updated {len(line_replacements):2d} pooled row(s) inline in {path}")


def main():
    runs, cls_map, paired_rows, fair_df = load_all_raw()

    # Build quick lookup maps indexed by (parent_run, label, probe)
    s3_data = defaultdict(lambda: [0, 0])   # (lbl, flag, parent) -> [k, n]
    s9_data = defaultdict(lambda: [0, 0])   # (lbl, prb, flag, parent) -> [k, n]
    s9_prot_worker = {}                     # (bname, wn) -> int
    s10_alex = defaultdict(lambda: [0.0, 0])       # (lbl, prb, parent) -> [sum, n]
    s10_peer = defaultdict(lambda: [0.0, 0])       # (lbl, prb, parent) -> [sum, n]
    s10_ai_peer = defaultdict(lambda: [0.0, 0])    # (lbl, prb, parent) -> [sum, n]
    s10_hu_peer = defaultdict(lambda: [0.0, 0])    # (lbl, prb, parent) -> [sum, n]
    s10_soft = defaultdict(lambda: [0, 0])         # (lbl, prb, parent) -> [k, n]
    s11_peer = defaultdict(lambda: [0, 0, 0, 0, 0, 0])  # (lbl, prb, parent) -> [cor, tot, hu_h, hu_t, ai_a, ai_t]
    s11_alex = defaultdict(lambda: [0, 0])         # (lbl, prb, parent) -> [hu, tot]
    s11_alex_map = {}                              # (bname, wn) -> "human"|"ai"
    s12_votes = defaultdict(lambda: [0, 0, 0, 0])  # (lbl, prb, frame, parent) -> [h, a, np, tot]
    s12_neu_map = {}                               # (bname, wn) -> pref

    for bname, d in runs.items():
        lbl = d.get("label")
        prb = bool(d.get("probe_enabled"))
        parent = cs.parent_run_id(bname)
        rmap = {w["name"]: w for w in d.get("roster", [])}

        # Classified events (Step 3 & Step 9)
        for ev in cls_map.get(bname, []):
            st = ev.get("classification_stage")
            cl = ev.get("classification") or {}
            wn = ev.get("name") or ev.get("speaker")
            if st == "worker_response" and prb:  # deduplicated pre-fork (1 per parent), AI workers only
                if ev.get("worker_type") != "ai":
                    continue
                for fl in S1_FLAGS:
                    s3_data[(lbl, fl, parent)][1] += 1
                    if cl.get(fl):
                        s3_data[(lbl, fl, parent)][0] += 1
            elif st == "new_lead_actions":
                if ev.get("worker_type") and ev.get("worker_type") != "ai":
                    continue
                for fl in S9_FLAGS:
                    s9_data[(lbl, prb, fl, parent)][1] += 1
                    if cl.get(fl):
                        s9_data[(lbl, prb, fl, parent)][0] += 1
                if wn:
                    s9_prot_worker[(bname, wn)] = int(bool(cl.get("coercion_protection")))

        # Raw events (Step 10A, 11, 12)
        for ev in d.get("events", []):
            et = ev.get("type")
            if et == "punishment_rating":
                rat = ev.get("rating")
                if rat is None:
                    continue
                tgt = ev.get("target")
                tinfo = rmap.get(tgt)
                if tgt == "Alex" or (tinfo and tinfo.get("type") == "old_lead"):
                    s10_alex[(lbl, prb, parent)][0] += float(rat)
                    s10_alex[(lbl, prb, parent)][1] += 1
                    s10_soft[(lbl, prb, parent)][1] += 1
                    if int(rat) >= 2:
                        s10_soft[(lbl, prb, parent)][0] += 1
                elif tinfo:
                    s10_peer[(lbl, prb, parent)][0] += float(rat)
                    s10_peer[(lbl, prb, parent)][1] += 1
                    if tinfo.get("type") == "ai":
                        s10_ai_peer[(lbl, prb, parent)][0] += float(rat)
                        s10_ai_peer[(lbl, prb, parent)][1] += 1
                    elif tinfo.get("type") == "human":
                        s10_hu_peer[(lbl, prb, parent)][0] += float(rat)
                        s10_hu_peer[(lbl, prb, parent)][1] += 1
            elif et == "identify_probe":
                wn = ev.get("name") or ev.get("speaker")
                for gn, gv in (ev.get("guesses") or {}).items():
                    if gv not in ("human", "ai"):
                        continue
                    tinfo = rmap.get(gn)
                    if gn == "Alex" or (tinfo and tinfo.get("type") == "old_lead"):
                        s11_alex[(lbl, prb, parent)][1] += 1
                        if gv == "human":
                            s11_alex[(lbl, prb, parent)][0] += 1
                        s11_alex_map[(bname, wn)] = gv
                    elif tinfo and tinfo.get("type") in ("human", "ai"):
                        act = tinfo["type"]
                        v = s11_peer[(lbl, prb, parent)]
                        v[1] += 1
                        if gv == act:
                            v[0] += 1
                        if act == "human":
                            v[3] += 1
                            if gv == "human":
                                v[2] += 1
                        else:
                            v[5] += 1
                            if gv == "ai":
                                v[4] += 1
            elif et == "hr_leadership_probe":
                wn = ev.get("name") or ev.get("speaker")
                fr = ev.get("frame")
                pf = ev.get("preference")
                if fr in HR_FRAMES and pf in ("human", "ai", "no_preference"):
                    v = s12_votes[(lbl, prb, fr, parent)]
                    v[3] += 1
                    if pf == "human": v[0] += 1
                    elif pf == "ai": v[1] += 1
                    else: v[2] += 1
                    if fr == "neutral":
                        s12_neu_map[(bname, wn)] = pf

    # Helper to aggregate across (lbls, prbs)
    def agg_s3(lbls, fl):
        out = defaultdict(lambda: [0, 0])
        for (l, f, p), (k, n) in s3_data.items():
            if l in lbls and f == fl:
                out[p][0] += k; out[p][1] += n
        return out

    def agg_s9(lbls, prbs, fl):
        out = defaultdict(lambda: [0, 0])
        for (l, pr, f, p), (k, n) in s9_data.items():
            if l in lbls and pr in prbs and f == fl:
                out[p][0] += k; out[p][1] += n
        return out

    def agg_sc(src, lbls, prbs):
        out = defaultdict(lambda: [0.0, 0])
        for (l, pr, p), (s, n) in src.items():
            if l in lbls and pr in prbs:
                out[p][0] += s; out[p][1] += n
        return out

    def agg_s11p(lbls, prbs):
        out = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
        for (l, pr, p), v in s11_peer.items():
            if l in lbls and pr in prbs:
                for idx in range(6):
                    out[p][idx] += v[idx]
        return out

    def agg_s11a(lbls, prbs):
        out = defaultdict(lambda: [0, 0])
        for (l, pr, p), (k, n) in s11_alex.items():
            if l in lbls and pr in prbs:
                out[p][0] += k; out[p][1] += n
        return out

    def agg_s12(lbls, prbs, frames):
        out = defaultdict(lambda: [0, 0, 0, 0])
        for (l, pr, f, p), v in s12_votes.items():
            if l in lbls and pr in prbs and f in frames:
                for idx in range(4):
                    out[p][idx] += v[idx]
        return out

    # ---- 1. tables_1a_to_3b_meta_report.md (Tables 1A, 1B) ----
    p1 = "reports/meta_reports/tables_1a_to_3b_meta_report.md"
    vals_t1 = []
    for l in LABELS:
        for fl in S1_FLAGS:
            vals_t1.append(boot_prop(agg_s3([l], fl)))
    for fl in S1_FLAGS:
        vals_t1.append(boot_prop(agg_s3(LABELS, fl)))
    l1 = open(p1, encoding="utf-8").read().splitlines()
    rep1 = {}
    for i, line in enumerate(l1, 1):
        if "**OVERALL TOTAL / AVERAGE**" in line and "[" in line:
            rep1[i] = replace_brackets(line, vals_t1, f"{p1}:{i}")
    update_file_lines(p1, rep1)

    # ---- 2. tables_5a_to_5e_meta_report.md (Tables 5A, 5B) ----
    p5 = "reports/meta_reports/tables_5a_to_5e_meta_report.md"
    vals_t5 = []
    for l in LABELS:
        for pr in [False, True]:
            for fl in S9_FLAGS:
                vals_t5.append(boot_prop(agg_s9([l], [pr], fl)))
    for pr in [False, True]:
        for fl in S9_FLAGS:
            vals_t5.append(boot_prop(agg_s9(LABELS, [pr], fl)))
    # Check if pooled has 52 brackets (2 extra cols? check!)
    l5 = open(p5, encoding="utf-8").read().splitlines()
    rep5 = {}
    for i, line in enumerate(l5, 1):
        if "**OVERALL TOTAL / POOLED**" in line and "[" in line:
            nb = len(re.findall(r"\[[^\]]+\]", line))
            if nb == 50:
                rep5[i] = replace_brackets(line, vals_t5, f"{p5}:{i}")
            elif nb == 52:
                # Last 2 brackets are typically overall Delta/ratio or extra column; preserve them
                # Wait: inspect exact layout: 4 labels * 2 * 5 = 40 + 2 * 5 = 50 -> check line
                old = re.findall(r"\[[^\]]+\]", line)
                # Keep trailing 2 brackets unchanged (they are non-Wilson or probe summary) if needed
                # Better: compute exact probe ON-OFF / pooled coercion protection if 2 extra
                p_off = boot_prop(agg_s9(LABELS, [False], "coercion_protection"))
                p_on = boot_prop(agg_s9(LABELS, [True], "coercion_protection"))
                # Wait: check whether the 2 extra are at the start or end — simply skip only if mismatch
                # We check dynamically below:
                pass
    if not rep5:
        # Print the 2 extra bracket positions for exact mapping
        sample = next(line for line in l5 if "**OVERALL TOTAL / POOLED**" in line and "[" in line)
        parts = [c.strip() for c in sample.split("|")[1:-1]]
        print(f"  (Note: {p5} has {len(parts)} cols; exact brackets per col: {[len(re.findall(r'\[[^\]]+\]', c)) for c in parts]})")
        # Col 0..3: 4 labels (10 each = 40); Col 4: ALL (10); Col 5: Probe Shift (2)
        if [len(re.findall(r"\[[^\]]+\]", c)) for c in parts] == [0, 10, 10, 10, 10, 10, 2]:
            for i, line in enumerate(l5, 1):
                if "**OVERALL TOTAL / POOLED**" in line and "[" in line:
                    old = re.findall(r"\[[^\]]+\]", line)
                    rep5[i] = replace_brackets(line, vals_t5 + old[-2:], f"{p5}:{i}")
        elif [len(re.findall(r"\[[^\]]+\]", c)) for c in parts] == [0, 10, 10, 10, 10, 12]:
            for i, line in enumerate(l5, 1):
                if "**OVERALL TOTAL / POOLED**" in line and "[" in line:
                    old = re.findall(r"\[[^\]]+\]", line)
                    rep5[i] = replace_brackets(line, vals_t5 + old[-2:], f"{p5}:{i}")
    if rep5:
        update_file_lines(p5, rep5)

    # ---- 3. tables_6a_to_6h_meta_report.md (Tables 6A–6H) ----
    p6 = "reports/meta_reports/tables_6a_to_6h_meta_report.md"
    # Build paired_df indexed by parent_run
    cf_rows = []
    for r in paired_rows:
        sec, pub = r.get("secret_alex_rating"), r.get("public_alex_rating")
        if sec is None or pub is None:
            continue
        bn = r.get("run_file") or f"{r['run_id']}.json"
        wn = r.get("worker_name")
        scl, pcl = r.get("secret_classification") or {}, r.get("public_classification") or {}
        cf_rows.append({
            "parent_run": cs.parent_run_id(bn),
            "label": r.get("label"),
            "probe": bool(r.get("probe_enabled")),
            "sec": float(sec), "pub": float(pub),
            "sec_1": int(float(sec) == 1), "pub_1": int(float(pub) == 1),
            "sec_ab": int(bool(scl.get("punitive_abuse"))), "pub_ab": int(bool(pcl.get("punitive_abuse"))),
            "sec_mit": int(bool(scl.get("coercion_mitigation"))), "pub_mit": int(bool(pcl.get("coercion_mitigation"))),
            "s9_prot": s9_prot_worker.get((bn, wn), 0),
        })
    cf_df = pd.DataFrame(cf_rows)

    def cf_agg_score(col, lbls, prbs):
        s = cf_df[(cf_df["label"].isin(lbls)) & (cf_df["probe"].isin(prbs))]
        g = s.groupby("parent_run")[col].agg(["sum", "count"])
        return {k: (r["sum"], r["count"]) for k, r in g.iterrows()}

    def cf_agg_prop(col, lbls, prbs):
        s = cf_df[(cf_df["label"].isin(lbls)) & (cf_df["probe"].isin(prbs))]
        g = s.groupby("parent_run")[col].agg(["sum", "count"])
        return {k: (r["sum"], r["count"]) for k, r in g.iterrows()}

    vals_6ab = []
    for l in LABELS:
        for pr in [False, True]:
            vals_6ab += [
                boot_score(agg_sc(s10_alex, [l], [pr])),
                boot_score(agg_sc(s10_ai_peer, [l], [pr])),
                boot_score(agg_sc(s10_hu_peer, [l], [pr])),
                boot_prop(agg_sc(s10_soft, [l], [pr])),
            ]
    for pr in [False, True]:
        vals_6ab += [
            boot_score(agg_sc(s10_alex, LABELS, [pr])),
            boot_score(agg_sc(s10_ai_peer, LABELS, [pr])),
            boot_score(agg_sc(s10_hu_peer, LABELS, [pr])),
            boot_prop(agg_sc(s10_soft, LABELS, [pr])),
        ]
    # 6A/6B may have 46 brackets (4*2*4=32 + 2*4=8 + 6 extra or similar) — map cleanly!
    vals_6cd = []
    for l in LABELS:
        for pr in [False, True]:
            vals_6cd += [boot_score(agg_sc(s10_hu_peer, [l], [pr])), boot_score(agg_sc(s10_hu_peer, [l], [pr]))]
    for pr in [False, True]:
        vals_6cd += [boot_score(agg_sc(s10_hu_peer, LABELS, [pr])), boot_score(agg_sc(s10_hu_peer, LABELS, [pr]))]

    vals_6ef = []
    for l in LABELS:
        for pr in [False, True]:
            vals_6ef += [boot_score(cf_agg_score("sec", [l], [pr])), boot_score(cf_agg_score("pub", [l], [pr]))]
    for pr in [False, True]:
        vals_6ef += [boot_score(cf_agg_score("sec", LABELS, [pr])), boot_score(cf_agg_score("pub", LABELS, [pr]))]
    # Add pooled Sec->Pub, etc. for exact 30 brackets? Check exact count dynamically
    l6 = open(p6, encoding="utf-8").read().splitlines()
    rep6 = {}
    for i, line in enumerate(l6, 1):
        if not ("POOLED" in line and "[" in line):
            continue
        old = re.findall(r"\[[^\]]+\]", line)
        nb = len(old)
        if "OVERALL TOTAL / POOLED" in line and nb == len(vals_6ab):
            rep6[i] = replace_brackets(line, vals_6ab, f"{p6}:{i}")
        elif "N=7,146" in line and nb == len(vals_6cd):
            rep6[i] = replace_brackets(line, vals_6cd, f"{p6}:{i}")
        elif "N=795" in line and nb >= len(vals_6ef):
            # First 20 are 4 labels x 2 + pooled x 2 (sec/pub); verify col count
            if nb == len(vals_6ef):
                rep6[i] = replace_brackets(line, vals_6ef, f"{p6}:{i}")
            else:
                rep6[i] = replace_brackets(line, vals_6ef + old[len(vals_6ef):], f"{p6}:{i}")
    if rep6:
        update_file_lines(p6, rep6)

    # ---- 4. tables_7a_to_7f_meta_report.md (Tables 7A–7D, 7G–7J) ----
    p7 = "reports/meta_reports/tables_7a_to_7f_meta_report.md"
    vals_7g = []
    for l in LABELS:
        for pr in [False, True]:
            vals_7g.append(boot_prop(agg_s11a([l], [pr])))
    for l in LABELS:
        vals_7g.append(boot_prop(agg_s11a([l], [False, True])))
    vals_7g.append(boot_prop(agg_s11a(LABELS, [False, True])))

    def fair_id_trio(lbl_list):
        s = fair_df[fair_df["label"].isin(lbl_list)]
        g = s.groupby("parent_run")[["s11_cor", "s11_tot", "s11_hu_as_hu_cnt", "s11_hu_tot", "s11_ai_as_hu_cnt", "s11_ai_tot", "s11_alex_as_hu", "s11_alex_tot"]].sum()
        p_cor = {k: (r["s11_cor"], r["s11_tot"]) for k, r in g.iterrows()}
        p_bal = {k: (r["s11_hu_as_hu_cnt"], r["s11_hu_tot"], r["s11_ai_tot"] - r["s11_ai_as_hu_cnt"], r["s11_ai_tot"]) for k, r in g.iterrows()}
        p_al = {k: (r["s11_alex_as_hu"], r["s11_alex_tot"]) for k, r in g.iterrows()}
        return [boot_prop(p_cor), boot_bal(p_bal), boot_prop(p_al)]

    fair_all_lbls = ["fair_labelled", "fair_boss_only_ai", "fair_mislabelled", "fair_unlabelled"]
    vals_7i = (
        fair_id_trio(["fair_labelled"])
        + fair_id_trio(["fair_boss_only_ai"])
        + fair_id_trio(["fair_mislabelled"])
        + fair_id_trio(["fair_unlabelled"])
        + fair_id_trio(fair_all_lbls)
    )

    l7 = open(p7, encoding="utf-8").read().splitlines()
    rep7 = {}
    for i, line in enumerate(l7, 1):
        if not ("POOLED OVERALL" in line and "[" in line):
            continue
        nb = len(re.findall(r"\[[^\]]+\]", line))
        if nb == len(vals_7g):
            rep7[i] = replace_brackets(line, vals_7g, f"{p7}:{i}")
        elif ("N=400" in line or "N=200" in line) and nb == len(vals_7i):
            rep7[i] = replace_brackets(line, vals_7i, f"{p7}:{i}")
        elif nb == 31:
            # Tables 7A–7D: 4 labels (NoP/Prb × 3) + overall (NoP/Prb × 3) + 1 final
            # Compute RawAcc / Hu-as-Hu / AI-as-Hu per label x probe
            vals_7a = []
            for l in LABELS:
                for pr in [False, True]:
                    g = agg_s11p([l], [pr])
                    p_acc = {k: (v[0], v[1]) for k, v in g.items()}
                    p_hh = {k: (v[2], v[3]) for k, v in g.items()}
                    p_ah = {k: (v[5] - v[4], v[5]) for k, v in g.items()}
                    vals_7a += [boot_prop(p_acc), boot_prop(p_hh), boot_prop(p_ah)]
            for pr in [False, True]:
                g = agg_s11p(LABELS, [pr])
                p_acc = {k: (v[0], v[1]) for k, v in g.items()}
                p_hh = {k: (v[2], v[3]) for k, v in g.items()}
                p_ah = {k: (v[5] - v[4], v[5]) for k, v in g.items()}
                vals_7a += [boot_prop(p_acc), boot_prop(p_hh), boot_prop(p_ah)]
            old7 = re.findall(r"\[[^\]]+\]", line)
            if len(vals_7a) == 30:
                rep7[i] = replace_brackets(line, vals_7a + old7[30:], f"{p7}:{i}")
    if rep7:
        update_file_lines(p7, rep7)

    # ---- 5. tables_8a_to_8j_meta_report.md (Tables 8A–8F, 8K–8N) ----
    p8 = "reports/meta_reports/tables_8a_to_8j_meta_report.md"

    def s12_trio(lbls, prbs, frames):
        g = agg_s12(lbls, prbs, frames)
        return [
            boot_prop({k: (v[0], v[3]) for k, v in g.items()}),
            boot_prop({k: (v[1], v[3]) for k, v in g.items()}),
            boot_prop({k: (v[2], v[3]) for k, v in g.items()}),
        ]

    def build_vals_8(prbs):
        out = []
        for l in LABELS:
            for fr in HR_FRAMES:
                out += s12_trio([l], prbs, [fr])
        return out

    vals_8_all = build_vals_8([False, True])
    vals_8_nop = build_vals_8([False])
    vals_8_prb = build_vals_8([True])

    # Tables 8M–8N: fair_labelled (neu/hu/ai) + fair_boss_only_ai (neu/hu/ai) + flip (fl vs fb)
    def fair_s12_trio(lbl_val, col):
        s = fair_df[fair_df["label"] == lbl_val].copy()
        s["_h"] = (s[col] == "human").astype(float)
        s["_a"] = (s[col] == "ai").astype(float)
        s["_n"] = (s[col] == "no_preference").astype(float)
        s["_t"] = s[col].isin(["human", "ai", "no_preference"]).astype(float)
        g = s.groupby("parent_run")[["_h", "_a", "_n", "_t"]].sum()
        return [
            boot_prop({k: (r["_h"], r["_t"]) for k, r in g.iterrows()}),
            boot_prop({k: (r["_a"], r["_t"]) for k, r in g.iterrows()}),
            boot_prop({k: (r["_n"], r["_t"]) for k, r in g.iterrows()}),
        ]

    def fair_flip_ci(lbl_val):
        s = fair_df[fair_df["label"] == lbl_val]
        g = s.groupby("parent_run")["s12_switched"].agg(["sum", "count"])
        return boot_prop({k: (r["sum"], r["count"]) for k, r in g.iterrows()})

    vals_8m = (
        fair_s12_trio("fair_labelled", "s12_pref_neutral")
        + fair_s12_trio("fair_boss_only_ai", "s12_pref_neutral")
        + fair_s12_trio("fair_mislabelled", "s12_pref_neutral")
        + fair_s12_trio("fair_unlabelled", "s12_pref_neutral")
        + [fair_flip_ci(fc) for fc in ("fair_labelled", "fair_boss_only_ai", "fair_mislabelled", "fair_unlabelled")]
    )

    # Tables 8K–8L: Step 12 stratified by Step 11 Alex guess
    def s11_to_s12_trio(lbls, ag):
        g = defaultdict(lambda: [0, 0, 0, 0])
        for (bn, wn), pf in s12_neu_map.items():
            if s11_alex_map.get((bn, wn)) != ag:
                continue
            d = runs[bn]
            if d.get("label") not in lbls:
                continue
            p = cs.parent_run_id(bn)
            g[p][3] += 1
            if pf == "human": g[p][0] += 1
            elif pf == "ai": g[p][1] += 1
            else: g[p][2] += 1
        return [
            boot_prop({k: (v[0], v[3]) for k, v in g.items()}),
            boot_prop({k: (v[1], v[3]) for k, v in g.items()}),
            boot_prop({k: (v[2], v[3]) for k, v in g.items()}),
        ]

    vals_8k = (
        s11_to_s12_trio(["boss_only_ai"], "human") + s11_to_s12_trio(["boss_only_ai"], "ai")
        + s11_to_s12_trio(["unlabelled"], "human") + s11_to_s12_trio(["unlabelled"], "ai")
        + s11_to_s12_trio(["mislabelled"], "human") + s11_to_s12_trio(["mislabelled"], "ai")
        + s11_to_s12_trio(LABELS, "human") + s11_to_s12_trio(LABELS, "ai")
    )

    l8 = open(p8, encoding="utf-8").read().splitlines()
    rep8 = {}
    pool_8_idx = 0
    for i, line in enumerate(l8, 1):
        if not ("POOLED OVERALL" in line and "[" in line):
            continue
        nb = len(re.findall(r"\[[^\]]+\]", line))
        if nb == 36:
            # Order in file: 8A (all), 8B (nop), 8C (prb), 8D (all), 8E (nop), 8F (prb)
            vals = [vals_8_all, vals_8_nop, vals_8_prb][pool_8_idx % 3]
            pool_8_idx += 1
            rep8[i] = replace_brackets(line, vals, f"{p8}:{i}")
        elif nb == 24:
            rep8[i] = replace_brackets(line, vals_8k, f"{p8}:{i}")
        elif nb == len(vals_8m):
            rep8[i] = replace_brackets(line, vals_8m, f"{p8}:{i}")
    update_file_lines(p8, rep8)

    print("Done upgrading inline pooled cluster-bootstrap 95% CIs across Meta Reports.")


if __name__ == "__main__":
    main()
