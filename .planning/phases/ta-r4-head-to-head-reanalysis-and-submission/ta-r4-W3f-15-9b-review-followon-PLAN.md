---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.9b
slug: W3f-15-9b-review-followon
type: execute
wave: 15.9
depends_on: ["ta-r4-W3f-15-9-prelock-fixups"]   # its Ranges A..I2 (done); its Ranges J and K run after this plan, amended below
gap_closure: true
files_modified:
  # Range L (Q-159REV and Q-159REVINT replies already committed, 1089f5f5 / 9ca4465d; only gated here)
  - .planning/DECISIONS.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-PLAN.md   # committed in Range L
  # Range M (F3 only)
  - src/python/ta_r4/job_guard.py
  - tests/ta_r4/test_job_guard_env_lock.py                  # NEW
  - tests/ta_r4/test_job_guard_blas.py                      # declared: fake-prefix fixtures + heavy real-env test (blas_violations signature)
  - tests/ta_r4/test_job_guard.py                           # declared: _check fake prefix (dummy library, conda-meta without md5)
  - tests/ta_r4/test_in_job_gate.py                         # conditional: declared only if the run shows it
  # Range M2 (F2 only)
  - src/python/ta_r4/run_aggregation.py
  - tests/ta_r4/test_final_cross_purity_inputs.py           # NEW
  - tests/ta_r4/fixtures/final_inputs.py                    # NEW fixture helper (panels / sumstats / catalogs + checksum manifests)
  - tests/ta_r4/test_run_aggregation.py                     # declared: final_repo calls the helper before write_fixture_lock; _run defaults fake runners in every mode
  - tests/ta_r4/test_confirmatory_completeness.py           # conditional: declared only if the helper + _run defaults do not make it green
  - tests/ta_r4/test_qtl_coverage_at_aggregation.py         # conditional, as above
  - tests/ta_r4/test_expected_fit_inventory.py              # conditional, as above
  - tests/ta_r4/fixtures/make_fixture_repo.py               # conditional: only if bin/r4_fire.sh goes into COPY_FILES instead of the helper
  - tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py   # declared: guarded_repo drops its own panel / JSON rewriting (the helper covers all 8 CROSS_PURITY pairs)
  # Range N (F4)
  - src/legacy/region_analysis/scripts/run_susie_rss.R
  - src/python/ta_r4/estimands.py
  - tests/ta_r4/test_kriging_error_retained.py              # NEW
  - tests/m3/test_source_freeze_pins.py                     # R_CODE_REF re-pin only, own commit
  - tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py  # declared: d3 key set
  # (test_kriging_all_fits_and_aggregation_guard.py again: KRIGING_COLS, declared)
  # Range N2 (F5)
  - src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R
  - src/python/ta_r4/run_qtl_group_r4.py
  - tests/ta_r4/test_abf_failure_none.py                    # NEW (R producer)
  - tests/ta_r4/test_abf_failure_none_consumers.py          # NEW (consumers, denominators, coverage)
  - tests/ta_r4/test_qtl_group_runner.py                    # declared: QTL_A3/A2 abf argv
  - tests/ta_r4/test_none_rows_denominators.py              # declared: row_drops column set
  - tests/ta_r4/test_coloc_none_states.py                   # conditional: declared only if the run shows it
  - tests/ta_r4/test_coloc_effective_priors_and_error_none.py   # conditional, as above
  - tests/ta_r4/test_qtl_priors_every_path.py               # conditional, as above
  - tests/ta_r4/test_simulation_harness.py                  # conditional, as above
  - src/python/aggregate_qtl_coloc.py                       # conditional: only if the Task 7 probe shows a drop
  # Range O: scratch only (DRAFT and r4_lock_gate.py restored by sha256 after the dry run)
  # Range P
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVWORD-reply-<date>.txt   # orchestrator-written; staged, never edited
  - src/python/ta_r4/r4_lock_gate.py                        # LOCKED_PATHS += env lock (same commit as the DRAFT naming it)
  - .planning/amendments/osf-amendment-r4-DRAFT.md
  - tests/ta_r4/test_prelock_disclosure_15_9b.py            # NEW (test W2)
  - tests/ta_r4/test_prelock_disclosure_15_9.py             # declared (R9 regex), only if in the dry-run set
  - tests/ta_r4/test_eaf_qc_disclosure.py                   # declared, only if in the dry-run set
  - tests/ta_r4/test_amendment_text.py                      # declared, only if in the dry-run set
  # Range Q
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-as-received.md   # NEW
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVQ-reply-<date>.txt     # only if Range Q has an OPEN row; orchestrator-written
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
    - "Q-159REV (1089f5f5; sha256 bc28170e…4ec9, 9 lines, 4 labels) and Q-159REVINT (9ca4465d; sha256 55b6adc5…80b5, 7 lines, 3 labels) pass gate_159b.sh (every reply line asserted whole, NCs exit 2) before any edit; DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon records Carter's F2-F5 decisions and the three Q-159REVINT readings as decided"
    - "F2: FINAL run_aggregation exits 3 and writes nothing when any fit's comparison panel is missing (note panel_missing in the cross-purity plan, whatever its n_cs), except the 5 D-24 A3_ukb HLA_6p21 fits, which get note `no_comparator_panel` (Carter Q-159REVINT Q1 'Named exemption'); the refusal is decided from _cross_purity_plan before _Guard; DRAFT and direct _cross_purity calls keep the panel_missing note"
    - "F2: before any guard call, Rscript or table, FINAL re-hashes every LD panel (its arm's manifests/panels_*.tsv), summary-statistics file (manifests/sumstats_r4_sha256.tsv) and variant catalog (manifests/catalogs_sha256.tsv) the plan will read, via ta_r4.verify_inputs.verify; an unlisted, unreadable or changed file → exit 3 naming it; the hashed set equals the set handed to the purity runner"
    - "F3: job_guard --blas-pinned additionally refuses a libopenblas file whose sha256 differs from the `libopenblas_sha256` row of manifests/env_lock_r_coloc_job.tsv and a job env whose conda-meta (name, version, build, md5) set differs from the manifest's `package` rows (channel not compared); a missing/malformed lock is JobGuardError `ENV_LOCK_UNREADABLE` (main → rc 1, no traceback); the existing `{n} corename rows` message text is kept; the real job env still passes"
    - "F3: manifests/env_lock_r_coloc_job.tsv is in r4_lock_gate.LOCKED_PATHS, added in the same Range P commit as the DRAFT text naming it"
    - "F4: under --kriging-outlier-keys true run_susie_rss.R writes d3_ld_quality.kriging_error (null on success, the message on failure); default path byte-identical; fit numbers unchanged; R_CODE_REF re-pinned in its own commit; kriging_all_fits gains kriging_error and `# n_kriging_failed=<k> of <n> fits`; kriging_failed stays outside KRIGING_REFUSED; a kriging_failed fit without the field (old producer) → note no_kriging_error, refused at FINAL"
    - "F5: trait-pair no shared variant (A1_matched, A1_allvars, fallback) and coloc.abf errors → method none, none_reason no_shared_variants / coloc_abf_error, exit 0; QTL fallback: only a coloc.abf error becomes none (opt-in --abf-error-none, QTL_A3/A2; set-size and priors-mismatch checks still apply), a QTL no-shared-variant stays a hard failure (Carter Q-159REVINT Q3 'Data outcomes only'); QTL_legacy byte-identical"
    - "F5: NONE_REASONS gains the two reasons; row_drops gains n_none_* columns; the rows count in n_output / n_method_none and satisfy exact coverage, and are in no rate denominator (Carter Q-159REVINT Q2 'Like R9 rows')"
    - "Wording for F2-F5 is drafted by script, dry-run inserted (DRAFT and LOCKED_PATHS edited in place under an sha256-restoring trap held until the sbatch ends) and shown to Carter ONCE at the blocking STOP Q-159REVWORD (`Hold — do not insert` first; none Recommended)"
    - "After `Approve as written`: passages inserted byte for byte; test W2 green with NCs; passages_15_9b_check.py: every Q-158DISC, Q-159WORD, Q-159REVWORD passage and the Q-158KW clause (replacements applied) present once by sha256"
    - "A narrow brief-blind Codex review is banked; any OPEN-for-Carter row triggers the blocking STOP Q-159REVQ whose sha256-gated reply Range J's precondition reads; no OPEN row → that STOP is recorded as skipped by rule"
    - "Range J: one FULL reconciled against full_15_8g.xml with ledgers B C C2 D E H I2 M M2 N N2 P (Q if any); `git diff --name-only <15.9b start> HEAD` ⊆ this plan's files_modified ∪ ledger test files ∪ declared records; Range K: 15 HANDOFF keys RESOLVED; no push, OSF, lock or production fire; config/ta_r4/*.yaml locked: false; confirmatory.n_regions_min 7"
  artifacts:
    - path: "tests/ta_r4/test_final_cross_purity_inputs.py"
      provides: "F2 refusal + re-hash tests"
    - path: "tests/ta_r4/fixtures/final_inputs.py"
      provides: "FINAL fixture inputs + checksum manifests for every CROSS_PURITY pair"
    - path: "tests/ta_r4/test_job_guard_env_lock.py"
      provides: "F3 tests"
    - path: "tests/ta_r4/test_kriging_error_retained.py"
      provides: "F4 tests"
    - path: "tests/ta_r4/test_abf_failure_none.py"
      provides: "F5 producer tests"
    - path: "tests/ta_r4/test_abf_failure_none_consumers.py"
      provides: "F5 consumer / denominator / coverage tests"
    - path: "tests/ta_r4/test_prelock_disclosure_15_9b.py"
      provides: "test W2"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-as-received.md"
      provides: "banked narrow review + dispositions"
  key_links:
    - from: "src/python/ta_r4/run_aggregation.py run_aggregation (FINAL)"
      to: "ta_r4.verify_inputs.verify"
      via: "_cross_purity_plan → files hashed before _Guard / build_tables"
      pattern: "verify_inputs"
    - from: "src/python/ta_r4/job_guard.py blas_violations"
      to: "manifests/env_lock_r_coloc_job.tsv"
      via: "env_lock reader (libopenblas_sha256 + package rows)"
      pattern: "libopenblas_sha256"
    - from: "src/python/ta_r4/run_qtl_group_r4.py abf_command"
      to: "run_coloc_pair_r4.R --abf-error-none"
      via: "QTL_ARMS[record_priors_and_errors] == 'true'"
      pattern: "--abf-error-none"
---

<objective>
Implement Carter's Q-159REV decisions on the four 15.9 review findings left OPEN (F2 FINAL cross-purity refuses a
missing panel and re-verifies input hashes; F3 env lock frozen, its digest and package list enforced; F4 kriging error
kept and counted; F5 R9 extended to no-shared-variant / coloc.abf-error / failed-QTL-fallback `none` rows) as refined by
Q-159REVINT, get the DRAFT wording approved once (Q-159REVWORD), review the follow-on diff, then hand over to the
parent's Ranges J (single FULL) and K (close), amended below. Code first (TDD, producer before consumer). No push.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<execution_model>
One general-purpose agent per range, strictly in this order. Each range reads <context>, its tasks,
`$Q9/progress_15_9.tsv` and earlier `$QB/` ledgers; it ends by appending `<range>\t<commit sha(s)>\t<rc of its verify>`
to `$Q9/progress_15_9.tsv`, updating STATE.md's 15.9 progress line in its own commit, and handing back (commits, files,
every gate command with its rc, RED/NC records, ledger and redeclared rows, deviations). A failed verify = STOP; the
next range does not start. Nothing else commits while a range runs; no range starts while an earlier range's Slurm job
runs against the tree.

