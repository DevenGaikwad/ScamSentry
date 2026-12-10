# Verification matrix

[Current browser verification and deployment](WEB_DEPLOYMENT.md) · [Browser 0.4.0 and Android 0.3.0-preview acceptance baseline](V4_ACCEPTANCE.md)

GitHub runs the full validation workflow for a pull request and again on the resulting main-branch commit. Feature-branch pushes use the pull-request trigger once a PR is open. An explicit manual run is also available. Preview APK publishing is conditional on a separate release request. Check the commit and job conclusion before interpreting a cancelled or skipped historical check.

## Historical v2 verification

Immutable release source: `bc227ba189796c1167c3cd21c3a7ec973156ccfd`. [Executed CI run 44012744040](https://github.com/DevenGaikwad/ScamSentry/actions/runs/44012744040); [original report](../assets/evidence/v2/final/RELEASE_VERIFICATION.json). All results below are scoped; host checks do not imply phone acceptance. Historical reports and failed attempts remain preserved.

| Area | Executed checks | Result / boundary |
|---|---|---|
| Context observations | Independent warning/request contexts, negation referents, attached educational quotations, urgency | PASS across Python, Kotlin and browser; no global suppression |
| Numeric baseline | 24 archived normalized/features/norm/logits/estimates and v1 categories | PASS; original model bytes unchanged |
| Complete contract | 59 fictional domain/minimization cases, Unicode, model absence, short OCR, weak/repetitive input, URL-only, IDN/numeric/IPv6, 40/>40 links | PASS in Python, JVM Kotlin, Android runtime and TypeScript; separate from numeric fixtures |
| Word/hybrid export | Actual tiny fictional scikit-learn fits, both feature blocks, norms/logits/estimates | PASS across three implementations; research fixtures are not the shipping model |
| Public Python/source | Real tiny fit/export, metadata/schema/numeric guards, metrics/denominators, archive/data/secret/keystore/cache/symlink guards, inventory tampering, public evidence minimization | 77 checkout + 77 extracted-source passes, zero skips |
| Distribution | Actual Git repository and non-Git source/full ZIP extraction, CRC/path/credential/raw-data scans, signed APK inventory bytes | PASS; a synthetic fixture label previously stopped run 14 and was corrected without weakening the scanner |
| Linux Android build | 9 core + 2 app unit tests; debug/test/minified release/benchmark; lint | PASS; lint 0 errors / 9 warnings |
| Windows batch/core | Actual gradlew.bat launcher and same core suite | 9 PASS; does not claim a complete Windows SDK/device run |
| History | Schema migrations preserve metadata; schema 3 prunes legacy data; transactional retention; queued-save/disable race; manual save/delete/off controls | PASS in API 35 debug instrumentation |
| OCR integration | Actual bundled Latin OCR from original PNG; malformed image; six rendering variants; all eight EXIF pixel layouts | PASS functional checks; nonzero measured extraction error retained for serif/noise; one-message variants do not estimate population accuracy |
| OCR ownership | Rapid replacement, completion cancellation, clear/recycle ownership | PASS controlled Android runtime races |
| Lifecycle / sharing | Rotation retains draft; shared input replaces pending analysis; request/version cancellation | PASS runtime cases; physical external-share interoperability remains manual |
| Exports | Identifier redaction, result-version metadata, independent files, bounded expiration | PASS host/native; delayed third-party recipient behavior remains a separate acceptance check |
| API 35 debug instrumentation | Contracts, Room, OCR, EXIF, privacy races and Compose workflows | 16 PASS; zero failures/skips |
| Minified functional target | External UI driver: typed credential and actual photo picker → bundled OCR → review → correction → result | 2 PASS; zero failures/skips; R8/resource shrinking retained without QA app keep rules |
| Offline emulator state | Airplane mode enabled, actual Wi-Fi service disabled, no active default network before/after | PASS; fresh physical-phone distributed-release first use remains open |
| Browser units/parity | Production model contract, request invalidation, block export, Unicode/parser/privacy behaviors | 63 PASS |
| Browser workflows/privacy | Production desktop/mobile input, actual worker, corrupt model, stale result, navigation, reviewed redacted download and input/network canaries | 8 PASS; zero skips/flakes; no physical-mobile browser claim |
| APK inspection | Three disposable TEST-signed packages, ABI/version/model/signature/ZIP/ELF alignment and digest inventory | PASS; installed footprint and 16 KB runtime are not inferred |
| GitHub release | Public exact owner/name; release target/source matches reports, inventory and downloadable assets | PASS; see RELEASE_HANDOFF.md |
| Browser OCR/PWA | Explicit UI limitation with native screenshot alternative | Deferred within allowed scope; no fabricated extraction or offline web claim |
| Physical performance | Cold/warm startup, text/OCR complete workflow, heap, battery, Baseline Profile comparison | BLOCKED: no physical phone; benchmark module and procedures ready |
| Accessibility / device compatibility | TalkBack, enlarged fonts, compact/expanded/manual keyboard review; actual 16 KB page-size operation | BLOCKED pending suitable device/manual execution |
| Prospective model validation | New independent campaign/source groups and preregistered frozen holdout | BLOCKED by absent eligible independent data; historical test not rescored |
| Vercel production | Verified Hobby team; exact passing CI output, 12 credential-free public SHA-256 checks, security/cache headers and live desktop smoke workflows | PASS; [hosting evidence](../assets/evidence/v2/hosting/VERCEL_RELEASE_VERIFICATION.json); static deployment, no Git-push auto deployment configured |

Counts refer to executed JUnit/Vitest/Playwright cases, not each assertion or each fixture. The native full-contract method itself iterates the 59-case pack. Browser viewports are hosted Chromium emulation; API 35 is x86_64 KVM. Neither is a physical-phone performance measurement. Research preview signing is intentionally separate from owner-managed production identity.

Original PNG files were captured by CI and checked against release-server digests. After the browser environment became available again on 17 November, all eight final native/browser PNGs were visually reviewed, including native-scale inspection of the long mobile image. The legacy debug result filename actually depicts processing; README now uses the completed minified result capture. [Review record](../assets/evidence/v2/capture_review_20261117.json). This is static saved-state review, separate from live accessibility, enlarged-font, keyboard and physical-phone acceptance.
