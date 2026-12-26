from hmac import compare_digest, digest
from secrets import token_urlsafe
from time import time
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings

owner_bearer = HTTPBearer(auto_error=False)
router = APIRouter()
COOKIE = "llm_court_owner"
SESSION_SECONDS = 1_800
SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}
LOOPBACK_NAMES = {"localhost", "127.0.0.1", "::1"}
Credentials = Annotated[HTTPAuthorizationCredentials | None, Depends(owner_bearer)]


def owner_secret() -> bytes:
    token = settings.OWNER_TOKEN
    if token is None:
        raise HTTPException(503, "Owner investigations are disabled.")
    return token.get_secret_value().encode("utf-8")


def authorized_bearer(credentials: HTTPAuthorizationCredentials | None, secret: bytes) -> bool:
    return credentials is not None and compare_digest(credentials.credentials.encode("utf-8"), secret)


def unauthorized() -> HTTPException:
    return HTTPException(401, "Owner authentication required.", headers={"WWW-Authenticate": "Bearer"})


def same_origin(request: Request) -> bool:
    return request.headers.get("origin") == f"{request.url.scheme}://{request.url.netloc}"


def signature(message: str, secret: bytes) -> str:
    return digest(secret, f"llm-court-owner-session/v1:{message}".encode(), "sha256").hex()


def valid_session(value: str, secret: bytes, now: int) -> bool:
    if len(value) > 160 or not value.isascii():
        return False
    try:
        expires, nonce, proof = value.split(".")
        deadline = int(expires)
    except ValueError:
        return False
    return now < deadline <= now + SESSION_SECONDS and compare_digest(signature(f"{expires}.{nonce}", secret), proof)


def require_owner(request: Request, credentials: Credentials):
    secret = owner_secret()
    if authorized_bearer(credentials, secret):
        return
    cookie = request.cookies.get(COOKIE, "")
    if not valid_session(cookie, secret, int(time())):
        raise unauthorized()
    if request.method not in SAFE_METHODS and not same_origin(request):
        raise HTTPException(403, "Owner session writes require the same browser origin.")


@router.post("/session", status_code=204)
def create_session(request: Request, credentials: Credentials) -> Response:
    secret = owner_secret()
    if not authorized_bearer(credentials, secret):
        raise unauthorized()
    if not same_origin(request):
        raise HTTPException(403, "Owner session setup requires the same browser origin.")
    secure = request.url.scheme == "https"
    if not secure and request.url.hostname not in LOOPBACK_NAMES:
        raise HTTPException(403, "Owner sessions require HTTPS outside local development.")
    message = f"{int(time()) + SESSION_SECONDS}.{token_urlsafe(18)}"
    response = Response(status_code=204, headers={"Cache-Control": "no-store"})
    response.set_cookie(
        COOKIE, f"{message}.{signature(message, secret)}", max_age=SESSION_SECONDS,
        httponly=True, secure=secure, samesite="strict", path=settings.API_V1_STR,
    )
    return response


@router.delete("/session", status_code=204)
def clear_session(request: Request) -> Response:
    if not same_origin(request):
        raise HTTPException(403, "Owner session sign-out requires the same browser origin.")
    response = Response(status_code=204, headers={"Cache-Control": "no-store"})
    response.delete_cookie(COOKIE, path=settings.API_V1_STR)
    return response
