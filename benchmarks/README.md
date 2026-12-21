# Benchmark suites

> Status: **v0.2.0 candidate** as of 2026-12-06. Six declarations ship: three
> templates, two pre-registered action-error suites and one skill replay
> classification-agreement suite. The skill replay suite has been run on 8
> comparable records; its result is **inconclusive** because no threshold is
> registered. The other suites have not been run.

## Shipped declarations

| File | Kind | Level | Data source | Thresholds |
|---|---|---|---|---|
| `suites/template-position-accuracy.yaml` | `position_error` | L4 | `recorded` | none |
| `suites/template-scalar-latency.yaml` | `scalar` | L4 | `recorded` | none |
| `suites/template-success-rate.yaml` | `success_rate` | L3 | `mock` | none |
| `suites/m2-action-error-v2.yaml` | `scalar` | L4 | `recorded` | first-step action MAE ≤1° |
| `suites/jcr-mmr-002-action-error-v1.yaml` | `scalar` | L4 | `recorded` | none (proposal; no data ships) |
| `suites/skill-replay-agreement-v1.yaml` | `success_rate` (`classification_match`) | L4 | `recorded` | none (ran; inconclusive) |
| `suites/skill-replay-agreement-by-trial-v1.yaml` | `success_rate` (`classification_match`), `sample_unit: trial` | L4 | `recorded` | none (ran; inconclusive) |
| `suites/sgc-offline-e2e-v1.yaml` | `success_rate` (`classification_match`) | L4 | `recorded` | rate >= 1.0 (plumbing gate) |
| `suites/kic-kinematic-consistency-v1.yaml` | `scalar` (m/rad), `success_rate` | L1 | `mock` | max translation/orientation <= 1e-4; rate 1.0 |
| `suites/kic-historical-reconstruction-v1.yaml` | `scalar`, `success_rate` | L4 | `recorded` | valid ratio 1.0; base-plane/firmware 0; K1 <= 1e-4 |
| `suites/kic-calibration-behavior-v1.yaml` | `success_rate` | L1 | `mock` | behavior rate 1.0 |
| `suites/kic-historical-lineage-v1.yaml` | `scalar`, `success_rate` | L4 | `recorded` | unmatched 0; attribution rate 1.0 |
| `suites/kic-image-lineage-v1.yaml` | `success_rate`, `scalar` | L4 | `recorded` | attribution rate 1.0 |
| `suites/kic-calibration-validation-v1.yaml` | `success_rate` | L1 | `mock` | behavior rate 1.0 |
| `suites/fixed-cell-transfer-v1.yaml` | `success_rate`/`rate` | L3 | `mock` | draft proposed `safety_abort_rate <= 0.0`, `task_success_rate >= 0.9`; pending owner/QA sign-off, no hardware result |

A template with zero thresholds produces an `inconclusive`, informational
report. That is intentional: a threshold must be registered before the data is
collected and must cite its source.

`m2-action-error-v2` is the first non-template suite. Its first-step
action-MAE threshold is pre-registered from the `jcheng-learning` M2 v2
protocol (`docs/m2/EVAL-v2.md` there); no dataset or report exists yet. Do not
run it against the 2026-11-30 learning samples, and do not reuse `ep_0050`.

The skill replay suite consumes the `jcheng-skills` `replay-report.v1` output.
Its sample is a boolean `classification_match`; a replay is never counted as a
new execution and a match is never a physical task success. It was run on
2026-12-06 against 8 comparable records (3 trial groups): 8/8 classification
match, result `inconclusive` (no threshold). The dataset is outside the
repository; the report is
[`evidence/benchmark_20261206_skill_replay/`](../evidence/benchmark_20261206_skill_replay/README.md).

The loader rejects `L4` with synthetic/mock data and `L5` with anything other
than `data_source: hardware`.

## Dataset shape

Each line is one sample:

```json
{"sample_id":"pose-001-r01","trial":"pose-001","measured_m":[0.3347,-0.0147,-0.0835],"reference_m":[0.3354,-0.0127,-0.0857],"latency_ms":54.1,"success":true}
```

- `sample_id` is required and unique.
- `trial` is optional and is counted in the report.
- `measured_m` and `reference_m` are metres, used only by `position_error`.
- A `scalar` metric names one finite numeric field.
- A `success_rate` metric names one boolean field, default `success`.

The full field and failure rules are in
[`docs/BENCHMARK_PROTOCOL.md`](../docs/BENCHMARK_PROTOCOL.md).

## Adding a suite

1. Copy a template and give it a new `suite` id.
2. Write the question, level, data source, `min_samples` and thresholds before
   collecting data.
3. Cite the threshold source in `limitations`.
4. Commit the suite.
5. Export the dataset outside the repository.
6. Run with `--operator`, `--host` and a note; store the report under
   `evidence/benchmark_<YYYYMMDD>_<slug>/`.

`fixed-cell-transfer-v1` has an explicit draft admission record at
`admissions/fixed-cell-transfer-v1.json`: the offline fixture suite is L3/mock
and draft, the positive fixture is labelled mock, and the separate site trials
are unverified until a signed protocol/threshold record, effective time, raw
trials, executor, report reference and owner/QA sign-offs exist. Run formal
evaluation through `jcheng-benchmark unified --formal --signoff <record>`; a
missing or post-signing-edited record refuses a pass verdict.

There is no suite result in this repository yet. The migrated 2026-11-17
host/DDS snapshot under `evidence/host_benchmark_20261117_session4/` is a raw
probe snapshot, not a suite result. Do not add a suite whose threshold is a
guess.

## Related

- [`docs/BENCHMARK_PROTOCOL.md`](../docs/BENCHMARK_PROTOCOL.md) — protocol.
- [`docs/EVIDENCE.md`](../docs/EVIDENCE.md) — report storage.
- [`README.md`](../README.md) — repository scope.
