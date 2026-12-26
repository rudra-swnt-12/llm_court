"""Account-owned credentials and opt-in, non-inference Groq validation."""

from time import time
from typing import Literal
from uuid import uuid4

import httpx
from cryptography.fernet import Fernet, InvalidToken
from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy import func, select, update

from app.accounts.auth import Database, Identity
from app.accounts.models import Account
from app.accounts.provider_models import ProviderCheck, ProviderSetting
from app.core.config import settings
from app.services.remote_gateway import pilot_registry
from app.services.remote_models import InferenceAttempt, InferenceBudget

router = APIRouter(prefix="/account/providers/groq")
GROQ_MODELS_URL = "https://api.groq.com/openai/v1/models"
DAY = 86_400
METADATA_CALL_LIMIT = 3


class ProviderInput(BaseModel):
    api_key: SecretStr
    model: str = Field(max_length=120)
    request_budget: int = Field(default=0, ge=0, le=24)
    token_budget: int = Field(default=0, ge=0, le=47_616)


class ProviderState(BaseModel):
    configured: bool
    model: str | None = None
    available_models: tuple[str, ...]
    request_budget: int = 0
    token_budget: int = 0
    inference_calls: int = 0
    inference_tokens: int = 0
    metadata_checks_today: int = 0
    last_validation: str | None = None
    metadata_validation_enabled: bool


class ValidationConsent(BaseModel):
    confirm: Literal[True]


def models() -> tuple[str, ...]:
    return tuple(model.name for model in pilot_registry().models if model.provider == "groq")


def cipher() -> Fernet:
    value = settings.BYOK_ENCRYPTION_KEY
    try:
        if value is not None:
            return Fernet(value.get_secret_value().encode("ascii"))
    except (ValueError, UnicodeError):
        pass
    raise HTTPException(503, "Provider credential storage is unavailable.")


def stored_credential(setting: ProviderSetting) -> SecretStr:
    if setting.encrypted_key is None:
        raise HTTPException(409, "Add a provider credential before using it.")
    try:
        owner, secret = cipher().decrypt(setting.encrypted_key.encode()).decode().split(":", 1)
        if owner != setting.account_id:
            raise ValueError
        return SecretStr(secret)
    except (InvalidToken, UnicodeError, ValueError):
        raise HTTPException(503, "Provider credential must be replaced.") from None


def metadata_status(secret: str, model: str) -> str:
    try:
        with httpx.Client(timeout=8, trust_env=False, follow_redirects=False) as client:
            response = client.get(GROQ_MODELS_URL, headers={"Authorization": f"Bearer {secret}"})
            if response.status_code == 429:
                return "QUOTA_WAIT"
            if response.status_code in {401, 403}:
                return "DENIED"
            if response.status_code == 404:
                return "MODEL_UNAVAILABLE"
            if response.status_code == 200:
                entries = response.json().get("data")
                if isinstance(entries, list):
                    return "VALIDATED" if any(
                        isinstance(item, dict) and item.get("id") == model for item in entries
                    ) else "MODEL_UNAVAILABLE"
    except (httpx.HTTPError, ValueError, AttributeError):
        pass
    return "PROVIDER_UNAVAILABLE"


@router.get("")
def get_settings(identity: Identity, db: Database, response: Response) -> ProviderState:
    response.headers["Cache-Control"] = "no-store"
    current = db.get(ProviderSetting, identity.id)
    today = int(time()) // DAY * DAY
    checks = db.scalar(select(func.count()).select_from(ProviderCheck).where(
        ProviderCheck.account_id == identity.id, ProviderCheck.started_at >= today,
    )) or 0
    calls, tokens = db.execute(select(
        func.count(), func.coalesce(func.sum(func.coalesce(InferenceAttempt.used_tokens, InferenceAttempt.reserved_tokens)), 0),
    ).join(InferenceBudget, InferenceBudget.id == InferenceAttempt.budget_id).where(
        InferenceBudget.owner_id == identity.id, InferenceAttempt.started_at >= today,
    )).one()
    return ProviderState(
        inference_calls=calls, inference_tokens=tokens,
        configured=bool(current and current.encrypted_key), available_models=models(),
        model=current.model if current and current.encrypted_key else None,
        request_budget=current.request_budget if current and current.encrypted_key else 0,
        token_budget=current.token_budget if current and current.encrypted_key else 0,
        metadata_checks_today=checks, last_validation=current.last_validation if current else None,
        metadata_validation_enabled=settings.ENABLE_BYOK_METADATA_CHECKS,
    )


@router.put("")
def save_settings(data: ProviderInput, identity: Identity, db: Database, response: Response) -> ProviderState:
    secret = data.api_key.get_secret_value()
    if not secret.startswith("gsk_") or not 24 <= len(secret) <= 256 or not secret.isascii() or not secret.isprintable() or any(ch.isspace() for ch in secret):
        raise HTTPException(422, "Enter a Groq API key.")
    if data.model not in models():
        raise HTTPException(422, "Select a configured Groq model.")
    encrypted = cipher().encrypt(f"{identity.id}:{secret}".encode()).decode()
    if db.scalar(select(Account).where(Account.id == identity.id).with_for_update()) is None:
        raise HTTPException(404, "Account not found.")
    current = db.get(ProviderSetting, identity.id)
    if current is None:
        current = ProviderSetting(account_id=identity.id)
        db.add(current)
    current.encrypted_key, current.key_version = encrypted, str(uuid4())
    current.model, current.last_validation = data.model, None
    current.request_budget, current.token_budget = data.request_budget, data.token_budget
    db.commit()
    return get_settings(identity, db, response)


@router.delete("", status_code=204)
def remove_settings(identity: Identity, db: Database) -> Response:
    db.execute(update(ProviderSetting).where(ProviderSetting.account_id == identity.id).values(
        encrypted_key=None, key_version=str(uuid4()), last_validation=None, request_budget=0, token_budget=0,
    ))
    db.commit()
    return Response(status_code=204, headers={"Cache-Control": "no-store"})


@router.post("/validate")
def validate_settings(consent: ValidationConsent, identity: Identity, db: Database, response: Response) -> ProviderState:
    if not settings.ENABLE_BYOK_METADATA_CHECKS:
        raise HTTPException(403, "External provider credential checks are disabled.")
    current = db.scalar(select(ProviderSetting).where(ProviderSetting.account_id == identity.id).with_for_update())
    if current is None or current.encrypted_key is None:
        raise HTTPException(409, "Add a provider credential before validating it.")
    now = int(time())
    today = now // DAY * DAY
    attempts, latest = db.execute(select(func.count(), func.max(ProviderCheck.started_at)).where(
        ProviderCheck.account_id == identity.id, ProviderCheck.started_at >= min(today, now - 60),
    )).one()
    if attempts >= METADATA_CALL_LIMIT or (latest is not None and latest > now - 60):
        raise HTTPException(429, "Provider credential check limit reached.")
    secret = stored_credential(current)
    check_id, model, version = str(uuid4()), current.model, current.key_version
    db.add(ProviderCheck(id=check_id, account_id=identity.id, started_at=now, model=model, state="STARTED"))
    db.commit()
    outcome = metadata_status(secret.get_secret_value(), model)
    db.execute(update(ProviderCheck).where(ProviderCheck.id == check_id).values(state=outcome))
    db.execute(update(ProviderSetting).where(
        ProviderSetting.account_id == identity.id, ProviderSetting.key_version == version,
    ).values(last_validation=outcome))
    db.commit()
    return get_settings(identity, db, response)
