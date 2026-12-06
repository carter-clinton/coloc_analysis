---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.9b
subsystem: ta-r4 W3f 15.9b review follow-on (15.9 review F2-F5; Carter Q-159REV, Q-159REVINT, Q-159REVWORD, Q-159REVQ)
tags: [pre-lock, cross-purity, input-hashes, env-lock, job-guard, kriging-error, method-none, osf-amendment, brief-blind-review, full-suite]
requires: [15.9 Ranges A-I2]
provides: [F2 FINAL panel refusal + input re-hash, F3 env lock digest / package check + LOCKED_PATHS 31, F4 kriging_error kept and counted, F5 no_shared_variants / coloc_abf_error as method none, QTL failed-row exit, 15.9b DRAFT passages, single 15.9 FULL, 15.9 close records]
affects: [15.9c, W4a-T3]
key-files:
  created:
    - tests/ta_r4/test_job_guard_env_lock.py
    - tests/ta_r4/test_final_cross_purity_inputs.py
    - tests/ta_r4/fixtures/final_inputs.py
    - tests/ta_r4/test_kriging_error_retained.py
    - tests/ta_r4/test_abf_failure_none.py
    - tests/ta_r4/test_abf_failure_none_consumers.py
    - tests/ta_r4/test_prelock_disclosure_15_9b.py
    - tests/ta_r4/test_qtl_failed_row_exit.py
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-as-received.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-2-as-received.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-prelock-fixups-SUMMARY.md
  modified:
    - src/python/ta_r4/job_guard.py
    - src/python/ta_r4/run_aggregation.py
    - src/legacy/region_analysis/scripts/run_susie_rss.R
    - src/python/ta_r4/estimands.py
    - src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R
    - src/python/ta_r4/run_qtl_group_r4.py
    - src/python/ta_r4/r4_lock_gate.py
    - .planning/amendments/osf-amendment-r4-DRAFT.md
    - tests/m3/test_source_freeze_pins.py
    - .planning/DECISIONS.md
    - .planning/HANDOFF.json
    - .planning/STATE.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
decisions:
  - DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon (+ correction note appended 2026-12-04, Range K)
  - DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze
  - DEC-2026-12-04-ta-r4-draft-15-9b-wording
  - DEC-2026-12-04-ta-r4-w3f-15-9b-qtl-failed-row-exit
metrics:
  completed: 2026-12-04
---

# Phase ta-r4 Plan 15.9b: 15.9 review follow-on (F2-F5) Summary

The four 15.9 review findings Carter decided (Q-159REV, Q-159REVINT) are implemented with tests that fail without the
change:

- F2: FINAL cross-purity refuses a missing comparison panel, except the 5 named HLA_6p21 A3_ukb fits, and re-verifies
  the sha256 of every panel, sumstats file and catalog it reads.
- F3: the job guard checks the env lock's libopenblas sha256 and package set, and the env lock is now a locked path.
- F4: the kriging_rss error is kept, and kriging failures are shown and counted.
- F5: no-shared-variant pairs and coloc.abf errors become method `none`.

Carter approved the DRAFT wording in person (Q-159REVWORD, "Approve as written"). The narrow review's one OPEN finding
(a failed QTL row could exit 0 on a rerun) was fixed on Carter's Q-159REVQ "Fix", and a second review raised no
finding. The single 15.9 FULL (2,997 = 2,944 P / 53 S / 0 F) reconciles per id against full_15_8g.xml. This plan also
ran the parent 15.9's Ranges J and K.

No pilot or production fit ran; fit numbers reproduce. Range N compared the old and new run_susie_rss.R on 100
fixture cases (Slurm 2302383): with the production flags, the parsed JSON is identical once `d3_ld_quality.kriging_error`
is removed, and the RDS is identical() in 86 cases. The 14 allele-less fixtures stop with KRIGING_KEYS_NO_ALLELES in
both versions (NA_EXPECTED). With the flags absent, JSON and RDS are cmp-identical in all 100. The NC (1e-12 on one
PIP) is caught.

## Commits

