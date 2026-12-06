# Benchmark report — SGC offline scenario-skill replay chain

> Result: **pass** — all 1 threshold(s) passed with 4 samples.
> Suite: `sgc-offline-e2e-v1` at level L4, data source `recorded`.
> Operator: automated ZCode session · Host: operator workstation · Generated: 2026-12-06T09:07:00Z.
> Dataset: `../../benchmark-data/20261206_sgc_e2e/samples.jsonl` — 4 samples, 1 trials, sha256 `0b0330ac986d6dfa3226d573e74aa14d6797d4762325e21a3a58c305ad3c21da`.
> Suite spec: `benchmarks/suites/sgc-offline-e2e-v1.yaml`, sha256 `d32654507c43b149a088cc2944f54bec13cee697946d03882da74aa6fea2ec6a`.

## Metrics

| Metric | Aggregate | Value | Unit |
|---|---|---:|---|
| `classification_match` | rate | 1 | ratio |

## Thresholds

| Metric | Aggregate | Rule | Actual | Result |
|---|---|---|---:|---|
| `classification_match` | rate | >= 1 | 1 | pass |

## Limitations

- This is a plumbing gate for the scenario→applications→skills→replay chain, not a reagent-transfer success rate.
- The scenario instance is the tray/frame proxy; none of the scenario's vial/rack success conditions or metrics are assessed.
- Every sample is an L4 replay of a historical record; no robot, camera, DDS or motion was used.
- The applications consumer adapter is a candidate for an unaccepted contract; the skills replay result is mapped to the candidate shape explicitly.
- A match means the recorded classification was preserved and the consumer accepted the result; it does not mean a new execution succeeded.
- The dataset is exported outside this repository and pinned by SHA-256.
- The threshold 1.0 is pre-registered for the plumbing chain only; it is not a physical or safety gate.
- The dataset is an external recording identified by SHA-256; the report does not verify how it was captured.
- A benchmark threshold is a project gate, not a safety certification.
- Thresholds apply to the declared aggregates only and do not replace the source repository's acceptance criteria.

## Notes

- SGC closure rerun after the producer fix; scenario conditions not assessed

---

This is a benchmark report, not an acceptance report. It does not replace the source repository's `ACCEPTANCE.md`.
