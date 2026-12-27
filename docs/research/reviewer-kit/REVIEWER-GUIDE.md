# Reviewer guide

1. Ask the custodian for the input-only case packet, rubric and role assignment. The oracle author and independent reviewer work separately. Keep predictions and the other reviewer’s work closed until both worksheets are submitted.
2. Record case ID, family, origin, license, criterion, revision IDs and source digests. Separate the declared scope from general program behavior. Treat candidate source as inert text.
3. Derive the truth table for the full closed interval by hand or with an independently written specification formula. Check every input against the criterion and record a failing witness when one exists. A valid oracle can know the behavior of an unsupported submission while the evaluated verifier should abstain.
4. Complete the mechanism fields below. Give a derivation or rule/evidence reference per nontrivial label. Mark missing oracles for quarantine. Use the [case worksheet](forms/CASE-WORKSHEET.md) before transcribing machine-readable fields.
5. Send the dated worksheet privately to the custodian. Resolve disagreements before sealing. Check the gold digest after resolution and keep labels away from prediction operators.

| Mechanism | What it does | Independent labels or eligibility decisions |
| --- | --- | --- |
| Ontology and precedent | Lex infers applicable policy and ranks eligible prior evidence. | Name the applicable policy set and distinguish asserted from inferred relations. Mark every offered precedent eligible or ineligible before ranking. List the relevant subset, exclusions and genuinely empty queries. |
| Counterfactual audit | Compares advisory decisions for identical inputs and presentation variants. | Mark whether each change preserves substantive input, list changed fields and justify exclusions. Check blind aliases privately and confirm the same candidate, criterion and evidence. Flips are observed after prediction sealing. |
| Symbolic and defeasible reasoning | Checks a bounded domain and resolves competing rules. | Provide ordered candidate truth values, adjudication, symbolic applicability and expected certificate class, plus a verified witness if required. Record exact signed conclusions for the queried rule (+D, +d), witness rule IDs and reasons for priorities, ties and defeaters. |
| Bayesian reliability | Scores forecasts of future advisory correctness. | Define the correctness target and when its label becomes available. Record model/version/role, family, chronology, eligibility, repeats and abstentions. Probabilities and scores belong to the output. |
| Computational argumentation | Resolves attacks and undercuts with evidence preference. | List IN, OUT or UNDECIDED for every node, successful and blocked attacks with their types, and evidence links bound to the revision. List supports separately. An IN label alone cannot satisfy a mandatory evidence gate. |

The pinned contract defines which fields the current scorer consumes. The worksheets retain extra review provenance for treatment validity, typed attacks and asserted/inferred reasons. A future authorized scorer must freeze mappings before unblinding.

Use the [disagreement form](forms/DISAGREEMENT.md) for inconsistent criteria, missing evidence, contamination, unknown source licensing and unresolved reviewers. Preserve affected IDs, quarantine before locking and record post-lock issues under the predefined exclusion rule.