On m3-W2-aou-deltas. Pushed to origin through b7488ec3 before Range K; the Range K records commit is NOT pushed. (CORRECTED 2026-12-05, 15.9c Range A: the Range K records commit da5c19e2 was pushed on 2026-12-04 at Carter's direct request.)

| Range | Commit(s) | Content |
|---|---|---|
| plan | 22983f37 | plan (four plan-check rounds; last FLAG-only, fixed) |
| (pre) | 1089f5f5, 9ca4465d | Q-159REV, Q-159REVINT replies as received |
| L | a60c4bb7 | gate_159b.sh; DEC 15.9b + D-28 lift (kriging error); HLA premise and inventories |
| M | f1895668 | F3: guard checks libopenblas sha256 + (name, version, build, md5) package set; ENV_LOCK_UNREADABLE |
| M2 | cc83cc88 | F2: FINAL panel refusal (HLA named exemption) + verify_inputs re-hash before any guard / Rscript / table |
| N | fdb5e863, eb0e58c9 | F4: kriging_error kept, counted; R_CODE_REF re-pin to fdb5e863 |
| N2 | d7e0b35f, e4445802 | F5: producer (no_shared_variants, coloc_abf_error; qtl_abf --abf-error-none); consumers / drop tables |
| O | 092cfd76 | wording package (4 rounds), Q-159REVWORD pending |
| P | c07c7dcb, b76cf291 | Q-159REVWORD reply + DEC; DRAFT insert, LOCKED_PATHS 31, test W2, (m) / Pre-Paste |
| (handoff) | b8fb6375, 5ec7e213 | mid-chain handoffs; Carter follow-ups decision record committed in b8fb6375 |
| Q | ab7a3322 | narrow brief-blind review banked; DRAFT (k) fix; 9e7849b1 into (m) |
| Q2 | 113ce9b0, 1cdb1823 | Q-159REVQ reply (Fix) + DEC; QTL group job fails on any failed row, stale row JSON removed first |
| Qr2 | b7488ec3 | review round 2 of the Q2 fix banked (0 findings) |
| J | (no commit) | FULL Slurm 2313742; reconciled; CHECK PASS |
| K | this records commit | HANDOFF (10 + 5 keys + W3f159b key), W4a depends_on, PLAN-INDEX, LOG, STATE, DEC correction note, both SUMMARYs |

## Resolved items (HANDOFF w4a_checkpoint.production_blockers)

| Key | Commits | Carter |
|---|---|---|
| W3f159_F1_qtl_below_floor_effective_priors | 9e7849b1 (15.9 I2) | no decision needed |
| W3f159_F2_cross_purity_final_completeness_and_hashes | cc83cc88; DRAFT b76cf291 | Q-159REV Q1 `Refuse + verify hashes (Recommended)`; Q-159REVINT Q1 `Named exemption (Recommended)`; Q-159REVWORD `Approve as written` |
| W3f159_F3_env_lock_not_frozen | f1895668, b76cf291 | Q-159REV Q2 `Freeze + check digest (Recommended)`; Q-159REVWORD |
| W3f159_F4_kriging_failed_disclosure | fdb5e863, eb0e58c9, b76cf291 | Q-159REV Q3 `Keep error, count it (Recommended)`; Q-159REVWORD |
| W3f159_F5_abf_failure_policy | d7e0b35f, e4445802, b76cf291, 1cdb1823 | Q-159REV Q4 `Extend R9: record 'none' (Recommended)`; Q-159REVINT Q2 `Like R9 rows (Recommended)`, Q3 `Data outcomes only (Recommended)`; Q-159REVWORD |
| W3f159b_REV_F1_qtl_failed_row_rerun | 113ce9b0, 1cdb1823; review r2 b7488ec3 | Q-159REVQ `Fix (give the instruction)` |

Each `<key>_PRE_15_9` holds that finding's disposition row from its review file, labelled "OPEN state as recorded there
(key never written before)".

## Reviews

- Round 1 (ta-r4-W3f-15-9b-REVIEW-as-received.md, checkout 5ec7e213): 3 findings = 3 rows. DRAFT fixed 1 (F2, (k): every
  `none` row is outside the both-have-CS subset); OPEN for Carter 1 (F1 -> Q-159REVQ Fix -> Q2); noted 1 (Q1).
- Round 2 (ta-r4-W3f-15-9b-REVIEW-2-as-received.md, checkout 1cdb1823): 0 findings; round-1 F1 closed at HEAD (stubbed
  repro rc 1, `ROW FAILED n=1`; ab7a3322 runner rc 0). `open_rows_15_9b_r2.tsv` is header-only.

## FULL (Range J)

Slurm 2313742, cascadelake c025n01, HEAD b7488ec3, COMPLETED 0:0, 3:50:31 (QUICK 7m39s, HEAVY 1h41m57s, PINS 4s, FULL
2h00m38s), MaxRSS 100.1 GiB of 160G. `data/r4/tmp/w3f/q159/full_15_9.xml`: 2,997 = 2,944 P / 53 S / 0 F. Against
full_15_8g.xml: 2,779 + 218 new = 2,997, 0 removed, 0 renames, declared passed -> passed 30, redeclared 19/19.
check_15_9.py CHECK PASS (`reconcile_15_9.txt`). Checker NCs (`check_nc_15_9.txt`): full_15_8g.xml as NEW gives rc 1;
the ledger minus one new id gives rc 1.

## Declared spec updates

3 rows (`data/r4/tmp/w3f/q159/fo/ledger_M.tsv`, kind `declared`; ledgers M2, N, N2, P, Q2 have none):

- tests.ta_r4.test_job_guard::test_guard_writes_the_record — (M) 15.9b F3: _check routes the guard to a tmp env lock describing its fake prefix (md5 records, library sha256); fails on the old fixture under F3 (probe); assertions unchanged
- tests.ta_r4.test_job_guard_blas::test_guard_record_has_the_blas_block — (M) 15.9b F3: _run routes the guard to the fake prefix's tmp env lock; fails on the old fixture under F3 (probe); assertions unchanged
- tests.ta_r4.test_job_guard_blas::test_unflagged_guard_records_not_checked_and_reads_no_blas — (M) 15.9b F3: the unflagged guard must not read the new env_lock reader either (env_lock added to the boom list; NC nc4 fails it)

## Re-declared ids

20 rows, 19 distinct ids (test_te3_kriging_failed_is_a_note_not_an_error is redeclared in both M2 and N), from
`data/r4/tmp/w3f/q159/fo/redeclared_{M,M2,N,N2,P,Q2}.tsv` (N2 and Q2 empty). Each keeps its first ledger and kind:

- tests.ta_r4.test_job_guard_blas::test_real_job_env_passes_and_named_env_is_refused — (redeclared in M; first C2 declared) 15.9b F3: blas_violations takes env_lock(repo) instead of the corename (signature); assertions unchanged, plus lock corename == observed
- tests.ta_r4.test_job_guard_blas::test_tg1_guard_refuses_a_corename_other_than_the_env_lock — (redeclared in M; first C2 new) 15.9b F3: _run routes to the fake prefix's tmp env lock (corename row copied from the committed lock); fails on the old fixture under F3 (probe); code of the test unchanged, still passes
- tests.ta_r4.test_run_aggregation::test_final_label_with_fixture_lock_and_signoff — (redeclared in M2; first D declared) 15.9b F2: final_repo now calls fixtures.final_inputs.write_final_inputs before write_fixture_lock (fit JSON paths, inputs, checksum manifests, bin/r4_fire.sh) and _run defaults fake guard/purity runners; fails on the old fixture under F2 (probe m2/probe_old_tests_new_code.txt); code of the test unchanged, still passes
- tests.ta_r4.test_run_aggregation::test_draft_writes_exactly_20_draft_tables — (redeclared in M2; first E declared) 15.9b F2: _run (test_run_aggregation) now defaults fake guard/purity runners in every mode, DRAFT included; not failing on the old fixture (probe); code of the test unchanged, still passes
- tests.ta_r4.test_run_aggregation::test_branch_outcomes_two_confirmatory_rows — (redeclared in M2; first E declared) 15.9b F2: _run (test_run_aggregation) now defaults fake guard/purity runners in every mode, DRAFT included; not failing on the old fixture (probe); code of the test unchanged, still passes
- tests.ta_r4.test_confirmatory_completeness::test_final_complete_coverage_writes_final — (redeclared in M2; first D declared) 15.9b F2: final_repo now calls fixtures.final_inputs.write_final_inputs before write_fixture_lock (fit JSON paths, inputs, checksum manifests, bin/r4_fire.sh) and _run defaults fake guard/purity runners; fails on the old fixture under F2 (probe m2/probe_old_tests_new_code.txt); code of the test unchanged, still passes
- tests.ta_r4.test_confirmatory_completeness::test_draft_reports_coverage_in_every_table — (redeclared in M2; first E declared) 15.9b F2: _run (test_run_aggregation) now defaults fake guard/purity runners in every mode, DRAFT included; not failing on the old fixture (probe); code of the test unchanged, still passes
- tests.ta_r4.test_qtl_coverage_at_aggregation::test_qtl_summary_matching_manifest_passes — (redeclared in M2; first D declared) 15.9b F2: final_repo now calls fixtures.final_inputs.write_final_inputs before write_fixture_lock (fit JSON paths, inputs, checksum manifests, bin/r4_fire.sh) and _run defaults fake guard/purity runners; fails on the old fixture under F2 (probe m2/probe_old_tests_new_code.txt); code of the test unchanged, still passes
- tests.ta_r4.test_expected_fit_inventory::test_td4_final_refuses_a_fit_gap_and_draft_lists_it[missing_json] — (redeclared in M2; first D new) 15.9b F2: final_repo now calls fixtures.final_inputs.write_final_inputs before write_fixture_lock (fit JSON paths, inputs, checksum manifests, bin/r4_fire.sh) and _run defaults fake guard/purity runners; fails on the old fixture under F2 (probe m2/probe_old_tests_new_code.txt); code of the test unchanged, still passes
- tests.ta_r4.test_expected_fit_inventory::test_td4_final_refuses_a_fit_gap_and_draft_lists_it[extra_json] — (redeclared in M2; first D new) 15.9b F2: final_repo now calls fixtures.final_inputs.write_final_inputs before write_fixture_lock (fit JSON paths, inputs, checksum manifests, bin/r4_fire.sh) and _run defaults fake guard/purity runners; fails on the old fixture under F2 (probe m2/probe_old_tests_new_code.txt); code of the test unchanged, still passes
- tests.ta_r4.test_expected_fit_inventory::test_td4_final_refuses_a_fit_gap_and_draft_lists_it[missing_rds] — (redeclared in M2; first D new) 15.9b F2: final_repo now calls fixtures.final_inputs.write_final_inputs before write_fixture_lock (fit JSON paths, inputs, checksum manifests, bin/r4_fire.sh) and _run defaults fake guard/purity runners; fails on the old fixture under F2 (probe m2/probe_old_tests_new_code.txt); code of the test unchanged, still passes
- tests.ta_r4.test_expected_fit_inventory::test_td4_early_exit_needs_no_rds — (redeclared in M2; first D new) 15.9b F2: final_repo now calls fixtures.final_inputs.write_final_inputs before write_fixture_lock (fit JSON paths, inputs, checksum manifests, bin/r4_fire.sh) and _run defaults fake guard/purity runners; fails on the old fixture under F2 (probe m2/probe_old_tests_new_code.txt); code of the test unchanged, still passes
- tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te3_kriging_failed_is_a_note_not_an_error — (redeclared in M2; first E new) 15.9b F2: final_repo now calls fixtures.final_inputs.write_final_inputs before write_fixture_lock (fit JSON paths, inputs, checksum manifests, bin/r4_fire.sh) and _run defaults fake guard/purity runners; fails on the old fixture under F2 (probe m2/probe_old_tests_new_code.txt); code of the test unchanged, still passes
- tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te5_final_guards_each_fit_arm_before_its_first_rscript — (redeclared in M2; first E new) 15.9b F2: the ONE declared expectation change: guarded_repo is final_repo (helper scores every fixture fit); scored arms / len(rs) / guard header derived from the fixture inventory (CROSS_PURITY fit arms, minus early exits and the D-24 HLA fits); guard-before-first-Rscript assertion kept
- tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te6_guard_failure_is_exit_3_nothing_written — (redeclared in M2; first E new) 15.9b F2: guarded_repo drops its own panel / JSON rewriting and the COPY_FILES monkeypatch (the helper covers them; empty-byte panels would fail the re-hash); fails on the old fixture under F2 (probe); code of the test unchanged, still passes
- tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te6_draft_runs_no_guard_and_says_so — (redeclared in M2; first E new) 15.9b F2: guarded_repo now final_repo + helper (as te6 guard failure); code of the test unchanged, still passes
- tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te1_one_row_per_fit_of_the_committed_inventory — (redeclared in N; first E new) 15.9b F4: KCOLS gains kriging_error (before note), matching estimands.KRIGING_COLS; fails with the old KCOLS under F4; still passes
- tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te1_draft_table_keeps_every_inventory_fit_and_is_last — (redeclared in N; first E new) 15.9b F4: KCOLS gains kriging_error (before note); the TABLE_NOTES line stays within the first 4 header lines (n_kriging_failed follows it); still passes
- tests.ta_r4.test_kriging_all_fits_and_aggregation_guard::test_te3_kriging_failed_is_a_note_not_an_error — (redeclared in N; first E new) 15.9b F4: its kriging_failed fixtures (_table doc and _set_d3 of the FINAL fit) add kriging_error="kriging_rss failed" (without it the fit is no_kriging_error, refused at FINAL); note kriging_failed and FINAL _run == 0 unchanged; still passes. Also in redeclared_M2 (F2)
- tests.ta_r4.test_prelock_disclosure_15_9::test_draft_15_9_disclosures_match_code_and_manifests — (redeclared in P; first H new) 15.9b F5 (Q-159REVWORD): R9_RE pinned the approved Q-159WORD R9 passage, which F5 replaces; the regex now pins the approved F5 passage (two more none reasons, four n_none_* columns, QTL coloc_abf_error none_status); the dry-run expected_spec_updates.txt set; fails on the inserted DRAFT without the update; still passes

## New test ids

94 ids (junit form, from `data/r4/tmp/w3f/q159/fo/ledger_{M,M2,N,N2,P,Q2}.tsv`, kind `new`: M 16, M2 15, N 7, N2 32, P 2,
Q2 22):

- `tests.ta_r4.test_job_guard_env_lock::test_tf3a_library_sha256_must_equal_the_lock_row`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3b_identical_set_and_channel_only_difference_pass`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3b_package_set_must_equal_the_lock[build]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3b_package_set_must_equal_the_lock[extra]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3b_package_set_must_equal_the_lock[md5]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3b_package_set_must_equal_the_lock[missing]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3b_package_set_must_equal_the_lock[version]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3c_main_missing_lock_returns_1_with_the_name`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3c_two_corename_rows_keep_the_corename_message`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3c_unreadable_lock_is_named[duplicate_package_name]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3c_unreadable_lock_is_named[missing]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3c_unreadable_lock_is_named[no_libopenblas_row]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3c_unreadable_lock_is_named[no_package_rows]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3c_unreadable_lock_is_named[two_libopenblas_rows]`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3d_record_has_the_sha256_and_package_count`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3e_real_job_env_passes_the_real_lock_and_one_changed_md5_refuses_it`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2a_final_refuses_a_missing_comparison_panel_draft_notes_it[n_cs_0]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2a_final_refuses_a_missing_comparison_panel_draft_notes_it[n_cs_ge_1]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2b_a3_1kg_fit_at_the_hla_region_without_its_panel_is_refused`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2b_hla_fit_without_comparator_panel_passes_with_its_note`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2c_a_changed_input_is_refused_before_any_guard_or_rscript[catalog]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2c_a_changed_input_is_refused_before_any_guard_or_rscript[fit_panel]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2c_a_changed_input_is_refused_before_any_guard_or_rscript[panel]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2c_a_changed_input_is_refused_before_any_guard_or_rscript[sumstats]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2c_an_unlisted_input_is_refused[catalog]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2c_an_unlisted_input_is_refused[fit_panel]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2c_an_unlisted_input_is_refused[panel]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2c_an_unlisted_input_is_refused[sumstats]`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2d_verified_set_equals_the_purity_runner_inputs`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2e_direct_cross_purity_keeps_the_panel_missing_note`
- `tests.ta_r4.test_final_cross_purity_inputs::test_tf2f_empty_plan_verifies_nothing_and_reaches_build_tables`
- `tests.ta_r4.test_kriging_error_retained::test_tf4a_kriging_error_message_is_kept`
- `tests.ta_r4.test_kriging_error_retained::test_tf4a_result_without_conditional_dist_is_named`
- `tests.ta_r4.test_kriging_error_retained::test_tf4a_success_writes_a_null_kriging_error`
- `tests.ta_r4.test_kriging_error_retained::test_tf4a_flag_absent_writes_no_kriging_error`
- `tests.ta_r4.test_kriging_error_retained::test_tf4b_kriging_error_shown_and_failures_counted`
- `tests.ta_r4.test_kriging_error_retained::test_tf4c_final_shows_the_kriging_error_and_counts_it`
- `tests.ta_r4.test_kriging_error_retained::test_tf4c_final_refuses_a_kriging_failed_fit_without_the_field`
- `tests.ta_r4.test_abf_failure_none::test_tf5a_core_a1_matched_no_shared_key_is_none`
- `tests.ta_r4.test_abf_failure_none::test_tf5b_core_zero_cs_fallback_no_shared_key_is_none`
- `tests.ta_r4.test_abf_failure_none::test_tf5d_core_coloc_abf_error_is_none[err_a1-None]`
- `tests.ta_r4.test_abf_failure_none::test_tf5d_core_coloc_abf_error_is_none[err_fb-n_cs_b==0]`
- `tests.ta_r4.test_abf_failure_none::test_tf5d_core_success_is_unchanged`
- `tests.ta_r4.test_abf_failure_none::test_tf5a_main_a1_matched_disjoint_fits_is_none`
- `tests.ta_r4.test_abf_failure_none::test_tf5b_main_zero_cs_fallback_disjoint_fits_is_none`
- `tests.ta_r4.test_abf_failure_none::test_tf5c_a1_allvars_no_matched_variant_is_none_with_counts`
- `tests.ta_r4.test_abf_failure_none::test_tf5d_a1_allvars_coloc_abf_error_is_none`
- `tests.ta_r4.test_abf_failure_none::test_tf5d_main_coloc_abf_error_is_none[A1_matched-row0-None]`
- `tests.ta_r4.test_abf_failure_none::test_tf5d_main_coloc_abf_error_is_none[susie-row1-n_cs_b==0]`
- `tests.ta_r4.test_abf_failure_none::test_tf5e_flag_rejects_values_other_than_true_false`
- `tests.ta_r4.test_abf_failure_none::test_tf5e_coloc_abf_error_is_none_only_under_the_flag`
- `tests.ta_r4.test_abf_failure_none::test_tf5e_failed_bridge_stops_with_or_without_the_flag`
- `tests.ta_r4.test_abf_failure_none::test_tf5f_simulation_output_bytes_unchanged`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5g_flag_passed_for_qtl_a3_and_a2_only`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5g_legacy_argv_equals_the_start_commits`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5h_coloc_abf_error_fallback_is_a_recorded_none_row[QTL_A3]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5h_coloc_abf_error_fallback_is_a_recorded_none_row[QTL_A2]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5h_other_fallback_outcomes_stay_hard_failures[set_mismatch]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5h_other_fallback_outcomes_stay_hard_failures[priors_mismatch]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5h_other_fallback_outcomes_stay_hard_failures[other_reason]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5h_other_fallback_outcomes_stay_hard_failures[nonzero_exit]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5i_legacy_docs_byte_identical_to_the_start_runner[success]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5i_legacy_docs_byte_identical_to_the_start_runner[no_cs_fallback]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5i_legacy_docs_byte_identical_to_the_start_runner[below_floor]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5i_legacy_docs_byte_identical_to_the_start_runner[fallback_failure]`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5j_none_reasons_hold_what_the_producer_emits`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5j_drop_table_counts_the_new_none_rows`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5j_drop_table_has_the_new_columns_when_no_row_has_them`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5j_negative_control_rates_exclude_them_from_every_share`
- `tests.ta_r4.test_abf_failure_none_consumers::test_tf5k_final_accepts_the_new_none_rows`
- `tests.ta_r4.test_prelock_disclosure_15_9b::test_draft_15_9b_disclosures_match_code`
- `tests.ta_r4.test_job_guard_env_lock::test_tf3f_env_lock_is_a_locked_path_and_a_post_lock_edit_is_drift`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2a_rerun_failed_row_exits_nonzero_and_drops_the_stale_json[fallback_failed-QTL_A3]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2a_rerun_failed_row_exits_nonzero_and_drops_the_stale_json[fallback_failed-QTL_A2]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2a_rerun_failed_row_exits_nonzero_and_drops_the_stale_json[none_other_reason-QTL_A3]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2a_rerun_failed_row_exits_nonzero_and_drops_the_stale_json[none_other_reason-QTL_A2]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2a_rerun_failed_row_exits_nonzero_and_drops_the_stale_json[set_mismatch-QTL_A3]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2a_rerun_failed_row_exits_nonzero_and_drops_the_stale_json[set_mismatch-QTL_A2]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2a_rerun_failed_row_exits_nonzero_and_drops_the_stale_json[priors_mismatch-QTL_A3]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2a_rerun_failed_row_exits_nonzero_and_drops_the_stale_json[priors_mismatch-QTL_A2]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2a_main_exits_nonzero_on_a_failed_row_even_when_coverage_passes`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2b_first_run_failed_row_exits_nonzero[fallback_failed]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2b_first_run_failed_row_exits_nonzero[none_other_reason]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2b_first_run_failed_row_exits_nonzero[set_mismatch]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2b_first_run_failed_row_exits_nonzero[priors_mismatch]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2c_all_rows_succeed_rc0_and_bytes_equal_the_pre_q2_runner[coloc_susie_and_fallback-QTL_A3]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2c_all_rows_succeed_rc0_and_bytes_equal_the_pre_q2_runner[coloc_susie_and_fallback-QTL_A2]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2c_all_rows_succeed_rc0_and_bytes_equal_the_pre_q2_runner[coloc_abf_error_none-QTL_A3]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2c_all_rows_succeed_rc0_and_bytes_equal_the_pre_q2_runner[coloc_abf_error_none-QTL_A2]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2d_legacy_docs_byte_identical_to_the_start_runner[success]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2d_legacy_docs_byte_identical_to_the_start_runner[no_cs_fallback]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2d_legacy_docs_byte_identical_to_the_start_runner[below_floor]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2d_legacy_docs_byte_identical_to_the_start_runner[fallback_failure]`
- `tests.ta_r4.test_qtl_failed_row_exit::test_tq2d_legacy_group_main_byte_identical_to_the_pre_q2_runner`

## PINS red window

Range N: PINS was red from fdb5e863 (run_susie_rss.R F4 change) until eb0e58c9 (R_CODE_REF 54fc98c -> fdb5e863). The
red set (`data/r4/tmp/w3f/q159/fo/pins_red_N.xml`, 39 tests, 2 failures) is exactly the 2 R_CODE_REF ids:
tests.m3.test_source_freeze_pins::test_run_susie_rss_whole_file_code_is_frozen and
tests.m3.test_source_freeze_pins::test_the_k3_comment_fix_did_not_move_the_code_pin. PINS was 39/0 after the re-pin,
and the NC (old ref) turned 2 ids red. PINS is 39/0 at the Range K commit.

## Diff scope

`data/r4/tmp/w3f/q159/fo/diff_scope_15_9b.txt` (script `fo/j/diff_scope_15_9b.py`), start 22983f37 -> head b7488ec3:
30 paths changed. Each is in the plan's files_modified (27), a ledger / redeclared test file (1:
tests/ta_r4/test_qtl_failed_row_exit.py) or a declared record (2: the Carter follow-ups decision record and
REVIEW-2). 0 paths fall outside. run_qtl_coloc.R and src/snakemake/rules are byte-identical. SCOPE OK. Range K adds
records only: DECISIONS.md, HANDOFF.json, STATE.md, the W4a plan, PLAN-INDEX, LOG and the two SUMMARYs.

