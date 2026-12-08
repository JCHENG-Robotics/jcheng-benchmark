# Benchmark report — PiPER X 1127-20 canonical reconstruction and K1 consistency

> Result: **pass** — all 6 threshold(s) passed with 20 samples.
> Suite: `kic-historical-reconstruction-v1` at level L4, data source `recorded`.
> Operator: zcode-kic · Host: jerichocheng-linux · Generated: 2026-12-08T03:26:21Z.
> Dataset: `/tmp/kic-benchmark/historical-reconstruction.jsonl` — 20 samples, 20 trials, sha256 `dead4d09c19837ca0064804f9a8761b3ab869a16cda7af9b4f52652ca2b5293f`.
> Suite spec: `benchmarks/suites/kic-historical-reconstruction-v1.yaml`, sha256 `90a309a5c70a8f3b8c09e239be1f00323c82b570ddece78ca8e5cc18fcc19f69`.

## Metrics

| Metric | Aggregate | Value | Unit |
|---|---|---:|---|
| `episode_valid_ratio_min` | count | 20 | ratio |
| `episode_valid_ratio_min` | mean | 1 | ratio |
| `episode_valid_ratio_min` | p50 | 1 | ratio |
| `episode_valid_ratio_min` | p95 | 1 | ratio |
| `episode_valid_ratio_min` | max | 1 | ratio |
| `episode_valid_ratio_min` | min | 1 | ratio |
| `frames_below_base_plane_max` | count | 20 | count |
| `frames_below_base_plane_max` | mean | 0 | count |
| `frames_below_base_plane_max` | p50 | 0 | count |
| `frames_below_base_plane_max` | p95 | 0 | count |
| `frames_below_base_plane_max` | max | 0 | count |
| `frames_below_base_plane_max` | min | 0 | count |
| `state_firmware_violations_max` | count | 20 | count |
| `state_firmware_violations_max` | mean | 0 | count |
| `state_firmware_violations_max` | p50 | 0 | count |
| `state_firmware_violations_max` | p95 | 0 | count |
| `state_firmware_violations_max` | max | 0 | count |
| `state_firmware_violations_max` | min | 0 | count |
| `k1_translation_max_m` | count | 20 | m |
| `k1_translation_max_m` | mean | 4.2874e-07 | m |
| `k1_translation_max_m` | p50 | 4.28632e-07 | m |
| `k1_translation_max_m` | p95 | 4.30744e-07 | m |
| `k1_translation_max_m` | max | 4.31514e-07 | m |
| `k1_translation_max_m` | min | 4.24644e-07 | m |
| `k1_orientation_max_rad` | count | 20 | rad |
| `k1_orientation_max_rad` | mean | 8.34649e-07 | rad |
| `k1_orientation_max_rad` | p50 | 8.34997e-07 | rad |
| `k1_orientation_max_rad` | p95 | 8.36856e-07 | rad |
| `k1_orientation_max_rad` | max | 8.37387e-07 | rad |
| `k1_orientation_max_rad` | min | 8.30999e-07 | rad |
| `episode_success` | rate | 1 | ratio |
| `urdf_violation_frames_max` | count | 20 | count |
| `urdf_violation_frames_max` | mean | 3.15 | count |
| `urdf_violation_frames_max` | p50 | 0 | count |
| `urdf_violation_frames_max` | p95 | 15 | count |
| `urdf_violation_frames_max` | max | 34 | count |
| `urdf_violation_frames_max` | min | 0 | count |

## Thresholds

| Metric | Aggregate | Rule | Actual | Result |
|---|---|---|---:|---|
| `episode_valid_ratio_min` | min | >= 1 | 1 | pass |
| `frames_below_base_plane_max` | max | <= 0 | 0 | pass |
| `state_firmware_violations_max` | max | <= 0 | 0 | pass |
| `k1_translation_max_m` | max | <= 0.0001 | 4.31514e-07 | pass |
| `k1_orientation_max_rad` | max | <= 0.0001 | 8.37387e-07 | pass |
| `episode_success` | rate | >= 1 | 1 | pass |

## Limitations

- The 1127-20 recorder mapping is INFERRED; no recorder manifest or calibration file was found.
- K1 compares two implementations on the same canonical states; it does not prove physical accuracy.
- K2 independent historical pose validation is BLOCKED (no independent pose observation).
- K3 command replay is BLOCKED (control mode and action semantics unconfirmed).
- 63 frames exceed the narrower URDF J4 limit while remaining inside the recorder/firmware envelope; this is recorded by urdf_violation_frames_max, which has no threshold and is not hidden.
- No real robot, device, CAN, serial or hardware access was used.
- The dataset is an external recording identified by SHA-256; the report does not verify how it was captured.
- A benchmark threshold is a project gate, not a safety certification.
- Thresholds apply to the declared aggregates only and do not replace the source repository's acceptance criteria.

## Notes

- KIC-20261208-G1; 1127-20 inferred mapping; K1 only; no hardware

---

This is a benchmark report, not an acceptance report. It does not replace the source repository's `ACCEPTANCE.md`.
