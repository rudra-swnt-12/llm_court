from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class GateStatus(StrEnum):
    PASS = "PASS"
    FAIL = "FAIL"
    UNKNOWN = "UNKNOWN"


class Outcome(StrEnum):
    CANCELLED = "CANCELLED"
    REVISION_REQUIRED = "GUILTY_REVISION_REQUIRED"
    MISTRIAL = "MISTRIAL"
    INCONCLUSIVE = "INCONCLUSIVE"
    CONDITIONAL = "CONDITIONALLY_APPROVED"
    ACQUITTED = "ACQUITTED"


class Gate(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str
    label: str
    status: GateStatus
    evidence_ids: tuple[str, ...] = ()
    mandatory: bool = True


def adjudicate(
    gates: tuple[Gate, ...],
    *,
    cancelled: bool = False,
    infrastructure_failed: bool = False,
    unresolved_dispute: bool = False,
    exhausted_before_decision: bool = False,
) -> Outcome:
    if cancelled:
        return Outcome.CANCELLED
    mandatory = tuple(gate for gate in gates if gate.mandatory)
    if any(gate.status is GateStatus.FAIL and gate.evidence_ids for gate in mandatory):
        return Outcome.REVISION_REQUIRED
    if infrastructure_failed:
        return Outcome.MISTRIAL
    if (
        not mandatory or unresolved_dispute or exhausted_before_decision
        or any(gate.status is not GateStatus.PASS or not gate.evidence_ids for gate in mandatory)
    ):
        return Outcome.INCONCLUSIVE
    if any(gate.status is not GateStatus.PASS for gate in gates):
        return Outcome.CONDITIONAL
    return Outcome.ACQUITTED