## Scratch scripts by sha256

Under `data/r4/tmp/w3f/q159/fo` (depth 2; nc_bak, old_tree and repro work trees excluded), plus Range K's own scripts:

| Script | sha256 |
|---|---|
| `data/r4/tmp/w3f/q159/fo/bank_15_9b.py` | `8e91c0605ea406472e77001221763a003e79bbe9d374625543ddf68c704a789c` |
| `data/r4/tmp/w3f/q159/fo/bank_15_9b_r2.py` | `ce60b67f668783b1029306f10d91ca916e6c984c00379b75fe7ed30db94a41bc` |
| `data/r4/tmp/w3f/q159/fo/build_prompt_15_9b.py` | `cde2e007bf0f1bd03b78c383d6d1dbdcb5caa4503f9cf8866bad3561691fdc50` |
| `data/r4/tmp/w3f/q159/fo/build_prompt_15_9b_r2.py` | `5897b03308e0e58b5bdf166ad07a61e8af2ead2691ec2693100d401e257a6cab` |
| `data/r4/tmp/w3f/q159/fo/check_M2.py` | `6052695dd7e122b522cb2dda222dccf827d0a3e68baed9ddd469ef11b2ddbba2` |
| `data/r4/tmp/w3f/q159/fo/check_M.py` | `6a0ce83e20a2176581947b09fb4afa01baa97c94904d2a107d8a8b946175468b` |
| `data/r4/tmp/w3f/q159/fo/check_N2.py` | `09b3af0273f58adffa7331b9b76e7345c22851cc30a193e0553d430996e0b178` |
| `data/r4/tmp/w3f/q159/fo/check_N.py` | `16b68d1b779ffc761ae333573aca6f5fdedfcd82d54c3de707e273b5790b9f15` |
| `data/r4/tmp/w3f/q159/fo/check_P.py` | `92c0079f93b451c102f7cbff3a4637ac8350cb09eea81e51883b19edd76d694f` |
| `data/r4/tmp/w3f/q159/fo/check_Q2.py` | `12b64365249478432286cff8fc0a8e13f81e582b78d50808c07f61fbd946b003` |
| `data/r4/tmp/w3f/q159/fo/draft_fix_15_9b_Q.py` | `c35dbf4218dff472dfec47ef89dbd433bf08648dd8238c5e37e5351ffa3a266b` |
| `data/r4/tmp/w3f/q159/fo/dry_15_9b.sh` | `f01875cd2783a0ee9493926ddb121c4d557d21cecbd13f40b3f60d3d05ff8d4e` |
| `data/r4/tmp/w3f/q159/fo/dry_insert_15_9b.py` | `5863e3fa72da391d53be54ea537230423c6df0c92232c872633979fd8c45f3a0` |
| `data/r4/tmp/w3f/q159/fo/gate_159b.sh` | `c0c5198a236c1aa7fecbb8ed1a603d863c94e5009883d28845fbd5fe51c7af12` |
| `data/r4/tmp/w3f/q159/fo/insert_15_9b.py` | `26da803e96427aec361a6bfe730ae94c4ff739df54615e9bcae50b2f6b103a0f` |
| `data/r4/tmp/w3f/q159/fo/j/build_ledger_15_9.py` | `eeb2bd0a9761f99d453a8e32e6d16b44aa13507924509a2d959573760f8cbf2e` |
| `data/r4/tmp/w3f/q159/fo/j/diff_scope_15_9b.py` | `c3ee269edb2fbc518dbf1a4b9c168d5c8a2f27a77ad6b556044c6b08998949a4` |
| `data/r4/tmp/w3f/q159/fo/m2/nc_M2.py` | `08dec5d4784e9b1b87ff62b8e6ca09c65bfbfeb2a094b5b140096654d6af76a9` |
| `data/r4/tmp/w3f/q159/fo/m2/run_m2_suites.sh` | `cff1bc5fa10d6bf275502dff43e2830dee6b1b653982c9ae4e9f6a191cd7df66` |
| `data/r4/tmp/w3f/q159/fo/m/nc_M.py` | `e9bc85359823c8a55839e4ed1a65ab55547cd949cc9ce16fb126ae3b638f7dac` |
| `data/r4/tmp/w3f/q159/fo/m_prepaste_15_9b.py` | `d33f15ea3d3d25391ee0f62a47ead5c00364d0c836337fe219d3c6f1dc1b7f48` |
| `data/r4/tmp/w3f/q159/fo/m/run_m_heavy.sh` | `ad27b202fda98d94abd5bd1e5164c4f4c0913ee8b00257118d1be4887ddacb9b` |
| `data/r4/tmp/w3f/q159/fo/m/run_m_quick.sh` | `9d91eceaa146fe7e0a68fa5b85b8c36625dbd15f227571dd01d11c268b3ce85a` |
| `data/r4/tmp/w3f/q159/fo/n2/junit_list.py` | `219f245d56687493116f0029559ba71cf33fb5b58797ecd7ad15ae5632bea7e2` |
| `data/r4/tmp/w3f/q159/fo/n2/make_nc6.py` | `5b3ce535f835ad39bab483edc7b00bea73a0d0db8107833ca1fdbe7d7d9a3c3e` |
| `data/r4/tmp/w3f/q159/fo/n2/nc_7.py` | `abb7b7d3724129581d5cc890d16e22e8549509f22eb40ab4c2e314ac311b6478` |
| `data/r4/tmp/w3f/q159/fo/n2/qtl_none_probe.py` | `1bb706a9a03fd87d32cdb7993dade6e02165f94a956f90b6597051087d44b88e` |
| `data/r4/tmp/w3f/q159/fo/n2/run_nc6.sh` | `0c19572387c129fcb0199df5861aed84dc386db846dda63a81eab7480a6c12fb` |
| `data/r4/tmp/w3f/q159/fo/n2/run_pytest.sh` | `63f72cfdf1fc695dc43e6c182b6d674b2655a79f94c00c090acc79668fdd3f5d` |
| `data/r4/tmp/w3f/q159/fo/n2/verify_6.sh` | `e16e6dfaa7c9f4fb29ded412acf4d8380e7d3cf97764e87b8d741a71103a5320` |
| `data/r4/tmp/w3f/q159/fo/n2/verify_7.sh` | `5f2e19e1bbe5b20249324a48e3090961d8590dd97f5ba0be3fdd2bbb50373e2a` |
| `data/r4/tmp/w3f/q159/fo/nc_10.sh` | `e102feea53e84a5cb8c7ef2ff44e9beb39b0fd0cd1d5db3cb6003ad9667a8af7` |
| `data/r4/tmp/w3f/q159/fo/n/nc_N.py` | `e50c4290dce9a29e262f4d8b5e91aa64cdd325a4c71550617dc807b6d018dda5` |
| `data/r4/tmp/w3f/q159/fo/n/run_n_suites.sh` | `43c821508ab56265c287000e670e1443108e8698628b0c2d9d4225719271adfe` |
| `data/r4/tmp/w3f/q159/fo/n/run_pins_red.sh` | `268aee8ea3d362adc5a494adc559eb4428e72e4a2866c3588568d0baf176da89` |
| `data/r4/tmp/w3f/q159/fo/n/run_red_heavy.sh` | `79d82552e0968c321060e2aae16ac4ddf856bca970f61bd1b420c1369be655af` |
| `data/r4/tmp/w3f/q159/fo/n/run_repro.sh` | `f96afac7d5fcae344c0e4631606b6418a858bf372dea9a2419a316a3acc004f7` |
| `data/r4/tmp/w3f/q159/fo/n/run_task4.sh` | `0351164d7bf91852e63e99ceb72fba887f7bf37c25484d5badbba7eda48cc0a1` |
| `data/r4/tmp/w3f/q159/fo/passages_15_9b_check.py` | `bf87987100a7775ee3867fa0aa23cfda405fb81b5591cbe859bff1b2f4dc2d2c` |
| `data/r4/tmp/w3f/q159/fo/plan_index_K.py` | `2ca1cab5aa30f6325d1d6c54d94391a519d9e80de5f04c0c880b215792a3b2ba` |
| `data/r4/tmp/w3f/q159/fo/p/run_p_suites.sh` | `b3cc001170a1e8221696d679a989db838ad90b89dd1cab7a732d9c13e65c1df0` |
| `data/r4/tmp/w3f/q159/fo/q2/run_q2_heavy.sh` | `02ed3643f811721e8449852a2b9c2c21f29a0a01b286b35900b316b12cd55f54` |
| `data/r4/tmp/w3f/q159/fo/q2/run_q2_quick.sh` | `0d2c97f0f8f882a7251c6dd1b14a5268f916051e14b99d188ad1f0d4b1242252` |
| `data/r4/tmp/w3f/q159/fo/repro_15_9b.py` | `488881a212e01d30b76db15a781b92a449ab4f28f385f514c9f9083b90603ef9` |
| `data/r4/tmp/w3f/q159/fo/repro_15_9b.sh` | `f96afac7d5fcae344c0e4631606b6418a858bf372dea9a2419a316a3acc004f7` |
| `data/r4/tmp/w3f/q159/fo/repro_cmp_15_9b.R` | `74f4499a839506d9473c38be2aa113502822d961e453bf485f8e804fc7c82a73` |
| `data/r4/tmp/w3f/q159/fo/revq_F1_main_repro_r2.py` | `07329a0083c471d3b15eb39c85bfb551f27fa9a0e091a4794f1bd1effde8c777` |
| `data/r4/tmp/w3f/q159/fo/scripts/citations.py` | `66ff5ceb1142c6d72290ff67ae3838fe1d2193fba297af522a75d4d92c060f88` |
| `data/r4/tmp/w3f/q159/fo/scripts/draft_sites.py` | `f145780679e4f01e5ff7982850c2dc225aa5e9ab68d505c38c77aff76c499435` |
| `data/r4/tmp/w3f/q159/fo/scripts/env_lock_measure.py` | `7ded6f028905cee4ace287bb9808efd0fa0784279fe58ae2ac53d81f0ac3c057` |
| `data/r4/tmp/w3f/q159/fo/scripts/fixture_sites.py` | `456fe5c7dcac5f88e53e1564ca1504c2f6f1a9f755ae317c3d01402be1c1ddf2` |
| `data/r4/tmp/w3f/q159/fo/scripts/inv_panels_inputs.py` | `a1e77553f7c50bfbabcefbf3ccf6e7bb45688cb8c97f32477f1e60fea2a2a681` |
| `data/r4/tmp/w3f/q159/fo/scripts/none_sites.py` | `adafddd76956df6c36502ebaae8f68fba206fe8cd049383200363dbf4cd556f4` |
| `data/r4/tmp/w3f/q159/fo/show_15_9b.py` | `59b75ee61ab187ebc7c6db15d860523e63b10b20599c51e27a79f794f30aae85` |
| `data/r4/tmp/w3f/q159/fo/targeted_N2.sh` | `0b2700b29abe1cd692621e45acfaf6c52823ca606dfe860b5c5785dd26e9ddbc` |
| `data/r4/tmp/w3f/q159/fo/word_15_9b.py` | `11a643b4057ca6dccf9b8e91998cd7736ce0e58fda54453cdcb4f19e742eb07c` |
| `data/r4/tmp/w3f/q159/fo/word_15_9b_round2/show_15_9b.py` | `c4f4e578632bfe9a77f8e99cccea8a93dbfaf63d7b1200e48e6dd453eecea923` |
| `data/r4/tmp/w3f/q159/fo/word_15_9b_round2/word_15_9b.py` | `b396336a3cd0331befb8d063c4819308b489a7581e745b30c8468b605cd9ce92` |
| `data/r4/tmp/w3f/q159/fo/word_15_9b_round3/dry_15_9b.sh` | `f01875cd2783a0ee9493926ddb121c4d557d21cecbd13f40b3f60d3d05ff8d4e` |
| `data/r4/tmp/w3f/q159/fo/word_15_9b_round3/dry_insert_15_9b.py` | `7aa7e8ddc79d1055db6b12708de821fe8efdc36de6a4cf9bbf67b26581974536` |
| `data/r4/tmp/w3f/q159/fo/word_15_9b_round3/show_15_9b.py` | `7fa2cd821d9c0f6b1effecdf66e1d9a81c3e781b2ba9c965b45435e45f55139e` |
| `data/r4/tmp/w3f/q159/fo/word_15_9b_round3/word_15_9b.py` | `cc4c2b8579b4c6015f0406b7b0e96a6173568e68d8ee977ed6d7711f5594be29` |
| `data/r4/tmp/w3f/q159/fo/word_15_9b_round4/word_15_9b.py` | `b9b4dc5538db16d163cfe7965b3e9b4f3a67790ffe2cb13f663223d1290c9cd5` |
| `data/r4/tmp/w3f/q159/handoff_15_9.py` | `e12c20e4af82d32974b9661355990574c851f6ef808b079a4afc61bccc1590aa` |
| `data/r4/tmp/w3f/q159/check_15_9.py` | `799d9fe00bc3eae7f0747f08efcc1ff0681d7d1e6b01a3cdd5409a0333ff110d` |
| `data/r4/tmp/w3f/q159/close.sh` | `1e1bb2e6448416f62cc45cb77c594c3fa8abe79b6eefadff60eb22da19806220` |

