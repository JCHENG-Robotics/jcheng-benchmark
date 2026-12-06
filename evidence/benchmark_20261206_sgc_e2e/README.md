# Benchmark evidence — SGC offline E2E chain (2026-12-06)

> **Status: pass for the plumbing chain only.** L4 recorded replay; no robot,
> camera, DDS or motion. The scenario's vial/rack success conditions are **not**
> assessed.

## Result

| Item | Value |
|---|---|
| Suite | `sgc-offline-e2e-v1` (L4, recorded) |
| Dataset | 4 samples, one run, `sha256:0b0330ac…3c21da` |
| Metric | `classification_match` rate 1.0 (4/4) |
| Threshold | `rate >= 1.0` (pre-registered plumbing gate) |
| Result | `pass` |

## Chain

`jcheng-scenarios` `reagent_transfer` (tray/frame proxy) → applications
`CatalogSkillConsumer` (candidate adapter) → skills `replay.recorded` →
evidence JSONL → this benchmark report.

| Sample | Skill | Record | Recorded | Expected | Match |
|---|---|---|---|---|---|
| `rec.align.five-point-20261205` | `precision.align` 0.2.0 | canonical `sha256:b8993a…` | failed | failed | yes |
| `rec.grasp.close581-20261201` | `verify_grasp` 0.1.0 | canonical `sha256:1d0856…` | succeeded | succeeded | yes |
| `rec.insertion.side-seated-20261205` | `verify_insertion` 0.2.0 | canonical `sha256:3ac217…` | succeeded | succeeded | yes |
| `rec.place.tray-failed-20261201` | `place` 0.1.0 | canonical `sha256:9aac09…` | failed | failed | yes |

All four consumer checks passed: identity, observation, postconditions,
evidence, status, replay. The producer now supplies the canonical
`record_sha256` and the manifest `dataset_sha256`; the adapter does not repair
them.

## What this supports

- The scenario declaration can feed a replay chain without a hardware path.
- The applications candidate adapter resolves exact skill versions, validates
  the required postconditions, observation freshness, historical replay scope
  and run evidence class.
- The skills replay provider preserves the recorded classification for these
  four records.
- A failure record (`place.tray-failed`) stays failed through the chain; it is
  not converted to a success.

## What this does not support

- Any reagent-transfer success condition or metric; `scenario.json` lists them
  as not assessed.
- A physical task success or a robot capability; every sample is a replay.
- Contract acceptance: the applications adapter is a candidate for an
  unaccepted contract, and the skills result is mapped to the candidate shape
  explicitly (including `physical: not_assessed` for a replay; the producer now sets that
value itself).
- A statistical claim; four different records are a plumbing check, not four
  independent trials of one task.

## Reproduce

```bash
# 1. Run the research experiment (writes the dataset)
python3 experiments/20261206-sgc-offline-e2e/runner.py \
  --root /path/to/jcheng-robotics \
  --out experiments/20261206-sgc-offline-e2e/evidence

# 2. Copy the samples outside the repository and run the suite
cd jcheng-benchmark
PYTHONPATH=src python3 -m jcheng_benchmark run \
  --spec benchmarks/suites/sgc-offline-e2e-v1.yaml \
  --data ../../benchmark-data/20261206_sgc_e2e/samples.jsonl \
  --json evidence/benchmark_20261206_sgc_e2e/report.json \
  --markdown evidence/benchmark_20261206_sgc_e2e/report.md \
  --operator "automated ZCode session" \
  --host "operator workstation"
```

The research experiment reads the scenario, the skills replay records and the
applications candidate adapter from pinned worktrees; it stores relative paths
in `scenario.json` and does not commit the dataset.
