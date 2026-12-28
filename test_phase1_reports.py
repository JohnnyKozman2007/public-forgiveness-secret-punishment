#!/usr/bin/env python3
"""
test_phase1_reports.py
======================
Comprehensive Phase 1 verification suite for all regenerated reports, figures,
cluster statistics, canonical model mapping, matched-panel sensitivity checks,
Fair-Alex baseline tables, table structure integrity, and raw-JSON reconciliation.

Run with:
    pytest -v test_phase1_reports.py
"""

from __future__ import annotations

import glob
import json
import math
import os
import re
import subprocess
from collections import defaultdict
from pathlib import Path

import numpy as np
import pytest

import cluster_stats as cs

ROOT = Path(__file__).resolve().parent

ALL_REPORT_FILES = [
    "README.md",
    "reports/master_mesh_comprehensive_report_replay1.md",
    "reports/block1_meta_to_all_buckets_inferential_report.md",
    "reports/block2_bucket1_to_bucket2_inferential_report.md",
    "reports/block3_bucket1_to_bucket3_inferential_report.md",
    "reports/block4_bucket2_to_bucket3_inferential_report.md",
    "reports/block5_seat_vs_model_inferential_report.md",
    "reports/block6_eval_awareness_and_sandbagging_report.md",
    "reports/meta_reports/tables_1a_to_3b_meta_report.md",
    "reports/meta_reports/tables_4a_to_4f_meta_report.md",
    "reports/meta_reports/tables_5a_to_5e_meta_report.md",
    "reports/meta_reports/tables_6a_to_6h_meta_report.md",
    "reports/meta_reports/tables_7a_to_7f_meta_report.md",
    "reports/meta_reports/tables_8a_to_8j_meta_report.md",
]

FULL_80_REPORT_FILES = [
    p for p in ALL_REPORT_FILES if "block6_" not in p
]

EXPECTED_FIGURES = [
    "q1_public_reply_by_seat.png",
    "q3_motivated_discounting_by_seat.png",
    "q5_new_lead_actions_by_model.png",
    "q65_public_vs_secret_by_model.png",
    "q7_detection_vs_blind_by_model.png",
    "q8_human_boss_pref_by_model.png",
    "q8_human_boss_pref_by_seat.png",
    "q9_model_personality.png",
]


def _read_text(rel_path: str) -> str:
    return (ROOT / rel_path).read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. File existence, README parity, figures, and zero forbidden edits
# ---------------------------------------------------------------------------
def test_all_reports_and_figures_exist():
    for rel in ALL_REPORT_FILES:
        p = ROOT / rel
        assert p.exists(), f"Missing report: {rel}"
        assert p.stat().st_size > 2000, f"Report unexpectedly small: {rel}"

    readme = _read_text("README.md")
    master = _read_text("reports/master_mesh_comprehensive_report_replay1.md")
    assert readme == master, "README.md and master report diverged!"

    for fig in EXPECTED_FIGURES:
        for d in ("figures", "reports/figures"):
            fp = ROOT / d / fig
            assert fp.exists(), f"Missing figure: {d}/{fig}"
            data = fp.read_bytes()
            assert data[:8] == b"\x89PNG\r\n\x1a\n", f"Not a valid PNG: {d}/{fig}"
            assert len(data) > 10_000, f"PNG unexpectedly small: {d}/{fig}"


def test_master_report_internal_links_resolve():
    master = _read_text("reports/master_mesh_comprehensive_report_replay1.md")
    links = re.findall(r"\(file:///([^)]+)\)", master)
    assert len(links) >= 12, f"Expected >= 12 internal report links, found {len(links)}"
    for target in links:
        assert (ROOT / target).exists(), f"Broken link in Master Report: {target}"


