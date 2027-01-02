# ScamSentry 0.3.0 Android Research Preview

Native Compose screens use shared light and dark editorial palettes, bundled Archivo and Geist Mono, and the ScamSentry SS mark. The Analyze screen keeps the two headline periods and includes a compact right-angle pipeline illustration. Settings offer System, Light, Dark and a pipeline motion switch. OCR review, shared-text intake, optional redacted summaries and reviewed report sharing remain native.

- Package in.deven.scamsentry, versionCode 3, minimum Android 8 / API 26, target API 36.
- The arm64-v8a, x86_64 and universal APKs are signed with a disposable TEST key. An installed preview carrying a different certificate cannot be updated in place. Keep any existing local summaries you need before deciding how to install.
- The bundled estimator is ss-char-lr-0.1.0. The v4 grouped exploratory run documented four configurations. All fell below the preregistered smishing recall floor.
- See the attached verification and inspection reports for executed build, emulator and package checks, and DOWNLOAD_SHA256SUMS.txt for exact download bytes. Physical-phone performance, accessibility, first-use offline OCR and 16 KB runtime require device evidence.

The preceding v0.2.0-preview is available in the release history.

## Browser V6 research release

ScamSentry now uses the V6 hybrid in its local browser worker. The matched development comparison reached 92.62% macro F1 and 97.79% accuracy. The Android download above retains C2. [Browser release and evidence](docs/ML_V6_WEB_RELEASE.md)
