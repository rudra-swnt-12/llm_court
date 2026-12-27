"""Typed owner trial graph. Advisory outputs never set a judicial outcome."""

from collections.abc import Callable
from difflib import unified_diff
from itertools import pairwise
from typing import Literal, TypedDict

from langchain_core.runnables import RunnableLambda
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, ConfigDict, TypeAdapter

from app.court.deliberation import Deliberation, judge_candidates
from app.court.disputes import case_arguments
from app.court.lex import LexContext, Precedent, context_for
from app.court.policy import POLICY_VERSION, apply_policy
from app.court.provenance import derive_provenance
from app.court.reliability import ReliabilitySnapshot
from app.court.verdict import GateStatus, Outcome, adjudicate
from app.investigations.advisory import LegacyAdvice
from app.investigations.contracts import InvestigationRequest, Mode, TrialProfile
from app.investigations.ledger import (
    CriterionVersion,
    EvidenceRecord,
    Revision,
    TrialEnvelope,
    record_verification,
    resolve_gates,
)
from app.verification.boundary import (
    Verification,
    propose_boundary_repair,
    verify_boundary,
)
from app.verification.isolation import DisabledIsolation, ExecutionRequest
from app.verification.locals_profile import PROFILE
from app.verification.predicate import verify_profile
from app.verification.symbolic import prove_affine_locals, prove_boundary

type ResearchAblation = Literal["none", "lex_policy", "defeasible", "argumentation", "symbolic"]


class GraphInputs(BaseModel):
    model_config = ConfigDict(frozen=True)

    request: InvestigationRequest
    trial: TrialEnvelope | None = None
    precedents: tuple[Precedent, ...] = ()
    profiles: tuple[ReliabilitySnapshot, ...] = ()
    legacy_advice: LegacyAdvice | None = None
    counterfactuals: bool = True
    live_trial: bool = False
    assessment_purpose: str = "development"
    research_ablation: ResearchAblation = "none"


class Examination(BaseModel):
    criterion: CriterionVersion
    additional: tuple[CriterionVersion, ...]
    inputs: int
    verifier: str


class Drafts(BaseModel):
    sources: tuple[str, ...]
    generated: bool


class Forensics(BaseModel):
    revisions: tuple[Revision, ...]
    reports: tuple[Verification, ...]
    evidence: tuple[EvidenceRecord, ...]


class Challenge(BaseModel):
    revision_id: str
    gate_id: str
    status: GateStatus
    evidence_ids: tuple[str, ...]


class JuryRoute(BaseModel):
    selected: bool
    reason: str
    call_cap: int
    required_calls: int
    factors: tuple[str, ...]


class Repair(BaseModel):
    checked: Forensics
    patch: str | None = None
    note: str | None = None


class ArchivistRecord(BaseModel):
    knowledge: LexContext
    profiles: tuple[ReliabilitySnapshot, ...]


class NodeUpdate(TypedDict, total=False):
    archived: ArchivistRecord
    exam: Examination
    drafts: Drafts
    checked: Forensics
    challenges: tuple[Challenge, ...]
    repair: Repair
    jury_route: JuryRoute
    jury: Deliberation | None
    final: dict


class GraphState(NodeUpdate):
    inputs: GraphInputs
    scope: TrialEnvelope


NODE_UPDATE = TypeAdapter(NodeUpdate)
Node = Callable[[GraphState], NodeUpdate]
Checkpoint = Callable[[str, Callable[[], dict]], dict]


def archivist(state: GraphState) -> NodeUpdate:
    scope, inputs = state["scope"], state["inputs"]
    criterion = scope.criterion.value
    if inputs.research_ablation == "lex_policy":
        return {"archived": ArchivistRecord(
            knowledge=LexContext(scope="research-ablation", policy_ids=(), edges=(), precedents=()),
            profiles=inputs.profiles,
        )}
    return {"archived": ArchivistRecord(
        knowledge=context_for(
            scope.id, criterion.function, criterion.first_input, criterion.last_input, criterion.inclusive_upper,
            policy_only=inputs.request.mode is Mode.POLICY_REVIEW, precedents=inputs.precedents,
            additional_criteria=tuple(item.digest for item in scope.additional_criteria),
        ),
        profiles=inputs.profiles,
    )}


