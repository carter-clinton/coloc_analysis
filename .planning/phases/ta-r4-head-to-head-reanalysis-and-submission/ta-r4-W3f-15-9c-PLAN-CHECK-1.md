# 15.9c plan-check round 1 (2026-12-05, gsd-plan-checker, read-only; plan as committed in 83a867a2, 688 lines; HEAD 43f325c8, origin == 43f325c8). Verdict: BLOCK

Verified correct at HEAD: Q-159C file sha256 db056536…02a1, 7 lines, line 4 and line 7 as quoted; follow-ups file sha256 957f747f…aec6, 14 lines, line 4 as quoted (typo kept). qtl_manifest 116,550 rows / 899 groups / 50 (trait, region) keys / 865 rows < 50. DRAFT anchor and the (l) line each occur once. config/ta_r4 locked: false, n_regions_min 7. `git status -- src config tests .planning/amendments` is clean. `progress_15_9.tsv` ends `K\tda5c19e2`. RJ exists; the job env has no lib/R/etc/Rprofile.site. qtl_bridge is reached only from qtl_abf_main, and a non-ok result is `fail("BRIDGE")`, a hard failure. Before runsusie, run_qtl_coloc.R reads only the class and colnames(alpha) / names(pip) of the GWAS fit; `$sets` is read afterwards, so a stand-in that carries only names is enough. In run_qtl_coloc.R the first `coloc::runsusie` call comes before the retry, coloc.susie and the coloc.abf fallback (reached only on NO_CS). In the current run_susie_rss.R the first `do.call(susieR::susie_rss, args)` comes before the ladder retries and the identity refit. Before that call the script writes only to `--output` and the files derived from it. Away-delegation is excluded at Q-159CWORD, Hold is the first option, every sbatch named has -t, and commits use explicit paths.

## BLOCK

1. BLOCK: Range A is stale after 83a867a2 / 43f325c8 and fails at step 1:
   - HEAD is not da5c19e2.
   - The decision file is already tracked, so the "untracked" check fails.
   - `git ls-remote` returns 43f325c8, not da5c19e2, so step 4 STOPs.
   - The strings `headline` "Records commit NOT pushed." and `resume_on_reconnect[1]` "NOT PUSHED; origin at b7488ec3" no longer exist.
   - The Task 1 verify asserts `headline_PRE_15_9c_push`.
   - The STATE heading that step 4 would append "CORRECTED" to is now the SUPERSEDED block.

   Range F's "commits since da5c19e2 NOT PUSHED" (HANDOFF and STATE) is also wrong now. Fix:
   - (a) Precondition: HEAD is 43f325c8 or a planning-only descendant of it (list `git diff --name-only 43f325c8 HEAD` ⊆ {this PLAN}). The decision file is tracked, `git show HEAD:<file> | sha256sum` equals the pin, and its blob is unchanged since 83a867a2. Drop the file from Range A's commit list and fix the `files_modified` comment "untracked at planning".
   - (b) Push check: record the `ls-remote` sha (≥ 43f325c8) and assert that da5c19e2 is its ancestor. Do not assert equality.
   - (c) Do not rewrite headline / resume / STATE. Assert that 83a867a2's correction is present: the `*_PRE_15_9c_close` keys exist and the STATE block reads SUPERSEDED.
   - (d) Correct only the remaining stale sites, insertion-only with a `_PRE_15_9c_A` copy or an in-place CORRECTED note:
     - HANDOFF `ta_r4_w3f_15_9_progress.pushed`
     - HANDOFF `ta_r4_w3f_15_9b_progress_2026_12_04.pushed`
     - ta-r4-W3f-15-9b-review-followon-SUMMARY.md:71 "the Range K records commit is NOT pushed" (add this file to files_modified)
   - (e) Set `status` / `resume_on_reconnect` to "15.9c executing (Range A done)", with the old values under `_PRE_15_9c_A`. Today they say "NEXT plan-check", which is wrong once execution starts.
   - (f) `production_blockers.W3f159c_qtl_none_statuses`: keep the planned append.
   - (g) Rewrite must_haves truth 3 and the Task 1 verify to match.
   - (h) Range F: say "commits since <ls-remote sha measured in F> not pushed".

