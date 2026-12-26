# Proposed bounded end-to-end live judicial trial

**Proposal only. Separate case-specific approval is required.**

Use one private `COMPARE` case with the high-court profile and one functional criterion. Supply two short, synthetic `eligible(n)` implementations, one using `n < 18` and one using `n <= 18`. The verifier checks the integer domain 14–21 with inclusive upper bound 18. The first candidate should produce `GUILTY_REVISION_REQUIRED` with counterexample 18 and the second should produce `ACQUITTED`. The local verifier and owner-plan builder accepted this proposed fixture without a network call.

| Stage | Proposed role and disclosure |
|---|---|
| Examiner and Defense | GPT-OSS, one call each, with the synthetic criterion and anonymous candidates. |
| Prosecutor and Judge | Qwen, one call each, with the synthetic inputs and a deterministic gate summary. Their outputs remain advisory. |
| Jury | Three calls per model, consisting of baseline, identical repeat and framing variant. Counterbalance candidate order between models. Record repeat instability separately from framing sensitivity. |
| Lex and Forensic Expert | Local retrieval and deterministic AST analysis. Retain applicable policy, source and criterion bindings, evidence IDs and the concrete counterexample. No remote calls from these roles. |
| Verdict | Trusted deterministic executor writes the sealed result. A model recommendation cannot clear a failing evidence gate. |

The runner preview produced **10 requests, at most 10 attempts, zero retries, a 19,840-token maximum reservation, and USD 0 authorized spend**. Each payload is capped at 1,600 estimated input and 384 completion tokens. The owner must select a verified dedicated Free-plan credential and set per-account limits sufficient for this case. The archive should retain ten receipts, all persisted reservations and settlements, and independent Jury comparisons. Unknown token counts remain explicit holds. Unexpected disclosure, loss of free-only capacity, or any budget violation stops further attempts.

Before dispatch, prepare the real case and credential version and generate the exact owner preview. Present its digest and obtained quota for separate approval. The approved smoke digest cannot authorize this trial. A successful trial requires the sealed verdicts and linked evidence to match the local expectations, all planned provider responses to validate, and the account’s usage ledger to reconcile. The single-fixture result should be treated as an engineering acceptance check.

Follow-up criteria clarification can state explicitly that the listed input range is the domain under test and booleans must equal `n <= 18` within it. Any change in live payload text must be included in the case-specific preview and approval.
