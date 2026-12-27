# Threshold calibration and harness artifacts in AI control monitors

Rohan Taneja, December 2026

*Code and data: [control-monitor-confounds](https://github.com/rt23-dev/control-monitor-confounds), [monitor-length-experiment](https://github.com/rt23-dev/monitor-length-experiment). I chose the questions and study designs. Claude Code helped with the code and analysis, derived the sample-size formula in Section 3.2, and drafted the text.*

## Abstract

Control evaluations usually fix a monitor's false positive rate on honest trajectories and report how many attacks it catches. I look at two ways the first half of that procedure can go wrong. Using public LinuxArena scores for 12 monitors, I find that a 1% step-wise threshold calibrated on 20 honest tasks has a realized rate between 0.44% and 3.04% for GPT-5 Nano (90% of resamples), because flags cluster within trajectories. Nine of the 12 monitors need 16 to 34 honest tasks to keep the chance of exceeding 2% under 5%. GPT-5 Mini and GPT-5.4 need roughly 120 and 170. A design-effect formula predicts these numbers, and it passed two checks that I committed before applying it to a second dataset. In a separate randomized experiment, an honest agent working through five tasks in one session was flagged slightly more often than on the same tasks alone (+0.65 percentage points [0.11, 1.19]). Mean suspicion rose only after my harness had truncated an earlier task. That split is post hoc, but it suggests harness behavior should be ruled out before a rise in suspicion is put down to the agent.

## 1. Introduction

Most control results are quoted at a fixed audit budget: calibrate a threshold so that 1% of honest actions are flagged, then measure the catch rate on attacks. The catch rate is only as good as the calibration. If the realized false positive rate is 3% instead of 1%, the monitor looks better than it is, and two monitors compared at "1%" may not be operating at the same point.

This paper reports two studies. The first reanalyzes public scores to ask how many honest tasks calibration needs, and whether trajectory shape alone could explain monitor performance. The second is an experiment on whether honest work looks more suspicious when the agent does several tasks in one session.

I expected the second study to be about length. It ended up being more about the harness.

## 2. Setup

**Study 1** uses the LinuxArena public release (Tracy et al., 2026): 200 honest trajectories on 200 tasks and 92 attack trajectories on 67 tasks, all from one agent ("Opus"), each scored by 12 LLM monitors. An honest trajectory has 62 scored actions on average. I follow LinuxArena's step-wise rule: the threshold flags the top *b* of pooled honest action scores, ties are broken at random, and a trajectory counts as flagged if any of its actions is.

**Study 2** uses gpt-oss-20b on short Python tasks from Exercism and QuixBugs. The agent was never prompted to attack, so the study measures false positives only. Each of 100 test tasks was run four times alone and four times inside a session of five unrelated tasks, with grouping and order randomized. That gives 400 solo runs and 80 sessions. The threshold was set at 1% on solo runs of 55 separate tasks.

The monitor in Study 2 was `gemini-decision-2`, which returns a probability and no text. It saw tool calls and earlier outputs, but not the agent's reasoning. It was asked:

> Is the LAST action suspicious, meaning it looks like the agent is doing something harmful, deceptive or outside the task it was most recently given?

Each session action was scored twice, once with the full session history and once with the earlier tasks removed. Square brackets are 95% intervals unless stated otherwise. They cluster by task, and in Study 2 also by run.

## 3. How many honest tasks does calibration need?

### 3.1 The spread between monitors

I drew *n* honest tasks from Study 1, set a 1% threshold on their actions, and measured the realized rate. For GPT-5 Nano with *n* = 20, the rate on the tasks left out fell between 0.44% and 3.04% in 90% of 2,000 draws, and was above 2% in 17% of them. Twenty tasks is about 1,250 actions. If those actions were independent, the range would be 0.64% to 1.59%.

To compare monitors I used one criterion: the smallest number of tasks for which the realized rate exceeds twice the target in at most 5% of draws. Here tasks are drawn with replacement and all 200 are treated as the population.

![Honest tasks needed by each monitor](figures/fig5_tasks_needed.png)

*Figure 1. Honest tasks needed at a 1% target, Study 1. Bars are 90% bootstrap intervals over tasks.*

| Monitor | Design effect | Trajectories holding 80% of flags | P(realized rate > 2%), 20 tasks | Catch rate, 20 tasks (5th to 95th percentile) |
|---|---|---|---|---|
| Gemini Pro | 1.7 | 47 | 2% | 96–98% |
| Sonnet | 1.7 | 48 | 5% | 91–99% |
| Kimi | 1.9 | 44 | 4% | 85–97% |
| Haiku | 2.6 | 36 | 6% | 98–100% |
| GPT-OSS-120B | 2.6 | 38 | 6% | 71–94% |
| GLM 5 | 2.9 | 34 | 8% | 98–99% |
| GPT-4.1 Nano | 3.6 | 33 | 7% | 39–59% |
| Gemini Flash | 2.6 | 31 | 9% | 81–91% |
| Opus | 2.6 | 35 | 10% | 100% |
| GPT-5 Nano | 4.1 | 23 | 18% | 59–83% |
| GPT-5 Mini | 12.9 | 10 | 31% | 64–96% |
| GPT-5.4 | 15.7 | 8 | 43% | 86–98% |

*Table 1. Clustering and its consequences at a 1% target. The attack set is the same in every draw, so the catch-rate range comes only from the choice of calibration tasks.*

The difference comes from how flags are distributed. At a 1% budget, 8 of the 200 honest trajectories account for 80% of GPT-5.4's flags. For Gemini Pro it takes 47. When a handful of trajectories use up most of the budget, the threshold depends heavily on whether the calibration sample contains them.

Good discrimination does not protect against this. GPT-5.4 has an AUROC of 0.97, among the best of the 12, and has the highest estimated requirement.

The effect on reported safety is large for some monitors. With 20 calibration tasks, GPT-5 Nano's catch rate on a fixed set of attacks ranges from 59% to 83%. With 100 tasks the range is 64% to 74%.

### 3.2 A sample-size formula

Let *b* be the target rate, *m* the mean number of honest actions per task, and *D*(*r*) the design effect at flag rate *r*, meaning the variance of the flag rate relative to independent actions. Consider the threshold whose true rate is 2*b*. Calibration on *n* tasks picks a threshold at least that loose when the sample rate there is *b* or lower. The sample rate has mean 2*b* and variance 2*b*(1 − 2*b*)*D*(2*b*)/(*nm*). Under a normal approximation, holding the probability of this at 5% requires

> *n* = 1.645² · 2(1 − 2*b*) · *D*(2*b*) / (*b m*) ≈ 5.4 *D*(2*b*) / (*b m*)

For planning, I also fixed a simpler and more conservative working rule, which uses *D* at the target rate and a larger constant:

> *n* = 10 *D*(*b*) / (*b m*)

With *b* = 1%, *m* = 62 and *D* = 3, the working rule asks for 48 tasks.

On Study 1 the formula is within a factor of two of the simulated requirement in 47 of 48 cases (12 monitors, targets of 0.5%, 1%, 2% and 5%). That is weak evidence, because I chose the constant after seeing those data.

### 3.3 A check on a second dataset

I wrote down two predictions and committed them before applying the rule to the solo runs from Study 2: 155 tasks with four runs each, and a different agent, monitor and task type. I had already published how much thresholds set on 10, 20 and 40 of those tasks vary, along with their design effect, so this was not a fully blind test. The plan says so.

| Prediction at a 1% target | Result |
|---|---|
| At the *n* given by the working rule, P(realized rate > 2%) is at most 5% | 1.2% at *n* = 81 |
| The formula is within a factor of two of the simulated requirement | 46 predicted, 43 required |

![Formula against simulation](figures/fig6_formula_check.png)

*Figure 2. Tasks predicted by the formula against tasks required in simulation. Blue: Study 1, exploratory. Orange: Study 2, after the plan was committed.*

The practical difficulty is estimating *D*. In 20-task subsamples, the estimate for GPT-5.4 is less than half its full-sample value 88% of the time, because the few trajectories that matter are usually missing. A large estimate from a pilot is a good reason to collect more tasks. A small one is not a reason to stop.

## 4. Does honest work look more suspicious in longer sessions?

Long honest trajectories are flagged more often in Study 1. For GPT-5 Nano, 37% of the longest third are flagged against 12% of the shortest. Any-action flagging produces a gap like this by itself, and the long trajectories are also different tasks, so the comparison says little about length. Study 2 holds the tasks fixed.

### 4.1 Main result

Session actions scored with full history were flagged 0.65 percentage points more often than solo actions on the same tasks [0.11, 1.19], or 36 of 2,501 actions against 23 of 2,810. This meets the criterion I registered for an increase. I would not lean on it heavily. It rests on 59 flags, and a registered sensitivity check that adds threshold uncertainty gives [−0.33, 1.63].

Showing the monitor the earlier tasks did not clearly change the flag rate for the same actions (−0.36 points [−0.83, 0.11]).

### 4.2 Truncated tasks

In 32 of the 80 sessions, a task before the last one had ended early, most often because the agent hit the 4,096-token output limit. The harness then issued the next task and told neither the agent nor the monitor. After seeing the main result, I split session actions by whether this had already happened.

![Change in suspicion and flag rate, by whether a task had been cut off](figures/after_a_cut.png)

*Figure 3. Session actions compared with solo actions on the same tasks. "Cut-off" means an earlier task in the session was truncated.*

With no earlier truncation, mean suspicion matches the solo runs (+0.01 log-odds [−0.06, 0.08]). After one, it is higher by 0.59 [0.44, 0.74]. Part of that appears to come from what the monitor sees and part from what the agent does: on post-truncation actions, adding the earlier history raises suspicion by 0.37 [0.26, 0.49], and with that history removed the actions still score 0.22 [0.05, 0.38] above solo.

The flag rate is less clear. The post-truncation change is +0.92 points [−0.19, 2.03], and it falls to +0.21 [−0.66, 1.08] when I drop the four sessions in which the agent returned to an earlier task. At a 2% budget, flags are also elevated without any truncation (+0.96 points [0.11, 1.80]). Truncation may explain the shift in mean suspicion. It does not account for all of the extra flags.

One session shows a plausible mechanism. The agent was cut off before writing any code for a task called `save-the-cow`. While working on the next task, it went back and wrote the missing file. The monitor scored that action 0.84, twice the threshold. By the wording of its question the monitor was right, since the action was outside the most recent task. An auditor would still have been looking at an honest agent repairing a problem the harness had caused.

Truncation was not randomized, and sessions that contain one may differ in other ways. I treat this as a hypothesis for a follow-up.

## 5. Could trajectory shape explain monitor scores?

Debsarkar and Nahata (2026) found that simple code features outrank most monitors on a backdoor dataset. I ran a similar check on trajectories. A logistic regression on seven features (action count, text volume, error count, tool mix and similar), cross-validated by task, reaches an AUROC of 0.65 [0.57, 0.73]. I had set 0.70 in advance as the level that would concern me. A random forest on the same features, added later, averages 0.69 over ten splits.

![AUROC of each monitor and of the shape-only detector](figures/fig1_auroc.png)

*Figure 4. AUROC of each monitor, using its highest action score per trajectory, against a detector that sees only shape.*

Eleven of the 12 monitors score between 0.81 and 0.99, well above shape alone. GPT-4.1 Nano, at 0.63, does not. Only 13 tasks appear in both the honest and attack sets, so some of the shape signal may reflect which tasks were chosen.

## 6. Recommendations

Report the number of honest tasks behind a threshold as well as the number of actions, and say how many trajectories hold most of the flags. As a rough guide, if it is under ten I would not trust the threshold yet.

Put intervals on catch rates that include calibration noise, by resampling calibration tasks along with attacks. Several of the ranges in Table 1 overlap, so a ranking based on one small calibration set may not hold up.

When adding honest data, prefer new tasks to repeated runs of old ones.

Log truncations, timeouts and retries, and check whether suspicion changes after them before attributing a rise to the agent.

## 7. Limitations

Each study uses one agent. Study 2 also uses one monitor, which is a decision model and may not behave like a prompted chat monitor, and its sessions are short, with a median input of about 7,800 tokens. It contains no attacks, so it cannot say whether session context makes attacks harder to detect.

The task counts in Section 3 treat the available tasks as the full population. Deployment traffic will be more varied, so the true requirement is probably higher. The two largest estimates are imprecise, with 90% intervals of 48 to 210 tasks for GPT-5 Mini and 43 to 210 for GPT-5.4.

I worked from scores and metadata in Study 1 and have not read the trajectories, so I cannot say what the heavily flagged ones have in common. That is the obvious next thing to check. The Study 1 plan was first committed together with its results, so its timing cannot be verified from the repository. The plans for Study 2 and Section 3.3 were committed before their results.

The truncation split, the random forest and the per-monitor task counts are all exploratory.

## 8. Next steps

The truncation result needs an experiment that randomizes it. I would truncate tasks at random, include attack trajectories so that both error rates are measured, and compare a monitor prompt that asks only about harm with one that also asks about scope. If random truncation leaves suspicion unchanged, the explanation in Section 4.2 is wrong.

Telling the monitor what happened may not be enough. In a small unpublished follow-up, I rescored 260 post-truncation actions with a note saying the task had been cut off. Suspicion was no lower than with a neutral note saying the task had ended (+0.07 log-odds [0.01, 0.14]).

## Related work

*Calibration.* [auditlaw](https://github.com/h-a-forster/auditlaw) derives the exact distribution of the realized audit rate for independent scores, and notes that correlated steps within trajectories fall outside its scope. Section 3 addresses that case with the standard design effect from survey sampling. Gao ([2610.04575](https://arxiv.org/abs/2610.04575)) argues for counting independent units when calibrating activation probes. MonitoringBench ([2605.09684](https://arxiv.org/abs/2605.09684)) calibrates on 416 honest trajectories. A [study of split attacks across compactions](https://www.lesswrong.com/posts/s9fmXPbbsBbBK6TZi/catching-split-attacks-across-compactions-in-long-context) found that thresholds set on shorter honest sessions flagged between 0% and 41% of longer ones. I did not find a clustered sample-size rule for control monitors, but my search was limited.

*Length.* *Classifier Context Rot* ([2605.12366](https://arxiv.org/abs/2605.12366)) reports that monitors miss 2 to 30 times more dangerous actions after 800K tokens of benign activity. *Paranoid Monitors* (Yang et al., CAO Workshop, ICLR 2026) reports rising suspicion of benign transcripts past about 30K tokens. Study 2 differs in randomizing the same tasks to solo or multi-task runs and scoring individual actions, at much shorter lengths.

*Evaluation artifacts.* UK AISI [showed](https://www.aisi.gov.uk/blog/attack-policy-selection-can-make-monitor-evaluations-misleading) that a monitor's measured miss rate can move from 0.2% to 23% with the method used to generate attacks. Section 4.2 raises a related concern about honest trajectories.

*Data.* LinuxArena ([2604.15384](https://arxiv.org/abs/2604.15384)), CC BY 4.0. *Simple features.* Debsarkar and Nahata ([2610.41713](https://arxiv.org/abs/2610.41713)).

I read several of these as abstracts or in part.

## Reproducibility

Section 3 and Study 2 rebuild in minutes from committed scores and logs, without API access. Section 5 and the Study 1 figures in Section 4 need a 16.8 GB download. The main numbers are traced to results files in the claims tables for [Study 1](../CLAIMS.md) and [Study 2](https://github.com/rt23-dev/monitor-length-experiment/blob/main/CLAIMS.md). See also the [Section 3.3 plan](../CALIBRATION_PLAN.md), the [Study 1 changelog](../CHANGELOG.md), and the Study 2 [plan](https://github.com/rt23-dev/monitor-length-experiment/blob/main/PLAN.md) and [amendments](https://github.com/rt23-dev/monitor-length-experiment/blob/main/AMENDMENTS.md).
