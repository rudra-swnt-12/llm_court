# Stage 9 visual QA and release hardening

## Outcome and scope

Audit the accepted Stage 9 interface at `a1bf855`, correct observable presentation and interaction defects, and validate the result on the existing development branch. Keep the existing product scope, replay data and backend behavior.

## Progress

- [x] Inventoried and reviewed all Stage 9 screenshots with contact sheets, full-size samples and fresh registry and sign-in captures.
- [x] Refined landing composition, verdict and inspector navigation, connected form hierarchy and case-graph readability.
- [x] Added keyboard, graph and native-dialog regressions. Expanded the local browser runner to Firefox and WebKit.
- [x] Verified Chrome and WebKit, compared local production performance, attempted Firefox launch with alternate profiles, and scanned staged code and the production bundle.

## Discoveries and decisions

- The first mobile verdict and its evidence were separated by the entire docket. Preserve the desktop coordinate layout and add focus handoff and restoration on phones.
- Revision lineage and semantic node typography were difficult to read at fit-to-canvas. Preserve retained topology, lay out the two recorded revision lanes explicitly, and make relationships inspectable in the accessible list.
- Keep the approved original boundary specimen and type hierarchy. Use shorter vertical intervals and fewer competing form controls in the connected views.
- Exercise the optional native Groq confirmation by dismissing it against a local mocked capability and blocking any validation request.

## Validation and recovery

Run the production build and capture desktop and mobile at the four approved widths. Run the Chrome, Firefox and WebKit suites against disposable PostgreSQL, plus backend CI, offline evaluations, API bindings generation, migration drift and release credential scans. Compare the same build settings locally with five cold and five warm Chrome measurements per revision. Revert these QA commits on the development branch to recover the accepted Stage 9 baseline. No data migration is needed.
