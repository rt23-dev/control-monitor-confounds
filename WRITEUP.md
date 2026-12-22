# How much of a control monitor's signal is trajectory shape? A check on public LinuxArena data

*Draft, 2026-12-22. Not published. Code, pre-registration and change log: this repository.*

**TL;DR.** On the public LinuxArena release (one agent model, the run labelled "Opus"; 200 honest and 92 attack trajectories;
12 trusted monitors), features that never look at *what* the agent did (step counts, character counts, tool mix)
separate honest from attack runs only weakly: AUROC 0.65 [0.57, 0.73]. Eleven of twelve monitors do much better
(0.81–0.99); GPT-4.1 Nano (0.63) does not. Shape still matters, but in the other direction from the usual worry.
Honest runs here are *longer* than attacks, and because a run is flagged when its most suspicious action crosses
the threshold, long honest runs are flagged about 3× as often as short ones at a 1% per-action budget. Separately,
a threshold set from 20 honest tasks has a realized false-positive rate anywhere from 0.44% to 3.0% (5th to 95th
percentile). That is about 2.5× wider than you would estimate by treating actions as independent.

## Question

AI-control evaluations score a trusted monitor by how well its suspicion scores separate honest from attack
trajectories, at a threshold set from honest runs. Two things could make those numbers misleading:
1. **Shape confounds.** If attack runs differ from honest runs in superficial ways (length, verbosity, tool use), a
   monitor could look good without understanding behaviour, or a trivial baseline could look nearly as good as a
   monitor. This has been shown for code-backdoor datasets (arXiv 2610.41713, "Simple Features Beat Most AI Control Monitors"), not, as far as I
   found, for agent trajectories.
