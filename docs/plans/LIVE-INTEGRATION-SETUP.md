# LLM Court live integration setup

## You configure Supabase

1. Sign in to the [Supabase dashboard](https://supabase.com/dashboard) and create a separate **Free** project named `llm-court-auth-dev`. Use it for Auth only. LLM Court keeps its existing PostgreSQL and pgvector database.
2. In **Authentication → Sign In / Providers**, enable **Email** and **Confirm email**. Under the general Auth settings, disable **Allow new users to sign up** and **Allow anonymous sign-ins**. In **Authentication → URL Configuration**, enter the actual same-origin test application URL as **Site URL**. Allow only the exact redirect URLs you choose to use. [Auth configuration](https://supabase.com/docs/guides/auth/general-configuration) and [redirect URLs](https://supabase.com/docs/guides/auth/redirect-urls).
3. In **Authentication → Users → Add user → Create new user**, add two distinct controlled accounts, using inboxes you control and unique generated passwords. Intentionally confirm each fixture account after verifying the address is yours. If you do this through the dashboard, no SMTP setup is needed for the initial password-login tests. Keep ordinary email confirmation enabled. For a later confirmation-email test, configure a trusted SMTP sender and verify delivery separately. [Supabase Auth users](https://supabase.com/docs/guides/auth/users) and [SMTP](https://supabase.com/docs/guides/auth/auth-smtp).
4. In your project’s **Connect** dialog, copy the project URL and the **publishable** key (`sb_publishable_…`). You can also obtain the key in **Settings → API Keys**. The project’s service-role or secret key, JWT signing secret, and Supabase database password are unnecessary. [API key documentation](https://supabase.com/docs/guides/getting-started/api-keys).
5. Set `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY` in the backend environment. Keep `ENABLE_ACCOUNT_REGISTRATION=false`. Supply the two temporary test logins through protected runtime secrets for the validation runner, or enter them yourself in the same-origin application. Do not send test passwords in chat. Rotate these fixture passwords after validation.

## You configure Groq

1. In [Groq Console](https://console.groq.com/), select an organization on the Free plan with no paid fallback. Use its dedicated development project, or create `llm-court-dev` from the **Projects** menu if project creation is available on your plan. Confirm the chosen project can use the exact two model IDs on its **Models** and **Limits** pages. If you cannot isolate the key on a free-only project, leave execution disabled. [Projects and limits](https://console.groq.com/docs/projects) and [rate limits](https://console.groq.com/docs/rate-limits).
2. Select the development project. Open **API Keys → Create API Key**, name the key `llm-court-smoke`, and put it directly into your server secret manager as `GROQ_API_KEY`. For a temporary local smoke runner in zsh, use `read -rs 'GROQ_API_KEY?Groq development key: '` followed by `export GROQ_API_KEY`. Remove it from that shell with `unset GROQ_API_KEY` when finished. [Groq API Keys](https://console.groq.com/keys).
3. For per-user validation, use a separate user-owned test credential entered through **My Cases / Account → Groq provider settings**. The platform smoke key and the per-user credential have different execution paths.
4. Verify the proposed approvals with the dry-run plan. Account availability and free capacity need confirmation on the authenticated Limits page. A configured key does not open the execution gate.

## Backend environment contract

| Server setting | Value or source |
|---|---|
| `DATABASE_URL` | Existing private PostgreSQL application database DSN. Apply pending migrations to a disposable or validated development database first. |
| `SUPABASE_URL` | Project root HTTPS URL, without `/auth/v1`. |
| `SUPABASE_PUBLISHABLE_KEY` | Project publishable key. |
| `ENABLE_ACCOUNT_REGISTRATION` | `false`. |
| `OWNER_TOKEN` | Existing separate legacy administrator secret, needed only for that workspace and moderation. |
| `GROQ_API_KEY` | Dedicated free-only platform smoke key, supplied only to the one-shot runner. |
| `BYOK_ENCRYPTION_KEY` | A Fernet key kept separately from the application database. Required to store user credentials. |
| `ENABLE_BYOK_METADATA_CHECKS` | `false` for initial authentication validation. Enable separately only for the explicitly requested zero-token credential check. |
| `ENABLE_LEGACY_REMOTE_INFERENCE` | `false`. |
| `ENABLE_ACCOUNT_LIVE_INFERENCE` | `false` until the separately authorized account live trial. |
| `COURT_SMOKE_APPROVAL_DIGEST`, `COURT_SMOKE_FREE_TIER_CONFIRMED` | Leave unset for planning. After approval, set the exact returned digest and `yes` in the one-shot process only. |

Generate the BYOK encryption key once in a private terminal, from `backend`, using `uv run --offline --frozen python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())'`. Transfer the generated value directly to the server secret store. Keep a protected recovery copy. Keep values out of source, frontend `VITE_*` variables, chat, logs and run transcripts. For temporary file-based local configuration, use the repository's ignored `.env` with mode `0600`; do not put real values into `.env.example`.

## What Codex can validate independently

Codex can run migrations and test the browser, gateway, ledger, worker and authority paths with local fixtures and mocked HTTP. It can produce the exact live disclosure and resource manifests and compare them against the official catalog. Real Auth verification requires your two temporary accounts and Supabase configuration. The live smoke requires your separate explicit approval of its digest and confirmation of free capacity. Stage 9 and the larger live trial have their own approval boundaries.

## Running the controlled Auth browser check

Start the real FastAPI entry point `app.main:app` and worker against a disposable app database with both live inference settings disabled. Configure the test process as follows.

| Variable | Test process value |
|---|---|
| `COURT_DEV_API_ORIGIN` | Local API origin |
| `VITE_ENABLE_OWNER_UI` | `true` |
| `COURT_E2E_MULTI_USER` | `1` |
| `COURT_E2E_REAL_SUPABASE` | `1` |
| `COURT_E2E_ALICE_EMAIL`, `COURT_E2E_ALICE_PASSWORD` | First controlled test account, injected at runtime |
| `COURT_E2E_BOB_EMAIL`, `COURT_E2E_BOB_PASSWORD` | Second controlled test account, injected at runtime |

From `frontend`, run `npm test -- --trace off --grep 'isolates cases and unlocks Human Jury'`. Use a regular terminal without HTTP debug logging. The test fixtures publish their locally created demonstration case and withdraw it afterward. Supabase receives the two sign-in requests and the corresponding identity-verification requests. Application records stay in the disposable local database.