def examiner(state: GraphState) -> NodeUpdate:
    confirmed = state["scope"].criterion
    return {"exam": Examination(
        criterion=confirmed, additional=state["scope"].additional_criteria, inputs=sum(
            item.value.last_input - item.value.first_input + 1
            for item in (confirmed, *state["scope"].additional_criteria)
        ),
        verifier=confirmed.verifier_profile,
    )}


def candidate_sources(request: InvestigationRequest) -> tuple[str, ...]:
    if request.mode is Mode.GENERATE:
        criterion = request.criterion
        return (f"def {criterion.function}(value):\n    return value <= {criterion.inclusive_upper}\n",)
    return request.candidates


def defense(state: GraphState) -> NodeUpdate:
    request = state["inputs"].request
    return {"drafts": Drafts(sources=candidate_sources(request), generated=request.mode is Mode.GENERATE)}


def verify_source(state: GraphState, source: str, index: int, parent_id: str | None = None):
    request = state["inputs"].request
    scope = state["scope"]
    criterion = state["exam"].criterion.value
    revision_id = f"REV-{index:03d}"
    report = (
        verify_boundary(source, revision_id, criterion, policy_review=True) if request.mode is Mode.POLICY_REVIEW
        else verify_profile(source, revision_id, criterion, request.verifier_profile)
    )
    revision = Revision(
        id=revision_id, source=source, content_hash=report.content_hash,
        source_path=request.source_path if index == 1 or request.mode is Mode.REPAIR else None, parent_id=parent_id,
    )
    records = record_verification(scope, revision, report)
    gates = resolve_gates(scope, revision, report.gates, records)
    all_evidence = report.evidence
    for position, extra in enumerate(state["exam"].additional, start=2):
        selected = scope.model_copy(update={"criterion": extra, "additional_criteria": ()})
        original = verify_profile(source, revision_id, extra.value, request.verifier_profile)
        prefix = f"C{position}:"
        mapping = {item.id: f"{revision_id}:{prefix}{item.id.split(':', 1)[-1]}" for item in original.evidence}
        annotated = original.model_copy(update={
            "evidence": tuple(item.model_copy(update={"id": mapping[item.id]}) for item in original.evidence),
            "gates": tuple(gate.model_copy(update={
                "evidence_ids": tuple(mapping[identifier] for identifier in gate.evidence_ids),
            }) for gate in original.gates),
        })
        observations = record_verification(selected, revision, annotated)
        resolved = resolve_gates(selected, revision, annotated.gates, observations)
        gates += tuple(gate.model_copy(update={"id": prefix + gate.id, "label": f"Criterion {position} · {gate.label}"})
                       for gate in resolved if gate.id == "boundary")
        records += tuple(item.model_copy(update={"gate_id": prefix + item.gate_id})
                         for item in observations if item.gate_id != "syntax")
        all_evidence += tuple(item for item in annotated.evidence if not item.id.endswith(":syntax"))
    report = report.model_copy(update={"gates": gates, "evidence": all_evidence, "outcome": adjudicate(gates)})
    return revision, report, records


def forensic(state: GraphState) -> NodeUpdate:
    checked = [
        verify_source(state, source, index)
        for index, source in enumerate(state["drafts"].sources, start=1)
    ]
    return {"checked": Forensics(
        revisions=tuple(revision for revision, _, _ in checked),
        reports=tuple(report for _, report, _ in checked),
        evidence=tuple(item for _, _, evidence in checked for item in evidence),
    )}


