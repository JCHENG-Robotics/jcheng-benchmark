# Skill replay benchmark run — 2026-12-06

> **Result: `inconclusive` (informational).** 8 samples, 3 trials, 8/8
> classification match. The suite declares no threshold, so this is not a pass
> or a physical success rate.

## Command

```bash
PYTHONPATH=src python3 -m jcheng_benchmark run \
  --spec benchmarks/suites/skill-replay-agreement-v1.yaml \
  --data ../benchmark-data/20261206_skill_replay/samples.jsonl \
  --json evidence/benchmark_20261206_skill_replay/report.json \
  --markdown evidence/benchmark_20261206_skill_replay/report.md \
  --operator "automated ZCode session" \
  --host "operator workstation" \
  --note "Eight comparable records; three trial groups; informational only"
```

## Identity

| Field | Value |
|---|---|
| Suite | `skill-replay-agreement-v1` (L4, `recorded`) |
| Suite SHA-256 | `6c9e7e9274304697efeef2592ed263d7b064264773ed444f6d4590e3f6a3ac67` |
| Dataset | `benchmark-data/20261206_skill_replay/samples.jsonl` **outside the repository** |
| Dataset SHA-256 | `c67d1746b90a36b7930beb83539a9ce1ada7d7a4d1cbc68cc5a45d2d72c3a5eb` |
| Samples / trials | 8 / 3 |
| Metric | `classification_match` (success_rate), rate = 1.0 |
| Result | `inconclusive` — no threshold registered |

## Dataset composition

| Group | Samples | Source |
|---|---|---|
| `align-20261205` | 1 | 2026-12-05 five-point alignment record |
| `side-20261205` | 4 | one side-camera session: seated 68 px, rim 44/24 px, empty 0 px |
| `grasp-20261201` | 3 | one 2026-12-01 trial: 58.1 mm good, 54.1/47.1 mm bad |

The 4 replay-only records (pick, transport, two place records) are excluded as
incomparable to the traditional provider. The 8 samples are **not independent
trials**: the side group is one camera session and the grasp group is one trial.
The `trial` field records that grouping; a future threshold must not treat the
8 frames as 8 independent experiments.

## What this supports

- The suite is executable and the v1 runner reads a recorded JSONL dataset.
- The current traditional provider reproduces all 8 comparable recorded
  classifications.
- The report carries the suite SHA, the dataset SHA, the level and the source.

## What it does not support

- A physical task success rate or a robot capability claim.
- A threshold pass: no threshold is registered, so the result is inconclusive.
- Independence or statistical power: the samples are correlated.
- Hardware validation: the records are historical and replay-only.

## Reproduce

The dataset is not committed. Recreate it from the `jcheng-skills` replay report
and run the command above; the report SHA-256 must match
`c67d1746b90a36b7930beb83539a9ce1ada7d7a4d1cbc68cc5a45d2d72c3a5eb`.
