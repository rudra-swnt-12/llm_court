import logging
from time import sleep, time

from sqlalchemy.exc import SQLAlchemyError

from app.db.session import SessionLocal
from app.investigations.advisory import LegacyAdvice
from app.investigations.calibration import previous_profiles
from app.investigations.contracts import request_from_snapshot
from app.investigations.service import (
    acquire,
    complete,
    prepare_completion,
    prepared_result,
    verify_request,
)
from app.investigations.trials import eligible_precedents

logger = logging.getLogger(__name__)


def run_once() -> bool:
    with SessionLocal() as db:
        claim = acquire(db, int(time()))
    if claim is None:
        return False

    try:
        with SessionLocal() as db:
            result = prepared_result(db, claim)
        if result is None:
            validated = request_from_snapshot(claim.request)
            advice = LegacyAdvice.model_validate(claim.request["legacy_advice"]) if "legacy_advice" in claim.request else None
            with SessionLocal() as db:
                precedents = eligible_precedents(db, claim.trial)
                profiles = previous_profiles(db) if validated.offline_deliberation else ()
            result = verify_request(validated, claim.trial, precedents, profiles, advice)
            with SessionLocal() as db:
                if not prepare_completion(db, claim, int(time()), result):
                    return True
    except SQLAlchemyError:
        raise
    except Exception:  # noqa: BLE001 - record failed work without exposing task payloads
        result = None

    with SessionLocal() as db:
        complete(db, claim, int(time()), result)
    return True


if __name__ == "__main__":
    while True:
        try:
            worked = run_once()
        except SQLAlchemyError:
            logger.warning("Worker storage unavailable. Retrying.")
            sleep(3)
        else:
            if not worked:
                sleep(1)
