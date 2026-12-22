# Are AI-control monitors just counting characters?

In AI control, a weaker *trusted monitor* watches a stronger agent and gives each action a suspicion score from 0 to
10. If an action scores above a threshold, a human audits it. Benchmarks then report how well each monitor separates
honest runs from runs where the agent is secretly sabotaging something.

I wanted to know two things:

1. **Could a monitor look good for boring reasons?** If attack runs are shorter, wordier or use different tools, then
   something that only counts steps and characters might do nearly as well as an LLM monitor. In that case the
   benchmark would partly be measuring *shape*, not understanding.
2. **How much should you trust a "1% false-positive" threshold** that was set from a modest number of honest runs?

I answered both using only public data: the monitor scores the LinuxArena team already released. The code makes no
model API calls (you can check `src/`), and the dataset is a free download, so the project cost nothing beyond running it
on my own computer.

## What I found

**Question 1: shape is a weak detector, though the evidence isn't conclusive.** Features that ignore what the agent
actually did and only measure shape (step counts, character counts, tool mix) separate honest from attack runs with
an AUROC of 0.65 [0.57, 0.73]. Before seeing any results I had set 0.70 as the bar for "meaningful". The point
estimate is below that bar, but the interval reaches 0.73, and only 13 tasks have both honest and attack runs, so I
can't rule shape out. 11 of the 12 monitors do much better, at 0.81 to 0.99. The one exception is GPT-4.1 Nano, at
0.63, which is no better than shape.

**1. Flagging a run when *any* action crosses the line penalizes long runs, even if the monitor ignores length.** Honest runs here are longer than attacks (median 53 steps against 45.5). At a 1% per-action budget, GPT-5
Nano flags 12% of the shortest third of honest runs and 37% of the longest third. But arithmetic
alone predicts a large gap. If each action were flagged independently with probability 1%, a run with *k* scored actions would
be flagged with probability 1 − 0.99<sup>k</sup>: about 18% at 20 actions, 41% at 53 and 63% at 100. Applying that to each
honest run's own action count predicts 21% for the short third and 63% for the long third, a 42-point gap.

Every monitor's observed gap is *smaller* than that prediction. For four of them (GPT-5 Nano, GPT-5.4, GPT-OSS-120B,
GPT-5 Mini) the 95% interval excludes zero. In other words, flags bunch up in fewer runs than independence implies,
because a run with one suspicious-looking action tends to have several.

**That does not show the monitors are free of length bias.** An earlier version of this page said it did, and that was
wrong: clustering lowers the per-run rate and can hide a real effect. The direct test is the share of *actions*
flagged, which shouldn't change with length if a monitor treats every action alike. For GPT-5.4 it rises from 0.12% in
short runs to 1.36% in long ones (+1.24 points [0.27, 2.44]). For GPT-5 Nano it rises from 0.60% to 1.26% (+0.66
[0.03, 1.35]), only just clear of zero. For the other ten the interval includes zero, and four of them point the other way.
So there is some evidence of a length effect in two monitors and no clear answer for the rest. With twelve
comparisons, one marginal result is unsurprising, and long runs are also different tasks, so length may not be the cause.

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

"Short" means fewer than 39 steps and "long" means 65 or more. Those cut-offs split all the primary monitor's runs,
honest and attack together, into thirds. "Gap minus prediction" carries a 95% task-level bootstrap interval. This
comparison and the per-action test were added after I had seen results and were not in my original plan (CHANGELOG
entries 19 and 22). Sources: `results/tables/table_length_tertiles.md`, `results/tables/table_length_vs_independence.md`,
`results/tables/table_action_rate_by_length.md`, Fig 3.

**2. A "1%" threshold set from a few honest runs is much noisier than it looks.** I set the threshold from 20
randomly chosen honest tasks, measured the false-positive rate on the other honest tasks, and repeated this 2,000
times. The real rate landed anywhere from 0.44% to 3.04% (5th to 95th percentile), and it was above 2% in 17% of
repeats.

*The comparison.* I then did the same thing but drew the same number of individual actions at random from all
honest actions, ignoring which task each came from. That is what you would get if actions were independent. This
time the range was only 0.64% to 1.59%. The task-based range is 2.7× wider (a width of 2.60 points against 0.95).
With 100 tasks the gap shrinks to 2.3× (0.52–1.80% against 0.72–1.28%).

Those two ranges are each measured on what the calibration didn't use (held-out tasks, or undrawn actions), so they
aren't scored on exactly the same set. As a like-for-like check, I scored both thresholds on all honest actions. The
ratio is the same: 2.7× at 20 tasks and 2.3× at 100 (CHANGELOG entry 20). Source:
`results/tables/table5_q1_threshold_noise.md`, Fig 4.

**How the error bars are made.** Actions from the same task are correlated, so I resample whole tasks, not single
runs or actions. Each of 2,000 times, I draw tasks with replacement (honest and attack separately), keep every run
from each drawn task, and recompute the number. The 95% interval is the middle 95% of those 2,000 values.

The full numbers are in [RESULTS.md](RESULTS.md). The short write-up is [WRITEUP.md](WRITEUP.md), and
[CLAIMS.md](CLAIMS.md) maps every claim to the table or figure that backs it.

## Limitations

- **One agent.** Every run comes from the same agent model ("Opus"), so none of this is shown for other agents.
- **A small sample.** 200 honest and 92 attack runs across 10 environments, and the attacks cover only 67 tasks.
  That is why the intervals are wide.
- **Monitors I didn't choose.** The 12 monitors are the ones LinuxArena published scores for. Results may not carry
  over to other monitors or prompts.
- **Mostly different tasks.** Only 13 tasks appear on both the honest and the attack side. Some of the shape signal
  may come from *which tasks* attacks were run on, not from how the agent behaved.
- **Correlation, not mechanism.** Nothing here shows that a monitor actually *uses* length or shape.
- **Measurement noise in question 2.** The real false-positive rate is measured on a limited set of held-out honest
  runs, and that adds noise I can't separate out with only 200 honest runs.
- **Three imperfect runs.** Three honest runs were scored on a cut-off version of the agent's run. Dropping them
  changes nothing that matters (CHANGELOG entry 17).

## How I tried to keep myself honest

- **I wrote the plan down first.** [DESIGN.md](DESIGN.md) fixes the features, models and pass/fail bars before any
  result was computed.
- **Every change after that is logged** in [CHANGELOG.md](CHANGELOG.md), with what I had seen when I made it. That
  includes a mistake caught in review: I had overstated how well the monitor reruns matched the original agent runs.
- **One command rebuilds every table and figure**, and tests check the statistics code on synthetic data where the
  right answer is known.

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

## Reproduce it

You need [uv](https://docs.astral.sh/uv/). Python 3.12 and every dependency are pinned in `uv.lock`.

```bash
uv sync
uv run python src/confounds/extract.py   # streams ~16.8 GB once, keeps only derived numbers in data/derived/
uv run python -m confounds.analysis      # rebuilds every table and figure in results/ (~4 minutes)
uv run pytest                            # tests on synthetic data with known answers
```

The download is restartable: shards that already finished are skipped. On a slow connection it takes a few hours.

## What's where

- `src/confounds/extract.py`: streams the dataset and keeps only per-action and per-trajectory numbers.
- `src/confounds/stats.py`: AUROC with ties, the exact-budget threshold, the cluster bootstrap and out-of-fold R².
- `src/confounds/analysis.py`: data checks, both questions, and every table and figure.
- `tests/`: checks of the code above.

## License

The code is MIT-licensed. The derived tables are CC BY 4.0, from the LinuxArena release, for evaluation use only.
