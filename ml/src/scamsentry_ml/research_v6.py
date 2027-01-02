"""Controlled, aggregate-only reliability study of grouped training data and sparse models."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
import gzip
import hashlib
import os
from pathlib import Path
import platform
import re
import subprocess
import time
import warnings

import numpy as np
from scipy.special import softmax
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
import sklearn
from threadpoolctl import threadpool_limits

from .analysis_v2 import POLICY, analyze
from .blocks_v2 import PortableBlocks, export_blocks
from .bundle import validate
from .common import CLASSES, ROOT, digest, read_json, write_json
from .contracts import PortableModel, URL_PATTERN, normalize, supported
from .metrics_v2 import classification, ratio
from .optimize_v2 import features
from .reliability_evidence import calibration_bins, ranking_curve
from .reliability_metrics import (
    exact_upper, fit_temperature, group_matrices, matrix_scores, model_metrics,
    paired_comparison, policy_metrics,
)
from .research_v4 import MODEL, RAW, SPLITS, load_partitions, view
from .research_v5 import fit_sparse, overview, pick_leader

CONFIG = ROOT / "configs/reliability_v6.json"
PROTOCOL = ROOT.parent / "docs/ML_V6_RESEARCH_PROTOCOL.md"


def support(labels, groups):
    return {
        "rows": len(labels),
        "groups": len(set(groups)),
        "rows_by_class": dict(zip(CLASSES, np.bincount(labels, minlength=3).tolist())),
        "groups_by_class": {
            name: len(set(groups[labels == index])) for index, name in enumerate(CLASSES)
        },
    }


def group_representatives(texts, labels, groups):
    """Pick the character-shingle medoid within each registered training group."""
    indices = defaultdict(list)
    for index, group in enumerate(groups):
        indices[group].append(index)

    representatives = []
    for members in indices.values():
        if len(set(labels[members])) != 1:
            raise ValueError("Registered group contains conflicting labels")
        if len(members) == 1:
            representatives.append(members[0])
            continue
        shingles = {}
        for index in members:
            text = normalize(texts[index])
            shingles[index] = {text[start:start + 4] for start in range(len(text) - 3)} or {text}

        def distance(index):
            left = shingles[index]
            return sum(
                1 - len(left & shingles[other]) / len(left | shingles[other])
                for other in members
            ), index

        representatives.append(min(members, key=distance))

    result = np.array(sorted(representatives), dtype=int)
    if len(result) != len(indices) or set(groups[result]) != set(groups):
        raise ValueError("Training revision lost a registered group")
    return result


@dataclass(frozen=True)
class LinearHead:
    coef_: np.ndarray
    intercept_: np.ndarray

    def decision_function(self, matrix):
        return np.asarray(matrix @ self.coef_.T + self.intercept_)


def fit_nb_ratio(recipe, texts, labels, seed):
    """Fit one log-count-ratio view per class, then fold the ratios into the head."""
    vectorizer = features(recipe)
    matrix = vectorizer.fit_transform(texts).tocsr()
    present = matrix.copy()
    present.data.fill(1.0)
    weights, biases = [], []
    for index in range(len(CLASSES)):
        positive = labels == index
        pos_count = np.asarray(present[positive].sum(axis=0)).ravel() + 1.0
        neg_count = np.asarray(present[~positive].sum(axis=0)).ravel() + 1.0
        log_ratio = np.log(pos_count / pos_count.sum()) - np.log(neg_count / neg_count.sum())
        head = LogisticRegression(
            C=recipe["C"], class_weight="balanced", max_iter=450, random_state=seed,
        ).fit(matrix.multiply(log_ratio).tocsr(), positive)
        weights.append(head.coef_[0] * log_ratio)
        biases.append(head.intercept_[0])
    return vectorizer, LinearHead(np.stack(weights), np.array(biases))


class FitBudget:
    def __init__(self, config, output):
        self.config = config
        self.output = output
        self.start = time.perf_counter()
        self.attempts = []

    def fit(self, key, recipe, texts, labels):
        if len(self.attempts) >= self.config["maximum_fits"]:
            raise RuntimeError("Registered fit budget reached")
        if time.perf_counter() - self.start >= self.config["wall_seconds"]:
            raise TimeoutError("Registered wall-clock budget reached")

        attempt = {"name": key, "recipe": recipe["name"], "records": len(labels), "status": "started"}
        self.attempts.append(attempt)
        write_json(self.output, self.attempts)
        start = time.perf_counter()
        fit = fit_nb_ratio if recipe["loss"] == "nb_ratio" else fit_sparse
        try:
            with warnings.catch_warnings(record=True) as captured:
                warnings.simplefilter("always", ConvergenceWarning)
                result = fit(recipe, texts, labels, self.config["seed"])
            attempt["warnings"] = sorted({item.category.__name__ for item in captured})
            if any(issubclass(item.category, ConvergenceWarning) for item in captured):
                raise RuntimeError("A registered estimator did not converge")
            attempt["status"] = "passed"
            return result
        except Exception as error:
            attempt.update(status="failed", error_type=type(error).__name__)
            raise
        finally:
            attempt["seconds"] = time.perf_counter() - start
            write_json(self.output, self.attempts)


def training_folds(texts, labels, groups, config):
    splitter = StratifiedGroupKFold(config["folds"], shuffle=True, random_state=config["seed"])
    folds = list(splitter.split(texts, labels, groups))
    held_rows = np.concatenate([held for _, held in folds])
    if not np.array_equal(np.sort(held_rows), np.arange(len(labels))):
        raise ValueError("Out-of-fold coverage is incomplete")
    for train, held in folds:
        if set(groups[train]) & set(groups[held]) or set(labels[held]) != set(range(len(CLASSES))):
            raise ValueError("Invalid grouped training fold")
    return folds


def group_fraction(indices, labels, groups, fraction, seed):
    """Sample complete registered groups within each class in training only."""
    rng = np.random.default_rng(seed)
    chosen = set()
    for index in range(len(CLASSES)):
        available = np.unique(groups[indices[labels[indices] == index]])
        size = max(1, round(len(available) * fraction))
        chosen.update(rng.permutation(available)[:size].tolist())
    return indices[np.isin(groups[indices], list(chosen))]


def screen(recipes, texts, labels, groups, folds, full, representatives, budget):
    screens = {}
    logits_by_fit = {}
    for variant, allowed in (("base", full), ("medoids", representatives)):
        screens[variant] = {}
        for recipe in recipes:
            logits = np.empty((len(labels), len(CLASSES)))
            for index, (train, held) in enumerate(folds):
                rows = np.intersect1d(train, allowed, assume_unique=True)
                vectorizer, estimator = budget.fit(
                    f"{variant}/{recipe['name']}/fold-{index}", recipe, texts[rows], labels[rows]
                )
                logits[held] = estimator.decision_function(vectorizer.transform(texts[held]))
            screens[variant][recipe["name"]] = overview(labels, logits, folds)
            logits_by_fit[variant, recipe["name"]] = logits
    return screens, logits_by_fit


def learning_curve(recipe, allowed, texts, labels, groups, folds, full_logits, config, budget):
    curve = []
    for fraction in config["learning_fractions"]:
        logits = np.empty_like(full_logits)
        sizes = []
        for index, (train, held) in enumerate(folds):
            train = np.intersect1d(train, allowed, assume_unique=True)
            rows = group_fraction(train, labels, groups, fraction, config["seed"] + index)
            sizes.append(support(labels[rows], groups[rows]))
            vectorizer, head = budget.fit(
                f"learning-{fraction}/fold-{index}", recipe, texts[rows], labels[rows]
            )
            logits[held] = head.decision_function(vectorizer.transform(texts[held]))
        curve.append({"fraction": fraction, "training_sizes": sizes, **overview(labels, logits, folds)})
    sizes = []
    for train, _ in folds:
        rows = np.intersect1d(train, allowed, assume_unique=True)
        sizes.append(support(labels[rows], groups[rows]))
    curve.append({"fraction": 1.0, "training_sizes": sizes, **overview(labels, full_logits, folds)})
    return curve


def stage_bundle(path, stem, vectorizer, head, temperature):
    model_id = "ss-offline-v6-" + stem.replace("_", "-").lower()
    blocks = export_blocks(vectorizer, head, temperature, model_id)
    loader = PortableBlocks
    if len(blocks["blocks"]) == 1 and blocks["blocks"][0]["kind"] == "char":
        char = blocks["blocks"][0]
        bundle = read_json(MODEL)
        bundle.update(
            model_id=model_id, vocabulary=char["vocabulary"], idf=char["idf"],
            coefficients=blocks["coefficients"], intercept=blocks["intercept"],
            temperature=temperature, scope="Private research candidate",
        )
        loader = PortableModel
    else:
        bundle = blocks
    write_json(path, bundle)
    marker = {
        "model_id": model_id, "schema_version": bundle["schema_version"],
        "byte_size": path.stat().st_size, "model_sha256": digest(path),
        "format": "utf8-json-float64", "promotion_status": "research_only", "analysis_policy": POLICY,
    }
    write_json(path.with_name("manifest.json"), marker)
    data = validate(path.parent) if loader is PortableModel else read_json(path)
    return loader(data), marker


def quantiles(times):
    return dict(zip(("p50", "p95", "p99"), np.quantile(times, [.5, .95, .99]).tolist()))


def development_result(model, path, rows, expected=None):
    texts, labels, groups = view(rows)
    probabilities, timings, risks = [], [], []
    for text, _, _, original in rows:
        start = time.perf_counter_ns()
        probabilities.append(model.predict(text)["probabilities"])
        timings.append((time.perf_counter_ns() - start) / 1e6)
        risks.append(analyze(original, model)["risk"])

    probabilities, risks = np.array(probabilities), np.array(risks)
    predictions = probabilities.argmax(1)
    parity = None
    if expected is not None:
        parity = float(np.max(np.abs(probabilities - expected)))
        if parity > 1e-9 or not np.array_equal(predictions, expected.argmax(1)):
            raise ValueError("Exact staged bundle does not reproduce reference probabilities")
    accepted = np.isin(risks, ["higher", "lower"])
    policy = policy_metrics(labels, groups, risks)
    policy.update(
        deferred=int((~accepted).sum()),
        accepted_model_argmax_errors=int(((predictions != labels) & accepted).sum()),
        accepted_model_argmax_error=ratio(((predictions != labels) & accepted).sum(), accepted.sum()),
    )
    metrics = model_metrics(labels, probabilities)
    metrics["macro_precision"] = float(np.mean([
        metrics["one_vs_rest"][name]["precision"] or 0 for name in CLASSES
    ]))

    raw = path.read_bytes()
    times = []
    for _ in range(5):
        started = time.perf_counter_ns()
        type(model)(read_json(path))
        times.append((time.perf_counter_ns() - started) / 1e6)
    report = {
        "model": metrics, "policy": policy, "model_id": model.bundle["model_id"],
        "schema_version": model.bundle["schema_version"], "temperature": model.bundle["temperature"],
        "artifact_bytes": len(raw), "artifact_gzip_bytes_simulated": len(gzip.compress(raw, mtime=0)),
        "artifact_sha256": hashlib.sha256(raw).hexdigest(), "export_max_probability_delta": parity,
        "host_warm_prediction_ms": {"n": len(timings), **quantiles(timings)},
        "host_cold_parse_and_loader_ms": {"n": len(times), **quantiles(times)},
        "smishing_ranking_curve": ranking_curve(labels, probabilities[:, 2]),
        "class_calibration_bins": calibration_bins(labels, probabilities),
    }
    return report, predictions, risks


def contrast(labels, groups, predictions, config, coefficients):
    """Use one draw for every arm of each contrast, including interactions."""
    unique, inverse = np.unique(groups, return_inverse=True)
    matrices = {
        name: group_matrices(labels, predictions[name], inverse, len(unique)) for name in coefficients
    }
    n = len(unique)
    rng = np.random.default_rng(config["seed"])
    trials = config["bootstrap_repetitions"]
    differences = []
    for start in range(0, trials, 128):
        sample = rng.integers(n, size=(min(128, trials - start), n))
        totals = {name: matrices[name][sample].sum(1) for name in coefficients}
        valid = (next(iter(totals.values())).sum(2) > 0).all(1)
        if valid.any():
            differences.extend(sum(
                weight * matrix_scores(totals[name][valid])[0]
                for name, weight in coefficients.items()
            ).tolist())
    if not differences:
        raise ValueError("No valid whole-group paired contrast samples")
    point = sum(
        weight * matrix_scores(matrices[name].sum(0, keepdims=True))[0].item()
        for name, weight in coefficients.items()
    )
    return {"delta": point, "interval_95": np.quantile(differences, [.025, .975]).tolist(),
            "groups": n, "valid": len(differences), "requested": trials, "seed": config["seed"]}


def policy_delta(labels, groups, baseline, candidate, config):
    ordinary = labels == 0
    _, index = np.unique(groups[ordinary], return_inverse=True)
    totals = np.bincount(index)
    deltas = np.bincount(index, weights=(candidate[ordinary] == "higher").astype(int)
                        - (baseline[ordinary] == "higher").astype(int))
    rng = np.random.default_rng(config["seed"])
    samples = rng.integers(len(totals), size=(config["bootstrap_repetitions"], len(totals)))
    differences = deltas[samples].sum(1) / totals[samples].sum(1)
    return {"ordinary_row_rate_delta": float(deltas.sum() / totals.sum()),
            "ordinary_row_rate_delta_upper_95": float(np.quantile(differences, .95)),
            "ordinary_groups": len(totals)}


def robustness(models, rows):
    texts, labels, _ = view(rows)
    transforms = {
        "uppercase": str.upper,
        "extra_whitespace": lambda text: "  " + text.replace(" ", "  ") + "  ",
        "unicode_whitespace": lambda text: text.replace(" ", chr(0xA0)),
        "neutral_spacing_and_punctuation": lambda text: text + " .",
    }
    fixtures = {
        "empty": "",
        "too_long": "A neutral classroom reminder. " * 160,
        "unsupported_script": "शाळेसाठी उद्या सकाळी लवकर या",
        "neutral": "Reminder for tomorrow's classroom discussion at ten in the morning.",
        "standalone_reserved_url": "https://example.invalid/notice",
        "malformed_reserved_url": "http://[example.invalid",
        "short_ocr": "Room 7",
        "non_scalar_unicode": chr(0xD800),
    }
    results = {}
    for name, model in models.items():
        initial = np.array([model.predict(text)["probabilities"] for text in texts])
        report = {}
        for key, transform in transforms.items():
            probabilities = np.array([model.predict(transform(text))["probabilities"] for text in texts])
            predictions = probabilities.argmax(1)
            report[key] = {
                "class_changes": int((predictions != initial.argmax(1)).sum()),
                "macro_f1": classification(labels, predictions)["macro_f1"],
                "max_probability_delta": float(np.max(np.abs(initial - probabilities))),
            }
        results[name] = {
            "grouped_known_development": report,
            "neutral_fixtures": {
                key: analyze(value, model, "ocr" if key == "short_ocr" else "text")["risk"]
                for key, value in fixtures.items()
            },
        }
    return results


def coverage_slices(rows, predictions, minimum):
    _, y, groups = view(rows)
    lengths = np.array([len(normalize(row[0])) for row in rows])
    url = np.array([bool(URL_PATTERN.search(row[3])) for row in rows])
    scopes = np.array([supported(row[3]) for row in rows])
    bins = {
        "short_up_to_80": lengths <= 80,
        "longer_than_80": lengths > 80,
        "lexical_url": url, "without_lexical_url": ~url,
        "passes_default_script_and_length_check": scopes,
        "outside_default_script_and_length_check": ~scopes,
    }
    output = {}
    for name, mask in bins.items():
        sizes = support(y[mask], groups[mask])
        output[name] = {"support": sizes}
        if min(sizes["groups_by_class"].values()) >= minimum:
            output[name]["scores"] = {
                key: classification(y[mask], pred[mask]) for key, pred in predictions.items()
            }
        else:
            output[name]["scores"] = None
    return output


def preregister(out, config, registered):
    checks = {"csv": RAW, "split": SPLITS, "champion": MODEL}
    for key, path in checks.items():
        if digest(path) != registered[key + "_sha256"]:
            raise ValueError(f"Registered digest mismatch for {key}")
    write_json(out / "preregistration.json", {
        "utc": datetime.now(timezone.utc).isoformat(),
        "source_base": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "research_program": config,
        "input_sha256": {key: digest(path) for key, path in checks.items()},
        "implementation_sha256": {path.name: digest(path) for path in (
            CONFIG, PROTOCOL, Path(__file__), Path(__file__).with_name("research_v4.py"),
            ROOT / "requirements-lock.txt",
        )},
        "python": platform.python_version(), "architecture": platform.machine(),
        "numpy": np.__version__, "sklearn": sklearn.__version__, "threads": config["threads"],
        "external_requirements": registered["external_requirements"],
        "independent_evaluation": "no admitted cohort",
    })


def run(out):
    config = read_json(CONFIG)
    registered = read_json(ROOT / config["v5_registry"])
    preregister(out, config, registered)
    out.joinpath("private_models").mkdir(mode=0o700)
    budget = FitBudget(config, out / "fit_attempts.json")
    first_roles = load_partitions(("train", "calibration"))
    train, calibration = first_roles["train"], first_roles["calibration"]
    texts, labels, groups = view(train)
    texts = np.array(texts, dtype=object)
    calibration_texts, cal_labels, cal_groups = view(calibration)
    folds = training_folds(texts, labels, groups, config)
    full = np.arange(len(labels))
    reps = group_representatives(texts, labels, groups)

    earlier = {entry["name"]: entry for entry in registered["sparse"]}
    recipes = [earlier[name] for name in config["reference_recipes"]] + config["challengers"]
    by_name = {entry["name"]: entry for entry in recipes}
    with threadpool_limits(limits=config["threads"]):
        screening, logits = screen(recipes, texts, labels, groups, folds, full, reps, budget)
        new_names = {entry["name"] for entry in config["challengers"]}
        challenger = pick_leader({key: score for key, score in screening["base"].items() if key in new_names})
        arms = {
            "A": ("base", "control"), "B": ("medoids", "control"),
            "C": ("base", challenger), "D": ("medoids", challenger),
        }
        primary = pick_leader({arm: screening[variant][name] for arm, (variant, name) in arms.items()
                               if arm in {"C", "D"}})
        variant = arms[primary][0]
        curve = learning_curve(
            by_name[challenger], full if variant == "base" else reps, texts, labels, groups, folds,
            logits[variant, challenger], config, budget,
        )
        selection = {
            "frozen_utc": datetime.now(timezone.utc).isoformat(),
            "rule": "Max pooled grouped training macro F1, then fewest ordinary smishing-like predictions, then name",
            "primary": primary, "arms": arms, "selected_recipe": challenger, "screening": screening,
            "folds": [{"held": support(labels[held], groups[held]),
                       "sha256_of_ordered_held_membership_positions": hashlib.sha256(
                           np.asarray(held, dtype="<i8").tobytes()).hexdigest()} for _, held in folds],
            "learning_curve": curve,
            "distinct_training_groups": len(set(groups)),
            "review_flags_training_only": {
                "control_and_challenger_disagree": int(
                    (logits["base", "control"].argmax(1) != logits["base", challenger].argmax(1)).sum()
                ),
                "both_disagree_with_registered_label": int(
                    ((logits["base", "control"].argmax(1) != labels)
                     & (logits["base", challenger].argmax(1) != labels)).sum()
                ),
                "labels_changed": 0,
            },
        }
        write_json(out / "selection_before_development.json", selection)
        staged = {}
        references = {"V5_hybrid_refit": ("base", "hybrid"), "V5_margin_refit": ("base", "hybrid_margin")}
        for arm, (revision, name) in (arms | references).items():
            index = full if revision == "base" else reps
            vec, head = budget.fit(f"refit/{arm}", by_name[name], texts[index], labels[index])
            temperature = fit_temperature(cal_labels, head.decision_function(vec.transform(calibration_texts)))
            path = out / "private_models" / arm / "model.json"
            model, _ = stage_bundle(path, arm, vec, head, temperature)
            staged[arm] = model, path, vec, head
        write_json(out / "staged_before_development.json", {
            key: read_json(path.with_name("manifest.json")) for key, (_, path, _, _) in staged.items()
        })

        development = load_partitions(("development",))["development"]
        dev_texts, y, g = view(development)
        partition_groups = {"train": set(groups), "calibration": set(cal_groups), "development": set(g)}
        if sum(map(len, partition_groups.values())) != len(set().union(*partition_groups.values())):
            raise ValueError("Registered roles share a training group")
        normalized = [
            {normalize(text) for text in role} for role in (texts, calibration_texts, dev_texts)
        ]
        cross_role_exact = {
            "train_calibration": len(normalized[0] & normalized[1]),
            "train_development": len(normalized[0] & normalized[2]),
            "calibration_development": len(normalized[1] & normalized[2]),
        }
        if any(cross_role_exact.values()):
            raise ValueError("Normalized texts overlap across registered roles")

        baseline = PortableModel(validate(MODEL.parent))
        reports, predictions, risks = {}, {}, {}
        reports["shipped"], predictions["shipped"], risks["shipped"] = development_result(
            baseline, MODEL, development
        )
        for arm, (model, path, vec, head) in staged.items():
            expected = softmax(head.decision_function(vec.transform(dev_texts)) / model.bundle["temperature"], 1)
            reports[arm], predictions[arm], risks[arm] = development_result(
                model, path, development, expected
            )

    earlier_results = read_json(ROOT / config["reference_study"])["development"]
    replay = {}
    for name, previous in (("shipped", "shipped"), ("A", "control"),
                           ("V5_hybrid_refit", "hybrid"), ("V5_margin_refit", "hybrid_margin")):
        new, old = reports[name], earlier_results[previous]
        replay[name] = {
            "previous_model": previous, "confusion_identical": new["model"]["confusion_matrix"]
            == old["model"]["confusion_matrix"],
            "absolute_macro_f1_difference": abs(new["model"]["macro_f1"] - old["model"]["macro_f1"]),
            "policy_table_identical": new["policy"]["by_truth"] == old["policy"]["by_truth"],
            "artifact_digest_identical": new["artifact_sha256"] == old["artifact_sha256"],
        }
    if not replay["shipped"]["confusion_identical"] or not replay["shipped"]["artifact_digest_identical"]:
        raise ValueError("Shipping C2 could not reproduce the V5 reference")
    for name in reports:
        for comparator in ("shipped", "V5_hybrid_refit"):
            if name != comparator:
                reports[name]["paired_vs_" + comparator] = paired_comparison(
                    y, g, predictions[comparator], predictions[name],
                    config["bootstrap_repetitions"], config["seed"],
                )
                reports[name]["warning_delta_vs_" + comparator] = policy_delta(
                    y, g, risks[comparator], risks[name], config
                )

    contrasts = {
        "data_only_B_minus_A": {"B": 1, "A": -1},
        "model_only_C_minus_A": {"C": 1, "A": -1},
        "joint_D_minus_A": {"D": 1, "A": -1},
        "data_with_new_model_D_minus_C": {"D": 1, "C": -1},
        "model_with_medoid_data_D_minus_B": {"D": 1, "B": -1},
        "interaction": {"D": 1, "C": -1, "B": -1, "A": 1},
    }
    contrasted = {name: contrast(y, g, predictions, config, weights) for name, weights in contrasts.items()}
    warning_planning = {
        str(events): next(n for n in range(max(1, events + 1), 2000)
                          if exact_upper(events, n) <= registered["external_requirements"]["max_ordinary_high_upper"])
        for events in [0, 1, 2]
    }
    summary = {
        "protocol": config["protocol"], "run": out.name, "live_model": baseline.bundle["model_id"],
        "historical_test_scored": False, "evaluation_scope": "matched previously studied development",
        "promotion": "held; no eligible independent cohort or new public weight decision",
        "primary_arm": primary, "selected_recipe": challenger, "fits": len(budget.attempts),
        "rows_admitted_from_additional_sources": 0, "new_labels": 0, "runtime_policy": POLICY,
        "data": {
            "original_training": support(labels, groups), "medoid_training": support(labels[reps], groups[reps]),
            "calibration": support(cal_labels, cal_groups), "development": support(y, g),
            "cross_role_exact_minimized_overlaps": cross_role_exact,
            "training_normalized_excess": len(texts) - len(normalized[0]),
            "training_designated_group_family_sizes": dict(sorted(Counter(Counter(groups).values()).items())),
        },
        "paired_factorial_macro_f1": contrasted, "v5_replay": replay, "development": reports,
        "robustness": robustness({"shipped": baseline, primary: staged[primary][0]}, development),
        "slices": coverage_slices(development, {
            k: predictions[k] for k in ("shipped", "V5_hybrid_refit", primary)
        }, config["minimum_slice_per_class"]),
        "external_planning": {
            "ordinary_min_independent_groups_by_any_warning_events": warning_planning,
            "scope": "One-sided exact 95% bound for independent groups. This is not a paired efficacy power estimate.",
        },
        "selection_sha256": digest(out / "selection_before_development.json"),
        "preregistration_sha256": digest(out / "preregistration.json"),
        "staged_manifest_sha256": digest(out / "staged_before_development.json"),
        "fit_attempts_sha256": digest(out / "fit_attempts.json"),
    }
    write_json(out / "summary.json", summary)
    print(
        f"{config['protocol']} complete: {summary['fits']} fits, "
        f"{summary['data']['development']['rows']} matched development rows, locked arm {primary} ({challenger}).",
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    arg = parser.parse_args()
    if re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", arg.run) is None:
        parser.error("Use an ASCII run name with lowercase letters, digits and hyphens")
    os.umask(0o077)
    out = ROOT / "artifacts" / "private" / "v6" / arg.run
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    run(out)


if __name__ == "__main__":
    main()
