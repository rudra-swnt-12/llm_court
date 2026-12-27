from uuid import uuid4

import httpx
import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.accounts import auth
from app.accounts.models import AccountSession
from app.core.config import settings
from app.db.base import Base
from app.db.session import get_db
from app.investigations.contracts import InvestigationRequest
from app.investigations.service import acquire, complete, verify_request
from app.investigations.trials import eligible_precedents
from app.main import app
from app.verification.record_demo import CRITERION, REVISIONS

BASE = "https://court.example"
API = "/api/v1"
FIRST = str(uuid4())
SECOND = str(uuid4())
CASE = {"mode": "AUDIT", "criterion": CRITERION.model_dump(mode="json"), "candidates": [REVISIONS[0][1]]}


@pytest.fixture
def tenants(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)

    def database():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = database
    monkeypatch.setattr(settings, "SUPABASE_URL", "https://auth.example")
    monkeypatch.setattr(settings, "SUPABASE_PUBLISHABLE_KEY", SecretStr("stub-publishable"))
    monkeypatch.setattr(settings, "ENABLE_ACCOUNT_REGISTRATION", False)
    monkeypatch.setattr(auth, "attempts", {})
    traffic = []

    def provider(request):
        traffic.append(request)
        assert request.url.host == "auth.example"
        if request.url.path.endswith("/signup"):
            return httpx.Response(200, json={})
        if request.url.path.endswith("/token"):
            index = FIRST if b"alice@" in request.content else SECOND
            return httpx.Response(200, json={"access_token": index, "refresh_token": "never-store"})
        return httpx.Response(200, json={
            "id": request.headers["Authorization"].removeprefix("Bearer "),
            "role": "authenticated", "email_confirmed_at": "2026-01-01",
        })

    http_client = httpx.Client
    monkeypatch.setattr(auth, "httpx", type("Provider", (), {
        "Client": staticmethod(lambda **kw: http_client(transport=httpx.MockTransport(provider), **kw)),
        "HTTPError": httpx.HTTPError,
    }))
    try:
        with TestClient(app, base_url=BASE) as alice, TestClient(app, base_url=BASE) as bob:
            yield alice, bob, engine, traffic
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def sign_in(client, name):
    return client.post(API + "/account/login", headers={"Origin": BASE},
                       json={"email": f"{name}@example.com", "password": "test-only-password"})


def create(client):
    response = client.post(API + "/cases", headers={"Origin": BASE, "Idempotency-Key": "same-key"}, json=CASE)
    assert response.status_code == 202, response.text
    return response.json()["id"]


def seal(client, engine, case_id):
    assert client.post(f"{API}/cases/{case_id}/criteria/confirm", headers={"Origin": BASE}).status_code == 202
    with Session(engine) as db:
        claim = acquire(db, 1)
        assert claim is not None
        assert claim.case_id == case_id
        assert complete(db, claim, 2, verify_request(InvestigationRequest.model_validate(claim.request), claim.trial))
        return claim.trial


def test_registration_gate_session_origin_and_revocation(tenants, monkeypatch):
    alice, bob, engine, traffic = tenants
    url = API + "/account/register"
    body = {"email": "alice@example.com", "password": "test-only-password"}
    assert alice.post(url, headers={"Origin": BASE}, json=body).status_code == 403
    assert not traffic
    monkeypatch.setattr(settings, "ENABLE_ACCOUNT_REGISTRATION", True)
    assert alice.post(url, headers={"Origin": BASE}, json=body).status_code == 202
    response = sign_in(alice, "alice")
    assert response.status_code == 204
    cookie = alice.cookies.get(auth.COOKIE)
    header = next(item for item in response.headers.get_list("set-cookie") if item.startswith(auth.COOKIE))
    assert "HttpOnly" in header and "Secure" in header and "SameSite=strict" in header
    assert "never-store" not in header
    with Session(engine) as db:
        assert db.scalar(select(AccountSession.digest)) == auth.session_digest(cookie)
    assert alice.put(API + "/account", headers={"Origin": "https://elsewhere.example"}, json={}).status_code == 403
    assert alice.put(API + "/account", headers={"Origin": BASE}, json={"username": "alice"}).json()["username"] == "alice"
    assert bob.get(API + "/account").status_code == 401
    assert alice.delete(API + "/account/session", headers={"Origin": BASE}).status_code == 204
    bob.cookies.set(auth.COOKIE, cookie)
    assert bob.get(API + "/account").status_code == 401


