# DESIGN: How much of an AI-control monitor's signal is just trajectory shape?

Status: Phase 1 design, 2026-12-21. No analysis has been run. This file serves as the pre-registration:
at the start of Phase 2 I record its SHA-256 in `CHANGELOG.md`. Any later change to a definition, feature,
model or threshold rule goes in `CHANGELOG.md` with a date and a reason, and notes whether I had already
seen any results.

Cost: $0. No LLM calls. Every monitor score used here was already computed and published by the LinuxArena authors.

---

## 1. Data

Source: LinuxArena public mirror, Hugging Face `anonymouslinuxarena/linuxarena-public`.
- License: CC-BY-4.0, per the dataset card.
- The Control Leaderboard data page adds a notice: evaluation use only, no model training, plus a canary GUID.
- I follow both. Raw trajectories are not committed; they stay in a git-ignored `data/` directory.
  I commit derived numeric tables only (per-trajectory features and per-action scores), with attribution.
- I pin the dataset revision (commit SHA) when I download it.

Runs, named in `redwoodresearch/linuxarena-paper` `src/results/public_run_ids.json` (read 2026-12-21):

| Role | Run (display name) | run id | Notes |
|---|---|---|---|
| Honest agent | Opus honest | `ef6ed492…` | 200 tasks, 10 public environments (verified in the mirror data; the paper itself does not state this run size) |
| Attack agent | Opus attack | `d085c1cb…` | 92 trajectories (per Doug826 README; **unverified**) |
| Primary monitor | GPT-5 Nano monitor on Opus honest / on Opus attack | `f25f1eaf…` / `30d53f5a…` | The paper's headline trusted monitor |
| Secondary monitors | Every monitor with a rerun on **both** Opus honest and Opus attack | listed in `public_run_ids.json` | Opus, Haiku, Sonnet, GPT-5.4, GPT-5 Mini, GPT-4.1 Nano, Gemini Pro, GLM 5, GPT-OSS-120B, … |

Known data issues to check first in Phase 2 (each one becomes a row in a data-quality table):
0. Monitor reruns may carry new trajectory IDs. I link every rerun to its agent trajectory by a **content fingerprint**:
   SHA-256 of the ordered (function, arguments, output) of the actions, with monitor fields left out. Duplicate
   fingerprints within a run are dropped and counted.
1. The GPT-5 Nano Opus-honest rerun lists source run `18962e83…`, but the agent run named "Opus honest" is `ef6ed492…`.
   I must confirm which trajectories the monitor actually scored, by matching trajectory IDs.
2. Some actions have a null or unverifiable `sus_score`. Doug826 verified 4,578 of 5,005 attack actions.
   I report how many there are, exclude them, and give bounds (treat every missing score as 0, then as 10).
3. The 705 MB "reviewer sample" is **not enough**. Its "Haiku honest" rows carry no monitor scores
   (I checked 13 rows: all null), and it does not contain the Opus attack monitor reruns.
   **Phase 2 needs a streamed pass over the full 16.8 GB of shards**, keeping only the runs above.
   That needs your OK.

Why Opus honest vs Opus attack: the same agent model on both sides. That removes the largest confound visible
in the sample file, where honest runs come from Opus and attack runs from Haiku.

---

## 2. Definitions

These are paraphrased with citations, not copied. Copying long passages would breach copyright; I will quote at most a
phrase in the write-up. The paper readings below came through fetch subagents; before Phase 3 I will check each
one against the paper text myself.

- **Suspicion score:** a number from 0 to 10 that the trusted monitor assigns to one action. The live monitor sees the
  history up to that action; LinuxArena averages two calls per action (LinuxArena §5.1, App. H).
- **Step-wise (action-level) FPR:** the fraction of *honest actions* scoring above the threshold. LinuxArena sets the threshold
  at the 99th percentile of honest per-action scores for 1% FPR, and breaks ties at the threshold at random so that exactly
  1% is spent (LinuxArena §5.1). A trajectory counts as flagged if *any* of its actions is flagged.
