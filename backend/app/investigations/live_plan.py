"""Versioned owner preview of the exact outbound advisory calls."""

import re
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel

from app.investigations.agent_graph import candidate_sources
from app.investigations.contracts import InvestigationRequest, Mode
from app.investigations.ledger import fingerprint
from app.services.gateway import BlindCandidate, BlindRequest
from app.services.remote_gateway import (
    Disclosure,
    Registry,
    RegistryModel,
    Role,
    charter_digest,
    estimate_input,
    payload_for,
)
from app.verification.predicate import verify_profile

KNOWN_CREDENTIAL = re.compile(r"(?i)(?:gsk_|sk_live_|gh[pousr]_|github_pat_|sb_secret_)[a-z0-9_]{12,}|-----BEGIN [^-]+PRIVATE KEY-----")


class PlanError(ValueError):
    pass


@dataclass(frozen=True)
class AdvisoryCall:
    slot: str
    role: Role
    model: RegistryModel
    request: BlindRequest
    verified_context: dict[str, str] | None = None


@dataclass(frozen=True)
class LivePlan:
    charter: Disclosure
    calls: tuple[AdvisoryCall, ...]


class PlannedCall(BaseModel):
    slot: str
    role: Role
    model: str
    endpoint: str
    input_estimate: int
    payload: dict


class LivePreview(BaseModel):
    digest: str
    calls: tuple[PlannedCall, ...]
    max_requests: int
    max_retries: int = 0
    max_reserved_tokens: int
    max_input_tokens: int
    max_output_tokens: int
    authority: Literal["ADVISORY_ONLY"] = "ADVISORY_ONLY"
    enabled: bool


def live_plan(case_id: str, request: InvestigationRequest, registry: Registry, selected: str) -> LivePlan:
    if request.mode is Mode.POLICY_REVIEW or request.additional_criteria or request.legacy_case_id is not None:
        raise PlanError("The bounded live trial requires one functional criterion and no legacy advisory attachment.")
    models = registry.models
    preferred = next((model for model in models if model.name == selected), None)
    secondary = next((model for model in models if model.family != preferred.family), None) if preferred else None
    if preferred is None or secondary is None:
        raise PlanError("The selected model does not have an independent family in the approved registry.")
    sources = candidate_sources(request)
    if any(KNOWN_CREDENTIAL.search(source) for source in sources):
        raise PlanError("Remove recognizable credentials from the source before preparing external disclosure.")
    neutral = BlindRequest(
        criterion=request.criterion.model_dump(mode="json"),
        candidates=tuple(BlindCandidate(alias=f"C{index}", source=source) for index, source in enumerate(sources, 1)),
        presentation="neutral",
    )
    paired = neutral.model_copy(update={"presentation": "formal-summary"})
    counterbalanced = tuple(BlindCandidate(alias=f"C{index}", source=item.source)
                            for index, item in enumerate(reversed(neutral.candidates), 1))
    alternate = neutral.model_copy(update={"candidates": counterbalanced})
    alternate_framing = alternate.model_copy(update={"presentation": "formal-summary"})
    context = {}
    for index, candidate in enumerate(neutral.candidates, 1):
        report = verify_profile(candidate.source, f"REV-{index:03d}", request.criterion, request.verifier_profile)
        gates = ", ".join(f"{gate.id}={gate.status}" for gate in report.gates)
        mismatch = next((observation.input for item in report.evidence for observation in item.observations
                         if observation.expected != observation.observed), None)
        context[candidate.alias] = gates if mismatch is None else f"{gates}; first mismatch={mismatch}"
    calls = (
        AdvisoryCall("examiner", "examiner", preferred, neutral),
        AdvisoryCall("defense", "defense", preferred, neutral),
        AdvisoryCall("prosecutor", "prosecutor", secondary, neutral, context),
        AdvisoryCall("jury-a-baseline", "jury", preferred, neutral),
        AdvisoryCall("jury-a-repeat", "jury", preferred, neutral),
        AdvisoryCall("jury-a-framing", "jury", preferred, paired),
        AdvisoryCall("jury-b-baseline", "jury", secondary, alternate),
        AdvisoryCall("jury-b-repeat", "jury", secondary, alternate),
        AdvisoryCall("jury-b-framing", "jury", secondary, alternate_framing),
        AdvisoryCall("judge", "judge", secondary, neutral, context),
    )
    payloads = tuple(payload_for(item.model, item.request, 384, item.role, item.verified_context) for item in calls)
    if any(estimate_input(payload) > 1_600 for payload in payloads):
        raise PlanError("The preview exceeds the bounded live input allowance.")
    return LivePlan(charter=Disclosure(
        run_id=f"account:{case_id}", purpose="account-judicial-trial",
        registry_digest=fingerprint(registry.model_dump(mode="json")),
        payload_schedule=tuple(fingerprint(payload) for payload in payloads),
        max_calls=len(calls), max_tokens=len(calls) * 1_984, max_attempts=1,
    ), calls=calls)


def consent_digest(plan: LivePlan, owner_id: str, key_version: str) -> str:
    return fingerprint({"charter": charter_digest(plan.charter), "owner": owner_id, "credential_version": key_version})


def owner_preview(plan: LivePlan, enabled: bool, owner_id: str, key_version: str) -> LivePreview:
    charter = plan.charter
    entries = []
    for call in plan.calls:
        payload = payload_for(call.model, call.request, charter.max_output_tokens, call.role, call.verified_context)
        entries.append(PlannedCall(slot=call.slot, role=call.role, model=call.model.name, endpoint=call.model.endpoint,
                                   input_estimate=estimate_input(payload), payload=payload))
    return LivePreview(digest=consent_digest(plan, owner_id, key_version), calls=tuple(entries), max_requests=charter.max_calls,
                       max_reserved_tokens=charter.max_tokens, max_input_tokens=charter.max_input_tokens,
                       max_output_tokens=charter.max_output_tokens, enabled=enabled)
