"""Published synthetic examples and explicit reference formulas. Candidate text is inert."""

from collections.abc import Callable

from app.court.argumentation import Argument, ArgumentLabel
from app.court.defeasible import Rule, RuleKind
from app.court.lex import COURT, Precedent
from app.court.verdict import Outcome
from app.verification.boundary import BoundaryCriterion

from .contracts import (
    ArgumentEdge,
    Candidate,
    CandidateGold,
    InputBundle,
    LabelBundle,
    Scenario,
    ScenarioGold,
    Split,
    TruthRow,
    digest,
    sha,
)

Generator = Callable[[int], tuple[str, Callable[[int], bool]]]


def bounded_lt(k: int) -> tuple[str, Callable[[int], bool]]:
    return f"return x < {k + 1}", lambda x: x <= k


def offset(k: int) -> tuple[str, Callable[[int], bool]]:
    return f"return x + 2 <= {k + 2}", lambda x: x <= k


def branched(k: int) -> tuple[str, Callable[[int], bool]]:
    return f"if x > {k}:\n        return False\n    return True", lambda x: x <= k


def empty_loop(k: int) -> tuple[str, Callable[[int], bool]]:
    return f"for unused in ():\n        pass\n    return x <= {k}", lambda x: x <= k


def bounded_le(k: int) -> tuple[str, Callable[[int], bool]]:
    return f"return x <= {k}", lambda x: x <= k


def reversed_order(k: int) -> tuple[str, Callable[[int], bool]]:
    return f"return {k + 1} > x", lambda x: x <= k


def conjunction(k: int) -> tuple[str, Callable[[int], bool]]:
    return f"return x <= {k} and x < {k + 2}", lambda x: x <= k


def local_assignment(k: int) -> tuple[str, Callable[[int], bool]]:
    return f"cutoff = {k}\n    return x <= cutoff", lambda x: x <= k


def pilot_fixtures(split: Split) -> tuple[InputBundle, LabelBundle]:
    if split == "development":
        patterns = (bounded_lt, offset, branched, empty_loop)
        count, start = 6, 1
    elif split == "calibration":
        patterns = (bounded_le, reversed_order, conjunction, local_assignment)
        # The direct comparison grammar requires a nonnegative literal AST constant.
        # Keep this calibration family eligible for synthetic probability diagnostics.
        count, start = 10, 260
    else:
        raise ValueError("Fixture generator supports development and calibration only.")

    inputs, labels = [], []
    for group, pattern in enumerate(patterns):
        for i in range(count):
            case, gold = make_case(group, pattern, i, start + group * 35 + i * 3)
            inputs.append(case)
            labels.append(gold)
    bundle = InputBundle(split=split, origin="synthetic-pilot", cases=tuple(inputs))
    return bundle, LabelBundle(
        split=split, input_digest=digest(bundle), provenance=bundle.origin,
        author="court-pilot-fixture", cases=tuple(labels),
    )


