"""Signed formal admission gate for benchmark suites.

The offline harness deliberately reports a mock fixture result as a mock result.
A formal site-trial evaluation is a different claim: it is only valid when a
separate signed admission record pins the protocol, the thresholds, an
effective time, the raw trial dataset, the executor and the report reference.

Nothing in this module touches ROS, a device or the network. It only reads the
files named by the admission record and compares their SHA-256 digests.
"""

from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

from .unified import SuiteV2, ThresholdSpecV2, UnifiedBenchmarkError

FORMAL_SIGNOFF_SCHEMA = "jcheng.benchmark.formal-signoff.v1"
REQUIRED_SIGNOFF_ROLES = ("owner", "independent_qa")
SUMMARY_ONLY_KEYS = {"count", "success_rate", "rate", "summary", "successes", "trials"}


def _sha256_bytes(raw: bytes) -> str:
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _normalise_hash(value: Any) -> str | None:
    if not isinstance(value, str):
        return None
    text = value.strip().lower()
    if text.startswith("sha256:"):
        return text
    if len(text) == 64 and all(ch in "0123456789abcdef" for ch in text):
        return "sha256:" + text
    return None


def thresholds_sha256(thresholds: Sequence[ThresholdSpecV2]) -> str:
    """Canonical hash of the ordered threshold declarations."""

    payload = [
        {
            "metric": item.metric,
            "aggregate": item.aggregate,
            "op": item.op,
            "value": item.value,
            "tier": item.tier,
        }
        for item in thresholds
    ]
    blob = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    return _sha256_bytes(blob)


def thresholds_payload(thresholds: Sequence[ThresholdSpecV2]) -> list[dict[str, Any]]:
    return [
        {
            "metric": item.metric,
            "aggregate": item.aggregate,
            "op": item.op,
            "value": item.value,
            "tier": item.tier,
        }
        for item in thresholds
    ]


def _resolve(value: str, base: Path) -> Path:
    candidate = Path(value).expanduser()
    if candidate.is_absolute():
        return candidate
    first = base / candidate
    if first.exists():
        return first
    second = Path.cwd() / candidate
    if second.exists():
        return second
    return first


def _parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed


def _raw_trials_problems(
    path: Path, expected_sha: str | None, expected_count: Any, suite: SuiteV2 | None = None
) -> list[str]:
    problems: list[str] = []
    if not path.is_file():
        return ["missing_raw_trials"]
    if expected_sha is not None and _sha256_file(path) != expected_sha:
        problems.append("trials_hash_mismatch")
    text = path.read_text(encoding="utf-8")
    rows: list[Any] = []
    try:
        for line in text.splitlines():
            if not line.strip():
                continue
            rows.append(json.loads(line))
    except json.JSONDecodeError:
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return problems + ["summary_only_not_raw_trials"]
        if isinstance(parsed, dict) and SUMMARY_ONLY_KEYS & set(parsed):
            return problems + ["summary_only_not_raw_trials"]
        return problems + ["summary_only_not_raw_trials"]
    if not rows or not all(isinstance(row, dict) for row in rows):
        return problems + ["summary_only_not_raw_trials"]
    if any(SUMMARY_ONLY_KEYS & set(row) and not ({"trial_id", "trial"} & set(row)) for row in rows):
        return problems + ["summary_only_not_raw_trials"]
    trial_ids: set[str] = set()
    duplicate_ids = False
    for row in rows:
        trial_id = row.get("trial_id") or row.get("trial")
        if not isinstance(trial_id, str) or not trial_id.strip():
            return problems + ["summary_only_not_raw_trials"]
        cleaned = trial_id.strip()
        if cleaned in trial_ids:
            duplicate_ids = True
        trial_ids.add(cleaned)
    if duplicate_ids:
        problems.append("duplicate_trial_ids")
    if suite is not None:
        threshold_ids = {threshold.metric for threshold in suite.thresholds}
        required = [
            (metric.field, metric.kind)
            for metric in suite.metrics if metric.id in threshold_ids
        ]
        if required:
            missing_outcome = False
            invalid_outcome = False
            for row in rows:
                for field, kind in required:
                    value = row.get(field)
                    if field not in row or value is None:
                        missing_outcome = True
                    elif kind in {"success_rate", "rate"}:
                        if not isinstance(value, bool):
                            invalid_outcome = True
                    elif (isinstance(value, bool)
                          or not isinstance(value, (int, float))
                          or not math.isfinite(float(value))):
                        invalid_outcome = True
            if missing_outcome:
                problems.append("missing_trial_outcomes")
            if invalid_outcome:
                problems.append("invalid_trial_outcome")
    if expected_count is None:
        problems.append("missing_trial_count")
    elif type(expected_count) is not int or expected_count < 1:
        problems.append("invalid_trial_count")
    elif len(trial_ids) != expected_count:
        problems.append("trial_count_mismatch")
    return problems


