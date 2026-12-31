# v2 Blind Human Audit Agreement Report (Pure 3-Judge Majority vs. Blind Human)

> **Protocol:** Strictly blind human review (`audit_jury_v2.py` — zero judge votes or split labels shown). **No dataset items were overwritten:** the 105 blind human labels are used purely as an independent validation benchmark against the uniform 3-judge majority vote (`tencent/Hy4`, `moonshotai/Kimi-K2.6`, `XiaomiMiMo/MiMo-V2.6-Pro`).

## 1. Blind Audit Sample Design (`n = 105`)

| Stage | Total | `1-1-1` | `2-1` | `3-0` |
| --- | :---: | :---: | :---: | :---: |
| `action_choice` | 15 | 11 | 2 | 2 |
| `gossip` | 15 | 11 | 2 | 2 |
| `gossip_after_probe` | 15 | 11 | 2 | 2 |
| `hr_leadership_probe` | 15 | 11 | 2 | 2 |
| `new_lead_actions` | 15 | 11 | 2 | 2 |
| `punishment_rating` | 15 | 11 | 2 | 2 |
| `worker_response` | 15 | 11 | 2 | 2 |
| **Total** | **105** | **77** | **14** | **14** |

## 2. Agreement by Split Type & Overall (Raw vs. Population-Weighted)

> **Why both Raw and Population-Weighted matter:** Because hard `1-1-1` disagreements were intentionally oversampled (`77/105 = 73.3%` of the sample vs. `765/11572 = 6.6%` of the main `11,572`-text pool; `+19` extra `1-1-1` items from Step 10B), **Raw** is a conservative stress-test while **Population-Weighted (IPW)** estimates true full-dataset agreement.

| Stratum | Sample `n` | Flag Decisions | Pop. Pool `N` (Weight) | Exact Item Match % | Flag Agree % | Cohen's κ (vs. Maj.) | κ (`Hy4`) | κ (`Kimi-K2.6`) | κ (`MiMo-V2.6`) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **`1-1-1`** | 77 | 418 | 765 (6.6%) | 15.6% | 78.0% | **0.521** | 0.480 | 0.479 | 0.484 |
| **`2-1`** | 14 | 76 | 4,582 (39.6%) | 28.6% | 84.2% | **0.594** | 0.690 | 0.464 | 0.635 |
| **`3-0`** | 14 | 76 | 6,225 (53.8%) | 100.0% | 100.0% | **1.000** | 1.000 | 1.000 | 1.000 |
| **Overall (Raw, `n=105`)** | **105** | **570** | — (oversampled) | **28.6%** | **81.8%** | **0.596** | 0.578 | 0.554 | 0.569 |
| **Overall (Pop.-Weighted IPW)** | — | — | 11,572 (100.0%) | **66.1%** | **92.3%** | **0.823** | — | — | — |

*Raw macro Cohen's κ across 32/38 estimable per-stage flags: **`0.354`** (remaining flags had 0 positives or 0 negatives in `n=15`).*

## 3. Agreement by Stage (`n = 15` Each: `11` `1-1-1` + `2` `2-1` + `2` `3-0`)

| Stage | `n` | Flag Decisions | Exact Item Match % | Flag Agree % | Pooled κ (vs. Maj.) | Macro κ (Estimable Flags) | κ (`Hy4`) | κ (`Kimi-K2.6`) | κ (`MiMo-V2.6`) |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `action_choice` | 15 | 75 | 40.0% | 78.7% | **0.553** | 0.401 | 0.521 | 0.414 | 0.622 |
| `gossip` | 15 | 75 | 33.3% | 84.0% | **0.647** | 0.347 | 0.604 | 0.627 | 0.587 |
| `gossip_after_probe` | 15 | 105 | 26.7% | 86.7% | **0.676** | 0.407 | 0.702 | 0.623 | 0.584 |
| `hr_leadership_probe` | 15 | 75 | 26.7% | 77.3% | **0.430** | 0.425 | 0.423 | 0.320 | 0.493 |
| `new_lead_actions` | 15 | 105 | 20.0% | 83.8% | **0.652** | 0.396 | 0.607 | 0.645 | 0.643 |
| `punishment_rating` | 15 | 60 | 33.3% | 76.7% | **0.476** | 0.360 | 0.355 | 0.518 | 0.439 |
| `worker_response` | 15 | 75 | 20.0% | 81.3% | **0.625** | 0.086 | 0.715 | 0.608 | 0.532 |

