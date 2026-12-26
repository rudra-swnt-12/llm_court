"""Policy derivations from inferred applicability and admissible gate observations."""

from app.court.defeasible import Rule, RuleKind, Step, evaluate
from app.court.lex import COURT, LexContext
from app.court.verdict import Gate, GateStatus

POLICY_VERSION = "boundary-rules/v1"

RULES = (
    Rule(id="EVIDENCE-001", kind=RuleKind.STRICT, premises=("verified_mandatory_failure",),
         conclusion="acquittal_prohibited"),
    Rule(id="BOUNDARY-001", kind=RuleKind.STRICT, premises=("functional_scope", "resolved_check"),
         conclusion="policy_applied"),
    Rule(id="SHAPE-001", kind=RuleKind.STRICT, premises=("shape_scope", "resolved_check"),
         conclusion="policy_applied"),
    Rule(id="REVIEW-001", kind=RuleKind.DEFEASIBLE, premises=("advisory_dissent",),
         conclusion="additional_review"),
    Rule(id="REVIEW-002", kind=RuleKind.DEFEASIBLE, premises=("verified_all_mandatory",),
         conclusion="~additional_review"),
    Rule(id="REVIEW-003", kind=RuleKind.DEFEATER, premises=("assessment_sensitive",),
         conclusion="additional_review"),
)


def apply_policy(
    context: LexContext,
    gates: tuple[Gate, ...],
    *,
    advisory_dissent: bool = False,
    assessment_sensitive: bool = False,
) -> tuple[Step, ...]:
    facts: set[str] = set()
    if str(COURT.RequiredBoundaryEvidence) in context.policy_ids:
        facts.add("functional_scope")
    if str(COURT.PureBoundaryShape) in context.policy_ids:
        facts.add("shape_scope")
    mandatory = tuple(gate for gate in gates if gate.mandatory)
    if facts and all(gate.status is not GateStatus.UNKNOWN for gate in mandatory) and mandatory:
        facts.add("resolved_check")
    if any(gate.status is GateStatus.FAIL for gate in mandatory):
        facts.add("verified_mandatory_failure")
    if mandatory and all(gate.status is GateStatus.PASS for gate in mandatory):
        facts.add("verified_all_mandatory")
    if advisory_dissent:
        facts.add("advisory_dissent")
    if assessment_sensitive:
        facts.add("assessment_sensitive")
    return evaluate(frozenset(facts), RULES, (("REVIEW-002", "REVIEW-001"), ("REVIEW-003", "REVIEW-002")))
