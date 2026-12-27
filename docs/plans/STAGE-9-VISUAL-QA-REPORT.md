# Stage 9 visual QA and release hardening

Rudra subsequently approved the visual design and interactions after personal Chrome review at `74b3917`. Firefox and manual screen-reader checks remain open. See [visual acceptance](VISUAL-ACCEPTANCE.md).

Baseline `a1bf855`. The audit reviewed all 86 existing Stage 9 browser captures in grouped contact sheets, examined representative captures at full size, and added 16 missing baseline registry and sign-in captures. Paired captures cover both themes, the 390, 768, 1280 and 1440 px widths, the four graphs, the reference and owner workspaces, and connected accounts, registry and community fixtures.

## Visual findings and refinements

| Surface | Verified weakness | Refinement |
| --- | --- | --- |
| Landing in ivory and carbon | The 1440 px headline stacked as three short lines, leaving a wide gutter to the evidence specimen. At 768 px the lower sections repeated large vertical gaps. | Set the approved headline in a wider two-line desktop composition, tightened its alignment with the specimen, and shortened the section spacing. The brass rules mark entry points and the red boundary still carries explicit expected and observed text. |
| Reference proceedings and owner workspace | Navigation, verdict and secondary records competed for the same emphasis. At 390 px the agent roster and timeline sat between a gate and its inspector. | Shortened the masthead, emphasized the selected view and gate, and made the compact roster disclosable. Verdict states have distinct accents and explicit words. An activated gate or agent moves focus to the mobile inspector, with a return control. |
| Inspector and source | On desktop the failed observation was easy to read but its source line sat below the fold. On mobile the route back to the selected gate was unclear. | Added a source-line jump, retained revision and oracle identity beside the evidence, and emphasized the failing row. Source and return controls preserve the current replay route. |
| Agent identity | Fine accent strokes were easy to overlook. The central receipt and advisory lists were more visually prominent than the authority boundary. | Strengthened roster and submission attribution, and used the Jury color for its two distinct records. Deterministic outcomes remain identified by verdict and gate text. |
| Account, BYOK and registry | The signed-out form stretched across most of the desktop and the registry filters formed a long stack. The small editorial page heading competed with the sign-in title. | Matched headings to the shared type hierarchy, limited the sign-in reading measure, and arranged case filters in a compact labeled grid while keeping result and empty states below them. |
| Public case and community | Verdict, graph and community sections crowded each other. Inline report inputs competed with the contribution form and read like required steps. | Added section rules and brought reporting behind a named disclosure. The moderation action, publication scope and independent Jury workflow stay in the existing authenticated routes. |
| Synthetic replay and live approval preview | The guided replay is readable at all four widths, though some controls still stack. The approval preview is necessarily dense when the exact outbound data is opened. | Preserved the linear synthetic replay and opt-in disclosure for the exact preview. The global keyboard skip, route focus and theme behavior apply to both. |

## Graph usability

| Graph | Readability and provenance |
| --- | --- |
| Execution | The wrapped local path remains readable. Arrow direction is visible, and the preserved local Jury state and six external receipts retain different wording. |
| Knowledge | Descriptions identify ontology scope versus policy. Wrapped identifiers and two-column mobile placement keep node text readable. The retained relationship list exposes asserted and inferred edges. |
| Argumentation | Node borders distinguish evidence, claims and policy outcomes. Search highlights matching nodes without dropping relationships. The list links individual support and rule relationships to their source and target records. |
| Revision | The original and repaired candidates occupy separate lanes connected by the retained `revised_as` edge. Each lane presents the attached evidence and verdict, with the criterion shared. |

Production preview pointer checks selected the Jury node and the revision lineage edge directly on the canvas and opened a failed gate at mobile width. Keyboard verification covers graph view changes, search results and empty search, zoom and fit, relationship selection and focus return, and revision and source synchronization. Moving zoom controls below the drawing keeps them clear of bottom-row nodes. The phone-sized graphs omit canvas edge labels to limit overlap. The same retained labels are selectable in the relationship list. No events, receipts, verdicts or graph relationships were added to the recorded trial.

## Browser and accessibility evidence

