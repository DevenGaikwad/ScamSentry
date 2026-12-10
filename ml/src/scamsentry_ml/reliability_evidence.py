"""Compute disclosure-safe diagnostics from the saved v5 estimators without fitting."""
import argparse
from collections import Counter
import platform
from pathlib import Path
import resource
import time
import unicodedata

import numpy as np
from scipy.stats import binom
from threadpoolctl import threadpool_limits

from .analysis_v2 import analyze
from .blocks_v2 import PortableBlocks
from .bundle import validate
from .common import CLASSES, ROOT, digest, read_json, write_json
from .contracts import PortableModel, normalize
from .metrics_v2 import ratio
from .reliability_metrics import exact_upper, model_metrics
from .research_v5 import CONFIG, MODEL, verified_inputs

MODELS = ("shipped", "hybrid_margin", "hybrid")
MIN_SLICE_GROUPS = 20


def calibration_bins(labels, probabilities):
    bins = np.minimum(np.floor(probabilities * 10).astype(int), 9)
    return {
        name: [
            dict(lower=i / 10, upper=(i + 1) / 10, records=int(mask.sum()),
                 observed=float(np.mean(labels[mask] == k)),
                 estimated=float(probabilities[mask, k].mean()))
            for i in range(10) if (mask := bins[:, k] == i).any()
        ]
        for k, name in enumerate(CLASSES)
    }


def ranking_curve(labels, score):
    positive = labels == 2
    return [
        dict(threshold=float(t), predicted=int(flagged.sum()),
             true_positives=int((flagged & positive).sum()),
             precision=ratio((flagged & positive).sum(), flagged.sum()),
             recall=ratio((flagged & positive).sum(), positive.sum()))
        for t in np.linspace(0, 1, 101) if (flagged := score >= t).any()
    ]


def length_metrics(texts, y, groups, probabilities):
    lengths = np.asarray([len(normalize(text)) for text in texts])
    result = {}
    for low, high in [(0, 40), (40, 81), (81, 161), (161, None)]:
        mask = lengths >= low
        if high is not None:
            mask &= lengths < high
        support = [len(set(groups[mask & (y == k)])) for k in range(3)]
        key = f"{low}–{high - 1}" if high is not None else f"{low}+"
        if min(support) < MIN_SLICE_GROUPS:
            result[key] = {"status": "insufficient_class_group_support"}
            continue
        metrics = model_metrics(y[mask], probabilities[mask])
        result[key] = {
            "records": int(mask.sum()), "class_groups": support,
            "macro_f1": metrics["macro_f1"], "confusion_matrix": metrics["confusion_matrix"],
        }
    return result


def formatting_check(model):
    fixtures = [
        "Study room three is open until six this afternoon.",
        "Please bring the robotics notebook to the library.",
        "The café noticeboard lists the next reading group.",
        "A reminder about tomorrow's rehearsal in the town hall.",
    ]
    transforms = {
        "outer_whitespace": lambda s: " \t" + s + "\r\n",
        "repeated_spaces": lambda s: s.replace(" ", "  "),
        "canonical_unicode": lambda s: unicodedata.normalize("NFD", s),
    }
    base = np.array([model.predict(t)["probabilities"] for t in fixtures])
    return {
        key: float(np.max(np.abs(base - [model.predict(transform(t))["probabilities"] for t in fixtures])))
        for key, transform in transforms.items()
    }


def example_cost(policy):
    rates = {}
    for name, counts in policy["by_truth"].items():
        total = sum(counts.values())
        rates[name] = {state: count / total for state, count in counts.items()}
    result = []
    for prior in (.001, .01, .05, .10):
        nonpositive = 10000 * (1 - prior)
        neg_ordinary, neg_promo = nonpositive * .90, nonpositive * .10
        positive = 10000 * prior
        a, b, c = (rates[k] for k in CLASSES)
        tp = positive * c["higher"]
        fp = neg_ordinary * a["higher"] + neg_promo * b["higher"]
        deferred = sum(n * (r["checking"] + r["unable"])
                       for n, r in [(neg_ordinary, a), (neg_promo, b), (positive, c)])
        result.append(dict(prevalence=prior, automatic_true_warnings=tp, automatic_false_warnings=fp,
                           positive_without_automatic_warning=positive - tp,
                           warning_precision=ratio(tp, tp + fp), deferred=deferred,
                           review_minutes=deferred * .5))
    return result


