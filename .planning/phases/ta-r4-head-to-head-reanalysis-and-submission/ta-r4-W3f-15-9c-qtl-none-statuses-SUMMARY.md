---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.9c
subsystem: ta-r4 W3f 15.9c QTL `none` statuses (Carter 15.9b follow-ups item 2; Q-159C, Q-159CWORD)
tags: [pre-lock, qtl, method-none, pre-fit-measurement, stop-before-fit, osf-amendment, full-suite]
requires: [15.9b Range K (da5c19e2)]
provides: [pre-fit QTL outcome counts per arm (manifests/qtl_none_status_counts.tsv), stop-before-fit R profile and names stand-in writer (outside the locked tree), DRAFT (l) passage on the three QTL none statuses, test W3, single 15.9c FULL, 15.9c close records]
affects: [W4a-T3]
key-files:
  created:
    - src/python/prelock_tools/__init__.py
    - src/python/prelock_tools/measure_qtl_none_statuses.py
    - src/snakemake/scripts/prelock_tools/stop_before_fit_profile.R
    - src/snakemake/scripts/prelock_tools/write_names_standin_fit.R
    - tests/ta_r4/test_stop_before_fit_profile.py
    - tests/ta_r4/test_measure_qtl_none_statuses.py
    - tests/ta_r4/fixtures/qtl_prefit.py
    - tests/ta_r4/test_prelock_disclosure_15_9c.py
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/qtl_none_status_counts.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-Q-159CWORD-reply-2026-12-06.txt
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-1.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-2.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-3.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-4.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-SUMMARY.md
  modified:
    - .planning/amendments/osf-amendment-r4-DRAFT.md
    - .planning/DECISIONS.md
    - .planning/HANDOFF.json
    - .planning/STATE.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
decisions:
  - DEC-2026-12-05-ta-r4-w3f-15-9c-qtl-none-statuses
  - DEC-2026-12-06-ta-r4-draft-15-9c-wording
metrics:
  completed: 2026-12-06
  ranges: A, B (2a, 2b, 3, 4), D (5, 6, 7), D2 (8), E (9), F (10); C absent (Carter "it stays none")
---

# Phase ta-r4 Plan 15.9c: QTL `none` statuses measured before any fit and disclosed in (l) — Summary

QTL rows with status `qtl_susie_failed`, `qtl_dataset_invalid` or `too_few_snps` stay method `none`, as Carter
decided in person (Q-159C, "it stays none"). Each QTL arm's 116,550 rows were run through the production row path
(`run_qtl_group_r4.run_row` → `run_qtl_coloc.R`) with SuSiE stubbed out by an R profile that stops before the first
fit and fails closed. That gave per-row pre-fit outcomes. The counts went into a committed manifest, the (l) wording
was audited three times, and Carter approved it as written in person (Q-159CWORD). The wording was inserted byte for
byte. One FULL was reconciled per id. No production code changed, no SuSiE call ran on real data, and nothing was
pushed.

## Commits

| Range | Commit | What |
|---|---|---|
| A | 9935a994 | plan revision 5 + PLAN-CHECK-1..4; Q-159C / 15.9b follow-ups records gated; remaining push-state sites corrected; DEC-2026-12-05-ta-r4-w3f-15-9c-qtl-none-statuses |
| B (2a) | d5aa7446 | stop-before-fit R profile + names stand-in writer; tests T-B1/T-B2/T-B4/T-B5 (36) |
| B (2b) | b84d7a02 | measurement module `prelock_tools.measure_qtl_none_statuses`; tests T-B3/T-B6..T-B10 (166) |
| B (2b follow-up) | cf45edcb | output-guard test runs from a scratch cwd (a stub written by the write-guard NC was quarantined) |
| B (3) | c87446ec | canary, fidelity, costing records; mode full |
| B (4) | 425a2612 | manifests/qtl_none_status_counts.tsv |
| D | 126601c2, 97d67d4c, 22de6e03, 3cbf8d6d | (l) wording rounds 1–3; audit rounds 1–3 (final APPROVE AS WRITTEN); Q-159CWORD ready |
| D2 | 46195603 | Q-159CWORD reply (orchestrator-written, as written) + DEC-2026-12-06-ta-r4-draft-15-9c-wording |
| D2 | a660de53 | DRAFT (l) passage inserted; test W3; Pre-Paste RESOLVED row |
| E | 3acf0ec4 | single FULL records |
| F | (this records commit; sha in data/r4/tmp/w3f/q159c/progress_15_9c.tsv row F) | HANDOFF, W4a depends_on, PLAN-INDEX, LOG, STATE, this SUMMARY |

