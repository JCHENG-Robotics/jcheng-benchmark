# Benchmark evidence — skill replay agreement by trial (2026-12-06)

> **Status: inconclusive by design.** Offline, recorded data only; no robot,
> camera, DDS or motion path. This bundle exists to close finding H-05: the
> eight rows in the Generation-1 replay dataset are **not** eight independent
> experiments.

## Result

| Item | Value |
|---|---|
| Suite | `skill-replay-agreement-by-trial-v1` (L4, recorded) |
| Dataset | 8 rows in 3 trial groups; `sha256:c67d1746…c3a5eb` |
| Unit of analysis | `trial` (declared, not inferred) |
| Suite-level rate | 1.0, the mean of the three per-trial rates |
| Independent sample count | **3**, not 8 |
| Threshold | none registered |
| Result | `inconclusive` (informational) |

Per-group rates: `align-20261205` 1/1, `grasp-20261201` 3/3,
`side-20261205` 4/4.

## Why this is not 8 independent trials

- `side-20261205` is one side-view camera session (4 frames).
- `grasp-20261201` is one grasp/close-travel trial (3 frames).
- `align-20261205` is one alignment capture (1 frame).

Frames inside a group share the camera, pose, lighting and calibration of that
session. Treating them as independent inflates the apparent evidence by roughly
a factor of the group size and makes any future threshold look far more
confident than it is. The report therefore exposes `dataset.groups = 3`,
`dataset.group_field = trial`, `metrics.*.unit_of_analysis = trial`,
`metrics.*.group_count = 3`, and the per-group values under `groups`.

## What this supports

- The harness can declare and enforce a group unit; a sample without a
  declared trial is rejected rather than silently pooled.
- The suite-level rate is a macro average over groups; thresholds evaluate that
  value, not the pooled row rate.
- `min_groups` is checked against the group count, not the row count.

## What this does not support

- A statistical claim: 3 groups are far too few for a confidence interval or a
  power calculation.
- A pass/fail gate: no threshold is registered, so the result is
  `inconclusive`.
- A hardware or physical-success claim; this is replay classification
  agreement only.
- A change to the original `skill-replay-agreement-v1` suite or its report;
  both are append-only and remain as recorded.

## Reproduce

```bash
cd jcheng-benchmark
PYTHONPATH=src python3 -m jcheng_benchmark validate \
  --spec benchmarks/suites/skill-replay-agreement-by-trial-v1.yaml
PYTHONPATH=src python3 -m jcheng_benchmark run \
  --spec benchmarks/suites/skill-replay-agreement-by-trial-v1.yaml \
  --data ../../benchmark-data/20261206_skill_replay/samples.jsonl \
  --json evidence/benchmark_20261206_skill_replay_groups/report.json \
  --markdown evidence/benchmark_20261206_skill_replay_groups/report.md \
  --operator "automated ZCode session" \
  --host "operator workstation" \
  --note "H-05: 8 rows in 3 trial groups; unit of analysis is the trial, not the frame"
```

The dataset path is relative to the worktree used for this run; the report
records the path as given and the dataset SHA-256 as the identity.
