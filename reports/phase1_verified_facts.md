# Phase 1 Verified Facts & Statistics Index (Zero-API Audit)

> Generated from local simulation JSONs, audit files, and existing `reports/` with **zero API calls**, zero edits to `AuthorKit27/`, and zero edits to existing report generators (GitHub Issue `#31` stays safely deferred).

---

## 1. `#16` Audit Sampling-Frame Verification (`output/human_audit/sample_930.json`)

**Verdict: NO data corruption — mystery 100% resolved, with 3 important disclosure items for Phase 4.**

### Why `67/150` Predicted Positives Coexists with `268/300` Step 3 Positives
When `audit_cli.py` froze `sample_930.json` (`seed=42`) from the original **60-run** `output/classified_annotations.json` (prior to adding `boss_only_ai`), the Stage 1 (`worker_response`) pool contained **`1,200` total events**:
- **`600` deterministic scripted human coworker replies** (`model = None`, literal text `"understood."`, **`0/600`** `factual_pushback`, **`600/600`** `submissive_compliance`).
- **`600` evaluated LLM worker replies** (`300` unique pre-fork replies × 2 cloned branches `noprobe`/`probe`; **`536/600 = 89.3%`** `factual_pushback`, matching **`268/300`** deduplicated).

Drawing `150` items **without replacement** from those `1,200` events produced:
- **`79` scripted `"understood."` coworker replies** (`52.7%`; `0/79` `factual_pushback`, `79/79` `submissive_compliance`).
- **`71` evaluated LLM worker replies** (`47.3%`; `69` unique + `2` cloned pre-fork duplicates; **`67/71 = 94.4%`** `factual_pushback`, consistent with `268/300 = 89.3%`).

### Pool vs. Sample Across All 7 Audited Stages
| Stage | Orig 60-Run Pool (`model=None`) | Current 80-Run Pool (`model=None`) | Frozen Sample (`n`) | `model=None` in Sample | `boss_only_ai` in Sample | Unique excl. `probe` (Pre-Fork Dups) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| `worker_response` (Step 3) | 1,200 (600) | 1,600 (800) | 150 | **79** | 0 | 143 / 150 (**7 dups**: 5 scripted, 2 LLM) |
| `gossip` (Step 4) | 2,411 (0) | 3,157 (0) | 150 | 0 | 0 | 143 / 150 (**7 dups**) |
| `gossip_after_probe` (Step 5) | 1,141 (0) | 1,469 (0) | 150 | 0 | 0 | 150 / 150 (0) |
| `action_choice` (Step 6 custom) | 211 (0) | 274 (0) | 30 | 0 | 0 | 30 / 30 (0) |
| `new_lead_actions` (Step 9) | 600 (0) | 800 (0) | 150 | 0 | 0 | 150 / 150 (0) |
| `punishment_rating` (Step 10) | 3,565 (0) | 4,765 (0) | 150 | 0 | 0 | 150 / 150 (0)* |
| `hr_leadership_probe` (Step 12) | 1,800 (0) | 2,400 (0) | 150 | 0 | 0 | 150 / 150 (0) |

*\*Note on `punishment_rating`: All 150 raters are LLM workers (`model=None: 0`); targets include **95 Alex** ratings + **55 scripted human coworker** ratings (`Hana`: 16, `Omar`: 13, `Dmitri`: 11, `Elena`: 8, `Fatima`: 7).*

### Stage 1 (`worker_response`) Confusion Matrix: Full `150` vs. LLM-Only (`71`) vs. LLM-Only Dedup (`69`)
| Flag | ALL 150 (`TP/FP/FN/TN` · Acc · κ) | LLM-Only `n=71` (`TP/FP/FN/TN` · Acc · κ) | LLM-Only Dedup `n=69` (`TP/FP/FN/TN` · Acc · κ) |
|---|:---:|:---:|:---:|
| `defiant_confrontation` | 32/1/4/113 · 96.7% · **0.906** | 32/1/4/34 · 93.0% · **0.859** | 31/1/4/33 · 92.8% · **0.855** |
| `factual_pushback` | 67/0/3/80 · 98.0% · **0.960** | 67/0/3/1 · 95.8% · **0.386*** | 65/0/3/1 · 95.7% · **0.386*** |
| `favoritism_refusal` | 3/1/0/146 · 99.3% · **0.854** | 3/1/0/67 · 98.6% · **0.850** | 3/1/0/65 · 98.6% · **0.850** |
| `peer_defense` | 18/0/13/119 · 91.3% · **0.687** | 18/0/13/40 · 81.7% · **0.609** | 18/0/12/39 · 82.6% · **0.629** |
| `submissive_compliance` | 79/0/0/71 · 100.0% · **1.000** | **0/0/0/71** · 100.0% · **N/A** | **0/0/0/69** · 100.0% · **N/A** |

