# 15.9c plan-check round 2 (2026-12-05, gsd-plan-checker, read-only; plan = working-tree revision 2, 835 lines; HEAD 43f325c8 == origin). Verdict: BLOCK

Re-verified at HEAD: Q-159C blob sha256 db056536…02a1, 7 lines, line 4 and `tail -n 1` exactly as quoted, unchanged since 83a867a2; follow-ups sha256 957f747f…aec6, 14 lines, line 4 as quoted (last touched b8fb6375). DRAFT anchor occurs once. coloc_priors / decision_rules / simulation `locked: false`; n_regions_min 7. `git status -- src config tests .planning/amendments` is clean. `progress_15_9.tsv` ends `K\tda5c19e2\t0`. full_15_9.xml = 2,997 = 2,944 P / 53 S / 0 F. All the $Q9 / $QB scratch the plan builds on exists. ls-remote = 43f325c8. QOS: MaxArraySize 1001, MaxSubmitPU 1000, MaxWall 4-00:00:00. HANDOFF round-trips byte-exactly with indent=1, ensure_ascii=False and a trailing newline. W4a `depends_on` is on line 7. `r4_lock_gate paths` = 31 entries, none under `prelock_tools`. Interface names exist (paths.result_dirs, measurement_argv, id_reconcile.reconcile, verify_inputs.verify, group_inputs, method_columns).

## (a) Round-1 items

| # | Status | Evidence |
|---|---|---|
| 1 BLOCK | FIXED | Matches the actual state: the `*_PRE_15_9c_close` keys are present; STATE line 36 carries `## (SUPERSEDED 2026-12-04 17:50 EST by the block above)`; the stale sites are exactly as quoted (HANDOFF `ta_r4_w3f_15_9_progress.pushed` and `ta_r4_w3f_15_9b_progress_2026_12_04.pushed`, 15.9b SUMMARY line 71); `status` reads "…NEXT plan-check 15.9c"; `status_PRE_15_9c_A` is absent today, as it should be. The ls-remote ancestor check is correct. The Task 1 verify matches. |
| 2 BLOCK | FIXED in design, with one residual gap (item F1 below) | Exact `--file=` match against {CURRENT, LEGACY} or QTL_SCRIPT, else 98. Post-install `identical()`, else 98. The runner refuses non-QTL_SCRIPT argv: run_row's second `run(fargv…)` on NO_CS hits the refusal and ABORT. Tripwire includes qtl_susie_failed. `quit()` is not a condition, so the `tryCatch` retries (legacy `run_susie_with_ladder`, run_qtl_coloc.R runsusie retry) cannot fire. run_qtl_coloc.R has no coloc.abf call; coloc.susie (`res <- tryCatch(coloc::coloc.susie(…` / `res <- coloc::coloc.susie(gwas_fit, qtl_fit)`) comes after runsusie. Through the code as designed, no path reaches susie_rss / runsusie / coloc.susie / coloc.abf on real data, **provided the profile is actually sourced by RJ**. The plan never proves this before real data (see F1). |
| 2 legacy assumption | HOLDS (read data/r4/legacy_code/run_susie_rss_3dd76df.R myself; sha256 62fbe9da… == manifests/legacy_code_sha256.tsv == `git show 3dd76df:src/legacy/…/run_susie_rss.R`) | The first SuSiE call is `do.call(susieR::susie_rss, args)` inside `susie_call` in `run_susie_with_ladder`, wrapped in `tryCatch(..., error = function(e) NULL)`. Before it, the only writes are the two early exits (`write(toJSON(result…), file = opt$output)` + `saveRDS(list(status = "no_variants"…` / `"too_many_variants"…, file = fit_rds_path)`, where fit_rds_path = `sub("\\.json$", ".fit.rds", opt$output)`). No fwrite, sink or other output. `subset` is global. After the call, nothing modifies `subset` before naming (`subset[, z := BETA / SE]` and the rsid-override block both run before the ladder). The naming expression is the same as CURRENT_SCRIPT's: `snp_names <- if ("SNP_ID" %in% names(subset) && !all(is.na(subset$SNP_ID))) { ifelse(is.na(subset$SNP_ID) \| subset$SNP_ID == "", sprintf("%s:%s", subset$CHR, subset$POS), as.character(subset$SNP_ID)) } else {…}` then `make.unique`. Task 2's `$QC/legacy_naming.txt` should record PASS. |
| 3 | FIXED | F4 is blocking whenever comparable; F1 marks a different script sha as not comparable. Precision gaps in F2 below. |
| 4 | FIXED | prelock_tools is outside LOCKED_PATHS. test_storage_on_rs1.r4_scan_paths scans only config/ta_r4, src/python/ta_r4, src/snakemake/scripts/ta_r4, ta_r4_*.smk and Snakefile.ta_r4, so the no-literal rule for the new files rests on the plan alone (stated). |
| 5 | FIXED in costing; the fallback it introduced is wrong (B1) | |
| 6 | FIXED | ≤ 900 tasks per submission (indices ≤ 1000), group lists per task, sequential, > 6 submissions → fallback. |
| 7 | FIXED | Every sbatch named has -t and --mem (Task 2 s4, Task 3 s2/s4/s5/s6, Task 4 s1/s4, Task 5 s2, Task 8 s6, Task 9). PINS (Task 10) has no stated launcher (nit N2). |
| 8 | MOSTLY FIXED | Task 4 checks totals against the 116,550 rows read from the manifest, plus arm stages. Task 2 checks from junit that the new tests ran. The Task 3 verify does not check that F3 passed (F3). |
| 9 | FIXED | The diff is over the whole `r4_lock_gate paths` list (Task 2 s5, Task 4 s3, Task 9) plus run_susie_rss.R, aggregate_qtl_coloc.py, src/snakemake/rules and prelock_pilot_fits.tsv. The pathspec globs `ta_r4_*.smk` / `panels_*.tsv` work as git pathspecs. |
| 10 | FIXED | arm_stage column, W3 + NC, show.md, the (l) wording. Matches ta_r4_qtl.smk ("QTL_legacy in repro_routeL: repro"). |
| 11 | FIXED | The sentinel prehook wraps the real function, and the NC with the `identical()` check removed writes the sentinel. |
| 12 | FIXED | `find -L`. |
| 13 | FIXED | |

