#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
if ! command -v uv >/dev/null; then
  echo "Install uv from https://docs.astral.sh/uv/getting-started/installation/"
  exit 1
fi
(cd backend && uv sync --frozen)
(cd frontend && npm ci)
