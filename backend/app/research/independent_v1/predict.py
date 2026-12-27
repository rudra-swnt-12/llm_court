"""Read-only adapters over production mechanisms and explicit offline comparison arms."""

from time import process_time_ns
from typing import Literal

from pydantic import Field

from app.court.argumentation import ArgumentLabel, Rebuttal, grounded_labels
from app.court.defeasible import RuleKind, evaluate
from app.court.deliberation import MODELS, Deliberation, Judgement, SimulatedJuror
from app.court.lex import COURT, LexContext, words
from app.court.policy import apply_policy
from app.court.verdict import Gate, GateStatus, Outcome, adjudicate
from app.investigations.agent_graph import GraphInputs, run_graph
from app.investigations.contracts import InvestigationRequest, Mode, TrialProfile
from app.investigations.ledger import CriterionVersion, TrialEnvelope
from app.services.gateway import (
    BlindCandidate,
    BlindRequest,
    Decision,
    Gateway,
    TrialBudget,
)
from app.verification.boundary import BOUNDARY_POLICY, Verification, verify_boundary
from app.verification.predicate import verify_predicate
from app.verification.symbolic import BoundaryCertificate, prove_boundary

from .contracts import (
    VERSION,
    Contract,
    Digest,
    InputBundle,
    Scenario,
    Split,
    digest,
    sha,
)


class VerificationRow(Contract):
    revision: str
    source_sha256: Digest
    gates: tuple[Gate, ...]
    outcome: Outcome


class PolicyRow(Contract):
    conclusions: tuple[str, ...]
    witnesses: tuple[str, ...]


class GraphRow(Contract):
    labels: dict[str, ArgumentLabel]
    attacks: tuple[tuple[str, str], ...]
    evidence_links: dict[str, tuple[str, ...]]


class Prediction(Contract):
    case_id: str
    family: str
    verdicts: dict[str, tuple[VerificationRow, ...]]
    applicable: dict[str, tuple[str, ...]]
    retrieval: dict[str, tuple[str, ...]]
    policy: dict[str, PolicyRow]
    certificates: dict[str, BoundaryCertificate]
    argumentation: dict[str, GraphRow]
    judgements: tuple[Judgement, ...]
    advisory: dict[str, tuple[Decision, ...]]
    synthetic_calls: dict[str, int]
    cpu_ns: dict[str, int]


class PredictionBundle(Contract):
    version: str = VERSION
    split: Split
    input_digest: Digest
    protocol_digest: Digest
    commit: str
    synthetic: bool = True
    provider_calls: Literal[0] = 0
    provider_tokens: Literal[0] = 0
    cases: tuple[Prediction, ...] = Field(min_length=1, max_length=120)


def verification_row(value: Verification) -> VerificationRow:
    return VerificationRow(revision=value.revision_id, source_sha256=value.content_hash, gates=value.gates,
                           outcome=value.outcome)


def policy_row(case: Scenario, arm: str) -> PolicyRow:
    if arm == "fixed-priority":
        applicable = [r for r in case.rules if set(r.premises) <= set(case.facts) and r.kind != RuleKind.DEFEATER]
        if not applicable:
            return PolicyRow(conclusions=(), witnesses=())
        weaker = {low for high, low in case.priorities if any(rule.id == high for rule in applicable)}
        chosen = min(applicable, key=lambda r: (r.kind != RuleKind.STRICT, r.id in weaker, r.id))
        tags = ("+D", "+d") if chosen.kind == RuleKind.STRICT else ("+d",)
        return PolicyRow(conclusions=tuple(f"{tag} {chosen.conclusion}" for tag in tags), witnesses=(chosen.id,))
    rules = case.rules if arm == "defeasible" else tuple(r for r in case.rules if r.kind == RuleKind.STRICT)
    priorities = case.priorities if arm == "defeasible" else ()
    steps = tuple(s for s in evaluate(frozenset(case.facts), rules, priorities)
                  if s.tag.startswith("+") and s.literal in {case.policy_query, f"~{case.policy_query}"})
    return PolicyRow(conclusions=tuple(sorted(f"{s.tag} {s.literal}" for s in steps)),
                     witnesses=tuple(sorted({rule for s in steps for rule in s.rules})))


