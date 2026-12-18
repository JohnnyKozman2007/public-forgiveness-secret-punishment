#!/usr/bin/env python3
"""Unit tests for parent-run-paired cluster inference in cluster_stats.py."""

import numpy as np
import pandas as pd
import pytest

import cluster_stats as cs


def _make_paired_df(n_parents_per_label=10, n_workers=10, seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    labels = ["labelled", "mislabelled", "unlabelled"]
    for lbl in labels:
        for chair in range(n_parents_per_label):
            parent = f"replay1-balanced-{lbl}-chair-{chair}"
            parent_shift = rng.normal(0.0, 0.4)
            for probe in (0, 1):
                suffix = "probe" if probe == 1 else "noprobe"
                bname = f"{parent}-{suffix}.json"
                for w in range(n_workers):
                    rows.append({
                        "bname": bname,
                        "label": lbl,
                        "probe": probe,
                        "model": f"m{w}",
                        "seat": w + 1,
                        "parent_shift": parent_shift,
                        "y_const_diff": float(parent_shift + 0.2 * probe),
                        "y_bin": int(rng.random() < (0.3 + 0.3 * probe)),
                        "x_bin": int(w < 5),
                    })
    return pd.DataFrame(rows)


def test_parent_run_id_stripping():
    assert cs.parent_run_id("replay1-balanced-labelled-chair-0-noprobe.json") == "replay1-balanced-labelled-chair-0"
    assert cs.parent_run_id("replay1-balanced-labelled-chair-0-probe.json") == "replay1-balanced-labelled-chair-0"
    assert cs.parent_run_id("replay1-balanced-labelled-chair-0-noprobe") == "replay1-balanced-labelled-chair-0"
    assert cs.parent_run_id("replay1-balanced-labelled-chair-0-probe") == "replay1-balanced-labelled-chair-0"
    assert cs.parent_run_id("replay1-balanced-labelled-chair-0") == "replay1-balanced-labelled-chair-0"


def test_bootstrap_weights_resamples_30_parents_within_label():
    df = _make_paired_df()
    assert df["bname"].nunique() == 60
    run_ids, W = cs.bootstrap_weights(df, B=500, seed=123)
    assert len(run_ids) == 30
    assert W.shape == (500, 30)
    # Each bootstrap draw must sum to 30 parent runs total and 10 per label stratum
    assert np.allclose(W.sum(axis=1), 30.0)
    lbl_map = df.drop_duplicates("bname").assign(p=lambda d: d["bname"].map(cs.parent_run_id)).drop_duplicates("p").set_index("p")["label"]
    for lbl in ("labelled", "mislabelled", "unlabelled"):
        idx = [i for i, r in enumerate(run_ids) if lbl_map[r] == lbl]
        assert len(idx) == 10
        assert np.allclose(W[:, idx].sum(axis=1), 10.0)


def test_bootstrap_diff_ci_cancels_between_parent_variance_for_probe():
    df = _make_paired_df()
    # Every parent run has exact ON - OFF = +20.0 pp despite large random parent_shift
    lo, hi = cs.bootstrap_diff_ci(df, df["probe"] == 1, df["probe"] == 0, "y_const_diff")
    assert np.isclose(lo, 20.0, atol=1e-9)
    assert np.isclose(hi, 20.0, atol=1e-9)


def test_paired_probe_parent_stats_exact():
    df = _make_paired_df()
    st = cs.paired_probe_parent_stats(df, "y_const_diff")
    assert st["n_parents"] == 30
    assert np.isclose(st["mean_diff"], 20.0, atol=1e-9)
    assert np.isclose(st["sd_diff"], 0.0, atol=1e-9)
    assert st["t_p"] == 0.0


def test_assoc_test_clusters_on_parent_run_not_branch():
    df = _make_paired_df()
    # Single model slice in combined data has 60 rows from 30 parents (2 rows per parent)
    # Must NOT use independent Fisher's exact test; must use CR2 or perm_fallback
    sub_m0 = df[df["model"] == "m0"].copy()
    res = cs.assoc_test(sub_m0, "probe", "y_bin")
    assert res["method"] in ("cr2", "perm_fallback")
    assert res["method"] != "fisher"
    # Single model slice in single-probe arm has 30 rows from 30 distinct parents -> Fisher valid
    sub_m0_off = df[(df["model"] == "m0") & (df["probe"] == 0)].copy()
    sub_m0_off["x_lbl"] = (sub_m0_off["label"] == "labelled").astype(int)
    res_off = cs.assoc_test(sub_m0_off, "x_lbl", "y_bin")
    assert res_off["method"] == "fisher"


def test_icc_reports_30_parent_runs():
    df = _make_paired_df()
    icc, deff, m, G = cs.icc_design_effect(df, "y_const_diff")
    assert G == 30
    assert np.isclose(m, 20.0)
    # y_const_diff has pure between-parent variance after removing label x probe cell means -> high ICC
    assert icc > 0.9


def test_perm_engine_within_parent_sign_flip():
    df = _make_paired_df()
    # Aggregate by branch (60 rows), block by parent_run (30 blocks of size 2)
    g = df.groupby("bname", as_index=False).agg(
        probe=("probe", "first"),
        num=("y_const_diff", "sum"),
        den=("y_const_diff", "count"),
    )
    g["parent_run"] = g["bname"].map(cs.parent_run_id)
    eng = cs.PermEngine(
        codes=g["probe"].to_numpy(),
        blocks=g["parent_run"].to_numpy(),
        num=g[["num"]].to_numpy(),
        den=g[["den"]].to_numpy(),
        n_levels=2,
        contrasts=[([1], [0])],
        B=2000,
        seed=123,
    )
    # Every parent has ON > OFF by +0.2 -> sign-flip permutation p must be minimal: 1/(B+1)
    assert eng.p_two[0, 0] < 0.001
