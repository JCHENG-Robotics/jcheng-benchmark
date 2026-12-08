# Benchmark report — KIC 1127-20/reference residual lineage attribution

> Result: **pass** — all 2 threshold(s) passed with 94 samples.
> Suite: `kic-historical-lineage-v1` at level L4, data source `recorded`.
> Operator: zcode-kic · Host: jerichocheng-linux · Generated: 2026-12-08T04:15:29Z.
> Dataset: `/tmp/kic-g11-benchmark/historical-lineage.jsonl` — 94 samples, 30 trials, sha256 `e8937ebc8f770851d4b1f913ca351b6dd0d49b33957176c0393eb37a059d1ff6`.
> Suite spec: `benchmarks/suites/kic-historical-lineage-v1.yaml`, sha256 `ef5fbb280dbf548c87af15267075ce02555072b366bd282b39b1e2ec8e7ba163`.

## Metrics

| Metric | Aggregate | Value | Unit |
|---|---|---:|---|
| `unmatched_native_max` | count | 94 | count |
| `unmatched_native_max` | mean | 0 | count |
| `unmatched_native_max` | p50 | 0 | count |
| `unmatched_native_max` | p95 | 0 | count |
| `unmatched_native_max` | max | 0 | count |
| `unmatched_native_max` | min | 0 | count |
| `lineage_attributed` | rate | 1 | ratio |

## Thresholds

| Metric | Aggregate | Rule | Actual | Result |
|---|---|---|---:|---|
| `unmatched_native_max` | max | <= 0 | 0 | pass |
| `lineage_attributed` | rate | >= 1 | 1 | pass |

## Limitations

- The 94 rows are correlated skipped frames, not independent experiments.
- Nearest-state distances are recorded but not thresholded; they are not mapping errors.
- The attribution is a data-lineage result, not physical validation.
- The 1127-20 mapping remains INFERRED; this suite does not change that.
- No real robot, device or motion was used.
- The dataset is an external recording identified by SHA-256; the report does not verify how it was captured.
- A benchmark threshold is a project gate, not a safety certification.
- Thresholds apply to the declared aggregates only and do not replace the source repository's acceptance criteria.

## Notes

- KIC G1.1 94-state lineage; no hardware

---

This is a benchmark report, not an acceptance report. It does not replace the source repository's `ACCEPTANCE.md`.
