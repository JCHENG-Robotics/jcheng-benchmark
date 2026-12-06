"""Group-aware units of analysis (H-05).

The skill replay agreement suite has eight rows from three camera/trial
groups. Rows inside a group are correlated; the independent unit is the
declared ``trial``. These tests pin the macro aggregation, the group count and
the fail-closed handling of a missing group.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml

from jcheng_benchmark.model import BenchmarkError, load_suite
from jcheng_benchmark.runner import run_suite

BASE: dict[str, Any] = {
    "schema_version": 1,
    "suite": "group-suite",
    "title": "Group suite",
    "level": "L4",
    "data_source": "recorded",
    "description": "Unit test data.",
    "min_samples": 4,
    "metrics": [
        {
            "id": "classification_match",
            "kind": "success_rate",
            "unit": "ratio",
            "source": "classification_match",
        }
    ],
    "thresholds": [],
    "limitations": ["Unit test only."],
}


def _suite(tmp_path: Path, **overrides: Any):
    document = {**BASE, **overrides}
    path = tmp_path / "suite.yaml"
    path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
    return load_suite(path)


def _samples(tmp_path: Path, rows: list[dict[str, Any]]) -> Path:
    path = tmp_path / "samples.jsonl"
    path.write_text(
        "\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8"
    )
    return path


def _rows() -> list[dict[str, Any]]:
    # trial-a has four rows and half match; trial-b has two rows and none match.
    # Pooled rate = 2/6; macro rate = (0.5 + 0.0) / 2 = 0.25.
    return [
        {"sample_id": "a1", "trial": "trial-a", "classification_match": True},
        {"sample_id": "a2", "trial": "trial-a", "classification_match": True},
        {"sample_id": "a3", "trial": "trial-a", "classification_match": False},
        {"sample_id": "a4", "trial": "trial-a", "classification_match": False},
        {"sample_id": "b1", "trial": "trial-b", "classification_match": False},
        {"sample_id": "b2", "trial": "trial-b", "classification_match": False},
    ]


def test_trial_unit_uses_the_macro_rate(tmp_path: Path) -> None:
    spec = _suite(tmp_path, sample_unit="trial", min_groups=2)
    report = run_suite(spec, _samples(tmp_path, _rows()))
    metric = report["metrics"]["classification_match"]
    assert metric["rate"] == pytest.approx(0.25)
    assert metric["pooled_rate"] == pytest.approx(2 / 6)
    assert metric["group_count"] == 2
    assert metric["unit_of_analysis"] == "trial"
    assert report["dataset"]["groups"] == 2
    assert report["dataset"]["group_field"] == "trial"
    assert [group["id"] for group in report["groups"]] == ["trial-a", "trial-b"]
    assert report["groups"][0]["metrics"]["classification_match"]["rate"] == 0.5
    assert report["result"] == "inconclusive"


def test_trial_threshold_is_evaluated_on_the_macro_rate(tmp_path: Path) -> None:
    spec = _suite(
        tmp_path,
        sample_unit="trial",
        min_groups=2,
        thresholds=[
            {
                "metric": "classification_match",
                "aggregate": "rate",
                "op": ">=",
                "value": 0.30,
            }
        ],
    )
    report = run_suite(spec, _samples(tmp_path, _rows()))
    assert report["metrics"]["classification_match"]["rate"] == pytest.approx(0.25)
    assert report["thresholds"][0]["actual"] == pytest.approx(0.25)
    assert report["thresholds"][0]["pass"] is False
    assert report["result"] == "fail"


def test_min_groups_counts_groups_not_rows(tmp_path: Path) -> None:
    spec = _suite(tmp_path, sample_unit="trial", min_groups=3)
    report = run_suite(spec, _samples(tmp_path, _rows()))
    assert report["dataset"]["samples"] == 6
    assert report["dataset"]["groups"] == 2
    assert report["result"] == "inconclusive"
    assert "min_groups 3" in report["result_reason"]


def test_trial_unit_requires_a_trial_on_every_sample(tmp_path: Path) -> None:
    spec = _suite(tmp_path, sample_unit="trial", min_groups=2)
    rows = _rows()
    del rows[0]["trial"]
    with pytest.raises(BenchmarkError, match="requires a non-empty trial"):
        run_suite(spec, _samples(tmp_path, rows))


def test_min_groups_requires_the_trial_unit_at_load(tmp_path: Path) -> None:
    with pytest.raises(BenchmarkError, match="min_groups requires"):
        _suite(tmp_path, min_groups=2)


def test_default_unit_stays_per_sample(tmp_path: Path) -> None:
    spec = _suite(tmp_path)
    report = run_suite(spec, _samples(tmp_path, _rows()))
    assert spec.sample_unit == "sample"
    assert report["dataset"]["groups"] is None
    assert report["groups"] is None
    assert report["metrics"]["classification_match"]["rate"] == pytest.approx(2 / 6)
