# jcheng-benchmark roadmap

> Status: **v0.2.0 release candidate** as of 2026-12-17. The offline harness and its protocol are
> in place; no suite has run. `m2-action-error-v2` is pre-registered and
> `jcr-mmr-002-action-error-v1` is proposed without a threshold. CI targets Python 3.12
> only on the Jazzy/Ubuntu 24.04 toolchain (2026-11-28). A 2026-11-17 read-only
> host/DDS snapshot was
> migrated with its quarantined probe from the frozen baseline. On 2026-12-05
> physical-unit (`rad`/`m`) metrics require a matching `source_unit`; the legacy
> m2 suite is frozen as `legacy_mixed` and refused at run time.

## Fixed-cell transfer draft suite (2026-12-17)

`fixed-cell-transfer-v1` (#30, 2026-12-17) is a **draft** L3/mock suite for the
SCEN-01 fixed-cell single-part transfer and seating task. It ships offline
positive/negative fixtures for seated success (9/10 in the positive fixture),
edge-only, slipped after release, duplicate trial, missing side view,
historical mix, pre-sign threshold edit and safety abort; the tests check the
declared safety (`safety_abort_rate <= 0.0`) and performance
(`task_success_rate >= 0.9`) bounds and the fixture separation. No motion,
hardware or independent seat witness is involved, and the thresholds remain
proposed until owner/QA sign-off (E09). Local suite on 2026-12-17: 93 tests
pass (85 harness + 8 probe).

## Benchmarked suites (2026-12-08, synced 2026-12-10)

The suite catalogue grew from the two pre-registered suites to twenty-five
declarations (including the 2026-12-17 fixed-cell draft), sixteen of which have
produced reports under `evidence/`.
Measured outcomes:

- `dtc-crm-contact-v1` (L2 MuJoCo, measured tray/slot) is declared against
  measured geometry — transport ≤0.4 mm, seat error ≤0.8 mm, insertion rate ≥0.9
  — and the 2026-12-08 baseline **fails** at 7.12 mm, 2.45 mm and 0.0.
- `gsh-grasp-stability-v1` (L2 MuJoCo) adds nine thresholds in three tiers for
  the object-to-gripper relation; the frozen DTC-CRM baseline passes contract
  only at 4.97 mm, while the trajectory-shaped GSH configuration measured
  0.03–0.25 mm (level D) and is deliberately not accepted as the reference.
- `ocm-c4-transport-v1` is declared with safety and level-A/level-D gates and
  has no report yet.
- The six KIC suites pass in scope (5,344 L1 samples; 20 recorded episodes;
  94 and 586 recorded lineage rows; 6 and 7 mock checks), with K1 only and
  K2/K3 still BLOCKED.
- `skill-replay-agreement-v1` and its by-trial variant report 8/8 classification
  agreement from 3 trial groups and stay inconclusive because no threshold is
  registered.
- OCU protocol v2 records three passing suites at their actual levels —
  `ocu-simulation-cell-v1` (L1), `ocu-simulation-cell-mock-v1` (L0 mock) and
  `ocu-application-task-v1` (L3 mock, 10/10, placement p95 8.89 mm) — plus
  `ocu-application-failure-matrix-v1`, which stays **inconclusive** (0.1538
  success, no performance threshold). Two Closure suites have safety/contract
  gates pass while the protocol result is inconclusive for want of a threshold.

Next: run `ocm-c4-transport-v1` against a recorded export, decide whether the
GSH trajectory configuration replaces the frozen baseline, pre-register the
thresholds that the replay-agreement suites currently lack, and obtain owner/QA
sign-off on the `fixed-cell-transfer-v1` formal protocol and thresholds before
any real batch (E09). Physical calibration acceptance remains open; no hardware
suite exists.

## Scenario–skill replay evidence (2026-12-07)

The [SGC recorded-data rerun](evidence/benchmark_20261206_sgc_e2e_r2/report.md) passed its classification-preservation threshold on four samples from one trial. Scenario metrics and physical success remain unverified.

## Current state

| Item | State | Evidence |
|---|---|---|
| Repository admission manifest | Complete (2026-11-26) | `capability.yaml` |
| Offline suite, metric and report runner | Complete (2026-11-26) | `src/jcheng_benchmark/`; `tests/` |
| Benchmark protocol v1 | Complete (2026-11-26) | `docs/BENCHMARK_PROTOCOL.md` |
| Synthetic self-test of the harness | Complete (2026-11-26, synthetic only) | `tests/fixtures/synthetic/`; gate |
| CI toolchain (Python 3.12, Jazzy/Ubuntu 24.04) | Complete (2026-11-28) | `.github/workflows/ci.yml` |
| Baseline host/DDS live probe | Complete (migrated 2026-11-26; measured 2026-11-17) | `tools/live/`; `evidence/host_benchmark_20261117_session4/` |
| Recorded-data replay benchmark | In progress (2026-11-30): `m2-action-error-v2` pre-registered; dataset/report pending | `benchmarks/suites/m2-action-error-v2.yaml` |
| JCR-MMR-002 cross-session action-error suite | Proposed (2026-12-02), unrun; session-held-out 0813/0814/0815/0817→0818→0826; command-target only, no threshold; declares radian `source_unit` | `benchmarks/suites/jcr-mmr-002-action-error-v1.yaml` |
| Physical-unit metric guard | Complete, offline (2026-12-05): `rad`/`m` metrics require a matching `source_unit`; mismatch rejected; reports echo it; legacy m2 is `legacy_mixed` and refused at run time | `src/jcheng_benchmark/model.py`; `src/jcheng_benchmark/runner.py`; `tests/test_runner.py` |
| Fixed-cell transfer draft suite | Draft, offline/mock fixtures (2026-12-17): positive 9/10 and negative classes separable; thresholds proposed, pending E09 sign-off; no hardware result | `benchmarks/suites/fixed-cell-transfer-v1.yaml`; `tests/fixtures/fixed_cell_transfer/`; `tests/test_fixed_cell_transfer_fixture.py` |
| Hardware benchmark | Not started | No hardware access by design |
| Cross-repository report contract | Not started | Repo-local v1 only |

## Milestones

| Milestone | Scope | State | Exit criterion | Evidence |
|---|---|---|---|---|
| M0 | Admission and repository skeleton | Complete (2026-11-26) | Four-document set, `capability.yaml`, CI gate, no `LICENSE` before review | `bash scripts/check_repo_gate.sh`; `.github/workflows/ci.yml` |
| M1 | Benchmark protocol v1 | Complete (2026-11-26) | Suite/sample/report formats documented and enforced by the loader and tests | `docs/BENCHMARK_PROTOCOL.md`; `src/jcheng_benchmark/model.py`; `tests/` |
| M2 | First recorded replay suite | In progress (suite pre-registered; dataset/report pending) | A recorded dataset is exported, the threshold is pre-registered, and a report is stored under `evidence/` | `benchmarks/suites/m2-action-error-v2.yaml` |
| M3 | Suite catalogue | Planned | Latency, cross-view, mobile and DDS suites each have a dataset source, a pre-registered threshold and a produced report | — |
| M4 | Dataset-producing read-only acquisition adapter | Planned | A separate capability manifest declares a read-only ROS role, exports a JSONL dataset with provenance and records operator authorization; no motion command. The migrated probe in `tools/live/` is a snapshot tool, not this adapter | — |
| M5 | Report schema promotion to `jcheng-interfaces` | Planned | A second repository consumes the format and the contract change is accepted | — |

## Next

1. **M2 — first recorded replay suite.** `m2-action-error-v2` is
   pre-registered (first-step action MAE ≤1°). The remaining steps are a new
   recorded holdout export carrying `action_mae_first_step_rad`, then a report
   under `evidence/benchmark_<YYYYMMDD>_<slug>/`. Do not run it against the
   2026-11-30 learning samples. Prerequisites: a new dataset export and the
   operator's decision on whether the recording may be stored.
2. **M3 — suite catalogue.** Add latency and cross-view suites first, then the
   mobile laser-odometry suite. Each suite needs its own data source and
   threshold; do not reuse a threshold without citing it.

## Out of scope

- Running as a runtime capability or being imported by another repository.
- The offline harness joining any DDS domain, subscribing to ROS topics or
  publishing commands. The quarantined `tools/live/` probe subscribes read-only
  and never publishes.
- Opening cameras, serial, CAN, GPIO, servo or LiDAR devices.
- Sending motion commands, acquiring a lease or replacing the e-stop.
- Certifying safety, accuracy or reliability; a benchmark report is not an
  acceptance report.
- Generating, editing or back-filling measurement data.
- Storing large recordings or model weights in the repository.

## Dependencies

- `jcheng-interfaces` v0.3.0 is the ecosystem contract source, but this
  repository **consumes no contract** and defines none outside itself. A future
  report contract must be promoted there, not here.
- Python 3.10+ (`requires-python >=3.10`) and PyYAML 6.x. CI targets 3.12 only;
  the harness needs no ROS distribution, and the quarantined probe is the only
  component that uses one.
- Recorded datasets remain outside the repository; the report records their
  SHA-256.
- Any future hardware capture needs separate, explicit operator authorization
  per session. CI and automation never capture hardware data.
