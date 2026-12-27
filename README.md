# LLM Court

LLM Court records code investigations and derives scoped outcomes from independently checked evidence. Open the guided synthetic walkthrough or inspect the recorded live reference and its execution, knowledge, argumentation and revision graphs. The reference demonstrates a failed inclusive boundary and a verified repair, with the model assessments retained separately as advisory receipts.

## Start with the offline replay

Use the pinned frontend dependencies and serve the built files locally. This route needs no credential or API.

```sh
npm ci --prefix frontend
VITE_ENABLE_OWNER_UI=false npm --prefix frontend run build
cd frontend
./node_modules/.bin/vite preview --host 127.0.0.1
```

For the connected API, PostgreSQL and worker setup, see [local operation and recovery](docs/architecture/PORTFOLIO-OPERATIONS.md). The local stack separates migrations, API and worker, uses loopback ports and keeps provider execution disabled. The connected browser fixture exercises account and community workflows against a disposable database.

## Verification profiles

| Request profile | Verified scope |
| --- | --- |
| comparison | One pure integer cutoff with less-than or less-than-or-equal, the default for existing cases. |
| predicate | Bounded integer comparisons, Boolean combinations and simple branches. |
| predicate_membership | Predicate behavior with literal membership. |
| predicate_literal_match | Predicate and literal membership plus a bounded match with a wildcard fallback. |
| predicate_locals | Opt-in, versioned single-assignment local integer/Boolean bindings and total conditional returns. Available through the existing case API. The approved frontend layout remains unchanged. |

All profiles evaluate confirmed bounded scope and keep immutable revision identity. The new affine certificate subset cross-checks its derived threshold and witness against the complete retained primary observations. Any certificate outside the admitted grammar is unavailable. Submitted source is not executed. [Operating limits](docs/architecture/OPERATING-LIMITS.md)

## Evidence and validation

```sh
make ci eval-smoke eval-offline
./scripts/api-types.sh --check
npm --prefix frontend run build
```

Start with the [portfolio release report](docs/plans/PORTFOLIO-DELIVERY.md), [milestones](docs/plans/STATUS.md), and [traceability](docs/plans/TRACEABILITY.md). The [recorded trial](docs/research/BOUNDED-OWNER-TRIAL.md) and [independent evaluation pilot](docs/research/INDEPENDENT-EVALUATION-IMPLEMENTATION.md) describe different evidence. Confirmatory evaluation awaits independent reviewers and separate custody approval. Public deployment requires owner authorization.
