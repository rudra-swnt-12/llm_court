# Connected Vercel operation

Keep the existing Vercel project and production domain. Start with a protected Preview. Build the checked-out release with `scripts/stage-vercel-serverless.sh <commit> <new-directory>`; the staging tree contains only tracked application source and build inputs. It contains no local `.env`, native database or build cache.

## Credentials and environment

| Credential or setting | Where to configure it |
| --- | --- |
| Migration and backup PostgreSQL connection | Use the existing Supabase administrator through the session pooler on port 5432 over full TLS verification. Keep it in an operator-controlled secret store and inject it just for Alembic or PostgreSQL backup tools. |
| `DATABASE_URL` | Set the restricted `llm_court_runtime` login through the transaction pooler on port 6543 as a Vercel server-side secret. The application uses `NullPool` and verifies the host against the bundled Supabase CA. |
| `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY` | Reuse the existing project's HTTPS root and publishable key in the Vercel server environment. Use the project root with no `/rest/v1` suffix. |
| `BYOK_ENCRYPTION_KEY` | Reuse the persistent backend Fernet key. Store an encrypted recovery copy outside Git. Keep it consistent across environments that use the same database. |
| `SERVERLESS_TICK_SECRET` | Use a strong random secret unique to the environment, stored as a Vercel server-side secret and as `llm_court_tick_secret` in Supabase Vault. |
| `SERVERLESS_EXECUTION` | Set `true` in the connected Vercel server environment. Keep it disabled for the native worker. |
| Provider credentials | Users enter their own key through the authenticated, write-only BYOK screen. No application-wide Groq key is needed for the connected path. Leave legacy inference off. |

Migrate with the administrator using `alembic upgrade head` and `alembic check`. Take a password-protected or protected-storage backup first. Apply [runtime privileges](../../infrastructure/supabase/runtime-privileges.sql) only after creating a restricted login. Verify grants for `anon`, `authenticated`, the runtime identity and the expected migration head. Never add database credentials, a Fernet key or a scheduler token under a `VITE_` prefix.

Set `ENABLE_ACCOUNT_REGISTRATION=false`. Leave live inference off in regression testing. A real trial needs an account-specific BYOK credential, a previewed disclosure digest and free-plan confirmation. Keep credential metadata checks disabled unless needed for an authorized test.

## Queue, scheduler and quotas

The protected tick runs a slice with at most two new LangGraph nodes and one provider dispatch. The same graph, existing durable per-node checkpoints and prepared-result publication work in both deployment modes. Supabase Cron wakes the function over bounded HTTPS only for due or recoverable work. Its HTTP extension keeps authorization headers in the database session instead of a shared queue. A missed wake-up leaves the row in PostgreSQL. Separate invocations can recover it without the user's browser. A provider slot in an ambiguous dispatched state is never sent again. A temporary, pre-dispatch local rate refusal is persisted as a delayed continuation.

Configure the full HTTPS endpoint as `llm_court_tick_url` in Supabase Vault. A protected Preview also needs a phase-specific Vercel automation bypass as `llm_court_preview_bypass`. Apply [scheduler SQL](../../infrastructure/supabase/investigation-scheduler.sql) from the migration connection. Verify `anon` and `authenticated` cannot read Vault secrets. Preview and production must never run two schedulers for the same database. Update Vault and confirm one active job at promotion. Remove the Preview bypass from the scheduler configuration at promotion.

The defaults allow one executing investigation globally, eight active or pending investigations across users, one queued/running/paused investigation per user, and eight new confirmations per UTC day across the application with two per owner. The limits are configurable through `.env.example`. A paused investigation continues to occupy its owner's active slot until it is resumed or cancelled. Drafts can be reviewed before admitting work. Session login attempts are capped at 30 per minute across Vercel instances, with Supabase's own endpoint limits also applying. The owner live preview retains the existing 10-request, 19,840 reserved-token ceiling with zero provider retries.

Supabase Free may pause an idle project. If that happens, keep the static replay available and restore the project from the Supabase dashboard. The next Cron tick resumes due work. Use the Vercel Usage dashboard for monthly function consumption and the Groq Limits dashboard for each BYOK organization's exact remaining quota.

## Rollback

Disable the named investigation Cron job before switching the Vercel production alias back to the static deployment `dpl_Fm1Mo3baiNaMsxWUDMPkry52UGDH`. Verify the replay works and health/API routes are no longer served publicly. Preserve cases, evidence, encrypted keys and migrations. Recovery restores backups only into an isolated validation target. Re-enable the scheduler once the connected deployment and its environment have been verified.

[Supabase pooler connection modes](https://supabase.com/docs/guides/database/connecting-to-postgres) · [Supabase TLS verification](https://supabase.com/docs/guides/platform/ssl-enforcement) · [Vercel pre-promotion deployment](https://vercel.com/docs/deployments/promoting-a-deployment)
