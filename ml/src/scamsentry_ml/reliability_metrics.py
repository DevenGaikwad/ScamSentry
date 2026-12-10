"""Aggregate-only measures for matched development comparisons."""
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import softmax
from scipy.stats import beta
from sklearn.metrics import average_precision_score, log_loss, roc_auc_score

from .common import CLASSES
from .metrics_v2 import classification, ratio


def fit_temperature(labels, logits):
    def objective(log_temperature):
        probabilities = softmax(logits / np.exp(log_temperature), axis=1)
        return log_loss(labels, probabilities, labels=[0, 1, 2])

    optimum = minimize_scalar(objective, bounds=(-2, 2), method="bounded")
    if not optimum.success or not np.isfinite(optimum.fun):
        raise ValueError("Calibration failed")
    return float(np.exp(optimum.x))


def model_metrics(labels, probabilities):
    predictions = probabilities.argmax(axis=1)
    result = classification(labels, predictions, probabilities)
    positive = labels == 2
    if not positive.any() or positive.all():
        raise ValueError("Ranking needs positives and negatives")
    result["smishing_ap"] = float(average_precision_score(positive, probabilities[:, 2]))
    result["smishing_roc_auc"] = float(roc_auc_score(positive, probabilities[:, 2]))
    return result


def exact_upper(events, groups):
    if not 0 <= events <= groups:
        raise ValueError("Invalid event count")
    if groups == 0:
        return None
    return 1.0 if events == groups else float(beta.ppf(.95, events + 1, groups - events))


def policy_metrics(labels, groups, decisions):
    """Checking and unable are both deferred. Every true positive stays in the denominator."""
    states = ("higher", "lower", "checking", "unable")
    decisions = np.asarray(decisions)
    if decisions.shape != labels.shape or groups.shape != labels.shape or not np.isin(decisions, states).all():
        raise ValueError("Incomplete or invalid policy decisions")
    ordinary = labels == 0
    positive = labels == 2
    high = decisions == "higher"
    accepted = high | (decisions == "lower")
    ordinary_groups = len(np.unique(groups[ordinary]))
    warned_groups = len(np.unique(groups[ordinary & high]))
    return {
        "by_truth": {
            name: {state: int(((labels == k) & (decisions == state)).sum()) for state in states}
            for k, name in enumerate(CLASSES)
        },
        "accepted": int(accepted.sum()),
        "coverage": ratio(accepted.sum(), len(labels)),
        "automatic_high_recall": ratio((positive & high).sum(), positive.sum()),
        "ordinary_high_rate": ratio((ordinary & high).sum(), ordinary.sum()),
        "ordinary_groups": ordinary_groups,
        "ordinary_groups_with_warning": warned_groups,
        "any_warning_per_ordinary_group_upper_95": exact_upper(warned_groups, ordinary_groups),
    }


def group_matrices(labels, predicted, inverse, group_count):
    matrices = np.zeros((group_count, 3, 3), dtype=np.int64)
    np.add.at(matrices, (inverse, labels, predicted), 1)
    return matrices


def matrix_scores(matrices):
    correct = np.diagonal(matrices, axis1=1, axis2=2)
    support = matrices.sum(axis=2)
    denominator = support + matrices.sum(axis=1)
    f1 = np.divide(2 * correct, denominator, out=np.zeros_like(correct, dtype=float),
                   where=denominator != 0)
    return f1.mean(axis=1), correct[:, 2] / support[:, 2]


def paired_comparison(labels, groups, baseline, candidate, repetitions, seed):
    """Resample identical whole groups for both models, retaining row multiplicity."""
    if not (labels.shape == groups.shape == baseline.shape == candidate.shape):
        raise ValueError("Mismatched paired populations")
    if repetitions < 1 or any(not np.isin(x, [0, 1, 2]).all() for x in (labels, baseline, candidate)):
        raise ValueError("Invalid comparison")
    unique, inverse = np.unique(groups, return_inverse=True)
    n = len(unique)
    original = group_matrices(labels, baseline, inverse, n)
    proposed = group_matrices(labels, candidate, inverse, n)
    rng = np.random.default_rng(seed)
    deltas = []
    for first in range(0, repetitions, 128):
        sample = rng.integers(n, size=(min(128, repetitions - first), n))
        old = original[sample].sum(axis=1)
        new = proposed[sample].sum(axis=1)
        valid = (old.sum(axis=2) > 0).all(axis=1)
        if valid.any():
            deltas.append(np.array(matrix_scores(new[valid])) - np.array(matrix_scores(old[valid])))
    if not deltas:
        raise ValueError("No bootstrap samples contained every true class")
    changes = np.concatenate(deltas, axis=1)
    good_old = baseline == labels
    good_new = candidate == labels
    return {
        "groups": n, "seed": seed, "requested": repetitions, "valid": changes.shape[1],
        "macro_f1_delta_95": np.quantile(changes[0], [.025, .975]).tolist(),
        "smishing_recall_delta_95": np.quantile(changes[1], [.025, .975]).tolist(),
        "both_correct": int((good_old & good_new).sum()),
        "both_wrong": int((~good_old & ~good_new).sum()),
        "recovered": int((~good_old & good_new).sum()),
        "newly_wrong": int((good_old & ~good_new).sum()),
        "smishing_recovered": int(((labels == 2) & ~good_old & good_new).sum()),
        "smishing_newly_wrong": int(((labels == 2) & good_old & ~good_new).sum()),
    }
