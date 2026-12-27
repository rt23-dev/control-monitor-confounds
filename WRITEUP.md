# Are control monitors just counting characters? A check on public LinuxArena data

*Rohan Taneja, December 2026. Code, pre-registration and change log are in this repository.
The idea and the method are mine. I used Claude Code to help write the code, the analysis and this write-up, and I
reviewed everything it produced.*

**TL;DR.** I tested whether AI-control monitors could be scoring well for superficial reasons, using the public
LinuxArena release: one agent, 200 honest runs, 92 attack runs and 12 monitors. Features that ignore what the agent
did and only measure its "shape" (number of steps, characters, tool mix) separate honest from attack runs with AUROC
0.65 [0.57, 0.73]. That point estimate is below the 0.70 bar I set in advance, but the interval reaches 0.73, so the
evidence is suggestive rather than conclusive. Eleven of twelve monitors do far better, at 0.81–0.99; GPT-4.1 Nano
(0.63) does not. Long honest runs do get flagged more often (12% vs 37% for GPT-5 Nano at a 1% per-action budget),
but flagging a run when any action crosses the line predicts an even bigger gap under independence. Whether the
monitors add a length bias of their own is unresolved: two of twelve flag a higher share of *actions* in long runs, one
of them only marginally, with no correction for testing twelve. Separately, for GPT-5 Nano a "1%" threshold set from 20 honest
tasks gives a real false-positive rate of 0.44% to 3.0% in 90% of repeats, about 2.7× wider than the usual independence
assumption predicts.

## Why I looked at this

Control evaluations rank monitors by how well their suspicion scores separate honest runs from attack runs, at a
threshold calibrated on honest runs. I had two worries about those numbers.

**First, shape confounds.** Suppose attack runs are systematically shorter, or more verbose, or use different tools.
Then a monitor could get credit for noticing that, not the sabotage itself. And a dumb baseline that just counts
characters could look surprisingly competitive. A recent paper showed exactly this for code-backdoor datasets (Debsarkar & Nahata,
arXiv 2610.41713, "Simple Features Beat Most AI Control Monitors"). As far as I could find, nobody had checked it for agent
trajectories.

**Second, threshold noise.** A "1% false-positive" threshold is just a percentile of whatever honest runs you happened
to calibrate on. h-a-forster/auditlaw works out how noisy that is when scores are independent, for both continuous and
discrete scores. Real monitor scores aren't independent: actions within the same task are correlated.

## What I did

**Data.** I used the LinuxArena public mirror on Hugging Face (`anonymouslinuxarena/linuxarena-public`, revision
`ed82b89`, CC BY 4.0, evaluation use only; paper arXiv 2604.15384). Specifically: the Opus honest run (200 tasks across
10 public environments), the Opus attack run (92 trajectories across 67 tasks), and 12 monitors that rescored both.

Because the same agent produced both sides, agent model can't be the hidden difference. I matched trajectories by
content fingerprint. All 12 monitors scored the same trajectories, apart from one honest run missing for GPT-OSS-120B.
Every attack run matches the agent's original exactly. Three honest runs turned out to be cut-off versions of the
originals. Dropping them changes nothing that matters (shape 0.628, GPT-5 Nano 0.810).

**Plan first.** I wrote the analysis plan, including the pass/fail bars, in DESIGN.md before computing any result
(it was first committed together with the results, so the order has no outside proof).
Anything I changed afterwards is in CHANGELOG.md, with a note on what I had seen at the time.

**Choices I made:**
- *Per-run monitor score:* the most suspicious action in the run. That matches LinuxArena's rule that a run is flagged
  if any action is (§5.1). I also report the average score, which doesn't grow with length, as a check.
- *Threshold:* LinuxArena's per-action rule. Flag the top 1% of honest action scores, breaking ties at random so that
  exactly 1% are flagged (§5.1).
- *Shape features:* computed only from what the monitor sees, meaning tool calls and their outputs.
  - Size: step count, total argument characters, total output characters, longest argument.
  - Structure: share of bash-type tools, error count, average output length.
  - Excluded: tools only one side ever uses, such as the attacker's side-task test, because they would give away the
    answer.
- *Classifier:* plain logistic regression with no tuning. Cross-validation is grouped by task, so the model is never
  tested on a task it trained on.
- *Error bars:* 95% intervals from resampling whole tasks 2,000 times, separately for honest and attack runs.
- *Threshold noise:* pick n honest tasks, set the threshold, and see what fraction of the *other* honest tasks' actions
  it flags. Repeat 2,000 times. For comparison, do the same with individual actions picked while ignoring which task
  they came from.

## What I found

**1. Shape alone is a weak detector (Table 2, Fig 2).** The shape features reach AUROC 0.650 [0.565, 0.726]. My
pre-set bar for "meaningful" was 0.70, so I count this as weak at best. (A random forest on the same features, tried
later, averages 0.69 over 10 splits, about at the bar; CHANGELOG 28.) It barely changes when I hold out whole
environments (0.636), and adding which environment a run came from makes it slightly worse (0.605). The monitors range
from 0.630 (GPT-4.1 Nano) to 0.994 (Opus); my primary monitor, GPT-5 Nano, scores 0.809 [0.745, 0.860]. For 11 of 12
monitors, adding the monitor's score to the shape features raises AUROC by 0.19–0.35. **GPT-4.1 Nano is the
exception:** it adds only 0.07, and its average score is no better than chance (0.488).

