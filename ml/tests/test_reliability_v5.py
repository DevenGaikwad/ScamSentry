"""Regression tests for new scientific reporting contracts."""
import numpy as np
import pytest

from scamsentry_ml.reliability_metrics import exact_upper, fit_temperature, paired_comparison, policy_metrics
from scamsentry_ml.reliability_evidence import calibration_bins, ranking_curve


def test_policy_counts_deferred_positive_and_group_warning_once():
    y = np.array([0, 0, 0, 1, 2, 2, 2])
    groups = np.array(["a", "a", "b", "c", "d", "e", "f"])
    p = policy_metrics(y, groups, ["higher", "higher", "lower", "checking", "checking", "unable", "higher"])
    assert p["accepted"] == 4
    assert p["ordinary_high_rate"] == 2 / 3
    assert p["automatic_high_recall"] == 1 / 3
    assert p["ordinary_groups_with_warning"] == 1
    assert p["ordinary_groups"] == 2
    assert p["any_warning_per_ordinary_group_upper_95"] == exact_upper(1, 2)
    assert p["by_truth"]["smishing-like"] == {"higher": 1, "lower": 0, "checking": 1, "unable": 1}
    with pytest.raises(ValueError):
        policy_metrics(y, groups, ["lower"])


def test_group_bootstrap_uses_aligned_complete_clusters():
    y = np.array([0, 0, 1, 2, 2])
    g = np.array(["a", "a", "b", "c", "c"])
    old = np.array([0, 0, 1, 1, 2])
    new = np.array([0, 0, 1, 2, 2])
    p = paired_comparison(y, g, old, new, 400, 42)
    assert p["requested"] == 400
    assert 0 < p["valid"] < 400
    assert p["groups"] == 3
    assert p["recovered"] == p["smishing_recovered"] == 1
    assert p["macro_f1_delta_95"][0] > 0
    assert p["smishing_recall_delta_95"] == [.5, .5]
    with pytest.raises(ValueError):
        paired_comparison(y, g, old, new[:-1], 400, 42)


def test_probability_boundaries_and_zero_warning_precision():
    assert exact_upper(0, 149) < .02 < exact_upper(0, 148)
    assert exact_upper(0, 0) is None
    with pytest.raises(ValueError):
        exact_upper(3, 2)
    labels = np.array([0, 1, 2])
    probabilities = np.eye(3)
    bins = calibration_bins(labels, probabilities)
    assert bins["ordinary"] == [
        {"lower": 0., "upper": .1, "records": 2, "observed": 0., "estimated": 0.},
        {"lower": .9, "upper": 1., "records": 1, "observed": 1., "estimated": 1.},
    ]
    curve = ranking_curve(labels, probabilities[:, 2])
    assert curve[0]["precision"] == pytest.approx(1 / 3)
    assert curve[-1]["precision"] == curve[-1]["recall"] == 1.
    assert fit_temperature(labels, np.eye(3)) > 0
