# Limited accounts and community execution plan

## Purpose

Give authenticated users private case workspaces and let them explicitly publish sealed cases for bounded community participation. Existing offline trials and deterministic adjudication remain available.

## Progress

- [x] Verified the clean branch at the accepted `8638f94` checkpoint.
- [x] Checked Supabase compatibility and selected the existing SQLAlchemy PostgreSQL database with Supabase as the identity provider.
- [x] Added revocable application sessions and tenant-scoped case and precedent access.
- [x] Validated credential isolation, publication and community behavior with mocked providers.
- [x] Validated the additive migration of a seeded verdict and PostgreSQL default-deny RLS.
- [x] Verified the functional browser flows against the local database, API and worker.

## Discoveries

The legacy owner cookie represented one shared identity. The SQLA worker and legacy advisory path had no tenant identifier. The existing precedent candidate query is scoped by criterion but required an owner constraint before public participation.

## Decisions

- Use Supabase email/password and authoritative user lookup server-side. Keep revocable opaque browser sessions and local user authorization.
- Migrate historical investigations to the reserved legacy owner. Restrict its compatibility capabilities to the legacy workspace.
- Use positive public projections of sealed results and event records, with publication preview and withdrawal.

## Outcomes

See the [extension delivery report](LIMITED-EXTENSION-DELIVERY.md) for local evidence and external setup.

## Orientation and plan

Implement accounts and ownership first. Add encrypted provider settings, then public case projects and community records. Validate with separate identities, mocked external services and disposable PostgreSQL. The worker remains a trusted service processing a single confirmed trial at a time.

## Commands and acceptance

Run `make ci eval-smoke eval-offline`, `./scripts/api-types.sh --check`, frontend build and browser tests. Test capabilities across two unrelated users, a guest and the preserved legacy administrator. Compare database state before and after applying migrations to a seeded readiness checkpoint.

## Recovery

Retain the readiness checkpoint and schema migration ancestry. Keep migrated historical cases private. Back up before upgrade. Restore a verified baseline database before using baseline application code with a database that has gained multiple users.

## Artifacts and dependencies

Use the existing FastAPI, PostgreSQL, LangGraph and React architecture. External Supabase setup and Groq approval remain separate. The branch and acceptance records will carry all migrations, tests and operating instructions.
