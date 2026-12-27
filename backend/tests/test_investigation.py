from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.investigations.contracts import InvestigationRequest
from app.investigations.service import (
    LEASE_SECONDS,
    acquire,
    complete,
    confirm,
    submit,
    verify_request,
)
from app.main import app
from app.verification.record_demo import CRITERION, REVISIONS


@pytest.fixture
def database() -> Iterator[Session]:
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    try:
        with Session(engine) as db:
            yield db
    finally:
        engine.dispose()


def audit_request() -> InvestigationRequest:
    return InvestigationRequest(mode="AUDIT", criterion=CRITERION, candidates=(REVISIONS[0][1],))


def test_expired_worker_cannot_publish_and_claims_are_unique(database):
    case = submit(database, audit_request(), "lease")
    assert acquire(database, 1) is None
    confirm(database, case.id)
    first = acquire(database, 1)
    assert first is not None
    assert acquire(database, 2) is None
    replacement = acquire(database, 1 + LEASE_SECONDS)
    assert replacement is not None
    assert replacement.epoch == first.epoch + 1
    result = verify_request(audit_request(), replacement.trial)
    assert replacement.trial == first.trial
    assert not complete(database, first, 2 + LEASE_SECONDS, result)
    assert complete(database, replacement, 2 + LEASE_SECONDS, result)
    assert not complete(database, replacement, 2 + LEASE_SECONDS, result)
    assert acquire(database, 3 + LEASE_SECONDS) is None


def test_owner_audit_preserves_code_and_recovers_events(database, monkeypatch):
    monkeypatch.setattr(settings, "OWNER_TOKEN", SecretStr("offline-owner"))
    app.dependency_overrides[get_db] = lambda: database
    request = audit_request().model_dump(mode="json")
    headers = {"Authorization": "Bearer offline-owner", "Idempotency-Key": "audit"}
    try:
        with TestClient(app) as client:
            assert client.post("/api/v1/cases", json=request).status_code == 401
            initial = client.post("/api/v1/cases", json=request, headers=headers)
            assert initial.status_code == 202
            created = initial.json()
            assert created["state"] == "awaiting_confirmation"
            assert client.post("/api/v1/cases", json=request, headers=headers).json() == created
            changed = {**request, "candidates": [REVISIONS[1][1]]}
            assert client.post("/api/v1/cases", json=changed, headers=headers).status_code == 409
            url = f"/api/v1/cases/{created['id']}"
            assert client.post(f"{url}/criteria/confirm", headers=headers).json()["state"] == "queued"
            assert client.post(f"{url}/criteria/confirm", headers=headers).json()["sequence"] == 2

            claim = acquire(database, 1)
            assert claim is not None
            report = verify_request(InvestigationRequest.model_validate(claim.request), claim.trial)
            assert complete(database, claim, 2, report)
            response = client.get(url, headers=headers).json()
            assert response["state"] == "completed"
            assert response["request"]["candidates"] == [REVISIONS[0][1]]
            assert response["result"]["candidates"][0]["outcome"] == "GUILTY_REVISION_REQUIRED"
            ledger = client.get(f"{url}/trial", headers=headers).json()
            assert ledger["trial"]["id"] == claim.trial.id
            assert ledger["revisions"][0]["source"] == REVISIONS[0][1]
            assert ledger["evidence"][0]["criterion_digest"] == claim.trial.criterion.digest
            assert "ledger" not in response["result"]
            exported = client.get(f"{url}/export", headers=headers)
            assert exported.status_code == 200
            assert exported.headers["Cache-Control"] == "no-store"
            payload = exported.json()
            assert payload["criterion_version"] == 1
            assert "source" not in payload["revisions"][0]
            assert "legacy_advice" not in payload
            events = client.get(f"{url}/events", headers={**headers, "Last-Event-ID": "2"})
            assert events.status_code == 200
            assert events.text.count("id: ") == 2
            assert "id: 3\nevent: trial.started" in events.text
            assert "id: 4\nevent: trial.completed" in events.text
            assert "criteria.confirmed" not in events.text
    finally:
        app.dependency_overrides.clear()


def test_compare_can_report_no_preference():
    sources = (REVISIONS[1][1], "def eligible(n):\n    return n < 19\n")
    report = verify_request(InvestigationRequest(mode="COMPARE", criterion=CRITERION, candidates=sources))
    assert report["comparison"]["preferred_revision"] is None
    assert all(candidate["outcome"] == "ACQUITTED" for candidate in report["candidates"])

    mixed = tuple(source for _, source in REVISIONS)
    report = verify_request(InvestigationRequest(mode="COMPARE", criterion=CRITERION, candidates=mixed))
    assert report["comparison"]["preferred_revision"] == "REV-002"


