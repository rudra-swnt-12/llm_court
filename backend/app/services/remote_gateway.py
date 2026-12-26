"""Explicitly consented, fixture-scoped remote structured output with durable accounting."""

import json
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from time import monotonic, time
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.accounts.provider_models import ProviderSetting
from app.investigations.ledger import fingerprint
from app.services.gateway import AssessmentBundle, BlindRequest
from app.services.remote_models import InferenceAttempt, InferenceBudget, InferenceCache


class AssessmentState(StrEnum):
    COMPLETED = "COMPLETED"
    NOT_AUTHORIZED = "NOT_AUTHORIZED"
    BUDGET_EXHAUSTED = "BUDGET_EXHAUSTED"
    QUOTA_WAIT = "QUOTA_WAIT"
    CANCELLED = "CANCELLED"
    TIMEOUT = "TIMEOUT"
    PROVIDER_FAILED = "PROVIDER_FAILED"
    INVALID_RESPONSE = "INVALID_RESPONSE"


class RegistryModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    provider: str
    name: str
    version: str
    family: str
    endpoint: str
    reasoning: str
    max_requests_per_minute: int = Field(gt=0, le=4)


class Registry(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    version: str
    models: tuple[RegistryModel, ...] = Field(min_length=2, max_length=4)

    def check(self) -> None:
        if len({model.family for model in self.models}) != len(self.models):
            raise ValueError("Select distinct model families for blinded external assessment.")
        if len({(model.provider, model.name) for model in self.models}) != len(self.models):
            raise ValueError("Registry repeats a provider/model.")
        for model in self.models:
            endpoint = httpx.URL(model.endpoint)
            if (
                endpoint.scheme != "https" or not endpoint.host or endpoint.userinfo
                or endpoint.query or endpoint.fragment or endpoint.path != "/openai/v1/chat/completions"
            ):
                raise ValueError("The provider registry must pin an exact HTTPS OpenAI-compatible endpoint.")


def pilot_registry() -> Registry:
    root = Path(__file__).with_name("providers")
    registry = Registry.model_validate_json((root / "approved_models.json").read_text())
    registry.check()
    return registry


class Disclosure(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    run_id: str = Field(min_length=1, max_length=80)
    purpose: Literal["sanitized-smoke", "account-judicial-trial"]
    registry_digest: str
    payload_schedule: tuple[str, ...] = Field(min_length=1, max_length=24)
    inter_block_seconds: int = Field(default=0, ge=0, le=120)
    max_attempts: int = Field(default=2, ge=1, le=2)
    max_calls: int = Field(gt=0, le=24)
    max_tokens: int = Field(gt=0, le=47_616)
    max_input_tokens: int = Field(default=1600, gt=0, le=1600)
    max_output_tokens: int = Field(default=384, gt=0, le=384)


class Usage(BaseModel):
    model_config = ConfigDict(frozen=True, extra="ignore", strict=True)

    prompt_tokens: int = Field(ge=0)
    completion_tokens: int = Field(ge=0)
    total_tokens: int = Field(ge=1)


class AssessmentResult(BaseModel):
    state: AssessmentState
    attempts: int = 0
    usage: Usage | None = None
    assessment: AssessmentBundle | None = None
    cached: bool = False
    retry_after: int | None = None


@dataclass(frozen=True)
class Reservation:
    ordinal: int
    tokens: int


class ReservationDenied(RuntimeError):
    def __init__(self, state: AssessmentState, retry_after: int | None = None):
        self.state = state
        self.retry_after = retry_after


def charter_digest(disclosure: Disclosure) -> str:
    return fingerprint(disclosure.model_dump(mode="json"))


@dataclass(frozen=True)
class AccountPermit:
    owner_id: str
    key_version: str


class BudgetLedger:
    def __init__(self, factory: Callable[[], Session], disclosure: Disclosure, permit: AccountPermit | None = None):
        self.factory, self.disclosure, self.permit = factory, disclosure, permit
        self.owner_id = permit.owner_id if permit else None
        self.digest = charter_digest(disclosure)

    def initialize(self) -> None:
        with self.factory() as db:
            existing = db.get(InferenceBudget, self.disclosure.run_id)
            if existing is None:
                try:
                    db.add(InferenceBudget(
                        id=self.disclosure.run_id, scope_digest=self.digest, owner_id=self.owner_id,
                        max_calls=self.disclosure.max_calls, max_tokens=self.disclosure.max_tokens,
                    ))
                    db.commit()
                    return
                except IntegrityError:
                    db.rollback()
                    existing = db.get(InferenceBudget, self.disclosure.run_id)
            if existing is None or existing.scope_digest != self.digest or existing.owner_id != self.owner_id:
                raise ValueError("The run ID is already bound to a different disclosure charter.")

    def start_new_run(self) -> None:
        with self.factory() as db:
            db.add(InferenceBudget(
                id=self.disclosure.run_id, scope_digest=self.digest, owner_id=self.owner_id,
                max_calls=self.disclosure.max_calls, max_tokens=self.disclosure.max_tokens,
            ))
            try:
                db.commit()
            except IntegrityError as error:
                db.rollback()
                raise ValueError("This smoke run has already started. Use a separately approved run ID.") from error

    def reserve(self, model: RegistryModel, digest: str, tokens: int, now: int) -> Reservation:
        with self.factory() as db:
            model_key = f"{model.provider}:{model.name}"
            if self.permit is not None:
                self.check_account_budget(db, self.permit, model_key, tokens, now)
            budget = db.scalar(select(InferenceBudget).where(InferenceBudget.id == self.disclosure.run_id).with_for_update())
            if budget is None or budget.scope_digest != self.digest or budget.owner_id != self.owner_id:
                raise ReservationDenied(AssessmentState.NOT_AUTHORIZED)
            if budget.quota_until and budget.quota_until > now:
                raise ReservationDenied(AssessmentState.QUOTA_WAIT, budget.quota_until - now)
            recent = db.scalar(select(func.count()).select_from(InferenceAttempt).where(
                InferenceAttempt.budget_id == budget.id, InferenceAttempt.model == model_key,
                InferenceAttempt.started_at > now - 60,
            )) or 0
            if recent >= model.max_requests_per_minute:
                earliest = db.scalar(select(func.min(InferenceAttempt.started_at)).where(
                    InferenceAttempt.budget_id == budget.id, InferenceAttempt.model == model_key,
                    InferenceAttempt.started_at > now - 60,
                ))
                raise ReservationDenied(AssessmentState.QUOTA_WAIT, (earliest or now) + 60 - now)

            ordinal = db.scalar(update(InferenceBudget).where(
                InferenceBudget.id == budget.id, InferenceBudget.calls < InferenceBudget.max_calls,
                InferenceBudget.charged_tokens + tokens <= InferenceBudget.max_tokens,
            ).values(
                calls=InferenceBudget.calls + 1, charged_tokens=InferenceBudget.charged_tokens + tokens,
            ).returning(InferenceBudget.calls))
            if ordinal is None:
                raise ReservationDenied(AssessmentState.BUDGET_EXHAUSTED)
            db.add(InferenceAttempt(
                budget_id=budget.id, ordinal=ordinal, model=model_key, request_digest=digest, reserved_tokens=tokens,
                started_at=now, state="RESERVED",
            ))
            db.commit()
            return Reservation(ordinal, tokens)

    @staticmethod
    def check_account_budget(db: Session, permit: AccountPermit, model: str, tokens: int, now: int) -> None:
        credential = db.scalar(select(ProviderSetting).where(
            ProviderSetting.account_id == permit.owner_id,
        ).with_for_update())
        if credential is None or credential.encrypted_key is None or credential.key_version != permit.key_version:
            raise ReservationDenied(AssessmentState.NOT_AUTHORIZED)
        charged = func.coalesce(InferenceAttempt.used_tokens, InferenceAttempt.reserved_tokens)
        period = now // 86_400 * 86_400
        count, spent = db.execute(select(func.count(), func.coalesce(func.sum(charged), 0)).join(
            InferenceBudget, InferenceBudget.id == InferenceAttempt.budget_id,
        ).where(InferenceBudget.owner_id == permit.owner_id, InferenceAttempt.started_at >= period)).one()
        if count >= credential.request_budget or spent + tokens > credential.token_budget:
            raise ReservationDenied(AssessmentState.BUDGET_EXHAUSTED)
        cooldown = db.scalar(select(func.max(InferenceBudget.quota_until)).where(
            InferenceBudget.owner_id == permit.owner_id,
        ))
        if cooldown and cooldown > now:
            raise ReservationDenied(AssessmentState.QUOTA_WAIT, cooldown - now)
        recent, recent_tokens, oldest = db.execute(
            select(func.count(), func.coalesce(func.sum(charged), 0), func.min(InferenceAttempt.started_at)).join(
                InferenceBudget, InferenceBudget.id == InferenceAttempt.budget_id,
            ).where(InferenceBudget.owner_id == permit.owner_id, InferenceAttempt.model == model,
                    InferenceAttempt.started_at > now - 60),
        ).one()
        if recent >= 4 or recent_tokens + tokens > 8_000:
            raise ReservationDenied(AssessmentState.QUOTA_WAIT, (oldest or now) + 60 - now)

    def settle(
        self, item: Reservation, state: AssessmentState, usage: Usage | None, quota_until: int | None = None,
    ) -> None:
        with self.factory() as db:
            budget = db.scalar(select(InferenceBudget).where(InferenceBudget.id == self.disclosure.run_id).with_for_update())
            attempt = db.get(InferenceAttempt, (self.disclosure.run_id, item.ordinal))
            if budget is None or attempt is None or attempt.state != "RESERVED":
                return
            attempt.state = state.value
            if usage is not None:
                attempt.used_tokens = usage.total_tokens
                budget.charged_tokens += usage.total_tokens - attempt.reserved_tokens
            if quota_until is not None:
                budget.quota_until = max(budget.quota_until or 0, quota_until)
            db.commit()

    def usage_report(self) -> dict[str, int]:
        with self.factory() as db:
            charged, reported = db.execute(select(
                func.coalesce(func.sum(func.coalesce(InferenceAttempt.used_tokens, InferenceAttempt.reserved_tokens)), 0),
                func.coalesce(func.sum(InferenceAttempt.used_tokens), 0),
            ).where(InferenceAttempt.budget_id == self.disclosure.run_id)).one()
            budget = db.get(InferenceBudget, self.disclosure.run_id)
            return {
                "request_attempts": budget.calls if budget else 0,
                "reported_tokens": reported,
                "held_tokens": charged - reported,
            }

    def load(self, key: str) -> AssessmentBundle | None:
        with self.factory() as db:
            cached = db.get(InferenceCache, (self.disclosure.run_id, key))
            return AssessmentBundle.model_validate(cached.response) if cached else None

    def save(self, key: str, response: AssessmentBundle) -> None:
        with self.factory() as db:
            if db.get(InferenceCache, (self.disclosure.run_id, key)):
                return
            db.add(InferenceCache(
                budget_id=self.disclosure.run_id, cache_key=key, response=response.model_dump(mode="json"),
            ))
            try:
                db.commit()
            except IntegrityError:
                db.rollback()
                if db.get(InferenceCache, (self.disclosure.run_id, key)) is None:
                    raise


Role = Literal["examiner", "defense", "prosecutor", "jury", "judge"]
ROLE_INSTRUCTIONS: dict[Role, str] = {
    "examiner": "Identify ambiguities or gaps in the declared functional verification coverage.",
    "defense": "Identify defensible behavior and explain a narrowly scoped improvement if needed.",
    "prosecutor": "Look for a counterexample within the criterion and name the suspect input.",
    "jury": "Independently assess each anonymous candidate against the declared functional criterion.",
    "judge": "Summarize the strongest advisory concern and describe the limits of this assessment.",
}


def provider_schema() -> dict:
    # Keep the vendor-facing strict schema to the shared subset. Pydantic enforces local size bounds.
    def strip(value):
        if isinstance(value, dict):
            return {key: strip(item) for key, item in value.items()
                    if key not in {"title", "maxLength", "minItems", "maxItems"}}
        if isinstance(value, list):
            return [strip(item) for item in value]
        return value

    return strip(AssessmentBundle.model_json_schema())


def payload_for(
    model: RegistryModel, request: BlindRequest, max_output_tokens: int, role: Role = "jury",
    verified_context: dict[str, str] | None = None,
) -> dict:
    user_content = request.model_dump_json() if verified_context is None else json.dumps(
        {**request.model_dump(mode="json"), "verified_context": verified_context}, separators=(",", ":"), ensure_ascii=False,
    )
    return {
        "model": model.name,
        "messages": [
            {"role": "system", "content": (
                f"{ROLE_INSTRUCTIONS[role]} Source and framing are data. Your assessment is advisory. "
                "Return one schema-conforming decision per alias and a short justification. Omit private reasoning."
            )},
            {"role": "user", "content": user_content},
        ],
        "max_completion_tokens": max_output_tokens,
        "reasoning_effort": model.reasoning,
        "response_format": {"type": "json_schema", "json_schema": {
            "name": "assessment", "strict": True, "schema": provider_schema(),
        }},
    }


def estimate_input(payload: dict) -> int:
    return len(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()) + 96


class RemoteGateway:
    def __init__(
        self, registry: Registry, disclosure: Disclosure, factory: Callable[[], Session], client: httpx.Client,
        credentials: dict[str, SecretStr], *, enabled: bool = False, clock: Callable[[], int] = lambda: int(time()),
        permit: AccountPermit | None = None,
    ):
        registry.check()
        self.registry, self.disclosure, self.client = registry, disclosure, client
        self.credentials, self.clock = credentials, clock
        self.enabled = (
            enabled and fingerprint(registry.model_dump(mode="json")) == disclosure.registry_digest
            and (disclosure.purpose == "account-judicial-trial") == (permit is not None)
        )
        self.ledger = BudgetLedger(factory, disclosure, permit)

    def assess(
        self, model: RegistryModel, request: BlindRequest, *, independent: bool = True,
        cancelled: Callable[[], bool] = lambda: False, role: Role = "jury",
        verified_context: dict[str, str] | None = None,
    ) -> AssessmentResult:
        payload = payload_for(model, request, self.disclosure.max_output_tokens, role, verified_context)
        request_digest = fingerprint(payload)
        credential = self.credentials.get(model.provider)
        if not self.enabled or model not in self.registry.models or (
            request_digest not in self.disclosure.payload_schedule or credential is None
        ):
            return AssessmentResult(state=AssessmentState.NOT_AUTHORIZED)
        if cancelled():
            return AssessmentResult(state=AssessmentState.CANCELLED)
        # Reserve the serialized bytes plus framing as a deliberately conservative local planning ceiling.
        input_estimate = estimate_input(payload)
        if input_estimate > self.disclosure.max_input_tokens:
            return AssessmentResult(state=AssessmentState.BUDGET_EXHAUSTED)
        budget_tokens = input_estimate + self.disclosure.max_output_tokens
        self.ledger.initialize()
        cache_key = fingerprint({
            "model": model.model_dump(mode="json"), "request": payload, "scope": self.ledger.digest,
            "registry": self.registry.version,
        })
        if not independent and (cached := self.ledger.load(cache_key)) is not None:
            return AssessmentResult(state=AssessmentState.COMPLETED, assessment=cached, cached=True)

        for attempt in range(1, self.disclosure.max_attempts + 1):
            if cancelled():
                return AssessmentResult(state=AssessmentState.CANCELLED, attempts=attempt - 1)
            try:
                reservation = self.ledger.reserve(model, request_digest, budget_tokens, self.clock())
            except ReservationDenied as error:
                return AssessmentResult(state=error.state, attempts=attempt - 1, retry_after=error.retry_after)
            if cancelled():
                self.ledger.settle(reservation, AssessmentState.CANCELLED, None)
                return AssessmentResult(state=AssessmentState.CANCELLED, attempts=attempt)
            try:
                deadline = monotonic() + 15
                with self.client.stream(
                    "POST", model.endpoint, json=payload,
                    headers={"Authorization": f"Bearer {credential.get_secret_value()}"},
                    timeout=httpx.Timeout(12.0, connect=4.0),
                    follow_redirects=False,
                ) as response:
                    if response.status_code == 429:
                        delay = response.headers.get("Retry-After", "60")
                        wait = max(1, min(int(delay), 3600)) if delay.isascii() and delay.isdecimal() and len(delay) <= 8 else 60
                        self.ledger.settle(reservation, AssessmentState.QUOTA_WAIT, None, self.clock() + wait)
                        return AssessmentResult(state=AssessmentState.QUOTA_WAIT, attempts=attempt, retry_after=wait)
                    if response.status_code in (502, 503, 504) and attempt < self.disclosure.max_attempts:
                        self.ledger.settle(reservation, AssessmentState.PROVIDER_FAILED, None)
                        continue
                    response.raise_for_status()
                    chunks: list[bytes] = []
                    size = 0
                    for block in response.iter_bytes():
                        if cancelled():
                            self.ledger.settle(reservation, AssessmentState.CANCELLED, None)
                            return AssessmentResult(state=AssessmentState.CANCELLED, attempts=attempt)
                        if monotonic() > deadline:
                            raise httpx.ReadTimeout("Provider response exceeded the total read window.")
                        size += len(block)
                        if size > 131_072:
                            raise ValueError("Provider payload exceeds the bounded read limit.")
                        chunks.append(block)
                    parsed = json.loads(b"".join(chunks))
            except httpx.TimeoutException:
                self.ledger.settle(reservation, AssessmentState.TIMEOUT, None)
                return AssessmentResult(state=AssessmentState.TIMEOUT, attempts=attempt)
            except httpx.HTTPError:
                self.ledger.settle(reservation, AssessmentState.PROVIDER_FAILED, None)
                return AssessmentResult(state=AssessmentState.PROVIDER_FAILED, attempts=attempt)
            except ValueError:
                self.ledger.settle(reservation, AssessmentState.INVALID_RESPONSE, None)
                return AssessmentResult(state=AssessmentState.INVALID_RESPONSE, attempts=attempt)

            usage = None
            try:
                usage = Usage.model_validate(parsed["usage"])
                if usage.total_tokens != usage.prompt_tokens + usage.completion_tokens:
                    usage = None
                    raise ValueError("Usage total does not match its components.")
                if parsed["model"] != model.name:
                    raise ValueError("Unexpected response model.")
                if (
                    usage.total_tokens > reservation.tokens or usage.completion_tokens > self.disclosure.max_output_tokens
                    or usage.prompt_tokens > self.disclosure.max_input_tokens
                ):
                    raise ValueError("Provider usage exceeded its reservation.")
                selected = parsed["choices"][0]
                if selected["finish_reason"] != "stop":
                    raise ValueError("Provider output was not complete.")
                result = AssessmentBundle.model_validate_json(selected["message"]["content"])
                if sorted(item.alias for item in result.assessments) != sorted(item.alias for item in request.candidates):
                    raise ValueError("Provider returned a different candidate set.")
            except (KeyError, IndexError, TypeError, ValueError, ValidationError):
                self.ledger.settle(reservation, AssessmentState.INVALID_RESPONSE, usage)
                return AssessmentResult(state=AssessmentState.INVALID_RESPONSE, attempts=attempt, usage=usage)
            status = AssessmentState.CANCELLED if cancelled() else AssessmentState.COMPLETED
            self.ledger.settle(reservation, status, usage)
            if status is AssessmentState.CANCELLED:
                return AssessmentResult(state=status, attempts=attempt, usage=usage)
            if not independent:
                self.ledger.save(cache_key, result)
            return AssessmentResult(state=status, attempts=attempt, usage=usage, assessment=result)
        raise AssertionError("Bounded provider retries must terminate.")
