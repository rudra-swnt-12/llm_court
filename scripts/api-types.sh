#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
root="$PWD"
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT HUP INT TERM
(cd backend && uv run --offline --frozen python -c 'import json; from app.main import app; print(json.dumps(app.openapi()))') > "$scratch/schema.json"
"$root/frontend/node_modules/.bin/openapi-typescript" "$scratch/schema.json" -o "$scratch/api-schema.d.ts"
if [ "${1:-}" = "--check" ]; then
  diff -u frontend/src/api-schema.d.ts "$scratch/api-schema.d.ts"
else
  cp "$scratch/api-schema.d.ts" frontend/src/api-schema.d.ts
fi
