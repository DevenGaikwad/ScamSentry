# V5 promotion verification · 10 December 2026

This record captures the pre-publication deployment verification. The subsequent public evidence update presents the same V5 study results and the C2 comparison. [Live Evidence](https://scamsentry-inspect.vercel.app/evidence) · [README comparison](../README.md#latest-v5-head-to-head-comparison)

**ScamSentry production continues to serve ss-char-lr-0.1.0.** The review permits the existing V5 aggregate publication and private research replay. The hybrid's learned bundle needs a public distribution decision, and an independent three-class cohort has yet to qualify. The development metrics and runtime checks below support research and integration readiness within their measured scope. [V5 results](ML_V5_RESULTS.md) · [Registered source decisions](../ml/manifests/reliability_v5_sources.json)

## Exact model replay

The replay loaded the registered source through the frozen V5 verifier, checked grouped partition separation and reproduced the development result from the exact 2,369,544-byte C2 reference and 4,981,570-byte hybrid export. It scored the **861 known development records in 813 groups** with each model. No new fit or archived final-test scoring was performed. A separate run of the standard-library verification in the promotion prompt reconciled the published confusion arithmetic directly from the aggregate JSON. [Protocol](ML_V5_PROTOCOL.md) · [Published aggregate input](../ml/artifacts/v5/reliability_20261209_01/summary.json) · [Replay receipt](../assets/evidence/ml-v5/PROMOTION_REPLAY.json)

| Matched development measurement | Shipped C2 | Hybrid logistic regression |
| --- | ---: | ---: |
| Macro F1 | 90.0011% | 91.8746% |
| Accuracy | 97.0964% | 97.5610% |
| Smishing-like TP / FP / FN / TN | 68 / 9 / 7 / 777 | 68 / 7 / 7 / 779 |
| Ordinary-to-smishing argmax | 2 / 725 | 3 / 725 |
| Ordinal v2 automatic higher, smishing-like | 61 / 75 | 61 / 75 |
| Ordinal v2 automatic higher, ordinary | 3 / 725 | 3 / 725 |
| Ordinal v2 automatic higher, all actual negatives | 4 / 786 | 5 / 786 |

The run reproduced the stored **+1.8736 percentage-point** macro-F1 difference and **−0.3762 to +4.4679 percentage-point** paired 95% interval from 4,000 valid whole-group bootstrap draws with seed 42. The comparison recovered six errors and introduced two. Within smishing-like messages, one prior miss was recovered and one new miss appeared. The fixed warning policy preserved the ordinary and smishing-like automatic higher counts. The extra automatic warning came from the promotional-or-spam class. [Comparative diagnostics](../ml/artifacts/v5/reliability_20261209_01/diagnostics.json)

The proposed external gate requires a gain of at least 2.0 percentage points and an interval lower bound above zero on a frozen, independent test. This development result has an interval spanning zero and a point gain below 2.0 percentage points. The external gate remains unmeasured. The existing planning estimate of 149 independent ordinary groups assumes zero observed groups with a warning and gives a one-sided 95% group-event upper bound below 2%. That example does not supply sample size for a clustered, three-class paired efficacy study. [Registered thresholds](../ml/configs/reliability_v5.json) · [Sample planning and base-rate output](../ml/artifacts/v5/reliability_20261209_01/diagnostics.json)

## Source review

The publisher identifies the registered historical source and its public licence. Its description includes text derived from material found on the Internet. The prior purpose-specific source decision therefore remains the controlling record for this exact V5 export. It admits private research on the hash-checked source and public aggregate output. An admissible independent test needs compatible labels, independent source and message families, group support, and a documented eligible use. [Mishra–Soni Version 1](https://data.mendeley.com/datasets/f45bkkt8pr/1) · [Source registry](../ml/manifests/reliability_v5_sources.json)

The following follow-up reviews used publisher descriptions and attribution only. They yielded **zero newly admitted training records and zero independent evaluation groups**. All five are metadata-only for this review and provide no basis for distributing the V5 hybrid weights.

| Candidate | Scope or provenance finding | Independent three-class disposition | Source |
| --- | --- | --- | --- |
| PayBrake dataset V1 | The attribution includes the registered Mishra–Soni source. Its combined split cannot be treated as independent. A source-specific review would be required for any other upstream portion. | Excluded for this study | [Attribution, pinned revision](https://huggingface.co/datasets/davidbaofu/paybrake-dataset-v1/blob/b6e8302/ATTRIBUTION.md) |
| Scam Shield SMS | The published mixture includes Mishra–Soni, public reports and email. The reviewed card does not establish an eligible, grouped English SMS population for all three project labels. | Excluded for this study | [Dataset card](https://huggingface.co/datasets/rasheq/scam-shield-sms) |
| Multiclass NLP dataset, Zenodo v1 | The publisher describes 624 English email or SMS-like messages with six labels. The declared ontology lacks a separate promotional comparison class. | Excluded for scope | [Publisher record](https://zenodo.org/records/15235123) |
| Turkish three-class SMS, Zenodo v1.0 | Three classes with a different language scope. The publisher restricts file access. | Excluded for scope and access | [Publisher record](https://zenodo.org/records/23374309) |
| Scam-Ham India | Binary ham/spam annotation. Related publisher metadata describes a blend including synthetic material. The verified source record does not provide a registered, independently grouped three-class cohort. | Excluded for label and lineage | [Dataset repository](https://huggingface.co/datasets/anmolshrivastav/scam-ham-india/tree/09afd47) · [Related dataset description](https://huggingface.co/datasets/carnageiron/scam-ham-india) |

## Runtime and serving verification

The browser research loader now validates schema, class order, feature definitions, vocabulary and IDF alignment, numeric parameters and policy before scoring. It retains its own parameter snapshot. The Kotlin research loader now requires actual numeric and Boolean values in the checked fields and rejects missing or invalid parameters and trailing data. In both languages the production model selection still resolves to schema 1. The Kotlin tests and browser tests exercise the research constructors with fictional model fixtures. [TypeScript scorer](../web/src/core/research-blocks.ts) · [Kotlin scorer](../android/core-analysis/src/main/kotlin/in/deven/scamsentry/core/ResearchBlockModel.kt)

Python, TypeScript on Node and Kotlin on the JVM scored the same 861 development records and eight neutral fixtures for each exact bundle. The local comparison found zero differences in normalized input, active feature counts and argmax for either model. For the hybrid, maximum absolute probability error was **1.610 × 10⁻¹⁵** in TypeScript and **1.555 × 10⁻¹⁵** in Kotlin. Largest absolute block-norm difference was **2.274 × 10⁻¹³** across both. Python separately reproduced the historical ordinal v2 policy counts. These results validate the research scorer, with policy parity for the hybrid limited to the registered Python path. [Aggregate runtime receipt](../assets/evidence/ml-v5/PROMOTION_REPLAY.json)

| Host warm single-record timing over the same 861 inputs | C2 p50 / p95 / p99 ms | Hybrid p50 / p95 / p99 ms |
| --- | ---: | ---: |
| Python 3.12 | 0.362 / 1.627 / 3.045 | 0.482 / 1.779 / 3.233 |
| TypeScript on Node 24 | 0.168 / 0.803 / 1.770 | 0.269 / 1.003 / 2.246 |
| Kotlin 2.4.21 on JDK 21 | 0.457 / 2.873 / 6.674 | 0.613 / 3.323 / 9.050 |

These are single-process diagnostic measurements on an AMD EPYC 7763 host. They include scorer work and use the respective local runner interfaces. They do not measure browser-worker end-to-end response, phone latency, energy or resource budgets for adopting the hybrid. The machine receipt records the first neutral score and load measurements separately. [Runtime receipt](../assets/evidence/ml-v5/PROMOTION_REPLAY.json)

| Surface or check | Verified outcome |
| --- | --- |
| Website | The normal alias resolved to READY deployment dpl_2JiT261gaKJEote3xTvuHtxnkCDx. All 27 publicly served files and archived headers matched the rebuilt static output. All five legacy redirect and missing-path checks matched. An interactive browser visit analyzed the fictional class reminder and displayed “Lower observed risk” with ss-char-lr-0.1.0 and ordinal_v2 in the technical details. |
| Android | The three immutable TEST-signed 0.3.0-preview downloads matched their published sizes and SHA-256. Each APK's embedded model matched the C2 digest. Ten Kotlin core unit tests passed on the host JVM. The historical merged emulator workflow passed. |
| Notebook | All 11 code cells ran on a clean public aggregate CPU IPython path. The 14 PNGs and nine CSVs matched the earlier local receipt byte for byte. Current and pinned Colab URLs returned HTTP 200. The notebook blob still matches the earlier hosted execution; this replay ran locally. |
| Browser source checks | Type checking, lint, 89 unit tests and the frozen static asset build passed. Twelve targeted desktop and mobile Chromium tests passed, including cancel, asset retry, privacy preferences, navigation and responsive layout. Full and production npm audits reported zero advisories. Web and native contrast checks passed. A fresh local Chromium context loaded the exact C2 bytes, recorded eight same-origin GETs and completed its second analysis offline with no further requests. |
| Active release and recovery | GitHub documentation and research scorer checks advance through their own review. The serving asset and aliases retain the verified release. The current deployment is the verified serving target. The historically recorded recovery deployment dpl_DPMbrs8DMDG7nni1AKRZNSRsaQCV was READY on readback. |

[Live site](https://scamsentry-inspect.vercel.app/) · [Android preview](https://github.com/DevenGaikwad/ScamSentry/releases/tag/v0.3.0-preview) · [Executed Colab source](https://colab.research.google.com/github/DevenGaikwad/ScamSentry/blob/b9fd3fe9dbc9cd31e7cd07b0bfe211b2c414653a/ml/notebooks/ScamSentry_ML_Evidence.ipynb) · [Historical merged workflow](https://github.com/DevenGaikwad/ScamSentry/actions/runs/48469849392)

## Acceptance disposition

| Prompt cases | Verification |
| --- | --- |
| A01–A05 | Read the original purpose ledger and five additional records. Verified input and split digests, class support and group disjointness for the known study. Reconciled the serving asset, evaluated artifacts and report digests. Data-revision and future-cohort acceptance remain conditional on admissible input. |
| A06–A10 | Scored both classifiers from a single verified ordered cohort in the same replay. Reproduced the published paired group interval, all confusion counts and both ordinal policy matrices. The paired bootstrap suite includes a missing-class resample fixture. The project has no incoming independent predictions to align. |
| A11–A15 | Verified scalar and parameter validation, score shape, Unicode normalization and numerical parity on the two original float64 bundles. The hybrid was evaluated with its registered Python policy. No quantized export or candidate production asset was evaluated. |
| A16–A20 | Verified the exact retained product bytes, local offline inference and published APKs. The existing browser suite covers worker cancellation and corrupt-asset recovery. The follow-up modifies research scorers and evidence files. Its static build supplies an exact design and content identity check. |
| A21–A25 | Reexecuted the public notebook, checked stable URLs, passed registry audit, verified live alias and predecessor readiness, and reconciled current fact links. No rollback operation was required by the held release. |
| A26–A28 | Measured CPU host timings, checked archived emulator evidence and reconciled class counts and plotting outputs. A new phone measurement and any physically exercised production candidate require an eligible later artifact. |

For a public replay, open the pinned notebook above in CPU mode with the optional training demonstration disabled. For source checks run the normal Python, browser and Android test commands from the source tree. Reproducing the restricted evaluation requires the original authorized inputs, exact bundle digests, and the frozen source and grouping checks before scoring. The retained scientific and distribution decisions follow the eligibility rules in the [registered protocol](ML_V5_PROTOCOL.md).
