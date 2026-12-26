# LLM Court external service validation

This validation starts from `e9e9ba4`. It configures local development secrets, exercises hosted Supabase identity against disposable PostgreSQL, and verifies the Groq model catalog without inference. Provider calls for this phase were two password sign-ins, their two corresponding Supabase identity checks, one read-only Supabase settings check and one authenticated Groq model-catalog request.

## Protected configuration and recovery

- The backend’s Git-ignored secret environment is set to mode `0600`. The supplied Supabase URL pointed to the REST API. It was normalized to the HTTPS project root so the existing Auth adapter can use `/auth/v1`. Existing unrelated settings were preserved. Validation used a process-specific local database URL and did not replace the application database setting.
- The Supabase publishable key and dedicated Groq key are loaded on the backend. The test passwords were injected only into the validation process. The configured platform Groq key was never used as a BYOK fallback.
- A Fernet key was generated because no existing key was configured. A local encryption/decryption round trip passed. A recovery copy was stored and read back in the macOS login Keychain as **LLM Court BYOK recovery**, account **development/intelligence-upgrade**. No credential value is included in this report or in Git.
- If the environment file is lost, recover the exact existing key from the login Keychain into the protected backend secret store without displaying it. Restore the encrypted credential database and its original key together. Verify decrypting a known ciphertext or credential fixture before enabling live use. For a move to a new machine, transfer the existing key through an approved encrypted secret manager with independent recovery access. Generating a replacement key alone will not decrypt earlier BYOK records.
- Hosted Supabase returned `disable_signup=true`, email provider enabled, and automatic email confirmation disabled. LLM Court registration, BYOK metadata calls from the UI, legacy inference, and account live inference remain disabled.

## Hosted Supabase and tenant isolation

Both controlled users signed in through hosted Supabase and were mapped to distinct local tenant accounts. The following 11 validation groups passed against a freshly migrated disposable PostgreSQL database.

| Group | Observed result |
|---|---|
| Controlled account 1 | Password login and authoritative user lookup passed, yielding an HttpOnly, Secure, SameSite=Strict application session. |
| Controlled account 2 | The same login and cookie controls passed for a distinct identity. |
| Registration and origin boundary | Anonymous registration was rejected, unauthenticated profile access was denied, and a cross-origin authenticated write was rejected. |
| Ownership, history and isolation | Both tenants could reuse one client idempotency key without sharing a case. Private history, case controls, graph, intelligence, trial details, timeline, stream, filings and exports rejected the other tenant. |
| Precedents and calibration | The other tenant’s sealed result did not appear in precedent retrieval. The second tenant started without the first tenant’s calibration and gained observations only after its own verified case. |
| Publication and access | Only the owner could approve the preview digest. Guests could access the published projection and its graph, replay and export. The private owner trial remained inaccessible to the other account. |
| Human Jury | The other signed-in user and guests could not see the first assessment before independent participation. Duplicate submission was rejected. |
| Community participation | An owner could review an objection, and an independently corroborated source-bound counterexample linked to sealed evidence. The other account could not review or corroborate it, and community actions did not change the verdict. |
| Withdrawal | Removed public listing, case, graph, replay, export and community access. The owner retained access to the private case. |
| Encrypted BYOK isolation | A disposable credential fixture was stored encrypted, read back only on the server, unavailable to the other account, and removed after the test. This check did not use the real Groq key. |
| Logout and revocation | Both users signed out. Replaying either previously issued application cookie failed, and the backing session row was removed. |

## Groq non-inference assessment

The dedicated API credential successfully authenticated a read-only model-catalog request. Both models were listed active.

| Model | Catalog context | Maximum completion | Structured output |
|---|---:|---:|---|
| `openai/gpt-oss-20b` | 131,072 | 65,536 | Official strict JSON Schema support. |
| `qwen/qwen3.8-27b` | 131,072 | 16,384 | Official strict JSON Schema support. Preview model. |

The strict response contract is covered by the existing local mock tests. Actual provider adherence and latency are acceptance criteria for the gated smoke. The model catalog returned neither the organization’s billing tier nor remaining request/token capacity. The signed-in Limits and Billing views are required for that assessment. Groq’s published Free Plan figures for both models are 10 requests/minute, 100/day, 8,000 tokens/minute and 200,000/day, subject to project- and organization-specific limits and current usage. Confirm at least 12 requests and 23,808 tokens of daily headroom per model plus 4 requests and 7,936 tokens of usable active-minute capacity per model. [Groq structured outputs](https://console.groq.com/docs/structured-outputs), [Groq rate limits](https://console.groq.com/docs/rate-limits), [Groq projects](https://console.groq.com/docs/projects), [Groq billing](https://console.groq.com/docs/billing-faqs).

## Smoke disposition

The regenerated canonical manifest is byte-identical to the previous plan. It schedules **12 requests**, caps attempts at **24**, caps reserved tokens at **47,616**, and authorizes **USD 0**. Its digest is:

```text
92aed834dc1709e590068c9a57c8e4f6c18af5b48a9032b27c496e24763038c8
```

Live inference usage for this phase is **0 requests and 0 tokens**, with **USD 0** inference expenditure. Dedicated platform smoke, per-user live trial and Stage 9 remain separately gated. Once the user confirms the private Groq project has free capacity and approves the exact smoke digest, the smoke can run. An end-to-end live case will be prepared only after that run passes and will require its own approval. [Smoke proposal](LIVE-JURY-BLIND-SMOKE.md).

## Regression checks

59 backend tests, the offline reference and held-out studies, type and lint checks, OpenAPI schema drift check and TypeScript/Vite build passed. All 15 Chromium tests passed against the same schema and local worker with mocked external services. Alembic reported no new schema operations after the disposable PostgreSQL migration. No runtime code change was required for this validation.
