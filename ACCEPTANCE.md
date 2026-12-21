# Acceptance report — jcheng-benchmark

> Status: **inconclusive** as of 2026-12-06 for the v0.1.0 evidence set;
> v0.2.0 reuses it. CI on Python 3.12
> (Jazzy/Ubuntu 24.04 toolchain, 2026-11-28).
> Operator: JerichoCheng. Reviewer: pending.
> Scope: the offline benchmark harness, its protocol, the repository gate, the
> quarantined live probe migrated from the baseline, and the suites declared and
> run through 2026-12-10, plus the 2026-12-17 fixed-cell transfer draft suite
> (offline mock fixtures only). Sixteen declarations have produced offline
> reports at L0–L4; no suite has run on hardware. The only hardware record is
> the migrated 2026-11-17 host/DDS snapshot, which is not a suite result.
> This report makes no accuracy, latency or hardware benchmark claim.
> No motion command is sent and no device is opened by this repository.

## Draft suite through 2026-12-17

`fixed-cell-transfer-v1` ([#30](https://github.com/JCHENG-Robotics/jcheng-benchmark/pull/30), 2026-12-17) is a draft L3/mock suite for SCEN-01 fixed-cell single-part transfer and seating. Its offline fixtures cover a positive `formal_mock.jsonl` (9/10 trials → 0.9) and negative classes: edge-only mislabel, slipped-after-release mislabel, duplicate trial, missing side view, historical mix, pre-sign threshold edit and safety abort. Tests assert the proposed safety bound `safety_abort_rate <= 0.0` and performance bound `task_success_rate >= 0.9`, and that the negative classes stay separable. This is offline classification/counting only: no motion executes, no hardware is contacted and no independent seat witness is evaluated. The positive `formal_mock.jsonl` result is labelled `evidence_class: mock` and `formal_eligible: false`; it is a fixture check, not hardware acceptance. The bounds are proposed defaults frozen by the owner and independent QA before a formal batch (E09); no formal threshold or hardware result applies. [`benchmarks/admissions/fixed-cell-transfer-v1.json`](benchmarks/admissions/fixed-cell-transfer-v1.json) separates the draft L3/mock offline suite from unverified site trials and lists the missing signed protocol, signed thresholds, effective time, raw trials, executor, report reference and owner/QA sign-offs. `jcheng-benchmark unified --formal --signoff <record>` refuses a pass verdict (forces `inconclusive`) when any of those references is missing, when thresholds changed after signing, or when only a summary exists. Local suite on 2026-12-19: **101 tests pass** (93 harness + 8 probe).

## Suite results through 2026-12-10

Offline only. Every row states its level, dataset and threshold basis; a pass
here is a project gate, not a hardware or safety result.

| Suite | Level / data | Dataset | Threshold basis and result |
|---|---|---|---|
| `dtc-crm-contact-v1` | L2 simulation (MuJoCo) | 2026-12-08 DTC-CRM fixture runs | contract: contact ≥1 pair, lift ≥0.03 m, hold slip ≤1.0 mm; performance: transport ≤0.4 mm, seat ≤0.8 mm, insertion ≥0.9 — **baseline fails** (7.12 mm, 2.45 mm, 0.0) |
| `gsh-grasp-stability-v1` | L2 simulation (MuJoCo) | DTC-CRM baseline + GSH campaign | nine thresholds in three tiers; frozen baseline passes contract only (4.97 mm, level A); GSH trajectory configuration 0.03–0.25 mm (level D), not accepted as reference |
| `ocm-c4-transport-v1` | L2 simulation | none yet | safety boundary rate 1.0, ≤4 corrections; level A rate 1.0; level D rate 1.0 — **declared, unrun** |
| `fixed-cell-transfer-v1` | L3 mock | 1 positive + 7 negative offline fixtures (mock) | **draft**: proposed `safety_abort_rate <= 0.0`, `task_success_rate >= 0.9`; positive fixture 9/10 (0.9), negative classes separable; thresholds pending owner/QA sign-off (E09); no hardware or formal result |
| `kic-kinematic-consistency-v1` | L1 mock | 5,344 engine/link samples | translation ≤0.1 mm, orientation ≤0.1 mrad — pass |
| `kic-historical-reconstruction-v1` | L4 recorded | 20 episodes (1127-20, INFERRED mapping) | K1 ≤0.1 mm / ≤0.1 mrad, episode validity 1.0 — pass (K1 only) |
| `kic-calibration-behavior-v1` | L1 mock | 6 synthetic cases | behavior rate 1.0 — pass |
| `kic-historical-lineage-v1` | L4 recorded | 94 unique-state frames | attribution 1.0, unmatched native ≤0 — pass |
| `kic-image-lineage-v1` | L4 recorded | 586 drops from 51 episodes | attribution 1.0; temporal compression max 0.933 s — pass |
| `kic-calibration-validation-v1` | L1 mock | 7 solver checks | behavior rate 1.0 — pass |
| `skill-replay-agreement-v1` (+ by-trial) | L4 recorded | 8 samples, 3 trial groups | no threshold registered — 8/8 match, **inconclusive** |
| `ocu-simulation-cell-v1` / mock | L1 / L0 simulation | 10 seed-sweep runs | success 1.0, placement p95 8.89 mm — pass |
| `ocu-application-task-v1` | L3 mock | 10 application runs | success 1.0, step success 1.0 — pass |
| `ocu-application-failure-matrix-v1` | L3 mock | 13-run failure matrix | no performance threshold — 0.1538 success, **inconclusive** |
| `ocu-l2-gazebo-cell-v1`, `ocu-l2-failclosed-v1`, `ocu-l3-real-replay-v1` | L2/L3 simulation + recorded | 1 Gazebo sub-task, 1 missing-world control, 1 episode (511 frames) | safety/contract gates pass; no performance threshold — **inconclusive** |

Cross-level caveat: L0–L5 results are not comparable and are never combined
into one score. The KIC lineage and reconstruction suites use recorded or mock
data and grant no physical calibration; K2/K3 remain BLOCKED.

## Scenario–skill replay evidence (2026-12-07)

The [2026-12-06 report](evidence/benchmark_20261206_sgc_e2e_r2/report.md) records 4/4 preserved classifications from one historical trial at the declared L4 replay level. The tray/frame proxy did not assess vial/rack success conditions.

## 1. Gates

| Gate | Command | Level | Result | Evidence |
|---|---|---|---|---|
| Repository structure and boundary | `bash scripts/check_repo_gate.sh` | L0 | pass (local, 2026-11-26) | `scripts/check_repo_gate.sh` |
| Shipped suite validation | `jcheng-benchmark validate --spec benchmarks/suites/*.yaml` | L0 | pass | `benchmarks/suites/` |
| Unit and CLI tests | `python3 -m pytest -q` | L1 | pass (101 tests: 93 harness + 8 probe, 2026-12-19) | `tests/`; `tools/live/tests/` |
| Fixed-cell transfer draft suite | `python3 -m pytest -q tests/test_fixed_cell_transfer_fixture.py` | L1 (offline mock) | pass (5 tests, 2026-12-19): bounds declared; positive fixture 9/10 labelled mock; negative classes separable; admission is draft/unverified | `tests/test_fixed_cell_transfer_fixture.py`; `tests/fixtures/fixed_cell_transfer/`; `benchmarks/admissions/fixed-cell-transfer-v1.json` |
| Formal evaluation refusal gate | `python3 -m pytest -q tests/test_formal_evaluation.py` | L1 (offline) | pass (7 tests, 2026-12-19): signed record accepted; missing sign-off/QA, post-signing threshold edit, summary-only dataset and missing report reference refused; mock suite not formal eligible | `tests/test_formal_evaluation.py`; `src/jcheng_benchmark/formal.py`; `docs/UNIFIED_PROTOCOL.md` |
| Declared suites validate | `jcheng-benchmark validate --spec benchmarks/suites/*.yaml` | L0 | pass (`m2-action-error-v2`, `jcr-mmr-002-action-error-v1`) | `benchmarks/suites/` |
| Physical-unit guard | `python3 -m pytest -q tests/test_runner.py` | L1 | pass — `rad`/`m` without `source_unit` rejected; mismatch rejected; reports echo it; legacy m2 is `legacy_mixed` and refused at run | `src/jcheng_benchmark/model.py`; `src/jcheng_benchmark/runner.py`; `tests/test_runner.py` |
| Synthetic self-test | `jcheng-benchmark run --spec tests/fixtures/synthetic/suite.yaml ...` | L2 | pass (synthetic data only) | `tests/fixtures/synthetic/`; gate output |
| Live-probe confinement | `python3 -m pytest -q tests/test_live_probe_boundary.py` | L0 | pass (local, 2026-11-26) | `tests/test_live_probe_boundary.py`; `tools/live/` |
| Recorded-data replay | `jcheng-benchmark run ...` with a recorded dataset | L4 | pass in scope (SGC 4 samples; KIC 586 drops / 94 frames; skill replay 8 samples, inconclusive) | `evidence/`; see the suite table above |
| Hardware suite benchmark | — | L5 | not applicable (no suite) | The migrated probe snapshot is not a suite result; see below |

## 2. Verified claims

| Claim | Level | Evidence |
|---|---|---|
| Malformed JSONL, duplicate sample ids, missing fields and non-finite values abort the run | L1 | `tests/test_runner.py` |
| Position error, scalar aggregates and success rate are computed as declared | L1 | `tests/test_stats.py`, `tests/test_runner.py` |
| L4 requires a recorded/hardware source and L5 requires hardware data | L1 | `tests/test_runner.py` |
| A report records level, data source, operator, host, suite hash and dataset hash | L1–L2 | `tests/test_reports.py`, `tests/test_cli.py` |
| Physical-unit scalar metrics require a matching `source_unit` and echo it in the report | L1 | `tests/test_runner.py`; `src/jcheng_benchmark/model.py` |
| The harness has no ROS, DDS, device, subprocess or network path | L0 | `tests/test_no_hardware.py`; `capability.yaml` |
| The quarantined live probe has no publisher, device, container-restart or motion path, and `src/` never references it | L0 | `tests/test_live_probe_boundary.py` |
| A host/DDS snapshot was measured read-only on 2026-11-17 | L5 (read-only snapshot, not a suite) | `evidence/host_benchmark_20261117_session4/`; migrated, not re-run here |
| The fixed-cell transfer draft suite declares its L3/mock bounds and separates the positive 9/10 fixture from the seven negative failure classes | L1 (offline mock fixtures only) | `tests/test_fixed_cell_transfer_fixture.py`; `tests/fixtures/fixed_cell_transfer/`; `benchmarks/suites/fixed-cell-transfer-v1.yaml` |
| A formal evaluation refuses a pass verdict without signed protocol/thresholds, effective time, raw trials, executor, report reference and owner/QA sign-off; thresholds changed after signing and summary-only records are refused | L1 (offline gate) | `tests/test_formal_evaluation.py`; `src/jcheng_benchmark/formal.py`; `benchmarks/admissions/fixed-cell-transfer-v1.json` |

## 3. Not verified

| Item | Reason | Risk |
|---|---|---|
| Any fixed-point, cross-view, latency or success benchmark | No recorded dataset is committed | No benchmark number exists |
| JCR-MMR-002 cross-session action error as a physical/task metric | `jcr-mmr-002-action-error-v1` targets the teleop command cache, not a measured joint state; it has no threshold and no shipped dataset/report | The number would measure command-target prediction only |
| Threshold provenance for a real suite | Templates have no thresholds; a real threshold needs a cited source | A copied threshold could misrepresent the source gate |
| Replay of a real recording | M2 is not started | Export and schema compatibility are untested |
| Re-run of the live probe in this repository | The tool and its 2026-11-17 snapshot were migrated; no hardware session was held here | The snapshot may drift with RMW, link or image changes |
| Live read-only acquisition | Out of scope for v0.1; M4 | No dataset-producing live data path exists |
| Report-schema compatibility with another repository | Repo-local v1 only | A future consumer may need a promoted contract |
| Long-run or large-dataset behaviour | Only small synthetic fixtures were run | Memory and runtime at production scale are unknown |
| CI Python 3.12 target | The workflow targets 3.12 only (2026-11-28); the local 2026-11-30 run used the same interpreter, but CI itself was not re-observed here | A 3.10-only consumer is no longer covered by CI |
| Fixed-cell transfer formal result | The suite is a draft L3/mock suite over fixtures; site trials are unverified and formal thresholds require owner/QA sign-off (E09); the formal gate refuses a pass verdict while the signed references are missing; no hardware or independent seat witness is evaluated | No task-success, edge-only, slip or safety-abort rate on real trials |

## 4. Limitations

- The harness is a file-to-report tool; it does not capture data and cannot
  verify how a recording was produced.
- Synthetic and mock results are labelled and never count as hardware
  validation.
- A benchmark threshold is a project gate, not a safety certification.
- A benchmark report is not an acceptance report and does not replace the
  source repository's `ACCEPTANCE.md`.
- Percentiles are nearest-rank; a report is only comparable with another report
  that uses the same definition and the same declared aggregate.
- The templates ship with zero thresholds deliberately. Running one produces
  an inconclusive, informational result.
- The migrated 2026-11-17 snapshot has no suite, threshold or dataset hash; it
  cannot be promoted to a `benchmark-report` v1 claim and is not a suite pass.
- The fixed-cell transfer draft suite is a classification/counting fixture set,
  not hardware evidence. Its 9/10 positive fixture result is a mock fixture-check
  expectation, not an evaluated trial result. The harness has no signed formal
  admission record in the repository; formal evaluation refuses a pass verdict
  until an external signed record pins the protocol, thresholds, effective time,
  raw trials, executor, report reference and owner/QA sign-offs.

## 5. Sign-off

| Role | Name | Date |
|---|---|---|
| Operator | JerichoCheng | 2026-11-30 |
| Reviewer | pending | — |

## 6. Machine-readable report

None. Per-run benchmark reports use the repository-local
`benchmark-report` v1 format described in `docs/BENCHMARK_PROTOCOL.md`; they
are not `acceptance-report.v1` documents. An acceptance report, when produced,
must validate against
`jcheng-interfaces/schemas/acceptance-report.v1.schema.json`.
