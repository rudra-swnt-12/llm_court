from app.verification.record_demo import CRITERION, REVISIONS
from app.verification.symbolic import prove_boundary


def test_closed_form_certificate_reports_a_real_witness():
    certificate = prove_boundary(REVISIONS[0][1], CRITERION)
    assert certificate.status == "REFUTED"
    assert certificate.counterexample == 18
    assert prove_boundary(REVISIONS[1][1], CRITERION).status == "PROVED"
    assert prove_boundary("def eligible(age):\n    return bool(age)\n", CRITERION).status == "UNSUPPORTED"
