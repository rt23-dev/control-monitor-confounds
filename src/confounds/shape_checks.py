"""EXPLORATORY, added after an AI review on 2026-12-27: does the shape result depend on the model or the fold split?

    uv run python -m confounds.shape_checks      # needs data/derived
"""

from __future__ import annotations

import json

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedGroupKFold

from confounds.analysis import PRIMARY, RES, build_xy, load, logit_model, monitor_runs, per_trajectory
from confounds.stats import auroc


def main():
    cfg, traj, acts = load()
    mr = monitor_runs(cfg)
    mr = mr[mr.monitor == PRIMARY]
    d = per_trajectory(traj, acts, set(mr.run_id)).merge(mr[["run_id", "cls"]], on="run_id", suffixes=("_t", ""))
    X, y, groups = build_xy(d)[1], (d.cls == "attack").to_numpy(int), d.main_task_id.to_numpy()

    def score(model, seed):
        p = np.empty(len(y))
        for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(X, y, groups):
            p[te] = model().fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
        return auroc(p[y == 0], p[y == 1])

    logit = [score(logit_model, s) for s in range(50)]
    forest = [score(lambda s=s: RandomForestClassifier(300, min_samples_leaf=5, random_state=s), s) for s in range(10)]
    out = {
        k: {"splits": len(v), "mean": float(np.mean(v)), "min": float(min(v)), "max": float(max(v))}
        for k, v in (("logistic", logit), ("random_forest", forest))
    }
    (RES / "shape_checks.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
