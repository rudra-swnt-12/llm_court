import httpx
import pytest
from pydantic import SecretStr
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.research.live_smoke import CASES, execute, plan, request_for, smoke_charter
from app.services.remote_gateway import AssessmentState, RemoteGateway, pilot_registry
from app.services.remote_models import InferenceBudget


@pytest.fixture
def store(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'budget.db'}")
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine)
    yield factory
    engine.dispose()


def response(request):
    import json

    body = json.loads(request.content)
    content = json.dumps({"assessments": [
        {"alias": "C1", "decision": "OBJECT", "reason": "Fixture"},
        {"alias": "C2", "decision": "SUPPORT", "reason": "Fixture"},
    ]})
    return httpx.Response(200, json={
        "model": body["model"], "choices": [{"finish_reason": "stop", "message": {"content": content}}],
        "usage": {"prompt_tokens": 110, "completion_tokens": 30, "total_tokens": 140},
    })


def test_smoke_runs_all_matched_calls_with_fake_transport_and_usage(store):
    registry = pilot_registry()
    charter = smoke_charter(registry)
    assert plan(registry, charter)["max_payload_estimate"] <= charter.max_input_tokens
    now = [80]
    client = httpx.Client(transport=httpx.MockTransport(response))
    gateway = RemoteGateway(registry, charter, store, client, {"groq": SecretStr("mock")}, enabled=True, clock=lambda: now[0])
    report = execute(gateway, lambda seconds: now.__setitem__(0, now[0] + seconds))
    assert report["state"] == "COMPLETED"
    assert len(report["records"]) == 12
    assert report["matched_pairs"] == 8 and report["reported_tokens"] == 1680
    with pytest.raises(ValueError, match="already started"):
        execute(gateway, lambda _: None)
    with store() as db:
        budget = db.get(InferenceBudget, charter.run_id)
        assert budget is not None and budget.calls == 12 and budget.charged_tokens == 12 * 140


def test_remote_requires_exact_authorization_and_rate_limits_are_durable(store):
    registry = pilot_registry()
    charter = smoke_charter(registry)
    approved = request_for(CASES[0][1], "baseline")
    sent = []

    def quota(request):
        sent.append(request.url)
        return httpx.Response(429, headers={"Retry-After": "17"})

    client = httpx.Client(transport=httpx.MockTransport(quota))
    providers = {"groq": SecretStr("mock")}
    blocked = RemoteGateway(registry, charter, store, client, providers, enabled=False)
    assert blocked.assess(registry.models[0], approved).state is AssessmentState.NOT_AUTHORIZED
    enabled = RemoteGateway(registry, charter, store, client, providers, enabled=True, clock=lambda: 50)
    assert enabled.assess(registry.models[0], approved.model_copy(update={"presentation": "private"})).state is (
        AssessmentState.NOT_AUTHORIZED
    )
    assert not sent
    last = enabled.assess(registry.models[0], approved)
    assert last.state is AssessmentState.QUOTA_WAIT and last.retry_after == 17
    assert enabled.assess(registry.models[1], approved).attempts == 0
    assert len(sent) == 1


def test_cache_reuses_only_non_independent_results(store):
    registry = pilot_registry()
    charter = smoke_charter(registry)
    request = request_for(CASES[0][1], "baseline")
    client = httpx.Client(transport=httpx.MockTransport(response))
    gateway = RemoteGateway(registry, charter, store, client, {"groq": SecretStr("mock")}, enabled=True)
    assert not gateway.assess(registry.models[0], request, independent=False).cached
    assert gateway.assess(registry.models[0], request, independent=False).cached
    assert not gateway.assess(registry.models[0], request, independent=True).cached
