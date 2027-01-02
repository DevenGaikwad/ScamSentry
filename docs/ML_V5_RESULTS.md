# ScamSentry offline model reliability study

This report records the earlier V5 checkpoint, when C2 served both platforms. [Current browser release](ML_V6_WEB_RELEASE.md)

The 9 December 2026 experiment completed **28 model fits** on the frozen ss-group-v1 partitions. The 10 December diagnostics used the saved estimators. The live browser and Android app serve **ss-char-lr-0.1.0**. Their manifests bind the classifier by ID and SHA-256, so new weights require a change to protected client assets. Production adoption is held. [Protocol](ML_V5_PROTOCOL.md) · [Fit evidence](../ml/artifacts/v5/reliability_20261209_01/summary.json) · [Diagnostics](../ml/artifacts/v5/reliability_20261209_01/diagnostics.json)

## Population and training

| Role | Messages | Designated groups | Ordinary / promotional / smishing-like |
| --- | ---: | ---: | --- |
| Train, including three grouped cross-validation folds | 3,444 | 3,244 | 2,901 / 244 / 299 |
| Temperature calibration | 574 | 541 | 484 / 40 / 50 |
| Known development, matched across models | 861 | 813 | 725 / 61 / 75 |
| Archived historical test, reserved | 861 | 813 | 724 / 62 / 75 |

The publisher download returned HTTP 403. The recovered CSV matched the previously registered SHA-256 byte for byte. All admitted records matched their frozen identities. There were zero exact normalized minimized-text overlaps across the three accessed roles. Designated group isolation does not establish independence of real campaigns. The external cohort has zero qualified additions. Candidate weights, vocabularies and per-record outputs stay private. [Source review](../ml/manifests/reliability_v5_sources.json)

The study ran 15 sparse fold fits, three CNN fold fits, seven sparse refits including the half-training and distilled ablations, and three CNN refits. Scalar temperatures were fit on the separate calibration groups. The character/word linear SVM led training-fold cross-validation at **89.34% pooled macro F1** and **84.28% smishing-like recall**, versus **86.67%** and **79.93%** for the C2 control. It supplied group-disjoint out-of-fold soft scores for the distilled student. The from-scratch CNN used a training-only alphabet, 12 epochs under the registered fold rule and three seeds. The pretrained-encoder track needs an exact weight and tokenizer rights and lineage review and a prespecified protocol. [Configuration](../ml/configs/reliability_v5.json)

## Known development results

| Model | Macro F1 | Accuracy | Smishing precision | Smishing recall | Smishing TP / FP / FN / TN |
| --- | ---: | ---: | ---: | ---: | --- |
| Shipped C2 reference | 90.00% | 97.10% | 88.31% | 90.67% | 68 / 9 / 7 / 777 |
| C2 refit on original train | 90.00% | 97.10% | 88.31% | 90.67% | 68 / 9 / 7 / 777 |
| Wider character logistic regression | 90.20% | 96.98% | 89.19% | 88.00% | 66 / 8 / 9 / 778 |
| Character linear SVM | 89.57% | 96.63% | 92.54% | 82.67% | 62 / 5 / 13 / 781 |
| Character/word logistic regression | **91.87%** | **97.56%** | 90.67% | 90.67% | 68 / 7 / 7 / 779 |
| Character/word linear SVM, training-fold leader | 90.42% | 96.98% | 92.86% | 86.67% | 65 / 5 / 10 / 781 |
| C2 on one grouped half of train | 88.42% | 96.40% | 87.67% | 85.33% | 64 / 9 / 11 / 777 |
| Distilled character logistic student | 79.31% | 89.43% | 76.67% | 92.00% | 69 / 21 / 6 / 765 |
| Character CNN, seed 42 | 86.81% | 96.28% | 81.71% | 89.33% | 67 / 15 / 8 / 771 |
| Character CNN, seed 73 | 84.71% | 95.59% | 81.25% | 86.67% | 65 / 15 / 10 / 771 |
| Character CNN, seed 101 | 87.87% | 96.17% | 89.71% | 81.33% | 61 / 7 / 14 / 779 |

The paired 4,000-replicate group-bootstrap 95% interval for hybrid logistic regression's **+1.87 percentage-point** macro-F1 difference was **−0.38 to +4.47 points**. Six formerly wrong cases became correct and two formerly correct cases became wrong. Smishing-like gains and losses were one each. The training-fold leader's difference was **+0.42 points**, with a **−2.44 to +3.44 point** interval. The top development score is descriptive. The C2 half-training result is a single grouped split and the CNN scores show seed variability. [Full per-class metrics and paired counts](../ml/artifacts/v5/reliability_20261209_01/summary.json)

