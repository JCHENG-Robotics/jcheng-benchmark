# Evidence

> Status: **four harness report bundles and one migrated live-probe
> snapshot** as of 2026-12-06. The replay bundles are `inconclusive` (no
> threshold); the SGC E2E closure rerun passes a pre-registered plumbing gate.
> None is hardware validation.

Harness runs go in one subdirectory per run:

```text
evidence/benchmark_<YYYYMMDD>_<suite-slug>/
├── report.json
├── report.md
├── command.txt
├── environment.txt
└── dataset.txt
```

Reports are append-only; a rerun creates a new directory. The full rules,
including the hardware-authorization record, are in
[`docs/EVIDENCE.md`](../docs/EVIDENCE.md).

The synthetic fixture under `tests/fixtures/synthetic/` is a harness self-test,
not evidence, and is not stored here.

## Harness reports

- [`benchmark_20261206_skill_replay/`](benchmark_20261206_skill_replay/README.md)
  — `skill-replay-agreement-v1`, 8 rows, 3 trials, no threshold,
  `inconclusive`. The eight rows are correlated and are not eight independent
  experiments.
- [`benchmark_20261206_skill_replay_groups/`](benchmark_20261206_skill_replay_groups/README.md)
  — `skill-replay-agreement-by-trial-v1`, `sample_unit: trial`, 8 rows in 3
  groups, independent count 3, no threshold, `inconclusive`. This is the
  H-05 group-aware report; it does not replace the earlier one.
- [`benchmark_20261206_sgc_e2e/`](benchmark_20261206_sgc_e2e/README.md)
  — the first `sgc-offline-e2e-v1` run; superseded by the closure rerun.
- [`benchmark_20261206_sgc_e2e_r2/`](benchmark_20261206_sgc_e2e_r2/README.md)
  — the closure rerun after the producer fix: 4 replay records,
  `classification_match` 1.0, `pass` against the pre-registered plumbing gate,
  reproducible. Not a scenario success rate.

## Migrated live-probe evidence

`host_benchmark_20261117_session4/` is the 2026-11-17 host/DDS snapshot bundle,
copied byte-for-byte from the frozen `jcheng-manipulation` v1.0.0 baseline on
2026-11-26. It has a different shape from a harness report (per-host JSON and
text files, no suite, no threshold, no dataset hash) and must never be counted
as a `benchmark-report` v1 result. See its
[`README.md`](host_benchmark_20261117_session4/README.md) and
[`docs/HOST_BENCHMARK.md`](../docs/HOST_BENCHMARK.md).

## Related

- [`docs/EVIDENCE.md`](../docs/EVIDENCE.md) — naming and companion files.
- [`docs/BENCHMARK_PROTOCOL.md`](../docs/BENCHMARK_PROTOCOL.md) — result semantics.
- [`ACCEPTANCE.md`](../ACCEPTANCE.md) — current claim status.