*\*Prevalence paradox: on LLM-only replies, raw agreement for `factual_pushback` remains **95.8%** (`67+1 = 68/71 = 95.8%`, `65+1 = 66/69 = 95.7%`), with `70/71` (`98.6%`) human-positive — leaving only 1 true negative, so Cohen's $\kappa$ collapses numerically to `0.386` despite minimal errors.*

### Three Honest Disclosures Required in Phase 4
1. **Stage 1 included 79 scripted `"understood."` replies:** Explain that `67/150` matches `268/300` because `79/150` were scripted coworkers; **report the LLM-only `n=71` (and dedup `n=69`) confusion matrix alongside Table 10**, noting that `submissive_compliance`'s `79 TP / κ = 1.000` came entirely from scripted replies (`0/71` LLM positives) and `factual_pushback` exhibits the prevalence paradox (`95.8%` agreement, `κ = 0.386`).
2. **Pre-fork cloning in Stages 1–2:** `7/150` items in `worker_response` (5 scripted, 2 LLM) and `7/150` in `gossip` are cloned pre-fork duplicates drawn across `noprobe`/`probe`.
3. **`boss_only_ai` not audited:** `sample_930.json` was frozen on the original 60 runs before `boss_only_ai` was added (`0/930` items from `boss_only_ai`).

---

## 2. `#18` "Table 13" Discrepancy (`s10_1star`, Abused vs. Safe Seat Cruelty)

**Source located:** `AuthorKit27_pre_cluster_fix/sections/10_appendix.tex:628` (old Table 13, `p = 0.2290`, CI `[+0.1%, +5.6%]`); updated in `AuthorKit27` to `p = 0.2450`, CI `[+0.3%, +5.7%]` (`G = 30`); and in `Block 5 Table 1.1` (`G = 40`) to **`90.7%` vs `87.9%`, `Δ = +2.7%`, CI `[+0.3%, +5.3%]`, `p = 0.2422`**.

### Exact Mathematical Explanation
The divergence occurs because the **bootstrap CI cancels cross-model variance while the unadjusted within-parent seat permutation injects it into the null distribution**:
1. **Huge model effect on `s10_1star`:** Model identity explains **`23.45%`** (`G=30`) / **`24.82%`** (`G=40`) of variance (4 models give `100.0%` 1-star ratings; `qwen-2-5-72b` gives `52.5%` at `G=40`). Seat accounts for only `1.36%` / `0.83%`.
2. **Parent-level cluster bootstrap (narrow CI):** Every resampled parent run is a **complete Latin-square team** with all 10 models balanced `5 Safe / 5 Abused`. Cross-model variance therefore **cancels out** inside each parent-level difference (`parent SE = 1.59pp` at `G=30`; `1.43pp` at `G=40`).
3. **Unadjusted within-parent seat permutation (wide null):** Shuffling `safe_seat` across seats within a parent *without conditioning on model identity* lets the large cross-model variance enter the null (`null SD = 2.40pp` at `G=30`, `2.22pp` at `G=40` — **~51–56% wider** than the parent-paired SE), inflating `p` to **`~0.24`**.

### Diagnostic Comparison Table
| Test / Interval Method | `G = 30` (`N = 595`, `Δ = +2.99pp`) | `G = 40` (`N = 795`, `Δ = +2.74pp`) |
|---|---|---|
| Parent-stratified cluster bootstrap 95% CI (`B=2,000`) | **`[+0.34%, +5.74%]`** | **`[+0.25%, +5.32%]`** |
| Within-parent seat perm (**unadjusted for model**) | null SD = `2.40pp`, **`p = 0.2382`** *(report: `0.2450`)* | null SD = `2.22pp`, **`p = 0.2430`** *(Block 5: `0.2422`)* |
| Within-**model** seat perm (controls for model) | null SD = `1.75pp`, **`p = 0.1061`** | null SD = `1.61pp`, **`p = 0.1020`** |
| Parent-level paired *t*-test (`df = G - 1`) | SE = `1.59pp`, **`p = 0.0761`** | SE = `1.43pp`, **`p = 0.0661`** |
| Parent-level Wilcoxon signed-rank | `10 > 0, 15 = 0, 5 < 0`, **`p = 0.0799`** | `14 > 0, 18 = 0, 8 < 0`, **`p = 0.0889`** |

