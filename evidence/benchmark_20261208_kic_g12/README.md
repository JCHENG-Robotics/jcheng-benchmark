# KIC G1.2 benchmark evidence

| Suite | Level | Samples | Result |
|---|---|---:|---|
| `kic-image-lineage-v1` | L4 recorded | 586 | PASS |
| `kic-calibration-validation-v1` | L1 mock | 7 | PASS |

## Meaning

- **Image lineage:** all 586 dropped reference frames are attributed by the
  reproduced image-dedup rule; 94 unique-state drops and 5 gripper-motion drops
  remain recorded limitations. The suite is not a claim that dedup is harmless.
  The exporter requires a v2 audit with episode/state agreement, matching
  top-camera PNG samples from all 51 episodes and matching current/previous
  kept-frame hashes for each drop. The rerun produced the same JSONL digest.
- **Calibration validation:** the solver passes multi-start, covariance,
  held-out, robust-loss, gauge-detection and sign-search behavior checks. It is
  synthetic behavior, not physical calibration.

## Datasets

Exported with `scripts/kic_export_g12_samples.py` from:

- `jcheng-learning/evidence/20261208_kic_g12/image_dedup_audit.json`
- `jcheng-simulation/evidence/20261208_kic_g12/calibration_validation.json`
- `jcheng-simulation/evidence/20261208_kic_g12/calibration_synthetic.json`

JSONL files are outside git; report SHA-256 values identify them.

## Boundaries

No hardware, real robot, device, CAN, serial or robot DDS access. No candidate
calibration was applied. K2/K3 remain BLOCKED; physical calibration NO.
