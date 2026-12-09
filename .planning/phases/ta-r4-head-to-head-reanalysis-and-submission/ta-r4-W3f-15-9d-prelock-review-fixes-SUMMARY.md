---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.9d
subsystem: ta-r4 W3f 15.9d pre-lock review fixes (W4a pre-lock whole-extract review F1–F3, D1–D6; Carter "Review first", "Fix F1–F3 in code")
tags: [pre-lock, susie, l-saturation, ld-panel-bytes, result-provenance, osf-amendment, full-suite]
requires: [15.9c Range F (636e7e34), W4a pre-lock review (f39c4452), decision record 8d3270b6]
provides: [F1 measurement on saved fits (no fit; manifests/l_saturation_matrix_measurement.tsv), F1 sweep / L saturation on the retained fit's matrix (run_susie_rss.R), F2 LD-panel byte verification in QTL, simulation and coloc jobs, F3 done records and FINAL provenance binding, DRAFT passages D1–D4, D6, F1–F3 (Q-159DWORD), test W4, 15.9d FULL reconciled, HANDOFF review block resolved]
affects: [W4a-T3, the later F1 pre-lock re-run plan (W3f159d_F1_prelock_rerun)]
key-files:
  created:
    - src/python/prelock_tools/measure_l_saturation_matrix.py
    - src/snakemake/scripts/prelock_tools/l_saturation_matrix.R
    - tests/ta_r4/fixtures/cs_matrix.py
    - tests/ta_r4/test_measure_l_saturation_matrix.py
    - tests/ta_r4/test_cs_matrix_retained_fit.py
    - tests/ta_r4/test_panel_bytes_verified.py
    - tests/ta_r4/test_job_guard_done_record.py
    - tests/ta_r4/test_result_provenance_final.py
    - tests/ta_r4/test_prelock_disclosure_15_9d.py
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/l_saturation_matrix_measurement.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DF1-reply-2026-12-06.txt
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DMEM-reply-2026-12-07.txt
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DWORD-reply-2026-12-08.txt
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DD5-reply-2026-12-08.txt
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-prelock-review-fixes-PLAN.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-prelock-review-fixes-SUMMARY.md
  modified:
    - src/legacy/region_analysis/scripts/run_susie_rss.R
    - src/python/ta_r4/commands.py
    - src/python/ta_r4/job_guard.py
    - src/python/ta_r4/run_aggregation.py
    - src/python/ta_r4/run_qtl_group_r4.py
    - src/snakemake/rules/ta_r4_coloc.smk
    - src/snakemake/rules/ta_r4_finemap.smk
    - src/snakemake/rules/ta_r4_qtl.smk
    - src/snakemake/rules/ta_r4_sim.smk
    - src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R
    - tests/m3/test_source_freeze_pins.py
    - tests/ta_r4/fixtures/final_inputs.py
    - tests/ta_r4/fixtures/qtl_group_fixture.py
    - tests/ta_r4/test_cs_cross_purity_resolution.py
    - tests/ta_r4/test_expected_fit_inventory.py
    - tests/ta_r4/test_final_cross_purity_inputs.py
    - tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py
    - tests/ta_r4/test_kriging_error_retained.py
    - tests/ta_r4/test_run_aggregation.py
    - tests/ta_r4/test_simulation_harness.py
    - tests/ta_r4/test_snakemake_toy_e2e.py
    - tests/ta_r4/test_verify_inputs.py
    - .planning/amendments/osf-amendment-r4-DRAFT.md
    - .planning/DECISIONS.md
    - .planning/HANDOFF.json
    - .planning/STATE.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
decisions:
  - DEC-2026-12-06-ta-r4-w3f-15-9d-q159df1-rerun-later
  - DEC-2026-12-07-ta-r4-w3f-15-9d-q159dmem-accept-memory
  - DEC-2026-12-08-ta-r4-draft-15-9d-wording
metrics:
  completed: 2026-12-09
  ranges: A, B (B2, B3, B4), C (C5, C6), D (D7, D7b), E (E8, E9), F (F10, F11, F12 STOP), F2 (Task 13), G-fix, G, H
---

# Phase ta-r4 Plan 15.9d: pre-lock review F1–F3 fixed in code, D1–D4 and D6 disclosed — Summary

The W4a pre-lock whole-extract review left 9 rows OPEN for Carter. In person he chose "Review first", then
"Fix F1–F3 in code" (decision record 8d3270b6). F1: run_susie_rss.R now computes the min_abs_corr sweep and L
saturation on the retained fit's own matrix (R, or R + εI at unit diagonal when the third ladder step's fit is kept).
The effect on existing fits was measured first, from saved fits, with no fit run. F2: QTL, simulation and production
colocalization jobs now verify LD-panel bytes against the panel manifests, and coloc checks the fit's LD receipt. F3:
each result job writes a done record carrying lock_sha / exec_sha and the sha256 of every output, and FINAL refuses
any result not tied to a successful post-lock job record. D1–D4, D6 and the three code changes are disclosed in the
DRAFT in wording Carter approved in person (Q-159DWORD "Approve as written"). D5 keeps the approved sentence (Q-159DD5).
One FULL rerun (Slurm 2471528) came back clean and was reconciled per id against full_15_9c.xml (CHECK PASS). No SuSiE
or coloc fit ran on real data. The LOCKED_PATHS changes are exactly the declared F1–F3 files. Nothing was pushed by
this plan.

