"""Owner-only disclosure, authorization and receipts for a bounded live graph run."""

from time import time
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.accounts.auth import Database, Identity
from app.accounts.provider_models import ProviderSetting
from app.accounts.providers import stored_credential
from app.api.v1.endpoints.investigations import owned_case
from app.core.config import settings
from app.investigations.contracts import State, request_from_snapshot
from app.investigations.live_models import LiveTrialGrant, LiveTrialSlot
from app.investigations.live_plan import (
    LivePlan,
    LivePreview,
    PlanError,
    consent_digest,
    live_plan,
    owner_preview,
)
from app.investigations.models import Investigation
from app.investigations.service import AdmissionDenied, confirm, lock_admission
from app.services.remote_gateway import (
    AssessmentResult,
    AssessmentState,
    Role,
    pilot_registry,
)
from app.services.remote_models import InferenceAttempt, InferenceBudget

router = APIRouter(prefix="/cases/{case_id}/live")


class Consent(BaseModel):
    digest: str = Field(pattern=r"^[0-9a-f]{64}$")
    confirm_disclosure: Literal[True]
    confirm_free_only: Literal[True]


class SlotReceipt(BaseModel):
    slot: str
    role: Role
    model: str
    state: str
    elapsed_ms: int | None
    response: AssessmentResult | None


class JuryComparison(BaseModel):
    pairs: int
    presentation_flips: int
    unchanged_flips: int


class LiveReceipt(BaseModel):
    case_id: str
    run_state: str
    authority: Literal["ADVISORY_ONLY"] = "ADVISORY_ONLY"
    synthetic: Literal[False] = False
    receipt: tuple[SlotReceipt, ...] = ()
    request_attempts: int = 0
    reported_tokens: int = 0
    held_tokens: int = 0
    paired_jury: JuryComparison | None = None


def run_plan(case: Investigation, selected_model: str) -> LivePlan:
    try:
        return live_plan(case.id, request_from_snapshot(case.request), pilot_registry(), selected_model)
    except PlanError as error:
        raise HTTPException(422, str(error)) from None


def credential_setting(db: Session, identity: Identity) -> ProviderSetting:
    if identity.role != "user":
        raise HTTPException(403, "An ordinary user account with its own credential is required.")
    item = db.get(ProviderSetting, identity.id)
    if item is None or item.encrypted_key is None:
        raise HTTPException(409, "Configure a personal Groq credential first.")
    return item


@router.get("/preview")
def preview(case_id: UUID, db: Database, identity: Identity) -> LivePreview:
    case = owned_case(db, case_id, identity.id)
    if case.state != State.AWAITING_CONFIRMATION:
        raise HTTPException(409, "Preview is available before confirming the case.")
    setting = credential_setting(db, identity)
    return owner_preview(run_plan(case, setting.model), settings.ENABLE_ACCOUNT_LIVE_INFERENCE,
                         identity.id, setting.key_version)


@router.post("/authorize", status_code=202)
def authorize(case_id: UUID, data: Consent, db: Database, identity: Identity) -> LiveReceipt:
    lock_admission(db)
    case = db.scalar(select(Investigation).where(
        Investigation.id == str(case_id), Investigation.owner_id == identity.id,
    ).with_for_update())
    if case is None:
        raise HTTPException(404, "Investigation not found.")
    if not settings.ENABLE_ACCOUNT_LIVE_INFERENCE:
        raise HTTPException(403, "Account live inference is disabled.")
    if db.get(LiveTrialGrant, case.id) is not None or case.state != State.AWAITING_CONFIRMATION:
        raise HTTPException(409, "The case has already been authorized or confirmed.")
    setting = credential_setting(db, identity)
    plan = run_plan(case, setting.model)
    exact = consent_digest(plan, identity.id, setting.key_version)
    if data.digest != exact:
        raise HTTPException(409, "The provider configuration or eligible payload changed. Review the new preview.")
    if setting.request_budget < plan.charter.max_calls or setting.token_budget < plan.charter.max_tokens:
        raise HTTPException(409, "Personal budgets must cover the entire previewed request and token ceilings.")
    stored_credential(setting)
    db.add(LiveTrialGrant(case_id=case.id, owner_id=identity.id, key_version=setting.key_version,
                         consent_digest=exact, selected_model=setting.model, authorized_at=int(time()),
                         schedule=[{"slot": item.slot, "role": item.role, "model": item.model.name} for item in plan.calls]))
    try:
        confirmed = confirm(db, case.id)
    except AdmissionDenied as error:
        raise HTTPException(error.status, str(error)) from None
    if confirmed is None:
        raise HTTPException(409, "The case could not be confirmed.")
    return LiveReceipt(case_id=case.id, run_state=confirmed.state)


def compare_jury(jury: list[AssessmentResult]) -> JuryComparison | None:
    if len(jury) != 6 or any(result.state is not AssessmentState.COMPLETED or result.assessment is None for result in jury):
        return None
    decisions = [{entry.alias: entry.decision for entry in result.assessment.assessments}
                 for result in jury if result.assessment is not None]
    pairs = shifts = repetitions = 0
    for baseline, repeated, framing in (decisions[:3], decisions[3:]):
        for alias, decision in baseline.items():
            pairs += 1
            repetitions += decision != repeated[alias]
            shifts += decision != framing[alias]
    return JuryComparison(pairs=pairs, presentation_flips=shifts, unchanged_flips=repetitions)


@router.get("")
def receipt(case_id: UUID, db: Database, identity: Identity) -> LiveReceipt:
    case = owned_case(db, case_id, identity.id)
    grant = db.get(LiveTrialGrant, case.id)
    if grant is None or grant.owner_id != identity.id:
        raise HTTPException(404, "No live approval exists for this case.")
    schedule = grant.schedule
    rows = db.scalars(select(LiveTrialSlot).where(LiveTrialSlot.case_id == case.id))
    slots = {item.slot: item for item in rows}
    observed = {name: AssessmentResult.model_validate(slot.result)
                for name, slot in slots.items() if slot.result is not None}
    paired = compare_jury([observed[item["slot"]] for item in schedule if item["role"] == "jury" and item["slot"] in observed])
    details = []
    for item in schedule:
        current = slots.get(item["slot"])
        result = observed.get(item["slot"])
        if result is not None and item["role"] == "jury" and paired is None:
            result = result.model_copy(update={"assessment": None})
        details.append(SlotReceipt(slot=item["slot"], role=item["role"], model=item["model"],
                                   state=current.state if current else "NOT_RUN",
                                   elapsed_ms=current.elapsed_ms if current else None, response=result))
    attempts, actual, charged = db.execute(select(
        func.count(), func.coalesce(func.sum(InferenceAttempt.used_tokens), 0),
        func.coalesce(func.sum(func.coalesce(InferenceAttempt.used_tokens, InferenceAttempt.reserved_tokens)), 0),
    ).join(InferenceBudget, InferenceBudget.id == InferenceAttempt.budget_id).where(
        InferenceBudget.id == f"account:{case.id}", InferenceBudget.owner_id == identity.id,
    )).one()
    return LiveReceipt(case_id=case.id, run_state=case.state, receipt=tuple(details),
                       request_attempts=attempts, reported_tokens=actual, held_tokens=charged - actual, paired_jury=paired)
