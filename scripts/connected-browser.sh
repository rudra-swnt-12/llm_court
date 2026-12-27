#!/usr/bin/env sh
# Uses a disposable local / CI PostgreSQL database. Only mock auth is enabled.
set -eu
: "${DATABASE_URL:?Set DATABASE_URL to an isolated fixture database}"
root=$(CDPATH='' cd -- "$(dirname -- "$0")/.." && pwd)
logs=$(mktemp -d)
export ENABLE_LEGACY_REMOTE_INFERENCE=false ENABLE_ACCOUNT_LIVE_INFERENCE=false
export ENABLE_BYOK_METADATA_CHECKS=false ENABLE_ACCOUNT_REGISTRATION=false
export ENABLE_IMAGE_ANALYSIS=false ENABLE_PRECEDENT_RETRIEVAL=false
cd "$root/backend"
export OWNER_TOKEN="$(uv run --offline --frozen python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export COURT_E2E_OWNER_TOKEN="$OWNER_TOKEN"
export COURT_E2E_MULTI_USER=1 COURT_E2E_REAL_SUPABASE=0
export VITE_ENABLE_OWNER_UI=true COURT_DEV_API_ORIGIN=http://127.0.0.1:42804
uv run --offline --frozen alembic upgrade head
PYTHONPATH="$PWD" uv run --offline --frozen uvicorn --app-dir tests browser_auth_fixture:app --host 127.0.0.1 --port 42804 >"$logs/api" 2>&1 &
api_pid=$!
uv run --offline --frozen python -m app.investigations.worker >"$logs/worker" 2>&1 &
worker_pid=$!
trap 'kill "$api_pid" "$worker_pid" 2>/dev/null || true' EXIT INT TERM
for attempt in 1 2 3 4 5 6 7 8 9 10; do
  if curl --fail --silent http://127.0.0.1:42804/readyz >/dev/null; then break; fi
  kill -0 "$api_pid" "$worker_pid"
  sleep 1
done
curl --fail --silent http://127.0.0.1:42804/readyz >/dev/null
cd "$root/frontend"
export PLAYWRIGHT_JSON_OUTPUT_FILE="$logs/playwright.json"
status=0
npm test -- --reporter=line,json "$@" || status=$?
node --input-type=module - "$PLAYWRIGHT_JSON_OUTPUT_FILE" <<'JS'
import { readFile } from 'node:fs/promises'
const { stats, suites } = JSON.parse(await readFile(process.argv[2], 'utf8'))
console.log(JSON.stringify({ executed: stats.expected + stats.unexpected + stats.flaky, ...stats }))
const required = ['owner.spec.ts', 'community.spec.ts', 'qa-capture.spec.ts']
if (required.some(file => !suites.some(suite => suite.file === file)) || stats.skipped || stats.unexpected || stats.flaky) {
  process.exitCode = 1
}
JS
exit "$status"