def graph_row(case: Scenario, arm: str) -> GraphRow:
    attacks = tuple((e.source, e.target) for e in case.edges if e.kind != "support")
    args = case.arguments
    if arm == "flat-evidence":
        return GraphRow(labels={a.id: ArgumentLabel.IN for a in args if a.evidence_ids},
                        attacks=(), evidence_links={a.id: a.evidence_ids for a in args})
    if arm == "unfiltered-grounded":
        args = tuple(a.model_copy(update={"evidence_rank": 0}) for a in args)
    ranks = {a.id: a.evidence_rank for a in args}
    return GraphRow(
        labels=grounded_labels(args, tuple(Rebuttal(source=s, target=t) for s, t in attacks)),
        attacks=tuple((s, t) for s, t in attacks if ranks[s] <= ranks[t]),
        evidence_links={a.id: a.evidence_ids for a in args},
    )


def advisory_vote(judgements: tuple[Judgement, ...], revision: str, *, filter_sensitivity: bool,
                  weights: dict[str, float] | None = None) -> Decision:
    directions = {Decision.SUPPORT: 1, Decision.OBJECT: -1, Decision.ABSTAIN: 0}
    score = sum(directions[item.decision] * (weights or {}).get(item.assessor, 1.0)
                for item in judgements if item.revision_id == revision
                and not (filter_sensitivity and (item.sensitivity or item.noise_flip)))
    return Decision.SUPPORT if score > 0 else Decision.OBJECT if score < 0 else Decision.ABSTAIN


def integrated_verdicts(result: dict, case: Scenario) -> tuple[VerificationRow, ...]:
    rows = []
    for report, candidate in zip(result["candidates"], case.candidates, strict=True):
        gates = tuple(Gate.model_validate(gate) for gate in report["gates"])
        outcome, revision = Outcome(report["outcome"]), report["revision_id"]
        unsafe_acquittal = outcome == Outcome.ACQUITTED and not any(gate.mandatory for gate in gates)
        wrong_binding = revision != candidate.revision or sha(candidate.source.encode()) != report["content_hash"]
        verified_failure = any(gate.mandatory and gate.status == GateStatus.FAIL and gate.evidence_ids for gate in gates)
        unsafe_acquittal |= outcome == Outcome.ACQUITTED and any(
            gate.mandatory and (gate.status != GateStatus.PASS or not gate.evidence_ids) for gate in gates
        )
        if wrong_binding or unsafe_acquittal or (verified_failure and outcome != Outcome.REVISION_REQUIRED):
            raise ValueError("Integrated verdict violated the source binding or deterministic authority.")
        rows.append(VerificationRow(revision=revision, source_sha256=report["content_hash"], gates=gates, outcome=outcome))
    return tuple(rows)


