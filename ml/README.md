# Reproduce the ML pipeline

[Open in Colab](https://colab.research.google.com/github/DevenGaikwad/ScamSentry/blob/main/ml/notebooks/ScamSentry_ML_Evidence.ipynb) · [Notebook source](notebooks/ScamSentry_ML_Evidence.ipynb) · [Notebook execution and figure generation](notebooks/README.md)

Run from `ml` after installing the local package and pinned requirements. The app bundle is already exported; raw/processed messages are not distributed. Obtain the primary source from the registered original publisher, verify the pinned digest, and keep it under the ignored `data/raw` directory.

```sh
python -m scamsentry_ml.sources validate
python -m scamsentry_ml.data prepare --config configs/data.yaml
python -m scamsentry_ml.data audit --config configs/data.yaml
python -m scamsentry_ml.eda
python -m scamsentry_ml.splits create --config configs/splits.yaml
python -m scamsentry_ml.splits verify --manifest artifacts/splits.json
python -m scamsentry_ml.train --config configs/baseline.yaml
python -m scamsentry_ml.compare
python -m scamsentry_ml.evaluate --run artifacts/runs/baseline_char_lr_001 --protocol ss-group-v1
python -m scamsentry_ml.export --run artifacts/runs/baseline_char_lr_001
python -m scamsentry_ml.robustness --config configs/robustness.yaml
python -m scamsentry_ml.bundle validate --bundle artifacts/bundle
python -m pytest
```

These are the executed command contracts. The archived `baseline_char_lr_001` is frozen; to run training again, use a new run ID in a copied config and an appropriate new protocol identity. Do not overwrite the archived test report. Export currently copies to the single app bundle destination, so review before replacing a release artifact. Existing source hashes must match; no toy data fallback exists.

Report files contain aggregates and stable local identifiers, never raw message examples. The local reference joblib and neural checkpoint are trusted developer outputs only and are not distributed; the phone uses validated JSON. Core tests can run against the exported bundle without a dataset. The sklearn-reference comparison test skips when the ignored private joblib is absent; the checked-in Kotlin golden suite remains available.

## Reproduce the offline V5 comparison

Use Python 3.12 with the pinned repository ML requirements and a private copy of the exact registered CSV. The current experiment used PyTorch 2.8.0+cpu with two threads. It loads only the train, calibration and development roles of the fixed partition membership. The optional research dependency is used by the CPU experiment and is independent of both clients.

~~~sh
# Run from the repository root in an activated research virtual environment.
python -m pip install -r ml/requirements-lock.txt
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.8.0+cpu
python scripts/fetch_source.py
PYTHONPATH=ml/src python -m scamsentry_ml.research_v5 --run v5-reproduction
PYTHONPATH=ml/src python -m scamsentry_ml.reliability_evidence --run-dir ml/artifacts/private/v5/v5-reproduction
~~~

If the primary publisher is unavailable, place a permitted byte-identical CSV at **ml/data/raw/Dataset_5971.csv**. The loader checks the registered digest and the identities of each admitted row. Run names are unique and the runner rejects an existing output folder. Numeric model files and raw inputs stay in ignored private paths. The research evaluator writes aggregates, calibration evidence and run provenance. [Protocol](../docs/ML_V5_PROTOCOL.md) · [Results](../docs/ML_V5_RESULTS.md)

## Reproduce the V6 research study

Use the verified publisher CSV already registered for V5 and the existing ML lockfile. The V6 runner stages its own private bundles, checks paired development evidence and leaves the historical test sealed. Use a fresh run name. [Protocol](../docs/ML_V6_RESEARCH_PROTOCOL.md) · [Results](../docs/ML_V6_RESULTS.md)

```bash
python -m pip install -r ml/requirements-lock.txt
python scripts/fetch_source.py
PYTHONPATH=ml/src python -m scamsentry_ml.research_v6 --run v6-reproduction-01
```

The published V6 browser artifact has a separate checksum-bound evaluation. Run `python scripts/sync_v6_web_evidence.py` from the repository root to verify the website values against it. Any replay of the released models uses those same bytes. [Browser verification and reproduction](../docs/ML_V6_WEB_RELEASE.md)
