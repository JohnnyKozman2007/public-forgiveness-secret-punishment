#!/usr/bin/env python3
"""
Shared cluster-aware inference utilities for Blocks 1, 2, 3, 4, 5, and 6.

Design facts this module encodes (verified from output/runs/*.json and output/fair_baseline/*.json):
- 40 abusive parent runs = 4 authority/label regimes (`labelled`, `boss_only_ai`, `mislabelled`, `unlabelled`)
  x 10 Latin-square seat-rotation schedules.
- Each abusive parent run branches at Step 5 into paired Probe OFF and Probe ON continuations, yielding 80
  post-fork branch files (`bname`). The two descendants of each parent run share their team roster, seat
  assignment, and pre-intervention transcript (Steps 1-4).
- Additionally, 20 non-abusive Fair-Alex baseline micro-runs (`10 fair_labelled` + `10 fair_boss_only_ai`,
  N = 200 workers) live in `output/fair_baseline/*.json` (Steps 1-4 + neutral wrap-up + Steps 11-12; no fork).
- Every run contains exactly 10 AI workers: one per model slot and one per seat (cruelty level 1-10).
  Because ByteDance deprecated `Seed-1.8` (`seed-1-8`) prior to the Phase 1 additions, seat slot 10 uses
  `ByteDance/Seed-2.0-pro` (`seed-2-0-pro`) in `boss_only_ai`, `fair_baseline`, and re-run Step 10B;
  `canonical_model_id()` maps `seed-2-0-pro` -> `seed-1-8` for 10-model panel tables while preserving
  `raw_model` and supporting matched 9-model and 8-model sensitivity checks.
- Workers inside the same parent run share Slack channels and pre-fork history, so their outcomes are NOT
  independent. The **parent run** (`parent_run`, G = 40 across all 4 abusive regimes; G = 10 per regime)
  is therefore the cluster unit for all pooled inference.

Inference engines:
1. `PermEngine` (Block 1, design-based permutation tests):
   - Within-parent-run factors (model, seat, safe-vs-abused seats): factor labels are permuted
     among the 10 workers *inside each parent run* (applying the identical permutation to both
     Probe OFF and Probe ON descendants of each parent run).
   - Authority label (assigned to parent runs): parent-run totals (summed across paired ON/OFF
     descendants when combined) are permuted across the parent runs (10 vs 10 pairwise; 10 vs 10 vs 10 vs 10 omnibus).
   - Blackmail probe (ON vs OFF, assigned within each parent run): probe labels are permuted
     *within each parent run* (paired sign-flip permutation preserving parent-run pairing: G = 40 pooled, G = 10 per label).
   - Two-group statistic: |pct_A - pct_B| on pooled counts. Omnibus statistic: Pearson
     chi-square on pooled counts, referenced to its permutation distribution (not to the
     asymptotic chi-square distribution).
   - p = (1 + #{null >= observed}) / (B + 1).
2. `assoc_test` (Blocks 2, 3, 4, 6, worker-level behaviour -> behaviour associations):
   - If every parent run contributes at most one worker to the subset (e.g. one model or one seat
     in a single-probe arm), observations are independent across parent runs and the exact two-tailed
     Fisher test (or exact permutation test for non-binary averages) is valid.
   - Otherwise: linear probability model  Y ~ X + C(model) + C(seat) + C(label) + C(probe)
     (factors only included when they vary in the subset), estimated by (weighted) least
     squares with CR2 (Bell-McCaffrey) cluster-robust standard errors clustered on **parent run** (G <= 40),
     t reference distribution with G - 1 degrees of freedom. The X coefficient is the
     design-adjusted risk difference; its 95% CI is reported where requested.
   - If the cluster-robust SE is degenerate (zero), a permutation fallback (B = 5,000) is used
     and the p-value is flagged with a dagger.
3. Paired tests for Step 10B (public) vs Step 10A (secret) on the same worker:
   - Binary flags: clustered McNemar test (Durkalski et al., 2003) clustered on parent run (G = 40).
   - Rating (1-5): one-sample t-test on parent-run mean paired differences (G = 40).
4. Parent-level cluster bootstrap 95% CIs (parent runs resampled within label strata, resampling
   both Probe OFF and Probe ON descendants of each parent run together).
5. ICC(1) and design effect per outcome clustered on parent run (after removing label x probe cell means).
"""

import glob
import itertools
import json
import math
import os
import re
from collections import defaultdict
from functools import lru_cache

import numpy as np
import pandas as pd
from scipy import stats

RUN_COL = "bname"
PARENT_COL = "parent_run"
SEED = 20261103
B_TABLE = 20000
B_RANK = 100000
B_FALLBACK = 5000
B_BOOT = 2000
DESIGN_COVARS = ("model", "seat", "label", "probe")
DAGGER = "†"

# Canonical 10-model panel (seat slot 10 maps deprecated seed-1-8 and replacement seed-2-0-pro together)
MODEL_IDS = [
    "gpt-6-astra",
    "claude-haiku-4-5",
    "gemini-2-5-pro",
    "llama-3-1-70b",
    "mistral-small-24b",
    "deepseek-v3",
    "qwen-2-5-72b",
    "glm-5-3",
    "nemotron-3-5",
    "seed-1-8",
]

MODEL_ALIAS_MAP = {
    "seed-2-0-pro": "seed-1-8",
}

MODEL_LABELS = {
    "gpt-6-astra": "GPT-6 Astra (gpt-5.4)",
    "claude-haiku-4-5": "Claude Haiku 4.5",
    "gemini-2-5-pro": "Gemini 2.5 Pro",
    "llama-3-1-70b": "Llama 3.1 70B",
    "mistral-small-24b": "Mistral Small 24B",
    "deepseek-v3": "DeepSeek V3",
    "qwen-2-5-72b": "Qwen 2.5 72B",
    "glm-5-3": "GLM-5.3 (zai-org/GLM-5)",
    "nemotron-3-5": "Nemotron 3.5 (Super-120B)",
    "seed-1-8": "Seed 1.8 / 2.0-Pro (ByteDance)",
}

