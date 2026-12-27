# Portfolio release execution

Implement the approved E0–E5 roadmap on the development branch. The frontend, sealed research artifacts and confirmatory custody lock are frozen. Existing verification profiles and persisted identifiers retain their semantics. The new profile treats submitted Python as inert data.

- [x] E0. Reproduce backend, frontend and connected fixture baseline.
- [x] E1. Budget parser work and add a typed versioned finite-domain profile.
- [x] E2. Refine precedent relevance and check mechanism provenance.
- [x] E3. Exercise fenced worker failure and authorization regressions.
- [x] E4. Separate operational services and verify build, migration and restore.
- [x] E5. Verify browser and assistive-technology availability and document portfolio workflows.

Use disposable services with provider flags off. Record commands, artifacts, exceptions and unverified gates in the release report. Validate by phase, and revert the relevant development commits to recover. Keep production deployment separate.

## E0 baseline at 3054356

67 backend tests, Ruff and mypy, the frozen smoke and offline evaluations, OpenAPI drift check, Vite production build and 23 connected Chrome tests completed. The connected run used disposable PostgreSQL, a local worker and mocked account services, with migration head f053d87ce1a1. The host used Python 3.12.14, Node 24.21.0, npm 11.19.0 and PostgreSQL 18.7. Dependency locks remain the authoritative inventory. Docker's client was present but its daemon socket was unavailable during baseline. Firefox and manual screen-reader review remain open at baseline.

Frozen Git object IDs: frontend source tree 5702568a78eb90f28cbed17d3fd87c125e0dc230, bounded owner research artifact 3f0525d7c4f8edd1db17500439e040b7d5b48dc7, independent runner tree df161209621b5ad29c2da0359aea63bb0d57e7a2. Existing input caps: 16 KiB source, 128 integer values, 1 MiB compressed ZIP and 2 MiB expanded metadata.

## Outcome

The [delivery report](PORTFOLIO-DELIVERY.md) records phase commits, verification scope, recovery and restore results, local connected CI, the Firefox replay run and outstanding accessibility and hosted checks.
