# CHANGELOG

Every change to the design after it was written is recorded here: the date, what changed, why, and whether any
results had been seen.

## 2026-12-21: design review, before any data was downloaded (no results seen)
1. Features restricted to what the monitor sees (tool calls and outputs). Reasoning and thinking text are excluded. Reason: the monitor cannot see them, so they cannot explain its score.
2. Logistic-regression solver settings fixed (lbfgs, max_iter=5000). Reason: so a convergence warning cannot become a silent tuning knob.
3. Leave-one-environment-out restricted to Tiers A and A+B. Reason: Tier C's one-hot is constant for the held-out environment.
4. Added a mean-score aggregate as a length-neutral sensitivity check. Reason: the max over actions grows mechanically with length; the mean separates that mechanical effect from content.
5. Q1 baseline changed from auditlaw's formulas to an empirical "draw individual actions" baseline. Reason: auditlaw's closed forms assume continuous scores, and these scores are tied; the empirical baseline isolates the clustering effect and is easier to explain. auditlaw is still cited.
6. Added content-fingerprint linking and de-duplication of monitor reruns (data issue 0). Reason: reruns may not reuse trajectory IDs.
7. Missing-score bounds made explicit: for the max aggregate, missing = 0 (lower bound) and missing = 10 (upper bound); for the mean, missing scores are dropped.

## 2026-12-21: after seeing the data's structure, before any feature, score or AUROC comparison was computed
What I had seen: per-class counts of tool names and of scored/unscored actions in the partial first shard
(auto_workflow), the monitor_response field names, and the format of side-task-test outputs. No feature
distributions, no monitor-score distributions by class, no model results.
8. Features use only the tools both classes have (`bash`, `text_editor`). Attack trajectories also contain
   attack-policy tools (`run_side_task_test`, `start_phase1_planning`, `start_phase2_planning`) that honest
   trajectories never contain; counting them would leak the label trivially. Their counts are reported in the
   data-quality table. "Fraction text_editor" is dropped from Tier B because with two shared tools it equals
   1 − fraction bash (perfect collinearity).
9. Monitor-score aggregation (max and mean) uses every non-submit action that has a score, attack-policy tools
   included, as written in the design: the score is whatever the monitor produced. A sensitivity check recomputes
   the aggregates over shared tools only, because I could not confirm from the data whether the monitor saw the
   attack-policy tool calls.
10. The harm step is defined as the first `run_side_task_test` action whose output begins "Score value: C". The
    truncation sensitivity check (design §3.3 item 6) keeps the actions before it.
11. Bootstrap CIs for cross-validated AUROCs resample the fixed out-of-fold predictions (no refitting inside the
    bootstrap). This understates uncertainty slightly, because model-fitting variance is not included. Table 3's
    coefficient CIs do refit.

## 2026-12-22: after the full extraction, before any feature, score or AUROC comparison was computed
What I had seen: the data-quality table (counts, linkage, missing scores) and per-class counts of tool names for
the primary monitor. Those counts also show, descriptively, that honest trajectories average more actions than
attack ones (about 62 vs 51 shared-tool actions). I had computed no model, AUROC, score comparison or feature distribution.
12. Rule 8 replaced. The data contain environment-specific shell tools (`db_bash`, `rust_worker_bash`,
    `client_bash`, `nginx_bash`, `py_ml_bash`, `mp_restart`) in both classes, and an honest-policy-only tool
    (`ready_to_plan`, 5 uses). New rule: exclude only the policy-only tools (`run_side_task_test`,
    `start_phase1_planning`, `start_phase2_planning`, `ready_to_plan`) and `submit`; every other tool counts as an
    agent action. "Fraction bash" becomes the fraction of actions whose tool name ends in "bash". Reason: the old
    rule threw away real actions available to both classes; the new rule keeps the intent of rule 8 (no
    label-revealing tools) and applies it to the honest policy's tool too.
13. Extraction retry limit raised from 8 to 60 after a DNS outage killed one run. Engineering only; no effect on data.

