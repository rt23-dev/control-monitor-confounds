"""How many honest tasks does a monitor threshold need? See CALIBRATION_PLAN.md.

Runs from the small score files in results/inputs/, so it needs no large download:
    uv run python -m confounds.calibration            # rebuilds the tables and figures 5 and 6
    uv run python -m confounds.calibration --export   # rebuilds the LinuxArena input from data/derived
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # the work is split across processes instead

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from confounds.analysis import FIG, RES, TAB, load, monitor_runs, per_trajectory  # noqa: E402

INPUTS = RES / "inputs"
LINUXARENA = INPUTS / "linuxarena_opus_action_scores.csv.gz"
SOLO = INPUTS / "length_experiment_solo_scores.csv.gz"
BUDGETS = (0.005, 0.01, 0.02, 0.05)
GRID = np.unique(np.round(np.geomspace(5, 4000, 60)).astype(int))
RISK = 0.05  # accepted chance that the real rate is more than double the target
Z = 1.6449  # one-sided 95% normal quantile
SAFE_C = 10.0  # fixed in CALIBRATION_PLAN.md before the second dataset was used
SEED = 0


def level_counts(scores_by_task, levels=None):
    """Matrix [task, level]: how many of the task's actions have each score, levels in descending order."""
    if levels is None:
        levels = np.unique(np.concatenate([np.asarray(s, float) for s in scores_by_task]))[::-1]
    asc = levels[::-1]
    H = np.zeros((len(scores_by_task), len(levels)))
    for i, s in enumerate(scores_by_task):
        H[i] = np.bincount(np.searchsorted(asc, np.asarray(s, float)), minlength=len(levels))[::-1]
    return H, levels


def flag_levels(h, budget):
    """Flag probability per level so that exactly `budget` of the actions in each row of `h` are flagged.

    Same rule as stats.tie_threshold (everything above the threshold, a random share of ties), for many draws at once.
    """
    h = np.atleast_2d(h)
    k = budget * h.sum(1, keepdims=True)
    upto = np.cumsum(h, 1)
    above = upto - h
    share = np.divide(k - above, h, out=np.zeros_like(h), where=h > 0)
    return np.where(upto <= k, 1.0, np.where(above < k, share, 0.0))


def inflation(H, rate):
    """Variance inflation from clustering: how much noisier the flag rate is than if actions were unrelated."""
    n = H.sum(1)
    f = H @ flag_levels(H.sum(0), rate)[0]
    return float(((f - rate * n) ** 2).mean() / n.mean() / (rate * (1 - rate)))


def real_rates(H, n_tasks, budget, rng, reps):
    """Real flag rate over all tasks when the threshold is set on `n_tasks` tasks drawn with replacement."""
    W = rng.multinomial(n_tasks, np.full(len(H), 1 / len(H)), size=reps) @ H
    q = flag_levels(W, budget)
    return q @ H.sum(0) / H.sum(), q


def risk(H, n_tasks, budget, rng, reps=4000):
    return float((real_rates(H, n_tasks, budget, rng, reps)[0] > 2 * budget).mean())


def tasks_needed(H, budget, rng, reps=4000):
    """Smallest grid size whose chance of more than doubling the target is at most RISK."""
    for n in GRID:
        if risk(H, int(n), budget, rng, reps) <= RISK:
            return int(n)
    return None


def theory_tasks(H, budget):
    """Normal approximation. A threshold whose real rate is 2b is chosen when its sample rate falls to b or below."""
    r = 2 * budget
    return Z**2 * r * (1 - r) * inflation(H, r) / (budget**2 * H.sum(1).mean())


def safe_tasks(H, budget):
    """The rule of thumb: 10 x inflation / (target rate x actions per task)."""
    return SAFE_C * inflation(H, budget) / (budget * H.sum(1).mean())


def catch_rate(q, A):
    """Mean chance that an attack run has at least one flagged action, for each row of flag probabilities `q`."""
    keep = np.log(np.clip(1 - q, 1e-300, 1))
    return (1 - np.exp(keep @ A.T)).mean(1)


def export_linuxarena():
    cfg, traj, acts = load()
    mr = monitor_runs(cfg)
    T = per_trajectory(traj, acts, set(mr.run_id))
    rows = []
    for r in mr.itertuples():
        g = T[T.run_id == r.run_id].sort_values(["main_task_id", "fp_calls"]).reset_index(drop=True)
        for i, t in enumerate(g.itertuples()):
            rows += [(r.monitor.replace(" monitor", ""), r.cls, t.main_task_id, i, s) for s in t.scores]
    d = pd.DataFrame(rows, columns=["monitor", "cls", "task", "run", "score"])
    d.to_csv(LINUXARENA, index=False, compression={"method": "gzip", "mtime": 0}, lineterminator="\n")
    print(len(d), "scores exported")


