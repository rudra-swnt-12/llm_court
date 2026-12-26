# Live intelligence readiness execution plan

## Purpose

An owner can confirm a versioned set of criteria, choose a trial profile, inspect the court's recorded actions and file a scoped objection or appeal. A replacement worker can resume from the last committed agent stage.

## Progress

- [x] 2026-12-26 — Verified the clean local development branch and accepted baseline `c40e6a4`.
- [x] 2026-12-26 — Introduced typed LangGraph stages, durable checkpoints, trial profiles and routing explanations.
- [x] 2026-12-26 — Added criterion sets, typed inspection, filings, provider safeguards and a larger offline experiment.
- [x] 2026-12-26 — Passed 48 backend and 12 browser tests, checked PostgreSQL migration and resumed a trial across two processes.

## Surprises and discoveries

The existing sealed-result checkpoint survived failures after computation. Recovery before computation finished required individual graph-stage records. A two-process PostgreSQL check demonstrated reuse of four records and a single final publication.

## Decision log

- 2026-12-26 — Treat the confirmed SQL scope as authoritative. Key durable node updates to the trial and node, and write the corresponding event under the same lease-fenced transaction.
- 2026-12-26 — Keep the legacy advisory graph available for compatibility. Confirmed owner trials use the new graph.
- 2026-12-26 — Keep remote inference separate from owner trials until explicit disclosure and live-smoke approval.

## Outcomes and retrospective

The offline owner lifecycle, versioned criterion sets and inspection contracts are available on the development branch. Remaining live, isolation and research limits are recorded in [the delivery report](READINESS-DELIVERY.md).

## Context and orientation

`app/investigations/agent_graph.py` defines the typed graph and routing. `checkpoints.py` connects the graph to the SQL lease. A sealed result is the immutable, published court record for a trial. `events.py` defines the shared event envelope. `graph_view.py` builds the graph projection from recorded artifacts.

## Plan of work

Apply additive migrations, run confirmed trials through the worker and compare the graph and timeline with the sealed record. Use offline synthetic fixtures and mock transports to validate independent research runs.

## Concrete steps

- Run `make ci eval-smoke eval-offline` from the repository root and expect passing lint, types, backend tests and five reference fixtures.
- Run `./scripts/api-types.sh --check` and `npm run build` from the repository root and frontend respectively.
- Compare migration head `d472dc727c89` with `b2d42fca910e` on disposable PostgreSQL and run `alembic check` at the new head.
- Run `npm test` from the frontend against the local API, database and worker, with the owner key provided only at runtime.

## Validation and acceptance

A failed confirmed criterion blocks the verdict. A constrained profile records the reason for skipping synthetic jury work. A replacement worker reuses completed stages and seals once. Owner browser tests exercise criterion confirmation, objections, timeline and graph inspection.

## Idempotence and recovery

A stale lease cannot append checkpoints or seal a result. Prior valid checkpoints remain readable and keep their recorded event identities. Before schema rollback, preserve and verify a database backup containing new records.

## Artifacts and notes

The [delivery report](READINESS-DELIVERY.md) records the tests, migration sequence, experimental denominators and remaining gates. Provider execution requires separate authorization under the [smoke proposal](M11-LIVE-READINESS-SMOKE.md).

## Interfaces and dependencies

The worker uses existing LangGraph, Pydantic, SQLAlchemy and PostgreSQL dependencies. The owner frontend consumes generated OpenAPI definitions. The existing replay fixture is emitted in the same typed event format as the live owner timeline.
