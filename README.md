# LLM Court

I built LLM Court because I wanted to click on a code review verdict and see exactly what made the code fail. The idea grew out of Andrej Karpathy’s [LLM Council](https://github.com/karpathy/llm-council). I liked being able to read several model opinions side by side. For code, I wanted to put those opinions next to something I could check myself, like the exact input that breaks a function.

The fastest way in is the [recorded trial](https://llm-court-blond.vercel.app/#reference) on the [live app](https://llm-court-blond.vercel.app). It checks a Python function that should return true through 18. The original uses `n < 18`, so it fails at 18. Click the failed check to see the input, the expected and observed values, and the line of code. The repaired revision uses `n <= 18` and passes all eight inputs in the case. You can open the replay without an account.

![Recorded proceedings with the failed check at 18 and its evidence in the inspector](docs/screenshots/boundary-evidence.png)

## What happens in a case

You pick Generate, Audit, Repair, or Compare and confirm what the function should do. The Examiner records the criterion, the Defense puts forward a candidate, and the Forensic Expert checks its behavior. The Prosecutor points out failures. In a repair case, the worker keeps the original, makes a new revision, and checks it again. The trial profile helps decide when to involve the Jury. The Judge uses the mandatory evidence to decide the verdict. If a check is missing or outside the verifier’s scope, the verdict can be inconclusive.

The graphs are four ways to look at the same record. **Execution** shows which stages ran. **Knowledge** shows which rules applied and which precedents came back from the search. **Argumentation** connects claims and objections to their evidence. **Revision** shows what changed and which checks belong to each version. I usually open Revision first when I’m trying to see what a repair actually fixed.

![Revision graph linking both versions to their own checks and verdicts](docs/screenshots/revision-graph.png)

Supabase Auth gives each account a private case history. You can publish or withdraw a redacted snapshot, and signed-in readers can contribute evidence, raise objections, or take part in a blinded Human Jury round. An appeal opens a linked case and keeps the original verdict around. If you want live model opinions, you can bring your own Groq key (BYOK). The server stores it encrypted and shows the proposed disclosure before a trial uses it. Public registration is closed.

## A few things I wanted to try

**Lex** uses an ontology to work out which rules apply and searches for eligible precedents within the case owner’s history. The **neurosymbolic and defeasible reasoning** part handles exceptions and competing rules, then records why a rule applied. For a small subset of comparisons, a symbolic check can also produce a proof or a counterexample. **Computational argumentation** keeps the claims, rebuttals, and supporting evidence separate so you can follow a disagreement back to the check it’s about.

![Knowledge graph showing the recorded case scope and applicable boundary rule](docs/screenshots/knowledge-graph.png)

I also wanted to know whether a Jury answer changed because of the wording or because the models sometimes answer the same prompt differently. The **counterfactual audit** compares a framing change with an identical-input repeat under blinded aliases. The offline deliberation path uses **Bayesian reliability calibration** to track how advisory judgments have fared against independently verified outcomes. When the history is too thin, the votes get equal weight. The [recorded trial write-up](docs/research/BOUNDED-OWNER-TRIAL.md) has the actual model receipts. The [research handoff](docs/research/INDEPENDENT-REVIEWER-HANDOFF.md) explains what remains to be tested independently.

## Running it

The UI is React, TypeScript, and Vite, with Cytoscape for the graphs. FastAPI serves the API and LangGraph runs the case workflow. In production, both the UI and API live on Vercel. I keep the queue and checkpoints in Supabase PostgreSQL. Supabase Cron wakes a function when there’s work due, so a case can keep running after you close the browser. The free database can pause after inactivity. The [serverless runbook](docs/architecture/SERVERLESS-OPERATIONS.md) covers deployment, limits, and recovery.

**Just the replay.** With Node 24 and npm, run this from the repo root and open the preview URL. The guided trial uses synthetic data. The recorded trial replays a past live run.

```sh
npm ci --prefix frontend
VITE_ENABLE_OWNER_UI=false npm --prefix frontend run build
(cd frontend && ./node_modules/.bin/vite preview --host 127.0.0.1)
```

**The connected app.** You’ll also need Python 3.12, uv, and PostgreSQL. Create a local role and database, enable the `vector` extension, then use [.env.example](.env.example) to set up a root `.env` with `DATABASE_URL` and `OWNER_TOKEN`. Keep the provider flags off for a local deterministic run.

```sh
(cd backend && uv sync --frozen && uv run --offline --frozen alembic upgrade head)
npm ci --prefix frontend
```

Run these in three separate terminals from the repo root. Open the Vite URL (usually [port 5173](http://127.0.0.1:5173)) and use **Investigate** with your local owner token.

```sh
(cd backend && uv run --offline --frozen uvicorn app.main:app --host 127.0.0.1 --port 8000)
(cd backend && uv run --offline --frozen python -m app.investigations.worker)
VITE_ENABLE_OWNER_UI=true npm --prefix frontend run dev -- --host 127.0.0.1
```

For local account sign-in, configure Supabase Auth with provisioned users. Local BYOK also needs a persistent server-side Fernet key. The [native setup notes](docs/architecture/PORTFOLIO-OPERATIONS.md#native-postgresql-and-connected-startup) walk through the database and environment. To run the backend checks and offline regressions, use `make ci eval-smoke eval-offline`.

## What the verifier can check

The verifier reads supported Python syntax trees and checks every input in a declared integer interval of up to 128 values. The supported profiles cover comparisons, Boolean predicates, literal membership and matching, plus a bounded subset of local assignments and return branches. Submitted code stays inert. Unsupported code and exhausted checks leave the verdict inconclusive. A passing result applies to the exact revision and criterion you checked. The [operating limits](docs/architecture/OPERATING-LIMITS.md) spell out the supported shapes and caps.