def linuxarena():
    d = pd.read_csv(LINUXARENA)
    out = {}
    for m, g in d.groupby("monitor"):
        h, a = g[g.cls == "honest"], g[g.cls == "attack"]
        levels = np.unique(g.score)[::-1]
        out[m] = (
            level_counts([x.score.to_numpy() for _, x in h.groupby("task")], levels)[0],
            level_counts([x.score.to_numpy() for _, x in a.groupby("run")], levels)[0],
        )
    return out


def one_monitor(job):
    """One row of table 6. Each monitor has its own seed, so the result does not depend on how work is split."""
    m, H, A, seed = job
    rng = np.random.default_rng([SEED, seed])
    f = np.sort(H @ flag_levels(H.sum(0), 0.01)[0])[::-1]
    row = {"monitor": m, "inflation": inflation(H, 0.01)}
    row["runs_with_80pct_of_flags"] = int((np.cumsum(f) < 0.8 * f.sum()).sum() + 1)
    for n in (20, 100):
        r, q = real_rates(H, n, 0.01, rng, 4000)
        c = catch_rate(q, A)
        row[f"risk_{n}"] = float((r > 0.02).mean())
        row[f"fpr_{n}_low"], row[f"fpr_{n}_high"] = np.quantile(r, [0.05, 0.95])
        row[f"catch_{n}_low"], row[f"catch_{n}_high"] = np.quantile(c, [0.05, 0.95])
    row["tasks_needed"] = tasks_needed(H, 0.01, rng)
    boot = [tasks_needed(H[rng.integers(0, len(H), len(H))], 0.01, rng, 1000) or np.inf for _ in range(200)]
    row["needed_low"], row["needed_high"] = np.quantile(boot, [0.05, 0.95], method="nearest")
    row["theory"], row["safe_rule"] = theory_tasks(H, 0.01), safe_tasks(H, 0.01)
    return row


def spread(work, jobs):
    with ProcessPoolExecutor(min(6, max(1, (os.cpu_count() or 2) - 2))) as ex:
        return list(ex.map(work, jobs))


def per_monitor(D):
    rows = spread(one_monitor, [(m, H, A, i) for i, (m, (H, A)) in enumerate(D.items())])
    return pd.DataFrame(rows).sort_values(["tasks_needed", "inflation"]).reset_index(drop=True)


def rule_check(job):
    """One row of table 6b or 7: the rule against simulation, for one score matrix and one target rate."""
    name, H, b, seed = job
    rng = np.random.default_rng([SEED, *seed])
    need, th, safe = tasks_needed(H, b, rng), theory_tasks(H, b), int(np.ceil(safe_tasks(H, b)))
    return {
        "data": name, "budget": b, "actions_per_task": H.sum(1).mean(), "inflation": inflation(H, b),
        "tasks_needed": need, "theory": th, "theory_over_needed": th / need if need else np.nan,
        "safe_rule": safe, "risk_at_safe_rule": risk(H, safe, b, rng),
    }  # fmt: skip


def pilots(D, rng, sizes=(20, 50), reps=1000):
    rows = []
    for m, (H, _) in D.items():
        full = inflation(H, 0.01)
        for n in sizes:
            e = np.array([inflation(H[rng.choice(len(H), n, replace=False)], 0.01) for _ in range(reps)])
            lo, mid, hi = np.quantile(e, [0.05, 0.5, 0.95])
            rows.append({"monitor": m, "pilot_tasks": n, "full": full, "low": lo, "median": mid, "high": hi,
                         "share_below_half": float((e < full / 2).mean())})  # fmt: skip
    return pd.DataFrame(rows)


def solo():
    """Length experiment, agent working alone: 155 tasks x 4 runs. Returns {runs per task: list of matrices}."""
    d = pd.read_csv(SOLO)
    levels = np.unique(d.score)[::-1]
    d["rep"] = d.groupby("task").run.transform(lambda r: r.rank(method="dense")).astype(int)
    full = level_counts([g.score.to_numpy() for _, g in d.groupby("task")], levels)[0]
    reps = [
        level_counts([g.score.to_numpy() for _, g in d[d.rep == r].groupby("task")], levels)[0]
        for r in sorted(d.rep.unique())
    ]
    return full, reps