| Model | Smishing AP | Log loss | Multiclass Brier | ECE, 10 bins | Format size | Python warm p50 / p95 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Shipped C2 | 0.9605 | 0.0925 | 0.0470 | 0.0132 | 2.37 MB JSON | 0.364 / 1.036 ms |
| Hybrid logistic regression | 0.9644 | 0.0832 | 0.0413 | 0.0064 | 4.98 MB JSON | 0.558 / 1.522 ms |
| Hybrid linear SVM | 0.9670 | 0.0857 | 0.0443 | 0.0103 | 4.78 MB JSON | 0.527 / 1.522 ms |
| CNN, seed 42 | 0.9513 | 0.1098 | 0.0544 | 0.0124 | 58.1 kB arrays | 1.016 / 1.428 ms |

Timings cover 861 single-message predictions per model on one x86-64 Python CPU host using two configured threads. Sparse prediction used the reloaded numerical bundles. CNN timing included tokenization and forward passes on the reloaded arrays. Browser and physical-phone latency require separate measurements.

## Policy and risk

| Model | Automatic higher among 75 smishing-like | Automatic higher among 725 ordinary | Accepted higher/lower | Deferred checking/unable |
| --- | ---: | ---: | ---: | ---: |
| Shipped C2 | 61 | 3 | 757 | 104 |
| Hybrid logistic regression | 61 | 3 | 760 | 101 |
| Hybrid linear SVM | 56 | 1 | 758 | 103 |
| Distilled student | 63 | 8 | 668 | 193 |

The product policy uses the frozen thresholds and includes rule and quality logic. Hybrid logistic regression's model-only reduction from nine to seven false positives yielded the same three ordinary automatic warnings. The student recovered one model-only smishing-like case and increased false positives from nine to 21. The no-model reference produced one rule-led higher result and 860 unable results. The neural experiments assessed model scores because a neural score does not supply the protected character-feature support field. [Three-by-four policy tables](../ml/artifacts/v5/reliability_20261209_01/summary.json)

At an illustrative 1% smishing-like prior with 90% ordinary and 10% promotional negatives, development policy rates imply about 81 automatic true warnings, 53 false warnings and 19 positives without an automatic warning per 10,000 messages for the shipped model. Hybrid logistic regression yields about 81, 69 and 19, respectively. These are fixed-mixture calculations from historical conditional rates. The length analysis withheld two slices with fewer than 20 designated groups in at least one class. Four benign formatting fixtures yielded a maximum probability change of zero for each of the three compared sparse models. Earlier serious robustness observations are archived separately. [Diagnostics and calibration bins](../ml/artifacts/v5/reliability_20261209_01/diagnostics.json) · [Historical robustness](EVALUATION_RESULTS.md)

## Evidence gates

| Gate | Disposition |
| --- | --- |
| Reproducible offline fit and reference export | All sparse development probabilities agreed across estimator and serialized references within 1e−9. CNN arrays passed repeat inference with fixed inputs. |
| Fresh independent improvement, recall and false warnings | Unmeasured. The study has zero eligible new independent groups and its registered gates need independent examples. |
| New geography, language, OCR or current-campaign coverage | Unmeasured. The source lacks the necessary acquisition and adjudication metadata. |
| New-model package and production adoption | Held under the frontend freeze. The existing browser and Android manifests specify the live model. |
| Physical-phone confirmation | Open. Published APK integrity and prior emulator tests cover distinct checks. |

For the separate endpoint of at least one warning in a group, 149 independent all-clear groups are the first zero-event sample with a one-sided exact 95% upper bound below 2%. At a hypothetical 1% group warning rate, even 400 groups give about 43% probability of passing that upper bound. A future paired study needs a prespecified sampling design and independent acquisition. [Group-level sensitivity](../ml/artifacts/v5/reliability_20261209_01/diagnostics.json)

Reproduce with a verified private copy of the registered CSV, the locked environment and a new run name. For a faculty demonstration, analyze a benign message through the published worker, then compare the historical benchmark, grouped training selection, known development scores and policy denominators in the notebook. [Reproduction commands](../ml/README.md) · [Notebook](../ml/notebooks/ScamSentry_ML_Evidence.ipynb) · [Release evidence](V4_ACCEPTANCE.md)
