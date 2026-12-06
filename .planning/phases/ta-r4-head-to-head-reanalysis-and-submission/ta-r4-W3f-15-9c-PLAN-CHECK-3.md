# 15.9c plan-check round 3 (2026-12-05, gsd-plan-checker, read-only; plan = working-tree revision 3, 1,058 lines; HEAD 43f325c8 == origin). Verdict: BLOCK

Re-verified at HEAD (read-only):
- Q-159C blob sha256 db056536…02a1; follow-ups 957f747f…aec6; ls-remote = 43f325c8.
- `git status --porcelain -- src config tests .planning/amendments` is empty.
- coloc_priors / decision_rules / simulation `locked: false`; n_regions_min 7.
- full_15_9.xml = 2,997 = 2,944 P / 53 S / 0 F; `$Q9/progress_15_9.tsv` ends `K	da5c19e2	0`.
- `r4_lock_gate paths` = 31 entries, none `prelock`; W4a `depends_on` on line 7.
- Every `$Q9` / `$QB` scratch file the plan builds on exists (gate_159b.sh, gate_15_9b_J.txt, check_Q2.py, close.sh, check_15_9.py, passages_15_9b_check.py, capture_rprofile2.R, ledger_15_9.tsv).
- HANDOFF keys `ta_r4_w3f_15_9_progress.pushed` / `ta_r4_w3f_15_9b_progress_2026_12_04.pushed` hold the quoted stale text; the three `*_PRE_15_9c_close` keys are present; `w4a_checkpoint.production_blockers.W3f159c_qtl_none_statuses` exists.

## (a) Round-2 items

| # | Status | Evidence |
|---|---|---|
| B1 | FIXED | run_qtl_coloc.R order checked: `if (n_snps_overlap < 50) {` / `"Only %d overlapping SNPs (need >= 50)"` comes before `ld_obj <- readRDS(opt$ld_matrix)`, `use_identity <- isTRUE(ld_obj$use_identity) \|\| is.null(ld_obj$R)`, `ld_join_stop("use_identity_under_gate",`, the three no-names / rownames / class `too_few_snps` exits, every catalog / bridge `ld_join_stop`, `"Only %d SNPs after LD intersection"`, check_dataset and runsusie. Before the overlap exit there are only `readRDS(opt$gwas_fit)`, the empty-QTL exit and the unnamed-GWAS exit, in that order. `summarise_fallback` order and labels are correct for every path. empty → exact. unnamed → exact. A region whose branch is `too_few_snps:<r>` gives `too_few_snps` either way, so the outcome is exact and the reason is not. A region whose branch is `hard_fail:use_identity_under_gate` gives too_few_snps if overlap < 50, or a non-BELOW_FLOOR LD_JOIN_FATAL leading to ROW FAILED, so that label is a bound. `ok` → not_measured. Off-gate (QTL_legacy, `ld_allele_join false`) an identity panel passes to the identity matrix, so it is `ok`; Design 7 says the branch follows "the arm's flags". S(ii) covers only rows with reason ∉ {empty_qtl, gwas_unnamed, fit_qtl_overlap}. T-B3 has the two overlap-49 combinations, T-B9 pins S and the fallback on them with NCs, the Task 4 verify rejects a bare panel reason or a measured-only outcome in fallback, and Task 5 / W3 carry the qualifiers. |
| F1 | FIXED | Design 1(d) defines the ARMED and INSTALLED lines. Design 2 and 4 require both on every run, else ABORT. rc 1 is accepted only with both lines. The reasoning holds: runsusie sits at `coloc::runsusie(qtl_data, suffix = 2…)` inside `tryCatch`; `quit(97)` is not a condition; coloc.susie (`res <- tryCatch(coloc::coloc.susie(…` / `res <- coloc::coloc.susie(gwas_fit, qtl_fit)`) and the qtl_abf argv come after it. A stub that errors instead of quitting leads to `qtl_susie_failed` rc 0, which is in the tripwire. Every inherited `R4_STOP_*` is stripped, and T-B7 checks the exact child env. Canary step 1b runs before any real-data run with current_97 / legacy_97 / runsusie_97 / mismatch_98, anything else is a STOP, and the verify checks the four cases. One residual gap: see FLAG F1 below. |
| F2 | PARTLY: sources are real, one rule is wrong (BLOCK B1 below) | Checked: 49a8f47b exists and all 60 EUR repro_routeL receipts carry `git_sha` 49a8f47b and `policy_sha256` 81e21eab. legacy_code_sha256.tsv@49a8f47b pins `data/r4/legacy_code/run_susie_rss_3dd76df.R` to 62fbe9da… == today's file. The EUR sumstats rows of sumstats_r4_sha256.tsv and the 12 variants_legacy rows of catalogs_sha256.tsv are row-identical at 49a8f47b and HEAD; panels_legacy_repro.tsv is file-identical. regions_r4.csv differs only in NC_NULL rows, so the 50 QTL regions are identical. Sample receipt LD sha256 == today's file (FTO_16q12 f10be589…). The `policy` rule fails: see B1. |
| F3 | FIXED | The Task 3 verify asserts 100 F3 rows, all PASS / `n/a`; F4 all-PASS or NONE_COMPARABLE; NOT_COMPARABLE consistency; the listing with `%s %T@`; `sha256sum -c` of the repro fits; the pilot sha. The eligibility table has `eligible true` for A3_1kg / A2_identity EUR on every row (145 each, including the 50 QTL keys). |
| F4 | FIXED | T-B10 has NCs for compare_names (drop / reorder / change) and compare_docs (one byte), plus real-data NCs in `nc_3.txt`; the verify counts FAILs (≥ 3, or ≥ 4 in full mode). The FAIL-count check is weak (see nit N2). |
| F5 | FIXED | PLAN-CHECK-1/2/3 are in files_modified and in Task 1 `<files>`. Step 7 commits them by explicit path. The precondition diff ⊆ {PLAN, PC-1, PC-2, PC-3}. The verify runs `ls-files --error-unmatch` on 1 and 2, and a porcelain-clean check on 3 that fails if this file is left untracked. Task 9's scope includes them because start = HEAD before the Range A commit. |
| F6 | FIXED | 2a: profile, writer, T-B1/2/4/5, own test file, commit. 2b: module, T-B3/6–10, commit. The canary moves to Task 3 because it needs `capture_run` / `make_runner`. Coherent; the file ownership of `fixtures/qtl_prefit.py` (2a create, 2b extend) is stated. |
| N1–N5 | FIXED | N1: headline / status at Range A, verified. N2: PINS run locally with junit. N3: named roots; `config/pipeline*.yaml` (6 files) exist. N4: real legacy path, fail-not-skip, sha check. N5: W3 is not heavy, with a collect-0 NC; the D2 verify uses junit. |

