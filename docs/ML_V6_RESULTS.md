# V6 grouped reliability research · 1 January 2027

**Decision. Retain the serving C2 model, `ss-char-lr-0.1.0`.** The locked V6 word-weighted hybrid with one representative per training group scored **92.62% macro F1** versus **90.00%** for the exact C2 serving bundle. The paired gain was **+2.62 percentage points** on 861 previously studied development messages in 813 designated groups, with a 95% whole-group interval of **+0.34 to +5.36 points**. This is research evidence. Production qualification requires an independent cohort, approval to distribute the derived bundle and a compatible serving path. [Protocol](ML_V6_RESEARCH_PROTOCOL.md) · [Verified aggregates](../ml/artifacts/v6/v6-20270101-01/summary.json)

## Matched development comparison

| Model | Macro F1 | Accuracy | Smishing-like precision | Smishing-like recall | Ordinary higher warnings / 725 | Ordinary or promotional higher warnings / 786 | Smishing-like higher warnings / 75 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shipped C2 · exact bundle | 90.00% | 97.10% | 88.31% | 90.67% | 3 | 4 | 61 |
| V5 hybrid · archived aggregate | 91.87% | 97.56% | 90.67% | 90.67% | 3 | 5 | 61 |
| V5 hybrid · V6 refit | 92.14% | 97.68% | 90.79% | 92.00% | 3 | 5 | 61 |
| V6 A · baseline training and C2 refit | 89.75% | 96.98% | 88.31% | 90.67% | 3 | 4 | 61 |
| V6 B · one representative per group and C2 refit | 89.86% | 96.98% | 88.31% | 90.67% | 3 | 5 | 61 |
| V6 C · baseline training and word-weighted hybrid | 92.62% | 97.79% | 90.91% | 93.33% | 3 | 5 | 63 |
| V6 D · one representative per group and word-weighted hybrid | 92.62% | 97.79% | 90.91% | 93.33% | 4 | 6 | 63 |

The V5 archived row is the original published study on this known cohort. V6 reproduced the shipped C2 model's exact bytes, confusion matrix and policy counts. The new C2 and V5 hybrid refits differed slightly from the older recorded fit outcomes. The earlier exact private V5 hybrid was unavailable for direct paired replay in this run. Against the **new** V5 hybrid refit, arm D's paired delta was +0.48 points with an interval of −0.76 to +2.02 points. That comparison remains inconclusive. The historical C2 held-out results stay attached to the archived serving artifact and split. V6 left that test sealed. [Original V5 comparison](ML_V5_RESULTS.md) · [Archived C2 benchmark](EVALUATION_RESULTS.md)

| True class | Support | C2 precision | C2 recall | C2 F1 | V6 D precision | V6 D recall | V6 D F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ordinary | 725 | 99.04% | 99.31% | 99.17% | 99.17% | 99.45% | 99.31% |
| promotional-or-spam | 61 | 84.21% | 78.69% | 81.36% | 89.47% | 83.61% | 86.44% |
| smishing-like | 75 | 88.31% | 90.67% | 89.47% | 90.91% | 93.33% | 92.11% |

Arm D recovered 8 C2 classifier errors and introduced 2 on these records. Its fixed-policy higher warnings increased from 4 to 6 among the 786 ordinary or promotional records. The ordinary subset went from 3 to 4 and the smishing-like subset from 61 to 63. Deferrals went from 104 to 98. Arm C and arm D had the same confusion matrix. Arm C issued one fewer ordinary higher warning, while D had a smaller asset and lower ECE in this run. The preregistered training-fold rule selected D before opening development.

Class ranking and calibration moved together on most measured endpoints. C2 → D smishing-like average precision was 0.9605 → 0.9645, log loss was 0.0925 → 0.0836, multiclass Brier sum was 0.0470 → 0.0393, and ECE in 10 equal-width confidence bins was 0.0132 → 0.0068. The aggregate stores all confusion counts, one-vs-rest metrics, reliability bins, PR curves and scope-limited slices. [Machine-readable comparison](../ml/artifacts/v6/v6-20270101-01/summary.json)

## Controlled data experiment

| Contrast | Macro-F1 change in points | 95% whole-group interval in points |
| --- | ---: | ---: |
| Data only · B − A | +0.11 | −0.73 to +1.02 |
| Model only · C − A | +2.87 | +0.54 to +5.68 |
| Joint · D − A | +2.87 | +0.54 to +5.68 |
| Data with challenger · D − C | +0.00 | +0.00 to +0.00 |
| Challenger with representative data · D − B | +2.76 | +0.31 to +5.64 |
| Interaction · (D − C) − (B − A) | −0.11 | −1.02 to +0.73 |

The original training set used 3,444 rows and 3,244 designated groups. The medoid variant used 3,244 rows and retained all groups, removing 38 ordinary, 24 promotional and 138 smishing-like sibling rows. It left 2,863 ordinary, 220 promotional and 161 smishing-like training groups. Exact normalized minimized texts had zero cross-role overlaps across train, calibration and known development. Group heuristics and source lineage limit stronger independence claims. The data-only contrast was inconclusive. The word-weighted model accounts for the measured classification gain over the refitted C2 recipe.

Training-group out-of-fold macro F1 for the selected D recipe rose across the 50%, 75% and 100% group fractions from 86.19% to 87.25% to 89.14%. This within-corpus diagnostic supports testing more independent groups as they become available. No reviewed external corpus was admitted for this run. Grouped out-of-fold review flags are leads for human label checks. Registered labels remained fixed. [Train-only selection](../ml/artifacts/v6/v6-20270101-01/selection_before_development.json) · [Source decisions](../ml/artifacts/v6/v6-20270101-01/source_review.json)

## Runtime and promotion

Arm D's JSON was 4,080,072 bytes, 72.2% larger than C2. The local gzip estimates were 625,630 and 1,002,836 bytes. On the study host the exact shipping and staged candidate exports had warm Python p95 scores of 1.44 ms and 2.19 ms per message. These measurements are host observations. The existing TypeScript research scorer matched Python on 869 cases per asset with zero class, feature-count or policy differences. The production schema-1 loader rejected both schema-2 candidates as designed. The serving test exercised the exact C2 model through the certificate-valid production browser origin. [Node parity](../ml/artifacts/v6/v6-20270101-01/node-parity.json) · [Deployment runbook](WEB_DEPLOYMENT.md)

Release remains held because there is no eligible independent English three-class evaluation cohort, derived-weight distribution is pending and the candidate needs a separately reviewed serving adapter. The live frontend describes the preserved V5 study. The V6 documentation and notebook retain their own labels and study cohort. The existing claims of local processing and limited research scope apply.

Prospective sample planning suggests about 1,162 independent groups in one illustrative macro-F1 scenario, with 1,484 ordinary groups for a separate paired warning scenario with 0.6% discordance. These are planning scenarios. Design final enrollment for class support, case mix, exact false-warning bounds and within-group dependence before unblinding. [Planning assumptions](../ml/artifacts/v6/v6-20270101-01/prospective-planning.json)
