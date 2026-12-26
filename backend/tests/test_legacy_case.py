from types import SimpleNamespace

from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage
from pydantic import SecretStr
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.config import settings
from app.court.graph import build_court_graph
from app.court.roles import archivist, investigator, judge, proposer, prosecutor
from app.db.base import Base
from app.db.models.case import Case
from app.db.session import get_db
from app.main import app
from app.services.memory import search_similar_cases


def test_graph_uses_archivist_original_requirement_and_previous_draft(monkeypatch):
    calls: dict[str, list] = {role: [] for role in ("defense", "judge", "prosecution")}

    def defense(prompt):
        calls["defense"].append(prompt)
        return AIMessage(content=f"draft {len(calls['defense'])}")

    def prosecution(prompt):
        calls["prosecution"].append(prompt)
        return AIMessage(content="Off by one")

    def rule(prompt):
        calls["judge"].append(prompt)
        return judge.JudicialRuling(verdict_summary="Try again", send_back_to_defense=True)

    monkeypatch.setattr(archivist, "recall_precedents", lambda _: {"relevant_context": "stored example"})
    monkeypatch.setattr(proposer, "get_llm", lambda *a, **kw: SimpleNamespace(invoke=defense))
    monkeypatch.setattr(prosecutor, "get_llm", lambda *a, **kw: SimpleNamespace(invoke=prosecution))
    monkeypatch.setattr(judge, "get_llm", lambda *a, **kw: SimpleNamespace(
        with_structured_output=lambda _: SimpleNamespace(invoke=rule)
    ))
    result = build_court_graph().invoke({"original_query": "Add two integers", "revision_count": 0})
    assert result["revision_count"] == 3
    assert result["revision_requested"] is True
    assert "stored example" in calls["defense"][0]
    assert "draft 1" in calls["defense"][1]
    assert "Add two integers" in calls["judge"][0]
    assert "Identify 3 flaws" not in calls["prosecution"][0]


def test_investigator_keeps_original_requirement(monkeypatch):
    monkeypatch.setattr(investigator, "get_llm", lambda *a, **kw: SimpleNamespace(
        invoke=lambda _: AIMessage(content="Diagram shows a table")
    ))
    state = {"original_query": "Analyze layout", "image_url": "https://example.com/layout.png", "revision_count": 0}
    assert investigator.analyze_evidence(state) == {"visual_analysis": "Diagram shows a table"}
    assert investigator.analyze_evidence({"original_query": "Analyze layout", "revision_count": 0}) == {
        "visual_analysis": ""
    }


def test_owner_submission_stores_provisional_outcome_and_generic_failure(monkeypatch):
    from app.api.v1.endpoints import cases

    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)

    def test_db():
        with Session(engine) as db:
            yield db

    monkeypatch.setattr(settings, "OWNER_TOKEN", SecretStr("offline-owner"))
    monkeypatch.setattr(settings, "ENABLE_LEGACY_REMOTE_INFERENCE", True)
    monkeypatch.setattr(settings, "GROQ_API_KEY", SecretStr("offline-provider"))
    monkeypatch.setattr(cases, "court_graph", SimpleNamespace(invoke=lambda _: {
        "proposed_solution": "return 1",
        "revision_count": 3,
        "judge_proposal": "Acquitted",
    }))
    headers = {"Authorization": "Bearer offline-owner"}
    app.dependency_overrides[get_db] = test_db
    try:
        with TestClient(app) as client:
            assert client.post("/api/v1/submit", json={"query": "Return one"}).status_code == 401
            result = client.post("/api/v1/submit", json={"query": "Return one"}, headers=headers)
            assert result.status_code == 200
            assert result.json()["verdict"] == "INCONCLUSIVE"
            assert result.json()["verification_status"] == "NOT_RUN"

            def fail(_):
                raise RuntimeError("private provider detail")

            monkeypatch.setattr(cases, "court_graph", SimpleNamespace(invoke=fail))
            failed = client.post("/api/v1/submit", json={"query": "Return two"}, headers=headers)
            assert failed.status_code == 500
            assert failed.json() == {"detail": "Investigation failed."}
        with Session(engine) as db:
            case = db.get_one(Case, 1)
            assert case.rounds == 3
            assert case.status == "completed"
            assert case.precedent_verified is False
            assert case.embedding is None
            assert db.get_one(Case, 2).status == "failed"
            db.add(Case(query="Legacy", status="closed", embedding=[0.0] * 384))
            db.commit()
            assert search_similar_cases(db, "Legacy") == []
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_health_requires_no_provider(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", None)
    with TestClient(app) as client:
        assert client.get("/healthz").status_code == 200
