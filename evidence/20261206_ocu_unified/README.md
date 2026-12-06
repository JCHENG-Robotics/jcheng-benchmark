# OCU unified benchmark evidence — 2026-12-06

> Offline, read-only. No DDS, device or motion path. L0/L1 results are not
> physics or hardware validation.

## Inputs

| Producer | Repository SHA | Record |
|---|---|---|
| `jcheng-simulation` | `b113e909e02d35b34c7a02174d38d65284791e96` | L1/L0 cell task seed sweeps |
| `jcheng-applications` | `2dc62c6fe8b9d57d558164f9aad3f5d772b16509` | 10 nominal batch runs + 13-run failure matrix |

## Reports

| Report | Suite | Result | Key metrics |
|---|---|---|---|
| `kinematic-report.json` | `ocu-simulation-cell-v1` (L1) | **pass** | success 1.0 (10/10), placement p95 8.89 mm, IK residual max 7.45 mm, timeout 0 |
| `mock-report.json` | `ocu-simulation-cell-mock-v1` (L0) | **pass** | success 1.0 (10/10), placement p95 8.89 mm, timeout 0 |
| `application-batch-report.json` | `ocu-application-task-v1` (L3, mock) | **pass** | success 1.0 (10/10), step success 1.0, timeout 0, constraint violation 0 |
| `application-failure-matrix-report.json` | `ocu-application-failure-matrix-v1` | **inconclusive** | success 0.1538, timeout 0.0769, 11 failure cases; no threshold by design |

Samples: `kinematic-samples.jsonl`, `mock-samples.jsonl`,
`application-batch-samples.jsonl`, `application-matrix-samples.jsonl`.

Each report carries `run_id`, `repository_sha`, `dataset_fingerprint`,
`configuration_hash`, `backend_type`, `random_seed`, metric and threshold
results, failure cases, environment, artifact paths and limitations.

## What this proves

- v1 suites and the v1 runner still pass unchanged.
- A simulation seed sweep and application run records can be adapted into one
  v2 protocol without a new data format per repository.
- Safety-tier failures decide the result; a suite with no performance threshold
  is inconclusive, not pass.
- The failure-matrix report exposes all injected failure cases while remaining
  explicitly inconclusive.

## What this does not prove

- Contact, grasp, insertion force, calibration or real task success.
- That any learned policy beats a baseline; the OCU-B01 retrieval result is a
  separate negative experiment in `jcheng-learning`.
- Hardware behaviour. No hardware suite was run.

## Baselines

The L1 kinematic run is the deterministic reference for the cell task. The
application batch is a control-flow smoke, not a performance baseline. No
no-history/no-vision/learning baseline is claimed for the fixed waypoint task;
applying one would require a different task definition and is recorded as not
applicable rather than fabricated.