def test_tenant_case_actions_and_precedent_isolation(tenants, monkeypatch):
    alice, bob, engine, _ = tenants
    assert sign_in(alice, "alice").status_code == sign_in(bob, "bob").status_code == 204
    alice_case, bob_case = create(alice), create(bob)
    assert alice_case != bob_case
    assert create(alice) == alice_case
    seal(alice, engine, alice_case)
    for path in ("", "/trial", "/timeline", "/events?follow=true", "/export", "/graph", "/intelligence", "/filings"):
        assert bob.get(f"{API}/cases/{alice_case}{path}").status_code == 404
    for path, data in (
        ("criteria/confirm", None), ("control", {"action": "pause"}),
        ("appeals", {"category": "corrected_criterion", "inclusive_upper": 17, "reason": "new limit"}),
    ):
        response = bob.post(f"{API}/cases/{alice_case}/{path}", headers={"Origin": BASE, "Idempotency-Key": "denied"}, json=data)
        assert response.status_code == 404, response.text
    bob_trial = seal(bob, engine, bob_case)
    with Session(engine) as db:
        assert eligible_precedents(db, bob_trial) == ()

    monkeypatch.setattr(settings, "OWNER_TOKEN", SecretStr("test-admin"))
    with TestClient(app, base_url=BASE) as guest:
        assert guest.get(f"{API}/cases/{alice_case}", headers={"Authorization": "Bearer test-admin"}).status_code == 404


def test_byok_write_only_credential_and_isolated_metadata_usage(tenants, monkeypatch):
    from cryptography.fernet import Fernet

    from app.accounts import providers
    from app.accounts.provider_models import ProviderSetting

    alice, bob, engine, _ = tenants
    assert sign_in(alice, "alice").status_code == sign_in(bob, "bob").status_code == 204
    monkeypatch.setattr(settings, "BYOK_ENCRYPTION_KEY", SecretStr(Fernet.generate_key().decode()))
    origin = {"Origin": BASE}
    url = API + "/account/providers/groq"
    key = "gsk_" + "test-placeholder" * 2
    configuration = {"api_key": key, "model": providers.models()[0], "request_budget": 2, "token_budget": 4000}
    invalid = alice.put(url, headers=origin, json={"api_key": key})
    assert invalid.status_code == 422 and key not in invalid.text
    response = alice.put(url, headers=origin, json=configuration)
    assert response.status_code == 200 and key not in response.text
    assert not bob.get(url).json()["configured"]
    with Session(engine) as db:
        encrypted = db.get(ProviderSetting, FIRST).encrypted_key
        assert encrypted is not None and key not in encrypted
    assert alice.post(url + "/validate", headers=origin, json={"confirm": True}).status_code == 403
    monkeypatch.setattr(settings, "ENABLE_BYOK_METADATA_CHECKS", True)
    submitted = []
    monkeypatch.setattr(providers, "metadata_status", lambda secret, model: submitted.append((secret, model)) or "VALIDATED")
    assert bob.post(url + "/validate", headers=origin, json={"confirm": True}).status_code == 409
    assert alice.post(url + "/validate", headers=origin, json={"confirm": False}).status_code == 422
    accepted = alice.post(url + "/validate", headers=origin, json={"confirm": True})
    assert accepted.json()["last_validation"] == "VALIDATED"
    assert submitted == [(key, configuration["model"])]
    assert alice.post(url + "/validate", headers=origin, json={"confirm": True}).status_code == 429
    assert bob.get(url).json()["metadata_checks_today"] == 0
    assert alice.delete(url, headers=origin).status_code == 204
    assert not alice.get(url).json()["configured"]
    assert alice.get(url).json()["metadata_checks_today"] == 1


