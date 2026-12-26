from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import settings
from app.main import app


def test_owner_session_uses_http_only_cookie_and_checks_write_origin(monkeypatch):
    monkeypatch.setattr(settings, "OWNER_TOKEN", SecretStr("offline-owner"))
    with TestClient(app, base_url="http://localhost") as client:
        bearer = {"Authorization": "Bearer offline-owner"}
        assert client.post("/api/v1/session", headers={**bearer, "Origin": "https://elsewhere.invalid"}).status_code == 403
        session = client.post("/api/v1/session", headers={**bearer, "Origin": "http://localhost"})
        assert session.status_code == 204
        header = session.headers["set-cookie"]
        assert "HttpOnly" in header and "SameSite=strict" in header and "offline-owner" not in header
        result = client.post("/api/v1/repositories/inspect")
        assert result.status_code == 403
        result = client.post("/api/v1/repositories/inspect", headers={"Origin": "http://localhost"})
        assert result.status_code == 422
        assert client.delete("/api/v1/session", headers={"Origin": "http://localhost"}).status_code == 204
        assert client.post("/api/v1/repositories/inspect", headers={"Origin": "http://localhost"}).status_code == 401
        assert client.post("/api/v1/session", headers={**bearer, "Origin": "http://localhost"}).status_code == 204
        monkeypatch.setattr(settings, "OWNER_TOKEN", SecretStr("rotated"))
        assert client.post("/api/v1/repositories/inspect", headers={"Origin": "http://localhost"}).status_code == 401
