"""Scoring has exclusive access to reference labels and never calls predictors."""

from collections import Counter, defaultdict
from math import log
from statistics import mean

from app.court.deliberation import MODELS
from app.court.reliability import snapshot
from app.court.verdict import Outcome
from app.services.gateway import Decision

from .contracts import InputBundle, LabelBundle, digest, validate_labels
from .predict import Prediction, PredictionBundle, advisory_vote
from .statistics import paired

ABSTAIN = Decision.ABSTAIN
OBJECT = Decision.OBJECT
SUPPORT = Decision.SUPPORT


def target(outcome: Outcome) -> Decision | None:
    return {Outcome.ACQUITTED: SUPPORT, Outcome.REVISION_REQUIRED: OBJECT}.get(outcome)


def rate(n: int, denominator: int) -> dict:
    return {"numerator": n, "denominator": denominator, "rate": n / denominator if denominator else None}


def calibration(bundle: PredictionBundle, labels: LabelBundle) -> dict:
    if bundle.split != "calibration":
        return {"status": "not_scored", "reason": "Chronological synthetic diagnostics use calibration partition only."}
    label_map = {item.case_id: item for item in labels.cases}
    history: dict[str, list[bool]] = defaultdict(list)
    rows: list[dict] = []
    vote_rows: list[dict] = []
    profile_families: dict[str, set[str]] = defaultdict(set)
    clipping = 0.000001
    eligible = 0
    omitted = 0
    for case in bundle.cases:
        reference = label_map[case.case_id].candidates[0]
        expected = target(reference.outcome)
        prior = {f"J{i}": snapshot(model, tuple(history[f"J{i}"])) for i, model in enumerate(MODELS, 1)}
        if expected is not None:
            equal = advisory_vote(case.judgements, reference.revision, filter_sensitivity=False)
            weighted = advisory_vote(case.judgements, reference.revision, filter_sensitivity=False,
                                     weights={key: value.weight for key, value in prior.items()})
            vote_rows.append({"case": case.case_id, "family": case.family, "target": expected,
                              "equal": equal, "bayesian": weighted})
        updates = {}
        for j in case.judgements:
            if j.revision_id != reference.revision:
                continue
            eligible += 1
            if expected is None or j.decision == ABSTAIN:
                omitted += 1
                continue
            observed = j.decision == expected
            preceding = history[j.assessor]
            forecasts = {
                "prior": 0.5,
                "empirical": sum(preceding) / len(preceding) if preceding else 0.5,
                "dynamic": prior[j.assessor].mean,
            }
            loss = {}
            for arm, probability in forecasts.items():
                prob = min(1 - clipping, max(clipping, probability))
                loss[arm] = {"brier": (probability - int(observed))**2,
                             "log_loss": -log(prob if observed else 1 - prob)}
            rows.append({"case": case.case_id, "family": case.family, "assessor": j.assessor,
                         "observed_correctness": observed, "forecasts": forecasts, "loss": loss,
                         "past_eligible_observations": len(preceding),
                         "past_families": len(profile_families[j.assessor]), "weight_state": prior[j.assessor].status})
            updates[j.assessor] = observed
        for assessor, observed in updates.items():
            history[assessor].append(observed)
            profile_families[assessor].add(case.family)

    by_arm = {}
    for arm in ("prior", "empirical", "dynamic"):
        by_arm[arm] = {
            key: mean(r["loss"][arm][key] for r in rows) if rows else None for key in ("brier", "log_loss")
        }
    return {
        "status": "synthetic_chronological_diagnostic",
        "eligibility": {"first_revision_observations": eligible, "omitted": omitted,
                        "validated_probability_forecasts": len(rows)},
        "probability_event": "Correctness of next non-abstaining synthetic assessment on the first revision",
        "score_by_arm": by_arm,
        "paired_brier_dynamic_minus_prior": paired(
            (r["family"], r["loss"]["dynamic"]["brier"], r["loss"]["prior"]["brier"]) for r in rows
        ),
        "paired_brier_dynamic_minus_empirical": paired(
            (r["family"], r["loss"]["dynamic"]["brier"], r["loss"]["empirical"]["brier"]) for r in rows
        ),
        "paired_advisory_match_weighted_minus_equal": paired(
            (r["family"], float(r["bayesian"] == r["target"]), float(r["equal"] == r["target"])) for r in vote_rows
        ),
        "voting": {arm: rate(sum(row[arm] == row["target"] for row in vote_rows), len(vote_rows))
                   for arm in ("equal", "bayesian")},
        "family_counts_by_profile": {key: len(families) for key, families in profile_families.items()},
        "rows": rows, "vote_rows": vote_rows,
    }


