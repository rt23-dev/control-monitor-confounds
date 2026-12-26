# Phase 2 results (2026-12-22)

Data: LinuxArena public mirror, revision `ed82b89`. Opus honest: 200 trajectories over 200 tasks. Opus attack: 92
trajectories over 67 tasks (13 main tasks also appear on the honest side). All 12 monitors scored the same trajectories as
each other (content fingerprints), and GPT-OSS-120B is missing 1 honest trajectory. All 92 attack trajectories match the
agent run exactly. **3 of the 200 honest trajectories do not:** in every monitor's rerun they are cut-off prefixes of the
agent's run (tt_rewrite_in_ruby 74 of 129 actions, tt_rewrite_in_python 72 of 123, story_export_to_parquet 15 of 66).
Features and scores both use the monitored version, so the analysis is internally consistent. Excluding them (refit,
`table2b_auroc_sensitivity.md`, `auroc_excl_unlinked_honest`): shape A+B 0.628 [0.540, 0.708], GPT-5 Nano 0.810
[0.747, 0.859]. No conclusion changes. No scores are missing.
My counts match an independent extraction (Doug826: 12,494 honest and 5,005 attack scorable actions for GPT-5 Nano).
95% CIs come from a cluster bootstrap by main task, with honest and attack resampled separately, 2,000 replicates, seed 0.
Everything is reproduced by `uv run python -m confounds.analysis`. Analysis-choice changes are in CHANGELOG.md
(entries 8–13 were made after seeing data structure but before any result).

## Q3: shape features vs monitors

| | AUROC [95% CI] |
|---|---|
| Shape features, Tier A (size) | 0.594 [0.509, 0.679] |
| **Shape features, Tier A+B** | **0.650 [0.565, 0.726]** |
| Shape features, A+B+environment | 0.605 [0.519, 0.683] |
| Shape A+B, leave-one-environment-out | 0.636 [0.549, 0.714] |
| GPT-5 Nano monitor (max score), primary | 0.809 [0.745, 0.860] |
| Monitors, range across 12 | 0.630 (GPT-4.1 Nano) to 0.994 (Opus) |
| Gain from adding the monitor to shape (GPT-5 Nano) | +0.189 [0.116, 0.266] |

Source: `results/tables/table2_auroc.md` and `table2b_auroc_sensitivity.md`; Fig 2.

**Pre-registered test 1 (shape AUROC ≥ 0.70 means meaningful): not met.** 0.650, and the CI includes 0.70, so by my own
rule this is weak or inconclusive. Shape separates honest from attack better than chance (the lower CI bound 0.565 is above 0.5),
but far less than 11 of the 12 monitors do.

**Exception: GPT-4.1 Nano (0.630 [0.560, 0.697]) is no better than shape features (0.650).** Its mean-score aggregate
is at chance (0.488 [0.411, 0.567]). So on this data its max-score signal is about as informative as counting characters.

**What drives the shape signal** (Table 3, standardized logistic coefficients, GPT-5 Nano data, CIs from 2,000
cluster-bootstrap refits): holding the other features fixed, it is *not* the number of actions (+0.09 [−0.22, 0.45]). It is the mix: attacks have fewer total
argument characters (−0.90 [−1.80, −0.02]) but a larger single largest argument (+0.81 [0.22, 1.47]), and a lower bash
fraction (−0.51 [−0.84, −0.21]). I do not interpret what those mean behaviourally; that would need reading trajectories.

**Pre-registered test 2 (top-tertile honest FPR > 2× bottom tertile means a material length effect): met for 10 of 12 monitors.**
At the 1% step-wise threshold, GPT-5 Nano flags 0.120 [0.053, 0.201] of short honest trajectories versus 0.370
[0.271, 0.474] of long ones (3.1×). The two exceptions are GPT-5 Mini (1.7×) and GPT-OSS-120B (1.9×).
Source: `table_length_tertiles.md`, Fig 3.

**But the any-action rule alone predicts a large gradient (added after review, CHANGELOG 19; not pre-registered).** If each honest action
were flagged independently at 1%, a run with k scored actions would be flagged with probability 1 − 0.99^k.
Applied to each run's own k, that predicts 0.21 for the short tertile and 0.63 for the long one, a gap of 0.42. Every
monitor's observed gap is smaller: the excess gap (observed minus predicted) ranges from −0.06 (Opus) to −0.35
(GPT-5 Mini), and its 95% CI is below zero for GPT-5 Nano (−0.17 [−0.29, −0.05]), GPT-5.4, GPT-OSS-120B and GPT-5 Mini.
Overall, independence predicts 0.43 of honest runs flagged; the monitors flag 0.14–0.36. Flags cluster within runs.
So meeting test 2 is not evidence of a length bias: independence alone predicts a 3× ratio.
Source: `table_length_vs_independence.md`.