def prosecutor(state: GraphState) -> NodeUpdate:
    return {"challenges": tuple(
        Challenge(revision_id=report.revision_id, gate_id=gate.id, status=gate.status, evidence_ids=gate.evidence_ids)
        for report in state["checked"].reports for gate in report.gates
        if gate.status in (GateStatus.FAIL, GateStatus.UNKNOWN)
    )}


def repair(state: GraphState) -> NodeUpdate:
    checked = state["checked"]
    if state["inputs"].request.mode is not Mode.REPAIR:
        return {"repair": Repair(checked=checked)}
    original = checked.revisions[0]
    repaired = propose_boundary_repair(original.source, state["exam"].criterion.value, checked.reports[0])
    if repaired is None:
        return {"repair": Repair(checked=checked, note="The verified case did not support an automatic boundary repair.")}
    diff = unified_diff(
        original.source.splitlines(keepends=True), repaired.splitlines(keepends=True),
        fromfile="original.py", tofile="repaired.py",
    )
    patch = "".join(line if line.endswith("\n") else f"{line}\n\\ No newline at end of file\n" for line in diff)
    revision, report, records = verify_source(state, repaired, 2, original.id)
    return {"repair": Repair(
        patch=patch, checked=Forensics(
            revisions=(*checked.revisions, revision), reports=(*checked.reports, report),
            evidence=(*checked.evidence, *records),
        ),
    )}


def route_jury(state: GraphState) -> NodeUpdate:
    request = state["inputs"].request
    inputs = state["exam"].inputs
    challenges = state["challenges"]
    unknown = any(item.status is GateStatus.UNKNOWN for item in challenges)
    verified_failure = any(item.status is GateStatus.FAIL for item in challenges)
    competing = len(state["checked"].revisions) > 1
    complexity = inputs >= 48 or request.verifier_profile != "comparison"
    factors = tuple(name for name, active in (
        ("verification_unknown", unknown), ("verified_failure", verified_failure), ("competing_candidates", competing),
        ("complexity", complexity), ("advisory_attached", state["inputs"].legacy_advice is not None),
    ) if active)
    demanded = (
        request.offline_deliberation or request.trial_profile in (TrialProfile.HIGH_COURT, TrialProfile.CUSTOM)
        or (request.trial_profile is TrialProfile.STANDARD and bool(factors))
    )
    calls = 6 if state["inputs"].counterfactuals else 2
    cap = request.advisory_call_cap if request.advisory_call_cap is not None else 6
    if state["inputs"].live_trial:
        reason = "Live-authorized trial. See the separate live receipt for Jury activity."
    elif request.mode is Mode.POLICY_REVIEW:
        reason = "The offline jury only reviews functional criteria."
    elif not demanded:
        reason = "The selected profile and observed risk, complexity, uncertainty and disagreement did not require jury review."
    elif cap < calls:
        reason = "The bounded advisory budget does not cover a complete blinded comparison."
    else:
        return {"jury_route": JuryRoute(
            selected=True, reason="The selected profile or observed trial factors requested a full offline jury.",
            call_cap=cap, required_calls=calls, factors=factors,
        )}
    return {"jury_route": JuryRoute(selected=False, reason=reason, call_cap=cap, required_calls=calls, factors=factors)}


def jury(state: GraphState) -> NodeUpdate:
    inputs = state["inputs"]
    return {"jury": judge_candidates(
        state["scope"].id, state["exam"].criterion.value, state["repair"].checked.revisions,
        state["archived"].profiles, purpose=inputs.assessment_purpose, counterfactuals=inputs.counterfactuals,
    )}


def select_jury(state: GraphState) -> str:
    return "jury" if state["jury_route"].selected else "judge"


