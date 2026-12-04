---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.9
subsystem: ta-r4 W3f 15.9 pre-lock fix-ups (the 10 OPEN production_blockers of 15.8g; Carter Q-159BATCH1, Q-159BATCH2, Q-159WORD)
tags: [pre-lock, effective-priors, round-trip, job-guard, fit-inventory, ladder-exhausted, kriging, osf-amendment, brief-blind-review]
requires: [15.8g]
provides: [R1 effective priors recorded + disclosed, R4 round-trip readers, R5 corename refusal + FINAL cross-purity under the guard, R6 expected-fit inventory, R9 ladder_exhausted / coloc_susie_error as method none, kriging_all_fits for every fit, cs_cross_purity header, R8 / Q7 / Q16 wording, 15.9 brief-blind review]
affects: [15.9b, W4a-T3]
key-files:
  created:
    - config/ta_r4/expected_fits.tsv
    - src/python/ta_r4/expected_fits.py
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159WORD-reply-2026-12-02.txt
  modified:
    - src/legacy/region_analysis/scripts/run_susie_rss.R
    - src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R
    - src/python/ta_r4/run_qtl_group_r4.py
    - src/python/ta_r4/job_guard.py
    - src/python/ta_r4/run_aggregation.py
    - src/python/ta_r4/estimands.py
    - .planning/amendments/osf-amendment-r4-DRAFT.md
    - tests/m3/test_source_freeze_pins.py
    - .planning/DECISIONS.md
decisions:
  - DEC-2026-12-01-ta-r4-w3f-15-9-prelock-fixups
  - DEC-2026-12-01-run-susie-rss-ladder-none-and-kriging-keys-unfreeze
  - DEC-2026-12-02-ta-r4-draft-15-9-wording
metrics:
  completed: 2026-12-04
---

# Phase ta-r4 Plan 15.9: pre-lock fix-ups Summary

The ten pre-lock items the 15.8g review left OPEN are resolved in code or in Carter-approved text. The priors coloc
actually used are recorded and disclosed (R1). Threshold readers parse round-trip (R4). The job guard refuses a wrong
OpenBLAS corename, and FINAL cross-purity runs under the guard (R5). A frozen 820-fit inventory backs every fit table
(R6). Ladder exhaustion and coloc.susie errors become method `none` (R9). Kriging outliers are reported by allele key
for every fit, the cs_cross_purity.R header is fixed, and the R8 / Q7 / Q16 wording is corrected. The 15.9 brief-blind
review (29 findings) left F2-F5 OPEN. Plan 15.9b closed them and also ran this plan's Ranges J (FULL) and K (records),
as amended there (see ta-r4-W3f-15-9b-review-followon-SUMMARY.md).

No pilot or production fit ran; fit numbers reproduce. Range B compared the old and new run_susie_rss.R over 97 fixture
cases plus the ladder case and found no fit-number difference. The 13 allele-less Track B fixtures are NA_EXPECTED
under the forced production flags (orchestrator ruling 2026-12-02).

## Commits

All on m3-W2-aou-deltas; pushed to origin through b7488ec3 before Range K. The Range K records commit is not pushed.

| Range | Commit(s) | Content |
|---|---|---|
| plan | 20de8271, 43a8e57d | plan 15.9 + re-check fixes |
| (pre) | 5c2bc705 | Q-159BATCH1 / Q-159BATCH2 replies as received |
| A | 829fbbb6 | gate_159.sh; DEC 15.9 + D-28 lift; inventories |
| B | a57f68c8, 54fc98c5, a0595a27, 1b2d801f | run_susie_rss.R --ladder-exhausted-none / --kriging-outlier-keys; fix; T-B6; R_CODE_REF re-pin to 54fc98c |
| C | bdf1418c, ac7f647d | effective priors + coloc_susie_error none (trait pair; QTL_A3 / QTL_A2 opt-in) |
| C2 | 33e8436b, 546e7362, d1c12ef4, 4a6e0fea | guard refuses another corename; cs_cross_purity header; fixture env lock; STATE |
| D | cdd3fc7c, 9a803b6a, ce9edfd0 | round-trip readers; expected-fit inventory; STATE |
| E | a68979f7, 9ae2ad65, 8999934e, 1a888988 | kriging_all_fits; FINAL cross-purity under the guard; STATE stop; declared header-byte tests |
| F | f591ea86 | wording drafted (scratch); Q-159WORD pending |
| G / H | f00d4ee2, 5838dc7b | Q-159WORD reply + DEC; DRAFT insert, (m) / Pre-Paste |
| I | b306c2b9 | brief-blind review banked; dispositions |
| I2 | 9e7849b1, d69c86d8 | QTL_A3 / QTL_A2 requested and used priors on every row (review F1); dispositions |
| J | (no commit) | run in 15.9b Range J: FULL Slurm 2313742 |
| K | 15.9b Range K records commit | HANDOFF, W4a depends_on, PLAN-INDEX, LOG, STATE, this SUMMARY |

