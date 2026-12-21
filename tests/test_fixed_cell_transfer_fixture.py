"""SCEN-01 / BENCH-01 offline fixture checks for the fixed-cell transfer suite."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from jcheng_benchmark.unified import load_suite, read_samples, run_unified

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures" / "fixed_cell_transfer"
SUITE = ROOT / "benchmarks" / "suites" / "fixed-cell-transfer-v1.yaml"
EXPECTED_OFFLINE_SOURCE = "mock"


def _validate_formal(samples: list[dict]) -> list[str]:
    """Return failure codes that prevent a sample from entering the success numerator.

    This mirrors the pre-registered protocol rules in E03: started trials stay in
    the denominator, unknown verdicts never count as success, each failure class
    is separate, trial IDs are unique and thresholds/protocol must be frozen.
    """

    codes: list[str] = []
    seen: set[str] = set()
    for sample in samples:
        trial_id = sample.get("trial_id")
        if trial_id in seen:
            codes.append("duplicate_trial")
        seen.add(trial_id)
        if sample.get("source") != EXPECTED_OFFLINE_SOURCE:
            codes.append("source_mixed")
        if sample.get("protocol_frozen") is not True:
            codes.append("threshold_edited_before_sign")
        success = sample.get("success") is True
        verdict = sample.get("physical_verdict")
        if sample.get("edge_only") and success:
            codes.append("edge_only_counted_success")
        if sample.get("slipped_after_release") and success:
            codes.append("slipped_counted_success")
        if sample.get("safety_abort") and success:
            codes.append("safety_abort_counted_success")
        if sample.get("side_view_present") is False and (success or verdict == "success"):
            codes.append("missing_side_view")
        if verdict == "unknown" and success:
            codes.append("unknown_counted_success")
        if verdict != "success" and success:
            codes.append("verdict_success_mismatch")
    return sorted(set(codes))


def _manual_score(samples: list[dict]) -> tuple[int, int, float]:
    """Hand-computable numerator/denominator for the started formal trials."""

    denominator = len({sample["trial_id"] for sample in samples})
    numerator = 0
    for sample in samples:
        if (
            sample.get("physical_verdict") == "success"
            and sample.get("success") is True
            and not sample.get("edge_only")
            and not sample.get("slipped_after_release")
            and not sample.get("safety_abort")
            and sample.get("side_view_present") is True
            and sample.get("protocol_frozen") is True
        ):
            numerator += 1
    return numerator, denominator, numerator / denominator


def _codes(name: str) -> list[str]:
    return _validate_formal(read_samples(FIXTURES / name))


def test_draft_suite_declares_safety_and_performance_bounds() -> None:
    spec = load_suite(SUITE)
    assert spec.suite == "fixed-cell-transfer-v1"
    assert spec.level == "L3"
    assert spec.data_source == "mock"
    tiers = {item.metric: (item.op, item.value, item.tier) for item in spec.thresholds}
    assert tiers["safety_abort_rate"] == ("<=", 0.0, "safety")
    assert tiers["task_success_rate"] == (">=", 0.9, "performance")


def test_positive_fixture_matches_manual_fraction_and_runner() -> None:
    samples = read_samples(FIXTURES / "formal_mock.jsonl")
    assert _validate_formal(samples) == []
    numerator, denominator, rate = _manual_score(samples)
    assert (numerator, denominator, rate) == (9, 10, 0.9)
    report = run_unified(
        suite_path=SUITE,
        data_path=FIXTURES / "formal_mock.jsonl",
        repository_sha="0" * 40,
        backend_type="mock",
        random_seed=0,
    )
    assert report["metric_results"]["task_success_rate"]["rate"] == rate
    assert report["metric_results"]["edge_only_rate"]["rate"] == 0.1
    assert report["metric_results"]["safety_abort_rate"]["rate"] == 0.0
    assert report["result"] == "pass"
    assert report["evidence_class"] == "mock"
    assert report["formal_eligible"] is False
    assert any("mock" in item.lower() for item in report["limitations"])


def test_negative_fixtures_are_separable() -> None:
    assert "edge_only_counted_success" in _codes("negative_edge_only_mislabel.jsonl")
    assert "slipped_counted_success" in _codes("negative_slipped_mislabel.jsonl")
    assert "duplicate_trial" in _codes("negative_duplicate_trial.jsonl")
    assert "missing_side_view" in _codes("negative_missing_side_view.jsonl")
    assert "source_mixed" in _codes("negative_historical_mixed.jsonl")
    assert "threshold_edited_before_sign" in _codes("negative_threshold_edited.jsonl")
    assert "safety_abort_counted_success" in _codes("negative_safety_abort.jsonl")


def test_fixture_classes_are_all_distinct_and_marked_mock() -> None:
    for name in (
        "formal_mock.jsonl",
        "negative_edge_only_mislabel.jsonl",
        "negative_slipped_mislabel.jsonl",
        "negative_duplicate_trial.jsonl",
        "negative_missing_side_view.jsonl",
        "negative_historical_mixed.jsonl",
        "negative_threshold_edited.jsonl",
        "negative_safety_abort.jsonl",
    ):
        for line in (FIXTURES / name).read_text(encoding="utf-8").splitlines():
            payload = json.loads(line)
            assert payload["source"] in {"mock", "historical"}


ADMISSION = ROOT / "benchmarks" / "admissions" / "fixed-cell-transfer-v1.json"


def test_admission_separates_offline_mock_from_unverified_site_trials() -> None:
    payload = json.loads(ADMISSION.read_text(encoding="utf-8"))
    assert payload["schema"] == "jcheng.benchmark.admission.v1"
    assert payload["offline_suite"]["status"] == "draft"
    assert payload["offline_suite"]["level"] == "L3"
    assert payload["offline_suite"]["data_source"] == "mock"
    assert payload["site_trials"]["status"] == "unverified"
    missing = set(payload["site_trials"]["missing"])
    assert {
        "signed_protocol",
        "signed_thresholds",
        "effective_time",
        "raw_trials_dataset",
        "executor_identity",
        "report_reference",
        "owner_signoff",
        "independent_qa_signoff",
    } <= missing
    actual = hashlib.sha256(SUITE.read_bytes()).hexdigest()
    assert payload["suite_sha256"] == f"sha256:{actual}"
    spec = load_suite(SUITE)
    assert spec.level == "L3"
    assert spec.data_source == "mock"
