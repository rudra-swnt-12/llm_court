"""Explicit local browser fixture. Never use as an application entry point."""

import json
from uuid import NAMESPACE_URL, uuid5

import httpx
from cryptography.fernet import Fernet
from pydantic import SecretStr

from app.accounts import auth
from app.core.config import settings
from app.main import app as court_app

settings.SUPABASE_URL = "https://browser-fixture.invalid"
settings.SUPABASE_PUBLISHABLE_KEY = SecretStr("browser-fixture")
settings.ENABLE_ACCOUNT_REGISTRATION = False
settings.ENABLE_LEGACY_REMOTE_INFERENCE = False
settings.ENABLE_ACCOUNT_LIVE_INFERENCE = False
settings.ENABLE_BYOK_METADATA_CHECKS = False
settings.BYOK_ENCRYPTION_KEY = SecretStr(Fernet.generate_key().decode())


def fixture_response(request: httpx.Request) -> httpx.Response:
    if request.url.host != "browser-fixture.invalid":
        return httpx.Response(404)
    if request.url.path.endswith("/token"):
        body = json.loads(request.content)
        email = body.get("email", "")
        if not email.endswith("@example.test") or body.get("password") != "local-browser-test":
            return httpx.Response(400)
        return httpx.Response(200, json={"access_token": str(uuid5(NAMESPACE_URL, email))})
    if request.url.path.endswith("/user"):
        return httpx.Response(200, json={
            "id": request.headers["Authorization"].removeprefix("Bearer "),
            "role": "authenticated",
            "email_confirmed_at": "2026-01-01",
        })
    return httpx.Response(404)


def mocked_client(**kwargs) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(fixture_response), **kwargs)


class MockAuthHTTP:
    Client = staticmethod(mocked_client)
    HTTPError = httpx.HTTPError


auth.httpx = MockAuthHTTP  # type: ignore[assignment]
app = court_app
