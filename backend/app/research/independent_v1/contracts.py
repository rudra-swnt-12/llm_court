"""Inputs carry specifications and blind stimuli. Labels are a separate artifact."""

import ast
import json
import re
from collections.abc import Iterable
from hashlib import sha256
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from app.court.argumentation import Argument, ArgumentLabel
from app.court.defeasible import Rule
from app.court.lex import Precedent
from app.court.verdict import Outcome
from app.verification.boundary import BoundaryCriterion

VERSION: Literal["independent/v1"] = "independent/v1"
Split = Literal["development", "calibration", "confirmatory"]
Identifier = Annotated[str, Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9._:-]{0,95}$")]
Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Candidate(Contract):
    revision: Identifier
    source: str = Field(min_length=1, max_length=4096)
    parent: Identifier | None = None


class Scenario(Contract):
    case_id: Identifier
    family: Identifier
    origin: Identifier
    criterion: BoundaryCriterion
    candidates: tuple[Candidate, ...] = Field(min_length=1, max_length=2)
    policy_only: bool = False
    precedents: tuple[Precedent, ...] = Field(max_length=16)
    facts: tuple[str, ...] = Field(max_length=16)
    rules: tuple[Rule, ...] = Field(max_length=16)
    priorities: tuple[tuple[str, str], ...] = Field(max_length=16)
    policy_query: Identifier
    arguments: tuple[Argument, ...] = Field(min_length=1, max_length=16)
    edges: tuple["ArgumentEdge", ...] = Field(max_length=32)


class ArgumentEdge(Contract):
    source: Identifier
    target: Identifier
    kind: Literal["attack", "support", "undercut"]


class InputBundle(Contract):
    version: Literal["independent/v1"] = VERSION
    split: Split
    origin: Literal["synthetic-pilot", "independent-review"]
    cases: tuple[Scenario, ...] = Field(min_length=1, max_length=120)


class TruthRow(Contract):
    input: int
    observed: bool


class CandidateGold(Contract):
    revision: Identifier
    source_sha256: Digest
    outcome: Outcome
    truth: tuple[TruthRow, ...] = Field(min_length=1, max_length=128)
    witness: int | None = None
    symbolic: Literal["PROVED", "REFUTED", "UNSUPPORTED"]
    explanation: str = Field(min_length=1, max_length=1200)


class ScenarioGold(Contract):
    case_id: Identifier
    candidates: tuple[CandidateGold, ...] = Field(min_length=1, max_length=2)
    policy_ids: tuple[str, ...] = Field(max_length=16)
    eligible_evidence: tuple[Identifier, ...] = Field(max_length=16)
    relevant_evidence: tuple[Identifier, ...] = Field(max_length=16)
    policy_conclusions: tuple[str, ...] = Field(max_length=16)
    policy_witnesses: tuple[Identifier, ...] = Field(max_length=16)
    argument_labels: dict[Identifier, ArgumentLabel] = Field(max_length=16)
    successful_attacks: tuple[tuple[Identifier, Identifier], ...] = Field(max_length=32)
    evidence_links: dict[Identifier, tuple[str, ...]] = Field(max_length=16)


class LabelBundle(Contract):
    version: Literal["independent/v1"] = VERSION
    split: Split
    input_digest: Digest
    provenance: Literal["synthetic-pilot", "independent-review"]
    author: Identifier
    reviewer: Identifier | None = None
    cases: tuple[ScenarioGold, ...] = Field(min_length=1, max_length=120)


class CustodyReceipt(Contract):
    version: Literal["independent/v1"] = VERSION
    protocol_sha256: Digest
    input_sha256: Digest
    label_sha256: Digest
    prediction_sha256: Digest
    split_manifest_sha256: Digest
    author: Identifier
    reviewer: Identifier
    custodian: Identifier
    reviewer_approval_reference: str = Field(min_length=1, max_length=512)
    owner_approval_reference: str = Field(min_length=1, max_length=512)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(data: bytes) -> str:
    return sha256(data).hexdigest()


def digest(value: BaseModel) -> str:
    return sha(canonical(value.model_dump(mode="json")))


def normalized(source: str) -> str:
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            node.name = "function"
        elif isinstance(node, ast.arg):
            node.arg = "argument"
        elif isinstance(node, ast.Name):
            node.id = "identifier"
    return ast.dump(tree, include_attributes=False)


def require_unique(values: Iterable[object], description: str) -> None:
    data = list(values)
    if len(data) != len(set(data)):
        raise ValueError(f"Duplicate {description}.")