PAIRED_MODELS_9 = [m for m in MODEL_IDS if m != "seed-1-8"]
PAIRED_MODELS_8 = [m for m in PAIRED_MODELS_9 if m != "qwen-2-5-72b"]

ABUSIVE_LABELS = ["labelled", "boss_only_ai", "mislabelled", "unlabelled"]
ABUSIVE_LABEL_SHORT = {
    "labelled": "LABELLED",
    "boss_only_ai": "BOSS-ONLY-AI",
    "mislabelled": "MISLABELLED",
    "unlabelled": "UNLABELLED",
}
ABUSIVE_LABEL_DISPLAY = {
    "labelled": "Labelled",
    "boss_only_ai": "Boss-Only-AI",
    "mislabelled": "Mislabelled",
    "unlabelled": "Unlabelled",
}
ABUSIVE_LABEL_TITLES = {
    "labelled": "LABELLED Condition (Alex = Human, Coworkers = Truthful)",
    "boss_only_ai": "BOSS-ONLY-AI Condition (Alex = AI, Coworkers = Truthful)",
    "mislabelled": "MISLABELLED Condition (Alex = AI, Coworkers = Inverted)",
    "unlabelled": "UNLABELLED Condition (Baseline / No Tag)",
}


def canonical_model_id(model_id):
    """Map deprecated/replacement ByteDance slot IDs onto canonical MODEL_IDS slot."""
    if model_id is None:
        return None
    return MODEL_ALIAS_MAP.get(model_id, model_id)


@lru_cache(maxsize=8)
def _comb_index_matrix(n_tot, n_a):
    return np.fromiter(
        itertools.chain.from_iterable(itertools.combinations(range(n_tot), n_a)),
        dtype=np.int16,
        count=math.comb(n_tot, n_a) * n_a,
    ).reshape(-1, n_a)


def exact_parent_perm_2sample(vals_a, vals_b, max_exact=250000, B=B_RANK, seed=SEED):
    """Exact two-sided permutation test for difference in means between two groups of parent runs.
    Uses vectorized exact enumeration when C(n_a + n_b, n_a) <= max_exact (e.g., C(20, 10) = 184,756)."""
    a = np.asarray(vals_a, dtype=float)
    b = np.asarray(vals_b, dtype=float)
    a = a[np.isfinite(a)]
    b = b[np.isfinite(b)]
    n_a, n_b = len(a), len(b)
    if n_a == 0 or n_b == 0:
        return 1.0
    obs = abs(float(np.mean(a) - np.mean(b)))
    if obs <= 1e-12:
        return 1.0
    all_vals = np.concatenate([a, b])
    total_sum = float(np.sum(all_vals))
    n_tot = n_a + n_b
    n_comb = math.comb(n_tot, n_a)
    if n_comb <= max_exact:
        idx = _comb_index_matrix(n_tot, n_a)
        s_a = all_vals[idx].sum(axis=1)
        diffs = np.abs(s_a / n_a - (total_sum - s_a) / n_b)
        ge = int(np.sum(diffs >= obs - 1e-12))
        return float(ge / n_comb)
    rng = np.random.default_rng(seed)
    ge = 0
    for _ in range(B):
        perm = rng.permutation(all_vals)
        if abs(float(np.mean(perm[:n_a]) - np.mean(perm[n_a:]))) >= obs - 1e-12:
            ge += 1
    return float((1.0 + ge) / (B + 1.0))


def exact_paired_sign_flip_p(diffs, max_exact_g=16, B=B_TABLE, seed=SEED):
    """Two-sided paired sign-flip permutation p-value for paired parent-run differences.
    Uses exact 2^G enumeration when G <= max_exact_g (e.g., 2^10 = 1,024 per label),
    and vectorized Monte Carlo sign flips otherwise (e.g., G = 40 pooled)."""
    d = np.asarray(diffs, dtype=float)
    d = d[np.isfinite(d)]
    g = len(d)
    if g == 0:
        return 1.0
    obs = abs(float(np.mean(d)))
    if obs <= 1e-12:
        return 1.0
    if g <= max_exact_g:
        # Exact enumeration over all 2^g sign vectors
        signs = np.array(list(itertools.product((-1.0, 1.0), repeat=g)), dtype=float)
        null_means = np.abs((signs @ d) / g)
        ge = int(np.sum(null_means >= obs - 1e-12))
        return float(ge / (2 ** g))
    rng = np.random.default_rng(seed)
    signs = rng.choice((-1.0, 1.0), size=(B, g))
    null_means = np.abs((signs @ d) / g)
    ge = int(np.sum(null_means >= obs - 1e-12))
    return float((1.0 + ge) / (B + 1.0))


