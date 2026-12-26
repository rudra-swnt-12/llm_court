import pytest

from app.court.deliberation import MODELS
from app.court.reliability import beta_cdf, snapshot
from app.investigations.contracts import InvestigationRequest
from app.investigations.service import verify_request
from app.verification.record_demo import CRITERION, REVISIONS


def test_beta_posterior_matches_analytical_uniform_and_symmetric_cases():
    prior = snapshot(MODELS[0], ())
    assert prior.mean == 0.5
    assert prior.interval_95 == pytest.approx((0.025, 0.975), abs=1e-11)
    posterior = snapshot(MODELS[0], (True, False))
    assert (posterior.alpha, posterior.beta, posterior.mean) == (2, 2, 0.5)
    assert beta_cdf(0.25, 2, 2) == pytest.approx(5 / 32)
    assert posterior.status == "INSUFFICIENT_EVIDENCE" and posterior.weight == 1.0
    assert snapshot(MODELS[0], (True,) * 20).status == "PROFILED"


def test_connected_trial_pairs_and_mitigates_sensitivity_without_overriding_verified_failure():
    enquiry = InvestigationRequest(
        mode="REPAIR", criterion=CRITERION, candidates=(REVISIONS[0][1],), offline_deliberation=True,
    )
    result = verify_request(enquiry)
    trial = result["deliberation"]
    assert trial["disclosure"] == "LOCKED" and trial["synthetic"] is True
    assert trial["metrics"]["pairs"] == 4
    assert trial["metrics"]["counterfactual_flips"] == 1 and trial["metrics"]["unchanged_flips"] == 0
    assert trial["usage"]["completed_calls"] == 6 and trial["usage"]["external_calls"] == 0
    assert trial["mitigation"] == "ABSTAIN_FROM_SENSITIVE_ASSESSMENTS"
    original, repaired = result["candidates"]
    assert original["outcome"] == "GUILTY_REVISION_REQUIRED"
    assert repaired["outcome"] == "ACQUITTED"
    assert original["symbolic"]["counterexample"] == 18
    assert "undercuts" in {edge["kind"] for edge in original["argumentation"]["links"]}
    assert original["argumentation"]["objections"]
    assert all(item["authority"] == "argument_only" for item in original["argumentation"]["arguments"])