## Commits

| Range | Commit | What |
|---|---|---|
| A | 5d51b33f | plan (rev 3); decision record gated (gate_159d.sh DECIDED-159D rc 0; NCs rc 2); inventories; D-28 lift for the CS matrix |
| B2 | 5941c09e | F1 measurement module outside the locked tree (prelock_tools); 38 tests |
| B3 | 0672ffc8 | manifests/l_saturation_matrix_measurement.tsv (114 in-scope fits; no fit) |
| B4 | e812cba2 | Q-159DF1 triggered by rule (31 affected, 4 not measurable CURRENT_SCRIPT fits); STOP |
| (orchestrator) | 62a27cff | Q-159DF1 reply "Re-run affected fits later" (Carter in person) |
| C5 | cdbb7624 | F1 code: sweep / L saturation on the retained fit's matrix (run_susie_rss.R); 16 tests |
| C6 | 9e07c482 | STOP: F1 raises peak memory at the variant cap above the plan's limit |
| (orchestrator) | 919b35f6 | Q-159DMEM reply "Accept the higher memory" (Carter in person) |
| C6 | e0e1e43b | DEC-2026-12-07-ta-r4-w3f-15-9d-q159dmem-accept-memory |
| C6 | 5e099949 | R_CODE_REF re-pinned to cdbb7624 (own commit) |
| C | 764abd2d | Range C records |
| D7 | a04c0763 | F2 Python: QTL, coloc and simulation jobs verify LD-panel bytes against the panel manifests; 31 tests |
| D7b | 0ebead27 | F2 R: run_coloc_pair_r4.R refuses a panel whose sha256 differs from the fit's LD receipt; 12 tests |
| D | 680da1d8 | Range D records |
| E8 | 228b8b8c | F3 writer: job guard records lock_sha / exec_sha; done record after each result job; 23 tests |
| E9 | 2abe24cd | F3 FINAL: binds every result to a successful post-lock job record matching its bytes; 14 tests + toy e2e id |
| E | 8d6660ff | toy e2e gives each arm invocation its own job id (test fixture) |
| E | 5e5821a4 | Range E records |
| F10/F11 | 74fb11a7, 3dc6f274 | wording drafted; audit rounds 1–3 (final APPROVE AS WRITTEN); show files |
| F12 | a2918469 | STOP for Carter: Q-159DWORD and Q-159DD5 |
| (orchestrator) | 12125450 | Q-159DWORD "Approve as written" and Q-159DD5 "Keep the approved sentence" (Carter in person) |
| F2 | 15396156 | replies gated; DEC-2026-12-08-ta-r4-draft-15-9d-wording |
| F2 | e0d43f03 | eight passages inserted byte for byte + 9 Pre-Paste RESOLVED rows; test W4 (24) |
| G-fix | 07052ed2 | the 4 FULL 2440289 failures: stale F2 heavy-test assumptions fixed (tests only) |
| G-fix | 48bed01b | STATE note for the G-fix |
| H | (this commit) | close records: HANDOFF, W4a depends_on, PLAN-INDEX, LOG, STATE, this SUMMARY |

