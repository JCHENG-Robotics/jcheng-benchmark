# Changelog

All notable changes to this project are documented here. Format based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); this project follows
[Semantic Versioning](https://semver.org/).

## [Unreleased]

- **2026-12-19 (formal evaluation gate).** Added an explicit signed-admission
  gate (`jcheng.benchmark.formal-signoff.v1`) to the v2 runner and the
  `unified --formal --signoff` CLI. A missing sign-off record or QA role,
  missing protocol/effective time/raw trials/executor/report reference,
  post-signing threshold or suite change, and summary-only datasets refuse a
  pass verdict (`formal_gate.status: refused`, result `inconclusive`). Reports
  now record `evidence_class` and `formal_eligible`; the fixed-cell positive
  fixture is explicitly labelled `mock`. Added
  `benchmarks/admissions/fixed-cell-transfer-v1.json` separating the draft
  L3/mock offline suite from unverified site trials and listing missing signed
  references. Suite: **101 tests pass** (93 harness + 8 probe; +8 new tests).

- **2026-12-17 (E03 draft).** Added `fixed-cell-transfer-v1`, a draft L3/mock
  suite for the fixed-cell single-part transfer scenario, with offline positive
  and negative fixtures covering seated success, edge-only, slipped after
  release, duplicate trial, missing side view, historical mix, pre-sign
  threshold edit and safety abort. Offline classification/counting only; no
  hardware evidence or formal threshold applies until E09 sign-off.
  Documentation sync through 2026-12-17 records the draft suite, its fixtures
  and the local suite count (93 tests: 85 harness + 8 probe); the thresholds
  remain proposed pending owner/QA sign-off.

- **2026-12-10 (sync).** Documentation sync through 2026-12-10 for the 15
  commits after the 2026-12-06 sync. All results stay offline; no hardware or
  DDS access.

  - New L2 contact/grasp suites on the measured tray and slot:
    `dtc-crm-contact-v1` (contract: contact ≥1 pair, lift ≥0.03 m, hold slip
    ≤1.0 mm; performance: transport ≤0.4 mm, seat error ≤0.8 mm, insertion rate
    ≥0.9) whose declared 2026-12-08 MuJoCo baseline fails at 7.12 mm / 2.45 mm /
    0.0, and `gsh-grasp-stability-v1` (nine thresholds in three tiers; the DTC
    baseline passes contract only at 4.97 mm, the trajectory-shaped GSH
    configuration measured 0.03–0.25 mm at level D without becoming the
    reference). `ocm-c4-transport-v1` is declared and unrun.
  - KIC suites: `kic-kinematic-consistency-v1`, `kic-historical-reconstruction-v1`,
    `kic-calibration-behavior-v1`, `kic-historical-lineage-v1`,
    `kic-image-lineage-v1` and `kic-calibration-validation-v1` all pass in scope
    (5,344 L1 samples; 20 recorded episodes; 94 and 586 recorded lineage rows;
    6 and 7 mock checks). The lineage suite attributes all 586 drops with a
    0.933 s maximum temporal compression; K1 only, K2/K3 BLOCKED.
  - `skill-replay-agreement-v1` and the by-trial variant ran on 8 comparable
    Generation-1 samples from 3 trial groups (8/8 match) and stay inconclusive
    because no threshold is registered.
  - OCU protocol v2 evidence: L1 and L0 mock cell suites pass 10/10 (placement
    p95 8.89 mm), the L3 mock application suite passes 10/10, and the failure
    matrix is inconclusive by design at 0.1538 success over 11 injected
    failures. The L2 Gazebo and L3 replay Closure suites pass every
    safety/contract gate and remain protocol-inconclusive.
  - Harness: `scripts/kic_export_g11_samples.py`, `kic_export_g12_samples.py`
    and `tools/ocm_c4_samples.py` add offline dataset exporters. Test suite now
    89 harness + 8 probe tests.

- **2026-12-08.** The [KIC benchmarks](https://github.com/JCHENG-Robotics/jcheng-benchmark/pull/26) add an L4 recorded-data image-lineage suite and an L1 mock solver-validation suite. Both passed in their stated scope.

- OCU Closure L2/L3 evidence (2026-12-06, offline): `l2`/`l3` adapters and
  three v2 suites integrating real Gazebo and real replay evidence. Contact is
  never imputed and replay authority must be `none`. Reports are generated from
  the actual runs; the verdict is `inconclusive` because no performance
  threshold is declared, while every safety/contract gate passes.

### Added

- Group-aware unit of analysis (2026-12-06): a v1 suite may declare
  `sample_unit: trial` and `min_groups`. Metrics are then computed per trial
  and the suite-level value is the macro mean of the per-trial values; the
  report exposes `dataset.groups`, `dataset.group_field`, per-group values and
  `unit_of_analysis`. A missing `trial` aborts the run. The default
  `sample_unit: sample` keeps the historical pooled behaviour. Adds
  `benchmarks/suites/skill-replay-agreement-by-trial-v1.yaml` and the
  `evidence/benchmark_20261206_skill_replay_groups/` bundle: the 8 replay rows
  are 3 trial groups, the independent count is 3, and the result stays
  `inconclusive` because no threshold is registered. This closes H-05.
- `sgc-offline-e2e-v1` (2026-12-06): an L4 recorded suite for the
  scenario→applications→skills replay chain. Four historical records preserve
  their classification (2 succeeded, 2 failed) and all four pass the candidate
  consumer rules; the pre-registered `rate >= 1.0` is a plumbing gate, not a
  reagent-transfer success rate. The scenario's vial/rack conditions are not
  assessed. Report: `evidence/benchmark_20261206_sgc_e2e/`.
- Ran `skill-replay-agreement-v1` on 8 comparable Generation-1 replay records:
  8/8 classification match across 3 trial groups, result `inconclusive`
  because no threshold is registered. The dataset is outside the repository;
  the report is `evidence/benchmark_20261206_skill_replay/`. The samples are
  correlated, not 8 independent trials.
- OCU Generation-1 unified protocol v2 (2026-12-06): additive
  `jcheng.benchmark.suite.v2` and `jcheng.benchmark.run.v2` with a run manifest
  (repository SHA, dataset fingerprint, configuration hash, backend, seed,
  environment, failure cases), tiered safety/contract/performance/research
  gates, extended metric kinds, adapters for simulation and application run
  records, and a paired episode/run bootstrap comparison. v1 suites and the v1
  runner are unchanged. Adds four OCU suites and the
  `evidence/20261206_ocu_unified/` run bundles. See
  `docs/UNIFIED_PROTOCOL.md`.
- `benchmarks/suites/skill-replay-agreement-v1.yaml`: an L4 `recorded`
  classification-agreement suite for the `jcheng-skills` Generation-1 replay
  report. It measures replay agreement, not a physical success rate; no
  threshold is registered.

## [0.2.0] — 2026-12-03

### Added

- Pre-registered `m2-action-error-v2` (L4, recorded): a first-step action-MAE
  threshold of ≤1° for the next PiPER X holdout, with the source in
  `limitations`. No dataset or report ships; do not run it against the
  2026-11-30 learning samples.
- Proposed `jcr-mmr-002-action-error-v1` (L4, recorded): a JCR-MMR-002 cross-session
  action-error replay suite for the legacy 16-D teleop command target, with a
  session-held-out split (0813/0814/0815/0817 → 0818 → 0826). No threshold,
  dataset or report ships; the state channel is a command cache, so the suite
  measures command-target prediction only.
- Migrated the read-only host/DDS probe from the frozen `jcheng-manipulation`
  v1.0.0 baseline (`a08b8b6`): `tools/live/host_benchmark.py`,
  `tools/live/run_benchmark.sh` and their tests. The probe is quarantined: not
  packaged, not imported by `jcheng_benchmark`, and statically checked by
  `tests/test_live_probe_boundary.py`.
- Migrated the 2026-11-17 Session 4 host/DDS snapshots to
  `evidence/host_benchmark_20261117_session4/` (byte-for-byte copy) and the
  report to `docs/HOST_BENCHMARK.md`.
- `scripts/check_repo_gate.sh` now checks the probe's shell/Python syntax, its
  confinement and its documentation; `pytest` also collects
  `tools/live/tests`.

### Changed

- `source_unit` is required for `rad`/`m` scalar metrics (2026-12-05): the
  loader rejects a physical unit without a matching `source_unit`, and a
  mismatch between `unit` and `source_unit` is rejected so a metre/radian
  source cannot be thresholded. Reports echo `source_unit`.
  `jcr-mmr-002-action-error-v1` declares its radian `source_unit`. The frozen
  `m2-action-error-v2` keeps its bytes, loads as `legacy_mixed` and is refused
  at run time (unresolved metric debt) until a unit-consistent suite replaces
  it. Tests: `tests/test_runner.py`.
- Documentation sync (2026-11-30): README, ROADMAP and ACCEPTANCE record the
  Python 3.12-only CI target (Jazzy/Ubuntu 24.04) and the current 61-test
  suite. No code or evidence change.
- CI targets Python 3.12 only, matching the Jazzy/Ubuntu 24.04 default
  toolchain.

## [0.1.0] — 2026-11-26

First version. No tag was created before the first CI run; the release is
pinned to the `jcheng-benchmark` repository only and introduces no cross-repo
contract.

### Added

- `src/jcheng_benchmark/` — an offline, ROS-free harness: suite loader,
  strict JSONL reader, three metric kinds (`position_error`, `scalar`,
  `success_rate`), nearest-rank aggregates, threshold evaluation, and JSON plus
  Markdown reports carrying the operator, host, suite SHA-256 and dataset
  SHA-256.
- `benchmarks/suites/` — three template declarations (position accuracy,
  scalar latency, success rate) with no thresholds; templates produce an
  inconclusive, informational result until a threshold is registered.
- `docs/BENCHMARK_PROTOCOL.md` — pre-registration rules, level and data-source
  mapping, suite/sample/report formats, result semantics and evidence rules.
- `docs/ARCHITECTURE.md` — the file-in/report-out trust boundary and the
  explicit no-DDS/no-device/no-motion design.
- `docs/EVIDENCE.md` — report directory naming, required companion files and
  immutability rules.
- `capability.yaml` — admission manifest: layer `bench`, status `experimental`,
  `hardware_access: none`, `motion_authority: none`, empty topics.
- `tests/` — 50 unit, CLI, report, contract and no-hardware boundary tests; a
  deterministic synthetic fixture exercises pass, fail and inconclusive paths.
- `scripts/check_repo_gate.sh` — required files, no `LICENSE`, shell/Python
  syntax, secret/weight scan, suite validation, tests, synthetic self-test and
  relative-link check.
- `.github/workflows/ci.yml` — `benchmark-gate` on Python 3.10 and 3.12.
