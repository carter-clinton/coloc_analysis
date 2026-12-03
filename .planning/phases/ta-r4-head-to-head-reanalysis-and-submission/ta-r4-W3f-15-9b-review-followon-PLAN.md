---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.9b
slug: W3f-15-9b-review-followon
type: execute
wave: 15.9
depends_on: ["ta-r4-W3f-15-9-prelock-fixups"]   # its Ranges A..I2 (done); its Ranges J and K run after this plan, amended below
gap_closure: true
files_modified:
  # Range L (the Q-159REV reply is already committed, 1089f5f5; only gated here)
  - .planning/DECISIONS.md
  # Range M (F3 guard, F2 FINAL cross-purity)
  - src/python/ta_r4/job_guard.py
  - tests/ta_r4/test_job_guard_env_lock.py                  # NEW
  - src/python/ta_r4/run_aggregation.py
  - tests/ta_r4/test_final_cross_purity_inputs.py           # NEW
  # Range M declared fixture/spec updates (each in $QB/ledger_M.tsv with its reason): test_job_guard_blas.py (fake
  # CONDA_PREFIX + tmp-repo lock manifest), test_run_aggregation.py / test_confirmatory_completeness.py /
  # test_kriging_all_fits_and_aggregation_guard.py FINAL fixture builders (checksum manifests over their fixture files)
  # Range N (F4 producer + consumer; D-28 lift)
  - src/legacy/region_analysis/scripts/run_susie_rss.R
  - src/python/ta_r4/estimands.py
  - tests/ta_r4/test_kriging_error_retained.py              # NEW
  - tests/m3/test_source_freeze_pins.py                     # R_CODE_REF re-pin only, own commit
  # Range N declared: test_kriging_all_fits_and_aggregation_guard.py (KRIGING_COLS), test_susie_ladder_none_and_kriging_keys.py (d3 key set)
  # Range N2 (F5 producer + consumers)
  - src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R
  - src/python/ta_r4/run_qtl_group_r4.py
  - tests/ta_r4/test_abf_failure_none.py                    # NEW (R producer)
  - tests/ta_r4/test_abf_failure_none_consumers.py          # NEW (Python consumers, denominators, coverage)
  # Range N2 declared candidates: test_qtl_group_runner.py (QTL_A3/A2 abf argv), test_none_rows_denominators.py,
  # test_coloc_none_states.py, test_coloc_effective_priors_and_error_none.py, test_qtl_priors_every_path.py,
  # test_simulation_harness.py (row_drops columns / none reasons / argv); src/python/aggregate_qtl_coloc.py only if the
  # Task 7 probe shows it drops the new none docs
  # Range O (scratch only; DRAFT untouched)
  # Range P (wording insert; F3 freeze)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVWORD-reply-<date>.txt   # orchestrator-written; executor stages it, never edits it
  - src/python/ta_r4/r4_lock_gate.py                        # LOCKED_PATHS += the env lock manifest (same commit as the DRAFT naming it)
  - .planning/amendments/osf-amendment-r4-DRAFT.md
  - tests/ta_r4/test_prelock_disclosure_15_9b.py            # NEW (test W2)
  # Range P declared (only the dry-run set): test_prelock_disclosure_15_9.py (R9 regex), test_eaf_qc_disclosure.py, test_amendment_text.py
  # Range Q
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-as-received.md   # NEW
  # Ranges J, K (parent's, amended here)
  - .planning/HANDOFF.json
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-prelock-fixups-SUMMARY.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md
  # every range
  - .planning/STATE.md
autonomous: false
requirements:
  - REQ-OSF-PREREG
  - REQ-SNAKEMAKE-CI

must_haves:
  truths:
    - "Q-159REV (committed 1089f5f5) passes gate_159b.sh (sha256 bc28170e4b1a715314c0be86dfefb6c4beadc5e19c940ed02389c69d92054ec9, 9 lines, 4 labels each asserted as a whole line, NCs exit 2) before any edit; DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon and the fifth D-28 lift DEC are committed in Range L"
    - "F2: FINAL run_aggregation exits 3 and writes nothing when a fit with credible sets (fit-JSON n_cs > 0, or n_cs unknown on a fit that is not an early exit) has no comparison panel, except the 5 D-24 exploratory A3_ukb HLA_6p21 fits, which have no admissible comparator by design and get note `no_comparator_panel` (pending Carter's confirmation in Q-159REVWORD); DRAFT keeps the `panel_missing` note"
    - "F2: before the first guard call, Rscript or table, FINAL re-hashes every LD panel (against its arm's manifests/panels_*.tsv), summary-statistics file (manifests/sumstats_r4_sha256.tsv) and variant catalog (manifests/catalogs_sha256.tsv) that cross-panel purity will read, via ta_r4.verify_inputs.verify; any unlisted, unreadable or changed file → exit 3 naming it, nothing written; the hashed set equals the set passed to the purity runner (one plan function feeds both)"
    - "F3: job_guard --blas-pinned additionally refuses (JobGuardError, exit 1) a libopenblas file whose sha256 differs from the `libopenblas_sha256` row of manifests/env_lock_r_coloc_job.tsv, and a job env whose conda-meta package records differ from the manifest's `package` rows in the set of (name, version, build, md5) tuples (missing, extra or changed; channel not compared); a missing or unreadable manifest is a named JobGuardError, not a traceback; the real job env still passes (222 = 222 records, sha256 f1424288…572b measured 2026-12-03)"
    - "F3: manifests/env_lock_r_coloc_job.tsv is in r4_lock_gate.LOCKED_PATHS, added in the same Range P commit as the DRAFT sentence naming it (test_amendment_text frozen-path test never red)"
    - "F4: under --kriging-outlier-keys true, run_susie_rss.R writes d3_ld_quality.kriging_error (JSON null when kriging succeeded; the kriging_rss error message, or a named message when it returned no conditional_dist, when outlier_keys is null); default path byte-identical; fit numbers unchanged (reproduction check); R_CODE_REF re-pinned in its own commit"
    - "F4: kriging_all_fits gains column kriging_error and a `# n_kriging_failed=<k> of <n> fits` line; kriging_failed stays outside estimands.KRIGING_REFUSED (FINAL proceeds); a kriging_failed fit without the kriging_error field (made by the old producer) gets note `no_kriging_error` and FINAL refuses it (planner design, stated in the DEC)"
    - "F5: run_coloc_pair_r4.R writes method `none` with none_reason `no_shared_variants` (A1_matched, A1_allvars, fallback_abf with no shared variant) or `coloc_abf_error` (+ error_message) instead of failing; effective priors NA; exit 0. qtl_abf mode does so only under new strict `--abf-error-none true` (QTL_A3 / QTL_A2 pass it; QTL_legacy argv and default path unchanged). run_qtl_group_r4 records such a fallback as method `none`, status = the reason, fallback_reason kept, the R output under `fallback`"
    - "F5: estimands.NONE_REASONS gains no_shared_variants and coloc_abf_error; row_drops gains n_none_no_shared_variants / n_none_coloc_abf_error; the rows count in n_output and n_method_none (the drop-table denominators) and satisfy exact coverage (coloc_coverage, _qtl_coverage); posterior-based rates keep excluding `none` rows (Q-DEN A unchanged)"
    - "Wording for F2-F5 is drafted by script with sha256, dry-run inserted and restored, and shown to Carter ONCE at the blocking STOP Q-159REVWORD (`Hold — do not insert` first; none Recommended); nothing is inserted unless line 2 == `Carter reply (verbatim, selected option): Approve as written`"
    - "After the reply: passages inserted byte for byte; test W2 green with NCs; passages_15_9b_check.py: every Q-158DISC, Q-159WORD and Q-159REVWORD passage (replacements applied) and the Q-158KW clause (as replaced) present once by sha256; DRAFT (m) commit list and Pre-Paste current"
    - "A narrow brief-blind Codex review of the follow-on diff is banked with one disposition row per finding; any finding needing code or approved wording is OPEN for Carter (STOP), never executor-decided"
    - "Parent Range J then runs ONE FULL reconciled against full_15_8g.xml with ledgers B C C2 D E H I2 M N N2 P (Q if any); Range K records the 10 parent keys and W3f159_F1..F5 as RESOLVED; no push, OSF post, lock or production fire; config/ta_r4/*.yaml locked: false; decision_rules n_regions_min 7"
  artifacts:
    - path: "tests/ta_r4/test_final_cross_purity_inputs.py"
      provides: "F2 refusal + re-hash tests"
    - path: "tests/ta_r4/test_job_guard_env_lock.py"
      provides: "F3 digest / package-list / named-refusal / frozen-path tests"
    - path: "tests/ta_r4/test_kriging_error_retained.py"
      provides: "F4 producer + table tests"
    - path: "tests/ta_r4/test_abf_failure_none.py"
      provides: "F5 producer tests"
    - path: "tests/ta_r4/test_abf_failure_none_consumers.py"
      provides: "F5 consumer, denominator and coverage tests"
    - path: "tests/ta_r4/test_prelock_disclosure_15_9b.py"
      provides: "test W2 (Q-159REVWORD passages vs code)"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-as-received.md"
      provides: "banked narrow review + dispositions"
  key_links:
    - from: "src/python/ta_r4/run_aggregation.py run_aggregation (FINAL)"
      to: "ta_r4.verify_inputs.verify"
      via: "cross-purity plan → files hashed before build_tables"
      pattern: "verify_inputs"
    - from: "src/python/ta_r4/job_guard.py blas_violations"
      to: "manifests/env_lock_r_coloc_job.tsv libopenblas_sha256 + package rows"
      via: "env lock reader"
      pattern: "libopenblas_sha256"
    - from: "src/python/ta_r4/run_qtl_group_r4.py abf_command"
      to: "run_coloc_pair_r4.R --abf-error-none"
      via: "QTL_ARMS[record_priors_and_errors] == 'true'"
      pattern: "--abf-error-none"
---

