# Blinded Jury smoke approval

**State: completed. Actual expenditure: USD 0.**

The approved run completed with 12 schema-valid responses and no retries. See the [live results and accounting](../research/LIVE-JURY-BOUNDARY-SMOKE-V2.md). The following is the original approved plan.

This is a separate platform runner. It sends two hand-authored eligibility comparisons with anonymous candidate aliases, integer criterion and presentation field. The snippets and exact ordered payload hashes are built in. No private repository material, owner data, previous assessments, expected labels, tools or user identifiers are sent.

| Assignment | Model ID | Reasoning | Planned calls | Maximum attempts |
|---|---|---|---|---|
| Independent Jury A | `openai/gpt-oss-20b` | Low | 6 | 12 |
| Independent Jury B | `qwen/qwen3.8-27b` | None, preview | 6 | 12 |
| Examiner, Defense, Prosecutor, Judge, Forensic Expert, Lex | Local / outside this smoke | None | 0 | 0 |

Each model receives a baseline, byte-identical repeat, and framing-only comparison for each case. The paired cases, model identity, full strict-schema payload, order, attempt policy and 61-second inter-case interval are bound into the charter. The retry policy permits only a single retry for each eligible HTTP 502, 503 or 504. Rate limits, invalid responses and timeouts are explicit and can stop the run. The runner never substitutes another model. Reserved maximum is 1,600 input plus 384 output tokens per attempt, **47,616 total** across 24 attempts. The largest current serialized input estimate is **1,394** including a conservative framing allowance. Per model and organization, confirm at least 12 remaining requests per day and 23,808 tokens per day. Active-minute headroom must cover four local requests and 7,936 reserved tokens per model. Verify any separate input/output limits and organization-wide shared usage.

The official Free Plan table currently lists 10 requests/minute, 100/day, 8,000 tokens/minute and 200,000/day for both models. The current project’s entitlements, remaining quota and zero-cost plan cannot be verified without your account access or confirmation. Both models support strict structured outputs. Both advertise a 131,072-token context. GPT-OSS publishes approximately 1,000 tokens/s and a 65,536-token maximum output. Qwen publishes approximately 450+ tokens/s, a 16,384-token maximum output and preview status. Vendor speed figures are not observed latency for this application. [Groq rate limits](https://console.groq.com/docs/rate-limits), [strict structured outputs](https://console.groq.com/docs/structured-outputs), [GPT-OSS model card](https://console.groq.com/docs/model/openai/gpt-oss-20b), [Qwen model card](https://console.groq.com/docs/model/qwen/qwen3.8-27b).

## Acceptance and approval

1. Receive 12 complete schema-valid results covering the assigned aliases and exact configured model IDs. Report eight matched candidate/model pairs and match both unchanged and framing conditions to their baseline independently. No agreement-rate threshold is used to infer quality.
2. Reconcile every successful response against provider-reported usage and retain an explicit uncertainty hold where accurate usage is missing. Persist actual attempts and observe the configured caps and pacing.
3. Keep incomplete block recommendations private, preserve explicit failure states, and consume USD 0. Record observed latency and output failures independently of verdict correctness.

Current run ID `boundary-smoke-v2` and approval digest:

```text
92aed834dc1709e590068c9a57c8e4f6c18af5b48a9032b27c496e24763038c8
```

Run `uv run --offline --frozen python -m app.research.live_smoke` from `backend` to reproduce the plan. Execution remains gated on your separate approval of the exact digest, confirmation of free capacity, `GROQ_API_KEY` in the one-shot runtime, and `--execute`. The runner checks `COURT_SMOKE_APPROVAL_DIGEST` and `COURT_SMOKE_FREE_TIER_CONFIRMED=yes` before constructing the provider client. Update the run ID and obtain a fresh digest and approval if a started smoke must be repeated.
