"""Execute only the approved slot at each existing LangGraph stage."""

from collections.abc import Callable
from time import monotonic, sleep, time
from typing import Literal

import httpx
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.accounts.provider_models import ProviderSetting
from app.accounts.providers import stored_credential
from app.core.config import settings
from app.investigations.checkpoints import LeaseLost, owned_case
from app.investigations.live_models import LiveTrialGrant, LiveTrialSlot
from app.investigations.live_plan import (
    AdvisoryCall,
    LivePlan,
    PlanError,
    consent_digest,
    live_plan,
)
from app.investigations.models import Investigation
from app.investigations.service import LEASE_SECONDS, Claim
from app.investigations.slicing import SliceBudget, SliceDeferred
from app.services.remote_gateway import (
    AccountPermit,
    AssessmentResult,
    AssessmentState,
    Registry,
    RemoteGateway,
    pilot_registry,
)


def http_client() -> httpx.Client:
    return httpx.Client(trust_env=False, follow_redirects=False)


class LiveRuntime:
    def __init__(
        self, factory: Callable[[], Session], claim: Claim, grant: LiveTrialGrant, plan: LivePlan,
        registry: Registry, client: httpx.Client, *,
        clock: Callable[[], int] = lambda: int(time()), sleeper: Callable[[float], None] = sleep,
        budget: SliceBudget | None = None,
    ):
        self.factory, self.claim, self.plan, self.registry, self.client = factory, claim, plan, registry, client
        self.permit = AccountPermit(grant.owner_id, grant.key_version)
        self.clock, self.sleeper = clock, sleeper
        self.budget = budget

    def renew(self, db: Session) -> Investigation:
        case = owned_case(db, self.claim, self.clock())
        if case.owner_id != self.permit.owner_id:
            raise LeaseLost("The live grant does not belong to the investigation owner.")
        case.lease_deadline = self.clock() + LEASE_SECONDS
        return case

    def cancelled(self) -> bool:
        if not settings.ENABLE_ACCOUNT_LIVE_INFERENCE:
            return True
        with self.factory() as db:
            try:
                self.renew(db)
            except LeaseLost:
                return True
            current = db.get(ProviderSetting, self.permit.owner_id)
            active = (current is not None and current.encrypted_key is not None and current.key_version == self.permit.key_version)
            db.commit()
            return not active

    def run_stage(self, name: str) -> None:
        for call in self.plan.calls:
            if call.role == name and not self.run_slot(call):
                return

    def reserve_slot(self, call: AdvisoryCall) -> Literal["RESERVED", "COMPLETE", "BLOCKED"]:
        with self.factory() as db:
            self.renew(db)
            previous = db.get(LiveTrialSlot, (self.claim.case_id, call.slot))
            if previous is not None:
                if previous.state == "STARTED":
                    # The prior process may have transmitted this exact slot. Preserve uncertainty and do not resend.
                    previous.state = "UNCERTAIN"
                completed = previous.state == AssessmentState.COMPLETED
                db.commit()
                return "COMPLETE" if completed else "BLOCKED"
            failed = db.scalar(select(LiveTrialSlot.slot).where(
                LiveTrialSlot.case_id == self.claim.case_id, LiveTrialSlot.state != AssessmentState.COMPLETED,
            ).limit(1))
            if failed is not None:
                return "BLOCKED"
            if self.budget is not None:
                self.budget.start_provider()
            db.add(LiveTrialSlot(case_id=self.claim.case_id, slot=call.slot, started_at=self.clock(), state="STARTED"))
            db.commit()
            return "RESERVED"

    def assess(self, call: AdvisoryCall) -> AssessmentResult:
        if self.cancelled():
            return AssessmentResult(state=AssessmentState.NOT_AUTHORIZED)
        with self.factory() as db:
            current = db.get(ProviderSetting, self.permit.owner_id)
            if current is None or current.key_version != self.permit.key_version:
                return AssessmentResult(state=AssessmentState.NOT_AUTHORIZED)
            try:
                credential = stored_credential(current)
            except HTTPException:
                return AssessmentResult(state=AssessmentState.NOT_AUTHORIZED)
        gateway = RemoteGateway(
            self.registry, self.plan.charter, self.factory, self.client,
            {call.model.provider: credential}, enabled=True, clock=self.clock, permit=self.permit,
        )
        wait_until = self.clock() + 62
        while True:
            result = gateway.assess(call.model, call.request, cancelled=self.cancelled, role=call.role,
                                    verified_context=call.verified_context)
            if result.state != AssessmentState.QUOTA_WAIT or result.attempts or result.retry_after is None:
                return result
            if self.budget is not None:
                return result
            due = self.clock() + result.retry_after
            if due > wait_until:
                return result
            while self.clock() < due:
                if self.cancelled():
                    return AssessmentResult(state=AssessmentState.CANCELLED)
                self.sleeper(min(5, due - self.clock()))

    def run_slot(self, call: AdvisoryCall) -> bool:
        previous = self.reserve_slot(call)
        if previous != "RESERVED":
            return previous == "COMPLETE"
        start = monotonic()
        result = self.assess(call)
        with self.factory() as db:
            self.renew(db)
            slot = db.get(LiveTrialSlot, (self.claim.case_id, call.slot))
            if slot is None or slot.state != "STARTED":
                raise LeaseLost("The live slot is no longer reserved by this trial.")
            if (self.budget is not None and result.state is AssessmentState.QUOTA_WAIT and not result.attempts
                    and result.retry_after is not None and 0 < result.retry_after <= 62):
                # The ledger declined before reserving or sending. This exact slot can safely wait.
                db.delete(slot)
                db.commit()
                raise SliceDeferred(self.clock() + result.retry_after)
            slot.state = result.state.value
            slot.result = result.model_dump(mode="json")
            slot.elapsed_ms = round((monotonic() - start) * 1000)
            db.commit()
        return result.state is AssessmentState.COMPLETED


def runtime_for(
    factory: Callable[[], Session], claim: Claim, client: httpx.Client, *, budget: SliceBudget | None = None,
) -> LiveRuntime | None:
    if not settings.ENABLE_ACCOUNT_LIVE_INFERENCE:
        return None
    registry = pilot_registry()
    with factory() as db:
        grant = db.get(LiveTrialGrant, claim.case_id)
        if grant is None:
            return None
        case = owned_case(db, claim, int(time()))
        if grant.owner_id != case.owner_id:
            return None
        credential = db.get(ProviderSetting, grant.owner_id)
        if credential is None or credential.encrypted_key is None or credential.key_version != grant.key_version:
            return None
        from app.investigations.contracts import request_from_snapshot

        try:
            plan = live_plan(case.id, request_from_snapshot(claim.request), registry, grant.selected_model)
        except PlanError:
            return None
        expected = [{"slot": call.slot, "role": call.role, "model": call.model.name} for call in plan.calls]
        if consent_digest(plan, grant.owner_id, grant.key_version) != grant.consent_digest or grant.schedule != expected:
            return None
        return LiveRuntime(factory, claim, grant, plan, registry, client, budget=budget)
