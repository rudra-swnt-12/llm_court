"""Node updates are appended only while the current worker owns the case lease."""

from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.investigations.contracts import State
from app.investigations.models import Investigation, TrialNodeCheckpoint
from app.investigations.service import LEASE_SECONDS, Claim, add_event
from app.investigations.slicing import SliceBudget

PIPELINE_VERSION = "owner-langgraph/v1"


class LeaseLost(RuntimeError):
    pass


def owned_case(db: Session, claim: Claim, now: int) -> Investigation:
    case = db.scalar(select(Investigation).where(
        Investigation.id == claim.case_id, Investigation.state == State.RUNNING,
        Investigation.claim_epoch == claim.epoch, Investigation.lease_deadline > now,
    ).with_for_update())
    if case is None:
        db.rollback()
        raise LeaseLost("The case lease has expired or changed owners.")
    return case


def checkpoint_for(
    factory: Callable[[], Session], claim: Claim, clock: Callable[[], int], budget: SliceBudget | None = None,
) -> Callable[[str, Callable[[], dict]], dict]:
    def run_stage(node: str, run: Callable[[], dict]) -> dict:
        with factory() as db:
            case = owned_case(db, claim, clock())
            previous = db.get(TrialNodeCheckpoint, (claim.trial.id, node))
            if previous is not None:
                if previous.pipeline_version != PIPELINE_VERSION:
                    raise ValueError("The saved checkpoint uses an incompatible pipeline version.")
                payload = previous.result
                case.lease_deadline = clock() + LEASE_SECONDS
                db.commit()
                return payload
            if budget is not None:
                budget.start_node()
            case.lease_deadline = clock() + LEASE_SECONDS
            db.commit()
        payload = run()
        with factory() as db:
            now = clock()
            case = owned_case(db, claim, now)
            db.add(TrialNodeCheckpoint(
                trial_id=claim.trial.id, node=node, pipeline_version=PIPELINE_VERSION, result=payload,
            ))
            case.sequence += 1
            case.lease_deadline = now + LEASE_SECONDS
            # The payload remains private until the sealed trial is published.
            add_event(db, case, "trial.node.completed", f"Saved the {node} stage checkpoint.")
            db.commit()
        return payload
    return run_stage