def judge(state: GraphState) -> NodeUpdate:
    inputs, scope = state["inputs"], state["scope"]
    request, criterion = inputs.request, state["exam"].criterion.value
    knowledge, checked = state["archived"].knowledge, state["repair"].checked
    deliberation = state.get("jury")
    outcome_candidates = []
    result: dict = {"knowledge": knowledge.model_dump(mode="json")}
    if request.mode is Mode.POLICY_REVIEW:
        result["policy_version"] = request.policy_version
    if state["repair"].patch is not None:
        result["patch"] = state["repair"].patch
    if state["repair"].note is not None:
        result["repair_note"] = state["repair"].note
    if deliberation is not None:
        result["deliberation"] = deliberation.model_dump(mode="json")
    for revision, report in zip(checked.revisions, checked.reports, strict=True):
        symbolic = None
        if request.mode is not Mode.POLICY_REVIEW and inputs.research_ablation != "symbolic":
            symbolic = (prove_affine_locals(revision.source, criterion, report) if request.verifier_profile == PROFILE
                        else prove_boundary(revision.source, criterion))
        isolation = DisabledIsolation().verify(ExecutionRequest(
            run_id=f"{scope.id}:{revision.id}:runtime", trial_id=scope.id, revision_id=revision.id,
            content_hash=revision.content_hash, criterion_digest=scope.criterion.digest,
        ))
        assessments = tuple(
            item for item in deliberation.judgements if item.revision_id == revision.id
        ) if deliberation else ()
        arguments = case_arguments(revision.id, report.gates, assessments) if (
            inputs.research_ablation != "argumentation"
        ) else {"arguments": [], "links": [], "objections": []}
        proof = () if inputs.research_ablation == "defeasible" else apply_policy(
            knowledge, report.gates, advisory_dissent=bool(arguments["objections"]),
            assessment_sensitive=any(item.sensitivity or item.noise_flip for item in assessments),
        )
        policy_resolved = any(step.tag == "+D" and step.literal == "policy_applied" for step in proof)
        report = report.model_copy(update={"outcome": adjudicate(report.gates, unresolved_dispute=not policy_resolved)})
        outcome_candidates.append({
            **report.model_dump(mode="json"), "source": revision.source, "source_path": revision.source_path,
            "provenance": derive_provenance(report), "argumentation": arguments,
            "symbolic": symbolic.model_dump(mode="json") if symbolic else None,
            "isolation": isolation.model_dump(mode="json"),
            "policy_reasoning": {"version": POLICY_VERSION, "steps": [step.model_dump(mode="json") for step in proof]},
        })
    result["candidates"] = outcome_candidates
    result["challenges"] = [item.model_dump(mode="json") for item in state["challenges"]]
    if inputs.legacy_advice:
        if checked.revisions[0].content_hash != inputs.legacy_advice.source_hash:
            raise ValueError("Legacy advice references a different source revision.")
        result["legacy_advice"] = inputs.legacy_advice.model_dump(mode="json")
    if inputs.trial is not None:
        route = state["jury_route"]
        links = [("lex", "criteria"), ("criteria", "defense"), ("defense", "forensic"),
                 ("forensic", "prosecutor"), ("prosecutor", "repair"), ("repair", "judge")]
        if deliberation:
            links.extend([("repair", "jury"), ("jury", "judge")])
        activity = [
            ("lex", "Lex", "Inferred policy applicability and selected eligible precedents."),
            ("criteria", "Examiner", "Confirmed the bounded verification plan."),
            ("defense", "Defense", "Constructed a bounded candidate." if state["drafts"].generated
             else "Preserved the submitted candidate source."),
            ("forensic", "Forensic Expert", "Verified the declared properties of the submitted revisions."),
            ("prosecutor", "Prosecutor", "Recorded failed or unresolved gates and their evidence references."),
            ("repair", "Repair", "Verified a derived revision." if state["repair"].patch else "No derived revision."),
            ("jury", "Jury", "Locked synthetic assessments." if deliberation else route.reason),
            ("judge", "Deterministic adjudicator", "Applied policy and resolved evidence gates."),
        ]
        result["route"] = {
            "profile": request.trial_profile.value,
            "judicial_policy": route.model_dump(mode="json"),
            "edges": [{"source": source, "target": target, "kind": "trial_stage"} for source, target in links],
            "activity": [
                {"id": node, "actor": actor, "state": "skipped" if (
                    (node == "jury" and not deliberation) or (node == "repair" and not state["repair"].patch)
                ) else "completed", "summary": summary}
                for node, actor, summary in activity
            ],
        }
        result["ledger"] = {
            "revisions": [revision.model_dump(mode="json") for revision in checked.revisions],
            "evidence": [item.model_dump(mode="json") for item in checked.evidence],
        }
    if request.mode is Mode.COMPARE:
        passed = [report["revision_id"] for report in outcome_candidates if report["outcome"] == Outcome.ACQUITTED]
        failed = sum(report["outcome"] == Outcome.REVISION_REQUIRED for report in outcome_candidates)
        preference = None
        if len(passed) == 1 and failed == len(outcome_candidates) - 1:
            preference = passed[0]
            summary = "One candidate passed the declared checks and all others failed a mandatory check."
        elif len(passed) == len(outcome_candidates):
            summary = "All candidates passed the declared checks. The evidence supports no preference."
        elif failed == len(outcome_candidates):
            summary = "Every candidate failed a mandatory check."
        else:
            summary = "The available evidence supports no preference."
        result["comparison"] = {"preferred_revision": preference, "summary": summary}
    return {"final": result}


