"""Paired estimands and deterministic, cluster-aware pilot diagnostics."""

from collections import defaultdict
from collections.abc import Iterable
from random import Random
from statistics import mean


def paired(
    values: Iterable[tuple[str, float, float]], *, seed: int = 97261, resamples: int = 2000,
    minimum_clusters: int = 8,
) -> dict:
    by_cluster: dict[str, list[float]] = defaultdict(list)
    wins = losses = ties = 0
    for cluster, treatment, baseline in values:
        delta = treatment - baseline
        by_cluster[cluster].append(delta)
        wins += delta > 0
        losses += delta < 0
        ties += delta == 0
    cluster_means = [mean(by_cluster[key]) for key in sorted(by_cluster)]
    interval = None
    if len(cluster_means) >= minimum_clusters:
        rng = Random(seed)
        draws = sorted(mean(rng.choices(cluster_means, k=len(cluster_means))) for _ in range(resamples))
        interval = [draws[int((len(draws) - 1) * tail)] for tail in (0.025, 0.975)]
    return {
        "paired_units": wins + losses + ties, "family_clusters": len(cluster_means),
        "family_weighted_treatment_minus_baseline": mean(cluster_means) if cluster_means else None,
        "positive": wins, "negative": losses, "ties": ties, "exploratory_cluster_interval_95": interval,
        "interval_status": "exploratory" if interval else "too_few_families",
        "resamples": resamples if interval else 0,
    }
