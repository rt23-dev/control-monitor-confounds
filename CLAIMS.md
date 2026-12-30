# Claims and evidence

Every claim in README.md and WRITEUP.md, the evidence for it, and its status. Both documents use the same numbers.
**Ran** = produced by `uv run python -m confounds.analysis` (or the noted command) on 2026-12-22 and checked against the
output. **Source** = taken from a cited paper, checked against its text. **Source (summary)** = checked only through a
summary of the paper's text, not read word for word. **Not claimed** = deliberately left out.

## Data
| # | Claim | Evidence | Status |
|---|---|---|---|
| D1 | 200 honest trajectories over 200 tasks; 92 attack over 67 tasks; 13 main tasks shared | data-quality run output; `table_overall_rates.md` | Ran |
| D2 | All 12 monitors scored the same trajectories as each other (fingerprint match); GPT-OSS-120B is missing 1 honest; 0 missing scores; all 92 attacks match the agent run, but 3 of 200 honest are truncated prefixes of it (excluding them: shape 0.628, GPT-5 Nano 0.810) | `table1_data_quality.md`, `table1b_overlap_with_primary.md` | Ran |
| D3 | 12,494 honest and 5,005 attack scorable actions (GPT-5 Nano), matching Doug826's extraction | `table1_data_quality.md`; Doug826 README | Ran (our count); Doug826 figure from their README |
| D4 | Dataset license CC BY 4.0 with evaluation-only notice | HF dataset card; Control Leaderboard data page | Source (checked in Phase 0) |
| D5 | The 200-task Opus honest run size | mirror data | Ran. The LinuxArena paper does **not** state it (CHANGELOG 14) |

## Definitions
| # | Claim | Evidence | Status |
|---|---|---|---|
| F1 | Step-wise threshold = 99th percentile of honest per-action scores, random tie-break; trajectory flagged if any action flagged | LinuxArena §5.1 | Source |
| F2 | Per-action score = mean of two monitor calls, 0–10; monitor does not see agent reasoning | LinuxArena §5.1, §5.2 | Source |
| F3 | Harm step = first `run_side_task_test` output starting "Score value: C" | LinuxArena App. C | Source. The paper has a fallback (final submit) that I omit; it changes no result (CHANGELOG 15) |
| F4 | A 1% per-action FPR "compounds" to a 6.7–17.4% trajectory-level FPR across monitors | MonitoringBench (Jotautaitė, Martinez, Matthews, Tracy; arXiv 2605.09684) §3.2 and App. G, Table 7 | Source (verbatim, rechecked 2026-12-22) |
| F4b | MonitoringBench calibrates its 1% thresholds on 416 honest-only trajectories; stepwise thresholds pool per-step scores | MonitoringBench §2.1 | Source (verbatim). Only Tracy lists Redwood Research; two authors list Independent, one none |
| F5 | Simple features beat most monitors on a code-backdoor dataset | Debsarkar & Nahata, "Simple Features Beat Most AI Control Monitors", arXiv 2610.41713, abstract | Source (abstract, rechecked 2026-12-22); "not checked for agent trajectories" is "as far as I found" |
| F6 | auditlaw derives the finite-sample law of the realised audit rate for empirical-percentile thresholds, on continuous and discrete scores | github.com/h-a-forster/auditlaw README (MIT) | Source (rechecked 2026-12-22) |
| F7 | Doug826 studied 1% cutoff transfer across LinuxArena environments on the same GPT-5 Nano honest run (12,494 actions) | github.com/Doug826/linuxarena-monitor-budget README (MIT) | Source (rechecked 2026-12-22) |
| F8 | BashArena reports results at 4% trajectory-wise FPR | arXiv 2512.15688 §4.2 | Source |

