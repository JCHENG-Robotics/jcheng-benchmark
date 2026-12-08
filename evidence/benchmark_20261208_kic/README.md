# KIC-20261208-G1 benchmark evidence

Offline numerical and reconstruction gates. No hardware, DDS robot domain or
motion authority. The datasets are external; the JSONL files are not committed.

| Suite | Level | Dataset | Result |
|---|---|---|---|
| `kic-kinematic-consistency-v1` | L1 mock | 5,344 engine/link samples from `mujoco_consistency.json` and `gazebo_consistency.json` | PASS |
| `kic-historical-reconstruction-v1` | L4 recorded | 20 episodes from `historical_fk.json` | PASS |

Reports:

- `engine-consistency.json` / `.md`
- `historical-reconstruction.json` / `.md`

## Dataset provenance

The JSONL datasets were exported with:

```bash
python3 scripts/kic_export_samples.py \
  --mujoco-json /path/to/jcheng-simulation/evidence/20261208_kic/mujoco_consistency.json \
  --gazebo-json /path/to/jcheng-simulation/evidence/20261208_kic/gazebo_consistency.json \
  --historical-json /path/to/jcheng-simulation/evidence/20261208_kic/historical_fk.json \
  --out-dir /tmp/kic-benchmark
```

Their SHA-256 values are recorded in the reports. They are derived from the
simulation evidence, not new measurements.

## What these passes do not mean

- `kic-kinematic-consistency-v1` is numerical implementation/conversion
  agreement on a shared upstream geometry; it is not physical accuracy.
- The Gazebo rows are the SDFormat conversion, not an arbitrary-state Gazebo
  runtime read.
- `kic-historical-reconstruction-v1` uses the **INFERRED** 1127-20 mapping. It
  is K1 only; K2 (independent pose) and K3 (command replay) are BLOCKED.
- 63 frames exceed the narrower URDF J4 limit but remain inside the
  recorder/firmware envelope; the suite records this without a threshold.
- No dynamics, contact, safety or hardware claim.