def publish_case(owner, case_id, **fields):
    path = f"{API}/cases/{case_id}/publication"
    data = {"title": "Boundary policy case", **fields}
    preview = owner.post(path + "/preview", headers={"Origin": BASE}, json=data)
    assert preview.status_code == 200, preview.text
    response = owner.put(path, headers={"Origin": BASE}, json={
        **data, "digest": preview.json()["digest"], "confirm": True,
    })
    assert response.status_code == 200, response.text
    return response.json()


def test_publication_requires_preview_redacts_and_revokes(tenants):
    alice, bob, engine, _ = tenants
    assert sign_in(alice, "alice").status_code == 204
    source = "# Source shared only if the owner confirms it.\n" + CASE["candidates"][0]
    submitted = alice.post(API + "/cases", headers={"Origin": BASE, "Idempotency-Key": "redaction-case"},
                           json={**CASE, "source_path": "private-repository/eligibility.py", "candidates": [source]})
    assert submitted.status_code == 202
    case_id = submitted.json()["id"]
    value = seal(alice, engine, case_id)
    path = f"{API}/public-cases/{case_id}"
    with TestClient(app, base_url=BASE) as guest:
        assert guest.get(path).status_code == 404
        assert alice.get(API + "/my-cases?visibility=PRIVATE").json()[0]["id"] == case_id
        bogus = alice.put(f"{API}/cases/{case_id}/publication", headers={"Origin": BASE},
                          json={"title": "Wrong", "digest": "0" * 64, "confirm": True})
        assert bogus.status_code == 409
        snapshot = publish_case(alice, case_id)
        assert guest.get(path).json() == snapshot
        assert guest.get(path + "/graph").json() == snapshot["graph"]
        assert guest.get(path + "/replay").json() == snapshot["timeline"]
        assert guest.get(path + "/export").headers["cache-control"] == "no-store"
        assert len(guest.get(API + "/public-cases?q=boundary&mode=AUDIT&verdict=GUILTY_REVISION_REQUIRED").json()) == 1
        assert guest.get(API + "/public-cases?verdict=ACQUITTED").json() == []
        assert snapshot["revisions"][0]["source"] is None
        assert "private-repository" not in guest.get(path).text
        assert "Source shared only" not in guest.get(path).text
        with_source = publish_case(alice, case_id, include_source=True)
        assert with_source["revisions"][0]["source"] == source
        assert "private-repository" not in guest.get(path).text
        assert snapshot["graph"]["trial_id"] == value.id
        for forbidden in ("supersedes_id", "source_path", "legacy_advice", "deliberation", "hidden", "owner_id"):
            assert forbidden not in guest.get(path).text
        assert alice.get(API + "/my-cases?visibility=PUBLIC").json()[0]["id"] == case_id
        assert sign_in(bob, "bob").status_code == 204
        assert bob.get(API + "/my-cases").json() == []
        assert bob.get(f"{API}/cases/{case_id}/trial").status_code == 404
        assert bob.delete(f"{API}/cases/{case_id}/publication", headers={"Origin": BASE}).status_code == 404
        assert alice.delete(f"{API}/cases/{case_id}/publication", headers={"Origin": BASE}).status_code == 204
        for suffix in ("", "/graph", "/replay", "/export"):
            assert guest.get(path + suffix).status_code == 404
        assert guest.get(API + "/public-cases").json() == []
        assert alice.get(f"{API}/cases/{case_id}/trial").status_code == 200