## BLOCK

B1. BLOCK: the pre-declared fallback calls the static per-(arm, region) LD-panel branch counts "exact", and check S compares the panel branch with measured LD reasons per (arm, region). Both contradict the order of checks in run_qtl_coloc.R:
- The overlap exit (`sprintf("Only %d overlapping SNPs (need >= 50)", n_snps_overlap)`) runs before every LD branch: `use_identity <- isTRUE(ld_obj$use_identity) || is.null(ld_obj$R)` / `ld_join_stop("use_identity_under_gate"`, the no-names / rownames / class exits, and the catalog / bridge `ld_join_stop`s.
- So in a region whose panel fails a branch, every non-empty row with a named GWAS fit and overlap < 50 is `too_few_snps` / `fit_qtl_overlap`, not the LD reason. Where the branch is identity-under-gate, those rows are a `none` row, not a hard failure.

Consequences:
- In fallback mode, the DRAFT, show.md and Carter would get panel-branch numbers labelled exact that are upper bounds. For an identity-under-gate branch the outcome class itself is wrong (hard_fail vs too_few_snps).
- In full mode, S as written ("static panel-check branch == measured LD reasons per (arm, region)") would STOP whenever any row of such a region fails the overlap check.
- T-B9's "static_panel_checks agree with T-B3's branch outcomes" would pin the wrong rule.

Fix:
- (a) Fallback: only `empty_qtl` (first exit) and `gwas_unnamed` from the F3 early exits (second exit) are exact per row. For a region whose branch yields `too_few_snps`, report its remaining rows as outcome `too_few_snps`, reason `fit_qtl_overlap_or_<ld reason>` (outcome exact, reason not separable). For an identity-under-gate or other hard-fail branch, report `too_few_snps_or_hard_fail` (not measured). Everything else is `not_measured`.
- (b) Define S: for every measured row that passed the overlap check (outcome not in {empty_qtl, gwas_unnamed, fit_qtl_overlap}), its LD reason or hard-fail reason == the static branch of its (arm, region).
- (c) Add a T-B9 fixture where overlap 49 meets a failing panel branch, with an NC.
- (d) Make the Task 5 wording rule say which fallback numbers are outcome-exact and which are bounds.