<objective>
Implement Carter's four Q-159REV decisions on the 15.9 review findings left OPEN (F2 FINAL cross-purity refuses a
missing panel and re-verifies input hashes; F3 env lock frozen and its digest + package list enforced; F4 kriging
error kept and counted; F5 R9 extended to no-shared-variant / coloc.abf-error / failed-QTL-fallback `none` rows), get
the DRAFT wording they force approved once (Q-159REVWORD), review the follow-on diff, then hand over to the parent's
Ranges J (single FULL) and K (close), amended below. Code first (TDD, producer before consumer).
Output: code + tests for F2-F5; approved DRAFT text; banked review; records. No push.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<execution_model>
One general-purpose agent per range, strictly in this order. Each range reads <context>, its own tasks,
`$Q9/progress_15_9.tsv` and `$QB/` ledgers of earlier ranges; it ends by appending `<range>\t<commit sha(s)>\t<rc of
its verify>` to `$Q9/progress_15_9.tsv`, updating STATE.md's 15.9 progress line in its own commit, and handing back
(contents: commits, files, every gate command with its rc, RED/NC records, ledger rows, deviations). A range whose
verify fails STOPs; the next range does not start. Nothing else may commit while a range runs; no range starts while
a Slurm job of an earlier range is running against the tree.

