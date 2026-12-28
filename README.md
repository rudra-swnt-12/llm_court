# LLM Court

LLM Court is a multi-agent code investigation workbench. It generates, audits, compares and repairs bounded Python candidates, then records an evidence-grounded verdict with immutable revisions. A recorded trial shows an inclusive-boundary failure at age 18 and the repaired revision, with advisory model assessments preserved in the receipts.

[Hosted LLM Court](https://llm-court-blond.vercel.app) · [Recorded trial](docs/research/BOUNDED-OWNER-TRIAL.md) · [Supported verification and limits](docs/architecture/OPERATING-LIMITS.md) · [Release validation](docs/plans/M12-FINAL-RELEASE.md)

![LLM Court landing page](docs/screenshots/offline-landing.png)

## Run the recorded demo

With Node 24 and npm, install from the lockfile and serve the static build. The guided walkthrough is synthetic. **Inspect the recorded trial** opens a historical live trial and its execution, knowledge, argumentation and revision views.

```sh
npm ci --prefix frontend
VITE_ENABLE_OWNER_UI=false npm --prefix frontend run build
cd frontend
./node_modules/.bin/vite preview --host 127.0.0.1
```

Hosted replay is available without signing in. The connected release uses Vercel FastAPI and Supabase; see [serverless operation and rollback](docs/architecture/SERVERLESS-OPERATIONS.md). Native operation remains available below.

## Run the connected app natively

Use Python 3.12 with uv, Node 24, and PostgreSQL with pgvector. Create a local PostgreSQL role and database, install the `vector` extension in that database, and copy [.env.example](.env.example) to `.env` if you have no existing configuration. Set `DATABASE_URL` and an `OWNER_TOKEN` in the local file. Provider and registration flags are disabled by default.

```sh
(cd backend && uv sync --frozen && uv run --offline --frozen alembic upgrade head)
npm ci --prefix frontend
```

Run each of the following from the repository root in a separate shell. The frontend proxies API requests on the same origin.

```sh
(cd backend && uv run --offline --frozen uvicorn app.main:app --host 127.0.0.1 --port 8000)
(cd backend && uv run --offline --frozen python -m app.investigations.worker)
VITE_ENABLE_OWNER_UI=true npm --prefix frontend run dev -- --host 127.0.0.1
```

Open the Vite URL. **Investigate** accepts the local owner token. Supabase account flows need a project URL, publishable key and provisioned accounts. BYOK needs a persistent server-side Fernet key. See [configuration, optional Compose and backup/restore](docs/architecture/PORTFOLIO-OPERATIONS.md).

## Architecture and operating limits

- **React and Vite** display the approved workspace, evidence, appeals and four graphs. FastAPI provides accounts, private investigations, redacted public snapshots and community participation.
- **PostgreSQL and a separate LangGraph worker** store cases, revision lineage, evidence, usage and resumable checkpoints. Supabase Auth verifies accounts. Groq and BYOK settings stay on the server.
- **Five research mechanisms** support ontology-grounded retrieval, defeasible rules, computational argumentation, scoped symbolic verification and calibrated deliberation. Mandatory deterministic evidence governs the verdict. The [recorded trial report](docs/research/BOUNDED-OWNER-TRIAL.md) documents which mechanisms participated.
- **Bounded verification** interprets supported AST expressions over a confirmed finite domain. The opt-in typed-locals profile uses the existing API. Unsupported inputs remain inconclusive, and submitted Python is never executed. Independent confirmatory evaluation and general-purpose Python execution are deferred.

[View the recorded revision graph screenshot](docs/screenshots/revision-graph.png)

## Validation

```sh
make ci eval-smoke eval-offline
./scripts/api-types.sh --check
npm --prefix frontend run build
```

See the [requirements traceability matrix](docs/plans/TRACEABILITY.md) and [independent evaluation handoff](docs/research/INDEPENDENT-REVIEWER-HANDOFF.md). The historical 12-case benchmark is regression evidence. Independent confirmatory scoring requires separate ground-truth review and custody approval.