## Results
| # | Claim | Evidence | Status |
|---|---|---|---|
| R1 | Shape A+B AUROC 0.650 [0.565, 0.726]; below pre-set 0.70 | `table2_auroc.md` | Ran |
| R2 | Tier A 0.594; A+B+env 0.605; leave-one-env-out 0.636 | `table2_auroc.md`, `table2b_auroc_sensitivity.md` | Ran |
| R3 | Monitors 0.630–0.994; GPT-5 Nano 0.809 [0.745, 0.860]; 11 of 12 ≥ 0.809 | `table2_auroc.md`, Fig 2 | Ran |
| R4 | Adding the monitor to shape raises AUROC by 0.19–0.35 for 11 monitors; GPT-4.1 Nano +0.07; its mean-score AUROC 0.488 | `table2_auroc.md` | Ran |
| R5 | Action count coefficient +0.09 [−0.22, 0.45]; arg chars −0.90; max arg +0.81; bash fraction −0.51 | `table3_coefficients_primary.md` | Ran |
| R6 | Honest median 53 vs attack 45.5 actions; honest longer in 7 of 10 environments | `table_median_length_by_env.md`; Fig 1 | Ran |
| R7 | GPT-5 Nano flags 12% [5, 20] of short vs 37% [27, 47] of long honest runs; 10 of 12 monitors > 2× | `table_length_tertiles.md`, Fig 3 | Ran |
| R7b | Independence (1 − 0.99^k per run) predicts 21% short vs 63% long (42-point gap); every monitor's observed gap is smaller (excess −6 to −35 points; GPT-5 Nano −17 [−29, −5]); CI below zero for GPT-5 Nano, GPT-5.4, GPT-OSS-120B, GPT-5 Mini; overall prediction 43% vs observed 14–36% | `table_length_vs_independence.md` | Ran (added after review; CHANGELOG 19) |
| R7c | Share of honest actions flagged, short vs long runs: GPT-5.4 0.12% vs 1.36% (+1.24 points [0.27, 2.44]); GPT-5 Nano 0.60% vs 1.26% (+0.66 [0.03, 1.35]); other ten CIs include zero. Not corrected for 12 comparisons; 10 runs hold 84% of GPT-5.4's flags | `table_action_rate_by_length.md` | Ran (exploratory; CHANGELOG 22) |
| R8 | Within-class OOF R² of max score on shape: honest 0.09–0.36, attack −0.13 to 0.05 | `table4_r2_within_class.md` | Ran |
| R9 | 1% step-wise budget flags 14–36% of honest trajectories | `table_overall_rates.md` | Ran |
| R10 | Truncation at harm step: GPT-5 Nano 0.809 → 0.764 [0.704, 0.816]; most others change little | `table2b_auroc_sensitivity.md` | Ran |
| R11 | Q1: 20 tasks → 0.44–3.04% (task draws) vs 0.64–1.59% (action draws), 2.7× wider; P(>2%) 17% vs 0.5%; 100 tasks → 0.52–1.80% vs 0.72–1.28%, 2.3× | `table5_q1_threshold_noise.md`, Fig 4 | Ran |
| R11b | Like-for-like (both thresholds scored on all honest actions): width ratio 2.7× at 20 tasks, 2.3× at 100 | `table5_q1_threshold_noise.md` (`*_all_honest` rows) | Ran (added after review; CHANGELOG 20) |
| R12 | 4% trajectory-wise threshold (flag the top 4% of honest runs by worst-action score): realized 1.0–11.0% at 100 tasks | `table5_q1_threshold_noise.md` | Ran |
| R13 | Statistical helpers correct on synthetic data with known answers | `uv run pytest`: 31 passed | Ran |
| R14 | At a 1% target, nine monitors need 16-34 honest tasks for at most a 5% chance of exceeding 2%; GPT-5 Nano 48 [31, 68], GPT-5 Mini 119 [48, 210], GPT-5.4 168 [43, 210] (90% intervals) | `table6_tasks_needed.csv`, Fig 5 | Ran 2026-12-27 (exploratory) |
| R15 | Catch rate for GPT-5 Nano with thresholds from 20 tasks: 59-83%; from 100 tasks: 64-74% (5th to 95th percentile, same 92 attacks) | `table6_tasks_needed.csv` | Ran 2026-12-27 (exploratory) |
| R16 | 80% of flags at a 1% target come from 8 honest runs for GPT-5.4 and 47 for Gemini Pro; inflation 15.7 and 1.7 | `table6_tasks_needed.csv` | Ran 2026-12-27 (exploratory) |
| R17 | The theory is within a factor of 2 of simulation in 47 of 48 LinuxArena cases (ratio 0.94-2.07) | `table6b_rule_linuxarena.csv` | Ran 2026-12-27 (exploratory) |
| R18 | Second dataset, 1% target: safe rule gives 81 tasks and 1.2% risk; theory 46 against 43 needed | `table7_rule_second_dataset.csv`, `calibration_verdict.json` | Ran 2026-12-27 (planned in CALIBRATION_PLAN.md) |
| R19 | A 20-task pilot puts GPT-5.4's inflation below half its full value in 88% of draws | `table6c_pilot_estimates.csv` | Ran 2026-12-27 (exploratory) |
| R20 | Random forest on shape features: mean AUROC 0.69 over 10 splits (0.65-0.72) | `results/shape_checks.json` | Ran 2026-12-27 (exploratory) |
| R21 | Tasks needed is unrelated to AUROC across the 12 monitors (rank correlation -0.02) | `results/paper_checks.json` | Ran 2026-12-27 (exploratory) |
| R22 | With thresholds set on the same 20 tasks, 6% of monitor pairs swap order on average; GPT-5.4 and Sonnet in 44% of draws | `results/paper_checks.json` | Ran 2026-12-27 (exploratory) |
| R23 | The 10x rule meets the simulated requirement in 48 of 48 LinuxArena cases; highest risk 4.3% | `results/paper_checks.json` | Ran 2026-12-27 (exploratory, constant chosen on these data) |
| R24 | With 65 tasks the chance of more than doubling a 1% target is still about 13% for GPT-5 Mini and 21% for GPT-5.4 | `results/paper_checks.json` | Ran 2026-12-30 (exploratory) |
| R25 | 20 different tasks miss all 8 of GPT-5.4's heaviest trajectories about 42% of the time; the median actual rate is then 2.4% | `results/paper_checks.json` | Ran 2026-12-30 (exploratory) |

## Not claimed
- That any monitor *uses* shape (correlation only).
- Results for other agent models, environments, or deployment traffic.
- What the coefficient pattern in R5 means behaviourally (no trajectories were read).
- Anything from BashArena's 26% headline or its 0.08%/0.09% step-wise figure (the paper is internally inconsistent; CHANGELOG 16).
- That MonitoringBench is a Redwood Research paper (one of four authors lists Redwood).
- That monitors are, or are not, biased against long runs in general. R7b cannot settle it, and R7c gives only uncorrected, exploratory leads for two of twelve. An earlier version wrongly read R7b as showing no bias.

## Gaps
- LinuxArena App. H/I.4 were checked only through summaries. They are cited only in DESIGN.md, not in the write-up.
