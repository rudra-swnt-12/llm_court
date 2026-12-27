"""Explicit disposable-PostgreSQL process interruption drill (no providers)."""

import os
from multiprocessing import get_context
from secrets import token_hex

from sqlalchemy import create_engine, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema, DropSchema

from app.db.base import Base
from app.investigations.checkpoints import LeaseLost, checkpoint_for
from app.investigations.contracts import InvestigationRequest, TrialAction
from app.investigations.models import InvestigationEvent
from app.investigations.service import (
    LEASE_SECONDS,
    acquire,
    complete,
    confirm,
    control_trial,
    prepare_completion,
    prepared_result,
    submit,
    verify_request,
)
from app.verification.record_demo import CRITERION, REVISIONS

REQUEST = InvestigationRequest(mode="AUDIT", criterion=CRITERION, candidates=(REVISIONS[0][1],))
FROM_REPLACEMENT = 1 + LEASE_SECONDS


def configured_engine(dsn: str, schema: str):
    return create_engine(dsn, connect_args={"options": f"-csearch_path={schema},public"})


def interrupt(dsn: str, schema: str, step: str, pipe) -> None:
    engine = configured_engine(dsn, schema)
    with Session(engine) as db:
        claim = acquire(db, 1)
    assert claim is not None
    pipe.send(claim)
    pipe.close()
    if step != "before-node":
        stage = checkpoint_for(lambda: Session(engine), claim, lambda: 1)
        stage("engineering-fixture", lambda: {"persisted": True})
    if step == "prepared":
        result = verify_request(REQUEST, claim.trial)
        with Session(engine) as db:
            assert prepare_completion(db, claim, 1, result)
    if step == "during-node":
        stage("incomplete-fixture", lambda: os._exit(19))
    os._exit(19)


def exercise(dsn: str, schema: str, step: str) -> None:
    engine = configured_engine(dsn, schema)
    with Session(engine) as db:
        key = f"recovery-{step}"
        case = submit(db, REQUEST, key)
        case_id = case.id
        assert submit(db, REQUEST, key).id == case_id
        confirm(db, case_id)
    context = get_context("spawn")
    parent, child = context.Pipe(duplex=False)
    process = context.Process(target=interrupt, args=(dsn, schema, step, child))
    process.start()
    child.close()
    try:
        assert parent.poll(20), "Worker did not acquire the case."
        original = parent.recv()
        process.join(timeout=20)
        assert process.exitcode == 19, "Fault did not occur at the requested boundary."
    finally:
        parent.close()
        if process.is_alive():
            process.terminate()
            process.join()

    with Session(engine) as db:
        assert acquire(db, 2) is None
        replacement = acquire(db, FROM_REPLACEMENT)
        assert replacement and replacement.trial == original.trial and replacement.epoch == original.epoch + 1
        assert not prepare_completion(db, original, FROM_REPLACEMENT, {})
        assert not complete(db, original, FROM_REPLACEMENT, {})

    try:
        checkpoint_for(lambda: Session(engine), original, lambda: FROM_REPLACEMENT)("stale", dict)
    except LeaseLost:
        pass
    else:
        raise AssertionError("Stale worker could checkpoint.")

    stage = checkpoint_for(lambda: Session(engine), replacement, lambda: FROM_REPLACEMENT)
    if step != "before-node":
        assert stage("engineering-fixture", lambda: {"persisted": False}) == {"persisted": True}
    if step == "during-node":
        assert stage("incomplete-fixture", lambda: {"resumed": True}) == {"resumed": True}
    with Session(engine) as db:
        result = prepared_result(db, replacement)
        assert (result is not None) == (step == "prepared")
        if step == "cancelled":
            assert control_trial(db, case_id, TrialAction.CANCEL)
            assert not complete(db, replacement, FROM_REPLACEMENT, {})
        else:
            assert complete(db, replacement, FROM_REPLACEMENT, result or verify_request(REQUEST, replacement.trial))
            assert not complete(db, replacement, FROM_REPLACEMENT, {})
        events = list(db.scalars(select(InvestigationEvent).where(InvestigationEvent.case_id == case_id)
                                 .order_by(InvestigationEvent.sequence)))
        assert [event.sequence for event in events] == list(range(1, len(events) + 1))
        kinds = [event.kind for event in events]
        assert kinds.count("trial.started") == 2
        assert kinds.count("trial.completed") == (step != "cancelled")
        assert kinds[-1] == ("trial.cancelled" if step == "cancelled" else "trial.completed")
    engine.dispose()
    print(f"PASS {step}: process interruption, replacement fence and retained event order")


def main() -> None:
    dsn = os.environ["COURT_DISPOSABLE_POSTGRES_DSN"]
    url = make_url(dsn)
    host = url.query.get("host", url.host)
    if url.get_backend_name() != "postgresql" or not isinstance(host, str) or (
        host not in ("127.0.0.1", "::1", "localhost") and not host.startswith("/")
    ):
        raise SystemExit("Use an explicitly disposable local PostgreSQL database.")
    schema = "court_recovery_" + token_hex(6)
    admin = create_engine(dsn)
    with admin.begin() as connection:
        connection.execute(CreateSchema(schema))
    try:
        engine = configured_engine(dsn, schema)
        Base.metadata.create_all(engine)
        engine.dispose()
        for step in ("before-node", "during-node", "prepared", "cancelled"):
            exercise(dsn, schema, step)
    finally:
        with admin.begin() as connection:
            connection.execute(DropSchema(schema, cascade=True))
        admin.dispose()


if __name__ == "__main__":
    main()
