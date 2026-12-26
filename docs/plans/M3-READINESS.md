# Remote inference readiness

## Purpose and interfaces

Preserve the offline gateway and add a separately gated, OpenAI-compatible transport for the research smoke. Use `app/services/providers/approved_models.json` as a server-side registry. The owner worker remains offline and has no path to this remote transport. Live requests require a matching immutable disclosure charter and an approved request hash from built-in sanitized fixtures.

## Progress and decisions

- 2026-12-26 — Implemented provider/model/version registry, distinct-family validation, bounded response schema and payload checks, isolated non-redirecting HTTPS transport, read deadline, controlled retries and safe error status.
- 2026-12-26 — Added persistent request reservations, actual usage settlement, conservative holds when usage is unavailable, persistent quota wait, optional run/version-scoped structured cache and independent cache bypass.
- 2026-12-26 — Prepared a plan-only smoke CLI and simulated all twelve scheduled calls with a mock transport. No live call, disclosure, spend, or deployment.

A request is reserved before transport. Uncertain billing is never refunded on transport failure. Cancellation stops before sending or prevents later publishing of a response. Once a provider has accepted a request, cancellation cannot retract it. The Groq organization can be shared by other clients, so the local cap does not prove remote availability. The developer must confirm zero-cost account settings and approval separately. Timeout and provider failure remain explicit outcomes.

Run `uv run --offline --frozen python -m app.research.live_smoke` from `backend` to print the exact charter and digest. Default mode is local planning only. Do not enable the execution gate until separate approval. See [the smoke proposal](M11-LIVE-READINESS-SMOKE.md).

## Isolation requirements

No candidate Python runs on the API host or in the inference provider. The smoke uses the verified AST comparison/interpreter only. A future runtime sandbox needs a dedicated per-run sandbox identity, non-root process and read-only source mounts, no ambient secrets, outbound egress disabled by default, network and filesystem access explicitly approved, and enforced CPU, memory, process, output and wall-clock caps. Record a pinned runtime image, source hash, criterion digest, run ID, response status, and verifiable receipt tied to the same isolated job. A fixture receipt, compromised receipt, incomplete output, or missing response cannot establish a PASS. Validate the approved sandbox using benign isolation checks before enabling any user source execution.
