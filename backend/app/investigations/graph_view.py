"""Stable, typed projections of sealed owner evidence and judicial activity."""

from enum import StrEnum

from pydantic import BaseModel

from app.investigations.filings import OwnerFiling
from app.investigations.intelligence import InvestigationIntelligence
from app.investigations.ledger import fingerprint


class EntityKind(StrEnum):
    AGENT = "agent"
    CRITERION = "criterion"
    KNOWLEDGE = "knowledge"
    PRECEDENT = "precedent"
    REVISION = "revision"
    EVIDENCE = "evidence"
    CLAIM = "claim"
    ARGUMENT = "argument"
    POLICY = "policy"
    DERIVATION = "derivation"
    FILING = "filing"
    COMMUNITY = "community"
    VERDICT = "verdict"


class Entity(BaseModel):
    id: str
    kind: EntityKind
    label: str
    state: str | None = None
    revision_id: str | None = None


class Relation(BaseModel):
    source: str
    target: str
    relationship: str


class TrialGraphView(BaseModel):
    schema_version: int = 1
    trial_id: str
    nodes: tuple[Entity, ...]
    edges: tuple[Relation, ...]


def project_graph(value: InvestigationIntelligence, filings: tuple[OwnerFiling, ...]) -> TrialGraphView:
    prefix = value.ledger.trial.id
    nodes: dict[str, Entity] = {}
    edges = []

    def node(kind: EntityKind, local: str, label: str, state: str | None = None, revision: str | None = None):
        identifier = f"{prefix}/{kind.value}/{local}"
        nodes.setdefault(identifier, Entity(id=identifier, kind=kind, label=label, state=state, revision_id=revision))
        return identifier

    def edge(source: str, target: str, relation: str):
        edges.append(Relation(source=source, target=target, relationship=relation))

    agents = {activity.id: node(EntityKind.AGENT, activity.id, activity.actor, activity.state)
              for activity in value.route.activity}
    for execution_link in value.route.edges:
        if execution_link.source in agents and execution_link.target in agents:
            edge(agents[execution_link.source], agents[execution_link.target], execution_link.kind)
    criteria = {item.digest: node(EntityKind.CRITERION, item.digest, f"{item.value.function} criteria v{item.revision}")
                for item in (value.ledger.trial.criterion, *value.ledger.trial.additional_criteria)}
    policy = {item: node(EntityKind.POLICY, item, item) for item in value.knowledge.policy_ids}
    for relation in value.knowledge.edges:
        source = policy.get(relation.source) or node(EntityKind.KNOWLEDGE, relation.source, relation.source)
        target = policy.get(relation.target) or node(EntityKind.KNOWLEDGE, relation.target, relation.target)
        edge(source, target, f"{relation.relationship} ({relation.origin})")
    for hit in value.knowledge.precedents:
        precedent = node(EntityKind.PRECEDENT, f"{hit.case_id}:{hit.evidence_id}", f"Retained {hit.observation} observation")
        if "lex" in agents:
            edge(agents["lex"], precedent, "retrieved")
    revisions = {item.id: node(EntityKind.REVISION, item.id, item.id, revision=item.id)
                 for item in value.ledger.revisions}
    for revision in value.ledger.revisions:
        if revision.parent_id in revisions:
            edge(revisions[revision.parent_id], revisions[revision.id], "revised_as")
    evidence = {}
    for observation in value.ledger.evidence:
        evidence[observation.id] = node(EntityKind.EVIDENCE, observation.id, observation.summary, observation.run_status, observation.revision_id)
        if observation.revision_id in revisions:
            edge(evidence[observation.id], revisions[observation.revision_id], "bound_to_source")
        if observation.criterion_digest in criteria:
            edge(evidence[observation.id], criteria[observation.criterion_digest], "checks")
    arguments = {}
    for candidate in value.candidates:
        revision_id = candidate.revision_id
        verdict = node(EntityKind.VERDICT, revision_id, candidate.outcome, revision=revision_id)
        if revision_id in revisions:
            edge(verdict, revisions[revision_id], "adjudicates")
        for claim in candidate.argumentation.arguments:
            kind = EntityKind.CLAIM if ":claim:" in claim.id else EntityKind.ARGUMENT
            arguments[claim.id] = node(kind, claim.id, claim.claim, claim.label, revision_id)
        for link in candidate.argumentation.links:
            source = arguments.get(link.source) or evidence.get(link.source)
            target = arguments.get(link.target)
            if source and target:
                edge(source, target, link.kind)
        for step in candidate.policy_reasoning.steps:
            if step.tag != "+D" or not step.rules:
                continue
            key = fingerprint(step.model_dump(mode="json"))
            derived = node(EntityKind.DERIVATION, f"{revision_id}:{key}", step.literal, step.tag, revision_id)
            edge(derived, verdict, "recorded_for")
            for rule in step.rules:
                edge(derived, node(EntityKind.POLICY, rule, rule), "applies_rule")
    filing_nodes = {item.id: node(EntityKind.FILING, item.id, item.statement, item.kind) for item in filings}
    filing_targets = {"revision": revisions, "evidence": evidence, "argument": arguments, "filing": filing_nodes}
    for filing in filings:
        if (target := filing_targets[filing.target_kind].get(filing.target_id)) is not None:
            edge(filing_nodes[filing.id], target, filing.kind)
    return TrialGraphView(trial_id=prefix, nodes=tuple(nodes.values()), edges=tuple(edges))
