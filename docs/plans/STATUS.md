# Implementation status

Audited at validated release `dc443b1` on 2026-12-26. Local continuation branch `development/intelligence-upgrade` contains the audit and proposed plan. This branch is awaiting owner review before application implementation. The bounded release remains the compatibility baseline.

| Milestone | Current status | Evidence and open acceptance gate |
|---|---|---|
| M0 | Partially implemented | Both specs, locked setup, audit, status, CI definitions and traceability are present. Local checks pass. Hosted CI and secret scanner validation remain open. |
| M1 | Partially implemented | Regression-tested legacy graph routing, advisory verdicts, error normalization and preserved case rows. Provider checks are stubbed. Live model availability and license confirmation are open. |
| M2 | Partially implemented | UUIDv7 cases, immutable confirmed inputs, transactional event summaries, cursor reads and fenced bounded jobs. Add typed trial/artifact/evidence identities, real-time events, per-node recovery and PostgreSQL contention coverage. |
| M3 | Partially implemented | Existing configurable role models and lazy Groq client. Unified adapters, quota and cost reservation, provider disclosure, caching, and live provider authorization/validation are open. |
| M4 | Partially implemented | Scoped AST verification and revision-hash evidence tested locally. Need a generalized oracle and evidence contract, broader defensive checks, and approval for remote untrusted execution. |
| M5 | Partially implemented | Keyless replay and bounded owner flows pass. One recording uses synthetic jury inputs. Shared live/replay projections and a case collection remain open. |
| M6 | Partially implemented | ZIP inventory, source locations and legacy verified eligibility filter exist. Lex, ontology inference, trial-integrated hybrid retrieval and precedent write/invalidation lifecycle are open. |
| M7 | Partially implemented | Grounded rebuttals, deterministic gate provenance and one corrected-criterion appeal validated. Need a rule engine, typed arguments and objections, real policy applicability and broader appeal handling. |
| M8 | Simulated or mocked in part | The replay jury is synthetic. Live independent deliberation, server-side blind isolation, counterfactual pairs/noise floor and Bayesian reliability are not implemented. |
| M9 | Partially implemented | Five deterministic investigation modes share a worker, while legacy roles run separately. Need an integrated trial graph, adaptive profiles, stage controls and truthful degraded states. |
| M10 | Partially implemented | Functional provisional landing, replay, owner UI and design reference. Functional intelligence panes depend on backend records. Comprehensive redesign awaits the later directive and separate owner approval. |
| M11 | Partially implemented | Five-of-five synthetic verifier smoke with no model calls. Need frozen split lineage, baselines, ablations, matched comparisons and reviewed live research runs. |
| M12 | Partially implemented | Auth, bounded archive intake, readiness, migration history and report exports are present. Data lifecycle, wider security and performance validation, production readiness, publishing and deployment remain open. |

Baseline verification ran 19 backend tests, 9 browser tests, local TypeScript/Vite checks and the five-case offline smoke. For source references and prior migration evidence, see [the audit](INTELLIGENCE-BASELINE.md). For dependencies and objective gates, see [the continuation plan](INTELLIGENCE-UPGRADE.md).