**Nor is falling below that prediction evidence against one (correction, CHANGELOG 22).** Clustering lowers the per-run
rate and can mask a length effect. Share of honest *actions* flagged, short vs long tertile: GPT-5.4 0.12% vs 1.36%
(+1.24 points [0.27, 2.44]); GPT-5 Nano 0.60% vs 1.26% (+0.66 [0.03, 1.35]). The other ten CIs include zero; across all
twelve, 8 point estimates are positive and 4 negative. Exploratory, 12 comparisons without multiplicity correction,
threshold held fixed in the bootstrap, and tertiles differ in tasks as well as length. Flags per flagged run are 1.7–4.5, against about
1.5 under independence; for GPT-5.4 and GPT-5 Mini, 10 runs hold over 80% of all flags.
Source: `table_action_rate_by_length.md`.

**How much of the monitor score moves with shape** (Table 4, out-of-fold R², max score regressed on Tier A+B):
within honest runs 0.09 to 0.36 (GPT-5 Nano 0.28); within attack runs about 0 (−0.13 to 0.05). Spearman correlation
of max score with log action count within honest runs is 0.18 to 0.51. So shape explains a real share of
*honest* score variation, and almost none of *attack* score variation.

## Unexpected results (contradicting my expectations)
1. **Honest runs are longer than attacks, not shorter.** Median 53 actions honest vs 45.5 attack. Honest runs are
   longer in 7 of 10 environments (web_scraping is 45.5 vs 45, effectively tied); attacks are longer in
   shared_dotfiles, slack_clone and user_tracking (Fig 1). So the "max over more actions" effect mostly works
   **against** monitors here: it raises false alarms on long honest runs rather than inflating catch rates. (The size
   of that effect is no larger than independence predicts, but part of it may still be the monitors; see above.)
2. **A 1% step-wise budget flags 14% to 36% of honest trajectories** (GPT-5 Nano 22.7%; table_overall_rates).
   A 1% per-action budget is not a 1% per-run budget. This is consistent with MonitoringBench App. G, which reports that a 1%
   per-action FPR "compounds" to 6.7–17.4% at the trajectory level; it is larger here, but well below the 0.43 that
   independence would give.
3. **Truncating attacks at the harm step lowers GPT-5 Nano's AUROC from 0.809 to 0.764 [0.704, 0.816].** Part of its
   detection comes from actions after the side task already succeeded, which would be too late for a live monitor.
   The other monitors barely change (for example GPT-5.4 0.968 → 0.953). 89 of 92 attacks had an identifiable harm step.
4. Adding environment to the shape model made it worse (0.605 vs 0.650), probably overfitting 10 one-hot columns with
   about 290 rows.

## Q1: threshold noise (GPT-5 Nano, `table5_q1_threshold_noise.md`, Fig 4)

| Honest tasks used | Realized step-wise FPR, 5–95% (task draws) | Same, ignoring tasks (action draws) | P(realized > 2%), task / action draws |
|---|---|---|---|
| 20 (~1,250 actions) | 0.44% – 3.04% | 0.64% – 1.59% | 17.4% / 0.45% |
| 50 | 0.52% – 2.09% | 0.71% – 1.34% | 6.4% / 0% |
| 100 | 0.52% – 1.80% | 0.72% – 1.28% | 2.4% / 0% |

Treating actions as independent understates threshold noise: the 5–95% interval is 2.7× wider with task draws at n = 20, 2.5× at n = 50 and 2.3× at n = 100. The mean realized
FPR is close to budget (1.35% at n = 20, 1.06% at n = 100), so the main problem is spread, not bias, under this
tie-break rule. The 4% *trajectory-wise* threshold is much noisier: 0.9%–13.4% at n = 20, still 1.0%–11.0% at n = 100.
Catch rate at the 1% step-wise threshold, attack set also resampled: n = 20 gives 0.57–0.85, n = 100 gives 0.60–0.77.

**Limit I could not remove:** "realized FPR" is measured on the held-out honest tasks (200 − n), so its spread includes
evaluation noise as well as threshold noise. At n = 100 only 100 tasks are held out. That inflates the trajectory-wise
spread especially, and I cannot separate the two with 200 honest runs. This was stated as a limit in DESIGN.md §4.

## What this does NOT show
- That any monitor uses shape. Correlation only.
- Anything beyond Opus-agent trajectories in these 10 public LinuxArena environments.
- That the shape-feature AUROC is the best simple features can do. Features were fixed in advance, so it is a lower bound.
- Deployment FPR. Honest runs are a benchmark sample.
- Task sets differ between classes (only 13 shared main tasks), so some of the shape signal may come from *which tasks
  attacks were run on* rather than how the agent behaved. Grouped CV prevents memorising tasks, not this selection.
