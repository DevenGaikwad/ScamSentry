# ScamSentry ML evidence notebook

[Open in Colab](https://colab.research.google.com/github/DevenGaikwad/ScamSentry/blob/main/ml/notebooks/ScamSentry_ML_Evidence.ipynb) · [Notebook source](ScamSentry_ML_Evidence.ipynb) · [V5 figure gallery](../../README.md#v5-development-figures) · [Historical figure provenance](../../assets/evidence/ml-notebook/FIGURE_PROVENANCE.json)

Use a CPU runtime and choose **Runtime → Run all**. The default run reads hash-checked, aggregate evidence from the checkout or public repository. It exports the archived evidence and separate V6 study and browser-release outputs under **scamsentry_evidence/**. Each section has its own SHA-256 manifest. The manifest records each chart’s partition and sample counts, the source SHA-256 values, and the runtime versions. Local Jupyter can run the same notebook with NumPy, pandas, Matplotlib and IPython.

The archived ten-plot revision passed both local input routes and a Google-hosted Colab CPU run. The execution record links the tested commit and records the generated files, the optional local C2 fit, and the source-archive checks. [Notebook verification](../../assets/evidence/ml-notebook/EXECUTION_VERIFICATION.json)

| Notebook view | Exact scope |
| --- | --- |
| Split and dataset charts | 5,740 retained examples across four frozen partitions |
| Training lengths and correlation | 3,444 minimized training examples in 3,244 groups |
| Confusion, classification, calibration and robustness | Archived historical test, 861 records in 813 groups |
| ROC and precision–recall | Archived baseline on known development, 861 records and 75 smishing-like positives |
| Learning and estimator comparison | Earlier known development evaluation and three single-seed training sizes |
| V4 gate | Training-only grouped cross-validation with 12 fits and an 82% clean smishing recall floor |
| V5 comparison | 28 fits, training-group selection, and matched known-development charts on 861 messages across 813 designated groups |

The training correlation export includes both Pearson and Spearman values. The ranking figure shows a 101-point threshold grid and exact summary scores from the archived probabilities. Historical test AP and AUROC remain separate. The model card gives the interpretation and limits. [Model card](../../docs/MODEL_CARD.md) · [Historical results](../../docs/EVALUATION_RESULTS.md) · [V4 results](../../docs/ML_V4_RESULTS.md)

The introduction names the live browser model and its verified cohort. The archived V5 table is visible before execution, and the V5 cell checks its historical aggregates. The V5 checkpoint reproduced 14 PNGs and nine CSVs locally. The earlier hosted execution remains available at its pinned revision. [Updated execution receipt](../../assets/evidence/ml-v5/COMPARISON_NOTEBOOK_VERIFICATION.json) · [Earlier hosted Colab revision](https://colab.research.google.com/github/DevenGaikwad/ScamSentry/blob/b9fd3fe9dbc9cd31e7cd07b0bfe211b2c414653a/ml/notebooks/ScamSentry_ML_Evidence.ipynb) · [Live comparison](https://scamsentry-inspect.vercel.app/evidence)

## Rebuild the aggregate input

Use a scratch checkout of the evidence commit 01765677ea3e7a95b8983498168604cfec83090c and its Python 3.12 lockfile. From that checkout, obtain the registered CSV via **scripts/fetch_source.py**, prepare it with **scamsentry_ml.data prepare --config configs/data.yaml**, and verify **ml/artifacts/splits.json** using the repository split verifier. See the ML reproduction guide for the exact working directories and commands. [ML guide](../README.md)

Invoke the builder from your current checkout, with the scratch checkout's **ml/src** on **PYTHONPATH** and the frozen checkout as **--project-root**. Save the output to a separate path and compare it with **presentation_aggregates.json**.

~~~bash
PYTHONPATH="/path/to/frozen-checkout/ml/src" python ml/notebooks/build_presentation_aggregates.py \
  --project-root "/path/to/frozen-checkout" \
  --output "/path/to/scratch/presentation_aggregates.json"
~~~

The builder verifies the split and processed-data digests, then cross-checks labels, groups and the development confusion matrix. Its output contains histograms, correlations and threshold aggregates. Source corpus credit and licence details are in the notebook and data record. [Published numerical input](presentation_aggregates.json) · [Data record](../../docs/DATA_SOURCES.md)

## Demonstrate the training workflow

Set **RUN_TRAINING_DEMO** in the notebook when you want to run a separate C2 fit. Use a Python 3.12 CPU runtime with access to GitHub, PyPI and the registered dataset publisher. If the publisher download fails, set **TRAINING_CSV** to a runtime copy of the exact registered CSV. The SHA-256 check applies to either route. Training recreates the frozen split and uses an isolated pinned environment. The aggregate **optional_training_demo.json** records the run ID, checked hashes, development metrics, calibration scope and runtime versions. The temporary checkout and trained files are cleaned up when the cell completes.

For a short faculty demo, start with the V5 comparison table and matched confusion matrices. Use the split chart to explain which records went into training, calibration, development and the historical test. Then show the training correlation and the archived C2 confusion and OCR-like robustness figures with their original scopes. [Matched confusion figure](../../assets/evidence/ml-v5/12_v5_development_confusion.png)

## V6 research appendix

The CPU-only offline V6 appendix compares the exact C2 reference, the V5 hybrid refit and the four V6 ablation arms on the same 861 known development messages. Its checksum-verified charts and CSVs are exported under `v6/`. At this offline checkpoint, C2 served the browser. [V6 results](../../docs/ML_V6_RESULTS.md) · [V6 evidence](../../ml/artifacts/v6/v6-20270101-01/summary.json)

## V6 browser release appendix

The final section checks the exact evidence for the live `ss-web-v6-d` model by SHA-256 and compares it with C2. It exports two figures and three CSVs covering smishing-like precision–recall, top-label calibration, per-class results and a separate warning table. The notebook was run through all 14 code cells locally on CPU with two input paths and identical exported figures and tables. [Release report](../../docs/ML_V6_WEB_RELEASE.md) · [Execution receipt](../../ml/artifacts/v6/web-release-20270101/notebook-post-release.json) · [Verified revision in Colab](https://colab.research.google.com/github/DevenGaikwad/ScamSentry/blob/9927fbea8a3ecb08a837fe7a22d9589d8458ac01/ml/notebooks/ScamSentry_ML_Evidence.ipynb)
