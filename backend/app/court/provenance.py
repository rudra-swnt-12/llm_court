from app.court.argumentation import Argument, Rebuttal, grounded_labels
from app.court.verdict import GateStatus
from app.verification.boundary import Verification


def derive_provenance(report: Verification, *, synthetic_jury: bool = False) -> dict:
    facts = []
    arguments = []
    rebuttals: list[Rebuttal] = []
    for gate in report.gates:
        if gate.status is GateStatus.UNKNOWN:
            continue
        blocking = gate.status is GateStatus.FAIL and gate.mandatory
        finding_type = "BlockingGateFailure" if blocking else "VerifiedGateResult"
        claim = f"{gate.label}: {gate.status}"
        identifier = f"{report.revision_id}:{gate.id}:claim"
        evidence_rank = 3
        arguments.append(Argument(
            id=identifier, claim=claim, evidence_ids=gate.evidence_ids, evidence_rank=evidence_rank,
        ))
        facts.append({
            "claim_id": identifier,
            "classification": finding_type,
            "superclass": "VerificationFinding",
            "gate_id": gate.id,
            "rule": "GATE-FAIL-001/v1" if blocking else "GATE-RECORD-001/v1",
            "rule_kind": "strict",
            "conclusion": "REVISION_REQUIRED" if blocking else "GATE_RESULT_RECORDED",
            "revision_id": report.revision_id,
            "evidence_ids": list(gate.evidence_ids),
        })
        if synthetic_jury and gate.id == "boundary" and blocking:
            jury_id = f"{report.revision_id}:jury:claim"
            arguments.append(Argument(
                id=jury_id, claim="Three simulated jurors supported the candidate", evidence_ids=(), evidence_rank=5,
            ))
            rebuttals.extend((Rebuttal(source=jury_id, target=identifier), Rebuttal(source=identifier, target=jury_id)))
    labels = grounded_labels(tuple(arguments), tuple(rebuttals))
    return {
        "derivations": facts,
        "arguments": [{**argument.model_dump(mode="json"), "label": labels[argument.id]} for argument in arguments],
        "rebuttals": [item.model_dump(mode="json") for item in rebuttals],
    }
