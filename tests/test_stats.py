"""Tests for the statistical helpers, using synthetic data with known answers."""

import numpy as np
import pytest
from scipy import stats as sps

from confounds.stats import (
    any_flag_prob,
    auroc,
    cluster_bootstrap,
    flag_prob,
    oof_r2,
    percentile_ci,
    tie_threshold,
)


def test_auroc_separable_and_identical():
    assert auroc([0, 1, 2], [3, 4, 5]) == 1.0
    assert auroc([3, 4, 5], [0, 1, 2]) == 0.0
    assert auroc([1, 1, 1], [1, 1, 1]) == 0.5


def test_auroc_matches_mann_whitney():
    rng = np.random.default_rng(1)
    neg = rng.integers(0, 10, 300).astype(float)  # heavy ties, like 0-10 monitor scores
    pos = rng.integers(2, 11, 200).astype(float)
    u = sps.mannwhitneyu(pos, neg, alternative="two-sided").statistic
    assert auroc(neg, pos) == pytest.approx(u / (300 * 200))


def test_auroc_known_normal_shift():
    # For N(0,1) vs N(d,1), AUROC = Phi(d / sqrt(2)).
    rng = np.random.default_rng(2)
    d = 1.0
    a = auroc(rng.normal(0, 1, 20000), rng.normal(d, 1, 20000))
    assert a == pytest.approx(sps.norm.cdf(d / np.sqrt(2)), abs=0.01)


@pytest.mark.parametrize("budget", [0.01, 0.04, 0.1, 0.37])
def test_tie_threshold_spends_exact_budget_with_ties(budget):
    rng = np.random.default_rng(3)
    h = rng.integers(0, 11, 997).astype(float) / 2  # half-point scores, many ties
    t, p = tie_threshold(h, budget)
    assert flag_prob(h, t, p).mean() == pytest.approx(budget)
    assert 0 <= p <= 1


def test_tie_threshold_continuous_is_quantile():
    h = np.arange(1, 101, dtype=float)  # 1..100, no ties
    t, p = tie_threshold(h, 0.05)
    assert flag_prob(h, t, p).sum() == pytest.approx(5)
    assert t == 96.0 and p == pytest.approx(1.0)


def test_tie_threshold_edges():
    assert tie_threshold([1, 2, 3], 0) == (float("inf"), 0.0)
    with pytest.raises(ValueError):
        tie_threshold([], 0.1)


def test_any_flag_prob():
    # two actions each flagged with prob 0.5 independently -> 0.75
    assert any_flag_prob([5, 5], 5, 0.5) == pytest.approx(0.75)
    assert any_flag_prob([9, 1], 5, 0.5) == 1.0
    assert any_flag_prob([1, 2], 5, 0.5) == 0.0


def test_cluster_bootstrap_ci_coverage_on_clustered_data():
    """95% cluster-bootstrap CI for a mean should cover the truth ~95% of the time; a naive one should not."""
    rng = np.random.default_rng(4)
    n_sims, covered_cluster, covered_naive = 200, 0, 0
    for _ in range(n_sims):
        n_clusters, size = 40, 10
        cluster_effect = rng.normal(0, 1, n_clusters)  # strong within-cluster correlation
        y = np.repeat(cluster_effect, size) + rng.normal(0, 0.3, n_clusters * size)
        g = np.repeat(np.arange(n_clusters), size)
        draws = cluster_bootstrap(g, g, lambda i, j, y=y: y[i].mean(), n_boot=300, seed=int(rng.integers(1e9)))
        lo, hi = percentile_ci(draws)
        covered_cluster += lo <= 0 <= hi
        naive = [y[rng.integers(0, len(y), len(y))].mean() for _ in range(300)]
        lo2, hi2 = percentile_ci(np.array(naive))
        covered_naive += lo2 <= 0 <= hi2
    assert 0.88 <= covered_cluster / n_sims <= 0.99
    assert covered_naive / n_sims < 0.75  # ignoring clusters badly under-covers


def test_cluster_bootstrap_keeps_classes_separate():
    neg_groups = ["a", "a", "b"]
    pos_groups = ["c", "d"]
    sizes = cluster_bootstrap(neg_groups, pos_groups, lambda i, j: (i.max() < 3) and (j.max() < 2), n_boot=50)
    assert sizes.all()


def test_realized_fpr_matches_beta_law_iid_continuous():
    """With n iid continuous honest scores and the k-th largest as cutoff (k = budget*n integer),
    the realised FPR on fresh data is Beta(k, n+1-k) with mean k/(n+1). Our tie_threshold must reproduce this."""
    rng = np.random.default_rng(5)
    n, budget = 200, 0.05  # k = 10
    k = int(budget * n)
    realized = []
    for _ in range(4000):
        h = rng.uniform(size=n)
        t, p = tie_threshold(h, budget)
        # continuous: flag exactly the k largest -> t is the k-th largest, p == 1
        realized.append(1 - t if p == pytest.approx(1.0) else np.nan)
    realized = np.array(realized)
    assert np.isnan(realized).sum() == 0
    assert realized.mean() == pytest.approx(k / (n + 1), rel=0.03)
    assert np.var(realized) == pytest.approx(sps.beta(k, n + 1 - k).var(), rel=0.1)


def test_oof_r2():
    y = np.array([1.0, 2, 3, 4])
    assert oof_r2(y, y) == 1.0
    assert oof_r2(y, np.full(4, y.mean())) == 0.0
    assert oof_r2(y, y[::-1]) < 0


def test_percentile_ci_all_nan_returns_nan():
    lo, hi = percentile_ci(np.array([np.nan, np.nan]))
    assert np.isnan(lo) and np.isnan(hi)