## BLOCK

**B1. BLOCK: the F1 / F4 `policy` comparability rule can never pass, so F1 STOPs on every EUR trait and Range B (Task 3) cannot complete.**

Design ("policy: config/susie_policy.yaml today — `git hash-object` == the fit JSON `policy_hash` and `sha256sum` == the receipt `policy_sha256` … both when both are present") compares the wrong hash. Both scripts compute `result$policy_hash <- digest::digest(policy, algo = "sha1")` with `policy <- yaml::read_yaml(opt$policy)`. That is a sha1 of the serialized R list, not a git blob hash. Measured:
- All 41 named EUR repro_routeL fit JSONs (19 `ok` + 22 `non_converged`) carry `policy_hash` 918b50907327f04a416a7744a3624c72cd0d4dd3.
- `git hash-object config/susie_policy.yaml` = 5690c7a4…, which does not match.
- `digest::digest(yaml::read_yaml("config/susie_policy.yaml"), algo="sha1")` under r_coloc = 918b5090…, which matches.
- The receipt's `policy_sha256` 81e21eab… == `sha256sum config/susie_policy.yaml`, which matches.

Because both fields are present on every named fit, every key becomes `NOT_COMPARABLE:policy`. Every trait then has 0 comparable keys, which is the plan's reported STOP. The same rule would also silently make any F4 pilot key non-comparable. (Pilot fits under data/r4/measure_asthma_fix have no receipts, so F4 already lands on NONE_COMPARABLE through `no_provenance`. That outcome is defined and is not part of this BLOCK.)

Fix:
- Replace the policy test with `sha256sum(ARMS[arm]["policy"])` == receipt `policy_sha256`.
- Where the fit JSON has `policy_hash`, also require it to equal `digest::digest(yaml::read_yaml(ARMS[arm]["policy"]), algo = "sha1")`, computed by one RS/RJ call and recorded.
- Use the arm's policy file (`arms.ARMS[arm]["policy"]`; for repro_routeL that is POLICY = config/susie_policy.yaml), not a hard-coded path.
- Correct the Revision 3 F2 row ("`git hash-object`") accordingly.
- Add a T-B10-style unit case: a fixture fit JSON whose `policy_hash` is the digest of the fixture policy gives `comparable true`, and with one policy value changed gives `NOT_COMPARABLE:policy`.

## FLAG

**F1. FLAG (canary inputs): Task 3 step 1b does not assert that the canary argv contains no real-data input path.**

The canary takes `capture_argv` "for a real EUR key with only input-path values replaced by fixture paths". It asserts the script, flags, order and cap, but not that every replacement happened. The canary exists for the case where RJ does not source R_PROFILE. In that case, any `--sumstats` / `--ld-file` / `--ld-dir` / `--variant-list` (or, for runsusie, `--qtl-sumstats` / `--ld-matrix` / `--gwas-fit`) value left pointing at real data would run a real susie_rss or runsusie on real data.