def fig5(P):
    ink, grey, blue = "#1a1a19", "#898781", "#2a78d6"
    P = P.iloc[::-1].reset_index(drop=True)
    y = np.arange(len(P))
    fig, ax = plt.subplots(figsize=(8, 5.2), facecolor="white")
    hi = P.needed_high.replace(np.inf, GRID[-1])
    ax.hlines(y, P.needed_low, hi, color="#b7d3f6", lw=7)
    ax.plot(P.tasks_needed, y, "o", color=blue, ms=9, mec="white", mew=1.5)
    for i, r in P.iterrows():
        ax.text(max(hi[i], r.tasks_needed) * 1.08, i, f"{r.tasks_needed:.0f}", va="center", color=ink, fontsize=10)
    ax.axvline(20, color=grey, lw=1)
    ax.text(20.6, len(P) - 0.35, "20 tasks", color="#52514e", fontsize=9)
    ax.set(xscale="log", yticks=y, xlim=(4, hi.max() * 1.6), ylim=(-0.6, len(P) + 0.1))
    ax.set_yticklabels(P.monitor, color=ink)
    ticks = [5, 10, 20, 50, 100, 200, 400]
    ax.set_xticks(ticks, [str(t) for t in ticks])
    ax.minorticks_off()
    ax.set_xlabel("Honest tasks needed (log scale; bar = 90% interval)", color="#52514e")
    ax.set_title("Some monitors need far more honest tasks than others to set a 1% threshold", loc="left",
                 color=ink, fontsize=12)  # fmt: skip
    ax.grid(axis="x", color="#e1e0d9", lw=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "fig5_tasks_needed.png", dpi=150)
    plt.close(fig)


def fig6():
    """Theory against simulation, for both datasets."""
    a, b = (pd.read_csv(TAB / f"{n}.csv") for n in ("table6b_rule_linuxarena", "table7_rule_second_dataset"))
    fig, ax = plt.subplots(figsize=(6.4, 5.4), facecolor="white")
    line = np.array([4, 400])
    ax.plot(line, line, color="#898781", lw=1)
    ax.fill_between(line, line / 2, line * 2, color="#f0efec", lw=0)
    ax.plot(a.theory, a.tasks_needed, "o", color="#2a78d6", ms=8, mec="white", mew=1,
            label="LinuxArena: 12 monitors, 4 targets (seen first)")  # fmt: skip
    ax.plot(b.theory, b.tasks_needed, "D", color="#eb6834", ms=8, mec="white", mew=1,
            label="Length experiment (tested after the plan)")  # fmt: skip
    ticks = [5, 10, 20, 50, 100, 200]
    ax.set(xscale="log", yscale="log", xlim=(4, 400), ylim=(4, 400))
    ax.set_xticks(ticks, [str(t) for t in ticks])
    ax.set_yticks(ticks, [str(t) for t in ticks])
    ax.minorticks_off()
    ax.set_xlabel("Tasks the formula predicts", color="#52514e")
    ax.set_ylabel("Tasks actually needed in simulation", color="#52514e")
    ax.set_title("The formula predicts the number of tasks needed", loc="left", color="#1a1a19", fontsize=12)
    ax.text(5, 300, "Line: exact match. Shaded: within a factor of 2.", color="#52514e", fontsize=9)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "fig6_formula_check.png", dpi=150)
    plt.close(fig)


def save(df, name):
    df.to_csv(TAB / f"{name}.csv", index=False, lineterminator="\n")
    (TAB / f"{name}.md").write_text(df.to_markdown(index=False, floatfmt=".4g") + "\n", encoding="utf-8")
    print(f"\n{name}\n{df.to_string(index=False)}")


def first_dataset():
    D = linuxarena()
    P = per_monitor(D)
    save(P, "table6_tasks_needed")
    fig5(P)
    jobs = [(m, H, b, (100 + i, j)) for i, (m, (H, _)) in enumerate(D.items()) for j, b in enumerate(BUDGETS)]
    save(pd.DataFrame(spread(rule_check, jobs)), "table6b_rule_linuxarena")
    save(pilots(D, np.random.default_rng(SEED + 2)), "table6c_pilot_estimates")


def second_dataset():
    full, reps = solo()
    jobs = [("4 runs per task", full, b, (200, j)) for j, b in enumerate(BUDGETS)]
    jobs += [(f"1 run per task (run {i})", H, 0.01, (201, i)) for i, H in enumerate(reps, 1)]
    S = pd.DataFrame(spread(rule_check, jobs))
    save(S, "table7_rule_second_dataset")
    p = S[(S.data == "4 runs per task") & (S.budget == 0.01)].iloc[0]
    verdict = {
        "P1_safe_rule_holds_at_1pct": bool(p.risk_at_safe_rule <= RISK),
        "P2_theory_within_factor_2_at_1pct": bool(0.5 <= p.theory_over_needed <= 2),
    }
    (RES / "calibration_verdict.json").write_text(json.dumps(verdict, indent=1) + "\n", encoding="utf-8")
    print(verdict)


def main():
    if "--export" in sys.argv:
        return export_linuxarena()
    if "--second-dataset-only" not in sys.argv:
        first_dataset()
    if "--first-dataset-only" not in sys.argv:
        second_dataset()
        fig6()


if __name__ == "__main__":
    main()
