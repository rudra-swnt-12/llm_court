# LLM Court offline intelligence delivery

Local branch `development/intelligence-upgrade` retains the validated release `dc443b1` and planning commit `2b0f9ae`. This delivery covers an integrated bounded implementation through the approved offline phase. The full M0–M12 upgrade is still open. The provisional frontend remains in use.

## What is now executable

An owner can open a **Repair** case for `def eligible(age):\n    return age < 18`, confirm the inclusive age-18 criterion over inputs 16–20, and select **Include synthetic blinded deliberation**. After completion, the intelligence panel shows:

- **Lex** using trusted versioned RDF, SHACL validation, OWL RL inference and SPARQL policy lookup. Historical eligible records are selected from published bounded observations before lexical, graph and optional vector ranking. Existing legacy solutions are not promoted to authoritative precedent.
- **Independent evidence** bound to trial, criterion version, source hash and revision. The original comparison has a counterexample at 18, the revised comparison has fresh evidence, and the bounded symbolic certificate proves the repaired cutoff over the declared domain.
- **Defeasible policy reasoning** with strict and defeasible rules, priorities and defeaters. Inspect actual proof tags and rule identifiers. A verified blocking failure remains authoritative even when an assessment recommends acceptance.
- **Grounded argumentation** showing support, rebuttal, undercut and scoped objections. Grounded labels are argument statuses. They are separate from independently verified facts.
- **Synthetic blinded comparisons** with randomized candidate presentation, assigned aliases, an unchanged-input repeat, a single declared framing change, matched substantive fingerprints and descriptive uncertainty. In the repair case, one of four matched assessments changed under presentation and none changed in the unchanged repeats. The protocol excludes the affected assessment from advisory influence.
- **Versioned Bayesian profiles** with frozen pre-trial snapshots, Beta-Bernoulli posterior intervals, sparse-data handling and cluster-deduplicated labels sourced from confirmed independently checked observations. These profiles describe fixture assessors, not live models.

The same case retains real execution activity, source revisions and verdict history. It can download a redacted summary or the prior engineering report and repair patch. Owner-authenticated legacy advice can be linked to identical saved draft content. The browser exchanges the owner bearer token for an HTTP-only same-origin session. Existing API bearer clients remain supported.

## Milestones and commits

| Commit | Slice | Main artifacts and validation |
|---|---|---|
| `68e2b75` | M2 typed foundation | Trial, criterion, revision and evidence ledger. Stale/cross-scope input tests. Real PostgreSQL migration and reused browser regression. |
| `9394918` | M3 offline provider gateway | Typed interface, bounded request and response contract, independent repeats, cache namespaces and denied live transport. Gateway tests. |
| `ed0d852` | M4 offline verification expansion | Optional pure Python Boolean predicate profile, bounded comparison certificate, disabled and recorded isolation. Unit tests exercise all three. |
| `13d72c5` | M6–M11 integrated offline application | Lex, defeasible reasoning, grounded disputes, blinded synthetic deliberation, reliability snapshots, legacy import, recovery checkpoints, events/control, owner sessions, typed inspection and redacted reports. Integrated PostgreSQL browser trial and frozen offline experiment. |
| Current delivery commit | Session and validation finish | Explicit browser session sign-out, corrected viewport captures, and consolidated implementation report. |

[Milestone status](STATUS.md), [137-item traceability](TRACEABILITY.md), and [decisions](DECISIONS.md) identify validation scope and implementation gaps. The [live pilot proposal](M11-LIVE-PILOT.md) is separate from the existing synthetic experiment.

## Validation

| Check | Actual result |
|---|---|
| Backend `make ci` | 40 tests passed. Ruff passed and mypy checked 53 source files. One existing Starlette HTTPX deprecation warning. |
| PostgreSQL migrations | Upgraded from the baseline Alembic head with a seeded legacy case. The original verdict and unverified eligibility remained intact. `alembic check` reported no pending migration operations. |
| PostgreSQL recovery | One process prepared a sealed result and exited. A second process used an expired test lease, reused the result, published once, and rejected duplicate publication. No synthetic assessment needed to be executed again. |
| `npm test` with PostgreSQL, API and worker | 11 browser tests passed, covering baseline workflows plus the integrated repair, aggregate research access, redacted report and cursor-follow stream. |
| OpenAPI and build | Generated types matched the API. TypeScript/Vite build passed. |
| `make eval-smoke` | 5 of 5 deterministic development fixtures matched. |
| `make eval-offline` | Five offline arms matched 3 of 3 scoped fixture holdout labels. Synthetic assessor calls per arm were 0, 3, 18, 6 and 18. No live calls. The two ablations vary advisory research behavior while preserving mandatory verified gates. |
| Visual review | Owner intelligence captures at 1440, 1280, 768 and 390 px in dark and light themes, with additional viewport captures of the proof area. The current interface is provisional. |

The research protocol freezes development, calibration and fixture holdout splits before live tuning. The small labelled experiment validates code behavior and reproducibility. It does not measure real model quality, debiasing efficacy or general code correctness.

## Running and recovering the release

The Git bundle contains the full local branch history. Use the README to run the PostgreSQL API and worker, then enable the owner frontend locally. Use the static replay when the API or provider is unavailable. The disabled isolation adapter reports `NOT_RUN`.

The new migrations are additive. Retain a tested snapshot before migration and use the preserved release branch or a separate restored database for rollback where newer records cannot be read. Do not drop tables that hold completed trial, evidence, reliability or checkpoint data as a routine rollback. The previous working branch and `main` are unchanged.

## Validated, simulated and still open

- **Locally validated** — Typed trial/evidence binding, narrow predicate checking and comparison proof, ontology inference and retrieval, rule evaluation, grounding and objections, synthetic profile persistence, sessions, exports, bounded event streaming and worker recovery.
- **Simulated** — Offline jury assessments, framing behavior, fixture-based provider outcomes and all reported research observations using those assessors.
- **Partial** — Full ontology vocabulary and precedence correction history, arbitrary verified Python tools, generalized rule grounding, user-authored objections and appeal categories, full adaptive profiles and node-level recovery, shared live/replay projection and full graph workspaces. The held-out fixture set and its two ablations are not the complete research program.
- **Externally blocked** — Live model version and provider validation, provider-specific disclosure and actual rate-limit/spend reconciliation, arbitrary-code sandbox verification, broader model evaluation, hosted release checks and deployment.
- **Deferred by approval** — Stage 9 comprehensive frontend design, publication to GitHub, merge, release or deployment. No such action was taken.