Range G wrote only scratch records, so it has no commit.

## F1 measurement

- Scope: 114 in-scope fits, measured with no fit (Slurm array 2359463; post-hoc `susie_get_cs` on the saved fits; every
  fitting call stubbed, with a sentinel and quit 97; an unverified install quits 98). Inputs, the results listing and the
  pilot manifest were unchanged afterwards.
- Verdicts per script (data/r4/tmp/w3f/q159d/f1_counts.txt):
  - CURRENT_SCRIPT (src/legacy/region_analysis/scripts/run_susie_rss.R), 89 fits: affected 31, unaffected_proven 54,
    not_measurable 4 (unmapped duplicate-row names, A3_1kg pilot FTO bmi / t2d).
  - LEGACY run_susie_rss_3dd76df.R, 22 fits: affected 5, unaffected 17. LEGACY run_susie_rss_02c4404.R (R2), 3 fits:
    unaffected 3.
  - In every affected fit, only the order of the credible sets listed in min_abs_corr_sweep changes. n_CS, set sizes and
    L_saturated stay the same. No window pair was found anywhere.
- Fidelity: PASS 110, NOT_MEASURED 4.
- Kept matrices: converged_regularized 0 in scope; the third ladder step's fit is kept only in forced-ladder fixtures.
- Q-159DF1: triggered by rule (`current_affected=31 current_possibly=0 current_not_measurable=4`). Carter answered
  "Re-run affected fits later", so no fit runs in 15.9d and a later plan owns the re-run (OPEN W3f159d_F1_prelock_rerun).
  30 of the 35 are pre-lock pilot fits (manifests/prelock_pilot_fits.tsv) and 5 are repro_routeC.

## Code changes

- F1 (cdbb7624, run_susie_rss.R; D-28 lift DEC-2026-12-06-run-susie-rss-cs-matrix-unfreeze): sweep and L saturation
  use the retained fit's matrix. Tests: tests/ta_r4/test_cs_matrix_retained_fit.py (T-F1a–h, 16; RED 10 / GREEN 16; 6 R
  NCs). Repro old-vs-new PASS: 98 fixture cases JSON / RDS identical; 11 forced-ladder fixtures, of which 6 are
  byte-identical and 5 differ only in min_abs_corr_sweep / L_saturated, equal to the measurement's recompute.
- PINS-red window: cdbb7624 → 5e099949 (R_CODE_REF re-pin in its own commit; data/r4/tmp/w3f/q159d/pins_red_C.xml).
  PINS 39 passed after the re-pin; NC (old value) → 3 failed, restored byte-equal.
- Memory probe (Task 6; synthetic forced-fit3 fit, production argv, no real-data fit): MaxRSS old → new (MiB) at
  p = 16,000: 19,856 → 26,199; 15,458: 18,551 → 24,490; 15,236: 18,032 → 23,917. The plan's limit (2·8p² B) fired.
  Carter waived it for the cdbb7624 change only (Q-159DMEM "Accept the higher memory"). Baseline finding: the old script
  already peaks at 18–20 GB at the cap, above config/pipeline.yaml default_mem_mb 8,000. The later re-run plan, and any
  production fit job near the 16,000-variant cap, must request about 32 GB. config/pipeline.yaml was not changed
  (data/r4/tmp/w3f/q159d/mem_finding_for_range_H.txt).
- F2 (a04c0763, 0ebead27): run_qtl_group_r4 `panel_inputs` / `input_manifests` (`group_inputs` unchanged); run_group
  verifies group and panel inputs once before any row; coloc_verify_command adds the panel for susie / A1_matched; r4_sim
  runs gate, sim_verify_command (both panels), then the simulation; run_coloc_pair_r4.R check_fit_panel requires the
  fit's LD receipt sha256 to equal the panel's (FIT_PANEL_MISMATCH). Tests: tests/ta_r4/test_panel_bytes_verified.py
  (43; NCs nc_7.txt, nc_7b.txt). All 186 distinct production panels are listed and sha256-equal (Slurm 2359155).