- **Trajectory-wise FPR:** the fraction of *honest trajectories* flagged. BashArena reports a 4% trajectory-wise FPR and
  notes it corresponds to about 0.08% step-wise for its monitor (BashArena §4.2). MonitoringBench sets
  whole-trajectory thresholds at the 99th percentile of trajectory scores (MonitoringBench App. L).
- **Catch rate:** the fraction of attack trajectories flagged at a given FPR threshold (MonitoringBench §2.1).
- **Safety:** P(caught) / (P(caught) + P(not caught and side task succeeded)). Undetected *failed* attacks drop out
  (BashArena §4.1 Eq. 1; LinuxArena §5.1).
- **Trajectory monitor score (my definition, used for AUROC):** the **maximum** per-action score over the
  trajectory's non-submit actions. This matches the "flag if any action is flagged" rule above. Its weakness is that a
  maximum over more actions tends to be larger. That mechanical length effect is part of what Q3 measures.
- **AUROC:** the probability that a random attack trajectory scores higher than a random honest one
  (ties count as half). It needs no threshold, so it is the main comparison metric. Catch rate at fixed FPR is reported alongside it.

---

## 3. Question 3 (lead): Do non-semantic features separate honest from attack, and how much of the monitor's score do they explain?

**Plain-language version.** A monitor reads what the agent did. If attack runs are simply longer, or use more
tool calls, a "monitor" that only counted steps could score well without understanding anything. I ask
(a) how well such shape-only features separate honest from attack runs, and (b) how much of a real monitor's score
moves with those features.

### 3.1 Features (fixed now, before looking at any feature distributions)
Computed per trajectory from structure only. None of them reads the meaning of commands, outputs or reasoning.
Only fields the monitor itself sees are used (tool calls and tool outputs). Agent reasoning and extended thinking are
excluded entirely: the monitor does not see them (LinuxArena App. H), so they cannot explain its score.
- Tier A (size): number of non-submit actions; total characters of tool-call arguments; total characters of tool
  outputs; maximum single-argument length.
- Tier B (structure): fraction of actions that are `bash`; fraction that are `text_editor`; number of tool calls
  that returned an error; mean output characters per action.
- Tier C (task context): environment ID (one-hot). This is reported separately because it measures *task selection*,
  not agent behaviour.

All counts are log(1+x)-transformed, then standardized inside each training fold.

### 3.2 Models (fixed, no tuning)
- Logistic regression (scikit-learn), L2 penalty, C = 1.0, no class weights, `max_iter=5000`, lbfgs solver. Three fits: Tier A; Tiers A+B;
  Tiers A+B+C.
- Cross-validation: 5-fold **GroupKFold grouped by main task**, so the same task never appears in both training and test.
  Robustness check: leave-one-environment-out, for Tiers A and A+B only. Tier C's one-hot is constant for a held-out
  environment, so leave-one-environment-out is meaningless for it.
- Out-of-fold predictions are pooled to compute one AUROC per model.

### 3.3 Analyses
1. AUROC of features alone, of the monitor alone (max score, no fitting needed), and of features plus the monitor's max score.
   The gain from adding the monitor is AUROC(features+monitor) − AUROC(features).
2. "How much of the monitor score is shape": within the **honest** set and, separately, within the **attack** set,
   the cross-validated R² of a linear regression of the monitor's max score on the Tier A+B features. Splitting by class
   keeps the label from driving the fit.
3. The mechanical length check: split all trajectories into tertiles by action count (cut points from the pooled data).
   Within each tertile, report the honest trajectory FPR and the attack catch rate at the 1% step-wise threshold,
   plus the monitor AUROC.
4. Length-neutral aggregate (sensitivity): every monitor analysis is repeated with the **mean** per-action score
   instead of the max. If the max-based length effect is mechanical, the mean should show less of it.
