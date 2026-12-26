# Live intelligence readiness execution plan

## Purpose
Move owner investigations onto a typed LangGraph lifecycle with resumable nodes and explainable routing. Preserve the bounded offline baseline and sealed replay. Prepare a separately approved, zero-spend live smoke.

## Progress
- 2026-12-26 — Verified clean local branch and accepted baseline c40e6a4.
- Completed — Separated and checkpointed examination, verification, challenge, repair, routing, deliberation and verdict stages.
- Completed — Added criterion sets, typed graph and timeline inspection, filings, provider safeguards and an expanded offline experiment.
- Validated — 48 backend tests and 12 browser tests passed. A disposable PostgreSQL instance preserved a baseline verdict through migration and a replacement process reused four completed nodes before sealing once.

## Discoveries and decisions
The sealed-result checkpoint survives a failure after computation, but the previous owner workflow had no intermediate durable state. Keep it as the final publication boundary. Use the confirmed SQL trial envelope as the authority, retain intermediate sealed updates per real graph node, and resume without crossing lease fences. The deprecated legacy graph remains a draft/advice compatibility path.

## Work and validation
Implement and exercise each slice locally. Run `make ci eval-smoke eval-offline`, OpenAPI drift checks, migration dry validation on PostgreSQL and browser regression before reporting. Prove a restarted worker reuses an intermediate checkpoint while a stale worker cannot change it.

## Recovery, artifacts and dependencies
Preserve prior migration heads, historical result readers, and local branch ancestry. Use compatible PostgreSQL tables with append-once durable node records, no new local model downloads, and contract tests using offline fake providers. External inference and isolation, stage-nine design, publishing and deployment are outside this approval.
