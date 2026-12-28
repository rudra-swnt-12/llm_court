"""Exercise the protected tick, cross-process continuation and admission on disposable PostgreSQL."""

import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from time import time

from browser_auth_fixture import app
from fastapi.testclient import TestClient
from sqlalchemy import func, select, update

from app.accounts.auth import COOKIE
from app.accounts.models import AuthMinute
from app.core.config import settings
from app.db.session import SessionLocal
from app.investigations.models import (
    Investigation,
    InvestigationEvent,
    TrialNodeCheckpoint,
)
from app.verification.record_demo import CRITERION, REVISIONS

ORIGIN = "https://court.example"
CASES = "/api/v1/cases"
TICK = "/api/v1/internal/investigations/tick"
ORIGIN_HEADER = {"Origin": ORIGIN}
COMMAND = """from fastapi.testclient import TestClient
from app.core.config import settings
from browser_auth_fixture import app
with TestClient(app) as client:
    secret = settings.SERVERLESS_TICK_SECRET.get_secret_value()
    result = client.post('/api/v1/internal/investigations/tick', headers={'Authorization': 'Bearer ' + secret})
    assert result.status_code == 200, result.status_code
"""


def sign_in(browser: TestClient, name: str):
    response = browser.post(
        "/api/v1/account/login", headers=ORIGIN_HEADER,
        json={"email": f"{name}@example.test", "password": "local-browser-test"},
    )
    assert response.status_code == 204
    assert all(token in response.headers["Set-Cookie"].lower() for token in ("secure", "httponly", "samesite=strict"))


def draft(browser: TestClient, key: str) -> str:
    response = browser.post(
        CASES, headers={**ORIGIN_HEADER, "Idempotency-Key": key},
        json={"mode": "REPAIR", "criterion": CRITERION.model_dump(mode="json"), "candidates": [REVISIONS[0][1]]},
    )
    assert response.status_code == 202
    return response.json()["id"]


def confirm_case(case_id: str, session: str) -> int:
    with TestClient(app, base_url=ORIGIN, cookies={COOKIE: session}) as browser:
        return browser.post(f"{CASES}/{case_id}/criteria/confirm", headers=ORIGIN_HEADER).status_code


def invoke_scheduler():
    subprocess.run([sys.executable, "-c", COMMAND], check=True, timeout=45)


def main():
    from sqlalchemy.engine import make_url

    dsn = make_url(os.environ["DATABASE_URL"])
    assert dsn.host in {"127.0.0.1", "localhost"} and (dsn.database or "").startswith("llm_court_serverless")
    assert settings.SERVERLESS_EXECUTION
    assert settings.SERVERLESS_TICK_SECRET is not None
    assert not settings.ENABLE_ACCOUNT_LIVE_INFERENCE
    with TestClient(app, base_url=ORIGIN) as alice, TestClient(app, base_url=ORIGIN) as bob:
        assert alice.post(TICK).status_code == 401
        assert alice.post(TICK, headers={"Authorization": "Bearer wrong"}).status_code == 401
        sign_in(alice, "serverless-a")
        sign_in(bob, "serverless-b")
        session = alice.cookies[COOKIE]
        first, second = draft(alice, "first"), draft(alice, "second")
        other = draft(bob, "other")
        assert alice.post(f"{CASES}/{first}/criteria/confirm", headers={"Origin": "https://other.example"}).status_code == 403
        assert bob.get(f"{CASES}/{first}").status_code == 404
        with ThreadPoolExecutor(2) as executor:
            outcomes = list(executor.map(lambda identifier: confirm_case(identifier, session), (first, second)))
        assert sorted(outcomes) == [202, 409], outcomes
        active = first if outcomes[0] == 202 else second
        remaining = second if active == first else first
        assert confirm_case(other, bob.cookies[COOKIE]) == 202

    # Clients are closed for all execution. A new process handles each wake-up.
    invoke_scheduler()
    with SessionLocal() as db:
        row = db.get(Investigation, active)
        assert row is not None and row.state == "queued" and row.result is None
        first_checkpoint_count = db.scalar(select(func.count()).select_from(TrialNodeCheckpoint))
        assert first_checkpoint_count == 2
        # Simulate a process stopped after claiming its next slice.
        db.execute(update(Investigation).where(Investigation.id == active).values(
            state="running", lease_deadline=int(time()) - 1,
        ))
        db.commit()
    for _ in range(12):
        invoke_scheduler()
        with SessionLocal() as db:
            states = tuple(db.scalars(select(Investigation.state).where(Investigation.id.in_((active, other)))))
        if states == ("completed", "completed"):
            break
    assert states == ("completed", "completed"), states

    with TestClient(app, base_url=ORIGIN, cookies={COOKIE: session}) as returning:
        response = returning.get(f"{CASES}/{active}")
        assert response.status_code == 200
        result = response.json()["result"]
        assert [row["outcome"] for row in result["candidates"]] == ["GUILTY_REVISION_REQUIRED", "ACQUITTED"]
        assert returning.get(f"{CASES}/{active}/graph").status_code == 200
        assert returning.get(f"{CASES}/{active}/trial").status_code == 200
        assert confirm_case(remaining, session) == 202
        assert returning.post(f"{CASES}/{remaining}/control", headers=ORIGIN_HEADER, json={"action": "cancel"}).status_code == 202
        another = draft(returning, "daily-cap")
        assert confirm_case(another, session) == 429
        assert returning.delete("/api/v1/account/session", headers=ORIGIN_HEADER).status_code == 204
        assert returning.get(f"{CASES}/{active}", cookies={COOKIE: session}).status_code == 401

    with SessionLocal() as db:
        terminal_events = db.scalar(select(func.count()).select_from(InvestigationEvent).where(
            InvestigationEvent.case_id == active, InvestigationEvent.kind == "trial.completed",
        ))
        assert terminal_events == 1
        minute = int(time()) // 60
        from sqlalchemy.dialects.postgresql import insert

        db.execute(insert(AuthMinute).values(minute=minute, attempts=30).on_conflict_do_update(
            index_elements=[AuthMinute.minute], set_={"attempts": 30},
        ))
        db.commit()
    with TestClient(app, base_url=ORIGIN) as guest:
        overloaded = guest.post("/api/v1/account/login", headers=ORIGIN_HEADER,
                                json={"email": "extra@example.test", "password": "local-browser-test"})
        assert overloaded.status_code == 429
    print("PASS scheduler authentication, concurrent admission, isolated sessions, cross-process completion, "
          "expired lease recovery, original and repaired verdicts, daily cap, login throttle and revocation")


if __name__ == "__main__":
    main()
