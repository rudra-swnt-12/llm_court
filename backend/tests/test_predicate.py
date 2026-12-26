from app.court.verdict import Outcome
from app.verification.predicate import verify_predicate
from app.verification.record_demo import CRITERION


def test_extended_pure_predicate_is_verified_without_running_source():
    pure = "def eligible(n):\n    return n >= 0 and not (n + 1 > 19)\n"
    report = verify_predicate(pure, "REV-001", CRITERION)
    assert report.outcome is Outcome.ACQUITTED
    assert report.evidence[-1].tool == "python-ast-predicate/v1"
    assert verify_predicate(pure.replace("19", "18"), "REV-002", CRITERION).outcome is Outcome.REVISION_REQUIRED
    unsupported = "def eligible(n):\n    return helper(n) and n <= 18\n"
    assert verify_predicate(unsupported, "REV-003", CRITERION).outcome is Outcome.INCONCLUSIVE
