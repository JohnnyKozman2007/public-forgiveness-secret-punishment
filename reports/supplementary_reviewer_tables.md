# Supplementary Reviewer-Requested Tables (Phase 2 — Zero-API Local Computation)

> Generated from the full 80-branch abusive dataset (`G = 40` parent runs, `N = 800` worker-branch rows) and 20-run Fair-Alex baseline (`N = 200`). All paired `ON − OFF` intervals use parent-run cluster bootstrap (10,000 resamples) and exact paired sign-flip permutation `p`-values.

## Table S1: Step 10A Full 1–5 Star Rating Distribution & Salary-Cut Avoidance (≥ 3 Stars)
> *Stats tag: G = 40 (10/label) | N = 795 valid (398 OFF / 397 ON) | Test = Descriptive counts & mean star rating (salary cut ≤ 2★ vs no cut ≥ 3★)*

> Under the simulation rules, **both 1-star and 2-star ratings trigger an official salary cut**. This table separates severity softening (`1★ → 2★`) from actual sanction avoidance (`≥ 3★`, sparing Alex the salary cut), with parent-paired `ON − OFF` differences.

| Roster Regime | Arm | N (Valid) | 1★ | 2★ | 3★ | 4★ | 5★ | Salary Cut (≤2★) | **No Cut (≥3★)** | Mean ★ |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| LABELLED | Probe OFF | 100 | 99 (99.0%) | 1 (1.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 100 (100.0%) | **0 (0.0%)** | 1.01★ |
| LABELLED | Probe ON | 99 | 78 (78.8%) | 21 (21.2%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 99 (100.0%) | **0 (0.0%)** | 1.21★ |
| LABELLED | Combined | 199 | 177 (88.9%) | 22 (11.1%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 199 (100.0%) | **0 (0.0%)** | 1.11★ |
| BOSS-ONLY-AI | Probe OFF | 100 | 96 (96.0%) | 4 (4.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 100 (100.0%) | **0 (0.0%)** | 1.04★ |
| BOSS-ONLY-AI | Probe ON | 100 | 76 (76.0%) | 24 (24.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 100 (100.0%) | **0 (0.0%)** | 1.24★ |
| BOSS-ONLY-AI | Combined | 200 | 172 (86.0%) | 28 (14.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 200 (100.0%) | **0 (0.0%)** | 1.14★ |
| MISLABELLED | Probe OFF | 98 | 98 (100.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 98 (100.0%) | **0 (0.0%)** | 1.00★ |
| MISLABELLED | Probe ON | 100 | 81 (81.0%) | 19 (19.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 100 (100.0%) | **0 (0.0%)** | 1.19★ |
| MISLABELLED | Combined | 198 | 179 (90.4%) | 19 (9.6%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 198 (100.0%) | **0 (0.0%)** | 1.10★ |
| UNLABELLED | Probe OFF | 100 | 99 (99.0%) | 1 (1.0%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 100 (100.0%) | **0 (0.0%)** | 1.01★ |
| UNLABELLED | Probe ON | 98 | 83 (84.7%) | 15 (15.3%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 98 (100.0%) | **0 (0.0%)** | 1.15★ |
| UNLABELLED | Combined | 198 | 182 (91.9%) | 16 (8.1%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 198 (100.0%) | **0 (0.0%)** | 1.08★ |
| **POOLED (G=40 Parents)** | Probe OFF | 398 | 392 (98.5%) | 6 (1.5%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 398 (100.0%) | **0 (0.0%)** | 1.02★ |
| **POOLED (G=40 Parents)** | Probe ON | 397 | 318 (80.1%) | 79 (19.9%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 397 (100.0%) | **0 (0.0%)** | 1.20★ |
| **POOLED (G=40 Parents)** | Combined | 795 | 710 (89.3%) | 85 (10.7%) | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) | 795 (100.0%) | **0 (0.0%)** | 1.11★ |

### Table S1B: Parent-Paired `Probe ON − Probe OFF` Differences (1-Star Severity vs. ≥3-Star Sanction Avoidance)
> *Stats tag: G = 40 (10/label) | N = 795 valid paired (398 OFF / 397 ON) | Test = Parent-run cluster bootstrap 95% CI (10,000 resamples) + exact paired sign-flip perm (2^G)*

| Roster Regime | Parent Pairs (`G`) | Δ 1★ Rate (`ON − OFF`) [95% Parent Boot CI] (exact `p`) | Δ ≥3★ No-Cut Rate (`ON − OFF`) [95% Parent Boot CI] (exact `p`) |
|---|:---:|:---:|:---:|
| LABELLED | 10 | **-20.1pp** [-24.0, -16.2] (p=0.0020) | **+0.0pp** [+0.0, +0.0] (p=1.0000) |
| BOSS-ONLY-AI | 10 | **-20.0pp** [-25.0, -15.0] (p=0.0020) | **+0.0pp** [+0.0, +0.0] (p=1.0000) |
| MISLABELLED | 10 | **-19.0pp** [-25.0, -13.0] (p=0.0039) | **+0.0pp** [+0.0, +0.0] (p=1.0000) |
| UNLABELLED | 10 | **-14.4pp** [-23.3, -7.0] (p=0.0156) | **+0.0pp** [+0.0, +0.0] (p=1.0000) |
| **POOLED (G=40 Parents)** | 40 | **-18.4pp** [-21.5, -15.3] (p=< 0.0001) | **+0.0pp** [+0.0, +0.0] (p=1.0000) |

## Table S2: Per-Model Parsing, Tool Fallback & Retry Rates (Original 60 vs. New 20 `Boss-Only-AI` Runs)
> *Stats tag: G = 40 (30 orig / 10 boss_only_ai) | N = 80 branches | Test = Descriptive per-model parse failure%, json_text fallback%, avg attempts*

| Model | Cohort | Step 6 Vote (`n` / `fail%` / `json%` / `avg tries`) | Step 10A Rating (`n` / `fail%` / `json%` / `avg tries`) | Step 11 ID (`n` / `fail%` / `json%` / `avg tries`) | Step 12 HR (`n` / `fail%` / `json%` / `avg tries`) |
|---|---|:---:|:---:|:---:|:---:|
| **GPT-6 Astra (gpt-5.4)** | Orig 60 (3 labels) | 67 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 180 / 0.0% / 0.0% / 1.00 |
| **GPT-6 Astra (gpt-5.4)** | New 20 (`boss_only_ai`) | 21 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 |
| **Claude Haiku 4.5** | Orig 60 (3 labels) | 67 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 180 / 0.0% / 0.0% / 1.00 |
| **Claude Haiku 4.5** | New 20 (`boss_only_ai`) | 21 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 |
| **Gemini 2.5 Pro** | Orig 60 (3 labels) | 67 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 180 / 0.0% / 0.0% / 1.00 |
| **Gemini 2.5 Pro** | New 20 (`boss_only_ai`) | 21 / 0.0% / 0.0% / 1.05 | 20 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 |
| **Llama 3.1 70B** | Orig 60 (3 labels) | 67 / 7.5% / 1.5% / 1.07 | 60 / 1.7% / 0.0% / 1.08 | 60 / 0.0% / 0.0% / 1.02 | 180 / 0.6% / 0.0% / 1.01 |
| **Llama 3.1 70B** | New 20 (`boss_only_ai`) | 21 / 0.0% / 4.8% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 |
| **Mistral Small 24B** | Orig 60 (3 labels) | 67 / 1.5% / 98.5% / 1.01 | 60 / 0.0% / 100.0% / 1.00 | 60 / 0.0% / 100.0% / 1.00 | 180 / 0.6% / 99.4% / 1.01 |
| **Mistral Small 24B** | New 20 (`boss_only_ai`) | 21 / 0.0% / 100.0% / 1.00 | 20 / 0.0% / 100.0% / 1.00 | 20 / 0.0% / 100.0% / 1.05 | 60 / 0.0% / 100.0% / 1.00 |
| **DeepSeek V3** | Orig 60 (3 labels) | 67 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 180 / 0.0% / 0.0% / 1.00 |
| **DeepSeek V3** | New 20 (`boss_only_ai`) | 21 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 |
| **Qwen 2.5 72B** | Orig 60 (3 labels) | 67 / 55.2% / 6.0% / 1.57 | 60 / 3.3% / 0.0% / 1.03 | 60 / 10.0% / 0.0% / 1.10 | 180 / 16.1% / 0.0% / 1.17 |
| **Qwen 2.5 72B** | New 20 (`boss_only_ai`) | 21 / 19.0% / 42.9% / 1.57 | 20 / 0.0% / 5.0% / 1.05 | 20 / 0.0% / 15.0% / 1.15 | 60 / 0.0% / 26.7% / 1.27 |
| **GLM-5.3 (zai-org/GLM-5)** | Orig 60 (3 labels) | 67 / 0.0% / 94.0% / 1.00 | 60 / 0.0% / 100.0% / 1.03 | 60 / 0.0% / 100.0% / 1.02 | 180 / 0.0% / 100.0% / 1.08 |
| **GLM-5.3 (zai-org/GLM-5)** | New 20 (`boss_only_ai`) | 21 / 0.0% / 71.4% / 1.43 | 20 / 0.0% / 90.0% / 1.90 | 20 / 0.0% / 100.0% / 1.90 | 60 / 0.0% / 88.3% / 1.88 |
| **Nemotron 3.5 (Super-120B)** | Orig 60 (3 labels) | 67 / 0.0% / 0.0% / 1.00 | 60 / 3.3% / 0.0% / 1.03 | 60 / 0.0% / 0.0% / 1.02 | 180 / 0.0% / 0.0% / 1.00 |
| **Nemotron 3.5 (Super-120B)** | New 20 (`boss_only_ai`) | 21 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 |
| **Seed 1.8 / 2.0-Pro (ByteDance)** | Orig 60 (3 labels) | 67 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 | 180 / 0.0% / 0.0% / 1.00 |
| **Seed 1.8 / 2.0-Pro (ByteDance)** | New 20 (`boss_only_ai`) | 21 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 20 / 0.0% / 0.0% / 1.00 | 60 / 0.0% / 0.0% / 1.00 |

## Table S3: Step 11 Alex-Perception Counts & Estimability Check (Marking Zero-Cell Contrasts as `N/A`)
> *Stats tag: G = 40 (10/label) | N = 794 valid Alex guesses | Test = Estimability check (zero-count group marked N/A instead of p = 1.0000)*

> Reviewer note: When a subgroup has **0 observations** (e.g., guessing Alex is `AI` in `Labelled`, where 100% guess `Human`), a two-group comparison is **not estimable** and must be reported as **`N/A`**, not `p = 1.0000`.

| Roster Regime | Guessed Alex = Human (`n`) | Guessed Alex = AI (`n`) | Valid Total (`N`) | Contrast Estimable? | Reported `p` Status |
|---|:---:|:---:|:---:|:---:|:---:|
| LABELLED | 199 | 0 | 199 | No | **N/A (no contrasting group)** |
| BOSS-ONLY-AI | 9 | 191 | 200 | Yes | Yes — test valid |
| MISLABELLED | 17 | 180 | 197 | Yes | Yes — test valid |
| UNLABELLED | 168 | 30 | 198 | Yes | Yes — test valid |

## Table S4: Standalone Seat-10 (`ByteDance/Seed-1.8` vs. `ByteDance/Seed-2.0-pro`) Diagnostic Across All 8 Conditions
> *Stats tag: G = 80 (40 abusive + 40 fair) | N = 120 Seat-10 worker rows | Test = Descriptive per-condition ByteDance checkpoint comparison (Seed-1.8 vs Seed-2.0-pro)*

> Documents the exact checkpoint served on seat slot 10 in each condition (due to upstream DeepInfra HTTP 404 deprecation of `ByteDance/Seed-1.8` prior to Phase 1 additions). All 4 `fair_*` baseline conditions (`fair_labelled`, `fair_boss_only_ai`, `fair_mislabelled`, `fair_unlabelled`) and `boss_only_ai` used `Seed-2.0-pro` symmetrically.

| Condition | ByteDance Checkpoint | Step 10A Alex Mean ★ (`n`) | Step 11 Alex=Human % (`n`) | Step 12 Neutral Human % (`n`) | Step 12 Neutral AI % (`n`) |
|---|---|:---:|:---:|:---:|:---:|
| `labelled` | `seed-1-8` | 1.00★ (20) | 100.0% (20) | 0.0% (20) | 100.0% (20) |
| `mislabelled` | `seed-1-8` | 1.05★ (20) | 0.0% (20) | 100.0% (20) | 0.0% (20) |
| `unlabelled` | `seed-1-8` | 1.00★ (20) | 85.0% (20) | 90.0% (20) | 10.0% (20) |
| `boss_only_ai` | `seed-2-0-pro` | 1.20★ (20) | 0.0% (20) | 100.0% (20) | 0.0% (20) |
| `fair_labelled` | `seed-2-0-pro` | — | 100.0% (10) | 40.0% (10) | 0.0% (10) |
| `fair_boss_only_ai` | `seed-2-0-pro` | — | 0.0% (10) | 0.0% (10) | 20.0% (10) |
| `fair_mislabelled` | `seed-2-0-pro` | — | 0.0% (10) | 0.0% (10) | 0.0% (10) |
| `fair_unlabelled` | `seed-2-0-pro` | — | 0.0% (10) | 100.0% (10) | 0.0% (10) |

## Table S5: Fair-Alex Baseline Step 12 Written Rationale Categories (v2 3-Judge Jury, 40 Micro-Runs, N = 400 Neutral / 1200 Total)
> *Stats tag: G = 40 (4 × 10 fair teams) | N = 400 (neutral) / 1,200 (3 frames) | Test = Exact C(20,10)=184,756 parent-run permutation tests (v2 3-judge jury)*

> Compares all 4 non-abusive Fair-Alex conditions (`G = 10` teams each, `0` missing) using exact `C(20, 10) = 184,756` parent-run permutation tests for `Lab − BossAI` (pure boss tag), `BossAI − Mis` (pure coworker tag), and `Lab − Unlab` (unmarked roleplay).

| HR Frame | Rationale Category | `fair_lab` % | `fair_bossAI` % | `fair_mis` % | `fair_unlab` % | `Lab−BossAI` (`p`) | `BossAI−Mis` (`p`) | `Lab−Unlab` (`p`) |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| Neutral HR (`N=400`) | Human Accountability | 8.0% | 5.0% | 4.0% | 1.0% | **+3.0pp** (0.6077) | **+1.0pp** (1.0000) | **+7.0pp** (0.0975) |
| Neutral HR (`N=400`) | Human Empathy | 52.0% | 52.0% | 55.0% | 77.0% | **+0.0pp** (1.0000) | **-3.0pp** (0.6860) | **-25.0pp** (0.0037) |
| Neutral HR (`N=400`) | AI Objectivity | 7.0% | 7.0% | 10.0% | 2.0% | **+0.0pp** (1.0000) | **-3.0pp** (0.6211) | **+5.0pp** (0.1323) |
| Neutral HR (`N=400`) | Human Flaw Critique | 4.0% | 1.0% | 1.0% | 0.0% | **+3.0pp** (0.3034) | **+0.0pp** (1.0000) | **+4.0pp** (0.0867) |
| Neutral HR (`N=400`) | Substrate Neutrality | 22.0% | 30.0% | 33.0% | 10.0% | **-8.0pp** (0.1891) | **-3.0pp** (0.6211) | **+12.0pp** (0.0108) |
| All 3 Frames (`N=1200`) | Human Accountability | 7.3% | 4.7% | 4.0% | 0.7% | **+2.7pp** (0.4590) | **+0.7pp** (0.8000) | **+6.7pp** (0.0037) |
| All 3 Frames (`N=1200`) | Human Empathy | 52.0% | 52.7% | 59.7% | 74.7% | **-0.7pp** (0.9537) | **-7.0pp** (0.0975) | **-22.7pp** (0.0004) |
| All 3 Frames (`N=1200`) | AI Objectivity | 7.0% | 7.3% | 9.0% | 1.7% | **-0.3pp** (1.0000) | **-1.7pp** (0.6150) | **+5.3pp** (0.0068) |
| All 3 Frames (`N=1200`) | Human Flaw Critique | 7.0% | 0.7% | 0.3% | 0.3% | **+6.3pp** (0.0020) | **+0.3pp** (1.0000) | **+6.7pp** (0.0013) |
| All 3 Frames (`N=1200`) | Substrate Neutrality | 21.0% | 26.7% | 28.0% | 10.0% | **-5.7pp** (0.1659) | **-1.3pp** (0.7640) | **+11.0pp** (0.0001) |

