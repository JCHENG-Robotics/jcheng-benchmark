#!/usr/bin/env python3
"""Export KIC G1.2 image-lineage and solver-validation samples."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def _matching_hash(first: object, second: object) -> bool:
    return isinstance(first, str) and re.fullmatch(r"[0-9a-f]{64}", first) is not None and first == second


def _image_rows(path: Path) -> list[dict[str, object]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if payload.get("schema") != "jcheng.kic.image_dedup_audit.v2" or any(
        payload.get(field) is not True for field in (
            "image_dedup_reproduced", "all_kept_counts_match",
            "all_kept_state_sequences_match", "sample_image_hash_match",
        )
    ):
        raise ValueError("image audit lacks a verified v2 reference attribution")
    episodes = payload.get("episodes", [])
    sample_checks = payload.get("sample_image_hash_checks", [])
    verified_samples = {
        sample["episode"] for sample in sample_checks
        if sample.get("equal") is True and _matching_hash(sample.get("raw_hash"), sample.get("native_hash"))
    }
    if len(episodes) != 51 or len(sample_checks) != 51 or verified_samples != set(range(51)):
        raise ValueError("image audit lacks one verified native pixel sample per reference episode")
    if {episode["episode"] for episode in episodes} != verified_samples:
        raise ValueError("image audit episodes differ from the verified sample episodes")
    rows = []
    for episode in episodes:
        events = episode["dropped_events"]
        if (
            episode.get("kept_count_matches_native") is not True
            or episode.get("kept_state_sequence_matches_native") is not True
            or episode["kept_frames"] != episode["native_frames"]
            or len(events) != episode["dropped_frames"]
            or episode["raw_frames"] != episode["kept_frames"] + len(events)
        ):
            raise ValueError(f"unverified state or frame alignment for episode {episode['episode']}")
        for event in events:
            cameras = set(event.get("duplicate_cameras", []))
            current_hash = event.get("hash", {})
            previous_hash = event.get("previous_kept_hash", {})
            previous_frame = event.get("previous_frame", {})
            matching_cameras = {
                camera for camera in ("observation.images.top", "observation.images.left_wrist")
                if _matching_hash(current_hash.get(camera), previous_hash.get(camera))
                and type(previous_frame.get(camera)) is int and 0 <= previous_frame[camera] < event["frame_index"]
            }
            attributed = bool(cameras) and cameras == matching_cameras and event.get("episode") == episode["episode"]
            if not attributed:
                raise ValueError(f"unverified duplicate-image attribution for episode {episode['episode']}, frame {event['frame_index']}")
            rows.append(
                {
                    "sample_id": f"ep{episode['episode']:02d}-f{event['frame_index']:04d}",
                    "trial": f"ep{episode['episode']:02d}",
                    "unique_state": bool(event["unique_state_in_native"]),
                    "dropped_during_gripper_motion": bool(event["dropped_during_gripper_motion"]),
                    "temporal_compression_s": float(episode["temporal_compression_s"]),
                    "success": attributed,
                }
            )
    if len(rows) != 586 or len({row["sample_id"] for row in rows}) != len(rows) or sum(
        row["unique_state"] for row in rows
    ) != 94:
        raise ValueError("image audit does not contain 586 distinct drops with 94 unique states")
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
    try:
        image = _image_rows(Path(args.image_audit))
    except (KeyError, TypeError, ValueError) as exc:
        parser.error(f"invalid image audit: {exc}")
    calibration = _calibration_rows(Path(args.calibration_validation), Path(args.calibration_synthetic))
    _write(out / "image-lineage.jsonl", image)
    _write(out / "calibration-validation.jsonl", calibration)
    print(out / "image-lineage.jsonl", len(image))
    print(out / "calibration-validation.jsonl", len(calibration))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
