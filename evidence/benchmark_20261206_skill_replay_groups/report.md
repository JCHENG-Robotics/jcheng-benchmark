# Benchmark report — Skill replay classification agreement by trial

> Result: **inconclusive** — suite declares no thresholds; the result is informational.
> Suite: `skill-replay-agreement-by-trial-v1` at level L4, data source `recorded`.
> Operator: automated ZCode session · Host: operator workstation · Generated: 2026-12-06T06:11:39Z.
> Dataset: `../../benchmark-data/20261206_skill_replay/samples.jsonl` — 8 samples, 3 trials, sha256 `c67d1746b90a36b7930beb83539a9ce1ada7d7a4d1cbc68cc5a45d2d72c3a5eb`.
> Suite spec: `benchmarks/suites/skill-replay-agreement-by-trial-v1.yaml`, sha256 `7d64509326c9ae28bfc6e67741f449766e1ddbab4ff1bc66c865065fcfafec8a`.
> Unit of analysis: `trial` — 3 independent groups; the suite-level rate is the mean of the per-group rates.

## Metrics

| Metric | Aggregate | Value | Unit |
|---|---|---:|---|
| `classification_match` | rate | 1 | ratio |

## Thresholds

| Metric | Aggregate | Rule | Actual | Result |
|---|---|---|---:|---|
| — | — | — | — | — |

## Limitations

- This measures replay classification agreement, not a robot success rate.
- The dataset has 8 rows in 3 trial groups (`side-20261205`, `grasp-20261201`, `align-20261205`); rows inside a group are correlated.
- The suite-level rate is the mean of the three per-trial rates; the independent sample count is 3, not 8.
- A comparable sample is true only when the current provider reproduces the recorded execution, physical outcome and failure code; a replay itself is never counted as a new execution.
- The suite consumes a dataset derived from the jcheng-skills `replay-report.v1` output; the dataset is exported outside this repository.
- No threshold is registered, so the result is informational/inconclusive until a threshold is pre-registered with a cited source.
- Mock records must not be mixed into this dataset; a mock record can only exercise the harness.
- A replay match does not validate a skill on hardware.
- The dataset is an external recording identified by SHA-256; the report does not verify how it was captured.
- A benchmark threshold is a project gate, not a safety certification.
- The unit of analysis is the declared trial: the suite-level rate is the mean of the per-trial rates, and the number of trials, not the number of rows, is the independent sample count.

## Notes

- H-05: 8 rows in 3 trial groups; unit of analysis is the trial, not the frame

---

This is a benchmark report, not an acceptance report. It does not replace the source repository's `ACCEPTANCE.md`.
