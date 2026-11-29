# ta-r4-W3f-eaf-qc-rule-implement (15.8f4): SUMMARY (Task 2 section; completed by Task 3)

## Declared spec updates

- test_sumstats_orient_consumers::test_production_arms_read_only_oriented_sumstats (8a): expected paths are the filtered copies (paths.eafqc_sumstats_path; `.r4_eafqc.`), production reads them after the switch.
- test_sumstats_orient_draft::test_eligibility_manifest_records_the_oriented_sumstats (8a): oriented-input table compared through paths.pre_qc_sumstats_path (w3f_fit_eligibility.tsv records the oriented inputs).
- test_measure_fit_eligibility::test_argv_reads_the_corrected_asthma_lift line 50 (8c): `--sumstats` literal = data/r4/sumstats/asthma.EUR.r4_eafqc.tsv.bgz; line 52 rep["out"] unchanged.
- test_measure_fit_eligibility::test_pinned_inputs_come_from_the_committed_manifests lines 140-141 (8c): sumstats_path literal = the filtered copy, sha256 prefix dbd48b51 (its pin).
- test_eaf_qc_candidates::test_eaf_qc_candidate_rules_trait_agnostic_and_hygiene (8b, decision (b)): G grep allow-set = {eaf_qc_candidates.py, eaf_qc_apply.py, config/ta_r4/eaf_qc_rule.yaml}; the yaml names the removed manifest file, not the module.
- test_sumstats_orient::test_oriented_pins_match_disk_and_track_b_is_unchanged (ruling 1, undeclared in the PLAN): oriented-pin comparison selects rows by file name *.r4_oriented.tsv.bgz(.tbi), not position; the r4_eafqc rows (== qc_outputs + .tbi) are checked for presence and sha256; Track B prefix check unchanged.
- test_sumstats_orient_consumers::test_data_sources_record_the_oriented_copies (ruling 2, undeclared in the PLAN): expected path = paths.pre_qc_sumstats_path(...), data_sources.yaml r4_oriented still records the oriented copies.

## Task 3 (2026-11-29)

- Eligibility on the filtered inputs: manifests/w3f_fit_eligibility_eafqc.tsv (Slurm 2139972), 815 rows, 83 measured;
  identities (a)-(e) hold 83/83; no eligibility change (13 not eligible before and after).
- Min-LD: manifests/eaf_qc_ld_bounds.tsv (Slurm 2140000), 119 keys before / after; 0 crossings under
  DEC-2026-11-28-ta-r4-eafqc-minld-before-rule-corrected.
- Untouched proof PASS (DEC-2026-11-28-ta-r4-eafqc-untouched-scope-corrected admits the PLAN and .continue-here.md).
- Disclosure passages drafted by script (data/r4/tmp/w3f/q158/disc_*_15_8f4.txt); DRAFT not edited (dry run restored).
- QUICK 918 P / 2 S / 0 F; PINS 39 P / 0 F; heavy 4, A, D, F green (Slurm 2141102).
- OPEN for Carter: W3f158f4_kriging_all_fits_reporting (by-allele-key part touches frozen run_susie_rss.R).
- Commits: 07bd774d, 84f46bb8, 59397404, f1c014c6, dcb4c473, plus the Task 3 records commit. NOT PUSHED.
- Ends at the Q-158DISC STOP (question: data/r4/tmp/w3f/q158/disc_question_15_8f4.txt).

## New test ids

- tests.ta_r4.test_eaf_qc_apply::test_rule_parameter_equals_the_gated_replies
- tests.ta_r4.test_eaf_qc_apply::test_apply_deletes_exactly_the_flagged_lines
- tests.ta_r4.test_eaf_qc_apply::test_apply_refuses_bad_paths_headers_and_rules
- tests.ta_r4.test_eaf_qc_apply::test_qc_inputs_equal_the_measured_removals
- tests.ta_r4.test_eaf_qc_apply::test_production_reads_the_filtered_copies_and_diagnostics_the_oriented
- tests.ta_r4.test_eaf_qc_apply::test_filtered_eligibility_equals_the_reconstruction

## Expected 15.8g spec updates

- tests.ta_r4.test_sumstats_orient_draft::test_draft_inputs_list_the_oriented_sha256
- tests.ta_r4.test_sumstats_orient_draft::test_draft_eligibility_counts_match_the_manifest
