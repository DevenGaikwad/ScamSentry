# ScamSentry V6 research protocol

This experiment compares training-data redundancy and model design on the frozen historical English short-message corpus. It uses three class labels and the existing ordinal v2 policy. The source, split and exact shipping model must match the V5 registry. The archived final test is excluded and every new export is a private research artifact.

## Design fixed before fitting

The original training revision keeps all registered training rows. The second keeps one normalized character four-shingle Jaccard medoid within each already registered homogeneous training group, breaking ties by frozen order. Selection and pairwise distances use training rows only. Neither revision imports external samples or changes labels. All held folds, calibration rows and known development rows keep their original membership and order.

Screen C2, V5 hybrid logistic regression and V5 hybrid linear SVM as references. Screen the four new recipes in the pinned config on the same stratified grouped training folds for both training revisions. The two logistic recipes vary block weight, regularization and asset budget. The two NB-ratio recipes use binary document presence and additive-one smoothing within each training fold, then fit one balanced logistic head per class. Fold each ratio into the linear coefficients for inference. Apply one scalar temperature to the resulting scores using only the separate calibration groups. This is a research extension of the log-count-ratio idea to the existing normalized TF-IDF block representation.

Choose the new recipe using the original-training out-of-fold macro F1, ordinary-to-smishing errors as tie-breaker, and stable name order. Freeze the challenger, the four factorial arms, learning curve and primary arm using training folds before loading known development examples. Compare the data revision with the same C2 recipe, compare the challenger with the same training input and estimate the interaction with shared whole-group draws. The C2 and V5 reference fits serve as reproduction controls. Train-size experiments use class-stratified complete training groups.

## Measurement and decision

Use the exact staged numeric exports for known development scoring. Check against in-memory Python probabilities and preserve ordinal v2 thresholds. Report paired macro F1 intervals, class precision and recall, warning and deferral counts, calibration, neutral perturbations and host inference measurements. Slices require at least 20 designated groups in each class to publish a slice score. Development intervals describe this known cohort and the fitted models. Retain all preregistered fits and the selected arm even when another development result scores higher.

Apply the registered V5 external gates only to a previously untouched independent cohort with cleared use, adequate support and compatible class definitions. No cohort meets those requirements in this study. Source lineage and derived-weight approval are separate from research reproducibility. Browser presentation, serving assets and published Android packages are outside this experiment.

Reproduce using the verified private source and the repository ML lockfile. The study writes its receipts, aggregates and numeric candidates under the ignored `ml/artifacts/private/v6/<run>` path.

```bash
python -m pip install -r ml/requirements-lock.txt
python scripts/fetch_source.py
PYTHONPATH=ml/src python -m scamsentry_ml.research_v6 --run v6-reproduction-01
```