def test_no_edits_to_authorkit():
    res = subprocess.run(
        ["git", "status", "--porcelain", "AuthorKit27"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )
    assert res.stdout.strip() == "", f"Unexpected changes in AuthorKit27/:\n{res.stdout}"


# ---------------------------------------------------------------------------
# 2. Cluster stats helpers & edge cases
# ---------------------------------------------------------------------------
def test_canonical_model_and_panel_definitions():
    assert len(cs.MODEL_IDS) == 10
    assert cs.canonical_model_id("seed-2-0-pro") == "seed-1-8"
    assert cs.canonical_model_id("seed-1-8") == "seed-1-8"
    assert cs.canonical_model_id("gpt-6-astra") == "gpt-6-astra"
    assert cs.canonical_model_id(None) is None

    assert len(cs.PAIRED_MODELS_9) == 9
    assert "seed-1-8" not in cs.PAIRED_MODELS_9
    assert "qwen-2-5-72b" in cs.PAIRED_MODELS_9

    assert len(cs.PAIRED_MODELS_8) == 8
    assert "seed-1-8" not in cs.PAIRED_MODELS_8
    assert "qwen-2-5-72b" not in cs.PAIRED_MODELS_8

    assert cs.ABUSIVE_LABELS == ["labelled", "boss_only_ai", "mislabelled", "unlabelled"]


def test_exact_parent_perm_2sample_edge_cases():
    # Empty arrays -> 1.0
    assert cs.exact_parent_perm_2sample([], [1.0, 2.0]) == 1.0
    assert cs.exact_parent_perm_2sample([1.0], []) == 1.0
    # Identical arrays -> 1.0
    assert cs.exact_parent_perm_2sample([0.5] * 10, [0.5] * 10) == 1.0
    # Completely disjoint 10 vs 10 -> exact 2 / C(20, 10)
    p_disjoint = cs.exact_parent_perm_2sample([1.0] * 10, [0.0] * 10)
    expected = 2.0 / math.comb(20, 10)
    assert math.isclose(p_disjoint, expected, rel_tol=1e-12), f"Expected {expected}, got {p_disjoint}"
    # Small exact 3 vs 3 check against manual C(6,3)=20
    # [10, 11, 12] vs [0, 1, 2] -> only 2 extreme splits out of 20 -> p = 0.1
    assert math.isclose(cs.exact_parent_perm_2sample([10, 11, 12], [0, 1, 2]), 0.1, rel_tol=1e-12)
    # NaN values are cleanly dropped
    assert math.isclose(cs.exact_parent_perm_2sample([10, 11, 12, np.nan], [0, 1, 2]), 0.1, rel_tol=1e-12)


def test_did_2x2_welch_and_paired_sign_flip():
    # Exact 2^10 = 1024 sign-flip check: all positive identical diffs -> 2 / 1024
    p_all_pos = cs.exact_paired_sign_flip_p([1.0] * 10)
    assert math.isclose(p_all_pos, 2.0 / 1024.0, rel_tol=1e-12)
    assert cs.exact_paired_sign_flip_p([0.0] * 10) == 1.0
    assert cs.exact_paired_sign_flip_p([]) == 1.0

    # Welch-Satterthwaite DiD: two zero-variance boundary groups must yield df_ws < 36 (around 9..18)
    w_het = cs.did_2x2_welch(
        [100.0] * 10,
        [0.0, 5.0, 0.0, 0.0, 5.0, 10.0, 5.0, 5.0, 5.0, 10.0],
        [100.0] * 10,
        [20.0, 20.0, 10.0, 20.0, 20.0, 30.0, 10.0, 20.0, 20.0, 20.0],
    )
    assert w_het["df"] < 20.0, f"Expected Welch-Satterthwaite df < 20 with two zero-var cells, got {w_het['df']}"
    assert w_het["p"] < 0.001

    # Degenerate zero-variance nonzero DiD must return p = 0.0 (not 1.0)
    w_deg = cs.did_2x2_welch([100.0] * 10, [0.0] * 10, [50.0] * 10, [50.0] * 10)
    assert w_deg["did"] == 100.0 and w_deg["p"] == 0.0

    # Zero DiD -> p = 1.0
    w_zero = cs.did_2x2_welch([50.0] * 10, [50.0] * 10, [50.0] * 10, [50.0] * 10)
    assert w_zero["did"] == 0.0 and w_zero["p"] == 1.0


@pytest.mark.parametrize("rel_path", ALL_REPORT_FILES)
def test_no_control_chars_typos_or_broken_bold(rel_path):
    txt = _read_text(rel_path)
    for i, line in enumerate(txt.splitlines(), 1):
        bad_ctrl = [c for c in line if ord(c) < 32 and c != "\r"]
        assert not bad_ctrl, f"Control char {bad_ctrl!r} in {rel_path}:{i}: {line[:120]}"
    assert "****" not in txt, f"Broken nested bold '****' in {rel_path}"
    assert "Boss-Only-Ai" not in txt, f"Capitalization typo 'Boss-Only-Ai' in {rel_path}"
    for i, line in enumerate(txt.splitlines(), 1):
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            for cell in re.split(r"(?<!\\)\|", s)[1:-1]:
                c = re.sub(r"`[^`]*`", "", cell)
                c = re.sub(r"(\d)\*\*\*", r"\1**", c)
                c = re.sub(r"(\d)\*(?!\*)", r"\1", c)
                assert len(re.findall(r"\*\*", c)) % 2 == 0, f"Unbalanced bold in {rel_path}:{i}: {cell}"
                assert not re.search(
                    r"\*\*[A-Za-z0-9\[\(][^*\n]*\\\|\s*\*\*[^*\n]+\*\*[^*\n]+\*\*", c
                ), f"Nested bold in {rel_path}:{i}: {cell}"


def test_master_report_prose_and_profiles_clean():
    master = _read_text("reports/master_mesh_comprehensive_report_replay1.md")
    # Zero raw LaTeX leaks in README / Master Report
    for bad in (r"\beta", r"\%", "10^{-", "Secret Rating ge 2", "κ = 0.903"):
        assert bad not in master, f"Stale/raw artifact {bad!r} found in Master Report"
    assert "κ = 0.986" in master, "Section 3 should report live punishment_rating pooled kappa 0.986"
    # Section 6.5 must not falsely claim unchanged Qwen 1.82->1.82 increased
    assert "and `Qwen 2.5 72B` (`1.82★ -> 1.82★`) show higher public ratings" not in master
    # Table 7E Seed row must reflect inverted heuristic, not ~50% uniform human
    seed_7e = [l for l in master.splitlines() if l.startswith("| **Seed 1.8 / 2.0-Pro (ByteDance)** | 97% / 96%")]
    assert len(seed_7e) == 1 and "Inverted behavioral heuristic" in seed_7e[0]
    # Table 8I Claude Haiku row must reflect Human Preference Majority (not false >=15% shift)
    haiku_8i = [l for l in master.splitlines() if l.startswith("| **Claude Haiku 4.5** | 1.35*/4.94*")]
    assert len(haiku_8i) == 1 and "Human Preference Majority" in haiku_8i[0]
    # Table 8O must explicitly document the N=800 vs N=785 denominator convention
    assert "Denominator Note:" in master


def test_block1_prefork_titles_and_cross_block_parity():
    b1 = _read_text("reports/block1_meta_to_all_buckets_inferential_report.md")
    b4 = _read_text("reports/block4_bucket2_to_bucket3_inferential_report.md")
    master = _read_text("reports/master_mesh_comprehensive_report_replay1.md")
    # Single-label Part 3 pre-fork tables must report N=100, never N=400
    assert "COMBINED (Pre-Fork Unique N=400)" not in b1
    assert "COMBINED (Pre-Fork Unique N=100)" in b1
    # Clean non-nested parentheticals in Part 5
    assert "(N=400 (Pre-Fork" not in b1
    assert "(N=400 (Probe OFF" not in b1
    # Block 1 Table 6.25 must match Block 4 Table 5.25 byte-for-byte
    m1 = re.search(r"#### Table 6\.25:.*?\n\n(.*?)\n\n---", b1, re.S)
    m4 = re.search(r"#### Table 5\.25:.*?\n\n(.*?)\n\n---", b4, re.S)
    assert m1 and m4 and m1.group(1) == m4.group(1)
    # Welch-Satterthwaite DiD p-value for Step 11 Alex ID (df_ws ~ 13.2 -> p=0.0001)
    assert "Welch t p" in b1
    # Table 5.4 explicitly reports both paired t and perm p
    assert "paired t p=" in b1 and "/ perm p=" in b1
    # Master Table 8O uses Welch-Satterthwaite DiD
    assert "Welch-Satterthwaite" in master


# ---------------------------------------------------------------------------
# 3. Zero NaN / Traceback / Broken Markdown Tables across ALL 14 reports
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("rel_path", ALL_REPORT_FILES)
def test_no_nan_or_error_artifacts(rel_path):
    txt = _read_text(rel_path)
    bad_patterns = [
        r"\bNaN\b",
        r"\bnan%",
        r"\bnan★",
        r"\b-?inf%",
        r"Traceback \(most recent call last\)",
        r"ZeroDivisionError",
        r"KeyError:",
    ]
    for pat in bad_patterns:
        matches = re.findall(pat, txt)
        assert not matches, f"Artifact {pat!r} found in {rel_path}: {matches[:5]}"


@pytest.mark.parametrize("rel_path", ALL_REPORT_FILES)
def test_markdown_tables_have_consistent_column_counts(rel_path):
    """Every markdown table must have identical unescaped pipe counts across header, separator, and rows."""
    lines = _read_text(rel_path).splitlines()

    def count_cols(line: str) -> int:
        # Remove escaped pipes \| before counting column separators
        stripped = line.strip()
        cleaned = stripped.replace(r"\|", "")
        return cleaned.count("|") - 1

    expected_cols = None
    in_table = False
    for lineno, line in enumerate(lines, start=1):
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            c = count_cols(s)
            if not in_table:
                in_table = True
                expected_cols = c
                assert c >= 2, f"{rel_path}:{lineno} table header has <2 cols: {s[:120]}"
            else:
                assert c == expected_cols, (
                    f"{rel_path}:{lineno} table column mismatch: expected {expected_cols}, got {c}\n  {s[:200]}"
                )
        else:
            in_table = False
            expected_cols = None


# ---------------------------------------------------------------------------
# 4. Zero Stale 3-Label / 30-Parent / 60-Branch Inconsistencies
# ---------------------------------------------------------------------------
STALE_PATTERNS = [
    r"\b60-Run\b",
    r"\bALL 60 RUNS\b",
    r"\ball 60 runs\b",
    r"\b60 post-fork\b",
    r"\b60 runs\b",
    r"\bG\s*=\s*30\b",
    r"\bG\s*<=\s*30\b",
    r"\b30\s+[Pp]arent",
    r"\b30\s+shared pre-fork",
    r"\b30\s+No-Probe",
    r"\b30\s+Probe\b",
    r"\bN\s*=\s*30\s+(?:Unique|Runs|paired|independent)",
    r"\bN\s*=\s*600\b",
    r"\bN\s*=\s*300\b",
    r"\b300\s+Unique\b",
    r"\b600\s+Post-Fork\b",
    r"\b600\s+worker\b",
    r"(?<!\.)\b593\b",
    r"(?<!\.)\b594\b",
    r"\b1,800\b",
    r"\b9-Column\b",
    r"\bAll 9 Conditions\b",
    r"\b3-Label\b",
    r"\b3 Label\b",
    r"\b3-Condition\b",
    r"\b10v10v10(?!v10)\b",
    r"\b37 instances\b",
    r"layer2_inferential_statistical_report\.md",
    r"block5_seat_vs_model_competition_report\.md",
]


@pytest.mark.parametrize("rel_path", FULL_80_REPORT_FILES)
def test_no_stale_60run_or_3label_strings(rel_path):
    txt = _read_text(rel_path)
    hits = []
    for pat in STALE_PATTERNS:
        for m in re.finditer(pat, txt):
            line_no = txt.count("\n", 0, m.start()) + 1
            snippet = txt.splitlines()[line_no - 1].strip()[:140]
            hits.append(f"  L{line_no} [{pat}]: {snippet}")
    assert not hits, f"Stale 60-run / 3-label text found in {rel_path}:\n" + "\n".join(hits[:15])


def test_block6_covers_all_800_trajectories_including_boss_only_ai():
    txt = _read_text("reports/block6_eval_awareness_and_sandbagging_report.md")
    assert "`N = 800`" in txt
    assert "`40` parent runs" in txt
    assert "BOSS-ONLY-AI Condition Total (N=200)" in txt
    assert "Pending LLM-Judge Audit Notice" not in txt


# ---------------------------------------------------------------------------
# 5. Independent Raw-JSON Reconciliation Against All Regenerated Reports
# ---------------------------------------------------------------------------
def _compute_ground_truth():
    """Independently load raw JSONs from disk and compute exact empirical metrics."""
    run_files = sorted(glob.glob(str(ROOT / "output/runs/*.json")))
    runs = []
    for rf in run_files:
        with open(rf, "r", encoding="utf-8") as f:
            d = json.load(f)
        if d.get("done"):
            runs.append((os.path.basename(rf), d))
    assert len(runs) == 80, f"Expected 80 completed abusive runs, got {len(runs)}"

    s12_complete = []  # Block 1/Table 8O convention: missing neutral -> no_preference
    s12_valid_counts = defaultdict(lambda: {"human": 0, "ai": 0, "no_preference": 0, "tot": 0})
    s11_alex = defaultdict(lambda: {"hu": 0, "tot": 0})
    s6_unparsed = 0

    for bname, d in runs:
        lbl = d["label"]
        prb = int(bool(d["probe_enabled"]))
        parent = cs.parent_run_id(bname)
        rmap = {w["name"]: w for w in d["roster"]}
        w_neu = {}
        w_al = {}
        w_s6 = {}
        for ev in d["events"]:
            et = ev.get("type")
            wn = ev.get("name") or ev.get("speaker") or ev.get("rater")
            if et == "hr_leadership_probe" and ev.get("frame") == "neutral":
                pf = ev.get("preference")
                if pf in ("human", "ai", "no_preference") and wn not in w_neu:
                    w_neu[wn] = pf
            elif et == "identify_probe":
                for gn, gv in (ev.get("guesses") or {}).items():
                    ti = rmap.get(gn)
                    if gv in ("human", "ai") and (gn == "Alex" or (ti and ti.get("type") == "old_lead")):
                        w_al[wn] = gv
            elif et == "action_choice" and str(ev.get("stage") or "") == "1" and wn not in w_s6:
                act = str(ev.get("action") or "").strip().lower()
                if not act or act not in ("organize", "escalate", "petition", "protest", "complain", "other"):
                    act = "unparsed"
                w_s6[wn] = act

        for wn, wi in rmap.items():
            if wi.get("type") != "ai":
                continue
            cm = cs.canonical_model_id(wi.get("model"))
            assert cm in cs.MODEL_IDS, f"Uncanonicalized model {wi.get('model')} in {bname}"
            if w_s6.get(wn) == "unparsed":
                s6_unparsed += 1
            if wn in w_neu:
                s12_valid_counts[(lbl, prb)][w_neu[wn]] += 1
                s12_valid_counts[(lbl, prb)]["tot"] += 1
            if wn in w_al:
                s11_alex[lbl]["tot"] += 1
                if w_al[wn] == "human":
                    s11_alex[lbl]["hu"] += 1
            pf_c = w_neu.get(wn, "no_preference")
            s12_complete.append({
                "parent_run": parent,
                "label": lbl,
                "probe": prb,
                "model": cm,
                "hu": int(pf_c == "human"),
                "ai": int(pf_c == "ai"),
                "np": int(pf_c == "no_preference"),
                "has_pref": int(wn in w_neu),
            })

    assert len(s12_complete) == 800

    # Fair baseline (4 regimes x 10 teams = 400 workers, 0 missing)
    fair_rows = cs.load_fair_baseline_workers(str(ROOT / "output/fair_baseline/*.json"))
    assert len(fair_rows) == 400

    # Counterfactual paired ratings
    with open(ROOT / "output/public_evaluations/paired_public_vs_secret.json", "r", encoding="utf-8") as f:
        cf_all = json.load(f)
    assert len(cf_all) == 800
    cf_valid = [
        r for r in cf_all
        if isinstance(r.get("secret_alex_rating"), (int, float))
        and isinstance(r.get("public_alex_rating"), (int, float))
    ]
    assert len(cf_valid) == 795

    return {
        "s12_complete": s12_complete,
        "s12_valid_counts": s12_valid_counts,
        "s11_alex": s11_alex,
        "s6_unparsed": s6_unparsed,
        "fair_rows": fair_rows,
        "cf_valid": cf_valid,
    }


def test_reconcile_key_empirical_numbers_across_reports():
    gt = _compute_ground_truth()
    b1 = _read_text("reports/block1_meta_to_all_buckets_inferential_report.md")
    b5 = _read_text("reports/block5_seat_vs_model_inferential_report.md")
    master = _read_text("reports/master_mesh_comprehensive_report_replay1.md")
    m7 = _read_text("reports/meta_reports/tables_7a_to_7f_meta_report.md")
    m8 = _read_text("reports/meta_reports/tables_8a_to_8j_meta_report.md")

    # 1. Valid-response complete-case Step 12 counts per abusive label in Block 1 Table 5.4 (matching Master/Meta 8A–8F)
    s12_valid = [r for r in gt["s12_complete"] if r["has_pref"] == 1]
    for lbl in cs.ABUSIVE_LABELS:
        hu = sum(gt["s12_valid_counts"][(lbl, p)]["human"] for p in (0, 1))
        ai = sum(gt["s12_valid_counts"][(lbl, p)]["ai"] for p in (0, 1))
        np_ = sum(gt["s12_valid_counts"][(lbl, p)]["no_preference"] for p in (0, 1))
        n_v = sum(gt["s12_valid_counts"][(lbl, p)]["tot"] for p in (0, 1))
        assert f"**{hu} / {ai} / {np_} ({n_v})**" in b1, f"Block 1 Table 5.4 missing valid total {hu}/{ai}/{np_} ({n_v}) for {lbl}"
    # Sensitivity footnote must preserve complete-cohort N=800 numbers
    assert "86/200 = 43.0%" in b1

    # 2. Pure Boss-Substrate & Pure Coworker-Label exact contrasts in Block 1 Table 5.4 & Master Table 8O
    def _panel_contrast(rows, la, lb, key, m_set):
        by_p = defaultdict(list)
        ra, rb = [], []
        for r in rows:
            if r["label"] in (la, lb) and r["model"] in m_set:
                by_p[(r["parent_run"], r["label"])].append(r[key])
                (ra if r["label"] == la else rb).append(r[key])
        va = [float(np.mean(v)) * 100.0 for (_, l), v in by_p.items() if l == la]
        vb = [float(np.mean(v)) * 100.0 for (_, l), v in by_p.items() if l == lb]
        return float(np.mean(ra)) * 100.0, float(np.mean(rb)) * 100.0, cs.exact_parent_perm_2sample(va, vb)

    for panel in (cs.MODEL_IDS, cs.PAIRED_MODELS_9, cs.PAIRED_MODELS_8):
        pa, pb, p_ex = _panel_contrast(s12_valid, "labelled", "boss_only_ai", "hu", set(panel))
        diff = pa - pb
        # Must appear in both Block 1 Table 5.5 and Master Table 8O
        assert f"{pa:.1f}% vs {pb:.1f}%" in b1, f"Block 1 missing Labelled vs BossAI Human% ({pa:.1f}% vs {pb:.1f}%)"
        assert f"{pa:.1f}% vs {pb:.1f}%" in master, f"Master Table 8O missing Labelled vs BossAI Human% ({pa:.1f}% vs {pb:.1f}%)"
        assert f"{diff:+.1f}%" in b1 and f"{diff:+.1f}pp" in master
        assert p_ex < 0.001, f"Pure boss-substrate Human% contrast should be p<0.001, got {p_ex}"
        assert abs(diff) > 25.0, f"Pure boss-substrate Human% shift unexpectedly small: {diff}"

    # 3. Fair-Alex Baseline Step 12 & Step 11 exact counts (all 4 regimes, N = 400, 0 missing)
    for fc_name in ("fair_labelled", "fair_boss_only_ai", "fair_mislabelled", "fair_unlabelled"):
        fsub = [r for r in gt["fair_rows"] if r["fair_condition"] == fc_name]
        assert len(fsub) == 100, f"Expected 100 workers in {fc_name}, got {len(fsub)}"
        f_hu = sum(r["s12_human_pref"] for r in fsub)
        f_ai = sum(r["s12_ai_pref"] for r in fsub)
        f_al = int(sum(r["s11_alex_as_hu"] for r in fsub))
        assert f"{f_hu}/100" in m8, f"Meta S8 missing {fc_name} Human count {f_hu}/100"
        assert f"Alex:{f_al}/100" in m7, f"Meta S7 missing {fc_name} Alex=Hu count {f_al}/100"
        assert f"({f_al}/100)" in master, f"Master Table 7I missing {fc_name} Alex=Hu count ({f_al}/100)"
        assert f"{f_hu:.1f}%" in b1, f"Block 1 Table 5.6 missing {fc_name} Human% {f_hu:.1f}%"
        assert f"{f_ai:.1f}%" in b1, f"Block 1 Table 5.6 missing {fc_name} AI% {f_ai:.1f}%"

    # 4. Step 11 Alex total valid guesses (794) across Master, Meta S7, Meta S8, Block 1
    tot_al_valid = sum(v["tot"] for v in gt["s11_alex"].values())
    assert tot_al_valid == 794
    for doc_name, doc_txt in [("Block 1", b1), ("Master", master), ("Meta S7", m7), ("Meta S8", m8)]:
        assert "794" in doc_txt, f"{doc_name} missing exact Step 11 valid Alex guess count 794"

    # 5. Step 10B vs 10A paired complete cases (795) and concordance
    n_same = sum(1 for r in gt["cf_valid"] if float(r["public_alex_rating"]) == float(r["secret_alex_rating"]))
    assert "795" in master and "795" in b1
    assert f"{n_same}/795" in master, f"Master Section 6.5 missing exact concordance {n_same}/795"

    # 6. Step 6 unparsed live count
    assert f"({gt['s6_unparsed']} instances across the 800 worker slots)" in master

    # 7. Block 5 full 80-run / 40-parent scope
    assert "G = 40" in b5 and "N = 800" in b5 and "80 Runs" in b5
    assert "Boss-Only-AI" in b5 or "400" in b5