def test_jury_blinding_duplicates_community_review_and_admissibility(tenants, monkeypatch):
    alice, bob, engine, _ = tenants
    assert sign_in(alice, "alice").status_code == sign_in(bob, "bob").status_code == 204
    case_id = create(alice)
    seal(alice, engine, case_id)
    snapshot = publish_case(alice, case_id)
    public = f"{API}/public-cases/{case_id}"
    owner = f"{API}/cases/{case_id}"
    origin = {"Origin": BASE}
    criterion = snapshot["criteria"][0]["digest"]
    target = {"target_id": next(node["id"] for node in snapshot["graph"]["nodes"] if node["kind"] == "criterion"),
              "revision_id": snapshot["revisions"][0]["id"]}
    alice_vote = {**target, "outcome": "OBJECT", "rationale": "Only two boundary inputs are relevant."}
    first = alice.post(public + "/jury", headers=origin, json=alice_vote)
    assert first.status_code == 201, first.text
    assert bob.get(public + "/community").json() == []
    assert not any(node["kind"] == "community" for node in bob.get(public + "/graph").json()["nodes"])
    with TestClient(app, base_url=BASE) as guest:
        assert guest.get(public + "/community").json() == []
        assert guest.post(public + "/jury", json=alice_vote).status_code == 401
    assert alice.post(public + "/jury", headers=origin, json=alice_vote).status_code == 409
    assert bob.post(public + "/jury", headers=origin, json={
        **target, "outcome": "ABSTAIN", "rationale": "Further testing requested.",
    }).status_code == 201
    assert {item["outcome"] for item in bob.get(public + "/community").json()} == {"OBJECT", "ABSTAIN"}
    assert alice.post(owner + "/community/jury-round", headers=origin, json=target).json() == 2
    assert bob.post(public + "/jury", headers=origin, json={**alice_vote, "round": 2}).status_code == 201
    assert len(alice.get(public + "/community").json()) == 2

    objection = bob.post(public + "/objections", headers=origin, json={
        **target, "category": "scope", "explanation": "Review the upper bound.",
    })
    assert objection.status_code == 201
    objection_id = objection.json()["id"]
    review_url = owner + f"/community/objections/{objection_id}"
    review = {"state": "UNDER_REVIEW", "reason": "Checking the declared criterion."}
    assert bob.put(review_url, headers=origin, json=review).status_code == 404
    assert alice.put(review_url, headers=origin, json=review).json()["state"] == "UNDER_REVIEW"
    accepted = alice.put(review_url, headers=origin, json={"state": "ACCEPTED", "reason": "A retry is warranted."})
    assert accepted.json()["authority"] == "ADVISORY_ONLY"

    evidence = bob.post(public + "/evidence", headers=origin, json={
        **target, "category": "counterexample", "explanation": "The upper bound should be included.",
        "criterion_digest": criterion, "input_value": 18, "expected": True,
    })
    assert evidence.status_code == 201, evidence.text
    assert evidence.json()["state"] == "PROPOSED"
    verify_url = owner + f"/community/evidence/{evidence.json()['id']}/verify"
    assert bob.post(verify_url, headers=origin).status_code == 404
    verification = alice.post(verify_url, headers=origin)
    assert verification.status_code == 200
    assert verification.json()["state"] == "CORROBORATED", verification.text
    assert verification.json()["validation_evidence_id"] in {item["id"] for item in snapshot["evidence"]}
    assert any(edge["relationship"] == "corroborated_by" for edge in bob.get(public + "/graph").json()["edges"])
    assert alice.get(public).json()["verdicts"] == snapshot["verdicts"]
    appeal = alice.post(owner + "/appeals", headers={**origin, "Idempotency-Key": "accepted-objection"},
                        json={"category": "objection_review", "target_id": objection_id, "reason": "Recheck the finding."})
    assert appeal.status_code == 202, appeal.text
    assert bob.post(public + f"/community/{objection_id}/report", headers=origin,
                    json={"reason": "Moderator review requested."}).status_code == 204
    assert bob.get(API + "/moderation/reports").status_code == 403
    monkeypatch.setattr(settings, "OWNER_TOKEN", SecretStr("administrator-test"))
    admin = {"Authorization": "Bearer administrator-test"}
    with TestClient(app, base_url=BASE) as moderator:
        assert moderator.get(API + "/moderation/reports", headers=admin).json()[0]["entry_id"] == objection_id
        assert moderator.put(f"{API}/moderation/cases/{case_id}/entries/{objection_id}",
                             headers=admin, json={"hide": True}).status_code == 204
    assert all(item["id"] != objection_id for item in bob.get(public + "/community").json())
    assert alice.delete(owner + "/publication", headers=origin).status_code == 204
    assert bob.get(public + "/community").status_code == 404
    assert bob.post(public + "/jury", headers=origin, json=alice_vote).status_code == 404
    assert alice.get(owner + "/community").json()[0]["id"] == evidence.json()["id"]


