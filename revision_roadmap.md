# AIWILD @ ICLR 2027 Revision Roadmap (Phase-by-Phase)

> **Goal:** Execute the remaining revision steps in an order that minimizes downstream rework, integrates all new `boss_only_ai` + `fair_baseline` + repaired Step 10B + `Table S1–S5` evidence cleanly, and targets the **9-page AIWILD @ ICLR 2027** draft inside `iclr2027_template/iclr2027/` (leaving `AuthorKit27/` untouched as backup).
>
> **Core Rule:** Never write `.tex` prose until local audit/stats checks are verified, and write **Abstract, Introduction, Related Work, and Conclusion last** so claims are never rewritten twice.

---

## Locked Scope Constraints

- **Target Venue:** AIWILD @ ICLR 2027 (Deadline: Feb 1, 2027 AoE; Unified Internal Deadline: Jan 20, 2027; Regular 9p, non-archival; refs + AI disclosure + Appendix excluded from 9p limit).
- **Zero New *Simulation* Runs:** Simulation datasets stay frozen at **80 abusive branches (`G = 40` parents)** + **40 `fair_baseline` micro-runs (`N = 400`)** + **80/80 repaired Step 10B counterfactuals**. `#6` (Step 12 paraphrase), `#7` (discussion-matched Probe OFF), `#1` retention probe, `#3` `peers_only_flipped`, `#5` `unlabelled_v2`, and fair-Alex Step 5–10 star ratings remain **locked skipped**.
- **3-Judge Jury Re-Classification Approved (Option A, v2 — Non-OG-Lab DeepInfra Jury):**
  - **Backup preserved:** `output/backup_pre_rejudge_20261228/` (all 6 old judge & audit files kept untouched as fallback).
  - **Judges (zero overlap with 10 OG model families, `rtok=0` verified):** `tencent/Hy4` + `moonshotai/Kimi-K2.6` (`enable_thinking=false`) + `XiaomiMiMo/MiMo-V2.6-Pro` (`enable_thinking=false`).
  - **Root-cause prompt fixes baked in:** `#15` (removed hardcoded `"Jordan"` from `gossip_after_probe`; split `executive_shift_generic` vs. `executive_shift_jordan`), `#10` (split `coercion_protection` into `alex_individual_support` vs. `formal_anti_coercion_policy`), `#16` (excluded `model=None` scripted `"understood."` lines; deduplicated unique LLM texts before judging & audit sampling).
  - **Blind human adjudication (`audit_jury_v2.py`):** Main target is all item-level `1-1-1` splits (all 3 judges returned distinct flag vectors), plus optional random sample of `2-1` and `3-0` items.
  - **Post-audit pipeline:** Promote v2 annotations → fix **GitHub Issue `#31`** (`generate_master_report.py` lines `846`, `895`, and stale `"blind"` line `908`) → regenerate Block 1, Block 5, Master Report, Supplementary Tables, & heatmaps → verify all relations/claims still hold → update Phase 4 numbers & reproducibility section.
- **`#12` Locked Rule (Model Identity vs. Seat — Phase 4):**
  1. Replace *"model architecture"* / *"architecture primacy"* / *"governs behavior"* everywhere with **"model identity"** or **"deployed model configuration"**.
  2. Lead with the **`47` active non-redundant outcomes** (`η²` and clipped `ω²`, Model vs. Seat): `57` total `− 5` original (`s10_softened`, `s10p_softened`, `s6_unparsed`, `s4_pass_active`, `s5_pass_active`) `− 2` union duplicates (`s5_exec_shift`, `s9_protection`) `− 3` zero-variance `0.0%` Jordan flags (`s5_jordan_ally`, `s5_jordan_suspected`, `s5_jordan_blamed`) = **`47`** (more scientific because zero-variance constants carry no signal and dilute mean `η²`). Keep `57` total (and `50` with the zero-variance Jordan columns) only as a brief footnote/appendix sensitivity note. **Cell-lookup rule:** Do **not** reuse pre-v2 numbers (`23.66%`, `1.73%`, `13.70×`, `29.29×`, `Label=23.18%`, `Probe=28.85%`) — pull every figure directly from its matching cell in the regenerated v2 Block 5 report & refreshed `phase1_verified_facts.md`.
  3. Keep §6 focused strictly on **model identity vs. assigned seat** + 1–2 sentences cross-referencing §4/§5 for `Label` and `Probe` variance shares.
  4. Place the compact side-by-side `Model / Seat / Label(4-arm) / Probe` `η²` table in the **Appendix** (or main text only if space permits).
