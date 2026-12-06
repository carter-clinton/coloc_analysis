---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.9d
slug: W3f-15-9d-prelock-review-fixes
type: execute
wave: 15.9
depends_on: ["ta-r4-W3f-15-9c-qtl-none-statuses"]   # 15.9c closed 636e7e34; pre-lock review banked f39c4452 (pushed); decision record 8d3270b6 (local); W4a-T3 lock presentation waits on this plan
gap_closure: true
files_modified:
  # Range A
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-prelock-review-fixes-PLAN.md   # untracked at planning; Range A commits it
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-PLAN-CHECK-<k>.md               # any present (orchestrator plan-checks); Range A commits them
  - .planning/DECISIONS.md
  - .planning/HANDOFF.json            # Range A (status / headline / resume "15.9d executing") and Range H (close); always json indent=1, ensure_ascii=False, trailing newline
  # (the decision record W3f-carter-15-9d-prelock-review-decided-2026-12-06.txt is ORCHESTRATOR-written and committed at 8d3270b6, sha256 c1cb188f…6c5b, 11 lines; Range A only gates its committed blob)
  # Range B (F1 measurement, code OUTSIDE r4_lock_gate.LOCKED_PATHS; no production code change)
  - src/python/prelock_tools/measure_l_saturation_matrix.py                # NEW
  - src/snakemake/scripts/prelock_tools/l_saturation_matrix.R              # NEW
  - tests/ta_r4/test_measure_l_saturation_matrix.py                        # NEW
  - tests/ta_r4/fixtures/cs_matrix.py                                      # NEW fixture builder (forced-ladder fixtures; reused by Range C)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/l_saturation_matrix_measurement.tsv   # NEW, measured (committed)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DF1-reply-<date>.txt     # only if Q-159DF1 is asked; orchestrator-written; staged as is
  # Range C (F1 code)
  - src/legacy/region_analysis/scripts/run_susie_rss.R
  - tests/ta_r4/test_cs_matrix_retained_fit.py                             # NEW
  - tests/m3/test_source_freeze_pins.py                                    # R_CODE_REF re-pin only, own commit
  - tests/ta_r4/test_purity_determinism.py                                 # conditional: declared only if the run shows it
  - tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py                 # conditional, as above
  - tests/ta_r4/test_simulation_harness.py                                 # conditional, as above
  # Range D (F2 code)
  - src/python/ta_r4/run_qtl_group_r4.py
  - src/python/ta_r4/commands.py
  - src/snakemake/rules/ta_r4_sim.smk                                       # Range D (verify step) and Range E (done step)
  - src/snakemake/rules/ta_r4_coloc.smk                                    # Range D conditional (verify param needs the mode); Range E always (done step)
  - src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R
  - tests/ta_r4/test_panel_bytes_verified.py                               # NEW
  - tests/ta_r4/test_qtl_group_runner.py                                   # declared only if the run shows it (group_inputs unchanged; panel_inputs / input_manifests new)
  - tests/ta_r4/fixtures/qtl_group_fixture.py                              # declared: fixture panel + its panel manifest row
  - tests/ta_r4/test_coloc_pair_r4.py                                      # declared: fit fixtures carry an LD receipt
  - tests/ta_r4/fixtures/build_toy_workflow.py                             # declared (Ranges D and E): panel manifest rows, receipts, done records
  - tests/ta_r4/test_frozen_script_armed_e2e.py                            # conditional: declared only if the run shows it
  - tests/ta_r4/test_coloc_none_states.py                                  # conditional, as above
  - tests/ta_r4/test_abf_failure_none.py                                   # conditional, as above
  # Range E (F3 code)
  - src/python/ta_r4/job_guard.py
  - src/python/ta_r4/run_aggregation.py
  - src/python/ta_r4/commands.py                                           # Range E: done_command (also Range D)
  - src/python/ta_r4/run_qtl_group_r4.py                                   # Range E: group_outputs enumerator (also Range D)
  - src/snakemake/rules/ta_r4_finemap.smk
  - src/snakemake/rules/ta_r4_qtl.smk
  # (ta_r4_coloc.smk and ta_r4_sim.smk: listed under Range D, also edited in Range E)
  - tests/ta_r4/test_job_guard_done_record.py                              # NEW (writer + rule wiring)
  - tests/ta_r4/test_result_provenance_final.py                            # NEW (FINAL binding)
  - tests/ta_r4/fixtures/final_inputs.py                                   # declared: write_provenance_records(repo) after the fixture lock
  - tests/ta_r4/test_run_aggregation.py                                    # declared: final_repo calls write_provenance_records
  - tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py             # declared: guarded_repo calls write_provenance_records
  - tests/ta_r4/test_kriging_error_retained.py                             # declared: re-runs write_provenance_records after its mutation (T-F4c `_set_d3`); original assertion kept
  - tests/ta_r4/test_job_guard.py                                          # declared only if the record's new keys break an exact-key pin
  - tests/ta_r4/test_in_job_gate.py                                        # conditional: declared only if the run shows it
  - tests/ta_r4/test_snakemake_toy_e2e.py                                  # declared: one new heavy id (done record per target)
  - tests/ta_r4/test_confirmatory_completeness.py                          # conditional: declared only if the helper does not make it green
  - tests/ta_r4/test_qtl_coverage_at_aggregation.py                        # conditional, as above
  - tests/ta_r4/test_expected_fit_inventory.py                             # declared: re-runs write_provenance_records after its mutation (td4 rewrite + RDS unlink); original assertion kept
  - tests/ta_r4/test_final_cross_purity_inputs.py                          # conditional, as above
  # Range F: scratch only ($QD/word_15_9d/*) + STATE.md
  # Range F2
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DWORD-reply-<date>.txt   # orchestrator-written after Carter answers in person; staged as is
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DD5-reply-<date>.txt     # only if asked; orchestrator-written
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DAPPR-reply-<date>.txt   # only if asked; orchestrator-written
  - .planning/amendments/osf-amendment-r4-DRAFT.md
  - tests/ta_r4/test_prelock_disclosure_15_9d.py                           # NEW (test W4)
  - tests/ta_r4/test_prelock_disclosure_15_9c.py                           # declared, only if in the dry-run set
  - tests/ta_r4/test_prelock_disclosure_15_9b.py                           # declared, only if in the dry-run set
  - tests/ta_r4/test_prelock_disclosure_15_9.py                            # declared, only if in the dry-run set
  - tests/ta_r4/test_amendment_text.py                                     # declared, only if in the dry-run set
  # Range H
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md   # depends_on only
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-prelock-review-fixes-SUMMARY.md   # NEW
  # every range
  - .planning/STATE.md
autonomous: false
requirements:
  - REQ-OSF-PREREG
  - REQ-SNAKEMAKE-CI

must_haves:
  truths:
    - "gate_159d.sh passes for the committed decision record W3f-carter-15-9d-prelock-review-decided-2026-12-06.txt (commit 8d3270b6; sha256 c1cb188fde30ddb20e72ac8711883bf30a88284edf9abe43133fc24720096c5b, confirmed by the Range A resume message; N = 11 lines; lines 4, 8 and 9 asserted whole: Carter's labels 'Review first' and 'Fix F1–F3 in code' and the selected option's text) and gate_159c.sh still passes (Q-159C, FOLLOWUPS-159B, Q-159CWORD); NCs MUTATE / LABEL / SHA exit 2; no executor writes a reply or decision file"
    - "F1 is MEASURED before any code change and without any SuSiE fit: every existing fit whose kept fit can come from the regularized matrix (convergence_status converged_regularized or non_converged; pilot fits in manifests/prelock_pilot_fits.tsv and repro fits under data/r4/results, read-only) has a verdict in manifests/l_saturation_matrix_measurement.tsv (kept matrix; old vs new L_saturated and min_abs_corr_sweep rows); the old-matrix recompute reproduces each fit's recorded JSON values (fidelity) or the run STOPs; the only susieR calls are post-hoc susie_get_cs / in_CS on saved fit objects"
    - "If any CURRENT_SCRIPT fit (pilot, repro_routeC, repro_k2d_routeC) is affected, possibly affected or not measurable, Carter answers Q-159DF1 (Hold / Disclose / Re-run in a new plan / Other) in person before Range C; none → Q-159DF1 recorded as skipped by rule. No production fit exists (data/r4/results holds repro_* arms only), so no production output can change"
    - "F1 code: run_susie_rss.R computes the min_abs_corr sweep and L_saturated with the correlation matrix of the RETAINED fit, in the exact form susieR used for fit3's own sets (susie_suff_stat standardize = TRUE when n is passed): with M_reg = regularize_ld(R, LD_REG_EPS), `XtX <- (mean_n - 1) * M_reg; csd <- sqrt(diag(XtX) / (mean_n - 1)); csd[csd == 0] <- 1; R_cs <- stats::cov2cor(t((1 / csd) * XtX) / csd)` when susie_call passed n, else stats::cov2cor(M_reg), when the ladder kept fit3 (converged_regularized, or non_converged with fit3 not NULL), else R; the sweep's Xcorr equals the Xcorr susieR passed when building fit3's sets in values and dim, attributes stripped (`identical(c(a), c(b)) && identical(dim(a), dim(b))`, T-F1h), or the executor STOPs with the difference recorded; for a forced-regularized fixture, the recomputed set count at min_abs_corr 0.5 equals length(fit$sets$cs) and L_saturated follows it; converged_primary / converged_max_iter / identity-fallback / fit3-errored fixtures give JSON and RDS byte-identical (cmp) to the start-commit script; simulate_coloc_r4.R fixture output byte-identical; LEGACY_SCRIPT unchanged (each rel_path in manifests/legacy_code_sha256.tsv sha256-checked; data/r4 is a gitignored symlink so git diff cannot see it); R_CODE_REF re-pinned in its own commit"
    - "F2 code: QTL group jobs verify the fit arm's LD panel against paths.panel_manifest_path(fit_arm, EUR) together with the other inputs (group_inputs unchanged; new panel_inputs; run_group verifies group_inputs + panel_inputs against input_manifests(qtl_arm)), the simulation job verifies its fit and generation panels against manifests/panels_<dir>.tsv before simulate_coloc_r4.R runs, production coloc jobs that pass --ld-panel verify it against the arm's panel manifest, and run_coloc_pair_r4.R check_fit_panel refuses a panel whose sha256 differs from the sha256 in the fit's LD receipt; one byte changed in a fixture panel → each job refuses, naming the file; every panel a production job will read is listed in its manifest with the current bytes (Range A measurement)"
    - "F3 code: every job whose outputs FINAL reads — production and repro stage (QTL_legacy runs r4_qtl_group / aggregate / tiers in the repro_routeL invocation) — writes, after its command succeeds, a done record (stage, lock_sha, exec_sha, guard record sha256 for production, status success, sha256 of each output; the QTL group's row JSONs enumerated by group_outputs, its done file unchanged); FINAL run_aggregation exits 3 and writes nothing unless every result file it reads under data/r4/results has a success done record whose output sha256 equals the file now and, for a production record, whose lock_sha equals the current lock record and whose exec_sha descends from it (repro records: success + bytes, no FINAL exemption); a test runs the real repro-stage done step for QTL_legacy and FINAL then exits 0; NCs: a pre-lock result, a missing record, a failed job (guard record without a done record) and a changed byte each refuse; DRAFT lists the problems and still writes; the FINAL fixtures and the toy e2e pass"
    - "Wording for D1, D2, D3, D4, D6 and for the F1–F3 code changes is drafted by script from code behaviour, audited by fresh read-only agents round after round until APPROVE AS WRITTEN, shown to Carter once at the blocking STOP Q-159DWORD; D5 keeps the approved Q-158DISC sentence (planner reading recorded; Q-159DD5 only if Range A finds the sentence inaccurate for the 5 exploratory HLA fits); no approved passage (Q-158DISC, Q-159WORD, Q-159REVWORD, Q-159CWORD) changes except through a separate Q-159DAPPR answer"
    - "After `Approve as written`: passages inserted byte for byte; test W4 green with NCs; passages_15_9d_check.py PASS (every earlier approved passage still present once)"
    - "One FULL reconciled per id against data/r4/tmp/w3f/q159c/full_15_9c.xml (3,200 = 3,147 P / 53 S / 0 F) with this plan's ledgers; diff scope ⊆ this plan; locked-tree diff == exactly the declared F1–F3 files; HANDOFF ta_r4_w4a_prelock_review_2026_12_06 resolution recorded with old values under _PRE_15_9d keys; W4a depends_on 15.9d; no push, OSF, lock or production fire; config/ta_r4/*.yaml locked: false; confirmatory.n_regions_min 7"
  artifacts:
    - path: "src/python/prelock_tools/measure_l_saturation_matrix.py"
      provides: "fit selection, panel mapping, old/new sweep recompute, window test, fidelity, verdicts, summary (no SuSiE fit)"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/l_saturation_matrix_measurement.tsv"
      provides: "per-fit F1 verdicts Carter and the DRAFT see"
    - path: "tests/ta_r4/test_cs_matrix_retained_fit.py"
      provides: "F1 code tests (forced ladder outcomes, byte identity, simulation identity)"
    - path: "tests/ta_r4/test_panel_bytes_verified.py"
      provides: "F2 tests (QTL, simulation, coloc Python verify, coloc R receipt check)"
    - path: "tests/ta_r4/test_job_guard_done_record.py"
      provides: "F3 writer + rule wiring tests"
    - path: "tests/ta_r4/test_result_provenance_final.py"
      provides: "F3 FINAL binding tests"
    - path: "tests/ta_r4/test_prelock_disclosure_15_9d.py"
      provides: "test W4 (passages present, names and numbers == code)"
  key_links:
    - from: "src/legacy/region_analysis/scripts/run_susie_rss.R (sweep and L saturation)"
      to: "run_susie_with_ladder's kept fit"
      via: "ladder returns `regularized`; when TRUE, R_cs = susie's standardized form (XtX = (mean_n - 1) * M_reg; csd = sqrt(diag(XtX) / (mean_n - 1)); cov2cor(t((1 / csd) * XtX) / csd)) if n passed, else cov2cor(M_reg)"
      pattern: "regularized"
    - from: "src/python/ta_r4/run_qtl_group_r4.py run_group"
      to: "ta_r4.verify_inputs.verify"
      via: "run_group verifies group_inputs + panel_inputs (the fit arm's panel per region) against input_manifests(qtl_arm) = INPUT_MANIFESTS + paths.panel_manifest_path(fit_arm, EUR)"
      pattern: "panel_manifest_path"
    - from: "src/python/ta_r4/run_aggregation.py run_aggregation (FINAL)"
      to: "data/r4/logs/job_guard/*.done.json"
      via: "_provenance_problems over the set of result files FINAL reads"
      pattern: "done.json"
---

<objective>
Carter's in-person decisions of 2026-12-06 on the pre-lock whole-extract review (f39c4452,
`ta-r4-W4a-prelock-AMENDMENT-REVIEW-as-received.md`, 9 OPEN rows in `data/r4/tmp/w4a/prelock_review/open_rows_prelock.tsv`):
"Review first" (done) and "Fix F1–F3 in code" — option text: "Change the code for F1 (a frozen path, which could change
fits), F2 and F3 before the lock, and disclose D1–D4 and D6. Slower, and F1 may mean re-running fits."

15.9d (1) measures F1 on existing fits before any code change, with no SuSiE fit; (2) fixes F1 (L saturation and the
min_abs_corr sweep use the matrix of the retained fit), F2 (LD-panel bytes verified in QTL, simulation and coloc jobs) and
F3 (FINAL binds every result to a successful post-lock job record), test first; (3) discloses D1–D4, D6 and the three
code changes in wording Carter approves once; (4) runs one FULL. D5 is not in the selected option: the approved
Q-158DISC sentence stays (reading recorded; a separate question only if Range A finds it inaccurate). No push.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<execution_model>
One general-purpose agent per range, strictly in this order. Each range reads <context>, its tasks,
`$QD/progress_15_9d.tsv` and earlier `$QD/` ledgers and inventories. It ends by appending
`<range>\t<commit sha(s)>\t<rc of its verify>` to `$QD/progress_15_9d.tsv`, updating STATE.md's 15.9d progress line in
its own commit, and handing back (commits, files, every gate command with its rc, RED / NC records, ledger and
redeclared rows, deviations). A failed verify = STOP; the next range does not start. Nothing else commits while a range
runs. No range starts while an earlier range's Slurm job runs against the tree.

| Range | Tasks | Scope | Suite gate |
|---|---|---|---|
| A | 1 | gate (decision record, 15.9c records), inventories (F1 sites, F2 panel coverage + hashes, F3 read set / rules / fixtures, pins, D5 check, DRAFT sites), DECs, plan commit, "15.9d executing" | gate only |
| B | 2, 3, 4 | 2 F1 measurement module (TDD, outside the locked tree); 3 real-data measurement (no fit) + manifest; 4 STOP Q-159DF1 (conditional) | targeted (junit) + QUICK + check_B |
| C | 5, 6 | 5 F1 code in run_susie_rss.R (TDD); 6 old-vs-new byte identity, simulation identity, memory probe, R_CODE_REF re-pin | targeted, repro, PINS, HEAVY ids, QUICK + check_C |
| D | 7, 7b | 7 F2 Python verify steps (QTL, coloc, simulation; TDD); 7b F2 R receipt-byte check in run_coloc_pair_r4.R (TDD) | targeted, HEAVY (toy e2e), QUICK + check_D |
| E | 8, 9 | 8 F3 done record writer (production and repro stage) + rule wiring + QTL group enumerator (TDD); 9 F3 FINAL binding + fixtures + toy e2e | targeted, HEAVY (toy e2e), QUICK + check_E |
| F | 10, 11, 12 | 10 wording + dry run; 11 audit rounds (orchestrator spawns the auditors); 12 STOP Q-159DWORD (+ Q-159DD5, Q-159DAPPR if triggered) | dry run |
| F2 | 13 | reply gates, DRAFT insertion, test W4, passages check, Pre-Paste rows | wording tests + QUICK + check_F2 |
| G | 14 | single FULL + diff-scope / locked-tree check | FULL |
| H | 15 | close records | PINS |
</execution_model>