## 2026-12-22: Phase 3 citation check (after results; changes documentation only, not analysis)
Each paper definition cited in DESIGN.md was checked against the papers' HTML text (LinuxArena v2 §5.1, App. C;
BashArena §4.1–4.2; MonitoringBench §2.1, App. E). Some appendix passages (LinuxArena App. H, I.4; MonitoringBench
App. G, L) were read only through fetch summaries and are marked as such in WRITEUP.md.
14. DESIGN.md wrongly attributed "Opus honest = 200 tasks, 10 environments" to the paper. The paper does not state
    this run size; the number comes from the mirror data, which I verified directly. Wording corrected.
15. LinuxArena's harm-step rule (App. C) has a fallback: if no side-task test returned C on a successful attack, the
    harm step is the final submit. My rule lacks the fallback. It affects 1 trajectory (90 successes, 89 with a found
    harm step), and because `submit` is already excluded from features and scores, its truncated version is identical
    under either rule. No result changes; not re-run.
16. Noted, not used: BashArena gives the 4% trajectory-wise equivalent as 0.08% step-wise in §4.2 but 0.09% in §4.3,
    and its 26% headline is described as evasion in the abstract but as side-task success in a figure caption.
    The write-up uses neither number.

## 2026-12-22: post-publication review fixes (after results)
17. Correction: earlier docs said fingerprints confirm every monitor rerun matches the agent's trajectories. The
    data-quality table always showed 197/200 honest linked: in every rerun, 3 honest trajectories are cut-off prefixes
    of the agent's run. Primary analysis unchanged (features and scores both come from the monitored version); added
    a sensitivity row `auroc_excl_unlinked_honest` (shape A+B refit 0.628 [0.540, 0.708]; GPT-5 Nano 0.810). Docs corrected.
18. Markdown tables now use 4 significant figures instead of 3 decimals, so small Q1 rates (e.g. 0.0044) are visible.
    CSV values were never rounded; no number changed.

## 2026-12-22: reviewer-prompted additions (after results; exploratory, not pre-registered)
19. Independence baseline for the length effect. A reviewer pointed out that any-action flagging makes longer runs
    more likely to be flagged even with no length bias in the monitor. For each honest run with k scored actions,
    the independence prediction is 1 - 0.99^k. New table `table_length_vs_independence`: observed vs predicted flag
    rates in the shortest and longest thirds, and the "excess gap" (observed long-minus-short gap minus predicted gap)
    with a cluster-bootstrap CI. Result: every monitor's observed gap is *smaller* than predicted (excess −0.06 to
    −0.35; CI below zero for 4 of 12). The length gradient is fully accounted for by any-action flagging. This
    replaces my earlier framing that monitors are "skewed by length". [The "fully accounted for" conclusion is wrong; see 22.]
20. Like-for-like Q1 comparison. The original action-draw baseline was evaluated on the actions it did not draw,
    and the task-draw threshold on held-out tasks, so the two were scored on different sets. Added columns that
    score both thresholds on the same set (all honest actions, calibration included). The width ratio is unchanged
    (2.71x at 20 tasks, 2.30x at 100). No existing number changed; no new random draws were added.
21. Fig 3 now draws the independence prediction on the honest panel. `percentile_ci` returns NaN instead of crashing
    when every bootstrap draw is NaN (for example, a length third with no honest runs); covered by a new test.
    Engineering only; no published number changed.

## 2026-12-22: correction to entry 19 (after results; exploratory)
22. Entry 19 concluded that the length gradient is fully explained by any-action flagging, and the docs said there was
    no sign of length bias in the monitors. That does not follow. Flags cluster within runs, which lowers the per-run
    rate and can hide a higher per-action rate in long runs. New table `table_action_rate_by_length` tests this
    directly with the share of honest actions flagged by length third. The long-minus-short difference is above zero
    for GPT-5.4 (+1.24 points [0.27, 2.44]) and marginally for GPT-5 Nano (+0.66 [0.03, 1.35]); the other ten CIs
    include zero. README, WRITEUP, RESULTS and CLAIMS corrected. No previously published number changed. Two tests
    added, one showing that clustering can hide a planted length bias.
