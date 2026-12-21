# Unified offline benchmark protocol v2

> Experimental, 2026-12-06. Offline and read-only: no DDS, device or motion
> path. v1 of the harness is unchanged; v2 is an additive run-manifest layer.

## 1. Why v2

The v1 harness compares one flat JSONL row set against one suite and emits a
repository-local `benchmark-report` v1. It cannot express which repository and
commit produced the data, which backend ran, what failed, or whether a metric
is a safety gate or a research observation. v2 adds a run manifest that can
describe perception, kinematics, task policies, learned models, historical
experience and recovery in one record, while keeping the v1 runner intact.

Existing suites remain schema `1` and run through `jcheng-benchmark run`.
New suites use schema `2` and run through `jcheng-benchmark unified`.

## 2. Suite schema (`jcheng.benchmark.suite.v2`)

```yaml
schema_version: 2
suite: ocu-simulation-cell-v1
title: OCU offline cell pick/insert task
level: L1                  # L0-L5
data_source: simulation    # synthetic | mock | recorded | simulation | hardware
metrics:
  - id: task_success_rate
    field: success
    kind: success_rate     # success_rate | rate | error_mm | orientation_deg | value | duration_s | count
    unit: ratio
    aggregate: rate
    direction: higher_is_better
thresholds:
  - metric: task_success_rate
    aggregate: rate
    op: ">="
    value: 0.9
    tier: performance      # safety | contract | performance | research
limitations:
  - "L1 only: no contact, compliance or calibration."
```

Rules enforced by the loader:

- unknown suite/metric/threshold keys are rejected;
- every threshold names a declared metric and its declared aggregate;
- a rate metric uses aggregate `rate`; a count metric uses `count`;
- threshold tiers are mandatory;
- a metric may be missing from some samples; the report records `missing`
  rather than imputing a value, and a metric with no values fails validation.

## 3. Run manifest (`jcheng.benchmark.run.v2`)

Every run records:

| Field | Meaning |
|---|---|
| `run_id` | SHA-256 over suite, dataset, repository SHA and configuration hash |
| `repository_sha` | source repository commit that produced the data |
| `benchmark_version` | harness version |
| `dataset_fingerprint` | SHA-256 of the input JSONL |
| `configuration_hash` | suite SHA + backend + seed |
| `backend_type` | mock / kinematic / replay / hardware |
| `random_seed` | seed used by the producer |
| `metric_results` | per-metric aggregates and missing counts |
| `threshold_results` | actual, comparator, value, tier, pass |
| `failure_cases` | sample ids for task failure, collision, constraint violation or timeout |
| `execution_environment` | Python, platform, CPU count, hostname |
| `artifact_paths` | caller-declared artifacts |
| `limitations` | suite limitations |

`result` is `pass`, `fail` or `inconclusive`. A safety-tier failure is always
`fail` and cannot be offset by a performance score. A suite with no
performance threshold is `inconclusive`, never pass.

## 4. Tiered gates

| Tier | Meaning | Effect |
|---|---|---|
| `safety` | unauthorized motion, collision, constraint violation, timeout, stop | hard fail |
| `contract` | schema, determinism, unit/geometry contract | hard fail |
| `performance` | pre-registered task metric tolerance | hard fail |
| `research` | exploratory metric | reported, never decides the run |

Thresholds are pre-registered in the suite. Changing one after seeing a run is
a new suite version with a new hash.

## 5. Adapters

`jcheng-benchmark adapt` converts native records to v2 samples:

- `--kind simulation`: `jcheng.simulation.execution_record.v1` and seed sweeps.
  Copies success, placement error, IK residual, simulated time, timeout and
  constraint violation; it does not invent collision data.
- `--kind application`: hash-chained `jcheng-applications` run records
  (`<run_id>.jsonl`). Copies terminal state, step completion, timeout,
  constraint violation and wall-clock duration from the record timestamps.

Adapters never upload data and never contact a device.

## 6. Baselines and comparison

`jcheng-benchmark compare` performs a paired bootstrap over samples joined by
`sample_id`:

- the resampling unit is the sample (episode or run), not a frame;
- unpaired samples are counted and excluded;
- a regression is claimed only when the 95% interval excludes zero in the
  worse direction;
- the caller states the metric direction.

Baseline families are declared per task. For the OCU cell task the deterministic
L1 kinematic run is the reference; no-history/no-vision/learning baselines are
not applicable to a fixed waypoint sequence and are not invented. The OCU-B01
retrieval experiment uses zero-order hold as its no-history baseline.