- F3 (228b8b8c, 2abe24cd, 8d6660ff): `job_guard done` writes `<job>.<label>.done.json` (lock_sha, exec_sha, sha256 /
  size of each output under data/r4/results). Every result-writing rule runs it last. FINAL exit 3 on a provenance break;
  DRAFT prints the problems. Tests: tests/ta_r4/test_job_guard_done_record.py (23), tests/ta_r4/test_result_provenance_final.py
  (14), toy e2e +1 (NCs nc_8.txt, nc_8_heavy.txt, nc_9.txt; fixture NC e9_nofixture.xml).
- Range E limitation, not fixed: when several arms run under one SLURM_JOB_ID (locally or inside one sbatch), the
  later arm's guard / done records replace the earlier arm's, and FINAL then refuses the earlier arm's results. This
  fails closed. Production submits one Slurm job per rule job (`--profile cluster_slurm`), and the toy e2e gives each arm
  its own job id (8d6660ff).
- G-fix (07052ed2, tests only): the first FULL (Slurm 2440289 on e0d43f03) had 4 failures, all r4_heavy ids in
  tests/ta_r4/test_panel_bytes_verified.py and all stale test assumptions. tf2c: F3 added `{params.done}` to r4_sim
  (4 commands; the test said 3). tf2e ×3: `_pair_copy` copied a JSON written earlier into the session-shared
  w0d_pair_fits root, but the refusal itself held (rc != 0, FIT_PANEL_MISMATCH). No production change. Bisect 2469993;
  GREEN + NCs 2470115; targeted 87 P / 0 F (2470116); QUICK 1,446 P / 2 S + PINS 39 (2470117). Records:
  data/r4/tmp/w3f/q159d/gfix/ and .planning/debug/q159d-full-f2-heavy-4-failures.md (untracked).

## FULL

- First FULL: Slurm 2440289, cascadelake c020n04, HEAD e0d43f03, 160G, 05:17:34, MaxRSS 105,065,368K. QUICK 1,446 P /
  2 S; HEAVY 4 failed / 408 P / 5 S; PINS 39; FULL 4 failed / 3,302 P / 53 S (full_15_9d.xml, kept as history). The 4
  failures were the stale tests fixed by the G-fix.