| Range | Tasks | Scope | Suite gate |
|---|---|---|---|
| L | 1 | gates, DECs, inventories, plan commit | gate only |
| M | 2 | F3 job guard | targeted + guard heavy ids (cascadelake) |
| M2 | 3 | F2 FINAL cross-purity + fixture helper | targeted + QUICK + check_M2 |
| N | 4, 5 | F4 producer/consumer; repro; R_CODE_REF | targeted, repro, PINS, QUICK + check_N |
| N2 | 6, 7 | F5 producer/consumers | QUICK, PINS, HEAVY, tests/m3, QTLCOLOC + check_N2 |
| O | 8, 9 | wording draft + dry run; STOP Q-159REVWORD (orchestrator) | dry run |
| P | 10 | reply gate, LOCKED_PATHS + DRAFT insert, W2 | wording tests + QUICK + check_P |
| Q | 11, 11b | narrow review; conditional STOP Q-159REVQ | W, W2, test_amendment_text |
| J (parent, amended) | 12 | FULL + diff-scope check | FULL |
| K (parent, amended) | 13 | records | PINS |
</execution_model>

<question>
Gated replies (orchestrator-written, committed as received; gated in Range L; never written, edited or re-asked by an
executor):
- `W3f-carter-15-9-Q-159REV-reply-2026-12-03.txt` (1089f5f5), 9 lines (1 header + 4 question + 4 reply lines), sha256
  `bc28170e4b1a715314c0be86dfefb6c4beadc5e19c940ed02389c69d92054ec9`. Labels after
  `Carter reply Q<n> (verbatim, selected option): `: Q1 (F2) `Refuse + verify hashes (Recommended)`; Q2 (F3)
  `Freeze + check digest (Recommended)`; Q3 (F4) `Keep error, count it (Recommended)`; Q4 (F5)
  `Extend R9: record 'none' (Recommended)`. `tail -n 1` = the Q4 line.
- `W3f-carter-15-9-Q-159REVINT-reply-2026-12-03.txt` (9ca4465d), 7 lines (1 header + 3 question + 3 reply lines),
  sha256 `55b6adc553b3a6743190f3074c71e1fe6a082f5663921ecbc47674213b6480b5`. Labels: Q1 (F2 HLA)
  `Named exemption (Recommended)`; Q2 (F5 denominators) `Like R9 rows (Recommended)`; Q3 (F5 QTL)
  `Data outcomes only (Recommended)`. `tail -n 1` = the Q3 line.

Q-159REVWORD (Range O, Task 9): line 1 `Question Q-159REVWORD (<YYYY-MM-DD>): ` + `$QB/word_15_9b/question.txt`; options in
this order, none Recommended: `Hold — do not insert` / `Approve as written` / `Reword (give the wording)` / `Other`;
2-line reply file, sha256 stated in the Range P resume message; proceed only on line 2 ==
`Carter reply (verbatim, selected option): Approve as written`.

Q-159REVQ (Range Q, Task 11b; only if the review has an OPEN-for-Carter row): line 1 `Question Q-159REVQ
(<YYYY-MM-DD>): ` + `$QB/revq_question.txt`; options in this order, none Recommended: `Hold — do not proceed to the FULL` /
`Accept as disclosed (no change)` / `Fix (give the instruction)` / `Other`; 2-line reply, sha256 stated in the resume
message; Range J proceeds only on `Accept as disclosed (no change)`; anything else = STOP (a fix starts a new range).
</question>

<context>
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-prelock-fixups-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REV-reply-2026-12-03.txt
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVINT-reply-2026-12-03.txt

