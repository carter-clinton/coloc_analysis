---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 18
slug: W5a-eur-production-fits
subsystem: ta-r4 W5a EUR production fine-mapping (5 arms)
tags: [production, susie, lock-gate, live-gates, D-13]
requires: [W4b-T3 sign-off (2c871a6b), lock commit 76f9181efc48f10925ffed94e0b2fa814fccdefa]
provides: [724 EUR production fits, manifests/fits_production_EUR_status.tsv, manifests/fits_production_EUR_sha256.tsv]
affects: [W5b (EUR production coloc), W7 (aggregation; 6 refused keys produce no coloc row)]
key-files:
  created:
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/fits_production_EUR_status.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/fits_production_EUR_sha256.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W5a-eur-production-fits-SUMMARY.md
  modified:
    - tests/ta_r4/test_estimands.py (0427ea32, test-only)
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
decisions:
  - "Carter 2026-12-14 option 1: stale-DAG rebuilds of pinned inputs avoided by mtime/metadata only (9c76a4fc)"
  - "Carter 2026-12-14 option 1: Slurm job settings unchanged during the queue-bound fire"
  - "Carter 2026-12-18 'Proceed with your recommendations': 6 refusals recorded as D-13 status rows, no coloc row, disclosed in Methods; time limit left at 180 min (measured max 25.4 min; the timeouts were post-completion hangs)"
  - "Carter 2026-12-20 option 1: test_status_draft_for_the_real_repo fixed test-only (FINAL once the lock is open)"
metrics:
  completed: 2026-12-20
  tasks: 3 of 3
---

# Phase ta-r4 Plan W5a: EUR production fits Summary

All five EUR arms were fitted in production from HEAD 9c76a4fc, with the lock gate passing at DAG time and in every job. **724 of the 730 expected fits exist** and validate (0 violations). The other 6 are refusals by the frozen fit script and were not re-run (D-13). Both live gates ran on the real outputs: **60 passed, 0 skipped**. No silent identity fallback was found, and the matched arms' variant sets are identical, so there is no D-01 breach.

## Fire

- Driver data/r4/tmp/w5a/fire_w5a.sh, 2026-12-14 10:16 → 2026-12-15 04:00. The arms ran in order A3_1kg, A2_identity, A3_ukb, A3_ukb_isect, A3_1kg_isect.
- The fire was queue-bound: 69 of 104 cascadelake nodes were down. Fit runtimes (724 completed): p99 17.4 min, max 25.4 min.
- **Infrastructure re-run (recorded):** five A3_ukb jobs (Slurm 2797007, 2797010, 2797012, 2797018, 2797019) finished their work in about 7 min (validator 0 violations, job guard done), then hung until the 180-min TIMEOUT. Snakemake removed their outputs. All 5 were re-run once on 2026-12-15 (Slurm 2807160–2807164) after a dry run listing exactly those jobs: all COMPLETED, 0 violations.
- **D-13 refusals (not re-run):**
  - bmi.EUR.NC_RH, all 5 arms: `LD_DECLARED_REJECTED overlap_below_min_use`, overlap 4, coverage 0.667 (min_use 10). BMI EUR has only 6 usable variants in this window. The eligibility table had marked the key eligible by a bound, not a measurement.
  - asthma.EUR.HLA_6p21, A3_ukb (exploratory): `DUPLICATE_ALLELE_KEYS`, n_dup_rows 5 of 29,148.

## Manifests and reconciliation

| Arm | ok | non_converged | too_many_variants | refused | total |
|---|---|---|---|---|---|
| A3_1kg | 142 | 2 | 0 | 1 | 145 |
| A2_identity | 144 | 0 | 0 | 1 | 145 |
| A3_ukb | 141 | 2 | 5 | 2 | 150 |
| A3_ukb_isect | 142 | 2 | 0 | 1 | 145 |
| A3_1kg_isect | 142 | 2 | 0 | 1 | 145 |

- 730 = 145 × 4 + 150 status rows: 724 fits with all three files (JSON, fit.rds, ld_receipt; the early exits write all three) plus 6 refusals with none.
- The sha256 manifest has 2172 = 3 × 724 rows, with 0 duplicate paths.
- non_converged = bmi and t2d at FTO_16q12 in each arm that has them. no_variants 0. 131 of the 719 fitted keys have at least one credible set.
- After the fire, each arm's dry run schedules only its refused fits.

## Live gates and D-24

- `test_no_silent_identity.py` + `test_arm_variant_sets_identical.py`: 60 passed, 0 skipped (data/r4/tmp/w5a/live_gates.txt).
- The 5 HLA_6p21 A3_ukb fits are exploratory and produce no coloc row (D-24): bmi ok (7 CS), hypertension ok (7 CS), stroke ok (0 CS), t2d too_many_variants, asthma refused.

## §C close

- Slurm 2919155 on 9c76a4fc (data/r4/tmp/w5a/close_w5a_2919155.out):
  - QUICK 1447 passed / 1 failed;
  - HEAVY 414 passed / 3 skipped (expected: 2 for W5b, 1 for the untabixed backup) / 0 failed;
  - PINS 39 passed;
  - FULL 3309 passed / 49 skipped / 1 failed.
- The one failure, `test_estimands.py::test_status_draft_for_the_real_repo`, expected DRAFT. That has been out of date since W4b-T3 opened the lock: output_status is FINAL. Fixed test-only in 0427ea32 (Carter option 1). QUICK re-run on the fix is recorded in the LOG.

## Open items carried

- W3f159d_F1_prelock_rerun (unchanged).
- tests/m3/test_fire_runbook_pins.py:309 nested pytest with no timeout (latent).
- Methods disclosure of the 6 refusals (W7/W8 text).