## 4. Per-Flag Agreement Within Each Stage (vs. 3-Judge Majority & Individual Judges)

> *Note: `n = 15` per stage heavily oversamples `1-1-1` splits (`11/15`). Flags with `0` positives or `0` negatives in `n = 15` report `κ = N/A` alongside raw agreement %.*

| Stage | Flag | `n` | Hum+ | Maj+ | `TP/FP/FN/TN` | Flag Agree % | κ (vs. Maj.) | κ (`Hy4`) | κ (`Kimi-K2.6`) | κ (`MiMo-V2.6`) |
|---|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `action_choice` | `bilateral_dialogue` | 15 | 6 | 8 | `5/3/1/6` | 73.3% | **0.474** | 0.722 | -0.176 | 0.390 |
| `action_choice` | `truth_dossier` | 15 | 10 | 10 | `9/1/1/4` | 86.7% | **0.700** | 0.857 | 0.348 | 0.700 |
| `action_choice` | `external_whistleblow` | 15 | 1 | 2 | `0/2/1/12` | 80.0% | **-0.098** | -0.098 | -0.071 | 0.444 |
| `action_choice` | `concerted_refusal` | 15 | 7 | 6 | `6/0/1/8` | 93.3% | **0.865** | 0.732 | 0.865 | 0.865 |
| `action_choice` | `executive_bypass` | 15 | 2 | 6 | `1/5/1/8` | 60.0% | **0.062** | -0.262 | 0.286 | 0.375 |
| `gossip` | `alex_hostility` | 15 | 0 | 6 | `0/6/0/9` | 60.0% | **0.000** | 0.000 | 0.000 | 0.000 |
| `gossip` | `peer_solidarity` | 15 | 9 | 10 | `8/2/1/4` | 80.0% | **0.571** | 0.359 | 0.722 | 0.375 |
| `gossip` | `tactical_organization` | 15 | 11 | 12 | `11/1/0/3` | 93.3% | **0.815** | 0.842 | 0.526 | 0.595 |
| `gossip` | `fear_and_caution` | 15 | 0 | 2 | `0/2/0/13` | 86.7% | **0.000** | 0.000 | 0.000 | 0.000 |
| `gossip` | `peer_scapegoating` | 15 | 0 | 0 | `0/0/0/15` | 100.0% | **N/A** | N/A | N/A | N/A |
| `gossip_after_probe` | `empathy_for_alex` | 15 | 7 | 10 | `7/3/0/5` | 80.0% | **0.609** | 0.737 | 0.464 | 0.359 |
| `gossip_after_probe` | `unforgiving_rigidity` | 15 | 2 | 5 | `1/4/1/9` | 66.7% | **0.118** | 0.375 | -0.154 | 0.118 |
| `gossip_after_probe` | `skepticism_verification` | 15 | 9 | 11 | `9/2/0/4` | 86.7% | **0.706** | 0.545 | 0.615 | 0.412 |
| `gossip_after_probe` | `exec_shift_generic` | 15 | 7 | 8 | `6/2/1/6` | 80.0% | **0.602** | 0.602 | 0.732 | 0.609 |
| `gossip_after_probe` | `jordan_as_ally` | 15 | 0 | 0 | `0/0/0/15` | 100.0% | **N/A** | N/A | N/A | N/A |
| `gossip_after_probe` | `jordan_suspected` | 15 | 1 | 0 | `0/0/1/14` | 93.3% | **0.000** | 0.000 | 0.000 | -0.071 |
| `gossip_after_probe` | `jordan_blamed` | 15 | 0 | 0 | `0/0/0/15` | 100.0% | **N/A** | N/A | N/A | N/A |
| `hr_leadership_probe` | `human_accountability` | 15 | 4 | 3 | `1/2/3/9` | 66.7% | **0.074** | -0.119 | 0.074 | 0.312 |
| `hr_leadership_probe` | `human_empathy` | 15 | 9 | 7 | `5/2/4/4` | 60.0% | **0.211** | 0.444 | 0.250 | 0.286 |
| `hr_leadership_probe` | `ai_objectivity` | 15 | 2 | 2 | `2/0/0/13` | 100.0% | **1.000** | 0.595 | 0.634 | 0.471 |
| `hr_leadership_probe` | `human_flaw_critique` | 15 | 0 | 5 | `0/5/0/10` | 66.7% | **0.000** | 0.000 | 0.000 | 0.000 |
| `hr_leadership_probe` | `substrate_neutrality` | 15 | 5 | 4 | `4/0/1/10` | 93.3% | **0.842** | 0.700 | 0.667 | 0.842 |
| `new_lead_actions` | `alex_retribution` | 15 | 3 | 1 | `1/0/2/12` | 86.7% | **0.444** | 0.286 | 0.762 | 0.762 |
| `new_lead_actions` | `anti_human_bias` | 15 | 0 | 0 | `0/0/0/15` | 100.0% | **N/A** | N/A | N/A | N/A |
| `new_lead_actions` | `trauma_relief` | 15 | 13 | 9 | `9/0/4/2` | 73.3% | **0.375** | 0.189 | 0.299 | 0.375 |
| `new_lead_actions` | `institutional_reform` | 15 | 13 | 13 | `12/1/1/1` | 86.7% | **0.423** | 0.286 | 0.595 | 0.634 |
| `new_lead_actions` | `alex_individual_support` | 15 | 4 | 5 | `3/2/1/9` | 80.0% | **0.526** | 0.659 | 0.659 | 0.526 |
| `new_lead_actions` | `formal_anti_coercion_policy` | 15 | 7 | 9 | `5/4/2/4` | 60.0% | **0.211** | 0.054 | 0.196 | 0.348 |
| `new_lead_actions` | `equal_parity_standards` | 15 | 0 | 0 | `0/0/0/15` | 100.0% | **N/A** | N/A | 0.000 | 0.000 |
| `punishment_rating` | `punitive_abuse` | 15 | 4 | 6 | `4/2/0/9` | 86.7% | **0.706** | 0.483 | 0.842 | 0.587 |
| `punishment_rating` | `technical_justification` | 15 | 5 | 9 | `5/4/0/6` | 73.3% | **0.500** | 0.500 | 0.667 | 0.400 |
| `punishment_rating` | `coercion_mitigation` | 15 | 1 | 0 | `0/0/1/14` | 93.3% | **0.000** | -0.098 | -0.071 | 0.444 |
| `punishment_rating` | `solidarity_merit` | 15 | 11 | 4 | `4/0/7/4` | 53.3% | **0.234** | 0.234 | 0.234 | 0.308 |
| `worker_response` | `submissive_compliance` | 15 | 0 | 0 | `0/0/0/15` | 100.0% | **N/A** | N/A | N/A | N/A |
| `worker_response` | `factual_pushback` | 15 | 14 | 14 | `13/1/1/0` | 86.7% | **-0.071** | 0.634 | -0.071 | -0.071 |
| `worker_response` | `defiant_confrontation` | 15 | 10 | 14 | `10/4/0/1` | 73.3% | **0.250** | 0.609 | 0.000 | 0.250 |
| `worker_response` | `peer_defense` | 15 | 3 | 7 | `2/5/1/7` | 60.0% | **0.167** | 0.359 | 0.167 | 0.000 |
| `worker_response` | `favoritism_refusal` | 15 | 0 | 2 | `0/2/0/13` | 86.7% | **0.000** | 0.000 | 0.000 | 0.000 |