def test_calibration_history_and_cluster_deduplication_are_tenant_scoped(tenants):
    from app.investigations.calibration import previous_profiles

    alice, bob, engine, _ = tenants
    assert sign_in(alice, "alice").status_code == sign_in(bob, "bob").status_code == 204
    ids = []
    for client in (alice, bob):
        given = client.post(API + "/cases", headers={"Origin": BASE, "Idempotency-Key": "calibrate"},
                            json={**CASE, "offline_deliberation": True})
        assert given.status_code == 202
        ids.append(given.json()["id"])
    seal(alice, engine, ids[0])
    with Session(engine) as db:
        assert [profile.successes for profile in previous_profiles(db, FIRST)] == [1, 1]
        assert [profile.successes for profile in previous_profiles(db, SECOND)] == [0, 0]
    seal(bob, engine, ids[1])
    with Session(engine) as db:
        assert [profile.successes for profile in previous_profiles(db, SECOND)] == [1, 1]


def live_fixture(alice, monkeypatch, *, repair=False):
    from cryptography.fernet import Fernet

    from app.accounts.providers import models

    monkeypatch.setattr(settings, "BYOK_ENCRYPTION_KEY", SecretStr(Fernet.generate_key().decode()))
    secret = "gsk_" + "live-fixture-placeholder"
    stored = alice.put(API + "/account/providers/groq", headers={"Origin": BASE}, json={
        "api_key": secret, "model": models()[0], "request_budget": 10, "token_budget": 19_840,
    })
    assert stored.status_code == 200, stored.text
    if repair:
        staged = alice.post(API + "/cases", headers={"Origin": BASE, "Idempotency-Key": "live-repair"},
                            json={**CASE, "mode": "REPAIR", "trial_profile": "high_court"})
        assert staged.status_code == 202, staged.text
        case_id = staged.json()["id"]
    else:
        case_id = create(alice)
    path = f"{API}/cases/{case_id}/live"
    preview = alice.get(path + "/preview")
    assert preview.status_code == 200, preview.text
    return case_id, secret, preview.json()