Push state: origin/m3-W2-aou-deltas at 3cbf8d6d3db791a85dd594b4ff2996627f8cd7c4 (git ls-remote 2026-12-06,
data/r4/tmp/w3f/q159c/ls_remote_F.txt). Commits after it (46195603, a660de53, 3acf0ec4 and the Range F commit) are not
pushed.

## Measurement

**Method.** `prelock_tools.measure_qtl_none_statuses.measure_group` calls `ta_r4.run_qtl_group_r4.run_row` with an
injected runner. The runner accepts only `run_qtl_group_r4.QTL_SCRIPT` argv. For QTL_A3 / QTL_A2 it rewrites only
`--gwas-fit` to a names stand-in, and it adds the profile env. The GWAS fits behind QTL_A3 / QTL_A2 do not exist before
production, so stand-ins carry the names `run_susie_rss.R` would have produced. Those names come from captures of the
production fit argv (`ta_r4.commands.fit_command`, output under `$QC` only) under the same profile, which stubs
`susieR::susie_rss`. QTL_legacy uses its existing repro_routeL GWAS fits. `coloc::runsusie` is replaced by a marker
stub, so a row that reaches the QTL fit is recorded as `reached_runsusie` and no fit runs.

**Fail-closed design.** The profile acts only on an exact script path (CURRENT_SCRIPT or LEGACY_SCRIPT for `susie_rss`,
run_qtl_coloc.R for `runsusie`). On any mismatch, or on a stub that did not install, it exits 98. When armed it prints
`R4_STOP_ARMED <mode> <script>` and, after a verified install, `R4_STOP_INSTALLED <pkg>::<fn>`. Capture and runner
write ABORT for any run that is missing either line, and both strip every inherited `R4_STOP_*` variable. Any output or
status that implies a fit ran aborts the whole array. The RJ canary (data/r4/tmp/w3f/q159c/canary_15_9c.tsv) ran on
fixtures with production argv shapes: 4/4 PASS (CURRENT_SCRIPT, LEGACY_SCRIPT, run_qtl_coloc.R rc 97 with both lines, no
sentinel, no fit output; mismatch rc 98). RJ = the production job env's Rscript (516ec2091adc39b232503aaa1cee4352_,
R 4.4.2, no Rprofile.site; rj.txt).

**Fidelity** (data/r4/tmp/w3f/q159c/fidelity_15_9c.tsv):
- F1 (legacy script; captured names vs the existing repro_routeL fit names, comparability from named provenance):
  asthma 5 PASS / 7 not comparable; bmi 10 / 2; hypertension 10 / 2; stroke 10 / 2; t2d 5 / 7. Total 40 PASS, 0 FAIL,
  20 not comparable (mostly early-exit fits with no names; the HLA_6p21 / BMI_Xq24 panels fail the LD-input check).
  Every EUR trait has ≥ 1 comparable PASS.
- F4 (CURRENT_SCRIPT vs pilot fits): one NONE_COMPARABLE record. None of the pilot fits carries a provenance receipt.
  So no real-data check of CURRENT_SCRIPT names exists. The names block of run_susie_rss.R is byte-identical to that of
  run_susie_rss_3dd76df.R (recorded in the Range D audit disposition).
- F2 (real fit vs stand-in, pre-declared QTL_legacy sample 9p21_CDKN2A + FTO_16q12): 2,493 / 2,493 PASS (array 2351906
  real side, 2352086 stand-in side). The byte NC fails as required (nc_3.txt).
- F3: 100 / 100 PASS (20 per trait).
- S (static panel branch == LD / hard-fail reason over every measured row past the overlap check): PASS (check_S.txt).

**Costing and mode.** Timed array 2351388 (12 groups) gave 566.51 core-h in 1 submission, under the threshold
(1,000 core-h / 6 submissions), so the mode is **full** (mode.txt). The full measurement ran as array 2352221 (141 tasks,
`-t 8:00:00 --mem=7G`, cascadelake; all COMPLETED; longest 05:30:13; peak MaxRSS 7.00 GB; 692.6 core-h). The 12 timed
groups and the 175 F2 real-side groups were counted as measured.

**Counts** (manifests/qtl_none_status_counts.tsv, `# mode full`, measured_at c87446ec; per arm total == the 116,550 rows of
config/ta_r4/qtl_manifest.tsv, each qtl_row_id once):