- Chrome 159 and Playwright WebKit 27.2 each passed all 23 tests in the connected browser suite against the disposable PostgreSQL instance and local account fixture. WebKit on macOS uses Option–Tab to include links in full keyboard traversal. The skip link, source jump, graph relationship inspection and the native credential confirmation cancel path were exercised with the keyboard.
- The reference test checks that mobile inspector focus returns to the originating gate and that the accessible tree exposes the context inspector, evidence table and source link. Automated axe checks cover rules tagged through WCAG 2.2 AA on the landing and reference graph in both themes. Reduced motion and all four target widths were exercised.
- Firefox 162.0.1 downloaded. The test runtime exited before loading a page with “Could not find profile folder.” Retrying with a private temporary directory and with an explicit persistent profile yielded the same error. Firefox rendering and interaction remain unverified.
- A manual VoiceOver or NVDA listening session was unavailable. Visual contrast, focus placement and semantics were reviewed through real browser captures and the exposed browser accessibility tree. These checks cover selected workflows rather than full assistive-technology certification.

## Local production performance

Five fresh Chrome contexts per revision measured a cold visit and a same-context warm visit at 1440 by 920. Both Vite preview builds enabled the connected frontend. Values are medians. The navigation and graph measures run from interaction to the visible heading or canvas and include browser-harness observation overhead.

| Metric | Cold baseline | Cold refined | Warm baseline | Warm refined |
| --- | ---: | ---: | ---: | ---: |
| First contentful paint | 68 ms | 72 ms | 40 ms | 40 ms |
| Cumulative layout shift | 0.015 | 0.009 | 0.015 | 0.010 |
| Reference workspace ready | 320 ms | 322 ms | 317 ms | 316 ms |
| First graph canvas ready | 321 ms | 343 ms | 328 ms | 342 ms |
| Font transfer, including response overhead | 99.2 kB | 99.2 kB | 1.8 kB | 1.8 kB |
| JavaScript heap at landing | 3.64 MB | 3.71 MB | 9.48 MB | 9.58 MB |
| JavaScript heap at first graph | 6.64 MB | 6.92 MB | 11.93 MB | 12.25 MB |
| Heap after six graph switches, exit and requested collection | 6.77 MB | 6.88 MB | 6.82 MB | 6.89 MB |

The first graph arrives slightly later in the refined samples. The recurring warm-heap measurements include a reused browser context and preceding page activity. The final column after collection gives a bounded comparison. It cannot establish behavior over a long session.

The landing entry is 73.42 kB gzip JavaScript and 7.26 kB gzip CSS, up from 73.21 and 6.14 kB. The recorded trial is 7.66 kB gzip and the graph engine chunk is 146.41 kB gzip, up from 7.34 and 145.87 kB. The landing did not request the graph engine in any sample. All six font requests were for local WOFF2 files. These are localhost results with no simulated network throttle.

## Security and regression gates

The local backend suite passed 61 tests, including tenant isolation, public publication and redaction, blind Jury restrictions, owner-scoped credential handling and evidence authority. Ruff, mypy, the development smoke, the held-out offline evaluation, generated OpenAPI types and Alembic schema drift checks passed. The browser regression covers case access, review, source and evidence, registry and account states, and the disabled live preview. The native confirmation test intercepts outbound validation and verifies that dismissal sends no request. There was no paid or live inference. Redacted credential scans cover the production assets and the outgoing commits.

## Release boundaries

| Severity | Remaining item | Release effect |
| --- | --- | --- |
| High | None observed in the completed Chrome and WebKit runs. | The visual review can proceed on these engines. |
| Medium | Firefox test runtime cannot start. Manual screen-reader listening remains open. | Both remain open for broader cross-browser and accessibility release sign-off. |
| Low | Larger graphs and phone-sized edge crossings remain easiest to inspect through the alternate records. | The bounded case is reviewable at the target widths. Large institutional graphs were outside this test corpus. |
| Low | Local results omit hosted network timing and long-running browser memory behavior. | Treat the performance table as a development measurement. |

Recommendation is to proceed with visual sign-off on the Chrome and WebKit captures. Keep broader Firefox and assistive-technology verification open. Roll back by reverting the visual QA commits on the development branch. This work changes no backend schema, data or provider flags.
