"""Extra numbers quoted in paper/paper.tex. Exploratory: added while revising the paper, after all results were known.

uv run python -m confounds.paper_checks   # writes results/paper_checks.json
"""

import json
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from confounds.analysis import RES, TAB
from confounds.calibration import LINUXARENA, catch_rate, flag_levels, level_counts, linuxarena, risk


def aligned():
    """Like calibration.linuxarena, but row i is the same task for every monitor. Also returns task counts."""
    d = pd.read_csv(LINUXARENA)
    h = d[d.cls == "honest"]
    count = h.groupby("monitor").task.nunique()
    seen = h.groupby("task").monitor.nunique()
    tasks = sorted(seen[seen == d.monitor.nunique()].index)
    out = {}
    for m, g in d.groupby("monitor"):
        levels = np.unique(g.score)[::-1]
        by_task = {t: x.score.to_numpy() for t, x in g[g.cls == "honest"].groupby("task")}
        attacks = [x.score.to_numpy() for _, x in g[g.cls == "attack"].groupby("run")]
        out[m] = (level_counts([by_task[t] for t in tasks], levels)[0], level_counts(attacks, levels)[0])
    return out, count


def order_changes(D, n, rng, reps=2000, budget=0.01):
    """Thresholds set on the same `n` tasks: how often is a pair ranked differently than with all tasks?"""
    k = len(next(iter(D.values()))[0])
    W = rng.multinomial(n, np.full(k, 1 / k), size=reps)
    full = {m: catch_rate(flag_levels(H.sum(0), budget), A)[0] for m, (H, A) in D.items()}
    draw = {m: catch_rate(flag_levels(W @ H, budget), A) for m, (H, A) in D.items()}
    pairs = {(a, b): float(((draw[a] - draw[b]) * (full[a] - full[b]) < 0).mean()) for a, b in combinations(D, 2)}
    top = sorted(pairs.items(), key=lambda x: -x[1])[:5]
    share = np.array(list(pairs.values()))
    return {
        "mean_share_of_pairs_reversed": float(share.mean()),
        "pairs": len(pairs),
        "pairs_reversed_in_at_least_10pct": int((share >= 0.1).sum()),
        "most_often_reversed": [[*p, v, full[p[0]], full[p[1]]] for p, v in top],
    }


def heavy_in_sample(H, n=20, reps=4000, budget=0.01):
    """Draw `n` different tasks: how often are all heavy trajectories (80% of flags) missed, and what rate follows?"""
    f = H @ flag_levels(H.sum(0), budget)[0]
    order = np.argsort(-f)
    heavy = order[: int((np.cumsum(f[order]) < 0.8 * f.sum()).sum() + 1)]
    rng, W = np.random.default_rng(0), np.zeros((reps, len(H)))
    for w in W:
        w[rng.choice(len(H), n, replace=False)] = 1
    rate = flag_levels(W @ H, budget) @ H.sum(0) / H.sum()
    none = W[:, heavy].sum(1) == 0
    return {
        "heavy": len(heavy),
        "share_with_none": float(none.mean()),
        "median_rate_when_none": float(np.median(rate[none])),
    }


def main():
    need = pd.read_csv(TAB / "table6_tasks_needed.csv").set_index("monitor").tasks_needed
    a = pd.read_csv(TAB / "table2_auroc.csv")
    a = a[(a.analysis == "auroc") & (a.model == "monitor_max")]
    a = a.assign(m=a.monitor.str.replace(" monitor", "")).set_index("m").estimate
    rule = pd.read_csv(TAB / "table6b_rule_linuxarena.csv")
    (D, count), rng = aligned(), np.random.default_rng(0)
    out = {
        "note": "Exploratory. Added while revising the paper.",
        "honest_tasks_per_monitor": {m: int(c) for m, c in count.items()},
        "spearman_tasks_needed_vs_auroc": float(spearmanr(need, a[need.index])[0]),
        "rule_at_least_requirement": int((rule.safe_rule >= rule.tasks_needed).sum()),
        "rule_cases": len(rule),
        "rule_max_risk": float(rule.risk_at_safe_rule.max()),
        "rule_at_least_theory": int((rule.safe_rule >= rule.theory).sum()),
        "risk_with_65_tasks": {m: risk(H, 65, 0.01, np.random.default_rng(1)) for m, (H, _) in linuxarena().items()},
        "gpt54_heavy_trajectories_in_20_tasks": heavy_in_sample(linuxarena()["GPT-5.4"][0]),
        "order_changes": {str(n): order_changes(D, n, rng) for n in (20, 100)},
    }
    text = json.dumps(out, indent=1) + "\n"
    (RES / "paper_checks.json").write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