## Resolved items (HANDOFF w4a_checkpoint.production_blockers; old text under `<key>_PRE_15_9`)

| Key | Commits | Carter |
|---|---|---|
| W3f158g_R1_effective_priors | bdf1418c, ac7f647d, 9e7849b1; DRAFT 5838dc7b | Q-159BATCH1 Q1 `Record and disclose (Recommended)`; Q-159WORD `Approve as written` |
| W3f158g_R4_numeric_readers | cdd3fc7c | no decision needed |
| W3f158g_R5_guard_scope | 33e8436b, 9ae2ad65, 1a888988 | Q-159BATCH1 Q2 `Extend the guard (Recommended)` |
| W3f158g_R6_fit_inventory | 9a803b6a | no decision needed |
| W3f158g_R8_denominator_label | 5838dc7b | Q-159BATCH2 Q1 `Relabel denominator (Recommended)`; Q-159WORD |
| W3f158g_R9_failure_policy | a57f68c8, 54fc98c5, 1b2d801f, bdf1418c, ac7f647d; DRAFT 5838dc7b | Q-159BATCH1 Q3 `Record 'none', disclose (Recommended)`; Q-159WORD |
| W3f158g_Q7_agree_tolerance | 5838dc7b | Q-159BATCH2 Q2 `State the 0.1 tolerance (Recommended)`; Q-159WORD |
| W3f158g_Q16_purity_109_scope | 5838dc7b | Q-159BATCH2 Q3 `Correct the scope (Recommended)`; Q-159WORD |
| W3f158g_cs_cross_purity_header | 33e8436b | no decision needed |
| W3f158f4_kriging_all_fits_reporting | a57f68c8, a0595a27, a68979f7 | Q-159BATCH1 Q4 `Implement as approved (Recommended)` |

## Review (ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md)

29 findings = 29 rows: DRAFT fixed 5 (F6, F8a-d), fixed in code 1 (F1, 9e7849b1, Range I2), OPEN for Carter 4 (F2-F5;
Carter Q-159REV / Q-159REVINT; closed in 15.9b), rejected with evidence 1 (F7, pre-lock by design), noted 18.

## FULL (run in 15.9b Range J)

Slurm 2313742, cascadelake c025n01, HEAD b7488ec3, COMPLETED 0:0, 3:50:31, MaxRSS 100.1 GiB:
`data/r4/tmp/w3f/q159/full_15_9.xml` 2,997 = 2,944 P / 53 S / 0 F. Per id against full_15_8g.xml: 2,779 + 218 new
(124 from this plan's ledgers B, C, C2, D, E, H, I2; 94 from 15.9b's), 0 removed, 0 renames, declared passed -> passed
30 (29 ledger rows; one bare parametrized name expands to 2 ids), redeclared 19/19. check_15_9.py CHECK PASS
(`data/r4/tmp/w3f/q159/reconcile_15_9.txt`); the checker NCs fail as designed (`check_nc_15_9.txt`).

## Declared spec updates

26 rows (`data/r4/tmp/w3f/q159/ledger_{B,C,C2,D,E,H}.tsv`, kind `declared`; ledger_I2 has none):

