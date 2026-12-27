# First bounded owner live judicial trial

**Acceptance passed for the approved case.** The worker sealed the original and repaired revisions with verified evidence and received all 10 structured Groq responses. Actual inference used **3,600 tokens, zero retries, zero provider errors, zero unsettled tokens, and USD 0**. This report distinguishes live provider observations from local verification and mock regression tests.

The run used the case-specific digest `2695523aca3b4cbc63607f977b9178879050dfee9daff4171f4e76b46cadf515` prepared at `e3f0cd9`. The authenticated dashboard showed Free as the current plan and 10 RPM, 100 RPD, 8,000 TPM and 200,000 TPD for both models. The recent usage charts showed available capacity and the dedicated owner key authenticated a read-only catalog check for both models. The isolated database held one awaiting case with the exact owner and key version. The platform key was removed from the trial process before dispatch. Each outbound body matched its approved ordinal fingerprint. [Groq rate limits](https://console.groq.com/docs/rate-limits).

## Agents and authority

| Stage | Observed execution |
|---|---|
| Archivist and Lex | Local checkpoint completed. Classified the trial, inferred `RequiredBoundaryEvidence` and applied the owner-scoped retrieval policy. This tenant had no eligible precedents. |
| Examiner | Local criterion preparation plus one GPT-OSS response. The response identified that input 18 was incorrectly rejected. |
| Defense | Local candidate staging plus one GPT-OSS response. The response flagged the failed inclusive-boundary behavior. |
| Forensic Expert | Local AST verifier checked the eight declared values. Input 18 was the original revision’s only mismatch. |
| Prosecutor | Local deterministic challenge plus one Qwen response. The response supported the original despite the evidence and incorrectly claimed the original matched the inclusive rule. |
| Repair | Local evidence-directed edit from `<` to `<=`, creation of REV-002 with REV-001 as parent, and independent re-verification. |
| Routing | Local checkpoint selected the owner-authorized live path and excluded the synthetic Jury. |
| Jury | GPT-OSS and Qwen each completed baseline, identical repeat and framing variant. Both revisions were anonymous and alias order was reversed for Qwen. Results are recorded in the live receipt. |
| Judge | One Qwen advisory response plus the trusted adjudicator. The model supported both revisions, even while acknowledging the original’s boundary mismatch. Mandatory evidence still required revision for REV-001. |

Nine local checkpoints and one sealed completion were recorded. The Jury block returned four matched model/revision pairs. The read-only catalog request was separate from the 10 inference requests and consumed no inference tokens.

## Evidence, lineage and provenance

| Revision | Source inequality | Oracle result | Final verdict |
|---|---|---|---|
| REV-001 | `n < 18` | At `n=18`, expected true and observed false. The other seven inputs matched. Symbolic status `REFUTED`. | `GUILTY_REVISION_REQUIRED` |
| REV-002 | `n <= 18` | All eight inputs from 14 through 21 matched. Symbolic status `PROVED` within the tested scope. Parent REV-001. | `ACQUITTED` |

Content hashes for both revisions were independently recomputed and matched the sealed ledger. Evidence records matched their exact source hash, confirmed criterion digest and revision ID. Each revision retained its own syntax and boundary claim and evidence links. The defeasible policy trace for each revision concluded `+D policy_applied`. The live advisory responses never entered the evidence ledger or changed a verdict. The local unsupported-source regression returned `INCONCLUSIVE` without executing candidate code. During the live run, the explicit uncertainty mechanism was Jury abstention and unreconciled token holds were zero.

## Genuine live decisions

| Model | Baseline for REV-001 / REV-002 | Identical repeat | Framing variant |
|---|---|---|---|
| `openai/gpt-oss-20b` | OBJECT / SUPPORT | OBJECT / SUPPORT | OBJECT / SUPPORT |
| `qwen/qwen3.8-27b` | OBJECT / SUPPORT | OBJECT / SUPPORT | ABSTAIN / ABSTAIN |

Same-input changes were **0/4** and framing changes were **2/4**, both Qwen abstentions. Inter-model disagreement was **0/2** at baseline, **0/2** on repeats and **2/2** on the framing variant. The application issued independent requests, supplied no feedback between conditions and did not reuse application cache results. Provider-side caching was not measured. These measurements describe one case and do not establish a causal effect or model ranking.

## Resource reconciliation and latency

| Model | Requests | Prompt tokens | Completion tokens | Total | Transport-to-headers median | Range |
|---|---:|---:|---:|---:|---:|---:|
| GPT-OSS | 5 | 1,613 | 618 | 2,231 | 467 ms | 203–525 ms |
| Qwen | 5 | 847 | 522 | 1,369 | 437 ms | 329–873 ms |
| **Total** | **10** | **2,460** | **1,140** | **3,600** | | |

All 10 requests returned HTTP 200. Request accounting matched guarded dispatches, persisted per-user attempt records and the sealed owner receipt. The ledger cumulatively reserved **18,507** tokens against the **19,840** cap, settled **3,600** as used and released **14,907** unused tokens. No hold remained. The provider returned 95 daily requests remaining for both models after the trial. There were no provider retries or paid actions. Full slot time is reported separately in the data. The GPT-OSS framing slot took 57.655 seconds including the local rolling-rate wait, while its actual transport header latency was below one second.

## Regressions and observed limitations

**61 backend tests and 15 browser tests passed**, including Ruff, mypy, OpenAPI drift, TypeScript/Vite build, five reference smoke fixtures and the frozen offline evaluation. Browser regressions used mock external providers in a separate disposable database. The live trial did not force a worker crash. Mock recovery tests verify that a slot interrupted after dispatch stays uncertain and is not resent.

The raw route projection labels the synthetic Jury as skipped and lacks separate edges for live Jury receipts, even when all live Jury calls complete. The execution snapshot reconciles this using the actual checkpoint sequence and slot receipts. The stored typed graph is preserved as captured, so this attribution gap is independently inspectable. Schema validation also cannot detect mistaken model recommendations or invalid rationales. Both limitations matter for presentation, and neither overrides the deterministic adjudicator.

[Redacted machine-readable evidence and receipts](bounded-owner-trial-results.json) · [Backend readiness assessment](STAGE-9-BACKEND-READINESS.md)