## Deviations from Plan

1. **Wording rounds under Carter's delegation; Carter's own approval.** Range O ran four wording rounds while Carter was
   away. Each round was followed by a fresh read-only audit; the records are
   `data/r4/tmp/w3f/q159/fo/word_15_9b_round{1..4}/DELEGATED_DECISION_round*.md`. The rewording choices of rounds 1-3
   (audits: REWORD, REWORD, REWORD) were Claude's, made under Carter's delegation: "I'm stepping away. Complete all that
   you can use --auto --chain choose your recommended option. Record everything. And remember rigor over speed for any
   decisions." Before the round-4 audit, the orchestrator also narrowed the (m) env-lock entry to "production jobs";
   the round-4 audit then returned APPROVE. No reply was written under the delegation. The final approval, Q-159REVWORD
   "Approve as written" (reply sha256 0204482e2376540c38429abfedde1ead019554fbb6f1da07d1566b1387de2805, c07c7dcb), was
   Carter's own, given in person. Q-159REVQ "Fix (give the instruction)" (sha256
   6e9d882e5d909e10e74fe0b461ff23a73ce1f8c00645015aa6c7e8a0bbd7b720, 113ce9b0) was also answered by Carter in person.
2. **Ranges Q2, Qr2 and J added to ranges_done (the plan lists L through Q).** Carter answered Q-159REVQ "Fix", so the
   plan's resume path ran a new range (Q2) and a second review (Qr2) before J. HANDOFF ranges_done gains I2 L M M2 N N2 O
   P Q Q2 Qr2 J (plus H and I, which the parent's records had not added).
3. **Range J amendments** (orchestrator; `data/r4/tmp/w3f/q159/fo/deviations_J_15_9b.md`):
   - A. Precondition: the Q-159REVQ `Fix` path (Q2 + round 2 with 0 open rows) stands in for
     `skipped:no_open_rows` / `Accept as disclosed`. The gate passed for all 4 QIDs (rc 0), and its NCs gave rc 2.
   - B. The diff-scope allowed set adds ledger_Q2 test files and the declared records.
   - C. ledger_15_9.tsv was rebuilt from exactly the 13 range ledgers (247 rows: 218 new, 29 declared).
   - D1. check_15_9.py reads the TSV ledgers.
   - D2. A bare parametrized declared id expands to its 2 base instances.
   - D3. sbatch got `-J` / `-o`.
4. **W3f159b_REV_F1_qtl_failed_row_rerun written as RESOLVED.** Range Q recorded it as OPEN; it was closed by Q2 before
   any HANDOFF write. Task 13 says to add Range Q OPEN items as `W3f159b_*` keys with the Q-159REVQ label, so the key is
   added RESOLVED with its round-1 disposition row under `_PRE_15_9`. HANDOFF therefore has 16 RESOLVED keys with
   `_PRE_15_9` (the 15 required + this one).
5. **W3f159c_qtl_none_statuses added as an OPEN production_blocker.** This records Carter follow-ups item 2 (15.9c, not
   planned yet) where the resume path reads it. It is the only OPEN key.
6. **DECISIONS.md edited in Range K** (not in Task 13's file list). Carter follow-ups item 1 requires a correction note
   after the Range L DEC line "… and in no rate denominator." The note is inserted (8 lines added, 0 removed), and the
   original line is unchanged.
7. **HANDOFF headline / status / 15.9b progress key refreshed** (old values kept under `*_PRE_15_9`). Counts: top-level
   keys 164 -> 171; production_blockers 71 -> 94; all nested keys 580 -> 647; read_first 5 -> 8. Every pre-existing
   string is still present (`data/r4/tmp/w3f/q159/handoff_15_9.txt`).
8. **gsd-tools state / roadmap / requirements commands not run.** STATE.md is a hand-kept chronicle; its ★ RESUME HERE
   block is written directly, as in 15.8g. ROADMAP.md / REQUIREMENTS.md are not in Task 13's file list.

## Notes (recorded, no action in 15.9b)

- **QTL_legacy side effect of the Q2 fix (1cdb1823).** The fix is in run_qtl_group_r4.run_row / main, which every QTL arm
  uses, including QTL_legacy. For QTL_legacy as for QTL_A3 / QTL_A2:
  - a row's earlier `{odir}/{qtl_row_id}.json` is removed before that row is recomputed;
  - a row that fails (returns None) now makes the group exit 1 with `ROW FAILED n=<k>` and no done marker, including on
    a rerun into a directory that still held the row's older JSON (before the fix, such a rerun exited 0 and kept the
    stale JSON);
  - on a first run, a failed row already failed through coverage, and stderr now also carries the ROW FAILED line.

  The bytes of the row JSONs and the group output that QTL_legacy writes are unchanged (T-Q2d: docs and group main
  byte-identical to the start / pre-Q2 runner). DEC-2026-12-04-ta-r4-w3f-15-9b-qtl-failed-row-exit states: "a stale
  JSON of a row that now fails is removed for every arm, which is the fix". The plan truth "QTL_legacy byte-identical"
  (T-F5i) holds for output bytes; it does not hold for rerun exit behaviour.
- **`no_kriging_error`** (Carter follow-ups item 3: SUMMARY note only). FINAL refuses a fit whose kriging keys are null
  and which has no `kriging_error` field (note `no_kriging_error`, in KRIGING_REFUSED). Only fits made by run_susie_rss.R
  before the field existed (pre-fdb5e863) have that shape, and no production fit exists yet, so no fit is affected.
- **E4 `none` rows** (Carter follow-ups item 1: confirmed, no code change). The `none` rows of a fine-mapped arm remain
  pair rows of the E4 no-credible-set rates in (e), as F5 states. The DEC correction note records that the Q-159REVINT
  Q2 phrasing was imprecise.
- **Optional wording nits** (PENDING_Q-159REVWORD_for_Carter.md item 4; not acted on, Carter approved as written):
  - (g) could mention `none` simulation replicates;
  - F5's n_none_* list is a subset of the drop-table columns;
  - the env lock also governs FINAL's cross-purity Rscript, which the (m) wording does not name.

## OPEN for Carter

- **15.9c (next; Carter follow-ups item 2; HANDOFF W3f159c_qtl_none_statuses).** QTL rows with status qtl_susie_failed,
  qtl_dataset_invalid and too_few_snps are kept as method `none` and are not disclosed; this predates 15.9b. Plan 15.9c
  after this commit to:
  1. measure each status's frequency without running any fit;
  2. ask Carter one question: does qtl_susie_failed stay `none`, or does it fail the job (cf. Q-159REVINT Q3 "Data
     outcomes only")?
  3. disclose the outcome in (l).

  Then comes the W4a-T3 lock presentation.

## Known Stubs

None.
