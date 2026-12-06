"""Adapters from repository-native execution records to v2 samples.

Two sources are supported:

- ``jcheng-simulation`` execution records and seed sweeps;
- ``jcheng-applications`` hash-chained run records (``<run_id>.jsonl``).

Adapters only copy fields that exist. A missing field is recorded as a missing
sample value, never imputed. ``collision`` is deliberately absent where the
source has no collision model.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable


class AdapterError(ValueError):
    """The source record does not match the expected repository format."""


def _number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


def simulation_sample(record: dict[str, Any]) -> dict[str, Any]:
    """Map one ``jcheng.simulation.execution_record.v1`` or sweep row."""

    result = record.get("result", record)
    if not isinstance(result, dict):
        raise AdapterError("simulation record has no result mapping")
    backend = record.get("backend")
    if isinstance(backend, dict):
        backend_name = str(backend.get("name", "unknown"))
        level = str(backend.get("level", "unknown"))
    else:
        backend_name = str(backend or record.get("backend_type", "unknown"))
        level = str(record.get("level") or {"mock": "L0", "kinematic": "L1", "replay": "L3"}.get(backend_name, "unknown"))
    sample: dict[str, Any] = {
        "sample_id": f"sim-seed-{record.get('seed', result.get('seed', 'unknown'))}",
        "source": "jcheng-simulation",
        "backend_type": backend_name,
        "level": level,
        "success": bool(result.get("success")),
        "reason": result.get("reason"),
    }
    placement = _number(result.get("placement_error_m"))
    if placement is not None:
        sample["placement_error_m"] = placement
    sim_time = _number(result.get("sim_time_s"))
    if sim_time is not None:
        sample["completion_time_s"] = sim_time
    residual = _number(result.get("max_ik_residual_m"))
    if residual is not None:
        sample["ik_residual_m"] = residual
    sample["constraint_violation"] = residual is not None and residual > 0.01
    sample["timeout"] = result.get("reason") == "step_budget_exhausted"
    if not sample["success"]:
        sample["failure_reason"] = result.get("reason")
    return sample


def simulation_samples(path: str | Path) -> list[dict[str, Any]]:
    """Read an execution record or a seed sweep JSON file."""

    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise AdapterError("simulation record must be an object")
    if "runs" in payload:
        runs = payload["runs"]
        if not isinstance(runs, list):
            raise AdapterError("runs must be a list")
        backend = payload.get("backend")
        return [simulation_sample({**run, "backend": run.get("backend", backend)}) for run in runs if isinstance(run, dict)]
    return [simulation_sample(payload)]


def _evidence_class(finished: dict[str, Any], started: Any) -> Any:
    value = finished.get("evidence_class")
    if value is None and isinstance(started, dict):
        value = started.get("evidence_class")
    return value


def _parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def application_sample(path: str | Path) -> dict[str, Any]:
    """Map one hash-chained application run record to one sample."""

    path = Path(path)
    started: dict[str, Any] | None = None
    finished: dict[str, Any] | None = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise AdapterError(f"{path}:{number}: invalid JSON") from exc
        if record.get("kind") == "run_started":
            started = record.get("payload")
        elif record.get("kind") == "run_finished":
            finished = record.get("payload")
    if finished is None:
        raise AdapterError(f"{path}: no run_finished record")
    payload: dict[str, Any] = finished if isinstance(finished, dict) else {}
    steps = payload.get("steps") or []
    if not isinstance(steps, list):
        raise AdapterError("run_finished steps must be a list")
    completed = sum(1 for step in steps if isinstance(step, dict) and step.get("outcome") == "COMPLETED")
    sample: dict[str, Any] = {
        "sample_id": str(payload.get("run_id") or path.stem),
        "source": "jcheng-applications",
        "backend_type": "mock" if _evidence_class(payload, started) == "L2" else str(_evidence_class(payload, started) or "unknown"),
        "success": payload.get("state") == "SUCCEEDED",
        "step_count": len(steps),
        "steps_completed": completed,
        "step_success_rate": (completed / len(steps)) if steps else 0.0,
        "timeout": any(isinstance(step, dict) and step.get("outcome") == "TIMEOUT" for step in steps),
        "constraint_violation": any(
            isinstance(step, dict) and step.get("safety_state") not in {None, "ARMED_IDLE", "MOTION_ACTIVE"}
            for step in steps
        ),
    }
    if payload.get("state") != "SUCCEEDED":
        sample["failure_reason"] = payload.get("abort_reason") or "non_success_terminal_state"
    if started is None:
        started = {}
    started_at = started.get("started_at") if isinstance(started, dict) else None
    begin = _parse_time(started_at or payload.get("started_at"))
    end = _parse_time(payload.get("finished_at"))
    if begin is not None and end is not None and end >= begin:
        sample["completion_time_s"] = (end - begin).total_seconds()
    return sample


def application_samples(paths: Iterable[str | Path]) -> list[dict[str, Any]]:
    return [application_sample(path) for path in paths]


def write_jsonl(samples: Iterable[dict[str, Any]], path: str | Path) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(sample, sort_keys=True) for sample in samples]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target
