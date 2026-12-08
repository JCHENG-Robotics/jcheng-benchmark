# Benchmark report — PiPER X reference-FK vs engine kinematic consistency (offline)

> Result: **pass** — all 3 threshold(s) passed with 5344 samples.
> Suite: `kic-kinematic-consistency-v1` at level L1, data source `mock`.
> Operator: zcode-kic · Host: jerichocheng-linux · Generated: 2026-12-08T03:26:21Z.
> Dataset: `/tmp/kic-benchmark/engine-consistency.jsonl` — 5344 samples, 668 trials, sha256 `6b4f71bfc0e40cf5d55e15d37bf2e07c37f04aa1d8add7f70bfb91897b19a588`.
> Suite spec: `benchmarks/suites/kic-kinematic-consistency-v1.yaml`, sha256 `7ae7d28b6ed6e12130189e54fd8978f43451be6ec2d04effc0563816abf2cf83`.

## Metrics

| Metric | Aggregate | Value | Unit |
|---|---|---:|---|
| `translation_error_max_m` | count | 5344 | m |
| `translation_error_max_m` | mean | 1.01921e-07 | m |
| `translation_error_max_m` | p50 | 3.44868e-11 | m |
| `translation_error_max_m` | p95 | 3.95818e-07 | m |
| `translation_error_max_m` | max | 4.74305e-07 | m |
| `translation_error_max_m` | min | 0 | m |
| `orientation_error_max_rad` | count | 5344 | rad |
| `orientation_error_max_rad` | mean | 3.21044e-07 | rad |
| `orientation_error_max_rad` | p50 | 2.98023e-08 | rad |
| `orientation_error_max_rad` | p95 | 8.87089e-07 | rad |
| `orientation_error_max_rad` | max | 8.88589e-07 | rad |
| `orientation_error_max_rad` | min | 0 | rad |
| `engine_consistency_success` | rate | 1 | ratio |

## Thresholds

| Metric | Aggregate | Rule | Actual | Result |
|---|---|---|---:|---|
| `translation_error_max_m` | max | <= 0.0001 | 4.74305e-07 | pass |
| `orientation_error_max_rad` | max | <= 0.0001 | 8.88589e-07 | pass |
| `engine_consistency_success` | rate | >= 1 | 1 | pass |

## Limitations

- All engines share the same upstream URDF geometry; agreement verifies conversion and implementation, not physical dimensions.
- The Gazebo row is the SDFormat converter output, not an arbitrary-state Gazebo runtime read.
- Rows from the same configuration are correlated; the sample count is not an independent population.
- No dynamics, contact, actuator tracking, real robot or hardware claim is made.
- Thresholds are the pre-registered 1e-4 m / 1e-4 rad engine tolerances from jcheng-simulation/docs/KIC-ACCEPTANCE-PROTOCOL.md.
- Data source is mock; this result is not a hardware or recorded-data result and must not be reported as one.
- A benchmark threshold is a project gate, not a safety certification.
- Thresholds apply to the declared aggregates only and do not replace the source repository's acceptance criteria.

## Notes

- KIC-20261208-G1; offline numerical consistency; no hardware

---

This is a benchmark report, not an acceptance report. It does not replace the source repository's `ACCEPTANCE.md`.
