#!/usr/bin/env sh
# Stage only public sources, the function code and locked dependencies from Git.
set -eu
ref=${1:?Specify a Git commit or branch}
target=${2:?Specify a new staging directory}
repo=$(git rev-parse --show-toplevel)
mkdir "$target"
target=$(CDPATH='' cd -- "$target" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
git -C "$repo" archive "$ref" backend/app backend/pyproject.toml backend/uv.lock frontend \
  docs/research/bounded-owner-trial-results.json infrastructure/vercel | tar -xf - -C "$scratch"
mkdir "$target/api"
cp "$scratch/infrastructure/vercel/index.py" "$target/api/index.py"
cp "$scratch/infrastructure/vercel/vercel.json" "$target/vercel.json"
cp -R "$scratch/backend/app" "$scratch/frontend" "$scratch/docs" "$target/"
cp "$scratch/backend/pyproject.toml" "$scratch/backend/uv.lock" "$target/"
printf '3.12\n' > "$target/.python-version"
