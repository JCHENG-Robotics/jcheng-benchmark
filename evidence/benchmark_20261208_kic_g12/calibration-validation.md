# Benchmark report — KIC calibration solver robustness and held-out behavior

> Result: **pass** — all 1 threshold(s) passed with 7 samples.
> Suite: `kic-calibration-validation-v1` at level L1, data source `mock`.
> Operator: zcode-kic · Host: jerichocheng-linux · Generated: 2026-12-08T05:45:12Z.
> Dataset: `/tmp/kic-g12-benchmark/calibration-validation.jsonl` — 7 samples, 7 trials, sha256 `fce4363cbf680284182dd8817dfa8ff5a163e8167519f6a6c6712c783a92b406`.
> Suite spec: `benchmarks/suites/kic-calibration-validation-v1.yaml`, sha256 `f65f4b965ea1b13d1d3a70b3ab3db372f855e9d704273d0237f0862553149b58`.

## Metrics

| Metric | Aggregate | Value | Unit |
|---|---|---:|---|
| `validation_behavior` | rate | 1 | ratio |

## Thresholds

| Metric | Aggregate | Rule | Actual | Result |
|---|---|---|---:|---|
| `validation_behavior` | rate | >= 1 | 1 | pass |

## Limitations

- Synthetic observations only; no physical robot, camera or tracker.
- Covariance coverage uses 90 synthetic standardized errors; not a physical interval.
- The held-out set is synthetic and shares the same URDF/model generator.
- Gauge/poor-excitation checks succeed by detecting non-identifiability, not by recovering parameters.
- No candidate calibration is applied to a model or controller.
- Data source is mock; this result is not a hardware or recorded-data result and must not be reported as one.
- A benchmark threshold is a project gate, not a safety certification.
- Thresholds apply to the declared aggregates only and do not replace the source repository's acceptance criteria.

## Notes

- KIC G1.2 synthetic solver validation; no hardware

---

This is a benchmark report, not an acceptance report. It does not replace the source repository's `ACCEPTANCE.md`.