def validate_inputs(*bundles: InputBundle) -> None:
    for bundle in bundles:
        if bundle.split == "confirmatory" or bundle.origin != "synthetic-pilot":
            raise ValueError("Confirmatory custody is locked. This CLI accepts synthetic pilot artifacts only.")
    require_unique((bundle.split for bundle in bundles), "split")
    require_unique((item.case_id for bundle in bundles for item in bundle.cases), "case ID")
    for field in ("family", "origin"):
        seen: dict[str, Split] = {}
        for bundle in bundles:
            for case in bundle.cases:
                value = getattr(case, field)
                if seen.setdefault(value, bundle.split) != bundle.split:
                    raise ValueError(f"Cross-split {field} overlap.")
    sources: dict[str, Split] = {}
    for bundle in bundles:
        for case in bundle.cases:
            first, last = case.criterion.first_input, case.criterion.last_input
            if not 0 <= last - first < 128:
                raise ValueError("Criterion domain must be nonempty and bounded.")
            require_unique((item.revision for item in case.candidates), "revision ID")
            require_unique((item.id for item in case.arguments), "argument ID")
            require_unique((item.evidence_id for item in case.precedents), "precedent evidence ID")
            require_unique(((item.case_id, item.revision_id) for item in case.precedents), "precedent revision")
            nodes = {item.id for item in case.arguments}
            if any(edge.source not in nodes or edge.target not in nodes for edge in case.edges):
                raise ValueError("Graph edge references an unknown argument.")
            parents: set[str] = set()
            for candidate in case.candidates:
                if candidate.parent is not None and candidate.parent not in parents:
                    raise ValueError("Revision does not follow its parent.")
                parents.add(candidate.revision)
                if len(candidate.source.encode()) > 4096:
                    raise ValueError("Candidate source byte limit exceeded.")
                try:
                    body = normalized(candidate.source)
                except SyntaxError:
                    body = re.sub(r"\s+", "", candidate.source)
                if sources.setdefault(body, bundle.split) != bundle.split:
                    raise ValueError("Cross-split normalized candidate overlap.")


def validate_labels(inputs: InputBundle, labels: LabelBundle) -> None:
    if labels.split != inputs.split or labels.input_digest != digest(inputs):
        raise ValueError("Label split or input digest does not match.")
    if labels.provenance != inputs.origin or labels.reviewer == labels.author:
        raise ValueError("Label provenance does not match or reviewers are not distinct.")
    require_unique((item.case_id for item in labels.cases), "labelled case ID")
    by_id = {item.case_id: item for item in labels.cases}
    if by_id.keys() != {item.case_id for item in inputs.cases}:
        raise ValueError("Oracle is missing cases or contains unexpected cases.")
    for case in inputs.cases:
        gold = by_id[case.case_id]
        validate_case_labels(case, gold)


def validate_case_labels(case: Scenario, gold: ScenarioGold) -> None:
    domain = range(case.criterion.first_input, case.criterion.last_input + 1)
    candidates = {item.revision: item for item in case.candidates}
    if tuple(item.revision for item in gold.candidates) != tuple(candidates):
        raise ValueError("Oracle must cover all revisions in lineage order.")
    if not set(gold.relevant_evidence) <= set(gold.eligible_evidence) <= {item.evidence_id for item in case.precedents}:
        raise ValueError("Precedent relevance must meet eligibility and reference a supplied evidence ID.")
    if not set(gold.policy_witnesses) <= {item.id for item in case.rules}:
        raise ValueError("Policy oracle references an unknown rule.")
    nodes = {item.id for item in case.arguments}
    if gold.argument_labels.keys() != nodes or gold.evidence_links.keys() != nodes:
        raise ValueError("Argument oracle must label and bind every node.")
    if not set(gold.successful_attacks) <= {(e.source, e.target) for e in case.edges if e.kind != "support"}:
        raise ValueError("Argument oracle references an unknown attack.")
    for item in gold.candidates:
        if item.source_sha256 != sha(candidates[item.revision].source.encode()):
            raise ValueError("Oracle revision source digest mismatch.")
        if tuple(row.input for row in item.truth) != tuple(domain):
            raise ValueError("Oracle truth table must cover the full ordered criterion domain.")
        mismatches = {row.input for row in item.truth if row.observed != (row.input <= case.criterion.inclusive_upper)}
        if item.witness is not None and item.witness not in mismatches:
            raise ValueError("Oracle witness does not contradict the confirmed criterion.")
        if item.symbolic == "PROVED" and mismatches or item.symbolic == "REFUTED" and item.witness is None:
            raise ValueError("Oracle symbolic label and truth table conflict.")
        if not case.policy_only and item.outcome == Outcome.ACQUITTED and mismatches:
            raise ValueError("A failing oracle cannot label functional acquittal.")
        if not case.policy_only and item.outcome == Outcome.REVISION_REQUIRED and item.witness is None:
            raise ValueError("A functional revision-required label must supply a verified counterexample.")
