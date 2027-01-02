"""Regression tests for new scientific reporting contracts."""
import hashlib
import json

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


def test_public_research_receipt_binds_current_baseline_and_notebook():
    from pathlib import Path
    import subprocess
    import sys
    from scamsentry_ml.common import ROOT, digest, read_json

    repo = ROOT.parent
    study_dir = ROOT / "artifacts/v5/reliability_20261209_01"
    summary_path = study_dir / "summary.json"
    report = read_json(summary_path)
    data = read_json(study_dir / "diagnostics.json")
    assert data["summary_sha256"] == digest(summary_path)
    config = read_json(ROOT / "configs/reliability_v5.json")
    manifest = read_json(ROOT / "artifacts/bundle/manifest.json")
    assert report["protocol"] == config["protocol"]
    assert report["historical_test_scored"] is False
    assert report["live_model"] == manifest["model_id"]
    assert report["development"]["shipped"]["artifact_sha256"] == manifest["model_sha256"]
    assert report["independent_evaluation"] == "unavailable"
    published = repo / "assets/evidence/ml-v5"
    notebook = ROOT / "notebooks/ScamSentry_ML_Evidence.ipynb"
    execution = read_json(published / "EXECUTION_VERIFICATION.json")
    comparison_execution = read_json(published / "COMPARISON_NOTEBOOK_VERIFICATION.json")
    figures = read_json(published / "FIGURE_PROVENANCE.json")
    assert execution["notebook_sha256"] == comparison_execution["archived_notebook_sha256"]
    current_notebook = read_json(notebook)
    sections = current_notebook["cells"]
    v5_count = next(index for index, cell in enumerate(sections) if cell["id"] == "v6-research-appendix")
    # Executable evidence stays fixed as the published notebook gains release notes.
    archived_code = [cell for cell in sections[:v5_count] if cell["cell_type"] == "code"]
    archive = json.dumps(archived_code, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert hashlib.sha256(archive).hexdigest() == "92ab47f9bc8acbe328ada89095e28b8a62a84602038153f6326c0a0797dd9e7b"
    assert comparison_execution["summary_sha256"] == digest(summary_path)
    assert comparison_execution["figures_checked"] == 14
    assert comparison_execution["csv_files_checked"] == 9
    assert execution["all_figures_and_csvs_byte_identical"] is True
    subprocess.run([sys.executable, str(repo / "scripts/sync_v5_public_evidence.py"), "--check"], check=True)
    for name, record in figures["sources"].items():
        path = repo / Path(record["path"])
        assert digest(path) == record["sha256"], name
    for image in published.glob("*.png"):
        assert digest(image) == figures["figures"][image.name]
