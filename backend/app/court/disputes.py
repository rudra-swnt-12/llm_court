"""Grounded argument projection from independent evidence and locked advisory assessments."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict

from app.court.argumentation import Argument, Rebuttal, grounded_labels
from app.court.deliberation import Judgement
from app.court.verdict import Gate, GateStatus
from app.services.gateway import Decision


class Relationship(StrEnum):
    SUPPORT = "supports"
    REBUT = "rebuts"
    UNDERCUT = "undercuts"


class Link(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: str
    target: str
    kind: Relationship


def case_arguments(revision_id: str, gates: tuple[Gate, ...], assessments: tuple[Judgement, ...]) -> dict:
    arguments: list[Argument] = []
    links: list[Link] = []
    for gate in gates:
        if gate.status is GateStatus.UNKNOWN or not gate.evidence_ids:
            continue
        key = f"{revision_id}:claim:{gate.id}"
        arguments.append(Argument(
            id=key, claim=f"{gate.label} {gate.status}", evidence_ids=gate.evidence_ids, evidence_rank=3,
        ))
        links.extend(Link(source=evidence, target=key, kind=Relationship.SUPPORT) for evidence in gate.evidence_ids)

    boundary = next((gate for gate in gates if gate.id == "boundary"), None)
    objections = []
    for item in assessments:
        if item.revision_id != revision_id or item.decision is Decision.ABSTAIN:
            continue
        key = f"{revision_id}:advice:{item.assessor}"
        arguments.append(Argument(id=key, claim=f"{item.assessor} {item.decision}", evidence_ids=(), evidence_rank=5))
        if boundary and boundary.evidence_ids and boundary.status is not GateStatus.UNKNOWN:
            verified = f"{revision_id}:claim:boundary"
            agrees = (item.decision is Decision.SUPPORT) == (boundary.status is GateStatus.PASS)
            if agrees:
                links.append(Link(source=key, target=verified, kind=Relationship.SUPPORT))
            else:
                links.extend((
                    Link(source=key, target=verified, kind=Relationship.REBUT),
                    Link(source=verified, target=key, kind=Relationship.REBUT),
                ))
        if item.decision is Decision.OBJECT or item.sensitivity or item.noise_flip:
            objections.append({
                "id": f"{key}:objection", "argument_id": key,
                "kind": "presentation_sensitivity" if item.sensitivity or item.noise_flip else "advisory_objection",
                "resolution": (
                    "independently_verified" if boundary and boundary.evidence_ids and boundary.status is not GateStatus.UNKNOWN
                    else "unresolved"
                ),
            })
        if item.sensitivity or item.noise_flip:
            objection = f"{key}:stability"
            arguments.append(Argument(
                id=objection, claim="Recorded presentation sensitivity limits reliance on this assessment",
                evidence_ids=(), evidence_rank=4,
            ))
            links.append(Link(source=objection, target=key, kind=Relationship.UNDERCUT))

    grounded = grounded_labels(tuple(arguments), tuple(
        Rebuttal(source=link.source, target=link.target) for link in links if link.kind is not Relationship.SUPPORT
    ))
    return {
        "arguments": [
            {**argument.model_dump(mode="json"), "label": grounded[argument.id], "authority": "argument_only"}
            for argument in arguments
        ],
        "links": [link.model_dump(mode="json") for link in links],
        "objections": objections,
    }