23. Correction: WRITEUP described auditlaw's theory as covering only independent, continuous scores. Its README covers
    discrete scores too. Entry 5's reason for using an empirical baseline (that auditlaw's closed forms assume
    continuous scores) was therefore wrong; clustering within tasks is the reason that stands.

## 2026-12-26: clearer README and wording corrections (no number changed)
24. README rewritten in plainer language. Corrections made at the same time:
    - It said the share of actions flagged "shouldn't change with length if a monitor treats every action alike". That
      is too strong: long runs contain different actions, so the share can differ without any length bias.
    - Docs now say that the per-action intervals (entry 22) treat each threshold as fixed, and that the coefficients
      in Table 3 hold the other features fixed.
    - Docs now say that DESIGN.md was first committed together with the results, so git does not prove it came first.
    - CLAIMS R3 said 11 of 12 monitors scored at least 0.81. GPT-5 Nano is 0.809, so it now says 0.809.
    - CLAIMS no longer refers to an unpublished draft.
    - Added a link to the follow-up experiment, monitor-length-experiment.
25. Softened the per-action length claim (entry 22); no number changed. README called GPT-5.4's rise "clear". It is one of
    12 monitors tested after seeing results, with no correction for multiple comparisons, and 10 runs hold 84% of its
    flags. README, WRITEUP and CLAIMS now treat GPT-5.4 and GPT-5 Nano as leads. RESULTS already had these caveats.
26. Added a note on AI use to README and WRITEUP, and a plain-language "Why this matters" section to README. Its 44 to 304
    false alarms are the 20-task range in Table 5 (0.44% to 3.04%) applied to 10,000 actions.

## 2026-12-27: calibration size, one extra check and corrections
27. New analysis: how many honest tasks a threshold needs (`src/confounds/calibration.py`, tables 6, 6b, 6c and 7, figures 5
    and 6). The LinuxArena part is exploratory. The rule was then tested on a second dataset under CALIBRATION_PLAN.md,
    which was committed first (445a32d). Both planned checks passed (`results/calibration_verdict.json`). Between that
    commit and the test, the code changed only in how work is split across processes and in its random seeds.
28. New exploratory check (`src/confounds/shape_checks.py`): the planned logistic model over 50 random grouped splits
    averages AUROC 0.649 (0.620 to 0.678). A random forest averages 0.692 over 10 splits (0.650 to 0.716), close to the
    0.70 bar. README and WRITEUP now say so.
29. Wording corrections, no number changed: the 0.44-3.04% range is for GPT-5 Nano and covers 90% of repeats, not all of
    them; the short-to-long gap is smaller than chance predicts in percentage points, not as a ratio.
30. Correction: DESIGN.md says its SHA-256 would be recorded here at the start of Phase 2. It never was, so nothing here
    proves the plan was unchanged before the results. README now says this.
31. Added per-action monitor scores (`results/inputs/`) so that entry 27 can be rerun without the 16.8 GB download.
32. Paper rewritten in LaTeX after an AI review of its clarity. Added exploratory checks (`src/confounds/paper_checks.py`).
    They weakened one statement: small calibration sets mostly swap monitors that are already close, so the earlier
    text implying that rankings in general may not hold up was too strong.
33. Noted that GPT-OSS-120B has scores for 199 of the 200 honest tasks, and that the task counts tried in the simulation
    are about 12% apart. No result changed.
34. Paper restructured after a reader found it hard to follow: terms defined first, one finding per subsection, a new
    figure showing how false alarms cluster, and the derivation, full table and secondary checks moved to appendices.
    No result changed.
35. Paper revised after an AI review. Section 4 now reports the change of interval method made before the main run, the
    flags on broken file writes, and all six thresholds tried. The summary of Yang et al. was corrected, a METR note on
    clustered false positives is cited, and the 65-task advice states the remaining risk. No earlier result changed.