## 7. Reproduce

```bash
# simulation records
PYTHONPATH=src python3 -m jcheng_benchmark adapt --kind simulation \
  --input ../jcheng-simulation/evidence/20261206_ocu_offline/kinematic-sweep.json \
  --out evidence/20261206_ocu_unified/kinematic-samples.jsonl
PYTHONPATH=src python3 -m jcheng_benchmark unified \
  --spec benchmarks/suites/ocu-simulation-cell-v1.yaml \
  --data evidence/20261206_ocu_unified/kinematic-samples.jsonl \
  --repository-sha <simulation-sha> --backend kinematic --seed 0 \
  --json evidence/20261206_ocu_unified/kinematic-report.json

# application records
PYTHONPATH=src python3 -m jcheng_benchmark adapt --kind application \
  --input <run.jsonl> --out evidence/20261206_ocu_unified/application-batch-samples.jsonl
PYTHONPATH=src python3 -m jcheng_benchmark unified \
  --spec benchmarks/suites/ocu-application-task-v1.yaml \
  --data evidence/20261206_ocu_unified/application-batch-samples.jsonl \
  --repository-sha <applications-sha> --backend mock --seed 0 \
  --json evidence/20261206_ocu_unified/application-batch-report.json
```

## 8. Known limitations

- The dataset is one flat JSONL per suite; there is no multi-file dataset
  manifest in v2 yet.
- `run_id` covers the inputs, not the producing process's full environment;
  the environment block is descriptive.
- Failure-case classification relies on producer fields (`success`,
  `collision`, `constraint_violation`, `timeout`); a producer that omits them
  cannot be audited for those failures.
- Comparing runs with different suites, splits or seeds is rejected only by
  human review, not by a schema rule; the report records the identities so a
  reviewer can check.
- No hardware run is present; hardware fields are accepted but unexercised.


## 9. Formal site-trial evaluation gate

An offline fixture result and a formal site-trial result are different claims.
The v2 runner records `evidence_class` and `formal_eligible` in every report;
a `mock` or non-L5 suite always has `formal_eligible: false`, and its report
limitations state that a mock `pass` is never hardware, formal or site
acceptance.

Formal evaluation is requested explicitly:

```bash
PYTHONPATH=src python3 -m jcheng_benchmark unified \
  --spec <L5 hardware suite.yaml> \
  --data <raw trials.jsonl> \
  --repository-sha <sha> --backend hardware --seed 0 \
  --formal --signoff <formal-signoff.json> \
  --json report.json --markdown report.md
```

The sign-off record is separate from the suite (`jcheng.benchmark.formal-signoff.v1`):

```json
{
  "schema": "jcheng.benchmark.formal-signoff.v1",
  "suite": "fixed-cell-transfer-v1",
  "status": "signed",
  "suite_sha256": "sha256:<suite file hash>",
  "thresholds": [
    {"metric": "safety_abort_rate", "aggregate": "rate", "op": "<=", "value": 0.0, "tier": "safety"},
    {"metric": "task_success_rate", "aggregate": "rate", "op": ">=", "value": 0.9, "tier": "performance"}
  ],
  "thresholds_sha256": "sha256:<canonical threshold hash>",
  "protocol": {"path": "...", "sha256": "sha256:..."},
  "effective_time": "2026-12-17T00:00:00Z",
  "trials": {"dataset_path": "...", "sha256": "sha256:...", "trial_count": 10},
  "executor": {"identity": "...", "role": "..."},
  "report": {"path": "...", "sha256": "sha256:..."},
  "signoffs": [
    {"role": "owner", "name": "...", "signed_at": "2026-12-17T00:00:00Z"},
    {"role": "independent_qa", "name": "...", "signed_at": "2026-12-17T00:00:00Z"}
  ]
}
```

The gate refuses a pass verdict (forces `result: inconclusive` with
`formal_gate.status: refused` and violation codes) when:

- the suite is not L5/hardware, or the sign-off record/status is missing;
- the signed protocol, owner or independent-QA sign-off is missing;
- the effective time, executor identity/role, raw trials dataset or report
  reference is missing;
- the suite or its thresholds changed after signing (`threshold_changed_after_signing`,
  `suite_changed_after_signing`) or a signed digest does not match;
- only a summary is supplied instead of raw per-trial rows;
- the evaluated dataset is not the signed raw trials dataset.

No signed sign-off record is committed in this repository. The fixed-cell
transfer suite remains a draft offline suite; see
`benchmarks/admissions/fixed-cell-transfer-v1.json`.
