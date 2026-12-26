# Operating limits

## Development profiles

| Profile | How to start | Validation |
|---|---|---|
| A — Frontend and replay | `cd frontend && npm ci && npm run dev` | Chrome walkthrough with no API requests. |
| B — Backend | Install locked dependencies, run PostgreSQL migrations, start API and worker. Run `make ci`. | Offline backend tests and actual PostgreSQL browser workflows. |
| C — Live investigation | Owner workspace uses deterministic checks. Set the Groq key for the legacy advisory draft endpoint. | Live provider key and any external sandbox require owner configuration. |
| D — Research | `make eval-smoke` | Development-only labelled verifier corpus. Full experiments remain pending. |

## Trust boundaries

The bounded verifier interprets one comparison shape. It does not execute user source or enable network tools. The legacy providers can draft and review code, and their outputs have no adjudication authority. Owner write paths and repository inspection require a bearer token. There is currently one owner identity. Use TLS and enforce access and request bounds at the reverse proxy before public exposure.

This delivery excludes autonomous exploit development, vulnerability reproduction, and attack harnesses. Defensive reviews, bounded functional verification, and fail-closed verdicts are supported.

ZIP intake limits compressed input to 1 MiB, expanded metadata to 2 MiB, entries to 128 and analyzed Python files to 16 KiB each. It refuses special or encrypted entries, duplicate paths, and unsafe paths. Inventory is ephemeral until the owner selects and submits source. It shows direct import declarations rather than resolved build dependencies.

## Persistence and recovery

Owner cases use UUIDv7 identifiers, immutable confirmed inputs, transactional event sequences, idempotency keys, and 30-second bounded-work leases with fenced completion. After three failed claims the case stops. A stale worker cannot publish. Verification restarts a bounded deterministic task from its retained input. The cursor-based event stream returns retained events and ends. The browser polls owner case status. Continuous streaming, partial checkpoints inside a node, production load measurements, and authenticated data deletion/retention controls remain pending.

Appeals are linked successor cases with a corrected upper limit and a reason. One correction per completed Audit or Compare is supported. The original case and its verdict remain available. Each successor requires confirmation and independent verification.

## Scope still open

- General Python runtime verification, additional languages, remote sandbox onboarding, and external model validation.
- Unified provider gateway, inference execution ledger, reservation budgets, and research-safe cache invalidation.
- Full RDF/OWL ontology, hybrid retrieval, adjudicated precedent eligibility and evidence-correction lifecycle.
- Full defeasible-logic rule loader, broad symbolic verification, expanded argument graph and appeal categories.
- Live blind jury isolation, valid counterfactual ensembles, Bayesian reliability profiles, and controlled evaluation protocols.
- Full adaptive LangGraph trial lifecycle, graph workspaces, research/observability pages, and a broader demonstration collection.
- Deployment, owner-selected license, and production acceptance.
