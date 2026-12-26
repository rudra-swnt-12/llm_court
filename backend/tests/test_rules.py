import pytest

from app.court.defeasible import Rule, RuleKind, evaluate
from app.investigations.contracts import InvestigationRequest
from app.investigations.service import verify_request
from app.verification.record_demo import CRITERION, REVISIONS


def tags(rules, facts=(), priorities=()):
    return {(record.tag, record.literal) for record in evaluate(frozenset(facts), rules, priorities)}


def test_strict_rules_and_exceptions():
    strict = Rule(id="S", kind=RuleKind.STRICT, conclusion="safe")
    exception = Rule(id="E", kind=RuleKind.DEFEASIBLE, conclusion="~safe")
    assert ("+d", "safe") in tags((strict, exception), priorities=(("E", "S"),))
    assert ("+d", "~safe") not in tags((strict, exception), priorities=(("E", "S"),))
    default = Rule(id="D", kind=RuleKind.DEFEASIBLE, conclusion="safe")
    assert ("+d", "~safe") in tags((default, exception), priorities=(("E", "D"),))
    assert {("-d", "safe"), ("-d", "~safe")} <= tags((default, exception))


def test_team_defeat_and_defeaters():
    primary = Rule(id="A", kind=RuleKind.DEFEASIBLE, conclusion="p")
    secondary = Rule(id="B", kind=RuleKind.DEFEASIBLE, conclusion="p")
    opposing = Rule(id="C", kind=RuleKind.DEFEASIBLE, conclusion="~p")
    objection = Rule(id="D", kind=RuleKind.DEFEATER, conclusion="~p")
    assert ("+d", "p") in tags((primary, secondary, opposing, objection), priorities=(("A", "C"), ("B", "D")))
    assert ("+d", "~p") not in tags((primary, objection), priorities=(("D", "A"),))
    with pytest.raises(ValueError, match="Cyclic"):
        tags((primary, opposing), priorities=(("A", "C"), ("C", "A")))


def test_owner_trial_applies_inferred_policy_before_judicial_verdict():
    result = verify_request(InvestigationRequest(mode="AUDIT", criterion=CRITERION, candidates=(REVISIONS[0][1],)))
    report = result["candidates"][0]
    assert report["outcome"] == "GUILTY_REVISION_REQUIRED"
    positive = {step["literal"]: step["rules"] for step in report["policy_reasoning"]["steps"] if step["tag"] == "+D"}
    assert positive["policy_applied"] == ["BOUNDARY-001"]
    assert positive["acquittal_prohibited"] == ["EVIDENCE-001"]
