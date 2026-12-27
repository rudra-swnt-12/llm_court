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

## Disposable connected stack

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
