"""Owner-facing read model for sealed intelligence artifacts."""

from pydantic import BaseModel

from app.court.defeasible import Step
from app.court.deliberation import Deliberation
from app.court.disputes import Link
from app.court.lex import LexContext
from app.investigations.advisory import LegacyAdvice
from app.investigations.agent_graph import JuryRoute
from app.investigations.ledger import TrialLedger
from app.verification.isolation import ExecutionReceipt
from app.verification.symbolic import BoundaryCertificate


class Activity(BaseModel):
    id: str
    actor: str
    state: str
    summary: str


class ExecutionEdge(BaseModel):
    source: str
    target: str
    kind: str


class Route(BaseModel):
    profile: str
    activity: tuple[Activity, ...]
    judicial_policy: JuryRoute | None = None
    edges: tuple[ExecutionEdge, ...] = ()


class ArgumentNode(BaseModel):
    id: str
    claim: str
    label: str
    authority: str
    evidence_ids: tuple[str, ...]


class Objection(BaseModel):
    id: str
    argument_id: str
    kind: str
    resolution: str


class ArgumentGraph(BaseModel):
    arguments: tuple[ArgumentNode, ...]
    links: tuple[Link, ...]
    objections: tuple[Objection, ...]


class PolicyProof(BaseModel):
    version: str
    steps: tuple[Step, ...]


class RevisionIntelligence(BaseModel):
    revision_id: str
    outcome: str
    argumentation: ArgumentGraph
    policy_reasoning: PolicyProof
    symbolic: BoundaryCertificate | None
    isolation: ExecutionReceipt | None = None


class InvestigationIntelligence(BaseModel):
    ledger: TrialLedger
    route: Route
    knowledge: LexContext
    candidates: tuple[RevisionIntelligence, ...]
    deliberation: Deliberation | None = None
    supersedes_id: str | None = None
    legacy_advice: LegacyAdvice | None = None
