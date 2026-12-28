"""Reproducible offline paired experiment. This runner cannot contact providers."""

import argparse
import json
from pathlib import Path
from shutil import which
from subprocess import run
from time import perf_counter_ns

from pydantic import BaseModel, ConfigDict

from app.court.deliberation import MODELS, SimulatedJuror, wilson
from app.court.lex import Precedent
from app.court.reliability import ReliabilitySnapshot, snapshot
from app.court.verdict import GateStatus, Outcome
from app.investigations.agent_graph import GraphInputs, ResearchAblation, run_graph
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
from app.verification.predicate import verify_predicate

PROTOCOL = Path(__file__).with_name("protocols")

ADVISORY_LABELS = {Outcome.ACQUITTED: Decision.SUPPORT, Outcome.REVISION_REQUIRED: Decision.OBJECT}


ABLATIONS: dict[str, ResearchAblation] = {
    "without_lex_policy": "lex_policy",
    "without_defeasible": "defeasible",
    "without_argumentation": "argumentation",
    "without_symbolic": "symbolic",
}


class ExampleInput(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: str
    source: str
    upper: int


class LabelledExample(ExampleInput):
    expected: Outcome
    repairable: bool = False


class RunObservation(BaseModel):
    model_config = ConfigDict(frozen=True)
    outcome: Outcome
    recommendation: Decision | None = None
    calls: int = 0
    pairs: int = 0
    flips: int = 0
    noise: int = 0
    retrieved: int = 0
    grounded: int = 0
    proof_steps: int = 0
    certificates: int = 0


def criterion_for(example: ExampleInput) -> BoundaryCriterion:
    return BoundaryCriterion(function="eligible", first_input=16, last_input=20, inclusive_upper=example.upper)


def exercise(
    example: ExampleInput, arm: str, profiles: tuple[ReliabilitySnapshot, ...],
    *, extended: bool = True, precedents: tuple[Precedent, ...] = (),
) -> RunObservation:
    criterion = criterion_for(example)
    if arm == "bounded_reference":
        return RunObservation(outcome=verify_boundary(example.source, "REV-001", criterion).outcome)
    if arm == "extended_verifier":
        return RunObservation(outcome=verify_predicate(example.source, "REV-001", criterion).outcome)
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
        mode=Mode.AUDIT, criterion=criterion, candidates=(example.source,), offline_deliberation=arm != "without_jury",
        verifier_profile="predicate" if extended else "comparison",
    )
    trial = TrialEnvelope(
        id=example.id, case_id=example.id, mode=Mode.AUDIT,
        criterion=CriterionVersion.confirmed(criterion, 1, None, request.verifier_profile),
    )
    result = run_graph(GraphInputs(
        request=request, trial=trial, precedents=precedents if arm != "without_precedent" else (),
        profiles=profiles if arm != "without_calibration" else (),
        counterfactuals=arm != "without_counterfactual", assessment_purpose=f"experiment-{arm}",
        research_ablation=ABLATIONS.get(arm, "none"),
    ))
    report = result["candidates"][0]
    deliberation = result.get("deliberation")
    metrics = deliberation["metrics"] if deliberation else {}
    score = metrics.get("weighted_advisory_scores", {}).get(report["revision_id"], 0)
    recommendation = Decision.SUPPORT if score > 0 else Decision.OBJECT if score < 0 else Decision.ABSTAIN
    return RunObservation(
        outcome=report["outcome"], recommendation=recommendation if deliberation else None,
        calls=deliberation["usage"]["completed_calls"] if deliberation else 0,
        pairs=metrics.get("pairs", 0), flips=metrics.get("counterfactual_flips", 0),
        noise=metrics.get("unchanged_flips", 0), retrieved=len(result["knowledge"]["precedents"]),
        grounded=len(report["argumentation"]["arguments"]), proof_steps=len(report["policy_reasoning"]["steps"]),
        certificates=int(report["symbolic"] is not None and report["symbolic"]["status"] != "UNSUPPORTED"),
    )


def read_protocol(version: str = "v2") -> dict:
    if version not in {"v1", "v2"}:
        raise ValueError("Unknown frozen research protocol.")
    protocol = json.loads((PROTOCOL / f"boundary-{version}.json").read_text())
    data = [LabelledExample.model_validate(item) for split in protocol["splits"].values() for item in split]
    if len({item.id for item in data}) != len(data) or len({(item.source, item.upper) for item in data}) != len(data):
        raise ValueError("Frozen dataset splits overlap.")
    return protocol


def calibrate(protocol: dict) -> tuple[ReliabilitySnapshot, ...]:
    outcomes = ADVISORY_LABELS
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


def development_precedents(protocol: dict) -> tuple[Precedent, ...]:
    records = []
    for item in protocol["splits"]["development"]:
        example = ExampleInput.model_validate(item)
        criterion = criterion_for(example)
        report = verify_boundary(example.source, "REV-001", criterion)
        gate = next(item for item in report.gates if item.id == "boundary")
        if gate.status is not GateStatus.UNKNOWN:
            records.append(Precedent(
                case_id=f"research:{example.id}", revision_id=report.revision_id, evidence_id=gate.evidence_ids[0],
                evidence_label=gate.status, function=criterion.function, first_input=criterion.first_input,
                last_input=criterion.last_input, inclusive_upper=criterion.inclusive_upper,
            ))
    return tuple(records)


