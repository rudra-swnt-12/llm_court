# Visual acceptance

## Approved Stage 9 baseline

Rudra personally reviewed the application in Chrome and approved the visual design and interactions at commit `74b39178a749510893464b863c93cb0f1992c89b`. Freeze the design system, frontend architecture and current product scope at that checkpoint. No further redesign is scheduled.

Firefox validation and a manual screen-reader session remain outstanding release checks. The personal visual approval is recorded separately from those checks. See the [visual QA report](STAGE-9-VISUAL-QA-REPORT.md).

## Procedure used for Stage 9

Run the actual application and capture the landing, replay and owner workspace at 1440, 1280, 768 and 390 px in both themes. Set `COURT_SCREENSHOTS` to the output directory when running Playwright. Owner captures require the verified PostgreSQL workflow described in the README.

Inspect compositions, type hierarchy, text wrap, contrast, controls, state feedback, provenance navigation, mobile reflow and keyboard focus. Verify that future evidence stays undisclosed while scrubbing. Review separate screenshots after any correction. At desktop the case uses proceedings, current step and inspector columns. On tablet the inspector moves below proceedings, and on mobile it follows a stacked timeline. No animation is required to navigate the investigation.
