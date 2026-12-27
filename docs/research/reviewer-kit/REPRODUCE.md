# Clean-checkout reproduction · published synthetic pilot only

The accepted release is 6842810. The artifact manifest pins the implementation actually used to 6322d505f8e4cecd0d45c4edaabdc3a0031c044b. Ask the custodian for the accepted public ZIP and its out-of-band digest, an available CPU allocation and the frozen dependency cache. Use a clean checkout and separate local account without production data or provider configuration.

1. Verify the received ZIP hash against the custodian’s record, then extract it privately. Run the bundled read-only check.
2. Inspect the archived lock times, software versions, source digests and role separation. Coordinate one serial reproduction against the remaining project allocation. A fresh workspace shares that allocation.
3. Check out the runner commit with a clean worktree and use frozen offline dependencies. If the cache is unavailable, report the dependency gap. The following commands are for the future independent operator.

```sh
python3 /path/to/reviewer-kit/verify_public_pilot.py /path/to/independent-evaluation-corrected
git switch --detach 6322d505f8e4cecd0d45c4edaabdc3a0031c044b
git status --porcelain
cd backend
uv sync --offline --frozen
export PYTHONHASHSEED=0
pilot_workspace="$(mktemp -d)"
runner_revision="$(git rev-parse HEAD)"
uv run --offline --frozen python -m app.research.independent_v1 --workspace "$pilot_workspace" fixtures
for split in development calibration; do
  uv run --offline --frozen python -m app.research.independent_v1 --workspace "$pilot_workspace" predict --split "$split" --commit "$runner_revision" --run "$split"
  uv run --offline --frozen python -m app.research.independent_v1 --workspace "$pilot_workspace" score --run "$split"
done
```

4. Compare each new manifest’s semantic_prediction_sha256 with the accepted manifest. For scoring, remove the top-level prediction_sha256 and each row’s cpu_ns, then hash canonical JSON (UTF-8, sorted keys, compact separators). Compare with scores_semantic_sha256 in the accepted split’s reproduction record. Compare exact report digests too. Raw timing, environment and prediction file digests may differ. Retain differences and stop on a semantic mismatch.
5. Return the attributable operator record, exact commands, commit, platform, comparison and new budget ledger. This is an independent reproduction of an existing public experiment.

For the public fixture, prediction and scoring are separate commands and the predictor denies reads of the label directory. Before any future authorized independent study, enforce separate identities or mounts as well as software guardrails. Test a harmless sentinel with the same access controls as prospective protected data. Keep actual labels out of the predictor.
