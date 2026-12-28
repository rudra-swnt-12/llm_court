# Serverless execution and connected release

## Purpose

Deliver the connected application on the existing Vercel project while retaining native operation and the public replay. Continue cases independently of the browser.

## Progress

- [x] 2026-12-28. Created `deployment/serverless` from validated `b97857b`. Verified published platform capabilities.
- [x] 2026-12-28. Implemented and tested resumable slices, transactional admission and scheduler authorization.
- [x] 2026-12-28. Verified a protected Vercel Preview, migrated the existing Supabase project and configured its scheduler and restricted runtime role.
- [ ] Complete authenticated hosted acceptance and obtain separate approval for the exact live inference manifest.
- [ ] Promote only after acceptance. Record the exact rollback deployment.

## Decision log

Use Supabase Cron as a wake-up source. The investigation row is the durable queue, including after a lost HTTP notification. A scheduled SQL statement wakes Vercel only if work is due and capacity is available. Vercel Hobby cron's daily floor is unsuitable. A second queue or Vercel Workflows would duplicate durable state and introduce another handoff. Keep the native worker and share its claim, graph, checkpoint and publication code.

Vercel Hobby documents 300 seconds, 2 GB memory, a 500 MB Python bundle cap, 4 CPU-hours, 360 GB-hours and a million monthly invocations. The application initially allows one worker, eight admitted queued/running/paused cases, eight admissions per UTC day and two per owner per day. The scheduler runs every 20 seconds with no HTTP work while idle. Each invocation advances at most two fresh graph nodes and one provider dispatch. Platform-level quotas can still pause execution.

Supabase Free includes 500 MB of database storage. Nano lists 60 direct connections and 200 pooler clients. Use TLS and transaction-mode pooling for request invocations, with a separate migration or backup connection. Free projects may pause after a week of low user activity. Cron does not make the free database continuously available. Public registration remains disabled.

## Work, interfaces and acceptance

Apply the additive Alembic migration on an isolated database first. The protected tick receives no case data and processes one slice. Deliberation retains its existing consent digest; uncertain dispatches are not resent. Graceful continuation and provider delays are distinct from expired leases. Both terminal publication and lease transfer remain fenced. Run backend, browser, contract, migration and process recovery suites plus focused serverless tests.

Stage the connected frontend and Python dependency lock in a clean build directory. On an isolated preview, check same-origin cookies, real controlled account isolation, idle scheduler behavior, continuation across separate invocations with the browser closed and receipt/evidence integrity. Never promote an unconfigured preview.

## Recovery

Disable and remove the named Cron job before reverting the public alias to the previous replay deployment. Retain database records and native startup. Keep failed or incomplete work visible. A deployed database should be backed up before migration and restored into an isolated target for verification. Never downgrade or replace a live database during a rollback.

## Platform references

[Vercel functions](https://vercel.com/docs/functions/limitations) · [Hobby usage](https://vercel.com/docs/plans/hobby) · [Supabase Cron](https://supabase.com/docs/guides/cron) · [Supabase pricing](https://supabase.com/pricing) · [Groq rate limits](https://console.groq.com/docs/rate-limits)

## Outcome

Hosted PostgreSQL 17.12 exposed 60 connections. The application schema was empty before migration and both pre-existing Auth users were preserved. Hosted schema `8a1fab3dc512` has pgvector 0.8.2. The protected preview deployed one Python function, reported ready, and retained the public replay.

Real accounts verified login, sign-out, cookie attributes, registration closure, privacy, CSRF, publication, blind Jury and community contributions. An actual Cron-driven repair finished with both client sessions closed. Initial scheduler attempts reached the HTTP extension default of five seconds. The supported timeout configuration restored progress from queued checkpoints. The default pg_net grants were unsuitable for transporting an authorization header, so the implementation uses the bounded synchronous HTTP extension and keeps Vault secrets outside browser roles.

The approved hosted live trial is tracked separately from the deterministic qualification run and mocked recovery fixtures.