- tests.ta_r4.test_unique_allele_key_guard::test_default_is_pre_guard_behaviour — (B) 15.9 R9/kriging: _argv (:45) also strips --ladder-exhausted-none/--kriging-outlier-keys; the 1f77128 substrate predates both options (unknown option otherwise)
- tests.ta_r4.test_json_cs_equals_fit_sets::test_fit_rds_unchanged_by_the_fix — (B) 15.9 R9/kriging: pre_fix_argv (:43) also strips the two new flags; the pre-fix substrate predates them
- tests.ta_r4.test_purity_determinism::test_default_path_unchanged_without_the_flag — (B) 15.9 R9/kriging: _argv (:93) also strips the two new flags; PRE_157F substrate predates them
- tests.ta_r4.test_purity_determinism::test_fit_command_passes_exact_purity_for_production_arms — (B) 15.9 R9/kriging: fit_command now places --ladder-exhausted-none/--kriging-outlier-keys after --exact-purity, so --exact-purity+2 is --ladder-exhausted-none (was --variant-list)
- tests.ta_r4.test_coloc_pair_r4::test_output_keys_exact — (C) 15.9 R1/R9: KEYS (:27-33) gains error_message, p1_effective, p2_effective, p12_effective, priors_adjusted (new doc fields)
- tests.ta_r4.test_purity_determinism::test_qtl_default_path_unchanged_without_the_flag — (C) 15.9 R1/R9 QTL flag: _qtl_run (:339-345) strip list gains --record-priors-and-errors; the PRE_157F substrate predates it
- tests.ta_r4.test_qtl_json_precision::test_default_output_is_byte_identical_to_the_pre_15_8c_script — (C) 15.9 R1/R9 QTL flag: the argv also strips --record-priors-and-errors; the PRE_158C substrate predates it (unknown option otherwise)
- tests.ta_r4.test_job_guard_blas::test_real_job_env_passes_and_named_env_is_refused — (C2) 15.9 R5: blas_violations gains the env-lock corename argument (call sites pass expected_corename / the corename row); assertions unchanged
- tests.ta_r4.test_in_job_gate::test_flagged_gate_refuses_another_blas_and_unflagged_gate_records_not_checked — (C2) 15.9 R5: the guard reads the env lock manifest; make_fixture_repo.COPY_FILES copies it into every fixture repo
- tests.ta_r4.test_in_job_gate::test_gate_in_a_job_fails_after_locked_path_drift — (C2) 15.9 R5: the guard reads the env lock manifest; make_fixture_repo.COPY_FILES copies it into every fixture repo
- tests.ta_r4.test_snakemake_toy_e2e::test_coloc_outputs_methods_priors_and_gates — (C2) 15.9 R5: the guard reads the env lock manifest; make_fixture_repo.COPY_FILES copies it into every fixture repo
- tests.ta_r4.test_snakemake_toy_e2e::test_every_fit_has_receipt_and_passes_validator — (C2) 15.9 R5: the guard reads the env lock manifest; make_fixture_repo.COPY_FILES copies it into every fixture repo
- tests.ta_r4.test_snakemake_toy_e2e::test_negative_control_missing_manifest_row_fails_at_receipt — (C2) 15.9 R5: the guard reads the env lock manifest; make_fixture_repo.COPY_FILES copies it into every fixture repo
- tests.ta_r4.test_snakemake_toy_e2e::test_toy_runs_end_to_end — (C2) 15.9 R5: the guard reads the env lock manifest; make_fixture_repo.COPY_FILES copies it into every fixture repo
- tests.ta_r4.test_qtl_sweep_gwas_pph4::test_full_mode_without_the_flag_is_byte_identical — (D) 15.9 R4: assign_tiers.py readers parse round_trip; the pre-15.7g reference copy gets the same parse so the file still compares only the 15.7g flag (old copy read 17-digit posteriors inexactly)
- tests.ta_r4.test_run_aggregation::test_final_label_with_fixture_lock_and_signoff — (D) 15.9 R6: FINAL needs config/ta_r4/expected_fits.tsv and each non-early-exit fit's RDS; build_tree writes the fixture's inventory, final_repo writes RDS stubs and commits the inventory (fixture builder only)
- tests.ta_r4.test_confirmatory_completeness::test_final_complete_coverage_writes_final — (D) 15.9 R6: same fixture builder change (build_tree / final_repo in test_run_aggregation.py); test file unchanged
- tests.ta_r4.test_qtl_coverage_at_aggregation::test_qtl_summary_matching_manifest_passes — (D) 15.9 R6: same fixture builder change (final_repo); test file unchanged
- tests.ta_r4.test_cs_cross_purity_resolution::test_run_aggregation_passes_the_fit_sumstats_and_panel — (D) 15.9 R6: run_aggregation loads the inventory and calls load_fits(repo, inventory); the monkeypatched load_fits / expected_fits.load follow the new call
- tests.ta_r4.test_run_aggregation::test_draft_writes_exactly_20_draft_tables — (E) 15.9 kriging: TABLES (:23) gains kriging_all_fits (21 tables; test name kept); fixture _fit d3_ld_quality gains outlier_keys / n_tested
- tests.ta_r4.test_run_aggregation::test_branch_outcomes_two_confirmatory_rows — (E) 15.9 kriging: iterates TABLES (:23), which gains kriging_all_fits; assertions unchanged
- tests.ta_r4.test_confirmatory_completeness::test_draft_reports_coverage_in_every_table — (E) 15.9 kriging: iterates TABLES imported from test_run_aggregation (gains kriging_all_fits); test file unchanged
- tests.ta_r4.test_a1_allvars_secondary::test_confirmatory_tables_unchanged — (E) 15.9 Range E: test_a1_allvars_secondary::test_confirmatory_tables_unchanged and test_none_rows_denominators::test_confirmatory_outputs_unchanged are declared updates for the new `# guard=` header line (T-E6). They drop ONLY lines starting with `# guard=` before comparing; every other byte, including the `# status=` and `# coverage=` header lines and the body, stays compared. — orchestrator 2026-12-02
- tests.ta_r4.test_none_rows_denominators::test_confirmatory_outputs_unchanged — (E) 15.9 Range E: test_a1_allvars_secondary::test_confirmatory_tables_unchanged and test_none_rows_denominators::test_confirmatory_outputs_unchanged are declared updates for the new `# guard=` header line (T-E6). They drop ONLY lines starting with `# guard=` before comparing; every other byte, including the `# status=` and `# coverage=` header lines and the body, stays compared. — orchestrator 2026-12-02
- tests.ta_r4.test_eaf_qc_disclosure::test_draft_eaf_qc_disclosure_matches_the_manifests — (H) CORRECTION template carries the approved Q7 tolerance clause (COMPLEMENT_TOL) and R8 denominator label (Q-159WORD; W3f158g_Q7_agree_tolerance, W3f158g_R8_denominator_label)
- tests.ta_r4.test_prelock_pilot_fits::test_draft_paragraph_equals_the_approved_file_unwrapped — (H) applies the approved Q16 replacement to the unwrapped F15 record inside the test; record file not edited (Q-159WORD; W3f158g_Q16_purity_109_scope)

