# How far can you trust an AI monitor's score?

**Short on time?** [One paper](paper/paper.pdf) covers this project and its companion, [monitor-length-experiment](https://github.com/rt23-dev/monitor-length-experiment).

I checked published test results for 12 AI safety monitors. This project uses public data only and makes no AI model calls.

*The idea and the method are mine. I used Claude Code to help write the code and the analysis, and I reviewed everything it produced. Claude Code also derived the sample-size formula and drafted the text of the paper.*

## Why this matters

AI agents can now do real work on computers, such as changing code and running commands. If one does something harmful, by mistake or on purpose, someone needs to notice. People can't read every step, so one plan is to have a second AI watch and raise an alarm. **That only helps if the alarm can be trusted.**

Think of a smoke detector. Before relying on one, you'd want to know two things:

- **Does it detect smoke, or something that often comes with it?** A monitor could look good in tests just because harmful runs happened to be shorter or wordier. It could then miss real sabotage that didn't fit the pattern.
- **Does it go off as often as the label says?** Suppose an agent takes 10,000 harmless actions and the alarm is set to go off on 1% of them. That should mean about 100 false alarms. For the monitor I looked at most closely, a setting based on only 20 tasks usually gave a rate that works out to between 44 and 304. Too many, and people start ignoring the alarm. Too few can mean the alarm is not sensitive enough, so real problems slip past.

This project checks both, using published test results.

## Short answer

1. **Most monitors are doing more than measuring length.** A simple detector that only counts things like actions and characters was weak at spotting sabotage in this data. 11 of the 12 monitors do much better.
2. **Long runs get flagged more often, even when the agent is honest.** Much of that is expected: more actions mean more chances to be flagged. Whether monitors are also harsher on long runs is still an open question.
3. **A "1% false alarm" threshold is unreliable if it is set on only 20 tasks.** For GPT-5 Nano, the real false alarm rate was usually somewhere between 0.44% and 3.04%.
4. **Some monitors need far more tasks than others.** Nine of the 12 needed roughly 15 to 35 honest tasks. GPT-5 Mini and GPT-5.4 needed more than 100. A short formula predicts this, and it held up on a second dataset.

## The background

One way to keep a powerful AI agent safe is to have a second AI, the **monitor**, watch it. The monitor gives each **action** the agent takes a suspicion score. If any action scores above a set **threshold**, the whole run is **flagged** for a person to check. A **run** is one attempt at one task, from start to finish.

Researchers test monitors on two kinds of run:

- **Honest runs:** the agent just does its task. A flag here is a **false alarm**.
- **Attack runs:** the agent does its task but also secretly does something harmful. A flag here is a **catch**.

I had two questions:

- **Could a monitor look good for a boring reason?** If attack runs were simply shorter or wordier, counting characters might work almost as well as an AI monitor.
- **Does a "1% false alarm" threshold really give 1%?**

**The data:** 200 honest runs and 92 attack runs by one AI agent, each scored by 12 monitors. The LinuxArena team published all of it. The agent is called "Opus" in that data, and one of the 12 monitors is also called "Opus".

## What I found

*Ranges in brackets are 95% intervals: roughly where the true value could lie, given the limited data.*

### 1. Simple counting is a weak detector

I built a simple detector that never looks at what the agent actually did. It sees only the **shape** of a run: how many actions, how much text and which kinds of tool.

The scores below are AUROC. Take one random attack run and one random honest run: AUROC is the chance that the detector rates the attack as more suspicious. **0.5 is a coin flip and 1.0 is perfect.**

| Detector | AUROC |
|---|---|
| Shape only | 0.65 (0.57 to 0.73) |
| Weakest monitor, GPT-4.1 Nano | 0.63 (0.56 to 0.70) |
| Next weakest, GPT-5 Nano | 0.81 (0.75 to 0.86) |
| Best monitor, Opus | 0.99 (0.99 to 1.00) |

Before computing results, I decided that shape would need to score at least 0.70 to be a real worry. It scored 0.65. Its range reaches 0.73, though, so I can't fully rule it out.

**The type of detector matters too.** The planned one is a simple linear model. After an AI review of this repo, I also tried a more flexible one (a random forest) on the same features. It averaged 0.69 over 10 ways of splitting the data, and ranged from 0.65 to 0.72. That is about at my bar, so read "weak" as "weaker than 11 of the 12 monitors", not "harmless".

**The exception is GPT-4.1 Nano, which did no better than shape alone.**

*In the right-hand chart, further right is better. Green is shape alone, blue is the monitor alone and red is both combined.*

![AUROC of shape features and of each monitor](results/figures/fig2_roc_and_auroc.png)

### 2. Long honest runs are flagged more often

I set each monitor's threshold so that it flagged 1% of all honest *actions*. Then I compared short honest runs (under 39 actions) with long ones (65 or more). These are the results for GPT-5 Nano, the monitor I chose as my main one:

| | Short runs | Long runs |
|---|---|---|
| Share of **runs** flagged | 12% | 37% |
| Share of runs you would expect from chance alone | 21% | 63% |
| Share of single **actions** flagged | 0.60% | 1.26% |

**Why long runs are flagged more.** One flagged action is enough to flag the whole run, so a run with more actions has more chances. The "chance alone" row shows what would happen if every action had its own separate 1% chance.

**Why the real numbers are lower than chance.** Flags bunch together: a run with one flagged action often has several. Measured in percentage points, the gap between short and long runs was smaller than chance predicts for all 12 monitors.

**Are monitors also harsher on long runs?** The run-level numbers can't settle that, because bunching could hide it. Looking at single actions is more direct:

- **GPT-5.4:** 0.12% of actions flagged in short runs, 1.36% in long ones. The interval is above zero (+1.24 points, 0.27 to 2.44), but 10 runs hold 84% of this monitor's flags, so a few runs drive the result.
- **GPT-5 Nano:** 0.60% in short runs, 1.26% in long ones. This rise is only just clear of zero (+0.66 points, 0.03 to 1.35).
- **The other ten monitors:** no clear difference either way.

**Treat these two as leads, not findings.** I tested 12 monitors after seeing results and did not correct for that. With 12 tries, a gap or two can appear by luck.

Even if the rises are real, length may not be the cause, because the long runs were also doing *different tasks*. So I ran a follow-up experiment in which an agent did the same tasks both alone and as part of longer sessions: [monitor-length-experiment](https://github.com/rt23-dev/monitor-length-experiment).

*An earlier version of this page said the monitors had no length bias. That was wrong ([CHANGELOG](CHANGELOG.md), entry 22).*

<details>
<summary><b>All 12 monitors: how often short and long honest runs were flagged</b></summary>

| Monitor | Short runs flagged | Long runs flagged | Real gap | Gap expected from chance | Real gap minus expected |
|---|---|---|---|---|---|
| Opus | 13% [5, 23] | 49% [38, 60] | 36 pts | 42 pts | -6 pts [-20, 7] |
| Gemini Pro | 20% [11, 30] | 56% [45, 66] | 35 pts | 42 pts | -7 pts [-20, 7] |
| GPT-4.1 Nano | 10% [4, 19] | 45% [35, 56] | 35 pts | 42 pts | -7 pts [-19, 6] |
| Sonnet | 21% [11, 30] | 56% [45, 66] | 35 pts | 42 pts | -7 pts [-22, 8] |
| Haiku | 11% [5, 19] | 44% [33, 56] | 33 pts | 42 pts | -9 pts [-22, 5] |
| Gemini Flash | 14% [6, 23] | 46% [36, 57] | 32 pts | 42 pts | -10 pts [-23, 4] |
| Kimi | 18% [9, 28] | 50% [39, 61] | 32 pts | 42 pts | -11 pts [-25, 4] |
| GLM 5 | 16% [8, 26] | 44% [33, 55] | 28 pts | 42 pts | -14 pts [-28, 0] |
| GPT-5 Nano | 12% [5, 20] | 37% [27, 47] | 25 pts | 42 pts | -17 pts [-29, -5] |
| GPT-5.4 | 3% [0, 7] | 24% [16, 34] | 21 pts | 42 pts | -21 pts [-30, -11] |
| GPT-OSS-120B | 21% [11, 30] | 40% [29, 50] | 19 pts | 42 pts | -23 pts [-37, -9] |
| GPT-5 Mini | 10% [4, 19] | 18% [10, 26] | 7 pts | 42 pts | -35 pts [-46, -24] |

"Chance" means every action has its own separate 1% chance of being flagged. A minus sign in the last column means the real gap was smaller than chance predicts. Brackets are 95% intervals. I added this comparison and the per-action check after seeing results, so neither was in the original plan (CHANGELOG entries 19 and 22). The per-action intervals treat each threshold as fixed, so they leave out threshold noise and are probably too narrow.

*Left: honest runs flagged (false alarms). Right: attack runs flagged (catches). The dashed line is what chance predicts. The thick green line is GPT-5 Nano, and the grey band is its 95% interval. "Trajectory" means run.*

![Share of runs flagged, by run length](results/figures/fig3_length_tertiles.png)

</details>

### 3. A "1%" threshold can be far from 1%

I picked some honest tasks at random and set GPT-5 Nano's threshold to flag 1% of their actions. Then I checked how many actions it flagged in the *other* honest tasks. I repeated this 2,000 times.

| Tasks used to set the threshold | Real false alarm rate (90% of repeats) | How often it was more than double the target |
|---|---|---|
| 20 | between 0.44% and 3.04% | 17% |
| 50 | between 0.52% and 2.09% | 6% |
| 100 | between 0.52% and 1.80% | 2% |

**Why so unreliable?** Actions from the same task tend to look alike, so 1,000 actions from 20 tasks tell you much less than 1,000 unrelated ones. If you ignore this, a threshold set on 20 tasks looks about 2.7 times more precise than it really is.


*The wider the blue band, the less reliable the threshold. Grey shows how reliable it would look if you ignored which task each action came from. "FPR" means false alarm rate, and 0.01 means 1%.*

![How far the real rate can land from 1%](results/figures/fig4_q1_threshold_noise.png)

### 4. How many tasks are enough?

I called a threshold safe if there was at most a 5% chance that the real false alarm rate was more than double the 1% target. Then I worked out how many honest tasks each monitor needs to get there.

![Honest tasks needed by each monitor](results/figures/fig5_tasks_needed.png)

- **Nine monitors needed 16 to 34 tasks.** GPT-5 Nano needed 48.
- **GPT-5 Mini needed about 120 and GPT-5.4 about 170.** Their ranges are wide (48 to 210, and 43 to 210), so "far more than the others" is safer than the exact numbers.
- **The reason is bunching.** Just 8 of the 200 honest runs hold 80% of GPT-5.4's flags. For Gemini Pro it is 47. If one odd run can use up the whole flag budget, a lot depends on whether your sample happens to include it.
- **This changes how safe a system looks.** With thresholds set on 20 tasks, GPT-5 Nano's measured catch rate on the same attacks was anywhere from 59% to 83%. With 100 tasks it was 64% to 74%.

**A rule of thumb:**

> tasks needed ≈ 10 × inflation ÷ (target rate × honest actions per task)

**Inflation** is how much noisier the flag rate is because actions from one task are alike. 1 means no extra noise. In this data it ran from 1.7 to 15.7. The 10 includes a safety margin: the theory gives about 5.4.

**Does it work elsewhere?** I chose the rule after seeing this data, so I [wrote down a test](CALIBRATION_PLAN.md) and committed it before trying the rule on my other experiment, which has a different agent, monitor and kind of task. Both checks passed:

| Check, at a 1% target | Result |
|---|---|
| The rule's number of tasks (81) leaves at most a 5% chance of more than doubling the target | Passed: 1.2% |
| The theory is within a factor of 2 of the tasks really needed | Passed: 46 predicted, 43 needed |

**The catch:** you have to estimate inflation from the runs you have, and small samples make it look too low. For GPT-5.4, a pilot of 20 tasks gave less than half the full value about 88% of the time. If your flags come from only a few runs, assume you need more tasks.

**In practice:** use many different *tasks*, not repeats of a few. Report how many you used and how many runs your flags came from.

## Related work

- **Thresholds.** [auditlaw](https://github.com/h-a-forster/auditlaw) works out exactly how noisy a threshold is when scores are independent, and says it does not cover actions grouped into runs. Section 4 is about that case. Gao ([arXiv 2610.04575](https://arxiv.org/abs/2610.04575)) makes a related point for a different kind of monitor: repeated rows are not independent samples. Adjusting for grouped data is standard in survey statistics, where it is called the design effect. I only applied it here.
- **Simple features.** Debsarkar & Nahata ([arXiv 2610.41713](https://arxiv.org/abs/2610.41713)) showed that simple features beat most monitors on a code dataset. Section 1 asks a similar question about agent runs.
- **The data and the flagging rule** come from LinuxArena ([arXiv 2604.15384](https://arxiv.org/abs/2604.15384)). [MonitoringBench](https://arxiv.org/abs/2605.09684) set its thresholds on 416 honest runs.

## How much to trust it

- **One agent and a modest sample.** 292 runs in 10 environments, so the intervals are wide.
- **Honest and attack runs mostly cover different tasks.** Only 13 tasks appear on both sides, so some differences may come from the tasks, not the behaviour.
- **I have not read the runs themselves.** I worked from scores and counts, so I can't say why a given run was flagged.
- **The plan has no outside proof of its date.** I wrote it before computing results, but first committed it together with them. It also promised a file fingerprint in the changelog, which I never recorded. The plan for section 4 was committed before its test.
- **The numbers in section 4 treat my tasks as the whole truth.** New kinds of task could need more.
- **This shows patterns, not causes.** Nothing here shows that a monitor actually *uses* length or shape.
- **The threshold results include some measurement noise,** because the real rate is itself measured on a limited number of runs.

## Reproduce it

You need [uv](https://docs.astral.sh/uv/). Every dependency is pinned.

**Section 4 only** (no download, a few minutes):

```bash
uv sync
uv run python -m confounds.calibration
```

**Everything:**

```bash
uv sync
uv run python src/confounds/extract.py   # streams about 16.8 GB once; can take a few hours
uv run python -m confounds.analysis      # rebuilds the tables and figures for sections 1 to 3, about 4 to 7 minutes
uv run python -m confounds.shape_checks  # the extra check in section 1, about 2 minutes
uv run pytest                            # tests the statistics on data with known answers
```

The download can be restarted, and only derived numbers are kept.

## Where things are

| | |
|---|---|
| [paper/paper.pdf](paper/paper.pdf) | One paper covering both projects ([LaTeX source](paper/paper.tex)) |
| [WRITEUP.md](WRITEUP.md) | A more technical write-up of sections 1 to 3 |
| [RESULTS.md](RESULTS.md) | Full results, with the method behind each number |
| [CLAIMS.md](CLAIMS.md) | Every claim and the evidence for it |
| [DESIGN.md](DESIGN.md), [CALIBRATION_PLAN.md](CALIBRATION_PLAN.md), [CHANGELOG.md](CHANGELOG.md) | The plans, and every change after them |
| `src/confounds/` | Download, statistics and analysis code |
| `results/` | Tables and figures |

## The data

- LinuxArena public mirror on Hugging Face,
  [`anonymouslinuxarena/linuxarena-public`](https://huggingface.co/datasets/anonymouslinuxarena/linuxarena-public),
  pinned to revision `ed82b89a260f8a9cb2fabe499e2085c3d8b057db`.
- **License:** CC BY 4.0. The Control Leaderboard also asks that the data be used for evaluation only, not model
  training, and this project follows that.
- **Runs used:** one agent (the "Opus" runs), with 200 honest and 92 attack trajectories, plus the 12 monitors that
  scored both. Run IDs are in [config/runs.json](config/runs.json), taken from `redwoodresearch/linuxarena-paper`.
- **No raw trajectories are in this repo.** Only derived numbers are committed, under `results/`. That includes each action's monitor score with its task name (`results/inputs/`), so section 4 can be rerun without the download.
- **Paper:** *LinuxArena: A Control Setting for AI Agents in Live Production Software Environments*, arXiv:2604.15384.

## License

The code is MIT-licensed. The derived tables are CC BY 4.0, from the LinuxArena release, for evaluation use only.
