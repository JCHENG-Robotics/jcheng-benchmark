"""The G1.1 lineage exporter must carry the analysis's unmatched count."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import kic_export_g11_samples as exporter  # noqa: E402


def _payload(tmp_path: Path, unmatched: int) -> Path:
    frames = [
        {"episode": 0, "raw_frame_index": 355, "nearest_distance": 0.0022},
        {"episode": 1, "raw_frame_index": 10, "nearest_distance": 0.0010},
    ]
    path = tmp_path / "residual_analysis.json"
    path.write_text(
        json.dumps(
            {
                "native_states_unmatched": unmatched,
                "skipped_unique_state_frames": len(frames),
                "unique_skipped_frames": frames,
            }
        ),
        encoding="utf-8",
    )
    return path


def test_zero_unmatched_passes(tmp_path):
    rows = exporter._residual_rows(_payload(tmp_path, 0))
    assert {row["unmatched_native"] for row in rows} == {0}
    assert all(row["success"] for row in rows)


def test_unmatched_regression_fails_the_gate(tmp_path):
    rows = exporter._residual_rows(_payload(tmp_path, 2))
    assert {row["unmatched_native"] for row in rows} == {2}
    assert not any(row["success"] for row in rows)


def test_missing_unmatched_is_rejected(tmp_path):
    path = tmp_path / "residual_analysis.json"
    path.write_text(json.dumps({"unique_skipped_frames": []}), encoding="utf-8")
    with pytest.raises(SystemExit):
        exporter._residual_rows(path)
