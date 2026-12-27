# Implementation status

## Stage 9 visual approval and next phase

Stage 9 is visually approved by Rudra after personal Chrome review at `74b3917`. The design system, frontend architecture and product scope are frozen. Linux Firefox passed the offline replay matrix. Connected Firefox and manual screen-reader testing remain outstanding release checks. See [visual acceptance](VISUAL-ACCEPTANCE.md).

The independent research implementation and synthetic pilots are complete under the approved offline budget. The [implementation report](../research/INDEPENDENT-EVALUATION-IMPLEMENTATION.md) documents the results. Independent ground-truth review and separate owner approval remain required before enabling any confirmatory holdout scoring. The [reviewer and custody kit](../research/reviewer-kit/README.md) is ready for external intake.

## Portfolio release planning

The independent reviewer handoff was accepted at `44a2ef5`. Confirmatory evaluation is deferred while independent human reviewers are unavailable. Ground truth, split isolation, custody, independent reproduction and owner authorization remain required. The [engineering roadmap](PORTFOLIO-RELEASE-ROADMAP.md) was approved and implemented as a locally validated portfolio release. See the [delivery report](PORTFOLIO-DELIVERY.md) for residual checks.

## First bounded owner live trial

One separately approved owner case sealed with ten validated live responses, 3,600 reconciled tokens and USD 0 cost. The original required revision and its independently verified repair was acquitted. Stage 9 subsequently used the sealed result as its inspectable reference replay. See the [trial report](../research/BOUNDED-OWNER-TRIAL.md) and [readiness assessment](../research/STAGE-9-BACKEND-READINESS.md).

## External service validation update

Hosted Supabase Auth passed two controlled account sign-ins and 11 isolated application checks on disposable PostgreSQL. Public signup was confirmed disabled in Supabase and the application. Groq authenticated the read-only catalog and listed both smoke models active. Separate Free-plan smoke and owner-level execution subsequently passed. See the [external validation report](EXTERNAL-SERVICE-VALIDATION.md).

## Live integration update

The live-integration phase starts from the accepted `af25153` checkpoint. Exact owner disclosure, private account inference accounting and the real advisory transport were validated with mock HTTP. Hosted Supabase and live Groq are separate acceptance gates. See the [live integration report](LIVE-INTEGRATION-DELIVERY.md).

## Limited extension update

The accepted readiness checkpoint is `8638f94`. The limited extension adds private user workspaces and case-level public participation. The table records the full roadmap, with cumulative status and remaining work.

Validated baseline `c40e6a4` remains an ancestor of the local `development/intelligence-upgrade` branch. This readiness phase advances the backend, functional inspection and local research. The published branch was left at the accepted baseline for this phase. The readiness phase made no provider calls, used no runtime sandbox, incurred no spend and stopped before visual redesign.

| Milestone | Current status | Evidence and remaining acceptance gate |
|---|---|---|
| M0 | Locally validated subset | The original 137-item matrix and 18 extension requirements now document the validation coverage. Hosted CI remains open. |
| M1 | Partially implemented | Preserved legacy advisory graph and retained drafts. Saved advice can attach to exact source with no verdict authority. Live legacy behavior and license confirmation remain open. |
| M2 | Locally validated subset | Trial, event and checkpoint contracts now carry ownership through case isolation and tenant-scoped history. PostgreSQL migrated the legacy owner records. Hosted scale and retention remain open. |
| M3 | Locally validated subset | Exact per-account disclosure, owner key isolation and reservation/settlement validated in a live ten-request Free-plan trial. Hosted operational scaling remains open. |
| M4 | Locally validated subset | Versioned bounded AST membership and literal-pattern matching, plus independent community counterexample checks with ledger provenance. General Python analysis and execution isolation remain open. |
| M5 | Locally validated subset | Owner-confirmed public snapshots with replay, graphs and export. Withdrawal removes public access. Stage 9 adds a full recorded reference workspace. Hosted cache validation remains open. |
| M6 | Locally validated subset | Ontology and precedence remain scoped. Retrieval now enforces case owner isolation and excludes superseded records. Broader ontology and repository parsing remain open. |
| M7 | Locally validated subset | Human Jury, structured objections, proposed evidence, owner reviews, moderation and linked retrials. Contributions remain advisory. Broader policy grounding remains open. |
| M8 | Locally validated subset | Human, synthetic and live model assessments remain separately identifiable. Synthetic calibration and deduplication are tenant-scoped. Real calibration and larger blinded experiments remain open. |
| M9 | Locally validated subset | Preserved typed routing, checkpoints and four profiles. Owner-approved live advisory slots run in the existing graph and are lease-fenced. Verified evidence continues to decide the authoritative verdict. |
| M10 | Stage 9 visually approved and frozen | Personal Chrome approval applies to `74b3917`. Browser QA passed in Chrome and WebKit. Linux Firefox replay passed. Connected Firefox and manual screen-reader verification remain open release checks. |
| M11 | Offline infrastructure and synthetic pilots validated. Confirmatory evaluation locked. | Published fixtures remain regressions. Independent benchmark custody, label review, confirmatory unlock and external reproduction are outstanding. |
| M12 | Locally validated subset | Hosted Supabase Auth and controlled tenant checks passed. Account recovery, global production rate limiting, isolation execution and operation remain open. |

Read the [audited baseline](INTELLIGENCE-BASELINE.md), [approved continuation plan](INTELLIGENCE-UPGRADE.md), [updated traceability](TRACEABILITY.md) and [exact smoke proposal](M11-LIVE-READINESS-SMOKE.md). Approval covers Stages 1–9 on the development branch. External execution, deployment and merge remain separately gated.