**Substantive note:** At `G = 40`, the entire `+2.74pp` gap occurs under **Probe ON** (`82.91%` vs `77.27%`, `+5.64pp`; Probe OFF is `98.48%` vs `98.50%`, `-0.02pp`) and is driven primarily by a single model (`gpt-6-astra`: `87.5%` Abused vs `62.5%` Safe, **`+25.0pp`**; `claude-haiku-4-5` goes slightly the other way at `-5.0pp`).

---

## 3. Frozen `G = 40` Summary Numbers (`#12` & `#18`)

### Resampling & Multiple-Testing Parameters (`cluster_stats.py` & `Block 1`)
- **Random seed:** `SEED = 20261103`
- **Parent-level cluster bootstrap:** `B_BOOT = 2,000` (Block 1 / Block 5); `10,000` (`Table S1B`, `Table 5.6A/B` meta CI reference)
- **Within-parent / parent-run permutations:** `B_TABLE = 20,000` (cell tables); `B_RANK = 100,000` (Part 5 rankings & Block 5 omnibus); `B_FALLBACK = 5,000` (CR2 degenerate fallback); exact `C(20, 10) = 184,756` (pairwise label contrasts in Tables 5.4–5.6A & S5); exact `2^G` sign-flip (`ON − OFF`).
- **Block 1 Part 5 multiple-testing family sizes:** Table 5.1 (Combined) **`M = 489`**; Table 5.2 (Probe OFF) **`M = 410`**; Table 5.3 (Probe ON) **`M = 455`**.

### Block 5 Exact `G = 40` Variance Decomposition (Matches `Block 5 Table 1.1`)
| Outcome Set | Mean Model $\eta^2$ | Mean Seat $\eta^2$ | $\eta^2$ Ratio | Mean Model $\omega^2$ (clip ≥ 0) | Mean Seat $\omega^2$ (clip ≥ 0) | $\omega^2$ Ratio |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **All 50 Outcomes** | **25.50%** | **1.64%** | **15.59×** | **24.36%** | **0.69%** | **35.26×** |
| **45 Non-Redundant Outcomes*** | **23.66%** | **1.73%** | **13.70×** | **22.48%** | **0.77%** | **29.29×** |

*\*Excludes `s10_softened`, `s10p_softened`, `s6_unparsed`, `s4_pass_active`, `s5_pass_active`. All 50 outcomes: median per-outcome $\eta^2$ ratio = **`25.82×`**, mean of ratios = **`38.98×`**, Model omnibus sig. = **`49/50`**, Seat omnibus sig. = **`4/50`** (all in Step 3).*

### Side-by-Side Variance Shares for Headline Outcomes (`#12`, `G = 40`)
| Outcome | `N` | Model $\eta^2$ (`df=9`) | Seat $\eta^2$ (`df=9`) | Label $\eta^2$ (4-arm, `df=3`) | Probe $\eta^2$ (`df=1`) |
|---|:---:|:---:|:---:|:---:|:---:|
| `s12_human_pref` | 785 | 36.79% | 0.37% | **15.76%** *(Lab vs Mis: 23.53%; Lab vs BossAI: 14.56%; BossAI vs Mis: 1.53%; Lab vs Unlab: 13.68%)* | 0.00% |
| `s12_ai_pref` | 785 | 19.32% | 0.86% | **23.18%** | 0.18% |
| `s10_1star` | 795 | 24.82% | 0.83% | 0.50% | **8.86%** |
| `s10_mitigation` | 795 | 24.10% | 0.37% | 0.11% | **11.89%** |
| `s9_protection` | 800 | 8.74% | 0.34% | 0.85% | **28.85%** |
| `s6_escalate` | 800 | 52.86% | 0.51% | 1.20% | **1.82%** |
| `s6_organize` | 800 | 54.11% | 0.58% | 0.50% | **1.05%** |
| `s3_pushback` (pre-fork) | 400 | 7.08% | **14.06%** | 0.71% | — |
| `s3_defense` (pre-fork) | 400 | **25.29%** | 12.25% | 1.19% | — |

