# ScamSentry V6 browser research release

The browser release uses `ss-web-v6-d` and `ordinal_v2`. The Android 0.3.0-preview download uses C2 `ss-char-lr-0.1.0`. [Live analyzer](https://scamsentry-inspect.vercel.app/analyze) · [Live evidence](https://scamsentry-inspect.vercel.app/evidence) · [Current deployment receipt](../ml/artifacts/v6/web-release-20270101/post-release-deployment.json) · [Android release](https://github.com/DevenGaikwad/ScamSentry/releases/tag/v0.3.0-preview)

## Matched evaluation

Both models used the same 861 known development messages in 813 designated groups. The original arm D and the minimized browser release produced the same aggregate classification counts on this cohort. They have separate parameters, checksums and comparison receipts.

| Metric | Exact C2 | V6 browser |
| --- | ---: | ---: |
| Macro F1 | 90.00% | 92.62% |
| Accuracy | 97.10% | 97.79% |
| Smishing-like precision | 88.31% | 90.91% |
| Smishing-like recall | 90.67% | 93.33% |
| Smishing-like true positives | 68 | 70 |
| Smishing-like false positives | 9 | 7 |
| Smishing-like false negatives | 7 | 5 |
| Higher warnings on smishing-like messages | 61/75 | 63/75 |
| Higher warnings on ordinary messages | 3/725 | 4/725 |
| Higher warnings on promotional messages | 1/61 | 2/61 |

The paired macro-F1 change was +2.62 percentage points, with a 95% interval of +0.35 to +5.33 points from 10,000 shared whole-group draws. The model estimate and automatic warning count measure different endpoints. The release cohort is historical and previously studied. Independent three-class validation remains open, and this release left the archived test sealed. [Exact-release evaluation](../ml/artifacts/v6/web-release-20270101/evaluation.json) · [Original arm D study](ML_V6_RESULTS.md)

## Post-release diagnostics

An aggregate-only replay of the two released assets reproduced their classification and warning counts. Four benign case and spacing perturbations produced zero V6 argmax changes across the 861 messages. Severe letter-to-digit substitution reduced V6 macro F1 to 47.23%, compared with 42.20% for C2 on the same transformed inputs. Empty, over-length, out-of-scope script and malformed inputs reached their existing fail-safe outcomes.

| Known-development diagnostic | C2 | Browser V6 |
| --- | ---: | ---: |
| Smishing-like average precision | 0.96050 | 0.96460 |
| Smishing-like AUROC | 0.99525 | 0.99439 |
| Multiclass log loss | 0.09248 | 0.08339 |
| Multiclass Brier score, summed across classes | 0.04696 | 0.03915 |
| Top-label ECE, ten equal-width bins | 0.01316 | 0.00841 |
| Selective coverage | 87.92% | 88.73% |
| Argmax error among accepted cases | 1.06% | 1.31% |

The ordinary automatic-warning increase was +0.14 percentage points on the matched development rows. Its one-sided 95% paired whole-group upper limit was +0.41 points over 715 ordinary groups. Independent evidence is still needed to apply the prospective gate. The public notebook now plots release-specific ranking and calibration and exports class metrics and warning counts. [Replay diagnostics](../ml/artifacts/v6/web-release-20270101/post-release-diagnostics.json) · [Colab](https://colab.research.google.com/github/DevenGaikwad/ScamSentry/blob/main/ml/notebooks/ScamSentry_ML_Evidence.ipynb) · [Independent validation intake and gates](ML_V6_RESEARCH_PROTOCOL.md#independent-validation-of-the-released-browser-model)

### Matched browser runtime

| Local Chromium measurement | C2 | Browser V6 |
| --- | ---: | ---: |
| Gzip model response | 626,401 bytes | 1,121,701 bytes |
| Median cold worker, including load and scoring | 217.8 ms | 349.5 ms |
| Median cold model request | 99.3 ms | 211.8 ms |
| Warm scoring p95, 59 code points | 1.4 ms | 2.9 ms |
| Warm scoring p95, 151 code points | 2.3 ms | 3.7 ms |
| Warm scoring p95, 3,599 code points | 13.7 ms | 33.3 ms |

The same Linux host ran both exact compiled workers with the same fictional inputs, alternating release order. Each model had 10 fresh-context runs and 100 warm observations per input. Cold totals include local serving, transfer, digest, parse, worker setup and scoring. The public record includes p50, p95 and p99. Worker heap, typical user-network latency and physical-phone performance were outside this measurement. [Browser runtime record](../ml/artifacts/v6/web-release-20270101/browser-runtime.json)

## Artifact and source

The release retains V6 D's one-medoid-per-group training revision and weighted character/word logistic recipe. The feature screen accepts terms found in at least two registered training groups after suppressing likely personal names, bare destinations and handles. Each redacted span breaks n-gram counting. The export refits a balanced head on the filtered feature subset and calibrates on disjoint groups. The reproduction script selects the screen and fit method using grouped training folds. The numeric export encodes feature indices and excludes training messages, literal vocabulary, row scores and split membership. The index is a lookup format.

| Release field | Value |
| --- | --- |
| Model | `ss-web-v6-d` |
| Evaluation protocol | `ss-v6-web-development-v1` |
| Features | 23,596 character and 7,533 word |
| Web contract | Schema 2, JSON float64 parameters, `ordinal_v2` |
| Bytes | 3,108,266 |
| SHA-256 | `3ec693318f4f666dfb378175a3ecd8c7910eefebc94ec28f6caadee8b2fb365c` |

The website verifies the static bundle's byte count, SHA-256, schema and model ID before using it in the local worker. The model download is independent of user input. [Browser privacy](WEB_PRIVACY.md) · [Serving manifest](../web/src/release-manifest.json)

Training source © Sandhya Mishra and Devpriya Soni (2022), *SMS Phishing Dataset for Machine Learning and Pattern Recognition*, Mendeley Data V1, DOI 10.17632/f45bkkt8pr.1. ScamSentry minimized, normalized, deduplicated and grouped records, then screened features, fitted and calibrated the model. SCOWL 2020.12.07 informed identifier screening and release alternatives. [Dataset](https://doi.org/10.17632/f45bkkt8pr.1) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Third-party notices](../THIRD_PARTY_NOTICES.md)

## Reproduction

Use the aggregate-only Colab notebook or run `python scripts/sync_v6_web_evidence.py` in a repository checkout to check the model identity and displayed values. Training replay requires the registered source, the exact private arm D and the pinned SCOWL archive. [Colab](https://colab.research.google.com/github/DevenGaikwad/ScamSentry/blob/main/ml/notebooks/ScamSentry_ML_Evidence.ipynb) · [Private replay protocol](ML_V6_RESEARCH_PROTOCOL.md)

For the post-release diagnostics, use the registered corpus with the pinned ML environment. The runtime script takes the verified C2 and V6 static builds as inputs and uses a local Chromium browser.

```bash
PYTHONPATH=ml/src python scripts/audit_v6_web_release.py /tmp/scamsentry-diagnostics.json
cd web
node scripts/benchmark-workers.mjs /path/to/c2/dist dist /tmp/scamsentry-runtime.json
```

```bash
PYTHONPATH=ml/src python -m scamsentry_ml.release_v6 \
  --arm-d /path/to/verified-private-arm-d/model.json \
  --scowl /path/to/scowl-2020.12.07.tar.gz \
  --output ml/artifacts/private/v6/web-release-replay
```
