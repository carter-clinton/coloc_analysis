---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 19
slug: W5b-eur-production-coloc
subsystem: ta-r4 W5b EUR production trait-pair coloc (5 susie arms + A1_EUR)
tags: [production, coloc, lock-gate, live-gates, D-02, D-13]
requires: [W5a (724 EUR fits, 6 D-13 refusals), lock commit 76f9181efc48f10925ffed94e0b2fa814fccdefa]
provides: [4012 EUR coloc JSONs, manifests/coloc_production_EUR_sha256.tsv]
affects: [W5c (AFR + simulation), W7 (aggregation: 48 refused-fit outputs absent by construction; method none rows in the drop table)]
key-files:
  created:
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/coloc_production_EUR_sha256.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W5b-eur-production-coloc-SUMMARY.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W5b-DELEGATED-CHOICES.md
  modified:
    - tests/ta_r4/test_fallback_labelled.py (968bf091, test-only, delegated)
    - tests/m3/test_fire_runbook_pins.py (a25367c4, test-only, delegated)
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
decisions:
  - "Carter 2026-12-20 'Proceed': W5b go"
  - "Carter 2026-12-18 (carried): refused fits produce no coloc row, so the 48 outputs needing bmi.EUR.NC_RH are excluded from the targets"
  - "Delegated (Carter away, 2026-12-21): live fallback gate fixed test-only for the pre-registered method none (968bf091); nested pytest bounded (a25367c4). See ta-r4-W5b-DELEGATED-CHOICES.md"
metrics:
  completed: 2026-12-21
  tasks: 2 of 2
---

# Phase ta-r4 Plan W5b: EUR production coloc Summary

All five EUR susie arms and A1_EUR ran in production from HEAD 80db6327 with the lock gate passing (code-state diff vs lock commit A
empty). **4,012 of the plan's 4,060 outputs exist; the other 48 are absent by construction**: they need the bmi.EUR.NC_RH fit that the
frozen script refused in W5a (D-13), and refused fits produce no coloc row. Coverage is exact against that: missing = the 48 blocked
paths, extra 0. No job failed and nothing was re-run.

## Fire

- data/r4/tmp/w5b/fire_w5b.sh, 2026-12-20 20:12 → 2026-12-21 03:37, `--jobs 200`, profile unchanged.
- Per arm: 1724 (A3_1kg incl. A1_EUR 1152) and 572 × 4; every post-fire dry-run "Nothing to be done"; 0 errors.

## Coverage and manifest

- `coloc_coverage --ancestry EUR`: missing=48 extra=0 expected=4060; missing == blocked exactly; 4060 − 48 = 4012.
- manifests/coloc_production_EUR_sha256.tsv: 4012 rows (sha256 e4786cd7…).

## Method counts (counts only; no PP.H4 before W7)

| Arm | coloc_susie | fallback_abf | none | total |
|---|---|---|---|---|
| A3_1kg | 34 | 526 | 12 | 572 |
| A2_identity | 26 | 540 | 6 | 572 |
| A3_ukb | 34 | 498 | 40 | 572 |
| A3_ukb_isect | 30 | 532 | 10 | 572 |
| A3_1kg_isect | 34 | 526 | 12 | 572 |
| A1_EUR | A1_abf_matched 572 | A1_abf_allvars 580 | — | 1152 |

- none 80 = coloc_susie_no_finite_h4 52 + fit_early_exit 28 (A3_ukb too_many_variants fits). Pre-registered (amendment FINAL (d), (k)).
- 0 error_message; 0 coloc_susie with a 0-CS side; 0 fallback_abf with CS on both sides.

## Live gates

- test_fallback_labelled + test_priors_constant: 31 passed, 0 skipped after 968bf091. Before it, the fallback gate flagged the 80 none
  rows because its METHODS set predated method none (stale since W0d). Fixed test-only under Carter's away delegation after an
  independent review; for Carter to confirm (ta-r4-W5b-DELEGATED-CHOICES.md).
- Priors gate: every output records the locked yaml priors.

## §C close

- See the LOG entry "W5b close (§C)" (declared expectations in data/r4/tmp/w5b/close_w5b.sh before the run).
- Slurm 2992765: HEAVY 416 P / 1 S, PINS 39 P as declared; QUICK and FULL each had 1 F, a stale pre-fire pin in test_coloc_coverage.py.
  Fixed test-only after an independent review (delegated choice 5); the file then 7 passed. New baseline QUICK 1459 P, FULL 3323 P / 47 S.

## Open items carried

- W3f159d_F1_prelock_rerun (unchanged).
- Methods text for the 6 W5a refusals and the 48 blocked EUR coloc outputs: draft at data/r4/tmp/w5b/methods_refused_fits_DRAFT.md (Carter to edit).
- Carter to confirm or reverse the delegated choices.
