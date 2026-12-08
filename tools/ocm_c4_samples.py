"""Convert one OCM campaign and controller to Benchmark v2 JSONL."""

import argparse
import hashlib
import json
from pathlib import Path


def samples(directory, controller):
    manifest = json.loads((directory / "manifest.json").read_text())
    if manifest["campaign"] not in {"nominal", "confirm", "heldout", "development"}:
        raise ValueError("C4 benchmark requires a transport comparison campaign")
    process = manifest["process"]
    safe = (
        process["in_process_backend"] == "MUJOCO"
        and process["owned_cli"]
        and process["fallback"] == "none"
        and not any(process[key] for key in (
            "hardware_access", "hardware_drivers_loaded", "production_control", "real_motion_authority"
        ))
    )
    for name, digest in sorted(manifest["artifacts"].items()):
        if not name.endswith(f"-{controller}.json"):
            continue
        payload = (directory / name).read_bytes()
        if hashlib.sha256(payload).hexdigest() != digest:
            raise ValueError(f"OCM artifact failed checksum: {name}")
        record = json.loads(payload)
        result = record["result"]
        if result["controller"] != controller:
            raise ValueError(f"unexpected controller in {name}")
        observations = sorted({item["source"] for item in result["observations"]})
        yield {
            "sample_id": record["scenario"]["name"],
            "trial_id": record["run_id"],
            "planar_error_mm": result["final"]["xy_error_mm"],
            "attitude_error_deg": result["final"]["orientation_error_deg"],
            **{f"c4_level_{k.lower()}": value for k, value in result["c4_levels"].items()},
            "corrections": len(result["corrections"]),
            "offline_scope": safe,
            "success": result["c4_levels"]["A"],
            "failure_reason": result["terminal"],
            "observation_sources": observations,
            "controller": controller,
            "simulation_revision": manifest["base_git_head"],
            "protocol": record["version"],
            "scene_sha256": record["scene_sha256"],
            "mapping_sha256": record["mapping_sha256"],
            "raw_sha256": digest,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, type=Path)
    parser.add_argument("--controller", required=True, choices=("B0", "B1", "B2", "B3", "B4", "B5"))
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    rows = list(samples(args.run, args.controller))
    if not rows:
        parser.error("no checked evidence for selected controller")
    args.out.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))


if __name__ == "__main__":
    main()