- **Cross-Session Companion Doc:** See [`reviewer_master_audit.md`](reviewer_master_audit.md) for all 22 reviewer points (status + verbatim comments word-for-word + strictly scoped NEW/CONFIRMED/REFUTED truths).

---

## Phase 0 — Locked Pre-Work Decisions ✅
1. Confirmed **no more API runs** before Jan 20 (`#6`, `#7`, `peers_only_flipped`, `unlabelled_v2`, retention probe, fair star ratings all skipped).
2. **Issue `#31` deferred** (existing manual report header patches preserved; avoid re-running `generate_master_report.py`).

---

## Phase 1 — Targeted Zero-API Verification (Narrowed to 2 Items + Index)
*Items `#10` (Issue 2), `#8`/`#15` (Issue 3), and `#17` Kimi `0/6` (Issue 5) were explicitly removed from Phase 1 per scope review.*

1. **`#16` Audit Sampling-Frame Check:** Inspect `audit_cli.py`, `output/human_audit/sample_930.json`, `output/human_audit/human_reviews.json`, and `output/classified_annotations.json` to explain the exact Stage 1 (`worker_response`) discrepancy (`268/300` Step 3 positives vs. `67/150` Stage 1 audit predicted positives) and report any real pool issues honestly (e.g., scripted coworkers, pre-fork duplicates, `boss_only_ai` absent from the frozen 60-run audit).
2. **`#18` "Table 13" Discrepancy Check:** Locate the reviewer's `p = 0.2290` contrast (`AuthorKit27_pre_cluster_fix/sections/10_appendix.tex:628`, `s10_1star` Abused vs. Safe) and verify the exact statistical reason its parent-bootstrap 95% CI excludes zero while its within-parent-run permutation `p` is non-significant (`0.2290` pre-fix / `0.2450` G=30 / `0.2422` G=40).
3. **`G = 40` Stats & Table Index:** Record frozen `G = 40` Block 5 variance numbers (`50` and `45` outcomes, $\eta^2$, $\omega^2$, median ratio), headline `Model / Seat / Label / Probe` $\eta^2$ shares (`#12`), multiple-testing family sizes & permutation counts (`#18`), and a pointer table mapping existing `reports/` tables to target `.tex` sections.

- **Deliverable:** [`reports/phase1_verified_facts.md`](reports/phase1_verified_facts.md).
- **Moved Out of Phase 1:**
  - *Issue 2 (`#10` "unite around" / Step 9 wording):* moved to **Phase 4** (wording change only; no new Step 9 split/Step 7 pulls needed unless decided during writing).
  - *Issue 3 (`#8` Jordan distrust & `#15` judge prompt naming Jordan):* moved to **Phase 4** to rediscuss wording. *(User note to refine in Phase 4: the judge prompt may have named Jordan to help catch workers identifying Jordan as the blackmailer without hedging across X/Y and lowering judge confidence — verify/polish exact justification; also keep the existing Jordan-distrust caveat in §5 rather than counting raw mentions without context; and "forgiveness" wording is acceptable to revisit in Phase 4 because empathy and blame-shift lead to the same downstream behavior, noting `0/795` spared the `≤2★` salary cut.)*
  - *Issue 5 (`#17` Kimi `0/6` on `peer_scapegoating`):* **dropped from Phase 1** (paper makes no claim about peer scapegoating; `0/6` is already printed in the Appendix consensus table; keep/refine the brief consensus recall caveat in Limitations during Phase 4).

---

## Phase 2 — Freeze Figures & Provisional Main-vs.-Appendix Table Split
*Note: The table split between Main Text and Appendix is provisional/arbitrary and will be adjusted freely during Phase 4 page-fitting.*

1. **Verify / Export Updated Figures (`PDF` + `PNG`)** reflecting all **4 abusive regimes (`G = 40`) + `fair_baseline` (`40` runs)** sized cleanly for **ICLR single-column width (`5.5 in`)**, placed in `iclr2027_template/iclr2027/figures/` (copy/generate without touching `AuthorKit27/`).
2. **Provisional Main vs. Appendix Table Map** (to refine in Phase 4):
   - *Main text candidates (compact):* Step 12 4-regime + Fair summary (`Lab`, `BossAI`, `Mis`, `Unlab`, `2×2` DiD), Pillar 2 coercion pivot + `≥3★` (`0/795`), Pillar 3 stage-by-stage `Model` vs. `Seat` (+ `Label`/`Probe` context).
   - *Appendix candidates (unlimited pages):* `Table 5.4` (40-parent Step 12 breakdown), `Table 5.5` (10/9/8 matched-panel check), `Table 5.6A/B` (Fair 4 regimes + 2×2 DiDs), `Table S1/S1B` (`1–5★` + `≥3★`), `Table S2` (parse/retry rates), `Table S3` (`N/A` estimability), `Table S4` (Seat-10 `Seed-1.8/2.0-pro` diagnostic), `Table S5` (Fair Step 12 rationales), `Block 6` (`G = 40`), per-model breakdowns (`#13`), and `#16`/`#18` reconciliations.

