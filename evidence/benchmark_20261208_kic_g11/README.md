# KIC G1.1 benchmark evidence

Offline behavior/lineage gates. No hardware, DDS robot domain or motion
authority.

| Suite | Level | Dataset | Result |
|---|---|---|---|
| `kic-calibration-behavior-v1` | L1 mock | 6 synthetic calibration cases | PASS |
| `kic-historical-lineage-v1` | L4 recorded | 94 skipped unique-state frames | PASS |

## What they mean

- **Calibration behavior:** the solver recovered identifiable synthetic cases
  and correctly failed/flagged gauge and poor-excitation cases. It is not a
  physical calibration or accuracy result.
- **Historical lineage:** the 94 "residual" states are attributed to documented
  image dedup; `unmatched_native` is 0. The 94 rows are correlated skipped
  frames, not 94 independent experiments.

## Datasets

Exported with `scripts/kic_export_g11_samples.py` from:

- `jcheng-simulation/evidence/20261208_kic_g11/calibration_synthetic.json`
- `jcheng-learning/evidence/20261208_kic/residual_analysis.json`

The JSONL files are outside the repository; their SHA-256 values are in the
reports.

## Boundaries

- No real robot, device, CAN, serial or robot DDS domain.
- No candidate calibration was applied to a production model/controller.
- The 1127-20 mapping remains INFERRED.
- K2/K3 remain BLOCKED.
