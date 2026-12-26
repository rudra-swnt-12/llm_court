# Limited extension database migration

The validated readiness checkpoint is `8638f94`, at Alembic revision `b2d42fca910e`. The extension adds these revisions in order.

| Revision | Change |
|---|---|
| `c3a42b9e620f` | Creates court accounts and revocable sessions. Assigns existing investigations to reserved account `00000000-0000-0000-0000-000000000001`. Changes investigation idempotency from global to per-account. |
| `df5ab3d2170f` | Adds write-only encrypted provider settings and account-scoped metadata check usage. |
| `af39fd60c23e` | Stores explicitly approved public projections separately. No migration creates a publication for existing records. |
| `b7338b0405c1` | Adds typed community submissions, assessment round and duplicate constraints, plus moderation reports. |
| `dca82b037ee9` | Enables direct database default-deny RLS on 22 application tables. |

A disposable PostgreSQL instance upgraded from the readiness revision through the new head. A seeded completed case retained its ID, state and historical `INCONCLUSIVE` verdict, moved to the reserved owner and had zero publication rows after migration. `alembic check` found no drift. In a rolled-back transaction, a non-owner role explicitly granted SELECT could see zero investigations, account sessions or provider settings. Browser tests used the upgraded database through the application, with a separate worker.

Use a dedicated table-owning application role for FastAPI and the worker on a private database connection. RLS denies access from direct non-owner roles that lack a policy. The trusted owner role bypasses that database policy by design, so all requests still rely on application authorization. Make neither a browser user nor the Supabase public API a database owner or a bypass role. [PostgreSQL row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html).

Apply `alembic upgrade head` before starting the new API and worker. Take a verified backup first. To roll back the application after multi-user data exists, restore a pre-upgrade database copy with baseline code, retain the newer database separately and preserve the development branch history. The account migration rejects direct downgrades when non-legacy users or case ownership are present. No hosted database was migrated.
