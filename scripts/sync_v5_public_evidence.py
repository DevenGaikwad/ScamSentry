"""Keep the public V5 head-to-head comparison in sync with its aggregate source."""
import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = "ml/artifacts/v5/reliability_20261209_01/summary.json"
NOTEBOOK = "ml/notebooks/ScamSentry_ML_Evidence.ipynb"
START = "<!-- v5-comparison:start -->"
END = "<!-- v5-comparison:end -->"
BASELINE = "C2 baseline"
CANDIDATE = "Hybrid logistic regression"


def points(value):
    return f"{value * 100:+.2f}".replace("-", "−")


def comparison():
    raw = (ROOT / SOURCE).read_bytes()
    summary = json.loads(raw)
    support = summary["population"]["development"]
    models = [summary["development"][key] for key in ("shipped", "hybrid")]
    if any(model["model"]["records"] != support["records"] for model in models):
        raise ValueError("V5 comparisons must use the same development support")
    a, b = [item["model"] for item in models]
    class_order = ["ordinary", "promotional-or-spam", "smishing-like"]
    matrices = []
    for model in (a, b):
        counts = model["confusion_matrix"]
        if (model["class_order"] != class_order
                or any(len(row) != len(class_order) for row in counts)
                or [sum(row) for row in counts] != support["classes"]):
            raise ValueError("V5 confusion matrices must use the same class order and row supports")
        matrices.append(counts)
    smishing = [model["one_vs_rest"]["smishing-like"] for model in (a, b)]
    rows = [
        ["Macro F1", f"{a['macro_f1']:.2%}", f"{b['macro_f1']:.2%}"],
        ["Accuracy", f"{a['accuracy']:.2%}", f"{b['accuracy']:.2%}"],
        ["Smishing-like precision", *(f"{model['precision']:.2%}" for model in smishing)],
        ["Smishing-like recall", *(f"{model['recall']:.2%}" for model in smishing)],
        *[[f"Smishing-like {label}", *(str(model[key]) for model in smishing)]
          for key, label in (("TP", "true positives"), ("FP", "false positives"),
                             ("FN", "false negatives"), ("TN", "true negatives"))],
    ]
    warning_totals = [
        sum(model["policy"]["by_truth"][label]["higher"]
            for label in ("ordinary", "promotional-or-spam"))
        for model in models
    ]
    paired = models[1]["paired_vs_shipped"]
    if paired["groups"] != support["groups"]:
        raise ValueError("Paired interval must use the same development groups")
    lo, hi = paired["macro_f1_delta_95"]
    return {
        "protocol": summary["protocol"],
        "population": "known development",
        "records": support["records"],
        "groups": support["groups"],
        "serving_model": summary["live_model"],
        "columns": [BASELINE, CANDIDATE],
        "rows": rows,
        "confusion_matrices": matrices,
        "gain_pp": points(b["macro_f1"] - a["macro_f1"]),
        "interval_pp": [points(lo), points(hi)],
        "interval_includes_zero": lo <= 0 <= hi,
        "bootstrap_draws": paired["valid"],
        "negative_automatic_warnings": warning_totals,
        "negative_support": sum(support["classes"][:2]),
        "summary_sha256": hashlib.sha256(raw).hexdigest(),
    }


def markdown(data):
    low, high = data["interval_pp"]
    old, new = data["negative_automatic_warnings"]
    rows = "\n".join("| " + " | ".join(row) + " |" for row in data["rows"])
    interval_note = "The interval includes zero. " if data["interval_includes_zero"] else ""
    return (
        f"Both columns use the same **{data['records']} known development messages "
        f"across {data['groups']} groups**.\n\n"
        f"| Metric | {BASELINE} | {CANDIDATE} |\n"
        "| --- | ---: | ---: |\n"
        f"{rows}\n\n"
        f"Paired macro-F1 gain **{data['gain_pp']} percentage points** "
        f"(95% group-bootstrap interval **{low} to {high} percentage points**, "
        f"{data['bootstrap_draws']:,} draws). {interval_note}"
        f"At the V5 checkpoint the browser served **{data['serving_model']}**. "
        "The hybrid was the research candidate.\n\n"
        f"Automatic higher warnings among {data['negative_support']} ordinary or promotional "
        f"messages went from **{old} to {new}** under ordinal v2. The table's confusion counts "
        "describe model predictions."
    )


def synchronize(check):
    data = comparison()
    table = markdown(data)
    web = ROOT / "web/src/v5-comparison.json"
    readme = ROOT / "README.md"
    original = readme.read_text(encoding="utf-8")
    before, highlighted = original.split(START)
    _, after = highlighted.split(END)
    notebook = ROOT / NOTEBOOK
    contents = json.loads(notebook.read_text(encoding="utf-8"))
    matching = [cell for cell in contents["cells"] if cell["id"] == "v5-head-to-head"]
    if len(matching) != 1:
        raise ValueError("Expected one dedicated notebook comparison cell")
    matching[0]["source"] = ("## Archived V5 head-to-head comparison\n\n" + table + "\n").splitlines(keepends=True)
    for path, expected in (
        (web, json.dumps(data, ensure_ascii=False, indent=2) + "\n"),
        (readme, before + START + "\n\n" + table + "\n\n" + END + after),
        (notebook, json.dumps(contents, ensure_ascii=False, indent=1) + "\n"),
    ):
        if check:
            if path.read_text(encoding="utf-8") != expected:
                raise ValueError(f"V5 public comparison is stale in {path.relative_to(ROOT)}")
        else:
            path.write_text(expected, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    synchronize(parser.parse_args().check)
