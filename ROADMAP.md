# jcheng-benchmark roadmap

> Status: **v0.1.0** as of 2026-11-30. The offline harness and its protocol are
> in place; no suite has run. CI targets Python 3.12 only on the Jazzy/Ubuntu
> 24.04 toolchain (2026-11-28). A 2026-11-17 read-only host/DDS snapshot was
> migrated with its quarantined probe from the frozen baseline.

## Current state

| Item | State | Evidence |
|---|---|---|
| Repository admission manifest | Complete (2026-11-26) | `capability.yaml` |
| Offline suite, metric and report runner | Complete (2026-11-26) | `src/jcheng_benchmark/`; `tests/` |
| Benchmark protocol v1 | Complete (2026-11-26) | `docs/BENCHMARK_PROTOCOL.md` |
| Synthetic self-test of the harness | Complete (2026-11-26, synthetic only) | `tests/fixtures/synthetic/`; gate |
| CI toolchain (Python 3.12, Jazzy/Ubuntu 24.04) | Complete (2026-11-28) | `.github/workflows/ci.yml` |
| Baseline host/DDS live probe | Complete (migrated 2026-11-26; measured 2026-11-17) | `tools/live/`; `evidence/host_benchmark_20261117_session4/` |
| Recorded-data replay benchmark | Not started | No dataset ships |
| Hardware benchmark | Not started | No hardware access by design |
| Cross-repository report contract | Not started | Repo-local v1 only |

## Milestones

| Milestone | Scope | State | Exit criterion | Evidence |
|---|---|---|---|---|
| M0 | Admission and repository skeleton | Complete (2026-11-26) | Four-document set, `capability.yaml`, CI gate, no `LICENSE` before review | `bash scripts/check_repo_gate.sh`; `.github/workflows/ci.yml` |
| M1 | Benchmark protocol v1 | Complete (2026-11-26) | Suite/sample/report formats documented and enforced by the loader and tests | `docs/BENCHMARK_PROTOCOL.md`; `src/jcheng_benchmark/model.py`; `tests/` |
| M2 | First recorded replay suite | Not started | A recorded dataset is exported, the threshold is pre-registered, and a report is stored under `evidence/` | — |
| M3 | Suite catalogue | Planned | Latency, cross-view, mobile and DDS suites each have a dataset source, a pre-registered threshold and a produced report | — |
| M4 | Dataset-producing read-only acquisition adapter | Planned | A separate capability manifest declares a read-only ROS role, exports a JSONL dataset with provenance and records operator authorization; no motion command. The migrated probe in `tools/live/` is a snapshot tool, not this adapter | — |
| M5 | Report schema promotion to `jcheng-interfaces` | Planned | A second repository consumes the format and the contract change is accepted | — |

## Next

1. **M2 — first recorded replay suite.** Export one perception fixed-point
   dataset as JSONL with the sample fields defined in the protocol, register
   the threshold and its source before running, then commit the report under
   `evidence/benchmark_<YYYYMMDD>_<slug>/`. Prerequisites: a dataset export and
   the operator's decision on whether the recording may be stored.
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
