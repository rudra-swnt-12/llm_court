# Live intelligence smoke proposal

**Approval status — plan and mocked integration only. Authorized spend remains USD 0.**

## Exact proposed configuration

| Provider | Model ID | Family | Setting |
|---|---|---|---|
| Groq Cloud | `openai/gpt-oss-20b` | GPT-OSS | Structured outputs, low reasoning |
| Groq Cloud | `qwen/qwen3.8-27b` | Qwen | Structured outputs, reasoning disabled. Preview model suitable for this smoke only. |

Both requests use the configured Groq HTTPS chat-completions endpoint. The required credential is one server-side `GROQ_API_KEY` from an owner-approved, confirmed free-tier project. Groq documents strict schema support for both IDs, but account availability and exact limits must be verified before approval. A dated registry label describes the configured catalog, not a guarantee of a vendor-pinned checkpoint. The adapter validates the response model ID and omits reasoning fields from records. [Groq model catalog](https://console.groq.com/docs/models) and [structured outputs](https://console.groq.com/docs/structured-outputs).

The provider data boundary is the exact public synthetic payload listed by the code in `app/research/live_smoke.py`: two trivial hand-authored eligibility comparison cases, the explicit integer domain and cutoff, anonymous candidate aliases and one non-substantive presentation field. No private repository content, owner records, hidden labels, unrelated files or arbitrary user input is eligible. The disclosure charter hashes each approved request. The baseline and unchanged repetition share the same payload and are independently transmitted only after approval.

## Smoke protocol and budgets

Two cases × two model families × three variants = **12 planned assessments**. Each family receives a baseline, unchanged repetition, and matched presentation variant. Blocks seal together before decisions are reported. Responses must decode to the requested schema and exactly cover aliases. Token usage is reconciled from provider-reported input/output/total counts. Quota, timeout, cancellation, wrong model, malformed output or usage failure remain explicit. A partially received block reports states and usage but withholds assessments.

Cap each reservation at 1,600 input and 384 completion tokens. Allow at most one eligible retry per assessment, **24 calls and 47,616 total reserved tokens**. Limit locally to four requests per model per minute and separate case blocks by 61 seconds. This is conservative relative to the published sample free-tier limits of 10 RPM, 100 RPD, 8,000 TPM and 200,000 TPD per selected model. Actual organization limits and remaining shared usage may differ. Preserve the provider's rate-limit cooldown and stop rather than switch to another plan or model. [Groq rate limits](https://console.groq.com/docs/rate-limits).

With confirmed free capacity, estimated charge is USD 0. At the published paid reference rates on 2026-12-26, the capped request envelope would cost about USD 0.039 before any applicable taxes. That reference is **not an authorized budget**. No paid fallback is allowed. Confirm billing and caps in the account before proposing execution. GPT-OSS 20B is listed at USD 0.17 input / 0.36 output per million tokens and the Qwen preview at USD 0.80 / 4.00. [Groq model pricing](https://console.groq.com/docs/models).

## Approval gate and expected output

Run the planner without `--execute` to inspect the stable approval digest. Execution later requires an explicit approved digest, free-tier attestation, and the server-side key. No normal owner trial can invoke the remote transport. No execution permission is requested or assumed by this report.

The smoke validates transport, request disclosure, structured outputs, model identity, usage, and matched-pair collection. It cannot support claims about model quality, improved debiasing or production reliability. The larger 12-case pilot remains a later planning framework. Remote Python execution is a different approval gate and remains disabled.
