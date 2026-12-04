---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.9c
slug: W3f-15-9c-qtl-none-statuses
type: execute
wave: 15.9
depends_on: ["ta-r4-W3f-15-9b-review-followon"]   # closed at da5c19e2 (Range K); W4a-T3 lock presentation waits on this plan
gap_closure: true
files_modified:
  # Range A
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md   # this file, committed in Range A
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt   # orchestrator-written (untracked at planning); staged as is, never edited
  - .planning/DECISIONS.md
  - .planning/HANDOFF.json            # Range A (push-state correction) and Range F (close)
  # Range B (measurement code + tests; no production code changes)
  - src/python/ta_r4/measure_qtl_none_statuses.py                         # NEW
  - src/snakemake/scripts/ta_r4/stop_before_fit_profile.R                  # NEW (R_PROFILE stub, inert unless its env flag is set)
  - src/snakemake/scripts/ta_r4/write_names_standin_fit.R                  # NEW
  - tests/ta_r4/test_measure_qtl_none_statuses.py                          # NEW
  - tests/ta_r4/fixtures/qtl_prefit.py                                     # NEW fixture builder (QTL / fit / panel / catalog fixtures per branch)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/qtl_none_status_counts.tsv   # NEW, measured counts (committed)
  - tests/m3/test_source_freeze_pins.py                                    # conditional: declared only if the K-3 containment / tree pins enumerate src/snakemake/scripts/ta_r4 and the run shows it
  - tests/ta_r4/test_lock_gate.py                                          # conditional, as above (only if a tree inventory test lists ta_r4 files)
  # Range D: scratch only ($QC/word_15_9c/*) + STATE.md
  # Range D2
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-Q-159CWORD-reply-<date>.txt   # orchestrator-written after Carter answers in person; staged as is
  - .planning/amendments/osf-amendment-r4-DRAFT.md
  - tests/ta_r4/test_prelock_disclosure_15_9c.py                           # NEW (test W3)
  - tests/ta_r4/test_prelock_disclosure_15_9b.py                           # declared, only if in the dry-run set
  - tests/ta_r4/test_prelock_disclosure_15_9.py                            # declared, only if in the dry-run set
  - tests/ta_r4/test_amendment_text.py                                     # declared, only if in the dry-run set
  # Range F
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md   # depends_on only
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-SUMMARY.md   # NEW
  # every range
  - .planning/STATE.md
autonomous: false
requirements:
  - REQ-OSF-PREREG
  - REQ-SNAKEMAKE-CI

must_haves:
  truths:
    - "gate_159c.sh passes for the Q-159C decision file (sha256 db056536…02a1, 7 lines, line 4 and line 7 asserted whole) and the 15.9b follow-ups record (sha256 957f747f…aec6, 14 lines, line 4 asserted whole) before any edit; NCs MUTATE / LABEL / SHA exit 2; the decision file is committed in Range A byte-identical to what the orchestrator wrote"
    - "Carter's decision is implemented as decided: qtl_susie_failed, qtl_dataset_invalid and too_few_snps stay method `none`; no production code changes in 15.9c (run_qtl_coloc.R, run_coloc_pair_r4.R, run_qtl_group_r4.py, aggregate_qtl_coloc.py, run_susie_rss.R byte-identical start..end)"
    - "Records no longer say da5c19e2 is unpushed: STATE ★ block and HANDOFF headline / resume_on_reconnect corrected (old text kept under _PRE_15_9c_push keys / an in-place CORRECTED note), only after `git ls-remote origin m3-W2-aou-deltas` == da5c19e2"
    - "For every config/ta_r4/qtl_manifest.tsv row × QTL arm (QTL_A3, QTL_A2, QTL_legacy) the pre-fit outcome is measured with the production run_qtl_group_r4.run_row and run_qtl_coloc.R, stopped at coloc::runsusie by an env-gated R_PROFILE stub; GWAS fit names for A3_1kg / A2_identity come from production run_susie_rss.R stopped at susieR::susie_rss; no SuSiE call executes anywhere (stub call counts, NCs); manifests/prelock_pilot_fits.tsv and the data/r4/results listing unchanged"
    - "The stand-ins are shown faithful before the counts are used: captured names == colnames(fit$alpha) (minus `null`) for every comparable repro_routeL EUR fit; QTL_legacy per-row outcome with the real fit == with the stand-in on the sample groups; every pre-fit branch byte-identical with and without the profile on fixtures"
    - "manifests/qtl_none_status_counts.tsv: per arm, outcome and reason, row counts reconciling exactly to the manifest rows (each qtl_row_id once per arm); qtl_susie_failed recorded as not measurable before the fits, with the count of rows that reach runsusie as its upper bound, plus any earlier-pipeline status evidence read from existing JSONs"
    - "(l) wording for all three statuses drafted by script from code-read names and the committed counts, audited by a fresh read-only agent, and shown to Carter ONCE at the blocking STOP Q-159CWORD together with the counts, with the option to revisit Q-159C (`Revisit` → plan STOPs, back to the orchestrator)"
    - "After `Approve as written`: passage inserted byte for byte; test W3 green with NCs; passages_15_9c_check.py: every earlier approved passage and the new one present once by sha256; DRAFT is not in LOCKED_PATHS (asserted, unchanged)"
    - "One FULL reconciled per id against data/r4/tmp/w3f/q159/full_15_9.xml (2,997 ids = 2,944 P / 53 S / 0 F) with ledgers B and D2; diff scope ⊆ this plan; HANDOFF W3f159c_qtl_none_statuses RESOLVED with W3f159c_qtl_none_statuses_PRE_15_9c; no push, OSF, lock or fit; config/ta_r4/*.yaml locked: false; confirmatory.n_regions_min 7"
  artifacts:
    - path: "src/python/ta_r4/measure_qtl_none_statuses.py"
      provides: "argv builders, stand-in fits, per-row measurement through run_qtl_group_r4.run_row, classification, summary"
    - path: "src/snakemake/scripts/ta_r4/stop_before_fit_profile.R"
      provides: "env-gated stubs for susieR::susie_rss (names capture) and coloc::runsusie (marker), inert when unset"
    - path: "tests/ta_r4/test_measure_qtl_none_statuses.py"
      provides: "branch fidelity, inertness, capture, stand-in, write-guard and reconciliation tests"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/qtl_none_status_counts.tsv"
      provides: "the measured counts the DRAFT and Carter see"
    - path: "tests/ta_r4/test_prelock_disclosure_15_9c.py"
      provides: "test W3 (passage present, names and numbers == code / manifest)"
  key_links:
    - from: "measure_qtl_none_statuses.measure_group"
      to: "ta_r4.run_qtl_group_r4.run_row"
      via: "run= injection that rewrites only --gwas-fit (A3/A2) and adds the profile env"
      pattern: "run_row\\("
    - from: "measure_qtl_none_statuses.capture_argv"
      to: "ta_r4.commands.fit_command"
      via: "same argv except --output under $QC (refuses any other difference)"
      pattern: "fit_command"
    - from: "tests/ta_r4/test_prelock_disclosure_15_9c.py"
      to: "manifests/qtl_none_status_counts.tsv"
      via: "DRAFT numbers == manifest counts"
      pattern: "qtl_none_status_counts"
---

<objective>
Carter's 15.9b follow-up item 2 (W3f-carter-15-9b-followups-decided-2026-12-04.txt, b8fb6375) and his in-person
decision on the 15.9c question (W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt: "it stays none"): QTL rows
with status `qtl_susie_failed`, `qtl_dataset_invalid` and `too_few_snps` stay method `none`. They are not disclosed
yet. 15.9c (1) measures how often each status occurs, with no SuSiE fit of any kind; (2) shows Carter the counts with
the (l) wording, and he may revisit his answer there; (3) inserts the approved (l) disclosure. No production code
changes. One FULL. No push.

Range letters follow the planning brief. Range C (conditional code for "fail the job") is ABSENT: Carter decided
"it stays none" before planning ended, so no code change is planned. If he revisits at Q-159CWORD, this plan STOPs and
a new plan is written.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<execution_model>
One general-purpose agent per range, strictly in this order. Each range reads <context>, its tasks,
`$QC/progress_15_9c.tsv` and earlier `$QC/` ledgers. It ends by appending `<range>\t<commit sha(s)>\t<rc of its verify>`
to `$QC/progress_15_9c.tsv`, updating STATE.md's 15.9c progress line in its own commit, and handing back (commits,
files, every gate command with its rc, RED / NC records, ledger and redeclared rows, deviations). A failed verify =
STOP; the next range does not start. Nothing else commits while a range runs. No range starts while an earlier
range's Slurm job runs against the tree.