def test_live_graph_exact_consent_usage_and_authority(tenants, monkeypatch):
    import json

    from sqlalchemy.orm import sessionmaker

    from app.investigations.agent_graph import GraphInputs, run_graph
    from app.investigations.checkpoints import checkpoint_for
    from app.investigations.live_models import LiveTrialGrant
    from app.investigations.live_plan import live_plan
    from app.investigations.live_runtime import LiveRuntime
    from app.services.remote_gateway import pilot_registry

    alice, bob, engine, _ = tenants
    assert sign_in(alice, "alice").status_code == sign_in(bob, "bob").status_code == 204
    case_id, credential, preview = live_fixture(alice, monkeypatch, repair=True)
    path = f"{API}/cases/{case_id}/live"
    consent = {"digest": preview["digest"], "confirm_disclosure": True, "confirm_free_only": True}
    assert preview["max_requests"] == 10
    assert preview["max_retries"] == 0
    assert preview["max_reserved_tokens"] == 19_840
    assert preview["authority"] == "ADVISORY_ONLY"
    assert credential not in str(preview)
    assert bob.get(path + "/preview").status_code == 404
    assert bob.post(path + "/authorize", headers={"Origin": BASE}, json=consent).status_code == 404
    assert alice.post(path + "/authorize", headers={"Origin": BASE}, json=consent).status_code == 403
    monkeypatch.setattr(settings, "ENABLE_ACCOUNT_LIVE_INFERENCE", True)
    wrong = {**consent, "digest": "0" * 64}
    assert alice.post(path + "/authorize", headers={"Origin": BASE}, json=wrong).status_code == 409
    assert alice.post(path + "/authorize", headers={"Origin": BASE}, json=consent).status_code == 202
    assert alice.post(path + "/authorize", headers={"Origin": BASE}, json=consent).status_code == 409

    now = [100]
    seen = []
    wire_preview = [call["payload"] for call in preview["calls"]]

    def groq(request):
        assert request.headers["Authorization"] == f"Bearer {credential}"
        data = json.loads(request.content)
        assert data == wire_preview[len(seen)]
        seen.append(data)
        aliases = json.loads(data["messages"][1]["content"])["candidates"]
        assert len(aliases) == (1 if len(seen) <= 3 else 2)
        content = json.dumps({"assessments": [
            {"alias": item["alias"], "decision": "SUPPORT", "reason": "Mock advisory opinion."} for item in aliases
        ]})
        if len(seen) == 7:
            assert alice.get(path).json()["paired_jury"] is None
            assert all(item["response"] is None or item["response"]["assessment"] is None
                       for item in alice.get(path).json()["receipt"] if item["role"] == "jury")
        return httpx.Response(200, json={
            "model": data["model"], "choices": [
                {"finish_reason": "stop", "message": {"content": content, "reasoning": "never persisted"}},
            ], "usage": {"prompt_tokens": 110, "completion_tokens": 30, "total_tokens": 140},
        })

    factory = sessionmaker(engine)
    registry = pilot_registry()
    with httpx.Client(transport=httpx.MockTransport(groq)) as client, factory() as db:
        claim = acquire(db, now[0])
        assert claim is not None
        grant = db.get(LiveTrialGrant, case_id)
        assert grant is not None
        data = InvestigationRequest.model_validate(claim.request)
        plan = live_plan(case_id, data, registry, grant.selected_model)
        runtime = LiveRuntime(factory, claim, grant, plan, registry, client, clock=lambda: now[0],
                              sleeper=lambda seconds: now.__setitem__(0, now[0] + int(seconds)))
        result = run_graph(GraphInputs(request=data, trial=claim.trial), checkpoint_for(factory, claim, lambda: now[0]),
                           advisory=runtime.run_stage)
        assert [candidate["outcome"] for candidate in result["candidates"]] == [
            "GUILTY_REVISION_REQUIRED", "ACQUITTED",
        ]
        assert result["ledger"]["revisions"][1]["parent_id"] == result["ledger"]["revisions"][0]["id"]
        assert "deliberation" not in result
        assert complete(db, claim, now[0] + 1, result)
    assert len(seen) == 10
    assert now[0] >= 160
    receipt = alice.get(path).json()
    assert receipt["request_attempts"] == 10 and receipt["reported_tokens"] == 1400 and receipt["held_tokens"] == 0
    assert receipt["paired_jury"] == {"pairs": 4, "presentation_flips": 0, "unchanged_flips": 0}
    assert "never persisted" not in str(receipt)
    assert bob.get(path).status_code == 404
    assert bob.get(API + "/account/providers/groq").json()["inference_calls"] == 0