| qtl_arm | arm_stage | outcome | reason | n_rows |
|---|---|---|---|---|
| QTL_A3 | production | reached_runsusie (upper bound of qtl_susie_failed) | runsusie | 112,400 |
| QTL_A3 | production | too_few_snps | fit_qtl_overlap | 3,827 |
| QTL_A3 | production | ld_join_fatal:panel_bridge_below_threshold | panel_bridge_below_threshold | 323 |
| QTL_A2 | production | reached_runsusie (upper bound of qtl_susie_failed) | runsusie | 112,400 |
| QTL_A2 | production | too_few_snps | fit_qtl_overlap | 3,827 |
| QTL_A2 | production | ld_join_fatal:panel_bridge_below_threshold | panel_bridge_below_threshold | 323 |
| QTL_legacy | repro | reached_runsusie (upper bound of qtl_susie_failed) | runsusie | 77,649 |
| QTL_legacy | repro | too_few_snps | fit_qtl_overlap | 6,695 |
| QTL_legacy | repro | too_few_snps | gwas_unnamed | 32,206 |

0 empty QTL, 0 LD naming / class exits, 0 `qtl_dataset_invalid`, 0 hard_fail. The 32,206 QTL_legacy `gwas_unnamed` rows
come from 10 `too_many_variants` early-exit GWAS fits. `qtl_susie_failed` cannot be measured without a fit, so
`reached_runsusie` is its upper bound.

**Earlier evidence** (qtl_roots.txt, qtl_status_history.tsv, job 2351908): 24 named roots, of which 2 exist
(data/r4/results/repro_sh2b3_{L10,r2}/coloc, 18 JSON, 0 rows with any of the three statuses). No qtl_coloc root exists.

**sha256 of the prelock_tools files** (at HEAD):
- src/python/prelock_tools/__init__.py `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty)
- src/python/prelock_tools/measure_qtl_none_statuses.py `34ff89b61a0ad71ef22df0f5e83ba89d2be8f9e7624ed4e40554d6525c3c62ed`
- src/snakemake/scripts/prelock_tools/stop_before_fit_profile.R `1f3818cc67a99b7079a142538cad6f22d0ded1054cb76ea5fcfd695c8745da3a`
- src/snakemake/scripts/prelock_tools/write_names_standin_fit.R `50b41e3c9db2561d28732862a0918c30272246153dd9709e94a6df26dc9bd4d8`

## Disclosure

The (l) passage (word_15_9c/l_qtl_none.txt, sha256 2c1bfe68…77e7, 2,469 bytes) was drafted by script from code behaviour
and the counts manifest. A fresh read-only agent audited it in three rounds: REWORD NEEDED, REWORD NEEDED, then APPROVE
AS WRITTEN (32/32 claims CONFIRMED). Carter saw it once at Q-159CWORD, together with the counts and the option to
revisit Q-159C. His in-person answer was "Approev", which the orchestrator read as option 2, `Approve as written`. Reply
sha256 a83f58d1cbb97b906971d8fed6b296eb9a20d14917c7fef0b20c844d0d97ae2b. The passage sits right after the (l) anchor
(DRAFT 909dd163…eb4c → 9944b0c6…c9). Test W3 is green, with NCs for count, misspelled status, position, stage label and
bound qualifier. passages_15_9c_check.py passes. The DRAFT is not in LOCKED_PATHS.

## FULL

Slurm 2356553 (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake --mem=160G -t 9:00:00`), node c026n01,
HEAD a660de53, COMPLETED 0:0, elapsed 04:08:24, MaxRSS ~100.2 GiB. QUICK 1,299 P / 2 S; HEAVY 400 P / 5 S; PINS 39 P;
FULL 3,200 = 3,147 P / 53 S / 0 F (data/r4/tmp/w3f/q159c/full_15_9c.xml). Reconcile: "2997 + 203 new = 3200 = 3147 P /
53 S / 0 F; got 3200 = 3147 P / 53 S / 0 F; removed 0 (renames 0); declared passed->passed 0; redeclared passed 0/0;
CHECK PASS". Checker NCs rc 1 (check_nc_15_9c.txt). Range F PINS (login node): 39 passed / 0 failed
(data/r4/tmp/w3f/q159c/f_pins.xml).

## Declared spec updates

None. expected_spec_updates.txt was empty in every dry run and in Range D2; ledger_B and ledger_D2 have 0 `declared` and 0
`rename` rows.

## Re-declared ids

None (redeclared_B.tsv and redeclared_D2.tsv are header only).

## New test ids

203 (data/r4/tmp/w3f/q159c/ledger_15_9c.tsv):
- tests.ta_r4.test_stop_before_fit_profile: 36 (Task 2a)
- tests.ta_r4.test_measure_qtl_none_statuses: 166 (Task 2b)
- tests.ta_r4.test_prelock_disclosure_15_9c: 1 (`test_draft_15_9c_qtl_none_passage_matches_code_and_manifest`, Task 8)

## Diff scope

43f325c8..a660de53: 20 paths, all within files_modified ∪ the ledger test files. Locked-tree diff over the 31
r4_lock_gate paths is empty. run_susie_rss.R, aggregate_qtl_coloc.py, src/snakemake/rules and prelock_pilot_fits.tsv are
unchanged. Result: `SCOPE OK` (diff_scope_15_9c.txt). Range F adds only the records files in its commit.

