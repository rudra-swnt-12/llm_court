import json
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.research.independent_v1.contracts import (
    Candidate,
    InputBundle,
    LabelBundle,
    Scenario,
    TruthRow,
    validate_inputs,
    validate_labels,
)
from app.research.independent_v1.fixtures import pilot_fixtures
from app.research.independent_v1.predict import predict
from app.research.independent_v1.score import score
from app.research.independent_v1.statistics import paired

COMMIT = "a" * 40
CLI = "app.research.independent_v1"


def test_research_fixtures_are_separate_complete_and_locked():
    development, dev_labels = pilot_fixtures("development")
    calibration, cal_labels = pilot_fixtures("calibration")
    assert (len(development.cases), len(calibration.cases)) == (24, 40)
    validate_inputs(development, calibration)
    validate_labels(development, dev_labels)
    validate_labels(calibration, cal_labels)
    with pytest.raises(ValueError, match="Confirmatory custody is locked"):
        validate_inputs(development.model_copy(update={"split": "confirmatory"}))
    with pytest.raises(ValidationError, match="Extra inputs"):
        Scenario.model_validate({**development.cases[0].model_dump(), "gold": "leak sentinel"})
    with pytest.raises(ValueError, match="Label split or input digest"):
        validate_labels(calibration, dev_labels)

    draft = development.cases[0].candidates[0]
    duplicate = Candidate(revision="REV-001", source=draft.source.replace("eligible", "alias").replace("x", "arg"))
    mixed = calibration.cases[0].model_copy(update={"candidates": (duplicate,)})
    with pytest.raises(ValueError, match="normalized candidate"):
        validate_inputs(development, calibration.model_copy(update={"cases": (mixed, *calibration.cases[1:])}))
    for field in ("family", "origin"):
        mixed = calibration.cases[0].model_copy(update={field: getattr(development.cases[0], field)})
        with pytest.raises(ValueError, match=f"Cross-split {field}"):
            validate_inputs(development, calibration.model_copy(update={"cases": (mixed, *calibration.cases[1:])}))


def test_truth_table_binding_and_witness_validation():
    inputs, labels = pilot_fixtures("development")
    case = labels.cases[1]
    gold = case.candidates[0]
    altered = gold.model_copy(update={"truth": (TruthRow(input=0, observed=False),)})
    wrong = case.model_copy(update={"candidates": (altered, *case.candidates[1:])})
    value = labels.model_copy(update={"cases": (labels.cases[0], wrong, *labels.cases[2:])})
    with pytest.raises(ValueError, match="full ordered criterion"):
        validate_labels(inputs, value)
    wrong = case.model_copy(update={"candidates": (
        gold.model_copy(update={"witness": gold.truth[0].input}), *case.candidates[1:],
    )})
    value = labels.model_copy(update={"cases": (labels.cases[0], wrong, *labels.cases[2:])})
    with pytest.raises(ValueError, match="witness does not contradict"):
        validate_labels(inputs, value)


def test_paired_uncertainty_uses_families_not_repeated_rows():
    rows = [("family-a", 1.0, 0.0)] * 50 + [("family-b", 0.0, 1.0)]
    result = paired(rows)
    assert result["family_weighted_treatment_minus_baseline"] == 0
    assert result["family_clusters"] == 2
    assert result["exploratory_cluster_interval_95"] is None
    eight = [(str(i), float(i % 2), 0.0) for i in range(8)]
    assert paired(eight)["exploratory_cluster_interval_95"] == paired(reversed(eight))[
        "exploratory_cluster_interval_95"
    ]


def cli(root: Path, *args: str, success: bool = True):
    completed = subprocess.run(
        [sys.executable, "-m", CLI, "--workspace", str(root), *args],
        capture_output=True, text=True, timeout=90, check=False,
    )
    if success:
        assert completed.returncode == 0, completed.stderr
    else:
        assert completed.returncode != 0
    return completed


def test_cli_predicts_without_labels_and_checks_sealed_results(tmp_path):
    root = tmp_path / "study"
    cli(root, "fixtures")
    labels_outside = tmp_path / "external-custodian"
    (root / "labels").rename(labels_outside)
    cli(root, "predict", "--split", "development", "--commit", COMMIT, "--run", "development")
    inputs = InputBundle.model_validate_json((root / "inputs" / "development.json").read_bytes())
    labels = LabelBundle.model_validate_json((labels_outside / "development.json").read_bytes())
    validate_labels(inputs, labels)
    labels_outside.rename(root / "labels")
    cli(root, "score", "--run", "development")
    run = root / "runs" / "development"
    result = json.loads((run / "scores.json").read_text())
    assert result["confirmatory"] == "NOT_RUN"
    assert result["provider_requests"] == result["provider_tokens"] == 0
    assert result["cases"] == 24 and result["families"] == 4
    assert result["natural_cost"]["verdicts"]["integrated"] == result["natural_cost"]["verdicts"]["without-symbolic"]
    assert result["mechanisms"]["certificates"]["status"]["UNSUPPORTED"] > 0
    assert result["counterfactual"]["framing"]["numerator"] > result["counterfactual"]["repeat"]["numerator"]
    assert cli(root, "predict", "--split", "confirmatory", "--commit", COMMIT, "--run", "blocked",
               success=False).returncode == 2

    cli(root, "predict", "--split", "development", "--commit", COMMIT, "--run", "tamper")
    artifact = root / "runs" / "tamper" / "predictions.json"
    artifact.write_bytes(artifact.read_bytes() + b" ")
    blocked = cli(root, "score", "--run", "tamper", success=False)
    assert "digest changed" in blocked.stderr
    assert not (artifact.parent / "scores.json").exists()
    halted = cli(root, "score", "--run", "tamper", success=False)
    assert "stopped on" in halted.stderr


def test_prediction_label_and_network_audit_guard(tmp_path):
    path = tmp_path / "labels" / "private.json"
    path.parent.mkdir()
    path.write_text("{}")
    program = """
import socket
import subprocess
import sys
from pathlib import Path
from app.research.independent_v1.resources import forbid_external_access
root = Path(sys.argv[1])
forbid_external_access(root, prediction=True)
actions = (
    lambda: (root / 'labels' / 'private.json').read_bytes(),
    lambda: socket.socket().connect(('127.0.0.1', 9)),
    lambda: subprocess.Popen(['true']),
)
for action in actions:
    try:
        action()
    except PermissionError:
        continue
    raise AssertionError('forbidden action was not blocked')
"""
    process = subprocess.run(
        [sys.executable, "-c", program, str(tmp_path)], capture_output=True, text=True, timeout=20, check=False,
    )
    assert process.returncode == 0, process.stderr


def test_calibration_scores_only_prior_labels_on_eligible_fixtures():
    inputs, labels = pilot_fixtures("calibration")
    pilot = inputs.model_copy(update={"cases": inputs.cases[:3]})
    from app.research.independent_v1.contracts import digest
    reference = labels.model_copy(update={"cases": labels.cases[:3], "input_digest": digest(pilot)})
    results = score(pilot, predict(pilot, "0" * 64, COMMIT), reference)
    calibration = results["calibration"]
    assert calibration["eligibility"]["validated_probability_forecasts"] == 6
    assert calibration["rows"][0]["forecasts"]["dynamic"] == 0.5
    assert calibration["rows"][2]["forecasts"]["dynamic"] == pytest.approx(2 / 3)
    assert calibration["rows"][2]["past_eligible_observations"] == 1
    assert all(row["weight_state"] == "INSUFFICIENT_EVIDENCE" for row in calibration["rows"])
    assert results["mechanisms"]["certificates"]["agreement"]["rate"] == 1.0