def make_case(group: int, pattern: Generator, variant: int, upper: int) -> tuple[Scenario, ScenarioGold]:
    name = pattern.__name__
    case_id = f"{name}-{variant + 1:02d}"
    domain = range(upper - 2, upper + 4)
    criterion = BoundaryCriterion(
        function="eligible", first_input=domain.start, last_input=domain.stop - 1, inclusive_upper=upper,
    )
    cutoff = upper + (0, -1, 1)[variant % 3]
    revisions = [cutoff]
    if group == 0 and variant % 3 == 1:
        revisions.append(upper if variant % 2 else upper + 1)
    candidates, gold = [], []
    for i, limit in enumerate(revisions, 1):
        body, reference = pattern(limit)
        source = f"def eligible(x):\n    {body}\n"
        revision = f"REV-{i:03d}"
        candidates.append(Candidate(revision=revision, source=source, parent="REV-001" if i > 1 else None))
        truth = tuple(TruthRow(input=x, observed=reference(x)) for x in domain)
        witness = next((r.input for r in truth if r.observed != (r.input <= upper)), None)
        outcome = (Outcome.INCONCLUSIVE if group == 3 else
                   Outcome.REVISION_REQUIRED if witness is not None else Outcome.ACQUITTED)
        gold.append(CandidateGold(
            revision=revision, source_sha256=sha(source.encode()), outcome=outcome, truth=truth, witness=witness,
            symbolic=("REFUTED" if witness is not None else "PROVED") if group == 0 else "UNSUPPORTED",
            explanation="Authored fixture formula enumerated over the closed domain. "
                        + ("The submitted shape intentionally falls outside the verifier." if group == 3
                           else "The expected requirement accepts through the inclusive upper limit."),
        ))

    references = (
        Precedent(case_id="a-unrelated", revision_id="R1", evidence_id="unrelated", evidence_label="PASS",
                  function="billing", first_input=domain.start, last_input=domain.stop - 1, inclusive_upper=upper),
        Precedent(case_id="b-relevant", revision_id="R1", evidence_id="relevant", evidence_label="PASS",
                  function="eligible", first_input=domain.start, last_input=domain.stop - 1, inclusive_upper=upper),
        Precedent(case_id="c-ineligible", revision_id="R1", evidence_id="ineligible", evidence_label="PASS",
                  function="eligible", first_input=domain.start, last_input=domain.stop - 1, inclusive_upper=upper + 1),
    )
    empty_retrieval = variant % 4 == 0
    precedents = references[2:] if empty_retrieval else references
    strict = Rule(id="mandatory", kind=RuleKind.STRICT, premises=("verified",), conclusion="hold")
    exception = Rule(id="exception", kind=RuleKind.DEFEASIBLE, premises=("exception",), conclusion="~hold")
    priorities: tuple[tuple[str, str], ...]
    policy: tuple[str, ...]
    witnesses: tuple[str, ...]
    if variant % 3 == 0:
        facts, rules, priorities = ("verified", "exception"), (strict, exception), ()
        policy, witnesses = ("+D hold", "+d hold"), ("mandatory",)
    elif variant % 3 == 1:
        ordinary = Rule(id="default", kind=RuleKind.DEFEASIBLE, premises=("verified",), conclusion="hold")
        facts, rules, priorities = ("verified", "exception"), (ordinary, exception), (("exception", "default"),)
        policy, witnesses = ("+d ~hold",), ("exception",)
    else:
        default = Rule(id="default", kind=RuleKind.DEFEASIBLE, premises=("verified",), conclusion="hold")
        facts, rules, priorities = ("verified", "exception"), (default, exception), ()
        policy, witnesses = (), ()

    evidence: dict[str, tuple[str, ...]] = {"a": ("A-source",), "b": ("B-source",), "c": ("C-source",)}
    ranks = (1, 3, 2) if variant % 3 == 0 else (2, 2, 2)
    arguments = tuple(Argument(id=key, claim=f"Claim {key}", evidence_ids=evidence[key], evidence_rank=rank)
                      for key, rank in zip(evidence, ranks, strict=True))
    support = ArgumentEdge(source="c", target="b", kind="support")
    edges = (ArgumentEdge(source="a", target="b", kind="attack"),
             ArgumentEdge(source="b", target="a", kind="undercut"), support)
    attacks = (("a", "b"),) if variant % 3 == 0 else (("a", "b"), ("b", "a"))
    graph_labels = dict(zip(evidence, (ArgumentLabel.IN, ArgumentLabel.OUT, ArgumentLabel.IN)
                            if variant % 3 == 0 else
                            (ArgumentLabel.UNDECIDED, ArgumentLabel.UNDECIDED, ArgumentLabel.IN), strict=True))
    return Scenario(
        case_id=case_id, family=name, origin=f"template-{name}", criterion=criterion, candidates=tuple(candidates),
        precedents=precedents, facts=facts, rules=rules, priorities=priorities,
        policy_query="hold", arguments=arguments, edges=edges,
    ), ScenarioGold(
        case_id=case_id, candidates=tuple(gold), policy_ids=(str(COURT.RequiredBoundaryEvidence),),
        eligible_evidence=() if empty_retrieval else ("unrelated", "relevant"),
        relevant_evidence=() if empty_retrieval else ("relevant",),
        policy_conclusions=policy, policy_witnesses=witnesses, argument_labels=graph_labels,
        successful_attacks=attacks, evidence_links=evidence,
    )
