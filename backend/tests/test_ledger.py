from app.court.verdict import GateStatus, Outcome, adjudicate
from app.investigations.ledger import (
    CriterionVersion,
    OracleTier,
    Revision,
    TrialEnvelope,
    record_verification,
    resolve_gates,
)
from app.verification.boundary import verify_boundary
from app.verification.record_demo import CRITERION, REVISIONS


def test_gate_evidence_is_resolved_in_the_confirmed_scope():
    version = CriterionVersion.confirmed(CRITERION, 1, None)
    trial = TrialEnvelope(id="trial", case_id="case", mode="AUDIT", criterion=version)
    identifier, source = REVISIONS[0]
    report = verify_boundary(source, identifier, CRITERION)
    revision = Revision(id=identifier, source=source, content_hash=report.content_hash)
    records = record_verification(trial, revision, report)

    gates = resolve_gates(trial, revision, report.gates, records)
    assert adjudicate(gates) is Outcome.REVISION_REQUIRED
    older = CriterionVersion.confirmed(CRITERION, 2, None)
    changed = trial.model_copy(update={"criterion": older})
    assert all(gate.status is GateStatus.UNKNOWN for gate in resolve_gates(changed, revision, report.gates, records))
    speculative = tuple(item.model_copy(update={"oracle": OracleTier.PROPOSED}) for item in records)
    assert adjudicate(resolve_gates(trial, revision, report.gates, speculative)) is Outcome.INCONCLUSIVE
    wrong_trial = trial.model_copy(update={"id": "elsewhere"})
    assert adjudicate(resolve_gates(wrong_trial, revision, report.gates, records)) is Outcome.INCONCLUSIVE