| Range | Tasks | Scope | Suite gate |
|---|---|---|---|
| A | 1 | gate (Q-159C, follow-ups), push-state correction, DEC, plan commit | gate only |
| B | 2, 3, 4 | measuring code (TDD), fidelity checks on real data, full measurement (Slurm array), counts manifest | targeted, PINS, QUICK + check_B |
| (C) | — | absent (Carter: "it stays none") | — |
| D | 5, 6, 7 | (l) wording + dry run; independent audit (orchestrator spawns the auditor); STOP Q-159CWORD | dry run |
| D2 | 8 | reply gate, DRAFT insertion, test W3, passages check | wording tests + QUICK + check_D2 |
| E | 9 | single FULL + diff-scope check | FULL |
| F | 10 | close records | PINS |
</execution_model>

<question>
Gated decision records (orchestrator-written; gated in Range A; never written, edited or re-asked by an executor):
- `W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt` (Q-159C; UNTRACKED at planning, committed as is in
  Range A), 7 lines, sha256 `db056536a2b791825ceb5de1343bb1347b1573b97cfefb6a06ed88708fcd02a1`. Asserted whole
  (`grep -qxF`, once each): line 4 `Carter's reply (verbatim, typed in person in the main session): "it stays none"`;
  line 7 (`tail -n 1`) `Consequence: no code change for qtl_susie_failed; all three statuses (qtl_susie_failed,
  qtl_dataset_invalid, too_few_snps) stay method \`none\` and are disclosed in DRAFT clause (l).` (the executor copies
  line 7 into the gate from `sed -n 7p` of the file AFTER the sha256 check, and the gate then asserts it whole).
