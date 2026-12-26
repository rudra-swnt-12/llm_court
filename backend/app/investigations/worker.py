import logging
from time import sleep, time

from sqlalchemy.exc import SQLAlchemyError

from app.db.session import SessionLocal
from app.investigations.contracts import InvestigationRequest
from app.investigations.service import acquire, complete, verify_request

logger = logging.getLogger(__name__)


def run_once() -> bool:
    with SessionLocal() as db:
        claim = acquire(db, int(time()))
    if claim is None:
        return False

    try:
        request = {key: value for key, value in claim.request.items() if key != "appeal"}
        result = verify_request(InvestigationRequest.model_validate(request), claim.trial)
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
