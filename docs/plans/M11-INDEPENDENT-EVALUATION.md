# M11 independent offline evaluation

## Purpose and orientation

Implement the approved [research protocol](../research/INDEPENDENT-EVALUATION-PLAN.md) as a versioned research-only package. Leave the frontend, worker, routes, and earlier experiment protocols intact.

## Progress

- [x] December 27, 2026. Verified the accepted plan commit and audited the existing callable research mechanisms.
- [ ] Implement contracts, custody checks, offline prediction and separate scoring.
- [ ] Implement synthetic development/calibration fixtures, paired diagnostics, and durable resource accounting.
- [ ] Run local development and calibration, reproduce the results, and validate compatibility.
- [ ] Publish the implementation, report and reviewer handoff without opening a hidden holdout.

## Discoveries and decisions

The published v2 holdout belongs to regression. The package will enforce an explicit scoring boundary and refuse confirmatory data until separately reviewed. Pilot labels have synthetic provenance. Repeated parameter variants retain their template family IDs for clustered analysis.

## Implementation and validation

Keep scientific comparisons, artifact controls and production mechanisms separate. Use installed dependencies and deterministic analysis. Run backend CI, both existing regression evaluations and the isolated runner. Compare semantic predictions and scores across repeat runs. Report exact resource reconciliation and unavailable analyses.

## Recovery, artifacts and dependencies

A persistent exclusive ledger accounts for all runner commands and reserves a bounded slot across interruptions. Use fresh stage files and compare digests before reusing predictions. The CLI is the only new execution interface. Sealed benchmark custody and human reviewers remain external dependencies for confirmatory work.