def test_generate_and_repair_verify_their_own_source():
    generated = verify_request(InvestigationRequest(mode="GENERATE", criterion=CRITERION))
    assert generated["candidates"][0]["outcome"] == "ACQUITTED"
    assert "age" not in generated["candidates"][0]["source"]
    source = "def eligible(age):\n    return age < 18  # keep this comment"
    repaired = verify_request(InvestigationRequest(mode="REPAIR", criterion=CRITERION, candidates=(source,)))
    original, revision = repaired["candidates"]
    assert original["source"] == source
    assert original["outcome"] == "GUILTY_REVISION_REQUIRED"
    assert revision["outcome"] == "ACQUITTED"
    assert revision["source"].endswith("age <= 18  # keep this comment")
    assert original["content_hash"] != revision["content_hash"]
    assert repaired["patch"].count("No newline at end of file") == 2


def test_policy_review_measures_policy_shape_independently_of_functional_behavior():
    accepted = verify_request(InvestigationRequest(
        mode="POLICY_REVIEW", criterion=CRITERION, policy_version="boundary-function/v1",
        candidates=(REVISIONS[0][1],),
    ))
    assert accepted["candidates"][0]["outcome"] == "ACQUITTED"
    assert accepted["policy_version"] == "boundary-function/v1"
    rejected = verify_request(InvestigationRequest(
        mode="POLICY_REVIEW", criterion=CRITERION, policy_version="boundary-function/v1",
        candidates=("def eligible(age):\n    return bool(age)\n",),
    ))
    assert rejected["candidates"][0]["outcome"] == "GUILTY_REVISION_REQUIRED"


def test_appeal_rechecks_new_criterion_and_keeps_original(database):
    from app.investigations.contracts import AppealRequest
    from app.investigations.service import AppealConflict, open_appeal

    original = submit(database, audit_request(), "original")
    confirm(database, original.id)
    claim = acquire(database, 1)
    assert claim is not None
    first = verify_request(audit_request())
    assert complete(database, claim, 2, first)

    correction = AppealRequest(inclusive_upper=17, reason="Clarified age range.")
    appeal = open_appeal(database, original.id, correction, "appeal")
    assert appeal is not None
    assert appeal.supersedes_id == original.id
    assert appeal.state == "awaiting_confirmation"
    assert open_appeal(database, original.id, correction, "appeal").id == appeal.id
    with pytest.raises(AppealConflict, match="already has a successor"):
        open_appeal(database, original.id, correction, "another")
    assert original.result == first
    payload = {name: value for name, value in appeal.request.items() if name != "appeal"}
    second = verify_request(InvestigationRequest.model_validate(payload))
    assert first["candidates"][0]["outcome"] == "GUILTY_REVISION_REQUIRED"
    assert second["candidates"][0]["outcome"] == "ACQUITTED"


def test_offline_assessment_profiles_are_frozen_and_cluster_labels_are_deduplicated(database):
    from app.investigations.calibration import previous_profiles
    from app.investigations.trials import eligible_precedents

    request = audit_request().model_copy(update={"offline_deliberation": True})
    prior_id = None
    for index, key in enumerate(("first-assessment", "correlated-assessment")):
        case = submit(database, request, key)
        confirm(database, case.id)
        claim = acquire(database, index * 2 + 1)
        assert claim is not None
        profiles = previous_profiles(database)
        assert [profile.successes for profile in profiles] == [index, index]
        precedents = eligible_precedents(database, claim.trial)
        result = verify_request(request, claim.trial, precedents, profiles)
        assert [profile["successes"] for profile in result["deliberation"]["profiles"]] == [index, index]
        if prior_id:
            assert result["knowledge"]["precedents"][0]["case_id"] == prior_id
        assert complete(database, claim, index * 2 + 2, result)
        prior_id = case.id
    assert [profile.successes for profile in previous_profiles(database)] == [1, 1]


def test_prepared_checkpoint_can_publish_after_worker_disappears(database):
    from app.investigations.service import prepare_completion, prepared_result

    case = submit(database, audit_request(), "checkpoint")
    confirm(database, case.id)
    original = acquire(database, 1)
    assert original is not None
    result = verify_request(audit_request(), original.trial)
    assert prepare_completion(database, original, 2, result)
    reclaimed = acquire(database, 1 + LEASE_SECONDS)
    assert reclaimed is not None and reclaimed.trial == original.trial
    assert not prepare_completion(database, original, 2 + LEASE_SECONDS, {"mismatched": True})
    assert prepared_result(database, reclaimed) == result
    assert complete(database, reclaimed, 2 + LEASE_SECONDS, result)
    assert prepared_result(database, reclaimed) is None


