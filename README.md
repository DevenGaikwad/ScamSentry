# ScamSentry

**A second look. Before you act.**

ScamSentry is an academic research preview for inspecting suspicious messages and links. It presents text observations, lexical URL evidence, and a calibrated local classifier for historical English short messages. Use trusted contact details to verify consequential requests before acting.

[Open the browser app](https://scamsentry-inspect.vercel.app/) · [Download the Android research preview](https://github.com/DevenGaikwad/ScamSentry/releases/tag/v0.3.0-preview) · [Evidence and limits](docs/MODEL_CARD.md)

## Two ways to inspect

| | Browser 0.4.0 | Android 0.3.0-preview |
| --- | --- | --- |
| Start | Paste or type a message or link | Type, paste, share text, or review text from a selected screenshot |
| Processing | Local Web Worker after app and model assets load | On-device Kotlin analysis and bundled Latin OCR |
| Model | V6 hybrid, `ss-web-v6-d` | C2, `ss-char-lr-0.1.0` |
| Presentation | Light/dark palettes, readable headline, right-angle pipeline, pointer brackets, and optional page motion | Native Compose, shared palettes and mark, optional pipeline motion, phone and wider-window layouts |
| Retention | Draft and result stay in memory. Browser theme and motion preferences can persist. | History starts off. When enabled, save up to 200 redacted summaries by choice. |
| Output | Review and download a redacted report | Review and share a redacted report |

Choose a compatible **arm64-v8a**, **x86_64**, or **universal** APK from the Android release. It requires Android 8 / API 26 or newer and uses a disposable TEST signing identity. Check the published SHA-256 sums and signing compatibility before installing.

Android blocks in-place updates from the previous preview because the two releases use different test certificates. Preserve any local summaries you need before replacing an earlier installation.

## Current screens

### Browser 0.4.0

![ScamSentry 0.4.0 browser home with spaced headline and right-angle pipeline](assets/evidence/v4/browser-home-light.png)

<table>
  <tr>
    <th>Desktop · dark theme</th>
    <th>Phone-size browser</th>
  </tr>
  <tr>
    <td><a href="assets/evidence/v4/browser-home-dark.png"><img width="560" alt="ScamSentry desktop homepage in dark mode with right-angle pipeline" src="assets/evidence/v4/browser-home-dark.png"></a></td>
    <td><a href="assets/evidence/v4/browser-home-mobile.png"><img width="175" alt="ScamSentry light homepage on a phone-size viewport with the headline reflowed" src="assets/evidence/v4/browser-home-mobile.png"></a></td>
  </tr>
</table>

<details>
<summary>Analysis result and model Evidence page</summary>

**Local analysis of a fictional message**

![ScamSentry local-analysis screen showing the higher-risk result and its supporting observations](assets/evidence/v4/browser-analysis-result.png)

**Archived V5 model comparison**

![ScamSentry Evidence page showing the 91.87% hybrid macro F1 headline and the C2 head-to-head comparison table](assets/evidence/ml-v5/browser-v5-evidence.jpg)

[Open the live Evidence page](https://scamsentry-inspect.vercel.app/evidence)

</details>

[Motion recording](https://github.com/DevenGaikwad/ScamSentry/releases/download/v0.3.0-preview/ScamSentry_Editorial_Motion.webm) · [Home and analyzer capture provenance](assets/evidence/v4/README_BROWSER_CAPTURES.json) · [Evidence release notes](docs/WEB_DEPLOYMENT.md)

### Android 0.3.0-preview

<p>
  <img width="250" alt="Native Android analysis screen on API 35 emulator" src="https://github.com/DevenGaikwad/ScamSentry/releases/download/v0.3.0-preview/native_minified_analyze_home.png">
  <img width="250" alt="Native Android screenshot OCR review on API 35 emulator" src="https://github.com/DevenGaikwad/ScamSentry/releases/download/v0.3.0-preview/native_minified_ocr_review.png">
  <img width="250" alt="Native Android dark editor appearance on API 35 emulator" src="https://github.com/DevenGaikwad/ScamSentry/releases/download/v0.3.0-preview/native_03_dark_editor.png">
</p>

The home and OCR captures show the release-like emulator build. The dark editor capture comes from debug instrumentation on the same source.

## Model evidence

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/DevenGaikwad/ScamSentry/blob/main/ml/notebooks/ScamSentry_ML_Evidence.ipynb)

[Live model evidence](https://scamsentry-inspect.vercel.app/evidence) · [View the notebook on GitHub](ml/notebooks/ScamSentry_ML_Evidence.ipynb) · [Run and reproduction notes](ml/notebooks/README.md)

### V6 browser research preview

The browser serves the minimized V6 hybrid `ss-web-v6-d`. These scores compare its exact released bytes with C2 on the same **861 known development messages in 813 groups**.

| Metric | C2 | V6 browser |
| --- | ---: | ---: |
| Macro F1 | 90.00% | 92.62% |
| Accuracy | 97.10% | 97.79% |
| Smishing-like precision | 88.31% | 90.91% |
| Smishing-like recall | 90.67% | 93.33% |

The paired macro-F1 gain was **+2.62 percentage points** (95% group-bootstrap interval **+0.35 to +5.33**). Under `ordinal_v2`, automatic higher warnings went from **61 to 63** among 75 smishing-like messages and from **4 to 6** among 786 ordinary or promotional messages. Site analysis remains local. Independent evaluation is pending. [V6 release and provenance](docs/ML_V6_WEB_RELEASE.md) · [Live Evidence](https://scamsentry-inspect.vercel.app/evidence)

### V6 grouped reliability research

The private V6 arm D used the same development cohort and reached **92.62% macro F1** and **97.79% accuracy**. Its paired gain over C2 was **+2.62 percentage points** (95% whole-group interval **+0.34 to +5.36 points**). The comparison with a V5 hybrid refit was inconclusive. Arm D's results document the original study. [V6 study results](docs/ML_V6_RESULTS.md) · [Study protocol](docs/ML_V6_RESEARCH_PROTOCOL.md) · [Dataset decisions](ml/artifacts/v6/v6-20270101-01/source_review.json)

### Archived V5 head-to-head comparison

<!-- v5-comparison:start -->

Both columns use the same **861 known development messages across 813 groups**.

| Metric | C2 baseline | Hybrid logistic regression |
| --- | ---: | ---: |
| Macro F1 | 90.00% | 91.87% |
| Accuracy | 97.10% | 97.56% |
| Smishing-like precision | 88.31% | 90.67% |
| Smishing-like recall | 90.67% | 90.67% |
| Smishing-like true positives | 68 | 68 |
| Smishing-like false positives | 9 | 7 |
| Smishing-like false negatives | 7 | 7 |
| Smishing-like true negatives | 777 | 779 |

Paired macro-F1 gain **+1.87 percentage points** (95% group-bootstrap interval **−0.38 to +4.47 percentage points**, 4,000 draws). The interval includes zero. At the V5 checkpoint the browser served **ss-char-lr-0.1.0**. The hybrid was the research candidate.

Automatic higher warnings among 786 ordinary or promotional messages went from **4 to 5** under ordinal v2. The table's confusion counts describe model predictions.

<!-- v5-comparison:end -->

[V5 results and aggregate provenance](docs/ML_V5_RESULTS.md) · [Promotion verification](docs/ML_V5_PROMOTION_CHECK.md)

#### V5 development figures

The left selection panel uses training-fold scores. The paired intervals and confusion matrices use the matched known development split of 861 messages in 813 groups. In each confusion matrix, rows are true classes and columns are predicted classes.

![Matched V5 model selection and paired development intervals](assets/evidence/ml-v5/11_v5_selection_and_intervals.png)

![Two V5 development confusion matrices for C2 and hybrid logistic regression, showing counts and row percentages](assets/evidence/ml-v5/12_v5_development_confusion.png)

[V5 precision–recall and calibration](assets/evidence/ml-v5/13_v5_development_calibration.png) · [V5 warning policy counts](assets/evidence/ml-v5/14_v5_policy_counts.png) · [Figure provenance](assets/evidence/ml-v5/FIGURE_PROVENANCE.json)

### Archived C2 held-out benchmark

The Android preview uses **ss-char-lr-0.1.0**, the former browser estimator. The frozen C2 historical test had 861 records across 813 groups. Macro F1 was **90.38%**, accuracy **96.98%**, and smishing-like recall **65 / 75**. These figures describe the historical evaluation.

**Historical confusion matrix** · True classes are rows. The second panel shows percentages within each true class.

![Archived historical confusion matrix with counts and percentages for 861 records](assets/evidence/ml-notebook/04_historical_confusion.png)

**Training feature correlation** · Spearman rank correlations between six numeric features from 3,444 training messages.

![Spearman correlation heatmap for length, token, punctuation and masked-token features from the frozen training split](assets/evidence/ml-notebook/03_training_feature_correlation.png)

[Robustness chart](assets/evidence/ml-notebook/08_historical_robustness.png) · [Figure provenance](assets/evidence/ml-notebook/FIGURE_PROVENANCE.json)

The V4 comparison completed 12 grouped fold fits. Each configuration missed its predefined smishing recall floor. The research scope covers English short messages. [V4 results](docs/ML_V4_RESULTS.md) · [Model card](docs/MODEL_CARD.md) · [Historical results](docs/EVALUATION_RESULTS.md)

## Build and review

- [Android setup and test commands](docs/SETUP_WINDOWS.md) · [Browser build and deployment](docs/WEB_DEPLOYMENT.md)
- [Android privacy](docs/PRIVACY.md) · [Browser privacy](docs/WEB_PRIVACY.md) · [Dataset and attribution](docs/DATA_SOURCES.md)
- [Physical-device checklist](docs/DEVICE_CHECKLIST.md) · [Native release audit](docs/V4_ACCEPTANCE.md) · [Current project checkpoint](docs/PROJECT_STATE.md) · [Release history](https://github.com/DevenGaikwad/ScamSentry/releases)

Deven Sachin Gaikwad · B.Tech Electronics and Communication Engineering (AI and ML) · DES Pune University.
