# Groq server configuration and later validation

## Dedicated owner key

Provision a dedicated Groq project key in an account configured for free capacity. Save the value as `GROQ_API_KEY` using the server or one-shot runner's secret manager. Inject it into the process environment only. For a local terminal using zsh, enter it through a silent prompt so the value stays out of command history.

```sh
read -rs 'GROQ_API_KEY?Enter the Groq project key: '
export GROQ_API_KEY
```

Keep `ENABLE_LEGACY_REMOTE_INFERENCE=false`. Leave `COURT_SMOKE_APPROVAL_DIGEST` and `COURT_SMOKE_FREE_TIER_CONFIRMED` unset during planning. From `backend`, run:

```sh
uv run --offline --frozen python -m app.research.live_smoke
unset GROQ_API_KEY
```

The planner prints a disclosure digest and makes zero provider requests. After separate approval, a one-shot process will require that precise digest in `COURT_SMOKE_APPROVAL_DIGEST`, `COURT_SMOKE_FREE_TIER_CONFIRMED=yes`, the server-side key, and the explicit `--execute` flag. Keep the output private unless separately approved for sharing. A retry after an initialized run requires a fresh run ID and a freshly approved digest.

## Assignments and budget

| Assignment | Model | Requests |
|---|---|---|
| Independent blinded assessment, GPT-OSS family | `openai/gpt-oss-20b` | 6 scheduled, up to 12 including retries |
| Independent blinded assessment, Qwen family | `qwen/qwen3.8-27b` (preview) | 6 scheduled, up to 12 including retries |
| Archivist, Examiner, Defense, Forensic Expert, Prosecutor, Repair, Judge and Human Jury | Existing local or human path | 0 external calls |

The later smoke covers two synthetic cases, each with baseline, unchanged repetition and a matched presentation variant. It allows up to 1,600 input and 384 completion tokens per request, at most four local requests per model per minute, 24 requests and 47,616 reserved tokens total. Each model needs up to 23,808 tokens and 12 requests of free daily capacity, with capacity for four requests and up to 7,936 reserved tokens in an active minute. Groq currently lists 10 RPM, 100 RPD, 8,000 TPM and 200,000 TPD for the two model IDs on its free plan. Verify quotas, split input/output limits if present, remaining organization capacity, preview availability and absence of paid fallback in the actual account before any run. No live request or spend has been approved. [Groq model catalog](https://console.groq.com/docs/models), [structured outputs](https://console.groq.com/docs/structured-outputs), [rate limits](https://console.groq.com/docs/rate-limits).

## Personal BYOK settings

Generate a Fernet key in the protected server environment and provision it separately from the database as `BYOK_ENCRYPTION_KEY`. The documented generator is `python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())'`. Run it only in a private terminal or transfer its result directly to your secret manager. Keep a protected recovery copy. Replacing the encryption key without re-encrypting stored credentials requires users to replace them.

BYOK writes are owner-scoped and return only state, model preferences and usage counters. `ENABLE_BYOK_METADATA_CHECKS` defaults to false. When separately enabled, explicit user confirmation permits one authenticated Groq model-metadata GET, with up to three daily checks per account and at least a minute between checks. This endpoint sends the user credential to list available models and checks the selected model ID locally. It consumes zero inference tokens. Case runs remain offline. Per-user inference limits are stored for later integration. Human and community submissions never invoke this path. [Groq model API](https://console.groq.com/docs/api-reference#models).
