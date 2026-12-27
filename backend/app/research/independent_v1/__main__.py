"""Offline research CLI with disjoint prediction and scoring commands."""

import argparse
import importlib.metadata
import json
import os
import platform
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

from .resources import (
    BYTES_MAX,
    CPU_MAX_NS,
    RSS_MAX,
    Session,
    forbid_external_access,
    session,
)

PACKAGE = Path(__file__).parent
BACKEND = PACKAGE.parents[2]
PROTOCOL = PACKAGE / "protocol.json"


def sealed_code() -> dict[str, str]:
    from .contracts import sha

    paths = [
        *PACKAGE.glob("*.py"), PROTOCOL, BACKEND / "uv.lock",
        *(BACKEND / "app" / "court").rglob("*.py"), *(BACKEND / "app" / "court" / "ontology").glob("*.ttl"),
        *(BACKEND / "app" / "verification").glob("*.py"), *(BACKEND / "app" / "investigations").glob("*.py"),
        BACKEND / "app" / "services" / "gateway.py",
    ]
    return {str(path.relative_to(BACKEND)): sha(path.read_bytes()) for path in sorted(paths)}


def fixture_artifacts(run: Session) -> None:
    from .contracts import (
        CustodyReceipt,
        InputBundle,
        LabelBundle,
        canonical,
        digest,
        validate_inputs,
        validate_labels,
    )
    from .fixtures import pilot_fixtures

    pairs = [pilot_fixtures(split) for split in ("development", "calibration")]
    validate_inputs(*(inputs for inputs, _ in pairs))
    manifest = {}
    for inputs, labels in pairs:
        validate_labels(inputs, labels)
        for folder, artifact in (("inputs", inputs), ("labels", labels)):
            run.write(f"{folder}/{inputs.split}.json", canonical(artifact.model_dump(mode="json")))
        manifest[inputs.split] = {"digest": digest(inputs), "case_count": len(inputs.cases),
                                  "families": sorted({case.family for case in inputs.cases})}
    run.write("split-manifest.json", canonical(manifest))
    for model, filename in ((InputBundle, "benchmark-input"), (LabelBundle, "oracle-label"), (CustodyReceipt, "custody")):
        run.write(f"schemas/{filename}.schema.json", canonical(model.model_json_schema()))


def input_pair(run: Session):
    from .contracts import InputBundle, digest, validate_inputs

    files = ("development", "calibration")
    inputs = {split: InputBundle.model_validate_json(run.read(f"inputs/{split}.json")) for split in files}
    validate_inputs(*inputs.values())
    manifest = json.loads(run.read("split-manifest.json"))
    if any(inputs[split].split != split or digest(inputs[split]) != manifest[split]["digest"] for split in files):
        raise ValueError("Input bundle no longer matches the frozen split manifest.")
    return inputs


def predict_artifact(run: Session, split: str, name: str, commit: str) -> None:
    from app.court.deliberation import MODELS
    from app.court.lex import ONTOLOGY_VERSION
    from app.court.policy import POLICY_VERSION

    from .contracts import canonical, sha
    from .predict import predict

    if (run.root / f"runs/{name}").exists():
        raise ValueError("Use a fresh prediction run ID.")
    inputs = input_pair(run)[split]
    protocol_sha = sha(PROTOCOL.read_bytes())
    rows = canonical(predict(inputs, protocol_sha, commit).model_dump(mode="json"))
    envelope = {
        "version": "independent/v1", "split": split, "commit": commit, "protocol_sha256": protocol_sha,
        "split_manifest_sha256": sha(run.read("split-manifest.json")),
        "prediction_sha256": sha(rows), "semantic_prediction_sha256": semantic_sha(rows),
        "source_sha256": sealed_code(), "python": sys.version, "platform": platform.platform(),
        "machine": platform.machine(), "sealed_at_utc": datetime.now(UTC).isoformat(),
        "ontology": ONTOLOGY_VERSION, "policy": POLICY_VERSION, "prompt": "boundary-jury/v1",
        "synthetic_models": [model.model_dump(mode="json") for model in MODELS],
        "seed": "trial identifier fingerprint; analysis seed and resample count in the pinned protocol",
        "case_order": [case.case_id for case in inputs.cases],
        "runtime": {"sandbox": "audit-guarded offline process", "candidate_execution": "none", "gpu": False},
        "versions": {name: importlib.metadata.version(name) for name in
                     ("pydantic", "langgraph", "rdflib", "owlrl", "pyshacl")},
        "limits": {"cpu_ns_project": CPU_MAX_NS, "cpu_ns_reservation": run.ceiling_ns,
                   "rss_bytes": RSS_MAX, "artifact_bytes_project": BYTES_MAX, "workers": 1, "usd": 0},
        "prediction_label_access": "blocked by process audit hook", "network": "denied", "provider_requests": 0, "provider_tokens": 0,
    }
    run.write(f"runs/{name}/predictions.json", rows)
    run.write(f"runs/{name}/manifest.json", canonical(envelope))


def semantic_sha(raw: bytes) -> str:
    from .contracts import canonical, sha

    data = json.loads(raw)
    for case in data["cases"]:
        case.pop("cpu_ns", None)
    return sha(canonical(data))


