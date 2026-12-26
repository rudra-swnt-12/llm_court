"""Bounded RDF classification, OWL-RL inference and local precedent retrieval."""

import re
from functools import lru_cache
from math import sqrt
from pathlib import Path

from owlrl import DeductiveClosure, OWLRL_Semantics
from pydantic import BaseModel, ConfigDict
from pyshacl import validate
from rdflib import RDF, Graph, Namespace, URIRef
from rdflib.query import ResultRow

COURT = Namespace("urn:llm-court:ontology:v1:")
ONTOLOGY_VERSION = "court-ontology/v1"
MAX_PRECEDENT_CANDIDATES = 64
MAX_GRAPH_TRIPLES = 640
ONTOLOGY_ROOT = Path(__file__).with_name("ontology")

POLICIES = """
SELECT ?policy WHERE { ?trial <urn:llm-court:ontology:v1:appliesPolicy> ?policy }
ORDER BY ?policy
"""


class KnowledgeEdge(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: str
    relationship: str
    target: str
    origin: str


class Precedent(BaseModel):
    model_config = ConfigDict(frozen=True)

    case_id: str
    revision_id: str
    evidence_id: str
    evidence_label: str
    function: str
    first_input: int
    last_input: int
    inclusive_upper: int
    vector: tuple[float, ...] = ()


class RetrievalHit(BaseModel):
    model_config = ConfigDict(frozen=True)

    case_id: str
    revision_id: str
    evidence_id: str
    observation: str
    channels: tuple[str, ...]
    rank_score: float


class LexContext(BaseModel):
    model_config = ConfigDict(frozen=True)

    ontology_version: str = ONTOLOGY_VERSION
    scope: str
    policy_ids: tuple[str, ...]
    edges: tuple[KnowledgeEdge, ...]
    precedents: tuple[RetrievalHit, ...]


@lru_cache(maxsize=3)
def ontology_file(filename: str) -> str:
    return (ONTOLOGY_ROOT / filename).read_text(encoding="utf-8")


def words(value: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", value).lower()))


def cosine(left: tuple[float, ...], right: tuple[float, ...]) -> float:
    if not left or len(left) != len(right) or len(left) > 384:
        return 0.0
    norm = sqrt(sum(value * value for value in left) * sum(value * value for value in right))
    return sum(a * b for a, b in zip(left, right, strict=True)) / norm if norm else 0.0


def retrieve(
    function: str, first: int, last: int, limit: int,
    precedents: tuple[Precedent, ...], query_vector: tuple[float, ...] = (),
) -> tuple[RetrievalHit, ...]:
    eligible = [
        record for record in precedents[:MAX_PRECEDENT_CANDIDATES]
        if record.first_input == first and record.last_input == last and record.inclusive_upper == limit
    ]
    text = words(function)
    channels = {
        "lexical": sorted(eligible, key=lambda p: (-len(text & words(p.function)), p.case_id, p.revision_id)),
        "graph": sorted(eligible, key=lambda p: (p.case_id, p.revision_id)),
        "vector": sorted(eligible, key=lambda p: (-cosine(query_vector, p.vector), p.case_id, p.revision_id)),
    }
    scores: dict[tuple[str, str], float] = {}
    origins: dict[tuple[str, str], list[str]] = {}
    for channel, ranked in channels.items():
        for index, record in enumerate(ranked, start=1):
            if channel == "lexical" and not text & words(record.function):
                continue
            if channel == "vector" and cosine(query_vector, record.vector) <= 0:
                continue
            key = (record.case_id, record.revision_id)
            scores[key] = scores.get(key, 0) + 1 / (60 + index)
            origins.setdefault(key, []).append(channel)
    selected = sorted(eligible, key=lambda p: (-scores[(p.case_id, p.revision_id)], p.case_id, p.revision_id))[:3]
    return tuple(RetrievalHit(
        case_id=record.case_id, revision_id=record.revision_id, evidence_id=record.evidence_id,
        observation=record.evidence_label, channels=tuple(origins[(record.case_id, record.revision_id)]),
        rank_score=round(scores[(record.case_id, record.revision_id)], 8),
    ) for record in selected)


def context_for(
    trial_id: str, function: str, first: int, last: int, limit: int,
    *, policy_only: bool, precedents: tuple[Precedent, ...] = (), additional_criteria: tuple[str, ...] = (),
) -> LexContext:
    node = URIRef(f"urn:llm-court:trial:{trial_id}")
    scope = COURT.CodeShapeReview if policy_only else COURT.FunctionalBoundary
    graph = Graph().parse(data=ontology_file("court-v1.ttl"), format="turtle")
    graph.parse(data=ontology_file("readiness.ttl"), format="turtle")
    graph.add((node, RDF.type, COURT.ConjunctiveCriteriaReview if additional_criteria else COURT.BoundaryInvestigation))
    graph.add((node, COURT.hasScope, scope))
    extra = tuple(URIRef(f"urn:llm-court:criterion:{digest}") for digest in additional_criteria)
    for criterion in extra:
        graph.add((node, COURT.hasAdditionalCriterion, criterion))
    shapes = Graph().parse(data=ontology_file("shapes-v1.ttl"), format="turtle")
    valid, _, _ = validate(graph, shacl_graph=shapes, advanced=False)
    if not valid:
        raise ValueError("Trial assertions failed the versioned SHACL inventory.")
    asserted = set(graph)
    DeductiveClosure(OWLRL_Semantics).expand(graph)
    if len(graph) > MAX_GRAPH_TRIPLES:
        raise ValueError("Lex inference exceeded its bounded graph.")
    policies = tuple(str(row[0]) for row in graph.query(POLICIES, initBindings={"trial": node}) if isinstance(row, ResultRow))
    selected_edges = (
        (node, RDF.type, COURT.BoundaryInvestigation),
        (node, RDF.type, COURT.Investigation),
        (node, COURT.hasScope, scope),
        *((node, COURT.hasCriterion, criterion) for criterion in extra),
        *((criterion, RDF.type, COURT.ConfirmedCriterion) for criterion in extra),
        *((scope, COURT.governedBy, URIRef(policy)) for policy in policies),
        *((node, COURT.appliesPolicy, URIRef(policy)) for policy in policies),
    )
    edges = tuple(
        KnowledgeEdge(source=str(s), relationship=str(p), target=str(o),
                      origin="asserted" if (s, p, o) in asserted else "owl-rl")
        for s, p, o in selected_edges if (s, p, o) in graph
    )
    matches = () if policy_only else retrieve(function, first, last, limit, precedents)
    return LexContext(scope=str(scope), policy_ids=policies, edges=edges, precedents=matches)
