import random

import pytest

from app.court.verdict import GateStatus, Outcome
from app.investigations.agent_graph import GraphInputs, run_graph
from app.investigations.contracts import InvestigationRequest, Mode
from app.verification.boundary import BoundaryCriterion, verify_boundary
from app.verification.locals_profile import PROFILE, verify_locals
from app.verification.predicate import verify_profile

CRITERION = BoundaryCriterion(function="eligible", first_input=-5, last_input=9, inclusive_upper=3)


def test_seeded_reference_equivalence_exhaustively_checks_every_declared_input():
    generator = random.Random(43427)
    for _ in range(80):
        cutoff = generator.randint(-9, 12)
        offset = generator.randint(-15, 15)
        source = (
            f"def eligible(x):\n    adjusted = x + {offset}\n"
            f"    limit = {cutoff + offset}\n    eligible_value = adjusted <= limit\n"
            "    if eligible_value:\n        return True\n    return False\n"
        )
        result = verify_profile(source, "REV-001", CRITERION, PROFILE)
        rows = result.evidence[-1].observations
        assert [(r.input, r.observed) for r in rows] == [(x, x <= cutoff) for x in range(-5, 10)]
        assert result.gates[-1].status == (GateStatus.PASS if cutoff == 3 else GateStatus.FAIL)
        assert verify_profile(source, "REV-001", CRITERION, "predicate").outcome == Outcome.INCONCLUSIVE


@pytest.mark.parametrize("body", [
    "a = x\n    a = 3\n    return a >= 0",
    "if x < 0:\n        x1 = x\n    return x1 < 3",
    "b = True\n    return b < 3", "return x + True <= 3", "return x",
    "return abs(x) < 3", "return x * 2 < 3", "return x <= 1000000001",
    "if x < 0:\n        return True",
])
def test_unavailable_results_cannot_pass(body):
    result = verify_locals(f"def eligible(x):\n    {body}\n", "REV-001", CRITERION)
    assert result.outcome == Outcome.INCONCLUSIVE
    assert result.gates[-1].status == GateStatus.UNKNOWN
    assert not result.gates[-1].evidence_ids


def test_parser_budget_exhaustion_is_unknown_without_behavior_evidence():
    source = "def eligible(x):\n    return " + "(" * 60 + "x <= 3" + ")" * 60
    assert verify_boundary(source, "REV-001", CRITERION).outcome == Outcome.INCONCLUSIVE
    assert verify_locals(source, "REV-001", CRITERION).outcome == Outcome.INCONCLUSIVE


def test_profile_runs_through_existing_adjudication_and_retains_revision():
    code = "def eligible(x):\n    cutoff = 3\n    return x <= cutoff\n"
    request = InvestigationRequest(mode=Mode.AUDIT, criterion=CRITERION, candidates=(code,), verifier_profile=PROFILE)
    result = run_graph(GraphInputs(request=request))["candidates"][0]
    assert result["revision_id"] == "REV-001"
    assert result["outcome"] == Outcome.ACQUITTED
    assert any(item["tool"] == "python-ast-locals/v1" for item in result["evidence"])


@pytest.mark.parametrize(("limit", "status", "witness"), [(5, "PROVED", None), (4, "REFUTED", 3)])
def test_affine_locals_certificate_matches_separately_interpreted_rows(limit, status, witness):
    from app.verification.symbolic import prove_affine_locals

    source = f"def eligible(x):\n    shifted = x + 2\n    return shifted <= {limit}\n"
    checked = verify_locals(source, "REV-001", CRITERION)
    certificate = prove_affine_locals(source, CRITERION, checked)
    assert certificate.status == status
    assert certificate.counterexample == witness
    evidence = checked.evidence[-1]
    rows = evidence.observations
    tampered = evidence.model_copy(update={
        "observations": (rows[0].model_copy(update={"observed": not rows[0].observed}), *rows[1:]),
    })
    assert prove_affine_locals(source, CRITERION, checked.model_copy(update={
        "evidence": (*checked.evidence[:-1], tampered),
    })).status == "UNSUPPORTED"
