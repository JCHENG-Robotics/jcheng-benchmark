#!/usr/bin/env python3
"""Export KIC evidence JSON into benchmark JSONL samples.

The source JSON files live in the simulation/learning evidence trees; this
script does not recompute them.  It only projects the already-measured fields
into the benchmark sample format, so the benchmark remains a consumer rather
than a second source of truth.

Usage:
    python3 scripts/kic_export_samples.py \
      --mujoco-json .../mujoco_consistency.json \
      --gazebo-json .../gazebo_consistency.json \
      --historical-json .../historical_fk.json \
      --out-dir /tmp/kic-benchmark
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

TOL_M = 1e-4
TOL_RAD = 1e-4


def _engine_rows(path: Path, engine: str) -> list[dict[str, object]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for configuration, item in payload["configurations"].items():
        for link, errors in item["links"].items():
            translation = float(errors["translation_error_m"])
            orientation = float(errors["orientation_error_rad"])
            rows.append(
                {
                    "sample_id": f"{engine}:{configuration}:{link}",
                    "trial": f"{engine}:{configuration}",
                    "engine": engine,
                    "configuration": configuration,
                    "link": link,
                    "translation_error_m": translation,
                    "orientation_error_rad": orientation,
                    "success": translation <= TOL_M and orientation <= TOL_RAD,
                }
            )
    return rows


def _historical_rows(path: Path) -> list[dict[str, object]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for episode in payload["episodes"]:
        frames = int(episode["frames"])
        valid = int(episode["valid_frames"])
        k1_t = episode.get("k1_translation_max_m")
        k1_r = episode.get("k1_orientation_max_rad")
        rows.append(
            {
                "sample_id": episode["episode_id"],
                "trial": episode["episode_id"],
                "frames": frames,
                "valid_frames": valid,
                "valid_ratio": valid / frames if frames else 0.0,
                "frames_below_base_plane": int(episode["frames_below_base_plane"]),
                "state_firmware_violations": int(episode["state_firmware_violations"]),
                "state_urdf_violations": int(episode["state_urdf_violations"]),
                "k1_translation_max_m": k1_t,
                "k1_orientation_max_rad": k1_r,
                "success": bool(
                    frames > 0
                    and valid == frames
                    and episode["state_firmware_violations"] == 0
                    and k1_t is not None
                    and k1_r is not None
                    and k1_t <= TOL_M
                    and k1_r <= TOL_RAD
                ),
            }
        )
    return rows


def _write(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mujoco-json", required=True)
    parser.add_argument("--gazebo-json", required=True)
    parser.add_argument("--historical-json", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    out = Path(args.out_dir)
    mujoco_rows = _engine_rows(Path(args.mujoco_json), "mujoco")
    gazebo_rows = _engine_rows(Path(args.gazebo_json), "gazebo-sdf")
    if not mujoco_rows or not gazebo_rows:
        raise SystemExit(
            "both engines must contribute measurements: "
            f"mujoco={len(mujoco_rows)} gazebo-sdf={len(gazebo_rows)}"
        )
    engine_rows = mujoco_rows + gazebo_rows
    historical_rows = _historical_rows(Path(args.historical_json))
    _write(out / "engine-consistency.jsonl", engine_rows)
    _write(out / "historical-reconstruction.jsonl", historical_rows)
    print(out / "engine-consistency.jsonl", len(engine_rows))
    print(out / "historical-reconstruction.jsonl", len(historical_rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