## New test ids

124 ids (junit form, from `data/r4/tmp/w3f/q159/ledger_{B,C,C2,D,E,H,I2}.tsv`, kind `new`):

- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb1_ladder_exhausted_is_an_early_exit`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb1_flag_absent_keeps_identity_fallback`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_good_ld_passes`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_bad_ld_fails[over0-LD_DIR_MISSING]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_bad_ld_fails[over1-IDENTITY_FALLBACK]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_bad_ld_fails[over2-IDENTITY_FALLBACK]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_bad_ld_fails[over3-LD_MATRIX_IDENTITY]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_bad_ld_fails[over4-IDENTITY_FALLBACK]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_bad_ld_fails[over5-LD_DECLARED_ABSENT]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_bad_ld_fails[over6-LD_NOT_AUTHORITATIVE]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_bad_ld_fails[over7-LD_NOT_ALLELE_AWARE]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_ladder_exhausted_without_ld_fields_alarms`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb2_cli_counts_ladder_exhausted_as_early_exit`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb3_outlier_keys_match_independent_kriging`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb3_flag_absent_no_new_fields`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb3b_outlier_keys_always_a_list[plant0-0]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb3b_outlier_keys_always_a_list[plant1-1]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb3b_outlier_keys_always_a_list[plant2-2]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb3b_kriging_null_writes_nulls`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb4_fit_command_flags_per_arm`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb5_strict_parse[--kriging-outlier-keys-yes]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb5_strict_parse[--ladder-exhausted-none-1]`
- `tests.ta_r4.test_susie_ladder_none_and_kriging_keys::test_tb6_kriging_keys_refuse_allele_less_subset`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc1_boundary_is_where_adjust_prior_fires`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc1_core_records_coloc_abf_effective_priors[0]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc1_core_records_coloc_abf_effective_priors[1]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc1_doc_records_effective_priors_at_the_boundary[0]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc1_doc_records_effective_priors_at_the_boundary[1]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc2_coloc_susie_row_records_its_returned_priors`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc2_rows_without_returned_priors_record_na[trim-coloc_susie_no_finite_h4]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc2_rows_without_returned_priors_record_na[nocs-coloc_susie_empty]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc2_returned_priors_must_equal_the_requested`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc2_main_docs_carry_the_fields`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc3_qtl_abf_doc_records_coloc_abf_priors`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc4_core_coloc_susie_error_is_method_none[forced-TC4_FORCED]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc4_core_coloc_susie_error_is_method_none[disjoint-is.data.table]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc4_main_exits_0_with_a_recorded_none_row`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc5_ladder_exhausted_is_an_early_exit[statuses0-fit_early_exit:ladder_exhausted|too_many_variants-susie]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc5_ladder_exhausted_is_an_early_exit[statuses0-fit_early_exit:ladder_exhausted|too_many_variants-A1_matched]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc5_ladder_exhausted_is_an_early_exit[statuses1-fit_early_exit:no_variants|ladder_exhausted-susie]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc5_ladder_exhausted_is_an_early_exit[statuses1-fit_early_exit:no_variants|ladder_exhausted-A1_matched]`
- `tests.ta_r4.test_coloc_effective_priors_and_error_none::test_tc5_ladder_exhausted_beside_a_fitted_side`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc8_flag_passed_for_qtl_a3_and_a2_only`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc8_flag_rejects_values_other_than_true_false`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc6_success_records_requested_and_effective[QTL_A3]`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc6_success_records_requested_and_effective[QTL_A2]`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc6_requested_is_read_from_the_package_formals`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc6_no_cs_early_output_records_na_effective[tA-ENSG00000000102-no_qtl_cs]`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc6_no_cs_early_output_records_na_effective[tB-ENSG00000000101-no_gwas_cs]`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc6_default_output_is_byte_identical_to_the_pre_15_9_script`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc7_coloc_susie_error_is_a_recorded_none_output`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc7_without_the_flag_the_error_still_stops`
- `tests.ta_r4.test_qtl_priors_and_error_none::test_tc9_runner_aggregate_and_coverage_keep_the_none_row`
- `tests.ta_r4.test_job_guard_blas::test_tg1_guard_refuses_a_corename_other_than_the_env_lock`
- `tests.ta_r4.test_job_guard_blas::test_tg2_expected_corename_is_read_from_the_manifest`
- `tests.ta_r4.test_round_trip_readers::test_td1_reader_recovers_the_written_double[assign_tiers_gwas]`
- `tests.ta_r4.test_round_trip_readers::test_td1_reader_recovers_the_written_double[assign_tiers_input]`
- `tests.ta_r4.test_round_trip_readers::test_td1_reader_recovers_the_written_double[assign_tiers_negctrl]`
- `tests.ta_r4.test_round_trip_readers::test_td1_reader_recovers_the_written_double[run_agg_cross_purity]`
- `tests.ta_r4.test_round_trip_readers::test_td1_reader_recovers_the_written_double[run_agg_sim]`
- `tests.ta_r4.test_round_trip_readers::test_td2_tier_at_the_boundary[gwas]`
- `tests.ta_r4.test_round_trip_readers::test_td2_tier_at_the_boundary[qtl]`
- `tests.ta_r4.test_expected_fit_inventory::test_td3_committed_inventory_equals_build`
- `tests.ta_r4.test_expected_fit_inventory::test_td3_rows_are_fit_keys_plus_the_hla_exploratory_fits`
- `tests.ta_r4.test_expected_fit_inventory::test_td3_per_arm_counts_equal_the_w5_statements`
- `tests.ta_r4.test_expected_fit_inventory::test_td3_cli_check`
- `tests.ta_r4.test_expected_fit_inventory::test_td4_final_refuses_a_fit_gap_and_draft_lists_it[missing_json]`
- `tests.ta_r4.test_expected_fit_inventory::test_td4_final_refuses_a_fit_gap_and_draft_lists_it[extra_json]`
- `tests.ta_r4.test_expected_fit_inventory::test_td4_final_refuses_a_fit_gap_and_draft_lists_it[missing_rds]`
- `tests.ta_r4.test_expected_fit_inventory::test_td4_final_refuses_without_an_inventory`
- `tests.ta_r4.test_expected_fit_inventory::test_td4_early_exit_needs_no_rds`
- `tests.ta_r4.test_expected_fit_inventory::test_td5_inventory_tables_equal_the_pre_change_tables`
- `tests.ta_r4.test_expected_fit_inventory::test_td5_a_missing_fit_keeps_its_inventory_row`
- `tests.ta_r4.test_expected_fit_inventory::test_td6_coloc_susie_error_is_a_none_reason`
- `tests.ta_r4.test_expected_fit_inventory::test_td6_ladder_exhausted_coloc_row_is_a_fit_early_exit`
- `tests.ta_r4.test_expected_fit_inventory::test_td6_ladder_exhausted_fit_status_is_an_early_exit`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te1_one_row_per_fit_of_the_committed_inventory`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te1_draft_table_keeps_every_inventory_fit_and_is_last`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te1_keys_sorted_and_joined_empty_for_none`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te2_counts_agree_on_every_fixture_row`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te2_count_mismatch_is_refused_in_final[n_outliers]`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te2_count_mismatch_is_refused_in_final[n_tested]`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te3_early_exits_get_their_status_and_na_counts`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te3_kriging_failed_is_a_note_not_an_error`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te3_fit_without_the_field_is_refused_in_final`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te4_e5_diagnostics_body_unchanged`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te5_final_guards_each_fit_arm_before_its_first_rscript`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te6_guard_failure_is_exit_3_nothing_written`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te6_draft_runs_no_guard_and_says_so`
- `tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te6_default_guard_runner_returns_the_exit_code`
- `tests.ta_r4.test_prelock_disclosure_15_9::test_draft_15_9_disclosures_match_code_and_manifests`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A3-coloc_susie]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A3-coloc_susie_empty]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A3-coloc_susie_no_finite_h4]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A3-fallback_no_qtl_cs]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A3-fallback_no_gwas_cs]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A3-coloc_susie_error]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A3-too_few_snps]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A3-below_floor_panel_bridge]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A3-below_floor_qtl_orient]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A2-coloc_susie]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A2-coloc_susie_empty]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A2-coloc_susie_no_finite_h4]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A2-fallback_no_qtl_cs]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A2-fallback_no_gwas_cs]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A2-coloc_susie_error]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A2-too_few_snps]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A2-below_floor_panel_bridge]`
- `tests.ta_r4.test_qtl_priors_every_path::test_every_path_records_requested_and_used_priors[QTL_A2-below_floor_qtl_orient]`
- `tests.ta_r4.test_qtl_priors_every_path::test_fallback_top_level_is_the_fallback_output_and_sub_dict_unchanged[fallback_no_qtl_cs]`
- `tests.ta_r4.test_qtl_priors_every_path::test_fallback_top_level_is_the_fallback_output_and_sub_dict_unchanged[fallback_no_gwas_cs]`
- `tests.ta_r4.test_qtl_priors_every_path::test_fallback_with_other_requested_priors_is_refused`
- `tests.ta_r4.test_qtl_priors_every_path::test_legacy_docs_byte_identical_to_the_pre_i2_runner[coloc_susie]`
- `tests.ta_r4.test_qtl_priors_every_path::test_legacy_docs_byte_identical_to_the_pre_i2_runner[coloc_susie_empty]`
- `tests.ta_r4.test_qtl_priors_every_path::test_legacy_docs_byte_identical_to_the_pre_i2_runner[coloc_susie_no_finite_h4]`
- `tests.ta_r4.test_qtl_priors_every_path::test_legacy_docs_byte_identical_to_the_pre_i2_runner[fallback_no_qtl_cs]`
- `tests.ta_r4.test_qtl_priors_every_path::test_legacy_docs_byte_identical_to_the_pre_i2_runner[fallback_no_gwas_cs]`
- `tests.ta_r4.test_qtl_priors_every_path::test_legacy_docs_byte_identical_to_the_pre_i2_runner[coloc_susie_error]`
- `tests.ta_r4.test_qtl_priors_every_path::test_legacy_docs_byte_identical_to_the_pre_i2_runner[too_few_snps]`
- `tests.ta_r4.test_qtl_priors_every_path::test_legacy_docs_byte_identical_to_the_pre_i2_runner[below_floor_panel_bridge]`
- `tests.ta_r4.test_qtl_priors_every_path::test_legacy_docs_byte_identical_to_the_pre_i2_runner[below_floor_qtl_orient]`
- `tests.ta_r4.test_qtl_priors_every_path::test_consumers_accept_every_path_doc`
- `tests.ta_r4.test_qtl_priors_every_path::test_real_group_rows_record_requested_and_used_priors[QTL_A3]`
- `tests.ta_r4.test_qtl_priors_every_path::test_real_group_rows_record_requested_and_used_priors[QTL_A2]`

## Deviations from Plan

1. **Ranges J and K ran after plan 15.9b, amended by it.** The 15.9 review left F2-F5 OPEN for Carter. His Q-159REV /
   Q-159REVINT answers needed code, so 15.9b (ta-r4-W3f-15-9b-review-followon) ran between Range I2 and Range J. The
   FULL reconciles the 15.9 and 15.9b ledgers together. The HANDOFF gains 5 more RESOLVED keys (W3f159_F1..F5), W4a
   depends on 15.9b (not 15.9), and the commit message names review F1-F5.
2. **Range I2 (not in the plan).** Review F1 (QTL below-floor rows without effective-prior fields; fallback priors
   nested) was a code defect against the approved R1 passage and needed no decision. It was fixed in 9e7849b1 with 33
   new tests; QTL_legacy is byte-identical. 9e7849b1 was added to DRAFT (m) in 15.9b Range Q (ab7a3322).
3. **R_CODE_REF re-pinned twice.** 54fc98c here (1b2d801f); then fdb5e863 in 15.9b Range N (eb0e58c9), after its own
   D-28 lift.
4. **Orchestrator rulings during execution** (HANDOFF ta_r4_w3f_15_9_progress.orchestrator_rulings): Range B's 13
   allele-less Track B fixtures are NA_EXPECTED; Range C's QTL flag sits before --json-full-precision; Range C2's
   make_fixture_repo copies the env lock (declared); Range E's two confirmatory byte comparisons drop only `# guard=`
   lines (1a888988, after the Range E stop recorded in 8999934e); the run_qtl_coloc.R extension is opt-in.
5. **Records lag.** The LOG has no per-range 15.9 entries, and HANDOFF ranges_done stopped at G. Range K writes one LOG
   entry for 15.9 + 15.9b and adds H, I and I2 (and the 15.9b ranges) to ranges_done.

## OPEN for Carter

None from 15.9 itself (F2-F5 closed in 15.9b). The next item overall is plan 15.9c (W3f159c_qtl_none_statuses; see the
15.9b SUMMARY).

## Known Stubs

None.