Fix: before submitting, the canary asserts that every path-valued argv element (except the script, `--regions-csv` and `--policy`) resolves under the canary fixture directory, and that `--output` is under `$QC/canary/`. Record the argv in `canary_15_9c.tsv`. Add a T-B7 case where one unreplaced real path raises before any subprocess.

**F2. FLAG (F2 stand-in side for QTL_legacy is under-specified and contradicts T-B7).**

Design 4 and T-B7 say the runner rewrites `--gwas-fit` only for QTL_A3 / QTL_A2, and that a QTL_legacy argv is byte-identical to `qtl_command`'s. Task 3 step 6 needs QTL_legacy rows re-run with stand-ins built from the F1 captures, so it needs exactly that rewrite for QTL_legacy.

Fix: add an explicit `make_runner(..., gwas_fit_override=<standin dir>)` used only by the F2 stand-in pass. Test it in T-B7: it rewrites only `--gwas-fit`, only when given, and its output stays under `$QC`. State that the default runner (Task 4, costing, F2 real side) never sets it.

## Nits

- N1. The Task 1 commit message and the `production_blockers` text say "plan-checks 1 and 2 addressed, revision 3". After this round they should name the actual final check and revision. Update the commit message and the `production_blockers` text to name them.
- N2. The `nc_3.txt` verify counts the substring `FAIL`. Make it count structured rows instead, for example `nc\t<check>\t<case>\tFAIL`, with the expected (check, case) set asserted.
- N3. The rc-0 capture rule allows statuses {too_many_variants, no_variants}. CURRENT_SCRIPT has two `too_many_variants` exits: the cap before LD, and the second one at `saveRDS(list(status = "too_many_variants",` after the LD restriction. Both are pre-fit, so the rule holds. Say so in Design 2 so an executor does not treat the second as unexpected.
- N4. Task 3 is the largest task (canary, captures, fidelity + NCs, static, costing array, F2, history; 6–7 sbatch). It is operational rather than code-heavy, so this is acceptable. If context runs short, the natural split is after step 5, when the mode is fixed.

## (b) Fresh pass, otherwise PASS

- **No real-data SuSiE path found** beyond the F1 conditional above:
  - Captures are stubbed (`do.call(susieR::susie_rss, args)` inside `susie_call` / tryCatch in both scripts). Both scripts call `library(susieR)` at the top, so the INSTALLED line precedes every early exit.
  - Every exit before the first call writes only `--output` and the derived `.fit.rds`. In CURRENT_SCRIPT `subset` does not change between the ladder and `snp_names`. A stub write error leads to `ladder_exhausted` or a non-allowed rc-0 status, which means ABORT.
  - Runner rows are stubbed, and the second qtl_abf `run(fargv…)` is refused.
  - Static checks only read panels.
  - Earlier-pipeline evidence only reads JSONs.
  - run_qtl_coloc.R has no other SuSiE / coloc fit call before runsusie (`ld_allele_join.R` / `qtl_orient.R` contain none).
  - `write_status_json` / `attach_ld_provenance` carry no gwas-fit path, so `compare_docs` without `argv` is a fair F2 comparator.
- **Verifies runnable:**
  - Spot-run: `r4_lock_gate paths`, the full_15_9.xml tally, the locked / n_regions_min reads, the blob sha, ls-remote `cut -f1`.
  - HANDOFF key paths used in the Task 1 and Task 10 verifies exist.
  - The Task 4 parse of `# total` / `# mode` matches the Design 8 header format.
- **Standard rules hold:**
  - Gate pins db056536… / 957f747f… on the committed blob, with `git diff --quiet 83a867a2`.
  - Q-159CWORD is asked in person only, with no away-delegation, Hold first and none Recommended, counts plus a Revisit option (Revisit → STOP).
  - Executors never write reply files.
  - Commits use explicit paths; config.json and the two deleted data/processed/*.md are never staged.
  - HANDOFF is written with indent=1, ensure_ascii=False and a trailing newline, with a no-reflow check.
  - Every sbatch has -t and --mem (2a, 2b, canary, captures, static, costing, F2, history, Task 4 arrays, QUICK ×2, dry run, FULL). PINS runs locally.
  - No push / OSF / lock / fit.
  - Task 10 asserts locked false and n_regions_min 7.
  - One FULL per id vs full_15_9.xml (2,997 + N_new).
  - Dependencies are linear A→B(2a→2b→3→4)→D→D2→E→F.
  - REQ-OSF-PREREG and REQ-SNAKEMAKE-CI are covered; Range C is absent; nothing deferred is in scope.

Verdict: **BLOCK** (B1, the policy-hash rule). The fix is a small rule change plus one unit case. Fix F1 and F2 in the same revision. After that, a narrow round-4 check of B1 / F1 / F2 only is enough.