2. BLOCK: the stop-before-fit design fails open, and one path runs a real SuSiE fit on real data. F1 runs `commands.fit_command("repro_routeL", …)`. repro_routeL's script is `arms.LEGACY_SCRIPT` = `data/r4/legacy_code/run_susie_rss_3dd76df.R`. The profile switches on only when "run_susie_rss.R" is in `commandArgs()`, and that file name does not contain the string (neither fixed nor as a regex). So the stub stays inert and the real susie_rss ladder fits every comparable repro_routeL key. More generally:
   - A hook that silently fails to install lets runsusie run for real.
   - Under QTL_legacy, a real NO_CS result would then lead run_row to call `run` again with the run_coloc_pair_r4.R qtl_abf argv.
   - `classify` raises only after the fit has happened.

   Fix (all in Task 2 behaviour + NCs):
   - (a) When `R4_STOP_BEFORE_FIT` is set, the profile matches the script by the exact `--file=` path. Pass it as `R4_STOP_SCRIPT` and accept both CURRENT_SCRIPT and LEGACY_SCRIPT for susie_rss. Any mismatch → `quit(status = 98)` before anything else runs.
   - (b) If the target package's namespace loads and the replacement did not take, quit 98. Check this inside the hook after `assignInNamespace` by comparing with `identical(get(fn, asNamespace(pkg)), stub)`.
   - (c) The injected runner refuses every argv whose script is not `run_qtl_group_r4.QTL_SCRIPT`, so the fallback can never run.
   - (d) Any rc-0 doc with status success / no_qtl_cs / no_gwas_cs / coloc_susie_error means a fit ran. That aborts the task and the array (STOP).
   - (e) Add tests: a T-B4 case on a LEGACY_SCRIPT fixture; NCs for a script-name mismatch (rc 98, no fit) and for a disabled hook install (rc 98).

## FLAG

3. FLAG: F1 checks the legacy 3dd76df script, not CURRENT_SCRIPT. CURRENT_SCRIPT is what produces the A3_1kg / A2_identity names that 2 of the 3 arms' counts depend on. The only real-data check on the current script is F4, which is "supplementary, not a STOP". Fix: make F4 blocking whenever there is at least one comparable pilot fit (0 mismatches), and keep F1 for the legacy script. Also expect F1 to fail if the fit RDS were produced by a script whose sha differs from the current LEGACY_SCRIPT. Record that sha and treat such fits as not comparable, rather than STOPping.

4. FLAG: new code in locked directories. `src/python/ta_r4` and `src/snakemake/scripts/ta_r4` are in `r4_lock_gate.LOCKED_PATHS`. At W4a the locked, pre-registered tree would then include an R_PROFILE that can disable SuSiE. The precedent the plan cites (`$Q9/capture_rprofile2.R`) lived in scratch. Also, `tests/ta_r4/test_storage_on_rs1.py` rglobs both directories for `/rs1/researchers`, so RJ / PY must not appear there as literals. Fix (recommended): put the module, profile and stand-in writer outside LOCKED_PATHS (for example `src/python/prelock_tools/` and `src/snakemake/scripts/prelock_tools/`, with tests under `tests/ta_r4/`), and record their sha256 in the DEC / SUMMARY. If they stay in the locked dirs, state that in the DEC and in show.md, and resolve RJ only through `ta_r4.conda_job_env`.

5. FLAG: the cost estimate is likely to be wrong in a way that stops the run partway. Task 3 step 4 times "the largest by rows of APOE_19q13" (panel 225 MB). The per-row cost is mostly R start-up plus `readRDS` of the panel, and that is done on every row. Measured here: A3 PYHIN1_1q23 panel is 797 MB, `readRDS` takes 8.5 s, and the result is a dense 15,236² matrix (1.77 GB), for 27,125 rows. BMI_5q13_3 is 705 MB with 12,195 rows. A single APOE pilot under-predicts these. The 1,000 core-hour threshold has no stated basis. Fix:
   - Time one group per region per arm (or at least PYHIN1_1q23, BMI_5q13_3 and SLC2A9_urate per arm).
   - Extrapolate per region by row count.
   - State the basis for the threshold.
   - Pre-declare the fallback if it is exceeded, so the orchestrator does not improvise. For example: measure QTL_A3 and QTL_A2 in full and report QTL_legacy (a repro arm) as "not measured", or use a stratified sample of groups with the counts labelled as estimates.

6. FLAG: QOS limits. MaxArraySize = 1001 and MaxSubmitPU = 1000 (measured), but 899 × 3 = 2,697 group tasks. `--array=1-<N>` cannot hold that. Fix: specify chunking. Use at most 1,000 array tasks, each running a list of groups balanced by rows × panel size. Alternatively, use sequential arrays that respect MaxSubmitPU.

7. FLAG: F2 is about 17,920 production-script runs (9p21_CDKN2A 4,055 + FTO_16q12 4,905 rows, each run twice). No sbatch, -t or --mem is given for it, and none for the step-4 timing pilot. Fix: run both as sbatch with -t and --mem. Consider sampling F2: every row whose outcome is not reached_runsusie, plus k reached rows per group.

