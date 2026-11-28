---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.8f3
subsystem: ta-r4 W3f (Carter Q-158EAFC "Treat as a data defect: plan a correction": EAF QC candidate rules measured)
tags: [eaf-qc, candidate-rules, trait-agnostic, reference-frequencies, neale-ukb, hs37d5, fit-key-reconstruction]
requires: [ta-r4-W3f-asthma-eur-eaf-complement-check]
provides: [src/python/ta_r4/eaf_qc_candidates.py, eaf_qc_candidates_{removed,crosstab,fit_keys}.tsv, eaf_qc_{inputs,derived}_sha256.tsv, neale_ukb_variants_sha256.tsv, grch37_fasta_hs37d5_sha256.tsv, GRCh37 addendum to 15.8f, Q-158QC question]
affects: [15.8f4 (implements C4, Carter Q-158QC), 15.8g (HELD)]
tech-stack:
  added: [Neale lab UKB round 2 variants.tsv.bgz (pinned), hs37d5 GRCh37 FASTA (pinned)]
  patterns: ["rule functions take a row's EAF / reference / flag only (ast-checked) and one code path runs all 8 inputs", "fit-key counts reconstructed from run_susie_rss.R semantics and pinned key by key to the 83 R measurements", "F sub-checks collected into a named-failure dict; NCs must show exactly their expected failing names"]
key-files:
  created:
    - src/python/ta_r4/eaf_qc_candidates.py
    - tests/ta_r4/test_eaf_qc_candidates.py
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_removed.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_crosstab.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_fit_keys.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_inputs_sha256.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_derived_sha256.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/neale_ukb_variants_sha256.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/grch37_fasta_hs37d5_sha256.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_orientation_eaf_asthma_eur_grch37_addendum.tsv
  modified:
    - .planning/DECISIONS.md
    - config/ta_r4/data_sources.yaml
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-PLAN.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-PLAN.md
decisions:
  - "Five DECs (Q-158EAFC, Q-158UKAF, Q-158BATCH, Q-158BATCH2, Q-158BATCH3) and a correction entry for the Neale n_called wording"
  - "Orchestrator amendments 2026-11-28: AFR GRCh38 input = asthma.AFR.grch38_backup.tsv.bgz (STOP 1); C3 tokens yes / no (STOP 2); n_called varies by variant; targeted-check criterion (c) outside_full_scope"
  - "Pre-fixed conditions rule: only C4 meets R1, R3 and R4; Carter answered Q-158QC C4 (2026-11-28)"
metrics:
  completed: 2026-11-28
  duration: "2026-11-27 23:55 - 2026-11-28 14:10 EST"
---

# Phase ta-r4 Plan 15.8f3: EAF QC candidate rules design Summary

Five candidate allele-frequency QC rules (C1 and C2 at ancestry and arm scope, C3, C4, C5) were measured on all 8 r4
oriented sumstats inputs. Each rule ran through one trait-agnostic code path, with per-fit-key bounds reconstructed from
run_susie_rss.R semantics. The reconstruction reproduces all 83 R measurements exactly. No rule was applied.

Under the pre-fixed rule (R1 known rows, R3 arm invariance, R4 no contradicted removal), only C4 qualifies. C4 removes
30 rows: all 32 known (row, fit key) pairs, with 0 contradicted and 0 unverifiable removals. Carter answered Q-158QC
with C4 on 2026-11-28, and 15.8f4 is next. The orchestrator's reply file is uncommitted; 15.8f4 gates and commits it.

## Commits

| Task | Commit | What |
|------|--------|------|
| 1 | 5bd8a4a4 | Gates; five DECs; this PLAN; 15.8g depends_on + hold note; PLAN-INDEX |
| 1 | f892fb04 | AFR raw, GRCh38 input and lift pins; orchestrator amendments (PLAN); n_called DEC correction |
| 1 | 6946b866 | Neale UKB round 2 and hs37d5 pins; two data_sources.yaml entries |
| 2 | 2eb2d3da | eaf_qc_candidates.py, tests F / G, the candidate manifests, derived pins, GRCh37 addendum |
| 3 | (records) | HANDOFF, STATE, LOG, PLAN-INDEX, this SUMMARY |

## Results

- **Identities, key by key:** all hold, including the 83 measured fit keys, C4 vs the 15.8f2 outliers, the EUR panel
  keys, and K membership and counts. Cross-tab blocks all sum to their denominators, and the independent recount equals
  the driver's.
- **Neale reference:** covers 505,733 of 609,186 UKB-arm variant-set rows exactly. Median |Δ| vs 1000G EUR_AF is 0.0052
  over 99,772 SNVs. n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values).
- **GRCh37 addendum:** 623 of 623 undetermined 15.8f rows are now decided, and no 15.8f2 verdict, K or repeat condition
  changes.
- **Tests:** F (1,815 s) and G are green (Slurm 2129260), and 15.8f2's D and E still pass. 26 NCs were seen failing.
- **Targeted run** (Slurm 2132288; FULL deferred to 15.8g per Q-158BATCH Q1): 1,373 ids = 1,357 passed / 16 skipped /
  0 failed. 2 ids added and passed, 0 removed, 0 outcome changes. check_15_8f3.py PASS (Slurm 2134294), and its three
  NCs fail.
- **28 ids outside the FULL tier:** tests/phase9 17, tests/phase5 9, tests/m1 2. All passed or skipped, and all sit
  outside the files full_15_8f2.xml collects (accepted as `outside_full_scope`, orchestrator amendment 2026-11-28).
  **15.8g's single FULL does not collect these 28 ids**; do not assume the FULL covers them.

## Deviations from Plan

1. **[Rule 4, resolved by the orchestrator] AFR harmonized input.** The plan named asthma.AFR.tsv.bgz, which is GRCh37.
   The backup file is used instead.
2. **[Rule 4, resolved by the orchestrator] C3 tokens.** The token set yes / no was added.
3. **[Orchestrator] Neale n_called wording** corrected.
4. **[Orchestrator] Targeted-check criterion (c)** now accepts `outside_full_scope` ids.
5. **First round of F NCs ran concurrently.** Every F run rebuilds all four manifests, so no failure was attributable. That
   round is SUPERSEDED. The re-run kept rebuild and pin NCs in separate sequential families and ran vi and xi alone; each
   showed exactly its expected failing names.
6. **[Rule 1] Script bugs fixed:** a raw-pin sort key, the panel extractor's data.table `key=` clash, cross-tab block
   structure (caught by the driver's own STOP check), and an R2 count source in the text script.
7. **Other order and format changes:**
   - Steps 5(d) and 6(e) share one commit, because both entries are in one data_sources.yaml.
   - The UKB frequency search ran after the Task 2 commit. It is a record only.
   - The panel-key TSV keeps every panel row, so it can mirror the R join's ambiguity rule.
8. **Task 4 verify:** the "no Q-158QC reply file" check now fails by design. The orchestrator wrote Carter's C4 reply,
   which this plan does not gate or commit.

## Known Stubs

None. No rule is applied by design; 15.8f4 implements C4.

## New test ids

tests.ta_r4.test_eaf_qc_candidates::test_eaf_qc_candidate_manifests_rederive
tests.ta_r4.test_eaf_qc_candidates::test_eaf_qc_candidate_rules_trait_agnostic_and_hygiene

## Declared spec updates

none