| Range | Tasks | Files (code / tests / records) | Suite gate |
|---|---|---|---|
| L | 1 | DECISIONS.md, STATE.md; $QB scratch (gate_159b.sh, inventories) | gate only |
| M | 2, 3 | job_guard.py, run_aggregation.py, 2 new tests, declared fixture updates | targeted + QUICK + guard heavy ids (cascadelake) |
| N | 4, 5 | run_susie_rss.R, estimands.py, run_aggregation.py, new test, test_source_freeze_pins.py | targeted + repro + PINS |
| N2 | 6, 7 | run_coloc_pair_r4.R, run_qtl_group_r4.py, estimands.py, 2 new tests, declared updates | QUICK, PINS, HEAVY, tests/m3, QTLCOLOC (Slurm) |
| O | 8, 9 | $QB/word_15_9b/* (DRAFT dry run restored); STOP Q-159REVWORD (orchestrator) | dry run only |
| P | 10 | reply gate, DECISIONS.md, r4_lock_gate.py, DRAFT, test W2, declared updates | wording tests + QUICK |
| Q | 11 | review file; DRAFT-text fixes outside approved passages only | W, W2, test_amendment_text |
| J (parent, amended) | 12 | scratch only | FULL |
| K (parent, amended) | 13 | HANDOFF, W4a frontmatter, PLAN-INDEX, LOG, STATE, both SUMMARYs | PINS |

N2 is split from N (precedent: C/C2, I/I2) so no range carries more than two code tasks.
</execution_model>

<question>
Gated reply (answered 2026-12-03; orchestrator-written; committed as received at 1089f5f5; gated in Range L; the
executor never writes, edits or answers a reply file; nothing here is re-asked):
- `W3f-carter-15-9-Q-159REV-reply-2026-12-03.txt`, 9 lines (1 header + 4 question lines + 4 reply lines), sha256
  `bc28170e4b1a715314c0be86dfefb6c4beadc5e19c940ed02389c69d92054ec9`. Labels after
  `Carter reply Q<n> (verbatim, selected option): `: Q1 (F2) `Refuse + verify hashes (Recommended)`; Q2 (F3)
  `Freeze + check digest (Recommended)`; Q3 (F4) `Keep error, count it (Recommended)`; Q4 (F5)
  `Extend R9: record 'none' (Recommended)`. `tail -n 1` is the Q4 reply line.

Q-159REVWORD (asked in Range O, Task 9).
- Line 1: `Question Q-159REVWORD (<YYYY-MM-DD>): ` + `$QB/word_15_9b/question.txt` (one line, standing on its own:
  every passage in «…» with its target clause and, for a replacement, the old text it replaces).
- Options in this order, none labelled Recommended: `Hold — do not insert` / `Approve as written` /
  `Reword (give the wording)` / `Other`.
- File `W3f-carter-15-9-Q-159REVWORD-reply-<YYYY-MM-DD>.txt`, 2 lines, written by the orchestrator; its sha256 is stated
  in the Range P resume message. Proceed only on line 2 == `Carter reply (verbatim, selected option): Approve as
  written`; anything else is STOP with nothing inserted (Hold / Reword / Other start a new Range O round, never an
  executor edit).
</question>

<context>
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-prelock-fixups-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REV-reply-2026-12-03.txt

**Standing rules (the parent's <context> standing rules apply unchanged; additions):**
- `$P` = .planning/phases/ta-r4-head-to-head-reanalysis-and-submission; `$Q9` = data/r4/tmp/w3f/q159; `$QB` =
  data/r4/tmp/w3f/q159/fo (this plan's scratch, untracked); `$Q8` = data/r4/tmp/w3f/q158;
  `PY=/rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11`;
  `RS=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript`. pytest and snakemake only from smoke_dev, never
  miniconda base; every pytest with `python -B -m pytest … -p no:cacheprovider`. For node / gsd-tools / codex prepend
  `/home/ckclinto/miniconda3/bin` (or the install's miniconda3/bin) to PATH.
- Slurm: `sbatch -p compute -A clintonlab_cpu -q normal -t <T> [--constraint=cascadelake --mem=<M>]`, ALWAYS `-t`.
- TDD: each new assertion RED first (`$QB/red_<task>.txt`), then GREEN; each has a negative control shown to fail
  (`$QB/nc_<task>.txt`). A green assertion counts only if it has been seen failing. Pin behaviour (import, return value,
  exit code, written bytes), never grep of source text. In-place NCs: copy to `$QB/nc_bak/`, sha256 before, restore,
  sha256 equal after. Python NCs in a fresh `python -B` process or by `compile()` of the perturbed source at call time.
- Ledger per range `$QB/ledger_<range>.tsv` (`kind\tjunit_id\treason`, kind ∈ new / declared / rename); a declared
  update only for a pre-existing test whose expectation encodes behaviour this plan changes on purpose, reason names
  F2/F3/F4/F5. Any other failure = STOP. Suite pass/fail is read from junit XML (tests > 0, failures + errors == 0).
  Per-range reconciliation `$QB/check_<range>.py` from `$Q9/check_I2.py` (base `$Q8/full_15_8g.xml`, ledgers B C C2 D
  E H I2 + this plan's ranges so far).
- Commits: explicit paths only (never `git add .` / `-A`; never `.planning/config.json`); `git fsck
  --connectivity-only` before each commit; if a commit fails with "invalid object" / "Error building trees", follow
  memory reference_gpfs_git_object_store_loss (restore the lost loose objects from the origin mirror, re-add the same
  explicit paths), never `git reset`; unrecovered = STOP. Never push.
- Cite code by quote + unique context, never by line number alone (lines moved at 9e7849b1).
- Forbidden: production fire, any real-trait or pilot fit (manifests/prelock_pilot_fits.tsv unchanged, no new file
  under data/r4/results), OSF, push, lock, edits to config/ta_r4/*.yaml (all locked: false; decision_rules.yaml
  n_regions_min 7), editing or writing any reply file, re-asking an answered question.
- Keep edits simple; rationale goes in commit messages, not in code or DRAFT prose.

**Facts measured at HEAD 1089f5f5 (2026-12-03; Range L re-measures into `$QB/citations_15_9b.tsv`).**
- F2, run_aggregation.py `_cross_purity`: `if not rds.exists() or not panel.exists():` → note `"fit_rds_missing" if not
  rds.exists() else "panel_missing"` and `continue`, with `final` ignored there; `_fit_input_problems` compares
  `_real(repo, rec) != _real(repo, catalog)` (real paths, no hashes); `_fit_gaps` ("Fits that do not reconcile with the
  inventory") checks fit JSON / RDS only. `verify_inputs.verify(files, manifests, repo)` exists (key = normalized
  repo-relative path; columns `path` or `rel_path` + `sha256`); `verify_inputs.SUMSTATS`, `verify_inputs.CATALOGS`;
  panel manifests via `paths.panel_manifest_path(arm, ancestry)` (column `path`). All 8 production sumstats
  (`*.r4_eafqc.tsv.bgz`, 5 EUR + 3 AFR) are rows of sumstats_r4_sha256.tsv; catalogs_sha256.tsv has 31 r4 + 12 legacy rows.
- F2 panel coverage (expected_fits inventory, 820 fits = 145 × 5 EUR + 5 HLA + 30 × 3 AFR; every production arm is a
  CROSS_PURITY fit arm): every fit has its own panel; exactly 5 fits lack a comparison panel — A3_ukb × HLA_6p21 (5
  traits) against A3_1kg, which has no HLA_6p21 panel by design (D-24; expected_fits `HLA = ("A3_ukb", "HLA_6p21")`,
  run_aggregation `HLA_NOTE`). Read literally, Q1 would make FINAL refuse whenever one of these has a credible set.
- "Has credible sets": fit JSON `credible_sets` is built from `cs <- fit$sets` in run_susie_rss.R, the same
  `fit$sets$cs` cs_cross_purity.R scores; estimands.fit_frame `n_cs` = its length (NA unless status ok / non_converged).
- F3, job_guard.py: `ENV_LOCK_TSV = ".planning/phases/…/manifests/env_lock_r_coloc_job.tsv"`; `expected_corename`
  opens it with a bare `open(path)` (missing file → uncaught FileNotFoundError: HANDOFF minor_noted); `blas_violations`
  checks conda-meta version, pinned file existence, libblas/liblapack realpaths, runtime config, corename, R BLAS — no
  digest, no package list. The manifest: 226 lines = 1 comment + 1 header + 222 `package` rows (value = md5) + 1
  `libopenblas_sha256` (name libopenblasp-r0.3.34.so, value f1424288e9ac125331102c0150b66fbd244560987779552e0e97d5cfd9de572b)
  + 1 `corename` (SkylakeX). Real job env `/rs1/…/smk_job_envs/ta_r4/516ec2091adc39b232503aaa1cee4352_`: 222 conda-meta
  records whose (name, version, build, md5) set equals the 222 package rows; its lib/libopenblasp-r0.3.34.so sha256
  equals the manifest row. Channels differ in form (manifest `…/linux-64` for noarch packages): channel is not compared.
  LOCKED_PATHS (r4_lock_gate.py) has 30 entries, none the env lock; test_amendment_text.py
  `test_draft_extract_names_every_frozen_path` requires the DRAFT to name every entry (`manifests/…` suffix in backticks).
- F4, run_susie_rss.R D3: `krig <- tryCatch(susieR::kriging_rss(z = subset$z, R = R, n = mean_n), error =
  function(e) NULL)`; under `if (kriging_outlier_keys)` a null krig or missing conditional_dist sets `d3$outlier_keys <- NA`,
  `d3$n_tested <- NA_integer_` (message discarded). estimands `KRIGING_REFUSED = ("no_outlier_keys",
  "outlier_keys_count_mismatch")`; `kriging_all_fits` note `kriging_failed` when `k is None`;
  test_kriging_all_fits_and_aggregation_guard.py `test_te3_kriging_failed_is_a_note_not_an_error` asserts FINAL rc 0.
  R_CODE_REF = "54fc98c" (tests/m3/test_source_freeze_pins.py).
- F5, run_coloc_pair_r4.R: `run_abf` begins `if (!length(keys)) fail("NO_SHARED_VARIANTS", …)` then an uncaught
  `coloc.abf(...)`; `a1_allvars` has its own `fail("NO_SHARED_VARIANTS", "no matched variants for …")`; `coloc_pair_core`
  calls `a1_matched` for A1_matched and the zero-CS fallback; `qtl_abf_main` calls `run_abf` for the QTL fallback.
  `coloc_pair_core` is also sourced by simulate_coloc_r4.R (`CP$coloc_pair_core(...)`), so the simulation inherits any
  change there (the DRAFT says the simulation uses the same core coloc code). run_qtl_group_r4.run_row:
  `if fp.returncode != 0:` → `FALLBACK FAILED` → `return None` (no JSON); `abf_command` ends `"--output", output]` then
  `--variant-list` for allele-join arms (QTL_A3 / QTL_A2), so QTL_legacy's argv is untouched by an addition after it.
  estimands `NONE_REASONS = ("coloc_susie_empty", "coloc_susie_no_finite_h4", "fit_early_exit", "coloc_susie_error")`;
  `row_drop_table` makes one `n_none_<class>` column per member (class = none_reason before `:`); aggregate_qtl_coloc
  `method_columns` sets none_status = the doc's `status` for method none.
- DRAFT (approved text the decisions touch): Q-158KW clause in (k) "with an OpenBLAS library other than version 0.3.34
  in a job that runs in the R environment (the version is pinned there, with its exact package list)"; Q-158DISC
  passage 4 in (e) "After the lock, the per-fit `kriging_rss` result is also reported for every production fit (…); it
  is never used to remove variants or to change a fit."; Q-159WORD R9 passage in (k) "A production fit whose retry
  ladder ends without a fit … with none_status `coloc_susie_error`." (sha256 in `$Q9/word_15_9/word_15_9.sha256`).
  Executor text: (e) E4 "Fits that exited early, or have no credible set, are listed with that note."; (d) list of
  `none` cases; (m) "Frozen at the lock commit …" list; Pre-Paste row "`r4_lock_gate.LOCKED_PATHS` (30 entries; …)".
- HANDOFF: production_blockers holds the 10 parent keys (OPEN); NO `W3f159_*` key exists anywhere in HANDOFF.json or
  STATE.md (the review file names W3f159_F1…F5 as "new keys", never written). Range K creates them.

**Design decisions (planner; executors follow them; Range L's DEC records them).**
- F2 (Q1). One function `_cross_purity_plan(repo, fits)` returns, per CROSS_PURITY (fit arm, panel arm) and fit, either
  a note row or a scoring job (rds, panel, fit_panel, catalog, fit_sumstats, allow_absent); `_cross_purity` executes it
  and FINAL verifies it, so the hashed set is by construction the read set. Notes: early exit; `fit_rds_missing`;
  `no_comparator_panel` for (A3_ukb, HLA_6p21) fits whose comparison panel is absent (D-24; `HLA` constant, never a
  region string typed elsewhere); `panel_missing` otherwise. FINAL: any `panel_missing` on a fit with n_cs > 0 or n_cs
  NA → exit 3 (message names fit and panel), nothing written; `panel_missing` on n_cs == 0 → note, continue. Then FINAL
  calls `verify_inputs.verify` once per manifest group on the deduplicated repo-relative paths: panels (fit panel and
  comparison panel) against `paths.panel_manifest_path(arm, ancestry)` of the arm owning the file, sumstats against
  SUMSTATS, catalogs against CATALOGS; `InputIntegrityError` → exit 3, nothing written. This runs after the existing
  coverage / gap / kriging checks and before `_Guard` / `build_tables`. DRAFT runs neither check (keeps the notes). The
  fit RDS / JSON have no frozen manifest and are not hashed (Q1 names panels, sumstats, catalogs).
  ⚠ The HLA exemption departs from Q1's literal text; it is implemented as above and named in the Q-159REVWORD F2
  passage, so Carter's single wording approval confirms or overturns it (Hold / Reword → a new round; the code is then
  changed before Range P).
- F3 (Q2). `job_guard.env_lock(repo)` reads ENV_LOCK_TSV once into {corename, libopenblas (name, version, sha256),
  packages {(name, version, build, md5)}}; missing / unreadable / malformed (not exactly one corename and one
  libopenblas_sha256 row, zero package rows, a duplicate package name) → `JobGuardError("ENV_LOCK_UNREADABLE: …")`.
  `expected_corename` delegates to it. `blas_violations(facts, pin, lock)` adds: the lock's libopenblas name ==
  `libopenblasp-r{pin}.so` and version == pin; sha256 of the pinned library file == the lock row; the job env's
  conda-meta (name, version, build, md5) set == the lock's package set, the message listing missing / extra / changed
  names (first 10 each). `blas_facts` gains `library_sha256` and `packages`; the guard record's `blas` block gains
  `sha256` and `n_packages`. Constant `PACKAGE_FIELDS = ("name", "version", "build", "md5")` (W2 reads it). The
  env lock joins LOCKED_PATHS only in Range P, in the commit that names it in the DRAFT.
- F4 (Q3). Fifth W3f §B.6 (D-28) lift of run_susie_rss.R. Under `--kriging-outlier-keys true` only: kriging errors are
  captured (`error = function(e) { krig_err <<- conditionMessage(e); NULL }`), and `d3$kriging_error` is always written:
  JSON null on success, the captured message on a kriging_rss error, or `"kriging_rss returned no conditional_dist"`
  when krig is non-null without usable conditional_dist. Default path (flag false) byte-identical. estimands:
  `fit_frame` carries `kriging_error` and `has_kriging_error`; `KRIGING_COLS` gains `kriging_error` (before `note`);
  `kriging_all_fits` fills it for kriging_failed rows ('' otherwise) and a kriging_failed fit without the field gets
  note `no_kriging_error`, which joins KRIGING_REFUSED (old-producer detection, as `no_outlier_keys`); `kriging_failed`
  stays outside KRIGING_REFUSED. run_aggregation writes `# n_kriging_failed=<k> of <n> fits` (k, n counted from the
  table) after the TABLE_NOTES line of kriging_all_fits.
- F5 (Q4). run_coloc_pair_r4.R `run_abf` returns, instead of failing, a none result (`none_reason`
  `no_shared_variants` when no key, `coloc_abf_error` + `error_message` when coloc.abf errors; `keys = NULL`,
  `n_snps` 0 / length(keys), `pp` NA, `priors` NULL); `a1_allvars` returns the same none result for no matched variant
  (its counts kept); `coloc_pair_core` maps a none result to method `none` (fallback_reason kept on the fallback path);
  main writes it as today's none rows (effective priors NA via `effective_priors(NULL, P)`). qtl_abf mode: new strict
  `--abf-error-none true|false` (default false; any other value stops); false re-signals exactly today's failure
  (`fail("NO_SHARED_VARIANTS", …)` text unchanged; the original coloc.abf condition re-raised with `stop(cond)`), true
  writes a none output (method none, none_reason, error_message, provenance fields as the fallback doc). Applies to the
  simulation through `coloc_pair_core` (same core code; recorded in the DEC). run_qtl_group_r4: `abf_command` appends
  `--abf-error-none true` when `QTL_ARMS[qtl_arm]["record_priors_and_errors"] == "true"`; `run_row`, on a fallback output
  with method none: doc method `none`, status = its none_reason, `fallback_reason` kept, `fallback_argv` and `fallback`
  (the R doc) kept, effective priors null, pp null; the set-size and priors-mismatch checks apply to `fallback_abf`
  outputs only. Any other non-zero fallback exit stays `FALLBACK FAILED` (no JSON): integrity / argument errors are not
  data outcomes. QTL_legacy byte-identical. NONE_REASONS += `no_shared_variants`, `coloc_abf_error`. "Denominators"
  (Q4) = the drop-table counts (n_expected, n_output, n_method_none by reason) and exact coverage, as for the existing
  R9 rows; posterior-based rates (E1, E2, negative controls, simulation) keep excluding `none` rows (DRAFT (l), Carter
  Q-DEN A) — stated in the F5 passage so the approval covers it.
- Wording placement: F2 new sentence after the (e) E4 anchor "Fits that exited early, or have no credible set, are
  listed with that note."; F3 replacement of the Q-158KW clause (old → new) + the (m) frozen list gains
  "the environment lock `manifests/env_lock_r_coloc_job.tsv`" + Pre-Paste "(30 entries" → "(31 entries" (count read
  from len(LOCKED_PATHS)); F4 new sentence after the end of Q-158DISC passage 4 (passage bytes unchanged); F5
  replacement of the whole approved R9 passage (old = `$Q9/word_15_9/R9.txt`) and, if the dry run shows (d)'s `none`
  list is then incomplete, a (d) clause. Every table / column / reason / note name is printed as the code spells it.
</context>

<tasks>

<!-- ============================== RANGE L ============================== -->

<task type="auto">
  <name>Task 1 (Range L): preconditions; gate_159b.sh; DECs; citations; inventories</name>
  <files>.planning/DECISIONS.md, .planning/STATE.md</files>
  <action>
    1. `mkdir -p $QB`; `git rev-parse HEAD > $QB/start_15_9b.txt`. Assert (any miss = STOP): `squeue -u $USER` shows no
       ta-r4 job; `git status --porcelain -- src config tests .planning/amendments` empty; `$Q9/progress_15_9.tsv` last
       row is `I2`; config/ta_r4 coloc_priors / decision_rules / simulation yaml `locked: false`, n_regions_min 7.
    2. `$QB/gate_159b.sh` from `$Q9/gate_159.sh` (same staging copy + cmp, sha256 pin, CR check, line count, per-Q whole
       line `grep -qxF`, `tail -n 1`, hooks GATE_NC_MUTATE / GATE_NC_LABEL / GATE_NC_SHA / GATE_NC_QUESTION). QIDs:
       Q-159REV (9 lines, K=4, labels and sha256 per <question>) and a Q-159REVWORD slot (2-line mode, filled in Range P;
       until then the script refuses that QID with exit 2). It first runs `bash $Q9/gate_159.sh` (rc must be 0). Real
       gate rc 0; NCs MUTATE, LABEL, SHA each exit 2 → `$QB/gate_15_9b.txt` (each rc recorded).
    3. DECISIONS.md (copy to `$QB/DECISIONS.pre_15_9b.md`; old bytes stay a prefix, `cmp -n`):
       - `DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon`: quotes the reply by `cat` (cmp-equal); maps Q1→F2, Q2→F3,
         Q3→F4, Q4→F5 to this plan; records every <context> design decision in one line each, explicitly the three
         points that go beyond the literal labels (HLA D-24 `no_comparator_panel`; `no_kriging_error` refusal; F5
         "denominators" = drop-table counts + coverage, posterior rates unchanged; non-data fallback exits stay hard
         failures; simulation inherits via coloc_pair_core), each "to be confirmed by Carter's Q-159REVWORD approval";
         D-15: run_qtl_coloc.R untouched; run_coloc_pair_r4.R qtl_abf change opt-in; QTL_legacy byte-identical.
       - `DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze`: the fifth D-28 lift, decided by Q-159REV Q3 (quote the
         line); scope = `d3$kriging_error` under `--kriging-outlier-keys true` only; re-pin R_CODE_REF to the landing
         commit in its own commit; not authorized: decision_rules.yaml, a production fit, OSF, push.
    4. `$QB/citations_15_9b.tsv` (`item quote file head_line matches note`): every quoted string of the <context>
       measured-facts block located with `grep -nF` at HEAD; a quote absent or not unique = STOP.
    5. Inventories (read-only):
       - `$QB/panel_coverage_15_9b.tsv`: per CROSS_PURITY pair and inventory fit, fit panel and comparison panel present
         in their manifests (yes/no). Assert exactly 5 rows lack a comparison panel, all (A3_ukb, *, EUR, HLA_6p21);
         anything else = STOP.
       - `$QB/final_inputs_15_9b.tsv`: the deduplicated files FINAL will hash (kind, path, manifest, sha256 recorded,
         size); counts by kind and total bytes; every path is in its manifest (else STOP). Record in the hand-back.
       - `$QB/env_lock_measure_15_9b.txt`: the real job env (run_aggregation.job_env(repo)) conda-meta (name, version,
         build, md5) set vs the manifest package rows (expect 222 == 222, equal) and the sha256 of its pinned
         libopenblas vs the manifest row (expect equal). A difference = STOP (the lock would refuse the real env).
       - `$QB/guard_fixture_sites.tsv`: every test calling job_guard.check / blas_violations / expected_corename / main
         with BLAS pinned or building a fake CONDA_PREFIX; every FINAL run_aggregation fixture builder
         (test_run_aggregation `build_tree` / `final_repo`, test_kriging_all_fits_and_aggregation_guard `guarded_repo`,
         test_confirmatory_completeness, make_fixture_repo); each marked "declared update expected (F2/F3)" or "unaffected".
       - `$QB/none_sites_15_9b.tsv`: `grep -rn "NO_SHARED_VARIANTS\|run_abf\|coloc.abf\|NONE_REASONS\|none_reason\|FALLBACK FAILED\|n_none_\|abf_command" src tests`
         plus simulate_coloc_r4.R / estimands simulation-rate handling of method none; each "change (F5)" / "declared
         test" / "unaffected" with a reason.
       - `$QB/draft_sites_15_9b.tsv`: every DRAFT sentence matching `method \`none\`|kriging|package list|Frozen at the
         lock commit|LOCKED_PATHS|cross-evaluated purity|panel_missing`, each tagged with its approving QID (Q-158KW,
         Q-158DISC, Q-159WORD, …) or "executor text".
    6. Commit `docs(ta-r4-W3f): 15.9b decisions (Q-159REV F2-F5) recorded; D-28 lift for kriging error retention` —
       DECISIONS.md and STATE.md ("15.9b Range L done"). The reply file is not re-staged. Append `L\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159/fo/gate_159b.sh Q-159REV && grep -q "DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze" .planning/DECISIONS.md && grep -q "DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon" .planning/DECISIONS.md && for f in panel_coverage_15_9b.tsv final_inputs_15_9b.tsv env_lock_measure_15_9b.txt guard_fixture_sites.tsv none_sites_15_9b.tsv draft_sites_15_9b.tsv citations_15_9b.tsv; do test -s data/r4/tmp/w3f/q159/fo/$f || exit 1; done && test -z "$(git status --porcelain -- .planning/DECISIONS.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REV-reply-2026-12-03.txt)"</automated>
  </verify>
  <done>Q-159REV gated; both DECs committed; citations and the six inventories written; no code edited. Hand-back: gate rcs (real + 3 NCs), the HLA count (5), the final-inputs counts/bytes, the env-lock measurement, the declared-update candidates.</done>
</task>

<!-- ============================== RANGE M ============================== -->

<task type="auto" tdd="true">
  <name>Task 2 (Range M): job guard enforces the env lock's libopenblas sha256 and package list; named refusal on a missing lock (F3)</name>
  <files>src/python/ta_r4/job_guard.py, tests/ta_r4/test_job_guard_env_lock.py, tests/ta_r4/test_job_guard_blas.py (declared fixture update only)</files>
  <read_first>job_guard.py (`expected_corename`, `blas_facts`, `blas_violations`, `check`, `main`); test_job_guard_blas.py `_run`, `_manifest_repo`, `test_real_job_env_passes_and_named_env_is_refused`, `test_env_lock_manifest_matches_the_job_env`; $QB/guard_fixture_sites.tsv, $QB/env_lock_measure_15_9b.txt</read_first>
  <behavior>
    - T-F3a: a fake CONDA_PREFIX whose pinned library bytes differ from the tmp-repo lock's libopenblas_sha256 → JobGuardError naming expected and observed sha256; equal → passes
    - T-F3b: package set differs — one record missing, one extra, one with another version, build or md5 (parametrized) → JobGuardError naming that package; identical set → passes; a channel-only difference passes
    - T-F3c: lock missing / no libopenblas_sha256 row / two corename rows / duplicate package name → JobGuardError starting `ENV_LOCK_UNREADABLE`; via `main(...)` the missing-lock case returns 1 and stderr starts `JobGuardError:` (no traceback)
    - T-F3d: the guard record's blas block carries sha256 == the lock row and n_packages == the lock's package count
    - T-F3e (r4_heavy, cascadelake): the real job env passes with the real lock; a tmp-repo lock with one package md5 changed refuses it
  </behavior>
  <action>
    1. Write test_job_guard_env_lock.py (T-F3a..e; quick ids with injected probes, tmp repos built like `_manifest_repo`).
       Run → `$QB/red_2.txt` (each id fails for the stated reason).
    2. job_guard.py per <context> F3 design (`env_lock`, `PACKAGE_FIELDS`, `blas_violations(facts, pin, lock)`,
       `blas_facts` sha256 + packages, record fields, `expected_corename` delegating; module docstring states exactly
       what --blas-pinned enforces, one sentence). Nothing else changes.
    3. Declared fixture update (ledger_M, reason F3): test_job_guard_blas.py's fake-prefix tests build a tmp-repo lock
       whose libopenblas_sha256 / package rows describe their fixture prefix (and the prefix gets the matching conda-meta
       records); no expectation of those tests is weakened (each still asserts its original violation message).
    4. NCs (`$QB/nc_2.txt`, compile() of perturbed source in a fresh `python -B`): sha256 comparison removed → T-F3a
       fails; md5 dropped from the compared tuple → T-F3b[md5] fails; `ENV_LOCK_UNREADABLE` wrapping removed → T-F3c fails.
    5. Run test_job_guard_env_lock.py, test_job_guard_blas.py, test_job_guard.py, test_in_job_gate.py,
       test_kriging_all_fits_and_aggregation_guard.py (quick); heavy ids (T-F3e, test_real_job_env_passes_and_named_env_is_refused,
       test_env_lock_manifest_matches_the_job_env) in one sbatch `--constraint=cascadelake -t 1:00:00 --mem=16G`, junit
       `$QB/m_guard_heavy.xml`. Failures only ledger-declared.
    6. Commit `feat(ta-r4-W3f): job guard checks the env lock's libopenblas sha256 and package list; named refusal on a
       missing lock (15.9b F3)` — explicit paths + STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_job_guard_env_lock.py tests/ta_r4/test_job_guard_blas.py tests/ta_r4/test_job_guard.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import xml.etree.ElementTree as E;r=E.parse('data/r4/tmp/w3f/q159/fo/m_guard_heavy.xml').getroot();s=r if r.tag=='testsuite' else r.find('testsuite');assert int(s.get('tests'))>=3 and int(s.get('failures'))+int(s.get('errors'))==0"</automated>
  </verify>
  <done>The guard refuses a changed libopenblas file or package set and a missing lock by name; the real job env passes; NCs fail.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 3 (Range M): FINAL cross-purity refuses a missing comparison panel for a fit with credible sets and re-hashes panels, sumstats and catalogs first (F2)</name>
  <files>src/python/ta_r4/run_aggregation.py, tests/ta_r4/test_final_cross_purity_inputs.py, tests/ta_r4/test_run_aggregation.py / test_confirmatory_completeness.py / test_kriging_all_fits_and_aggregation_guard.py (declared fixture builders only)</files>
  <read_first>run_aggregation.py `_cross_purity`, `_fit_input_problems`, `_fit_gaps`, `run_aggregation`; verify_inputs.py; $QB/final_inputs_15_9b.tsv, $QB/panel_coverage_15_9b.tsv, $QB/guard_fixture_sites.tsv</read_first>
  <behavior>
    - T-F2a: FINAL fixture, comparison panel of a fit with n_cs ≥ 1 deleted → exit 3, stderr names fit and panel, output dir empty; same with n_cs NA on a non-early-exit fit → exit 3; with n_cs == 0 → exit 0, row note `panel_missing`; DRAFT with n_cs ≥ 1 → exit 0, note `panel_missing`
    - T-F2b: FINAL fixture with the A3_ukb HLA_6p21 comparison panel absent and the fit having a credible set → exit 0, note `no_comparator_panel`; the same absence for any other (arm, region) → exit 3
    - T-F2c (parametrized panel / fit panel / sumstats / catalog): one byte of the fixture file changed after its manifest row was written → FINAL exit 3, message names the path with expected and observed sha256, nothing written, and the recording purity runner and guard runner were never called; a file absent from its manifest → exit 3 `not in manifest`
    - T-F2d: on a clean FINAL fixture the set of paths verified (recorded by a wrapping verifier) equals the set of rds-panel / fit_panel / sumstats / catalog paths handed to the purity runner; DRAFT verifies nothing
  </behavior>
  <action>
    1. Tests first → `$QB/red_3.txt`. FINAL fixtures write checksum manifests over their own panel / sumstats / catalog
       files at the paths run_aggregation reads (a helper in the new test module; the pre-existing builders get the same
       helper call as a declared fixture update, ledger_M, reason F2 — expectations unchanged).
    2. run_aggregation.py per <context> F2 design: `_cross_purity_plan`, `_cross_purity` executing it, FINAL panel
       refusal (new exception `CrossPurityPanelMissing`, caught with the others → exit 3), `_verify_final_inputs(repo,
       plan)` calling `verify_inputs.verify` per manifest group (exception → exit 3, message "FINAL refused, input
       checksums: …; nothing written"), placed after the kriging check and before `_Guard`. Module docstring's exit list
       gains the two refusals (one clause each). Nothing else changes.
    3. NCs (`$QB/nc_3.txt`): FINAL refusal disabled → T-F2a fails; HLA test keyed on region only (any arm) → T-F2b fails;
       verification skipped → T-F2c fails; verifier fed a hand-built list instead of the plan → T-F2d fails (perturbed
       source, fresh process).
    4. Suites under Slurm (`-t 1:30:00 --mem=32G`, `$QB/m_suites.sh`): QUICK (`pytest tests/ta_r4 -m 'not r4_heavy'`,
       junit `$QB/m_QUICK.xml`) and PINS. `$QB/check_M.py` (from `$Q9/check_I2.py`; ledgers B C C2 D E H I2 M): every
       base id same outcome unless declared (passed→passed), every added id ledger `new` and passed. NC: a copy of
       m_QUICK.xml with one passed id marked failed makes check_M exit non-zero.
    5. Commit `feat(ta-r4-W3f): FINAL cross-purity refuses a missing comparison panel and re-verifies panel, sumstats
       and catalog checksums (15.9b F2)` + STATE.md. Append `M\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_final_cross_purity_inputs.py tests/ta_r4/test_run_aggregation.py tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/check_M.py</automated>
  </verify>
  <done>FINAL refuses a missing comparison panel for a fit with sets (HLA D-24 fits noted) and any changed or unlisted input; the hashed set is the read set; QUICK reconciles.</done>
</task>

<!-- ============================== RANGE N ============================== -->

<task type="auto" tdd="true">
  <name>Task 4 (Range N): run_susie_rss.R keeps the kriging error; kriging_all_fits shows and counts kriging failures (F4)</name>
  <files>src/legacy/region_analysis/scripts/run_susie_rss.R, src/python/ta_r4/estimands.py, src/python/ta_r4/run_aggregation.py, tests/ta_r4/test_kriging_error_retained.py</files>
  <read_first>run_susie_rss.R D3 block (`krig <- tryCatch(` … `if (kriging_outlier_keys) {`); estimands `fit_frame`, `KRIGING_COLS`, `KRIGING_REFUSED`, `kriging_all_fits`; run_aggregation TABLE_NOTES write loop; tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py (the Rscript -e override wrapper for kriging_rss)</read_first>
  <behavior>
    - T-F4a: kriging_rss overridden to stop("boom-<random>") under `--kriging-outlier-keys true` → exit 0, d3_ld_quality.outlier_keys null, n_tested null, kriging_error == the exact message; kriging_rss returning a list without conditional_dist → kriging_error == "kriging_rss returned no conditional_dist"; success → kriging_error present and null; flag absent → no kriging_error key
    - T-F4b: kriging_all_fits on fits [ok, kriging_failed with error, kriging_failed without the field, early exit] → kriging_error column '' / message / '' / ''; notes '' / kriging_failed / no_kriging_error / <status>; header line `# n_kriging_failed=1 of 4 fits`
    - T-F4c: FINAL with one kriging_failed fit carrying kriging_error → exit 0 and its row shows the message; FINAL with a kriging_failed fit lacking the field → exit 3, nothing written
  </behavior>
  <action>
    1. Tests first → `$QB/red_4.txt`.
    2. run_susie_rss.R per <context> F4 design (inside the existing flag branch; the toJSON call unchanged). estimands /
       run_aggregation per design. Declared spec updates (ledger_N, reason F4): T-E1 column list / TABLES-header pins in
       test_kriging_all_fits_and_aggregation_guard.py, the d3 key-set pin in test_susie_ladder_none_and_kriging_keys.py.
    3. NCs (`$QB/nc_4.txt`; R as a perturbed copy in $QB, Python fresh process): error handler returning NULL without
       capture → T-F4a fails; `no_kriging_error` not refused → T-F4c fails; count line computed over all rows' notes ≠
       kriging_failed → T-F4b fails.
    4. Run the new file + test_kriging_all_fits_and_aggregation_guard.py, test_susie_ladder_none_and_kriging_keys.py,
       test_no_silent_identity.py, test_cap_after_panel.py, test_unique_allele_key_guard.py (R ids in one sbatch,
       `-t 1:00:00 --mem=16G`). PINS is RED (R_CODE_REF): expected until Task 5.
    5. Commit `feat(ta-r4-W3f): kriging_rss error kept in the fit JSON; kriging failures shown and counted in
       kriging_all_fits (15.9b F4)` + STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_kriging_error_retained.py tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py -q -p no:cacheprovider -m "not r4_heavy"</automated>
  </verify>
  <done>Kriging errors are kept (producer) and shown and counted (consumer); FINAL proceeds on kriging_failed; NCs fail.</done>
</task>

<task type="auto">
  <name>Task 5 (Range N): reproduction check old vs new run_susie_rss.R (fixtures only); R_CODE_REF re-pin</name>
  <files>tests/m3/test_source_freeze_pins.py, .planning/STATE.md</files>
  <action>
    1. Old tree: `git archive $(cat $QB/start_15_9b.txt) src/legacy/region_analysis/scripts <every dir the script sources>
       | tar -x -C $QB/old_tree`. Reuse `$Q9/repro_15_9.sh` / `repro_cmp.R` / `repro_inputs.tsv` (same fixture cases +
       the T-F4a error and no-conditional_dist cases) as `$QB/repro_15_9b.sh` (one sbatch, cascadelake, `-t 2:00:00
       --mem=32G`, RS). Per case, flags as production (both true): parsed JSON identical after removing
       d3_ld_quality$kriging_error from the new one; `identical(readRDS(old), readRDS(new))`; flags absent: JSON and RDS
       `cmp`-identical. The 13 allele-less Track B cases keep their Range B disposition (NA_EXPECTED under forced flags,
       KRIGING_KEYS_NO_ALLELES), recorded as such. `$QB/repro_15_9b.tsv` rows == cases (> 0); every non-NA_EXPECTED
       field TRUE, else STOP. NC: a new copy adding 1e-12 to one PIP before saveRDS → rds_identical FALSE.
    2. No real-trait fit ran: manifests/prelock_pilot_fits.tsv unchanged; data/r4/results listing equal before / after.
    3. Re-pin R_CODE_REF → the Task 4 commit (short sha, as written now), `#:` comment gains "Re-pinned by ta-r4-W3f
       15.9b (<sha>, DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze)". PINS green; NC: old value → PINS red (restore,
       sha256 equal).
    4. Commit `test(ta-r4-W3f): re-pin R_CODE_REF to <sha> (15.9b D-28 lift)` — that file + STATE.md only. Append
       `N\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/m3/test_source_freeze_pins.py -q -p no:cacheprovider && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import csv;r=list(csv.DictReader(open('data/r4/tmp/w3f/q159/fo/repro_15_9b.tsv'),delimiter='\t'));assert r and all(v in ('TRUE','NA_EXPECTED') for x in r for k,v in x.items() if k!='case'),r" && git diff --quiet $(cat data/r4/tmp/w3f/q159/fo/start_15_9b.txt) HEAD -- .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/prelock_pilot_fits.tsv</automated>
  </verify>
  <done>Fit numbers identical old vs new on every fixture (only kriging_error added under the flag; default path byte-identical); R_CODE_REF re-pinned in its own commit.</done>
</task>

<!-- ============================== RANGE N2 ============================== -->

<task type="auto" tdd="true">
  <name>Task 6 (Range N2): run_coloc_pair_r4.R records no shared variants and coloc.abf errors as method none (F5 producer)</name>
  <files>src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R, tests/ta_r4/test_abf_failure_none.py</files>
  <read_first>run_coloc_pair_r4.R `run_abf`, `effective_priors`, `a1_matched`, `coloc_pair_core`, `qtl_abf_main`, main's `a1_allvars` and run block; tests/ta_r4/test_coloc_pair_r4.py `_TRACE` wrapper; test_coloc_effective_priors_and_error_none.py fixtures; $QB/none_sites_15_9b.tsv</read_first>
  <behavior>
    - T-F5a: A1_matched with disjoint fit variant keys → exit 0, method none, none_reason no_shared_variants, n_snps 0, variant_set_sha256 null, effective priors and priors_adjusted null
    - T-F5b: susie mode with a zero-CS side and no shared key → method none, none_reason no_shared_variants, fallback_reason recorded
    - T-F5c: A1_allvars with no matched variant → method none, none_reason no_shared_variants, the matching counts written
    - T-F5d: coloc::coloc.abf overridden to stop("abf-<random>") → A1_matched, fallback and A1_allvars each method none, none_reason coloc_abf_error, error_message == the message, exit 0
    - T-F5e: qtl_abf with `--abf-error-none true` and coloc.abf stopping → exit 0, method none, none_reason coloc_abf_error; without the flag → non-zero exit and no output file (as before); `--abf-error-none yes` → stops with a message
    - T-F5f: simulate_coloc_r4.R smoke (the existing test_simulation_harness fixture) unchanged in output bytes when coloc.abf does not error
  </behavior>
  <action>
    1. Tests first → `$QB/red_6.txt`.
    2. run_coloc_pair_r4.R per <context> F5 design; no other line changes; the requested priors still come only from
       --priors.
    3. NCs (`$QB/nc_6.txt`, perturbed copies run from $QB): run_abf failing again on no keys → T-F5a fails; tryCatch
       removed → T-F5d fails; flag ignored (always none) → T-F5e's no-flag case fails.
    4. Run the new file + test_coloc_pair_r4.py, test_coloc_none_states.py, test_fallback_labelled.py,
       test_coloc_effective_priors_and_error_none.py, test_a1_allvars_secondary.py, test_simulation_harness.py (R ids in
       one sbatch, `-t 1:00:00 --mem=16G`). Declared spec updates only per the ledger rule → `$QB/ledger_N2.tsv`.
    5. Commit `feat(ta-r4-W3f): no shared variants and coloc.abf errors recorded as method none (opt-in for the QTL
       fallback) (15.9b F5)` + STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_abf_failure_none.py tests/ta_r4/test_coloc_none_states.py -q -p no:cacheprovider</automated>
  </verify>
  <done>Every ABF path writes a recorded none row with a named reason instead of failing (QTL fallback opt-in); NCs fail.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 7 (Range N2): QTL runner, none reasons, drop-table denominators and exact coverage accept the new none rows; QTL_legacy byte-identical (F5 consumers)</name>
  <files>src/python/ta_r4/run_qtl_group_r4.py, src/python/ta_r4/estimands.py, tests/ta_r4/test_abf_failure_none_consumers.py, (src/python/aggregate_qtl_coloc.py only if step 1 shows it must change)</files>
  <read_first>run_qtl_group_r4.py `QTL_ARMS`, `abf_command`, `run_row`; estimands `NONE_REASONS`, `row_drop_table`, `_reconcile`, `region_stat`, `negative_control_rates`, the simulation-rate code's none branch; coloc_coverage.py; run_aggregation `_qtl_coverage`; tests/ta_r4/test_qtl_priors_every_path.py (QTL_legacy byte-identity pattern vs a past commit)</read_first>
  <behavior>
    - T-F5g: abf_command passes `--abf-error-none true` for QTL_A3 and QTL_A2 and not for QTL_legacy (QTL_legacy argv == the start commit's, imported from `git show <start>:src/python/ta_r4/run_qtl_group_r4.py` via compile())
    - T-F5h: run_row with an injected `run` whose fallback writes the T-F5e none output (exit 0) → doc method none, status coloc_abf_error (and no_shared_variants), fallback_reason kept, fallback = the R doc, effective priors null, pp null; aggregate_qtl_coloc.method_columns → none_status == the reason; a fallback exit ≠ 0 still returns None (FALLBACK FAILED)
    - T-F5i: QTL_legacy run_row outputs byte-identical to the start commit's run_row on the same injected cases (success, no-CS fallback, below floor, fallback failure)
    - T-F5j: estimands.NONE_REASONS contains the reasons the producer emits (read from the T-F5a/T-F5d outputs); row_drop_table on a fixture with one no_shared_variants A1 row and one coloc_abf_error fallback row → n_none_no_shared_variants 1, n_none_coloc_abf_error 1, n_method_none and n_output include them, _reconcile passes; contrast_stats / e1 on that fixture do not raise and exclude the rows from posterior summaries
    - T-F5k: exact coverage: a FINAL fixture whose only gaps were a no-shared-variant A1 pair and a coloc.abf-error QTL fallback, now present as none outputs → coloc_coverage missing == 0 and _qtl_coverage == []; FINAL exit 0
  </behavior>
  <action>
    1. Probe (no edit): feed a fallback-none-shaped QTL doc to aggregate_qtl_coloc and run_aggregation's QTL coverage;
       record in `$QB/qtl_none_probe.txt`. Tests first → `$QB/red_7.txt`.
    2. run_qtl_group_r4.py and estimands per <context> F5 design; aggregate_qtl_coloc only if the probe shows a drop
       (then behind the existing `--with-method-columns` path). Sync every site of `$QB/none_sites_15_9b.tsv` marked
       "change (F5)". Declared updates per the ledger rule → ledger_N2 (expected: test_qtl_group_runner QTL_A3/A2
       abf argv, row_drops column sets in test_none_rows_denominators.py).
    3. NCs (`$QB/nc_7.txt`, compile() fresh process): runner treating the none fallback as FALLBACK FAILED → T-F5h
       fails; flag added for QTL_legacy → T-F5g / T-F5i fail; `coloc_abf_error` dropped from NONE_REASONS → T-F5j fails.
    4. Track B / QTL_legacy isolation: assert `git diff --quiet $(cat $QB/start_15_9b.txt) HEAD --
       src/snakemake/scripts/run_qtl_coloc.R src/snakemake/rules` and that no Track B script sources
       run_coloc_pair_r4.R (grep result recorded); T-F5i covers QTL_legacy; full tests/m3 is the run-level check.
    5. Suites in one sbatch (cascadelake, `-t 4:00:00 --mem=128G`, `$QB/targeted_N2.sh`): QUICK, PINS, HEAVY
       (`pytest tests/ta_r4 -m r4_heavy`), full tests/m3, tests/phase2/test_run_qtl_coloc.py; junit
       `$QB/targeted_N2_<suite>.xml`. `$QB/check_N2.py` (ledgers B C C2 D E H I2 M N N2) CHECK PASS; NC as Task 3.
    6. Commit `feat(ta-r4-W3f): QTL fallback none rows, none reasons and drop-table counts for no shared variants and
       coloc.abf errors (15.9b F5)` + STATE.md. Append `N2\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_abf_failure_none_consumers.py tests/ta_r4/test_qtl_group_runner.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/check_N2.py</automated>
  </verify>
  <done>The new none rows reach every consumer, count in the drop-table denominators and satisfy exact coverage; QTL_legacy and Track B unchanged; targeted suites reconcile.</done>
</task>

<!-- ============================== RANGE O ============================== -->

<task type="auto">
  <name>Task 8 (Range O): draft the F2-F5 wording package; dry run; Q-159REVWORD question</name>
  <files>(scratch only: $QB/word_15_9b/*, $QB/word_15_9b.py)</files>
  <action>
    1. `$QB/word_15_9b.py` writes each passage to `$QB/word_15_9b/<id>.txt` with `<id>.anchor` (unique DRAFT string it
       follows) or `<id>.old` (exact unwrapped string it replaces), and `word_15_9b.sha256`. Names and numbers read from
       code, never typed: manifest names from verify_inputs / paths / job_guard.ENV_LOCK_TSV; PACKAGE_FIELDS; note and
       column names from estimands / run_aggregation; reasons from NONE_REASONS; LOCKED_PATHS count = len() after the
       planned addition. Passages (plain, no rationale; forbidden words of test_amendment_text.py asserted absent):
       - F2 (new, after the (e) E4 anchor): final aggregation stops without writing any table when a fit with credible
         sets lacks its comparison panel (the five exploratory UK Biobank HLA fits, which have no admissible comparison
         panel, are listed with note `no_comparator_panel`), and before scoring re-checks the sha256 of every LD panel,
         summary-statistics file and variant catalog that cross-panel purity reads against `manifests/panels_*.tsv`,
         `manifests/sumstats_r4_sha256.tsv` and `manifests/catalogs_sha256.tsv`, stopping on any difference.
       - F3 (replaces the Q-158KW clause "(the version is pinned there, with its exact package list)"): the version and
         exact package list are pinned there and recorded in the environment lock `manifests/env_lock_r_coloc_job.tsv`;
         the job refuses a library whose sha256, or an environment whose package records (name, version, build, md5),
         differ from that lock. Plus (m) frozen list: "the environment lock `manifests/env_lock_r_coloc_job.tsv`";
         Pre-Paste "(30 entries" → "(31 entries".
       - F4 (new, after Q-158DISC passage 4): a fit for which `kriging_rss` fails is listed with note `kriging_failed`,
         no counts and the error message (`kriging_error`), the number of such fits is reported, and the analysis
         continues.
       - F5 (replaces the approved R9 passage, old = `$Q9/word_15_9/R9.txt`): the R9 text extended so that a pair whose
         two traits share no variant for A1 or `fallback_abf`, and a `coloc.abf` error, are recorded as method `none`
         rows with reasons `no_shared_variants` and `coloc_abf_error` (error message kept); a QTL_A3 or QTL_A2 fallback
         with either outcome appears in `qtl_rows` with that none_status; all such rows count as outputs for exact
         coverage and in `row_drops` by reason (n_none_* names as row_drop_table writes them), and are in no posterior
         or rate denominator; any other failure stops the job. (d) clause only if the dry run shows (d)'s `none` list
         incomplete.
    2. Dry run under a `trap` restoring `$QB/nc_bak/DRAFT.pre_15_9b.md` on EXIT/ERR: sha256 before; insert all passages
       (anchors / old strings asserted unique) and the planned LOCKED_PATHS line in a scratch copy of r4_lock_gate.py on
       PYTHONPATH only; run test_amendment_text.py, test_eaf_qc_disclosure.py, test_prelock_disclosure_15_9.py,
       test_prelock_pilot_fits.py, test_sumstats_orient_draft.py, test_lock_gate.py, test_in_job_gate.py → failing ids
       into `$QB/word_15_9b/expected_spec_updates.txt` (each with the string it pins); restore; sha256 after == before;
       `git diff --quiet` on the DRAFT and r4_lock_gate.py.
    3. `$QB/word_15_9b/question.txt` (one line per <question>) and `$QB/word_15_9b/show.md` (each passage, its target
       clause, the old text where replaced and which approval it came from, sha256; the HLA / no_kriging_error /
       denominator / non-data-failure design points in one line each; the expected spec updates; the options in order).
       Append `O\t-\t0`; commit only STATE.md (`docs(ta-r4-W3f): 15.9b wording drafted; Q-159REVWORD pending`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -s data/r4/tmp/w3f/q159/fo/word_15_9b/question.txt && test -s data/r4/tmp/w3f/q159/fo/word_15_9b/word_15_9b.sha256 && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md src/python/ta_r4/r4_lock_gate.py</automated>
  </verify>
  <done>Four decision passages (+ (m)/Pre-Paste strings) drafted from code-read values with sha256; dry-run spec-update set recorded; DRAFT and LOCKED_PATHS untouched.</done>
</task>

<task type="checkpoint:human-action" gate="blocking">
  <name>Task 9 (Range O): STOP — Q-159REVWORD, Carter approves the wording once</name>
  <files>(none written by an executor; the orchestrator writes W3f-carter-15-9-Q-159REVWORD-reply-<date>.txt)</files>
  <what-built>F2-F5 code (Ranges M, N, N2; targeted suites reconciled); the wording package in $QB/word_15_9b/ with sha256 and the dry-run spec-update set.</what-built>
  <action>
    1. Return the checkpoint. The ORCHESTRATOR (not an agent, not auto mode) shows Carter `$QB/word_15_9b/show.md` once
       and asks line 1 = `Question Q-159REVWORD (<date>): ` + question.txt, options in this order, none Recommended:
       1. Hold — do not insert
       2. Approve as written
       3. Reword (give the wording)
       4. Other
    2. Stops under --auto / yolo / --chain: the first option is the non-destructive `Hold`, so an automatic first-option
       pick inserts nothing; the orchestrator must still ask Carter. No executor selects, writes a reply or edits here.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md && test -s data/r4/tmp/w3f/q159/fo/word_15_9b/question.txt</automated>
  </verify>
  <done>The question is presented once; no executor wrote a reply; the DRAFT is unchanged.</done>
  <resume-signal>Orchestrator writes $P/W3f-carter-15-9-Q-159REVWORD-reply-<YYYY-MM-DD>.txt (2 lines) and states its sha256 in the Range P resume message. `Approve as written` → Range P. `Hold` → nothing follows until Carter re-decides. `Reword` / `Other` → a new Range O round with his text (and, if he overturns a design point such as the HLA exemption, a code change before Range P), then this STOP again.</resume-signal>
</task>

<!-- ============================== RANGE P ============================== -->

<task type="auto" tdd="true">
  <name>Task 10 (Range P): gate Q-159REVWORD; DEC; LOCKED_PATHS + DRAFT insert in one commit; test W2; passages check; (m)/Pre-Paste</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVWORD-reply-<date>.txt, .planning/DECISIONS.md, src/python/ta_r4/r4_lock_gate.py, .planning/amendments/osf-amendment-r4-DRAFT.md, tests/ta_r4/test_prelock_disclosure_15_9b.py, tests/ta_r4/test_job_guard_env_lock.py, (declared: the dry-run set only), .planning/STATE.md</files>
  <behavior>
    - Test W2 (`test_draft_15_9b_disclosures_match_code`, quick): each Q-159REVWORD passage appears exactly once (wraps joined) at its anchor / in place of its old string; the old R9 passage and old Q-158KW clause are absent; every manifest path printed equals the code's (verify_inputs.SUMSTATS / CATALOGS suffix, panel manifest glob, job_guard.ENV_LOCK_TSV suffix); the package fields equal job_guard.PACKAGE_FIELDS; `kriging_failed`, `kriging_error`, `no_comparator_panel` equal the code's names (estimands / run_aggregation constants); the reasons are members of estimands.NONE_REASONS and the n_none_* names equal columns row_drop_table writes on the Task 7 fixture; the QTL none_status equals aggregate_qtl_coloc.method_columns on the Task 7 doc; the count in "(N entries" equals len(LOCKED_PATHS); the number of HLA fits printed (if any) equals the inventory count. RED before insertion, GREEN after
    - T-F3f (appended to test_job_guard_env_lock.py): the env lock is in LOCKED_PATHS, and r4_lock_gate refuses a post-lock diff of it in a fixture repo (as test_lock_gate's existing frozen-path fixture does)
  </behavior>
  <action>
    1. Gate: resume-message sha256 == `sha256sum` of the reply, else STOP; fill the Q-159REVWORD slot of gate_159b.sh
       (sha256, date, `$QB/word_15_9b/question.txt`); line 2 must be the Approve label, else STOP with nothing inserted.
       Real gate rc 0 (all QIDs); NCs exit 2. DEC `DEC-<date>-ta-r4-draft-15-9b-wording` quoting the reply by `cat`.
       Commit the reply (staged as written, never edited) + DECISIONS.md + STATE.md.
    2. W2 and T-F3f RED → `$QB/red_10.txt`. One script `$QB/insert_15_9b.py` inserts every passage (unwrapped sha256 ==
       word_15_9b.sha256 before and after; anchors / old strings unique) and adds the env-lock line to LOCKED_PATHS
       (after `f"{PHASE_REL}/manifests/qtl_harmonized_sha256.tsv",`). Failing ids must equal
       expected_spec_updates.txt, else STOP; apply exactly those updates (pinned strings only) → `$QB/ledger_P.tsv`.
       W2, T-F3f, test_amendment_text.py, test_lock_gate.py, test_in_job_gate.py, test_eaf_qc_disclosure.py,
       test_prelock_disclosure_15_9.py, test_prelock_pilot_fits.py, test_sumstats_orient_draft.py green.
    3. `$QB/passages_15_9b_check.py` (from `$Q9/passages_15_9_check.py`): every Q-158DISC passage (R8 / Q7 replacements
       applied), every Q-159WORD passage (R9 replaced by its Q-159REVWORD text), every Q-159REVWORD passage and the
       Q-158KW clause as replaced: present once by sha256; replaced old strings absent. PASS; NC: a DRAFT copy with one
       byte of the F4 passage changed → FAIL (`$QB/nc_10_passages.txt`).
    4. NCs on the DRAFT in place (sha256 restore; `$QB/nc_10.txt`): `no_comparator_panel` renamed → W2 fails;
       `md5` removed from the F3 field list → W2 fails; old R9 restored → W2 fails; "(31 entries" → "(30 entries" → W2
       fails. LOCKED_PATHS line removed (fresh process) → T-F3f and test_draft_extract_names_every_frozen_path stay
       consistent (T-F3f fails; the naming test passes) — recorded.
    5. DRAFT (m) commit list gains the follow-on code commits with short labels (FINAL cross-purity panel refusal and
       input re-hash; env-lock digest and package list; kriging error kept; no shared variants / coloc.abf errors as
       method `none`); Pre-Paste gains RESOLVED rows for W3f159_F1..F5 (commit + plan). One script, old strings unique;
       test_amendment_text.py green with its NC.
    6. QUICK under Slurm (`-t 1:30:00 --mem=32G`, junit `$QB/p_QUICK.xml`); `$QB/check_P.py` (ledgers … N2 P) PASS.
    7. Commit `docs(ta-r4-W3f): DRAFT 15.9b disclosures in Carter's approved wording (Q-159REVWORD); env lock frozen;
       (m)/Pre-Paste` — explicit paths + STATE.md. Append `P\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159/fo/gate_159b.sh && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_prelock_disclosure_15_9b.py tests/ta_r4/test_prelock_disclosure_15_9.py tests/ta_r4/test_amendment_text.py tests/ta_r4/test_job_guard_env_lock.py tests/ta_r4/test_lock_gate.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/passages_15_9b_check.py && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/check_P.py</automated>
  </verify>
  <done>Approved passages inserted byte for byte; env lock frozen in the same commit that names it; W2 green with NCs; every approved passage present once; (m)/Pre-Paste current.</done>
</task>

<!-- ============================== RANGE Q ============================== -->

<task type="auto">
  <name>Task 11 (Range Q): narrow brief-blind Codex review of the follow-on diff; bank; dispositions</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-as-received.md, .planning/amendments/osf-amendment-r4-DRAFT.md (DRAFT-text fixes only, outside approved passages)</files>
  <action>
    1. Prompt `$QB/codex_prompt.md` built by `$QB/build_prompt_15_9b.py` from `$Q9/build_prompt_15_9.py`: `$Q8`'s prefix
       (359 B) and suffix (35 B) asserted byte-equal, around the new extract (`ta_r4.extract_paste_block`), then exactly
       two lines: `Files changed since the previous review: <git diff --name-only 1603b428 HEAD -- src config tests,
       space-separated>` and `Review only the claims affected by the changes since commit 1603b428.` Nothing else (no
       plan, decision text, finding list, reply). Run from the repo root with PATH prefixed by miniconda3/bin:
       `/gpfs_common/share01/clintonlab/ckclinto/tmp/codex-cli-0.166.0/node_modules/.bin/codex exec --skip-git-repo-check
       --sandbox read-only -m gpt-6.1-sol - < $QB/codex_prompt.md > $QB/codex_out.md 2> $QB/codex_err.log; echo $? >
       $QB/codex_rc.txt`. On CLI failure retry once with the model the account cache lists; a second failure = STOP.
    2. Bank as Range I did (`$Q9/bank_15_9.py` pattern): 3-line header (date + HEAD, command, prompt sha256); output
       verbatim with sha256 and byte count == raw stdout; disposition table, one row per finding: verified at HEAD (quote
       + file) → CONFIRMED / PARTLY / REFUTED → "DRAFT fixed" / "rejected with evidence" / "noted" /
       "OPEN for Carter (needs code)" / "OPEN for Carter (approved wording)"; a reconciliation line whose sum == rows.
    3. DRAFT-text fixes only outside every approved passage (passages_15_9b_check.py PASS after); W, W2,
       test_amendment_text green.
    4. Commit `docs(ta-r4-W3f): 15.9b narrow review banked; dispositions` + STATE.md. Append `Q\t<sha>\t0`.
    5. If any row is OPEN for Carter: STOP after the commit and hand back the OPEN rows (finding, evidence, what a fix
       needs). The orchestrator asks Carter; nothing is executor-decided; Ranges J / K wait.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test "$(cat data/r4/tmp/w3f/q159/fo/codex_rc.txt)" = 0 && test -s .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-as-received.md && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/passages_15_9b_check.py && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_prelock_disclosure_15_9b.py tests/ta_r4/test_prelock_disclosure_15_9.py tests/ta_r4/test_amendment_text.py -q -p no:cacheprovider</automated>
  </verify>
  <done>Review banked byte for byte; every finding verified and dispositioned; approved passages untouched; OPEN rows (if any) handed to the orchestrator.</done>
</task>

<!-- ============================== RANGE J (parent, amended) ============================== -->

<task type="auto">
  <name>Task 12 (Range J, parent Task 14 amended): the single 15.9 FULL; per-id reconciliation including this plan's ledgers</name>
  <files>(scratch only: $Q9/full_15_9.xml, $Q9/check_15_9.py, $Q9/reconcile_15_9.txt)</files>
  <action>
    Run the parent's Task 14 with these amendments (everything else as written there):
    1. Precondition: `$Q9/progress_15_9.tsv` has rows L M N N2 O P Q with rc 0 and no Range Q OPEN row left unanswered.
    2. `sbatch -p compute -A clintonlab_cpu -q normal --constraint=cascadelake --mem=160G -t 9:00:00 $Q9/close.sh 15_9`;
       pytest and snakemake inside close.sh from smoke_dev only. Record job id, node, HEAD, elapsed, MaxRSS.
       OUT_OF_MEMORY / TIMEOUT: resubmit once with --mem=192G or the QOS MaxWall (recorded); a second failure = STOP.
    3. `$Q9/ledger_15_9.tsv` is rebuilt from exactly `$Q9/ledger_{B,C,C2,D,E,H,I2}.tsv` and
       `$QB/ledger_{M,N,N2,P}.tsv` (+ `$QB/ledger_Q.tsv` if Range Q wrote one); each listed file must exist (header-only
       allowed); no duplicate id. check_15_9.py (from `$Q8/check_15_8g.py`) against `$Q8/full_15_8g.xml`: removed ==
       ledger renames; added == ledger `new` ids, each passed; declared passed → passed; every other id identical; 0
       failed; totals == base + N_new; arithmetic line → `$Q9/reconcile_15_9.txt` with `CHECK PASS`. Checker NCs as the
       parent's. Any miss = STOP.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/check_15_9.py && grep -q "CHECK PASS" data/r4/tmp/w3f/q159/reconcile_15_9.txt</automated>
  </verify>
  <done>One FULL, reconciled per id against full_15_8g.xml with every ledger of 15.9 and 15.9b.</done>
</task>

<!-- ============================== RANGE K (parent, amended) ============================== -->

<task type="auto">
  <name>Task 13 (Range K, parent Task 15 amended): records — HANDOFF (10 + 5 keys), W4a depends_on, PLAN-INDEX, LOG, STATE, both SUMMARYs</name>
  <files>.planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-prelock-fixups-SUMMARY.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md</files>
  <action>
    Run the parent's Task 15 with these amendments:
    1. `$Q9/handoff_15_9.py` also: creates `W3f159_F1_qtl_below_floor_effective_priors`, `W3f159_F2_cross_purity_final_completeness_and_hashes`,
       `W3f159_F3_env_lock_not_frozen`, `W3f159_F4_kriging_failed_disclosure`, `W3f159_F5_abf_failure_policy` under
       production_blockers (they do not exist today), each `RESOLVED <date> (15.9 I2 / 15.9b, commit <sha>, Carter
       <Q-159REV label or "no decision needed" for F1>)`, with `<key>_PRE_15_9` = the review file's disposition-row text
       for that finding, quoted and labelled "OPEN state as recorded in ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md
       (key never written before)"; any Range Q OPEN items as new `W3f159b_*` keys; `next_step_2026_12_03` and
       `ta_r4_w3f_15_9_progress.minor_noted` superseded (old text under `<key>_PRE_15_9`);
       `ta_r4_w3f_15_9_progress.ranges_done` gains I2 L M N N2 O P Q (shas from progress_15_9.tsv);
       `w4a_checkpoint.read_first` gains the 15.9b review file. Assert: the 10 parent keys + the 5 W3f159 keys
       (15 = 10 + 5) start with RESOLVED and each has `_PRE_15_9`; key count == before + added; every pre-existing string
       value still present.
    2. W4a PLAN frontmatter `depends_on: ["ta-r4-W3f-15-9b-review-followon"]` (15.9b depends on 15.9); one-line diff in
       the LOG.
    3. PLAN-INDEX: 15.9 row → COMPLETE and a 15.9b row (plan, commits, Carter Q-159REV / Q-159REVWORD, review counts,
       FULL arithmetic); LOG entry; STATE ★ RESUME HERE (NEXT = W4a-T3 lock presentation, or OPEN items first; NOT
       PUSHED; locked false; n_regions_min 7; prior block SUPERSEDED); parent SUMMARY as specified there and the 15.9b
       SUMMARY (`## Commits`, `## Declared spec updates`, `## New test ids` from ledgers M N N2 P, `## Deviations`,
       `## Design points confirmed by Q-159REVWORD`, `## OPEN for Carter`, and "no pilot or production fit ran; fit
       numbers reproduce").
    4. PINS green; `git fsck --connectivity-only`; commit `docs(ta-r4-W3f): 15.9 close — 10 pre-lock items and review
       F1-F5 resolved, FULL reconciled, W4a depends_on 15.9b (no push)` — explicit paths. No push.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && head -8 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md | grep -qF 'depends_on: ["ta-r4-W3f-15-9b-review-followon"]' && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import json,yaml;b=json.load(open('.planning/HANDOFF.json'))['w4a_checkpoint']['production_blockers'];K='W3f158g_R1_effective_priors W3f158g_R4_numeric_readers W3f158g_R5_guard_scope W3f158g_R6_fit_inventory W3f158g_R8_denominator_label W3f158g_R9_failure_policy W3f158g_Q7_agree_tolerance W3f158g_Q16_purity_109_scope W3f158g_cs_cross_purity_header W3f158f4_kriging_all_fits_reporting W3f159_F1_qtl_below_floor_effective_priors W3f159_F2_cross_purity_final_completeness_and_hashes W3f159_F3_env_lock_not_frozen W3f159_F4_kriging_failed_disclosure W3f159_F5_abf_failure_policy'.split();assert len(K)==15;assert all(b[k].startswith('RESOLVED') and k+'_PRE_15_9' in b for k in K),[k for k in K if not str(b.get(k,'')).startswith('RESOLVED')];assert all(yaml.safe_load(open(f'config/ta_r4/{f}.yaml'))['locked'] is False for f in ('coloc_priors','decision_rules','simulation'));assert yaml.safe_load(open('config/ta_r4/decision_rules.yaml'))['confirmatory']['n_regions_min']==7" && test -z "$(git status --porcelain -- .planning/HANDOFF.json .planning/STATE.md)"</automated>
  </verify>
  <done>15 keys RESOLVED with shas; W4a depends on 15.9b; resume records point at the W4a-T3 lock presentation; nothing pushed.</done>
</task>

</tasks>

<threat_model>
## Trust Boundaries
| Boundary | Description |
|----------|-------------|
| Carter's replies → code / DRAFT | bind only through sha256-gated reply files; the executor never writes a reply |
| frozen inputs → FINAL tables | a panel / sumstats / catalog changed after fitting must not reach E4 |
| job env → numbers | an env differing from the lock must not run production R |
| internal records → public text | only a brief-blind reviewer reading code catches a mis-specified claim |

## STRIDE Threat Register
| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-r4-159b-01 | Spoofing | Q-159REV / Q-159REVWORD replies | mitigate | gate_159b.sh sha256 pins, whole-line label asserts, staging cmp, NCs exit 2; Hold first at the STOP |
| T-r4-159b-02 | Tampering | panels / sumstats / catalogs read by FINAL cross-purity | mitigate | verify_inputs.verify on the plan's read set before any guard / Rscript / table (T-F2c, T-F2d) |
| T-r4-159b-03 | Tampering | silently missing E4 purity | mitigate | FINAL exit 3 on panel_missing for a fit with sets; D-24 HLA exemption named, not generic (T-F2a, T-F2b) |
| T-r4-159b-04 | Tampering | job env drift | mitigate | libopenblas sha256 + (name, version, build, md5) set vs the frozen env lock (T-F3a..e); lock in LOCKED_PATHS (T-F3f) |
| T-r4-159b-05 | Tampering | run_susie_rss.R fit numbers | mitigate | Task 5 old-vs-new: JSON equal except kriging_error, RDS identical(), default path cmp-identical; R_CODE_REF re-pin with NC |
| T-r4-159b-06 | Repudiation | discarded kriging failures | mitigate | error kept in JSON, column + count line, old-producer fits refused (T-F4a..c) |
| T-r4-159b-07 | Tampering | failure masked as a data outcome | mitigate | only no-shared-variant and coloc.abf errors become `none`; other fallback exits stay hard failures (T-F5h); QTL_legacy byte-identical (T-F5i) |
| T-r4-159b-08 | Tampering | silent test loss | mitigate | per-range check_<range>.py and the parent FULL reconciled per id from all ledgers; checker NCs |
| T-r4-159b-09 | Information disclosure | push / OSF / lock | accept | none in 15.9b |
</threat_model>

<verification>
- gate_159b.sh passes for Q-159REV and Q-159REVWORD (and re-runs gate_159.sh); NCs exit 2.
- New tests RED then GREEN with NCs; declared updates == the ledgers; check_M / check_N2 / check_P PASS.
- Reproduction table all TRUE / NA_EXPECTED; PINS green after the re-pin; no fit ran.
- Wording inserted only after `Approve as written`, sha256-verified; passages_15_9b_check PASS.
- Narrow review banked; FULL reconciled (CHECK PASS); 15 HANDOFF keys RESOLVED; W4a depends on 15.9b; locked false;
  n_regions_min 7; nothing pushed.
</verification>

<success_criteria>
- F2-F5 implemented as Carter decided (Q-159REV), with tests that fail without each change; the three design points
  that go beyond the labels are shown to Carter in the single Q-159REVWORD approval.
- No fit number moves; no pilot or production fit runs; Track B and QTL_legacy unchanged.
- One FULL reconciled per id; one narrow brief-blind review banked.
- W4a-T3 lock presentation is next (or OPEN items for Carter).
</success_criteria>

<output>
After completion (Range K), create `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md`
</output>
