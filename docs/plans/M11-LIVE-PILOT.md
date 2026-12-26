# Proposed live research pilot

**Status** — Prepared for review. No live execution or spend is authorized.

## Scope

Run the held-out functional evaluation under the frozen manifest after independent label review. Start with a small paired pilot and count all abstentions, unknown checks, provider failures, and budget exits. Include deterministic verification, single advisory baseline, integrated trial and selected ablations. Evaluate verification outcomes separately from jury sensitivity and model reliability. Synthetic offline results do not establish provider behavior or population-level accuracy.

## Required access

- Two owner-approved model families on permitted providers. Validate exact model and version metadata and structured responses. Prefer an existing Groq account and a separately approved OpenAI-compatible adapter if they meet the diversity requirement.
- Explicit approval to disclose the sanitized benchmark source and confirmed inputs. Only the trial's blind payload is eligible. Do not disclose held-out labels, reliability history of other jurors, owner records, or private user artifacts.
- The initial pilot can use the current verifier, without remote execution. Any arbitrary untrusted execution requires separate approved isolation, provenance validation and budget.

## Planning bounds

Start with at most 12 paired cases, two anonymous jurors per case, one neutral run, one unchanged repeat and one controlled presentation variant. Allow at most 72 jury calls, 12 optional advisor calls and 12 retry calls across the pilot. Subject to provider review, cap each call at 2,500 input plus 500 output tokens. This gives an upper bound of 96 model calls and 288,000 combined tokens across approved arms. Reserve the entire cap before running and stop when any call, token, provider or calendar limit is met. Model availability, prices, rate limits, sandbox requirements and estimated spend must be verified against the owner's approved accounts immediately before a live run.

**Current maximum authorized live spend is 0.** Record a currency and nonzero maximum only if the owner explicitly approves it and only after account-specific pricing is confirmed. An inability to reserve within an approved plan stops the run. The paired protocol may be reduced if token or request allowances are lower than these planning caps.

## Outputs

Produce a pinned manifest and run IDs, recorded input/output and cost usage metadata within the approved disclosure scope, matched-case results and denominators, failure categories, paired uncertainty, unchanged-input noise floor and sensitivity summaries. Preserve strict separation between simulated, offline and live results. A small pilot is an integration and protocol check. It cannot support an accuracy, debiasing, or calibration claim for a wider population.
