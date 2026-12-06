"""Paired comparison between two benchmark runs.

The unit of resampling is the sample (normally an episode or a run), not a
frame. Samples are joined on ``sample_id``; unpaired samples are reported and
excluded. A regression is only claimed when the bootstrap interval excludes
zero, and the direction of the metric is stated by the caller.
"""

from __future__ import annotations

import random
from typing import Any, Mapping, Sequence

from .unified import UnifiedBenchmarkError, read_samples


def _values(samples: Sequence[Mapping[str, Any]], field: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for sample in samples:
        value = sample.get(field)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            continue
        out[str(sample["sample_id"])] = float(value)
    return out


def paired_comparison(
    baseline_samples: Sequence[Mapping[str, Any]],
    candidate_samples: Sequence[Mapping[str, Any]],
    *,
    field: str,
    direction: str = "lower_is_better",
    seed: int = 0,
    resamples: int = 2000,
) -> dict[str, Any]:
    """Bootstrap the mean paired delta ``candidate - baseline``."""

    if direction not in {"lower_is_better", "higher_is_better"}:
        raise UnifiedBenchmarkError("direction must be lower_is_better or higher_is_better")
    if resamples < 100:
        raise UnifiedBenchmarkError("resamples must be at least 100")
    baseline = _values(baseline_samples, field)
    candidate = _values(candidate_samples, field)
    shared = sorted(set(baseline) & set(candidate))
    if len(shared) < 2:
        raise UnifiedBenchmarkError("fewer than two paired samples")
    deltas = [candidate[sample_id] - baseline[sample_id] for sample_id in shared]
    rng = random.Random(seed)
    means = []
    for _ in range(resamples):
        draw = [deltas[rng.randrange(len(deltas))] for _ in range(len(deltas))]
        means.append(sum(draw) / len(draw))
    means.sort()
    low = means[int(0.025 * len(means))]
    high = means[int(0.975 * len(means)) - 1]
    delta = sum(deltas) / len(deltas)
    if direction == "lower_is_better":
        regression = low > 0.0
        improvement = high < 0.0
    else:
        regression = high < 0.0
        improvement = low > 0.0
    return {
        "field": field,
        "direction": direction,
        "paired_samples": len(shared),
        "unpaired_baseline": len(set(baseline) - set(candidate)),
        "unpaired_candidate": len(set(candidate) - set(baseline)),
        "delta_mean": delta,
        "ci95": [low, high],
        "regression": regression,
        "improvement": improvement,
        "seed": seed,
        "resamples": resamples,
    }


def compare_files(
    baseline_path: str,
    candidate_path: str,
    *,
    field: str,
    direction: str = "lower_is_better",
    seed: int = 0,
) -> dict[str, Any]:
    return paired_comparison(
        read_samples(baseline_path),
        read_samples(candidate_path),
        field=field,
        direction=direction,
        seed=seed,
    )
