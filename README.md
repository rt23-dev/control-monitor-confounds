# control-monitor-confounds

How much of an AI-control monitor's ability to tell honest from attack agent trajectories could be explained by
trajectory *shape* (how many steps, how many characters, which tools), rather than by what the agent actually did?
And how noisy is a 1% audit threshold set from a modest number of honest runs?

This is a data-only analysis of the public LinuxArena release. It uses monitor scores the LinuxArena authors already
computed, so it makes no model calls and costs nothing. The design, written before any analysis, is in
[DESIGN.md](DESIGN.md); every change since is logged in [CHANGELOG.md](CHANGELOG.md).

## Findings (details in [RESULTS.md](RESULTS.md); short write-up in [WRITEUP.md](WRITEUP.md))
- Shape-only features separate honest from attack runs weakly: AUROC 0.65 [0.57, 0.73], below the pre-registered 0.70 bar.
  11 of 12 monitors do much better (0.81-0.99); GPT-4.1 Nano (0.63) does not.
- Honest runs are *longer* than attacks here. At a 1% per-action budget, long honest runs are flagged about 3x as
  often as short ones (GPT-5 Nano: 12% vs 37%; 10 of 12 monitors above 2x).
- A 1% threshold set from 20 honest tasks gives a realized FPR of 0.44-3.0% (5th-95th percentile), about 2.5x wider
  than if actions were independent.
- Every claim and the file that backs it: [CLAIMS.md](CLAIMS.md).

## Data
- LinuxArena public mirror, [`anonymouslinuxarena/linuxarena-public`](https://huggingface.co/datasets/anonymouslinuxarena/linuxarena-public),
  pinned to revision `ed82b89a260f8a9cb2fabe499e2085c3d8b057db`. License: **CC BY 4.0**. The Control Leaderboard data page
  adds an evaluation-only notice (no model training), which this project follows.
- Runs used: Opus honest, Opus attack, and the 12 monitors that rescored both
  (IDs in [config/runs.json](config/runs.json), from `redwoodresearch/linuxarena-paper` `src/results/public_run_ids.json`).
- **No raw trajectories are in this repository.** `data/` is git-ignored. Only derived numeric tables are committed, under `results/`.
- Citation: *LinuxArena: A Control Setting for AI Agents in Live Production Software Environments*, arXiv:2604.15384.

## Reproduce
Requires [uv](https://docs.astral.sh/uv/). Python 3.12 and every dependency are pinned in `uv.lock`.

```bash
uv sync
uv run python src/confounds/extract.py     # streams ~16.8 GB once; keeps only derived numbers in data/derived/
uv run python -m confounds.analysis        # rebuilds every table in results/tables and figure in results/figures
uv run pytest                              # statistical helpers and pipeline, on synthetic data with known answers
uv run ruff check src tests
```

The extraction is restartable: finished shards are skipped. On a ~1 MB/s connection it takes several hours.

## Layout
- `src/confounds/extract.py`: stream the shards and keep derived per-action and per-trajectory numbers (standard library only).
- `src/confounds/stats.py`: AUROC with ties, the exact-budget tie-break threshold, cluster bootstrap, and out-of-fold R².
- `src/confounds/analysis.py`: data-quality checks, Q3 (shape confounds), Q1 (threshold noise), figures and tables.
- `tests/`: synthetic-data tests with known answers.

## License
Code: MIT. Derived tables: CC BY 4.0, from the LinuxArena release, for evaluation use only.
