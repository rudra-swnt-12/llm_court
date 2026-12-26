# LLM Court live integration and validation

The development branch builds on the accepted limited-extension checkpoint `af25153`. This phase prepared actual provider transport for the existing judicial stages and owner credentials, validated the end-to-end paths with mock providers, and left real inference and Stage 9 gated.

## Account inference and authority

An owner can preview the full JSON that would be sent, the exact endpoint and model, and the total request/token envelope. Authorizing that specific digest and affirming free-only capacity can queue the same unconfirmed case. The server flag is off by default. The saved consent binds the owner, credential version, candidate data, registry, prompts and structured response contract. Rotating or deleting the account credential invalidates further requests. The administrator’s smoke key is never consulted for this path.

| Judicial role | Default live assignment | Role and authority |
|---|---|---|
| Examiner | `openai/gpt-oss-20b` | Advisory assessment of criterion coverage or ambiguity. |
| Defense | `openai/gpt-oss-20b` | Advisory assessment of supportable behavior and suggestions. Deterministic candidate preparation remains in the graph. |
| Prosecutor | `qwen/qwen3.8-27b` | Advisory challenge using the bounded deterministic gate summary and first observed mismatch, when present. |
| Jury | Both model families | Independent baseline, identical-input repeat and framing variant. Incomplete Jury blocks disclose status and usage only. |
| Judge | `qwen/qwen3.8-27b` | Advisory review of the verified scope and recorded gate summary. The trusted Judge decides the sealed verdict. |
| Archivist, Lex, Forensic Expert and Repair | Existing local paths | Ontology and applicable policy, trusted verification, independent repair and evidence binding. No provider authority. |

The configured account model preference selects the first model family and the other family fills the complementary assignments. Private live assessment receipts remain separate from owner replay and public exports. Live assessment does not invoke tools or execute candidate code. A bounded account run reserves up to ten requests, no provider retries and 19,840 tokens. Each attempt is checked against case consent and the account’s daily count, token exposure and rolling admission limits. Unknown provider usage holds the original reservation. After a worker interruption, uncertain slots remain visible and are never sent again. Existing case pause and cancellation fencing stops further disclosure.

The five research mechanisms remain available in the offline path. Live framing and repeat measurements are reported separately from synthetic scores. Synthetic Bayesian history now uses the case owner's labels and deduplication scope. Real model reliability requires separately gathered labelled evidence. Bounded Python verification also gained a versioned static integer-literal pattern matcher with an explicit wildcard default. Guarded or unsupported patterns continue to abstain.

## Observed checks

| Area | Result |
|---|---|
| Backend and frontend | 59 tests, Ruff, mypy, generated OpenAPI drift check, TypeScript/Vite build, five offline reference cases and the frozen 12-case held-out experiment. |
| Browser | 15 Playwright tests against PostgreSQL, FastAPI and the worker with mocked Supabase. Covered account/session behavior, tenant denial, public withdrawal, blinded Jury, community evidence, credential configuration and exact disabled-live preview. |
| PostgreSQL | Migrations `e61f92a3647b` and `f053d87ce1a1` applied. Four prior calibration rows survived with zero ownership mismatches; the earlier historical verdict survived. RLS is enabled on both new live tables and Alembic detected no drift. |
| Platform smoke | Mock HTTP returned 12 valid assessments, eight matched candidate pairs, 1,680 provider-reported fixture tokens and zero holds. |
| Account judicial path | Mock HTTP sent exactly ten approved payloads and reported 1,400 fixture tokens, with zero holds in the successful trial. The same accounting and verdict were reproduced against a freshly migrated PostgreSQL database. All mock recommendations supported the candidate, but trusted verification retained the failing verdict. |
| Budget recovery | Mock timeout consumed one reservation and held its estimated tokens. A second same-owner run was blocked by the daily budget, a separate account remained isolated, and stale credential versions were rejected. Recovery did not resend an uncertain graph slot. |
| Actual external usage | 0 Supabase identity checks, 0 Groq inference requests, 0 provider tokens and USD 0 spend. External credentials, exact account quota and live authorization remain pending. |

## Verification and approval gates

1. Configure the two controlled Supabase accounts, project URL and publishable key, with registration closed. Run the protected Auth exercise over a disposable application database. [Setup runbook](LIVE-INTEGRATION-SETUP.md).
2. Confirm free-only Groq capacity for both proposed model IDs and separately approve the [blinded smoke proposal](LIVE-JURY-BLIND-SMOKE.md). The smoke runner can report genuine latency, structured results and actual usage only after an authorized run.
3. After a successful smoke, prepare a separate authorized end-to-end case from a sanitized functional example. Select the account credential and approve its newly computed exact disclosure. Review resulting account receipts against the sealed verdict.
4. Stage 9, hosted Auth validation, an independent live calibration cohort, broader Python runtime verification, and arbitrary remote execution remain open. No empirical superiority claim follows from local mocks or the proposed smoke.

See [M0–M12](STATUS.md) and the [168-item requirement traceability matrix](TRACEABILITY.md).