def evaluate_formal_gate(
    *,
    suite: SuiteV2,
    data_path: str | Path,
    signoff_path: str | Path | None,
) -> dict[str, Any]:
    """Return an accepted/refused formal gate result for a suite run."""

    violations: list[str] = []
    now = datetime.now(timezone.utc)
    if suite.level != "L5" or suite.data_source != "hardware":
        violations.append("offline_or_mock_suite_not_formal_eligible")
    if signoff_path is None or not str(signoff_path).strip():
        return {
            "status": "refused",
            "violations": sorted(set(violations + ["missing_signoff_record"])),
            "signoff_path": None,
            "signoff_schema": None,
        }
    path = Path(signoff_path)
    if not path.is_file():
        return {
            "status": "refused",
            "violations": sorted(set(violations + ["missing_signoff_record"])),
            "signoff_path": str(path),
            "signoff_schema": None,
        }
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {
            "status": "refused",
            "violations": sorted(set(violations + ["invalid_signoff_record"])),
            "signoff_path": str(path),
            "signoff_schema": None,
        }
    if not isinstance(record, dict):
        return {
            "status": "refused",
            "violations": sorted(set(violations + ["invalid_signoff_record"])),
            "signoff_path": str(path),
            "signoff_schema": None,
        }

    schema = record.get("schema")
    if schema != FORMAL_SIGNOFF_SCHEMA:
        violations.append("invalid_signoff_record")
    if record.get("status") != "signed":
        violations.append("signoff_not_signed")
    if record.get("suite") != suite.suite:
        violations.append("signoff_suite_mismatch")

    # Signed protocol reference.
    protocol = record.get("protocol")
    if isinstance(protocol, dict):
        protocol_path = protocol.get("path")
        protocol_sha = _normalise_hash(protocol.get("sha256"))
        if isinstance(protocol_path, str) and protocol_path.strip() and protocol_sha:
            resolved = _resolve(protocol_path, path.parent)
            if not resolved.is_file():
                violations.append("missing_signed_protocol")
            elif _sha256_file(resolved) != protocol_sha:
                violations.append("protocol_hash_mismatch")
        else:
            violations.append("missing_signed_protocol")
    else:
        violations.append("missing_signed_protocol")

    # Signed thresholds and suite identity.
    signed_thresholds = record.get("thresholds")
    signed_threshold_hash = _normalise_hash(record.get("thresholds_sha256"))
    current_thresholds = thresholds_payload(suite.thresholds)
    current_threshold_hash = thresholds_sha256(suite.thresholds)
    if not isinstance(signed_thresholds, list) or signed_threshold_hash is None:
        violations.append("missing_thresholds_signature")
    else:
        normalised_signed = []
        for item in signed_thresholds:
            if not isinstance(item, dict):
                normalised_signed = None
                break
            normalised_signed.append(
                {
                    "metric": item.get("metric"),
                    "aggregate": item.get("aggregate"),
                    "op": item.get("op"),
                    "value": item.get("value"),
                    "tier": item.get("tier"),
                }
            )
        if normalised_signed != current_thresholds or signed_threshold_hash != current_threshold_hash:
            violations.append("threshold_changed_after_signing")

    signed_suite_hash = _normalise_hash(record.get("suite_sha256"))
    if signed_suite_hash is None:
        violations.append("missing_suite_hash")
    elif signed_suite_hash != "sha256:" + suite.sha256:
        violations.append("suite_changed_after_signing")

    # Effective time.
    effective = _parse_time(record.get("effective_time"))
    if record.get("effective_time") is None:
        violations.append("missing_effective_time")
    elif effective is None:
        violations.append("invalid_effective_time")
    elif effective > now:
        violations.append("admission_not_yet_effective")

    # Raw trials dataset (not a summary).
    trials = record.get("trials")
    if not isinstance(trials, dict):
        violations.append("missing_raw_trials")
    else:
        dataset_path = trials.get("dataset_path")
        dataset_sha = _normalise_hash(trials.get("sha256"))
        if not isinstance(dataset_path, str) or not dataset_path.strip():
            if {"summary", "success_rate", "rate", "count"} & set(trials):
                violations.append("summary_only_not_raw_trials")
            else:
                violations.append("missing_raw_trials")
        else:
            resolved_trials = _resolve(dataset_path, path.parent)
            problems = _raw_trials_problems(
                resolved_trials, dataset_sha, trials.get("trial_count"), suite
            )
            violations.extend(problems)
            # The evaluated dataset must be the signed raw trials dataset.
            evaluated = Path(data_path)
            if evaluated.is_file() and resolved_trials.is_file():
                if _sha256_file(evaluated) != _sha256_file(resolved_trials):
                    violations.append("evaluated_data_not_signed_trials")
        if dataset_sha is None:
            violations.append("missing_trials_hash")

    # Executor identity.
    executor = record.get("executor")
    if not isinstance(executor, dict) or not all(
        isinstance(executor.get(key), str) and executor[key].strip()
        for key in ("identity", "role")
    ):
        violations.append("missing_executor")

    # Report reference.
    report = record.get("report")
    if not isinstance(report, dict):
        violations.append("missing_report_reference")
    else:
        report_path = report.get("path")
        report_sha = _normalise_hash(report.get("sha256"))
        if not isinstance(report_path, str) or not report_path.strip() or report_sha is None:
            violations.append("missing_report_reference")
        else:
            resolved_report = _resolve(report_path, path.parent)
            if not resolved_report.is_file():
                violations.append("missing_report_reference")
            elif _sha256_file(resolved_report) != report_sha:
                violations.append("report_hash_mismatch")

    # Owner and independent QA sign-off entries.
    signoffs = record.get("signoffs")
    roles_seen: set[str] = set()
    if isinstance(signoffs, list):
        for item in signoffs:
            if not isinstance(item, dict):
                continue
            role = item.get("role")
            name = item.get("name")
            signed_at = _parse_time(item.get("signed_at"))
            if (
                isinstance(role, str)
                and role in REQUIRED_SIGNOFF_ROLES
                and isinstance(name, str)
                and name.strip()
                and signed_at is not None
            ):
                if signed_at > now:
                    violations.append("signoff_in_future")
                else:
                    roles_seen.add(role)
            elif isinstance(role, str) and role in REQUIRED_SIGNOFF_ROLES:
                violations.append("invalid_signoff")
    missing_roles = [role for role in REQUIRED_SIGNOFF_ROLES if role not in roles_seen]
    if missing_roles:
        violations.append("missing_signoff_roles")

    unique = sorted(set(violations))
    return {
        "status": "accepted" if not unique else "refused",
        "violations": unique,
        "missing_signoff_roles": missing_roles,
        "signoff_path": str(path),
        "signoff_schema": schema if isinstance(schema, str) else None,
        "thresholds_sha256": current_threshold_hash,
    }