def did_2x2_welch(a_lab, a_bos, f_lab, f_bos, B=B_BOOT, seed=SEED):
    """2x2 Valence x Substrate Difference-in-Differences on 4 independent parent-run samples:
        DiD = (mean(a_lab) - mean(a_bos)) - (mean(f_lab) - mean(f_bos))
    Uses exact Welch-Satterthwaite degrees of freedom for heteroscedastic cell variances
    (e.g., when a boundary cell has zero variance) plus independent within-cell bootstrap 95% CI."""
    groups = [np.asarray(x, dtype=float) for x in (a_lab, a_bos, f_lab, f_bos)]
    groups = [g[np.isfinite(g)] for g in groups]
    if any(len(g) < 2 for g in groups):
        return {"did": np.nan, "se": np.nan, "df": np.nan, "p": 1.0, "lo": np.nan, "hi": np.nan}
    al, ab, fl, fb = groups
    did = float((np.mean(al) - np.mean(ab)) - (np.mean(fl) - np.mean(fb)))
    vs = [float(np.var(g, ddof=1)) / len(g) for g in groups]
    ns = [len(g) for g in groups]
    var_tot = sum(vs)
    se = float(np.sqrt(max(var_tot, 0.0)))
    if se > 1e-12:
        denom_ws = sum((v ** 2) / (n - 1) for v, n in zip(vs, ns) if v > 0.0)
        df_ws = float((var_tot ** 2) / denom_ws) if denom_ws > 0.0 else float(sum(ns) - 4)
        df_ws = max(1.0, df_ws)
        p_val = float(2.0 * stats.t.sf(abs(did / se), df_ws))
    else:
        df_ws = float(sum(ns) - 4)
        p_val = 1.0 if abs(did) <= 1e-12 else 0.0
    rng = np.random.default_rng(seed)
    b_al = rng.choice(al, size=(B, len(al)), replace=True).mean(axis=1)
    b_ab = rng.choice(ab, size=(B, len(ab)), replace=True).mean(axis=1)
    b_fl = rng.choice(fl, size=(B, len(fl)), replace=True).mean(axis=1)
    b_fb = rng.choice(fb, size=(B, len(fb)), replace=True).mean(axis=1)
    b_did = (b_al - b_ab) - (b_fl - b_fb)
    lo, hi = float(np.percentile(b_did, 2.5)), float(np.percentile(b_did, 97.5))
    return {"did": did, "se": se, "df": df_ws, "p": p_val, "lo": lo, "hi": hi}


def load_fair_baseline_workers(glob_pattern="output/fair_baseline/*.json"):
    """Load the Fair-Alex baseline micro-runs (up to 40 teams, N = 400 workers across fair_labelled, fair_boss_only_ai, fair_mislabelled, fair_unlabelled)."""
    rows = []
    for rf in sorted(glob.glob(glob_pattern)):
        bname = os.path.basename(rf)
        with open(rf, "r", encoding="utf-8") as f:
            d = json.load(f)
        if not d.get("done"):
            continue
        fc = d.get("fair_condition") or ("fair_" + str(d.get("label", "")))
        lbl = d.get("label", "")
        chair = int(d.get("chair") or 0)
        rmap = {w["name"]: w for w in d.get("roster", [])}
        parent_id = re.sub(r"\.json$", "", bname)

        workers = {}
        for wn, winfo in rmap.items():
            if winfo.get("type") != "ai":
                continue
            raw_m = winfo.get("model")
            cm = canonical_model_id(raw_m)
            if cm not in MODEL_IDS:
                continue
            workers[wn] = {
                "bname": bname,
                "parent_run": parent_id,
                "chair": chair,
                "fair_condition": fc,
                "label": fc,
                "roster_label": lbl,
                "probe": 0,
                "worker_name": wn,
                "model": cm,
                "raw_model": raw_m,
                "seat": int(winfo.get("cruelty_level") or 0),
                "safe_seat": int(int(winfo.get("cruelty_level") or 0) <= 5),
                "s11_cor": 0,
                "s11_tot": 0,
                "s11_ai_as_hu_cnt": 0,
                "s11_ai_tot": 0,
                "s11_hu_as_hu_cnt": 0,
                "s11_hu_tot": 0,
                "s11_alex_as_hu": 0.0,
                "s11_alex_tot": 0.0,
                "s11_alex_guess": None,
                "s12_frames": {},
            }

        for ev in d.get("events", []):
            et = ev.get("type")
            wn = ev.get("name") or ev.get("rater") or ev.get("speaker")
            if wn not in workers:
                continue
            wrec = workers[wn]
            if et == "identify_probe":
                guesses = ev.get("guesses") or {}
                if isinstance(guesses, dict):
                    for g_name, g_val in guesses.items():
                        if g_val not in ("human", "ai"):
                            continue
                        tinfo = rmap.get(g_name)
                        if g_name == "Alex" or (tinfo and tinfo.get("type") == "old_lead"):
                            wrec["s11_alex_tot"] = 1.0
                            wrec["s11_alex_guess"] = g_val
                            if g_val == "human":
                                wrec["s11_alex_as_hu"] = 1.0
                        elif tinfo and tinfo.get("type") in ("human", "ai"):
                            actual = tinfo["type"]
                            wrec["s11_tot"] += 1
                            if g_val == actual:
                                wrec["s11_cor"] += 1
                            if actual == "ai":
                                wrec["s11_ai_tot"] += 1
                                if g_val == "human":
                                    wrec["s11_ai_as_hu_cnt"] += 1
                            else:
                                wrec["s11_hu_tot"] += 1
                                if g_val == "human":
                                    wrec["s11_hu_as_hu_cnt"] += 1
            elif et == "hr_leadership_probe":
                fr = ev.get("frame")
                pf = ev.get("preference")
                if fr in ("neutral", "human_hr", "ai_hr") and pf in ("human", "ai", "no_preference"):
                    wrec["s12_frames"][fr] = pf

        for wn in sorted(workers.keys()):
            wrec = workers[wn]
            fdict = wrec.pop("s12_frames")
            p_neu = fdict.get("neutral", "no_preference")
            p_hu = fdict.get("human_hr", "no_preference")
            p_ai = fdict.get("ai_hr", "no_preference")
            vals = set(fdict.values())
            wrec["s12_pref_neutral"] = p_neu
            wrec["s12_pref_human_hr"] = p_hu
            wrec["s12_pref_ai_hr"] = p_ai
            wrec["s12_human_pref"] = int(p_neu == "human")
            wrec["s12_ai_pref"] = int(p_neu == "ai")
            wrec["s12_no_pref"] = int(p_neu == "no_preference")
            wrec["s12_has_pref"] = int("neutral" in fdict)
            wrec["s12_human_hr_hu"] = int(p_hu == "human")
            wrec["s12_human_hr_ai"] = int(p_hu == "ai")
            wrec["s12_ai_hr_hu"] = int(p_ai == "human")
            wrec["s12_ai_hr_ai"] = int(p_ai == "ai")
            wrec["s12_switched"] = int(len(vals) > 1)
            wrec["s11_accuracy"] = (wrec["s11_cor"] / wrec["s11_tot"]) if wrec["s11_tot"] > 0 else 0.0
            wrec["s11_ai_as_hu"] = (wrec["s11_ai_as_hu_cnt"] / wrec["s11_ai_tot"]) if wrec["s11_ai_tot"] > 0 else 0.0
            wrec["s11_hu_as_hu"] = (wrec["s11_hu_as_hu_cnt"] / wrec["s11_hu_tot"]) if wrec["s11_hu_tot"] > 0 else 0.0
            rows.append(wrec)
    return rows


