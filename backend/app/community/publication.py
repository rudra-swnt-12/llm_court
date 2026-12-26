"""Explicitly approved case-level public projections. No raw owner endpoint is public."""

import re
from time import time
from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import BaseModel, ConfigDict, Field, StringConstraints
from sqlalchemy import func, select

from app.accounts.auth import Database, Identity, Principal, read_principal
from app.api.v1.endpoints.investigations import retained_events
from app.community.models import Publication
from app.community.records import displayed_entries, extend_graph
from app.court.verdict import Gate
from app.investigations.contracts import Mode, State
from app.investigations.events import TrialEvent
from app.investigations.graph_view import EntityKind, TrialGraphView, project_graph
from app.investigations.intelligence import InvestigationIntelligence
from app.investigations.ledger import CriterionVersion, fingerprint
from app.investigations.models import Investigation
from app.investigations.service import add_event
from app.investigations.trials import read_ledger

router = APIRouter()
Visibility = Literal["PRIVATE", "PUBLIC"]
Search = Annotated[str, Query(max_length=80)]
Offset = Annotated[int, Query(ge=0, le=10_000)]
CommonSecret = re.compile(r"(?i)(?:gsk_|sk_live_|gh[pousr]_|github_pat_|sb_secret_)[a-z0-9_]{12,}|-----BEGIN [^-]+PRIVATE KEY-----")


class PublicationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    description: Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)] = ""
    include_source: bool = False


class ConfirmPublication(PublicationInput):
    digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    confirm: Literal[True]


class PublicRevision(BaseModel):
    id: str
    parent_id: str | None
    outcome: str
    gates: tuple[Gate, ...]
    source: str | None = None


class PublicEvidence(BaseModel):
    id: str
    revision_id: str
    criterion_digest: str
    gate_id: str
    oracle: str
    state: str
    result: str
    source_line: int | None


class PublicCase(BaseModel):
    id: str
    title: str
    description: str
    mode: Mode
    verdicts: tuple[str, ...]
    criteria: tuple[CriterionVersion, ...]
    revisions: tuple[PublicRevision, ...]
    evidence: tuple[PublicEvidence, ...]
    graph: TrialGraphView
    timeline: tuple[TrialEvent, ...]


class CasePreview(BaseModel):
    digest: str
    case: PublicCase


class PersonalCase(BaseModel):
    id: str
    mode: Mode
    state: State
    visibility: Visibility
    label: str


class PublicCaseSummary(BaseModel):
    id: str
    title: str
    description: str
    mode: Mode
    verdicts: tuple[str, ...]
    published_at: int


PUBLIC_EVENTS = {
    "case.opened": "Investigation opened.",
    "criteria.confirmed": "Criteria were confirmed.",
    "trial.started": "Verification started.",
    "trial.node.completed": "An agent stage completed.",
    "trial.completed": "Scoped adjudication was recorded.",
}


def no_store(response: Response) -> None:
    response.headers["Cache-Control"] = "no-store"


def lookup_public(case_id: UUID, db: Database) -> Publication:
    publication = db.get(Publication, str(case_id))
    if publication is None:
        raise HTTPException(404, "Public case not found.")
    return publication


def lock_case(case_id: UUID, owner_id: str, db: Database) -> Investigation:
    case = db.scalar(select(Investigation).where(
        Investigation.id == str(case_id), Investigation.owner_id == owner_id,
    ).with_for_update())
    if case is None:
        raise HTTPException(404, "Investigation not found.")
    return case


def build_snapshot(case: Investigation, data: PublicationInput, db: Database) -> PublicCase:
    if case.state != "completed" or not case.result or "route" not in case.result or (ledger := read_ledger(db, case)) is None:
        raise HTTPException(409, "Only sealed cases with recorded intelligence can be published.")
    sources = [revision.source for revision in ledger.revisions] if data.include_source else []
    if any(CommonSecret.search(value) for value in (data.title, data.description, *sources)):
        raise HTTPException(422, "Remove recognizable secret material from the publication.")
    value = InvestigationIntelligence.model_validate({**case.result, "ledger": ledger})
    raw_graph = project_graph(value, ())
    nodes = tuple(node.model_copy(update={"label": "Verification evidence"}) if node.kind is EntityKind.EVIDENCE else node
                  for node in raw_graph.nodes if node.kind is not EntityKind.PRECEDENT)
    allowed = {node.id for node in nodes}
    graph = raw_graph.model_copy(update={
        "nodes": nodes, "edges": tuple(edge for edge in raw_graph.edges if edge.source in allowed and edge.target in allowed),
    })
    results = {item["revision_id"]: item for item in case.result["candidates"]}
    revisions = tuple(PublicRevision(
        id=revision.id, parent_id=revision.parent_id, source=revision.source if data.include_source else None,
        outcome=results[revision.id]["outcome"], gates=tuple(Gate.model_validate(gate) for gate in results[revision.id]["gates"]),
    ) for revision in ledger.revisions if revision.id in results)
    timeline = tuple(event.model_copy(update={"summary": PUBLIC_EVENTS[event.type], "timestamp": None})
                     for event in retained_events(db, case.id, 0) if event.type in PUBLIC_EVENTS)
    return PublicCase(
        id=case.id, title=data.title, description=data.description, mode=Mode(ledger.trial.mode),
        verdicts=tuple(sorted({item.outcome for item in revisions})),
        criteria=(ledger.trial.criterion, *ledger.trial.additional_criteria), revisions=revisions,
        evidence=tuple(PublicEvidence(
            id=item.id, revision_id=item.revision_id, criterion_digest=item.criterion_digest,
            gate_id=item.gate_id, oracle=item.oracle, state=item.run_status,
            result=item.observation, source_line=item.source_line,
        ) for item in ledger.evidence),
        graph=graph, timeline=timeline,
    )


