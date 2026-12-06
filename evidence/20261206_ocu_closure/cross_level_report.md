# OCU Closure — cross-level capability report

> Offline evidence only. Levels describe *what was verified*, not a quality
> ranking. Success rates from different levels are not comparable and are not
> combined into one score.

| Level | What is verified | Evidence | Status | Not claimed |
|---|---|---|---|---|
| L0 | Mock execution logic | existing `jcheng-system` mock suites, OCU L0 evidence | ALREADY_COMPLETE (reviewed) | physics |
| L1 | Kinematic task execution | existing OCU L1 simulation ladder | ALREADY_COMPLETE (reviewed) | contact, dynamics |
| L2 | Gazebo physics runs; one bounded joint-trajectory sub-task reached its measured end state | `evidence/20261206_ocu_closure/l2_report.json`, `l2_nominal.json` | PARTIAL: physics + sub-task PASS (safety/contract gates pass; protocol result *inconclusive* because no performance threshold is declared) | contact/grasp/insertion; task success; calibration |
| L3 | Real recorded episode read, integrity-checked and replayed repeatedly with a stable digest | `l3_report.json`, `l3_ep0000.json` | PASS for integrity (511/511 frames, monotonic, state reconstruction error 0.0) | task success; live-robot behaviour; policy quality |
| L4/L5 | Real-robot validation | none in this task | NOT_APPLICABLE | everything physical |

## L2 detail

- Gazebo Sim 8.15.0, dartsim, world `piper_x_lab.sdf`
  (`sha256:c579b51a…`), entity created, three controllers activated.
- Commanded `[0.2, 0.3, -0.5, 0, 0, 0]` rad; measured joints moved to
  `[0.240, 0.284, -0.515, 0.011, 0.016, 0.024]` rad.
- Max measured-minus-commanded magnitude ≈ 0.069 rad (max component 0.0405 rad).
  Informational: no calibration-based threshold exists.
- **Collision meshes are unsupported under this dartsim build** (mesh collision
  construction is not implemented). Contact/grasp physics is therefore **not
  verified**, and no tray/pick/insert claim is made.
- Negative control: a missing world fails closed (0 sub-task, safety gate
  passes) — `l2_negative_report.json`.

## L3 detail

- Dataset `own-real-piper_x-20261129-000004` (`source_class: own-real`),
  episode `ep_0000`, 511 frames at 30 fps, timestamps strictly increasing.
- Recorded state vs bus measurements: max abs diff **0.0**.
- Replaying twice produced an identical content digest.
- Mode is `OBSERVATION`; no command was published; motion authority `none`.
- Episode outcome is `unknown`; this is **not** a task-success result.

## Why the benchmark result is "inconclusive"

The v2 protocol only returns `pass` when a *performance* threshold is declared
and passes. These two suites intentionally declare none, because neither a
single physics sub-task nor a single replay integrity check supports a
performance claim. All declared **safety** and **contract** gates passed. That
is the honest protocol outcome, not a missing run.
