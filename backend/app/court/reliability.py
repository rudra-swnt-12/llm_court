"""Bounded Beta-Bernoulli profiles for independently resolved assessments."""

from math import exp, lgamma, log, log1p

from pydantic import BaseModel, ConfigDict

from app.services.gateway import ModelRef

WINDOW = 256
MIN_OBSERVATIONS = 20


def beta_cdf(value: float, alpha: int, beta: int) -> float:
    if value <= 0 or value >= 1:
        return max(0.0, min(1.0, value))
    # For positive integer shapes, the beta CDF is a binomial upper tail.
    trials = alpha + beta - 1
    total = 0.0
    for successes in range(alpha, trials + 1):
        coefficient = lgamma(trials + 1) - lgamma(successes + 1) - lgamma(trials - successes + 1)
        total += exp(coefficient + successes * log(value) + (trials - successes) * log1p(-value))
    return min(1.0, total)


def beta_quantile(probability: float, alpha: int, beta: int) -> float:
    lower, upper = 0.0, 1.0
    for _ in range(45):
        middle = (lower + upper) / 2
        if beta_cdf(middle, alpha, beta) < probability:
            lower = middle
        else:
            upper = middle
    return (lower + upper) / 2


class ReliabilitySnapshot(BaseModel):
    model_config = ConfigDict(frozen=True)

    model: ModelRef
    successes: int
    failures: int
    alpha: int
    beta: int
    mean: float
    interval_95: tuple[float, float]
    status: str
    weight: float


def snapshot(model: ModelRef, independent_labels: tuple[bool, ...]) -> ReliabilitySnapshot:
    window = independent_labels[:WINDOW]
    successes = sum(window)
    failures = len(window) - successes
    alpha, beta = 1 + successes, 1 + failures
    lower, upper = beta_quantile(0.025, alpha, beta), beta_quantile(0.975, alpha, beta)
    sparse = len(window) < MIN_OBSERVATIONS
    return ReliabilitySnapshot(
        model=model, successes=successes, failures=failures, alpha=alpha, beta=beta, mean=alpha / (alpha + beta),
        interval_95=(lower, upper), status="INSUFFICIENT_EVIDENCE" if sparse else "PROFILED",
        weight=1.0 if sparse else max(0.1, min(0.9, beta_quantile(0.05, alpha, beta))),
    )
