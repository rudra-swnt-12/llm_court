"""Bounded, advisory community participation for explicitly public cases."""

from time import time
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.accounts.auth import Database, Identity, Principal, read_principal
from app.accounts.models import Account
from app.community.models import (
    CommunityEntry,
    JuryRound,
    ModerationReport,
    Publication,
)
from app.community.publication import PublicCase, lock_case, lookup_public, no_store
from app.community.records import (
    CommunityObjection,
    CommunityRecord,
    EntityID,
    EvidenceProposal,
    HumanAssessment,
    Target,
    Text,
    displayed_entries,
    serialize_entry,
)
from app.investigations.graph_view import EntityKind
from app.investigations.ledger import OracleTier, RunStatus, fingerprint
from app.investigations.models import Investigation
from app.investigations.trials import read_ledger
from app.verification.boundary import verify_boundary
from app.verification.predicate import verify_predicate

router = APIRouter()
Viewer = Annotated[Principal | None, Depends(read_principal)]
CASE = "/public-cases/{case_id}"
OWNER = "/cases/{case_id}/community"
LIMIT = 12


class AssessmentInput(HumanAssessment):
    round: int = Field(default=1, ge=1, le=100)


class Review(BaseModel):
    state: Literal["UNDER_REVIEW", "ACCEPTED", "REJECTED", "UNRESOLVED"]
    reason: Text


class ReportInput(BaseModel):
    reason: Annotated[str, Field(min_length=1, max_length=1000)]


class Moderate(BaseModel):
    hide: bool


class ReportView(BaseModel):
    entry_id: str
    case_id: str
    reason: str
    created_at: int


def rate_limited_account(db: Session, identity: Principal) -> Account:
    author = db.scalar(select(Account).where(Account.id == identity.id).with_for_update())
    if author is None:
        raise HTTPException(404, "Account not found.")
    recent = int(time()) - 3600
    entries = db.scalar(select(func.count()).select_from(CommunityEntry).where(
        CommunityEntry.author_id == author.id, CommunityEntry.created_at > recent,
    )) or 0
    reports = db.scalar(select(func.count()).select_from(ModerationReport).where(
        ModerationReport.reporter_id == author.id, ModerationReport.created_at > recent,
    )) or 0
    if entries + reports >= LIMIT:
        raise HTTPException(429, "Community submission limit reached.")
    return author


def lock_public(case_id: UUID, db: Database) -> PublicCase:
    # Publication and withdrawal take the same lock before changing the guest projection.
    if db.scalar(select(Investigation.id).where(Investigation.id == str(case_id)).with_for_update()) is None:
        raise HTTPException(404, "Public case not found.")
    return PublicCase.model_validate(lookup_public(case_id, db).snapshot)


def validate_target(case: PublicCase, target: Target, kinds: set[EntityKind], cited: tuple[str, ...] = ()) -> None:
    revisions = {revision.id for revision in case.revisions}
    by_id = {node.id: node for node in case.graph.nodes}
    node = by_id.get(target.target_id)
    if (target.revision_id not in revisions or node is None or node.kind not in kinds
            or (node.revision_id is not None and node.revision_id != target.revision_id)):
        raise HTTPException(422, "Select a matching entity and revision from this public case.")
    for reference in cited:
        evidence = by_id.get(reference)
        if evidence is None or evidence.kind is not EntityKind.EVIDENCE or evidence.revision_id != target.revision_id:
            raise HTTPException(422, "Evidence references must belong to the selected revision.")


def question_key(data: Target) -> str:
    return fingerprint({"entity": data.target_id, "revision": data.revision_id})


def current_round(db: Session, case_id: str, data: Target) -> int:
    value = db.get(JuryRound, (case_id, question_key(data)))
    return value.number if value else 1


def record(db: Session, case: PublicCase, author: Account, data: Target, kind: str, state: str,
           assessment_key: str | None = None) -> CommunityRecord:
    content = data.model_dump(mode="json")
    entry = CommunityEntry(
        id=str(uuid4()), case_id=case.id, author_id=author.id, kind=kind, state=state, created_at=int(time()),
        assessment_key=assessment_key, payload={**content, "kind": kind, "author": author.username or "Participant"},
    )
    db.add(entry)
    db.commit()
    return serialize_entry(entry)


@router.get(CASE + "/community")
def community(case_id: UUID, db: Database, response: Response, viewer: Viewer) -> tuple[CommunityRecord, ...]:
    no_store(response)
    case = PublicCase.model_validate(lookup_public(case_id, db).snapshot)
    return displayed_entries(db, case, viewer.id if viewer else None)


@router.get(CASE + "/jury-round")
def get_round(case_id: UUID, target_id: EntityID, revision_id: str, db: Database, response: Response) -> int:
    no_store(response)
    case = PublicCase.model_validate(lookup_public(case_id, db).snapshot)
    target = Target(target_id=target_id, revision_id=revision_id)
    validate_target(case, target, {EntityKind.CLAIM, EntityKind.CRITERION})
    return current_round(db, case.id, target)