<question>
Gated decision records (orchestrator-written; gated in Range A; never written, edited or re-asked by an executor):
- `W3f-carter-15-9d-prelock-review-decided-2026-12-06.txt` — written by the ORCHESTRATOR from Carter's in-person
  AskUserQuestion answers of 2026-12-06 and committed BEFORE Range A in commit C = 8d3270b6 (as 83a867a2 did for Q-159C).
  Pinned gate (decision-record mode of gate_159c.sh): blob = `git show 8d3270b6:<path>` (and HEAD's blob cmp-equal);
  sha256 = c1cb188fde30ddb20e72ac8711883bf30a88284edf9abe43133fc24720096c5b (the Range A resume message must state the same
  value; different or absent = STOP); N = 11 lines, no CR; asserted lines k = 4, 8, 9, each whole and once (`grep -qxF`)
  and at that line number:
  line 4 `Carter reply (verbatim, selected option): Review first`;
  line 8 `Carter reply (verbatim, selected option): Fix F1–F3 in code`;
  line 9 `Selected option text: Change the code for F1 (a frozen path, which could change fits), F2 and F3 before the lock, and disclose D1–D4 and D6. Slower, and F1 may mean re-running fits.`
  GATE_NC_LABEL replaces line k = 8's label text (must exit 2). Line 11 (the orchestrator's D5 reading, "not Carter's
  words") is recorded, not asserted as a decision. Missing or untracked file = STOP before any edit.
- 15.9c records keep passing: `bash $QC/gate_159c.sh Q-159C FOLLOWUPS-159B Q-159CWORD` rc 0 (run first by gate_159d.sh).

Questions of this plan (each a 2-line reply file `W3f-carter-15-9d-<QID>-reply-<date>.txt`, written by the ORCHESTRATOR
only after Carter answers in person — the auto-mode classifier refuses delegated reply files and the away-delegation rule
does NOT apply; sha256 stated in the next range's resume message; line 1 `Question <QID> (<YYYY-MM-DD>): ` + the
question file; line 2 `Carter reply (verbatim, selected option): <label>`; options in the order given, none Recommended):
- Q-159DF1 (Range B, Task 4; ONLY if Task 3 finds ≥ 1 CURRENT_SCRIPT fit `affected`, `possibly_affected_rng` or
  `not_measurable`): question `$QD/f1q/question.txt`; options 1. `Hold — do not proceed`
  2. `Disclose (keep the recorded pre-lock values)` 3. `Re-run the affected fits in a new plan after 15.9d` 4. `Other`.
  Proceed to Range C on 2 or 3. On 3 no fit runs in 15.9d; Range H records the OPEN HANDOFF item
  `W3f159d_F1_prelock_rerun`. Hold / Other → STOP. If no fit qualifies, Q-159DF1 is NOT asked; Task 4 records
  `skipped by rule` with the manifest's counts.
- Q-159DWORD (Range F, Task 12; always): question `$QD/word_15_9d/question.txt`; options 1. `Hold — do not insert`
  2. `Approve as written` 3. `Reword (give the wording)` 4. `Other`. Proceed only on `Approve as written`.
- Q-159DD5 (Task 12; ONLY if Range A's D5 check finds ≥ 1 EAF-QC (fit, variant) change in the 5 exploratory
  A3_ukb HLA_6p21 fits): question `$QD/word_15_9d/question_d5.txt`; options 1. `Hold` 2. `Keep the approved sentence`
  3. `Replace it with the shown wording` 4. `Other`.
- Q-159DAPPR (Task 12; ONLY if the dry run or an audit round shows that an F1–F3 code change makes a sentence of an
  approved passage untrue): question `$QD/word_15_9d/question_appr.txt` naming each passage (QID, sha256) and the shown
  replacement; options 1. `Hold` 2. `Approve the shown replacement` 3. `Keep the approved passage` 4. `Other`.
  `Keep` with a sentence that is untrue = STOP (the orchestrator plans anew).

Not re-asked, ever: Q-159REV, Q-159REVINT, Q-159REVWORD, Q-159REVQ, Q-159C, Q-159CWORD (and Carter's 2026-12-06
"Review first" / "Fix F1–F3 in code").
</question>

<context>
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-prelock-AMENDMENT-REVIEW-as-received.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-SUMMARY.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md
@data/r4/tmp/w4a/prelock_review/open_rows_prelock.tsv
@src/legacy/region_analysis/scripts/run_susie_rss.R
@src/python/ta_r4/measure_fit_eligibility.py
@src/python/ta_r4/run_qtl_group_r4.py
@src/python/ta_r4/commands.py
@src/python/ta_r4/job_guard.py
@src/python/ta_r4/run_aggregation.py

**Standing rules (the 15.9 / 15.9b / 15.9c standing rules apply; additions):**
- `$P` = .planning/phases/ta-r4-head-to-head-reanalysis-and-submission; `$Q9` = data/r4/tmp/w3f/q159; `$QB` = $Q9/fo;
  `$QC` = data/r4/tmp/w3f/q159c; `$QD` = data/r4/tmp/w3f/q159d (this plan's scratch); `$W` = data/r4/tmp/w4a/prelock_review.
  data/r4 is a symlink into /rs1: scratch is not committable; scratch scripts are recorded by sha256 in the DEC / SUMMARY.
  `PY=/rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11`;
  `RS=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript` (tests);
  `RJ` = the production job env's Rscript as recorded in `$QC/rj.txt`
  (`…/smk_job_envs/ta_r4/516ec2091adc39b232503aaa1cee4352_/bin/Rscript`, susieR 0.14.2), re-resolved in Range A into
  `$QD/rj.txt` (different = STOP). **No `/rs1/researchers`, `/share/clintonlab` or `/gpfs_common` literal in any new
  committed file** (RJ / PY / repo root by argument or env var; test_storage_on_rs1 BANNED_LITERALS policy).
  pytest only from smoke_dev, `python -B -m pytest … -p no:cacheprovider`.
- Slurm: EVERY sbatch is `sbatch -p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t <T> --mem=<M> …`
  (all five of `-p`, `-A`, `-q`, `--constraint=cascadelake`, `-t`, `--mem` on every submission, arrays included; arrays
  ≤ 900 tasks, MaxSubmitPU 1000 respected).
- TDD: each new assertion RED first (`$QD/red_<task>.txt`), then GREEN, with an NC seen to fail (`$QD/nc_<task>.txt`).
  Pin behaviour (return value, exit code, bytes, files written), never grep of source. In-place NCs: copy to
  `$QD/nc_bak/`, sha256 before, restore, sha256 equal after. Python NCs in a fresh `python -B` or by compile(); R NCs on a
  perturbed copy under `$QD`. Fixture fits inside tests (synthetic data, as existing tests do) are allowed; they are not
  pilot or production fits.
- Ledgers: `$QD/ledger_<range>.tsv` (`kind\tjunit_id\treason`; kind new / declared / rename). A declared update only for a
  pre-existing test whose expectation encodes behaviour changed on purpose (reason names F1 / F2 / F3 / W4).
  **Re-declaration rule:** an id already in an earlier ledger (`$Q9/ledger_{B,C,C2,D,E,H,I2}.tsv`,
  `$QB/ledger_{M,M2,N,N2,P,Q2}.tsv`, `$QC/ledger_{B,D2}.tsv`, or an earlier `$QD` ledger) keeps its first kind, is NOT
  re-entered, and is listed in `$QD/redeclared_<range>.tsv` (`junit_id\tfirst_ledger\tfirst_kind\treason`). Per-range
  `$QD/check_<range>.py` from `$QC/check_B.py`, re-based on `$QC/full_15_9c.xml` (3,200 ids) with this plan's ledgers;
  duplicate-id assertion kept. Suite results read from junit XML (tests > 0, failures + errors == 0). QUICK =
  `pytest tests/ta_r4 -x -q -m 'not r4_heavy'` as `$QC/close.sh` runs it.
- HANDOFF.json is always written with `json.dump(h, fh, indent=1, ensure_ascii=False)` + a trailing newline; old values
  under `<key>_PRE_15_9d_<range>` (Range A) or `<key>_PRE_15_9d` (Range H); after each write `git diff --stat` shows only
  the intended keys' lines changed (no whole-file reflow); every pre-existing string value still present.
- Commits: explicit paths only (never `git add .` / `-A`; never `.planning/config.json`; never the two deleted
  `data/processed/mtag/AFR/AFR_STROKE_MAX_FDR_ABOVE_THRESHOLD.md` / `data/processed/mtcojo/AFR/AFR_LD_INSUFFICIENT_FOR_MTCOJO.md`);
  `git fsck --connectivity-only` before each; on "invalid object" / "Error building trees" follow memory
  reference_gpfs_git_object_store_loss (restore from the origin mirror, re-add the same paths), never `git reset`;
  unrecovered = STOP. Every commit message ends with the two trailer lines
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` and
  `Claude-Session: https://claude.ai/code/session_01H6y48SjmvkBXce68DiJEtU`. Never push (push only on Carter's own
  word, relayed by the orchestrator; not in this plan).
- Cite code by quote + unique context, never by line number alone (the review's line numbers are pointers only).
- Forbidden: any SuSiE / coloc fit on real data (no GWAS fit, no QTL fit, no pilot re-run, no production fire); any new or
  changed file under data/r4/results; any change to manifests/prelock_pilot_fits.tsv, data/r4/legacy_code/* or
  manifests/legacy_code_sha256.tsv; OSF; push; lock; any value change in config/ta_r4/* (locked: false;
  confirmatory.n_regions_min 7) or config/susie_policy.yaml / config/pipeline.yaml; an executor writing or editing a Carter
  reply / decision file or anything under signoffs/; re-asking an answered question. Allowed locked-tree edits (pre-lock)
  are exactly the F1–F3 source files in files_modified; any other LOCKED_PATHS change = STOP.
- Keep edits simple; rationale in commit messages, not in code or DRAFT prose.

**Facts measured at HEAD 8d3270b6 (2026-12-06; Range A re-measures each into `$QD/citations_15_9d.tsv`).**
- Git: HEAD == 8d3270b6 (the decision record; parent f39c4452 = the pre-lock review). origin/m3-W2-aou-deltas ==
  f39c4452 (the review commit IS pushed; 8d3270b6 is local only). HANDOFF `resume_on_reconnect[0]` still says "origin/
  m3-W2-aou-deltas at 636e7e34… the W4a pre-lock review records commit after 636e7e34 NOT pushed": stale; Range A
  corrects it from `git ls-remote`. HANDOFF.json round-trips today: `read() == json.dumps(h, indent=1,
  ensure_ascii=False) + "\n"`. `git status --porcelain` shows ` M .planning/config.json` and ` D` for the two
  data/processed files (never staged).
  15.9c FULL: `$QC/full_15_9c.xml` = 3,200 = 3,147 P / 53 S / 0 F. R_CODE_REF in tests/m3/test_source_freeze_pins.py =
  "fdb5e863". DRAFT sha256 7e0d04323e4d594b493b217b93c2226b5868c919d066061ceb7d04ef5ab9968c (77,845 B).
- HANDOFF: `ta_r4_w4a_prelock_review_2026_12_06.open_for_carter` lists the 9 keys W4aPL_F1_L_saturation_matrix,
  W4aPL_F2_panel_bytes_unverified_sim_qtl, W4aPL_F3_post_lock_provenance_unbound, W4aPL_D1_susie_mean_N,
  W4aPL_D2_sim_causal_sampling, W4aPL_D3_sim_rates_pooled_over_regions, W4aPL_D4_e7_flipped_share_weighting,
  W4aPL_D5_815_vs_820_denominator, W4aPL_D6_signflip_symmetry_assumption. None is a production_blockers key.
- **F1, run_susie_rss.R.** `regularize_ld <- function(R, eps = 1e-4) {` `R_reg <- R + diag(eps, nrow(R))`
  `(R_reg + t(R_reg)) / 2`; in `run_susie_with_ladder`: `fit1 <- tryCatch(susie_call(R, max1)`, `fit2 <- tryCatch(susie_call(R, max2)`,
  `R_reg <- regularize_ld(R, eps)`, `fit3 <- tryCatch(susie_call(R_reg, max2)`, `return(list(fit = fit3, status = "converged_regularized"))`,
  `fit_keep <- fit3 %||% fit2 %||% fit1` → `list(fit = fit_keep, status = "non_converged")`. So a non_converged fit keeps
  fit3 (fitted on R_reg) whenever fit3 did not error; the JSON does not record which. After the ladder: `R_cs <- R`
  (before the ladder call), identity branch `R_cs <- diag(nrow(subset))`, `cs <- fit$sets`;
  `N_PURITY <- if (exact_purity) nrow(R_cs) else 100`; the sweep
  `susieR::susie_get_cs(fit, Xcorr = R_cs, coverage = COVERAGE, min_abs_corr = macor, n_purity = N_PURITY)` over
  `MIN_ABS_CORR_SWEEP` (0.1, 0.5, 0.9) and `n_cs_default` with `min_abs_corr = MIN_ABS_CORR_DEFAULT` →
  `l_saturated <- isTRUE(n_cs_default >= L_DEFAULT)`. Coverages: the fit runs with `coverage = opt$\`credible-set\` %||% COVERAGE`
  (ladder policy `cov_ <- policy$coverage`), the sweep with `coverage = COVERAGE` where
  `COVERAGE             <- policy$susie$coverage             %||% 0.95`; `MIN_ABS_CORR_DEFAULT <- policy$susie$min_abs_corr_default %||% 0.5`;
  `LD_REG_EPS           <- policy$susie$ld_regularization_eps %||% 1e-4` (the ladder's `eps  <- policy$ld_regularization_eps`
  receives it via `ld_regularization_eps = LD_REG_EPS`). `mean_n <- suppressWarnings(mean(as.numeric(subset$N), na.rm = TRUE))`
  is passed to the ladder (`n = mean_n`) and is NOT written to the fit JSON. The JSON is written by
  `write(toJSON(result, auto_unbox = TRUE, pretty = TRUE, na = "null"), file = opt$output)` (jsonlite default digits = 4).
  Variant cap: commands.py `SUSIE_MAX_VARIANTS = 16000`; a fit above it exits before fitting
  (`if (nrow(subset) > SUSIE_MAX_VARIANTS) {`). Largest panel n_var (manifests/panels_*.tsv): EUR_ukb337k_r4 35,673,
  AFR661 21,468, AFR504 21,302 (all above the cap, so fits there are at most 16,000 variants), EUR_1kg_r4 /
  EUR_identity_r4 / legacy_repro 15,236 (the largest panel at or below the cap). Other post-fit uses of R (`coloc:::annotate_susie(fit, snp_names, R)`,
  `susieR::kriging_rss(z = subset$z, R = R, n = mean_n)`, `susieR::estimate_s_rss(z = subset$z, R = R, n = mean_n)`) are
  panel-matrix diagnostics, NOT set recounts; they stay on R. config/susie_policy.yaml `ld_regularization_eps: 1.0e-4`,
  `min_abs_corr_sweep: [0.1, 0.5, 0.9]`, `L: 10`. config/pipeline.yaml `default_mem_mb: 8000`.
- **susieR 0.14.2 (RS and RJ) — why the fix must normalize.** (These quotes are checked by
  `deparse(susieR::susie_rss)`, `deparse(susieR::susie_suff_stat)` and `print(susieR:::muffled_cov2cor)` under RJ, banked
  in `$QD/susier_deparse.txt` — NOT by grep, the package source is not in the repo.) `susie_rss` with n: `XtX = (n - 1) * R`; without n: `susie_suff_stat(XtX = R, …, n = 2`, i.e. XtX = R. Then
  `susie_suff_stat`, whose sets are `if (any(!(diag(XtX) %in% c(0, 1)))) { s$sets = susie_get_cs(s, coverage = coverage,
  Xcorr = muffled_cov2cor(XtX), …` else `Xcorr = XtX`. `get_purity` uses `abs(get_upper_tri(Xcorr[pos, pos]))` (off-diagonal
  only; a singleton → c(1, 1, 1)) and subsamples `pos = sample(pos, n)` when a set has more than n_purity members. R_reg's
  off-diagonals EQUAL R's (only the diagonal is 1 + eps), so passing raw R_reg as Xcorr changes nothing; the retained
  fit's own sets were filtered on `muffled_cov2cor(XtX)` where, with n passed, susie_suff_stat (default `standardize = TRUE`) first ran
  `dXtX = diag(XtX)`, `csd = sqrt(dXtX/(n - 1))`, `csd[csd == 0] = 1`, `XtX = t((1/csd) * XtX)/csd` on XtX = (n - 1) * R_reg and set
  attributes `d` / `scaled:scale`; with no n, susie_rss calls `susie_suff_stat(XtX = R, … n = 2, …, standardize = FALSE` so
  XtX = R_reg unscaled (attributes still set). Checked under RJ (deparse + a trace capture of the Xcorr argument,
  scratch n1check.R): the standardized form gives values identical to susie's Xcorr; `cov2cor((n - 1) * R_reg)` differs by
  up to 2.2e-16 in most entries, so it is NOT the form to use;
  `muffled_cov2cor` is `withCallingHandlers(cov2cor(x), …)` (only a warning muffled). Off-diagonals are R_ij / (1 + eps)
  up to rounding. A set flips at threshold m only if a member pair has m ≤ |R_ij| < m(1 + eps). susie_call passes no
  min_abs_corr, so fit3's own sets used the susie_suff_stat default `min_abs_corr = 0.5` (`formals`, RJ) and
  `n_purity = policy$n_purity` when set, else the default 100. measure_fit_eligibility.py's exact-purity R (inside
  `_EXACT_R`) has, as three separate lines, `creg <- function(R) {  # cov2cor(sym(R + eps I)); …`,
  `  diag(R) <- diag(R) + eps` and `  stats::cov2cor((R + t(R)) / 2)` (citation check: each line by `grep -nF`, and the
  three consecutive, by a multi-line Python check), with candidates `regularized` /
  `panel_fallback` for non_converged fits (`non_converged = c("regularized", "panel_fallback")`); its manifest
  proxy_asthma_pilot_fits_sha256.tsv has one non_converged fit scored `regularized`.
- Existing fits (read-only counts at f39c4452; Range A re-measures): pilot JSONs in manifests/prelock_pilot_fits.tsv
  (data/r4/measure_asthma_fix/…): non_converged 65 by the planner's count (the plan checker counts 67 pilot JSONs; Range A re-measures and records the
  true count, a difference is not a STOP) (A3_1kg_newcat 2, A3_1kg_oldcat 2, bmi_determinism 15,
  determinism_rerun_oldcat 2, proxy_asthma_repro_routeC 1, repro_routeC_newcat 22, repro_routeC_oldcat 21),
  converged_regularized 0. data/r4/results: repro_routeC 22 non_converged (CURRENT_SCRIPT), repro_routeL 22
  (LEGACY_SCRIPT), repro_sh2b3_r2 3 (R2_SCRIPT), repro_k2d_* 0; converged_regularized 0 anywhere. No A3_1kg /
  A2_identity / AFR production fit exists. arms.py: repro_routeC and repro_k2d_routeC use CURRENT_SCRIPT;
  repro_routeL / repro_k2d_routeL use `LEGACY_SCRIPT = "data/r4/legacy_code/run_susie_rss_3dd76df.R"` (its sweep uses
  `Xcorr = R` too; frozen reproduction code, NOT changed); repro_sh2b3_r2 uses R2_SCRIPT.
- Consumers of L_saturated / min_abs_corr_sweep: estimands.py fit frame (`"L_saturated": d.get("L_saturated")`,
  `"min_abs_corr_sweep"`), `estimands.min_abs_corr_sweep`, run_aggregation `t["min_abs_corr_sweep"]`, E4 table columns;
  src/snakemake/scripts/susie_qc_aggregate.py, filter_finemap_summary.py and src/R/figures/* (earlier pipeline). The
  JSON `credible_sets` come from `fit$sets` (unchanged by F1).
- simulate_coloc_r4.R parses `%||%`, `regularize_ld` and `run_susie_with_ladder` out of the frozen file
  (`frozen_functions <- function(path = FROZEN_SCRIPT, want = c("%||%", "regularize_ld", "run_susie_with_ladder")) {`) and uses only
  `lo$fit` / `lo$status`; an added list element is inert there.
- Freeze pins on run_susie_rss.R: tests/m3/test_source_freeze_pins.py (`R_CODE_REF = "fdb5e863"`,
  `test_run_susie_rss_whole_file_code_is_frozen`, `test_run_susie_rss_symbol_code_is_frozen`, K3 historical refs that
  "MUST stay" fixed); tests/m3/test_finemap_receipt_early_exit.py `test_run_susie_rss_r_is_still_frozen_at_its_pin`;
  tests/m3/test_qtl_coloc_allele_join.py `test_run_susie_rss_code_is_frozen`; tests/m3/test_source_freeze.py. 15.9b
  re-pinned R_CODE_REF in its own commit (PINS red window recorded). manifests/legacy_code_sha256.tsv pins the 3dd76df
  copy (62fbe9da…); env lock manifests/env_lock_r_coloc_job.tsv (no package change in this plan).
  DECISIONS.md D-28 lifts: 11-03, 11-04, 11-17, 11-20, 12-01, 12-03 (the new DEC carries no ordinal).
- **F2.** run_qtl_group_r4.py: `INPUT_MANIFESTS = (verify_inputs.QTL_HARMONIZED, verify_inputs.SUMSTATS, verify_inputs.CATALOGS)`;
  `group_inputs` = harmonized QTL files + GWAS sumstats + (allele-join arms) catalogs; `run_group` calls
  `verify_inputs.verify(group_inputs(qtl_arm, rows), INPUT_MANIFESTS)` for every QTL arm (QTL_legacy included). 15.9c's
  src/python/prelock_tools/measure_qtl_none_statuses.py measure_group calls
  `verify_inputs.verify(G.group_inputs(qtl_arm, rows), G.INPUT_MANIFESTS, repo=repo)` and then the panel separately,
  `verify_inputs.verify([paths.panel_path(fa, region, ANC)], [paths.panel_manifest_path(fa, ANC)], repo=repo)`; its tests
  (test_measure_qtl_none_statuses.py `_group`, the ValueError guard case) depend on group_inputs as is; qtl_command
  passes `"--ld-matrix", paths.panel_path(fa, reg, ANCESTRY)`. commands.py: `_verify` returns `["true"]` unless the arm's
  stage is production; `coloc_verify_command` verifies the two sumstats only; `coloc_command` passes `--ld-panel` for modes
  susie and A1_matched, not A1_allvars. ta_r4_sim.smk shell `{params.gate}` then `{params.cmd} > {log} 2>&1` (no verify);
  inputs `data/r4/ld/{R4_SIM['fit_panel']}/{w.region}.rds` and `data/r4/ld/{R4_SIM['gen_panels'][w.gen]}/{w.region}.rds`;
  simulation.yaml `fit_panel: EUR_1kg_isect_r4`, `gen_panels: {gen_1kg: EUR_1kg_isect_r4, gen_ukb: EUR_ukb337k_isect_r4}`.
  paths.panel_manifest_path: `f"{MAN}/panels_{d}.tsv"` (legacy_repro AFR special case). Panel manifests have `path` +
  `sha256` columns (verify_inputs-readable; 15.9b FINAL uses them). run_coloc_pair_r4.R `check_fit_panel`:
  `rec <- d$ld_file_declared %||% d$ld_matrix` … `normalizePath(rec) != normalizePath(panel_path)` → `fail("FIT_PANEL_MISMATCH", …)`
  (path only). run_aggregation `_verify_final_inputs` (15.9b) verifies panels / sumstats / catalogs at FINAL only.
- **F3.** job_guard.check: `r4_lock_gate.check_lock_gate(Path(repo), "production")` first; on success writes
  `(out / f"{job}.{label}.json").write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")` BEFORE the job's command
  runs; the record has no lock_sha, exec_sha, outputs or completion status. commands: `GUARD_RECORD_DIR = "data/r4/logs/job_guard"`,
  `job_label(rule, wildcards)` = `<rule>.<k=v_…>`, `gate_command(stage, …)` (repro → `["true"]`). r4_lock_gate
  `read_lock_sha(repo)`, `LOCK_RECORD_REL`. Production rule shells start `set -euo pipefail` then `{params.gate}`
  (finemap: verify, check, receipt, fit, validate, then a `|| true` diagnostic line; coloc; qtl group / aggregate / tiers;
  sim). r4_qtl_group writes per-row JSONs (`out = Path(odir) / f"{rid}.json"`, one per `group_rows(...)` id) and
  `--done {output}` (`r4qtl.done_path(...)`), whose content is only
  `Path(a.done).write_text(json.dumps({"methods": counts, "n_rows": sum(counts.values())}) + "\n")` (no paths);
  test_qtl_failed_row_exit.py compares those bytes old vs new (`files["DONE"] = Path(done).read_bytes()`). QTL_legacy is
  `"QTL_legacy": {"fit_arm": "repro_routeL"` and ta_r4_qtl.smk says "QTL_legacy in repro_routeL: repro", so its
  group / aggregate / tier outputs are repro-stage files, and FINAL reads them (run_aggregation docstring "the QTL_legacy
  tier table by explicit path"; `QTL_ARMS = ("QTL_A3", "QTL_A2", "QTL_legacy")`; `QTL_TIERS`, `QTL_SUMMARY`;
  `_qtl_coverage`) plus the QTL_A3 row JSONs (`qdir = Path(repo) / QTL_JSON_DIR` … `rglob("*.json")`). run_aggregation FINAL:
  `estimands.output_status(repo)` (current-state: lockable configs locked, W4a-T3 sign-off, offline gate) → coverage →
  `_qtl_coverage` → `_fit_gaps` (presence only) → kriging → cross-purity plan / `_verify_final_inputs` → `_Guard` →
  build_tables. E7 reads repro results only through committed manifests (known_answer_W3a.tsv, known_answer_sh2b3.tsv,
  fit_cs_json_vs_rds.tsv, all in LOCKED_PATHS) plus the QTL arms' summary / tier tables.
  Fixtures: tests/ta_r4/fixtures/final_inputs.py `write_final_inputs(repo)` runs before `write_fixture_lock`;
  test_run_aggregation `final_repo` runs `write_final_inputs(repo, **inputs)`, `write_fixture_lock(repo)`, then
  `_write_sim(repo)  # the lock commit rewrote simulation.yaml`; tests that mutate a final_repo afterwards include
  test_kriging_error_retained.py (`_set_d3(repo, FIT, …)`) and test_expected_fit_inventory.py (`(repo / FIT).write_text(` and
  the RDS `.unlink()`); test_kriging_all_fits_and_aggregation_guard `guarded_repo`;
  tests/ta_r4/test_snakemake_toy_e2e.py (r4_heavy; production rules under a fixture lock + sign-off).
- **D1–D6** (review rows, verified by the executor in 636e7e34's disposition): D1 `mean_n <- suppressWarnings(mean(as.numeric(subset$N), na.rm = TRUE))`
  after the LD subset / orientation step, passed as n; D2 `choose_causal`: H4 `c1 <- sample.int(m, 1L)`, H3
  `k <- sample.int(nrow(pairs), 1L)` over `qualifying_pairs` ("Ordered (c1, c2), c1 != c2"), per replicate after
  `set.seed(seed)`; D3 `e8_simulation_rates` "pooled over regions", `groupby(["arm", "method", "scenario", "gen_panel"])`;
  D4 E7 `for (reg, anc), g in a3.groupby(["region_safe", "ancestry"])` summing `ld_allele_exact` / `ld_allele_flipped` over
  the region's A3 trait fits; D5 "changing 35 (fit, variant) pairs in 31 of 815 production fits" is the approved
  Q-158DISC sentence (`data/r4/tmp/w3f/q158/disc_sentence_15_8f4.txt`), expected_fits inventory 820 = 815 admissible + 5
  exploratory A3_ukb HLA_6p21; D6 `def region_signflip(d_by_region, *, exact_max_k, B, seed)`.
- DRAFT anchors (Range A records each quote, unique): (k) "a three-step ladder (max_iter 100; retry at max_iter 200, which
  current code honours; then ridge-regularized R with ε = 1×10⁻⁴), fits still non-converged retained and flagged,
  min_abs_corr 0.5 (sweep 0.1/0.5/0.9 reported)"; (e) E4 "L saturation (at least L = 10 credible sets after the
  min_abs_corr 0.5 purity filter)"; (e) E7 "flipped share = flipped / (exact + flipped) per region on the fine-mapping
  side"; (g) "share of replicates with S ≥ 0.8 per arm, method, scenario and generation panel"; the sign-flip test
  sentence; the (c) in-job checksum sentence; the status paragraph "Production-arm fits run only after the lock, through
  the lock gate described in the status paragraph above."

**Design (planner; Range A's DEC records it).**
- D5 reading (no Carter question by default): D5 is not in Carter's selected option. The approved Q-158DISC sentence
  stays as approved: 815 is the admissible-fit denominator of that measurement (manifests/w3f_fit_eligibility_eafqc.tsv,
  815 rows) and (e) names the 5 exploratory A3_ukb HLA_6p21 fits elsewhere. Range A checks the one fact that could make the
  sentence inaccurate: whether any of the 5 exploratory fits reads an input with an EAF-QC removal inside its window
  (the 15.8f4 counting logic, first reproducing 35 pairs / 31 of 815, then on the 5 fits). 0 → recorded, no question.
  > 0 → Q-159DD5 at the wording checkpoint (separate question; the executor proposes, Carter decides).
- F1 measurement (no fit). Module `prelock_tools/measure_l_saturation_matrix.py` + `l_saturation_matrix.R`, outside
  LOCKED_PATHS, run under RJ. Scope: every fit JSON with convergence_status ∈ {converged_regularized, non_converged}
  (with or without `;identity_fallback`) among manifests/prelock_pilot_fits.tsv and `data/r4/results/repro_*/**` (read
  only). Per fit: (1) load the JSON and the adjacent `.fit.rds` (both sha256-recorded before and after); (2) candidate
  sets, two kinds, each `susieR::susie_get_cs(fit, coverage = …)` without Xcorr (no purity filter): SWEEP candidates with
  coverage = COVERAGE of the policy the fit ran under (`policy$susie$coverage`, default 0.95; the policy file and its
  hash from the fit's recorded inputs) — the candidates the sweep and L saturation filter; KEPT-MATRIX candidates with
  the fit's own coverage (`opt$credible-set` from its recorded argv, else COVERAGE), filtered at the susie default
  min_abs_corr 0.5 and n_purity = the ladder policy's n_purity (else 100) — the candidates fit$sets came from; (3) map the candidates' member names to panel rows with measure_fit_eligibility's
  name resolution (import its R text / functions; measure_fit_eligibility.py itself is NOT edited), panel = the JSON's
  `ld_file_declared` (else `ld_matrix`), and build R_fit (members only; symmetrized, unit diagonal, as the script does);
  identity / ld_overlap_zero fits → label `identity` (unaffected by construction); (4) kept matrix: `regularized` if
  converged_regularized; for non_converged, the candidate (`regularized` = creg(R_fit), `panel_fallback` = R_fit) whose
  purity filter at the recorded min_abs_corr reproduces `fit$sets$cs` exactly (both → `ambiguous`, which is only
  possible when no member pair is in a window, i.e. unaffected); (5) n_purity = nrow when the fit ran with exact purity
  (from its recorded argv / inputs record; unknown → treated as subsampled); (6) OLD = sweep + L_saturated recomputed with
  Xcorr = R_fit (the script's R_cs) at MIN_ABS_CORR_SWEEP and MIN_ABS_CORR_DEFAULT with COVERAGE, NEW = the same with
  Xcorr = creg(R_fit) when the kept matrix is `regularized`, else R_fit (mean_n is not in the JSON, so NEW cannot use the
  (n - 1) * R_reg form; the two agree up to rounding, covered by the ulp band below); (7) window test: any member pair of
  any SWEEP candidate set with m ≤ |R_ij| < m(1 + eps) for m ∈ {0.1, 0.5, 0.9} or m = MIN_ABS_CORR_DEFAULT; a pair within
  1e-12 · m of either window bound → verdict `possibly_affected_ulp` (counts toward the Q-159DF1 trigger). Verdicts: `unaffected_proven` (no window hit; NEW ≡ OLD by construction), `affected` (exact
  OLD ≠ NEW in L_saturated or any sweep row), `possibly_affected_rng` (window hit only inside a set larger than n_purity
  under subsampling), `not_measurable:<why>` (unmapped names, missing RDS / panel / input). Fidelity: OLD is serialized
  with the script's own serializer settings (`jsonlite::toJSON(x, auto_unbox = TRUE, na = "null")`, default digits 4, as
  at the script's write line) and compared with the fit JSON's `min_abs_corr_sweep` (n_CS, cs_sizes, cs_pip_sum) and
  `L_saturated` re-serialized the same way (so 4-digit rounding of cs_pip_sum cannot cause a false FAIL). Blocking for
  CURRENT_SCRIPT fits (`arms.CURRENT_SCRIPT`) whose sweep sets are all exact (size ≤ n_purity or exact purity): any
  mismatch = STOP (the measurement does not reconstruct the script's matrix). LEGACY_SCRIPT and R2_SCRIPT fits are
  measured and their fidelity recorded for information only (show.md), never fixed and never a STOP.
  **Not a fit:** the only susieR calls are `susie_get_cs` / `in_CS` / `get_purity` on saved fit objects (post-hoc, no
  IBSS iteration; the same calls measure_fit_eligibility ran on pilot fits in 15.7f / 15.7h); a wrapper asserts
  `susieR::susie`, `susie_rss`, `susie_suff_stat` and `coloc::runsusie` are never entered (stubs that quit 97 if called;
  sentinel test). No file under LOCKED_PATHS or data/r4/results is written.
- F1 code (Carter: "Fix F1"). `run_susie_with_ladder` returns `list(fit = …, status = …, regularized = <lgl>)`:
  TRUE for converged_regularized and for non_converged when fit3 is not NULL; FALSE otherwise (fit_keep from fit2 / fit1 /
  NULL). After each ladder call, with M = that ladder's R (main path: R; identity fallback path: diag(nrow(subset))) and
  `n_ok` = the same test susie_call applies (`!is.null(mean_n) && !is.na(mean_n) && is.finite(mean_n)`):
  if `isTRUE(ladder_out$regularized)`: `M_reg <- regularize_ld(M, LD_REG_EPS)`; if n_ok,
  `XtX <- (mean_n - 1) * M_reg; csd <- sqrt(diag(XtX) / (mean_n - 1)); csd[csd == 0] <- 1; R_cs <- stats::cov2cor(t((1 / csd) * XtX) / csd)`
  (susie_suff_stat's own standardize steps, from the RJ deparse: `dXtX = diag(XtX)`, `csd = sqrt(dXtX/(n - 1))`,
  `csd[csd == 0] = 1`, `XtX = t((1/csd) * XtX)/csd`, then `muffled_cov2cor(XtX)`), else `R_cs <- stats::cov2cor(M_reg)`;
  otherwise `R_cs <- M`. Built step by step with `rm(XtX, M_reg); gc()` after R_cs is formed so no more than one extra
  p × p temporary is live at a time. `muffled_cov2cor` differs from `stats::cov2cor` only by a muffled warning, and
  the attributes susie attaches (`d`, `scaled:scale`) do not enter get_purity, so values and dim equal susie's Xcorr;
  T-F1h pins `identical(c(a), c(b)) && identical(dim(a), dim(b))` (attributes stripped). If that fails on any fixture, the executor records max |difference| and whether any sweep count differs in the DEC
  and STOPs for the orchestrator before committing. Identity path: off-diagonals stay 0, so purity and the JSON are
  unchanged (T-F1e). Same function and eps as the ladder (no new constant). No new JSON key (so a
  fit the change cannot affect is byte-identical). Nothing else in the file changes; kriging, estimate_s and
  annotate_susie stay on R. LEGACY_SCRIPT untouched. Rejected alternatives (recorded in the DEC): Xcorr = raw R_reg (a
  no-op, see the susieR fact); scaling min_abs_corr by (1 + eps) (correct for the sweep's counts but not "the matrix the
  fit used"); deriving only L_saturated from fit$sets (leaves the sweep on the other matrix).
- F2 code (Carter: "Fix F2"; reuse verify_inputs and the panel manifests, as FINAL does).
  (a) QTL: `group_inputs` UNCHANGED (15.9c's measure_qtl_none_statuses.py and its tests depend on it). New
  `panel_inputs(qtl_arm, rows)` = sorted distinct `paths.panel_path(fit_arm(qtl_arm), region, ANCESTRY)` over the rows'
  regions; new `input_manifests(qtl_arm)` = INPUT_MANIFESTS + `(paths.panel_manifest_path(fit_arm(qtl_arm), ANCESTRY),)`;
  `run_group` verifies `group_inputs(qtl_arm, rows) + panel_inputs(qtl_arm, rows)` against `input_manifests(qtl_arm)` in
  one `verify_inputs.verify` call, before any row runs (all three QTL arms, as today). INPUT_MANIFESTS kept.
  (b) Coloc: `coloc_verify_command(arm, row, mode)` adds, for modes that pass `--ld-panel` (susie, A1_matched), the panel
  `paths.panel_path(arm, reg, anc)` with `paths.panel_manifest_path(arm, anc)` (production only, via `_verify`).
  (c) Simulation: `commands.sim_verify_command(fit_panel, gen_panel)` = verify_inputs on both panels against
  `f"{paths.MAN}/panels_{<parent dir name>}.tsv"` for each; ta_r4_sim.smk gains `verify` param and the shell line
  `{params.verify} > {log} 2>&1` between gate and command (the command then appends to the log: `>> {log} 2>&1`);
  simulate_coloc_r4.R unchanged.
  (d) run_coloc_pair_r4.R `check_fit_panel`: after the path check, the fit's LD receipt (the receipt path the fit rule
  writes — `paths.ld_receipt_json` naming, derived from the fit path) must exist and its `sha256` must equal
  `digest::digest(file = panel_path, algo = "sha256")` (hashed once per distinct panel per job), else
  `fail("FIT_PANEL_MISMATCH", …)` naming expected and observed sha256. Range A records which callers (production rules,
  toy e2e, test fixtures, repro rules) reach check_fit_panel and whether each has a receipt; a production caller without a
  receipt = STOP.
  Not in scope (recorded in the DEC, shown in show.md): writing the verified digest into job outputs (the review's
  second suggestion); Carter's option names verification only.
- F3 code (Carter: "Fix F3"). (a) job_guard.check's record gains `lock_sha` (`r4_lock_gate.read_lock_sha(repo)`) and
  `exec_sha` (`git rev-parse HEAD`), additive keys. (b) New `job_guard.done(repo, *, environ, record_dir, label, outputs,
  stage)` and CLI `python -m ta_r4.job_guard done --stage production|repro --record-dir D --label L --output F …
  [--outputs-from FILE]`: production requires the guard record `<job>.<label>.json` of the same SLURM_JOB_ID, whose
  lock_sha == read_lock_sha(repo) now and exec_sha == HEAD now, and re-runs the lock gate; repro requires no guard record
  and records lock_sha / exec_sha as found (null when no lock record). Every output must exist as a regular file whose
  `Path(repo, out).resolve()` lies under `(Path(repo) / "data/r4/results").resolve()` (data/r4 is a symlink to /rs1, so
  both sides are resolved before `is_relative_to`). `--qtl-group QTL_ARM REGION SOURCE QTD --manifest M [--out-dir D]` (the rule passes `--manifest {input.manifest}`, i.e.
  `r4harm.MANIFEST`, the same file the group runner read; T-F3d asserts the rendered value) makes done enumerate the group's
  outputs itself through a new `run_qtl_group_r4.group_outputs(qtl_arm, region, source, qtd, manifest=MANIFEST,
  odir=None)` = sorted `{odir}/{qtl_row_id}.json` for the ids `group_rows(...)` returns, plus the group's done file;
  each must exist (the runner only writes its done file when every row succeeded and coverage passed). Chosen over
  listing paths in the done file because the runner's outputs, including the done-file bytes that
  test_qtl_failed_row_exit.py compares, stay byte-identical. Writes `<job>.<label>.done.json` = {stage, label, slurm_job_id, lock_sha, exec_sha,
  guard_record_sha256 (production), status "success", outputs: sorted [{path, sha256, size}]} (indent 2, sort_keys,
  trailing newline, like check). (c) `commands.done_command(stage, label, outputs, qtl_group=None)` returns the real
  `python -m ta_r4.job_guard done --stage <stage> …` argv for BOTH stages (production and repro; never `["true"]`), so
  QTL_legacy's repro-stage r4_qtl_group / r4_qtl_aggregate / r4_qtl_tiers jobs in the repro_routeL invocation leave done
  records; every rule whose outputs FINAL reads (Range A inventory: finemap json / rds / receipt, coloc pair json, qtl
  group per-row JSONs via `--qtl-group`, qtl aggregate summary / tierable, qtl tiers gwas / tiers / sweep, sim tsv, and
  any other the inventory finds), in whichever stage it runs, appends `{params.done}` as the LAST command line, after the job's command and before the finemap
  diagnostic `|| true` line (under `set -euo pipefail` it runs only after success). (d) FINAL:
  `run_aggregation._provenance_problems(repo, files)` where `files` = `final_result_files(repo, …)`, the set of files under
  data/r4/results that FINAL reads, built from the same functions FINAL uses (inventory fits JSON + RDS, coloc ids → paths,
  QTL summary / tier tables / QTL_A3 docs, simulation cells). For each file: a done record listing it whose sha256 ==
  the file's sha256 now, status success; for a production record also lock_sha == read_lock_sha(repo),
  `git merge-base --is-ancestor <lock_sha> <exec_sha>` true, and its guard record present with sha256 ==
  guard_record_sha256. For a repro-stage record (QTL_legacy's files, and any other repro file the inventory finds):
  stage repro, status success and matching bytes (repro jobs run without the lock gate by design; disclosed; no FINAL
  exemption — a repro file without a record is a problem like any other). In DRAFT mode the lock record may be absent:
  `_provenance_problems` then treats the current lock as None (no `read_lock_sha` exception escapes), reports production
  records as "no lock record to bind", and never raises. Problems (first 20 named) → DRAFT prints them and continues; FINAL exits 3, nothing written, checked after `_fit_gaps` / kriging and before the
  cross-purity plan. A set-equality test pins `files` == the set of data/r4/results paths FINAL actually opens on the
  fixture (instrumented open / read_csv / json / readRDS wrappers).
  Fixtures: `final_inputs.write_provenance_records(repo)` (NEW function in the existing helper) writes guard + done records
  (production stage; QTL_legacy files as repro-stage records) for every fixture result file present at the call
  (lock_sha = the fixture lock, exec_sha = HEAD). It is the LAST step of final_repo, after `_write_sim(repo)` (which
  rewrites the sim files after the lock commit), and the last step of guarded_repo (declared). Tests that mutate result
  files after final_repo (test_kriging_error_retained.py, test_expected_fit_inventory.py, and any other the Range A
  fixture inventory finds) call `write_provenance_records(repo)` again right after their mutation and keep their original
  assertion unchanged (declared). DRAFT-mode and pre-lock fixtures need no record (unchanged). The toy e2e
  runs the real done step under the fixture lock; one new heavy id asserts one success done record per target with
  matching sha256.
- Wording (Range F): one passage per item, placed after its anchor, plain, names and numbers read from code / config
  (eps from config/susie_policy.yaml; sweep values; groupby columns; the done-record fields). D1 in (k) after the ladder
  sentence; D2 and D3 in (g); D4 in (e) after the E7 flipped-share definition; D6 after the sign-flip sentence; F1 in
  (k) / (e) E4 (purity filter, sweep and L saturation on the retained fit's correlation matrix: the ridge-regularized R
  rescaled to unit diagonal when the third step's fit is retained); F2 after the (c) in-job checksum sentence (QTL,
  simulation and colocalization jobs verify LD-panel bytes against the panel manifests; colocalization also against
  the fit's LD receipt); F3 after the status-paragraph anchor (FINAL refuses a result without a successful post-lock
  job record matching its bytes); if Q-159DF1 = Disclose, one F1 sentence naming the affected pre-lock fits (counts from
  the committed manifest) as computed with the panel matrix. No rationale; approved passages untouched.
</context>

<interfaces>
From src/legacy/region_analysis/scripts/run_susie_rss.R:
```r
regularize_ld <- function(R, eps = 1e-4)          # R + eps I, symmetrized
run_susie_with_ladder <- function(z, R, policy, n) # -> list(fit, status)  [15.9d: + regularized]
# main flow: R_cs <- R; ladder_out <- run_susie_with_ladder(z = subset$z, R = R, policy = ladder_policy, n = mean_n)
# identity fallback: R_cs <- diag(nrow(subset)); ladder_out <- run_susie_with_ladder(z = subset$z, R = diag(nrow(subset)), ...)
```
From src/python/ta_r4/measure_fit_eligibility.py: `_EXACT_R` (R text: `pinned`, `comp`, `check`, `creg`, name resolution),
`def regularization_eps(policy_path, repo=".") -> float`, `def credible_set(arm, repo=".") -> float`,
`def _exact_fit_states(rscript, docs, where, repo, policy_path, fits_tsv, pilot)` (pattern to reuse; do not edit).
From src/python/ta_r4/verify_inputs.py: `def verify(files, manifests, repo=".") -> None` (InputIntegrityError);
`SUMSTATS, CATALOGS, QTL_HARMONIZED`; `def sha256_file(path) -> str`.
From src/python/ta_r4/run_qtl_group_r4.py: `INPUT_MANIFESTS`; `def group_inputs(qtl_arm, rows) -> list`;
`def run_group(qtl_arm, region, source, qtd, manifest=MANIFEST, odir=None, run=subprocess.run)`; `def fit_arm(qtl_arm)`;
`ANCESTRY`; `def done_path(qtl_arm, region, source, qtd)`.
From src/python/ta_r4/commands.py: `GUARD_RECORD_DIR`; `def job_label(rule, wildcards)`; `def gate_command(stage, arm=None,
config=None, label=None, *, blas_pinned=None)`; `def rule_gate(workflow, rule, stage, arm, config, wildcards)`;
`def _verify(arm, manifests, files)`; `def verify_command(arm, trait, ancestry, region_safe)`;
`def coloc_verify_command(arm, row, mode)`; `def coloc_command(arm, row, p12_key, mode)`.
From src/python/ta_r4/job_guard.py: `def check(repo, arm, digest, *, environ, cpuinfo, record_dir, label, blas_pinned,
blas_probe=None, r_blas_probe=None)`; `def main(argv=None) -> int` (subcommand `check`).
From src/python/ta_r4/r4_lock_gate.py: `LOCK_RECORD_REL`; `def read_lock_sha(repo) -> str`; `def check_lock_gate(repo_root, stage)`;
`LOCKED_PATHS`; CLI `python -m ta_r4.r4_lock_gate paths`.
From src/python/ta_r4/run_aggregation.py: `def run_aggregation(repo, out_dir, *, draft=False, purity_runner=…, guard_runner=…) -> int`;
`def _fit_gaps(repo, fits, missing, extra)`; `def _qtl_coverage(repo)`; `def _cross_purity_plan(repo, fits)`;
`def _verify_final_inputs(repo, plan)`; `QTL_SUMMARY`, `QTL_TIERS`, `QTL_JSON_DIR`.
From src/python/ta_r4/paths.py: `panel_path(arm, region_safe, ancestry=None)`, `panel_manifest_path(arm, ancestry)`,
`fit_json`, `fit_rds`, `ld_receipt_json`, `coloc_json`, `MAN`, `R4`.
From src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R: `check_fit_panel <- function(fit_path, panel_path, label)`; `fail(code, fmt, ...)`.
From tests/ta_r4/fixtures/final_inputs.py: `write_final_inputs(repo)`; from make_fixture_repo.py: `write_fixture_lock(repo, *, locked=True) -> str`.
</interfaces>

<tasks>

<!-- ============================== RANGE A ============================== -->

<task type="auto">
  <name>Task 1 (Range A): preconditions; gate_159d.sh (decision record + 15.9c records); inventories (F1 sites and fits, F2 panel coverage and bytes, F3 read set / rules / fixtures, pins, D5 check, DRAFT sites); DECs; "15.9d executing"; plan commit</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-prelock-review-fixes-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-PLAN-CHECK-<k>.md (any present), .planning/DECISIONS.md, .planning/STATE.md, .planning/HANDOFF.json</files>
  <action>
    1. `mkdir -p $QD`; `git rev-parse HEAD > $QD/start_15_9d.txt`. Assert (miss = STOP, nothing edited): HEAD is 8d3270b6
       or a descendant with `git diff --name-only 8d3270b6 HEAD` ⊆ {this PLAN, ta-r4-W3f-15-9d-PLAN-CHECK-*.md}; the decision
       record is TRACKED, committed in 8d3270b6, and its blob sha256 == c1cb188f…6c5b == the resume-message value;
       `git ls-remote origin refs/heads/m3-W2-aou-deltas` → `$QD/ls_remote_A.txt` (expected f39c4452…; any other value is
       recorded and used, not a STOP); sha256 of HANDOFF.json and its round-trip check (`read() == json.dumps(h, indent=1,
       ensure_ascii=False) + "\n"`) → `$QD/handoff_roundtrip_A.txt`; `git status --porcelain -- .planning/config.json
       data/processed/mtag/AFR/AFR_STROKE_MAX_FDR_ABOVE_THRESHOLD.md data/processed/mtcojo/AFR/AFR_LD_INSUFFICIENT_FOR_MTCOJO.md`
       → `$QD/untouchables_A.txt` (expected ` M`, ` D`, ` D`); sha256 of each rel_path in manifests/legacy_code_sha256.tsv
       == its row → `$QD/legacy_code_A.txt`; no ta-r4 job in
       `squeue -u $USER`; `git status --porcelain -- src config tests .planning/amendments` empty; last `$QC/progress_15_9c.tsv`
       row starts `F\t`; coloc_priors / decision_rules / simulation yaml `locked: false`; decision_rules
       confirmatory.n_regions_min 7; DRAFT sha256 == 7e0d0432…968c; no R4-LOCK.json. QOS limits → `$QD/qos.txt`.
    2. `$QD/gate_159d.sh` from `$QC/gate_159c.sh` (staging copy of the committed blob + cmp, sha256 pin, CR check, line
       count N = 11, asserted lines k = 4, 8, 9 present once with `grep -qxF` and at those line numbers, commit pin
       C = 8d3270b6; hooks GATE_NC_MUTATE / GATE_NC_LABEL (k = 8) / GATE_NC_SHA / GATE_NC_QUESTION). It first runs `bash $QC/gate_159c.sh Q-159C FOLLOWUPS-159B Q-159CWORD` (rc 0). QID
       `DECIDED-159D` (decision-record mode, per <question>); 2-line slots `Q-159DF1`, `Q-159DWORD`, `Q-159DD5`, `Q-159DAPPR`
       (exit 2 until filled). Real gate rc 0; NCs MUTATE, LABEL, SHA exit 2 → `$QD/gate_15_9d_A.txt`.
    3. RJ re-resolved → `$QD/rj.txt` (path, `--version`, susieR version 0.14.2); differs from `$QC/rj.txt` = STOP.
    4. Inventories (read-only; each a TSV under `$QD`, each row with its evidence quote):
       - `f1_sites_15_9d.tsv`: every use of `R`, `R_cs`, `R_reg`, `regularize_ld`, `run_susie_with_ladder` in
         run_susie_rss.R, LEGACY_SCRIPT, simulate_coloc_r4.R and any other file that parses or sources run_susie_rss.R
         (`grep -rn "run_susie_rss\|run_susie_with_ladder\|regularize_ld" src tests`), each tagged `change (F1)` /
         `unchanged (panel diagnostic)` / `unchanged (frozen reproduction)` / `parses ladder (must stay byte-identical)`.
       - `f1_fits_15_9d.tsv`: every fit in scope per <context> Design (pilot + data/r4/results, convergence status,
         producing script by arm, JSON / RDS / panel presence) with counts by (arm, status, script); compare with the
         <context> counts (difference recorded, not a STOP). `find -L data/r4/results -type f -printf '%p %s %T@\n' | sort |
         sha256sum` → `$QD/results_listing_before.txt`; pilot manifest sha256 → `$QD/pilot_manifest_before.txt`.
       - `pins_15_9d.tsv`: every test that pins run_susie_rss.R (whole-file, symbol, ref, sha) and how it updates
         (R_CODE_REF re-pin; historical refs never re-pinned). A pin that cannot be updated through R_CODE_REF and would
         fail on any code change = STOP for the orchestrator (with the test id and its pinning rule).
       - `f2_panels_15_9d.tsv`: every panel a production job will read — QTL (3 arms × QTL regions, fit arm's panel),
         simulation (10 regions × fit + 2 generation panels), coloc (each production arm × admissible region with --ld-panel),
         and the fit panels already validated — with its manifest, listed yes/no; one sbatch
         `-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 2:00:00 --mem=8G` re-hashes each listed panel (sha256 == manifest). Any unlisted panel or mismatch = STOP for Carter (the F2 code would
         refuse that production job). Also `f2_callers_15_9d.tsv`: every caller of check_fit_panel (production rules, repro
         rules, toy e2e, test fixtures) and whether its fits carry an LD receipt; a production caller without one = STOP.
       - `f3_reads_15_9d.tsv`: every file under data/r4/results that FINAL reads (from run_aggregation / estimands code
         paths, then confirmed by an instrumented FINAL fixture run), with the rule and stage that writes it; repro-stage
         files flagged (QTL_legacy's summary / tier tables expected). `f3_rules_15_9d.tsv`: every rule, production or repro
         stage, writing them and its declared outputs (QTL group: the ids `group_rows` gives and their JSON paths). `f3_fixtures_15_9d.tsv`: every FINAL fixture (final_repo /
         guarded_repo users and direct run_aggregation FINAL callers, by junit id) and every toy e2e id, with the range that
         declares or redeclares it.
       - `ledger_ids_15_9d.tsv`: every junit id in the earlier ledgers named in <context> with its kind.
       - `d5_check_15_9d.tsv`: the 15.8f4 counting logic (its script by sha256 from the 15.8f4 record) re-run first on the 815
         admissible fits (must reproduce 35 pairs / 31 fits, else STOP), then on the 5 exploratory A3_ukb HLA_6p21 fits;
         last line `D5 hla_changed_pairs=<n> hla_changed_fits=<k>`.
       - `draft_sites_15_9d.tsv`: DRAFT sentences matching `ladder|regulariz|L saturation|sweep|min_abs_corr|mean|sample
         size|causal|replicate|Wilson|pool|flipped share|sign-flip|symmetr|checksum|sha256|panel manifest|receipt|job
         record|after the lock|lock gate|815|820`, each tagged with its approving QID or "executor text", and each anchor of
         <context> found once.
       - `citations_15_9d.tsv` (`item quote file head_line matches note`): every quoted string of <context> facts by
         `grep -nF` at HEAD; multi-line quotes (creg) by a Python check that the lines are consecutive; susieR quotes from
         `$QD/susier_deparse.txt` (deparse under RJ), never by grep; absent or not unique = STOP.
    5. HANDOFF (script `$QD/handoff_A.py`; format per standing rules): `headline` → "15.9d executing; see
       data/r4/tmp/w3f/q159d/progress_15_9d.tsv", old under `headline_PRE_15_9d_A`; `status` → "15.9d executing (pre-lock
       review fixes F1–F3, disclosures D1–D4, D6); progress in data/r4/tmp/w3f/q159d/progress_15_9d.tsv (Range A done)",
       old under `status_PRE_15_9d_A`; `resume_on_reconnect` NEXT item → "15.9d executing: resume at the first range
       missing from data/r4/tmp/w3f/q159d/progress_15_9d.tsv", and the push item (`resume_on_reconnect[0]`, "origin/
       m3-W2-aou-deltas at 636e7e34…") replaced by the `$QD/ls_remote_A.txt` value: "origin/m3-W2-aou-deltas at <sha>
       (git ls-remote <date>); the pre-lock review commit f39c4452 IS pushed; 8d3270b6 (decision record) and later
       commits are local only; push only on Carter's own word"; old list under `resume_on_reconnect_PRE_15_9d_A`. STATE.md's
       push line corrected the same way;
       `ta_r4_w4a_prelock_review_2026_12_06` gains `carter_2026_12_06` = "Review first; Fix F1–F3 in code (decision record
       W3f-carter-15-9d-prelock-review-decided-2026-12-06.txt, sha256 <s>)" and `plan_15_9d` = this plan's path. Assert key
       count == before + added; every pre-existing string value still present; small diff. STATE.md: a new ★ RESUME block
       "15.9d executing (Range A done)" above the current block, which gets "(SUPERSEDED <date> by the block above)"
       (insertion only).
    6. DECISIONS.md (copy to `$QD/DECISIONS.pre_15_9d.md`; old bytes a prefix, `cmp -n`):
       - `DEC-<date>-ta-r4-w3f-15-9d-prelock-review-fixes`: quotes the decision record by `git show HEAD:` (cmp-equal);
         Carter's decisions; the D5 reading and the D5 check result; planner choices one line each: F1 measurement first,
         no fit (post-hoc susie_get_cs on saved fits, stubs proving no fitting call), measurement code outside LOCKED_PATHS;
         F1 fix = for a retained fit3, susie's standardized form (XtX = (mean_n - 1) * M_reg; csd = sqrt(diag(XtX) / (mean_n - 1)); csd[csd == 0] = 1; cov2cor(t((1 / csd) * XtX) / csd)) when n is passed, else cov2cor(M_reg), M_reg = regularize_ld(R, eps); values and dim equal to susieR's own Xcorr (attributes stripped; plain cov2cor((n - 1) * M_reg) rejected: up to 2.2e-16 off) (and the three rejected alternatives); F2 = verify_inputs
         on panels in QTL / coloc / simulation + receipt-byte check in check_fit_panel, digest recording not in scope; F3 =
         done records for production AND repro-stage jobs FINAL reads (QTL_legacy), QTL group outputs via group_outputs (runner bytes unchanged) + FINAL binding (no repro exemption; DRAFT tolerates a missing lock record); Q-159DF1 trigger rule; audit until APPROVE
         AS WRITTEN (cap 5 rounds); records sha256 of `$QD/gate_159d.sh`.
       - `DEC-<date>-run-susie-rss-cs-matrix-unfreeze`: D-28 lifted again (no ordinal; lists the six earlier unfreeze DEC
         ids), decided by the decision record (quote the Fix line and the option text); scope = the ladder's `regularized`
         element and the R_cs assignment only; R_CODE_REF re-pinned in its own commit; not authorized: LEGACY_SCRIPT,
         config values, any fit on real data, OSF, push, lock.
    7. Commit `docs(ta-r4-W3f): 15.9d Range A — plan; decision record gated; inventories; D-28 lift for the CS matrix;
       15.9d executing` — this PLAN, any PLAN-CHECK files, DECISIONS.md, STATE.md, HANDOFF.json; explicit paths;
       `git fsck --connectivity-only` first. Append `A\t<sha>\t0` to `$QD/progress_15_9d.tsv`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159d/gate_159d.sh DECIDED-159D && grep -q "DEC-.*-ta-r4-w3f-15-9d-prelock-review-fixes" .planning/DECISIONS.md && grep -q "DEC-.*-run-susie-rss-cs-matrix-unfreeze" .planning/DECISIONS.md && for f in f1_sites_15_9d.tsv f1_fits_15_9d.tsv pins_15_9d.tsv f2_panels_15_9d.tsv f2_callers_15_9d.tsv f3_reads_15_9d.tsv f3_rules_15_9d.tsv f3_fixtures_15_9d.tsv ledger_ids_15_9d.tsv d5_check_15_9d.tsv draft_sites_15_9d.tsv citations_15_9d.tsv results_listing_before.txt; do test -s data/r4/tmp/w3f/q159d/$f || { echo missing $f; exit 1; }; done && tail -n 1 data/r4/tmp/w3f/q159d/d5_check_15_9d.tsv | grep -q "^D5 hla_changed_pairs=" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import json;h=json.load(open('.planning/HANDOFF.json'))
assert all(k in h for k in ('headline_PRE_15_9d_A','status_PRE_15_9d_A','resume_on_reconnect_PRE_15_9d_A'))
assert h['headline'].startswith('15.9d executing') and h['status'].startswith('15.9d executing')
b=h['ta_r4_w4a_prelock_review_2026_12_06'];assert 'carter_2026_12_06' in b and 'plan_15_9d' in b and len(b['open_for_carter'])==9
s=open('.planning/HANDOFF.json',encoding='utf-8').read();assert s==json.dumps(h,indent=1,ensure_ascii=False)+'\n'
r=open('data/r4/tmp/w3f/q159d/ls_remote_A.txt').read().split()[0];assert r in ' '.join(h['resume_on_reconnect'])
" && test "$(git ls-remote origin refs/heads/m3-W2-aou-deltas | cut -f1)" = "$(cut -f1 data/r4/tmp/w3f/q159d/ls_remote_A.txt)" && test ! -e .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/R4-LOCK.json && test "$(git status --porcelain -- .planning/config.json data/processed/mtag/AFR/AFR_STROKE_MAX_FDR_ABOVE_THRESHOLD.md data/processed/mtcojo/AFR/AFR_LD_INSUFFICIENT_FOR_MTCOJO.md | cut -c1-2 | tr '\n' '|')" = " M| D| D|" && test -z "$(git status --porcelain -- .planning/DECISIONS.md .planning/HANDOFF.json .planning/STATE.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-prelock-review-fixes-PLAN.md)" && test -z "$(git diff --name-only $(cat data/r4/tmp/w3f/q159d/start_15_9d.txt) HEAD -- src tests config)"</automated>
  </verify>
  <done>Decision record gated (and 15.9c records still pass); every inventory written with evidence; panels a production job will read are all listed and byte-equal (or the plan stopped); pins and D5 checked; DECs, plan and "15.9d executing" committed; no code touched.</done>
</task>

<!-- ============================== RANGE B (F1 MEASURE) ============================== -->

<task type="auto" tdd="true">
  <name>Task 2 (Range B): F1 measurement module outside the locked tree — window test, kept-matrix detection, old / new recompute, fidelity, no-fit stubs — tests first</name>
  <files>src/python/prelock_tools/measure_l_saturation_matrix.py, src/snakemake/scripts/prelock_tools/l_saturation_matrix.R, tests/ta_r4/test_measure_l_saturation_matrix.py, tests/ta_r4/fixtures/cs_matrix.py</files>
  <read_first>measure_fit_eligibility.py (`_EXACT_R`, `creg`, `comp`, `check`, name resolution, `_exact_fit_states`); run_susie_rss.R ladder and sweep block; tests/ta_r4/test_purity_determinism.py (toy one-factor panels, R_PROFILE_USER seeds); tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py (`_NON_IDENTITY_STOPS`, susie_rss override wrapper); prelock_tools/stop_before_fit_profile.R (stub + sentinel pattern); $QD/f1_sites_15_9d.tsv, $QD/f1_fits_15_9d.tsv</read_first>
  <behavior>
    - T-M1 (window, synthetic matrices, no fit): a 2-member candidate set with |r| = 0.50002 and eps 1e-4 → window hit at m = 0.5, OLD n_CS@0.5 = 1, NEW (creg) = 0; |r| = 0.6 → no hit, OLD == NEW; |r| = 0.90005 → hit at 0.9 only; a singleton → never a hit (purity 1 under both)
    - T-M2 (kept matrix): a saved fixture fit whose `sets` were produced on creg(R) (fixture built by `fixtures/cs_matrix.py` with susie_rss overridden so only the R_reg call succeeds — a synthetic fixture fit, as existing tests do) → kept `regularized`; one produced on R → `panel_fallback`; one with no member pair in any window → `ambiguous` and verdict `unaffected_proven`
    - T-M3 (fidelity): OLD recomputed on R_fit, serialized with `jsonlite::toJSON(x, auto_unbox = TRUE, na = "null")` (digits 4), equals the fixture JSON's `min_abs_corr_sweep` (n_CS, cs_sizes, cs_pip_sum) and `L_saturated` re-serialized the same way, as written by the CURRENT_SCRIPT on the same fixture (a cs_pip_sum that differs only beyond 4 digits → PASS); a JSON with one sweep n_CS changed → `fidelity FAIL`; a LEGACY-script fixture mismatch → `fidelity FAIL_INFO`, not blocking
    - T-M8 (coverages / ulp): SWEEP candidates use the policy COVERAGE, KEPT-MATRIX candidates the fit's own `--credible-set` coverage (a fixture run at `--credible-set 0.9` with policy 0.95 gives different candidate sets, each used where stated); a pair at |r| = 0.5 · (1 + eps) · (1 − 1e-13) → `possibly_affected_ulp`
    - T-M4 (subsampling): a candidate set of 150 members under n_purity 100 with one window pair → `possibly_affected_rng`; the same under exact purity → exact verdict
    - T-M5 (no fit, fail closed): `susieR::susie`, `susie_rss`, `susie_suff_stat` and `coloc::runsusie` replaced in the measurement R session by stubs that write a sentinel and quit 97 → a full fixture measurement leaves no sentinel and rc 0; the stub install is verified (`identical()`), else rc 98
    - T-M6 (scope + guards): fit selection == JSONs with converged_regularized / non_converged (± `;identity_fallback`); identity / ld_overlap_zero → `identity`; an output path under data/r4/results or a LOCKED_PATHS entry → ValueError before any subprocess; missing RDS / panel / unmapped name → `not_measurable:<why>` with fidelity `NOT_MEASURED` (it counts toward the Q-159DF1 trigger, not a verify failure)
    - T-M7 (summary; `fidelity` ∈ PASS / FAIL / FAIL_INFO / NOT_EXACT / NOT_MEASURED, NOT_EXACT = a sweep set subsampled, NOT_MEASURED = verdict `not_measurable:*`; a CURRENT_SCRIPT `not_measurable` fit gets NOT_MEASURED, never PASS / FAIL): manifest columns `fit script arm convergence_status kept_matrix verdict old_L_saturated new_L_saturated sweep_old sweep_new n_window_pairs fidelity fit_rds_sha256 json_sha256 panel_sha256`, header lines `# eps`, `# measured_at <HEAD>`, `# rows_tsv_sha256`, per-(script, verdict) counts; duplicated fit → error
  </behavior>
  <action>
    1. `tests/ta_r4/fixtures/cs_matrix.py`: synthetic builders (small one-factor / two-block panels with pairs placed at
       chosen |r|, forced-ladder fixture fits via the run_susie_rss.R override wrapper pattern, JSON + RDS written by the
       real CURRENT_SCRIPT on fixture inputs). No `/rs1`, `/share`, `/gpfs_common` literal. Write the tests → `$QD/red_2.txt`.
    2. Implement per <context> Design "F1 measurement" (`select_fits`, `kept_matrix`, `window_pairs`, `recompute`,
       `verdict`, `fidelity`, `summarise`; CLI `plan` / `run --list L --task N` / `summarise`; RJ, PY, repo root by argument).
       The R file sources measure_fit_eligibility's R text for name resolution and `creg` (read from the module at run time;
       that file is not edited). Module docstring: one sentence that it measures which matrix L saturation is computed on,
       from saved fits, and never fits.
    3. NCs (`$QD/nc_2.txt`): NEW built with raw `regularize_ld(R)` (no cov2cor) → T-M1 0.50002 case fails (OLD == NEW);
       fidelity compared without re-serialization → T-M3 rounding case fails; sweep candidates with the fit's coverage →
       T-M8 fails;
       window upper bound `m * (1 + eps)` replaced by `m` → T-M1 fails; kept matrix fixed to `panel_fallback` → T-M2 fails;
       fidelity comparing n_CS only → T-M3 sizes case fails; stub install check removed → T-M5 fails (rc ≠ 98 on bad
       install); write guard disabled → T-M6 fails.
    4. One sbatch (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 1:00:00 --mem=16G`, junit
       `$QD/b2_targeted.xml`): the new file (no `-m` filter), tests/ta_r4/test_storage_on_rs1.py,
       tests/m3/test_source_freeze_pins.py, test_purity_determinism.py (quick ids). New file test count > 0, none skipped,
       == its `new` ids in ledger_B; failures + errors == 0.
    5. Locked tree untouched: `git diff --name-only $(cat $QD/start_15_9d.txt) HEAD -- $(PYTHONPATH=src/python $PY -m
       ta_r4.r4_lock_gate paths)` empty (index too).
    6. Commit `feat(ta-r4-W3f): F1 measurement of the L-saturation matrix from saved fits, outside the locked tree, no fit
       (15.9d)` — explicit paths + STATE.md. Append `B2\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_measure_l_saturation_matrix.py -q -p no:cacheprovider --junitxml=data/r4/tmp/w3f/q159d/b2_verify.xml && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import xml.etree.ElementTree as E
cs=list(E.parse('data/r4/tmp/w3f/q159d/b2_verify.xml').getroot().iter('testcase'))
bad=[c for c in cs if c.find('failure') is not None or c.find('error') is not None or c.find('skipped') is not None]
assert len(cs)>0 and not bad,(len(cs),[c.get('name') for c in bad])
" && test -z "$(git diff --name-only $(cat data/r4/tmp/w3f/q159d/start_15_9d.txt) HEAD -- $(PYTHONPATH=src/python /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -m ta_r4.r4_lock_gate paths))"</automated>
  </verify>
  <done>Window, kept-matrix, fidelity and subsampling rules pinned on synthetic fixtures; no fitting call reachable (sentinel + verified stubs); NCs fail; committed outside the locked tree.</done>
</task>

<task type="auto">
  <name>Task 3 (Range B): F1 real-data measurement (no fit) over every in-scope fit; fidelity; committed manifest; QUICK + check_B</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/l_saturation_matrix_measurement.tsv, .planning/STATE.md</files>
  <action>
    1. `measure_l_saturation_matrix plan` from `$QD/f1_fits_15_9d.tsv` → `$QD/f1_runlist.tsv` grouped by panel (one panel
       read per task) and `$QD/f1_array.sh`. sha256 of every in-scope JSON and RDS → `$QD/f1_inputs_before.sha256`.
    2. One array under RJ: `sbatch -p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 2:00:00 --mem=48G
       --array=1-<n>%20 $QD/f1_array.sh` (n = panel groups, expected ≤ 40). OOM → one resubmission of the failed ids with
       `--mem=96G`; a second failure or any sentinel / rc 97 / rc 98 = STOP. Record job ids, elapsed, MaxRSS.
    3. `summarise` → `$QD/f1_rows.tsv.gz` and `manifests/l_saturation_matrix_measurement.tsv` per Task 2 T-M7. Assert: every
       in-scope fit once; every CURRENT_SCRIPT fit has a verdict; every CURRENT_SCRIPT fit with exact sweep sets has
       `fidelity PASS` (any FAIL = STOP with the fit and the differing field); count(PASS) > 0; LEGACY / R2 fidelity
       recorded as PASS / FAIL_INFO for information only; counts per (script, verdict) → `$QD/f1_counts.txt`, with the trigger line
       `Q-159DF1 TRIGGER <yes|no> current_affected=<a> current_possibly=<p> current_not_measurable=<u>` (p counts
       `possibly_affected_rng` and `possibly_affected_ulp`; yes iff a + p + u > 0).
    4. Invariants: `sha256sum -c --quiet $QD/f1_inputs_before.sha256`; results listing (Task 1 command) and pilot manifest
       sha256 unchanged; no sentinel under `$QD`; locked tree untouched (Task 2 step 5).
    5. QUICK under Slurm (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 1:30:00 --mem=32G`, junit
       `$QD/b_QUICK.xml`); `$QD/check_B.py` (base `$QC/full_15_9c.xml`; ledger_B) PASS; NC: a copy of b_QUICK.xml with one
       passed id marked failed → non-zero.
    6. Commit `data(ta-r4-W3f): F1 L-saturation matrix measured on existing fits, no fit (15.9d)` — the manifest + STATE.md.
       Append `B3\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import csv,sys;sys.path.insert(0,'src/python');from ta_r4 import arms
p='.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/l_saturation_matrix_measurement.tsv'
L=[l for l in open(p) if not l.startswith('#')];r=list(csv.DictReader(L,delimiter='\t'))
assert r and len({x['fit'] for x in r})==len(r)
cur=[x for x in r if x['script']==arms.CURRENT_SCRIPT]
assert cur and all(x['verdict'] for x in cur)
assert sum(x['fidelity']=='PASS' for x in cur)>0
assert all(x['fidelity']=='PASS' for x in cur if x['fidelity'] not in ('NOT_EXACT','NOT_MEASURED')),[x['fit'] for x in cur if x['fidelity'] not in ('PASS','NOT_EXACT','NOT_MEASURED')]
assert all(x['verdict'].startswith('not_measurable') for x in cur if x['fidelity']=='NOT_MEASURED')
t=open('data/r4/tmp/w3f/q159d/f1_counts.txt').read();assert 'Q-159DF1 TRIGGER ' in t
" && sha256sum -c --quiet data/r4/tmp/w3f/q159d/f1_inputs_before.sha256 && test "$(find -L data/r4/results -type f -printf '%p %s %T@\n' | sort | sha256sum)" = "$(cat data/r4/tmp/w3f/q159d/results_listing_before.txt)" && test "$(sha256sum .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/prelock_pilot_fits.tsv | cut -d' ' -f1)" = "$(cat data/r4/tmp/w3f/q159d/pilot_manifest_before.txt)" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159d/check_B.py</automated>
  </verify>
  <done>Every in-scope fit has a verdict with its kept matrix; old-matrix recompute reproduces the recorded JSON values; the trigger for Q-159DF1 is computed; inputs, results tree and pilot manifest unchanged; no fit ran.</done>
</task>

<task type="checkpoint:human-action" gate="blocking">
  <name>Task 4 (Range B): STOP — Q-159DF1, only if the measurement shows a CURRENT_SCRIPT fit affected / possibly affected / not measurable</name>
  <files>(none written by an executor; the orchestrator writes W3f-carter-15-9d-Q-159DF1-reply-<date>.txt if asked)</files>
  <what-built>F1 measurement manifest (Task 3) and its trigger line.</what-built>
  <action>
    1. If `$QD/f1_counts.txt` has `Q-159DF1 TRIGGER no`: append `B4\tskipped-by-rule\t0` to progress, write
       `$QD/f1q/skipped.txt` with the counts line, commit only STATE.md ("Q-159DF1 not asked: no CURRENT_SCRIPT fit
       affected"), and continue to Range C. No checkpoint is returned.
    2. Else an executor writes `$QD/f1q/question.txt` (one line) and `$QD/f1q/show.md`: the counts per (script, verdict);
       every affected / possibly affected / not measurable CURRENT_SCRIPT fit with its old and new L_saturated and sweep
       rows; LEGACY / R2 fits for information; that no production fit exists, so production fits will run with the fixed
       code; that re-running pre-lock fits is a SuSiE fit on real data and cannot happen in 15.9d; options in order. Commit
       only STATE.md; return the checkpoint.
    3. The ORCHESTRATOR (never an agent, never auto mode, never by delegation) shows Carter `show.md` once and asks line 1 =
       `Question Q-159DF1 (<date>): ` + question.txt, options per <question>, none Recommended. An automatic first-option
       pick is Hold.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && { test -s data/r4/tmp/w3f/q159d/f1q/skipped.txt || test -s data/r4/tmp/w3f/q159d/f1q/question.txt; } && git diff --quiet HEAD -- src/legacy/region_analysis/scripts/run_susie_rss.R</automated>
  </verify>
  <done>Q-159DF1 skipped by rule, or asked once in person; no executor wrote a reply; no code changed.</done>
  <resume-signal>Orchestrator writes $P/W3f-carter-15-9d-Q-159DF1-reply-<YYYY-MM-DD>.txt (2 lines) after Carter answers in person and states its sha256 in the Range C resume message. Disclose or Re-run → Range C (gate_159d.sh fills the Q-159DF1 slot first). Hold / Other → STOP.</resume-signal>
</task>

<!-- ============================== RANGE C (F1 CODE) ============================== -->

<task type="auto" tdd="true">
  <name>Task 5 (Range C): run_susie_rss.R computes the sweep and L saturation on the retained fit's matrix (F1)</name>
  <files>src/legacy/region_analysis/scripts/run_susie_rss.R, tests/ta_r4/test_cs_matrix_retained_fit.py, tests/ta_r4/fixtures/cs_matrix.py, (declared only if the run shows them: tests/ta_r4/test_purity_determinism.py, tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py, tests/ta_r4/test_simulation_harness.py)</files>
  <read_first>run_susie_rss.R (`regularize_ld`, `run_susie_with_ladder`, the `R_cs <- R` site, the identity-fallback branch, the sweep and `n_cs_default` block); simulate_coloc_r4.R `frozen_functions` / `fit_frozen`; tests/ta_r4/test_qtl_json_precision.py `test_default_output_is_byte_identical_to_the_pre_15_8c_script` (old-script-by-ref pattern); test_json_cs_equals_fit_sets.py `PRE_FIX_REF`; $QD/f1_sites_15_9d.tsv; (Range C start) gate_159d.sh with the Q-159DF1 slot if asked</read_first>
  <behavior>
    - T-F1a (RED): fixture forced to converged_regularized (susie_rss override: errors unless diag(R) != 1), L = 1 toy policy, one 2-member set with |r| = 0.50002 → JSON `min_abs_corr_sweep` n_CS at 0.5 == length(fit$sets$cs) (0) and `L_saturated` false; the start-commit script gives 1 / true on the same fixture
    - T-F1b: non_converged keeping fit3 (fit1 / fit2 / fit3 all non-converged) → same as T-F1a
    - T-F1c: non_converged with fit3 erroring (override errors on R_reg) → kept fit2 on R; JSON and RDS cmp-identical to the start-commit script
    - T-F1d: converged_primary and converged_max_iter fixtures, production flags (exact purity, allele-aware, kriging keys) and repro flags (no exact purity, seeds fixed via R_PROFILE_USER) → JSON and RDS cmp-identical to the start-commit script
    - T-F1e: identity-fallback fixture (ladder on R returns NULL, ladder on diag converges via fit3) → cmp-identical
    - T-F1f: `run_susie_with_ladder` parsed from the file returns `regularized` TRUE / TRUE / FALSE / FALSE for converged_regularized / non_converged-with-fit3 / non_converged-fit3-errored / converged_primary
    - T-F1h (bit identity): on the T-F1a and T-F1b fixtures, once with N present (n passed) and once with every N missing (mean_n NA, no n), a wrapper around `susieR::susie_get_cs` (override pattern) captures the `Xcorr` susieR passes when building fit3's sets and the `Xcorr` the sweep passes; `identical(c(a), c(b)) && identical(dim(a), dim(b))` TRUE for both (attributes stripped: susie's carries `d` / `scaled:scale`)
    - T-F1g: simulate_coloc_r4.R fixture output (a smoke `--reps-override` cell) byte-identical when FROZEN_SCRIPT is the start-commit file vs the new file
    - Old script = `git show <PRE_15_9D_REF>:src/legacy/region_analysis/scripts/run_susie_rss.R`, `PRE_15_9D_REF` = the Range A start sha as a module constant ("never re-pin")
  </behavior>
  <action>
    1. Tests first → `$QD/red_5.txt` (T-F1a / T-F1b / T-F1f fail on the old code; the identity cases pass on both: recorded
       as such, they are guards, not RED).
    2. Implement per <context> Design "F1 code": the ladder's `regularized` element; R_cs assigned after each ladder call;
       one comment line naming what R_cs is. No other edit.
    3. NCs (`$QD/nc_5.txt`, perturbed copies under `$QD`): R_cs = raw `regularize_ld(R, LD_REG_EPS)` → T-F1a fails;
       the standardize step replaced by plain `stats::cov2cor((mean_n - 1) * M_reg)` → T-F1h (n present) fails (2.2e-16 differences); the n_ok test
       inverted → T-F1h (no n) fails;
       `regularized` set only for converged_regularized → T-F1b fails; regularized TRUE for fit2 → T-F1c fails;
       `regularized` dropped from the identity path → T-F1e unchanged (recorded: identity is invariant).
    4. One sbatch (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 2:00:00 --mem=32G`, junit
       `$QD/c5_targeted.xml`): the new file, test_purity_determinism.py, test_susie_ladder_none_and_kriging_keys.py,
       test_kriging_error_retained.py, test_cap_after_panel.py, test_no_silent_identity.py, test_unique_allele_key_guard.py,
       test_simulation_harness.py, test_json_cs_equals_fit_sets.py and test_frozen_script_armed_e2e.py (heavy ids included),
       tests/testthat-phase1/test_retry_ladder.R if a runner exists for it. Failing pre-existing ids → declared only when the
       expectation encodes the old matrix (reason F1); any other failure = STOP.
    5. Commit `feat(ta-r4-W3f): sweep and L saturation use the retained fit's correlation matrix (15.9d F1)` + STATE.md.
       PINS is RED from this commit until Task 6's re-pin: run PINS once now and record its junit (expected exactly the
       R_CODE_REF-dependent ids failing) in `$QD/pins_red_C.xml`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_cs_matrix_retained_fit.py -q -p no:cacheprovider --junitxml=data/r4/tmp/w3f/q159d/c5_verify.xml && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import xml.etree.ElementTree as E
cs=list(E.parse('data/r4/tmp/w3f/q159d/c5_verify.xml').getroot().iter('testcase'))
assert cs and not [c for c in cs if c.find('failure') is not None or c.find('error') is not None or c.find('skipped') is not None]
" && git diff --quiet $(cat data/r4/tmp/w3f/q159d/start_15_9d.txt) HEAD -- .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/legacy_code_sha256.tsv src/snakemake/scripts/ta_r4/simulate_coloc_r4.R config && tail -n +2 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/legacy_code_sha256.tsv | while IFS=$'\t' read -r ref p h; do test "$(sha256sum "$p" | cut -d' ' -f1)" = "$h" || { echo "legacy code changed: $p"; exit 1; }; done</automated>
  </verify>
  <done>A retained regularized fit's sweep and L saturation agree with its own sets; every other ladder outcome and the simulation are byte-identical to the start commit; NCs fail; PINS red window recorded.</done>
</task>

<task type="auto">
  <name>Task 6 (Range C): old-vs-new reproduction on the repro fixture set; memory probe at the variant cap; R_CODE_REF re-pin; PINS, HEAVY ids, QUICK + check_C</name>
  <files>tests/m3/test_source_freeze_pins.py, .planning/STATE.md</files>
  <action>
    1. Old tree: `git archive $(cat $QD/start_15_9d.txt) src/legacy/region_analysis/scripts <dirs it sources> | tar -x -C
       $QD/old_tree`. `$QD/repro_15_9d.sh` from `$QB/repro_15_9b.sh` (same cases from `$Q9/repro_inputs.tsv` + Task 5's
       forced-ladder fixtures; one sbatch `-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 2:00:00
       --mem=32G`). Per case: RDS `identical()`; JSON cmp-identical, except cases whose kept fit is regularized AND that have
       a window pair, where only `min_abs_corr_sweep` / `L_saturated` may differ and must equal Task 2's NEW recompute.
       `$QD/repro_15_9d.tsv` rows == cases (> 0), every field TRUE / NA_EXPECTED, else STOP. NC: 1e-12 added to one PIP →
       rds_identical FALSE.
    2. Memory probe (synthetic only): two sizes, each a synthetic panel with the ladder forced to keep fit3 and n passed
       (the standardized n branch, the larger one): 16,000 variants (commands.SUSIE_MAX_VARIANTS; larger panels exit
       before fitting) and the largest real n_var at or below the cap read from manifests/panels_*.tsv at run time (15,236
       today). Run under `/usr/bin/time -v` with the old and the new script (one sbatch `-p compute -A clintonlab_cpu -q
       normal --constraint=cascadelake -t 2:00:00 --mem=64G`); MaxRSS old AND new per size → `$QD/mem_15_9d.tsv` (both recorded).
       Regression rule (STOP for Carter; a resources change is a config change): at either size, new MaxRSS > 8,000 MB
       (config/pipeline.yaml `default_mem_mb`) while old ≤ 8,000 MB, or new − old > the delta limit. Delta limit = 2 × the
       size of one p × p double matrix at that size (8 · p² bytes: ~2,048 MB at 16,000, ~1,857 MB at 15,236) — the step-by-step
       build holds at most R_cs plus one temporary — and the probe records new − old against it; the executor justifies the
       limit in mem_15_9d.tsv from the measured old peak before reading the new value. An old baseline above 8,000 MB is
       NOT a STOP for F1: it is written as a separate finding (`$QD/mem_baseline_finding.txt`) for show.md / Carter.
    3. manifests/prelock_pilot_fits.tsv unchanged; results listing unchanged.
    4. Re-pin R_CODE_REF → the Task 5 commit; `#:` comment "Re-pinned by ta-r4-W3f 15.9d (<sha>,
       DEC-<date>-run-susie-rss-cs-matrix-unfreeze)". Every other pin in `$QD/pins_15_9d.tsv` handled per its rule (a
       historical ref never re-pinned). PINS green; NC: old value → PINS red (restore; sha256 equal).
    5. QUICK + PINS under Slurm (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 1:30:00 --mem=32G`,
       junit `$QD/c_QUICK.xml`, `$QD/c_PINS.xml`); `$QD/check_C.py` (ledgers B C) PASS.
    6. Commit `test(ta-r4-W3f): re-pin R_CODE_REF to <sha> (15.9d D-28 lift)` — that file + STATE.md. Append
       `C\t<shas>\t0`. Hand-back names the PINS-red window (Task 5 sha → Task 6 sha) and `$QD/pins_red_C.xml`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/m3/test_source_freeze_pins.py -q -p no:cacheprovider && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import csv;r=list(csv.DictReader(open('data/r4/tmp/w3f/q159d/repro_15_9d.tsv'),delimiter='\t'));assert r and all(v in ('TRUE','NA_EXPECTED') for x in r for k,v in x.items() if k!='case'),r" && test -s data/r4/tmp/w3f/q159d/mem_15_9d.tsv && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159d/check_C.py && test "$(find -L data/r4/results -type f -printf '%p %s %T@\n' | sort | sha256sum)" = "$(cat data/r4/tmp/w3f/q159d/results_listing_before.txt)"</automated>
  </verify>
  <done>Fit numbers identical old vs new; only a retained regularized fit with a window pair changes, exactly as measured; memory within the fit job's budget (or stopped); R_CODE_REF re-pinned in its own commit; QUICK reconciles.</done>
</task>

<!-- ============================== RANGE D (F2 CODE) ============================== -->

<task type="auto" tdd="true">
  <name>Task 7 (Range D): QTL, coloc and simulation jobs verify LD-panel bytes against the panel manifests (F2, Python)</name>
  <files>src/python/ta_r4/run_qtl_group_r4.py, src/python/ta_r4/commands.py, src/snakemake/rules/ta_r4_sim.smk, src/snakemake/rules/ta_r4_coloc.smk (conditional), tests/ta_r4/test_panel_bytes_verified.py, tests/ta_r4/test_qtl_group_runner.py (declared only if the run shows it), tests/ta_r4/fixtures/qtl_group_fixture.py (declared), tests/ta_r4/fixtures/build_toy_workflow.py (declared)</files>
  <read_first>run_qtl_group_r4.py (`INPUT_MANIFESTS`, `group_inputs`, `run_group`, `qtl_command`, `main`); commands.py (`_verify`, `verify_command`, `coloc_verify_command`, `coloc_command`); ta_r4_sim.smk; ta_r4_coloc.smk verify params; verify_inputs.py; run_aggregation `_verify_final_inputs` (the mechanism to mirror); $QD/f2_panels_15_9d.tsv, $QD/f3_fixtures_15_9d.tsv (fixture sites)</read_first>
  <behavior>
    - T-F2a (QTL): `group_inputs(qtl_arm, rows)` returns exactly what it returned at the start commit (equality against the start-commit module loaded by `git show`); `panel_inputs(qtl_arm, rows)` == sorted distinct `paths.panel_path(fit_arm, region, "EUR")` over the rows' regions, for each arm; `input_manifests(qtl_arm)` == INPUT_MANIFESTS + (`paths.panel_manifest_path(fit_arm, "EUR")`,); `run_group` verifies `group_inputs + panel_inputs` against `input_manifests(qtl_arm)` (a recording wrapper around `verify_inputs.verify` sees exactly that one call before any row); `run_group` on a fixture whose panel has one byte changed after its manifest row → InputIntegrityError naming the panel with expected / observed sha256, and the injected `run` never called; panel unlisted → `not in manifest`; clean fixture → rows run
    - T-F2b (coloc): `coloc_verify_command(arm, row, "susie")` and `"A1_matched"` include the panel with its manifest; `"A1_allvars"` does not; repro arm → `["true"]`; running the command on a fixture with one panel byte changed → exit 1 naming it
    - T-F2c (simulation): `sim_verify_command(fit_panel, gen_panel)` names both panels with `panels_<dir>.tsv`; the rendered r4_sim shell (fixture workflow, dry-run render or the command run directly) runs gate, verify, then the simulation; one byte changed in the generation panel → non-zero before simulate_coloc_r4.R starts (no TSV, its log names the panel)
    - T-F2d: QTL_legacy verifies its repro panel too (its manifest panels_legacy_repro.tsv); harmonized / sumstats / catalog checks unchanged (existing T-ids green)
  </behavior>
  <action>
    1. Tests first → `$QD/red_7.txt`. Declared fixture updates (ledger_D / redeclared_D, reason F2): qtl_group_fixture writes
       its panel's manifest row (path + sha256) where the fixture repo keeps panel manifests; test_qtl_group_runner only if
       a pin there sees the extra verify call; build_toy_workflow's panel manifest already lists toy panels (if not, it
       gains rows). test_measure_qtl_none_statuses.py must pass UNCHANGED (group_inputs untouched).
       No original expectation weakened.
    2. Implement per <context> Design F2 (a)–(c). `INPUT_MANIFESTS` stays (imported elsewhere); `input_manifests(qtl_arm)`
       new; ta_r4_sim.smk verify param + shell line.
    3. NCs (`$QD/nc_7.txt`): `panel_inputs` dropped from run_group's verify call → T-F2a fails; panel added to
       `group_inputs` instead → T-F2a start-commit equality and test_measure_qtl_none_statuses.py fail; manifest tuple without the panel manifest →
       T-F2a "not in manifest" case fails differently (recorded); coloc panel added for A1_allvars → T-F2b fails; sim
       verify line after the command → T-F2c fails (TSV written).
    4. One sbatch (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 1:30:00 --mem=32G`, junit
       `$QD/d7_targeted.xml`): the new file, test_qtl_group_runner.py, test_qtl_json_precision.py,
       test_qtl_priors_and_error_none.py, test_abf_failure_none_consumers.py, test_simulation_harness.py,
       test_coloc_pair_r4.py, test_measure_qtl_none_statuses.py (15.9c tools import INPUT_MANIFESTS).
    5. Commit `feat(ta-r4-W3f): QTL, coloc and simulation jobs verify LD-panel bytes against the panel manifests (15.9d F2)`
       + STATE.md. Append `D7\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_panel_bytes_verified.py tests/ta_r4/test_qtl_group_runner.py tests/ta_r4/test_measure_qtl_none_statuses.py -q -p no:cacheprovider -m "not r4_heavy" --junitxml=data/r4/tmp/w3f/q159d/d7_verify.xml && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import xml.etree.ElementTree as E
cs=list(E.parse('data/r4/tmp/w3f/q159d/d7_verify.xml').getroot().iter('testcase'))
assert not [c for c in cs if c.find('failure') is not None or c.find('error') is not None]
n=[c for c in cs if 'test_panel_bytes_verified' in c.get('classname','')];assert n and not [c for c in n if c.find('skipped') is not None]
"</automated>
  </verify>
  <done>Every production QTL, coloc (with --ld-panel) and simulation job refuses a panel whose bytes differ from its manifest, before reading it; QTL_legacy included; NCs fail.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 7b (Range D): check_fit_panel compares the panel's bytes with the fit's LD receipt (F2, R); QUICK + check_D</name>
  <files>src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R, tests/ta_r4/test_panel_bytes_verified.py, tests/ta_r4/test_coloc_pair_r4.py (declared), tests/ta_r4/fixtures/build_toy_workflow.py (declared), (conditional: tests/ta_r4/test_coloc_none_states.py, tests/ta_r4/test_abf_failure_none.py, tests/ta_r4/test_frozen_script_armed_e2e.py)</files>
  <read_first>run_coloc_pair_r4.R `check_fit_panel` and its callers (main, qtl_abf_main), `fail`; validate_r4_fits.py (receipt fields: `declared`, `sha256`); paths.ld_receipt_json; $QD/f2_callers_15_9d.tsv</read_first>
  <behavior>
    - T-F2e: a fit whose receipt `sha256` == the panel's sha256 → passes (output as before); one byte of the panel changed after the fit → exit non-zero, FIT_PANEL_MISMATCH naming expected and observed sha256, no output JSON; receipt missing → FIT_PANEL_MISMATCH "no LD receipt"; the existing path-mismatch case unchanged
    - T-F2f: the same panel passed for fit-a and fit-b is hashed once (a counting wrapper around `digest::digest` sees one call per distinct panel)
    - T-F2g: simulate_coloc_r4.R (sources coloc_pair_core, not check_fit_panel) fixture output byte-identical before / after
  </behavior>
  <action>
    1. Tests first → `$QD/red_7b.txt`. Declared fixture updates (reason F2): coloc fixtures that build fits without a receipt
       write one (`declared` = the panel path, `sha256` = its bytes), as the fit rule does.
    2. Implement per <context> Design F2 (d).
    3. NCs (`$QD/nc_7b.txt`, perturbed copies): byte check removed → T-F2e changed-byte case fails; receipt optional → missing
       case fails; hashing per fit → T-F2f fails.
    4. Run the new / declared files + test_fallback_labelled.py, test_coloc_effective_priors_and_error_none.py,
       test_a1_allvars_secondary.py and tests/ta_r4/test_snakemake_toy_e2e.py (r4_heavy ids included; production coloc
       jobs there reach check_fit_panel with real receipts) in one sbatch (`-p compute -A clintonlab_cpu -q normal
       --constraint=cascadelake -t 3:00:00 --mem=64G`, junit `$QD/d7b_targeted.xml`). Then QUICK (`-p compute -A
       clintonlab_cpu -q normal --constraint=cascadelake -t 1:30:00 --mem=32G`, junit `$QD/d_QUICK.xml`); `$QD/check_D.py` (ledgers B C D) PASS; NC as
       Task 3.
    5. Commit `feat(ta-r4-W3f): coloc refuses an LD panel whose bytes differ from the fit's LD receipt (15.9d F2)` +
       STATE.md. Append `D\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_panel_bytes_verified.py tests/ta_r4/test_coloc_pair_r4.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159d/check_D.py</automated>
  </verify>
  <done>Coloc binds the panel bytes to the bytes the fit read; simulation unaffected; QUICK reconciles.</done>
</task>

<!-- ============================== RANGE E (F3 CODE) ============================== -->

<task type="auto" tdd="true">
  <name>Task 8 (Range E): job guard writes lock / exec sha and a done record after success; every result-writing rule runs it last (F3 writer)</name>
  <files>src/python/ta_r4/job_guard.py, src/python/ta_r4/commands.py, src/python/ta_r4/run_qtl_group_r4.py, src/snakemake/rules/ta_r4_finemap.smk, src/snakemake/rules/ta_r4_coloc.smk, src/snakemake/rules/ta_r4_qtl.smk, src/snakemake/rules/ta_r4_sim.smk, tests/ta_r4/test_job_guard_done_record.py, tests/ta_r4/test_job_guard.py (declared only if an exact-key pin breaks)</files>
  <read_first>job_guard.py (`check`, `main`); commands.py (`GUARD_RECORD_DIR`, `job_label`, `gate_command`, `rule_gate`); r4_lock_gate.read_lock_sha; the four rule files' shells; run_qtl_group_r4 `--done` file format; tests/ta_r4/test_job_guard.py `_check`; test_in_job_gate.py; $QD/f3_rules_15_9d.tsv</read_first>
  <behavior>
    - T-F3a: `check` record gains `lock_sha` == the fixture lock record's and `exec_sha` == HEAD; all earlier keys unchanged
    - T-F3b0 (path check): an output reached through the data/r4 symlink is accepted; a path whose resolve() lies outside `(repo / "data/r4/results").resolve()` (e.g. `data/r4/results/../tmp/x`) → error
    - T-F3b: `done` (production) after `check` in the same fake SLURM_JOB_ID writes `<job>.<label>.done.json` with status success, lock_sha, exec_sha, guard_record_sha256 == sha256 of the guard record file, outputs sorted with sha256 / size == the files; no guard record → JobGuardError; guard record of another job id → error; HEAD moved since the guard record → error; an output missing or outside data/r4/results → error; lock gate failing at done time → LockGateError
    - T-F3c: `done --stage repro` needs no guard record; lock_sha null without a lock record
    - T-F3d: `commands.done_command(stage, …)` returns the real `job_guard done --stage <stage>` argv for BOTH "production" and "repro" (never `["true"]`); every rule in `$QD/f3_rules_15_9d.tsv`, including r4_qtl_group / r4_qtl_aggregate / r4_qtl_tiers rendered for QTL_legacy in the repro_routeL invocation, renders `{params.done}` as the last command before any `|| true` diagnostic line (rendered shell text from the workflow fixture, compared by line order — behaviour of the rendered command, not source grep) with exactly its declared outputs; for r4_qtl_group the argv carries `--qtl-group <arm> <region> <source> <qtd> --manifest <the rule's input.manifest = r4harm.MANIFEST>` and the record lists `group_outputs(...)` (every row JSON of `group_rows` + the done file)
    - T-F3d2 (QTL group enumerator, byte identity): `group_outputs` == sorted `{odir}/{qtl_row_id}.json` for the fixture group's ids + its done file; the runner's row JSONs and done file are byte-identical to the start-commit runner on the same fixture (test_qtl_failed_row_exit.py passes unchanged); a missing row JSON → done refuses
    - T-F3e: a fixture job whose command exits 1 → no done record (set -euo pipefail), guard record present
  </behavior>
  <action>
    1. Tests first → `$QD/red_8.txt`.
    2. Implement per <context> Design F3 (a)–(c). Module docstring of job_guard gains one sentence on `done`.
    3. NCs (`$QD/nc_8.txt`): done_command returning `["true"]` for repro → T-F3d fails; group_outputs skipping one id →
       T-F3d2 fails; done without the guard-record check → T-F3b fails; outputs not hashed → T-F3b fails; done placed
       before the command in a rule → T-F3d / T-F3e fail; exec_sha check removed → T-F3b HEAD-moved case fails.
    4. One sbatch (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 1:00:00 --mem=16G`, junit
       `$QD/e8_targeted.xml`): the new file, test_job_guard.py, test_job_guard_blas.py, test_job_guard_env_lock.py,
       test_in_job_gate.py (heavy ids included), test_lock_gate.py, test_slurm_profile.py, test_qtl_failed_row_exit.py,
       test_qtl_group_runner.py.
    5. Commit `feat(ta-r4-W3f): job guard records lock and exec sha; done record with output sha256 after each production
       job (15.9d F3)` + STATE.md. Append `E8\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_job_guard_done_record.py tests/ta_r4/test_job_guard.py tests/ta_r4/test_job_guard_env_lock.py -q -p no:cacheprovider -m "not r4_heavy" --junitxml=data/r4/tmp/w3f/q159d/e8_verify.xml && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import xml.etree.ElementTree as E
cs=list(E.parse('data/r4/tmp/w3f/q159d/e8_verify.xml').getroot().iter('testcase'))
assert not [c for c in cs if c.find('failure') is not None or c.find('error') is not None]
n=[c for c in cs if 'test_job_guard_done_record' in c.get('classname','')];assert n and not [c for c in n if c.find('skipped') is not None]
"</automated>
  </verify>
  <done>Each production job leaves a guard record with lock / exec sha and, only on success, a done record with its outputs' sha256; rules run it last; NCs fail.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 9 (Range E): FINAL refuses any result without a successful post-lock done record matching its bytes; fixtures and toy e2e; HEAVY, QUICK + check_E</name>
  <files>src/python/ta_r4/run_aggregation.py, tests/ta_r4/test_result_provenance_final.py, tests/ta_r4/fixtures/final_inputs.py (declared), tests/ta_r4/test_run_aggregation.py (declared), tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py (declared), tests/ta_r4/test_kriging_error_retained.py (declared), tests/ta_r4/test_expected_fit_inventory.py (declared), tests/ta_r4/test_snakemake_toy_e2e.py (declared: one new heavy id), tests/ta_r4/fixtures/build_toy_workflow.py (declared), (conditional: test_confirmatory_completeness.py, test_qtl_coverage_at_aggregation.py, test_final_cross_purity_inputs.py)</files>
  <read_first>run_aggregation.py `run_aggregation`, `_fit_gaps`, `_qtl_coverage`, `_sim`, `_cross_purity_plan`; estimands `load_fits`, `load_rows`, `output_status`; final_inputs.py; test_run_aggregation `final_repo`, `_run`; guarded_repo; make_fixture_repo `write_fixture_lock`; test_snakemake_toy_e2e `toy`; $QD/f3_reads_15_9d.tsv, $QD/f3_fixtures_15_9d.tsv</read_first>
  <behavior>
    - T-F3f: clean FINAL fixture (with write_provenance_records) → exit 0, tables written
    - T-F3g (parametrized NCs, each → FINAL exit 3, nothing written, stderr names the file): pre-lock result (done record whose lock_sha is an earlier fixture lock / exec_sha not a descendant of the lock); missing record; failed job (guard record, no done record); done record with status other than success; one byte of a result file changed after its record; guard record deleted or changed (guard_record_sha256 mismatch)
    - T-F3h: DRAFT on the same broken fixtures → exit 0, problems printed, tables written (pre-lock behaviour kept)
    - T-F3i: `final_result_files(repo, …)` == the set of data/r4/results paths FINAL opens on the fixture (instrumented wrappers around open / Path.read_text / pd.read_csv / json.load / the purity runner's RDS arguments)
    - T-F3j (r4_heavy, in test_snakemake_toy_e2e.py): after the toy runs, each target has exactly one success done record listing it with its current sha256, lock_sha == the toy lock
    - T-F3k (repro stage, real done step): on `final_repo(tmp_path, provenance_skip=("QTL_legacy",))` — a new keyword of final_repo passed through to `write_provenance_records(repo, skip_arms=…)` (default: none skipped, so every other final_repo user is unchanged) — the QTL_legacy summary / tier files carry NO helper-written record (the test asserts no done record under the record dir lists them before it starts); run the real done argv that `commands.done_command("repro", …)` renders for r4_qtl_aggregate and r4_qtl_tiers of QTL_legacy (subprocess, `python -m ta_r4.job_guard done --stage repro …`) → FINAL exit 0; before the done step → FINAL exit 3 naming the QTL_legacy file; one byte of the QTL_legacy tier table changed after its record → exit 3
    - T-F3l (DRAFT without a lock record): DRAFT on a fixture with no R4-LOCK.json and no records → exit 0, problems printed (including "no lock record to bind"), no exception
  </behavior>
  <action>
    1. `final_inputs.write_provenance_records(repo)` (guard + done records for every fixture result file present at the
       call; QTL_legacy files as repro-stage records). Declared fixture updates (ledger_E / redeclared_E, reason F3): it is
       the LAST step of final_repo, after `_write_sim(repo)`, and the last step of guarded_repo; tests that mutate result
       files afterwards (test_kriging_error_retained.py `_set_d3(repo, FIT, …)`, test_expected_fit_inventory.py td4's
       rewrite + RDS unlink, and any other in `$QD/f3_fixtures_15_9d.tsv`) call `write_provenance_records(repo)` again
       right after the mutation and keep their original assertion unchanged; build_toy_workflow needs no record writer (the rules write them). On the UNCHANGED
       run_aggregation.py with the helper in place, run every pre-existing final_repo / guarded_repo / `_run` id →
       `$QD/e9_pre.xml`: all pass (a failure = fix the helper, never the test). Then the new tests → `$QD/red_9.txt`.
    2. Implement per <context> Design F3 (d): `final_result_files`, `_provenance_problems`; run_aggregation docstring's
       exit list gains one clause.
    3. NCs (`$QD/nc_9.txt`): check skipped → T-F3g fails; lock_sha compared but ancestry not → T-F3g exec_sha case fails;
       bytes not compared → T-F3g changed-byte case fails; `final_result_files` hand-built → T-F3i fails; refusal applied in
       DRAFT → T-F3h fails; repro records rejected → T-F3k fails; `read_lock_sha` called unguarded in DRAFT → T-F3l fails.
    4. HEAVY (toy e2e + T-F3j + test_frozen_script_armed_e2e + test_json_cs_equals_fit_sets) in one sbatch
       (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 3:00:00 --mem=64G`, junit `$QD/e_HEAVY.xml`);
       QUICK + PINS (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 1:30:00 --mem=32G`, junit
       `$QD/e_QUICK.xml`, `$QD/e_PINS.xml`); `$QD/check_E.py` (ledgers B C D E)
       PASS over QUICK + HEAVY; NC as Task 3.
    5. Commit `feat(ta-r4-W3f): FINAL binds every result to a successful post-lock job record matching its bytes (15.9d F3)`
       + STATE.md. Append `E\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_result_provenance_final.py tests/ta_r4/test_run_aggregation.py tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py tests/ta_r4/test_kriging_error_retained.py tests/ta_r4/test_expected_fit_inventory.py tests/ta_r4/test_final_cross_purity_inputs.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import xml.etree.ElementTree as E
cs=list(E.parse('data/r4/tmp/w3f/q159d/e_HEAVY.xml').getroot().iter('testcase'))
assert cs and not [c for c in cs if c.find('failure') is not None or c.find('error') is not None]
assert any('toy' in c.get('classname','') and 'done' in c.get('name','') for c in cs)
" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159d/check_E.py</automated>
  </verify>
  <done>FINAL refuses pre-lock, unrecorded, failed and altered results; DRAFT and pre-lock fixtures unchanged in behaviour; the toy e2e writes and passes its records; QUICK and HEAVY reconcile.</done>
</task>

<!-- ============================== RANGE F (WORDING) ============================== -->

<task type="auto">
  <name>Task 10 (Range F): draft the D1–D4, D6 and F1–F3 passages from code; D5 / approved-passage checks; in-place dry run under a restoring trap; audit brief</name>
  <files>(scratch only: $QD/word_15_9d.py, $QD/word_15_9d/*, $QD/dry_15_9d.sh)</files>
  <action>
    1. `$QD/word_15_9d.py` writes one file per passage under `word_15_9d/` (`d1.txt`, `d2.txt`, `d3.txt`, `d4.txt`,
       `d6.txt`, `f1.txt`, `f2.txt`, `f3.txt`, and `f1_prelock.txt` only if Q-159DF1 = Disclose), each with its `.anchor`
       file and a `word_15_9d.sha256` list. Every value read from code / config / committed manifests at HEAD (eps from
       config/susie_policy.yaml; the sweep values; the E8 groupby columns observed on a fixture; the E7 grouping observed on a
       fixture; the done-record fields from job_guard; counts from manifests/l_saturation_matrix_measurement.tsv). Content per
       <context> Design "Wording"; plain; no rationale; test_amendment_text forbidden words absent; names as the code spells
       them. D6 states the assumption only (that the p-value is calibrated when region-level contrasts are symmetric about
       zero under the null).
    2. Approved-passage check → `word_15_9d/approved_check.tsv`: for every passage in `$QD/draft_sites_15_9d.tsv` tagged
       Q-158DISC / Q-159WORD / Q-159REVWORD / Q-159CWORD, each sentence that describes F1 / F2 / F3 behaviour, with
       `still true` / `untrue after 15.9d` + evidence. Any `untrue` → `word_15_9d/appr_replacements.txt` (proposed text) and
       Q-159DAPPR is asked at Task 12 (approved text never edited here). D5: if `$QD/d5_check_15_9d.tsv` reports > 0,
       `word_15_9d/d5_proposal.txt` and Q-159DD5 at Task 12; else `word_15_9d/d5_reading.txt` (the reading, the check line).
    3. `$QD/dry_15_9d.sh`: sha256 of the DRAFT before; `trap` restoring it from `$QD/nc_bak/` and asserting sha256 equal on
       EXIT / ERR; insert IN PLACE; one sbatch (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 1:00:00
       --mem=16G --wait`, trap held until it ends) running test_amendment_text.py, test_eaf_qc_disclosure.py,
       test_prelock_disclosure_15_9.py, test_prelock_disclosure_15_9b.py, test_prelock_disclosure_15_9c.py,
       test_prelock_pilot_fits.py, test_sumstats_orient_draft.py; failing ids → `word_15_9d/expected_spec_updates.txt` (each
       with the string it pins); restore; sha256 equal; `git diff --quiet` on the DRAFT. Assert the DRAFT is not in
       LOCKED_PATHS.
    4. `word_15_9d/audit_brief.md`: every passage with its anchor and neighbours; the code paths to check (run_susie_rss.R
       ladder / sweep; simulate_coloc_r4.R `choose_causal` / `qualifying_pairs`; estimands `e8_simulation_rates`,
       `e7_frozen_vs_fixed`, `region_signflip`; run_qtl_group_r4 `group_inputs` / `input_manifests`; commands
       `coloc_verify_command` / `sim_verify_command` / `done_command`; run_coloc_pair_r4.R `check_fit_panel`; job_guard
       `check` / `done`; run_aggregation `_provenance_problems`); the F1 manifest; approved_check.tsv. Instruction: verify
       every factual claim against code and data; one row per claim CONFIRMED / WRONG (evidence by quote) / UNVERIFIABLE;
       flag omissions a reader would need; end with exactly one line `VERDICT: APPROVE AS WRITTEN` or
       `VERDICT: REWORD NEEDED`; read-only; no edits; no style.
    5. Append `F10\t-\t0`; commit only STATE.md (`docs(ta-r4-W3f): 15.9d wording drafted; audit pending`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && for f in d1 d2 d3 d4 d6 f1 f2 f3; do test -s data/r4/tmp/w3f/q159d/word_15_9d/$f.txt && test -s data/r4/tmp/w3f/q159d/word_15_9d/$f.anchor || exit 1; done && test -s data/r4/tmp/w3f/q159d/word_15_9d/word_15_9d.sha256 && test -s data/r4/tmp/w3f/q159d/word_15_9d/approved_check.tsv && test -f data/r4/tmp/w3f/q159d/word_15_9d/expected_spec_updates.txt && test -s data/r4/tmp/w3f/q159d/word_15_9d/audit_brief.md && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>Passages drafted from code with sha256; approved passages checked (never edited); D5 handled per the check; dry-run spec-update set recorded; DRAFT restored byte-identical.</done>
</task>

<task type="auto">
  <name>Task 11 (Range F, ORCHESTRATOR-run): fresh read-only audit rounds until APPROVE AS WRITTEN; disposition; show files</name>
  <files>(scratch only: $QD/word_15_9d/audit_round<k>.md, $QD/word_15_9d/audit_disposition.tsv, $QD/word_15_9d/question*.txt, $QD/word_15_9d/show.md)</files>
  <action>
    1. Each round the ORCHESTRATOR spawns a FRESH general-purpose agent with read-only tools (no Edit / Write / commit; it has
       not seen this plan's execution transcripts or earlier rounds' replies) and gives it the current `audit_brief.md`
       only. The orchestrator banks the reply verbatim as `audit_round<k>.md` (sha256 + bytes in `audit_disposition.tsv`).
    2. A Range F executor (new agent) dispositions every row (auditor verdict → verified at HEAD by quote → accepted /
       rejected with evidence). Any accepted WRONG or omission → `word_15_9d.py` redraft (new sha256), a new dry run (Task 10
       step 3), a new brief, a new round with a new auditor. Stop rounds when a round's last line is
       `VERDICT: APPROVE AS WRITTEN` with no accepted WRONG. After round 5 without it → STOP for the orchestrator.
    3. `question.txt` (Q-159DWORD, one line) and `show.md`: every passage (sha256), its clause and anchor; the F1 measurement
       summary (counts per script and verdict; Q-159DF1 answer or "skipped by rule"); F2 panel coverage; F3 design in one
       paragraph incl. the repro-stage handling; what is not in scope (digest recording in outputs); the D5 reading and check
       line; the approved-passage check; expected spec updates; the audit rounds and final verdict; options in order. If
       triggered: `question_d5.txt` + its show section, `question_appr.txt` + its show section (each a separate question).
       Commit only STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && ls data/r4/tmp/w3f/q159d/word_15_9d/audit_round*.md >/dev/null && test "$(tail -n 1 $(ls data/r4/tmp/w3f/q159d/word_15_9d/audit_round*.md | sort -V | tail -n 1) | tr -d '\r')" = "VERDICT: APPROVE AS WRITTEN" && test -s data/r4/tmp/w3f/q159d/word_15_9d/audit_disposition.tsv && test -s data/r4/tmp/w3f/q159d/word_15_9d/question.txt && test -s data/r4/tmp/w3f/q159d/word_15_9d/show.md && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>The last fresh read-only audit approves the passages as written; every round banked and dispositioned; show files ready.</done>
</task>

<task type="checkpoint:human-action" gate="blocking">
  <name>Task 12 (Range F): STOP — Q-159DWORD (always), plus Q-159DD5 / Q-159DAPPR only if triggered, each asked separately in person</name>
  <files>(none written by an executor; the orchestrator writes each reply file)</files>
  <what-built>Code for F1–F3 (Ranges C–E, committed), the F1 measurement (Range B), the audited passages and show.md (Tasks 10–11).</what-built>
  <action>
    1. Return the checkpoint. The ORCHESTRATOR (never an agent, never auto mode, never by delegation) shows Carter
       `$QD/word_15_9d/show.md` once and asks Q-159DWORD, line 1 = `Question Q-159DWORD (<date>): ` + question.txt, options per
       <question>, none Recommended. If triggered, it then asks Q-159DD5 and Q-159DAPPR as separate questions.
    2. An automatic first-option pick is Hold (inserts nothing); the orchestrator must still ask Carter in person.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md && test -s data/r4/tmp/w3f/q159d/word_15_9d/question.txt</automated>
  </verify>
  <done>Each question presented once; no executor wrote a reply; the DRAFT is unchanged.</done>
  <resume-signal>Orchestrator writes $P/W3f-carter-15-9d-<QID>-reply-<YYYY-MM-DD>.txt (2 lines) per question after Carter answers in person and states each sha256 in the Range F2 resume message. Q-159DWORD Approve → Range F2. Hold → nothing follows. Reword / Other → a new Task 10–11 round, then this STOP again. Q-159DAPPR Keep with an untrue sentence → STOP (orchestrator plans anew).</resume-signal>
</task>

<!-- ============================== RANGE F2 ============================== -->

<task type="auto" tdd="true">
  <name>Task 13 (Range F2): gate the replies; DEC; DRAFT insertion; test W4; passages check; Pre-Paste rows; QUICK + check_F2</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DWORD-reply-<date>.txt (+ Q-159DD5 / Q-159DAPPR replies if asked), .planning/DECISIONS.md, .planning/amendments/osf-amendment-r4-DRAFT.md, tests/ta_r4/test_prelock_disclosure_15_9d.py, (declared: the dry-run set only), .planning/STATE.md</files>
  <behavior>
    - Test W4 (quick, not r4_heavy): each approved passage present once (wraps joined) right after its anchor; eps == config/susie_policy.yaml; sweep values == policy; D1 n == the mean of the retained variants' N on a fixture (captured from the susie_rss call by an override, not by source grep); D2 sampling == choose_causal behaviour on a seeded fixture (H4 any window variant, H3 an ordered qualifying pair); D3 grouping == e8_simulation_rates' groups on a fixture; D4 == e7 flipped_share_region on a two-fit fixture; F1 matrix description == T-F1a behaviour; F2 file classes == input_manifests / coloc / sim verify behaviour; F3 record fields == job_guard.done output keys; any F1 count == manifests/l_saturation_matrix_measurement.tsv. RED before insertion, GREEN after
  </behavior>
  <action>
    1. Gate: each resume-message sha256 == `sha256sum` of its reply, else STOP; fill gate_159d.sh's slots; Q-159DWORD line 2
       must be the Approve label (else STOP, nothing inserted); Q-159DD5 / Q-159DAPPR read as answered. Real gate rc 0
       (DECIDED-159D, Q-159DF1 if asked, Q-159DWORD, D5 / APPR if asked); NCs MUTATE, LABEL, SHA, GATE_NC_QUESTION exit 2 →
       `$QD/gate_15_9d_F2.txt`. DEC `DEC-<date>-ta-r4-draft-15-9d-wording` quoting each reply by `cat`. Commit the replies (as
       written) + DECISIONS.md + STATE.md.
    2. W4 RED → `$QD/red_13.txt`. `$QD/insert_15_9d.py` inserts each passage (unwrapped sha256 == word_15_9d.sha256 before
       and after; each anchor unique); applies Q-159DAPPR / Q-159DD5 replacements only as approved. Failing ids must equal
       expected_spec_updates.txt, else STOP; apply exactly those updates (ledger_F2 / redeclared_F2). W4 and the dry-run set
       green.
    3. `$QD/passages_15_9d_check.py` (from `$QC/passages_15_9c_check.py`): every passage that script checks (Q-158DISC,
       Q-159WORD, Q-159REVWORD, Q-159CWORD; replacements applied only where Q-159DAPPR approved them) plus the Q-159DWORD
       passages present once by sha256. PASS; NC: DRAFT copy with one byte of a new passage changed → FAIL.
    4. NCs on the DRAFT in place (sha256 restore; `$QD/nc_13.txt`): eps changed → W4 fails; D3 grouping word changed → W4
       fails; a passage moved before its anchor → W4 fails; an F1 count changed (if printed) → W4 fails. W4 under
       `-m r4_heavy` collects 0 tests.
    5. Pre-Paste gains one RESOLVED row per W4aPL key (9; F1–F3 with their commits, D1–D4 / D6 with Q-159DWORD, D5 kept with
       the reading or the Q-159DD5 answer). One script, old strings unique; test_amendment_text green with its NC.
    6. QUICK under Slurm (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake -t 1:30:00 --mem=32G`, junit
       `$QD/f2_QUICK.xml`); `$QD/check_F2.py` (ledgers B C D E F2) PASS.
    7. Commit `docs(ta-r4-W3f): DRAFT discloses D1–D4, D6 and the F1–F3 code changes in Carter's approved wording
       (Q-159DWORD)` — explicit paths + STATE.md. Append `F2\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && PP=.planning/phases/ta-r4-head-to-head-reanalysis-and-submission && QS="DECIDED-159D Q-159DWORD" && for q in Q-159DF1 Q-159DD5 Q-159DAPPR; do ls $PP/W3f-carter-15-9d-$q-reply-*.txt >/dev/null 2>&1 && QS="$QS $q"; done; test -s data/r4/tmp/w3f/q159d/f1q/question.txt && { echo "$QS" | grep -q Q-159DF1 || { echo "Q-159DF1 asked but no reply"; exit 1; }; }; test -s data/r4/tmp/w3f/q159d/word_15_9d/question_d5.txt && { echo "$QS" | grep -q Q-159DD5 || exit 1; }; test -s data/r4/tmp/w3f/q159d/word_15_9d/question_appr.txt && { echo "$QS" | grep -q Q-159DAPPR || exit 1; }; bash data/r4/tmp/w3f/q159d/gate_159d.sh $QS && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_prelock_disclosure_15_9d.py tests/ta_r4/test_prelock_disclosure_15_9c.py tests/ta_r4/test_prelock_disclosure_15_9b.py tests/ta_r4/test_prelock_disclosure_15_9.py tests/ta_r4/test_amendment_text.py -q -p no:cacheprovider -m "not r4_heavy" --junitxml=data/r4/tmp/w3f/q159d/f2_verify.xml && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import xml.etree.ElementTree as E
cs=[c for c in E.parse('data/r4/tmp/w3f/q159d/f2_verify.xml').getroot().iter('testcase') if 'test_prelock_disclosure_15_9d' in c.get('classname','')]
assert cs and not [c for c in cs if c.find('skipped') is not None or c.find('failure') is not None or c.find('error') is not None],len(cs)
" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159d/passages_15_9d_check.py && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159d/check_F2.py</automated>
  </verify>
  <done>Approved passages inserted byte for byte; W4 green with NCs; every earlier approved passage present once; Pre-Paste rows added.</done>
</task>

<!-- ============================== RANGE G ============================== -->

<task type="auto">
  <name>Task 14 (Range G): precondition gate; diff-scope and locked-tree check; the single 15.9d FULL; per-id reconciliation vs full_15_9c.xml</name>
  <files>(scratch only: $QD/close.sh, $QD/full_15_9d.xml, $QD/check_15_9d.py, $QD/reconcile_15_9d.txt, $QD/diff_scope_15_9d.txt)</files>
  <action>
    1. Precondition: progress rows A B2 B3 B4 C D7 D E8 E F10 F2 with rc 0 (B4 may be `skipped-by-rule`); gate_159d.sh passes
       with Q-159DWORD line 2 `Carter reply (verbatim, selected option): Approve as written`. Else STOP.
    2. Diff scope: `git diff --name-only $(cat $QD/start_15_9d.txt) HEAD` ⊆ (files_modified, `<date>` / `<k>` as globs) ∪
       (test files in ledger_{B,C,D,E,F2} and redeclared_*) → `$QD/diff_scope_15_9d.txt`. Locked tree:
       `git diff --name-only <start> HEAD -- $(PYTHONPATH=src/python $PY -m ta_r4.r4_lock_gate paths)` ⊆ {run_susie_rss.R,
       src/python/ta_r4/run_qtl_group_r4.py, commands.py, job_guard.py, run_aggregation.py,
       src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R, src/snakemake/rules/ta_r4_{sim,coloc,finemap,qtl}.smk}; plus
       each rel_path in manifests/legacy_code_sha256.tsv sha256 == its row (data/r4 is a gitignored symlink: `git diff`
       cannot see data/r4/legacy_code); `git diff --quiet <start> HEAD -- config src/snakemake/scripts/ta_r4/simulate_coloc_r4.R
       src/python/ta_r4/measure_fit_eligibility.py src/python/ta_r4/estimands.py envs
       .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/prelock_pilot_fits.tsv
       .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/legacy_code_sha256.tsv
       .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/panels_*.tsv`; results listing unchanged.
       Last line `SCOPE OK` only when every check holds; anything else = STOP.
    3. `$QD/close.sh` from `$QC/close.sh`, junit `$QD/full_15_9d.xml`, PY = smoke_dev. `sbatch -p compute -A clintonlab_cpu
       -q normal --constraint=cascadelake --mem=160G -t 9:00:00 $QD/close.sh 15_9d`. Record job id, node, HEAD, elapsed,
       MaxRSS. OOM / TIMEOUT: resubmit once with `--mem=192G` or the QOS MaxWall; a second failure = STOP. Nothing commits
       while it runs.
    4. `$QD/ledger_15_9d.tsv` = ledgers B C D E F2 (each must exist; no duplicate id). `check_15_9d.py` (from
       `$QC/check_15_9c.py`) vs `$QC/full_15_9c.xml` (3,200 = 3,147 P / 53 S / 0 F): removed == ledger renames; added ==
       ledger `new`, each passed; declared and redeclared ids passed; every other id identical status; 0 failed; totals ==
       3,200 + N_new − N_removed; arithmetic line with `CHECK PASS` → `$QD/reconcile_15_9d.txt`. Checker NCs as 15.9c
       (`$QD/check_nc_15_9d.txt`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test "$(tail -n 1 data/r4/tmp/w3f/q159d/diff_scope_15_9d.txt)" = "SCOPE OK" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159d/check_15_9d.py && grep -q "CHECK PASS" data/r4/tmp/w3f/q159d/reconcile_15_9d.txt && git diff --quiet $(cat data/r4/tmp/w3f/q159d/start_15_9d.txt) HEAD -- config && tail -n +2 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/legacy_code_sha256.tsv | while IFS=$'\t' read -r ref p h; do test "$(sha256sum "$p" | cut -d' ' -f1)" = "$h" || { echo "legacy code changed: $p"; exit 1; }; done</automated>
  </verify>
  <done>Preconditions gated; diff within the plan; locked-tree changes exactly the declared F1–F3 files; one FULL reconciled per id.</done>
</task>

<!-- ============================== RANGE H ============================== -->

<task type="auto">
  <name>Task 15 (Range H): close records — HANDOFF review block resolved, W4a depends_on, PLAN-INDEX, LOG, STATE, SUMMARY</name>
  <files>.planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-prelock-review-fixes-SUMMARY.md</files>
  <action>
    1. `git ls-remote origin refs/heads/m3-W2-aou-deltas` → `$QD/ls_remote_H.txt` (sha R). `$QD/handoff_15_9d.py` (format
       per standing rules): in `ta_r4_w4a_prelock_review_2026_12_06`, `open_for_carter_PRE_15_9d` = the current list, new
       `open_for_carter` = [] (or `["W3f159d_F1_prelock_rerun"]` if Q-159DF1 = Re-run), and `resolved_15_9d` = one entry per
       W4aPL key (F1 / F2 / F3: commits and tests; D1–D4, D6: Q-159DWORD passages; D5: the reading or Q-159DD5 answer);
       `headline` / `status` / `resume_on_reconnect` superseded (old under `_PRE_15_9d` keys): NEXT = W4a-T3 lock
       presentation; "origin at R; commits after R (`git rev-list --count R..HEAD` = n) not pushed";
       `suite_baselines_ta_r4_latest` = the 15.9d FULL (old under `_PRE_15_9d`); `w4a_checkpoint.read_first` gains this plan's
       SUMMARY. Assert key count == before + added; every pre-existing string value still present; small diff (no reflow).
    2. W4a PLAN frontmatter `depends_on: ["ta-r4-W3f-15-9d-prelock-review-fixes"]`; one-line diff in the LOG.
    3. PLAN-INDEX 15.9d row (plan, commits, decision record, Q-159DF1 / Q-159DWORD / Q-159DD5 / Q-159DAPPR outcomes, F1
       measurement summary, FULL arithmetic); LOG entry; STATE ★ RESUME HERE (NEXT = W4a-T3 lock presentation; origin at R,
       commits after R not pushed; locked false; n_regions_min 7; prior block SUPERSEDED); SUMMARY (`## Commits`,
       `## F1 measurement` (scope, verdict counts per script, fidelity, kept matrices, Q-159DF1), `## Code changes` (F1, F2,
       F3 with tests and NCs; PINS-red window; memory probe), `## Disclosure` (passages, audit rounds, replies),
       `## Declared spec updates`, `## Re-declared ids`, `## New test ids`, `## Diff scope`, `## Scratch scripts by sha256`
       (incl. sha256 of the prelock_tools files), `## Deviations`, `## OPEN for Carter`, "no SuSiE or coloc fit ran on real
       data; LOCKED_PATHS changes exactly the declared F1–F3 files").
    4. PINS locally on the login node (pins-only, seconds): `$PY -B -m pytest tests/m3/test_source_freeze_pins.py -q
       -p no:cacheprovider --junitxml=$QD/h_pins.xml`; tests > 0, failures + errors == 0. `git fsck --connectivity-only`;
       commit `docs(ta-r4-W3f): 15.9d close — pre-lock review F1–F3 fixed in code, D1–D4 and D6 disclosed; FULL reconciled;
       W4a depends_on 15.9d (no push)` — explicit paths. Append `H\t<sha>\t0`. No push.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && head -8 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md | grep -qF 'depends_on: ["ta-r4-W3f-15-9d-prelock-review-fixes"]' && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import json,yaml;h=json.load(open('.planning/HANDOFF.json'));b=h['ta_r4_w4a_prelock_review_2026_12_06']
assert len(b['open_for_carter_PRE_15_9d'])==9 and set(b['resolved_15_9d'])==set(b['open_for_carter_PRE_15_9d'])
assert all(k in h for k in ('headline_PRE_15_9d','status_PRE_15_9d','resume_on_reconnect_PRE_15_9d','suite_baselines_ta_r4_latest_PRE_15_9d'))
assert all(yaml.safe_load(open(f'config/ta_r4/{f}.yaml'))['locked'] is False for f in ('coloc_priors','decision_rules','simulation'))
assert yaml.safe_load(open('config/ta_r4/decision_rules.yaml'))['confirmatory']['n_regions_min']==7
s=open('.planning/HANDOFF.json',encoding='utf-8').read();assert s==json.dumps(h,indent=1,ensure_ascii=False)+'\n'
" && test "$(git ls-remote origin refs/heads/m3-W2-aou-deltas | cut -f1)" = "$(cut -f1 data/r4/tmp/w3f/q159d/ls_remote_A.txt)" && test "$(cut -f1 data/r4/tmp/w3f/q159d/ls_remote_H.txt)" = "$(cut -f1 data/r4/tmp/w3f/q159d/ls_remote_A.txt)" && test ! -e .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/R4-LOCK.json && test "$(git status --porcelain -- .planning/config.json data/processed/mtag/AFR/AFR_STROKE_MAX_FDR_ABOVE_THRESHOLD.md data/processed/mtcojo/AFR/AFR_LD_INSUFFICIENT_FOR_MTCOJO.md | cut -c1-2 | tr '\n' '|')" = " M| D| D|" && test -z "$(git status --porcelain -- .planning/HANDOFF.json .planning/STATE.md)"</automated>
  </verify>
  <done>Review block resolved with its prior values kept; W4a depends on 15.9d; resume records point at the W4a-T3 lock presentation with the measured push state; nothing pushed.</done>
</task>

</tasks>

<threat_model>
## Trust Boundaries
| Boundary | Description |
|----------|-------------|
| Carter's decisions → plan / code / DRAFT | bind only through sha256-gated files written by the orchestrator after an in-person answer |
| measurement → real fits and panels | read-only; must never fit or write under data/r4/results |
| job → LD panel bytes | QTL, simulation and coloc jobs read panels whose identity was previously checked by path only |
| result files → FINAL | FINAL must accept only results written by successful post-lock jobs, byte for byte |
| code changes → public text | DRAFT claims must equal code behaviour and measured counts |

## STRIDE Threat Register
| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-r4-159d-01 | Spoofing | decision record / Q-159DF1 / Q-159DWORD / Q-159DD5 / Q-159DAPPR | mitigate | gate_159d.sh on committed blobs: sha256 from the resume message, whole-line asserts, staging cmp, NCs exit 2; Hold first; executors never write replies |
| T-r4-159d-02 | Tampering | a fit run under the name of the F1 measurement | mitigate | only post-hoc susie_get_cs on saved fits; susie / susie_rss / susie_suff_stat / runsusie stubbed to a sentinel + quit 97 with verified install (T-M5); write guard (T-M6); results listing, pilot manifest and input sha256 unchanged (Task 3) |
| T-r4-159d-03 | Tampering | F1 fix changes fits it should not | mitigate | byte identity vs the start-commit script for every non-regularized and identity case (T-F1c/d/e), simulation identity (T-F1g), repro old-vs-new (Task 6), R_CODE_REF re-pin with NC, LEGACY_SCRIPT and its pin unchanged |
| T-r4-159d-04 | Tampering | swapped LD panel bytes in QTL / sim / coloc jobs | mitigate | verify_inputs against frozen panel manifests before the read (T-F2a–d) and receipt-byte check in check_fit_panel (T-F2e); one-byte NCs; Range A proves every production panel listed and byte-equal |
| T-r4-159d-05 | Repudiation | a pre-lock or partial result counted as post-lock | mitigate | done record only after success (set -euo pipefail, T-F3e); FINAL binding on lock_sha, exec_sha ancestry, guard record sha256 and output sha256 (T-F3g NCs); repro-stage QTL_legacy results bound by real repro done records, no exemption (T-F3k); read-set equality (T-F3i) |
| T-r4-159d-06 | Denial of service | panel hashing cost per job; FINAL hashing every result | accept | panels hashed once per job (≤ ~1 GB, seconds); FINAL hashing is linear in result bytes; measured in Ranges D / E and the toy e2e |
| T-r4-159d-07 | Tampering | memory regression of the F1 fix at the variant cap | mitigate | Task 6 memory probe on synthetic forced-regularized fits at 16,000 variants and at the largest real panel n_var at or below the cap; over 8,000 MB or new − old > 2,500 MB at either size = STOP for Carter |
| T-r4-159d-08 | Repudiation | DRAFT wording drifts from code / approved text altered | mitigate | wording drafted by script from code; audit rounds until APPROVE AS WRITTEN; W4 pins behaviour; passages_15_9d_check; approved passages changed only through Q-159DAPPR |
| T-r4-159d-09 | Information disclosure | push / OSF / lock | accept | none in 15.9d; push only on Carter's own word |
| T-r4-159d-10 | Tampering | silent test loss / out-of-scope edits | mitigate | junit test-count asserts, check_<range>.py, re-declaration rule, FULL per id vs full_15_9c.xml, diff-scope + locked-tree allow-list |
</threat_model>

<verification>
- gate_159d.sh passes for the decision record and every asked question; gate_159c.sh still passes; NCs exit 2.
- F1 measured before any code change, with no fit; fidelity PASS; Q-159DF1 asked or skipped by rule.
- New tests RED then GREEN with NCs for F1, F2, F3, the measurement and W4; junit shows them run; check_B / C / D / E / F2
  PASS; PINS green after the R_CODE_REF re-pin.
- Unaffected fits and the simulation byte-identical to the start commit; memory within budget.
- Every production panel listed and byte-equal; one-byte NCs refuse in QTL, simulation and coloc jobs.
- FINAL refuses pre-lock, unrecorded, failed and altered results (production and repro stage); a real repro done step lets FINAL pass; DRAFT works without a lock record; the toy e2e works.
- HANDOFF round-trips (indent=1, ensure_ascii=False, trailing newline); git ls-remote unchanged from Range A; no R4-LOCK.json; .planning/config.json and the two data/processed files still unstaged; legacy code sha256 per manifests/legacy_code_sha256.tsv.
- Wording audited until APPROVE AS WRITTEN; inserted only after `Approve as written`; passages check PASS.
- Diff scope OK; locked-tree changes exactly the declared F1–F3 files; FULL CHECK PASS vs full_15_9c.xml; HANDOFF review
  block resolved; W4a depends on 15.9d; locked false; n_regions_min 7; nothing pushed.
</verification>

<success_criteria>
- Carter's "Fix F1–F3 in code" is implemented: L saturation and the sweep use the retained fit's matrix; LD-panel bytes are
  verified wherever a job reads a panel; FINAL accepts only results tied to successful post-lock jobs.
- The F1 effect on existing fits is measured without fitting and, where it matters, put to Carter before the code lands.
- D1–D4, D6 and the three code changes are disclosed in wording Carter approved; D5 keeps the approved sentence.
- One FULL reconciled; the W4a-T3 lock presentation is next.
</success_criteria>

<output>
After completion (Range H), create `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9d-prelock-review-fixes-SUMMARY.md`
</output>
