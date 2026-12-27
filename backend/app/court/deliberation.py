"""Offline blinded research runs with independently scheduled synthetic assessors."""

from collections import Counter
from dataclasses import dataclass
from math import sqrt
from random import Random

from pydantic import BaseModel, ConfigDict

from app.court.reliability import ReliabilitySnapshot, snapshot
from app.investigations.ledger import Revision, fingerprint
from app.services.gateway import (
    Assessment,
    AssessmentBundle,
    BlindCandidate,
    BlindRequest,
    Decision,
    Gateway,
    ModelRef,
    TrialBudget,
)
from app.verification.boundary import BoundaryCriterion
from app.verification.symbolic import prove_boundary


@dataclass(frozen=True)
class SimulatedJuror:
    model: ModelRef

    def assess(self, request: BlindRequest) -> AssessmentBundle:
        criterion = BoundaryCriterion.model_validate(request.criterion)
        assessments = []
        for candidate in request.candidates:
            certificate = prove_boundary(candidate.source, criterion)
            signal = certificate.status
            if self.model.family == "fixture-framing" and request.presentation == "formal-summary" and signal == "REFUTED":
                signal = "PROVED"
            decisions = {"PROVED": Decision.SUPPORT, "REFUTED": Decision.OBJECT}
            assessments.append(Assessment(
                alias=candidate.alias, decision=decisions.get(signal, Decision.ABSTAIN),
                reason="Synthetic assessor behavior recorded under the offline protocol.",
            ))
        return AssessmentBundle(assessments=tuple(assessments))


MODELS = (
    ModelRef(provider="offline-fixture", name="checked-shape", version="1", family="fixture-check", synthetic=True),
    ModelRef(provider="offline-fixture", name="framing-sensitive", version="1", family="fixture-framing", synthetic=True),
)


class Judgement(BaseModel):
    model_config = ConfigDict(frozen=True)

    revision_id: str
    assessor: str
    decision: Decision
    baseline_repeat: Decision
    counterfactual: Decision
    sensitivity: bool
    noise_flip: bool


class Deliberation(BaseModel):
    model_config = ConfigDict(frozen=True)

    protocol: str = "blinded-boundary/v1"
    synthetic: bool = True
    disclosure: str = "LOCKED"
    seed: int
    substantive_hash: str
    presentations: tuple[str, ...]
    judgements: tuple[Judgement, ...]
    profiles: tuple[ReliabilitySnapshot, ...]
    metrics: dict
    usage: dict[str, int]
    mitigation: str


def wilson(success: int, total: int) -> tuple[float, float] | None:
    if not total:
        return None
    z = 1.959963984540054
    p = success / total
    correction = 1 + z * z / total
    center = (p + z * z / (2 * total)) / correction
    radius = z / correction * sqrt((p * (1 - p) + z * z / (4 * total)) / total)
    return max(0, center - radius), min(1, center + radius)


def substantive_hash(request: BlindRequest) -> str:
    return fingerprint({"criterion": request.criterion, "sources": sorted(item.source for item in request.candidates)})


def judge_candidates(
    trial_id: str,
    criterion: BoundaryCriterion,
    revisions: tuple[Revision, ...],
    profiles: tuple[ReliabilitySnapshot, ...] = (),
    *,
    purpose: str = "development",
    counterfactuals: bool = True,
) -> Deliberation:
    seed = int(fingerprint({"trial": trial_id})[:12], 16)
    rng = Random(seed)
    frozen_profiles = profiles or tuple(snapshot(model, ()) for model in MODELS)
    gateway = Gateway(TrialBudget(max_calls=len(MODELS) * 3, max_input_bytes=1_000_000), purpose=purpose)
    judgements = []
    first_hash = ""
    criteria = criterion.model_dump(mode="json")
    presentations = ("neutral", "neutral", "formal-summary") if counterfactuals else ("neutral",)
    for index, model in enumerate(MODELS, 1):
        order = list(revisions)
        rng.shuffle(order)
        aliases = {f"C{position}": revision.id for position, revision in enumerate(order, 1)}
        blind = tuple(BlindCandidate(alias=alias, source=revision.source) for alias, revision in zip(aliases, order, strict=True))
        baseline = BlindRequest(criterion=criteria, candidates=blind, presentation="neutral")
        transformed = baseline.model_copy(update={"presentation": "formal-summary"})
        first_hash = substantive_hash(baseline)
        if (transformed.model_dump(exclude={"presentation"}) != baseline.model_dump(exclude={"presentation"})
                or substantive_hash(transformed) != first_hash):
            raise ValueError("Counterfactual changed substantive material.")
        provider = SimulatedJuror(model)
        primary = gateway.assess(provider, baseline)
        repeat = gateway.assess(provider, baseline) if counterfactuals else primary
        alternate = gateway.assess(provider, transformed) if counterfactuals else primary
        repeated = {item.alias: item.decision for item in repeat.assessments}
        altered = {item.alias: item.decision for item in alternate.assessments}
        if set(aliases) != set(repeated) or set(aliases) != set(altered):
            raise ValueError("Blinded observation aliases do not match the revision inventory.")
        for assessment in primary.assessments:
            judgements.append(Judgement(
                revision_id=aliases[assessment.alias], assessor=f"J{index}", decision=assessment.decision,
                baseline_repeat=repeated[assessment.alias], counterfactual=altered[assessment.alias],
                sensitivity=assessment.decision != altered[assessment.alias],
                noise_flip=assessment.decision != repeated[assessment.alias],
            ))
    pairs = len(judgements) if counterfactuals else 0
    flips = sum(item.sensitivity for item in judgements)
    noise = sum(item.noise_flip for item in judgements)
    families = Counter(profile.model.family for profile in frozen_profiles)
    weights = {
        f"J{index}": profile.weight / families[profile.model.family]
        for index, profile in enumerate(frozen_profiles, 1)
    }
    scores = {revision.id: 0.0 for revision in revisions}
    for item in judgements:
        if not item.sensitivity and not item.noise_flip:
            direction = {Decision.SUPPORT: 1, Decision.OBJECT: -1, Decision.ABSTAIN: 0}[item.decision]
            scores[item.revision_id] += direction * weights[item.assessor]
    mitigation = "ABSTAIN_FROM_SENSITIVE_ASSESSMENTS" if flips or noise else "NO_MITIGATION_TRIGGERED"
    return Deliberation(
        seed=seed, substantive_hash=first_hash, presentations=presentations,
        judgements=tuple(judgements), profiles=frozen_profiles,
        metrics={
            "pairs": pairs, "counterfactual_flips": flips, "unchanged_flips": noise,
            "counterfactual_interval_95": wilson(flips, pairs), "unchanged_interval_95": wilson(noise, pairs),
            "interval_interpretation": "Descriptive Wilson intervals. Repeated candidates may be correlated.",
            "weighted_advisory_scores": scores, "semantic_validation": "MATCHED_SOURCE_AND_CRITERION_HASH",
        },
        usage=gateway.budget.usage(), mitigation=mitigation,
    )