@router.post(OWNER + "/jury-round", status_code=201)
def open_round(case_id: UUID, data: Target, db: Database, identity: Identity, response: Response) -> int:
    no_store(response)
    lock_case(case_id, identity.id, db)
    case = PublicCase.model_validate(lookup_public(case_id, db).snapshot)
    validate_target(case, data, {EntityKind.CLAIM, EntityKind.CRITERION})
    key = question_key(data)
    row = db.get(JuryRound, (case.id, key))
    if row is None:
        row = JuryRound(case_id=case.id, question_key=key, number=2)
        db.add(row)
    elif row.number < 100:
        row.number += 1
    else:
        raise HTTPException(409, "This question has reached its round limit.")
    db.commit()
    return row.number


@router.post(CASE + "/jury", status_code=201)
def submit_assessment(case_id: UUID, data: AssessmentInput, db: Database, identity: Identity,
                      response: Response) -> CommunityRecord:
    no_store(response)
    author = rate_limited_account(db, identity)
    case = lock_public(case_id, db)
    validate_target(case, data, {EntityKind.CLAIM, EntityKind.CRITERION}, data.evidence)
    if current_round(db, case.id, data) != data.round:
        raise HTTPException(409, "This round has changed. Review the current question again.")
    key = fingerprint({"question": question_key(data), "round": data.round})
    if db.scalar(select(CommunityEntry.id).where(
        CommunityEntry.case_id == case.id, CommunityEntry.author_id == author.id, CommunityEntry.assessment_key == key,
    )):
        raise HTTPException(409, "An independent assessment is already recorded for this round.")
    return record(db, case, author, data, "human_assessment", "SUBMITTED", key)


@router.post(CASE + "/objections", status_code=201)
def submit_objection(case_id: UUID, data: CommunityObjection, db: Database, identity: Identity,
                     response: Response) -> CommunityRecord:
    no_store(response)
    author = rate_limited_account(db, identity)
    case = lock_public(case_id, db)
    validate_target(case, data, {EntityKind.CLAIM, EntityKind.ARGUMENT, EntityKind.EVIDENCE, EntityKind.CRITERION,
                                 EntityKind.POLICY, EntityKind.DERIVATION, EntityKind.REVISION, EntityKind.VERDICT},
                    data.evidence)
    return record(db, case, author, data, "objection", "SUBMITTED")


@router.post(CASE + "/evidence", status_code=201)
def propose_evidence(case_id: UUID, data: EvidenceProposal, db: Database, identity: Identity,
                     response: Response) -> CommunityRecord:
    no_store(response)
    author = rate_limited_account(db, identity)
    case = lock_public(case_id, db)
    validate_target(case, data, {EntityKind.CLAIM, EntityKind.CRITERION, EntityKind.REVISION, EntityKind.EVIDENCE})
    if data.criterion_digest not in {item.digest for item in case.criteria}:
        raise HTTPException(422, "Select a confirmed criterion from this case.")
    if data.category in {"counterexample", "test_case", "expected_output"} and (
        data.input_value is None or data.expected is None
    ):
        raise HTTPException(422, "This proposal requires a bounded integer input and expected Boolean result.")
    if data.category == "source_observation" and data.source_line is None:
        raise HTTPException(422, "A source-linked observation requires a line number.")
    return record(db, case, author, data, "evidence", "PROPOSED")


def get_entry(db: Session, case_id: str, entry_id: UUID, kind: str | None = None) -> CommunityEntry:
    entry = db.get(CommunityEntry, str(entry_id))
    if entry is None or entry.case_id != case_id or (kind is not None and entry.kind != kind):
        raise HTTPException(404, "Community entry not found.")
    return entry


@router.get(OWNER)
def owner_records(case_id: UUID, db: Database, identity: Identity, response: Response) -> tuple[CommunityRecord, ...]:
    no_store(response)
    case = lock_case(case_id, identity.id, db)
    rows = db.scalars(select(CommunityEntry).where(
        CommunityEntry.case_id == case.id, CommunityEntry.kind != "human_assessment", CommunityEntry.hidden.is_(False),
    ).order_by(CommunityEntry.created_at.desc(), CommunityEntry.id.desc()).limit(100))
    return tuple(serialize_entry(item) for item in rows)


@router.put(OWNER + "/objections/{entry_id}")
def review_objection(case_id: UUID, entry_id: UUID, data: Review, db: Database, identity: Identity,
                     response: Response) -> CommunityRecord:
    no_store(response)
    case = lock_case(case_id, identity.id, db)
    entry = get_entry(db, case.id, entry_id, "objection")
    transitions = {"SUBMITTED": {"UNDER_REVIEW"}, "UNDER_REVIEW": {"ACCEPTED", "REJECTED", "UNRESOLVED"},
                   "UNRESOLVED": {"UNDER_REVIEW"}}
    if entry.hidden or data.state not in transitions.get(entry.state, set()):
        raise HTTPException(409, "This objection cannot make the requested transition.")
    history = entry.payload.get("reviews", [])
    entry.payload = {**entry.payload, "resolution": data.reason,
                     "reviews": [*history, {"state": data.state, "reason": data.reason, "at": int(time())}]}
    entry.state = data.state
    db.commit()
    return serialize_entry(entry)


