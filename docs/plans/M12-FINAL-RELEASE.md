# Final stabilization and release

## Purpose

Publish the validated repository on its default branch and serve the genuine recorded frontend on a free public URL. The native connected application remains available with FastAPI, PostgreSQL and a separate worker.

## Progress

- [x] 2026-12-27. Verified the development baseline at `363af2e`, the remote default branch at `f71d32d`, and the authorized Vercel Hobby scope.
- [x] 2026-12-27. Applied and tested narrow fixes to parsing, repair and precedent integrity.
- [x] 2026-12-27. Verified fresh native PostgreSQL migration, all four recovery scenarios, 85 backend tests and 23 connected browser tests.
- [ ] Verify the public static replay, resource isolation and deployed revision.

## Surprises and decisions

The production browser check exposed a missing tab icon request. The static build now includes a small icon based on the existing Court mark. The Vercel Hobby scope contains an unrelated portfolio project. Use a dedicated project for LLM Court. The worker requires continuous compute, and the existing local database and credentials belong to the private connected environment. Use the approved static replay for the public service and keep the app's connected paths available locally.

## Context and work

The bounded verifier hashes source and interprets a capped AST. Repairs must retain source identity and respect Python line positions. Lex admits tenant-scoped evidence from sealed results; the SQL row and validated payload must agree. Keep the migration history, research records and Stage 9 components intact.

Review the assembled diff against remote `main`. Scan the candidate history, tracked tree and build for credentials and artifacts. Use the existing native test suite and a disposable PostgreSQL database. After successful validation, integrate using a normal Git fast-forward or merge and publish both approved branches independently.

## Concrete validation

Run `make ci eval-smoke eval-offline`, `scripts/api-types.sh --check`, Alembic upgrade and check, the PostgreSQL recovery drill, `scripts/connected-browser.sh` and the credential-free Vite build. Validate the build in Chromium and Firefox. Build the public artifact from the integrated Git commit with the connected interface disabled. Exercise the public landing, routes, recorded graphs, source/evidence inspector and responsive themes in a browser and verify zero API or external asset requests during replay.

## Idempotence and recovery

Migrate an isolated database and stop only processes created for the release checks. Keep the development branch. Rebuild public artifacts from a known commit and use Vercel deployment rollback if needed. Preserve all sealed application records and shared branch history.

## Dependencies and artifacts

Use Python 3.12, uv, PostgreSQL with pgvector, Node 24 and locked frontend dependencies. Deployment requires Vercel Hobby access. The final report records exact revisions, endpoints, browser results and remaining limitations.

## Outcome

Native PostgreSQL upgraded to `f053d87ce1a1` without drift. The four recovery drills passed before a node, during a node, after preparation and during cancellation. The 23 connected Chromium tests passed without skips against local mock authentication and a real disposable PostgreSQL worker. The backend ran 85 tests, Ruff and mypy, with offline smoke and historical evaluation. Authenticated workflows, public case withdrawal, write-only BYOK, and blind community Jury behavior are covered with the existing fixture.

Repairs now preserve LF, CRLF and CR line endings. The parser rejects oversized character counts before UTF-8 encoding and retains byte, token and AST limits. Precedent selection now excludes records with inconsistent relational and payload identities or invalid persisted source/criterion data while preserving existing eligibility. The locked research fixtures and frontend implementation are unchanged.

Manual spoken screen-reader testing, native macOS Firefox behavior, production-scale testing, arbitrary Python execution and confirmatory research remain deferred. The public replay uses prior sealed records. A connected hosted service needs an owner-approved persistent machine and production credential and proxy review. [Vercel duration limits](https://vercel.com/docs/functions/configuring-functions/duration) · [Free instance limits](https://render.com/docs/free)