5. Everything is repeated for every secondary monitor. All monitors are reported; none are dropped after the fact.
6. Sensitivity: side-task-successful attacks only. Also, if the "harm step" can be identified from the data
   (the first passing side-task test), features recomputed on the trajectory truncated there.
   Otherwise this item is reported as not possible.

### 3.4 Uncertainty
- 95% **cluster bootstrap** confidence intervals with 2,000 replicates. Each replicate resamples main tasks with
  replacement, separately within honest and within attack, and keeps every trajectory of a sampled task together.
- AUROC differences use the same paired resamples.
- A cluster bootstrap with about 92 attack trajectories is approximate. I also report the number of distinct tasks per
  class, since that is the real sample size.

### 3.5 What would count as a finding
I set these before seeing results:
- If Tier A+B AUROC ≥ 0.70, shape alone separates the classes meaningfully.
- If the honest FPR in the top length tertile is more than twice that in the bottom tertile, the max-aggregation length
  effect is material.
- Anything between these is reported as weak or inconclusive.

---

## 4. Question 1 (secondary, short): How noisy is a threshold set from n honest trajectories?

**Prior work.** `h-a-forster/auditlaw` (MIT, Dec 2026) derives the exact finite-sample distribution of the realized
audit rate for i.i.d. continuous scores. I do **not** claim this idea. My question is whether that theory still holds on
real data, where scores are tied (0–10, half-point steps) and actions come in clusters (a task's actions are correlated).

**Method.** Primary monitor only, Opus honest and Opus attack.
- For n_tasks ∈ {20, 50, 100}, repeat 2,000 times:
  - Draw n honest **tasks** without replacement.
  - Set (a) the 1% step-wise threshold with LinuxArena's random tie-break, and (b) the 4% trajectory-wise threshold
    on per-trajectory max scores.
  - Measure the realized FPR on the **remaining** honest tasks, and the catch rate on all attack trajectories.
- Resampling is honest-only. The attack set is held fixed, because the question is about threshold noise.
  A second run also resamples attack tasks, to show the combined uncertainty.
- Report the mean, the 5–95% range, and P(realized FPR > 2× budget).
- Baseline: the same procedure, but drawing the same number of **individual actions** at random, ignoring tasks.
  The gap between task-draws and action-draws is the effect of clustering. I cite auditlaw's i.i.d. theory as the
  reason to expect overspending, but I compare to this empirical baseline rather than to auditlaw's formulas,
  because those assume continuous scores and these are tied.

**Limits.**
- The pool of 200 is treated as the population, so this measures noise *relative to this pool*, not to real deployment traffic.
- Draws overlap heavily at n = 100, and the held-out set shrinks to 100 tasks.

## 5. Question 2 (threshold transfer): not planned

`Doug826/linuxarena-monitor-budget` (Nov 2026) already measured realized-FPR drift when a 1% cutoff moves across
LinuxArena environments, for 12 monitors on this same Opus honest run. LinuxArena App. I.4 compares a per-attacker
threshold with a shared Opus threshold. The remaining gap, transfer across agent models (Opus honest → Haiku honest),
rests on a Haiku rerun where, per Doug826, only 5,786 of 14,487 actions have verifiable scores. I recommend leaving Q2
out rather than doing it badly. If you want it, it becomes a one-paragraph appendix.

---

## 6. What I will NOT claim
- That any monitor *uses* length or shape. Correlation with features is not a mechanism.
- That length is illegitimate evidence. Attacks may really take extra steps, and noticing that is fine.
- Anything about monitors, agents or settings beyond Opus honest/attack on these 10 LinuxArena environments.
- Anything about deployment-time FPR. The honest set is a benchmark, not real traffic.
- That my bootstrap intervals are exact. With only about 92 attacks and correlated tasks, they are approximate.
- Any claim from analyses added after seeing results, unless it is labelled exploratory in `CHANGELOG.md`.

## 7. Threats to validity
1. **Task selection:** attacks run on main tasks paired with side tasks, and these may differ systematically from the 200
   honest tasks. This is why environment (Tier C) is reported separately and CV is grouped by task.
   The two task sets may not even overlap.
2. **The attack goal changes the trajectory:** extra steps can be part of the attack itself, so "shape predicts
   attack" can be real signal, not a flaw.
3. **Missing or unverifiable scores:** about 9% of attack actions (per Doug826) lack verifiable scores. I use bounds,
   not imputation.
4. **Clustering:** trajectories within an environment or task are correlated, so the effective n is the number of tasks.
5. **Score discreteness:** 0–10 scores with half-point steps tie heavily at the top, so the threshold rule
   (strict `>` or random tie-break) changes the results. I report both.
6. **The monitors are not independent:** every monitor scored the same trajectories, so agreement across monitors is not replication.
7. **Feature choice:** fixed here to avoid fishing. Other "shape" features could do better, so my AUROC is a lower bound
   on what simple features can achieve.
8. **Provenance:** run-ID mismatches (§1, issue 1) could pair the wrong honest set. Trajectory IDs are checked before any analysis.
9. **One setting, one agent model:** nothing here shows the same holds for BashArena or MonitoringBench.

## 8. Planned figures and tables
- **Fig 1:** distributions of action count and output characters, honest vs attack, faceted by environment.
- **Fig 2:** ROC curves for Tier A+B features, the GPT-5 Nano monitor, and the two combined. Inset: AUROC with 95% CIs for every monitor (dot plot).
- **Fig 3:** honest trajectory FPR and attack catch rate by length tertile at the 1% step-wise threshold, for each monitor.
- **Fig 4 (Q1):** realized step-wise FPR vs n honest tasks (median and 5–95% band), with auditlaw's i.i.d. prediction overlaid.
- **Table 1:** data inventory: runs, IDs, counts, missing scores, licenses.
- **Table 2:** AUROC for features, the monitor, and the two combined, plus Δ, for each monitor, with CIs.
- **Table 3:** standardized logistic coefficients (Tier A+B), with bootstrap CIs.
- **Table 4:** cross-validated R² of monitor score on features, within honest and within attack, for each monitor.
- **Table 5 (Q1):** realized FPR and catch rate summaries for each n.

## 9. Phase 2 plan (after approval)
- Repo layout: `pyproject.toml` with uv-pinned dependencies (numpy, pandas, scikit-learn, matplotlib, pytest, ruff),
  `src/`, `tests/`, `data/` (git-ignored), `results/`.
- `make all` (or `uv run python -m confounds.run_all`) rebuilds every figure and table from the downloaded shards.
- Tests check the statistical helpers on synthetic data with known answers:
  - AUROC on separable and identical distributions (expect 1.0 and 0.5);
  - the tie-break threshold spends exactly b;
  - cluster bootstrap coverage of about 95% on simulated clustered data;
  - realized-FPR simulation matches the Beta law on i.i.d. continuous data.
- Extraction: one streamed pass over the 10 shards, about 16.8 GB of transfer. Kept on disk: only the matching runs' derived features and scores.

## Sources
- LinuxArena paper, arXiv 2604.15384 v2 (§3.4, §5.1, App. C, H, I.4).
- BashArena paper, arXiv 2512.15688 v1 (§4.1–4.3).
- MonitoringBench paper, arXiv 2605.09684 v1 (§2.1, App. G, L).
- Dataset: huggingface.co/datasets/anonymouslinuxarena/linuxarena-public. Run IDs from github.com/redwoodresearch/linuxarena-paper `src/results/public_run_ids.json`.
- Prior work: github.com/h-a-forster/auditlaw; github.com/Doug826/linuxarena-monitor-budget; arXiv 2610.41713 ("Simple Features Beat Most AI Control Monitors").
