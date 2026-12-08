#!/usr/bin/env python3
"""Export KIC G1.1 calibration/residual evidence into benchmark JSONL."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def _calibration_rows(path: Path) -> list[dict[str, object]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    cases = payload["cases"]
    rows = []

    def add(case_id, success, **fields):
        rows.append({"sample_id": case_id, "trial": case_id, "success": bool(success), **fields})

    identifiable = cases["identifiable_fixed_base"]
    add(
        "identifiable_fixed_base",
        identifiable["rank"] == 9 and identifiable["max_abs_error"] < 1e-3,
        rank=identifiable["rank"],
        max_abs_error=identifiable["max_abs_error"],
    )
    full = cases["base_tcp_full_diversity"]
    add(
        "base_tcp_full_diversity",
        full["rank"] == 12 and full["max_abs_error"] < 1e-3,
        rank=full["rank"],
        max_abs_error=full["max_abs_error"],
    )
    fixed = cases["base_tcp_fixed_pose"]
    add(
        "base_tcp_fixed_pose",
        fixed["rank"] < 12 and (fixed["condition_number"] or 0) > 1e8,
        rank=fixed["rank"],
        condition_number=fixed["condition_number"],
    )
    robust = cases["outlier_robust"]
    add(
        "outlier_robust",
        robust["rank"] == 9 and robust["max_abs_error"] < 1e-3,
        rank=robust["rank"],
        max_abs_error=robust["max_abs_error"],
    )
    poor = cases["poor_excitation"]
    add(
        "poor_excitation",
        poor["rank"] < 9,
        rank=poor["rank"],
        condition_number=poor["condition_number"],
    )
    add(
        "sign_search",
        bool(cases["sign_search"]["winner_is_positive"]),
        candidates=cases["sign_search"]["candidates"],
    )
    return rows


def _residual_rows(path: Path) -> list[dict[str, object]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if "native_states_unmatched" not in payload:
        raise SystemExit(
            f"{path}: residual analysis does not report native_states_unmatched, "
            "so the lineage gate cannot be derived from it"
        )
    unmatched = int(payload["native_states_unmatched"])
    declared_unique = payload.get("skipped_unique_state_frames")
    frames = payload["unique_skipped_frames"]
    if declared_unique is not None and int(declared_unique) != len(frames):
        raise SystemExit(
            f"{path}: skipped_unique_state_frames={declared_unique} but "
            f"{len(frames)} unique frames are listed"
        )
    rows = []
    for item in frames:
        rows.append(
            {
                "sample_id": f"ep{item['episode']:02d}-f{item['raw_frame_index']:04d}",
                "trial": f"ep{item['episode']:02d}",
                "unique_state_in_native": True,
                # The source analysis's unmatched count, not a manufactured
                # zero: the gate must fail when the analysis shows a regression.
                "unmatched_native": unmatched,
                "nearest_state_distance": float(item["nearest_distance"]),
                "success": unmatched == 0,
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
    parser.add_argument("--calibration", required=True)
    parser.add_argument("--residual", required=True)
    parser.add_argument("--out-dir", required=True)
    args = parser.parse_args()
    out = Path(args.out_dir)
    calibration = _calibration_rows(Path(args.calibration))
    residual = _residual_rows(Path(args.residual))
    _write(out / "calibration-behavior.jsonl", calibration)
    _write(out / "historical-lineage.jsonl", residual)
    print(out / "calibration-behavior.jsonl", len(calibration))
    print(out / "historical-lineage.jsonl", len(residual))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
