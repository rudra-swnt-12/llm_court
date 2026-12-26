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


def test_bounded_control_flow_chained_comparison_and_conditional():
    program = """def eligible(age):
    if -50 <= age <= 18:
        return True
    return False if age > 18 else True
"""
    assert verify_predicate(program, "REV-010", CRITERION).outcome is Outcome.ACQUITTED
    unsupported = "def eligible(age):\n    for v in []:\n        return False\n    return True"
    assert verify_predicate(unsupported, "REV-011", CRITERION).outcome is Outcome.INCONCLUSIVE


def test_membership_is_bounded_to_static_integer_collections():
    membership = "def eligible(n):\n    return n in (16, 17, 18)"
    assert verify_predicate(membership, "REV-012", CRITERION, allow_membership=True).outcome is Outcome.ACQUITTED
    assert verify_predicate(membership.replace("(16, 17, 18)", "[16, 17]"), "REV-013",
                            CRITERION, allow_membership=True).outcome is Outcome.REVISION_REQUIRED
    assert verify_predicate(membership.replace("17", "helper()"), "REV-014", CRITERION, allow_membership=True).outcome is Outcome.INCONCLUSIVE
    nonmembership = "def eligible(n):\n    return n not in [19, 20]"
    assert verify_predicate(nonmembership, "REV-015", CRITERION, allow_membership=True).outcome is Outcome.ACQUITTED
    assert verify_predicate(membership, "REV-016", CRITERION).outcome is Outcome.INCONCLUSIVE


def test_static_match_literal_branches_and_default_are_verified_by_v3_only():
    from app.verification.predicate import verify_profile

    program = """def eligible(n):
    match n:
        case 16 | 17 | 18:
            return True
        case _:
            return False
"""
    report = verify_profile(program, "REV-017", CRITERION, "predicate_literal_match")
    assert report.outcome is Outcome.ACQUITTED and report.evidence[-1].tool == "python-ast-predicate/v3"
    assert verify_profile(program, "REV-017", CRITERION, "predicate_membership").outcome is Outcome.INCONCLUSIVE
    revised = program.replace("16 | 17 | 18", "16 | 17")
    assert verify_profile(revised, "REV-018", CRITERION, "predicate_literal_match").outcome is Outcome.REVISION_REQUIRED
    guarded = program.replace("case _:", "case _ if helper(n):")
    assert verify_profile(guarded, "REV-019", CRITERION, "predicate_literal_match").outcome is Outcome.INCONCLUSIVE
