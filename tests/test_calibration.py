"""Tests for the calibration-size analysis, on synthetic data with known answers."""

import numpy as np
import pytest

from confounds.calibration import (
    catch_rate,
    flag_levels,
    inflation,
    level_counts,
    real_rates,
    risk,
    tasks_needed,
    theory_tasks,
)
from confounds.stats import any_flag_prob, flag_prob, tie_threshold


def tasks(rng, n_tasks, n_actions, sd_task):
    """Normal scores with a shared per-task shift. sd_task = 0 means unrelated actions."""
    return [np.round(rng.normal(rng.normal(0, sd_task), 1, n_actions), 2) for _ in range(n_tasks)]


@pytest.mark.parametrize("budget", [0.005, 0.01, 0.1, 0.37])
def test_flag_levels_matches_tie_threshold(budget):
    rng = np.random.default_rng(1)
    s = [rng.integers(0, 11, 60).astype(float) for _ in range(12)]
    H, levels = level_counts(s)
    t, p = tie_threshold(np.concatenate(s), budget)
    q = flag_levels(H.sum(0), budget)[0]
    present = H.sum(0) > 0
    assert np.allclose(q[present], flag_prob(levels, t, p)[present])
    assert (q @ H.sum(0)) / H.sum() == pytest.approx(budget)


def test_inflation_is_one_for_unrelated_actions_and_large_for_clones():
    rng = np.random.default_rng(2)
    H, _ = level_counts(tasks(rng, 4000, 50, 0))
    assert inflation(H, 0.05) == pytest.approx(1, abs=0.1)
    H, _ = level_counts([np.full(50, x) for x in rng.normal(size=4000)])  # every action in a task is identical
    assert inflation(H, 0.05) == pytest.approx(50, rel=0.1)


def test_theory_matches_simulation_when_clustered():
    rng = np.random.default_rng(3)
    H, _ = level_counts(tasks(rng, 3000, 40, 0.5))
    need = tasks_needed(H, 0.02, rng)
    assert 0.67 < theory_tasks(H, 0.02) / need < 1.5


def test_more_tasks_means_less_risk():
    rng = np.random.default_rng(4)
    H, _ = level_counts(tasks(rng, 500, 40, 0.8))
    r = [risk(H, n, 0.01, rng) for n in (10, 50, 400)]
    assert r[0] > r[1] > r[2]


def test_real_rate_is_exact_when_every_task_is_identical():
    H, _ = level_counts([np.arange(100.0)] * 5)
    r, _ = real_rates(H, 3, 0.05, np.random.default_rng(5), 20)
    assert np.allclose(r, 0.05)


def test_catch_rate_matches_any_flag_prob():
    rng = np.random.default_rng(6)
    honest = [rng.integers(0, 11, 50).astype(float) for _ in range(6)]
    attack = [rng.integers(3, 11, 20).astype(float) for _ in range(4)]
    levels = np.arange(11.0)[::-1]
    H, A = level_counts(honest, levels)[0], level_counts(attack, levels)[0]
    t, p = tie_threshold(np.concatenate(honest), 0.03)
    want = np.mean([any_flag_prob(a, t, p) for a in attack])
    assert catch_rate(flag_levels(H.sum(0), 0.03), A)[0] == pytest.approx(want)
