# M11 independent offline evaluation

## Purpose and orientation

Implement the approved [research protocol](../research/INDEPENDENT-EVALUATION-PLAN.md) as a versioned research-only package. Leave the frontend, worker, routes, and earlier experiment protocols intact.

## Progress

- [x] December 27, 2026. Verified the accepted plan commit and audited the existing callable research mechanisms.
- [x] Implement contracts, custody checks, offline prediction and separate scoring.
- [x] Implement synthetic development/calibration fixtures, paired diagnostics, and durable resource accounting.
- [x] Run local development and calibration, reproduce the results, and validate compatibility.
- [x] Publish the implementation, report and reviewer handoff without opening a hidden holdout.

## Discoveries and decisions

The published v2 holdout belongs to regression. The package will enforce an explicit scoring boundary and refuse confirmatory data until separately reviewed. Pilot labels have synthetic provenance. Repeated parameter variants retain their template family IDs for clustered analysis.

## Implementation and validation

Keep scientific comparisons, artifact controls and production mechanisms separate. Use installed dependencies and deterministic analysis. Run backend CI, both existing regression evaluations and the isolated runner. Compare semantic predictions and scores across repeat runs. Report exact resource reconciliation and unavailable analyses.

## Recovery, artifacts and dependencies

A persistent exclusive ledger accounts for all runner commands and reserves a bounded slot across interruptions. Use fresh stage files and compare digests before reusing predictions. The CLI is the only new execution interface. Sealed benchmark custody and human reviewers remain external dependencies for confirmatory work.

## Outcome

The [implementation report](../research/INDEPENDENT-EVALUATION-IMPLEMENTATION.md) records the corrected development and calibration pilots, same-operator reproduction, evidence classifications and validation. An earlier pilot exposed an unsupported AST shape in the authored calibration fixtures. It was retained and charged, then the corrected study was pinned and rerun. Confirmatory evaluation remains locked pending the [reviewer handoff](../research/INDEPENDENT-REVIEWER-HANDOFF.md).
