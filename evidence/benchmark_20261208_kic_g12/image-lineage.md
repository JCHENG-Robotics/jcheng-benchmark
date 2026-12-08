# Benchmark report — KIC image-level dedup and temporal-lineage attribution

> Result: **pass** — all 1 threshold(s) passed with 586 samples.
> Suite: `kic-image-lineage-v1` at level L4, data source `recorded`.
> Operator: zcode-kic · Host: jerichocheng-linux · Generated: 2026-12-08T05:45:12Z.
> Dataset: `/tmp/kic-g12-benchmark/image-lineage.jsonl` — 586 samples, 51 trials, sha256 `dd2e1d6d2e3931bb85ce195d3215f6a9cc54bae928d5def2554abadf0d44ea8e`.
> Suite spec: `benchmarks/suites/kic-image-lineage-v1.yaml`, sha256 `1049093431474102259a7860146df0ee08a72306579c5a0f1f001bd12e8b85ec`.

## Metrics

| Metric | Aggregate | Value | Unit |
|---|---|---:|---|
| `lineage_attribution` | rate | 1 | ratio |
| `temporal_compression_max` | count | 586 | s |
| `temporal_compression_max` | mean | 0.527076 | s |
| `temporal_compression_max` | p50 | 0.5 | s |
| `temporal_compression_max` | p95 | 0.866667 | s |
| `temporal_compression_max` | max | 0.933333 | s |
| `temporal_compression_max` | min | 0.0333335 | s |

## Thresholds

| Metric | Aggregate | Rule | Actual | Result |
|---|---|---|---:|---|
| `lineage_attribution` | rate | >= 1 | 1 | pass |

## Limitations

- The 586 rows are correlated dropped frames, not independent experiments.
- The suite verifies attribution, not that dropping frames is harmless.
- Ninety-four unique-state drops and five gripper-motion drops are retained as limitations.
- Native re-timing compresses the timeline; static states remain exact.
- No real robot or physical calibration was used.
- The dataset is an external recording identified by SHA-256; the report does not verify how it was captured.
- A benchmark threshold is a project gate, not a safety certification.
- Thresholds apply to the declared aggregates only and do not replace the source repository's acceptance criteria.

## Notes

- KIC G1.2 image-level lineage; no hardware

---

This is a benchmark report, not an acceptance report. It does not replace the source repository's `ACCEPTANCE.md`.