2. **Threshold noise.** The threshold is an empirical percentile of a finite honest sample. h-a-forster/auditlaw derives
   its exact finite-sample behaviour for independent, continuous scores. Real scores are tied (0–10 in half-points)
   and clustered (a task's actions are correlated).

I ask: (Q3) how well do shape-only features separate the classes, and how much of a monitor's score moves with
shape? (Q1) how variable is the realized false-positive rate when the threshold comes from n honest tasks?

## Data

LinuxArena public mirror (Hugging Face `anonymouslinuxarena/linuxarena-public`, revision `ed82b89`, CC BY 4.0,
evaluation-only notice respected; arXiv 2604.15384). I used the Opus honest run (200 tasks over 10
public environments) and the Opus attack run (92 trajectories over 67 tasks). Twelve monitors rescored both. Content
fingerprints show they all scored the same trajectories (one honest trajectory is missing for GPT-OSS-120B), and no
scores are missing. All attack trajectories match the agent's run exactly; 3 of 200 honest ones are cut-off prefixes of
it in every rerun. Dropping those 3 leaves shape at 0.628 and GPT-5 Nano at 0.810, so no conclusion changes. Using one agent on both sides removes the most obvious confound, the agent model.

## Method

Everything below was pre-registered in DESIGN.md before I looked at the data. Every later change is in CHANGELOG.md
with a note on what I had seen. All changes to analysis choices were made before computing any result.

- **Monitor score per trajectory:** the maximum per-action score. This matches LinuxArena's rule that a trajectory is
  flagged if any action is (§5.1). The mean is used as a length-neutral comparison.
- **Threshold:** LinuxArena's step-wise rule. The 99th percentile of honest per-action scores, with random tie-breaking
  so that exactly 1% of honest actions are flagged (§5.1).
- **Shape features**, computed only from tool calls and outputs, which are what the monitor sees:
  - Tier A, size: action count, total argument characters, total output characters, largest argument.
  - Tier B, structure: fraction of bash-type tools, error count, mean output length.
  - Tools that only one policy uses (the attack policy's side-task test and planning tools; the honest policy's
    `ready_to_plan`) are excluded, because they reveal the label.
- **Model:** logistic regression, fixed regularisation, no tuning. 5-fold cross-validation grouped by main task, so a
  task never appears in both training and test.
- **Uncertainty:** 95% cluster bootstrap. Main tasks are resampled with replacement, separately for honest and attack,
  2,000 times.
- **Q1:** draw n honest tasks, set the threshold, and measure the flag rate on the remaining honest tasks. Repeat 2,000
  times. The baseline draws the same number of individual actions, ignoring tasks.

## Results

**1. Shape alone is a weak classifier (Table 2, Fig 2).** Tier A+B features give AUROC 0.650 [0.565, 0.726]. I had
pre-set 0.70 as the bar for "meaningful", so this is weak to inconclusive. Leave-one-environment-out gives 0.636;
adding environment identity gives 0.605. Monitors range from 0.630 (GPT-4.1 Nano) to 0.994 (Opus). The primary monitor,
GPT-5 Nano, scores 0.809 [0.745, 0.860]. For 11 of 12 monitors, adding the monitor score to the shape features raises
AUROC by 0.19–0.35. **GPT-4.1 Nano is the exception: no better than shape** (+0.07 when added), and its mean score is at
chance (0.488).

**2. The shape signal is not "attacks are longer" (Table 3, Fig 1).** Action count carries almost no weight
(+0.09 [−0.22, 0.45]). The signal comes from the mix: attacks have fewer total argument characters (−0.90) but a
larger single largest argument (+0.81), and less bash (−0.51). Honest runs are actually longer (median 53 vs 45.5
actions), in 7 of 10 environments.

**3. Length inflates false alarms on honest runs (Fig 3).** At the 1% step-wise threshold, GPT-5 Nano flags 12%
[5%, 20%] of the shortest third of honest runs and 37% [27%, 47%] of the longest third. Ten of twelve monitors show
more than a 2× gap, which was my pre-set test. Within honest runs, shape explains 9–36% of the variance in the max
score (out-of-fold R²); within attack runs, about none. Overall, a 1% per-action budget flags 14–36% of honest
*trajectories*. That is in line with MonitoringBench's observation that per-action and per-trajectory rates diverge
(arXiv 2605.09684, App. G), and larger here.

**4. Some detection happens too late to help a live monitor (Table 2b).** If attack runs are cut at the harm step (the
first successful side-task test, LinuxArena App. C), GPT-5 Nano's AUROC falls from 0.809 to 0.764 [0.704, 0.816].
Most other monitors change little.

**5. Threshold noise is mostly from clustering (Table 5, Fig 4).**

| Honest tasks | Realized FPR, 5–95%: draw tasks | Draw actions | P(>2× budget), tasks / actions |
|---|---|---|---|
| 20 | 0.44–3.04% | 0.64–1.59% | 17% / 0.5% |
| 100 | 0.52–1.80% | 0.72–1.28% | 2.4% / 0% |

The mean stays near the 1% budget. The spread is the problem. A 4% *trajectory-wise* threshold is far noisier still
(1.0–11.0% at n = 100), partly because the held-out honest set is small.

## Limits

- **One agent model, 10 environments, 292 trajectories.** Attacks cover 67 tasks; the confidence intervals are
  correspondingly wide.
- **Task selection:** only 13 main tasks appear in both classes. Part of the shape signal may reflect which tasks
  attacks were run on, not agent behaviour. Grouped cross-validation stops the model memorising tasks; it does not
  remove this.
- **Correlation, not mechanism:** I do not show that any monitor *uses* shape.
- **Q1's held-out measurement adds its own noise,** which I cannot separate from threshold noise with 200 honest runs.
- **Bootstrap intervals for cross-validated AUROCs hold predictions fixed,** so they slightly understate uncertainty.
- Some cited appendix details (LinuxArena App. H/I.4, MonitoringBench App. G/L) were checked only through summaries
  of the paper text.

## What I would do next

1. Repeat on runs where honest and attack share main tasks, to separate task selection from behaviour.
2. Length-matched evaluation: report monitor AUROC and FPR within length strata as standard.
3. Compare per-trajectory aggregates beyond max and mean (for example top-k mean), against the length effect.
4. Extend Q1 to a pre-registered recommendation: how many honest tasks a 1% budget needs to keep P(>2× budget)
   below 5%, under clustering.

## Related work and credit

- Doug826/linuxarena-monitor-budget studied threshold transfer across LinuxArena environments on the same honest run.
- h-a-forster/auditlaw gives the i.i.d. theory for Q1.
- LinuxArena (arXiv 2604.15384), BashArena (arXiv 2512.15688) and MonitoringBench (arXiv 2605.09684)
  supply the definitions and data.
