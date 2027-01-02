# Current browser deployment

[https://scamsentry-inspect.vercel.app/](https://scamsentry-inspect.vercel.app/) is the public ScamSentry origin. The browser uses `ss-web-v6-d` for local inference. The Evidence page presents its matched development comparison with C2. Android uses C2. [Live Evidence](https://scamsentry-inspect.vercel.app/evidence) · [V6 release](ML_V6_WEB_RELEASE.md)

The first public V5 comparison went live in the 10 December release from PR #6. That release receipt binds the GitHub merge, checked public file inventory and Vercel production deployment. Use the project's newest production receipt and alias for the current deployment ID. [First V5 comparison release](https://github.com/DevenGaikwad/ScamSentry/pull/6) · [Current project checkpoint](PROJECT_STATE.md)

The standalone Vercel project `scamsentry` serves the preferred address on Hobby hosting. The existing project-level 307 rule preserves paths and queries from the legacy hostname. The retained C2 deployment `dpl_FYgj2BMEvkJDb5DF7XWfLfLiHjJV` contains the V5 comparison evidence. Earlier browser releases are archived below. [Pre-comparison deployment receipt](../assets/evidence/v4/RELEASE_RECEIPT.json) · [Archived public HTTP checks](../assets/evidence/v4/PUBLIC_HTTP_VERIFICATION.json)

Use a passing precompiled browser artifact and the existing hosting configuration for future releases. Keep the prior healthy deployment as rollback and verify the live alias, worker, model, static files and paths after publishing.

The current V6 deployment is `dpl_Dsi24bYCi8MJYXcG1KNzRsRzJwTg`. The canonical alias points to the verified package of 29 public assets and the existing hosting configuration. The only added asset is the previous C2 worker. The initial V6 deployment `dpl_7yZ5vJqUbvy7yn4gjohsy1VLK6AS` is the rollback target for this compatibility update. All 28 public responses on that initial deployment matched the tested build. A fresh live browser analysis loaded V6, displayed class estimates, and produced a redacted preview. The deployed Evidence page and legacy redirect were also checked at that initial release. [Current compatibility receipt](../ml/artifacts/v6/web-release-20270101/post-release-deployment.json) · [Initial V6 production receipt](../ml/artifacts/v6/web-release-20270101/deployment.json)

### Previously open browser tabs

The first V6 deployment omitted the previous C2 worker. A C2 page already open at the rollout could fail on its first analysis because the page loads that worker only at first use. The compatibility package retains the exact `analysis.worker-RwoWKVhw.js` bytes published by the preceding deployment. The build verifies its SHA-256, and the browser suite verifies that the worker starts with the matching C2 bundle. Fresh or reloaded pages reference the existing V6 worker and model. The static model and worker identifiers are content-addressed, and the HTML routes revalidate on navigation.

## Historical v3.1 motion deployment

The earlier deployment `dpl_DPMbrs8DMDG7nni1AKRZNSRsaQCV` served browser 0.3.1 from tested source `f9eb62f13f68f79da5a6a212bd9c817e1f6c3d05` and merged source `3766d195c41e793e66edcbf472432f766c0e27d5`. The recovered CI artifact SHA-256 was `e753319ebed0ce4f64da5e3df2e94fa90247b160b35dfa61fea5a0c36c55e110`. All 27 public files matched CI bytes, including the worker and model. The recorded probes verified 404 responses and the path-preserving legacy 307. [Release evidence](../assets/evidence/v3/motion/final/RELEASE_VERIFICATION.json) · [Public verification](../assets/evidence/v3/motion/final/PUBLIC_HTTP_VERIFICATION.json)

The protected preview was reviewed through existing account access without changing its protections. Its anonymous worker asset fetch cannot use Vercel sign-in cookies, so model availability was explicitly limited there. Public production requires and receives a separate full-model runtime check; this is not concealed by a worker change or authentication override. [Preview observations](../assets/evidence/v3/motion/PREVIEW_REVIEW.json).

The project remains the existing standalone Hobby project. No Git integration was installed: pushes alone do not deploy. Upload the exact passing CI output and reviewed static configuration, retain the previous healthy deployment, and verify preview/production source, security headers, routing, inference and motion before recording completion. Never upload private inputs or relax the same-origin CSP to make a scene run.

The legacy-host redirect is a persistent project rule, version `3338d802-a021-4a74-af57-04d1f58b8e04`, scoped to `scamsentry-bay.vercel.app`. Root, deep paths and query preservation were verified after publishing it. [Exact configuration and probes](../assets/evidence/v3/motion/final/HOSTNAME_ROUTE.json). Retain this rule on future updates; a source upload alone does not establish redirect persistence.

## Historical v3 editorial deployment

Deployment `dpl_HUWQrorzT2fmY9P5QLJFNZkACyJQ` served the exact editorial CI build tested at `f2b44da` and merged at `0e248cc`. [Editorial validation](FRONTEND_VALIDATION.md) · [Public file, route and header report](../assets/evidence/v3/final/PUBLIC_HTTP_VERIFICATION.json)

The `scamsentry-bay.vercel.app` compatibility hostname responds with a 307 redirect to the preferred hostname, including deep paths. No purchased domain is needed. The static deployment has a real not-found response, shareable public routes, a strict same-origin CSP, local-worker inference and self-hosted licensed fonts. The approved model identity is unchanged.

**Git pushes do not automatically deploy this standalone project.** Continue using the reviewed passing CI production artifact, verify its source/digest, upload the exact static bytes and preserved Vercel configuration to this same project, then verify preview and production before recording success. No new integration, project, paid service or permission email is required for these original assets. Source changes alone are not deployment evidence.

## Historical v2 hosting record and update procedure

The following describes the older deployment, not the current production source or file count.

### Browser deployment and updates

The live production app is **[ScamSentry](https://scamsentry-bay.vercel.app/)**, project `scamsentry` in the verified `news-lens-ai` **Hobby** team. No account is required to use the public app. [Deployment/source/plan/smoke evidence](../assets/evidence/v2/hosting/VERCEL_RELEASE_VERIFICATION.json) · [Credential-free HTTP and digest verification](../assets/evidence/v2/hosting/PUBLIC_HTTP_VERIFICATION.json).

## Exact deployed build

Production deployment `dpl_8jHHiqAS4QBWX65G3nC8UiGg32mB` is READY and serves the approved browser production output from source `bc227ba189796c1167c3cd21c3a7ec973156ccfd`, GitHub Actions run `44012744040`. The downloaded browser artifact's SHA-256 was verified as `71bd4ca5b68adced684d515a71450ca240e39d3ed19dc1ea318769a05a149185` before extraction. Model ID `ss-char-lr-0.1.0` and SHA-256 `14927b442dc9f33a35ad7086bd522b87e1110a73a6d1b2826b73ac1bf1a8a8fa` remain unchanged.

The owner resumed the previously deferred hosting task on 17 November 2026. Connector access was approved and the signed-in team dashboard showed Hobby. The Vercel GitHub integration was not installed; the repository-linking attempt returned an explicit integration error and did not create a project. A standalone project was then created, and the **already tested CI output** was uploaded through the authorized Vercel file API. No new GitHub integration grant, paid plan, trial, domain purchase, database or inference credit was used.

The CI `web/dist` contents were placed under deployment root `web/`. Project framework is `Other` (`null`) for this precompiled static upload; deployment settings request root `web`, no install/build commands and output `.`. The original security/cache headers were retained in a static `web/vercel.json`; source code/data/font notices accompany the assets. Thirteen files were uploaded. All twelve publicly served files returned unauthenticated HTTPS 200 and matched exact bytes/SHA-256; the thirteenth file is the hosting configuration. This is separate from a fresh hosted Vite compilation.

Vercel's platform packaging took approximately 4.2 seconds; its static builder reported 43 ms. These are packaging observations, not a Vite build, inference benchmark or phone measurement. The project default Node setting reported 26.x; the deployment requested 24.x and runs no Node prediction service. The actual React/Vite compilation was already performed and tested in CI's Node 24 environment.

## Hosting behavior

The restrictive same-origin CSP, no-referrer, nosniff, DENY framing, denied camera/microphone/geolocation and HTTPS/HSTS headers were observed on the public response. Content-addressed model assets have immutable caching; the entry page revalidates. Public script, worker, stylesheet, font and model hashes match the reviewed output. No server function, remote prediction endpoint, account database or analytics integration is required.

Live browser checks verified direct secret requests, the actual host behind user-info deception, redacted preview, an ordinary class reminder, stale-result clearing on edit, unsupported Marathi input, model identity and privacy navigation. The console sample had no application-origin errors; browser-extension metadata bridge errors were observed separately. A scoped server error/fatal scan returned no logs, which is expected for this static client and does not measure browser-error rates.

Messages remain in browser memory and analysis runs in a local worker. Original CI network/canary checks apply to the byte-identical deployed bundle; this continuation did not claim a new live network trace. Initial app/model download needs connectivity. Browser OCR/PWA remain deferred; the Android app retains bundled screenshot OCR and editable review.

## Future updates

**Git pushes currently do not auto-deploy this standalone project.** Source remains in the single `DevenGaikwad/ScamSentry` repository; the deployed build/source identity must remain explicit.

For another connector deployment, use a reviewed passing CI production artifact, verify its digest and source, extract only the intended `web/dist` files, retain licence notices and the reviewed hosting headers, upload file bodies with their exact SHA-1/byte lengths, and create a production deployment for this same project. Then verify READY, public access, SHA-256, security headers and live workflows before updating documentation. Never substitute a different model or label an untested rebuild as the old artifact.

If Git integration is deliberately installed later, configure repository `DevenGaikwad/ScamSentry`, source root `web`, framework `Vite`, install `npm ci`, build `npm run build`, output `dist`, Node 24 and reviewed production branch `main`. These source-build settings differ from the current precompiled upload. Verify actual free-team entitlement, usage, deployed commit and privacy after that change. Do not infer an automatic pipeline from today's standalone deployment.

Local source reproduction from `web/`: `npm ci`, `npm run build`, `npm run preview`. Public model assets are approved and attributed; no raw corpus is hosted. Account authorization links, passwords, keys and browser profiles are not deployment artifacts.

## V5 research checkpoint

The offline V5 study and exact-bundle replay preceded the public Evidence release. That replay verified the then-active build, including all 27 public files, cache and security headers and five redirect or missing-path cases. The completed study and archived replay are available alongside the current Evidence release records above. [Study and archived replay](ML_V5_HANDOFF.md)
