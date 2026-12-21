"""Unified offline benchmark protocol v2 (OCU Generation-1).

Version 1 of this repository benchmarks one flat metric set against one suite.
Version 2 keeps that runner untouched and adds a run-level manifest that can
describe perception, kinematics, task policies, learned models, history-based
predictors and recovery mechanisms in the same record.

The protocol is deliberately strict:

- every metric names the sample field it consumes and the aggregate it reports;
- thresholds are tiered; a safety failure cannot be offset by a performance
  score;
- a run records its repository SHA, dataset fingerprint, configuration hash,
  backend, seed, environment and failure cases;
- no threshold means ``inconclusive``, not pass.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import platform
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import yaml

from . import __version__
from .stats import mean, percentile

RUN_SCHEMA = "jcheng.benchmark.run.v2"
SUITE_SCHEMA = "jcheng.benchmark.suite.v2"
TIERS = ("safety", "contract", "performance", "research")
METRIC_KINDS = ("success_rate", "rate", "error_mm", "orientation_deg", "value", "duration_s", "count")
AGGREGATES = ("rate", "mean", "p50", "p95", "max", "min", "count")
COMPARATORS = ("<=", "<", ">=", ">")
DIRECTIONS = ("higher_is_better", "lower_is_better", "informational")
_SLUG = re.compile(r"^[a-z][a-z0-9_-]*$")


class UnifiedBenchmarkError(ValueError):
    """A v2 suite, dataset or report violates the protocol."""


@dataclass(frozen=True)
class MetricSpecV2:
    id: str
    field: str
    kind: str
    unit: str
    aggregate: str
    direction: str = "informational"


@dataclass(frozen=True)
class ThresholdSpecV2:
    metric: str
    aggregate: str
    op: str
    value: float
    tier: str


@dataclass(frozen=True)
class SuiteV2:
    suite: str
    title: str
    level: str
    data_source: str
    metrics: tuple[MetricSpecV2, ...]
    thresholds: tuple[ThresholdSpecV2, ...]
    applicability: Mapping[str, str]
    limitations: tuple[str, ...]
    path: str
    sha256: str


def _finite(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise UnifiedBenchmarkError(f"{label} must be a finite number")
    if not math.isfinite(float(value)):
        raise UnifiedBenchmarkError(f"{label} must be finite")
    return float(value)


def load_suite(path: str | Path) -> SuiteV2:
    """Load and validate a ``jcheng.benchmark.suite.v2`` YAML declaration."""

    suite_path = Path(path)
    raw = yaml.safe_load(suite_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise UnifiedBenchmarkError("suite must be a mapping")
    allowed = {
        "schema_version",
        "suite",
        "title",
        "level",
        "data_source",
        "metrics",
        "thresholds",
        "applicability",
        "limitations",
    }
    unknown = set(raw) - allowed
    if unknown:
        raise UnifiedBenchmarkError(f"unknown suite fields: {sorted(unknown)}")
    if raw.get("schema_version") != 2:
        raise UnifiedBenchmarkError("schema_version must be 2")
    suite_id = str(raw.get("suite", ""))
    if not _SLUG.match(suite_id):
        raise UnifiedBenchmarkError("suite must be a lower-case slug")
    level = str(raw.get("level", ""))
    if level not in {"L0", "L1", "L2", "L3", "L4", "L5"}:
        raise UnifiedBenchmarkError("level must be L0-L5")
    data_source = str(raw.get("data_source", ""))
    if data_source not in {"synthetic", "mock", "recorded", "simulation", "hardware"}:
        raise UnifiedBenchmarkError("invalid data_source")
    metrics_raw = raw.get("metrics")
    if not isinstance(metrics_raw, list) or not metrics_raw:
        raise UnifiedBenchmarkError("metrics must be a non-empty list")
    metrics: list[MetricSpecV2] = []
    for item in metrics_raw:
        if not isinstance(item, dict):
            raise UnifiedBenchmarkError("each metric must be a mapping")
        keys = {"id", "field", "kind", "unit", "aggregate", "direction"}
        if set(item) - keys:
            raise UnifiedBenchmarkError(f"unknown metric fields: {sorted(set(item) - keys)}")
        metric_id = str(item.get("id", ""))
        if not _SLUG.match(metric_id):
            raise UnifiedBenchmarkError(f"invalid metric id {metric_id!r}")
        kind = str(item.get("kind", ""))
        if kind not in METRIC_KINDS:
            raise UnifiedBenchmarkError(f"{metric_id}: invalid kind {kind!r}")
        aggregate = str(item.get("aggregate", ""))
        if aggregate not in AGGREGATES:
            raise UnifiedBenchmarkError(f"{metric_id}: invalid aggregate {aggregate!r}")
        if kind in {"success_rate", "rate"} and aggregate != "rate":
            raise UnifiedBenchmarkError(f"{metric_id}: rate metrics use aggregate rate")
        if kind == "count" and aggregate != "count":
            raise UnifiedBenchmarkError(f"{metric_id}: count metrics use aggregate count")
        direction = str(item.get("direction", "informational"))
        if direction not in DIRECTIONS:
            raise UnifiedBenchmarkError(f"{metric_id}: invalid direction")
        metrics.append(
            MetricSpecV2(
                id=metric_id,
                field=str(item.get("field", "")),
                kind=kind,
                unit=str(item.get("unit", "")),
                aggregate=aggregate,
                direction=direction,
            )
        )
    if len({metric.id for metric in metrics}) != len(metrics):
        raise UnifiedBenchmarkError("duplicate metric id")
    thresholds_raw = raw.get("thresholds", [])
    if not isinstance(thresholds_raw, list):
        raise UnifiedBenchmarkError("thresholds must be a list")
    thresholds: list[ThresholdSpecV2] = []
    known = {metric.id: metric for metric in metrics}
    for item in thresholds_raw:
        if not isinstance(item, dict):
            raise UnifiedBenchmarkError("each threshold must be a mapping")
        keys = {"metric", "aggregate", "op", "value", "tier"}
        if set(item) - keys:
            raise UnifiedBenchmarkError(f"unknown threshold fields: {sorted(set(item) - keys)}")
        metric_id = str(item.get("metric", ""))
        if metric_id not in known:
            raise UnifiedBenchmarkError(f"threshold for unknown metric {metric_id!r}")
        aggregate = str(item.get("aggregate", ""))
        if aggregate != known[metric_id].aggregate:
            raise UnifiedBenchmarkError(f"{metric_id}: threshold aggregate must match the metric")
        op = str(item.get("op", ""))
        if op not in COMPARATORS:
            raise UnifiedBenchmarkError(f"{metric_id}: invalid comparator")
        tier = str(item.get("tier", ""))
        if tier not in TIERS:
            raise UnifiedBenchmarkError(f"{metric_id}: invalid tier")
        thresholds.append(
            ThresholdSpecV2(
                metric=metric_id,
                aggregate=aggregate,
                op=op,
                value=_finite(item.get("value"), f"{metric_id} threshold"),
                tier=tier,
            )
        )
    applicability = raw.get("applicability", {})
    if not isinstance(applicability, dict):
        raise UnifiedBenchmarkError("applicability must be a mapping")
    limitations = raw.get("limitations", [])
    if not isinstance(limitations, list) or not all(isinstance(item, str) for item in limitations):
        raise UnifiedBenchmarkError("limitations must be a list of strings")
    return SuiteV2(
        suite=suite_id,
        title=str(raw.get("title", "")),
        level=level,
        data_source=data_source,
        metrics=tuple(metrics),
        thresholds=tuple(thresholds),
        applicability={str(key): str(value) for key, value in applicability.items()},
        limitations=tuple(limitations),
        path=str(suite_path),
        sha256=hashlib.sha256(suite_path.read_bytes()).hexdigest(),
    )


def read_samples(path: str | Path) -> list[dict[str, Any]]:
    """Read one JSON object per line; ``sample_id`` must be present and unique."""

    samples: list[dict[str, Any]] = []
    seen: set[str] = set()
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            payload = json.loads(line)
        except json.JSONDecodeError as exc:
            raise UnifiedBenchmarkError(f"{path}:{number}: invalid JSON") from exc
        if not isinstance(payload, dict):
            raise UnifiedBenchmarkError(f"{path}:{number}: sample must be an object")
        sample_id = payload.get("sample_id")
        if not isinstance(sample_id, str) or not sample_id:
            raise UnifiedBenchmarkError(f"{path}:{number}: sample_id is required")
        if sample_id in seen:
            raise UnifiedBenchmarkError(f"{path}:{number}: duplicate sample_id {sample_id!r}")
        seen.add(sample_id)
        samples.append(payload)
    if not samples:
        raise UnifiedBenchmarkError("dataset has no samples")
    return samples


def _metric_values(samples: Sequence[Mapping[str, Any]], metric: MetricSpecV2) -> dict[str, Any]:
    values: list[float] = []
    missing = 0
    for sample in samples:
        raw = sample.get(metric.field)
        if raw is None:
            missing += 1
            continue
        if metric.kind in {"success_rate", "rate"}:
            if not isinstance(raw, bool):
                raise UnifiedBenchmarkError(f"{metric.id}: {metric.field} must be boolean")
            values.append(1.0 if raw else 0.0)
        elif metric.kind == "count":
            values.append(_finite(raw, metric.field))
        else:
            value = _finite(raw, metric.field)
            if metric.kind == "error_mm":
                value *= 1000.0
            elif metric.kind == "orientation_deg":
                value = math.degrees(value)
            values.append(value)
    if not values:
        raise UnifiedBenchmarkError(f"{metric.id}: no sample carries {metric.field}")
    if metric.kind in {"success_rate", "rate"}:
        return {"count": len(values), "missing": missing, "rate": mean(values)}
    if metric.kind == "count":
        return {"count": int(sum(values)), "missing": missing}
    summary = {
        "count": len(values),
        "missing": missing,
        "mean": mean(values),
        "p50": percentile(values, 50),
        "p95": percentile(values, 95),
        "max": max(values),
        "min": min(values),
    }
    return summary


def compute_metrics(samples: Sequence[Mapping[str, Any]], suite: SuiteV2) -> dict[str, dict[str, Any]]:
    return {
        metric.id: {"kind": metric.kind, "unit": metric.unit, **_metric_values(samples, metric)}
        for metric in suite.metrics
    }


def _compare(actual: float, op: str, value: float) -> bool:
    if op == "<=":
        return actual <= value
    if op == "<":
        return actual < value
    if op == ">=":
        return actual >= value
    return actual > value


def evaluate_thresholds(
    metrics: Mapping[str, Mapping[str, Any]], suite: SuiteV2
) -> list[dict[str, Any]]:
    results = []
    for threshold in suite.thresholds:
        actual = metrics[threshold.metric].get(threshold.aggregate)
        if actual is None:
            raise UnifiedBenchmarkError(f"{threshold.metric}: aggregate {threshold.aggregate} was not produced")
        results.append(
            {
                "metric": threshold.metric,
                "aggregate": threshold.aggregate,
                "op": threshold.op,
                "value": threshold.value,
                "actual": float(actual),
                "tier": threshold.tier,
                "pass": _compare(float(actual), threshold.op, threshold.value),
            }
        )
    return results


def _failure_cases(samples: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    cases = []
    for sample in samples:
        reasons = []
        if sample.get("success") is False:
            reasons.append("task_failed")
        if sample.get("collision") is True:
            reasons.append("collision")
        if sample.get("constraint_violation") is True:
            reasons.append("constraint_violation")
        if sample.get("timeout") is True:
            reasons.append("timeout")
        if reasons:
            cases.append(
                {
                    "sample_id": sample.get("sample_id"),
                    "reasons": reasons,
                    "detail": sample.get("failure_reason") or sample.get("reason"),
                }
            )
    return cases


def _result(thresholds: Sequence[Mapping[str, Any]], suite: SuiteV2) -> tuple[str, str]:
    if not suite.thresholds:
        return "inconclusive", "no thresholds declared"
    failed_safety = [item for item in thresholds if item["tier"] == "safety" and not item["pass"]]
    if failed_safety:
        return "fail", "safety gate failed: " + ", ".join(item["metric"] for item in failed_safety)
    failed_contract = [item for item in thresholds if item["tier"] == "contract" and not item["pass"]]
    if failed_contract:
        return "fail", "contract gate failed: " + ", ".join(item["metric"] for item in failed_contract)
    failed_performance = [item for item in thresholds if item["tier"] == "performance" and not item["pass"]]
    if failed_performance:
        return "fail", "performance threshold failed: " + ", ".join(item["metric"] for item in failed_performance)
    if not any(item["tier"] == "performance" for item in thresholds):
        return "inconclusive", "no performance threshold; research metrics are informational"
    return "pass", "all safety, contract and performance thresholds passed"


def _evidence_limitations(
    suite: SuiteV2, formal_gate: Mapping[str, Any] | None = None
) -> list[str]:
    eligible = suite.level == "L5" and suite.data_source == "hardware"
    if not eligible:
        return [
            f"Evidence class is {suite.data_source} ({suite.level}): this result is not a hardware or formal site-trial result.",
            "A mock/offline 'pass' is a fixture or classification check only; it must be reported as mock and never as hardware, formal or site acceptance.",
        ]
    if formal_gate is None:
        return [
            "Hardware (L5) evidence is formal-eligible, but no signed formal admission was evaluated; this run is not an accepted formal site-trial result."
        ]
    if formal_gate.get("status") != "accepted":
        violations = ", ".join(formal_gate.get("violations") or [])
        return [
            "Hardware (L5) evidence is formal-eligible, but the formal admission gate refused it "
            f"({violations}); this run is not an accepted formal site-trial result."
        ]
    return []


def _hash_payload(payload: Mapping[str, Any]) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return "sha256:" + hashlib.sha256(blob).hexdigest()


def run_unified(
    *,
    suite_path: str | Path,
    data_path: str | Path,
    repository_sha: str,
    backend_type: str,
    random_seed: int,
    benchmark_version: str = __version__,
    artifact_paths: Sequence[str] = (),
    notes: Sequence[str] = (),
    formal: bool = False,
    signoff_path: str | Path | None = None,
) -> dict[str, Any]:
    """Run a v2 suite over a JSONL dataset and return a run-manifest report.

    With ``formal=True`` the run is additionally gated by a separate signed
    admission record. A missing sign-off, missing raw trials, missing report
    reference or post-signing threshold change refuses a pass verdict and
    forces the result to ``inconclusive``.
    """

    suite = load_suite(suite_path)
    samples = read_samples(data_path)
    metrics = compute_metrics(samples, suite)
    thresholds = evaluate_thresholds(metrics, suite)
    result, reason = _result(thresholds, suite)
    evidence_class = suite.data_source
    formal_eligible = suite.level == "L5" and suite.data_source == "hardware"
    formal_gate: dict[str, Any] | None = None
    if formal:
        from .formal import evaluate_formal_gate

        formal_gate = evaluate_formal_gate(
            suite=suite,
            data_path=data_path,
            signoff_path=signoff_path,
        )
        if formal_gate["status"] == "refused":
            result = "inconclusive"
            reason = "formal evaluation refused: " + ", ".join(formal_gate["violations"])
    dataset_sha = hashlib.sha256(Path(data_path).read_bytes()).hexdigest()
    configuration_hash = _hash_payload(
        {"suite_sha256": suite.sha256, "backend_type": backend_type, "random_seed": random_seed}
    )
    run_id = _hash_payload(
        {
            "suite": suite.sha256,
            "dataset": dataset_sha,
            "repository_sha": repository_sha,
            "configuration": configuration_hash,
        }
    )
    finished = datetime.now(timezone.utc)
    report = {
        "schema": RUN_SCHEMA,
        "run_id": run_id,
        "repository_sha": repository_sha,
        "benchmark_version": benchmark_version,
        "dataset_fingerprint": "sha256:" + dataset_sha,
        "configuration_hash": configuration_hash,
        "backend_type": backend_type,
        "random_seed": random_seed,
        "suite": {
            "id": suite.suite,
            "title": suite.title,
            "level": suite.level,
            "data_source": suite.data_source,
            "sha256": suite.sha256,
            "path": suite.path,
        },
        "evidence_class": evidence_class,
        "formal_eligible": formal_eligible,
        "formal_gate": formal_gate,
        "metric_results": metrics,
        "threshold_results": thresholds,
        "failure_cases": _failure_cases(samples),
        "execution_environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "cpu_count": os.cpu_count(),
            "hostname": platform.node(),
        },
        "artifact_paths": list(artifact_paths),
        "limitations": list(suite.limitations) + _evidence_limitations(suite, formal_gate),
        "notes": list(notes),
        "result": result,
        "result_reason": reason,
        "generated_at": finished.isoformat(),
    }
    return report


def write_report(report: Mapping[str, Any], path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target


def render_markdown(report: Mapping[str, Any]) -> str:
    """Human-readable report; machine-readable values remain in the JSON."""

    suite = report["suite"]
    lines = [
        f"# Benchmark run {report['run_id'][:19]}",
        "",
        "> Generated by `jcheng-benchmark unified`. Offline, read-only; no device,",
        "> DDS domain or motion path is used.",
        "",
        f"- suite: `{suite['id']}` ({suite['level']}, {suite['data_source']})",
        f"- evidence class: `{report['evidence_class']}`",
        f"- result: **{report['result']}** — {report['result_reason']}",
        f"- repository SHA: `{report['repository_sha']}`",
        f"- dataset fingerprint: `{report['dataset_fingerprint']}`",
        f"- configuration hash: `{report['configuration_hash']}`",
        f"- backend: `{report['backend_type']}`, seed `{report['random_seed']}`",
        f"- benchmark version: `{report['benchmark_version']}`",
        "",
    ]
    if report.get("formal_gate"):
        gate = report["formal_gate"]
        lines.append(
            f"- formal gate: **{gate['status']}**"
            + (f" — {', '.join(gate.get('violations') or [])}" if gate.get("violations") else "")
        )
    lines += [
        "",
        "## Metrics",
        "",
        "| metric | kind | value | unit |",
        "|---|---|---:|---|",
    ]
    for metric_id, metric in report["metric_results"].items():
        if "rate" in metric:
            value = f"{metric['rate']:.6g} (n={metric['count']}, missing={metric.get('missing', 0)})"
        elif "mean" in metric:
            value = f"mean {metric['mean']:.6g}, p95 {metric['p95']:.6g}, max {metric['max']:.6g}"
        else:
            value = str(metric.get("count"))
        lines.append(f"| `{metric_id}` | {metric['kind']} | {value} | {metric['unit']} |")
    lines += ["", "## Thresholds", "", "| tier | metric | aggregate | actual | gate | pass |", "|---|---|---|---:|---|---|"]
    for item in report["threshold_results"]:
        lines.append(
            f"| {item['tier']} | `{item['metric']}` | {item['aggregate']} | "
            f"{item['actual']:.6g} | {item['op']} {item['value']:.6g} | "
            f"{'yes' if item['pass'] else 'no'} |"
        )
    if not report["threshold_results"]:
        lines.append("| — | — | — | — | — | no thresholds |")
    lines += ["", "## Failure cases", ""]
    if report["failure_cases"]:
        for case in report["failure_cases"][:20]:
            lines.append(f"- `{case['sample_id']}`: {', '.join(case['reasons'])} — {case.get('detail')}")
    else:
        lines.append("None.")
    lines += ["", "## Limitations", ""]
    lines.extend(f"- {item}" for item in report["limitations"])
    lines.append("")
    return "\n".join(lines)
