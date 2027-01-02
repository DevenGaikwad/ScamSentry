"""Render the browser's manifest and matched comparison from release evidence."""
import argparse
from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ml/artifacts/v6/web-release-20270101/evaluation.json"
SMISHING = "smishing-like"


def pct(value):
    return f"{100 * value:.2f}%"


def signed_points(value):
    return f"{100 * value:+.2f}".replace("-", "−")


def write_or_check(name, payload, write):
    path = ROOT / "web/src" / name
    expected = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    if write:
        path.write_text(expected, encoding="utf-8")
    elif path.read_text(encoding="utf-8") != expected:
        raise ValueError(f"Stale public evidence: {path.relative_to(ROOT)}")


def sync(write):
    evidence = json.loads(SOURCE.read_bytes())
    baseline, candidate = (evidence[key] for key in ("c2", "released_model"))
    model, release_id = candidate["model"], evidence["model_id"]
    sha = evidence["model_sha256"]
    asset = f"/model/model-{sha[:16]}.json"
    raw = (ROOT / "web/public" / asset.removeprefix("/")).read_bytes()
    bundle = json.loads(raw)
    if (sha256(raw).hexdigest() != sha or candidate["artifact_sha256"] != sha or
            len(raw) != evidence["byte_size"] or release_id != bundle["model_id"] or
            release_id != candidate["model_id"] or bundle["schema_version"] != 2 or
            bundle["feature_keys"] != "fnv1a64-ascii-v1"):
        raise ValueError("Release evidence and browser model must identify the same bytes")
    write_or_check("release-manifest.json", {
        "schema_version": bundle["schema_version"], "model_sha256": sha, "model_id": release_id,
        "protocol_id": evidence["protocol_id"], "evaluation_report": str(SOURCE.relative_to(ROOT)),
        "analysis_policy": "ordinal_v2", "feature_keys": bundle["feature_keys"],
        "format": "utf8-json-float64", "byte_size": len(raw), "asset_path": asset,
    }, write)

    models = [baseline["model"], model]
    binary = [result["one_vs_rest"][SMISHING] for result in models]
    rows = [
        [name, *(pct(item[key]) for item in models)]
        for name, key in (
            ("Macro F1", "macro_f1"), ("Accuracy", "accuracy"),
            ("Macro precision", "macro_precision"), ("Macro recall", "balanced_accuracy_fixed_labels"),
        )
    ] + [
        [name, *(pct(item[key]) if proportion else str(item[key]) for item in binary)]
        for name, key, proportion in (
            ("Smishing-like precision", "precision", True), ("Smishing-like recall", "recall", True),
            ("Smishing-like true positives", "TP", False), ("Smishing-like false positives", "FP", False),
            ("Smishing-like false negatives", "FN", False), ("Smishing-like true negatives", "TN", False),
        )
    ]
    warnings = [
        sum(item["policy"]["by_truth"][label]["higher"] for label in ("ordinary", "promotional-or-spam"))
        for item in (baseline, candidate)
    ]
    write_or_check("v6-comparison.json", {
        "model_id": release_id, "model_sha256": sha, "protocol": evidence["protocol_id"],
        "records": evidence["development_rows"], "groups": evidence["development_groups"],
        "columns": ["C2 baseline", "V6 browser model"], "rows": rows,
        "confusion_matrices": [item["confusion_matrix"] for item in models],
        "negative_support": evidence["development_rows"] - binary[0]["support"],
        "negative_automatic_warnings": warnings,
        "gain_pp": signed_points(model["macro_f1"] - models[0]["macro_f1"]),
        "interval_pp": [signed_points(bound) for bound in evidence["paired"]["macro_f1_delta_95"]],
    }, write)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    sync(parser.parse_args().write)