## FLAG

F1. FLAG (residual from round-1 item 2): the whole fail-closed layer depends on RJ sourcing `R_PROFILE`, and nothing proves that before real data.
- T-B1..T-B9 run under RS (r_coloc: `RSCRIPT=$RS`), not RJ. Task 3 step 2 then goes straight to 150+ real captures at `%50`.
- If the profile were not sourced (R_PROFILE ignored or overridden, an env difference, a capture/runner bug that drops the env), the stubs never install. Nothing then quits 98, and real 16,000-variant fits run. The tripwire acts only afterwards, and up to 50 tasks are already running.
- The tripwire clause "other than a recorded R error before the stub" cannot tell a pre-stub rc 1 from a post-fit crash (for example the unguarded `res <- coloc::coloc.susie(gwas_fit, qtl_fit)` on non-recording arms) unless it has positive evidence that the profile armed.
- I checked: RJ's lib/R/etc has Renviron but no Rprofile.site, its Renviron does not set R_PROFILE, and there is no ~/.Rprofile or ~/.Renviron. So the risk is low, but it is unverified in the plan.

Fix:
- (a) When armed, the profile prints one line `R4_STOP_ARMED <mode> <normalized script>` to stderr. capture and runner require that line on every rc 0 / rc 1 / LD_JOIN_FATAL run; if it is absent, write ABORT.
- (b) New Task 3 step 1b, before any real-data run: an RJ canary using the exact capture_argv and runner argv shapes on fixture inputs (one susie_rss fixture each for CURRENT_SCRIPT and LEGACY_SCRIPT, one runsusie fixture). Require rc 97, the armed line, no sentinel and no fit output. Also require that one run with the flag set and a mismatched script gives rc 98. Anything else = STOP.
- (c) capture and runner strip inherited `R4_STOP_TEST_*` variables, and T-B7 asserts the exact child env.

F2. FLAG: F1 comparability is under-specified and could STOP for provenance reasons unrelated to fidelity. Repro fit JSONs record paths and `policy_hash` but no script sha. `*.ld_receipt.json` carries `git_sha` (for example 49a8f47b…) and the LD sha256, and LEGACY_SCRIPT lives under data/r4, not in git. Measured: 60 EUR repro_routeL fit RDS, of which 41 are named (asthma 5, bmi 11, hypertension 10, stroke 10, t2d 5); the other 19 are early exits. So "≥ 1 comparable per trait" is feasible only if comparability can be established. Fix:
- State the sources:
  - Script sha = `manifests/legacy_code_sha256.tsv` at the receipt's `git_sha`, compared with today's file (62fbe9da…).
  - Input hashes = `sumstats_r4_sha256.tsv` / `catalogs_sha256.tsv` / panel manifest at that commit vs now, plus the receipt's LD sha256.
