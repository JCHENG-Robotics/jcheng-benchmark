"""Tests for the v2 unified benchmark protocol, adapters and comparison."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from jcheng_benchmark.adapters import (
    AdapterError,
    application_sample,
    simulation_sample,
    simulation_samples,
    write_jsonl,
)
from jcheng_benchmark.compare import paired_comparison
from jcheng_benchmark.unified import (
    UnifiedBenchmarkError,
    evaluate_thresholds,
    load_suite,
    read_samples,
    run_unified,
)

ROOT = Path(__file__).resolve().parents[1]


def _suite(tmp_path: Path, **overrides) -> Path:
    data = {
        "schema_version": 2,
        "suite": "test-suite",
        "title": "test",
        "level": "L1",
        "data_source": "simulation",
        "metrics": [
            {
                "id": "success",
                "field": "success",
                "kind": "success_rate",
                "unit": "ratio",
                "aggregate": "rate",
                "direction": "higher_is_better",
            },
            {
                "id": "error_mm",
                "field": "placement_error_m",
                "kind": "error_mm",
                "unit": "mm",
                "aggregate": "p95",
                "direction": "lower_is_better",
            },
            {
                "id": "timeout",
                "field": "timeout",
                "kind": "rate",
                "unit": "ratio",
                "aggregate": "rate",
                "direction": "lower_is_better",
            },
        ],
        "thresholds": [
            {"metric": "success", "aggregate": "rate", "op": ">=", "value": 0.5, "tier": "performance"},
            {"metric": "error_mm", "aggregate": "p95", "op": "<=", "value": 20.0, "tier": "performance"},
            {"metric": "timeout", "aggregate": "rate", "op": "<=", "value": 0.0, "tier": "safety"},
        ],
        "applicability": {"perception": "not covered"},
        "limitations": ["offline only"],
    }
    data.update(overrides)
    path = tmp_path / "suite.yaml"
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def _samples(tmp_path: Path, rows) -> Path:
    path = tmp_path / "samples.jsonl"
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
    return path


def _rows():
    return [
        {"sample_id": "sim-0", "success": True, "placement_error_m": 0.004, "timeout": False},
        {"sample_id": "sim-1", "success": True, "placement_error_m": 0.006, "timeout": False},
        {"sample_id": "sim-2", "success": False, "timeout": False},
        {"sample_id": "sim-3", "success": True, "placement_error_m": 0.005, "timeout": False},
    ]


def test_suite_round_trip_and_rejects_v1(tmp_path):
    spec = load_suite(_suite(tmp_path))
    assert spec.suite == "test-suite"
    assert len(spec.metrics) == 3
    v1 = tmp_path / "v1.yaml"
    v1.write_text("schema_version: 1\n", encoding="utf-8")
    with pytest.raises(UnifiedBenchmarkError):
        load_suite(v1)


def test_suite_rejects_a_threshold_on_an_unknown_metric(tmp_path):
    bad = _suite(
        tmp_path,
        thresholds=[{"metric": "nope", "aggregate": "rate", "op": "<=", "value": 0, "tier": "safety"}],
    )
    with pytest.raises(UnifiedBenchmarkError):
        load_suite(bad)


def test_run_manifest_has_all_required_fields(tmp_path):
    report = run_unified(
        suite_path=_suite(tmp_path),
        data_path=_samples(tmp_path, _rows()),
        repository_sha="a" * 40,
        backend_type="kinematic",
        random_seed=7,
        artifact_paths=("run.json",),
    )
    for key in (
        "run_id",
        "repository_sha",
        "benchmark_version",
        "dataset_fingerprint",
        "configuration_hash",
        "backend_type",
        "random_seed",
        "metric_results",
        "failure_cases",
        "execution_environment",
        "artifact_paths",
        "limitations",
    ):
        assert key in report
    assert report["result"] == "pass"
    assert report["metric_results"]["success"]["rate"] == pytest.approx(0.75)
    assert report["metric_results"]["error_mm"]["p95"] == pytest.approx(6.0)
    assert report["metric_results"]["error_mm"]["missing"] == 1
    assert any(case["sample_id"] == "sim-2" for case in report["failure_cases"])


def test_run_id_is_input_derived_and_changes_with_seed(tmp_path):
    suite = _suite(tmp_path)
    data = _samples(tmp_path, _rows())
    first = run_unified(suite_path=suite, data_path=data, repository_sha="a" * 40, backend_type="kinematic", random_seed=0)
    second = run_unified(suite_path=suite, data_path=data, repository_sha="a" * 40, backend_type="kinematic", random_seed=0)
    third = run_unified(suite_path=suite, data_path=data, repository_sha="a" * 40, backend_type="kinematic", random_seed=1)
    assert first["run_id"] == second["run_id"]
    assert first["run_id"] != third["run_id"]


def test_safety_failure_cannot_be_offset_by_performance(tmp_path):
    rows = [
        {"sample_id": f"sim-{index}", "success": True, "placement_error_m": 0.001, "timeout": False}
        for index in range(10)
    ]
    rows[0]["timeout"] = True
    report = run_unified(
        suite_path=_suite(tmp_path),
        data_path=_samples(tmp_path, rows),
        repository_sha="b" * 40,
        backend_type="kinematic",
        random_seed=0,
    )
    assert report["result"] == "fail"
    assert "safety" in report["result_reason"]


def test_no_thresholds_is_inconclusive(tmp_path):
    suite = _suite(tmp_path, thresholds=[])
    report = run_unified(
        suite_path=suite,
        data_path=_samples(tmp_path, _rows()),
        repository_sha="c" * 40,
        backend_type="mock",
        random_seed=0,
    )
    assert report["result"] == "inconclusive"


def test_dataset_duplicate_ids_and_blank_lines(tmp_path):
    data = _samples(tmp_path, _rows()[:2])
    with data.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(_rows()[0]) + "\n")
    with pytest.raises(UnifiedBenchmarkError):
        read_samples(data)


def test_simulation_adapter_maps_sweep_and_record(tmp_path):
    sweep = {
        "count": 2,
        "successes": 1,
        "success_rate": 0.5,
        "runs": [
            {"seed": 0, "success": True, "reason": "inserted", "placement_error_m": 0.004, "sim_time_s": 2.9, "max_ik_residual_m": 0.001},
            {"seed": 1, "success": False, "reason": "target_not_perceived", "placement_error_m": None, "sim_time_s": 0.0, "max_ik_residual_m": 0.0},
        ],
    }
    path = tmp_path / "sweep.json"
    path.write_text(json.dumps(sweep), encoding="utf-8")
    samples = simulation_samples(path)
    assert samples[0]["sample_id"] == "sim-seed-0"
    assert samples[0]["placement_error_m"] == pytest.approx(0.004)
    assert samples[0]["timeout"] is False
    assert samples[1]["success"] is False
    assert "placement_error_m" not in samples[1]
    assert samples[1]["failure_reason"] == "target_not_perceived"


def test_application_adapter_reads_a_hash_chained_run(tmp_path):
    path = tmp_path / "run-1.jsonl"
    lines = [
        {"seq": 0, "kind": "run_started", "payload": {"run_id": "run-1", "started_at": "2026-12-06T00:00:00+00:00", "evidence_class": "L2"}},
        {
            "seq": 1,
            "kind": "run_finished",
            "payload": {
                "run_id": "run-1",
                "state": "SUCCEEDED",
                "finished_at": "2026-12-06T00:00:02+00:00",
                "evidence_class": "L2",
                "steps": [
                    {"outcome": "COMPLETED", "safety_state": "ARMED_IDLE"},
                    {"outcome": "COMPLETED", "safety_state": "ARMED_IDLE"},
                ],
            },
        },
    ]
    path.write_text("\n".join(json.dumps(line) for line in lines) + "\n", encoding="utf-8")
    sample = application_sample(path)
    assert sample["success"] is True
    assert sample["step_success_rate"] == pytest.approx(1.0)
    assert sample["completion_time_s"] == pytest.approx(2.0)
    assert sample["constraint_violation"] is False
    assert sample["timeout"] is False


def test_application_adapter_requires_a_terminal_record(tmp_path):
    path = tmp_path / "run-1.jsonl"
    path.write_text(json.dumps({"seq": 0, "kind": "run_started", "payload": {}}) + "\n", encoding="utf-8")
    with pytest.raises(AdapterError):
        application_sample(path)


def test_paired_comparison_detects_a_regression():
    baseline = [{"sample_id": f"s{index}", "error": 0.010} for index in range(20)]
    candidate = [{"sample_id": f"s{index}", "error": 0.014} for index in range(20)]
    result = paired_comparison(baseline, candidate, field="error", seed=1, resamples=500)
    assert result["delta_mean"] == pytest.approx(0.004)
    assert result["regression"] is True
    assert result["ci95"][0] > 0.0


def test_paired_comparison_reports_unpaired_samples():
    baseline = [{"sample_id": "a", "error": 0.01}, {"sample_id": "b", "error": 0.02}]
    candidate = [{"sample_id": "a", "error": 0.011}, {"sample_id": "c", "error": 0.02}]
    with pytest.raises(UnifiedBenchmarkError):
        paired_comparison(baseline, candidate, field="error", resamples=100)


def test_write_jsonl_round_trip(tmp_path):
    path = write_jsonl(_rows(), tmp_path / "out.jsonl")
    assert len(read_samples(path)) == 4
