# Current continuation checkpoint

ScamSentry browser 0.4.0 is live at [https://scamsentry-inspect.vercel.app/](https://scamsentry-inspect.vercel.app/). Its Evidence page presents the V5 matched comparison of C2 and hybrid logistic regression. Android 0.3.0-preview, versionCode 3, is published. The live analyzer uses the verified C2 bundle, `ss-char-lr-0.1.0`.

- [Live model comparison](https://scamsentry-inspect.vercel.app/evidence) · [V5 development figures](../README.md#v5-development-figures)
- [V5 comparison release](https://github.com/DevenGaikwad/ScamSentry/pull/6) · [Deployment and verification](WEB_DEPLOYMENT.md)
- [Native preview and checksums](https://github.com/DevenGaikwad/ScamSentry/releases/tag/v0.3.0-preview)
- [Native acceptance and open device checks](V4_ACCEPTANCE.md)
- [V5 research comparison](ML_V5_RESULTS.md) · [Earlier V4 experiment](ML_V4_RESULTS.md)

Distribution is complete within the research preview scope. Physical Android device work and independent prospective model evaluation are tracked as open. The legacy hostname redirects to the preferred origin, and repository pushes require the separate precompiled Vercel upload.

## V6 offline research checkpoint · 1 January 2027

The V6 study completed 54 fits and froze its selected arm before scoring known development. The candidate reached 92.62% macro F1 against 90.00% for serving C2. C2 remains the browser and Android default. V6 is reported in the notebook and repository as research on the known development cohort. The website's V5 evidence and both released model bundles retain their previous identities. [V6 results](ML_V6_RESULTS.md)

## V5 offline research checkpoint · 10 December 2026

The offline study completed 28 documented fits. On previously studied development cases, hybrid logistic regression scored 91.87% macro F1. The training-fold selection chose the hybrid SVM, which scored 90.42% macro F1 and missed 10 of 75 smishing-like messages on that development set. The shipped reference scored 90.00% with seven misses. The follow-up verified score parity and reproduced the paired comparison. Promotion requires an eligible new independent cohort and clearance for public weights. The Vercel site and Android preview still serve the checksum-bound C2 model. [Research results](ML_V5_RESULTS.md) · [Current promotion decision](ML_V5_PROMOTION_CHECK.md)

## Historical v3.1 continuation checkpoint

18 November 2026: both requested prompts are complete in order. The prior v3 redesign's interrupted evidence/docs were closed at `92df2bb`. The v3.1 motion patch is integrated at `3766d195c41e793e66edcbf472432f766c0e27d5` and live at **https://scamsentry-inspect.vercel.app/**. Tested source `f9eb62f13f68f79da5a6a212bd9c817e1f6c3d05`, [CI run 44242570910](https://github.com/DevenGaikwad/ScamSentry/actions/runs/44242570910), passed 71 unit/parity and 63 browser tests with zero skips/flakes/failures. Production deployment `dpl_DPMbrs8DMDG7nni1AKRZNSRsaQCV` serves the exact passing CI static output.

The corner cursor, five public depth motifs, seeded hero network, three directed diagrams, static fallbacks and shared motion policy are delivered. Scientific files, worker, engine, Android code and released APKs are unchanged. No training, new dataset, permission email, paid service, new repository/project or Git-integration grant was introduced. [Motion audit](FRONTEND_MOTION_AUDIT.md) and `assets/evidence/v3/motion/final` contain original captures, test/audit summaries, public hashes and provenance. Git pushes alone still do not deploy this standalone Vercel project.

The approved model's historical weaknesses and physical Android device/accessibility/offline/16 KB runtime gates remain open as previously recorded. Do not repeat training or native builds to reproduce this visual patch. Do not interpret the presentation upgrade as improved F1 or sender authentication.

## Historical v3 continuation checkpoint

18 November 2026: the v3 editorial browser redesign is merged and live at **https://scamsentry-inspect.vercel.app/**. Source `0e248cc766d58bc97c7dc504bbd03b21b7aa8b57`, identical to the tested `f2b44da` tree, passed 67 unit/parity and 42 three-project browser checks. Production deployment `dpl_HUWQrorzT2fmY9P5QLJFNZkACyJQ` serves that original CI output. The previous hostname redirects to the preferred one, retaining paths. [Current frontend validation](FRONTEND_VALIDATION.md) and `assets/evidence/v3/final` close the interrupted v3 documentation/evidence work.

The owner's 10,985-word v3.1 follow-up is next: free-follow corner cursor, visible public depth transitions, a seeded hero network, and meaningful animated flow diagrams. Preserve this completed redesign, model/engine/worker/benchmark and Android release. Work on a separate branch, validate the exact new output, then update this same repository and Vercel project. No Git integration is installed: pushes alone do not deploy.

## Preserved Android / research release handoff

The following records the earlier v2 release. Its source, test counts, captures and hosting ID are historical and must not be substituted for the current frontend identities above.

17 November 2026. Android/GitHub work is delivered as a published research preview. The owner subsequently resumed Vercel work; **the browser companion is now live on verified Hobby hosting** at https://scamsentry-bay.vercel.app/. Do not regenerate authorization links or redeploy the already verified output on resume.

## Durable release and source

- Public browser app: https://scamsentry-bay.vercel.app/
- Hosting evidence: [VERCEL_RELEASE_VERIFICATION.json](../assets/evidence/v2/hosting/VERCEL_RELEASE_VERIFICATION.json). Exact CI output from source bc227ba; production deployment dpl_8jHHiqAS4QBWX65G3nC8UiGg32mB. All 12 served files matched SHA-256 through unauthenticated HTTPS, with security headers and live smoke checks verified.
- Public repository: https://github.com/DevenGaikwad/ScamSentry
- Research prerelease: https://github.com/DevenGaikwad/ScamSentry/releases/tag/v0.2.0-preview
- Immutable application/release source: `bc227ba189796c1167c3cd21c3a7ec973156ccfd`.
- Exact-source executed workflow: https://github.com/DevenGaikwad/ScamSentry/actions/runs/44012744040
- CI evidence commit: `0462ac28b074febce68eeb38087db039de834fb4`; original reports, screenshots and provenance are in `assets/evidence/v2/final`.
- Concrete handoff: [RELEASE_HANDOFF.md](RELEASE_HANDOFF.md). Three ABI-labelled installable TEST-signed APKs, source/full ZIPs, browser workflow recording, model manifest, inventories, runtime PNGs and SHA-256 sums are attached to the release.

Later bot evidence and documentation commits are distinct from the immutable APK-producing source. Re-read actual main/release before any future mutation; preserve other changes. Do not retag the preview to a documentation commit or imply that APKs were built from one.

## Preserved baseline and completed research

Original archive SHA-256: `fbfc705ce7959c5ae48c96942475c45f3d39416189150e2123888f52f6766dca`. Original local baseline commit `499fa7879d499a715306424d0e95da2b2c554158`; identical imported tree public as `111450b974c8a0ffd153af5e908a89c29f60769c` on `baseline-0.1.0`. These identities are deliberately distinguished in PUBLICATION_PROVENANCE.json. Earlier execution history is preserved in `docs/history/v2/EXECUTION_JOURNAL.md` and dated diagnosis files, including safely minimized run14 evidence.

Eight preregistered configurations already completed `exploratory_20261116_02`: three grouped training folds, separate calibration, development uncertainty, confusion counts, per-class metrics, threshold/coverage, robustness and resource records. No candidate earned promotion: word candidates improved clean development results while noise-trained characters traded clean performance for severe-slice robustness. **Do not retrain or rescore the known historical test on resume.**

Shipping model `ss-char-lr-0.1.0`, SHA-256 `14927b442dc9f33a35ad7086bd522b87e1110a73a6d1b2826b73ac1bf1a8a8fa` remains unchanged in all packages. App `0.2.0-preview` / code `2`; analysis schema `2`, policy `ordinal_v2`, rules `local_context_v2`, URL contract `lexical_v2`.

## Executed final verification

| Scope | Actual result |
|---|---|
| Python checkout / actual source extraction | 77 / 77 passed, zero skipped |
| Browser unit/parity / production desktop+mobile workflows | 63 / 8 passed, no workflow skips/flakes |
| Linux core/app / actual Windows batch+core | 9 + 2 / 9 passed |
| API 35 native debug / external minified journeys | 16 / 2 passed, zero failures/skips |
| Build and packaging | Debug/test/minified/benchmark assembly, lint 0 errors/9 warnings, three signatures/ABIs/model digests/alignment, source/full ZIP and strict privacy checks passed |

Priority context suppression and fail-open validation fixes, 59-case full analysis contract, separate 24 numeric fixtures, real synthetic word/hybrid exports, native Room retention/migration/privacy races, OCR ownership/all-eight EXIF and browser local-worker/error/cancellation workflows are implemented and executed.

Minified OCR uses the actual system photo picker, bundled Latin recognizer, observed editable review, explicit correction and final analysis. The target is R8/resource shrunk with debug signing/profileable manifest; an external self-instrumenting driver avoids test-only app keep rules. API35 x86_64 KVM airplane mode1, actual Wi-Fi disabled and no default network were verified before/after. This is functional emulator evidence, not physical-phone acceptance.

Run14 had already passed all five application jobs and all 16+2 native cases, but strict full-ZIP scanning correctly rejected a synthetic credential fixture copied into a JUnit parameter label. Run15 minimizes credential-shaped public labels, records redaction counts and adds two regressions without weakening scanner or failed/skipped rejection. All final distribution gates then passed. The failed run remains discoverable; no real leaked credential or secret rotation is claimed.

Six rendering slices measure actual bundled OCR errors separately from category. Serif/noise have nonzero errors; all variants are correlated renderings of one fictional English message. [OCR_QUALITY.md](OCR_QUALITY.md) states these limits. Original final captures and browser timing samples are preserved with source/digests. After the browser environment became available again on 17 November, all eight original final PNGs were visually reviewed without repeating app execution or CI. The legacy debug filename native_02_credential_result.png actually shows processing; README now displays the completed minified result instead. Original evidence is preserved. See assets/evidence/v2/capture_review_20261117.json. Saved-capture review is complete; physical/manual accessibility acceptance remains open.

## Remaining work and resume boundary

- Physical-phone timings, heap/battery/Baseline Profile generation, TalkBack/large-font/adaptive keyboard review, first-use offline operation of the distributed APK, actual 16 KB page-size runtime and third-party receiver timing remain open. Use DEVICE_CHECKLIST.md/PERFORMANCE.md rather than restarting host tests or model fitting.
- Retained-model severe-obfuscation weakness and absence of eligible prospective independent data remain explicit. No 100% claim, multilingual validation, sender authentication or live-reputation capability is made.
- Durable owner-managed production signing is separate from the published disposable TEST signature.
- Browser OCR/PWA are honestly deferred under the specification's allowance; native OCR works and browser text/URL analysis is functional.
- Vercel production deployment is complete on Hobby; no paid plan, trial, purchase, domain, credits or database was activated. Vercel's GitHub integration was not installed, so the exact passing CI static output was uploaded through the authorized connector. This standalone project does not auto-deploy Git pushes. Use WEB_DEPLOYMENT.md for future updates; preserve the current artifact/source relationship.

The local execution workspace became unavailable during this continuation. Durable remote source and genuine GitHub-hosted compiler/tests/runtime were used to finish. No unavailable local/browser tool was claimed as execution. Documentation-only handoff commits use [skip ci] after exact-source release verification; they do not retrigger training or imply a new APK build. `GATE_REPORT.json` intentionally retains `all_gates_passed: false` for the known failed and blocked research/device gates.

## Hosting continuation completed

The signed-in dashboard positively showed the news-lens-ai team on Hobby. Connector team access was authorized. The standalone scamsentry project is separate from other projects; no account/security setup was altered to deploy it. The production URL https://scamsentry-bay.vercel.app/ was verified without credentials or cookies. Browser smoke checks covered higher-risk/ordinary/unsupported messages, input invalidation, true host display, redacted preview, model identity and privacy navigation. Original live JPEGs, file inventory, build/source provenance and public HTTP reports are in assets/evidence/v2/hosting. Model experiments and historical-test scoring were not repeated; Android release/tag/source and original CI evidence were not changed.