def run_graph(inputs: GraphInputs, checkpoint: Checkpoint | None = None, advisory: Callable[[str], None] | None = None) -> dict:
    if inputs.research_ablation != "none" and (
        checkpoint is not None or not inputs.assessment_purpose.startswith("experiment-")
    ):
        raise ValueError("Research ablations are confined to offline experiments.")
    if advisory is not None:
        inputs = inputs.model_copy(update={"live_trial": True})
    request = inputs.request
    scope = inputs.trial or TrialEnvelope(
        id="offline", case_id="offline", mode=request.mode,
        criterion=CriterionVersion.confirmed(request.criterion, 1, request.policy_version, request.verifier_profile),
        additional_criteria=tuple(
            CriterionVersion.confirmed(item, 1, request.policy_version, request.verifier_profile)
            for item in request.additional_criteria
        ),
    )
    if (
        scope.mode != request.mode or scope.criterion.value != request.criterion or scope.criterion.policy_version != request.policy_version
        or scope.criterion.verifier_profile != request.verifier_profile
        or tuple(item.value for item in scope.additional_criteria) != request.additional_criteria
        or any(item.verifier_profile != request.verifier_profile for item in scope.additional_criteria)
    ):
        raise ValueError("Verification requires the exact confirmed criterion.")

    def stage(name: str, run: Node) -> RunnableLambda[GraphState, NodeUpdate]:
        def invoke(state: GraphState) -> NodeUpdate:
            def execute() -> NodeUpdate:
                update = {} if name == "jury" and not state["jury_route"].selected else run(state)
                if advisory is not None:
                    advisory(name)
                return update

            if checkpoint is None:
                return execute()
            return NODE_UPDATE.validate_python(checkpoint(name, lambda: NODE_UPDATE.dump_python(execute(), mode="json")))
        return RunnableLambda(invoke)

    graph = StateGraph(GraphState)
    sequence = (
        ("archivist", archivist), ("examiner", examiner), ("defense", defense), ("forensic", forensic),
        ("prosecutor", prosecutor), ("repair", repair), ("routing", route_jury),
    )
    for name, function in (*sequence, ("jury", jury), ("judge", judge)):
        graph.add_node(name, stage(name, function))
    graph.add_edge(START, sequence[0][0])
    for (source, _), (target, _) in pairwise(sequence):
        graph.add_edge(source, target)
    if advisory is None:
        graph.add_conditional_edges("routing", select_jury, {"jury": "jury", "judge": "judge"})
    else:
        graph.add_edge("routing", "jury")
    graph.add_edge("jury", "judge")
    graph.add_edge("judge", END)
    return graph.compile().invoke({"inputs": inputs, "scope": scope})["final"]
