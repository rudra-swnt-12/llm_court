"""Reproducible offline paired experiment. This runner cannot contact providers."""

import argparse
import json
from pathlib import Path
from subprocess import run

from pydantic import BaseModel, ConfigDict

from app.court.deliberation import MODELS, SimulatedJuror
from app.court.reliability import ReliabilitySnapshot, snapshot
from app.court.verdict import Outcome
from app.investigations.contracts import InvestigationRequest, Mode
from app.investigations.ledger import CriterionVersion, TrialEnvelope, fingerprint
from app.investigations.service import verify_request
from app.services.gateway import (
    BlindCandidate,
    BlindRequest,
    Decision,
    Gateway,
    TrialBudget,
)
from app.verification.boundary import BoundaryCriterion, verify_boundary

PROTOCOL = Path(__file__).with_name("protocols") / "boundary-v1.json"


class ExampleInput(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: str
    source: str
    upper: int


class LabelledExample(ExampleInput):
    expected: Outcome


class RunObservation(BaseModel):
    model_config = ConfigDict(frozen=True)
    outcome: Outcome
    recommendation: Decision | None = None
    calls: int = 0
    pairs: int = 0


def criterion_for(example: ExampleInput) -> BoundaryCriterion:
    return BoundaryCriterion(function="eligible", first_input=16, last_input=20, inclusive_upper=example.upper)


def exercise(
    example: ExampleInput, arm: str, profiles: tuple[ReliabilitySnapshot, ...],
) -> RunObservation:
    criterion = criterion_for(example)
    if arm == "bounded_reference":
        return RunObservation(outcome=verify_boundary(example.source, "REV-001", criterion).outcome)
    if arm == "synthetic_single_assessor":
        gateway = Gateway(TrialBudget(1, 100_000), purpose="experiment-single")
        reply = gateway.assess(SimulatedJuror(MODELS[0]), BlindRequest(
            criterion=criterion.model_dump(mode="json"),
            candidates=(BlindCandidate(alias="C1", source=example.source),), presentation="neutral",
        ))
        recommendation = reply.assessments[0].decision
        outcome = {
            Decision.SUPPORT: Outcome.ACQUITTED, Decision.OBJECT: Outcome.REVISION_REQUIRED,
            Decision.ABSTAIN: Outcome.INCONCLUSIVE,
        }[recommendation]
        # This is a simulated research baseline, not an authoritative production verdict.
        return RunObservation(outcome=outcome, recommendation=recommendation, calls=gateway.budget.calls)

    request = InvestigationRequest(
        mode=Mode.AUDIT, criterion=criterion, candidates=(example.source,), offline_deliberation=True,
    )
    trial = TrialEnvelope(
        id=example.id, case_id=example.id, mode=Mode.AUDIT,
        criterion=CriterionVersion.confirmed(criterion, 1, None),
    )
    result = verify_request(
        request, trial, profiles=profiles if arm != "without_calibration" else (),
        counterfactuals=arm != "without_counterfactual", assessment_purpose=f"experiment-{arm}",
    )
    report = result["candidates"][0]
    deliberation = result["deliberation"]
    score = deliberation["metrics"]["weighted_advisory_scores"][report["revision_id"]]
    recommendation = Decision.SUPPORT if score > 0 else Decision.OBJECT if score < 0 else Decision.ABSTAIN
    return RunObservation(
        outcome=report["outcome"], recommendation=recommendation, calls=deliberation["usage"]["completed_calls"],
        pairs=deliberation["metrics"]["pairs"],
    )


def read_protocol() -> dict:
    protocol = json.loads(PROTOCOL.read_text())
    data = [LabelledExample.model_validate(item) for split in protocol["splits"].values() for item in split]
    if len({item.id for item in data}) != len(data) or len({(item.source, item.upper) for item in data}) != len(data):
        raise ValueError("Frozen dataset splits overlap.")
    return protocol


def calibrate(protocol: dict) -> tuple[ReliabilitySnapshot, ...]:
    outcomes = {Outcome.ACQUITTED: Decision.SUPPORT, Outcome.REVISION_REQUIRED: Decision.OBJECT}
    profiles = []
    for model in MODELS:
        provider = SimulatedJuror(model)
        labels = []
        for item in protocol["splits"]["calibration"]:
            example = LabelledExample.model_validate(item)
            if example.expected not in outcomes:
                continue
            blind = BlindRequest(
                criterion=criterion_for(example).model_dump(mode="json"),
                candidates=(BlindCandidate(alias="C1", source=example.source),), presentation="neutral",
            )
            decision = Gateway(TrialBudget(1, 100_000), purpose="experiment-calibration").assess(
                provider, blind,
            ).assessments[0].decision
            if decision is not Decision.ABSTAIN:
                labels.append(decision is outcomes[example.expected])
        profiles.append(snapshot(model, tuple(labels)))
    return tuple(profiles)


def evaluate(split: str) -> dict:
    protocol = read_protocol()
    profiles = calibrate(protocol)
    report: dict = {}
    for arm in protocol["arms"]:
        rows = []
        for item in protocol["splits"][split]:
            example = LabelledExample.model_validate(item)
            unlabelled = ExampleInput(id=example.id, source=example.source, upper=example.upper)
            observation = exercise(unlabelled, arm, profiles)
            rows.append({
                "case": example.id, "expected": example.expected, **observation.model_dump(mode="json"),
                "matched": observation.outcome is example.expected,
            })
        report[arm] = {
            "matching": sum(row["matched"] for row in rows), "denominator": len(rows),
            "false_acceptance": sum(
                row["outcome"] == Outcome.ACQUITTED and row["expected"] != Outcome.ACQUITTED for row in rows
            ),
            "abstentions": sum(row["outcome"] == Outcome.INCONCLUSIVE for row in rows),
            "synthetic_calls": sum(row["calls"] for row in rows), "rows": rows,
        }
    return {
        "manifest": {
            "protocol_id": protocol["id"], "protocol_digest": fingerprint(protocol),
            "split": split, "regime": protocol["regime"], "synthetic": True,
            "prompt_version": "boundary-jury/v1", "ontology_version": "court-ontology/v1",
            "rule_version": "boundary-rules/v1", "verifier_version": "python-ast-boundary/v1",
            "seed_derivation": "deterministic trial-id fingerprint",
            "model_configuration": [model.model_dump(mode="json") for model in MODELS],
            "repository_commit": run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
            .stdout.strip(),
            "live_calls": 0, "limits": protocol["rules"],
            "interpretation": "Development evidence for software behavior only. Tiny synthetic fixture splits.",
        },
        "calibration_source": "calibration",
        "calibration_profiles": [profile.model_dump(mode="json") for profile in profiles],
        "arms": report,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("development", "calibration", "held_out"), default="development")
    args = parser.parse_args()
    print(json.dumps(evaluate(args.split), indent=2))