def score_artifact(run: Session, name: str) -> None:
    from .contracts import LabelBundle, canonical, sha
    from .predict import PredictionBundle
    from .report import render
    from .score import score

    if (run.root / f"runs/{name}/scores.json").exists():
        raise ValueError("Score artifacts are immutable.")
    manifest = json.loads(run.read(f"runs/{name}/manifest.json"))
    rows = run.read(f"runs/{name}/predictions.json")
    if (manifest["prediction_sha256"] != sha(rows) or manifest["semantic_prediction_sha256"] != semantic_sha(rows)
            or manifest["protocol_sha256"] != sha(PROTOCOL.read_bytes())
            or manifest["split_manifest_sha256"] != sha(run.read("split-manifest.json"))
            or manifest["source_sha256"] != sealed_code()):
        raise ValueError("Prediction or research implementation digest changed after sealing.")
    predictions = PredictionBundle.model_validate_json(rows)
    if predictions.split != manifest["split"] or predictions.commit != manifest["commit"] or (
        predictions.protocol_digest != manifest["protocol_sha256"]
    ):
        raise ValueError("Manifest and prediction metadata diverged.")
    inputs = input_pair(run)[predictions.split]
    label_bytes = run.read(f"labels/{predictions.split}.json")
    result = score(inputs, predictions, LabelBundle.model_validate_json(label_bytes))
    result["prediction_sha256"] = sha(rows)
    result["label_sha256"] = sha(label_bytes)
    report = canonical(result)
    human = render(result).encode()
    run.write(f"runs/{name}/scores.json", report)
    run.write(f"runs/{name}/report.md", human)
    run.write(f"runs/{name}/outputs.json", canonical({"scores_sha256": sha(report), "report_sha256": sha(human)}))


def reproduce(run: Session, name: str, repeat: str) -> None:
    from .contracts import canonical, sha

    def read_seals(run_id: str) -> dict:
        prefix = f"runs/{run_id}"
        manifest = json.loads(run.read(f"{prefix}/manifest.json"))
        prediction = run.read(f"{prefix}/predictions.json")
        score_bytes = run.read(f"{prefix}/scores.json")
        human = run.read(f"{prefix}/report.md")
        outputs = json.loads(run.read(f"{prefix}/outputs.json"))
        if (sha(prediction) != manifest["prediction_sha256"] or
                sha(score_bytes) != outputs["scores_sha256"] or sha(human) != outputs["report_sha256"]):
            raise ValueError("Sealed research artifacts failed checksum verification.")
        scored = json.loads(score_bytes)
        if scored.pop("prediction_sha256") != sha(prediction):
            raise ValueError("Score points to another prediction artifact.")
        for case in scored["rows"]:
            case.pop("cpu_ns", None)
        return {
            "split": manifest["split"], "commit": manifest["commit"], "protocol_sha256": manifest["protocol_sha256"],
            "code": manifest["source_sha256"], "predictions": semantic_sha(prediction),
            "scores": sha(canonical(scored)), "report": sha(human),
        }

    first, second = read_seals(name), read_seals(repeat)
    if first != second:
        raise ValueError("Reproduction diverged from sealed semantic artifacts.")
    run.write(f"reproduction/{name}-{repeat}.json", canonical({
        "first_run": name, "repeat_run": repeat, "semantic_comparison": "MATCHED",
        "scope": "same-operator offline reproduction; independent operator not yet available",
        "split": first["split"], "commit": first["commit"], "protocol_sha256": first["protocol_sha256"],
        "prediction_semantic_sha256": first["predictions"], "scores_semantic_sha256": first["scores"],
        "report_sha256": first["report"],
    }))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    steps = parser.add_subparsers(dest="command", required=True)
    steps.add_parser("fixtures")
    prediction = steps.add_parser("predict")
    prediction.add_argument("--split", required=True, choices=("development", "calibration"))
    prediction.add_argument("--commit", required=True)
    prediction.add_argument("--run", required=True)
    scoring = steps.add_parser("score")
    scoring.add_argument("--run", required=True)
    reproduction = steps.add_parser("reproduce")
    reproduction.add_argument("--run", required=True)
    reproduction.add_argument("--repeat", required=True)
    args = parser.parse_args()
    if args.command != "fixtures" and not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", args.run):
        parser.error("Use a bounded alphanumeric run ID.")
    if args.command == "reproduce" and (args.repeat == args.run
                                          or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", args.repeat)):
        parser.error("Provide a distinct bounded repeat run ID.")
    if args.command == "predict" and not re.fullmatch(r"[a-f0-9]{40}", args.commit):
        parser.error("Provide the full 40-character audited commit hash.")

    # Subprocesses are forbidden; force numerical library thread pools to remain serial before imports.
    for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "RAYON_NUM_THREADS"):
        os.environ[name] = "1"
    forbid_external_access(args.workspace, prediction=args.command == 'predict')
    try:
        with session(args.workspace.absolute(), args.command) as run:
            if args.command == "fixtures":
                fixture_artifacts(run)
            elif args.command == "predict":
                predict_artifact(run, args.split, args.run, args.commit)
            elif args.command == "score":
                score_artifact(run, args.run)
            else:
                reproduce(run, args.run, args.repeat)
    except (KeyError, ValueError, OSError, RuntimeError) as error:
        parser.exit(2, f"Research stopped ({type(error).__name__}): {str(error).splitlines()[0]}\n")


if __name__ == "__main__":
    main()
