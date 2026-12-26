"""Offline verifier regression corpus with manually labelled expected outcomes."""

import json
from subprocess import run
from time import perf_counter

from app.court.verdict import Outcome
from app.verification.boundary import BoundaryCriterion, verify_boundary

DATASET_ID = "integer-boundary-development/v1"
CRITERION = BoundaryCriterion(function="eligible", first_input=16, last_input=20, inclusive_upper=18)
CASES = (
    ("inclusive", "def eligible(age):\n    return age <= 18\n", Outcome.ACQUITTED),
    ("exclusive", "def eligible(age):\n    return age < 18\n", Outcome.REVISION_REQUIRED),
    ("equivalent", "def eligible(age):\n    return age < 19\n", Outcome.ACQUITTED),
    ("syntax", "def eligible(age)\n    return age <= 18\n", Outcome.REVISION_REQUIRED),
    ("unsupported", "def eligible(age):\n    return age in range(19)\n", Outcome.INCONCLUSIVE),
)


def evaluate() -> dict:
    manifest = {
        "dataset": DATASET_ID,
        "split": "development",
        "synthetic": True,
        "verifier": "python-ast-boundary/v1",
        "enabled_mechanisms": ["bounded AST comparison", "deterministic verdict"],
        "inference_calls": 0,
        "repository_commit": run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=False,
        ).stdout.strip() or None,
        "criterion": CRITERION.model_dump(mode="json"),
        "metric": "Exact outcome agreement with manually labelled development fixture expectations.",
    }
    rows = []
    for identifier, source, expected in CASES:
        started = perf_counter()
        actual = verify_boundary(source, identifier, CRITERION).outcome
        rows.append({
            "case": identifier, "expected": expected, "actual": actual,
            "match": actual is expected, "elapsed_ms": round((perf_counter() - started) * 1000, 3),
        })
    return {"manifest": manifest, "cases": rows, "matching": sum(row["match"] for row in rows), "total": len(rows)}


if __name__ == "__main__":
    report = evaluate()
    print(json.dumps(report, indent=2))
    raise SystemExit(report["matching"] != report["total"])