- `W3f-carter-15-9b-followups-decided-2026-12-04.txt` (b8fb6375), 14 lines, sha256
  `957f747ff08ceb16546bb14f964dd624418941392c533e9a8a44b0956bb7aec6`; line 4 asserted whole:
  `Carter's reply (verbatim): "go with thewe recommendations. i agree"` (typo is Carter's; keep it).

Q-159CWORD (Range D, Task 7) — the ONLY question of this plan. Line 1 `Question Q-159CWORD (<YYYY-MM-DD>): ` +
`$QC/word_15_9c/question.txt`; options in this order, none Recommended:
1. `Hold — do not insert`  2. `Approve as written`  3. `Reword (give the wording)`
4. `Revisit Q-159C: qtl_susie_failed fails the job`  5. `Other`.
2-line reply file `W3f-carter-15-9c-Q-159CWORD-reply-<date>.txt`, written by the ORCHESTRATOR only after Carter
answers in person (the auto-mode classifier refuses delegated reply files; the away-delegation rule does NOT apply to
this question); sha256 stated in the Range D2 resume message. Proceed only on line 2 ==
`Carter reply (verbatim, selected option): Approve as written`. Revisit → STOP; the orchestrator plans anew.

Not re-asked, ever: Q-159REV, Q-159REVINT, Q-159REVWORD, Q-159REVQ, Q-159C.
</question>

<context>
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9b-followups-decided-2026-12-04.txt
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVINT-reply-2026-12-03.txt
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md
@src/snakemake/scripts/run_qtl_coloc.R
@src/python/ta_r4/run_qtl_group_r4.py
@src/python/ta_r4/measure_fit_eligibility.py

**Standing rules (the 15.9 / 15.9b standing rules apply; additions):**
- `$P` = .planning/phases/ta-r4-head-to-head-reanalysis-and-submission; `$Q9` = data/r4/tmp/w3f/q159; `$QB` = $Q9/fo;
  `$QC` = data/r4/tmp/w3f/q159c (this plan's scratch). data/r4 is a symlink into /rs1: scratch is not committable;
  scratch scripts are recorded by sha256 in the DEC / SUMMARY.
  `PY=/rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11`;
  `RS=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript` (tests);
  `RJ` = the production job env's Rscript (the env 15.9b measured, `/rs1/researchers/c/ckclinto/conda_envs/smk_job_envs/ta_r4/516ec2091adc39b232503aaa1cee4352_/bin/Rscript`; Range A re-resolves it through `ta_r4.conda_job_env` / `bin/r4_fire.sh` and records it; different or missing = STOP). Real-data measurement runs under RJ (PATH prefixed with its bin) so package versions equal production.
  pytest only from smoke_dev, `python -B -m pytest … -p no:cacheprovider`.
- Slurm: `sbatch -p compute -A clintonlab_cpu -q normal -t <T> [--constraint=cascadelake --mem=<M> --array=…]`, ALWAYS
  `-t`. Before an array, read the QOS limits read-only (`sacctmgr -n show qos normal format=MaxWall,MaxSubmitPU,MaxTRESPU`;
  `scontrol show config | grep MaxArraySize`) and size the array within them.
- TDD: each new assertion RED first (`$QC/red_<task>.txt`), then GREEN, with an NC seen to fail (`$QC/nc_<task>.txt`).
  Pin behaviour (return value, exit code, bytes), never grep of source. In-place NCs: copy to `$QC/nc_bak/`, sha256
  before, restore, sha256 equal after. Python NCs in a fresh `python -B` or by compile().
- Ledgers: `$QC/ledger_<range>.tsv` (`kind\tjunit_id\treason`; kind new / declared / rename). Re-declaration rule as
  15.9b: an id already in `$Q9/ledger_15_9.tsv` keeps its first kind, is not re-entered, and is listed in
  `$QC/redeclared_<range>.tsv` (`junit_id\tfirst_ledger\tfirst_kind\treason`). Per-range `$QC/check_<range>.py` from
  `$QB/check_Q2.py`, re-based on `$Q9/full_15_9.xml` (2,997 ids: 2,944 P / 53 S / 0 F) with ledgers of this plan only;
  duplicate-id assertion kept. Suite results read from junit XML (tests > 0, failures + errors == 0).
- Commits: explicit paths only (never `git add .` / `-A`; never `.planning/config.json`; never the two deleted
  `data/processed/mtag/AFR/AFR_STROKE_MAX_FDR_ABOVE_THRESHOLD.md` / `data/processed/mtcojo/AFR/AFR_LD_INSUFFICIENT_FOR_MTCOJO.md`);
  `git fsck --connectivity-only` before each; on "invalid object" / "Error building trees" follow memory
  reference_gpfs_git_object_store_loss (restore from the origin mirror, re-add the same paths), never `git reset`;
  unrecovered = STOP. Never push (push only on Carter's own word, relayed by the orchestrator; not in this plan).
- Cite code by quote + unique context, never by line number alone.
- Forbidden: any SuSiE call on real data (no GWAS fit, no QTL fit, no pilot, no production fire); any new file under
  data/r4/results; any change to manifests/prelock_pilot_fits.tsv; OSF; push; lock; edits to config/ta_r4/*.yaml
  (locked: false; confirmatory.n_regions_min 7); edits to run_qtl_coloc.R, run_coloc_pair_r4.R, run_qtl_group_r4.py,
  aggregate_qtl_coloc.py, run_susie_rss.R; an executor writing or editing a Carter reply / decision file;
  re-asking an answered question. Fixture fits inside tests (synthetic data, as existing tests already do) are
  allowed; they are not pilot or production fits.
- Keep edits simple; rationale in commit messages, not in code or DRAFT prose.

**Facts measured at HEAD da5c19e2 (2026-12-04; Range A re-measures into `$QC/citations_15_9c.tsv`).**
- Push state: `git log origin/m3-W2-aou-deltas -1` = da5c19e2 (local tracking ref). Stale text: STATE.md ★ RESUME
  block heading "Range K records commit NOT PUSHED (origin at b7488ec3)."; HANDOFF `headline` "Records commit NOT
  pushed."; HANDOFF `resume_on_reconnect[1]` "(…; Range K records commit NOT PUSHED; origin at b7488ec3)". HANDOFF
  `production_blockers.W3f159c_qtl_none_statuses` = "OPEN 2026-12-04 (planned 15.9c, …) … Not planned yet".
- run_qtl_coloc.R (QTL_A3 / QTL_A2 / QTL_legacy all call it via `run_qtl_group_r4.qtl_command`), statuses written by
  `write_status_json(...)` then `quit(status = 0)`, in this order:
  `"QTL sumstats file is empty"` (too_few_snps); `"Cannot extract SNP names from GWAS fit"` (too_few_snps; reached
  when the GWAS fit RDS has neither `colnames(alpha)` nor `names(pip)`, e.g. an early-exit RDS `list(status =
  "too_many_variants", …)` or an un-annotated fit); `sprintf("Only %d overlapping SNPs (need >= 50)", …)`
  (too_few_snps, GWAS × QTL best-key overlap); LD: `"LD matrix has no row/col names and no variants metadata"`,
  `"LD rownames length %d != nrow %d"`, `"LD matrix has no row/col names"`, `"LD .rds has unexpected class: %s"`
  (too_few_snps); under `--ld-allele-join true` an identity panel is `ld_join_stop("use_identity_under_gate", …)` (a
  hard failure: not in run_qtl_group_r4.BELOW_FLOOR → `ROW FAILED`), below-floor bridging is
  `LD_JOIN_FATAL reason=panel_bridge_below_threshold` / `qtl_orient_below_threshold` (BELOW_FLOOR → method none,
  status `ld_join_fatal:<reason>`; already disclosed in (l) "Rows below the 50-variant bridge floor are kept with
  method `none`."); off the gate `"Only %d SNPs after LD intersection (need >= 50)"` (too_few_snps);
  `coloc::check_dataset(qtl_data, req = "LD")` error → `write_status_json("qtl_dataset_invalid",
  conditionMessage(e))`; then `coloc::runsusie` twice → `write_status_json("qtl_susie_failed", "runsusie() failed
  after retry with max_iter=200")`. The script loads `library(coloc)` and `library(susieR)` at the top.
- coloc 5.2.3 `check_dataset` (r_coloc env) stops on: any NA in a recognised element (beta, varbeta, MAF, snp,
  position, N, type, sdY, LD), duplicated snp, MAF ≤ 0 or ≥ 1, length mismatch, LD not square / dimnames mismatch /
  SNPs missing from LD. Its `warning("minimum p value is …")` is a warning, not caught by the error handler. All of
  these are decided before any fit, so running the real check is measurement, not fitting.
- run_qtl_group_r4.run_row: `Path(odir, f"{rid}.json").unlink(missing_ok=True)`; `p = run(argv, capture_output=True,
  text=True)`; non-zero rc without a BELOW_FLOOR `LD_JOIN_FATAL` → `ROW FAILED`, `return None`; rc 0 → statuses
  `success` / NO_CS / else `doc["method"] = "none"` (status kept → aggregate_qtl_coloc.method_columns none_status =
  status). `run` is injectable; odir / tmpdir are arguments.
- run_coloc_pair_r4.R `qtl_bridge` (`stopped("too_few_snps", "fit_qtl_overlap")`, `"ld_unnamed"`,
  `"ld_rownames_length"`, `"ld_class"`, `"ld_overlap"`) is reached only from `qtl_abf_main` after run_qtl_coloc.R
  returned a NO_CS status, and any non-ok result there is `fail("BRIDGE", …)` (hard failure, FALLBACK FAILED). It
  therefore produces no method-`none` row; 15.9c records it as "not a none-row source" and does not measure it.
- GWAS fit names: run_susie_rss.R names the fit after the fit: `snp_names <- if ("SNP_ID" %in% names(subset) &&
  !all(is.na(subset$SNP_ID))) { ifelse(is.na(subset$SNP_ID) | subset$SNP_ID == "", sprintf("%s:%s", subset$CHR,
  subset$POS), as.character(subset$SNP_ID)) } else {…}` then `snp_names <- make.unique(snp_names)` and
  `coloc:::annotate_susie(fit, snp_names, R)` (a silent annotate failure saves an un-annotated fit). `subset` is not
  modified between the ladder's first `do.call(susieR::susie_rss, args)` and that naming. The production cap is
  `commands.SUSIE_MAX_VARIANTS = 16000`; fit_command = `["env", "SUSIE_MAX_VARIANTS=16000", "Rscript", script, …,
  "--output", paths.fit_json(arm, …)]`.
- No production fits exist: data/r4/results has only repro_k2d_routeC, repro_k2d_routeL, repro_routeC, repro_routeL
  (96 `.fit.rds`), repro_sh2b3_L10, repro_sh2b3_r2. QTL_legacy's fit arm is repro_routeL, so its production QTL rows
  will read those existing RDS files; QTL_A3 / QTL_A2 fit arms (A3_1kg, A2_identity) have no fits.
- config/ta_r4/qtl_manifest.tsv: 116,550 rows (10 regions; 865 rows with `n_qtl_variants_in_window` < 50, 0 with 0);
  manifests/qtl_compute_estimate.tsv: 899 groups, t_row 2.397 s = fixture lower bound, "UNMEASURED on real data".
- measure_fit_eligibility.measurement_argv is the precedent for a read-only, output-redirected fit_command run (it
  refuses an output under a result dir). The 15.9 capture (`$Q9/capture_rprofile2.R`, loaded as R_PROFILE) is the
  precedent for an R_PROFILE hook that leaves the script unchanged.
- DRAFT (l) is one paragraph (line starting `(l) **Negative controls and QTL scope.**`); anchor for the new passage:
  `So are rows for which \`coloc.susie\` returns no summary or no finite PP.H4.` The DRAFT is NOT in
  r4_lock_gate.LOCKED_PATHS (31 entries; directories `src/python/ta_r4`, `src/snakemake/scripts/ta_r4` are).

**Design (planner; Range A's DEC records it).**
- Measurement = production code stopped just before the first SuSiE call. No reimplementation of the R conditions.
  1. `stop_before_fit_profile.R` (loaded via `R_PROFILE`; it first sources the env's own `R_HOME/etc/Rprofile.site`
     if one exists, so only the stubs differ). Inert unless `R4_STOP_BEFORE_FIT` is set. With
     `R4_STOP_BEFORE_FIT=susie_rss` and run_susie_rss.R in `commandArgs()`: `setHook(packageEvent("susieR",
     "onLoad"), …)` replaces `susie_rss` in the susieR namespace with a stub that reads `subset` from
     `globalenv()`, derives the names with the SAME expression the script uses after the fit (quoted in <context>;
     the stub file cites it by quote), writes `$R4_STOP_OUT` (one name per line, no header) and calls
     `quit(save = "no", status = 97)`. With `R4_STOP_BEFORE_FIT=runsusie` and run_qtl_coloc.R in `commandArgs()`:
     replaces `runsusie` in the coloc namespace with a stub that writes `<--output>.reached_runsusie.json`
     (`{"n_snps": length(d$snp)}`) and quits with status 97. The real susie_rss / runsusie never run (each stub
     also asserts on entry that it is the first call).
  2. GWAS names (A3_1kg, A2_identity, EUR; the (trait, region) pairs the QTL manifest uses): `capture_argv(arm,
     trait, region, out_dir)` = `commands.fit_command(...)` with only `--output` moved under `$QC/capture/` (refuses
     a result dir, refuses any other difference, keeps SUSIE_MAX_VARIANTS=16000) run under RJ with the susie_rss
     stub. rc 97 + names file → names; rc 0 + an early-exit RDS at the scratch output → that RDS is the stand-in
     as is (production would write the same early exit; run_qtl_coloc.R then writes "Cannot extract SNP names");
     any other rc = STOP for that key with stderr recorded.
  3. Stand-in fit: `write_names_standin_fit.R names.txt out.rds` writes `structure(list(alpha = matrix(0, 1, n,
     dimnames = list(NULL, names)), pip = setNames(numeric(n), names)), class = "susie")`. It carries names only;
     run_qtl_coloc.R reads nothing else from the fit before runsusie (the fit's `sets` are read after).
  4. Per row: `measure_group(qtl_arm, region, source, qtd, out)` calls `verify_inputs.verify(
     run_qtl_group_r4.group_inputs(arm, rows), run_qtl_group_r4.INPUT_MANIFESTS)` plus the arm's panel manifest
     for the region panel, then `run_qtl_group_r4.run_row(qtl_arm, row, region_id, odir=$QC/rows/<arm>/…,
     tmpdir=$QC/tmp/<arm>/…, pri, sdy, run=runner)`. `runner(argv, **kw)` rewrites ONLY `--gwas-fit` to the
     stand-in for QTL_A3 / QTL_A2 (QTL_legacy keeps the real repro_routeL RDS path), adds `R_PROFILE`,
     `R4_STOP_BEFORE_FIT=runsusie`, PATH with RJ's bin, and records (rid, rc, marker, LD_JOIN_FATAL reason).
     A write guard refuses any argv output / odir / tmpdir under a `paths.result_dirs(...)` dir or `data/r4/results`.
  5. `classify(record, doc)` → `outcome` and `reason`: method-none JSON statuses (`too_few_snps` with reason from the
     message: `empty_qtl`, `gwas_unnamed`, `fit_qtl_overlap`, `ld_unnamed_variants`, `ld_rownames_length`,
     `ld_unnamed`, `ld_class`, `ld_overlap`; `qtl_dataset_invalid` with the coloc message; `ld_join_fatal:<reason>`);
     rc 97 + marker → `reached_runsusie` (the rows where `qtl_susie_failed` could occur; its upper bound);
     other non-zero → `hard_fail` with the LD_JOIN_FATAL reason or `rc=<n>`. Unknown message = error (STOP), never
     a silent bucket.
  6. Counts: `summarise` → `manifests/qtl_none_status_counts.tsv` (`qtl_arm outcome reason n_rows`, then one
     `# total` line per arm == the arm's manifest row count, `# measured_at <HEAD sha>`, `# inputs_sha256 <…>`,
     `# rows_tsv_sha256 <sha of $QC/qtl_row_outcomes.tsv.gz>`); each qtl_row_id once per arm
     (`id_reconcile.reconcile`).
- Fidelity (Range B Task 3, before the full run): F1 capture vs every repro_routeL EUR fit of a QTL (trait, region)
  whose recorded inputs (fit JSON `sumstats`, `variant_catalog_path`, `ld_file_declared` or the arm's ld_dir) re-hash
  equal to the current files: run capture with `commands.fit_command("repro_routeL", …)` (output redirected) and
  require names == `colnames(fit$alpha)` minus `null` (ordered); ≥ 1 comparable fit per EUR trait, 0 mismatches,
  else STOP. F2 QTL_legacy with the real fit vs with the stand-in built from F1's names, on every row of the two
  smallest QTL regions (9p21_CDKN2A, FTO_16q12): per-row (outcome, reason, JSON bytes minus `argv`) identical.
  F3 capture early exits == w3f_fit_eligibility_eafqc.tsv `eligible` false for the same keys (differences listed,
  STOP). F4 (supplementary) prelock pilot A3_1kg fits whose inputs re-hash equal: names == colnames(alpha).
- Not measurable before the fits, stated as such: `qtl_susie_failed`; a GWAS fit that would fail its ladder
  (`ladder_exhausted`) or whose annotate_susie fails (both make the GWAS names absent → too_few_snps
  "Cannot extract SNP names"). Earlier-pipeline evidence (Task 3 step 5) is read from existing QTL JSONs only.
- Wording placement: one new passage in (l) right after the anchor; plain; names as the code spells them; counts
  from the committed manifest; no rationale. qtl_bridge's too_few_snps is not mentioned (it yields no `none` row).
</context>

<interfaces>
From src/python/ta_r4/run_qtl_group_r4.py:
```python
QTL_ARMS = {"QTL_A3": {"fit_arm": "A3_1kg", ...}, "QTL_A2": {"fit_arm": "A2_identity", ...}, "QTL_legacy": {"fit_arm": "repro_routeL", ...}}
BELOW_FLOOR = ("panel_bridge_below_threshold", "qtl_orient_below_threshold")
INPUT_MANIFESTS = (verify_inputs.QTL_HARMONIZED, verify_inputs.SUMSTATS, verify_inputs.CATALOGS)
def qtl_command(qtl_arm, row, output, sdy) -> list
def run_row(qtl_arm, row, region_id, odir, tmpdir, pri, sdy, run=subprocess.run) -> str | None
def group_rows(rows, region, source, qtd) -> list
def group_inputs(qtl_arm, rows) -> list
def region_ids(regions_csv=None) -> dict; def priors(path=COLOC_PRIORS) -> dict; def qtl_sdy(source, cfg_path=QTL_SOURCES) -> float
```
From src/python/ta_r4/commands.py: `SUSIE_MAX_VARIANTS = 16000`; `def fit_command(arm, trait, ancestry, region_safe, config, *, region_id=None) -> list`
From src/python/ta_r4/measure_fit_eligibility.py: `def measurement_argv(arm, trait, ancestry, region_safe, config, out_dir, rscript, *, region_id=None)` (pattern to copy: refuse result dirs, check prefix)
From src/python/ta_r4/verify_inputs.py: `def verify(files, manifests, repo=".") -> None` (raises InputIntegrityError); `SUMSTATS, CATALOGS, QTL_HARMONIZED`
From src/python/ta_r4/harmonize_qtl_r4.py: `MANIFEST`; `def manifest_rows(manifest=MANIFEST)`; `def group_index(rows)`; `def harmonized_path(source, qtd, feature, region)`
From src/python/ta_r4/id_reconcile.py: `def reconcile(expected, observed) -> Reconciliation` (`.ok`, `.summary()`)
From src/python/ta_r4/paths.py: `fit_rds`, `fit_json`, `panel_path`, `panel_manifest_path`, `catalog_path`, `result_dirs`
From src/python/aggregate_qtl_coloc.py: `def method_columns(data, json_path) -> dict` (none_status = doc status for method none)
</interfaces>

<tasks>

<!-- ============================== RANGE A ============================== -->

<task type="auto">
  <name>Task 1 (Range A): preconditions; gate_159c.sh; push-state correction; DEC opening 15.9c; plan + decision file commit</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt, .planning/DECISIONS.md, .planning/STATE.md, .planning/HANDOFF.json</files>
  <action>
    1. `mkdir -p $QC`; `git rev-parse HEAD > $QC/start_15_9c.txt`. Assert (miss = STOP): HEAD == da5c19e2; no ta-r4 job in
       `squeue -u $USER`; `git status --porcelain -- src config tests .planning/amendments` empty; last
       `$Q9/progress_15_9.tsv` row starts `K\tda5c19e2`; coloc_priors / decision_rules / simulation yaml `locked: false`;
       decision_rules confirmatory.n_regions_min 7; the Q-159C decision file is untracked and the only untracked file
       under `$P` matching `W3f-carter-15-9c*`.
    2. `$QC/gate_159c.sh` from `$QB/gate_159b.sh` (staging copy + cmp, sha256 pin, CR check, line count, each asserted line
       present once with `grep -qxF`, `tail -n 1`; hooks GATE_NC_MUTATE / GATE_NC_LABEL / GATE_NC_SHA / GATE_NC_QUESTION).
       QIDs: `Q-159C` and `FOLLOWUPS-159B` per <question>; an empty 2-line slot `Q-159CWORD` (question
       `$QC/word_15_9c/question.txt`; exit 2 until filled). It first runs `bash $QB/gate_159b.sh` with the QID list
       recorded in `$QB/gate_15_9b_J.txt` (rc 0). Real gate rc 0; NCs MUTATE, LABEL, SHA exit 2 for each of the two QIDs →
       `$QC/gate_15_9c_A.txt`.
    3. RJ: resolve and record in `$QC/rj.txt` (path, `RJ --version` line, sha256 of `RJ`'s libR.so); differs from <context> = STOP.
    4. Push state: `git ls-remote origin refs/heads/m3-W2-aou-deltas` → `$QC/ls_remote.txt`; its sha must be da5c19e2…
       (full sha), else STOP with the record untouched. Then correct, insertion-only:
       - STATE.md ★ block heading: append ` (CORRECTED 2026-12-04, 15.9c Range A: da5c19e2 was pushed on 2026-12-04 at Carter's
         direct request to the Range J agent; origin == da5c19e2, `git ls-remote` <date-time>.)` — the old words stay.
       - HANDOFF.json (script `$QC/handoff_A.py`, json load/dump with the file's indent): `headline_PRE_15_9c_push` = old
         `headline`; `headline` = old text with "Records commit NOT pushed." → "Records commit pushed (origin == da5c19e2,
         2026-12-04, Carter's request). NEXT: 15.9c (QTL none statuses), plan ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md.";
         `resume_on_reconnect_PRE_15_9c_push` = old list; `resume_on_reconnect[1]` "NOT PUSHED; origin at b7488ec3" →
         "pushed 2026-12-04; origin == da5c19e2"; `resume_on_reconnect[2]` points at this plan; also every other string
         that da5c19e2 wrote (`git show da5c19e2 -- .planning/HANDOFF.json`) and that claims the records commit is unpushed
         (listed in `$QC/push_text_sites.tsv`, each corrected the same way with its `_PRE_15_9c_push` copy).
         `production_blockers.W3f159c_qtl_none_statuses` gains " — PLANNED <date>: ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md;
         Carter Q-159C 'it stays none' (in person)". Assert: key count == before + added; every pre-existing string value
         still present somewhere in the file.
    5. DECISIONS.md (copy to `$QC/DECISIONS.pre_15_9c.md`; old bytes a prefix, `cmp -n`):
       `DEC-2026-12-04-ta-r4-w3f-15-9c-qtl-none-statuses`: quotes the Q-159C decision file by `cat` (cmp-equal) and line 4
       of the follow-ups record; Carter's decision: the three statuses stay method `none`, no code change, disclosed in
       (l), counts shown at Q-159CWORD with a revisit option; planner choices one line each: measurement = production
       code stopped before the first SuSiE call (R_PROFILE stubs, inert unless `R4_STOP_BEFORE_FIT` is set); names-only
       stand-in GWAS fits for A3_1kg / A2_identity, real repro_routeL fits for QTL_legacy; fidelity F1–F4; qtl_bridge
       not a none-row source; measurement code lives in the ta_r4 tree as measure_fit_eligibility.py does; push-state
       correction (da5c19e2 pushed at Carter's direct request). Records sha256 of `$QC/gate_159c.sh`.
    6. `$QC/citations_15_9c.tsv` (`item quote file head_line matches note`): every quoted string of <context> facts by
       `grep -nF` at HEAD; absent or not unique = STOP.
    7. sha256 of the decision file == the pin, then commit `docs(ta-r4-W3f): 15.9c plan; Carter Q-159C decision ("it stays
       none") recorded; push-state records corrected (da5c19e2 on origin)` — this PLAN, the decision file, DECISIONS.md,
       STATE.md ("15.9c Range A done"), HANDOFF.json; explicit paths. Append `A\t<sha>\t0` to `$QC/progress_15_9c.tsv`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159c/gate_159c.sh Q-159C FOLLOWUPS-159B && grep -q "DEC-2026-12-04-ta-r4-w3f-15-9c-qtl-none-statuses" .planning/DECISIONS.md && test "$(git show HEAD:.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt | sha256sum | cut -d' ' -f1)" = db056536a2b791825ceb5de1343bb1347b1573b97cfefb6a06ed88708fcd02a1 && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import json;h=json.load(open('.planning/HANDOFF.json'));assert 'NOT pushed' not in h['headline'] and 'headline_PRE_15_9c_push' in h and 'resume_on_reconnect_PRE_15_9c_push' in h" && test -z "$(git status --porcelain -- .planning/DECISIONS.md .planning/HANDOFF.json .planning/STATE.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md)"</automated>
  </verify>
  <done>Decision records gated; push state verified on origin and corrected without losing old text; DEC and plan committed; no code touched.</done>
</task>

<!-- ============================== RANGE B ============================== -->

<task type="auto" tdd="true">
  <name>Task 2 (Range B): stop-before-fit profile, names capture, stand-in fit, per-row measurement and classification — tests first</name>
  <files>src/python/ta_r4/measure_qtl_none_statuses.py, src/snakemake/scripts/ta_r4/stop_before_fit_profile.R, src/snakemake/scripts/ta_r4/write_names_standin_fit.R, tests/ta_r4/test_measure_qtl_none_statuses.py, tests/ta_r4/fixtures/qtl_prefit.py</files>
  <read_first>run_qtl_coloc.R (every write_status_json site, `ld_join_stop`, the check_dataset and runsusie blocks); run_susie_rss.R (`run_susie_with_ladder` susie_call, the `snp_names` block before annotate_susie); run_qtl_group_r4.py run_row / qtl_command / group_inputs; measure_fit_eligibility.py measurement_argv / audit_argv; tests/ta_r4/test_qtl_orient.py and tests/phase2/test_run_qtl_coloc.py (existing run_qtl_coloc.R fixtures); tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py (run_susie_rss.R fixture runs); $Q9/capture_rprofile2.R</read_first>
  <behavior>
    - T-B1 (inert): with `R_PROFILE` = the profile and `R4_STOP_BEFORE_FIT` unset, run_qtl_coloc.R and run_susie_rss.R fixture outputs (JSON bytes, RDS `identical()`, rc) equal the runs without R_PROFILE
    - T-B2 (runsusie stub): a run_qtl_coloc.R fixture that reaches runsusie: without the flag it fits (fixture) and writes a status JSON; with `R4_STOP_BEFORE_FIT=runsusie` rc 97, `<output>.reached_runsusie.json` n_snps == the bridged overlap, no output JSON
    - T-B3 (branches, parametrized over every pre-fit branch: empty QTL; early-exit GWAS RDS; overlap 49 and 50 (boundary); LD list without names and variants; LD rownames length mismatch; bare matrix without names; unexpected class; off-gate LD overlap 49; gated bridge below floor; NA MAF and MAF == 1 (qtl_dataset_invalid); gated identity panel (hard fail)): with the flag set, JSON bytes and rc identical to the run without the profile, and `classify` returns the stated (outcome, reason)
    - T-B4 (capture): run_susie_rss.R fixture (incl. one blank SNP_ID and one duplicated SNP_ID): with `R4_STOP_BEFORE_FIT=susie_rss` rc 97, names file == colnames(alpha) minus `null` of the same fixture fitted without the flag; a fixture over the cap writes its early-exit RDS and rc 0 with the flag (no names file); the real susieR::susie_rss is never entered under the flag (a counter set by `trace` on the namespace function stays 0)
    - T-B5 (stand-in): for each T-B3 branch and the T-B2 case, run_qtl_coloc.R with the stand-in built from T-B4's names gives the same rc / JSON bytes / marker as with the real fixture fit
    - T-B6 (argv): capture_argv == fit_command except `--output` under $QC/capture (and RJ for `Rscript`); any other change, an output under a result dir or outside data/r4/tmp → ValueError; the runner changes only `--gwas-fit` (A3/A2) and env; QTL_legacy argv byte-identical to qtl_command's
    - T-B7 (write guard): odir / tmpdir / --output under `data/r4/results` or any `paths.result_dirs(...)` → ValueError before any subprocess runs (recording runner never called)
    - T-B8 (summary): summarise over a fixture outcome set → counts per (arm, outcome, reason) and `# total` == manifest rows; a duplicated or missing qtl_row_id → error naming it; an unknown too_few_snps message → error (no silent bucket)
  </behavior>
  <action>
    1. `tests/ta_r4/fixtures/qtl_prefit.py` builds the branch fixtures (reuse the existing run_qtl_coloc.R fixture
       builders where they exist; RDS / panels written with RS). Write test_measure_qtl_none_statuses.py → `$QC/red_2.txt`
       (each id fails for the stated reason).
    2. Implement per <context> Design (profile, stand-in writer, `measure_qtl_none_statuses.py` with `capture_argv`,
       `standin_path`, `make_runner`, `measure_group`, `classify`, `summarise`, CLI `plan` / `capture` / `run --task N` /
       `summarise`). Module docstring: one sentence that it measures pre-fit QTL row outcomes and never runs SuSiE. The
       profile file cites the run_susie_rss.R naming expression by quote.
    3. NCs (`$QC/nc_2.txt`): profile body made a no-op under the flag → T-B2 fails (fit happens); `make.unique` dropped from
       the stub → T-B4 duplicate case fails; stand-in without `pip` names and with alpha colnames dropped → T-B5 fails;
       write guard disabled → T-B7 fails; `classify` maps `ld_overlap` to `fit_qtl_overlap` → T-B3 fails; summarise
       deduplicates ids → T-B8 fails.
    4. Run the new file, tests/ta_r4/test_qtl_group_runner.py, test_qtl_orient.py, tests/phase2/test_run_qtl_coloc.py and
       PINS (tests/m3/test_source_freeze_pins.py) in one sbatch (`-t 1:30:00 --mem=16G`, junit `$QC/b_targeted.xml`). If a
       pin / tree-inventory test fails only because a new file appeared under a locked dir: declared update (ledger_B,
       reason "15.9c measurement files"), never a weakened assertion; anything else = STOP.
    5. Commit `feat(ta-r4-W3f): measure pre-fit QTL row outcomes with production code stopped before SuSiE (15.9c)` —
       explicit paths + STATE.md. No production file changed (assert `git diff --quiet $(cat $QC/start_15_9c.txt) HEAD --
       src/snakemake/scripts/run_qtl_coloc.R src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R src/python/ta_r4/run_qtl_group_r4.py src/python/aggregate_qtl_coloc.py src/legacy/region_analysis/scripts/run_susie_rss.R`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_measure_qtl_none_statuses.py tests/ta_r4/test_qtl_group_runner.py -q -p no:cacheprovider -m "not r4_heavy" && git diff --quiet $(cat data/r4/tmp/w3f/q159c/start_15_9c.txt) HEAD -- src/snakemake/scripts/run_qtl_coloc.R src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R src/python/ta_r4/run_qtl_group_r4.py src/python/aggregate_qtl_coloc.py src/legacy/region_analysis/scripts/run_susie_rss.R</automated>
  </verify>
  <done>Stubs inert by default; every pre-fit branch byte-identical under the stub; capture equals real fixture names; NCs fail; production code untouched.</done>
</task>

<task type="auto">
  <name>Task 3 (Range B): fidelity on real data (F1–F4), names capture for A3_1kg / A2_identity, timing pilot, earlier-pipeline evidence</name>
  <files>(scratch only: $QC/capture/*, $QC/fidelity_15_9c.tsv, $QC/timing_15_9c.tsv, $QC/qtl_status_history.tsv)</files>
  <action>
    1. Before/after invariants recorded now: `find data/r4/results -type f | sort | sha256sum` → `$QC/results_listing_before.txt`;
       sha256 of manifests/prelock_pilot_fits.tsv.
    2. Keys: the distinct (trait, region) of qtl_manifest.tsv × {A3_1kg, A2_identity, repro_routeL} (EUR). Capture runs
       (`measure_qtl_none_statuses capture`) as one sbatch array under RJ (`--constraint=cascadelake -t 2:00:00 --mem=32G`;
       mem raised once on OOM, second failure = STOP), outputs under `$QC/capture/<arm>/`. Every key ends in names (rc 97)
       or an early-exit RDS (rc 0); anything else = STOP with stderr.
    3. Fidelity → `$QC/fidelity_15_9c.tsv` (`check key comparable result detail`):
       F1 repro_routeL names vs the existing fit RDS (read with RS, read-only) — comparable only when the fit JSON's
       recorded inputs re-hash equal to the current files; ≥ 1 comparable per EUR trait; 0 mismatches.
       F2 QTL_legacy rows of 9p21_CDKN2A and FTO_16q12 (every group) measured twice: real fit vs stand-in from the F1 names;
       per-row (outcome, reason, JSON bytes without `argv`) identical.
       F3 A3_1kg / A2_identity early exits == w3f_fit_eligibility_eafqc.tsv `eligible` false for the same keys.
       F4 (supplementary) manifests/prelock_pilot_fits.tsv A3_1kg-path fits whose inputs re-hash equal: names ==
       colnames(alpha); none comparable → recorded, not a STOP.
       Any F1–F3 failure = STOP (counts are not produced).
    4. Timing pilot: one group per arm (the largest by rows of APOE_19q13) with `/usr/bin/time -v`; extrapolate core-hours and
       MaxRSS per arm → `$QC/timing_15_9c.tsv`. Extrapolated total > 1,000 core-hours, or an array that the QOS limits
       cannot hold → STOP and hand back the estimate (the orchestrator decides; not a Carter question in this plan).
    5. Earlier-pipeline evidence, read-only: `find results data -name '*.json' -path '*qtl*' -not -path 'data/r4/tmp/*'`
       (no data/r4/results hits expected); count `status` values (in particular qtl_susie_failed, qtl_dataset_invalid,
       too_few_snps) per directory → `$QC/qtl_status_history.tsv`, labelled "earlier pipeline (legacy inputs), not r4".
       No file is run or rewritten.
    6. Results listing and pilot manifest unchanged (compare to step 1). Commit only STATE.md ("15.9c Range B fidelity done").
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import csv;r=list(csv.DictReader(open('data/r4/tmp/w3f/q159c/fidelity_15_9c.tsv'),delimiter='\t'));assert r;bad=[x for x in r if x['check'] in ('F1','F2','F3') and x['comparable']=='true' and x['result']!='PASS'];assert not bad,bad;assert {x['check'] for x in r}>={'F1','F2','F3'}" && test -s data/r4/tmp/w3f/q159c/timing_15_9c.tsv && test "$(find data/r4/results -type f | sort | sha256sum)" = "$(cat data/r4/tmp/w3f/q159c/results_listing_before.txt)"</automated>
  </verify>
  <done>Capture and stand-ins shown faithful on real data; cost known and within budget; earlier evidence tabulated; nothing written to results.</done>
</task>

<task type="auto">
  <name>Task 4 (Range B): full measurement (Slurm array), counts manifest, QUICK + check_B</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/qtl_none_status_counts.tsv, .planning/STATE.md</files>
  <action>
    1. `measure_qtl_none_statuses plan` → `$QC/runlist.tsv` (one line per (qtl_arm, region, source, qtd) group; 899 × 3)
       and `$QC/run_array.sh`. One sbatch array under RJ: `sbatch -p compute -A clintonlab_cpu -q normal
       --constraint=cascadelake -t <MaxWall-safe from timing ×2> --mem=<MaxRSS ×1.5> --array=1-<N>%<k> $QC/run_array.sh`.
       Each task: verify inputs (group + panel manifests), run every row of its group via run_row with the stub runner,
       write `$QC/rows/<arm>/<group>.tsv`. Failed tasks (TIMEOUT / OOM / InputIntegrityError) resubmitted once by id;
       a second failure or any InputIntegrityError = STOP. Record job ids, elapsed, MaxRSS.
    2. `summarise` → `$QC/qtl_row_outcomes.tsv.gz` (every row: qtl_arm, qtl_row_id, outcome, reason, message) and
       `manifests/qtl_none_status_counts.tsv` per <context> Design 6. Reconcile: per arm rows == manifest rows
       (116,550 expected), each id once; `reached_runsusie` + all other outcomes == total.
    3. Invariants: results listing and prelock_pilot_fits.tsv unchanged; no `.fit.rds` written anywhere under `$QC/rows`
       (find); stub call logs show 0 real susie_rss / runsusie entries.
    4. QUICK under Slurm (`-t 1:30:00 --mem=32G`, junit `$QC/b_QUICK.xml`); `$QC/check_B.py` (base `$Q9/full_15_9.xml`;
       ledger_B) PASS; NC: a copy of b_QUICK.xml with one passed id marked failed → non-zero.
    5. Commit `data(ta-r4-W3f): pre-fit QTL none-status counts for QTL_A3 / QTL_A2 / QTL_legacy (15.9c, no fit)` — the
       manifest + STATE.md. Append `B\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import csv
p='.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/qtl_none_status_counts.tsv'
L=open(p).read().splitlines();rows=[l.split('\t') for l in L if l and not l.startswith('#')][1:]
tot={l.split()[2]:int(l.split()[3]) for l in L if l.startswith('# total')}
assert set(tot)=={'QTL_A3','QTL_A2','QTL_legacy'},tot
for a,t in tot.items(): assert sum(int(r[3]) for r in rows if r[0]==a)==t,(a,t)
" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159c/check_B.py</automated>
  </verify>
  <done>Every manifest row × QTL arm has a measured pre-fit outcome; counts committed and reconciled; no fit ran.</done>
</task>

<!-- ============================== RANGE C: ABSENT (Carter Q-159C "it stays none") ============================== -->

<!-- ============================== RANGE D ============================== -->

<task type="auto">
  <name>Task 5 (Range D): draft the (l) passage from code and counts; in-place dry run under a restoring trap; audit brief</name>
  <files>(scratch only: $QC/word_15_9c.py, $QC/word_15_9c/*, $QC/dry_15_9c.sh)</files>
  <action>
    1. `$QC/word_15_9c.py` writes `word_15_9c/l_qtl_none.txt`, `l_qtl_none.anchor` (the <context> anchor) and
       `word_15_9c.sha256`. Status names read from code behaviour (the T-B3 fixture outputs), numbers from
       manifests/qtl_none_status_counts.tsv. Content (plain, no rationale, test_amendment_text forbidden words absent):
       QTL rows are also kept with method `none` and their status (`none_status` in the aggregate QTL table, not tiered)
       when: the QTL file is empty, the GWAS fit carries no variant names (an early exit), fewer than 50 variants are
       shared between the GWAS fit and the QTL file, or the LD panel's variants cannot be named or intersect in fewer than
       50 variants (`too_few_snps`); the QTL data fail `coloc::check_dataset` (`qtl_dataset_invalid`); or the QTL SuSiE
       fit fails after a retry with max_iter 200 (`qtl_susie_failed`). Measured before any fit (production code stopped
       before SuSiE; A3 and A2 GWAS fits stood in by their variant names): per QTL arm, the too_few_snps and
       qtl_dataset_invalid counts of 116,550 rows, and the number of rows that reach the QTL fit (where
       `qtl_susie_failed` can occur, not measurable before the fits). Any hard_fail count > 0 is NOT worded (it is a
       job failure, not a `none` row) and goes to show.md as a separate line.
    2. `$QC/dry_15_9c.sh`: sha256 of the DRAFT before; `trap` restoring it from `$QC/nc_bak/` and asserting sha256 equal on
       EXIT/ERR; insert IN PLACE; one sbatch (`-t 1:00:00 --mem=16G`, `--wait`, trap held until it ends) running
       test_amendment_text.py, test_eaf_qc_disclosure.py, test_prelock_disclosure_15_9.py, test_prelock_disclosure_15_9b.py,
       test_prelock_pilot_fits.py, test_sumstats_orient_draft.py; failing ids → `word_15_9c/expected_spec_updates.txt`
       (each with the string it pins); restore; sha256 equal; `git diff --quiet` on the DRAFT. Nothing else runs against
       the tree while the trap is held. Assert the DRAFT path is not in r4_lock_gate.LOCKED_PATHS (no LOCKED_PATHS change).
    3. `word_15_9c/audit_brief.md` for the independent auditor: the passage, the anchor sentence and its neighbours, the
       counts manifest, `$QC/fidelity_15_9c.tsv`, `$QC/timing_15_9c.tsv`, and the code paths to check (run_qtl_coloc.R,
       run_qtl_group_r4.py run_row, aggregate_qtl_coloc.method_columns, tierable_summary, measure_qtl_none_statuses.py,
       stop_before_fit_profile.R). Instruction: verify every factual claim of the passage against code and data;
       one row per claim: CONFIRMED / WRONG (evidence by quote) / UNVERIFIABLE; flag anything the passage omits that a
       reader of (l) would need (e.g. a status that also yields `none`); read-only; no edits; no wording preferences.
    4. Append `D\t-\t0`; commit only STATE.md (`docs(ta-r4-W3f): 15.9c (l) wording drafted; audit pending`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -s data/r4/tmp/w3f/q159c/word_15_9c/l_qtl_none.txt && test -s data/r4/tmp/w3f/q159c/word_15_9c/word_15_9c.sha256 && test -f data/r4/tmp/w3f/q159c/word_15_9c/expected_spec_updates.txt && test -s data/r4/tmp/w3f/q159c/word_15_9c/audit_brief.md && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>Passage drafted from code behaviour and committed counts with sha256; dry-run spec-update set recorded; DRAFT restored byte-identical.</done>
</task>

<task type="auto">
  <name>Task 6 (Range D, ORCHESTRATOR-run): independent read-only audit of the wording; disposition; redraft at most twice</name>
  <files>(scratch only: $QC/word_15_9c/audit_round<k>.md, $QC/word_15_9c/audit_disposition.tsv)</files>
  <action>
    1. The ORCHESTRATOR spawns a FRESH general-purpose agent with read-only tools (no Edit / Write / commit; it has not seen
       this plan's execution transcripts) and gives it `audit_brief.md` only. The orchestrator banks the agent's reply
       verbatim as `audit_round1.md` (sha256 + byte count recorded in the first line of `audit_disposition.tsv`).
    2. A Range D executor (new agent) writes `audit_disposition.tsv`: one row per claim (auditor verdict → verified at HEAD by
       quote → accepted / rejected with evidence). Any accepted WRONG or omission → `word_15_9c.py` redraft (new sha256),
       a new dry run (Task 5 step 2) and a new audit round. After round 3 still WRONG → STOP for the orchestrator.
    3. `word_15_9c/question.txt` (one line) and `show.md`: the passage (sha256), target clause and anchor; the counts table
       (per arm and outcome, incl. reached_runsusie); fidelity summary (F1–F4); earlier-pipeline evidence summary; Carter's
       Q-159C answer quoted, stating it was given before the counts existed and can be revisited here; any hard_fail rows
       as a separate line; expected spec updates; the options in order. Commit only STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -s data/r4/tmp/w3f/q159c/word_15_9c/audit_round1.md && test -s data/r4/tmp/w3f/q159c/word_15_9c/audit_disposition.tsv && test -s data/r4/tmp/w3f/q159c/word_15_9c/question.txt && test -s data/r4/tmp/w3f/q159c/word_15_9c/show.md && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>An independent read-only audit is banked and dispositioned; the final passage, counts and revisit option are ready to show.</done>
</task>

<task type="checkpoint:human-action" gate="blocking">
  <name>Task 7 (Range D): STOP — Q-159CWORD, Carter approves the (l) wording once (with the counts; Q-159C revisitable)</name>
  <files>(none written by an executor; the orchestrator writes W3f-carter-15-9c-Q-159CWORD-reply-<date>.txt)</files>
  <what-built>Pre-fit counts of every QTL none status (Range B, committed), the (l) passage audited (Task 6), show.md.</what-built>
  <action>
    1. Return the checkpoint. The ORCHESTRATOR (never an agent, never auto mode, never by delegation) shows Carter
       `$QC/word_15_9c/show.md` once and asks line 1 = `Question Q-159CWORD (<date>): ` + question.txt, options in order,
       none Recommended: 1. Hold — do not insert  2. Approve as written  3. Reword (give the wording)
       4. Revisit Q-159C: qtl_susie_failed fails the job  5. Other.
    2. An automatic first-option pick is Hold (inserts nothing); the orchestrator must still ask Carter in person.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md && test -s data/r4/tmp/w3f/q159c/word_15_9c/question.txt</automated>
  </verify>
  <done>The question is presented once with the counts; no executor wrote a reply; the DRAFT is unchanged.</done>
  <resume-signal>Orchestrator writes $P/W3f-carter-15-9c-Q-159CWORD-reply-<YYYY-MM-DD>.txt (2 lines) after Carter answers in person and states its sha256 in the Range D2 resume message. Approve → Range D2. Hold → nothing follows. Reword / Other → a new Task 5–6 round, then this STOP again. Revisit Q-159C → this plan STOPs (no D2, E, F); the orchestrator writes a new plan for the job-failure change.</resume-signal>
</task>

<!-- ============================== RANGE D2 ============================== -->

<task type="auto" tdd="true">
  <name>Task 8 (Range D2): gate Q-159CWORD; DEC; DRAFT insert; test W3; passages check; Pre-Paste row</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-Q-159CWORD-reply-<date>.txt, .planning/DECISIONS.md, .planning/amendments/osf-amendment-r4-DRAFT.md, tests/ta_r4/test_prelock_disclosure_15_9c.py, (declared: the dry-run set only), .planning/STATE.md</files>
  <behavior>
    - Test W3 (quick): the Q-159CWORD passage present once (wraps joined) right after the anchor; every status name it prints equals what run_qtl_coloc.R writes on the T-B3 fixtures (read via the measurement module's fixture outputs or by running them, not by grepping R source); every count it prints equals manifests/qtl_none_status_counts.tsv; the 116,550 it prints == the manifest's `# total`; `none_status` == aggregate_qtl_coloc.method_columns on a method-none doc. RED before insertion, GREEN after
  </behavior>
  <action>
    1. Gate: resume-message sha256 == `sha256sum` of the reply, else STOP; fill gate_159c.sh's Q-159CWORD slot (sha256, date,
       question.txt); line 2 must be the Approve label, else STOP with nothing inserted. Real gate rc 0 (Q-159C,
       FOLLOWUPS-159B, Q-159CWORD); NCs MUTATE, LABEL, SHA, GATE_NC_QUESTION exit 2 → `$QC/gate_15_9c_D2.txt`. DEC
       `DEC-<date>-ta-r4-draft-15-9c-wording` quoting the reply by `cat`. Commit the reply (as written) + DECISIONS.md +
       STATE.md.
    2. W3 RED → `$QC/red_8.txt`. `$QC/insert_15_9c.py` inserts the passage (unwrapped sha256 == word_15_9c.sha256 before and
       after; anchor unique). Failing ids must equal expected_spec_updates.txt, else STOP; apply exactly those updates
       (ledger_D2 / redeclared_D2). W3, test_amendment_text.py, test_eaf_qc_disclosure.py, test_prelock_disclosure_15_9.py,
       test_prelock_disclosure_15_9b.py, test_prelock_pilot_fits.py, test_sumstats_orient_draft.py green.
    3. `$QC/passages_15_9c_check.py` (from `$QB/passages_15_9b_check.py`): every passage that script checks plus the
       Q-159CWORD passage present once by sha256. PASS; NC: DRAFT copy with one byte of the new passage changed → FAIL.
    4. NCs on the DRAFT in place (sha256 restore; `$QC/nc_8.txt`): one count changed → W3 fails; `qtl_dataset_invalid`
       misspelled → W3 fails; passage moved before the anchor → W3 fails.
    5. Pre-Paste gains one RESOLVED row for W3f159c_qtl_none_statuses (Carter Q-159C "it stays none", Q-159CWORD, commits,
       plan). One script, old strings unique; test_amendment_text green with its NC.
    6. QUICK under Slurm (`-t 1:30:00 --mem=32G`, junit `$QC/d2_QUICK.xml`); `$QC/check_D2.py` (ledgers B D2) PASS.
    7. Commit `docs(ta-r4-W3f): DRAFT (l) discloses the QTL none statuses with pre-fit counts, in Carter's approved wording
       (Q-159CWORD)` — explicit paths + STATE.md. Append `D2\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159c/gate_159c.sh Q-159C FOLLOWUPS-159B Q-159CWORD && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_prelock_disclosure_15_9c.py tests/ta_r4/test_prelock_disclosure_15_9b.py tests/ta_r4/test_prelock_disclosure_15_9.py tests/ta_r4/test_amendment_text.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159c/passages_15_9c_check.py && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159c/check_D2.py</automated>
  </verify>
  <done>Approved passage inserted byte for byte; W3 green with NCs; every approved passage present once; no LOCKED_PATHS change.</done>
</task>

<!-- ============================== RANGE E ============================== -->

<task type="auto">
  <name>Task 9 (Range E): precondition gate; diff-scope check; the single 15.9c FULL; per-id reconciliation vs full_15_9.xml</name>
  <files>(scratch only: $QC/close.sh, $QC/full_15_9c.xml, $QC/check_15_9c.py, $QC/reconcile_15_9c.txt, $QC/diff_scope_15_9c.txt)</files>
  <action>
    1. Precondition: progress rows A B D D2 with rc 0; gate_159c.sh passes for Q-159C, FOLLOWUPS-159B, Q-159CWORD with line 2
       `Carter reply (verbatim, selected option): Approve as written`. Else STOP.
    2. Diff scope: `git diff --name-only $(cat $QC/start_15_9c.txt) HEAD` ⊆ (this plan's files_modified, `<date>` as a glob)
       ∪ (test files in ledger_{B,D2} and redeclared_*) → `$QC/diff_scope_15_9c.txt` (last line `SCOPE OK` only when the
       set difference is empty); any path outside = STOP. Also `git diff --quiet <start> HEAD --` the five production files
       of Task 2 step 5, `src/snakemake/rules`, `config/ta_r4`, `src/python/ta_r4/r4_lock_gate.py`.
    3. `$QC/close.sh` from `$Q9/close.sh`, junit `$QC/full_15_9c.xml`, PY = smoke_dev. `sbatch -p compute -A clintonlab_cpu
       -q normal --constraint=cascadelake --mem=160G -t 9:00:00 $QC/close.sh 15_9c`. Record job id, node, HEAD, elapsed,
       MaxRSS. OOM / TIMEOUT: resubmit once with --mem=192G or the QOS MaxWall; a second failure = STOP. Nothing commits
       while it runs.
    4. `$QC/ledger_15_9c.tsv` = `$QC/ledger_B.tsv` + `$QC/ledger_D2.tsv` (each must exist, header-only allowed; no duplicate
       id). `check_15_9c.py` (from `$Q9/check_15_9.py`) vs `$Q9/full_15_9.xml`: removed == ledger renames; added == ledger
       `new`, each passed; declared and redeclared ids passed; every other id identical; 0 failed; totals == 2,997 + N_new;
       arithmetic line with `CHECK PASS` → `$QC/reconcile_15_9c.txt`. Checker NCs as 15.9 (`$QC/check_nc_15_9c.txt`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && grep -q "SCOPE OK" data/r4/tmp/w3f/q159c/diff_scope_15_9c.txt && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159c/check_15_9c.py && grep -q "CHECK PASS" data/r4/tmp/w3f/q159c/reconcile_15_9c.txt</automated>
  </verify>
  <done>Preconditions gated; diff within the plan; production code byte-identical; one FULL reconciled per id.</done>
</task>

<!-- ============================== RANGE F ============================== -->

<task type="auto">
  <name>Task 10 (Range F): close records — HANDOFF key RESOLVED, W4a depends_on, PLAN-INDEX, LOG, STATE, SUMMARY</name>
  <files>.planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-SUMMARY.md</files>
  <action>
    1. `$QC/handoff_15_9c.py`: `W3f159c_qtl_none_statuses_PRE_15_9c` = the key's current text; the key = `RESOLVED <date> (15.9c,
       commits <B>, <D2>; Carter Q-159C 'it stays none' (in person) and Q-159CWORD 'Approve as written'): the three statuses
       stay method none; pre-fit counts in manifests/qtl_none_status_counts.tsv; disclosed in DRAFT (l); no code change`;
       `headline` / `status` / `resume_on_reconnect` superseded (old under `_PRE_15_9c` keys): NEXT = W4a-T3 lock
       presentation; pushed state as measured by `git ls-remote` now (local commits since da5c19e2 NOT pushed);
       `suite_baselines_ta_r4_latest` = the 15.9c FULL (old under `_PRE_15_9c`); `w4a_checkpoint.read_first` gains this
       plan's SUMMARY. Assert the key RESOLVED with its `_PRE_15_9c`; key count == before + added; every pre-existing string
       value still present.
    2. W4a PLAN frontmatter `depends_on: ["ta-r4-W3f-15-9c-qtl-none-statuses"]`; one-line diff in the LOG.
    3. PLAN-INDEX 15.9c row (plan, commits, Q-159C / Q-159CWORD, counts summary, FULL arithmetic); LOG entry; STATE ★ RESUME
       HERE (NEXT = W4a-T3 lock presentation; commits since da5c19e2 NOT PUSHED; locked false; n_regions_min 7; prior block
       SUPERSEDED); SUMMARY (`## Commits`, `## Measurement` (method, fidelity F1–F4, timing, job ids, counts table, earlier
       evidence), `## Declared spec updates`, `## Re-declared ids`, `## New test ids`, `## Diff scope`, `## Scratch scripts by
       sha256`, `## Deviations`, `## OPEN for Carter` (incl. any hard_fail rows), "no SuSiE call ran on real data; no
       production code changed").
    4. PINS green; `git fsck --connectivity-only`; commit `docs(ta-r4-W3f): 15.9c close — QTL none statuses measured before
       any fit and disclosed in (l); FULL reconciled; W4a depends_on 15.9c (no push)` — explicit paths. Append `F\t<sha>\t0`.
       No push.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && head -8 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md | grep -qF 'depends_on: ["ta-r4-W3f-15-9c-qtl-none-statuses"]' && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import json,yaml;b=json.load(open('.planning/HANDOFF.json'))['w4a_checkpoint']['production_blockers'];k='W3f159c_qtl_none_statuses';assert str(b[k]).startswith('RESOLVED') and k+'_PRE_15_9c' in b;assert all(yaml.safe_load(open(f'config/ta_r4/{f}.yaml'))['locked'] is False for f in ('coloc_priors','decision_rules','simulation'));assert yaml.safe_load(open('config/ta_r4/decision_rules.yaml'))['confirmatory']['n_regions_min']==7" && test -z "$(git status --porcelain -- .planning/HANDOFF.json .planning/STATE.md)"</automated>
  </verify>
  <done>Key RESOLVED with its prior text kept; W4a depends on 15.9c; resume records point at the W4a-T3 lock presentation; nothing pushed.</done>
</task>

</tasks>

<threat_model>
## Trust Boundaries
| Boundary | Description |
|----------|-------------|
| Carter's decisions → plan / DRAFT | bind only through sha256-gated files written by the orchestrator after an in-person answer |
| measurement harness → production code | stubs must change nothing before the first SuSiE call and must never be active in a production job |
| measured counts → public text | DRAFT numbers must equal the committed counts, and the counts must come from faithful stand-ins |
| scratch → results tree | a measurement must not write where production fits or coloc outputs live |

## STRIDE Threat Register
| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-r4-159c-01 | Spoofing | Q-159C / follow-ups / Q-159CWORD records | mitigate | gate_159c.sh sha256 pins, whole-line asserts, staging cmp, NCs exit 2; Hold first at the STOP; executor never writes a reply |
| T-r4-159c-02 | Tampering | a fit run under the name of a measurement | mitigate | susie_rss / runsusie replaced before first call, first-call assert, call counters 0 (T-B2, T-B4), results listing + pilot manifest unchanged (Task 3, 4) |
| T-r4-159c-03 | Tampering | stub active in production | mitigate | profile inert unless R4_STOP_BEFORE_FIT is set (T-B1); production argv / env never reference it (T-B6); production files byte-identical (Task 2 step 5, Task 9) |
| T-r4-159c-04 | Tampering | unfaithful counts (stand-in ≠ real fit, stub alters a branch) | mitigate | T-B3/T-B5 on fixtures; F1 real repro names, F2 real-vs-stand-in rows, F3 early exits vs eligibility; any failure = STOP before counts |
| T-r4-159c-05 | Tampering | stale or changed inputs measured | mitigate | verify_inputs.verify per group (QTL, sumstats, catalogs, panels) before rows run; InputIntegrityError = STOP |
| T-r4-159c-06 | Repudiation | DRAFT numbers drift from the measurement | mitigate | counts manifest committed with rows-file sha256; test W3 pins DRAFT numbers to it; passages_15_9c_check |
| T-r4-159c-07 | Information disclosure | push / OSF / lock | accept | none in 15.9c; push only on Carter's own word |
| T-r4-159c-08 | Denial of service | cluster cost of 3 × 116,550 row runs | mitigate | timing pilot; > 1,000 core-hours or over QOS = STOP before the array; every sbatch has -t |
| T-r4-159c-09 | Tampering | silent test loss / out-of-scope edits | mitigate | check_<range>.py, re-declaration rule, FULL per id vs full_15_9.xml, diff-scope check |
</threat_model>

<verification>
- gate_159c.sh passes for Q-159C, FOLLOWUPS-159B and Q-159CWORD; NCs exit 2; gate_159b.sh still passes.
- New tests RED then GREEN with NCs; check_B / check_D2 PASS; production files byte-identical start..end.
- Fidelity F1–F3 PASS; counts reconcile per arm to 116,550 manifest rows; no SuSiE call on real data; results listing and
  prelock_pilot_fits.tsv unchanged.
- Audit banked and dispositioned; wording inserted only after `Approve as written`; passages check PASS.
- Diff scope OK; FULL CHECK PASS vs full_15_9.xml; HANDOFF key RESOLVED; W4a depends on 15.9c; locked false;
  n_regions_min 7; nothing pushed.
</verification>

<success_criteria>
- Carter's "it stays none" stands with no code change, and he has seen the counts before the (l) text is inserted.
- Every QTL none status that exists before the fits is counted per arm from production code; qtl_susie_failed is honestly
  bounded, not guessed.
- (l) names all three statuses in wording Carter approved; one FULL reconciled; W4a-T3 lock presentation is next.
</success_criteria>

<output>
After completion (Range F), create `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-SUMMARY.md`
</output>
