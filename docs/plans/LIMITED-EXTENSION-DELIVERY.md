# LLM Court limited multi-user extension

The development branch preserves the validated readiness checkpoint at `8638f94`. The extension adds private account workspaces, explicit publication and bounded case-level community participation. It preserves the existing LangGraph worker, four profiles, verification authority, synthetic research and offline guided replay.

## What is available

- Supabase-backed email authentication through FastAPI, same-origin HttpOnly sessions, profile settings, personal case history and account-scoped verification and precedents. Public registration is off by default. The legacy administrator retains access to the historical workspace and moderation.
- Private-by-default investigations. Owners can preview, approve and withdraw the public projection of a sealed case. Guest search, export, replay and case graphs read from that projection. An owner may explicitly include source. Owner-only routes continue to protect full case data.
- Write-only encrypted Groq credentials, isolated model preferences, request and token ceiling configuration, and account-scoped credential validation usage. Optional metadata validation is separately disabled by default. Owner and community trial activity performs zero live inference calls.
- Independent Human Jury assessments, typed objections, proposed evidence and moderation. Jury outcomes remain hidden from visitors and from signed-in jurors who have not yet submitted to that target and round. Owners can open another round, review objections or request a linked retrial. A community counterexample can be corroborated by a fresh trusted check and linked to existing sealed evidence. Unsupported proposals stay explicitly inconclusive.
- Functional account, publication and community interfaces, including execution, knowledge, argument and revision views for each public case. The opt-in bounded Boolean verifier now supports membership in static integer tuples and lists under its own versioned profile.

## Local validation

| Area | Observed result |
|---|---|
| Backend suite | 54 tests passed, with Ruff and mypy across 71 application modules. |
| Authentication and tenant isolation | Mock Supabase email registration/login, logout revocation, same-origin writes, strict cookies, per-account idempotency, owner-only graph/replay/export/control and tenant-specific precedents passed. The browser account suite checked closed registration, write-only BYOK and logout. |
| Publication and community | Guest projection, withdrawal, publication digest, Jury blinding across two accounts and rounds, duplicate rejection, objection review, linked trial, corroboration against sealed evidence, reporting and moderator hiding passed. The browser flow exercised independent Jury submission and verified the public route returned 404 after withdrawal. |
| Migration and direct RLS | Historical verdict preserved, private ownership assigned, zero seeded publications, no Alembic drift, and zero rows visible through a temporary SELECT-granted PostgreSQL non-owner role. [Migration report](LIMITED-EXTENSION-MIGRATIONS.md). |
| Frontend and offline | 14 Playwright tests passed with isolated PostgreSQL, application worker, local Chrome and mocked Auth. Public workspaces fit 1440, 1280, 768 and 390 px in both themes. TypeScript/Vite build and generated OpenAPI drift checks passed. Offline research still matches 12/12 frozen held-out outcomes and the five reference smoke cases passed. |
| External calls and spend | No live Supabase account connection, Groq inference call, remote execution, paid action or deployment. |

## External setup and open limits

- Provide your Supabase project URL and publishable key through the server environment. Configure email confirmation and an authorized mail sender, keep unrestricted signups disabled, and use existing confirmed test accounts first. App sessions expire after eight hours and can be revoked in the app. Remote Supabase account disablement is not propagated to already-issued app sessions. Production needs a shared login limiter and TLS/proxy checks. [Supabase setup](SUPABASE-SETUP.md).
- Supply the dedicated Groq key only as the server-side `GROQ_API_KEY` secret when preparing for live validation. Credential metadata checks and inference stay separate. User-selectable inference budgets are stored. Actual BYOK call/token reconciliation and owner-agent inference remain gated for the next phase. The two-family smoke uses GPT-OSS and Qwen, with 12 planned assessments, up to 24 attempts and 47,616 reserved tokens. Budget remains USD 0 and actual free capacity has to be confirmed. [Groq configuration and approval](GROQ-EXTENSION-SETUP.md).
- Proposed tests operate within confirmed integer/Boolean scope. This phase does not provide general Python execution, new authoritative evidence in an already sealed verdict, production hosting, or the comprehensive Stage 9 redesign. The roadmap and acceptance gaps are recorded in [M0–M12 status](STATUS.md) and the [155-item traceability matrix](TRACEABILITY.md).

## Reproducing locally

Run `make ci eval-smoke eval-offline`, `./scripts/api-types.sh --check` and `npm run build` from the repository root and frontend as appropriate. For the browser suite, use a disposable PostgreSQL database at current Alembic head. From `backend`, run `PYTHONPATH="$PWD" uv run --offline --frozen uvicorn --app-dir tests browser_auth_fixture:app --host 127.0.0.1 --port 42804` and start `uv run --offline --frozen python -m app.investigations.worker` against the same database. The Auth fixture is only for local testing. Use `COURT_DEV_API_ORIGIN=http://127.0.0.1:42804`, `VITE_ENABLE_OWNER_UI=true`, `COURT_E2E_MULTI_USER=1` and a matching disposable `OWNER_TOKEN` / `COURT_E2E_OWNER_TOKEN` for the frontend `npm test` run. Set `PLAYWRIGHT_BROWSER_CHANNEL=chrome` if using installed Chrome.