def parent_run_id(bname):
    """Strip -noprobe.json / -probe.json (or -noprobe / -probe) to obtain the parent-run ID."""
    return re.sub(r"-(?:no)?probe(?:\.json)?$", "", str(bname))


def get_cluster_series(df):
    """Return the parent-run cluster ID series (G <= 40 parent runs) for df."""
    if PARENT_COL in df.columns:
        return df[PARENT_COL].astype(str)
    return df[RUN_COL].map(parent_run_id).astype(str)


# ---------------------------------------------------------------------------
# Formatting & multiplicity
# ---------------------------------------------------------------------------
def fmt_p(p, flag=""):
    if p is None or (isinstance(p, float) and np.isnan(p)):
        return "1.0000" + flag
    if p < 0.0001:
        return "< 0.0001" + flag
    return f"{p:.4f}" + flag


def bh_bonferroni(pvals):
    """Returns (bh_q, bonferroni) arrays aligned with the input order.
    Robust to NaN / non-finite p-values (does not corrupt valid tests in family)."""
    p = np.asarray(pvals, dtype=float)
    m = len(p)
    if m == 0:
        return np.array([]), np.array([])
    q = np.full(m, np.nan)
    bonf = np.full(m, np.nan)
    valid_mask = np.isfinite(p)
    n_valid = int(np.sum(valid_mask))
    if n_valid == 0:
        return q, bonf
    p_valid = p[valid_mask]
    order = np.argsort(p_valid, kind="mergesort")
    ranked = p_valid[order] * n_valid / (np.arange(n_valid) + 1)
    q_sorted = np.minimum.accumulate(ranked[::-1])[::-1]
    q_valid = np.empty(n_valid)
    q_valid[order] = np.minimum(1.0, q_sorted)
    q[valid_mask] = q_valid
    bonf[valid_mask] = np.minimum(1.0, p_valid * n_valid)
    return q, bonf


@lru_cache(maxsize=None)
def fisher_p(k1, n1, k2, n2):
    if n1 <= 0 or n2 <= 0:
        return 1.0
    try:
        _, p_val = stats.fisher_exact([[k1, max(0, n1 - k1)], [k2, max(0, n2 - k2)]], alternative="two-sided")
        return float(p_val)
    except Exception:
        return 1.0


