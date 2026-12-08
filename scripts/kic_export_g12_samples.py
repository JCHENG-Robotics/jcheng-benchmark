#!/usr/bin/env python3
"""Export KIC G1.2 image-lineage and solver-validation samples."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def _image_rows(path: Path) -> list[dict[str, object]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for episode in payload["episodes"]:
        for event in episode["dropped_events"]:
            rows.append(
                {
                    "sample_id": f"ep{episode['episode']:02d}-f{event['frame_index']:04d}",
                    "trial": f"ep{episode['episode']:02d}",
                    "unique_state": bool(event["unique_state_in_native"]),
                    "dropped_during_gripper_motion": bool(event["dropped_during_gripper_motion"]),
                    "temporal_compression_s": float(episode["temporal_compression_s"]),
                    "success": True,
                }
            )
    return rows


def _calibration_rows(path: Path, synthetic: Path) -> list[dict[str, object]]:
    validation = json.loads(path.read_text(encoding="utf-8"))
    synthetic_data = json.loads(synthetic.read_text(encoding="utf-8"))
    rows = []

    def add(sample_id: str, success: bool, **fields):
        rows.append({"sample_id": sample_id, "trial": sample_id, "success": bool(success), **fields})

    add(
        "multi_start_consistent",
        bool(validation["multi_start"]["consistent"]),
        joint_spread_rad=validation["multi_start"]["max_joint_spread_rad"],
        tcp_spread_m=validation["multi_start"]["max_tcp_spread_m"],
    )
    add(
        "covariance_2sigma",
        float(validation["covariance_coverage"]["within_2sigma"]) >= 0.90,
        coverage_2sigma=validation["covariance_coverage"]["within_2sigma"],
    )
    add(
        "held_out_position",
        float(validation["held_out"]["position_rmse_m"]) <= 1e-3,
        position_rmse_m=validation["held_out"]["position_rmse_m"],
    )
    add(
        "held_out_orientation",
        float(validation["held_out"]["orientation_rmse_rad"]) <= 1e-3,
        orientation_rmse_rad=validation["held_out"]["orientation_rmse_rad"],
    )
    add(
        "robust_huber",
        float(validation["robust_loss"]["huber"]["joint_error_rad_max"]) <= 3e-3
        and float(validation["robust_loss"]["huber"]["tcp_error_m_max"]) <= 5e-4,
        joint_error_rad_max=validation["robust_loss"]["huber"]["joint_error_rad_max"],
        tcp_error_m_max=validation["robust_loss"]["huber"]["tcp_error_m_max"],
    )
    add(
        "gauge_fixed_pose_detected",
        int(synthetic_data["cases"]["base_tcp_fixed_pose"]["rank"]) < 12,
        rank=synthetic_data["cases"]["base_tcp_fixed_pose"]["rank"],
    )
    add(
        "sign_search_positive",
        bool(synthetic_data["cases"]["sign_search"]["winner_is_positive"]),
        candidates=synthetic_data["cases"]["sign_search"]["candidates"],
    )
    return rows


def _write(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--image-audit", required=True)
    parser.add_argument("--calibration-validation", required=True)
    parser.add_argument("--calibration-synthetic", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    out = Path(args.out_dir)
    image = _image_rows(Path(args.image_audit))
    calibration = _calibration_rows(Path(args.calibration_validation), Path(args.calibration_synthetic))
    _write(out / "image-lineage.jsonl", image)
    _write(out / "calibration-validation.jsonl", calibration)
    print(out / "image-lineage.jsonl", len(image))
    print(out / "calibration-validation.jsonl", len(calibration))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
