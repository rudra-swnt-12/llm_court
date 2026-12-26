# LLM Court

LLM Court records software investigations and computes outcomes from independently checked evidence. Start with **The missing boundary**, a guided synthetic case where three simulated jurors support a draft that fails a real deterministic check.

## Replay only

Requires Node 20.19+ or 22.12+. The replay needs no database, inference credentials, or worker.

```sh
cd frontend
npm ci
npm run dev
```

Open the Vite URL and select **Explore a guided trial**. Run `npm run build` to produce a static site in `frontend/dist`. In development, open `/#design` to see the design reference.

## Owner workspace

Requires Python 3.12, uv, Node and PostgreSQL with pgvector. The owner workspace uses a bounded Python AST verifier and requires no inference credentials.

1. Copy `.env.example` to `.env` and configure a private, randomly generated `OWNER_TOKEN`. Set `DATABASE_URL` if you use another local database.
2. Start PostgreSQL. With Docker, run `docker compose up -d db`.
3. Install and migrate.

   ```sh
   ./scripts/setup.sh
   cd backend
   uv run --offline --frozen alembic upgrade head
   ```

4. From `backend`, start the API and worker in separate terminals.

   ```sh
   uv run --offline --frozen uvicorn app.main:app --host 127.0.0.1 --port 8000
   uv run --offline --frozen python -m app.investigations.worker
   ```

5. From `frontend`, run `VITE_ENABLE_OWNER_UI=true npm run dev`. Select **Investigate**, enter the owner token, and confirm the criterion before work is queued.

The UI supports Generate, Audit, Repair, Compare and Policy Review for a bounded class of functions. It also supports repository ZIP inspection and one corrected-criterion appeal on a completed Audit or Compare case. Reports and repair patches download from the browser. The dev server proxies API traffic on loopback. A deployed owner build needs the API at the same origin under `/api`.

## Verification scope

Given a named Python function and an explicit integer range of at most 128 inputs, the verifier recognizes one return expression comparing the input with an integer constant using `<` or `<=`. It compiles syntax without executing source, then interprets the supported AST shape over the declared range. Unsupported expressions produce an unknown gate. Policy Review checks syntax and compliance with `boundary-function/v1`. A passing result applies to the particular recorded gates, evidence, and hashed revision.

Generate creates a boundary function from the confirmed criterion. Repair changes a recognized comparison after a recorded mismatch and verifies the new revision independently. Compare uses the same criterion for every candidate and can return no preference. ZIP inspection reads UTF-8 Python sources in memory and shows top-level imports and symbols. It neither extracts to disk nor executes the contents.

## Legacy model workflow

The deprecated `POST /api/v1/submit` endpoint retains the LangGraph drafting workflow. It requires an owner token and a configured Groq key. Provider output is advisory and this endpoint reports `INCONCLUSIVE` when independent verification has not run. Image disclosure and precedent retrieval are disabled by default. Configure provider models through the settings in `backend/app/core/config.py`.

## Validation

```sh
make ci
make eval-smoke
cd frontend
npm run build
npx playwright install chromium
npm test
```

For the owner Playwright tests, start the API and worker on a disposable database. Run the tests with `COURT_E2E_OWNER_TOKEN` matching your local test owner token and `VITE_ENABLE_OWNER_UI=true`. Set `COURT_DEV_API_ORIGIN` if the API uses a different development port. To use an installed Chrome, set `PLAYWRIGHT_BROWSER_CHANNEL=chrome`.

See [milestone status](docs/plans/STATUS.md), [traceability](docs/plans/TRACEABILITY.md), and [operating limits](docs/architecture/OPERATING-LIMITS.md).

## Offline intelligence continuation

On the owner form, select **Include synthetic blinded deliberation** for an audit, comparison, generated draft, or repair. The repair fixture can use `def eligible(age): return age < 18` with the inclusive age-18 criterion. Confirm the prepared case. The first revision fails, and the corrected version is verified independently. The intelligence panel shows actual execution activity, Lex inference, eligible precedent references, typed evidence, rule proofs, arguments, synthetic paired assessments and frozen profile intervals.

Select **Allow bounded Boolean predicates** to test the extended interpreter. It covers one pure Python function returning Boolean combinations of integer comparisons, using the input, bounded constants, addition and subtraction. The original comparison verifier remains the default. Runtime code execution is disabled in both profiles. A closed-form cutoff certificate is available only for the original comparison subset.

Existing API bearer authentication remains available. The browser exchanges its owner token for an HTTP-only same-origin session. Use HTTPS outside loopback development and preserve the public host and scheme at the approved reverse proxy. To link legacy advice, use a completed legacy case ID and paste its exact saved draft as candidate A in Audit or Repair. Linking recorded advice does not call the provider.

Use the redacted JSON export for a small scoped report without source, advisory text or model profiles. The original engineering report and patch export are still available. Pause/resume and cancellation fence any in-flight publication. The bounded event follow stream honors `Last-Event-ID` and ends at its deadline or a terminal state.

```sh
make ci eval-smoke eval-offline
./scripts/api-types.sh --check
```

The offline experiment is synthetic. It reports development or fixture holdout outcomes separately from any live result. See [milestone status](docs/plans/STATUS.md), [offline protocol](docs/plans/M11.md) and [live pilot proposal](docs/plans/M11-LIVE-PILOT.md). The comprehensive frontend redesign is deferred to a separate approved phase.

## Backend readiness

The owner runs use a typed LangGraph and keep each completed stage under a fenced PostgreSQL lease. Select Summary, Standard, High Court or Custom. The result shows why the jury ran or was skipped. Add up to three supplemental criteria for the same function. The predicate verifier supports bounded comparisons, Boolean operators, conditional expressions and a limited return-only branch grammar without executing candidate code.

The sealed owner result exposes stable graph nodes and raw retained event sequence IDs. You can file an objection against retained evidence and a counterargument against an objection. Review appeals retain the original verdict and open a new confirmed trial. Evidence exclusion affects future precedent retrieval. It does not remove or rewrite historical evidence.

```sh
make ci eval-smoke eval-offline
./scripts/api-types.sh --check
cd backend
uv run --offline --frozen python -m app.research.live_smoke
```

The smoke command above prints the plan and cannot contact a provider. The [smoke proposal](docs/plans/M11-LIVE-READINESS-SMOKE.md) specifies the exact approval and zero-spend conditions. The owner worker continues to use offline assessments and disabled runtime isolation.

### Limited multi-user extension

Keep `VITE_ENABLE_OWNER_UI=true` when building the connected interface. The offline replay works without the API. Accounts and public case capabilities use the same FastAPI and PostgreSQL services. See the [delivery report](docs/plans/LIMITED-EXTENSION-DELIVERY.md) for local validation and [Supabase setup](docs/plans/SUPABASE-SETUP.md) and [Groq configuration](docs/plans/GROQ-EXTENSION-SETUP.md) for the separate external setup.

### Live integration validation

See the [live integration report](docs/plans/LIVE-INTEGRATION-DELIVERY.md), [external setup runbook](docs/plans/LIVE-INTEGRATION-SETUP.md) and [separate Jury smoke proposal](docs/plans/LIVE-JURY-BLIND-SMOKE.md). Provider execution stays disabled until the matching authorization and free-tier checks.