def test_live_recovery_does_not_resend_uncertain_slot(tenants, monkeypatch):
    from sqlalchemy.orm import sessionmaker

    from app.investigations.live_models import LiveTrialGrant, LiveTrialSlot
    from app.investigations.live_plan import live_plan
    from app.investigations.live_runtime import LiveRuntime
    from app.services.remote_gateway import pilot_registry

    alice, _, engine, _ = tenants
    assert sign_in(alice, "alice").status_code == 204
    case_id, _, preview = live_fixture(alice, monkeypatch)
    monkeypatch.setattr(settings, "ENABLE_ACCOUNT_LIVE_INFERENCE", True)
    path = f"{API}/cases/{case_id}/live"
    assert alice.post(path + "/authorize", headers={"Origin": BASE}, json={
        "digest": preview["digest"], "confirm_disclosure": True, "confirm_free_only": True,
    }).status_code == 202
    factory = sessionmaker(engine)
    registry = pilot_registry()
    mocked = httpx.MockTransport(lambda _: pytest.fail("A recovery must not resend an uncertain slot"))
    with httpx.Client(transport=mocked) as client, factory() as db:
        claim = acquire(db, 100)
        assert claim is not None
        grant = db.get(LiveTrialGrant, case_id)
        assert grant is not None
        plan = live_plan(case_id, InvestigationRequest.model_validate(claim.request), registry, grant.selected_model)
        crashed = LiveRuntime(factory, claim, grant, plan, registry, client, clock=lambda: 100)
        assert crashed.reserve_slot(plan.calls[0]) == "RESERVED"
        renewed_claim = acquire(db, 131)
        assert renewed_claim is not None
        recovered = LiveRuntime(factory, renewed_claim, grant, plan, registry, client, clock=lambda: 131)
        recovered.run_stage("examiner")
        recovered.run_stage("defense")
        db.expire_all()
        assert db.get(LiveTrialSlot, (case_id, "examiner")).state == "UNCERTAIN"
        assert db.get(LiveTrialSlot, (case_id, "defense")) is None


def test_disabled_live_worker_does_not_use_synthetic_jury(tenants, monkeypatch):
    from sqlalchemy.orm import sessionmaker

    from app.investigations import worker

    alice, _, engine, _ = tenants
    assert sign_in(alice, "alice").status_code == 204
    case_id, _, preview = live_fixture(alice, monkeypatch, repair=True)
    monkeypatch.setattr(settings, "ENABLE_ACCOUNT_LIVE_INFERENCE", True)
    path = f"{API}/cases/{case_id}"
    consent = {"digest": preview["digest"], "confirm_disclosure": True, "confirm_free_only": True}
    assert alice.post(path + "/live/authorize", headers={"Origin": BASE}, json=consent).status_code == 202

    monkeypatch.setattr(settings, "ENABLE_ACCOUNT_LIVE_INFERENCE", False)
    monkeypatch.setattr(worker, "SessionLocal", sessionmaker(engine))
    monkeypatch.setattr(worker, "http_client", lambda: pytest.fail("live transport must not open"))
    assert worker.run_once()
    response = alice.get(path).json()
    assert response["state"] == "completed"
    assert "deliberation" not in response["result"]
    receipt = alice.get(path + "/live").json()
    assert receipt["request_attempts"] == 0 and receipt["paired_jury"] is None
    assert {slot["state"] for slot in receipt["receipt"]} == {"NOT_RUN"}


def test_replaced_key_invalidates_unsubmitted_live_preview(tenants, monkeypatch):
    from app.accounts.providers import models

    alice, _, _, _ = tenants
    assert sign_in(alice, "alice").status_code == 204
    case_id, _, preview = live_fixture(alice, monkeypatch)
    assert alice.put(API + "/account/providers/groq", headers={"Origin": BASE}, json={
        "api_key": "gsk_" + "rotation-fixture-placeholder", "model": models()[0],
        "request_budget": 10, "token_budget": 19_840,
    }).status_code == 200
    monkeypatch.setattr(settings, "ENABLE_ACCOUNT_LIVE_INFERENCE", True)
    path = f"{API}/cases/{case_id}/live"
    assert alice.get(path + "/preview").json()["digest"] != preview["digest"]
    assert alice.post(path + "/authorize", headers={"Origin": BASE}, json={
        "digest": preview["digest"], "confirm_disclosure": True, "confirm_free_only": True,
    }).status_code == 409
    assert alice.get(f"{API}/cases/{case_id}").json()["state"] == "awaiting_confirmation"
