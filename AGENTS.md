# LLM Court

Evidence-grounded multi-agent code verification. Name is fixed: LLM Court.

## Read first
- LLM_COURT_CODEX_MASTER_PLAN.md (§2 rules, §7 contracts, your milestone in §9)
- docs/spec/supplementary-directive.md
- docs/plans/STATUS.md
- docs/spec/ (read only the sections your milestone lists)

## Rules
1. Never fabricate results, scores, reliability figures, evidence, traces or ontology relations. Synthetic data is labelled `synthetic: true` in data and on screen.
2. A tool that did not run is `NOT_RUN` or `EXECUTION_FAILED`, never `PASS`.
3. No LLM output can set a final verdict, mutate a policy, or call an unrestricted tool.
4. Revision or budget exhaustion never produces acquittal.
5. Never execute user or model code inside the API process or on a developer's host outside a sandbox.
6. No local LLM weights, Ollama, CUDA or GPU dependencies. The small FastEmbed embedding model on the backend is allowed.
7. API keys stay server-side. Never commit, log or print them. Never send user code to a provider the data policy does not allow, including on failover.
8. No paid action, external deployment or account creation without Rudra's explicit approval.
9. Preserve working behaviour; refactor before rewriting; record removals and why.
10. Mocked tests and live evaluations are reported separately.
11. No hidden chain-of-thought is exposed or invented. Show recorded arguments, structured outputs, tool results and derivations.

## ExecPlans
For any milestone or multi-file change, write an ExecPlan as described in
.agent/PLANS.md and keep it updated while you work.

## Commands (keep accurate; update when they change)
- Backend install: cd backend && uv sync --frozen
- Tests: make test
- Lint and types: make check
- Everything CI runs: make ci

## Conventions
- Python 3.12, uv, Pydantic v2, SQLAlchemy 2, Alembic; TypeScript strict.
- Model IDs only in the model registry config.
- Every state change writes its event in the same transaction.
- Judicial core modules are pure.
- Small commits, message "M<N>: <what>". Never commit secrets.
- Done means the milestone's acceptance commands pass and their output is in the report.
