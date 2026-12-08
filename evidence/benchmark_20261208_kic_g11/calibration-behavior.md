# Benchmark report — KIC synthetic calibration behavior (offset/TCP/gauge/outlier)

> Result: **pass** — all 1 threshold(s) passed with 6 samples.
> Suite: `kic-calibration-behavior-v1` at level L1, data source `mock`.
> Operator: zcode-kic · Host: jerichocheng-linux · Generated: 2026-12-08T04:15:29Z.
> Dataset: `/tmp/kic-g11-benchmark/calibration-behavior.jsonl` — 6 samples, 6 trials, sha256 `b1030e314e9e7ebe00e70d2624bec35054ec1320319c6a519437a685d869de35`.
> Suite spec: `benchmarks/suites/kic-calibration-behavior-v1.yaml`, sha256 `5cf0a0808b56e770080e4dbd46793fad92013f561bc65e288cd4b04aae089f6b`.

## Metrics

| Metric | Aggregate | Value | Unit |
|---|---|---:|---|
| `calibration_behavior` | rate | 1 | ratio |

## Thresholds

| Metric | Aggregate | Rule | Actual | Result |
|---|---|---|---:|---|
| `calibration_behavior` | rate | >= 1 | 1 | pass |

## Limitations

- Synthetic observations only; no real robot, camera, tracker or calibration.
- Success is correct solver behavior, not parameter accuracy; actual errors and conditioning are in calibration_synthetic.json.
- The gauge and poor-excitation cases are expected to be non-identifiable; their success means the solver did not claim a false 9/12-parameter recovery.
- No candidate calibration is written to a production model or controller.
- Threshold is a behavior gate fixed before the run; do not reinterpret it as physical accuracy.
- Data source is mock; this result is not a hardware or recorded-data result and must not be reported as one.
- A benchmark threshold is a project gate, not a safety certification.
- Thresholds apply to the declared aggregates only and do not replace the source repository's acceptance criteria.

## Notes

- KIC G1.1 synthetic calibration behavior; no hardware

---

This is a benchmark report, not an acceptance report. It does not replace the source repository's `ACCEPTANCE.md`.
