#!/usr/bin/env python3
"""Read-only consistency check for the accepted synthetic research package."""

import argparse
import ast
import hashlib
import json
import sys
from pathlib import Path

COMMIT = "6322d505f8e4cecd0d45c4edaabdc3a0031c044b"
PROTOCOL = "53b34e1c36798d154820b4f6e834663024f2ca6c8e588ff90b7148b4a2c1b6f1"
SPLITS = ("development", "calibration")
MAX_BYTES = 16_000_000


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(root, name):
    path = root / name
    require(path.resolve().is_relative_to(root) and path.is_file() and not path.is_symlink(),
            f"Invalid package path {name}")
    require(path.stat().st_size <= MAX_BYTES, f"File exceeds pilot inspection bound {name}")
    return path.read_bytes()


def sha(value):
    return hashlib.sha256(value).hexdigest()


def semantic(data, row_key):
    for case in data[row_key]:
        case.pop("cpu_ns", None)
    return sha(json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def partition_keys(bundle):
    keys = set()
    for case in bundle["cases"]:
        keys.update((key, case[key]) for key in ("case_id", "family", "origin"))
        for candidate in case["candidates"]:
            source = candidate["source"]
            keys.add(("source", sha(source.encode())))
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    node.name = "function"
                elif isinstance(node, ast.arg):
                    node.arg = "argument"
                elif isinstance(node, ast.Name):
                    node.id = "identifier"
            keys.add(("normalized", ast.dump(tree, include_attributes=False)))
    return keys


def verify(root):
    inventory = {}
    for line in read(root, "SHA256SUMS").decode().splitlines():
        expected, name = line.split("  ", 1)
        require(name.startswith("./") and ".." not in Path(name).parts and name not in inventory,
                "Unsafe or duplicate checksum path")
        require(sha(read(root, name)) == expected, f"Inventory digest mismatch {name}")
        inventory[name] = expected
    actual = {"./" + str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()}
    require(actual == set(inventory) | {"./SHA256SUMS"}, "Checksum inventory coverage mismatch")

    split_manifest = read(root, "split-manifest.json")
    partitions = json.loads(split_manifest)
    require(set(partitions) == set(SPLITS), "Unexpected split")
    prior_keys = set()
    for split in SPLITS:
        inputs = read(root, f"inputs/{split}.json")
        labels = read(root, f"labels/{split}.json")
        bundle, oracle = json.loads(inputs), json.loads(labels)
        keys = partition_keys(bundle)
        require(not keys & prior_keys, "Public pilot split overlap")
        prior_keys.update(keys)
        require(bundle["split"] == oracle["split"] == split
                and bundle["origin"] == oracle["provenance"] == "synthetic-pilot"
                and oracle["input_digest"] == partitions[split]["digest"] == sha(inputs),
                f"Public pilot bundle binding mismatch {split}")
        pair = []
        for run in (split, f"{split}-repeat"):
            prefix = f"runs/{run}"
            manifest = json.loads(read(root, f"{prefix}/manifest.json"))
            prediction = read(root, f"{prefix}/predictions.json")
            scores = read(root, f"{prefix}/scores.json")
            report = read(root, f"{prefix}/report.md")
            seal = json.loads(read(root, f"{prefix}/outputs.json"))
            require(manifest["commit"] == COMMIT and manifest["protocol_sha256"] == PROTOCOL
                    and manifest["split"] == split, f"Unexpected release binding {run}")
            require(manifest["split_manifest_sha256"] == sha(split_manifest), f"Partition seal mismatch {run}")
            require(manifest["prediction_sha256"] == sha(prediction)
                    and seal == {"scores_sha256": sha(scores), "report_sha256": sha(report)}, f"Run seal mismatch {run}")
            rows, result = json.loads(prediction), json.loads(scores)
            require(rows["synthetic"] is True and result["confirmatory"] == "NOT_RUN"
                    and manifest["provider_requests"] == rows["provider_calls"] == result["provider_requests"] == 0
                    and all(record["provider_tokens"] == 0 for record in (manifest, rows, result)),
                    f"Unexpected execution classification {run}")
            require(rows["input_digest"] == partitions[split]["digest"]
                    == sha(inputs)
                    and result.pop("prediction_sha256") == sha(prediction)
                    and result["label_sha256"] == sha(labels), f"Input or label binding mismatch {run}")
            normalized_prediction = semantic(rows, "cases")
            require(normalized_prediction == manifest["semantic_prediction_sha256"], f"Semantic digest mismatch {run}")
            pair.append((normalized_prediction, semantic(result, "rows"), sha(report)))
        repeat = json.loads(read(root, f"reproduction/{split}-{split}-repeat.json"))
        expected = tuple(repeat[k] for k in ("prediction_semantic_sha256", "scores_semantic_sha256", "report_sha256"))
        require(pair[0] == pair[1] == expected, f"Reproduction seal mismatch {split}")
    return len(inventory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="Extracted independent-evaluation-corrected directory")
    args = parser.parse_args()
    try:
        count = verify(args.package.resolve())
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"STOP: {error}")
    print(f"Verified {count} inventoried files and four sealed public synthetic runs. No runner executed.")