def adjudication_metrics(rows: list[dict]) -> dict:
    expected = Counter(row["expected"] for row in rows)
    decided = [r for r in rows if r["actual"] != Outcome.INCONCLUSIVE]
    return {
        "agreement": rate(sum(row["match"] for row in rows), len(rows)),
        "coverage": rate(len(decided), len(rows)),
        "selective_error": rate(sum(not row["match"] for row in decided), len(decided)),
        "inconclusive": rate(len(rows) - len(decided), len(rows)),
        "false_acquittal_on_failing": rate(sum(row["expected"] == Outcome.REVISION_REQUIRED
                                              and row["actual"] == Outcome.ACQUITTED for row in rows),
                                          expected[Outcome.REVISION_REQUIRED]),
        "false_revision_on_correct": rate(sum(row["expected"] == Outcome.ACQUITTED
                                              and row["actual"] == Outcome.REVISION_REQUIRED for row in rows),
                                          expected[Outcome.ACQUITTED]),
        "unsupported_or_inconclusive_reference_decided": rate(sum(row["expected"] == Outcome.INCONCLUSIVE
                                                                  for row in decided),
                                                              expected[Outcome.INCONCLUSIVE]),
    }


def label_case(case: Prediction, oracle, original) -> dict:
    verdicts = {}
    for arm, revisions in case.verdicts.items():
        if tuple(row.revision for row in revisions) != tuple(item.revision for item in oracle.candidates):
            raise ValueError("Prediction revision axis differs from the oracle.")
        for forecast, gold in zip(revisions, oracle.candidates, strict=True):
            if forecast.source_sha256 != gold.source_sha256:
                raise ValueError("Prediction revision digest differs from the oracle.")
        verdicts[arm] = [{"revision": forecast.revision, "actual": forecast.outcome, "expected": gold.outcome,
                          "match": forecast.outcome == gold.outcome}
                         for forecast, gold in zip(revisions, oracle.candidates, strict=True)]

    eligibility, relevance = set(oracle.eligible_evidence), set(oracle.relevant_evidence)
    hits = {}
    for arm, retrieved in case.retrieval.items():
        if len(retrieved) > 3 or len(retrieved) != len(set(retrieved)) or set(retrieved) - eligibility:
            raise ValueError("Retrieval returned inadmissible or duplicate evidence.")
        correct = len(set(retrieved) & relevance)
        hits[arm] = {
            "precision": rate(correct, len(retrieved)), "recall": rate(correct, len(relevance)),
            "correct_empty": not retrieved if not relevance else None,
        }
    proof = {}
    for gold in oracle.candidates:
        certificate = case.certificates.get(gold.revision)
        if certificate is None and not original.policy_only:
            raise ValueError("Missing certificate record for a functional candidate.")
        if certificate is None:
            continue
        wrong_scope = certificate.checked_range != (original.criterion.first_input, original.criterion.last_input)
        mismatch = {r.input for r in gold.truth if r.observed != (r.input <= original.criterion.inclusive_upper)}
        wrong_proof = certificate.status == "PROVED" and mismatch
        wrong_witness = certificate.status == "REFUTED" and certificate.counterexample not in mismatch
        if wrong_scope or wrong_proof or wrong_witness:
            raise ValueError("Symbolic certificate is unsound against the reference truth table.")
        proof[gold.revision] = {"status": certificate.status, "expected": gold.symbolic,
                                "agreement": certificate.status == gold.symbolic,
                                "counterexample": certificate.counterexample, "no-symbolic": "NOT_RUN"}
    verified_targets = [target(g.outcome) for g in oracle.candidates]
    advisory = {}
    for arm, decisions in case.advisory.items():
        if not decisions:
            advisory[arm] = {"correct": 0, "eligible": 0, "decided": 0}
            continue
        pairs = list(zip(decisions, verified_targets, strict=True))
        eligible = [(vote, want) for vote, want in pairs if want is not None]
        advisory[arm] = {"correct": sum(vote == want for vote, want in eligible), "eligible": len(eligible),
                         "decided": sum(vote != ABSTAIN for vote, _ in eligible)}
    return {
        "case": case.case_id, "family": case.family, "verdicts": verdicts, "retrieval": hits,
        "applicability": {arm: set(policies) == set(oracle.policy_ids) for arm, policies in case.applicable.items()},
        "policy": {arm: set(row.conclusions) == set(oracle.policy_conclusions)
                   and set(row.witnesses) == set(oracle.policy_witnesses) for arm, row in case.policy.items()},
        "argumentation": {arm: row.labels == oracle.argument_labels
                          and set(row.attacks) == set(oracle.successful_attacks)
                          and row.evidence_links == oracle.evidence_links for arm, row in case.argumentation.items()},
        "certificates": proof, "advisory": advisory,
        "jury": {"pairs": len(case.judgements),
                 "framing": sum(j.sensitivity for j in case.judgements),
                 "repeat": sum(j.noise_flip for j in case.judgements)},
        "simulated_calls": case.synthetic_calls, "cpu_ns": case.cpu_ns,
    }


