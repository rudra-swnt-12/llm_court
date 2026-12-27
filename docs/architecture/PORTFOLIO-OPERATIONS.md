# Local portfolio operation and recovery

## Offline replay

Install the locked frontend dependencies with Node 24 and npm, build with the owner interface disabled, and serve the result on loopback.

```sh
npm ci --prefix frontend
VITE_ENABLE_OWNER_UI=false npm --prefix frontend run build
cd frontend
./node_modules/.bin/vite preview --host 127.0.0.1
```

Open the printed URL. The guided walkthrough is synthetic. **Inspect the recorded trial** opens the retained end-to-end live reference and its four graphs. The replay uses the accepted records. The build needs no database, owner token, API or provider.

## Native PostgreSQL and connected startup

Install PostgreSQL and pgvector for the same PostgreSQL major version. In a locally administered server, create a dedicated login and database. These commands use your PostgreSQL administrative role. The password prompt keeps the application role password out of shell history.

```sh
createuser --login --pwprompt llm_court
createdb --owner=llm_court llm_court
psql --dbname=llm_court --command='CREATE EXTENSION IF NOT EXISTS vector'
```

Copy [the environment example](../../.env.example) only when the local `.env` is absent. Set the application role connection string. URL-encode special characters in the password. For legacy owner access, generate a local owner token with `python3 -c 'import secrets; print(secrets.token_urlsafe(32))'` and place it in the ignored server environment file. Use the [native startup commands](../../README.md#run-the-connected-app-natively) for migration, API, worker and Vite. Check `http://127.0.0.1:8000/readyz` after migration and queue a synthetic investigation to check worker connectivity.

For Supabase Auth, use the project root URL and the publishable key. Keep registration disabled and provision controlled test accounts separately. Set `BYOK_ENCRYPTION_KEY` only in the API and worker environment, using one persistent key and an encrypted backup. Losing it makes existing encrypted provider keys unreadable. Leave hosted inference and provider checks disabled until separately authorized. Supply no backend secrets to Vite or Vercel.

## Optional Compose stack

The root Compose file pins its images, binds ports to loopback and uses intentionally local database defaults. Supply a generated private local owner token without committing it. Choose unused loopback ports as needed.

```sh
export COURT_LOCAL_OWNER_TOKEN="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:8000/readyz
VITE_ENABLE_OWNER_UI=true npm --prefix frontend run dev
```

The migration container exits after it advances the database. The API and worker start afterward as separate non-root processes. Setting COURT_LOCAL_API_PORT also requires pointing COURT_DEV_API_ORIGIN at that port. Account-linked external authentication needs separately configured server credentials. Use the repository's local browser fixture to exercise account, BYOK, publication and community interactions without external services. The fixture is excluded from the image.

The process liveness endpoint is /healthz. The API readiness endpoint checks table access and the expected Alembic head. Check worker status and complete a synthetic case to verify queue processing. Readiness alone does not attest to a working worker, a provider or a production proxy.

## Recovery and rollback

For a disposable backup test, use the dedicated Compose project `court-portfolio`. The drill adds one known inert eligibility case, waits for the worker, dumps the database, restores to a new disposable database, and checks revision, evidence and event digests. It does not replace the source database.

```sh
docker compose -p court-portfolio up -d --build --wait
./scripts/portfolio-restore-drill.sh
docker compose -p court-portfolio down
```

For actual operational recovery, preserve the source volume, secure the backup and restore into an isolated target using the same PostgreSQL major and required extensions. Check the Alembic head, tenant isolation, trial/criterion/source hashes, event ordering and owner-scoped access before pointing clients at restored data. Stop workers while replacing a database. If a process dies with a valid deterministic checkpoint, a replacement lease can resume retained work; stale leases remain fenced. Ambiguous dispatched provider work is not silently resent. No provider exercise is needed for the local restore.

Revert the relevant application commit rather than manually editing sealed records. This release work adds no migration. For a future incompatible data migration, rehearse recovery from its pre-change backup before approval. Public deployment would additionally require owner-approved hosting, same-origin TLS and proxy/cookie review, secrets, retention and backup/restore procedures, worker monitoring, and completed manual accessibility checks.

## Browser checks

Run the connected lane on a disposable migrated local database with installed dependencies using `DATABASE_URL=… ./scripts/connected-browser.sh`. It starts a fake Auth API and worker, turns provider settings off, and fails if core connected test suites are missing or any test skips/fails. The Firefox CI lane covers the offline replay matrix. Neither substitutes for a manual screen-reader review.

## Public replay and connected hosting

The public deployment serves the Vite replay build from the integrated `main` commit using Vercel Hobby. The application routes use URL hashes, so existing deep links such as `/#reference` load directly. Build from a clean checkout using the locked dependencies and `VITE_ENABLE_OWNER_UI=false`. For a prebuilt deployment, copy only `frontend/dist/` into a dedicated staging directory under `.vercel/output/static/` and write `{"version":3}` to `.vercel/output/config.json`. Scan the output, then deploy the directory using `vercel deploy --prebuilt --prod` against the dedicated project. No repository secret file or backend code goes in the staging directory.

The connected deployment needs a continuously running FastAPI service, separate worker, and PostgreSQL with pgvector. An existing owner-controlled machine with stable uptime can run both processes under supervision at zero additional hosting cost, with PostgreSQL local or a separately provisioned compatible database. A public connected service still needs an approved host, reliable uptime, backups, monitoring and TLS. Serve the connected frontend and proxy `/api` to FastAPI on the same HTTPS origin. Preserve the original Host and forwarded scheme from a trusted proxy, restrict direct API access, and verify secure session cookies, exact-origin writes, logout, revocation and the bounded event stream. Use separate migration credentials and keep the provider and encryption credentials server-side.
