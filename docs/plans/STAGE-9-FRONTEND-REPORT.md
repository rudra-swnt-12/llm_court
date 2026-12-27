# Stage 9 frontend implementation

## Design and workflows

The approved typography is served locally. The landing uses warm ivory by default, an oversized editorial headline and a diagram of the failed boundary check. The architecture selector explains the separation between model assessment, verified evidence and judgment. The dark application has a light theme, a three-panel reference workspace and a connected owner workspace for completed cases. The right inspector can be resized on desktop. Narrow layouts stack the panels and provide a keyboard-accessible jump to the inspector.

Personal investigations, case intake and profiles, public registry filtering, account settings, encrypted BYOK and community participation use the existing APIs. Case creation and in-progress controls retain their established views. The public drawing uses only the redacted server snapshot. The account and community forms remain focused on their existing workflows. No backend schema, environment flag or provider behavior changed.

## Recorded trial and graph integration

The reference case uses the redacted record accepted at `5690391`. The browser displays the sealed outcome and underlying records. REV-001 excludes 18 and requires a revision. REV-002 passes all eight declared inputs and is acquitted within scope. The advisory Prosecutor and Judge supported the failing original. The deterministic verifier and applicable policy control the verdict. Lex inferred the applicable boundary policy and retrieved no eligible precedent. Bayesian reliability remained unweighted. Qwen abstained twice after reframing and neither model changed decisions in the identical-input control.

The Execution, Knowledge, Argumentation and Revision views retain the original node IDs and relationship types. Graph selection preserves the active trial and revision and exposes related source, evidence, model receipt or law in the inspector. The DOM relationships list offers keyboard access independently of the canvas. Labels and verdict text communicate state alongside color. The graph distinguishes the skipped synthetic Jury path, the saved local Jury checkpoint and the six completed external Jury receipts. The recorded rolling-rate wait appears with the receipt context, without a newly inferred node or event.

The recorded trial used ten requests and 3,600 provider-reported tokens, with no retries, token holds or spend. See the [recorded trial report](../research/BOUNDED-OWNER-TRIAL.md) and [redacted source record](../research/bounded-owner-trial-results.json).

## Browser and integration validation

Browser captures were produced for 390, 768, 1280 and 1440 px in both themes. The baseline visual review showed a left-heavy series of disclosures in the owner view and a static hero explanation. The final review found a clearer editorial hierarchy, a visible verified boundary and a shorter path from verdict to source. The execution layout was changed from a narrow vertical chain to a wrapped chain after inspecting the first screenshots. Model and policy details remain dense in stacked mobile panels. Graph text can require zoom on a small screen, and the DOM relationship list is the most direct keyboard alternative.

Backend validation passed 61 tests, Ruff, mypy, the development smoke and the held-out offline evaluation. The generated OpenAPI bindings are unchanged. The local PostgreSQL upgrade and Alembic schema-drift check found no new upgrade operations. Browser validation used the isolated PostgreSQL environment and synthetic authentication fixture. Stage 9 execution contacted no inference provider. All 19 Playwright tests passed. Automated axe rules tagged through WCAG 2.2 AA returned no violations on the landing and reference graph surfaces in both themes. Redacted Gitleaks scans found no secrets in the production bundle or staged changes.

## Bundle measurements

The production build separates the landing entry from the guided replay, recorded trial, owner, account, and registry routes. The standalone entry costs about 73 kB of gzip JavaScript and 6.1 kB of gzip CSS, excluding separately served font files. The recorded case chunk costs about 7.3 kB gzip. The roughly 146 kB gzip Cytoscape chunk is downloaded on the first interactive graph view. Font files are local Latin WOFF2 subsets. In five fresh Chrome contexts at 1440 px against local Vite preview, median first contentful paint was 64 ms. The automated reference and graph interactions reached a visible heading in 832 ms and a canvas in 363 ms respectively, including Playwright action overhead. The landing requested no graph chunk in any sample. Hosted transfer time depends on the serving network and cache.

## Boundaries and recovery

The bounded validation covered Chromium. Cross-browser and manual screen-reader validation remain open. The browser has no verdict or policy authority. The owner API still authorizes graph, timeline, receipt and evidence requests. Graph layouts for cases much larger than the bounded fixtures and hosted performance remain unmeasured.

Roll back by reverting the Stage 9 commits on the development branch. No migration, credential rotation or data recovery is required.
