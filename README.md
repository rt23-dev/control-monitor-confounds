# Are AI-control monitors just counting characters?

In AI control, a weaker *trusted monitor* watches a stronger agent and gives each action a suspicion score from 0 to
10. If an action scores above a threshold, a human audits it. Benchmarks then report how well each monitor separates
honest runs from runs where the agent is secretly sabotaging something.

I wanted to know two things:

1. **Could a monitor look good for boring reasons?** If attack runs are shorter, wordier or use different tools, then
   something that only counts steps and characters might do nearly as well as an LLM monitor. In that case the
   benchmark would partly be measuring *shape*, not understanding.
2. **How much should you trust a "1% false-positive" threshold** that was set from a modest number of honest runs?

I answered both using only public data: the monitor scores the LinuxArena team already released. That meant no model
calls, and the whole project cost nothing.

## What I found

- **Shape alone is a weak detector.** Features that never look at what the agent actually did (step counts, character
  counts, tool mix) separate honest from attack runs with an AUROC of 0.65 [0.57, 0.73]. Before looking at results I
  had decided 0.70 would count as meaningful, so this misses the bar. 11 of the 12 monitors do much better (0.81 to
  0.99). The exception is GPT-4.1 Nano, at 0.63: no better than counting characters.
- **Length still causes trouble, just not the expected kind.** Here, honest runs are *longer* than attacks. A run gets
  flagged if *any* of its actions crosses the threshold, so long honest runs get more chances to trip it. At a 1%
  per-action budget, GPT-5 Nano flags 12% of short honest runs and 37% of long ones. Ten of the 12 monitors show
  more than a 2× gap.
- **"1%" depends heavily on which honest runs you calibrate on.** Set the threshold from 20 honest tasks and the
  false-positive rate you actually get lands anywhere from 0.44% to 3.0% (5th to 95th percentile). Treating each
  action as independent, which is the usual implicit assumption, predicts a range about 2.5× narrower.

The full numbers are in [RESULTS.md](RESULTS.md). The short write-up is [WRITEUP.md](WRITEUP.md), and
[CLAIMS.md](CLAIMS.md) maps every claim to the table or figure that backs it.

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