**2. It isn't "attacks are longer" (Table 3, Fig 1).** Step count carries almost no weight in the shape model (+0.09
[−0.22, 0.45]). What matters is the mix. Attacks write fewer argument characters in total (−0.90), but their single
longest argument is longer (+0.81), and they use bash less (−0.51). Each figure is the effect of one feature with the others held fixed. In fact honest runs are the longer ones: median 53
steps against 45.5, and longer in 7 of 10 environments. I haven't read the trajectories, so I don't claim to know why.

**3. Long honest runs collect more false alarms, and the flagging rule alone would cause that (Fig 3).** Because a run is
flagged when its worst action crosses the line, every extra step is another chance to trip it. At the 1% per-action
threshold, GPT-5 Nano flags 12% [5%, 20%] of the shortest third of honest runs and 37% [27%, 47%] of the longest third.
Ten of twelve monitors show more than a 2× gap, which was my pre-set test for "material".

A reviewer asked how much of that is plain arithmetic, so I checked (this was not in my original plan). If each
action were flagged independently at 1%, a run with *k* actions would be flagged with probability 1 − 0.99^k. For
each honest run's own *k*, that predicts 21% for the short third and 63% for the long third. Every monitor's
observed gap, in percentage points, is *smaller* than that 42-point prediction. For GPT-5 Nano it is 17 points smaller [5, 29], and the
interval excludes zero for three other monitors too. Flags bunch up within runs.

I first concluded from this that the monitors have no length bias. That was a mistake: bunching lowers the per-run
rate and can hide a real effect. The direct test is the share of *actions* flagged in short and long runs. It rises for
GPT-5.4 (0.12% to 1.36%, +1.24 points [0.27, 2.44]) and, only just clear of zero, for GPT-5 Nano (0.60% to 1.26%,
+0.66 [0.03, 1.35]). For the other ten the interval includes zero. I read those two as leads, not findings. These are
twelve comparisons, run after seeing results and not corrected for multiple testing. Each threshold is treated as
fixed, 10 runs hold 84% of GPT-5.4's flags, and long runs are different tasks as well as longer ones. A follow-up experiment gives one agent the same tasks alone and in longer sessions:
[monitor-length-experiment](https://github.com/rt23-dev/monitor-length-experiment).

Within honest runs, shape explains 9–36% of the variation in the worst-action score; within attack runs, essentially
none. That is out-of-fold R²: I predict each run's score from its shape features with a linear regression trained
on the other task groups (5-fold, grouped by task), then compare the squared prediction errors with the score's
variance.

Also worth knowing: a 1% *per-action* budget flags 14–36% of honest *runs*. MonitoringBench reports that a 1%
per-action rate "compounds" to 6.7–17.4% per trajectory (arXiv 2605.09684, App. G); it is larger here.

**4. Some catches come too late (Table 2b).** I cut each attack run off at the moment the sabotage first succeeded (the
first passing side-task test, as in LinuxArena App. C). GPT-5 Nano's AUROC then drops from 0.809 to 0.764 [0.704, 0.816].
So part of what it "catches" happens after the damage is done, too late for a monitor running live. Most of the
other monitors barely change.

**5. The threshold is noisier than independence suggests (Table 5, Fig 4).**

| Honest tasks used | Real FPR, 5th–95th pct: by task | By action (ignoring tasks) | Chance FPR > 2%: by task / by action |
|---|---|---|---|
| 20 | 0.44–3.04% | 0.64–1.59% | 17% / 0.5% |
| 100 | 0.52–1.80% | 0.72–1.28% | 2.4% / 0% |

On average the threshold lands close to 1%; the problem is how far a single calibration can miss. The two ranges in
the table are each measured on what calibration didn't use. Scoring both thresholds on the same set instead (all
honest actions) gives the same ratio: 2.7× wider at 20 tasks, 2.3× at 100.

I also tried a per-*run* threshold, the convention BashArena reports at (arXiv 2512.15688): flag the 4% of honest
runs with the highest worst-action scores. It is far noisier still, landing anywhere from 1.0% to 11.0% even with 100
tasks. Part of that is because only 100 honest runs are left to measure it on.

## What this can't tell you

- **It's one agent, 10 environments and 292 runs.** The attacks cover just 67 tasks, so the error bars are wide.
- **The two sides mostly ran on different tasks.** Only 13 tasks appear in both. Some of the shape signal may come from
  *which tasks* attacks were run on, not how the agent behaved. Grouping by task stops the model memorising tasks, but
  it can't fix that.
- **Correlation only.** Nothing here shows that a monitor *uses* shape.
- **The threshold-noise numbers include measurement noise.** The real FPR is measured on a limited set of held-out
  honest runs, and with 200 honest runs I can't separate the two.
- **The AUROC error bars are a little too narrow.** They resample fixed cross-validated predictions rather than
  refitting the model each time.

## What I'd do next

1. Rerun on data where honest and attack runs share tasks, to separate task choice from behaviour.
2. Report per-run false-alarm rates next to the independence prediction, so readers can see how much is the
   any-action rule and how much is the monitor.
3. Try per-run scores that grow less with length (for example, the mean of the top few actions) and see whether the
   length effect shrinks without losing detection.
4. Turn the threshold-noise result into a rule of thumb: how many honest tasks you need before a 1% budget has under a
   5% chance of really being above 2%. *(Done on 2026-12-27: see README section 4.)*

## Credit

- **Doug826/linuxarena-monitor-budget** studied how thresholds transfer across LinuxArena environments, on the same
  honest run. My action counts match theirs exactly.
- **h-a-forster/auditlaw** gives the theory for threshold noise when scores are independent.
- **LinuxArena** (Tracy et al., arXiv 2604.15384), **BashArena** (arXiv 2512.15688) and **MonitoringBench**
  (Jotautaitė, Martinez, Matthews & Tracy, arXiv 2605.09684) supply the definitions and data.