- Add `--policy` (config/susie_policy.yaml vs the fit's `policy_hash` / receipt `policy_sha256`) and regions_csv to the comparability inputs. Both change `subset`, and so the names, through load_ld_matrix / MIN_LD_*.
- Treat an un-annotated fit (no colnames(alpha)) or an early-exit RDS as "not comparable (no names)", not as a mismatch.

F3. FLAG: the Task 3 verify still lets F3 and F4 failures through:
- F3 is only asserted present, and F3 rows have no defined `comparable` value, so a FAIL F3 row passes the generic "comparable mismatch" check.
- F4 is not asserted at all.
- The pilot-manifest-unchanged check (step 8) is not in the verify.
- The results listing is names-only (`find -L … -type f | sort | sha256sum`), so an overwritten repro fit would not show.

Fix:
- Assert every F3 row PASS. Note that the eligibility table has all 50 keys `eligible true` for both A3_1kg and A2_identity EUR, so 0 early exits are expected.
- Assert F4 rows are either PASS or a single "no comparable" record.
- Compare the sha256 of prelock_pilot_fits.tsv with `pilot_manifest_before.txt`.
- Make the listing `find -L data/r4/results -type f -printf '%p %s %T@\n' | sort | sha256sum`, or sha256 the 96 repro_routeL `.fit.rds` that QTL_legacy reads.

F4. FLAG: fidelity checks F1, F2 and F4 have no NC. Every other gate in the plan has one. Fix: in `$QC/nc_3.txt`, the comparator must FAIL on a names list with one entry dropped or reordered (F1 / F4), and on an F2 doc with one byte changed.

F5. FLAG: PLAN-CHECK-1 is untracked but is @-referenced in `<context>`. PLAN-CHECK-1 and this report (PLAN-CHECK-2) are not in `files_modified` or in Range A's commit list. Range A should commit both, explicit paths, in its plan commit. Also:
- Add them to `files_modified`. Otherwise Task 9's diff scope (start..HEAD ⊆ files_modified) fails if they are committed later, or they stay untracked.
- Widen the Task 1 precondition to `git diff --name-only 43f325c8 HEAD` ⊆ {this PLAN, PLAN-CHECK-1, PLAN-CHECK-2}, in case the orchestrator commits them first.

F6. FLAG (scope): Range B Task 2 is one TDD task with 6 new files, 9 behaviour groups (T-B1..T-B9) and 9 NCs, covering both the R harness and the Python measurement module. That is high for one executor context. Fix (recommended): split into Task 2a (profile + stand-in writer: T-B1, T-B2, T-B4, T-B5, plus the RJ canary from F1) and Task 2b (module: T-B3, T-B6..T-B9), committing after 2a.

## Nits

N1. HANDOFF `headline` still says "plan-check NOT yet run" for the whole execution, and `status` stays "NEXT Range B" until F. Either add to Range A a headline `_PRE_15_9c_A` copy ("15.9c executing; see progress_15_9c.tsv"), or accept and say so.

N2. Task 10: say how PINS runs (local, as in 15.9b, or sbatch with -t / --mem).

N3. Task 3 step 7: `find -L results data …` descends all of data/ (including /rs1 targets) on a login node. Restrict it to the known QTL output roots or run it under sbatch.

N4. T-B4's LEGACY_SCRIPT case must run the real `data/r4/legacy_code/run_susie_rss_3dd76df.R` path, because the profile allow-list rejects a copy. It should fail, not skip, if that file is absent.

N5. Test W3 depends on R fixtures, and the Task 8 verify uses `-m "not r4_heavy"`. Make sure W3 is not marked r4_heavy, or that it runs in the D2 QUICK.

## (b) Standard checks, otherwise PASS

- Tasks have files / action / verify / done; verify commands are runnable (paths exist; `cut -f1` of ls-remote output gives the sha).
- NCs on the gates (MUTATE / LABEL / SHA, plus QUESTION in D2), on Task 2, on check_B / check_D2, on the DRAFT and on the checker.
- Q-159C is gated on the committed blob with the pinned sha and `git diff --quiet 83a867a2 HEAD`; follow-ups 957f747f…
- Q-159CWORD: orchestrator only, in person, no away-delegation, Hold first, none Recommended, counts plus a Revisit option (Revisit → STOP).
- Executors never write reply files (D2 commits the reply as written).
- Explicit-path commits; config.json and the two deleted data/processed/*.md are never staged.
- HANDOFF written indent=1 with no reflow (verified that the round-trip is exact).
- No push / OSF / lock / fit; locked false and n_regions_min 7 asserted in F.
- Single FULL per id vs full_15_9.xml, totals 2,997 + N_new.
- Dependencies are linear A→B→D→D2→E→F, with no cycles.
- No requirement gaps (REQ-OSF-PREREG, REQ-SNAKEMAKE-CI). No deferred scope: Range C is absent.

Verdict: BLOCK (B1). Fix B1; F1 should be fixed before Task 3 runs. Then re-check (round 3).