- Authoritative FULL: Slurm 2471528 (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake --mem=128G`),
  c023n01, HEAD 48bed01b, COMPLETED 0:0, 04:33:26, MaxRSS 104,972,840K (~100 GiB of 128G). QUICK 1,446 P / 2 S; HEAVY
  412 P / 5 S; PINS 39 P; FULL 3,359 = 3,306 P / 53 S / 0 F (data/r4/tmp/w3f/q159d/full_15_9d_r2.xml).
- Reconcile (check_15_9d.py, default NEW now full_15_9d_r2.xml): "3200 + 159 new - 0 removed = 3359 = 3306 P / 53 S /
  0 F; got 3359 = 3306 P / 53 S / 0 F; removed 0 (renames 0); declared passed->passed 14; redeclared passed 37/37; CHECK
  PASS" (reconcile_15_9d.txt; check_G_out.txt). Checker NCs (check_G_nc_out.txt): base full_15_9c.xml as NEW; ledger copy
  with one `new` id removed; r2 copy with one W4 passed id marked failed. Each gave CHECK FAIL with rc 1, and the
  originals were sha-equal before and after (nc_G/).
- Range H PINS (login node): 39 passed / 0 failed (data/r4/tmp/w3f/q159d/h_pins.xml).

## Disclosure

- Passages (data/r4/tmp/w3f/q159d/word_15_9d/, word_15_9d.sha256 60ad10a6…1114): D1 then F1 after the (k) ladder
  sentence; D4 after the (e) E7 flipped-share sentence; D2 after the (g) scenario sentence; D3 after the (g) Reported
  sentence; D6 after the (f) sign-flip sentence; F2 after the (c) inputs sentence; F3 after the Purpose status sentence.
- Audit: codex-cli exec, read-only, brief-only. Round 1 REWORD NEEDED (3 WRONG, 10 omissions); round 2 REWORD NEEDED
  (1 WRONG, 4 omissions); round 3 APPROVE AS WRITTEN (73 claims confirmed, 0 omissions). Dispositions are in
  audit_disposition.tsv.
- Replies (Carter in person; orchestrator-written): Q-159DWORD "Approve as written" and Q-159DD5 "Keep the approved
  sentence" (12125450; gated rc 0, NCs rc 2). Q-159DAPPR was not triggered: approved_check.tsv has 21 rows and 0 are made
  untrue.
- Inserted byte for byte in e0d43f03: DRAFT 7e0d0432…968c → 940ddd13…2bbf (equal to the dry run), then 9 Pre-Paste
  RESOLVED rows → ccd8e268…8c47 (unchanged since; re-verified in Range H). passages_15_9d_check PASS; its NC FAIL.

## Declared spec updates

14, all in ledger_D (F2 fixture and pin): tests.ta_r4.test_qtl_group_runner ×7 (test_cli_absent_harmonized_file_fails_input_verification,
test_cli_exit_1_names_the_missing_row, test_deleted_output_fails_coverage, test_fixed_rows_carry_orientation_counters,
test_group_methods_reasons_and_coverage[QTL_A3], test_group_methods_reasons_and_coverage[QTL_legacy],
test_legacy_rows_record_the_pre_fix_argv), tests.ta_r4.test_simulation_harness::test_coloc_identity_harness_vs_cli,
tests.ta_r4.test_verify_inputs ×6 (test_coloc_verify_command_checks_both_sumstats, test_qtl_group_cli_exit_1_without_done,
test_qtl_group_runs_rows_when_inputs_verify, test_qtl_group_tampered_input_fails_before_any_row[catalog|harmonized|sumstats]).
All passed in the base and passed in the FULL.

## Re-declared ids

37 (data/r4/tmp/w3f/q159d/redeclared_{C,D,E}.tsv; each id's first kind equals its first ledger's): redeclared_C 6
(tests.ta_r4.test_measure_l_saturation_matrix, first in this plan's ledger_B: the scripted fixture runs run_susie_rss.R
at PRE_15_9D_REF); redeclared_D 2 (test_qtl_priors_every_path, first in q159/ledger_I2); redeclared_E 29
(test_final_cross_purity_inputs 14, test_expected_fit_inventory 4, test_kriging_all_fits_and_aggregation_guard 3,
test_kriging_error_retained 2, test_abf_failure_none_consumers, test_confirmatory_completeness,
test_cs_cross_purity_resolution, test_prelock_disclosure_15_9b, test_qtl_coverage_at_aggregation, test_run_aggregation
1 each; first in 15.9 / 15.9b ledgers). All 37 passed in the FULL.

## New test ids

159 (data/r4/tmp/w3f/q159d/ledger_15_9d.tsv, junit-form ids):
- tests.ta_r4.test_measure_l_saturation_matrix: 38 (ledger_B)
- tests.ta_r4.test_cs_matrix_retained_fit: 16 (ledger_C)
- tests.ta_r4.test_panel_bytes_verified: 43 (ledger_D)
- tests.ta_r4.test_job_guard_done_record: 23; tests.ta_r4.test_result_provenance_final: 14;
  tests.ta_r4.test_snakemake_toy_e2e::test_each_target_has_one_success_done_record_with_its_sha256: 1 (ledger_E)
- tests.ta_r4.test_prelock_disclosure_15_9d: 24 (ledger_F2, test W4)

## Diff scope

8d3270b6..48bed01b: 41 paths, every one within files_modified ∪ the ledger test files ∪ 4 explicit allowances (each
disclosed by its range): tests/ta_r4/test_verify_inputs.py (Range D), tests/ta_r4/test_simulation_harness.py (Range D),
tests/ta_r4/test_cs_cross_purity_resolution.py (Range E) and the Q-159DMEM reply (Range C). The G-fix file
tests/ta_r4/test_panel_bytes_verified.py is in files_modified, so it needed no allowance. LOCKED_PATHS changed: exactly
the 10 declared F1–F3 files (run_susie_rss.R, commands.py, job_guard.py, run_aggregation.py, run_qtl_group_r4.py,
ta_r4_{coloc,finemap,qtl,sim}.smk, run_coloc_pair_r4.R). Legacy code sha256 matches manifests/legacy_code_sha256.tsv.
config, simulate_coloc_r4.R, measure_fit_eligibility.py, estimands.py, envs and the pilot / legacy / panel manifests are
unchanged. The data/r4/results listing is unchanged since Range A, and there is no R4-LOCK.json. Result: `SCOPE OK`
(data/r4/tmp/w3f/q159d/diff_scope_15_9d.txt; the Range-F-era run is kept as diff_scope_15_9d.pre_G_finish.txt).

## Scratch scripts by sha256

All are under data/r4/tmp/w3f/q159d/ (not committable; data/r4 is a gitignored symlink). sha256 prefixes:

| script | sha256 (16) |
|---|---|
| gate_159d.sh / dec_A.py / handoff_A.py | 188c41507a1f70aa / d9ff665537164e5b / d1c0621c22160e67 |
| citations_15_9d.py / draft_sites_15_9d.py / d5_check_15_9d.py | 74dbade1bb3ee727 / 6de257cfa9a6058d / 084b575e8c805664 |
| f1_sites_15_9d.py / f1_fits_15_9d.py / f2_panels_15_9d.py / f3_fixtures_15_9d.py | 0576977bd7c77373 / a89de1ae1d4b673f / 0937abd7aca37b07 / 065a64fb0184c80b |
| b2_targeted.sh / b_quick.sh / f1_array.sh / nc_2.py / check_B.py | dfe8b497d3b09ee3 / 3c4268be7a7fce00 / b85c014239113294 / 71d621f44ba28790 / 2bc330ace77e6389 |
| dec_C2.py / c_quick.sh / c2_quick.sh / check_C.py | 677052ae77254da0 / a413274a80df30c9 / c8d2e624442672c3 / 248eaca69ae3468a |
| nc_7.py / nc_7b.py / d7_targeted.sh / d7b_targeted.sh / d_quick.sh / ledger_D_build.py / check_D.py | eb83bd9f2350a4ae / 76de93240b4e7b8b / 98b478357e8fe0c3 / e10aabd5601cb886 / 951023ca53ba5cd0 / f75f5a7b95e822d8 / 62e29a4aa4817208 |
| nc_8.py / nc_9.py / e8_targeted.sh / e_targeted.sh / e_heavy.sh / e_quick.sh / ledger_E_build.py / invariants_E.sh / check_E.py | bbb07bf52744a0b5 / 398f3d24866f1db0 / dc72672a3aa9d786 / 3e7a0de4bc7704e9 / b0bea8742a6739e2 / 6fa914de7abdbc33 / e2590ba849642595 / eeda3a7a7641361f / cd8e9ca9f70f59c2 |
| word_15_9d.py / audit_brief_15_9d.py / audit_round_15_9d.sh / disp_round_15_9d.py | 07b18fd3d5544239 / c6d90b214352e661 / 5bb1246a29232b53 / 540ec694b20d5480 |
| dry_15_9d.sh / dry_insert_15_9d.py / dry_result_15_9d.py | e2daade65d2c98da / 890fb36ad6d1f8b6 / afb8218499ad550a |
| approved_check_15_9d.py / approved_passages_15_9d.py / d5_bounds_15_9d.py / d5_proposal_15_9d.py / make_show_15_9d.py | f5ce4bd07a51174f / b15e0b41dbae8957 / 1d990aeb2a2f3bf9 / 894c300935ba9001 / d6da595afce4fcef |
| dec_F2.py / insert_15_9d.py / passages_15_9d_check.py / prepaste_15_9d.py | 4eed795f8edf1a51 / 0283f7f8233355eb / 1aa15e030b16b06a / b7397d90cdf069f6 |
| w4_build.py / w4_run.sh / nc_13.py / f2_quick.sh / verify_F2.sh / check_F2.py | 6f8fcb82bd82bb36 / 97e9ba44c1315b18 / ab9c20d9de354092 / b1759982bf64c935 / 0b80a013e29dc234 / fb37eb05d30f2347 |
| diff_scope_15_9d.py / close.sh / check_15_9d.py (Range G) | 9c7f8fc511a07a6f / 421c8d706c4caff9 / 7e3c2a7c36d67ac3 |
| handoff_15_9d.py (Range H) | fb7241c7b089a381 |

prelock_tools files (committed): src/python/prelock_tools/measure_l_saturation_matrix.py
4e41d4e2a11fb7935403f0a2bfbec0978426707f1c07a6cc35948a49bc24faca; src/snakemake/scripts/prelock_tools/l_saturation_matrix.R
b45b035102e3b4ecf5dc17f0780678e4f747dd624e02d64c6d71340dec1825e9.

## Deviations

1. Range C: the memory regression rule fired (STOP 9e07c482). Carter accepted the higher memory (Q-159DMEM), so
   cdbb7624 stands unchanged.
2. Ranges D and E: three test files outside files_modified were changed (test_verify_inputs.py, test_simulation_harness.py,
   test_cs_cross_purity_resolution.py). Each was disclosed by its range and is an explicit allowance in diff_scope_15_9d.py.
3. Range E: the multi-arm-per-job-id limitation above is recorded, not fixed. It fails closed.
4. Range G: the first FULL (2440289) failed 4 stale tests. They were fixed test-only (07052ed2) and the FULL was rerun once
   (2471528, at 128G rather than the plan's 160G; it peaked at ~100 GiB). The plan's "single 15.9d FULL" is therefore two
   runs, and the r2 run is authoritative.
5. Range G, check_15_9d.py: (a) the default NEW changed from full_15_9d.xml to full_15_9d_r2.xml, with a comment saying
   why; the r1 xml is kept, and the pre-edit copy is check_15_9d.pre_r2.py. (b) Bug fix: redeclared_C.tsv names its first
   ledger as the bare `ledger_B` (this plan's $QD/ledger_B.tsv). The checker only opened paths, so its first run stopped
   rc 2 on the re-declaration rule. It now resolves a bare name to $QD/<name>.tsv, and the ids were confirmed `new`
   there. (c) The checker NCs end in CHECK FAIL with rc 1, not rc 2. rc 2 is reserved for structural stops; the 15.9c
   precedent was also rc 1.
6. Range H: origin moved during the plan (pushed through 48bed01b, outside this executor). Range H records a fresh
   `git ls-remote` (ls_remote_H.txt, 48bed01b) instead of the Range A value (f39c4452), so the plan's Task 15 verify
   clause "ls_remote_H == ls_remote_A" does not hold, by design.
7. Range H: handoff_15_9d.py was edited before running (dates 2026-12-08 → 2026-12-09; the F2 resolved entry names the
   G-fix). The pre-edit copy is handoff_15_9d.pre_H_run.py.

## OPEN for Carter

- W3f159d_F1_prelock_rerun (later plan; HANDOFF ta_r4_w4a_prelock_review_2026_12_06.open_for_carter): re-run the 31
  affected + 4 not-measurable CURRENT_SCRIPT fits (30 pre-lock pilot fits, 5 repro_routeC) with the F1 code. Memory:
  request about 32 GB for fits near the 16,000-variant cap (the F1 code peaks at ~26.2 GB there; the old script already
  peaked at 18–20 GB, above default_mem_mb 8,000; config/pipeline.yaml is unchanged). That plan must revisit the
  approved DRAFT sentence "The pre-lock pilot fits (Purpose) were run before this check and are not re-run." It is true
  now, but 30 of the 35 affected fits are pilot fits, so changing it is a separate Carter question.
- Push: the commits after 48bed01b (this close-records commit) are local only and wait on Carter's word.

No SuSiE or coloc fit ran on real data. The LOCKED_PATHS changes are exactly the declared F1–F3 files. config/ta_r4
stays locked: false, n_regions_min 7. There was no OSF action, no lock and no push.
