# Stage 9 frontend

## Purpose

Make judicial authority and its evidence inspectable in an editorial landing, a connected Court and a recorded reference workspace.

## Progress

- [x] Audited the Stage 8 dark owner and light landing browser captures and accepted result data.
- [x] Build and validate the design system, landing and navigation.
- [x] Build and validate the investigation workspace, graphs and synchronized inspectors.
- [x] Verify connected and standalone behavior, responsive layouts, privacy and performance.

## Discoveries and decisions

- The baseline emphasizes a guided synthetic walkthrough. The connected workspace puts the typed graph, timeline, receipts and evidence in separate disclosures.
- The backend retains local checkpoint state independently of sealed external receipts. Keep that distinction in a presentation adapter and preserve the source event and graph topology.
- Use Cytoscape for all four interactive graph projections. Render a structured DOM alternative and lazy-load the visualization.
- Load the committed redacted trial record only on entry to the reference workspace. Use the existing owner and public endpoints in connected routes.

## Validation and recovery

Build with `npm run build`. Capture both themes at all four reference widths, run Playwright and run the backend and API-contract checks. Revert Stage 9 commits on the development branch to recover the accepted Stage 8 frontend. The redesign uses the existing database schema.

## Outcome

Stage 9 shipped as two development-branch milestones covering the application and validation record. The [frontend report](STAGE-9-FRONTEND-REPORT.md) records scope, browser coverage, performance and recovery. One local browser regression was updated to target the original source disclosure after the context inspector added a second legitimate code block. The full browser suite then passed. The production database contract and accepted live trial record are unchanged.
