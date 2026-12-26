# How far can you trust an AI monitor's score?

A check on published AI-safety benchmark data. It uses public data only and makes no AI model calls.

**Short answer:**

1. **Most monitors are not just counting characters.** Simple measures such as run length and text size detect sabotage only weakly. 11 of 12 AI monitors do much better.
2. **Long honest runs get flagged far more often.** Much of that is expected, because more actions mean more chances to be flagged. Whether monitors also treat long runs more harshly is unresolved.
3. **A "1% false alarm" threshold set on 20 tasks is unreliable.** In 90% of repeats the real rate landed between 0.44% and 3.04%; the rest were further out.

## The background

One way to keep a powerful AI agent safe is to have a second AI, the **monitor**, score each action it takes for suspicion. If any action scores above a set **threshold**, the run is **flagged** for a person to check.

Benchmarks test monitors on two kinds of run: **honest** runs, where the agent just does its task, and **attack** runs, where it also secretly does something harmful. A good monitor scores attack runs higher.

I had two questions:

- **Could a monitor look good for a boring reason?** If attack runs were simply shorter or wordier, counting characters might work almost as well as an AI monitor.
- **Does a "1% false alarm" threshold really give 1%?**

**The data:** 200 honest runs and 92 attack runs by one agent, scored by 12 monitors, all published by the LinuxArena team.

## What I found

### 1. Simple counting is a weak detector

I built a detector that never looks at what the agent did. It sees only the "shape" of the run: number of steps, amount of text and mix of tools.

The scores below are AUROC. **0.5 is a coin flip and 1.0 is perfect.**

| Detector | AUROC (95% interval) |
|---|---|
| Shape only | 0.65 (0.57 to 0.73) |
| Weakest monitor, GPT-4.1 Nano | 0.63 (0.56 to 0.70) |
| Next weakest, GPT-5 Nano | 0.81 (0.75 to 0.86) |
| Best monitor, Opus | 0.99 |

Before computing results I set 0.70 as the bar for shape to count as "meaningful". It missed the bar, but the interval reaches 0.73, so I can't fully rule it out.

**The exception is GPT-4.1 Nano, which did no better than shape alone.**

![AUROC of shape features and of each monitor](results/figures/fig2_roc_and_auroc.png)

### 2. Long honest runs are flagged much more often

I set each monitor's threshold so that 1% of honest *actions* were flagged, then compared short and long honest *runs*. For GPT-5 Nano, my main monitor:

| | Short runs | Long runs |
|---|---|---|
| Runs flagged | 12% | 37% |
| Predicted if each action had an independent 1% chance | 21% | 63% |
| **Actions** flagged | 0.60% | 1.26% |

**Longer runs are bound to be flagged more,** because one flagged action flags the whole run. In fact every monitor's gap between short and long runs was *smaller* than that simple prediction, because flags bunch together in the same few runs.

**That does not prove monitors treat long runs fairly.** Bunching can hide a real effect. A more direct check is the share of single actions flagged:

- **GPT-5.4:** up from 0.12% in short runs to 1.36% in long ones (+1.24 points, 0.27 to 2.44).
- **GPT-5 Nano:** up from 0.60% to 1.26% (+0.66 points, 0.03 to 1.35), only just clear of zero.
- **The other ten:** no clear difference either way.

Even for those two, length may not be the cause. Long runs are also *different tasks* with different actions in them. To separate the two, I ran a follow-up experiment that gave an agent the same tasks alone and in longer sessions: [monitor-length-experiment](https://github.com/rt23-dev/monitor-length-experiment).

*An earlier version of this page said the monitors had no length bias. That was wrong ([CHANGELOG](CHANGELOG.md), entry 22).*

<details>
<summary><b>All 12 monitors: how often short and long honest runs were flagged</b></summary>

| Monitor | Short honest runs flagged | Long honest runs flagged | Gap | Gap predicted by independence | Gap minus prediction |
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

"Short" means fewer than 39 steps and "long" means 65 or more. "Predicted by independence" is what you would expect if each action had its own 1% chance of being flagged. Brackets are 95% intervals. I added this comparison and the per-action check after seeing results, so neither was in the original plan (CHANGELOG entries 19 and 22). The per-action intervals treat each threshold as fixed, so they leave out threshold noise and are probably too narrow.

![Share of runs flagged, by run length](results/figures/fig3_length_tertiles.png)

</details>

### 3. A "1%" threshold can be far from 1%

I set a 1% threshold using a random set of honest tasks, then measured how often it really flagged honest actions in the *other* tasks. I repeated this 2,000 times.

| Tasks used to set the threshold | Real false alarm rate (middle 90% of repeats) | Chance the real rate is above 2% |
|---|---|---|
| 20 | 0.44% to 3.04% | 17% |
| 50 | 0.52% to 2.09% | 6% |
| 100 | 0.52% to 1.80% | 2% |

**Why so noisy?** Actions in the same task resemble each other, so 1,000 actions from 20 tasks tell you much less than 1,000 unrelated actions. Treating them as unrelated makes the threshold look about 2.7 times more precise than it is at 20 tasks.

**In practice:** set thresholds on as many different *tasks* as you can, and report how many you used.

![How far the real rate can land from 1%](results/figures/fig4_q1_threshold_noise.png)

## How much to trust it

- **One agent and a modest sample.** 292 runs in 10 environments, so the intervals are wide.
- **Honest and attack runs mostly cover different tasks.** Only 13 tasks appear on both sides, so some differences may come from the tasks, not the behaviour.
- **These are correlations.** Nothing here shows that a monitor actually *uses* length or shape.
- **The threshold results include some measurement noise,** because the real rate is itself measured on a limited number of runs.
- **The plan has no outside timestamp.** I wrote [DESIGN.md](DESIGN.md) before computing results, but it was first committed together with them. Later changes are in [CHANGELOG.md](CHANGELOG.md).
- **Three honest runs were scored on a cut-off copy.** Leaving them out changes no conclusion.

## Reproduce it

You need [uv](https://docs.astral.sh/uv/). Every dependency is pinned.

```bash
uv sync
uv run python src/confounds/extract.py   # streams about 16.8 GB once; can take a few hours
uv run python -m confounds.analysis      # rebuilds every table and figure, about 4 minutes
uv run pytest                            # tests the statistics on data with known answers
```

The download can be restarted, and only derived numbers are kept.

## Where things are

| | |
|---|---|
| [WRITEUP.md](WRITEUP.md) | The short write-up |
| [RESULTS.md](RESULTS.md) | Full results, with the method behind each number |
| [CLAIMS.md](CLAIMS.md) | Every claim and the evidence for it |
| [DESIGN.md](DESIGN.md), [CHANGELOG.md](CHANGELOG.md) | The plan, and every change after it |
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
- **No raw trajectories are in this repo.** Only derived numbers are committed, under `results/`.
- **Paper:** *LinuxArena: A Control Setting for AI Agents in Live Production Software Environments*, arXiv:2604.15384.

## License

The code is MIT-licensed. The derived tables are CC BY 4.0, from the LinuxArena release, for evaluation use only.