def score(inputs: InputBundle, bundle: PredictionBundle, labels: LabelBundle) -> dict:
    validate_labels(inputs, labels)
    if bundle.split != inputs.split or bundle.input_digest != digest(inputs) or not bundle.synthetic:
        raise ValueError("Prediction split, provenance or input binding mismatch.")
    if tuple((r.case_id, r.family) for r in bundle.cases) != tuple((r.case_id, r.family) for r in inputs.cases):
        raise ValueError("Prediction case/family alignment changed.")
    label_map = {item.case_id: item for item in labels.cases}
    rows = [label_case(prediction, label_map[case.case_id], case)
            for case, prediction in zip(inputs.cases, bundle.cases, strict=True)]
    system = {arm: adjudication_metrics([r for case in rows for r in case["verdicts"][arm]])
              for arm in rows[0]["verdicts"]}
    pairs = {arm: paired(
        (row["family"], float(a["match"]), float(b["match"])) for row in rows
        for a, b in zip(row["verdicts"]["integrated"], row["verdicts"][arm], strict=True)
    ) for arm in system if arm != "integrated"}
    mechanism = {topic: {arm: rate(sum(row[topic][arm] for row in rows), len(rows)) for arm in rows[0][topic]}
                 for topic in ("applicability", "policy", "argumentation")}
    for topic, treatment in (("applicability", "inferred"), ("policy", "defeasible"), ("argumentation", "preferred")):
        mechanism[topic]["paired"] = {
            arm: paired((r["family"], float(r[topic][treatment]), float(r[topic][arm])) for r in rows)
            for arm in rows[0][topic] if arm != treatment
        }
    retrieval = {}
    for arm in rows[0]["retrieval"]:
        observations = [row["retrieval"][arm] for row in rows]
        retrieval[arm] = {kind: rate(sum(r[kind]["numerator"] for r in observations),
                                    sum(r[kind]["denominator"] for r in observations))
                          for kind in ("precision", "recall")}
        empty = [r["correct_empty"] for r in observations if r["correct_empty"] is not None]
        retrieval[arm]["correct_empty"] = rate(sum(empty), len(empty))
    certificates = [c for r in rows for c in r["certificates"].values()]
    totals = Counter(c["status"] for c in certificates)
    jury = [r for r in rows if r["jury"]["pairs"]]
    frames, repeats, denominator = (sum(row["jury"][key] for row in jury) for key in ("framing", "repeat", "pairs"))
    return {
        "split": bundle.split, "classification": "published synthetic pilot only", "confirmatory": "NOT_RUN",
        "cases": len(rows), "families": len({r["family"] for r in rows}),
        "primary_power": "not_established; pilot templates are not independent benchmark families",
        "natural_cost": {"verdicts": system, "paired_integrated_minus_baseline": pairs},
        "mechanisms": {**mechanism, "retrieval": retrieval, "certificates": {
            "status": totals, "agreement": rate(sum(c["agreement"] for c in certificates), len(certificates)),
            "without_symbolic": "Ablation executed; no certificates emitted and authority remained identical",
        }},
        "counterfactual": {"framing": rate(frames, denominator), "repeat": rate(repeats, denominator),
                           "paired_excess": paired(
                               (r["family"], r["jury"]["framing"] / r["jury"]["pairs"],
                                r["jury"]["repeat"] / r["jury"]["pairs"]) for r in jury
                           ),
                           "matched_vote": paired(
                               (r["family"], r["advisory"]["filter-sensitivity"]["correct"] /
                                r["advisory"]["filter-sensitivity"]["eligible"],
                                r["advisory"]["ignore-sensitivity"]["correct"] /
                                r["advisory"]["ignore-sensitivity"]["eligible"])
                               for r in rows if r["advisory"]["filter-sensitivity"]["eligible"]
                           )},
        "calibration": calibration(bundle, labels),
        "advisory_cost": {arm: {
            "calls": sum(r["simulated_calls"][arm] for r in rows),
            "match": rate(sum(r["advisory"][arm]["correct"] for r in rows),
                          sum(r["advisory"][arm]["eligible"] for r in rows)),
            "coverage": rate(sum(r["advisory"][arm]["decided"] for r in rows),
                             sum(r["advisory"][arm]["eligible"] for r in rows)),
        } for arm in ("single-simulated-advisor",)},
        "simulated_calls_by_arm": {arm: sum(r["simulated_calls"][arm] for r in rows)
                                   for arm in rows[0]["simulated_calls"]},
        "matched_tokens": "Unavailable; no matched real provider observations or new calls.",
        "provider_requests": 0, "provider_tokens": 0, "rows": rows,
    }
