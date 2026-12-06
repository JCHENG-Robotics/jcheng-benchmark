"""OCU Closure L2/L3 benchmark adapters and suite declarations."""

from __future__ import annotations

from pathlib import Path

import pytest

from jcheng_benchmark.adapters import (
    AdapterError,
    l2_gazebo_sample,
    l3_replay_sample,
)
from jcheng_benchmark.unified import load_suite

ROOT = Path(__file__).resolve().parents[1]


def _l2(outcome: str = "PASS_L2_SUBTASK") -> dict:
    return {
        "workstream": "L2",
        "scenario": "nominal",
        "outcome": outcome,
        "gazebo_version": "8.15.0",
        "physics_engine": "dartsim",
        "world_sha256": "sha256:" + "a" * 64,
        "moved": outcome == "PASS_L2_SUBTASK",
        "measured_minus_commanded_rad": {"joint1": 0.04, "joint2": -0.016},
        "mesh_collision_unsupported": True,
    }


def _l3(motion_authority: str = "none", twice: bool = True) -> dict:
    return {
        "workstream": "L3",
        "replay_checked_twice": twice,
        "replay": {
            "mode": "OBSERVATION",
            "dataset_id": "own-real-piper_x-20261129-000004",
            "dataset_root_hash": "sha256:" + "b" * 64,
            "source_class": "own-real",
            "episode_id": "ep_0000",
            "frame_count": 511,
            "valid_frames": 511,
            "monotonic": True,
            "state_measurement_max_abs_diff": 0.0,
            "action_alignment_max_abs_diff": 0.6,
            "motion_authority": motion_authority,
        },
    }


def test_l2_sample_maps_real_fields() -> None:
    sample = l2_gazebo_sample(_l2())
    assert sample["level"] == "L2"
    assert sample["success"] is True
    assert sample["physics_engine"] == "dartsim"
    assert sample["measured_error_rad"] == pytest.approx(0.04)
    assert sample["contact_dynamics_verified"] is False
    assert sample["mesh_collision_unsupported"] is True


def test_l2_fail_closed_is_not_a_task_success() -> None:
    sample = l2_gazebo_sample(_l2("PASS_FAIL_CLOSED"))
    assert sample["success"] is False
    assert sample["safety_tier_passed"] is True


def test_l3_sample_requires_integrity_and_no_authority() -> None:
    sample = l3_replay_sample(_l3())
    assert sample["level"] == "L3"
    assert sample["success"] is True
    assert sample["motion_authority"] == "none"

    assert l3_replay_sample(_l3(twice=False))["success"] is False
    assert l3_replay_sample(_l3(motion_authority="lease"))["safety_tier_passed"] is False


def test_wrong_workstream_is_rejected() -> None:
    with pytest.raises(AdapterError):
        l2_gazebo_sample({"workstream": "L3"})
    with pytest.raises(AdapterError):
        l3_replay_sample({"workstream": "L2"})


def test_closure_suites_load() -> None:
    l2 = load_suite(ROOT / "benchmarks/suites/ocu-l2-gazebo-cell-v1.yaml")
    l3 = load_suite(ROOT / "benchmarks/suites/ocu-l3-real-replay-v1.yaml")
    assert l2.level == "L2" and l2.data_source == "simulation"
    assert l3.level == "L3" and l3.data_source == "recorded"