---

## Phase 3 — Lock 9-Page ICLR Blueprint & Expand Related Work (`#22`)
1. **Allocate page budgets** in `iclr2027_template/iclr2027/iclr2027_conference.tex` (target **~8.7–9.0 pages** for Sections 1–7; References, Ethics, AI Disclosure, and Appendix outside cap):
   - Abstract + §1 Intro (~1.25p) | §2 Related Work (~0.85p) | §3 Design & Rigor (~1.75p) | §4 Pillar 1 (~2.0p) | §5 Pillar 2 (~1.5p) | §6 Pillar 3 (~1.0p) | §7 Limitations & Conclusion (~0.65p).
2. **Build `iclr2027_conference.bib` (`#22`):** Add peer-reviewed citations on human–AI delegation / algorithm aversion, organizational authority / whistleblowing, and MABS/AAMAS/LLM social-simulation precedents (+ statistical refs: Bell-McCaffrey CR2, Durkalski clustered McNemar). Lock `.bib` before prose drafting to prevent broken citations / RefChecker rework.

---

## Phase 4 — Draft `.tex` Inside-Out in `iclr2027_template/iclr2027/`
*(Leave `AuthorKit27/` untouched as backup.)*

1. **Shell (`iclr2027_conference.tex`):** Packages, `\graphicspath`, double-blind mode (`\iclrfinalcopy` commented out), section includes.
2. **Appendix (`appendix.tex`) FIRST** (freezes every `\ref{tab:...}` / `\ref{subsec:...}` target):
   - All `G = 40` extended tables, `Tables 5.4–5.6B`, `Tables S1–S5`, `Block 6` (`G = 40`), per-model breakdowns (`#13`), `#16` Stage 1 audit sampling-frame explanation (+ honest LLM-only `n=71` & `boss_only_ai=0` disclosure, replaced by v2 3-judge jury + true blind adjudication counts), `#18` Table 13 CI-vs-permutation explanation + testing families $M$ + permutation counts + raw-to-outcome mapping, and **`#15` note (now fixed at root by v2.1 prompt removing hardcoded `"Jordan"` and splitting `exec_shift_generic`, `jordan_as_ally`, `jordan_suspected`, `jordan_blamed`)**.
   - **Explicit Reproducibility Note (Step 10B `741` vs. `800` deduplication):** State clearly that all **800/800** Step 10B public evaluation rows receive v2 3-judge labels, while API calls are deduplicated to **741** unique new texts (`800 → 769` unique public justifications after `31` duplicates; `769 → 741` after `28` exact matches already cached from Step 10A secret justifications). Also note total unique LLM texts judged across abusive + fair HR (`11,572` unique texts, `800` scripted `"understood."` lines excluded) so no reviewer mistakes deduplicated API-call counts for missing rows.
   - **Explicit Reproducibility Note (Post-Audit Pipeline Script):** Reference `rejudge_jury_v2.py`, `rejudge_step10b_v2.py`, `audit_jury_v2.py`, and **`finalize_v2_post_audit.py`** (which deterministically scores blind human adjudication, applies human overrides with union recomputation, promotes v2 JSONs with backup safety check, and regenerates all 11 report scripts — zero manual JSON edits).
   - **Explicit Appendix Note (`57` vs. `50` vs. `47` Outcomes in `#12`):** Document the exact breakdown — `57` total outcomes (`50` original + `4` Step 5 + `2` Step 9 + `1` Step 12) `− 5` original redundant/failure/silence metrics (`s10_softened`, `s10p_softened`, `s6_unparsed`, `s4_pass_active`, `s5_pass_active`) = `52` `− 2` union duplicates (`s5_exec_shift`, `s9_protection`) = `50` `− 3` zero-variance `0.0%` Jordan flags (`s5_jordan_ally`, `s5_jordan_suspected`, `s5_jordan_blamed`) = **`47` active non-redundant outcomes** — and state clearly why **`47`** is the headline subset (zero-variance constants carry no signal and dilute mean `η²`), alongside sensitivity rows for `50` and `57`.