**Standing rules (the parent's standing rules apply; additions):**
- `$P` = .planning/phases/ta-r4-head-to-head-reanalysis-and-submission; `$Q9` = data/r4/tmp/w3f/q159; `$QB` =
  data/r4/tmp/w3f/q159/fo; `$Q8` = data/r4/tmp/w3f/q158. data/r4 is a symlink into /rs1: scratch there is not
  committable (git refuses paths beyond a symlink); scratch scripts are recorded by sha256 in the DEC / SUMMARY instead.
  `PY=/rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11`;
  `RS=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript`. pytest / snakemake only from smoke_dev; every pytest
  `python -B -m pytest … -p no:cacheprovider`. node / gsd-tools / codex: PATH prefixed with miniconda3/bin.
- Slurm: `sbatch -p compute -A clintonlab_cpu -q normal -t <T> [--constraint=cascadelake --mem=<M>]`, ALWAYS `-t`.
- TDD: each new assertion RED first (`$QB/red_<task>.txt`), then GREEN, with a negative control seen to fail
  (`$QB/nc_<task>.txt`). Pin behaviour (import, return value, exit code, bytes), never grep of source. In-place NCs:
  copy to `$QB/nc_bak/`, sha256 before, restore, sha256 equal after. Python NCs in a fresh `python -B` or by compile().
- Ledger per range `$QB/ledger_<range>.tsv` (`kind\tjunit_id\treason`; kind new / declared / rename). A declared
  update only for a pre-existing test whose expectation encodes behaviour changed on purpose (reason names F2-F5).
  **Re-declaration rule:** an id already in an earlier ledger (`$Q9/ledger_{B,C,C2,D,E,H,I2}.tsv` or an earlier `$QB`
  ledger) keeps its first kind (a `new` id must still pass), is NOT re-entered, and is listed in
  `$QB/redeclared_<range>.tsv` (`junit_id\tfirst_ledger\tfirst_kind\treason`) and in the SUMMARY. Known carriers:
  new — test_kriging_all_fits_and_aggregation_guard (14 ids), test_susie_ladder_none_and_kriging_keys (23),
  test_job_guard_blas (2), test_expected_fit_inventory (14), test_coloc_effective_priors_and_error_none (19),
  test_prelock_disclosure_15_9 (1); declared — test_run_aggregation (3), test_confirmatory_completeness (2),
  test_job_guard_blas, test_none_rows_denominators, test_qtl_coverage_at_aggregation (Range L measures the exact ids).
  Any other failure = STOP. Suite results read from junit XML (tests > 0, failures + errors == 0). Per-range
  `$QB/check_<range>.py` from `$Q9/check_I2.py` (base `$Q8/full_15_8g.xml`; ledgers B C C2 D E H I2 + this plan's so far;
  duplicate-id assertion kept, satisfied by the re-declaration rule).
- Commits: explicit paths only (never `git add .` / `-A`, never `.planning/config.json`); `git fsck --connectivity-only`
  before each; on "invalid object" / "Error building trees" follow memory reference_gpfs_git_object_store_loss (restore
  lost objects from the origin mirror, re-add the same paths), never `git reset`; unrecovered = STOP. Never push.
- Cite code by quote + unique context, never by line number alone.
- Forbidden: production fire, any real-trait or pilot fit (manifests/prelock_pilot_fits.tsv unchanged, no new file under
  data/r4/results), OSF, push, lock, edits to config/ta_r4/*.yaml (locked: false; confirmatory.n_regions_min 7), writing
  or editing a reply file, re-asking an answered question.
- Keep edits simple; rationale in commit messages, not in code or DRAFT prose.

**Facts measured at HEAD (1089f5f5 / 9ca4465d, 2026-12-03; Range L re-measures into `$QB/citations_15_9b.tsv`).**
- F2, run_aggregation.py `_cross_purity`: `if not rds.exists() or not panel.exists():` → note `"fit_rds_missing" if not
  rds.exists() else "panel_missing"`, `continue` (no final branch); `_fit_input_problems` compares real paths, no hashes.
  `verify_inputs.verify(files, manifests, repo)` (key = normalized repo-relative path; `path` or `rel_path` + `sha256`);
  `verify_inputs.SUMSTATS`, `.CATALOGS`; `paths.panel_manifest_path(arm, ancestry)`. All 8 production
  `*.r4_eafqc.tsv.bgz` are rows of sumstats_r4_sha256.tsv; catalogs_sha256.tsv: 31 r4 + 12 legacy rows.
- F2 panel coverage: inventory 820 fits (145 × 5 EUR + 5 HLA + 30 × 3 AFR), every one a CROSS_PURITY fit; every fit has
  its own panel; exactly 5 lack a comparison panel: A3_ukb × HLA_6p21 vs A3_1kg (D-24; expected_fits `HLA`).
- F2 fixtures: test_run_aggregation `build_tree` writes fits for every EUR production arm and no panels; `final_repo`
  then writes empty RDS files and `write_fixture_lock`; so every FINAL fixture would exit 3 under F2 —
  test_run_aggregation `test_final_label_with_fixture_lock_and_signoff`, test_confirmatory_completeness (final_repo
  users), test_qtl_coverage_at_aggregation, test_expected_fit_inventory (final_repo users),
  test_kriging_all_fits_and_aggregation_guard (`final_repo` users and `guarded_repo`, whose panels cover 2 of the 8
  CROSS_PURITY pairs). test_reporting_widened calls `_cross_purity(tmp_path, fits, runner)` (default final) and expects
  `panel_missing`; tests in test_cs_cross_purity_resolution / test_sumstats_orient_consumers / test_expected_fit_inventory
  call `_cross_purity(..., final=True)` directly. Keeping `_cross_purity`'s note behaviour and deciding the refusal in
  run_aggregation from the plan leaves those direct callers unchanged.
- F3, job_guard.py: `ENV_LOCK_TSV`; `expected_corename` opens it with bare `open(path)` (missing → uncaught
  FileNotFoundError) and raises "must have exactly one non-empty corename row, found {len(values)} corename rows"
  (test_job_guard_blas `test_tg2…` matches `f"{len(rows)} corename rows"`: keep that text). `blas_violations(facts, pin,
  corename)` has no digest or package check. tests/ta_r4/test_job_guard.py `_check(…, blas_pinned=True)` builds a fake
  prefix (`blas_prefix(prefix, pin)`: dummy library, conda-meta without md5). Manifest: 226 lines = 1 comment + 1 header
  + 222 `package` (value = md5) + 1 `libopenblas_sha256` (libopenblasp-r0.3.34.so, f1424288…572b) + 1 `corename`
  (SkylakeX). Real job env (`/rs1/…/smk_job_envs/ta_r4/516ec2091adc39b232503aaa1cee4352_`): 222 conda-meta records,
  (name, version, build, md5) set equal to the 222 package rows; library sha256 equal. Channel strings differ in form
  (manifest `…/linux-64` for noarch packages) → channel not compared. LOCKED_PATHS has 30 entries, not the env lock;
  test_amendment_text `test_draft_extract_names_every_frozen_path` requires the DRAFT to name every entry.
- F4, run_susie_rss.R D3: `krig <- tryCatch(susieR::kriging_rss(z = subset$z, R = R, n = mean_n), error =
  function(e) NULL)`; under `if (kriging_outlier_keys)` null krig → `d3$outlier_keys <- NA`, `d3$n_tested <-
  NA_integer_`. estimands `KRIGING_REFUSED = ("no_outlier_keys", "outlier_keys_count_mismatch")`. R_CODE_REF = "54fc98c".
  DECISIONS.md has five run_susie_rss unfreeze DECs (11-03, 11-04, 11-17, 11-20, 12-01; 12-01 calls itself "fourth"):
  the new DEC carries no ordinal.
- F5, run_coloc_pair_r4.R: `run_abf` begins `if (!length(keys)) fail("NO_SHARED_VARIANTS", …)` then an uncaught
  `coloc.abf(...)`; `a1_allvars` has `fail("NO_SHARED_VARIANTS", "no matched variants for …")`; `coloc_pair_core` (also
  sourced by simulate_coloc_r4.R) calls `a1_matched` for A1_matched and the zero-CS fallback; `qtl_abf_main` calls
  `qtl_bridge` (`if (b$status != "ok") fail("BRIDGE", …)`, below 50 bridged rows → not ok) then `run_abf`, so a QTL
  fallback with no shared variant cannot reach run_abf's no-key branch. run_qtl_group_r4.run_row: `if fp.returncode !=
  0:` → `FALLBACK FAILED` → `return None`; then `FALLBACK SET MISMATCH` and `FALLBACK PRIORS MISMATCH` checks.
  `abf_command` adds `--variant-list` only for allele-join arms (QTL_A3 / QTL_A2). `NONE_REASONS = ("coloc_susie_empty",
  "coloc_susie_no_finite_h4", "fit_early_exit", "coloc_susie_error")`; aggregate_qtl_coloc.method_columns none_status =
  doc `status`.
- DRAFT: Q-158KW clause in (k) "(the version is pinned there, with its exact package list)"; Q-158DISC passage 4 in (e)
  "After the lock, the per-fit `kriging_rss` result is also reported for every production fit (…) … to change a fit.";
  Q-159WORD R9 passage in (k) (`$Q9/word_15_9/R9.txt`); executor text: (e) "Fits that exited early, or have no credible
  set, are listed with that note."; (m) "Frozen at the lock commit …" list; Pre-Paste "(30 entries; …)".
- HANDOFF: the 10 parent keys are OPEN; no `W3f159_*` key exists in HANDOFF.json or STATE.md. `$Q9/close.sh` does not
  exist (`$Q8/close.sh` does).

**Design (planner; executors follow it; Range L's DEC records it, the Q-159REVINT points as decided by Carter).**
- F2 (Q-159REV Q1; Q-159REVINT Q1). `_cross_purity_plan(repo, fits)` returns per (fit arm, panel arm, fit) a note row
  or a scoring job (rds, panel, fit_panel, catalog, fit_sumstats, allow_absent). Notes: early exit; `fit_rds_missing`;
  `no_comparator_panel` for fits keyed (expected_fits.HLA arm, expected_fits.HLA region) whose comparison panel is
  absent; `panel_missing` otherwise. `_cross_purity(repo, fits, runner, final, guard)` executes the plan (notes as
  today). run_aggregation FINAL, after the coverage / gap / kriging checks and before `_Guard` / `build_tables`: builds the
  plan; any `panel_missing` row (whatever n_cs) → exit 3 naming fit and panel, nothing written; then `verify_inputs.verify`
  per manifest group on the deduplicated repo-relative paths of the scoring jobs (panels against their arm's panel
  manifest, sumstats against SUMSTATS, catalogs against CATALOGS) → `InputIntegrityError` exit 3, nothing written. DRAFT
  runs neither. Fit RDS / JSON are not hashed (no frozen manifest; Q1 names panels, sumstats, catalogs).
  `verify_inputs.verify` is called only for a non-empty group (it raises on no files / no manifests), so an empty
  plan verifies nothing.
  Test fixtures: `tests/ta_r4/fixtures/final_inputs.py` `write_final_inputs(repo)`, called inside `final_repo` after
  the RDS files are written and BEFORE `write_fixture_lock`, does, for every fit JSON of the fixture tree:
  (a) `d.update(variant_catalog_path=str(repo / paths.catalog_path(ARMS[fit_arm]["route"], region)),
  ld_file_declared=str(repo / paths.panel_path(fit_arm, region)))` (as guarded_repo does today), so
  `_fit_input_problems` finds no mismatch; writes non-empty bytes for the fit panel, the CROSS_PURITY
  comparison panel (HLA comparator excepted), the fit sumstats (`paths.sumstats_path`) and the region catalog — ONE
  RULE for all three manifests: each DISTINCT path is written once, with bytes derived from the path itself (the r4
  EUR arms share one catalog per region `data/r4/ld/variants_r4/<region>.tsv`; A2_identity's comparison panel is
  A3_1kg's own panel), and each manifest has one row per distinct path, so `verify_inputs.recorded` never sees
  conflicting sha256 records or a re-hash mismatch; writes
  the checksum manifests at their locked paths (`paths.panel_manifest_path(arm, "EUR")`, `verify_inputs.SUMSTATS`,
  `verify_inputs.CATALOGS`, in the columns verify_inputs reads; the sumstats manifest has one row per DISTINCT
  `paths.sumstats_path(trait, "EUR", fit_arm)` — with EAFQC_ARM_REFERENCE None the EUR arms share a path — so
  verify_inputs never sees conflicting rows); (b) copies `bin/r4_fire.sh` from REPO_ROOT (`_Guard`
  → `job_env` reads its `R4_CONDA_PREFIX=` line; it is not in make_fixture_repo.COPY_FILES); (c) `git add` the
  manifests and `bin/r4_fire.sh` and commits, so every locked path is tracked before the lock commit (else the lock
  gate makes output_status DRAFT and FINAL tests get rc 2). `_run` in test_run_aggregation defaults, in every mode
  (FINAL and DRAFT), to a fake `guard_runner` (`(cmd, *, cwd, env) -> 0`) and a fake `purity_runner` (`(repo, rds, panel, allow_absent,
  *, rscript, **kw) ->` empty table, as `_recorders` in test_kriging_all_fits_and_aggregation_guard) unless the test
  passes its own: with (a) every fixture fit is scored, and a DRAFT run on final_repo would otherwise reach the real
  `_rscript_purity` on empty RDS files. `guarded_repo` (declared): drops its own panel / JSON rewriting (the helper
  covers it; its empty-byte panels would fail the re-hash); its COPY_FILES monkeypatch for bin/r4_fire.sh may be kept
  or dropped (the helper's copy is byte-identical).
- F3 (Q-159REV Q2). `job_guard.env_lock(repo)` reads ENV_LOCK_TSV into {corename, libopenblas (name, version, sha256),
  packages}; missing / unreadable / not exactly one libopenblas_sha256 row / zero package rows / a duplicate package
  name → `JobGuardError("ENV_LOCK_UNREADABLE: …")`; the corename count check keeps its current message text.
  `expected_corename` delegates. `blas_violations(facts, pin, lock)` adds: lock libopenblas name ==
  `libopenblasp-r{pin}.so` and version == pin; sha256 of the pinned library == lock row; conda-meta (name, version, build,
  md5) set == lock package set (missing / extra / changed names, first 10 each). `PACKAGE_FIELDS = ("name", "version",
  "build", "md5")`. Record: blas `sha256`, `n_packages`. `env_lock(repo)` is read only inside `check`'s
  `if blas_pinned:` branch (an unflagged guard reads no lock and no BLAS:
  test_unflagged_guard_records_not_checked_and_reads_no_blas). LOCKED_PATHS change only in Range P.
- F4 (Q-159REV Q3). run_susie_rss.R D-28 lift (DEC without ordinal). Under `--kriging-outlier-keys true` only:
  `error = function(e) { krig_err <<- conditionMessage(e); NULL }`; `d3$kriging_error` always written: null on success,
  the message on a kriging_rss error, `"kriging_rss returned no conditional_dist"` when krig lacks usable
  conditional_dist. estimands fit_frame `kriging_error`, `has_kriging_error`; KRIGING_COLS gains `kriging_error` (before
  `note`); kriging_failed without the field → note `no_kriging_error` ∈ KRIGING_REFUSED; `kriging_failed` not refused.
  run_aggregation writes `# n_kriging_failed=<k> of <n> fits` after kriging_all_fits' TABLE_NOTES line.
- F5 (Q-159REV Q4; Q-159REVINT Q2, Q3). run_abf returns a none result instead of failing (`no_shared_variants` when no
  key; `coloc_abf_error` + `error_message` when coloc.abf errors; keys NULL, pp NA, priors NULL); a1_allvars likewise
  for no matched variant (counts kept); coloc_pair_core maps it to method `none` (fallback_reason kept); effective priors
  NA. Simulation inherits via coloc_pair_core. qtl_abf mode: strict `--abf-error-none true|false` (default false: today's
  failure re-signalled, `stop(cond)`, NO_SHARED_VARIANTS text unchanged); true: a coloc.abf error → none output (method
  none, none_reason coloc_abf_error, error_message, n_snps, provenance as the fallback doc); a no-shared-variant result in
  qtl_abf mode always fails (unreachable after qtl_bridge; never a `none`). run_qtl_group_r4: `abf_command` appends
  `--abf-error-none true` when `record_priors_and_errors == "true"`; run_row on a fallback output with method none and
  none_reason coloc_abf_error: the FALLBACK SET MISMATCH (n_snps vs n_snps_overlap) and FALLBACK PRIORS MISMATCH checks
  still apply; then doc method none, status `coloc_abf_error`, fallback_reason / fallback_argv / fallback kept, effective
  priors null, pp null. Any other fallback outcome (non-zero exit, a none with another reason) → hard failure (`return
  None`). QTL_legacy byte-identical. NONE_REASONS += `no_shared_variants`, `coloc_abf_error`; counted like R9 rows
  (drop-table + exact coverage, no rate denominator).
- Wording placement: F2 new sentence after the (e) anchor "Fits that exited early, or have no credible set, are listed
  with that note."; F3 replacement of the Q-158KW clause + (m) frozen-list entry + Pre-Paste "(30 entries" → "(31
  entries" (from len(LOCKED_PATHS)); F4 new sentence after the end of Q-158DISC passage 4; F5 replacement of the whole R9
  passage (+ a (d) clause only if the dry run shows (d)'s `none` list incomplete). Names printed as the code spells them.
</context>

<tasks>

<!-- ============================== RANGE L ============================== -->

<task type="auto">
  <name>Task 1 (Range L): preconditions; gate_159b.sh (Q-159REV, Q-159REVINT); DECs; citations; inventories; plan commit</name>
  <files>.planning/DECISIONS.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-PLAN.md</files>
  <action>
    1. `mkdir -p $QB`; `git rev-parse HEAD > $QB/start_15_9b.txt`. Assert (miss = STOP): no ta-r4 job in `squeue -u $USER`;
       `git status --porcelain -- src config tests .planning/amendments` empty; last `$Q9/progress_15_9.tsv` row `I2`;
       coloc_priors / decision_rules / simulation yaml `locked: false`; decision_rules confirmatory.n_regions_min 7.
    2. `$QB/gate_159b.sh` from `$Q9/gate_159.sh` (staging copy + cmp, sha256 pin, CR check, line count, each reply line
       present once and asserted whole with `grep -qxF`, `tail -n 1`; hooks GATE_NC_MUTATE / GATE_NC_LABEL /
       GATE_NC_SHA / GATE_NC_QUESTION). QIDs: Q-159REV (9 lines, K=4) and Q-159REVINT (7 lines, K=3) per <question>; empty
       Q-159REVWORD and Q-159REVQ slots (exit 2 until filled). Runs `bash $Q9/gate_159.sh` first (rc 0). Real gate rc 0;
       NCs MUTATE, LABEL, SHA each exit 2 for each of the two QIDs → `$QB/gate_15_9b.txt` (6 NC rcs + real rc).
    3. DECISIONS.md (copy to `$QB/DECISIONS.pre_15_9b.md`; old bytes a prefix, `cmp -n`):
       - `DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon`: quotes both replies by `cat` (cmp-equal); Q-159REV Q1→F2,
         Q2→F3, Q3→F4, Q4→F5; Q-159REVINT Q1 (HLA `no_comparator_panel`), Q2 (like R9 rows: drop table + coverage, no rate
         denominator), Q3 (QTL: coloc.abf error only; no-shared-variant and other exits stay hard failures) recorded as
         Carter's decisions; planner choices in one line each: every non-HLA panel_missing refused at FINAL (literal
         Q1); `no_kriging_error` refusal; simulation inherits F5 via coloc_pair_core; LOCKED_PATHS change lands with the
         DRAFT text (Range P). D-15: run_qtl_coloc.R untouched; qtl_abf change opt-in; QTL_legacy byte-identical.
         Records the sha256 of `$QB/gate_159b.sh` (scratch is not committable).
       - `DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze`: D-28 lifted again (no ordinal; list the five earlier
         unfreeze DEC ids), decided by Q-159REV Q3 (quote the line); scope = `d3$kriging_error` under
         `--kriging-outlier-keys true`; R_CODE_REF re-pinned in its own commit; not authorized: decision_rules.yaml,
         production fit, OSF, push.
    4. `$QB/citations_15_9b.tsv` (`item quote file head_line matches note`): every quoted string of <context> facts by
       `grep -nF` at HEAD; absent or not unique = STOP.
    5. Inventories (read-only):
       - `$QB/panel_coverage_15_9b.tsv`: per CROSS_PURITY pair and inventory fit, own and comparison panel in their
         manifests. Assert exactly 5 fits lack a comparison panel, all (A3_ukb, *, EUR, HLA_6p21), and none lacks its own
         panel. Anything else: STOP for Carter (Q-159REVINT Q1's premise fails).
       - `$QB/final_inputs_15_9b.tsv`: files FINAL will hash (kind, path, manifest, sha256, size), counts by kind, total
         bytes; every path in its manifest (else STOP).
       - `$QB/env_lock_measure_15_9b.txt`: real job env conda-meta set vs the 222 package rows (equal) and library sha256 vs
         the lock row (equal); a difference = STOP.
       - `$QB/fixture_sites_15_9b.tsv`: every FINAL aggregation fixture (final_repo / guarded_repo users, by junit id) and
         every guard fixture (test_job_guard `_check`, test_job_guard_blas `_run` / `_manifest_repo` / heavy ids), each
         with the range that must declare or redeclare it.
       - `$QB/ledger_ids_15_9b.tsv`: every junit id in `$Q9/ledger_{B,C,C2,D,E,H,I2}.tsv` with kind, for the
         re-declaration rule.
       - `$QB/none_sites_15_9b.tsv`: `grep -rn "NO_SHARED_VARIANTS\|run_abf\|coloc.abf\|NONE_REASONS\|none_reason\|FALLBACK\|n_none_\|abf_command" src tests`
         + simulate_coloc_r4.R / estimands simulation-rate handling of `none`; each "change (F5)" / "declared" /
         "unaffected" with a reason.
       - `$QB/draft_sites_15_9b.tsv`: DRAFT sentences matching `method \`none\`|kriging|package list|Frozen at the lock
         commit|LOCKED_PATHS|cross-evaluated purity|panel`, each tagged with its approving QID or "executor text".
    6. Commit `docs(ta-r4-W3f): 15.9b plan; decisions (Q-159REV, Q-159REVINT) recorded; D-28 lift for kriging error
       retention` — DECISIONS.md, this PLAN file, STATE.md ("15.9b Range L done"), explicit paths. Append `L\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159/fo/gate_159b.sh Q-159REV Q-159REVINT && grep -q "DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze" .planning/DECISIONS.md && grep -q "DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon" .planning/DECISIONS.md && for f in panel_coverage_15_9b.tsv final_inputs_15_9b.tsv env_lock_measure_15_9b.txt fixture_sites_15_9b.tsv ledger_ids_15_9b.tsv none_sites_15_9b.tsv draft_sites_15_9b.tsv citations_15_9b.tsv; do test -s data/r4/tmp/w3f/q159/fo/$f || exit 1; done && test -z "$(git status --porcelain -- .planning/DECISIONS.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-PLAN.md)"</automated>
  </verify>
  <done>Both replies gated; DECs and the plan committed; citations and inventories written; the HLA premise measured; no code edited.</done>
</task>

<!-- ============================== RANGE M (F3) ============================== -->

<task type="auto" tdd="true">
  <name>Task 2 (Range M): job guard enforces the env lock's libopenblas sha256 and package list; named refusal on a missing lock (F3)</name>
  <files>src/python/ta_r4/job_guard.py, tests/ta_r4/test_job_guard_env_lock.py, tests/ta_r4/test_job_guard_blas.py (declared), tests/ta_r4/test_job_guard.py (declared)</files>
  <read_first>job_guard.py (`expected_corename`, `blas_facts`, `blas_violations`, `check`, `main`); test_job_guard.py `_check`, `blas_prefix`; test_job_guard_blas.py `_run`, `_manifest_repo`, `test_tg2…`, heavy ids; $QB/fixture_sites_15_9b.tsv, $QB/env_lock_measure_15_9b.txt</read_first>
  <behavior>
    - Lock routing (all T-F3 ids): `job_guard.main` fixes repo = Path(__file__).parents[3] and `_check` / the blas `_run` pass REPO_ROOT, so tests supply the tmp-repo lock by monkeypatching `job_guard.ENV_LOCK_TSV` (or the `env_lock` reader) to the tmp path; T-F3c also clears every `OPENBLAS_*` variable (monkeypatch.delenv) because `main` passes os.environ to `kernel_env_violations`
    - T-F3a: fake CONDA_PREFIX whose pinned library bytes differ from the tmp-repo lock's libopenblas_sha256 → JobGuardError naming expected and observed sha256; equal → passes
    - T-F3b (parametrized): one package record missing / extra / other version / other build / other md5 → JobGuardError naming that package; identical set passes; a channel-only difference passes
    - T-F3c: lock missing / no libopenblas_sha256 row / duplicate package name → JobGuardError starting `ENV_LOCK_UNREADABLE`; two corename rows → the existing `2 corename rows` message. Via `main([...check...])` with r4_lock_gate.check_lock_gate, the CPU check and merged_config_from_files / config_digest stubbed to pass, a missing lock returns 1 and stderr contains `JobGuardError: ENV_LOCK_UNREADABLE` (no traceback)
    - T-F3d: the record's blas block has sha256 == the lock row and n_packages == the lock's package count
    - T-F3e (r4_heavy, cascadelake): the real job env passes with the real lock; a tmp-repo lock with one md5 changed refuses it
  </behavior>
  <action>
    1. Write test_job_guard_env_lock.py → `$QB/red_2.txt` (each id fails for the stated reason).
    2. job_guard.py per <context> F3 design; module docstring states in one sentence what --blas-pinned enforces.
    3. Declared fixture updates (ledger_M or redeclared_M per the rule; reason F3): test_job_guard.py `blas_prefix` /
       `_check` and test_job_guard_blas.py fake-prefix helpers write a tmp-repo lock describing their fixture prefix
       (library sha256, conda-meta records with md5); test_real_job_env_passes_and_named_env_is_refused calls
       `blas_violations` with the lock (signature change). No original expectation is weakened (each still asserts its
       original violation message); test_tg2's `corename rows` match unchanged.
    4. NCs (`$QB/nc_2.txt`, compile() in a fresh `python -B`): sha256 comparison removed → T-F3a fails; md5 dropped from
       the tuple → T-F3b[md5] fails; ENV_LOCK_UNREADABLE wrapping removed → T-F3c fails (traceback, not the message);
       env_lock read moved above `if blas_pinned:` → test_unflagged_guard_records_not_checked_and_reads_no_blas fails.
    5. Run test_job_guard_env_lock.py, test_job_guard_blas.py, test_job_guard.py, test_in_job_gate.py (quick ids), and
       the heavy ids (T-F3e, test_real_job_env_passes_and_named_env_is_refused, test_env_lock_manifest_matches_the_job_env,
       test_in_job_gate heavy ids) in one sbatch `--constraint=cascadelake -t 1:00:00 --mem=16G`, junit
       `$QB/m_guard_heavy.xml`; QUICK (`pytest tests/ta_r4 -m 'not r4_heavy'`) in a second sbatch (`-t 1:30:00
       --mem=32G`), junit `$QB/m_QUICK.xml`. `$QB/check_M.py` over both XMLs (ledgers … M) PASS; NC: a copy of
       m_QUICK.xml with one passed id marked failed → non-zero.
    6. Commit `feat(ta-r4-W3f): job guard checks the env lock's libopenblas sha256 and package list; named refusal on a
       missing lock (15.9b F3)` — explicit paths + STATE.md. Append `M\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_job_guard_env_lock.py tests/ta_r4/test_job_guard_blas.py tests/ta_r4/test_job_guard.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/check_M.py</automated>
  </verify>
  <done>The guard refuses a changed library or package set and a missing lock by name; the real env passes; NCs fail.</done>
</task>

<!-- ============================== RANGE M2 (F2) ============================== -->

<task type="auto" tdd="true">
  <name>Task 3 (Range M2): FINAL refuses any non-HLA missing comparison panel and re-hashes panels, sumstats and catalogs first; FINAL fixtures get real inputs and manifests (F2)</name>
  <files>src/python/ta_r4/run_aggregation.py, tests/ta_r4/test_final_cross_purity_inputs.py, tests/ta_r4/fixtures/final_inputs.py, tests/ta_r4/test_run_aggregation.py, tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py (+ conditional: test_confirmatory_completeness.py, test_qtl_coverage_at_aggregation.py, test_expected_fit_inventory.py, fixtures/make_fixture_repo.py)</files>
  <read_first>run_aggregation.py `_cross_purity`, `_Guard`, `run_aggregation`; verify_inputs.py; test_run_aggregation `build_tree`, `final_repo`, `_run`; test_kriging_all_fits_and_aggregation_guard `guarded_repo`; make_fixture_repo `write_fixture_lock`; test_reporting_widened `_cross_purity` call; $QB/fixture_sites_15_9b.tsv</read_first>
  <behavior>
    - T-F2a: FINAL fixture with one non-HLA comparison panel deleted → exit 3, stderr names fit and panel, output dir empty — for a fit with n_cs ≥ 1 and for one with n_cs == 0; DRAFT → exit 0, note panel_missing
    - T-F2b: FINAL with the A3_ukb HLA_6p21 comparison panel absent and the fit having a set → exit 0, note `no_comparator_panel`; an A3_1kg fit at a region whose A3_ukb panel is absent → exit 3
    - T-F2c (parametrized panel / fit panel / sumstats / catalog): one byte changed after its manifest row → FINAL exit 3 naming the path with expected and observed sha256, nothing written, recording purity and guard runners never called; a file absent from its manifest → exit 3 `not in manifest`
    - T-F2d: clean FINAL fixture: the set verified (wrapping verifier) == the set of panel / fit_panel / sumstats / catalog paths handed to the purity runner; DRAFT verifies nothing
    - T-F2e: `_cross_purity(tmp, fits, runner)` (default final) still returns note panel_missing for a missing panel (direct callers unchanged)
    - T-F2f: empty plan (no fits, as in test_cs_cross_purity_resolution's stubbed run): verify_inputs.verify is never called and the run reaches build_tables (that test's exit 3 naming "bmi.EUR.BMI_5q13_3" unchanged)
  </behavior>
  <action>
    1. `tests/ta_r4/fixtures/final_inputs.py` per <context>: (a) JSON paths + panels / sumstats / catalogs + manifests,
       (b) bin/r4_fire.sh, (c) git add + commit before `write_fixture_lock`. Declared fixture updates (ledger_M2 /
       redeclared_M2, reason F2): `final_repo` calls it; `guarded_repo` drops its own panel / JSON rewriting; `_run`
       defaults every mode to fake guard / purity runners unless passed. The ONE declared expectation change, applied
       before step 2: test_kriging_all_fits_and_aggregation_guard.py::test_te5_final_guards_each_fit_arm_before_its_first_rscript
       (it pins GUARDED / CUR0 only; with the helper every fixture fit is scored on the old code). New expectations,
       all derived from the fixture, none hard-coded: scored arms = the CROSS_PURITY fit arms (in CROSS_PURITY order)
       that have a non-HLA-comparator fit; len(rs) = their fits over CUR0–CUR2 + NC_ABO minus early exits and the
       HLA-exempt fits; `want` keyed on those arms; head[2] == "# guard=passed " + ",".join(those arms); the
       guard-before-first-Rscript assertion kept. te5 is a parent-ledger `new` id → listed in redeclared_M2 (reason F2),
       not in ledger_M2. (On today's build_tree, fits exist for A2_identity and A3_1kg on all four regions, plus one
       A3_ukb HLA_6p21 fit that is exempt, so the derived header is `A2_identity,A3_1kg` and len(rs) is 2 × 15 = 30.
       If the executor finds more arms with fits, the derivation follows the fixture.)
    2. On the UNCHANGED run_aggregation.py, with the helper, the `_run` defaults and the te5 update in place, run every
       pre-existing id that uses final_repo, guarded_repo or `_run` → `$QB/m2_pre.xml`: all pass (the old code reads
       the JSON paths (a), resolves the job env from (b), sees the locked paths tracked (c), and scores through the fake
       runners). For every id other than te5, a failure = fix the helper, never the test. Then the new tests → `$QB/red_3.txt` (new ids fail for the stated reason).
    3. run_aggregation.py per <context> F2 design (`_cross_purity_plan`; `_cross_purity` executes it; FINAL panel refusal
       from the plan before `_Guard`, `CrossPurityPanelMissing`; `_verify_final_inputs` via verify_inputs.verify, only for non-empty
       groups; both exit 3). Docstring exit list gains one clause each.
    4. NCs (`$QB/nc_3.txt`): refusal disabled → T-F2a fails; exemption keyed on region only → T-F2b fails; verification
       skipped → T-F2c fails; verifier fed a hand-built list → T-F2d fails; refusal moved into `_cross_purity` → T-F2e fails;
       verify called on an empty group → T-F2f fails.
    5. QUICK + PINS under Slurm (`-t 1:30:00 --mem=32G`, junit `$QB/m2_QUICK.xml`, `$QB/m2_PINS.xml`); test_reporting_widened,
       test_cs_cross_purity_resolution, test_sumstats_orient_consumers green unchanged. `$QB/check_M2.py` (ledgers … M M2)
       PASS; NC: a copy of m2_QUICK.xml with one passed id marked failed → non-zero.
    6. Commit `feat(ta-r4-W3f): FINAL cross-purity refuses a missing comparison panel (HLA D-24 named) and re-verifies
       panel, sumstats and catalog checksums (15.9b F2)` + STATE.md. Append `M2\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_final_cross_purity_inputs.py tests/ta_r4/test_run_aggregation.py tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py tests/ta_r4/test_confirmatory_completeness.py tests/ta_r4/test_qtl_coverage_at_aggregation.py tests/ta_r4/test_expected_fit_inventory.py tests/ta_r4/test_reporting_widened.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/check_M2.py</automated>
  </verify>
  <done>FINAL refuses every non-HLA missing comparison panel and any changed or unlisted input; FINAL fixtures carry real inputs and manifests; QUICK reconciles.</done>
</task>

<!-- ============================== RANGE N (F4) ============================== -->

<task type="auto" tdd="true">
  <name>Task 4 (Range N): run_susie_rss.R keeps the kriging error; kriging_all_fits shows and counts failures (F4)</name>
  <files>src/legacy/region_analysis/scripts/run_susie_rss.R, src/python/ta_r4/estimands.py, src/python/ta_r4/run_aggregation.py, tests/ta_r4/test_kriging_error_retained.py, tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py (declared), tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py (declared)</files>
  <read_first>run_susie_rss.R D3 block (`krig <- tryCatch(` … `if (kriging_outlier_keys) {`); estimands fit_frame / KRIGING_COLS / KRIGING_REFUSED / kriging_all_fits; run_aggregation TABLE_NOTES loop; test_susie_ladder_none_and_kriging_keys.py Rscript -e override wrapper</read_first>
  <behavior>
    - T-F4a: kriging_rss overridden to stop("boom-<random>") under the flag → exit 0, outlier_keys null, n_tested null, kriging_error == the message; a result without conditional_dist → "kriging_rss returned no conditional_dist"; success → kriging_error present and null; flag absent → no kriging_error key
    - T-F4b: kriging_all_fits on [ok, kriging_failed with error, kriging_failed without the field, early exit] → kriging_error '' / message / '' / ''; notes '' / kriging_failed / no_kriging_error / <status>; `# n_kriging_failed=1 of 4 fits`
    - T-F4c: FINAL (Range M2 fixtures) with one kriging_failed fit carrying kriging_error → exit 0, its row shows the message; lacking the field → exit 3, nothing written
  </behavior>
  <action>
    1. Tests first → `$QB/red_4.txt`. 2. Implement per <context> F4. Declared (ledger_N / redeclared_N, reason F4):
       KRIGING_COLS / header pins in test_kriging_all_fits_and_aggregation_guard.py; d3 key-set pin in
       test_susie_ladder_none_and_kriging_keys.py. Also redeclared_N (reason F4, parent-ledger `new` id from ledger_E):
       `test_kriging_all_fits_and_aggregation_guard.py::test_te3_kriging_failed_is_a_note_not_an_error` — its fixtures
       (`_set_d3(...)` for the kriging_failed fit) add `kriging_error="<msg>"`; its original note `kriging_failed`
       expectation and the FINAL `_run(repo, out) == 0` assertion stay unchanged.
    3. NCs (`$QB/nc_4.txt`; R perturbed copy in $QB, Python fresh process): handler returning NULL without capture →
       T-F4a fails; no_kriging_error not refused → T-F4c fails; count over all non-'' notes → T-F4b fails.
    4. Run the new file + the two declared files, test_no_silent_identity.py, test_cap_after_panel.py,
       test_unique_allele_key_guard.py (R ids in one sbatch, `-t 1:00:00 --mem=16G`).
    5. Commit `feat(ta-r4-W3f): kriging_rss error kept in the fit JSON; kriging failures shown and counted (15.9b F4)` +
       STATE.md. PINS is RED from this commit until Task 5's re-pin (R_CODE_REF): run PINS once now and record its junit
       (expected exactly the R_CODE_REF ids failing) in `$QB/pins_red_N.xml` for the hand-back.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_kriging_error_retained.py tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py -q -p no:cacheprovider -m "not r4_heavy"</automated>
  </verify>
  <done>Kriging errors kept (producer), shown and counted (consumer); FINAL proceeds on kriging_failed; PINS red recorded.</done>
</task>

<task type="auto">
  <name>Task 5 (Range N): reproduction check old vs new run_susie_rss.R (fixtures only); R_CODE_REF re-pin; QUICK + check_N</name>
  <files>tests/m3/test_source_freeze_pins.py, .planning/STATE.md</files>
  <action>
    1. Old tree: `git archive $(cat $QB/start_15_9b.txt) src/legacy/region_analysis/scripts <dirs it sources> | tar -x -C
       $QB/old_tree`. `$QB/repro_15_9b.sh` from `$Q9/repro_15_9.sh` (same cases from `$Q9/repro_inputs.tsv` + the T-F4a
       error / no-conditional_dist cases; one sbatch, cascadelake, `-t 2:00:00 --mem=32G`). Flags as production: parsed JSON
       identical after removing d3_ld_quality$kriging_error from the new; RDS `identical()`; flags absent: JSON and RDS
       `cmp`-identical. The 13 allele-less Track B cases keep their Range B NA_EXPECTED disposition. `$QB/repro_15_9b.tsv`
       rows == cases (> 0), every other field TRUE, else STOP. NC: 1e-12 added to one PIP → rds_identical FALSE.
    2. manifests/prelock_pilot_fits.tsv unchanged; data/r4/results listing equal before / after.
    3. Re-pin R_CODE_REF → the Task 4 commit; `#:` comment "Re-pinned by ta-r4-W3f 15.9b (<sha>,
       DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze)". PINS green; NC: old value → PINS red (restore; sha256 equal).
    4. QUICK + PINS under Slurm (`-t 1:30:00 --mem=32G`, junit `$QB/n_QUICK.xml`, `$QB/n_PINS.xml`); `$QB/check_N.py`
       (ledgers … M M2 N) PASS.
    5. Commit `test(ta-r4-W3f): re-pin R_CODE_REF to <sha> (15.9b D-28 lift)` — that file + STATE.md. Append
       `N\t<shas>\t0`. Hand-back names the PINS-red window (Task 4 sha → Task 5 sha) and `$QB/pins_red_N.xml`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/m3/test_source_freeze_pins.py -q -p no:cacheprovider && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import csv;r=list(csv.DictReader(open('data/r4/tmp/w3f/q159/fo/repro_15_9b.tsv'),delimiter='\t'));assert r and all(v in ('TRUE','NA_EXPECTED') for x in r for k,v in x.items() if k!='case'),r" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/check_N.py && git diff --quiet $(cat data/r4/tmp/w3f/q159/fo/start_15_9b.txt) HEAD -- .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/prelock_pilot_fits.tsv</automated>
  </verify>
  <done>Fit numbers identical old vs new (only kriging_error added under the flag); R_CODE_REF re-pinned in its own commit; QUICK reconciles.</done>
</task>

<!-- ============================== RANGE N2 (F5) ============================== -->

<task type="auto" tdd="true">
  <name>Task 6 (Range N2): run_coloc_pair_r4.R records no shared variants and coloc.abf errors as method none (F5 producer)</name>
  <files>src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R, tests/ta_r4/test_abf_failure_none.py</files>
  <read_first>run_coloc_pair_r4.R `run_abf`, `effective_priors`, `a1_matched`, `coloc_pair_core`, `qtl_abf_main`, main's `a1_allvars`; test_coloc_pair_r4.py `_TRACE`; $QB/none_sites_15_9b.tsv</read_first>
  <behavior>
    - T-F5a: A1_matched with disjoint keys → exit 0, method none, none_reason no_shared_variants, n_snps 0, variant_set_sha256 null, effective priors / priors_adjusted null
    - T-F5b: susie mode, zero-CS side, no shared key → method none, no_shared_variants, fallback_reason recorded
    - T-F5c: A1_allvars with no matched variant → method none, no_shared_variants, matching counts written
    - T-F5d: coloc::coloc.abf overridden to stop("abf-<random>") → A1_matched, fallback and A1_allvars each method none, coloc_abf_error, error_message == the message, exit 0
    - T-F5e: qtl_abf with `--abf-error-none true` and coloc.abf stopping → exit 0, method none, coloc_abf_error, n_snps == the bridged count; without the flag → non-zero exit, no output; `--abf-error-none yes` → stops with a message; qtl_abf whose bridge fails → non-zero exit with or without the flag (never `none`)
    - T-F5f: simulate_coloc_r4.R fixture output bytes unchanged when coloc.abf does not error
  </behavior>
  <action>
    1. Tests first → `$QB/red_6.txt`. 2. Implement per <context> F5 (R side only).
    3. NCs (`$QB/nc_6.txt`, perturbed copies in $QB): no-key failure restored → T-F5a fails; tryCatch removed → T-F5d
       fails; flag ignored (always none) → T-F5e's no-flag case fails.
    4. Run the new file + test_coloc_pair_r4.py, test_coloc_none_states.py, test_fallback_labelled.py,
       test_coloc_effective_priors_and_error_none.py, test_a1_allvars_secondary.py, test_simulation_harness.py (R ids in
       one sbatch, `-t 1:00:00 --mem=16G`). Declared / redeclared → `$QB/ledger_N2.tsv`, `$QB/redeclared_N2.tsv`.
    5. Commit `feat(ta-r4-W3f): no shared variants and coloc.abf errors recorded as method none (QTL fallback: coloc.abf
       error, opt-in) (15.9b F5)` + STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_abf_failure_none.py tests/ta_r4/test_coloc_none_states.py -q -p no:cacheprovider</automated>
  </verify>
  <done>ABF data outcomes become recorded none rows with named reasons; QTL no-shared-variant stays a hard failure; NCs fail.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 7 (Range N2): QTL runner, none reasons, drop-table counts and exact coverage accept the new rows; QTL_legacy byte-identical (F5 consumers)</name>
  <files>src/python/ta_r4/run_qtl_group_r4.py, src/python/ta_r4/estimands.py, tests/ta_r4/test_abf_failure_none_consumers.py, tests/ta_r4/test_qtl_group_runner.py (declared), tests/ta_r4/test_none_rows_denominators.py (declared), (src/python/aggregate_qtl_coloc.py only if step 1 shows it must change)</files>
  <read_first>run_qtl_group_r4.py QTL_ARMS / abf_command / run_row; estimands NONE_REASONS / row_drop_table / _reconcile / region_stat / negative_control_rates / simulation-rate none branch; coloc_coverage.py; run_aggregation `_qtl_coverage`; test_qtl_priors_every_path.py legacy byte-identity pattern</read_first>
  <behavior>
    - T-F5g: abf_command passes `--abf-error-none true` for QTL_A3 / QTL_A2 only; QTL_legacy argv == the start commit's (compile() of `git show <start>:…/run_qtl_group_r4.py`)
    - T-F5h: run_row with an injected fallback writing the T-F5e none output (exit 0) → method none, status coloc_abf_error, fallback_reason / fallback kept, effective priors null, pp null; method_columns → none_status coloc_abf_error; the same output with n_snps ≠ n_snps_overlap → FALLBACK SET MISMATCH, None; with other requested priors → FALLBACK PRIORS MISMATCH, None; a none output with another reason or a non-zero exit → None
    - T-F5i: QTL_legacy run_row outputs byte-identical to the start commit's on the injected cases (success, no-CS fallback, below floor, fallback failure)
    - T-F5j: NONE_REASONS contains the reasons the producer emits (read from T-F5a / T-F5d outputs); row_drop_table on a fixture with one no_shared_variants A1 row and one coloc_abf_error fallback row → n_none_no_shared_variants 1, n_none_coloc_abf_error 1, both in n_output and n_method_none, _reconcile passes; e1 / negative_control_rates exclude them from every rate denominator
    - T-F5k: FINAL fixture (Range M2 helper) whose rows include a no-shared-variant A1 none output and a coloc_abf_error QTL fallback none doc → coloc_coverage missing 0, _qtl_coverage [], exit 0
  </behavior>
  <action>
    1. Probe (no edit): a coloc_abf_error fallback doc through aggregate_qtl_coloc and `_qtl_coverage` →
       `$QB/qtl_none_probe.txt`. Tests first → `$QB/red_7.txt`.
    2. Implement per <context> F5 (Python side); sync every "change (F5)" site of none_sites_15_9b.tsv. Declared /
       redeclared → ledger_N2 / redeclared_N2.
    3. NCs (`$QB/nc_7.txt`, compile() fresh process): none fallback treated as FALLBACK FAILED → T-F5h fails; set-size
       check skipped for none → T-F5h mismatch case fails; flag added for QTL_legacy → T-F5g / T-F5i fail;
       coloc_abf_error dropped from NONE_REASONS → T-F5j fails.
    4. Isolation: `git diff --quiet $(cat $QB/start_15_9b.txt) HEAD -- src/snakemake/scripts/run_qtl_coloc.R
       src/snakemake/rules` and no Track B script sources run_coloc_pair_r4.R (grep recorded).
    5. One sbatch (cascadelake, `-t 4:00:00 --mem=128G`, `$QB/targeted_N2.sh`): QUICK, PINS, HEAVY (`-m r4_heavy`), full
       tests/m3, tests/phase2/test_run_qtl_coloc.py; junit `$QB/targeted_N2_<suite>.xml`. `$QB/check_N2.py` (ledgers … N
       N2) CHECK PASS; NC as Task 3.
    6. Commit `feat(ta-r4-W3f): QTL coloc.abf-error fallback rows, none reasons and drop-table counts (15.9b F5)` +
       STATE.md. Append `N2\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_abf_failure_none_consumers.py tests/ta_r4/test_qtl_group_runner.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/check_N2.py</automated>
  </verify>
  <done>New none rows reach every consumer, count in the drop table and exact coverage, no rate denominator; QTL_legacy and Track B unchanged.</done>
</task>

<!-- ============================== RANGE O ============================== -->

<task type="auto">
  <name>Task 8 (Range O): draft the F2-F5 wording package; in-place dry run under a restoring trap; Q-159REVWORD question</name>
  <files>(scratch only: $QB/word_15_9b/*, $QB/word_15_9b.py, $QB/dry_15_9b.sh)</files>
  <action>
    1. `$QB/word_15_9b.py` writes `<id>.txt` with `<id>.anchor` or `<id>.old`, and `word_15_9b.sha256`. Names read from
       code (verify_inputs / paths / job_guard.ENV_LOCK_TSV and PACKAGE_FIELDS / estimands / run_aggregation /
       NONE_REASONS / len(LOCKED_PATHS) + 1 (computed from the unedited list; step 2's dry run asserts len(LOCKED_PATHS) equals it after the in-place edit) / expected_fits HLA count). Plain, no rationale; test_amendment_text
       forbidden words absent:
       - F2 (after the (e) anchor): final aggregation writes no table if any fit's comparison panel is missing (the five
         exploratory UK Biobank HLA fits, which have no admissible comparison panel, are listed with note
         `no_comparator_panel`), and first re-checks the sha256 of every LD panel, summary-statistics file and variant
         catalog that cross-panel purity reads against `manifests/panels_*.tsv`, `manifests/sumstats_r4_sha256.tsv` and
         `manifests/catalogs_sha256.tsv`, stopping on any difference.
       - F3 (replaces the Q-158KW clause): version and exact package list pinned there and recorded in the environment lock
         `manifests/env_lock_r_coloc_job.tsv`; the job refuses a library whose sha256, or an environment whose package
         records (name, version, build, md5), differ from that lock. + (m) frozen list entry + Pre-Paste 30 → 31 entries.
       - F4 (after Q-158DISC passage 4): a fit for which `kriging_rss` fails is listed with note `kriging_failed`, no
         counts and its error message (`kriging_error`); the number of such fits is reported and the analysis continues.
       - F5 (replaces the R9 passage): R9 extended — a pair whose traits share no variant for A1 or `fallback_abf`, and a
         `coloc.abf` error, are method `none` rows with reasons `no_shared_variants` / `coloc_abf_error` (error message
         kept); a QTL_A3 or QTL_A2 fallback whose `coloc.abf` call errors appears in `qtl_rows` with none_status
         `coloc_abf_error`; these rows count as outputs for exact coverage and in `row_drops` by reason (n_none_* as
         written by the code) and are in no rate denominator; any other failure stops the job.
    2. `$QB/dry_15_9b.sh`: sha256 of the DRAFT and src/python/ta_r4/r4_lock_gate.py before; `trap` restoring both from
       `$QB/nc_bak/` and asserting sha256 equal on EXIT/ERR; edit both IN PLACE (passages; env-lock line in LOCKED_PATHS —
       a PYTHONPATH copy would be shadowed by conftest's sys.path insert); submit one sbatch (`-t 1:00:00 --mem=16G`,
       cascadelake) running test_amendment_text.py, test_eaf_qc_disclosure.py, test_prelock_disclosure_15_9.py,
       test_prelock_pilot_fits.py, test_sumstats_orient_draft.py, test_lock_gate.py and test_in_job_gate.py (incl. its
       r4_heavy ids) with `--wait`, holding the trap until the job ends; failing ids → `expected_spec_updates.txt` (each with
       the string it pins); restore; sha256 equal; `git diff --quiet` on both files. Nothing else may run against the
       tree while the trap is held.
    3. `question.txt` (one line) and `show.md`: each passage, target clause, old text where replaced and its approving
       QID, sha256; one line each: HLA named exemption and the literal non-HLA refusal (Q-159REVINT Q1), "like R9 rows"
       (Q2), coloc.abf-error-only QTL fallback (Q3), F3 package comparison excludes the channel field,
       `no_kriging_error` refusal; expected spec updates; options in order. Append `O\t-\t0`; commit only STATE.md
       (`docs(ta-r4-W3f): 15.9b wording drafted; Q-159REVWORD pending`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -s data/r4/tmp/w3f/q159/fo/word_15_9b/question.txt && test -s data/r4/tmp/w3f/q159/fo/word_15_9b/word_15_9b.sha256 && test -s data/r4/tmp/w3f/q159/fo/word_15_9b/expected_spec_updates.txt && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md src/python/ta_r4/r4_lock_gate.py</automated>
  </verify>
  <done>Passages drafted from code-read values with sha256; dry-run spec-update set recorded; DRAFT and LOCKED_PATHS restored byte-identical.</done>
</task>

<task type="checkpoint:human-action" gate="blocking">
  <name>Task 9 (Range O): STOP — Q-159REVWORD, Carter approves the wording once</name>
  <files>(none written by an executor; the orchestrator writes W3f-carter-15-9-Q-159REVWORD-reply-<date>.txt)</files>
  <what-built>F2-F5 code (Ranges M, M2, N, N2; reconciled); the wording package in $QB/word_15_9b/ with sha256 and the dry-run spec-update set.</what-built>
  <action>
    1. Return the checkpoint. The ORCHESTRATOR (never an agent, never auto mode) shows Carter `$QB/word_15_9b/show.md`
       once and asks line 1 = `Question Q-159REVWORD (<date>): ` + question.txt, options in order, none Recommended:
       1. Hold — do not insert  2. Approve as written  3. Reword (give the wording)  4. Other
    2. Stops under --auto / yolo / --chain: the first option is the non-destructive Hold, so an automatic first-option
       pick inserts nothing; the orchestrator must still ask Carter. No executor selects, writes a reply or edits here.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md && test -s data/r4/tmp/w3f/q159/fo/word_15_9b/question.txt</automated>
  </verify>
  <done>The question is presented once; no executor wrote a reply; the DRAFT is unchanged.</done>
  <resume-signal>Orchestrator writes $P/W3f-carter-15-9-Q-159REVWORD-reply-<YYYY-MM-DD>.txt (2 lines) and states its sha256 in the Range P resume message. Approve → Range P. Hold → nothing follows. Reword / Other → a new Range O round, then this STOP again.</resume-signal>
</task>

<!-- ============================== RANGE P ============================== -->

<task type="auto" tdd="true">
  <name>Task 10 (Range P): gate Q-159REVWORD; DEC; LOCKED_PATHS + DRAFT insert in one commit; test W2; passages check; (m)/Pre-Paste</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVWORD-reply-<date>.txt, .planning/DECISIONS.md, src/python/ta_r4/r4_lock_gate.py, .planning/amendments/osf-amendment-r4-DRAFT.md, tests/ta_r4/test_prelock_disclosure_15_9b.py, tests/ta_r4/test_job_guard_env_lock.py, (declared: the dry-run set only), .planning/STATE.md</files>
  <behavior>
    - Test W2 (quick): each Q-159REVWORD passage once (wraps joined) at its anchor / in place of its old string; the old R9 passage and the old Q-158KW clause absent; printed manifest paths == the code's (verify_inputs.SUMSTATS / CATALOGS suffixes, panel manifest glob, job_guard.ENV_LOCK_TSV suffix); package fields == job_guard.PACKAGE_FIELDS; `kriging_failed`, `kriging_error`, `no_comparator_panel` == code names; reasons ∈ NONE_REASONS and n_none_* names == columns row_drop_table writes on the Task 7 fixture; QTL none_status == method_columns on the Task 7 doc; "(N entries" == len(LOCKED_PATHS); the HLA count printed == expected_fits' HLA fit count. RED before insertion, GREEN after
    - T-F3f (appended to test_job_guard_env_lock.py): the env lock is in LOCKED_PATHS and r4_lock_gate refuses a post-lock diff of it in a fixture repo (test_lock_gate's frozen-path fixture pattern)
  </behavior>
  <action>
    1. Gate: resume-message sha256 == `sha256sum` of the reply, else STOP; fill gate_159b.sh's Q-159REVWORD slot (sha256,
       date, question.txt); line 2 must be the Approve label, else STOP with nothing inserted. Real gate rc 0 (all QIDs);
       NCs MUTATE, LABEL, SHA and GATE_NC_QUESTION each exit 2 → `$QB/gate_15_9b_P.txt`. DEC
       `DEC-<date>-ta-r4-draft-15-9b-wording` quoting the reply by `cat`. Commit the reply (as written) + DECISIONS.md +
       STATE.md.
    2. W2 and T-F3f RED → `$QB/red_10.txt`. `$QB/insert_15_9b.py` inserts every passage (unwrapped sha256 ==
       word_15_9b.sha256 before and after; anchors / old strings unique) and adds the env-lock line to LOCKED_PATHS after
       `f"{PHASE_REL}/manifests/qtl_harmonized_sha256.tsv",`. Failing ids must equal expected_spec_updates.txt, else STOP;
       apply exactly those updates (ledger_P / redeclared_P). W2, T-F3f, test_amendment_text.py, test_lock_gate.py,
       test_eaf_qc_disclosure.py, test_prelock_disclosure_15_9.py, test_prelock_pilot_fits.py,
       test_sumstats_orient_draft.py green; test_in_job_gate.py (incl. heavy ids) in one sbatch, green.
    3. `$QB/passages_15_9b_check.py` (from `$Q9/passages_15_9_check.py`): every Q-158DISC passage (R8 / Q7 replacements
       applied), Q-159WORD passage (R9 replaced), Q-159REVWORD passage and the Q-158KW clause as replaced, present once by
       sha256; replaced old strings absent. PASS; NC: DRAFT copy with one byte of the F4 passage changed → FAIL.
    4. NCs on the DRAFT in place (sha256 restore; `$QB/nc_10.txt`): `no_comparator_panel` renamed → W2 fails; `md5`
       removed from F3's field list → W2 fails; old R9 restored → W2 fails; "(31 entries" → "(30 entries" → W2 fails;
       LOCKED_PATHS line removed (fresh process) → T-F3f fails.
    5. DRAFT (m) commit list gains the 15.9b code commits with short labels; Pre-Paste gains RESOLVED rows for
       W3f159_F1..F5 (commit + plan). One script, old strings unique; test_amendment_text green with its NC.
    6. QUICK under Slurm (`-t 1:30:00 --mem=32G`, junit `$QB/p_QUICK.xml`); `$QB/check_P.py` (ledgers … N2 P) PASS.
    7. Commit `docs(ta-r4-W3f): DRAFT 15.9b disclosures in Carter's approved wording (Q-159REVWORD); env lock frozen;
       (m)/Pre-Paste` — explicit paths + STATE.md. Append `P\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159/fo/gate_159b.sh Q-159REV Q-159REVINT Q-159REVWORD && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_prelock_disclosure_15_9b.py tests/ta_r4/test_prelock_disclosure_15_9.py tests/ta_r4/test_amendment_text.py tests/ta_r4/test_job_guard_env_lock.py tests/ta_r4/test_lock_gate.py -q -p no:cacheprovider -m "not r4_heavy" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/passages_15_9b_check.py && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/check_P.py</automated>
  </verify>
  <done>Approved passages inserted byte for byte; env lock frozen in the commit that names it; W2 green with NCs; every approved passage present once.</done>
</task>

<!-- ============================== RANGE Q ============================== -->

<task type="auto">
  <name>Task 11 (Range Q): narrow brief-blind Codex review of the follow-on diff; bank; dispositions</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-as-received.md, .planning/amendments/osf-amendment-r4-DRAFT.md (DRAFT-text fixes outside approved passages only)</files>
  <action>
    1. `$QB/build_prompt_15_9b.py` from `$Q9/build_prompt_15_9.py`: `$Q8` prefix (359 B) and suffix (35 B) asserted
       byte-equal around the new extract (`ta_r4.extract_paste_block`), then exactly two lines: `Files changed since the
       previous review: <git diff --name-only 1603b428 HEAD -- src config tests, space-separated>` and `Review only the
       claims affected by the changes since commit 1603b428.` Nothing else. From the repo root, PATH prefixed with
       miniconda3/bin: `/gpfs_common/share01/clintonlab/ckclinto/tmp/codex-cli-0.166.0/node_modules/.bin/codex exec
       --skip-git-repo-check --sandbox read-only -m gpt-6.1-sol - < $QB/codex_prompt.md > $QB/codex_out.md 2>
       $QB/codex_err.log; echo $? > $QB/codex_rc.txt`. Retry once on CLI failure with the model the account cache lists;
       a second failure = STOP.
    2. Bank (`$Q9/bank_15_9.py` pattern): 3-line header; output verbatim with sha256 and byte count == raw stdout;
       disposition table, one row per finding (verified at HEAD by quote → CONFIRMED / PARTLY / REFUTED → DRAFT fixed /
       rejected with evidence / noted / OPEN for Carter (needs code) / OPEN for Carter (approved wording)); a
       reconciliation line whose sum == rows.
    3. DRAFT-text fixes only outside approved passages; passages_15_9b_check PASS after; W, W2, test_amendment_text green.
    4. Write `$QB/open_rows_15_9b.tsv` (header + one row per OPEN finding; header-only if none). If rows > 0, also
       `$QB/revq_question.txt` (one line: each OPEN finding with its evidence and what a fix needs).
    5. Commit `docs(ta-r4-W3f): 15.9b narrow review banked; dispositions` + STATE.md. Append `Q\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test "$(cat data/r4/tmp/w3f/q159/fo/codex_rc.txt)" = 0 && test -s .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-REVIEW-as-received.md && test -s data/r4/tmp/w3f/q159/fo/open_rows_15_9b.tsv && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/fo/passages_15_9b_check.py && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_prelock_disclosure_15_9b.py tests/ta_r4/test_prelock_disclosure_15_9.py tests/ta_r4/test_amendment_text.py -q -p no:cacheprovider</automated>
  </verify>
  <done>Review banked byte for byte; every finding dispositioned; OPEN rows written for Task 11b.</done>
</task>

<task type="checkpoint:human-action" gate="blocking">
  <name>Task 11b (Range Q): conditional STOP — Q-159REVQ on OPEN review rows</name>
  <files>(none written by an executor; the orchestrator writes W3f-carter-15-9-Q-159REVQ-reply-<date>.txt only if asked)</files>
  <what-built>The banked narrow review and `$QB/open_rows_15_9b.tsv`.</what-built>
  <action>
    Rule: if `$QB/open_rows_15_9b.tsv` has only its header, the ORCHESTRATOR (not an executor) appends `Q11b\tskipped:no_open_rows\t0`
    to `$Q9/progress_15_9.tsv` before it launches Range J, and Range J proceeds; nothing is asked. Otherwise the
    ORCHESTRATOR (never an agent, never auto mode) shows Carter the OPEN rows and asks line 1 = `Question Q-159REVQ
    (<date>): ` + `$QB/revq_question.txt`, options in order, none Recommended: 1. Hold — do not proceed to the FULL
    2. Accept as disclosed (no change) 3. Fix (give the instruction) 4. Other. An automatic first-option pick is Hold.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -s data/r4/tmp/w3f/q159/fo/open_rows_15_9b.tsv</automated>
  </verify>
  <done>Either recorded as skipped (no OPEN row) or the question is presented once and no executor wrote a reply.</done>
  <resume-signal>Orchestrator writes $P/W3f-carter-15-9-Q-159REVQ-reply-<YYYY-MM-DD>.txt (2 lines) and states its sha256 in the Range J resume message; Range J fills gate_159b.sh's Q-159REVQ slot and proceeds only on `Accept as disclosed (no change)`. Hold → nothing follows. Fix / Other → a new range planned for the fix, then review again.</resume-signal>
</task>

<!-- ============================== RANGE J (parent, amended) ============================== -->

<task type="auto">
  <name>Task 12 (Range J, parent Task 14 amended): precondition gate; diff-scope check; the single 15.9 FULL; per-id reconciliation</name>
  <files>(scratch only: $Q9/close.sh, $Q9/full_15_9.xml, $Q9/check_15_9.py, $Q9/reconcile_15_9.txt, $QB/diff_scope_15_9b.txt)</files>
  <action>
    Run the parent's Task 14 with these amendments:
    1. Precondition: progress rows L M M2 N N2 O P Q with rc 0; Task 11b either `skipped:no_open_rows` (row written by the
       orchestrator; open_rows header only) or a Q-159REVQ reply that gate_159b.sh passes with line 2 `Carter reply (verbatim, selected option): Accept
       as disclosed (no change)` (slot filled with the resume-message sha256; NCs exit 2). Else STOP.
    2. Diff scope: `git diff --name-only $(cat $QB/start_15_9b.txt) HEAD` ⊆ (this plan's files_modified with `<date>`
       matched as a glob) ∪ (test files named in ledger_{M,M2,N,N2,P,Q} and redeclared_*). Write the comparison to
       `$QB/diff_scope_15_9b.txt` (last line `SCOPE OK` only when the set difference is empty); any path outside = STOP (Track B / unrelated byte identity). Also assert
       `git diff --quiet <start> HEAD -- src/snakemake/scripts/run_qtl_coloc.R src/snakemake/rules`.
    3. `$Q9/close.sh`: copy `$Q8/close.sh` per the parent standing rule, junit path `$Q9/full_${tag}.xml`
       (→ `$Q9/full_15_9.xml`), PY = smoke_dev. `sbatch -p compute -A clintonlab_cpu -q normal --constraint=cascadelake
       --mem=160G -t 9:00:00 $Q9/close.sh 15_9`. Record job id, node, HEAD, elapsed, MaxRSS. OOM / TIMEOUT: resubmit
       once with --mem=192G or the QOS MaxWall; a second failure = STOP. Nothing commits while it runs.
    4. `$Q9/ledger_15_9.tsv` from exactly `$Q9/ledger_{B,C,C2,D,E,H,I2}.tsv` + `$QB/ledger_{M,M2,N,N2,P}.tsv`
       (+ `$QB/ledger_Q.tsv` if written); each must exist (header-only allowed); no duplicate id (redeclared ids are not in
       these files). check_15_9.py (from `$Q8/check_15_8g.py`) vs `$Q8/full_15_8g.xml`: removed == ledger renames; added
       == ledger `new`, each passed; declared and redeclared ids passed; every other id identical; 0 failed; totals == base
       + N_new; arithmetic line with `CHECK PASS` → `$Q9/reconcile_15_9.txt`. Checker NCs as the parent's.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && grep -q "SCOPE OK" data/r4/tmp/w3f/q159/fo/diff_scope_15_9b.txt && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/check_15_9.py && grep -q "CHECK PASS" data/r4/tmp/w3f/q159/reconcile_15_9.txt</automated>
  </verify>
  <done>Preconditions gated; the diff stays within declared files; one FULL reconciled per id with every ledger of 15.9 and 15.9b.</done>
</task>

<!-- ============================== RANGE K (parent, amended) ============================== -->

<task type="auto">
  <name>Task 13 (Range K, parent Task 15 amended): records — HANDOFF (10 + 5 keys), W4a depends_on, PLAN-INDEX, LOG, STATE, both SUMMARYs</name>
  <files>.planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-prelock-fixups-SUMMARY.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md</files>
  <action>
    Run the parent's Task 15 with these amendments:
    1. `$Q9/handoff_15_9.py` also creates `W3f159_F1_qtl_below_floor_effective_priors`,
       `W3f159_F2_cross_purity_final_completeness_and_hashes`, `W3f159_F3_env_lock_not_frozen`,
       `W3f159_F4_kriging_failed_disclosure`, `W3f159_F5_abf_failure_policy` under production_blockers (absent today),
       each `RESOLVED <date> (15.9 I2 / 15.9b, commit <sha>, Carter <Q-159REV label (+ Q-159REVINT label for F2/F5)> or
       "no decision needed" for F1)`, with `<key>_PRE_15_9` = that finding's disposition-row text quoted from the 15.9
       review file and labelled "OPEN state as recorded there (key never written before)"; Range Q OPEN items (if any) as
       `W3f159b_*` keys with Carter's Q-159REVQ label; `next_step_2026_12_03` and `ta_r4_w3f_15_9_progress.minor_noted`
       superseded (old text under `<key>_PRE_15_9`); `ranges_done` gains I2 L M M2 N N2 O P Q; `w4a_checkpoint.read_first`
       gains the 15.9b review file. Assert 15 = 10 + 5 keys RESOLVED with `_PRE_15_9`; key count == before + added; every
       pre-existing string value still present.
    2. W4a PLAN frontmatter `depends_on: ["ta-r4-W3f-15-9b-review-followon"]`; one-line diff in the LOG.
    3. PLAN-INDEX 15.9 row COMPLETE + a 15.9b row (plan, commits, Q-159REV / Q-159REVINT / Q-159REVWORD (/ Q-159REVQ),
       review counts, FULL arithmetic); LOG entry; STATE ★ RESUME HERE (NEXT = W4a-T3 lock presentation, or OPEN items;
       NOT PUSHED; locked false; n_regions_min 7; prior block SUPERSEDED); parent SUMMARY as specified there; 15.9b SUMMARY
       (`## Commits`, `## Declared spec updates`, `## Re-declared ids` (from redeclared_*), `## New test ids`, `## PINS red
       window` (Range N), `## Diff scope` (diff_scope_15_9b.txt), `## Scratch scripts by sha256`, `## Deviations`,
       `## OPEN for Carter`, "no pilot or production fit ran; fit numbers reproduce").
    4. PINS green; `git fsck --connectivity-only`; commit `docs(ta-r4-W3f): 15.9 close — 10 pre-lock items and review
       F1-F5 resolved, FULL reconciled, W4a depends_on 15.9b (no push)` — explicit paths. No push.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && head -8 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md | grep -qF 'depends_on: ["ta-r4-W3f-15-9b-review-followon"]' && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import json,yaml;b=json.load(open('.planning/HANDOFF.json'))['w4a_checkpoint']['production_blockers'];K='W3f158g_R1_effective_priors W3f158g_R4_numeric_readers W3f158g_R5_guard_scope W3f158g_R6_fit_inventory W3f158g_R8_denominator_label W3f158g_R9_failure_policy W3f158g_Q7_agree_tolerance W3f158g_Q16_purity_109_scope W3f158g_cs_cross_purity_header W3f158f4_kriging_all_fits_reporting W3f159_F1_qtl_below_floor_effective_priors W3f159_F2_cross_purity_final_completeness_and_hashes W3f159_F3_env_lock_not_frozen W3f159_F4_kriging_failed_disclosure W3f159_F5_abf_failure_policy'.split();assert len(K)==15;assert all(str(b.get(k,'')).startswith('RESOLVED') and k+'_PRE_15_9' in b for k in K),[k for k in K if not str(b.get(k,'')).startswith('RESOLVED')];assert all(yaml.safe_load(open(f'config/ta_r4/{f}.yaml'))['locked'] is False for f in ('coloc_priors','decision_rules','simulation'));assert yaml.safe_load(open('config/ta_r4/decision_rules.yaml'))['confirmatory']['n_regions_min']==7" && test -z "$(git status --porcelain -- .planning/HANDOFF.json .planning/STATE.md)"</automated>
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
| T-r4-159b-01 | Spoofing | Q-159REV / REVINT / REVWORD / REVQ replies | mitigate | gate_159b.sh sha256 pins, whole-line asserts, staging cmp, NCs (incl. GATE_NC_QUESTION) exit 2; Hold first at each STOP |
| T-r4-159b-02 | Tampering | inputs read by FINAL cross-purity | mitigate | verify_inputs.verify on the plan's read set before any guard / Rscript / table (T-F2c, T-F2d) |
| T-r4-159b-03 | Tampering | silently missing E4 purity | mitigate | FINAL exit 3 on every non-HLA panel_missing; HLA exemption keyed on expected_fits.HLA (T-F2a, T-F2b) |
| T-r4-159b-04 | Tampering | job env drift | mitigate | library sha256 + (name, version, build, md5) set vs the frozen lock (T-F3a..e); lock in LOCKED_PATHS (T-F3f) |
| T-r4-159b-05 | Tampering | run_susie_rss.R fit numbers | mitigate | Task 5 old-vs-new on fixtures; R_CODE_REF re-pin with NC; PINS-red window recorded |
| T-r4-159b-06 | Repudiation | discarded kriging failures | mitigate | error kept, column + count line, old-producer fits refused (T-F4a..c) |
| T-r4-159b-07 | Tampering | failure masked as a data outcome | mitigate | only no-shared-variant (trait-pair) and coloc.abf errors become none; QTL keeps set-size / priors checks; other exits hard (T-F5e, T-F5h); QTL_legacy byte-identical (T-F5i) |
| T-r4-159b-08 | Tampering | silent test loss or out-of-scope edits | mitigate | per-range check_<range>.py, re-declaration rule, FULL reconciled per id, diff-scope check (Task 12) |
| T-r4-159b-09 | Information disclosure | push / OSF / lock | accept | none in 15.9b |
</threat_model>

<verification>
- gate_159b.sh passes for Q-159REV, Q-159REVINT, Q-159REVWORD (and Q-159REVQ if asked); NCs exit 2.
- New tests RED then GREEN with NCs; declared / redeclared == the ledgers; check_M / M2 / N / N2 / P PASS.
- Reproduction table all TRUE / NA_EXPECTED; PINS green after the re-pin; no fit ran.
- Wording inserted only after `Approve as written`; passages_15_9b_check PASS; dry run restored by sha256.
- Narrow review banked; Task 11b gated or skipped by rule; diff scope OK; FULL CHECK PASS; 15 HANDOFF keys RESOLVED;
  W4a depends on 15.9b; locked false; n_regions_min 7; nothing pushed.
</verification>

<success_criteria>
- F2-F5 implemented as Carter decided (Q-159REV, Q-159REVINT), each with tests that fail without the change.
- No fit number moves; no pilot or production fit runs; Track B and QTL_legacy unchanged.
- One FULL reconciled per id; one narrow brief-blind review banked and gated.
- W4a-T3 lock presentation is next (or OPEN items for Carter).
</success_criteria>

<output>
After completion (Range K), create `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md`
</output>