def test_owner_control_fences_running_work_and_retains_history(database):
    from app.investigations.contracts import TrialAction
    from app.investigations.service import control_trial

    case = submit(database, audit_request(), "controlled")
    confirm(database, case.id)
    original = acquire(database, 1)
    assert original is not None
    paused = control_trial(database, case.id, TrialAction.PAUSE)
    assert paused is not None and paused.state == "paused"
    assert not complete(database, original, 2, verify_request(audit_request(), original.trial))
    assert acquire(database, 3) is None
    resumed = control_trial(database, case.id, TrialAction.RESUME)
    assert resumed is not None and resumed.state == "queued"
    next_claim = acquire(database, 4)
    assert next_claim is not None and next_claim.epoch > original.epoch
    cancelled = control_trial(database, case.id, TrialAction.CANCEL)
    assert cancelled is not None and cancelled.state == "cancelled"
    assert not complete(database, next_claim, 5, verify_request(audit_request(), next_claim.trial))


def test_legacy_advice_is_bound_to_the_same_source_and_never_sets_verdict(database):
    from app.db.models.case import Case
    from app.investigations.advisory import LegacyAdvice, LegacyAdviceConflict
    from app.investigations.contracts import request_from_snapshot

    legacy = Case(
        query="Check eligibility", solution=REVISIONS[0][1], status="completed",
        advisory_summary="The model supported this draft.", rounds=2,
    )
    database.add(legacy)
    database.commit()
    trial_request = audit_request().model_copy(update={"legacy_case_id": legacy.id})
    case = submit(database, trial_request, "legacy-attached")
    confirm(database, case.id)
    claim = acquire(database, 1)
    assert claim is not None
    snapshot = LegacyAdvice.model_validate(claim.request["legacy_advice"])
    outcome = verify_request(request_from_snapshot(claim.request), claim.trial, legacy_advice=snapshot)
    assert outcome["candidates"][0]["outcome"] == "GUILTY_REVISION_REQUIRED"
    assert outcome["legacy_advice"]["authority"] == "ADVISORY_ONLY"
    with pytest.raises(LegacyAdviceConflict):
        submit(database, trial_request.model_copy(update={"candidates": (REVISIONS[1][1],)}), "legacy-mismatch")


def test_filings_and_precedent_invalidation_do_not_rewrite_a_sealed_verdict(database):
    from app.investigations.contracts import AppealRequest
    from app.investigations.filings import (
        FilingRequest,
        InvalidationRequest,
        file_statement,
        invalidate_precedent,
    )
    from app.investigations.service import open_appeal
    from app.investigations.trials import eligible_precedents

    request = audit_request()
    case = submit(database, request, "filings-case")
    confirm(database, case.id)
    claim = acquire(database, 10)
    assert claim is not None
    sealed = verify_request(request, claim.trial)
    assert complete(database, claim, 11, sealed)
    objection_request = FilingRequest(
        kind="objection", target_kind="evidence", target_id="REV-001:boundary", statement="Review the test scope.",
    )
    objection = file_statement(database, case.id, objection_request, "obj")
    assert objection is not None
    assert file_statement(database, case.id, objection_request, "obj") == objection
    response = file_statement(database, case.id, FilingRequest(
        kind="counterargument", target_kind="filing", target_id=objection.id, statement="The confirmed interval applies.",
    ), "reply")
    assert response is not None and response.authority == "OWNER_STATEMENT"

    challenger = submit(database, request, "filings-second")
    confirm(database, challenger.id)
    next_claim = acquire(database, 12)
    assert next_claim is not None
    assert [item.case_id for item in eligible_precedents(database, next_claim.trial)] == [case.id]

    from app.investigations.models import TrialObservation

    stored = database.get(TrialObservation, (claim.trial.id, "REV-001:boundary"))
    assert stored is not None
    payload = dict(stored.payload)
    stored.payload = {**payload, "id": "different-record"}
    database.flush()
    assert eligible_precedents(database, next_claim.trial) == ()
    stored.payload = payload
    database.flush()

    excluded = invalidate_precedent(database, case.id, InvalidationRequest(
        evidence_id="REV-001:boundary", reason="Reserve this record for separate evaluation.",
    ))
    assert excluded is not None and eligible_precedents(database, next_claim.trial) == ()
    reviewed = open_appeal(database, case.id, AppealRequest(
        category="objection_review", target_id=objection.id, reason="Request a separate review.",
    ), "review")
    assert reviewed is not None and reviewed.supersedes_id == case.id
    assert reviewed.request["criterion"] == case.request["criterion"]
    assert case.result["candidates"][0]["outcome"] == "GUILTY_REVISION_REQUIRED"
