from typing import TYPE_CHECKING, Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.community.models import CommunityEntry
from app.investigations.graph_view import Entity, EntityKind, Relation, TrialGraphView

if TYPE_CHECKING:
    from app.community.publication import PublicCase

EntityID = Annotated[str, StringConstraints(min_length=1, max_length=400)]
Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
ContributionCategory = Literal["counterexample", "test_case", "expected_output", "source_observation", "explanation"]
EntryKind = Literal["human_assessment", "objection", "evidence"]


class Target(BaseModel):
    model_config = ConfigDict(extra="forbid")

    target_id: EntityID
    revision_id: Annotated[str, StringConstraints(min_length=1, max_length=24)]


class HumanAssessment(Target):
    outcome: Literal["SUPPORT", "OBJECT", "ABSTAIN"]
    rationale: Text
    evidence: tuple[EntityID, ...] = Field(default=(), max_length=6)


class CommunityObjection(Target):
    category: Literal["scope", "verification", "argument", "policy", "revision", "verdict"]
    explanation: Text
    evidence: tuple[EntityID, ...] = Field(default=(), max_length=6)


class EvidenceProposal(Target):
    category: ContributionCategory
    explanation: Text
    criterion_digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    input_value: int | None = Field(default=None, ge=-1_000_000, le=1_000_000)
    expected: bool | None = None
    source_line: int | None = Field(default=None, ge=1, le=16_384)


class CommunityRecord(BaseModel):
    id: str
    kind: EntryKind
    author: str
    authority: Literal["ADVISORY_ONLY"] = "ADVISORY_ONLY"
    state: str
    target_id: str
    revision_id: str
    text: str
    category: str | None = None
    outcome: str | None = None
    evidence: tuple[str, ...] = ()
    round: int | None = None
    resolution: str | None = None
    criterion_digest: str | None = None
    input_value: int | None = None
    expected: bool | None = None
    source_line: int | None = None
    validation_evidence_id: str | None = None


def serialize_entry(entry: CommunityEntry) -> CommunityRecord:
    content = entry.payload
    return CommunityRecord(
        id=entry.id, kind=content["kind"], author=content["author"], state=entry.state,
        target_id=content["target_id"], revision_id=content["revision_id"],
        text=content.get("rationale", content.get("explanation", "")),
        category=content.get("category"), outcome=content.get("outcome"), evidence=tuple(content.get("evidence", ())),
        round=content.get("round"), resolution=content.get("resolution"), criterion_digest=content.get("criterion_digest"),
        input_value=content.get("input_value"), expected=content.get("expected"), source_line=content.get("source_line"),
        validation_evidence_id=content.get("validation_evidence_id"),
    )


def displayed_entries(db: Session, snapshot: "PublicCase", viewer: str | None) -> tuple[CommunityRecord, ...]:
    active_targets = {node.id for node in snapshot.graph.nodes}
    stmt = select(CommunityEntry).where(CommunityEntry.case_id == snapshot.id, CommunityEntry.hidden.is_(False))
    if viewer is None:
        stmt = stmt.where(CommunityEntry.kind != "human_assessment")
    else:
        submitted = select(CommunityEntry.assessment_key).where(
            CommunityEntry.case_id == snapshot.id, CommunityEntry.author_id == viewer,
            CommunityEntry.assessment_key.is_not(None),
        )
        stmt = stmt.where((CommunityEntry.kind != "human_assessment") | CommunityEntry.assessment_key.in_(submitted))
    rows = db.scalars(stmt.order_by(CommunityEntry.created_at.desc(), CommunityEntry.id.desc()).limit(100))
    return tuple(serialize_entry(row) for row in rows if row.payload["target_id"] in active_targets)


def extend_graph(snapshot: "PublicCase", records: tuple[CommunityRecord, ...]) -> TrialGraphView:
    original = snapshot.graph
    nodes, edges = list(original.nodes), list(original.edges)
    for record in records:
        node_id = f"{original.trial_id}/community/{record.id}"
        nodes.append(Entity(id=node_id, kind=EntityKind.COMMUNITY, label=record.kind,
                            state=record.state, revision_id=record.revision_id))
        relation = {"human_assessment": "assesses", "objection": "objects_to", "evidence": "proposes_evidence_for"}
        edges.append(Relation(source=node_id, target=record.target_id, relationship=relation[record.kind]))
        for cited in record.evidence:
            edges.append(Relation(source=node_id, target=cited, relationship="cites"))
        if record.validation_evidence_id:
            target = f"{original.trial_id}/evidence/{record.validation_evidence_id}"
            if any(item.id == target for item in original.nodes):
                edges.append(Relation(source=node_id, target=target, relationship="corroborated_by"))
    return original.model_copy(update={"nodes": tuple(nodes), "edges": tuple(edges)})
