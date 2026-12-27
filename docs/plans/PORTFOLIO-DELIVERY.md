# LLM Court portfolio release validation

The engineering release builds on `3054356` and preserves the Stage 9 visual baseline at `74b3917`. It supports a zero-cost offline replay and a tested loopback connected stack. Hosted production, manual assistive-technology acceptance and independent scientific validation remain separate.

## Implementation by phase

| Phase | Result and commit |
| --- | --- |
| E0 baseline | `fd708fe` records backend, connected Chrome, TypeScript, API drift, migration head, limits and immutable artifact identifiers. |
| E1 bounded verification | `5097c0c` adds capped source parsing and the opt-in predicate_locals API profile. Existing profiles and source/revision binding stay intact. The generated API enum is the sole frontend source change. |
| E2 mechanism engineering | `b735f4d` introduces relevance-first Lex ranking, finite affine certificates cross-checked against retained observations, blind-envelope/alias checks, provenance-checked calibration, and bounded, evidence-linked argumentation. |
| E3 recovery/security | `79efa94` adds isolated PostgreSQL process-interruption drills. Existing regression coverage includes stale evidence, stale owner sessions, cross-tenant resources, publication withdrawal, blind Jury and BYOK write-only handling. |
| E4 local stack and CI | `bc150d1` pins image digests, separates migrations/API/worker and requires connected fixture suites to execute without skips. The offline replay starts from a static build. |
| E5 release evidence | Firefox replay verified in matching Playwright Linux image. Updated runbooks, operating limits and portfolio walkthrough. Manual spoken screen-reader verification remains outstanding. |

## Verified Python coverage

| Feature | Verification result |
| --- | --- |
| Integer cutoffs and Boolean predicates | Existing comparison, predicate, membership and literal-match profiles retain their supported paths and recorded outcomes. |
| Typed locals | A single integer parameter; signed integers; one assignment per local along a path; integer addition/subtraction/comparisons; Boolean constants, logical operators, conditional expressions and simple return branches. All declared values are evaluated. |
| Definite assignment and types | Unknown, branch-local unbound, reassigned or mixed Boolean/integer operations are rejected. Requires a Boolean return on every path the profile admits. |
| Limits | Preflight source/token/grouping limits, bounded AST walk and profile node/lowering limits, exact integer magnitude guard and finite input cap. Failed budget or incomplete evaluation yields unknown evidence. |
| Test reference | An 80-case seeded property sweep tests 1,200 total input observations against a separate cutoff formula, including failing variants. Additional fixtures check unsupported constructs, parser budget, and end-to-end adjudication. |
| Symbolic | Existing comparison certificate and an affine positive-slope comparison fragment with straight-line local expressions. Exact threshold/witness arithmetic is checked against the full primary observations. Corrupted or unsupported evidence yields UNSUPPORTED. Broader branches can be verified by enumeration without a symbolic certificate. |
| Outside scope | Arbitrary calls, imports, side effects, loops, comprehensions, general Python execution, remote sandbox and solver installation. No property-based test or model assessment establishes a proof of arbitrary software. |

### Verification resource measurements

One local macOS arm64 process ran Python 3.12.14. Each profile checked a representative eligibility predicate across the full 128-value domain (−64 through 63, cutoff 12), with 30 warm-up calls followed by 300 measured calls. Each call produced 128 observations and an acquittal. The process peak RSS was 33.5 MiB, including interpreter and dependencies.

| Profile | Median (ms) | 95th percentile (ms) |
| --- | ---: | ---: |
| Boundary | 0.083 | 0.091 |
| Predicate | 0.215 | 0.230 |
| Membership | 0.205 | 0.211 |
| Literal match | 0.182 | 0.194 |
| Typed locals | 0.234 | 0.248 |

These measurements are single-process in-memory verification timings. They exclude API, database and queue overhead. The grammar and input budget checks remain the enforcement limits.

## Retrieval comparison

Both rankers processed the same authored engineering fixture. Two records are relevant, one is an eligible distractor, and one is out of scope. This is a local regression comparison.

| Query | Previous precision among up to 3 returns | Updated precision among up to 3 returns | Previous / updated recall@3 | Ineligible returns |
| --- | ---: | ---: | ---: | ---: |
| Eligible query | 2/3 | 2/2 | 2/2 and 2/2 | 0 and 0 |
| Empty query | 0/3 | Undefined (0 returns) | Undefined (0 relevant) | 0 and 0 |

The empty-query control improved from 0/1 to 1/1 correct empty responses. Vector similarity can refine an established lexical match; an ID-order fallback no longer passes as relevance. Existing same-owner, criterion, completed-run, oracle and retained revision checks stay in force. This fixture establishes a specific precision correction and does not estimate general ranking quality.

## Reliability, packaging and browser evidence

- **Backend:** 82 tests passed. Ruff, mypy, OpenAPI drift, smoke and historical offline regression evaluations passed. The latter ran offline from existing fixtures. Sealed research results and the independent runner were unchanged.
- **Recovery:** Four disposable PostgreSQL process drills passed: interrupted before checkpoint, interrupted inside a stage, interruption after preparation, and cancellation with replacement lease. Each checked stale update refusal and unique terminal event order. Existing mocked remote checks retained uncertainty and did not resend a dispatched slot.
- **Connected CI entry point:** 23 Chromium tests executed and passed with zero skips, failures or flakes, locally running the same script wired into hosted CI. It used local fake authentication and a real disposable worker/DB. The first hosted run reached 22/23. The offline summary assertion expired before reporting a response status. The revised test now explicitly checks HTTP 200 and the expected aggregate.
- **Compose and restore:** Pinned images built locally, PostgreSQL 16.12 became healthy, migration exited successfully and API readiness passed with head f053d87ce1a1. The backend ran as UID 10001 without test or environment files. A real worker sealed one local inert fixture, and a custom-format backup restored the same schema, 1 trial, 1 revision, 3 evidence records and 13 events with identical digests. This was a disposable restore drill, not a representative production-volume test.
- **Firefox:** Firefox 162.0.1 in the pinned Linux Playwright 1.66.1 image passed nine offline tests and all 23 connected tests with zero skips. These cover replay, four graphs, responsive themes, keyboard, automated accessibility, accounts and community. The earlier native macOS profile-launch problem was not retested after Linux passed.
- **Accessibility and demo:** The production build was exercised from the landing through the recorded trial and all four graphs in Chrome. The failed gate focus and independent evidence were visually reviewed. The preview made zero external or API requests. Automation includes accessible evidence/graph structure, keyboard focus restoration and reduced motion. Actual spoken VoiceOver/NVDA testing has not been performed.

## Portfolio walkthrough and blockers

1. Open the offline landing and enter the recorded trial. At input 18, inspect the failed gate and the unchanged line of source linked to REV-001.
2. Select REV-002 and compare the scoped acquittal and retained lineage. Visit the Revision and Argumentation graphs for the evidence and rule derivations.
3. Open Receipts to distinguish the local Jury checkpoint and skipped synthetic path from the six historical live Jury assessments. The synthetic guided replay is a separate path.
4. Use the [operations guide](../architecture/PORTFOLIO-OPERATIONS.md) for the build and local stack. The release folder includes a static ZIP, local screenshot gallery, exact retrieval counts and checksums.

Remaining release gates: manual VoiceOver or NVDA, hosted operations / TLS / proxy and demand validation, owner license/hosting decisions, and independently reviewed confirmatory custody. No new provider usage or public deployment was performed. Stage 9’s visual design, archived trial records and confirmatory lock remain intact.
