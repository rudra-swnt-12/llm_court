from dataclasses import dataclass
from hashlib import sha256
from secrets import token_urlsafe
from threading import Lock
from time import time
from typing import Annotated, Literal
from urllib.parse import urlsplit
from uuid import UUID

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, SecretStr, StringConstraints
from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.accounts.models import LEGACY_OWNER, Account, AccountSession, AuthMinute
from app.core.auth import COOKIE as OWNER_COOKIE
from app.core.auth import (
    LOOPBACK_NAMES,
    SAFE_METHODS,
    Credentials,
    authorized_bearer,
    same_origin,
    valid_session,
)
from app.core.config import settings
from app.db.session import get_db

router = APIRouter(prefix="/account")
COOKIE = "llm_court_account"
SESSION_SECONDS = 28_800
Database = Annotated[Session, Depends(get_db)]
limit_lock = Lock()
attempts: dict[str, tuple[int, int]] = {}


@dataclass(frozen=True)
class Principal:
    id: str
    role: Literal["user", "administrator"]


class EmailLogin(BaseModel):
    email: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")]
    password: SecretStr


class ProfileSettings(BaseModel):
    username: Annotated[str, StringConstraints(pattern=r"^[a-z0-9_]{3,32}$")] | None = None
    display_name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)] | None = None


class Profile(ProfileSettings):
    role: Literal["user", "administrator"]


def session_digest(value: str) -> str:
    return sha256(value.encode()).hexdigest()


def browser_write(request: Request) -> bool:
    secure = request.url.scheme == "https"
    if not same_origin(request) or (not secure and request.url.hostname not in LOOPBACK_NAMES):
        raise HTTPException(403, "Use the same HTTPS origin for account writes.")
    return secure


def rate_limit(request: Request, db: Session) -> None:
    if settings.SERVERLESS_EXECUTION:
        minute = int(time()) // 60
        allowed = db.scalar(
            insert(AuthMinute).values(minute=minute, attempts=1).on_conflict_do_update(
                index_elements=[AuthMinute.minute],
                set_={"attempts": AuthMinute.attempts + 1},
                where=AuthMinute.attempts < 30,
            ).returning(AuthMinute.attempts)
        )
        db.execute(delete(AuthMinute).where(AuthMinute.minute < minute - 60))
        db.commit()
        if allowed is None:
            raise HTTPException(429, "Sign-in is temporarily busy. Try again in a minute.")
        return
    address = request.client.host if request.client else "unknown"
    now = int(time())
    with limit_lock:
        if len(attempts) >= 4096:
            for key, (deadline, _) in tuple(attempts.items()):
                if deadline <= now:
                    attempts.pop(key)
        deadline, count = attempts.get(address, (0, 0))
        if deadline <= now:
            deadline, count = now + 60, 0
        if count >= 10 or (address not in attempts and len(attempts) >= 4096):
            raise HTTPException(429, "Too many account attempts. Try again later.")
        attempts[address] = (deadline, count + 1)


def read_principal(request: Request, credentials: Credentials, db: Database) -> Principal | None:
    account_cookie = request.cookies.get(COOKIE)
    if account_cookie:
        stored = db.get(AccountSession, session_digest(account_cookie)) if len(account_cookie) <= 64 else None
        if stored is None or stored.expires_at <= int(time()):
            return None
        if request.method not in SAFE_METHODS:
            browser_write(request)
        return Principal(stored.account_id, "user")
    if settings.OWNER_TOKEN is not None:
        secret = settings.OWNER_TOKEN.get_secret_value().encode()
        if authorized_bearer(credentials, secret):
            return Principal(LEGACY_OWNER, "administrator")
        if valid_session(request.cookies.get(OWNER_COOKIE, ""), secret, int(time())):
            if request.method not in SAFE_METHODS:
                browser_write(request)
            return Principal(LEGACY_OWNER, "administrator")
    return None


def require_account(identity: Annotated[Principal | None, Depends(read_principal)]) -> Principal:
    if identity is None:
        raise HTTPException(401, "Account authentication required.")
    return identity


Identity = Annotated[Principal, Depends(require_account)]


def auth_settings() -> tuple[str, str]:
    if settings.SUPABASE_URL is None or settings.SUPABASE_PUBLISHABLE_KEY is None:
        raise HTTPException(503, "Account authentication has not been configured.")
    base = urlsplit(settings.SUPABASE_URL)
    if base.scheme != "https" or not base.hostname or base.username or base.password or base.path.rstrip("/") or base.query or base.fragment:
        raise HTTPException(503, "Account authentication has not been configured.")
    return settings.SUPABASE_URL.rstrip("/") + "/auth/v1", settings.SUPABASE_PUBLISHABLE_KEY.get_secret_value()


