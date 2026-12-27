# Independent benchmark reviewer handoff

**Status · reviewer and custodian required.** The development and calibration fixtures are public synthetic material. The final benchmark, independent labels and approval receipt do not exist yet. The versioned CLI accepts only the synthetic pilot and refuses confirmatory bundles. Production data, unpublished owner cases, API credentials and the historical Groq results are outside the fresh benchmark.

## Roles and sequence

1. **Custodian** recruits an oracle author and a second reviewer who did not implement the evaluated mechanisms and are blind to system predictions. Record identities under access control and use stable aliases in the artifact. Keep author, reviewer and custody roles distinguishable. A third reviewer resolves disagreements or quarantines ambiguous cases.
2. **Author** builds small scope-appropriate Python eligibility and reasoning scenarios. Record licenses, source/template provenance, revision parents and criterion assumptions. Use a fresh family inventory, including supported correctness and errors, deliberately unsupported shapes, boundary shifts, missing evidence, ambiguous rules and argument cycles. Preserve controlled, meaningful baselines.
3. **Reviewer** derives expected outcomes independently, checks every finite-domain row against a separately written reference formula or a manual derivation, and confirms evidence links, supports, attacks, eligible precedents and exact policy conclusions. No evaluated verifier, model advice, consensus or existing research output may provide the reference. Do not run untrusted submissions on a host. Derive truth without executing candidate text. If a defensible oracle is unavailable, quarantine the case and record why before approval.
4. **Custodian** splits by family and origin, plus exact and normalized source, revision lineage and semantic similarity. Quarantine ambiguous near duplicates. Keep the content and labels distinct. Store only the label checksum, adjudication record and summary in review artifacts before prediction. Keep the label file out of the prediction account, runtime mounts, research cache, prompts and both lexical and ontology indexes.
5. **Reviewer and owner** approve ground truth, exclusion log, split, resource ceilings and preregistered analysis before predictions. Use auditable approval references separate from an editable JSON file. The approved run must state which custodian can release labels. The v1 pilot CLI remains locked until that separate approval has been verified.
6. **Prediction operator** receives only the input bundle and approved frozen protocol, writes the manifest and predictions into a fresh directory, and gives the custodian their digests. The **scoring operator** gets the reviewed label bundle only after those prediction bytes are sealed. Verify the hashes and approvals before scoring. Publish only owner-approved sanitized artifacts.
7. **Independent reproducer** verifies the bundle and reruns from the pinned commit and environment under the same cumulative budget ledger. First compare normalized predictions and scoring outputs. Timing and process memory can vary. A study on a fresh external corpus is separate from repeating the existing experiment.

## Form templates

The package types `InputBundle`, `LabelBundle` and `CustodyReceipt` in [contracts.py](../../backend/app/research/independent_v1/contracts.py) define the row and receipt fields. JSON Schema copies accompany the reproducibility package where provided. The CLI sample fixture artifacts illustrate format only.

| Form | Required fields and review checklist |
| --- | --- |
| Input bundle | Version, split, provenance, immutable case ID, family ID, source origin, public criterion, candidates, revision ancestry, permitted precedent candidates, facts, rules and priorities, named queried conclusion, typed argument graph. Include no expected outcome keys. Keep input and evaluation IDs stable. |
| Candidate oracle | Revision ID, exact source SHA-256, adjudication outcome, ordered all-input truth table with observed booleans, a witness when required, independent symbolic applicability/status, and a written explanation. The public criterion supplies the expected truth rule. The oracle separately supplies candidate truth. Unsupported code can have independently derivable truth even when the production verifier should abstain. |
| Mechanism oracle | Expected policy IDs, eligible and relevant precedent evidence IDs, signed conclusions and applicable rule witnesses, grounded argument labels, successful typed attacks and revision-specific evidence links. Include the empty result when applicable. Preserve asserted and inferred policy provenance in the review worksheet. |
| Issue record | Case/family, affected criterion, author result, blinded reviewer result, reference rationale without model output, decision, adjudicator and status. Treat unresolved or unavailable oracle as quarantine, not agreement. |
| Ground-truth approval | Canonical input/label/split-manifest hashes, provenance and license inventory, reviewer and custodian aliases, exclusions, approved protocol hash, reviewers’ dated decision and owner’s separate approval reference. |
| Prediction seal and label release | Prediction digest, commit, protocol digest, operator, UTC lock time, signed or attributable review approval references, custody receipt containing both the locked input and label digests, and the authorized release decision. |

### Minimal author worksheet

- Case, family, source origin and license.
- Confirmed function and closed domain. Explain the criterion and any policy scope assumptions.
- Revision and parent identifiers. List the truth table in domain order with input, criterion expectation and observed behavior from the independent reference.
- Verdict, symbolic applicability, and witness if present. Explain supported, unsupported or inconclusive status.
- Inferred policy IDs and why each rule is applicable. List eligible and relevant evidence separately. Explain every excluded near match.
- For each graph node, list its grounded label and source evidence. List supported attacks, note which ranks affect preference, and distinguish non-attacking support links.
- Record author, independent reviewer, discrepancies, final sign-off and whether the case survives leakage and scope checks.

### Release form keys

Use the `CustodyReceipt` fields `protocol_sha256`, `input_sha256`, `label_sha256`, `prediction_sha256`, `split_manifest_sha256`, `author`, `reviewer`, `custodian`, `reviewer_approval_reference` and `owner_approval_reference`. Hashes identify bytes or canonical bundles according to the matching artifact manifest. They establish artifact binding. The off-run review and approval record establishes authorization.

Approval of the reviewer package does not authorize provider calls, a production weight update, deployment or a merge.

## Reviewer and custodian intake package

The [reviewer kit](reviewer-kit/README.md) contains a task-by-task field guide, public practice and answers, blank review and custody forms, the proposed family inventory and power assessment, documented CPU and artifact reconciliation, a read-only public-pilot verifier and a clean-checkout reproduction guide. The owner sign-off sheet records the distinct ground-truth and execution decisions. No independent cohort or labels have been created for this handoff.
