# Live inference and tenant-auth validation execution plan

## Purpose and orientation

Validate the existing Supabase Auth boundary, add account-bound advisory calls to the existing LangGraph stages, and preserve independent evidence and policy authority. The exact approval manifest is part of the provider adapter. No call requires attaching a platform key to a user investigation.

## Progress

- [x] Verified branch ancestry at the accepted `af25153` checkpoint and checked official provider documentation.
- [x] Added owner-bound calibration reads and deduplication. Revalidated existing observations after migration.
- [x] Implemented exact payload previews, explicit owner authorization, per-user admission controls and durable stage receipts.
- [x] Prepared a plan-only smoke with exact model assignments and approval digest.
- [x] Exercised the integration with mock provider HTTP and a disposable PostgreSQL migration and browser environment.
- [ ] Validate hosted Supabase Auth using two controlled accounts once provided.
- [ ] Execute the blinded smoke only after a matching explicit approval and free-only capacity confirmation.

## Decisions and discoveries

- The prior synthetic history query mixed accounts. The migration uses each historical observation’s case owner and now scopes both reads and duplicate clusters.
- An approval binds the owner ID, credential version, model registry and exact ordered outbound payloads. Live role responses never become admissible evidence or change the sealed result.
- Account-qualified live runs never use the administrator key. Per-user accounting includes known usage and held ambiguous reservations. A reclaimed slot is not sent again if prior dispatch is uncertain.
- The smoke and account judicial trial use different approvals. An initial smoke success is required before preparing the separately approved end-to-end live case.

## Work and acceptance

Run `make ci eval-smoke eval-offline`, verify OpenAPI generated types, run the frontend build and Playwright with mocked Auth and a disposable database. Exercise stale digest, tenant denial, controlled quota pacing, model response validation, independent Jury locking, interrupted-request recovery and local authority. Validate the PostgreSQL migration on seeded earlier data and report actual results separately from plans.

## Recovery

Preserve snapshots, accounting attempts and any uncertain holds. Approving a case also queues it in one database transaction. If a worker loses the lease mid-dispatch, the replacement retains the uncertainty status and continues deterministic adjudication. Retry the platform smoke only under a fresh run identifier and explicit new approval.

## Artifacts and remaining setup

Use the [external setup runbook](LIVE-INTEGRATION-SETUP.md) and [blinded smoke proposal](LIVE-JURY-BLIND-SMOKE.md). Stage 9 remains separate.
