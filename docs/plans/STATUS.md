# Implementation status

## Limited extension update

The accepted readiness checkpoint is `8638f94`. The limited extension adds private user workspaces and case-level public participation. The table records the full roadmap, with cumulative status and remaining work.

Validated baseline `c40e6a4` remains an ancestor of the local `development/intelligence-upgrade` branch. This readiness phase advances the backend, functional inspection and local research. The published branch was left at the accepted baseline for this phase. The readiness phase made no provider calls, used no runtime sandbox, incurred no spend and stopped before visual redesign.

| Milestone | Current status | Evidence and remaining acceptance gate |
|---|---|---|
| M0 | Locally validated subset | The original 137-item matrix and 18 extension requirements now document the validation coverage. Hosted CI remains open. |
| M1 | Partially implemented | Preserved legacy advisory graph and retained drafts. Saved advice can attach to exact source with no verdict authority. Live legacy behavior and license confirmation remain open. |
| M2 | Locally validated subset | Trial, event and checkpoint contracts now carry ownership through case isolation and tenant-scoped history. PostgreSQL migrated the legacy owner records. Hosted scale and retention remain open. |
| M3 | Locally validated subset | Encrypted, isolated BYOK settings, zero-token consent-gated metadata checks, and the existing disabled inference gateway. Per-user live inference and real account verification require approval. |
| M4 | Locally validated subset | Versioned bounded AST membership and independent community counterexample checks with ledger provenance. General Python analysis and execution isolation remain open. |
| M5 | Locally validated subset | Owner-confirmed public snapshots with replay, graphs and export. Withdrawal removes public access. A fuller replay workspace and hosted cache validation remain open. |
| M6 | Locally validated subset | Ontology and precedence remain scoped. Retrieval now enforces case owner isolation and excludes superseded records. Broader ontology and repository parsing remain open. |
| M7 | Locally validated subset | Human Jury, structured objections, proposed evidence, owner reviews, moderation and linked retrials. Contributions remain advisory. Broader policy grounding remains open. |
| M8 | Locally validated subset | Independent case/revision/question/round Human Jury and sealed synthetic Jury remain separate. Live model calibration and larger blinded experiments remain open. |
| M9 | Locally validated subset | Preserved typed agent routing, checkpoints and four profiles. Case-level graph navigation exposes logged community relationships within the publication boundary. |
| M10 | Locally validated subset | Functional account, personal/public registry, publication, graph and community controls. Stage 9 design remains deferred. |
| M11 | Offline-validated subset | Preserved v1 and added v2 with 12 held-out fixtures, baselines, ablations and separate verification/advisory/repair/overhead metrics. Real pilot, larger blinded/independently labelled benchmark and matched paid-token comparisons remain open. |
| M12 | Locally validated subset | Supabase Auth integration verified with a mock provider, revocable sessions, tenant routes and PostgreSQL RLS. Hosted Auth, account recovery, global production rate limiting, isolation execution and operation remain open. |

Read the [audited baseline](INTELLIGENCE-BASELINE.md), [approved continuation plan](INTELLIGENCE-UPGRADE.md), [updated traceability](TRACEABILITY.md) and [exact smoke proposal](M11-LIVE-READINESS-SMOKE.md). The initial plan’s approval gate has been satisfied for Stages 1–8. Stage 9 and external actions still have separate gates.
