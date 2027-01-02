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

## Independent validation of the released browser model

The deployment is an owner-approved research preview. The confirmatory comparison fixes the released `ss-web-v6-d` bundle at SHA-256 `3ec693318f4f666dfb378175a3ecd8c7910eefebc94ec28f6caadee8b2fb365c` and C2 `ss-char-lr-0.1.0` at `14927b442dc9f33a35ad7086bd522b87e1110a73a6d1b2826b73ac1bf1a8a8fa`. Both use the existing text scope, calibrated parameters and `ordinal_v2` policy. The known-development evaluations and fixtures have their own receipts. [Exact web release](ML_V6_WEB_RELEASE.md)

### Intake before scoring

Obtain a previously untouched English short-message cohort with documented acquisition dates, source-level permissions, and support for ordinary, promotional or spam, and smishing-like messages. Record these classes within the acquisition frame where feasible. Have reviewers label cases without model scores, record agreement and adjudicate disputed cases before locking the cohort. Use the existing class definitions and record uncertain, missing or excluded cases with their reasons.

Freeze the eligible rows, groups, complete class support and coverage denominators, label decisions, provenance, consent or licence for this use, and approved aggregate publication before scoring. Review exact and normalized overlap, near-duplicate templates, shared campaigns, donor or collection dependence, and derivative lineage against existing data. Use authorized private lineage evidence for the sealed historical partition. Hold private content and group membership in the authorized intake location. Lock a predeclared rule for selecting one representative per independent family for exact-binomial endpoints, and report all eligible grouped rows as a separate estimate if retained.

### Decision rules and support

Apply the existing V5 external gates to the locked independent cohort. Require a paired macro-F1 gain of at least 2 percentage points with a positive two-sided 95% whole-group interval lower limit. Require smishing-like recall of at least 90% with a 95% lower limit of at least 85%. The ordinary automatic-higher warning point ceiling is 1%. The one-sided 95% group-event upper limit is 2%, and the one-sided 95% upper limit on the paired ordinary row warning increase is 0.5 percentage points. Sample the same whole groups for both models, use seed 42, draw 10,000 valid resamples, and report discarded draws. Quantify rank, calibration, warning and abstention endpoints separately from class decisions. [Registered limits](../ml/configs/reliability_v5.json) · [Warning methods](ML_V5_PROTOCOL.md)

For the confirmatory review, secondary paired limits are a one-sided 95% lower difference of −2 percentage points for smishing-like argmax precision and −5 points for selective coverage, and a one-sided 95% upper difference of +0.02 for multiclass log loss. These tolerances constrain false-positive burden, deferral and calibration respectively. Treat undefined, underpowered or out-of-scope endpoints as unmeasured. Recheck the existing worker, asset, privacy and browser workflow gates for the exact bundle. Record the same-host runtime comparison separately from classification.

Use the existing planning simulations to set actual enrollment after checking class mix, cluster structure, rare warnings and discordance using blinded design information. As examples, the earlier planning considered 102 positive groups at 93% assumed recall, about 196 promotional groups for 5-point recall precision, and about 1,484 ordinary groups for a paired warning scenario with 0.6% discordance. These assumptions require a joint enrollment and endpoint check for any real cohort. A study can proceed after the intake record and cohort are frozen. [Support planning](../ml/artifacts/v6/v6-20270101-01/prospective-planning.json)

### Post-release source check · 2 January 2027

The follow-up searched scholarly full text and dataset catalogs for independently collected English SMS, three-way labels, contemporary collection dates and usable provenance. The earlier source review recorded 15 source decisions. The additional leads below supplied zero admissible records or groups.

| Lead | Disposition |
| --- | --- |
| December 2026 SLM robustness study, arXiv 2612.15995 | Binary cohort combines positive SmishTank messages and benign Mishra–Soni messages from the existing source family. Useful as a robustness reference. [Primary study](https://arxiv.org/abs/2612.15995) |
| Super SMS in *Johnny Still Receives Spam SMS*, arXiv 2609.01171 | Pooled benign/spam labels and shared UCI/SpamHunter lineage leave the required English three-class cohort unverified. [Primary study](https://arxiv.org/abs/2609.01171) |
| BangalaBarta | Bangla SMS is outside the English release scope. [Catalog entry](https://datasetcatalog.nlm.nih.gov/dataset?q=0001984671) |
| Scam Shield SMS | Mixed SMS, chats, email and authored examples, with Mishra–Soni ancestry. A separately documented, disjoint SMS subset would need its own intake review. [Dataset card](https://huggingface.co/datasets/rasheq/scam-shield-sms) |

Independent efficacy and the ordinary warning gates remain open. Completing them requires a lawfully usable, adjudicated and lineage-clear English cohort with the frozen three labels and adequate group support. [Original source decisions](../ml/artifacts/v6/v6-20270101-01/source_review.json)
