import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.base import Base
from app.investigations.agent_graph import GraphInputs, run_graph
from app.investigations.checkpoints import LeaseLost, checkpoint_for
from app.investigations.contracts import InvestigationRequest, Mode, TrialProfile
from app.investigations.service import acquire, complete, confirm, submit
from app.verification.record_demo import CRITERION, REVISIONS


def test_routing_limits_do_not_suppress_a_mandatory_failure():
    request = InvestigationRequest(
        mode=Mode.AUDIT, criterion=CRITERION, candidates=(REVISIONS[0][1],),
        trial_profile=TrialProfile.CUSTOM, advisory_call_cap=2,
    )
    result = run_graph(GraphInputs(request=request))
    assert "deliberation" not in result
    assert result["candidates"][0]["outcome"] == "GUILTY_REVISION_REQUIRED"


def test_node_results_resume_under_new_lease_without_recomputing(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'trial.db'}")
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine)
    request = InvestigationRequest(
        mode=Mode.REPAIR, criterion=CRITERION, candidates=(REVISIONS[0][1],), trial_profile=TrialProfile.HIGH_COURT,
    )
    with factory() as db:
        case = submit(db, request, "owner-graph")
        confirm(db, case.id)
        original = acquire(db, 1)
    assert original is not None
    first = checkpoint_for(factory, original, lambda: 2)
    called = []

    def interrupt(node, compute):
        if node == "prosecutor":
            raise RuntimeError("simulated interruption")
        return first(node, lambda: (called.append(node), compute())[1])

    with pytest.raises(RuntimeError, match="simulated interruption"):
        run_graph(GraphInputs(request=request, trial=original.trial), interrupt)
    assert called == ["archivist", "examiner", "defense", "forensic"]
    with factory() as db:
        successor = acquire(db, 33)
    assert successor is not None
    with pytest.raises(LeaseLost):
        checkpoint_for(factory, original, lambda: 34)("prosecutor", dict)
    resumed = checkpoint_for(factory, successor, lambda: 34)
    called.clear()
    result = run_graph(GraphInputs(request=request, trial=successor.trial),
                       lambda node, compute: resumed(node, lambda: (called.append(node), compute())[1]))
    assert called == ["prosecutor", "repair", "routing", "jury", "judge"]
    assert result["candidates"][0]["outcome"] == "GUILTY_REVISION_REQUIRED"
    assert result["candidates"][1]["outcome"] == "ACQUITTED"
    with factory() as db:
        assert complete(db, successor, 35, result)


def test_additional_criterion_failure_overrides_passed_primary():
    request = InvestigationRequest(
        mode=Mode.AUDIT, criterion=CRITERION, candidates=(REVISIONS[1][1],),
        additional_criteria=(CRITERION.model_copy(update={"inclusive_upper": CRITERION.inclusive_upper - 1}),),
    )
    result = run_graph(GraphInputs(request=request))
    report = result["candidates"][0]
    assert report["outcome"] == "GUILTY_REVISION_REQUIRED"
    assert {gate["id"]: gate["status"] for gate in report["gates"]} == {
        "syntax": "PASS", "boundary": "PASS", "C2:boundary": "FAIL",
    }
