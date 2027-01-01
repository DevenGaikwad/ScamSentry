"""Protect research sample roles and paired comparison semantics."""
import numpy as np
import pytest

from scamsentry_ml.research_v4 import load_partitions
from scamsentry_ml.research_v6 import contrast, group_representatives


def test_sealed_partition_rejected_before_source_access():
    with pytest.raises(ValueError, match="registered research partitions"):
        load_partitions(("train", "test"))


def test_representatives_keep_classes_and_group_membership():
    texts = ["a classroom notice", "a classroom notice", "a club notice", "a library reminder"]
    labels = np.array([0, 0, 1, 2])
    groups = np.array(["a", "a", "b", "c"])
    assert group_representatives(texts, labels, groups).tolist() == [0, 2, 3]
    with pytest.raises(ValueError, match="conflicting labels"):
        group_representatives(texts, np.array([0, 1, 1, 2]), groups)


def test_paired_interaction_cancels_identical_model_effects():
    labels = np.array([0, 1, 2, 2])
    groups = np.array(["a", "b", "c", "c"])
    baseline = np.array([0, 1, 1, 2])
    candidate = labels.copy()
    result = contrast(
        labels, groups, {"A": baseline, "B": baseline, "C": candidate, "D": candidate},
        {"seed": 42, "bootstrap_repetitions": 128}, {"D": 1, "C": -1, "B": -1, "A": 1},
    )
    assert result["delta"] == 0
    assert result["interval_95"] == [0, 0]
    assert 0 < result["valid"] < result["requested"]