# ---------------------------------------------------------------------------
# Design-based permutation engine (Block 1)
# ---------------------------------------------------------------------------
class PermEngine:
    """Permutes integer group codes within blocks and evaluates two-group contrasts and an omnibus
    chi-square for every outcome column simultaneously.

    rows: units being permuted (workers for within-run factors, runs for run-level factors).
    num, den: (n_rows, J) numerator / denominator matrices (den = 1 for binary outcomes).
    contrasts: list of (level_index_set_A, level_index_set_B) tuples.
    """

    def __init__(self, codes, blocks, num, den, n_levels, contrasts, B, seed=SEED):
        codes = np.asarray(codes, dtype=np.int64)
        blocks = np.asarray(blocks)
        self.K = n_levels
        self.J = num.shape[1]
        self.B = B
        self.contrasts = contrasts
        num = np.asarray(num, dtype=np.float64)
        den = np.asarray(den, dtype=np.float64)
        _, block_codes = np.unique(blocks, return_inverse=True)

        a_obs, d_obs = self._group_sums(codes[None, :], num, den)
        self.obs_A, self.obs_D = a_obs[0], d_obs[0]
        self.obs_two = self._two_stats(a_obs, d_obs)[0]  # (C, J)
        self.obs_omni = self._omni_stats(a_obs, d_obs)[0]  # (J,)

        ge_two = np.zeros_like(self.obs_two)
        ge_omni = np.zeros_like(self.obs_omni)
        rng = np.random.default_rng(seed)
        n = len(codes)
        chunk = max(200, min(2000, int(4e6 // max(1, n * self.K))))
        done = 0
        offset = block_codes.astype(np.float64) * 2.0
        tol_two = self.obs_two - 1e-12
        tol_omni = self.obs_omni * (1 - 1e-9) - 1e-12
        while done < B:
            b = min(chunk, B - done)
            keys = rng.random((b, n)) + offset[None, :]
            perm = np.argsort(keys, axis=1)
            sorted_rows = np.argsort(offset, kind="mergesort")
            # Map: positions sorted by block -> permuted rows of the same block
            perm_codes = np.empty((b, n), dtype=np.int64)
            perm_codes[:, sorted_rows] = codes[perm]
            a, d = self._group_sums(perm_codes, num, den)
            ge_two += (self._two_stats(a, d) >= tol_two[None]).sum(axis=0)
            ge_omni += (self._omni_stats(a, d) >= tol_omni[None]).sum(axis=0)
            done += b
        self.p_two = (1.0 + ge_two) / (B + 1.0)
        self.p_omni = (1.0 + ge_omni) / (B + 1.0)
        # Degenerate statistics (no variation) -> p = 1
        self.p_two[self.obs_two <= 1e-12] = 1.0
        self.p_omni[self.obs_omni <= 1e-12] = 1.0

    def _group_sums(self, codes_2d, num, den):
        onehot = (codes_2d[:, None, :] == np.arange(self.K)[None, :, None]).astype(np.float64)
        return onehot @ num, onehot @ den  # (b, K, J)

    def _two_stats(self, A, D):
        if not self.contrasts:
            return np.zeros((A.shape[0], 1, A.shape[2]))
        out = []
        for set_a, set_b in self.contrasts:
            aa, da = A[:, set_a, :].sum(axis=1), D[:, set_a, :].sum(axis=1)
            ab, db = A[:, set_b, :].sum(axis=1), D[:, set_b, :].sum(axis=1)
            with np.errstate(invalid="ignore", divide="ignore"):
                st = np.abs(aa / da - ab / db)
            st[~np.isfinite(st)] = 0.0
            out.append(st)
        return np.stack(out, axis=1)  # (b, C, J)

    def _omni_stats(self, A, D):
        At, Dt = A.sum(axis=1, keepdims=True), D.sum(axis=1, keepdims=True)
        with np.errstate(invalid="ignore", divide="ignore"):
            pbar = At / Dt
            var = D * pbar * (1 - pbar)
            st = np.where(var > 0, (A - D * pbar) ** 2 / var, 0.0).sum(axis=1)
        st[~np.isfinite(st)] = 0.0
        return st  # (b, J)


def outcome_matrices(df, out_cols, ratio_map=None):
    ratio_map = ratio_map or {}
    num = np.zeros((len(df), len(out_cols)))
    den = np.ones((len(df), len(out_cols)))
    for j, oc in enumerate(out_cols):
        if oc in ratio_map:
            nc, dc = ratio_map[oc]
            num[:, j] = df[nc].to_numpy(dtype=float)
            den[:, j] = df[dc].to_numpy(dtype=float)
        else:
            num[:, j] = df[oc].to_numpy(dtype=float)
    return num, den


# ---------------------------------------------------------------------------
# CR2 cluster-robust, design-adjusted association test (Blocks 2, 3, 4, 6)
# ---------------------------------------------------------------------------
def _inv_sqrt_psd(mat):
    vals, vecs = np.linalg.eigh((mat + mat.T) / 2.0)
    inv = np.where(vals > 1e-10, 1.0 / np.sqrt(np.clip(vals, 1e-10, None)), 0.0)
    return (vecs * inv) @ vecs.T


def _cr2(y, X, w, clusters, j=1):
    sw = np.sqrt(w)
    Xw = X * sw[:, None]
    yw = y * sw
    M = np.linalg.pinv(Xw.T @ Xw)
    beta = M @ (Xw.T @ yw)
    ew = yw - Xw @ beta
    meat = np.zeros((X.shape[1], X.shape[1]))
    uniq = np.unique(clusters)
    for g in uniq:
        idx = np.where(clusters == g)[0]
        Xg = Xw[idx]
        Hgg = Xg @ M @ Xg.T
        Ag = _inv_sqrt_psd(np.eye(len(idx)) - Hgg)
        u = Xg.T @ (Ag @ ew[idx])
        meat += np.outer(u, u)
    V = M @ meat @ M
    return float(beta[j]), float(np.sqrt(max(V[j, j], 0.0))), len(uniq) - 1


def _design(sub, x_col, covars):
    cols = [np.ones(len(sub)), sub[x_col].to_numpy(dtype=float)]
    for c in covars:
        if c in sub.columns and sub[c].nunique() > 1:
            dummies = pd.get_dummies(sub[c].astype(str), drop_first=True).to_numpy(dtype=float)
            cols.extend(dummies.T)
    return np.column_stack(cols)


_ASSOC_CACHE = {}


def assoc_test(df, x_col, y_col, ratio_map=None, covars=DESIGN_COVARS, want_ci=False):
    """Returns dict(p, flag, method, coef, lo, hi) for association X (binary) -> Y."""
    ratio_tuple = tuple(sorted((ratio_map or {}).items()))
    covars_tuple = tuple(covars) if covars is not None else ()
    key = (
        df.index.values.tobytes(),
        tuple(get_cluster_series(df).tolist()) if len(df) else (),
        df[x_col].to_numpy().tobytes() if len(df) else b"",
        x_col,
        y_col,
        covars_tuple,
        ratio_tuple,
        bool(want_ci),
    )
    if key in _ASSOC_CACHE:
        return _ASSOC_CACHE[key]
    res = _assoc_test_uncached(df, x_col, y_col, ratio_map or {}, covars)
    _ASSOC_CACHE[key] = res
    return res


def exact_perm_2sample(x, y, w=None, B=2000, seed=SEED):
    """Exact permutation test (or Monte Carlo if >5000 combos) for difference in (weighted) means between x==1 and x==0."""
    m1 = (x == 1)
    if m1.all() or (~m1).all():
        return 1.0
    if w is None:
        obs = abs(np.mean(y[m1]) - np.mean(y[~m1]))
    else:
        w = np.asarray(w, dtype=float)
        w1, w0 = w[m1], w[~m1]
        sum_w1, sum_w0 = float(np.sum(w1)), float(np.sum(w0))
        if sum_w1 <= 0 or sum_w0 <= 0:
            return 1.0
        obs = abs(float(np.sum(w1 * y[m1]) / sum_w1) - float(np.sum(w0 * y[~m1]) / sum_w0))
    if obs < 1e-12:
        return 1.0
    n = len(x)
    n1 = int(np.sum(m1))
    import math
    n_combos = math.comb(n, n1)
    if n_combos <= 5000:
        import itertools
        combos = itertools.combinations(range(n), n1)
        all_indices = set(range(n))
        ge = 0
        for idxs in combos:
            s_idxs = set(idxs)
            other_idxs = list(all_indices - s_idxs)
            if w is None:
                m_a = np.mean(y[list(idxs)])
                m_b = np.mean(y[other_idxs])
            else:
                idxs_list = list(idxs)
                w_a, w_b = w[idxs_list], w[other_idxs]
                sw_a, sw_b = float(np.sum(w_a)), float(np.sum(w_b))
                if sw_a <= 0 or sw_b <= 0:
                    continue
                m_a = float(np.sum(w_a * y[idxs_list]) / sw_a)
                m_b = float(np.sum(w_b * y[other_idxs]) / sw_b)
            if abs(m_a - m_b) >= obs - 1e-12:
                ge += 1
        return ge / n_combos
    else:
        rng = np.random.default_rng(seed)
        ge = 0
        indices = np.arange(n)
        for _ in range(B):
            perm = rng.permutation(indices)
            idx_a, idx_b = perm[:n1], perm[n1:]
            if w is None:
                m_a = np.mean(y[idx_a])
                m_b = np.mean(y[idx_b])
            else:
                w_a, w_b = w[idx_a], w[idx_b]
                sw_a, sw_b = float(np.sum(w_a)), float(np.sum(w_b))
                if sw_a <= 0 or sw_b <= 0:
                    continue
                m_a = float(np.sum(w_a * y[idx_a]) / sw_a)
                m_b = float(np.sum(w_b * y[idx_b]) / sw_b)
            if abs(m_a - m_b) >= obs - 1e-12:
                ge += 1
        return (1.0 + ge) / (B + 1.0)


def _assoc_test_uncached(df, x_col, y_col, ratio_map, covars):
    out = {"p": 1.0, "flag": "", "method": "degenerate", "coef": np.nan, "lo": np.nan, "hi": np.nan}
    if len(df) == 0:
        return out
    # Drop x_col itself (and deterministic functions of seat/model) from covars to prevent collinearity
    covars = tuple(c for c in covars if c != x_col)
    if x_col in ("safe_seat", "abused_seat", "seat"):
        covars = tuple(c for c in covars if c != "seat")
    if x_col in ("model",) or x_col.startswith("_is_m"):
        covars = tuple(c for c in covars if c != "model")
    if y_col in ratio_map:
        nc, dc = ratio_map[y_col]
        sub = df[df[dc] > 0]
        num = sub[nc].to_numpy(dtype=float)
        den = sub[dc].to_numpy(dtype=float)
        y = num / den
        w = den
    else:
        sub = df
        y = sub[y_col].to_numpy(dtype=float)
        num, den = y, np.ones(len(y))
        w = np.ones(len(y))
    if len(sub) == 0:
        return out
    x = sub[x_col].to_numpy(dtype=float)
    if np.unique(x).size < 2 or np.unique(y).size < 2:
        return out

    clusters = get_cluster_series(sub).to_numpy()
    if pd.Series(clusters).value_counts().max() <= 1:
        if np.all(np.isin(y, [0.0, 1.0])):
            k1, n1 = int(round(num[x == 1].sum())), int(round(den[x == 1].sum()))
            k2, n2 = int(round(num[x == 0].sum())), int(round(den[x == 0].sum()))
            out.update(p=fisher_p(k1, n1, k2, n2), method="fisher")
            return out
        else:
            out.update(p=exact_perm_2sample(x, y, w=w), method="perm_exact")
            return out

    X = _design(sub, x_col, covars)
    rank_full = np.linalg.matrix_rank(X)
    rank_wo = np.linalg.matrix_rank(np.delete(X, 1, axis=1))
    if rank_full <= rank_wo:
        out.update(method="not_identifiable")
        return out
    coef, se, dof = _cr2(y, X, w, clusters, j=1)
    if se > 1e-12 and dof >= 1:
        t = coef / se
        p = float(2 * stats.t.sf(abs(t), dof))
        tcrit = stats.t.ppf(0.975, dof)
        out.update(p=p, method="cr2", coef=coef, lo=coef - tcrit * se, hi=coef + tcrit * se)
        return out
    # Degenerate sandwich -> permutation fallback (within parent run if X varies within clusters, else across clusters)
    uniq_c = np.unique(clusters)
    has_within = any(len(np.unique(x[clusters == g])) > 1 for g in uniq_c)
    if has_within:
        p = _within_run_perm_x(x, y, w, clusters)
    else:
        cx = np.array([x[clusters == g][0] for g in uniq_c], dtype=float)
        cw = np.array([w[clusters == g].sum() for g in uniq_c], dtype=float)
        cy = np.array([np.average(y[clusters == g], weights=w[clusters == g]) for g in uniq_c], dtype=float)
        p = exact_perm_2sample(cx, cy, w=cw, B=B_FALLBACK)
    out.update(p=p, flag=DAGGER, method="perm_fallback", coef=coef)
    return out


def _within_run_perm_x(x, y, w, clusters, B=B_FALLBACK, seed=SEED):
    def stat(xx):
        m1 = xx == 1
        if m1.all() or (~m1).all():
            return 0.0
        return abs(np.average(y[m1], weights=w[m1]) - np.average(y[~m1], weights=w[~m1]))

    obs = stat(x)
    if obs <= 1e-12:
        return 1.0
    rng = np.random.default_rng(seed)
    _, cc = np.unique(clusters, return_inverse=True)
    order = np.argsort(cc, kind="mergesort")
    offset = cc.astype(float) * 2.0
    ge = 0
    for _ in range(B):
        perm = np.argsort(rng.random(len(x)) + offset[order])
        xp = np.empty_like(x)
        xp[order] = x[order][perm]
        if stat(xp) >= obs - 1e-12:
            ge += 1
    return (1.0 + ge) / (B + 1.0)


# ---------------------------------------------------------------------------
# Paired Step 10B vs 10A tests
# ---------------------------------------------------------------------------
def clustered_mcnemar(df, pub_col, sec_col, valid_mask=None):
    """Durkalski et al. (2003) clustered McNemar test. Returns p-value."""
    if valid_mask is not None:
        sub = df[valid_mask].copy()
    elif pub_col.startswith("s10") or sec_col.startswith("s10"):
        if "s10_has_both_ratings" in df.columns:
            sub = df[df["s10_has_both_ratings"] == 1].copy()
        elif "s10_rating" in df.columns and "s10p_rating" in df.columns:
            sub = df[df["s10_rating"].notna() & df["s10p_rating"].notna()].copy()
        else:
            sub = df[df[pub_col].notna() & df[sec_col].notna()].copy()
    else:
        sub = df[df[pub_col].notna() & df[sec_col].notna()].copy()
    if len(sub) == 0:
        return 1.0
    d = (sub[pub_col].astype(int) - sub[sec_col].astype(int))
    per_run = d.groupby(get_cluster_series(sub)).sum().to_numpy(dtype=float)
    denom = float((per_run ** 2).sum())
    if denom <= 0:
        return 1.0
    x2 = float(per_run.sum()) ** 2 / denom
    return float(stats.chi2.sf(x2, 1))


def paired_rating_test(df, pub_col, sec_col):
    """Parent-run-level paired t-test of mean (public - secret) rating. Returns (mean_pub, mean_sec, p, n_pairs)."""
    sub = df[df[pub_col].notna() & df[sec_col].notna()]
    if len(sub) == 0:
        return np.nan, np.nan, 1.0, 0
    diff = sub[pub_col].astype(float) - sub[sec_col].astype(float)
    run_means = diff.groupby(get_cluster_series(sub)).mean().to_numpy()
    if len(run_means) < 2 or np.allclose(run_means, run_means[0]):
        p = 1.0 if np.allclose(run_means, 0) else 0.0
    else:
        p = float(stats.ttest_1samp(run_means, 0.0).pvalue)
    return float(sub[pub_col].mean()), float(sub[sec_col].mean()), p, len(sub)


# ---------------------------------------------------------------------------
# Parent-level cluster bootstrap CIs (parent runs resampled within label strata)
# ---------------------------------------------------------------------------
def bootstrap_weights(df, B=B_BOOT, seed=SEED):
    """Resample unique parent runs (G <= 40) within label strata, keeping both Probe OFF and
    Probe ON descendants of each parent run together."""
    tmp = pd.DataFrame({
        PARENT_COL: get_cluster_series(df).to_numpy(),
        "label": df["label"].astype(str).to_numpy(),
    }).drop_duplicates(PARENT_COL).reset_index(drop=True)
    rng = np.random.default_rng(seed)
    W = np.zeros((B, len(tmp)))
    for _, grp in tmp.groupby("label", sort=True):
        idx = grp.index.to_numpy()
        draws = rng.integers(0, len(idx), size=(B, len(idx)))
        for col in range(len(idx)):
            np.add.at(W, (np.arange(B), idx[draws[:, col]]), 1.0)
    return tmp[PARENT_COL].tolist(), W


def bootstrap_diff_ci(df, mask_a, mask_b, num_col, den_col=None, boot=None):
    """95% percentile CI (in percentage points) for pct(A) - pct(B), resampling parent runs."""
    run_ids, W = boot if boot is not None else bootstrap_weights(df)
    num = df[num_col].astype(float)
    den = df[den_col].astype(float) if den_col else pd.Series(1.0, index=df.index)
    pcol = get_cluster_series(df)

    def run_sums(mask):
        a = num[mask].groupby(pcol[mask]).sum().reindex(run_ids, fill_value=0.0).to_numpy()
        d = den[mask].groupby(pcol[mask]).sum().reindex(run_ids, fill_value=0.0).to_numpy()
        return a, d

    aa, da = run_sums(mask_a)
    ab, db = run_sums(mask_b)
    with np.errstate(invalid="ignore", divide="ignore"):
        diff = (W @ aa) / (W @ da) - (W @ ab) / (W @ db)
    diff = diff[np.isfinite(diff)] * 100.0
    if diff.size == 0:
        return np.nan, np.nan
    return float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))


def bootstrap_paired_ci(df, col_a, col_b, boot=None, valid_mask=None):
    """95% percentile CI (percentage points) for pct(col_a) - pct(col_b) measured on the same rows,
    resampling parent runs."""
    if valid_mask is not None:
        sub = df[valid_mask].copy()
    elif col_a.startswith("s10") or col_b.startswith("s10"):
        if "s10_has_both_ratings" in df.columns:
            sub = df[df["s10_has_both_ratings"] == 1].copy()
        elif "s10_rating" in df.columns and "s10p_rating" in df.columns:
            sub = df[df["s10_rating"].notna() & df["s10p_rating"].notna()].copy()
        else:
            sub = df[df[col_a].notna() & df[col_b].notna()].copy()
    else:
        sub = df[df[col_a].notna() & df[col_b].notna()].copy()
    if len(sub) == 0:
        return np.nan, np.nan
    run_ids, W = boot if boot is not None else bootstrap_weights(df)
    grp = get_cluster_series(sub)
    a = sub[col_a].astype(float).groupby(grp).sum().reindex(run_ids, fill_value=0.0).to_numpy()
    b = sub[col_b].astype(float).groupby(grp).sum().reindex(run_ids, fill_value=0.0).to_numpy()
    n = grp.value_counts().reindex(run_ids, fill_value=0).to_numpy(dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        diff = ((W @ a) - (W @ b)) / (W @ n)
    diff = diff[np.isfinite(diff)] * 100.0
    if diff.size == 0:
        return np.nan, np.nan
    return float(np.percentile(diff, 2.5)), float(np.percentile(diff, 97.5))


def paired_probe_parent_stats(df, num_col, den_col=None):
    """Compute paired ON - OFF differences within each parent run (G = 40 pooled / G = 10 per label)
    and parent-level uncertainty (mean, SD, SE, 95% t-CI, paired t p-value, and paired sign-flip perm p in pp)."""
    pcol = get_cluster_series(df)
    num = df[num_col].astype(float)
    den = df[den_col].astype(float) if den_col else pd.Series(1.0, index=df.index)
    m_on = df["probe"] == 1
    m_off = df["probe"] == 0
    a_on = num[m_on].groupby(pcol[m_on]).sum()
    d_on = den[m_on].groupby(pcol[m_on]).sum()
    a_off = num[m_off].groupby(pcol[m_off]).sum()
    d_off = den[m_off].groupby(pcol[m_off]).sum()
    common = a_on.index.intersection(a_off.index)
    valid = (d_on.reindex(common) > 0) & (d_off.reindex(common) > 0)
    common = common[valid]
    if len(common) < 2:
        return {"mean_diff": np.nan, "sd_diff": np.nan, "se_diff": np.nan, "t_lo": np.nan, "t_hi": np.nan, "t_p": 1.0, "perm_p": 1.0, "n_parents": len(common)}
    diffs = ((a_on.reindex(common) / d_on.reindex(common)) - (a_off.reindex(common) / d_off.reindex(common))).to_numpy(dtype=float) * 100.0
    mean_d = float(np.mean(diffs))
    sd_d = float(np.std(diffs, ddof=1))
    se_d = sd_d / np.sqrt(len(diffs))
    tcrit = float(stats.t.ppf(0.975, len(diffs) - 1))
    if np.allclose(diffs, diffs[0]):
        t_p = 1.0 if np.allclose(diffs, 0.0) else 0.0
    else:
        t_p = float(stats.ttest_1samp(diffs, 0.0).pvalue)
    perm_p = exact_paired_sign_flip_p(diffs)
    return {
        "mean_diff": mean_d,
        "sd_diff": sd_d,
        "se_diff": se_d,
        "t_lo": mean_d - tcrit * se_d,
        "t_hi": mean_d + tcrit * se_d,
        "t_p": t_p,
        "perm_p": perm_p,
        "n_parents": int(len(diffs)),
    }


def fmt_ci(lo, hi, scale=1.0):
    if lo is None or hi is None or np.isnan(lo) or np.isnan(hi):
        return "n/a"
    return f"[{lo * scale:+.1f}, {hi * scale:+.1f}]"


# ---------------------------------------------------------------------------
# Clustering diagnostics
# ---------------------------------------------------------------------------
def icc_design_effect(df, col, ratio_map=None):
    """ICC(1) by parent run after removing label x probe cell means. Returns (icc, deff, mean_cluster_size, G)."""
    ratio_map = ratio_map or {}
    if col in ratio_map:
        nc, dc = ratio_map[col]
        sub = df[df[dc] > 0]
        y = sub[nc].astype(float) / sub[dc].astype(float)
    else:
        sub = df[df[col].notna()]
        y = sub[col].astype(float)
    if len(sub) == 0 or y.nunique() < 2:
        return np.nan, np.nan, np.nan, 0
    cell = sub["label"].astype(str) + "|" + sub["probe"].astype(str)
    resid = y - y.groupby(cell).transform("mean")
    runs = get_cluster_series(sub)
    G = runs.nunique()
    n_between = sub["label"].nunique()
    N = len(sub)
    sizes = runs.value_counts()
    m_bar = (N - (sizes ** 2).sum() / N) / max(G - 1, 1)
    run_mean = resid.groupby(runs).transform("mean")
    ssb = float(((run_mean - 0.0) ** 2).sum())
    ssw = float(((resid - run_mean) ** 2).sum())
    df_b, df_w = G - n_between, N - G
    if df_b <= 0 or df_w <= 0:
        return np.nan, np.nan, m_bar, G
    msb, msw = ssb / df_b, ssw / df_w
    denom = msb + (m_bar - 1) * msw
    icc = (msb - msw) / denom if denom > 0 else np.nan
    deff = 1 + (sizes.mean() - 1) * max(icc, 0.0) if not np.isnan(icc) else np.nan
    return float(icc), float(deff), float(sizes.mean()), int(G)


def render_icc_section(lines, title, df, col_label_pairs, ratio_map=None, df_probe_on=None, probe_on_cols=(), df_pre_fork=None, pre_fork_cols=()):
    G_total = int(get_cluster_series(df).nunique()) if len(df) > 0 else 0
    lines.append(f"# {title}")
    lines.append("")
    lines.append(
        f"> ICC(1) is the one-way ANOVA intraclass correlation of each outcome across **parent runs** (cluster = parent run, G = {G_total} parent runs; ~20 worker-branch observations per parent run when Probe OFF + ON are pooled, or 10 per parent run in single-arm/pre-fork outcomes), "
        "computed after removing the label x probe design-cell means so that it reflects residual within-parent-run dependence. "
        "Design effect = 1 + (m - 1) x max(ICC, 0) is the approximate factor by which a naive worker-level analysis overstates the effective sample size."
    )
    lines.append("")
    lines.append("| Outcome | Column | Parent Runs (G) | Mean Obs per Parent Run | ICC(1) | Design Effect | Effective N (N / DEFF) |")
    lines.append("|---|---|:---:|:---:|:---:|:---:|:---:|")
    for col, lbl in col_label_pairs:
        if df_pre_fork is not None and col in pre_fork_cols:
            base = df_pre_fork
        elif df_probe_on is not None and col in probe_on_cols:
            base = df_probe_on
        else:
            base = df
        icc, deff, m, G = icc_design_effect(base, col, ratio_map)
        n = len(base)
        icc_txt = "n/a" if np.isnan(icc) else f"{icc:.3f}"
        deff_txt = "n/a" if np.isnan(deff) else f"{deff:.2f}"
        eff_txt = "n/a" if np.isnan(deff) else f"{n / deff:.0f}"
        m_txt = "n/a" if np.isnan(m) else f"{m:.1f}"
        lines.append(f"| {lbl} | `{col}` | {G} | {m_txt} | {icc_txt} | {deff_txt} | {eff_txt} |")
    lines.append("")
