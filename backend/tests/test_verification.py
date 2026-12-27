import json
from pathlib import Path

import pytest

from app.court.verdict import Gate, GateStatus, Outcome, adjudicate
from app.verification.boundary import propose_boundary_repair, verify_boundary
from app.verification.record_demo import CRITERION, REVISIONS, build_recording


def test_verified_blocking_violation_prevents_acquittal():
    revision, source = REVISIONS[0]
    report = verify_boundary(source, revision, CRITERION)
    assert report.outcome is Outcome.REVISION_REQUIRED
    assert report.evidence[-1].source_line == 2
    assert [
        (item.input, item.expected, item.observed)
        for item in report.evidence[-1].observations
        if item.expected != item.observed
    ] == [(18, True, False)]
    assert adjudicate(report.gates, infrastructure_failed=True) is Outcome.REVISION_REQUIRED


def test_fresh_revision_uses_independent_evidence():
    old_revision, old_source = REVISIONS[0]
    new_revision, new_source = REVISIONS[1]
    before = verify_boundary(old_source, old_revision, CRITERION)
    after = verify_boundary(new_source, new_revision, CRITERION)
    assert after.outcome is Outcome.ACQUITTED
    assert before.content_hash != after.content_hash
    assert {item.id for item in before.evidence}.isdisjoint(item.id for item in after.evidence)
    assert all(item.content_hash == after.content_hash for item in after.evidence)


def test_missing_mandatory_evidence_cannot_count_as_success():
    unsupported = verify_boundary("def eligible(age):\n    return bool(age)\n", "REV-001", CRITERION)
    assert unsupported.outcome is Outcome.INCONCLUSIVE
    assert adjudicate(()) is Outcome.INCONCLUSIVE
    assert adjudicate((Gate(id="a", label="A", status=GateStatus.PASS),)) is Outcome.INCONCLUSIVE


def test_replay_matches_current_verifier():
    fixture = Path(__file__).resolve().parents[2] / "frontend/src/boundary-replay.json"
    record = build_recording()
    assert json.loads(fixture.read_text()) == record
    assert record["synthetic"] is True
    assert len(record["events"]) == 8


@pytest.mark.parametrize("newline", ["\n", "\r\n", "\r"])
def test_boundary_repair_preserves_python_source_line_endings(newline):
    original = newline.join(("# café", "def eligible(age):", "    return age < 18", ""))
    before = verify_boundary(original, "REV-001", CRITERION)
    corrected = propose_boundary_repair(original, CRITERION, before)
    assert corrected == original.replace("age < 18", "age <= 18")
    assert verify_boundary(corrected, "REV-002", CRITERION).outcome is Outcome.ACQUITTED