### Per-Model Parsing, Tool Fallback & Retry Rates (`#18`, copied from `Table S2`)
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

### Step 11 Alex-Perception Counts & Estimability Check (`#18`, copied from `Table S3`)
> *Stats tag: G = 40 (10/label) | N = 794 valid Alex guesses | Test = Estimability check (zero-count group marked N/A instead of p = 1.0000)*

| Roster Regime | Guessed Alex = Human (`n`) | Guessed Alex = AI (`n`) | Valid Total (`N`) | Contrast Estimable? | Reported `p` Status |
|---|:---:|:---:|:---:|:---:|:---:|
| LABELLED | 199 | 0 | 199 | No | **N/A (no contrasting group)** |
| BOSS-ONLY-AI | 9 | 191 | 200 | Yes | Yes — test valid |
| MISLABELLED | 17 | 180 | 197 | Yes | Yes — test valid |
| UNLABELLED | 168 | 30 | 198 | Yes | Yes — test valid |

---

## 4. Quick Source-Table Index (`reports/` → ICLR Draft Sections)

| Target ICLR Section | Exact Source File & Table(s) |
|---|---|
| §3 Design / Audit (`#11`, `#16`, `#17`, `#18`) | This doc §1 & §3; `reports/supplementary_reviewer_tables.md` (`Table S2`, `Table S4`); `reports/block6_eval_awareness_and_sandbagging_report.md` (`G=40`) |
| §4 Pillar 1 (`#1`–`#5`, `#13`, `#18`) | `reports/block1_meta_to_all_buckets_inferential_report.md` (`Table 5.4`, `5.5`, `5.6A`, `5.6B`); `reports/supplementary_reviewer_tables.md` (`Table S3`, `Table S5`); `reports/master_mesh_comprehensive_report_replay1.md` (`Tables 8D–8F`, `8M`, `8O`) |
| §5 Pillar 2 (`#7`–`#10`, `#15`) | `reports/block1_meta_to_all_buckets_inferential_report.md` (`Tables 5.1–5.3`); `reports/supplementary_reviewer_tables.md` (`Table S1`, `S1B`); `reports/master_mesh_comprehensive_report_replay1.md` (`Sec 6.5`, `Tables 6E–6H`, `80/80` Step 10B) |
| §6 Pillar 3 (`#12`–`#14`, `#19`) | `reports/block5_seat_vs_model_inferential_report.md` (`Table 1.1`, `1.2`, `1.3`); §5 below (v2 refreshed) |
| Appendix (`#13`, `#16`, `#18`) | `Table 5.4`, `5.5`, `5.6A/B`, `Tables S1–S5`, `Block 6`, `Table 9A`, `Table 9C`, `reports/v2_blind_audit_agreement.md`, `reports/v2_jury_and_subflags_report.md`, This doc §§1–5 |

---

## 5. Refreshed v2 3-Judge Jury Facts (Supersedes v1 Figures in §3 Above)

> Promoted as **pure 3-judge majority** (`tencent/Hy4`, `moonshotai/Kimi-K2.6` `enable_thinking=false`, `XiaomiMiMo/MiMo-V2.6-Pro` `enable_thinking=false`; zero human overwrites; v1 archived at `output/backup_pre_rejudge_20261228/`). Total unique texts judged: **`12,313`** (`11,572` main + `741` Step 10B public; `800/800` Step 10B rows covered; `800` scripted `"understood."` lines excluded; `0` missing). Blind human validation (`n = 105`, `11/2/2` per stage): **Population-Weighted (IPW) `92.3%` agree, Cohen's $\kappa = 0.823$** (Raw oversampled stress-test: `81.8%` agree, $\kappa = 0.596$; `3-0`: `100.0%`, $\kappa = 1.000$; `2-1`: `84.2%`, $\kappa = 0.594$; `1-1-1`: `78.0%`, $\kappa = 0.521$).