def bounded_validation(case: Investigation, proposal: EvidenceProposal, db: Session) -> str | None:
    if proposal.category not in {"counterexample", "test_case", "expected_output"}:
        return None
    ledger = read_ledger(db, case)
    if ledger is None or proposal.input_value is None:
        return None
    criterion = next((criterion for criterion in (ledger.trial.criterion, *ledger.trial.additional_criteria)
                      if criterion.digest == proposal.criterion_digest), None)
    revision = next((revision for revision in ledger.revisions if revision.id == proposal.revision_id), None)
    if criterion is None or revision is None:
        return None
    check = verify_predicate if criterion.verifier_profile == "predicate" else verify_boundary
    result = check(revision.source, revision.id, criterion.value)
    matching = [item for item in ledger.evidence if item.run_status is RunStatus.COMPLETED
                and item.oracle is OracleTier.CONFIRMED_CRITERION and item.criterion_digest == criterion.digest
                and item.revision_id == revision.id and item.content_hash == revision.content_hash]
    for result_evidence in result.evidence:
        for observation in result_evidence.observations:
            if (observation.input == proposal.input_value and observation.expected == proposal.expected
                    and (proposal.category != "counterexample" or observation.observed != observation.expected)):
                return next((item.id for item in matching if item.tool == result_evidence.tool
                             and item.observation == result.gates[-1].status), None)
    return None


@router.post(OWNER + "/evidence/{entry_id}/verify")
def verify_proposal(case_id: UUID, entry_id: UUID, db: Database, identity: Identity,
                    response: Response) -> CommunityRecord:
    no_store(response)
    case = lock_case(case_id, identity.id, db)
    entry = get_entry(db, case.id, entry_id, "evidence")
    if entry.hidden or entry.state != "PROPOSED":
        raise HTTPException(409, "Only pending visible evidence can be independently checked.")
    data = EvidenceProposal.model_validate({key: item for key, item in entry.payload.items()
                                            if key in EvidenceProposal.model_fields})
    matched = bounded_validation(case, data, db)
    entry.state = "CORROBORATED" if matched else "INCONCLUSIVE"
    entry.payload = {**entry.payload, "validation_evidence_id": matched}
    db.commit()
    return serialize_entry(entry)


@router.post(CASE + "/community/{entry_id}/report", status_code=204)
def report(case_id: UUID, entry_id: UUID, data: ReportInput, db: Database, identity: Identity) -> Response:
    rate_limited_account(db, identity)
    snapshot = lock_public(case_id, db)
    entry = get_entry(db, snapshot.id, entry_id)
    own_round = db.scalar(select(CommunityEntry.id).where(
        CommunityEntry.case_id == snapshot.id, CommunityEntry.author_id == identity.id,
        CommunityEntry.assessment_key == entry.assessment_key,
    )) if entry.kind == "human_assessment" else True
    if entry.hidden or not own_round:
        raise HTTPException(404, "Community entry not found.")
    if db.get(ModerationReport, (entry.id, identity.id)) is None:
        db.add(ModerationReport(entry_id=entry.id, reporter_id=identity.id, reason=data.reason, created_at=int(time())))
        db.commit()
    return Response(status_code=204, headers={"Cache-Control": "no-store"})


@router.get("/moderation/reports")
def review_reports(db: Database, identity: Identity, response: Response) -> tuple[ReportView, ...]:
    no_store(response)
    if identity.role != "administrator":
        raise HTTPException(403, "Platform administrator required.")
    results = db.execute(select(ModerationReport, CommunityEntry.case_id).join(
        CommunityEntry, ModerationReport.entry_id == CommunityEntry.id,
    ).join(Publication, Publication.case_id == CommunityEntry.case_id).where(
        ModerationReport.resolved.is_(False),
    ).order_by(ModerationReport.created_at).limit(100))
    return tuple(ReportView(entry_id=item.entry_id, case_id=case_id, reason=item.reason, created_at=item.created_at)
                 for item, case_id in results)


@router.put("/moderation/cases/{case_id}/entries/{entry_id}", status_code=204)
def moderate(case_id: UUID, entry_id: UUID, data: Moderate, db: Database, identity: Identity) -> Response:
    if identity.role != "administrator":
        raise HTTPException(403, "Platform administrator required.")
    snapshot = lock_public(case_id, db)
    entry = get_entry(db, snapshot.id, entry_id)
    entry.hidden = data.hide
    db.execute(update(ModerationReport).where(ModerationReport.entry_id == entry.id).values(resolved=True))
    db.commit()
    return Response(status_code=204, headers={"Cache-Control": "no-store"})