def adequacy():
    ceiling = .02
    false_warning_groups = [n for n in (100, 149, 200, 400, 600, 1000)]
    result = []
    for size in false_warning_groups:
        allowed = max((k for k in range(size + 1) if exact_upper(k, size) <= ceiling), default=-1)
        result.append(dict(groups=size, most_events_with_upper_at_most_2pct=allowed,
                           zero_events_upper_95=exact_upper(0, size),
                           probability_of_passing_if_rate_1pct=float(binom.cdf(allowed, size, .01))))
    return result


def resume_diagnostics(run_dir):
    run_dir = run_dir.resolve()
    if not run_dir.is_relative_to((ROOT / "artifacts/private/v5").resolve()):
        raise ValueError("Use a previously completed private v5 run")
    summary_path = run_dir / "summary.json"
    saved = read_json(summary_path)
    cfg = read_json(CONFIG)
    if saved["protocol"] != cfg["protocol"] or saved["hashes"][CONFIG.name] != digest(CONFIG):
        raise ValueError("Research configuration changed")
    parts, supports = verified_inputs(cfg)
    if saved["population"] != supports:
        raise ValueError("Population changed since the fit")
    texts = [row[0] for row in parts["development"]]
    originals = [row[3] for row in parts["development"]]
    y = np.array([row[1] for row in parts["development"]])
    groups = np.array([row[2] for row in parts["development"]])
    keys = {role: {normalize(row[0]) for row in items} for role, items in parts.items()}
    result = {
        "scope": "Post-fit diagnostics, known development of the same historical source",
        "summary_sha256": digest(summary_path), "eligible_records": len(y),
        "eligible_groups": len(set(groups)), "set_roles": supports,
        "exact_minimized_overlap_counts": {
            f"{a}/{b}": len(keys[a] & keys[b])
            for a, b in (("train", "development"), ("train", "calibration"), ("calibration", "development"))
        },
        "python": platform.python_version(), "host": platform.machine(), "policy_base_rate": {
            "population": 10000, "ordinary_share_of_negatives": .90,
            "minutes_per_deferred_case": .5, "scope": "Illustrative fixed conditional rates, no traffic estimate",
        },
        "prospective_sample_planning": {
            "scope": "Independent Bernoulli groups for event of any warning in a group",
            "upper_limit": .02, "power_assumption": .01, "rows": adequacy(),
        },
        "models": {},
    }
    with threadpool_limits(limits=cfg["threads"]):
        for name in MODELS:
            path = MODEL if name == "shipped" else run_dir / name / "model.json"
            old = saved["development"][name]
            if digest(path) != old["artifact_sha256"] or path.stat().st_size != old["artifact_bytes"]:
                raise ValueError("Model identity changed since the fit")
            start = time.perf_counter()
            model = PortableModel(validate(path.parent)) if name == "shipped" else PortableBlocks(read_json(path))
            parse_ms = (time.perf_counter() - start) * 1000
            probabilities = np.array([model.predict(text)["probabilities"] for text in texts])
            metrics = model_metrics(y, probabilities)
            if old["model"]["confusion_matrix"] != metrics["confusion_matrix"]:
                raise ValueError("Development replay changed")
            np.testing.assert_allclose(old["model"]["log_loss"], metrics["log_loss"], rtol=0, atol=1e-12)
            rules = Counter(analyze(text, None)["risk"] for text in originals)
            result["models"][name] = {
                "calibration": calibration_bins(y, probabilities),
                "precision_recall_grid": ranking_curve(y, probabilities[:, 2]),
                "length_slices": length_metrics(texts, y, groups, probabilities),
                "benign_formatting_max_probability_delta": formatting_check(model),
                "rule_only_counts": dict(rules), "base_rate_examples": example_cost(old["policy"]),
                "host_read_validate_construct_ms_single": parse_ms,
            }
    result["diagnostic_peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    output = args.run_dir / "diagnostics.json"
    if output.exists():
        raise SystemExit("This diagnostic receipt already exists")
    write_json(output, resume_diagnostics(args.run_dir))
    print("Wrote aggregate development diagnostics")
