"""Replay the frozen web bundles on registered development and export aggregate diagnostics."""
import argparse
from pathlib import Path

import numpy as np

from scamsentry_ml.analysis_v2 import analyze
from scamsentry_ml.blocks_v2 import PortableBlocks
from scamsentry_ml.common import ROOT, digest, read_json, write_json
from scamsentry_ml.contracts import PortableModel
from scamsentry_ml.metrics_v2 import classification
from scamsentry_ml.reliability_metrics import policy_metrics
from scamsentry_ml.research_v4 import SPLITS, load_partitions, view
from scamsentry_ml.research_v6 import coverage_slices, policy_delta, robustness


def audit(output):
    release = read_json(ROOT / "artifacts/v6/web-release-20270101/evaluation.json")
    expected = {"C2": release["c2"], "V6": release["released_model"]}
    static_models = ROOT.parent / "web/public/model"
    models = {}
    for name, receipt in expected.items():
        sha = receipt["artifact_sha256"]
        path = static_models / f"model-{sha[:16]}.json"
        if digest(path) != sha:
            raise ValueError(f"{name} bundle changed")
        bundle = read_json(path)
        loader = PortableBlocks if name == "V6" else PortableModel
        models[name] = loader(bundle)

    rows = load_partitions(("development",))["development"]
    texts, labels, groups = view(rows)
    if (len(rows), len(np.unique(groups))) != (release["development_rows"], release["development_groups"]):
        raise ValueError("Registered development support changed")
    predictions, warnings, severe = {}, {}, {}
    for name, model in models.items():
        probabilities = np.array([model.predict(text)["probabilities"] for text in texts])
        predictions[name] = probabilities.argmax(1)
        counts = classification(labels, predictions[name])["confusion_matrix"]
        warnings[name] = np.array([analyze(row[3], model)["risk"] for row in rows])
        if (counts != expected[name]["model"]["confusion_matrix"]
                or policy_metrics(labels, groups, warnings[name])["by_truth"] != expected[name]["policy"]["by_truth"]):
            raise ValueError(f"{name} did not reproduce the frozen evaluation")
        substitution = str.maketrans({"o": "0", "O": "0", "l": "1", "L": "1"})
        noisy = np.array([model.predict(text.translate(substitution))["probabilities"] for text in texts])
        severe[name] = {
            "macro_f1": classification(labels, noisy.argmax(1))["macro_f1"],
            "argmax_decisions_changed": int((noisy.argmax(1) != predictions[name]).sum()),
        }

    bootstrap = {"seed": release["paired"]["seed"], "bootstrap_repetitions": release["paired"]["requested"]}
    write_json(output, {
        "cohort": "registered, previously studied development",
        "rows": len(rows), "groups": len(np.unique(groups)), "split_sha256": digest(SPLITS),
        "bundles": {name: receipt["artifact_sha256"] for name, receipt in expected.items()},
        "bootstrap": bootstrap,
        "historical_test_scored": False, "independent_cohort_scored": False,
        "ordinary_automatic_warning_change": policy_delta(labels, groups, warnings["C2"], warnings["V6"], bootstrap),
        "benign_perturbations_and_input_boundaries": robustness(models, rows),
        "severe_letter_to_digit_substitution": severe,
        "eligible_length_and_url_slices": coverage_slices(rows, predictions, minimum=20),
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    audit(parser.parse_args().output)
