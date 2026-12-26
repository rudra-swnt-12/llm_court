"""Record deterministic evidence for the curated, synthetic replay fixture."""

import json
from pathlib import Path

from app.court.provenance import derive_provenance
from app.investigations.events import TrialEvent
from app.verification.boundary import BoundaryCriterion, verify_boundary

CRITERION = BoundaryCriterion(function="eligible", first_input=16, last_input=20, inclusive_upper=18)
REVISIONS = (
    ("REV-001", "def eligible(age):\n    return age < 18\n"),
    ("REV-002", "def eligible(age):\n    return age <= 18\n"),
)


def build_recording() -> dict:
    revisions = []
    for index, (revision, source) in enumerate(REVISIONS):
        report = verify_boundary(source, revision, CRITERION)
        revisions.append({
            "source": source,
            **report.model_dump(mode="json"),
            "provenance": derive_provenance(report, synthetic_jury=index == 0),
        })
    entries = [
        ("case.opened", "Requirement entered", "Eligibility includes age 18."),
        ("candidate.recorded", "Defense submitted a candidate", "The comparison uses a strict upper bound."),
        ("deliberation.recorded", "Simulated jury assessments recorded", "All three simulated jurors supported the first draft."),
        ("evidence.recorded", "Boundary mismatch confirmed", "The verifier checked each declared input from 16 through 20."),
        ("verdict.recorded", "Revision required", "The mandatory boundary criterion failed."),
        ("candidate.revised", "Corrected candidate recorded", "The revision uses an inclusive upper bound."),
        ("evidence.recorded", "Required checks passed for the revision", "Fresh evidence covers the same declared inputs."),
        ("verdict.recorded", "Revised candidate acquitted within scope", "The new revision passed both recorded gates."),
    ]
    return {
        "schema_version": 1,
        "case_id": "DEMO-001",
        "synthetic": True,
        "title": "The missing boundary",
        "criterion": CRITERION.model_dump(mode="json"),
        "revisions": revisions,
        "events": [
            TrialEvent(
                event_id=f"DEMO-001:{sequence}", sequence=sequence, case_id="DEMO-001", type=kind,
                summary=summary, detail=detail, revision_id="REV-001" if sequence < 6 else "REV-002",
                synthetic=True,
            ).model_dump(mode="json", exclude_none=True)
            for sequence, (kind, summary, detail) in enumerate(entries, start=1)
        ],
    }


if __name__ == "__main__":
    output = Path(__file__).resolve().parents[3] / "frontend" / "src" / "boundary-replay.json"
    output.write_text(json.dumps(build_recording(), indent=2) + "\n", encoding="utf-8")