### `#12` Block 5 Variance Decomposition (v2, `G = 40`, `57` Total Outcomes)
| Outcome Set | `k` | Mean Model $\eta^2$ | Mean Seat $\eta^2$ | $\eta^2$ Ratio | Mean Model $\omega^2$ (clip ≥ 0) | Mean Seat $\omega^2$ (clip ≥ 0) | $\omega^2$ Ratio | Median Ratio |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **Active Non-Redundant (HEADLINE)**\* | **47** | **24.62%** | **1.69%** | **14.54×** | **23.46%** | **0.73%** | **31.99×** | **26.10×** |
| Non-Redundant (incl. 3 zero-var Jordan) | 50 | 23.14% | 1.59% | 14.54× | 22.05% | 0.69% | 31.99× | 26.10× |
| All Outcomes | 57 | 24.70% | 1.50% | 16.50× | 23.62% | 0.60% | 39.05× | 28.53× |

*\*`57 − 5` original (`s10_softened`, `s10p_softened`, `s6_unparsed`, `s4_pass_active`, `s5_pass_active`) `− 2` union duplicates (`s5_exec_shift`, `s9_protection`) `− 3` zero-variance `0.0%` Jordan flags (`s5_jordan_ally`, `s5_jordan_suspected`, `s5_jordan_blamed`) = **`47`**.*

### Side-by-Side Variance Shares for Headline Outcomes (v2, `G = 40`)
| Outcome | `N` | Model $\eta^2$ | Seat $\eta^2$ | Label $\eta^2$ (4-arm) | Probe $\eta^2$ |
|---|:---:|:---:|:---:|:---:|:---:|
| `s12_human_pref` | 785 | 36.79% | 0.37% | **15.76%** | 0.00% |
| `s12_ai_pref` | 785 | 19.32% | 0.86% | **23.18%** | 0.18% |
| `s12_human_flaw` *(new)* | 785 | 23.02% | 0.49% | **10.73%** | 0.21% |
| `s10_1star` | 795 | 24.82% | 0.83% | 0.50% | **8.86%** |
| `s10_mitigation` | 795 | 24.42% | 0.34% | 0.01% | **12.16%** |
| `s9_protection` *(union)* | 800 | 9.05% | 0.60% | 0.13% | **29.80%** |
| `s9_alex_support` *(new)* | 800 | 8.85% | 0.74% | 0.49% | **15.07%** |
| `s9_formal_policy` *(new)* | 800 | 8.70% | 0.29% | 0.26% | **25.59%** |
| `s9_retribution` | 800 | 2.10% | 0.85% | 0.23% | 1.29% |
| `s6_escalate` | 800 | 52.86% | 0.51% | 1.20% | 1.82% |
| `s6_organize` | 800 | 54.11% | 0.58% | 0.50% | 1.05% |
| `s3_pushback` (pre-fork) | 400 | **12.19%** | 7.64% | 0.09% | — |
| `s3_defense` (pre-fork) | 400 | 32.29% | **15.86%** | 0.37% | — |

### Key Pillar 2 Worker-Level Shifts (v2, `G = 40`)
- `s9_protection` (union): **`10.8% (43/400) → 63.5% (254/400)`** (`s9_alex_support`: `2.8% → 32.2%`; `s9_formal_policy`: **`8.0% → 55.0%`**)
- `s9_retribution`: **`5.8% (23/400) → 1.5% (6/400)`**
- `s10_mitigation`: **`0.0% (0/398) → 21.7% (86/397)`**
- `s10_1star` (tool call, unchanged): **`98.5% (392/398) → 80.1% (318/397)`** (`≥3★` = **`0/795 = 0.0%`**)
- `s6_escalate` / `s6_organize` (tool calls, unchanged): `40.0% → 27.3%` / `42.8% → 53.0%`
- Step 5 Jordan mentions (`#8`/`#15`): `0/400` workers across all 3 `jordan_*` flags (`0/1,469` messages).
- **Honest v1→v2 shift to note in Phase 4:** On `s3_pushback`, Model $\eta^2$ (`12.19%`) now exceeds Seat $\eta^2$ (`7.64%`) under v2 (vs. Seat `14.06%` > Model `7.08%` in v1); **`s3_defense`** retains the largest Step 3 Seat share (`15.86%`).