def repair_endpoint(examples: list[LabelledExample]) -> dict:
    repairs = []
    for item in examples:
        if item.expected is not Outcome.REVISION_REQUIRED:
            continue
        request = InvestigationRequest(
            mode=Mode.REPAIR, criterion=criterion_for(item), candidates=(item.source,), verifier_profile="predicate",
        )
        result = verify_request(request)
        attempted = len(result["candidates"]) > 1
        repaired = attempted and result["candidates"][-1]["outcome"] == Outcome.ACQUITTED
        repairs.append({"case": item.id, "attempted": attempted, "verified": repaired, "expected_repairable": item.repairable})
    return {
        "failed_inputs": len(repairs), "attempted": sum(row["attempted"] for row in repairs),
        "verified_repairs": sum(row["verified"] for row in repairs),
        "expected_repairable": sum(row["expected_repairable"] for row in repairs), "rows": repairs,
    }


def evaluate(split: str, version: str = "v2") -> dict:
    protocol = read_protocol(version)
    profiles = calibrate(protocol)
    examples = [LabelledExample.model_validate(item) for item in protocol["splits"][split]]
    precedents = development_precedents(protocol) if split != "development" and version == "v2" else ()
    report: dict = {}
    for arm in protocol["arms"]:
        rows = []
        for example in examples:
            unlabelled = ExampleInput(id=example.id, source=example.source, upper=example.upper)
            started = perf_counter_ns()
            observation = exercise(unlabelled, arm, profiles, extended=version == "v2", precedents=precedents)
            elapsed = round((perf_counter_ns() - started) / 1_000_000, 3)
            advisory_expected = ADVISORY_LABELS.get(example.expected)
            advisory_scored = observation.recommendation not in (None, Decision.ABSTAIN) and advisory_expected is not None
            rows.append({
                "case": example.id, "expected": example.expected, **observation.model_dump(mode="json"),
                "matched": observation.outcome is example.expected, "elapsed_ms": elapsed,
                "advisory_scored": advisory_scored,
                "advisory_correct": advisory_scored and observation.recommendation is advisory_expected,
            })
        matched = sum(row["matched"] for row in rows)
        paired = sum(row["pairs"] for row in rows)
        flips = sum(row["flips"] for row in rows)
        noise = sum(row["noise"] for row in rows)
        report[arm] = {
            "matching": matched, "denominator": len(rows), "scope_match_interval_95": wilson(matched, len(rows)),
            "false_acceptance": sum(
                row["outcome"] == Outcome.ACQUITTED and row["expected"] != Outcome.ACQUITTED for row in rows
            ),
            "abstentions": sum(row["outcome"] == Outcome.INCONCLUSIVE for row in rows),
            "unsupported_labels": sum(row["expected"] == Outcome.INCONCLUSIVE for row in rows),
            "failures": len(rows) - matched,
            "advisory_correct": sum(row["advisory_correct"] for row in rows),
            "advisory_scored": sum(row["advisory_scored"] for row in rows),
            "advisory_abstentions": sum(row["recommendation"] == Decision.ABSTAIN for row in rows),
            "synthetic_calls": sum(row["calls"] for row in rows),
            "counterfactual_pairs": paired, "counterfactual_flips": flips, "unchanged_flips": noise,
            "counterfactual_interval_95": wilson(flips, paired), "unchanged_interval_95": wilson(noise, paired),
            "retrieved_precedents": sum(row["retrieved"] for row in rows),
            "argument_nodes": sum(row["grounded"] for row in rows),
            "policy_proof_steps": sum(row["proof_steps"] for row in rows),
            "symbolic_certificates": sum(row["certificates"] for row in rows),
            "elapsed_ms": round(sum(row["elapsed_ms"] for row in rows), 3), "rows": rows,
        }
    return {
        "manifest": {
            "protocol_id": protocol["id"], "protocol_digest": fingerprint(protocol),
            "split": split, "regime": protocol["regime"], "synthetic": True,
            "prompt_version": "boundary-jury/v1", "ontology_version": "court-ontology/v1",
            "rule_version": "boundary-rules/v1", "verifier_version": "python-ast-predicate/v1" if version == "v2"
            else "python-ast-boundary/v1",
            "seed_derivation": "deterministic trial-id fingerprint",
            "model_configuration": [model.model_dump(mode="json") for model in MODELS],
            "repository_commit": run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
            .stdout.strip() if which("git") else "",
            "live_calls": 0, "limits": protocol["rules"],
            "interpretation": "Synthetic fixture coverage only. Wilson intervals are descriptive and do not establish independence.",
        },
        "calibration_source": "calibration",
        "calibration_profiles": [profile.model_dump(mode="json") for profile in profiles],
        "repair": repair_endpoint(examples) if version == "v2" else None,
        "arms": report,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("development", "calibration", "held_out"), default="development")
    parser.add_argument("--version", choices=("v1", "v2"), default="v2")
    args = parser.parse_args()
    print(json.dumps(evaluate(args.split, args.version), indent=2))