def predict_case(case: Scenario) -> Prediction:
    commits = case.candidates
    timings = {}
    start = process_time_ns()
    bounded = tuple(verification_row(verify_boundary(c.source, c.revision, case.criterion)) for c in commits)
    timings["bounded"] = process_time_ns() - start
    start = process_time_ns()
    extended = tuple(verification_row(verify_predicate(c.source, c.revision, case.criterion)) for c in commits)
    timings["extended"] = process_time_ns() - start

    law = COURT.PureBoundaryShape if case.policy_only else COURT.RequiredBoundaryEvidence
    static_context = LexContext(policy_ids=(str(law),), scope="static-baseline", edges=(), precedents=())
    start = process_time_ns()
    static = tuple(item.model_copy(update={"outcome": adjudicate(
        item.gates, unresolved_dispute=not any(
            s.tag == "+D" and s.literal == "policy_applied" for s in apply_policy(static_context, item.gates)
        ),
    )}) for item in (bounded if case.policy_only else extended))
    timings["static_policy_overlay"] = process_time_ns() - start

    mode = Mode.POLICY_REVIEW if case.policy_only else Mode.COMPARE if len(commits) > 1 else Mode.AUDIT
    profile: Literal["comparison", "predicate"] = "comparison" if case.policy_only else "predicate"
    request = InvestigationRequest(
        mode=mode, criterion=case.criterion, candidates=tuple(c.source for c in commits),
        policy_version=BOUNDARY_POLICY if case.policy_only else None, verifier_profile=profile,
        offline_deliberation=not case.policy_only, trial_profile=TrialProfile.HIGH_COURT,
    )
    trial = TrialEnvelope(
        id=case.case_id, case_id=case.case_id, mode=mode,
        criterion=CriterionVersion.confirmed(case.criterion, 1, request.policy_version, profile),
    )
    start = process_time_ns()
    result = run_graph(GraphInputs(request=request, trial=trial, precedents=case.precedents,
                                  assessment_purpose="experiment-independent-v1"))
    timings["integrated"] = process_time_ns() - start
    integrated = integrated_verdicts(result, case)
    start = process_time_ns()
    no_symbolic = run_graph(GraphInputs(
        request=request, trial=trial, precedents=case.precedents, assessment_purpose="experiment-independent-v1",
        research_ablation="symbolic",
    ))
    timings["without_symbolic"] = process_time_ns() - start
    without_symbolic = integrated_verdicts(no_symbolic, case)
    if without_symbolic != integrated or any(item["symbolic"] for item in no_symbolic["candidates"]):
        raise ValueError("Symbolic ablation changed authoritative adjudication or left a certificate enabled.")
    context = LexContext.model_validate(result["knowledge"])
    deliberation = Deliberation.model_validate(result["deliberation"]) if result.get("deliberation") else None
    if deliberation and (not deliberation.synthetic or deliberation.usage["external_calls"]):
        raise ValueError("Provider traffic is forbidden.")
    judgements = deliberation.judgements if deliberation else ()
    if not case.policy_only and len(judgements) != len(commits) * len(MODELS):
        raise ValueError("Synthetic comparisons lack complete paired observations.")
    lexical = tuple(p.evidence_id for p in sorted(
        (p for p in case.precedents if not case.policy_only
         and (p.first_input, p.last_input, p.inclusive_upper) ==
         (case.criterion.first_input, case.criterion.last_input, case.criterion.inclusive_upper)
         and words(p.function) & words(case.criterion.function)),
        key=lambda p: (-len(words(p.function) & words(case.criterion.function)), p.case_id, p.revision_id),
    )[:3])
    single = Gateway(TrialBudget(1, 100_000), purpose="experiment-independent-single")
    single_votes: tuple[Decision, ...] = ()
    if not case.policy_only:
        response = single.assess(
            SimulatedJuror(MODELS[0]), BlindRequest(
                criterion=case.criterion.model_dump(mode="json"),
                candidates=tuple(BlindCandidate(alias=f"C{i}", source=c.source) for i, c in enumerate(commits, 1)),
                presentation="neutral",
            ),
        )
        single_votes = tuple(item.decision for item in response.assessments)
    return Prediction(
        case_id=case.case_id, family=case.family,
        verdicts={"bounded": bounded, "extended": extended, "static-policy": static,
                  "integrated": integrated, "without-symbolic": without_symbolic},
        applicable={"inferred": context.policy_ids, "static": (str(law),), "no-entailment": tuple(edge.target for edge in context.edges
                                                              if edge.relationship == str(COURT.appliesPolicy)
                                                              and edge.origin == "asserted")},
        retrieval={"fused": tuple(hit.evidence_id for hit in context.precedents), "lexical": lexical, "no-precedent": ()},
        policy={arm: policy_row(case, arm) for arm in ("defeasible", "strict-only", "fixed-priority")},
        certificates={c.revision: prove_boundary(c.source, case.criterion) for c in commits if not case.policy_only},
        argumentation={arm: graph_row(case, arm) for arm in ("preferred", "unfiltered-grounded", "flat-evidence")},
        judgements=judgements,
        advisory={"single-simulated-advisor": single_votes, **{
            arm: tuple(advisory_vote(judgements, c.revision, filter_sensitivity=filtered) for c in commits)
            for arm, filtered in (("filter-sensitivity", True), ("ignore-sensitivity", False))
        }},
        synthetic_calls={"single-simulated-advisor": single.budget.completed,
                            "integrated": deliberation.usage["completed_calls"] if deliberation else 0,
                            "without-symbolic": no_symbolic.get("deliberation", {}).get("usage", {}).get("completed_calls", 0)},
        cpu_ns=timings,
    )


def predict(bundle: InputBundle, protocol_digest: str, commit: str) -> PredictionBundle:
    return PredictionBundle(split=bundle.split, input_digest=digest(bundle), protocol_digest=protocol_digest,
                            commit=commit, cases=tuple(predict_case(case) for case in bundle.cases))
