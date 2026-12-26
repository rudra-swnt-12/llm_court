# LLM Court live intelligence readiness

The local `development/intelligence-upgrade` branch builds on the accepted bounded offline baseline `c40e6a4`. The owner backend, provisional inspection interface and offline evaluator are locally validated. The live provider adapter was tested with mock responses. External inference and deployment did not run. The comprehensive Stage 9 redesign remains deferred.

## Investigation lifecycle

1. The owner confirms an immutable source snapshot, a primary criterion and up to three additional versioned criteria for the same bounded function. A passing verdict requires each confirmed criterion to pass.
2. The Archivist records applicable ontology inferences and eligible precedent provenance. The Examiner examines the submitted source and scope. The Defense preserves the original or drafts a candidate through a trusted transform.
3. The Forensic Expert verifies the exact source against each criterion and records the evidence binding. The Prosecutor files challenges grounded in failed or unresolved evidence. The Repair stage independently rechecks a supported revision.
4. Routing records the selected profile, risk, complexity, uncertainty, disagreement signals and resource allowances. Summary, Standard, High Court and Custom can emit a reason for skipping synthetic jury assessments. The Judge applies deterministic proof obligations to the recorded evidence.
5. Each completed node persists an update and an event together under the worker lease. A replacement process reuses durable updates. The result seals once and remains inspectable with stable identities for agents, claims, arguments, evidence, policy, derivations, precedents, revisions, filings and verdicts.

The owner can file an objection or counterargument against the sealed record. A corrected-criterion, evidence-review or objection-review appeal links a new trial to the original. Invalidated and superseded precedents are excluded from future retrieval. The typed live and replay timelines use the same projection. The graph shows recorded actions and evidence.

## Validation

| Check | Observed result |
|---|---|
| `make ci eval-smoke eval-offline` | 48 backend tests, Ruff, mypy across 61 modules and five reference fixtures passed. |
| OpenAPI generation and frontend build | Generated definitions matched OpenAPI. TypeScript and Vite production build passed. |
| Local browser suite | 12 Playwright tests passed in 23.8 seconds with the local API, database and worker. Covered existing replay and owner flows, sealed repair, and custom criteria with an objection and graph inspection. |
| PostgreSQL migration | Upgraded the disposable database from `d472dc727c89` through the four readiness revisions to `b2d42fca910e`. Alembic found no schema drift. A seeded historical verdict survived. |
| Worker restart | One process persisted four stages. A replacement process reused them, completed the remaining five stages and sealed the same trial once. A repeated publication was rejected. |
| Remote transport | Full 12-assessment smoke passed with mocked HTTP, eight matched comparisons and 1,680 mock tokens. The live CLI rejected a run lacking the approved digest and free-tier confirmation before opening transport. |

## Offline research

The v2 study evaluates 12 held-out synthetic fixtures across 12 configurations. The development, calibration and held-out splits remain separate. The integrated and extended-verifier arms each matched 12/12 scoped outcomes, including two unsupported cases reported as inconclusive. The prior bounded reference matched 9/12. The integrated result had zero false acceptances on this set. Its descriptive 95% Wilson interval for scoped agreement was 75.8–100%.

The integrated arm produced six correct scored advisory recommendations, with six advisory abstentions. Matched presentation perturbations changed 3/24 recommendations. Identical-input repetitions changed 0/24. Both synthetic family reliability profiles had five calibration observations and returned `INSUFFICIENT_EVIDENCE`. Three of five failing inputs were eligible for repair and all three attempted repairs passed independent verification. The JSON results retain per-arm elapsed time and per-case errors, evidence availability and denominators. The fixtures support regression judgments about the bounded implementation. Independent external evidence would be needed for claims about model reliability or wider effectiveness.

## Inference and isolation

The gateway implements a versioned allowlist, digest-bound disclosure, persistent call and token reservations, scoped caching, bounded retry and timeout, reconciliation of provider-reported usage, and explicit quota and failure states. The smoke uses Groq GPT-OSS and Qwen on two fixed synthetic cases with 12 planned assessments. It caps retries at 24 total requests and 47,616 reserved tokens. Authorized spend is USD 0. Run the planner to generate the precise approval digest and disclosure manifest. The [live smoke proposal](M11-LIVE-READINESS-SMOKE.md) identifies models, account requirements and usage assumptions.

General Python execution requires a separately approved disposable remote sandbox. Its control plane must bind image and job digests, cap CPU, memory, process count, output and wall time, disable outbound networking and secret access, and provide isolated ephemeral storage, teardown evidence and authenticated results. See the [readiness controls](M3-READINESS.md) and [operating limits](../architecture/OPERATING-LIMITS.md).

## Comparison, compatibility and recovery

- The readiness commits add to the earlier development work from `main`, including owner-scoped trials, policy and evidence verification, replay, research and recorded/offline inference. The readiness delta itself adds the agent lifecycle, additive schema changes, functional inspection and approval-gated remote transport. This phase changes no package manifests or lockfiles.
- The four readiness migrations add node checkpoints, supplemental criteria, filings and precedent exclusions, and inference runs, reservations and cache data. Existing baseline records remain readable. Apply migrations before running the new worker or API. Cached generated API types include the new fields.
- For a local rollback, retain the development history and use the accepted baseline in a separate checkout against a preserved baseline database. Before any shared environment rollback, back up and verify a restore, then choose a compatible application and schema pair. Downgrading the schema can drop records created by the new features.
- Future work includes broader Python verification and ontology coverage, scaling and hosted operations, separately permitted live sandbox tests, owner-workflow integration of live agents, and larger independently labelled experiments. The preview model, account quotas and real response behavior remain unverified. [Milestone status](STATUS.md) and [requirement traceability](TRACEABILITY.md).