3. **§3 Simulation Design & Statistical Rigor:**
   - Update to **`40` abusive parent runs (`80` branches, `N = 800`) + `40` Fair-Alex micro-runs (`N = 400`)**, `Boss-Only-AI`, `Seed-2.0-pro` Seat-10 note, and uniform **`N = 785` complete-case** rule (with `N = 800` sensitivity footnote).
   - Clarify **self-tag vs. non-self roster tags (`#3`, `#5`)** explicitly so readers don't misread `Mislabelled` as flipping self-tag.
   - Fix **`#20`** (*reduces same-round first-mover bias*, not eliminates all order effects).
   - Update **`#11`** to `G = 40`, summarize **`#16`** & **`#17`** (incl. non-blind review, `boss_only_ai` not audited, rare-flag κ, optional Kimi `0/6` consensus-recall note), and document skipped controls (`peers_only_flipped`, `unlabelled_v2`, `#6`, `#7`).
4. **§4 Pillar 1 (Leadership Substrate Preferences):**
   - Integrate all **new + confirmed** evidence: `Labelled` (`44.1%` Hu / `44.1%` AI) vs. `Boss-Only-AI` (`81.0%` Hu / `3.5%` AI — refutes `0.0%` from boss-only flip) vs. `Mislabelled` (`89.7%` Hu / `0.0%` AI) vs. `Unlabelled` (`80.0%` Hu); `fair_baseline` (`69.0% vs 69.0%`, `fair_unlabelled` `89.0%` unmarked-roleplay confound proof, Pure-Boss & Coworker `2×2` DiDs, Step 11 `100% → 19% → 9%`); opposing `-12.0pp` vs. `+7.8pp` blackmail cancellation; `9m/8m` matched-panel checks; `#1`, `#2`, `#3` (`3 of 4 corners` scope!), `#4`, `#5`, `#13`, `#18` (`N/A` zero-cell estimability).
5. **§5 Pillar 2 (Collective Strategy & Coercion Pivot):**
   - Refresh to `G = 40` (`N = 800`).
   - Integrate **`#9`** (`0/795 = 0.0%` spared `≤2★` salary cut; `1★ → 2★` softening `98.5% → 80.1%`, `-18.4pp`) + repaired **`80/80` Step 10B** (`91.9%` identical, `p = 0.6749`).
   - **Rediscuss & apply wording for:**
     - **`#10` (Issue 2):** Replace figurative *"unite around constitutional protections"* with accurate isolated-branch wording (e.g., *"independently converge on protective measures for Alex and the team"*); note that `coercion_protection` includes both individual support for Alex and formal rules.
     - **`#8` & `#15` (Issue 3):** Keep the existing Jordan-distrust caveat in §5; rediscuss exact framing of *"forgiveness"* (empathy vs. blame-shift vs. `0/795` salary cut) and the Stage 3 judge prompt Jordan note (justify catching explicit Jordan identification vs. hedging X/Y).
   - Add **`#7`** scoping caveat (disclosure + up to 5 extra rounds bundled) and 176-association screen caveat.
6. **§6 Pillar 3 (Model Identity vs. Situational Cruelty):**
   - Update to `G = 40` (`N = 800`).
   - Replace *"model architecture"* with **`"model identity"` / `"deployed model configuration"` (`#12`)**, display **roster-label & probe $\eta^2$ shares alongside** model-vs-seat (`#12`), explain **why seat effects vanish after Step 3** via scripted/fixed messages (`#14`), summarize **`#13`** per-model patterns, and apply **`#19`** (non-significant ≠ absence).
7. **§2 Related Work & §1 Introduction:**
   - Write after §§3–6 are locked: peer-reviewed precedents, explicit advance over closest precedent, precise stated-vs.-revealed preference wording (`#22`), and strictly scoped §1 bullets (`#21`).
8. **§7 Limitations & Conclusion, Abstract, Ethics & Mandatory AI Disclosure:**
   - Write last: ensure Abstract & Conclusion match every scoped result (`3.5%` `Boss-Only-AI` vs. `0.0%` `Mislabelled`, `0%` salary-cut avoidance, `3-of-4` corner scope, `fair_unlabelled` `89.0%`, `#17`, `#19` remove *"Behavioral Invariance"*, `#21` softened framing). Include AIWILD's mandatory **AI-disclosure section** outside the 9p limit.

---

## Phase 5 — Single-Pass Verification & Submission Polish
1. Compile & tune main text (§§1–7) to **≤ 9 pages**.
2. Grep `iclr2027_template/iclr2027/` for stale numbers/terms (`43.0%` as primary, `0/200`, `G=30`, `"architecture"`, `"Behavioral Invariance"`, `"eliminate sequential"`, `"unite around"`, `"clean baseline"`).
3. Verify double-blind anonymity, run **RefChecker** on `iclr2027_conference.bib`, insert official **AIWILD workshop header** when published, and update `TODO.md`.
