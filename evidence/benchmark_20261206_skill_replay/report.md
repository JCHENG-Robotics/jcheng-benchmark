# Benchmark report — Skill replay classification agreement

> Result: **inconclusive** — suite declares no thresholds; the result is informational.
> Suite: `skill-replay-agreement-v1` at level L4, data source `recorded`.
> Operator: automated ZCode session · Host: operator workstation · Generated: 2026-12-06T05:27:02Z.
> Dataset: `../benchmark-data/20261206_skill_replay/samples.jsonl` — 8 samples, 3 trials, sha256 `c67d1746b90a36b7930beb83539a9ce1ada7d7a4d1cbc68cc5a45d2d72c3a5eb`.
> Suite spec: `benchmarks/suites/skill-replay-agreement-v1.yaml`, sha256 `6c9e7e9274304697efeef2592ed263d7b064264773ed444f6d4590e3f6a3ac67`.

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
- The Generation-1 corpus has 12 records; 8 are comparable to the traditional provider and 4 are replay-only (incomparable and excluded).
- A comparable sample is true only when the current provider reproduces the recorded execution, physical outcome and failure code; a replay itself is never counted as a new execution.
- The suite consumes a dataset derived from the jcheng-skills `replay-report.v1` output; the dataset is exported outside this repository.
- No threshold is registered, so the result is informational/inconclusive until a threshold is pre-registered with a cited source.
- Mock records must not be mixed into this dataset; a mock record can only exercise the harness.
- A replay match does not validate a skill on hardware.
- The dataset is an external recording identified by SHA-256; the report does not verify how it was captured.
- A benchmark threshold is a project gate, not a safety certification.

## Notes

- Eight comparable records; three trial groups; informational only

---

This is a benchmark report, not an acceptance report. It does not replace the source repository's `ACCEPTANCE.md`.