def supabase_account(email: str, password: str, *, register: bool) -> str | None:
    base, key = auth_settings()
    path = "/signup" if register else "/token?grant_type=password"
    try:
        with httpx.Client(timeout=8.0, trust_env=False, headers={"apikey": key}) as client:
            result = client.post(base + path, json={"email": email, "password": password})
            if result.status_code == 429:
                raise HTTPException(429, "Authentication service rate limit reached.")
            if result.status_code >= 500:
                raise HTTPException(503, "Authentication service unavailable.")
            if register:
                if result.status_code not in {200, 201, 400, 422}:
                    raise HTTPException(503, "Registration service unavailable.")
                return None
            if result.status_code != 200:
                raise HTTPException(401, "Email or password could not be verified.")
            token = result.json()["access_token"]
            if not isinstance(token, str) or not 0 < len(token) <= 8192:
                raise ValueError
            verified = client.get(base + "/user", headers={"Authorization": f"Bearer {token}"})
            if verified.status_code != 200:
                raise HTTPException(503, "Authentication identity could not be confirmed.")
            user = verified.json()
            account_id = str(UUID(user["id"]))
            if not user.get("email_confirmed_at") or user.get("role") != "authenticated" or account_id == LEGACY_OWNER:
                raise HTTPException(401, "A confirmed email account is required.")
            return account_id
    except (httpx.HTTPError, ValueError, TypeError, KeyError):
        raise HTTPException(503, "Authentication service unavailable.") from None


@router.post("/register", status_code=202)
def register(data: EmailLogin, request: Request, response: Response, db: Database) -> None:
    browser_write(request)
    if not settings.ENABLE_ACCOUNT_REGISTRATION:
        raise HTTPException(403, "Registration is currently closed.")
    password = data.password.get_secret_value()
    if not 12 <= len(password) <= 128:
        raise HTTPException(422, "Use a password between 12 and 128 characters.")
    rate_limit(request, db)
    supabase_account(data.email, password, register=True)
    response.headers["Cache-Control"] = "no-store"


@router.post("/login", status_code=204)
def login(data: EmailLogin, request: Request, db: Database) -> Response:
    secure = browser_write(request)
    if not 1 <= len(data.password.get_secret_value()) <= 128:
        raise HTTPException(401, "Email or password could not be verified.")
    rate_limit(request, db)
    account_id = supabase_account(data.email, data.password.get_secret_value(), register=False)
    if account_id is None:
        raise HTTPException(503, "Authentication identity could not be confirmed.")
    if db.get(Account, account_id) is None:
        try:
            with db.begin_nested():
                db.add(Account(id=account_id))
                db.flush()
        except IntegrityError:
            if db.get(Account, account_id) is None:
                raise
    existing = request.cookies.get(COOKIE, "")
    now = int(time())
    db.execute(delete(AccountSession).where(
        (AccountSession.expires_at <= now) | (AccountSession.digest == session_digest(existing)),
    ))
    raw = token_urlsafe(32)
    db.add(AccountSession(digest=session_digest(raw), account_id=account_id, expires_at=now + SESSION_SECONDS))
    db.commit()
    response = Response(status_code=204, headers={"Cache-Control": "no-store"})
    response.set_cookie(COOKIE, raw, max_age=SESSION_SECONDS, httponly=True, secure=secure,
                        samesite="strict", path=settings.API_V1_STR)
    response.delete_cookie(OWNER_COOKIE, path=settings.API_V1_STR)
    return response


@router.delete("/session", status_code=204)
def logout(request: Request, db: Database) -> Response:
    browser_write(request)
    if raw := request.cookies.get(COOKIE):
        db.execute(delete(AccountSession).where(AccountSession.digest == session_digest(raw)))
        db.commit()
    response = Response(status_code=204, headers={"Cache-Control": "no-store"})
    response.delete_cookie(COOKIE, path=settings.API_V1_STR)
    response.delete_cookie(OWNER_COOKIE, path=settings.API_V1_STR)
    return response


@router.get("")
def profile(identity: Identity, db: Database, response: Response) -> Profile:
    response.headers["Cache-Control"] = "no-store"
    account = db.get(Account, identity.id)
    return Profile(role=identity.role, username=account.username if account else None,
                   display_name=account.display_name if account else None)


@router.put("")
def update_profile(data: ProfileSettings, identity: Identity, db: Database, response: Response) -> Profile:
    account = db.get(Account, identity.id)
    if account is None:
        raise HTTPException(404, "Profile not found.")
    account.username, account.display_name = data.username, data.display_name
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Username is already in use.") from None
    return profile(identity, db, response)
