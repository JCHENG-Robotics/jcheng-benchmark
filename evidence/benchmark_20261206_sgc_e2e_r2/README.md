# Benchmark evidence — SGC offline E2E closure rerun (2026-12-06)

> **Status: pass for the plumbing chain only.** L4 recorded replay; no robot,
> camera, DDS or motion. The scenario's vial/rack success conditions are **not**
> assessed. This is the closure rerun after the producer fix; the first bundle
> is kept but marked superseded.

## Result

| Item | Value |
|---|---|
| Suite | `sgc-offline-e2e-v1` (L4, recorded) |
| Dataset | 4 samples, one run, `sha256:0b0330ac…3c21da` |
| Metric | `classification_match` rate 1.0 (4/4) |
| Threshold | `rate >= 1.0` (pre-registered plumbing gate) |
| Result | `pass` |
| Reproducibility | two runs; metrics/thresholds/result/dataset/suite equal; `generated_at` differs |

## What changed from the first run

- The producer now sets `physical: not_assessed` for a replay and exposes the
  canonical `record_sha256` plus the manifest `dataset_sha256`.
- The applications adapter consumes the read-only 38-entry catalog export and
  maps the producer result with `consumer_result`; the E2E runner no longer
  builds a hand catalog or repairs producer fields.
- The dataset hash changed because the samples carry the producer hashes.

## What this supports

- The scenario declaration can feed an offline replay chain with no device or
  network path.
- Exact version resolution, provider/binding identity, required postconditions,
  observation freshness, historical scope and run evidence consistency pass for
  all four records.
- A real failure (`place.tray-failed`) stays failed.

## What this does not support

- Any reagent-transfer success condition or metric; `scenario.json` lists them
  as not assessed.
- A physical task success, a robot capability or a safety claim.
- Contract acceptance; the adapter is a candidate for an unaccepted contract.

## Reproduce

See `command.txt`, `dataset.txt` and `environment.txt`. The research experiment
is `jcheng-research` PR #42, `experiments/20261206-sgc-offline-e2e/`.