8. FLAG: some verify checks do not test their claims.
   - Task 3: assert at least one F1 row with `comparable=true` and PASS per EUR trait (asthma, bmi, hypertension, stroke, t2d), and more than 0 F2 rows, all PASS. As written, a file with every row non-comparable passes.
   - Task 4: the `# total` is checked against sums from the same file. Also assert that each total equals the row count of `config/ta_r4/qtl_manifest.tsv` (116,550).
   - Task 2: assert from junit that the new file's tests ran (tests > 0, so they were not deselected by `-m "not r4_heavy"`).

9. FLAG: the Range E (and Task 2 step 5) byte-identity list is incomplete. It omits files that are sourced or read on the measured path: `src/snakemake/scripts/ld_allele_join.R`, `qtl_orient.R`, `ta_r4/commands.py`, `paths.py`, `arms.py`, `harmonize_qtl_r4.py`, `verify_inputs.py`, `Snakefile.ta_r4`, `bin/r4_fire.sh`, `envs`, `config/susie_policy.yaml`, the input sha manifests, and `manifests/prelock_pilot_fits.tsv`. Fix: assert that `git diff --name-only <start> HEAD -- $(PYTHONPATH=src/python $PY -m ta_r4.r4_lock_gate paths)` equals exactly the declared new code files (empty if they move out per item 4). Also assert that `manifests/prelock_pilot_fits.tsv` is unchanged.

10. FLAG: QTL_legacy is a repro arm. ta_r4_qtl.smk says: "QTL_legacy in repro_routeL: repro". Its rows read the existing repro_routeL fits (50 of 50 present). The counts manifest, show.md and the (l) passage must label the arms by `arm_stage` (production: QTL_A3, QTL_A2; repro: QTL_legacy) and not call all three "production".

11. FLAG: T-B4's "trace counter on the namespace function stays 0" is not well-defined, because the hook replaces that binding. Fix: in the test, the profile wraps the original and counts the calls (test-only env), or the test asserts that there is no fit output (no `.fit.rds`, no non-early-exit JSON) together with the names file.

12. FLAG: in Task 3 step 5, `find results data …` does not follow the `data/r4` symlink, so "no data/r4/results hits expected" is true trivially. State that this is intended, or search `data/r4/` explicitly with `-L`.

13. nit: say that Range A commits the revised PLAN (it is already tracked). The gate's LABEL NC for the 7-line decision-record mode should replace the asserted line 4 text; name that mode separately from 15.9b's multi-Q and 2-line modes.

## Answers to the brief

- **"Without running any fit".** Read literally, the design stops before the first SuSiE call on every path of run_qtl_coloc.R and of the current run_susie_rss.R. `quit()` is not a condition, so the tryCatch retries and ladder steps never run. coloc.abf runs only after NO_CS, which in turn needs runsusie. It is also in the spirit of what Carter meant: the only real-data computations are pre-fit data checks such as `check_dataset` and the LD/catalog joins, plus reading existing repro fits. Two exceptions: the LEGACY_SCRIPT path (item 2) runs real fits, and the design fails open (item 2). Both must be fixed.
- **Proportionality.** Keep the production-code design. A purely static count cannot give the main too_few_snps cause (the GWAS × QTL overlap) for A3 / A2 without the GWAS names. Those names come from run_susie_rss.R's whole pre-fit pipeline, including the rsid relabel block that runs after the cap exit. That is why the `SUSIE_MAX_VARIANTS=0` precedent cannot supply them. Reimplementing the R conditions in Python is the larger fidelity risk. What a static count can give exactly and cheaply: empty QTL files, and the per-region LD panel class/naming branches. Use those as a cross-check and as part of the pre-declared fallback (item 5), not as the main method. Conditions for keeping the design: fail-closed (item 2), outside the locked dirs (item 4), costed on the largest panels (item 5), and chunked to fit the QOS (item 6).
- **Assumptions.** Hook mechanics are plausible. Tests already stub susieR and coloc through `assignInNamespace`: `test_susie_ladder_none_and_kriging_keys._NON_IDENTITY_STOPS` and `test_qtl_priors_and_error_none._P1_CHANGED`. The onLoad user hook runs after the namespace is sealed; `assignInNamespace` unlocks the binding, at most with a stderr warning. Both scripts call through `::`. T-B1/T-B2/T-B4 will prove this. The stand-in is sufficient (verified). F1 is not adequate (item 3). The qtl_bridge treatment is correct. 116,550 is correct, but QTL_legacy is a repro arm (item 10). The 1,000 core-hour threshold has no basis (item 5). The RJ path exists.

Verdict: BLOCK (items 1 and 2). Revise, then re-check.
