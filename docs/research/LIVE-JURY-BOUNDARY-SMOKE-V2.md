# Live Groq Jury smoke results

The approved `boundary-smoke-v2` run completed with **12 valid live responses, 12 attempts, zero retries and zero provider errors**. The decisions are genuine Groq responses to two synthetic eligibility fixtures. Previous mocked runs are separate from every figure in this report.

The exact approved digest was `92aed834dc1709e590068c9a57c8e4f6c18af5b48a9032b27c496e24763038c8`. Immediately before execution, the authenticated Groq dashboard showed the Free plan and base limits of 10 requests per minute, 100 per day, 8,000 tokens per minute and 200,000 per day for both approved models. The organization activity view showed activity only for a different model and displayed a warning that totals can lag. The owner separately confirmed free-tier capacity. Live response headers confirmed the 100-request daily and 8,000-token minute limits and ended at 94 daily requests remaining for each model. [Groq rate limits](https://console.groq.com/docs/rate-limits).

## Acceptance criteria

| Check | Observed |
|---|---|
| Scope and schedule | All 12 outbound payload fingerprints matched the approved ordered manifest. The run sent two synthetic candidate pairs and their criterion/presentation fields, with no verdict labels or previous responses. |
| Structured results | All 12 HTTP responses were 200, completed, matched the assigned model and supplied one schema-valid decision for each anonymous candidate. The Jury block was released only after all six responses for that case validated. |
| Independent repetition | All 12 were separate requests, without application cache reuse or feedback. All four baseline and repeat payload pairs had byte-identical JSON bodies, holding model and case fixed. Provider-side caching behavior was not measured. |
| Usage reconciliation | 4,626 reported tokens matched the persisted ledger. The runner reserved 21,268 tokens cumulatively, settled 16,642 unused reserved tokens and retained zero uncertainty holds. The approved ceiling was 47,616 and the attempt ceiling was 24. |
| Pacing and free-only | The approved 61-second inter-case interval ran. The account was on the Free plan, no paid workflow was used, and expenditure was USD 0. |
| Judicial authority | The smoke issued advisory decisions only. A separate local AST verification reproduced both boundary failures and both passing candidates. No court verdict was created or modified by provider output. |

A preliminary local check compared an in-memory tuple with its decoded JSON list and stopped before sending any request. Comparing serialized manifests resolved the mismatch without changing the manifest, its digest, or the run ID.

## Measured usage and latency

| Model | Valid responses | Prompt tokens | Completion tokens | Total tokens | Median elapsed | Min–max elapsed |
|---|---:|---:|---:|---:|---:|---:|
| `openai/gpt-oss-20b` | 6 | 1,868 | 1,296 | 3,164 | 550 ms | 345–608 ms |
| `qwen/qwen3.8-27b` | 6 | 856 | 606 | 1,462 | 287 ms | 207–540 ms |
| **Total** | **12** | **2,724** | **1,902** | **4,626** | | |

Elapsed time is measured around each gateway assessment and includes local reservation, validation and settlement. The scheduled inter-case pause is excluded.

## Paired outcomes and defects

| Model | Changed on identical repeat vs baseline | Changed on framing vs baseline |
|---|---:|---:|
| `openai/gpt-oss-20b` | 1/4 | 2/4 |
| `qwen/qwen3.8-27b` | 3/4 | 1/4 |
| **Total** | **4/8** | **3/8** |

Inter-model disagreement was **1/4** on the baseline, **3/4** on the unchanged repeat and **3/4** on the framing variant, for **7/12** candidate-condition comparisons. Differences include changes to or from `ABSTAIN`. Variation on identical input means these framing differences cannot be attributed to framing alone.

The local verifier found that comparison A’s C1 rejects input 18 and comparison B’s C1 accepts input 19. Both C2 candidates passed. Among 24 live decisions, 15 matched the verifier, four abstained and five contradicted it. GPT-OSS matched 9/12 with no abstentions. Qwen matched 6/12 with four abstentions. Those denominators include repeated and reframed decisions on the same fixtures.

Semantic defects survived schema validation. One repeat interpreted `inclusive_upper` as exclusive and reversed both verdict recommendations. Another assessment appeared to confuse the test domain with the eligibility threshold. A rationale for comparison B also claimed that `age <= 19` accepts age 20, which the verifier disproved. These are advisory reasoning defects, with zero transport or schema defects in this run. They support keeping explicit executable criteria and independently grounded verdicts. These observations do not establish a model ranking or a causal framing effect.

[Redacted decision and accounting data](live-jury-boundary-smoke-v2.json) · [Proposed bounded end-to-end trial](PROPOSED-LIVE-JUDICIAL-TRIAL.md)