## Scratch scripts by sha256

All under data/r4/tmp/w3f/q159c/ (not committable; data/r4 is a symlink into /rs1). sha256 prefixes:

| script | sha256 (16) |
|---|---|
| gate_159c.sh | fee76663cea1b658 |
| handoff_A.py | abd1e85951bd9fd4 |
| citations_15_9c.py | 9829695692556aee |
| ledger_2a.py / ledger_2b.py | 841cb62edf4f075f / 61f396dd9d8c8957 |
| nc_2a.py / nc_2b.py / nc_2b.sh / nc_2b_rerun.sh | fbc583ab0d4b2f29 / 4906edd09b837a1a / 03f1b37ee983532c / 2a40b1927f4ab9ef |
| b2a_targeted.sh / b2b_targeted.sh / red_2b.sh | 6c289fcd8680d5c1 / f0c525348f9bc867 / 9c0a7c4fbf6d513c |
| canary_build_fixtures.py / canary.sh | b252d3b4e5208fd7 / 04519fe39a8e4edc |
| capture_array.sh / capture_array_f1extra.sh | 008a1c44f0fb94f6 / f5edf56b40645b0b |
| fidelity_3.py / static.sh / costing_3.py / timing_array.sh | ce5bc256d717c135 / 7af34fedf3840ea9 / 4108230a3a0dd878 / e1d39f712c68e408 |
| run_array.sh / watch_run.sh / invariants.sh / qtl_history.sh | 69976fec80862e83 / cd4710ccd36a9276 / 80ff15776f92fa55 / 4890f8f4f4d5b46d |
| b_quick.sh / check_B.py | e28ded3093a12910 / 75ab91530e4fb1bc |
| word_15_9c.py / word_15_9c_fixtures.py / dry_insert_15_9c.py / dry_15_9c.sh | 81af33c6ce5fa50b / 38b73046cd203bed / b590f623a903111a / 4b5a2c00e26ce368 |
| audit_brief_15_9c.py / disp_round1..3_rows.py | ff37c5b9246fee9e / fdfcb2b99a31d0d2, a01765aeb05b25a6, 01e3fc527084339b |
| dec_D2_15_9c.sh / insert_15_9c.py / passages_15_9c_check.py / prepaste_15_9c.py | 08b37c713574b21b / 19f97ea1b2bd4047 / 979149fd80e8ed31 / ce2d0d962ff31668 |
| d2_quick.sh / check_D2.py | 97ad7705a7290162 / a7430cf85d749eae |
| diff_scope_15_9c.py / close.sh / check_15_9c.py | 4c4a3ff2bc7e4762 / 45e3aab457ccd64d / 65d7d1d8213e05d1 |
| handoff_15_9c.py / index_log_15_9c.py / state_F_15_9c.py (Range F) | 1e4fd7eba714e2f0 / 59d2bf88fd569c12 / 9c57c5313d371059 |

## Deviations

1. Range B: cf45edcb, a Task 2b follow-up, is not listed in the B progress row. Under the `write_guard_disabled` NC, the
   output-guard test let a fake runner write a 67-byte stub into data/r4/results. The stub was quarantined to
   q159c/quarantine_2b/ and the test now runs from tmp_path. This was test-only data, not a fit. After the re-run, the
   results tree had no file newer than the 15.9c start.
2. Range D: the passage also names the measured none outcomes `ld_join_fatal:panel_bridge_below_threshold` (323 rows per
   production arm) and `ld_join_fatal:qtl_orient_below_threshold` (0), which the plan text does not name.
3. Range D: the audit took three rounds (two REWORD NEEDED, then APPROVE AS WRITTEN). Each round was dispositioned row by
   row, and no count changed.
4. Range F: HANDOFF records `git rev-list --count 3cbf8d6d..HEAD = 3` as of the moment it was written, before the
   Range F commit. The Range F commit makes it 4.

## OPEN for Carter

- No production_blockers key is OPEN after Range F. hard_fail rows: 0.
- Push: the commits after 3cbf8d6d are local only and wait on Carter's word.
- Caveats carried in show.md, not in the passage: F4 NONE_COMPARABLE (no real-data check of CURRENT_SCRIPT names);
  `reached_runsusie` is an upper bound for `qtl_susie_failed`, not a measurement; a QTL_legacy fallback `coloc.abf`
  error fails the job, whereas for QTL_A3 / QTL_A2 the same error gives a none row (coloc_abf_error, disclosed in (k)
  and (l)).

No SuSiE call ran on real data; no file under LOCKED_PATHS changed.

## Self-Check: PASSED
