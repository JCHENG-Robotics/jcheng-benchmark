"""Formal evaluation gate: sign-off, signed thresholds, raw trials, report refs."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import yaml

from jcheng_benchmark.formal import (
    FORMAL_SIGNOFF_SCHEMA,
    thresholds_payload,
    thresholds_sha256,
)
from jcheng_benchmark.unified import load_suite, run_unified

ROOT = Path(__file__).resolve().parents[1]


def _sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def _formal_suite(tmp_path: Path, *, threshold: float = 0.9) -> Path:
    data = {
        "schema_version": 2,
        "suite": "formal-fixture",
        "title": "Formal site-trial fixture",
        "level": "L5",
        "data_source": "hardware",
        "metrics": [
            {
                "id": "task_success_rate",
                "field": "success",
                "kind": "success_rate",
                "unit": "ratio",
                "aggregate": "rate",
                "direction": "higher_is_better",
            },
            {
                "id": "safety_abort_rate",
                "field": "safety_abort",
                "kind": "rate",
                "unit": "ratio",
                "aggregate": "rate",
                "direction": "lower_is_better",
            },
        ],
        "thresholds": [
            {"metric": "safety_abort_rate", "aggregate": "rate", "op": "<=", "value": 0.0, "tier": "safety"},
            {"metric": "task_success_rate", "aggregate": "rate", "op": ">=", "value": threshold, "tier": "performance"},
        ],
        "limitations": ["synthetic formal-gate fixture only"],
    }
    path = tmp_path / "suite.yaml"
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def _trials(tmp_path: Path, count: int = 10) -> Path:
    rows = [
        {
            "sample_id": f"trial-{index:03d}",
            "trial_id": f"trial-{index:03d}",
            "success": True,
            "safety_abort": False,
        }
        for index in range(1, count + 1)
    ]
    path = tmp_path / "trials.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
    return path


def _signoff(tmp_path: Path, suite_path: Path, trials_path: Path, **overrides) -> Path:
    protocol = tmp_path / "protocol.md"
    protocol.write_text("# signed formal protocol\n", encoding="utf-8")
    report = tmp_path / "site-report.json"
    report.write_text(json.dumps({"raw_report": "site-report", "trials": 10}) + "\n", encoding="utf-8")
    suite = load_suite(suite_path)
    record = {
        "schema": FORMAL_SIGNOFF_SCHEMA,
        "suite": suite.suite,
        "status": "signed",
        "suite_sha256": "sha256:" + suite.sha256,
        "thresholds": thresholds_payload(suite.thresholds),
        "thresholds_sha256": thresholds_sha256(suite.thresholds),
        "protocol": {"path": protocol.name, "sha256": _sha(protocol)},
        "effective_time": "2026-12-17T00:00:00Z",
        "trials": {
            "dataset_path": trials_path.name,
            "sha256": _sha(trials_path),
            "trial_count": 10,
        },
        "executor": {"identity": "site-operator-1", "role": "site operator"},
        "report": {"path": report.name, "sha256": _sha(report)},
        "signoffs": [
            {"role": "owner", "name": "owner-1", "signed_at": "2026-12-17T00:00:00Z"},
            {"role": "independent_qa", "name": "qa-1", "signed_at": "2026-12-17T00:00:00Z"},
        ],
    }
    record.update(overrides)
    path = tmp_path / "signoff.json"
    path.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _run(suite_path: Path, data_path: Path, signoff_path: Path | None):
    return run_unified(
        suite_path=suite_path,
        data_path=data_path,
        repository_sha="a" * 40,
        backend_type="hardware",
        random_seed=0,
        formal=True,
        signoff_path=signoff_path,
    )


def test_signed_formal_record_can_produce_a_pass(tmp_path):
    suite = _formal_suite(tmp_path)
    trials = _trials(tmp_path)
    signoff = _signoff(tmp_path, suite, trials)
    report = _run(suite, trials, signoff)
    assert report["result"] == "pass"
    assert report["formal_eligible"] is True
    assert report["formal_gate"]["status"] == "accepted"
    assert report["formal_gate"]["violations"] == []
    assert not any("not a hardware or formal site-trial" in item for item in report["limitations"])
    assert not any("not an accepted formal site-trial" in item for item in report["limitations"])


def test_missing_signoff_record_refuses_pass(tmp_path):
    suite = _formal_suite(tmp_path)
    trials = _trials(tmp_path)
    report = _run(suite, trials, None)
    assert report["result"] == "inconclusive"
    assert "missing_signoff_record" in report["formal_gate"]["violations"]
    assert "formal evaluation refused" in report["result_reason"]


def test_missing_independent_qa_role_refuses_pass(tmp_path):
    suite = _formal_suite(tmp_path)
    trials = _trials(tmp_path)
    signoff = _signoff(
        tmp_path,
        suite,
        trials,
        signoffs=[{"role": "owner", "name": "owner-1", "signed_at": "2026-12-17T00:00:00Z"}],
    )
    report = _run(suite, trials, signoff)
    assert report["result"] == "inconclusive"
    assert "missing_signoff_roles" in report["formal_gate"]["violations"]
    assert report["formal_gate"]["missing_signoff_roles"] == ["independent_qa"]


def test_threshold_changed_after_signing_refuses_pass(tmp_path):
    suite = _formal_suite(tmp_path)
    trials = _trials(tmp_path)
    signoff = _signoff(tmp_path, suite, trials)
    # Rewrite the suite threshold and re-pin only the suite hash; the signed
    # threshold list/hash must still catch the edit.
    _formal_suite(tmp_path, threshold=0.8)
    record = json.loads(signoff.read_text(encoding="utf-8"))
    record["suite_sha256"] = "sha256:" + load_suite(suite).sha256
    signoff.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = _run(suite, trials, signoff)
    assert report["result"] == "inconclusive"
    assert "threshold_changed_after_signing" in report["formal_gate"]["violations"]


def test_summary_only_dataset_refuses_pass(tmp_path):
    suite = _formal_suite(tmp_path)
    trials = _trials(tmp_path)
    signoff = _signoff(tmp_path, suite, trials)
    summary = tmp_path / "summary.json"
    summary.write_text(json.dumps({"count": 10, "success_rate": 1.0}) + "\n", encoding="utf-8")
    record = json.loads(signoff.read_text(encoding="utf-8"))
    record["trials"] = {"dataset_path": summary.name, "sha256": _sha(summary), "trial_count": 10}
    signoff.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = _run(suite, trials, signoff)
    assert report["result"] == "inconclusive"
    assert "summary_only_not_raw_trials" in report["formal_gate"]["violations"]


def test_missing_raw_trials_and_report_reference_refuse_pass(tmp_path):
    suite = _formal_suite(tmp_path)
    trials = _trials(tmp_path)
    signoff = _signoff(tmp_path, suite, trials)
    record = json.loads(signoff.read_text(encoding="utf-8"))
    record["trials"] = {"summary": {"trial_count": 10, "success_rate": 1.0}}
    record["report"] = {}
    signoff.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = _run(suite, trials, signoff)
    violations = report["formal_gate"]["violations"]
    assert report["result"] == "inconclusive"
    assert "summary_only_not_raw_trials" in violations
    assert "missing_report_reference" in violations


def test_duplicate_trial_ids_refuse_formal_pass(tmp_path):
    suite = _formal_suite(tmp_path)
    rows = [
        {
            "sample_id": f"sample-{index:03d}",
            "success": index <= 8,
            "safety_abort": False,
        }
        for index in range(1, 11)
    ]
    for index in range(1, 11):
        rows.append({
            "sample_id": f"sample-{index + 100:03d}",
            "trial_id": f"trial-{index:03d}",
            "success": True,
            "safety_abort": False,
        })
    for index in range(1, 11):
        row = rows[index - 1]
        row["trial_id"] = f"trial-{index:03d}"
    trials = tmp_path / "trials.jsonl"
    trials.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
    signoff = _signoff(tmp_path, suite, trials, trials={
        "dataset_path": trials.name, "sha256": _sha(trials), "trial_count": 10,
    })
    report = _run(suite, trials, signoff)
    assert report["result"] == "inconclusive"
    assert "duplicate_trial_ids" in report["formal_gate"]["violations"]


def test_missing_thresholded_trial_outcome_refuses_formal_pass(tmp_path):
    suite = _formal_suite(tmp_path)
    rows = []
    for index in range(1, 11):
        row = {
            "sample_id": f"sample-{index:03d}",
            "trial_id": f"trial-{index:03d}",
            "safety_abort": False,
        }
        if index <= 8:
            row["success"] = True
        rows.append(row)
    trials = tmp_path / "trials.jsonl"
    trials.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
    signoff = _signoff(tmp_path, suite, trials, trials={
        "dataset_path": trials.name, "sha256": _sha(trials), "trial_count": 10,
    })
    report = _run(suite, trials, signoff)
    assert report["result"] == "inconclusive"
    assert "missing_trial_outcomes" in report["formal_gate"]["violations"]


def test_future_effective_time_and_signatures_refuse_formal_pass(tmp_path):
    suite = _formal_suite(tmp_path)
    trials = _trials(tmp_path)
    signoff = _signoff(
        tmp_path,
        suite,
        trials,
        effective_time="2099-01-01T00:00:00Z",
        signoffs=[
            {"role": "owner", "name": "owner-1", "signed_at": "2099-01-01T00:00:00Z"},
            {"role": "independent_qa", "name": "qa-1", "signed_at": "2099-01-01T00:00:00Z"},
        ],
    )
    report = _run(suite, trials, signoff)
    violations = report["formal_gate"]["violations"]
    assert report["result"] == "inconclusive"
    assert "admission_not_yet_effective" in violations
    assert "signoff_in_future" in violations


def test_formal_coverage_limitations_distinguish_unsigned_and_refused(tmp_path):
    suite = _formal_suite(tmp_path)
    trials = _trials(tmp_path)
    unsigned = run_unified(
        suite_path=suite,
        data_path=trials,
        repository_sha="a" * 40,
        backend_type="hardware",
        random_seed=0,
    )
    assert unsigned["result"] == "pass"
    assert any("formal-eligible" in item for item in unsigned["limitations"])
    assert not any("not a hardware or formal site-trial" in item for item in unsigned["limitations"])
    refused = _run(suite, trials, None)
    assert refused["result"] == "inconclusive"
    assert any("formal admission gate refused" in item for item in refused["limitations"])
    assert not any("not a hardware or formal site-trial" in item for item in refused["limitations"])


def test_offline_mock_suite_is_not_formal_eligible():
    fixed_suite = ROOT / "benchmarks" / "suites" / "fixed-cell-transfer-v1.yaml"
    fixture = ROOT / "tests" / "fixtures" / "fixed_cell_transfer" / "formal_mock.jsonl"
    offline = run_unified(
        suite_path=fixed_suite,
        data_path=fixture,
        repository_sha="0" * 40,
        backend_type="mock",
        random_seed=0,
    )
    assert offline["result"] == "pass"  # mock fixture check only
    assert offline["evidence_class"] == "mock"
    assert offline["formal_eligible"] is False
    assert any("mock" in item.lower() for item in offline["limitations"])
    refused = _run(fixed_suite, fixture, None)
    assert refused["result"] == "inconclusive"
    assert "offline_or_mock_suite_not_formal_eligible" in refused["formal_gate"]["violations"]