@router.get("/my-cases")
def my_cases(db: Database, identity: Identity, response: Response, q: Search = "", mode: Mode | None = None,
             state: State | None = None, visibility: Visibility | None = None, offset: Offset = 0) -> tuple[PersonalCase, ...]:
    no_store(response)
    label = func.coalesce(Publication.snapshot["title"].as_string(), Investigation.request["criterion"]["function"].as_string())
    stmt = select(Investigation.id, Investigation.request["mode"].as_string(), Investigation.state, label, Publication.case_id).outerjoin(
        Publication, Publication.case_id == Investigation.id,
    ).where(Investigation.owner_id == identity.id)
    if q:
        stmt = stmt.where(func.lower(label).contains(q.lower(), autoescape=True))
    if mode:
        stmt = stmt.where(Investigation.request["mode"].as_string() == mode)
    if state:
        stmt = stmt.where(Investigation.state == state)
    if visibility:
        stmt = stmt.where(Publication.case_id.is_not(None) if visibility == "PUBLIC" else Publication.case_id.is_(None))
    records = db.execute(stmt.order_by(Investigation.id.desc()).offset(offset).limit(30))
    return tuple(PersonalCase(id=case, mode=mode_name, state=case_state, label=display,
                              visibility="PUBLIC" if published is not None else "PRIVATE")
                 for case, mode_name, case_state, display, published in records)


@router.post("/cases/{case_id}/publication/preview")
def preview(case_id: UUID, data: PublicationInput, db: Database, identity: Identity, response: Response) -> CasePreview:
    no_store(response)
    snapshot = build_snapshot(lock_case(case_id, identity.id, db), data, db)
    return CasePreview(digest=fingerprint(snapshot.model_dump(mode="json")), case=snapshot)


@router.put("/cases/{case_id}/publication")
def publish(case_id: UUID, data: ConfirmPublication, db: Database, identity: Identity, response: Response) -> PublicCase:
    no_store(response)
    case = lock_case(case_id, identity.id, db)
    snapshot = build_snapshot(case, data, db)
    content = snapshot.model_dump(mode="json")
    if fingerprint(content) != data.digest:
        raise HTTPException(409, "The public preview has changed. Review and confirm it again.")
    publication = db.get(Publication, case.id)
    if publication is None:
        db.add(Publication(case_id=case.id, snapshot=content, published_at=int(time())))
    else:
        publication.snapshot, publication.published_at = content, int(time())
    case.sequence += 1
    add_event(db, case, "publication.published", "The owner approved a public projection.")
    db.commit()
    return snapshot


@router.delete("/cases/{case_id}/publication", status_code=204)
def withdraw(case_id: UUID, db: Database, identity: Identity) -> Response:
    case = lock_case(case_id, identity.id, db)
    publication = db.get(Publication, case.id)
    if publication is not None:
        db.delete(publication)
        case.sequence += 1
        add_event(db, case, "publication.withdrawn", "The owner withdrew public access.")
        db.commit()
    return Response(status_code=204, headers={"Cache-Control": "no-store"})


@router.get("/public-cases")
def public_cases(db: Database, response: Response, q: Search = "", mode: Mode | None = None,
                 verdict: Annotated[str, Query(max_length=60)] = "",
                 published_since: Annotated[int | None, Query(ge=0)] = None, offset: Offset = 0) -> tuple[PublicCaseSummary, ...]:
    no_store(response)
    snapshot = Publication.snapshot
    stmt = select(Publication.case_id, snapshot["title"].as_string(), snapshot["description"].as_string(),
                  snapshot["mode"].as_string(), snapshot["verdicts"], Publication.published_at)
    if q:
        stmt = stmt.where(func.lower(snapshot["title"].as_string()).contains(q.lower(), autoescape=True))
    if mode:
        stmt = stmt.where(snapshot["mode"].as_string() == mode)
    if verdict:
        # Outcome names are enum-like strings in a JSON array. Match the entire encoded value.
        stmt = stmt.where(snapshot["verdicts"].as_string().contains(f'"{verdict}"', autoescape=True))
    if published_since is not None:
        stmt = stmt.where(Publication.published_at >= published_since)
    records = db.execute(stmt.order_by(Publication.published_at.desc(), Publication.case_id.desc()).offset(offset).limit(30))
    return tuple(PublicCaseSummary(id=case, title=title, description=description, mode=mode_name,
                                   verdicts=tuple(verdicts), published_at=at)
                 for case, title, description, mode_name, verdicts, at in records)


@router.get("/public-cases/{case_id}")
def get_public(case_id: UUID, db: Database, response: Response) -> PublicCase:
    no_store(response)
    return PublicCase.model_validate(lookup_public(case_id, db).snapshot)


@router.get("/public-cases/{case_id}/graph")
def get_public_graph(case_id: UUID, db: Database, response: Response,
                     viewer: Annotated[Principal | None, Depends(read_principal)]) -> TrialGraphView:
    snapshot = get_public(case_id, db, response)
    return extend_graph(snapshot, displayed_entries(db, snapshot, viewer.id if viewer else None))


@router.get("/public-cases/{case_id}/replay")
def get_public_replay(case_id: UUID, db: Database, response: Response) -> tuple[TrialEvent, ...]:
    return get_public(case_id, db, response).timeline


@router.get("/public-cases/{case_id}/export")
def export_public(case_id: UUID, db: Database, response: Response) -> PublicCase:
    response.headers["Content-Disposition"] = f'attachment; filename="llm-court-public-{case_id}.json"'
    return get_public(case_id, db, response)
