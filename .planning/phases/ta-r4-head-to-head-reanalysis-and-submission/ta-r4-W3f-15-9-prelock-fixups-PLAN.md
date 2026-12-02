---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.9
slug: W3f-15-9-prelock-fixups
type: execute
wave: 15.9
depends_on: ["ta-r4-W3f-15-8-insert-review-and-close"]
gap_closure: true
files_modified:
  # Range A (the Q-159BATCH1/2 reply files are already committed, 5c2bc705; only gated here)
  - .planning/DECISIONS.md
  # Range B (R9 producer, kriging producer; D-28 lift)
  - src/legacy/region_analysis/scripts/run_susie_rss.R
  - src/python/ta_r4/commands.py
  - src/python/ta_r4/validate_r4_fits.py
  - tests/m3/test_source_freeze_pins.py            # R_CODE_REF re-pin only, own commit
  - tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py   # NEW
  # Range C (R1, R9: trait-pair and QTL coloc)
  - src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R
  - tests/ta_r4/test_coloc_effective_priors_and_error_none.py # NEW
  - src/snakemake/scripts/run_qtl_coloc.R          # shared with Track B: opt-in flag, default path unchanged (D-15)
  - src/python/ta_r4/run_qtl_group_r4.py           # QTL_A3 / QTL_A2 pass the flag
  - src/python/aggregate_qtl_coloc.py              # only if the Task 4b probe shows it rejects the recorded none output
  - tests/ta_r4/test_qtl_priors_and_error_none.py  # NEW
  # Range C2 (R5 guard, header)
  - src/python/ta_r4/job_guard.py
  - src/snakemake/scripts/ta_r4/cs_cross_purity.R  # header comment only
  - tests/ta_r4/test_job_guard_blas.py             # new corename tests appended (+ declared updates if any)
  # Range D (R4 readers, R6 inventory)
  - src/python/assign_tiers.py
  - src/python/ta_r4/run_aggregation.py
  - src/python/ta_r4/estimands.py
  - src/python/ta_r4/expected_fits.py              # NEW producer of the inventory
  - config/ta_r4/expected_fits.tsv                 # NEW, frozen (config/ta_r4 is in LOCKED_PATHS)
  - tests/ta_r4/test_round_trip_readers.py         # NEW
  # + every R reader that Task 1's inventory marks yes and whose measured parse is not exact (named in the Range D commit and SUMMARY)
  - tests/ta_r4/test_expected_fit_inventory.py     # NEW
  # Range E (kriging all-fit table, aggregation under the guard)
  - tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py  # NEW
  - tests/ta_r4/test_run_aggregation.py            # declared: TABLES, fixture inventory, guard_runner, fixture fits gain outlier_keys / n_tested (:23, :159-199)
  - tests/ta_r4/test_confirmatory_completeness.py  # declared: same fixture changes (:108-145)
  # Ranges B-E: declared spec updates only, each listed in $Q9/ledger_<range>.tsv with its reason (expected candidates:
  # test_measure_fit_eligibility.py, test_eaf_qc_candidates.py and test_qtl_group_runner.py (argv pins),
  # test_no_silent_identity.py, test_json_cs_equals_fit_sets.py, test_purity_determinism.py,
  # test_unique_allele_key_guard.py (fit_command argv / JSON key sets), tests/m3 QTL argv / JSON-key pins if any)
  # Ranges F-H (wording)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159WORD-reply-<date>.txt     # orchestrator-written
  - .planning/amendments/osf-amendment-r4-DRAFT.md
  - tests/ta_r4/test_eaf_qc_disclosure.py          # declared spec update (passage 1 relabel / tolerance), if the dry run shows it
  - tests/ta_r4/test_prelock_pilot_fits.py         # declared spec update (Q16 scope), if the dry run shows it
  - tests/ta_r4/test_prelock_disclosure_15_9.py    # NEW (test W)
  # Ranges I-K
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md
  - .planning/HANDOFF.json
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md   # frontmatter depends_on only
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
  - .planning/STATE.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-prelock-fixups-SUMMARY.md
autonomous: false
requirements:
  - REQ-OSF-PREREG
  - REQ-SNAKEMAKE-CI

must_haves:
  truths:
    - "Q-159BATCH1 and Q-159BATCH2 (committed as received at 5c2bc705) pass gate_159.sh (sha256 pinned below, every reply line asserted whole, NCs exit 2) before any edit; their DEC and the D-28 lift DEC are committed in Range A"
    - "R1: every run_coloc_pair_r4.R output (A1_matched, A1_allvars, fallback_abf, coloc_susie, qtl_abf) and every r4 QTL coloc.susie output of run_qtl_coloc.R (QTL_A3 / QTL_A2, opt-in flag) records p1/p2/p12 requested AND p1_effective/p2_effective/p12_effective as coloc returned them (coloc.abf `$priors`; coloc.susie's `$priors` when it returns one, else NA), plus priors_adjusted; no prior value used by coloc changes. coloc 5.2.3 adjust_prior fires at n·p ≥ 1, i.e. from n = ceil(1/p) variants (10,000 at p = 1e-4)"
    - "R9 producer: with `--ladder-exhausted-none true` (passed by commands.fit_command for every non-legacy production arm) a fit whose retry ladder returns no fit writes an early-exit JSON/RDS with status `ladder_exhausted` and its ladder status, never an identity-LD fit; default false keeps Track B, repro arms and every other caller on the current identity-fallback path (D-15)"
    - "R9 consumer: run_coloc_pair_r4.R treats `ladder_exhausted` as an early exit (method none, none_reason fit_early_exit:…), and a coloc.susie error yields method none with none_reason `coloc_susie_error` and the error text in `error_message` (the same in run_qtl_coloc.R for QTL_A3 / QTL_A2); coloc_coverage exact coverage, the QTL coverage check and estimands accept both recorded outcomes, and row_drops counts them by reason (n_none_fit_early_exit, n_none_coloc_susie_error); validate_r4_fits still runs every LD check on a ladder_exhausted fit and still rejects every identity-fallback shape"
    - "Kriging producer: with `--kriging-outlier-keys true` (every non-legacy production arm) each fit JSON's d3_ld_quality carries outlier_keys (CHR:POS:REF:ALT in the summary statistics' REF:ALT orientation after the allele-aware join, of every variant with logLR > 2 and |z| > 2, the mask n_outliers already counts; always a JSON array) and n_tested (the fit's variant count); length(outlier_keys) == n_outliers; no other field and no fit number changes (reproduction check old-vs-new on fixtures: JSON equal except the two added fields, RDS identical())"
    - "Kriging report: run_aggregation writes table kriging_all_fits with one row per fit of config/ta_r4/expected_fits.tsv (every production arm incl. A2_identity, AFR661_A2 and the 5 HLA A3_ukb exploratory fits): status, n_tested, n_outliers, outlier keys, note for early exits and kriging failures (NA counts, not an error); appended last in build_tables and TABLES; e5_diagnostics is unchanged"
    - "R4: every reader that applies a threshold to a posterior read from text (assign_tiers.py:323/:333/:350, run_aggregation.py:243 and :94, and every further reader the inventory finds) parses with float_precision='round_trip' (or an equivalent proven exact); a test fails on '0.69999999999999996' under the old parse and passes after"
    - "R5: job_guard refuses an OpenBLAS corename other than the `corename` row of manifests/env_lock_r_coloc_job.tsv (read, never typed); FINAL run_aggregation runs the guard (lock gate, config digest, CPU, kernel env, --blas-pinned) on the job env whose Rscript it then runs for cross-purity, and refuses (exit 3, nothing written) on a guard failure"
    - "R6: config/ta_r4/expected_fits.tsv (820 rows = measure_fit_eligibility.fit_keys 815 + 5 HLA_6p21 A3_ukb, as read, not typed) is written by ta_r4.expected_fits and committed; FINAL aggregation refuses (exit 3) on any missing or extra fit JSON, and on a missing RDS for a fit that is not an early exit; E4/E5/HLA/kriging tables are built over the inventory"
    - "cs_cross_purity.R's header error list names REFUSED_MULTI_KEY (comment only)"
    - "Wording (R1, R9 new text; R8, Q7, Q16 replacements) is drafted by script into $Q9/word_15_9/ with sha256, dry-run inserted and restored, and shown to Carter ONCE at the blocking STOP Q-159WORD (`Hold — do not insert` first; none labelled Recommended). Nothing is inserted unless line 2 of the reply is exactly `Carter reply (verbatim, selected option): Approve as written`"
    - "After the reply: each passage inserted byte for byte (sha256 before and after), test W green with NCs, DRAFT (m)/Pre-Paste carry 15.9; a brief-blind Codex review is banked with one disposition row per finding; ONE FULL (cascadelake) reconciled per id vs full_15_8g.xml: removed 0 (unless declared), added == ledger new ids all passed, declared updates passed→passed, nothing else changes, 0 failed"
    - "Close: the 10 production_blockers keys become RESOLVED with commit shas (old text kept under <key>_PRE_15_9); W4a depends_on == [\"ta-r4-W3f-15-9-prelock-fixups\"]; STATE ★ RESUME HERE = W4a-T3 lock presentation (or new OPEN items first); decision_rules.yaml locked: false; n_regions_min 7; no push, OSF, production fit or lock"
  artifacts:
    - path: "config/ta_r4/expected_fits.tsv"
      provides: "frozen expected-fit inventory (R6)"
    - path: "src/python/ta_r4/expected_fits.py"
      provides: "inventory producer + loader"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md"
      provides: "banked brief-blind review + dispositions"
  key_links:
    - from: "src/python/ta_r4/commands.py fit_command"
      to: "run_susie_rss.R --ladder-exhausted-none / --kriging-outlier-keys"
      via: "non-legacy production arms pass true"
      pattern: "--kriging-outlier-keys"
    - from: "src/python/ta_r4/run_aggregation.py"
      to: "config/ta_r4/expected_fits.tsv"
      via: "load_fits reconciled against the inventory; FINAL exit 3 on a gap"
      pattern: "expected_fits"
    - from: "src/python/ta_r4/run_aggregation.py _rscript_purity"
      to: "ta_r4.job_guard check --blas-pinned"
      via: "guard on the job env whose Rscript runs"
      pattern: "job_guard"
---

<objective>
Close the 10 open pre-lock items (HANDOFF w4a_checkpoint.production_blockers: W3f158g_R1_effective_priors,
W3f158g_R4_numeric_readers, W3f158g_R5_guard_scope, W3f158g_R6_fit_inventory, W3f158g_R8_denominator_label,
W3f158g_R9_failure_policy, W3f158g_Q7_agree_tolerance, W3f158g_Q16_purity_109_scope, W3f158g_cs_cross_purity_header,
W3f158f4_kriging_all_fits_reporting) as Carter decided them (Q-159BATCH1, Q-159BATCH2), so the W4a-T3 lock can be
presented. Code first (TDD, producer before consumer), then one wording approval, then review, one FULL, close.
Output: code + tests for R1/R4/R5/R6/R9/kriging/header; the frozen fit inventory; the approved DRAFT text; the
banked review; the reconciled FULL; records. No push.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<execution_model>
Executed by separate general-purpose agents, one per step range, strictly in the order below. Each range starts by
reading this plan's <context>, its own tasks, and `$Q9/progress_15_9.tsv` (the previous ranges' commits); it ends by
appending `<range>\t<commit sha(s)>\t<rc of its verify>` there, updating STATE.md's 15.9 progress line in its own
commit, and handing back. A range whose verify fails STOPs and hands back; the next range does not start.

| Range | Tasks | Files (code / tests / records) | Parallel-safe? |
|---|---|---|---|
| A | 1 | DECISIONS.md, $Q9 scratch (gate_159.sh, citations_15_9.tsv, inventories) | no (first) |
| B | 2, 3 | run_susie_rss.R, commands.py, validate_r4_fits.py, test_source_freeze_pins.py, new test file | file-disjoint from C and D, but shares the git index and STATE.md: run sequentially |
| C | 4, 4b | run_coloc_pair_r4.R, run_qtl_coloc.R, run_qtl_group_r4.py, (aggregate_qtl_coloc.py), new test files; full tests/m3 | as B: sequential |
| C2 | 5 | job_guard.py, cs_cross_purity.R, test_job_guard_blas.py | as B: sequential |
| D | 6, 7 | assign_tiers.py, run_aggregation.py, estimands.py, expected_fits.py, config/ta_r4/expected_fits.tsv, new tests | sequential (E edits the same files) |
| E | 8, 9 | run_aggregation.py, estimands.py, new test file, test_run_aggregation.py, test_confirmatory_completeness.py; QUICK, PINS and the FULL HEAVY suite under Slurm | sequential |
| F | 10 | $Q9/word_15_9/*, question file (DRAFT untouched: dry run restored) | sequential |
| G | 11 | STOP Q-159WORD (blocking human-action; the orchestrator, not an agent) | — |
| H | 12 | reply gate, DRAFT, test W, declared test updates | sequential |
| I | 13 | review file, DRAFT-text fixes only | sequential |
| J | 14 | FULL (Slurm) + check_15_9.py; scratch only | sequential; nothing else may commit while it runs |
| K | 15 | HANDOFF, STATE, LOG, PLAN-INDEX, W4a frontmatter, SUMMARY | last |

No range may start while a Slurm job of an earlier range is still running against the tree.
</execution_model>

<question>
Gated replies (answered 2026-12-01; orchestrator-written; already committed as received at 5c2bc705; gated in
Range A; the executor never writes, edits or answers a reply file):
- `W3f-carter-15-9-Q-159BATCH1-reply-2026-12-01.txt`, 9 lines, sha256
  `fbfacc3f648b501652abd010cbaec4049c58d89a3320cf6965ae6459369b523a`. Labels after
  `Carter reply Q<n> (verbatim, selected option): `: Q1 `Record and disclose (Recommended)`; Q2
  `Extend the guard (Recommended)`; Q3 `Record 'none', disclose (Recommended)`; Q4 `Implement as approved (Recommended)`.
- `W3f-carter-15-9-Q-159BATCH2-reply-2026-12-01.txt`, 7 lines, sha256
  `a98a8c5babe0889936507b09262a8f3053db0e7da6f8266142b8090337488326`. Labels: Q1 `Relabel denominator (Recommended)`;
  Q2 `State the 0.1 tolerance (Recommended)`; Q3 `Correct the scope (Recommended)`.

Q-159WORD (asked at Range G; Task 11).
- Line 1: `Question Q-159WORD (<YYYY-MM-DD>): ` + the text of `$Q9/word_15_9/question.txt` (one line, standing on its
  own: every passage in «…», each with its target clause and the old text it replaces, if any).
- Options, in this order, none labelled Recommended: `Hold — do not insert` / `Approve as written` /
  `Reword (give the wording)` / `Other`.
- File `W3f-carter-15-9-Q-159WORD-reply-<YYYY-MM-DD>.txt`, 2 lines, written by the orchestrator, sha256 stated in
  the Range H resume message. Proceed only on line 2 == `Carter reply (verbatim, selected option): Approve as written`;
  any other label, or free text, is STOP with nothing inserted (Hold / Reword / Other start a new approval round,
  never an executor edit).
</question>

<context>
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-SUMMARY.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-AMENDMENT-REVIEW-as-received.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-implement-PLAN.md

**Standing rules.**
- `$P` = .planning/phases/ta-r4-head-to-head-reanalysis-and-submission; `$Q9` = data/r4/tmp/w3f/q159 (scratch,
  untracked); `$Q8` = data/r4/tmp/w3f/q158; `PY=/rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11`;
  `RS=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript` (tests' RSCRIPT; Rscript is NOT on PATH in Slurm
  jobs). Job-env Rscript (production): `ta_r4.conda_job_env.job_env_dir(envs/r_coloc.yml, r4_conda_prefix())/bin/Rscript`.
- Slurm only for compute: `sbatch -p compute -A clintonlab_cpu -q normal -t <T> [--constraint=cascadelake --mem=<M>]`,
  ALWAYS `-t`. Suites as `$Q8/close.sh` runs them (copy it to `$Q9/close.sh`, junit path `$Q9/full_${tag}.xml`):
  QUICK `pytest tests/ta_r4 -m 'not r4_heavy'`; HEAVY `-m r4_heavy`; PINS `tests/m3/test_source_freeze_pins.py`;
  every pytest with `-p no:cacheprovider` and `python -B`.
- TDD: every new assertion RED first (record `$Q9/red_<task>.txt`), then GREEN; each new assertion has a negative
  control shown to fail (`$Q9/nc_<task>.txt`). NCs that edit a source file in place: copy to `$Q9/nc_bak/`, sha256
  before, restore, sha256 equal after. Python NCs must not trust bytecode: run them in a fresh `python -B` process, or
  `compile()` the perturbed source text at call time (a same-second, same-length edit can run stale .pyc).
- Fix the producer, not only the consumer (R9 and kriging are producer changes in run_susie_rss.R).
- Pass/fail of a suite run is read from its junit XML (tests > 0, failures + errors == 0), never by grepping pytest text.
- Ledger: each range writes `$Q9/ledger_<range>.tsv` (ledger_C.tsv covers Tasks 4 and 4b; ledger_C2.tsv Task 5) (`kind\tjunit_id\treason`; kind ∈ new / declared / rename).
  A declared spec update is allowed only for a pre-existing test whose expectation encodes the old behaviour this plan
  changes on purpose (new argv flags, new JSON fields, new TABLES entry, fixture inventory); its reason names the item.
  Anything else failing = STOP.
- Explicit-path staging only (never `git add .` / `-A`), never `git reset`, never push. `git fsck --connectivity-only`
  before each commit (GPFS object loss: memory reference_gpfs_git_object_store_loss). STATE.md's 15.9 progress line is
  updated in each range's commit.
- Keep edits simple: no essays in code or text files; rationale goes in commit messages.
- Forbidden throughout: production fire, any real-trait fit or pilot run (the pre-lock pilot-fit disclosure counts in
  DRAFT (h) / manifests/prelock_pilot_fits.tsv must not change: assert the manifest unchanged and no new file under
  data/r4/results), OSF, push, decision_rules.yaml edits (locked: false; n_regions_min 7), W4a-T3 lock.

**Freeze facts (measured 2026-12-01; the brief's premise corrected).**
- The only pre-lock CODE pin on a file this plan edits is run_susie_rss.R: `R_CODE_REF = "57ddb59"` at
  tests/m3/test_source_freeze_pins.py:71 (code-only, comment-insensitive; also imported by test_finemap_receipt_early_exit.py
  and test_qtl_coloc_allele_join.py). Its lift needs a D-28 DEC and an R_CODE_REF re-pin to the landing commit in its
  own commit, exactly as DEC-2026-11-20-run-susie-rss-exact-purity-unfreeze (DECISIONS.md:3332) and
  DEC-2026-11-04-run-susie-rss-cap-after-ld-restriction-unfreeze (:2958) did.
- run_coloc_pair_r4.R, assign_tiers.py, run_aggregation.py, estimands.py, cs_cross_purity.R, job_guard.py,
  commands.py, validate_r4_fits.py and config/ta_r4 are in r4_lock_gate.LOCKED_PATHS, which bites only AFTER the lock
  (git diff from the lock commit). No pin exists for them; do NOT create one (no whole-file SHA pins). Their change is
  authorized by the 15.9 DEC (Range A) and needs no re-pin.
- Adding a path to LOCKED_PATHS would force the DRAFT to name it (tests/ta_r4/test_amendment_text.py
  frozen_path_needles); the inventory therefore lives under config/ta_r4/, which is already locked.

**Citation check (HANDOFF file:line vs HEAD c8cc8b45; Task 1 re-measures into `$Q9/citations_15_9.tsv`).**
| item | HANDOFF cites | at HEAD |
|---|---|---|
| R1 | run_coloc_pair_r4.R:534 requested priors | :534 yes; coloc.abf at :37, coloc.susie at :62; coloc 5.2.3 `coloc.abf` returns `$priors` = the adjusted (p1 by nrow(dataset1), p2 by nrow(dataset2), p12 by merged rows); `coloc.bf_bf` returns the given priors |
| R4 | assign_tiers.py:323,:333; run_aggregation.py:243 | yes, plus assign_tiers.py:350 and run_aggregation.py:94 (cross-purity TSV, min_abs_corr vs 0.5); :243 is the E8 simulation reader; JSON readers use Python `json` (correctly rounded) |
| R5 | run_aggregation.py:89; job_guard.py:225-232 | Rscript call :87-91 (`RSCRIPT = "Rscript"` from PATH, :49); guard :222-231; expected corename = `corename` row of manifests/env_lock_r_coloc_job.tsv (`SkylakeX`) |
| R6 | estimands.py:125-128; run_aggregation.py:446 | load_fits :127-137; HLA :446; no inventory exists; W5a promises 730 EUR fit JSONs (725 + 5 HLA) and AFR 90 |
| R9 | run_susie_rss.R:1225; validate_r4_fits.py:82; run_coloc_pair_r4.R:62 | identity fallback :1224-1240; validator IDENTITY_FALLBACK ~:82; coloc.susie :62 uncaught; early-exit pattern :962-974 / :995-1010 / :1105-1123; EARLY_EXIT also in estimands.py:28 and run_coloc_pair_r4.R:446 |
| kriging | run_susie_rss.R D3; run_aggregation.py:426 | D3 :1368-1385; e5 restricted to real_ld at :425-426 |
| header | cs_cross_purity.R:13 | :13 list omits REFUSED_MULTI_KEY; :7-8 already name it (the description is partly stale) |
| Q7 | eaf_qc_candidates.py:124-128 | c4_remove :124 uses COMPLEMENT_TOL (0.1, orientation_eaf) |

**Records correction.** HANDOFF next_step_2026_12_01_decisions calls the 15.9 reply files untracked; they were
committed at 5c2bc705. Range K corrects that string (old text kept under a `_PRE_15_9` key).

**Design decisions (planner; executors follow them).**
- New run_susie_rss.R options, both strict true/false (any other value stops), default `false`, passed `true` by
  commands.fit_command for every non-legacy arm next to `--exact-purity true`: `--ladder-exhausted-none`,
  `--kriging-outlier-keys`. Track B finemap.smk, repro arms and the default path are unchanged (D-15).
- Status name `ladder_exhausted`; JSON carries `ladder_status` (the ladder's status string) and the LD fields the
  script already writes; RDS `list(status = "ladder_exhausted", region = …)` like the existing early exits. No fit RDS.
- Kriging keys: `d3_ld_quality$outlier_keys` (sorted CHR:POS:REF:ALT of `which(conc$logLR > 2 & abs(conc$z) > 2)`
  from the panel-restricted subset, as the allele-aware join normalized it) and `d3_ld_quality$n_tested` (nrow(subset)).
  krig NULL → outlier_keys NA, n_tested NA_integer_ (rendered null). Under the flag, a subset without usable REF/ALT stops
  (`KRIGING_KEYS_NO_ALLELES`).
- Coloc fields: `p1_effective`, `p2_effective`, `p12_effective` (NA for method none), `priors_adjusted` (TRUE iff any
  effective ≠ requested); coloc.susie error → method `none`, none_reason `coloc_susie_error`, `error_message`.
- Inventory: config/ta_r4/expected_fits.tsv, columns `arm trait ancestry region_safe exploratory`, sorted;
  = measure_fit_eligibility.fit_keys(repo) ∪ {(A3_ukb, t, EUR, HLA_6p21) for t in the traits of the EUR HLA_6p21
  pair-manifest rows} (exploratory true only for these). `expected_fits.check(repo)` re-derives and compares.
- Serialization (run_susie_rss.R writes with `toJSON(auto_unbox = TRUE)`): `outlier_keys = I(sort(keys))` so 0 / 1 /
  many outliers are always a JSON array (`[]`, `["k"]`, …); krig NULL or no conditional_dist → under the flag
  `outlier_keys = NA` and `n_tested = NA_integer_`, which the existing `toJSON(…, na = "null")` writes as JSON null
  (the toJSON call's arguments are NOT changed); aggregation shows those fits with
  note `kriging_failed` and NA counts (not an error).
- Effective priors: coloc_pair_core's coloc_susie path records `res$priors` only when the method stays coloc_susie and
  `res$priors` is non-NULL, asserting it equals the requested priors (`PRIORS_EFFECTIVE` stop otherwise); every other
  path (none rows, trim_by_posterior dropping all pairs, coloc.susie returning `data.table(nsnps = NA)` when a side has
  no CS) records NA effective priors and NA priors_adjusted.
- run_qtl_coloc.R error output (under the flag): `status = "coloc_susie_error"`, `method = "none"`,
  `none_reason = "coloc_susie_error"`, `error_message`, plus the provenance the no-CS early outputs carry; exit 0.
- run_qtl_coloc.R (shared with Track B): new strict option `--record-priors-and-errors` (default false). QTL_A3 and
  QTL_A2 pass true via run_qtl_group_r4.QTL_ARMS (a new key, like json_full_precision); QTL_legacy and Track B
  qtl_coloc.smk do not. With true: requested priors = the defaults coloc.susie passes on (read at run time from
  `formals(coloc::coloc.bf_bf)`, never typed), effective = `res$priors` when present else NA; a coloc.susie error is
  caught and written as an output with method `none`, none_reason `coloc_susie_error`, `error_message` (shape as the
  script's existing no-CS early outputs), exit 0. Default path byte-identical (D-15; full tests/m3 is the isolation check).
- New aggregation table `kriging_all_fits` appended last to run_aggregation.TABLES and last in build_tables (after
  qtl_rows). Its header line states that keys are in the summary statistics' REF:ALT orientation.
- run_aggregation gains an injectable `guard_runner` parameter (default: the real guard subprocess), as purity_runner.
- Byte comparisons of aggregation tables (T-D5, T-E4) compare bodies with `#` header lines stripped; the guard status
  goes on its own `# guard=` line.
- Regeneration: no production fit exists. Pilot fits are pre-lock pilots, not estimand inputs, and are NOT re-run
  (orchestrator 2026-11-27; re-running would change the disclosed pilot counts). The new fields appear first in the
  W5 production fits. The reproduction check (Task 3) runs on test fixtures only.
</context>

<tasks>

<!-- ============================== RANGE A ============================== -->

<task type="auto">
  <name>Task 1 (Range A): preconditions; gate_159.sh; DECs (15.9 scope + D-28 lift); citation table; inventories</name>
  <files>.planning/DECISIONS.md, .planning/STATE.md</files>
  <action>
    1. `mkdir -p $Q9`; `git rev-parse HEAD > $Q9/start_15_9.txt`. Assert: `squeue -u $USER` shows no ta-r4 job;
       `git status --porcelain -- src config tests` is empty; HANDOFF production_blockers holds all 10 keys and each
       value starts with `OPEN`; decision_rules.yaml `locked: false`. Any miss = STOP.
    2. `$Q9/gate_159.sh` from `$Q8/gate_158batch.sh` (staging copy + cmp, sha256 pin, CR check, line count, each
       `Carter reply Q<n> (verbatim, selected option): ` line present once and its label byte-equal to the pin, `tail -n 1`
       == the last Q line; NC hooks GATE_NC_MUTATE / GATE_NC_LABEL / GATE_NC_SHA). Q-159BATCH1: 9 lines, 4 labels;
       Q-159BATCH2: 7 lines, 3 labels (<question>). `bash $Q9/gate_159.sh` rc 0; three NCs each exit 2 → `$Q9/gate_15_9.txt`.
    3. DECISIONS.md (copy first to `$Q9/DECISIONS.pre_15_9.md`; the old bytes stay a prefix: `cmp -n`):
       - `DEC-2026-12-01-ta-r4-w3f-15-9-prelock-fixups`: quotes both replies by `cat` (cmp-equal); maps each label to
         its item and this plan; lists the no-decision items R4, R6, header; states the files changed and that
         LOCKED_PATHS binds only after the lock (no re-pin needed except R_CODE_REF). D-15 note: run_qtl_coloc.R
         (Track B shared) changes only behind `--record-priors-and-errors` (default false; r4 QTL_A3 / QTL_A2 on), and
         assign_tiers.py's round-trip parse also applies to Track B tier jobs (a parse-exactness change: a value can
         differ from before only in its last bits, and only where the old parse was inexact); full tests/m3 runs in
         Ranges C and E as the isolation check.
       - `DEC-2026-12-01-run-susie-rss-ladder-none-and-kriging-keys-unfreeze`: the fourth W3f §B.6 (D-28) lift,
         decided by Carter's Q-159BATCH1 Q3 and Q4 (quote both lines); scope = exactly the two opt-in options of
         <context>; default false keeps Track B / repro / simulation-default paths unchanged; re-pin R_CODE_REF → the
         landing commit in its own commit; not authorized: decision_rules.yaml, a production fit, OSF, push.
    4. `$Q9/citations_15_9.tsv`: re-measure every row of the <context> citation table at HEAD (grep -n), columns
       `item cited_file_line head_file_line matches note`. A citation that moved is noted, not a STOP; a cited
       behaviour that no longer exists = STOP.
    5. Inventories (read-only; later ranges consume them):
       - `$Q9/readers_15_9.tsv`: every text reader in src/python/assign_tiers.py, src/python/aggregate_qtl_coloc.py,
         src/python/ta_r4/*.py and src/snakemake/scripts/ta_r4/*.R (`read_csv|read_table|loadtxt|fread|read.delim|read.table`)
         with: file:line, what it reads, whether a posterior / probability / correlation read from it is compared to a
         threshold (yes/no + the comparing file:line), current parse options. Measure R `fread` and `read.delim` on
         `0.69999999999999996` against `0.7` in $RS and record the result.
       - `$Q9/early_exit_sites.tsv`: every enumeration of early-exit statuses or none reasons
         (`grep -rn "too_many_variants\|EARLY_EXIT\|NONE_REASONS\|none_reason" src`), each marked "add ladder_exhausted /
         coloc_susie_error" or "not applicable" with a reason.
       - `$Q9/fit_command_callers.tsv`: callers of commands.fit_command and every test that pins its argv
         (`grep -rn "fit_command\|--exact-purity" src tests`); simulate_coloc_r4.R's use of run_susie_rss.R (does the
         E8 harness pass production flags?) recorded.
    6. Commit `docs(ta-r4-W3f): 15.9 decisions (Q-159BATCH1/2) recorded; D-28 lift for ladder-none + kriging keys` —
       DECISIONS.md and STATE.md (15.9 progress line: "Range A done"). The reply files were committed at 5c2bc705 and
       are not re-staged (`git status --porcelain` on them is empty). Append to `$Q9/progress_15_9.tsv`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159/gate_159.sh && grep -q "DEC-2026-12-01-run-susie-rss-ladder-none-and-kriging-keys-unfreeze" .planning/DECISIONS.md && test -s data/r4/tmp/w3f/q159/readers_15_9.tsv && test -s data/r4/tmp/w3f/q159/early_exit_sites.tsv && test -z "$(git status --porcelain -- .planning/DECISIONS.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159BATCH1-reply-2026-12-01.txt .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159BATCH2-reply-2026-12-01.txt)"</automated>
  </verify>
  <done>Both replies gated (already committed at 5c2bc705); the two DECs committed; citations re-measured; reader, early-exit and fit_command inventories written. No code edited.</done>
</task>

<!-- ============================== RANGE B ============================== -->

<task type="auto" tdd="true">
  <name>Task 2 (Range B): run_susie_rss.R --ladder-exhausted-none and --kriging-outlier-keys; fit_command passes them; validator accepts ladder_exhausted (RED first)</name>
  <files>src/legacy/region_analysis/scripts/run_susie_rss.R, src/python/ta_r4/commands.py, src/python/ta_r4/validate_r4_fits.py, tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py</files>
  <read_first>
    - DEC-2026-11-20-run-susie-rss-exact-purity-unfreeze and the 15.7f plan's strict flag parse (`--exact-purity`)
    - run_susie_rss.R :690-760 (options, strict parse), :955-1010 and :1100-1125 (early-exit writers), :1206-1240 (ladder), :1352-1441 (D1-D3, write)
    - tests/ta_r4/test_coloc_pair_r4.py `_TRACE` (an `Rscript -e` wrapper that overrides a function, then runs the script with the test argv)
    - tests/ta_r4/test_unique_allele_key_guard.py / test_cap_after_panel.py (fixtures that run the script end to end)
    - $Q9/fit_command_callers.tsv, $Q9/early_exit_sites.tsv
  </read_first>
  <behavior>
    - T-B1 ladder: with susieR::susie_rss replaced (namespace override in an Rscript -e wrapper) by a function that stops when its R is NOT an identity matrix and otherwise calls the original, `--ladder-exhausted-none true` exits 0 with JSON status `ladder_exhausted`, a `ladder_status`, no `identity` substring in ld_matrix / ld_status / convergence_status, RDS status `ladder_exhausted`, no fit content; with the flag absent the same run reaches and completes the identity fallback (unchanged behaviour: convergence_status contains `identity_fallback`)
    - T-B2 validator: a ladder_exhausted fit passes validate_r4_fits real_ld only if its LD fields pass every existing LD check (fixture with a bad ld_status still fails); every existing identity-fallback shape still fails
    - T-B3 kriging keys: on a fixture with a planted outlier (one z sign-flipped in strong LD), outlier_keys == the keys at `which(logLR > 2 & |z| > 2)` recomputed independently in the test by susieR::kriging_rss on the same z / R, length == n_outliers ≥ 1, n_tested == n_variants; flag absent → no outlier_keys / n_tested fields
    - T-B3b serialization (Python reads the JSON): 0 outliers → `[]`, 1 → a one-element list, many → a sorted list; kriging forced NULL (kriging_rss overridden to stop) → outlier_keys is JSON null and n_tested null (both keys present); NC: `outlier_keys = NULL` in a perturbed copy drops the key → T-B3b fails
    - T-B4 argv: commands.fit_command passes both flags `true` for every non-legacy arm (A3_1kg, A2_identity, A3_ukb, A3_ukb_isect, A3_1kg_isect, AFR661_A3, AFR661_A2, AFR504_A3) and neither for repro arms
    - T-B5 strict parse: `--kriging-outlier-keys yes` / `--ladder-exhausted-none 1` stop with a message
  </behavior>
  <action>
    1. Write the test file (T-B1..T-B5; R-running ids marked as the existing R fixture tests are). Run → `$Q9/red_2.txt`
       (all new ids fail or error for the stated reason).
    2. run_susie_rss.R, per <context> design: two options + strict parse; ladder branch: under the flag, write the
       early-exit JSON/RDS (reuse the existing early-exit writer shape, add `ladder_status`) and `quit(status = 0)`
       before the identity fallback; D3: under the flag add `outlier_keys` and `n_tested` (same mask as n_outliers;
       `KRIGING_KEYS_NO_ALLELES` stop when REF/ALT unusable). No other line changes.
    3. commands.fit_command: append `--ladder-exhausted-none true --kriging-outlier-keys true` after `--exact-purity true`.
       validate_r4_fits.py: `ladder_exhausted` skips only the fit-content checks; all LD checks still run (keep the
       EARLY_EXIT tuple for no_variants / too_many_variants; add a separate LADDER_EXHAUSTED constant).
    4. Run the test file, every test file in `$Q9/fit_command_callers.tsv`, test_no_silent_identity.py,
       test_frozen_script_armed_e2e.py, test_cap_after_panel.py, test_unique_allele_key_guard.py (R tests in one sbatch,
       `-t 1:00:00 --mem=16G`). Failing pre-existing ids: allowed only as declared spec updates per the ledger rule
       (expected: argv pins gaining the two flags); edit each, record in `$Q9/ledger_B.tsv`. Anything else = STOP.
    5. NCs (`$Q9/nc_2.txt`; R perturbations run as a copied script in $Q9, Python ones in a fresh `python -B`):
       (i) mask `logLR > 3` → T-B3 fails; (ii) `I()` removed → T-B3b fails on the 1-outlier case; (iii) fit_command
       without `--kriging-outlier-keys` → T-B4 fails; (iv) ladder branch writing status `too_many_variants` → T-B1 fails;
       (v) validator skipping LD checks for ladder_exhausted (perturbed source) → T-B2 fails; (vi) parse accepting any
       non-empty value → T-B5 fails.
    6. Commit `feat(ta-r4-W3f): run_susie_rss.R records ladder exhaustion as an early exit and kriging outlier allele
       keys (opt-in; production arms on) (15.9 R9/kriging)` — explicit paths incl. declared test edits and STATE.md.
       PINS is RED now (R_CODE_REF): expected; Task 3 re-pins.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py tests/ta_r4/test_no_silent_identity.py -q -p no:cacheprovider</automated>
  </verify>
  <done>Producer records ladder exhaustion as `ladder_exhausted` (no identity fit) and kriging outlier keys, opt-in, on for every production arm; validator updated; NCs fail.</done>
</task>

<task type="auto">
  <name>Task 3 (Range B): reproduction check (old vs new script, fixtures only) and the R_CODE_REF re-pin</name>
  <files>tests/m3/test_source_freeze_pins.py, .planning/STATE.md</files>
  <action>
    1. Old tree: `git archive $(sed -n 1p $Q9/start_15_9.txt) src/legacy/region_analysis/scripts <every dir the script
       sources, from grep "source("> | tar -x -C $Q9/old_tree` (no worktree). New = HEAD.
    2. `$Q9/repro_15_9.sh` (one sbatch, cascadelake, `-t 2:00:00 --mem=32G`, RS as Rscript): for every fixture input set
       that any test in tests/ta_r4 or tests/m3 runs through run_susie_rss.R (list them in `$Q9/repro_inputs.tsv`;
       include the exact-purity, cap-after-panel, unique-key and armed-e2e fixtures and the Task 2 planted-outlier
       fixture, and a kriging-NULL fixture with kriging_rss overridden to stop), run old and new with the same argv,
       the new one with both flags true. `$Q9/repro_cmp.R` compares parsed JSON only (jsonlite): the new JSON with
       d3_ld_quality$outlier_keys and $n_tested removed is `identical()` to the old; `identical(readRDS(old),
       readRDS(new))` for every RDS. Every case also runs with the flags absent: JSON and RDS byte-identical (`cmp`)
       old vs new (D-15 default path).
       Ladder-exhaustion case (the T-B1 override): flags absent → old and new byte-identical identity-fallback outputs;
       flag on → new is the `ladder_exhausted` early exit while old is the identity fit (the intended difference,
       recorded as such, not compared for equality).
       Write `$Q9/repro_15_9.tsv` (one row per case: case, json_equal_except_added, rds_identical, default_cmp,
       expected_difference; TRUE / FALSE / NA_EXPECTED). Rows == rows of `$Q9/repro_inputs.tsv` (+ the ladder case) and
       > 0; every non-ladder field TRUE; else STOP.
       NC: a perturbed new copy that adds 1e-12 to one PIP before saveRDS makes rds_identical FALSE (record).
    3. Assert no real-trait fit ran: manifests/prelock_pilot_fits.tsv unchanged (`git diff --quiet`), and the
       data/r4/results tree's names/sizes/mtimes equal a listing taken before step 2.
    4. Re-pin: tests/m3/test_source_freeze_pins.py `R_CODE_REF` → the Task 2 commit (short sha as written there now),
       the `#:` comment line gains "Re-pinned by ta-r4-W3f 15.9 (<sha>, DEC-2026-12-01-run-susie-rss-ladder-none-and-kriging-keys-unfreeze)".
       PINS green; NC: R_CODE_REF set to the old value → PINS red (restore; sha256 equal).
    5. Commit `test(ta-r4-W3f): re-pin R_CODE_REF to <sha> (15.9 D-28 lift)` — that file + STATE.md only.
       Record `B\t<shas>\t0` in progress_15_9.tsv.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/m3/test_source_freeze_pins.py -q -p no:cacheprovider && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import csv;Q='data/r4/tmp/w3f/q159/';r=list(csv.DictReader(open(Q+'repro_15_9.tsv'),delimiter='\t'));n=sum(1 for _ in csv.DictReader(open(Q+'repro_inputs.tsv'),delimiter='\t'));assert n>0 and len(r)==n+1,(n,len(r));assert all(v in ('TRUE','NA_EXPECTED') for x in r for k,v in x.items() if k!='case'),r" && git diff --quiet $(cat data/r4/tmp/w3f/q159/start_15_9.txt) HEAD -- .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/prelock_pilot_fits.tsv</automated>
  </verify>
  <done>Fit numbers identical old vs new on every fixture (only the two added fields differ; default path byte-identical); R_CODE_REF re-pinned in its own commit; no real-trait fit run.</done>
</task>

<!-- ============================== RANGE C ============================== -->

<task type="auto" tdd="true">
  <name>Task 4 (Range C): run_coloc_pair_r4.R records effective priors (R1) and records coloc.susie errors / ladder_exhausted fits as method none (R9)</name>
  <files>src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R, tests/ta_r4/test_coloc_effective_priors_and_error_none.py</files>
  <read_first>
    - run_coloc_pair_r4.R :26-100 (run_abf, coloc_pair_core, load_priors), :340-390 (qtl_abf doc), :440-456 (read_fit, EARLY_EXIT), :495-553 (doc)
    - tests/ta_r4/test_coloc_pair_r4.py and test_coloc_none_states.py fixtures
  </read_first>
  <behavior>
    - T-C1: A1_matched on synthetic fixtures at the boundary found by calling `coloc:::adjust_prior(p1, n)` (n = ceil(1/p1) adjusts, n − 1 does not; 10,000 / 9,999 at 1e-4): at n the doc records p1_effective == coloc.abf's `$priors["p1"]` == 1/(n+1), p1 == 1e-4, priors_adjusted true; at n − 1 effective == requested, priors_adjusted false
    - T-C2: coloc_susie rows record effective == coloc.susie's returned `$priors` (== requested); rows where trim_by_posterior drops every pair, and rows where a side has no CS (coloc.susie returns `nsnps = NA`, no `$priors`), record NA effective priors and NA priors_adjusted
    - T-C3: qtl_abf docs carry the same fields with coloc.abf's `$priors`
    - T-C4: coloc.susie replaced by a stopping function (Rscript -e wrapper, as _TRACE) → exit 0, method none, none_reason coloc_susie_error, error_message non-empty, pp NA
    - T-C5: a ladder_exhausted fit RDS on either side → method none, none_reason `fit_early_exit:ladder_exhausted|<other>`
  </behavior>
  <action>
    1. Tests first → `$Q9/red_4.txt`.
    2. run_abf returns `priors = res$priors`; coloc_pair_core susie path keeps coloc.susie's returned priors (assert they
       equal the requested; a mismatch fails `PRIORS_EFFECTIVE`) and wraps the call in tryCatch → method none per <context>;
       EARLY_EXIT gains `ladder_exhausted`; the main and qtl_abf docs gain the effective fields (I(17) digits as now).
       Nothing else changes; the requested priors still come only from --priors.
    3. Run the new file + test_coloc_pair_r4.py, test_coloc_none_states.py, test_fallback_labelled.py,
       test_none_rows_denominators.py, test_qtl_json_precision.py, test_a1_allvars_secondary.py, test_simulation_harness.py (R tests in one sbatch,
       `-t 1:00:00 --mem=16G`). Declared spec updates only per the ledger rule (expected: JSON key-set pins) → `$Q9/ledger_C.tsv`.
    4. NCs (`$Q9/nc_4.txt`, each a perturbed copy of the script run from $Q9): requested p1 recorded as p1_effective →
       T-C1 fails; effective priors recorded on the no-CS path (requested copied in) → T-C2 fails; qtl_abf doc without
       the effective fields → T-C3 fails; no tryCatch → T-C4 fails (non-zero exit); `ladder_exhausted` absent from
       EARLY_EXIT → T-C5 fails (FIT_EARLY_EXIT stop).
    5. Commit `feat(ta-r4-W3f): coloc outputs record effective priors; coloc.susie errors and ladder-exhausted fits
       recorded as method none (15.9 R1/R9)` — explicit paths + STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_coloc_effective_priors_and_error_none.py tests/ta_r4/test_coloc_none_states.py -q -p no:cacheprovider</automated>
  </verify>
  <done>Every coloc output records requested and effective priors; coloc.susie errors and ladder-exhausted fits become recorded none rows; NCs fail.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 4b (Range C): run_qtl_coloc.R records priors and coloc.susie errors for QTL_A3 / QTL_A2 (opt-in; Track B unchanged)</name>
  <files>src/snakemake/scripts/run_qtl_coloc.R, src/python/ta_r4/run_qtl_group_r4.py, tests/ta_r4/test_qtl_priors_and_error_none.py, src/python/aggregate_qtl_coloc.py (only if step 1 shows it must change)</files>
  <read_first>
    - run_qtl_coloc.R :160-200 (options, write_result), :740-800 (no-CS early output, coloc.susie at :767, output list)
    - run_qtl_group_r4.py :25-40 (QTL_ARMS), :95-115 (qtl_command flags); tests/ta_r4/fixtures/qtl_group_fixture.py
    - run_aggregation._qtl_coverage / _qtl and aggregate_qtl_coloc.py (how a non-`success` status is read)
  </read_first>
  <behavior>
    - T-C6: with `--record-priors-and-errors true` a QTL fixture output records p1/p2/p12 requested (== `formals(coloc::coloc.bf_bf)` defaults, read in the test) and effective (== `res$priors`), priors_adjusted false; with no GWAS / QTL CS the existing early output carries NA effective priors
    - T-C7: coloc::coloc.susie overridden to stop → exit 0, method `none`, none_reason `coloc_susie_error`, error_message non-empty; without the flag the same run exits non-zero (unchanged)
    - T-C8: qtl_command passes the flag for QTL_A3 and QTL_A2 only (QTL_legacy argv unchanged; test_qtl_group_runner legacy argv pin stays green)
    - T-C9: run_qtl_group_r4.run_row with an injected `run` that writes the T-C7 error output (exit 0) writes a doc that keeps status `coloc_susie_error` and method `none`; aggregate_qtl_coloc.method_columns on it gives none_status == `coloc_susie_error`; run_aggregation's QTL coverage counts it (present, not missing). NC: run_row overwriting status with `success` (perturbed source, compile()) → T-C9 fails
  </behavior>
  <action>
    1. Probe (no edit): feed a `coloc_susie_error`-shaped output to aggregate_qtl_coloc.py and to run_aggregation's QTL
       coverage on a fixture; record what each does in `$Q9/qtl_none_probe.txt`. Write tests → RED `$Q9/red_4b.txt`.
    2. run_qtl_coloc.R per <context>; strict parse; default path untouched. run_qtl_group_r4.QTL_ARMS gains
       `record_priors_and_errors` ("true" for QTL_A3 / QTL_A2, None for QTL_legacy); qtl_command inserts it before
       `--qtl-orient` (not before `--exact-purity`: test_purity_determinism.py:427 pins `cmd[-4:] == [--exact-purity,
       true, --output, OUT]` and :428 pins `--exact-purity` at `--qtl-orient` + 2, so only a position before
       `--qtl-orient` keeps both green — the 15.8c precedent). Declared in ledger_C (reason R1/R9 QTL flag):
       test_purity_determinism.py:339-345 (`_qtl_run` strips 15.8c/15.7f flags for the PRE_157F script; the new flag
       joins the strip list) and any argv pin in test_qtl_group_runner.py (e.g. test_fixed_arms_argv, :60) that the
       insertion moves. If the probe showed a consumer rejecting or dropping the none output, fix that consumer so it
       counts it (aggregate_qtl_coloc.py change behind the existing r4 `--with-method-columns` path only).
    3. NCs (`$Q9/nc_4b.txt`): flag parsed but tryCatch absent → T-C7 fails; QTL_A2 missing the flag → T-C8 fails;
       effective priors typed as constants (perturbed copy with p1 changed in formals via a wrapper) → T-C6 fails.
    4. Isolation: full `tests/m3`, tests/phase2/test_run_qtl_coloc.py and the tests/ta_r4 QTL files (test_qtl_*.py,
       test_purity_determinism.py) in one sbatch (`-t 3:00:00 --mem=64G`, junit `$Q9/m3_C.xml`). `$Q9/check_C.py`:
       every id in m3_C.xml that is in `$Q8/full_15_8g.xml` has the same outcome there unless it is in ledger_C.tsv
       (declared, must pass); ids not in full_15_8g.xml must be ledger_C `new`; failures + errors == 0; NC: a copy of
       m3_C.xml with one passed id marked failed makes check_C.py exit non-zero. Declared updates only per the ledger rule.
    5. Commit `feat(ta-r4-W3f): r4 QTL coloc records priors and coloc.susie errors as method none (opt-in; Track B
       unchanged) (15.9 R1/R9)` + STATE.md. Record `C\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_qtl_priors_and_error_none.py tests/ta_r4/test_qtl_group_runner.py -q -p no:cacheprovider && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/check_C.py</automated>
  </verify>
  <done>QTL_A3 / QTL_A2 coloc outputs record requested and effective priors and turn coloc.susie errors into recorded none rows; Track B and QTL_legacy unchanged (full tests/m3 identical per id).</done>
</task>

<task type="auto" tdd="true">
  <name>Task 5 (Range C2): job_guard refuses a wrong OpenBLAS corename (R5); cs_cross_purity.R header names REFUSED_MULTI_KEY</name>
  <files>src/python/ta_r4/job_guard.py, tests/ta_r4/test_job_guard_blas.py, src/snakemake/scripts/ta_r4/cs_cross_purity.R</files>
  <behavior>
    - T-G1: check(..., blas_pinned=True) with a probe returning corename `Haswell` raises JobGuardError naming the expected corename read from manifests/env_lock_r_coloc_job.tsv; `SkylakeX` passes (existing tests unchanged)
    - T-G2: the expected corename is read from the manifest (a tmp repo whose manifest says `Cooperlake` refuses `SkylakeX`); a manifest with 0 or 2 corename rows raises
  </behavior>
  <action>
    1. Append T-G1/T-G2 to test_job_guard_blas.py (quick, injected probes) → RED `$Q9/red_5.txt`.
    2. job_guard.py: `expected_corename(repo)` reads the single `corename` row of
       `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/env_lock_r_coloc_job.tsv`;
       blas_violations gains a corename check (the record keeps `corename`). GREEN. NC: compare against a wrong
       constant in a fresh process (compile() of the perturbed source) → T-G1 fails; the manifest
       reader returning a typed `SkylakeX` → T-G2 fails.
    3. cs_cross_purity.R:13: the error list reads `DUPLICATE_ROW, REFUSED_MULTI_KEY, BAD_OCCURRENCE, UNRESOLVED and AMBIGUOUS`
       (comment only; `git diff -U0` shows one line). test_cs_cross_purity*.py green.
    4. Run test_job_guard_blas.py (heavy ids in one sbatch on cascadelake: test_real_job_env_passes_and_named_env_is_refused
       must still pass on the real job env), test_job_guard.py, test_in_job_gate.py.
       Write `$Q9/ledger_C2.tsv` (header-only if no new/declared ids; the T-G ids are `new`).
    5. Commit `feat(ta-r4-W3f): job guard refuses an OpenBLAS corename other than the env lock's; cross-purity header
       (15.9 R5/header)` — explicit paths + STATE.md. Record `C2\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_job_guard_blas.py tests/ta_r4/test_job_guard.py -q -p no:cacheprovider -m "not r4_heavy" && sed -n 13p src/snakemake/scripts/ta_r4/cs_cross_purity.R | grep -q REFUSED_MULTI_KEY</automated>
  </verify>
  <done>The guard refuses a wrong corename (value read from the env lock manifest); the header is corrected.</done>
</task>

<!-- ============================== RANGE D ============================== -->

<task type="auto" tdd="true">
  <name>Task 6 (Range D): round-trip parsing at every threshold-applying reader (R4)</name>
  <files>src/python/assign_tiers.py, src/python/ta_r4/run_aggregation.py, tests/ta_r4/test_round_trip_readers.py</files>
  <read_first>$Q9/readers_15_9.tsv (Task 1)</read_first>
  <behavior>
    - T-D1 (per reader marked yes in readers_15_9.tsv, parametrized by reader id): a fixture whose posterior column holds `0.69999999999999996` and `0.12345678901234566` is read by the production reader function / CLI and the parsed value `==` float(token) (i.e. 0.7 exactly for the first)
    - T-D2: a tier boundary fixture — assign_tiers on a row with QTL PP.H4 token `0.69999999999999996` and threshold 0.7 assigns the tier that float(token) >= 0.7 implies
  </behavior>
  <action>
    1. Tests first; RED shows the default-parse values (0.6999999999999998) → `$Q9/red_6.txt`.
    2. Add `float_precision="round_trip"` to each yes-reader (assign_tiers.py:323/:333/:350; run_aggregation.py:94 and
       :243; any other yes-reader found). For an R reader marked yes whose measured parse is not exact, use an exact
       parse (e.g. `colClasses="character"` then `as.numeric`, measured exact) — or, if none is exact, STOP and report.
       Each such R file is added to this plan's files_modified record in the SUMMARY and named in the commit message.
    3. NC: each test against the reader with the option removed (fresh `python -B` process, perturbed source via
       compile()) fails (`$Q9/nc_6.txt`).
    4. Run test_qtl_sweep_gwas_pph4.py, test_qtl_legacy_rule_and_e7_rounding.py, test_run_aggregation.py,
       test_sim_*.py, Track B assign_tiers tests (grep tests/ for assign_tiers). Declared updates → `$Q9/ledger_D.tsv`.
    5. Commit `fix(ta-r4-W3f): posterior readers parse round-trip before thresholds (15.9 R4)` + STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_round_trip_readers.py -q -p no:cacheprovider</automated>
  </verify>
  <done>Every threshold-applying text reader recovers the written double exactly; NCs fail.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 7 (Range D): frozen expected-fit inventory; aggregation reconciles fits against it (R6); early-exit / none-reason sets synced</name>
  <files>src/python/ta_r4/expected_fits.py, config/ta_r4/expected_fits.tsv, src/python/ta_r4/estimands.py, src/python/ta_r4/run_aggregation.py, tests/ta_r4/test_expected_fit_inventory.py</files>
  <behavior>
    - T-D3: config/ta_r4/expected_fits.tsv == expected_fits.build(repo) byte for byte; rows == len(fit_keys) + n HLA EUR traits (read; 815 + 5 = 820 at planning); per-arm counts equal the W5a / W5c statements (145 × 5 EUR + 5 HLA, 30 × 3 AFR)
    - T-D4: FINAL aggregation on a fixture repo with one inventory fit JSON deleted exits 3 naming it, writes nothing; one extra JSON → exit 3; a non-early-exit fit without RDS → exit 3; DRAFT lists them and continues
    - T-D5: e4_finemap_structure / e4_no_cs_rate / e5_diagnostics / hla_exploratory are built over the inventory (a fixture whose fits equal the inventory reproduces the pre-change table bodies byte for byte, `#` header lines stripped)
    - T-D6: the statuses the producers actually emit — the `status` of the T-B1 ladder fixture JSON and the `none_reason` of the T-C4 coloc-error fixture output (each re-produced in this test via the same R wrappers, or read from the committed fixture outputs those tests write) — are members of estimands.EARLY_EXIT / NONE_REASONS, and row_drops counts them under n_none_fit_early_exit / n_none_coloc_susie_error
  </behavior>
  <action>
    1. Tests first → `$Q9/red_7.txt`.
    2. expected_fits.py: `build(repo)` per <context>, `write(repo)`, `load(repo)`, `check(repo)`; CLI `python -m
       ta_r4.expected_fits --write|--check`. Write the TSV once with the CLI; commit it (config/ta_r4: locked at lock).
    3. estimands.load_fits(repo, inventory=None) returns the frame plus missing / extra lists against the inventory;
       run_aggregation FINAL exits 3 on any gap (message names the keys), DRAFT prints and continues; the fit tables use
       the inventory order. Sync EARLY_EXIT / NONE_REASONS with every site in `$Q9/early_exit_sites.tsv` marked "add".
    4. Fixture repos used by test_run_aggregation.py / test_confirmatory_completeness.py get an inventory matching
       their fits (declared spec update to the fixture builder only, reason R6) → `$Q9/ledger_D.tsv`.
    5. NCs (`$Q9/nc_7.txt`; perturbed sources via compile() in a fresh `python -B`): inventory with one row dropped →
       T-D3 fails; FINAL gap check disabled → T-D4 fails; fit tables built over observed fits → T-D5 fails on a fixture
       missing one fit; `coloc_susie_error` removed from NONE_REASONS → T-D6 fails.
    6. Run QUICK for tests/ta_r4 under Slurm (`-t 1:30:00 --mem=32G`, junit `$Q9/quick_D.xml`); failures only declared.
    7. Commit `feat(ta-r4-W3f): frozen expected-fit inventory; final aggregation refuses a missing fit (15.9 R6)` +
       STATE.md. Record `D\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m ta_r4.expected_fits --check --repo ../.. && cd ../.. && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_expected_fit_inventory.py tests/ta_r4/test_run_aggregation.py -q -p no:cacheprovider</automated>
  </verify>
  <done>The inventory is committed and re-derivable; FINAL aggregation hard-fails on a missing/extra fit or missing RDS; status sets synced with the producers.</done>
</task>

<!-- ============================== RANGE E ============================== -->

<task type="auto" tdd="true">
  <name>Task 8 (Range E): kriging_all_fits table for every production fit (kriging, as approved)</name>
  <files>src/python/ta_r4/estimands.py, src/python/ta_r4/run_aggregation.py, tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py</files>
  <behavior>
    - T-E1: kriging_all_fits has exactly one row per inventory fit (arms incl. A2_identity, AFR661_A2 and HLA A3_ukb); columns arm, trait, ancestry, region_safe, exploratory, status, n_tested, n_outliers, outlier_keys (sorted, `;`-joined, empty for 0), note
    - T-E2: per row n_outliers == number of outlier_keys and n_outliers ≤ n_tested; a fit JSON whose outlier_keys length ≠ n_outliers → FINAL exit 3
    - T-E3: early-exit / ladder_exhausted fits get note = status and NA counts; a fit with outlier_keys null (kriging failed) gets note `kriging_failed` and NA counts (no error); a fit without the outlier_keys field at all (produced without the flag) → FINAL exit 3, DRAFT note `no_outlier_keys`
    - T-E4: e5_diagnostics body unchanged on the fixture (`#` lines stripped; real_ld arms only, as approved)
  </behavior>
  <action>
    1. Tests first → `$Q9/red_8.txt`. 2. estimands.fit_frame carries n_tested / outlier_keys; `kriging_all_fits(fits,
    inventory)`; run_aggregation appends `kriging_all_fits` last to TABLES and last in build_tables (after qtl_rows),
    with the orientation header line. 3. Declared updates (reason: kriging): the TABLES tuple at
    test_run_aggregation.py:23 and its uses (:159-199), test_confirmatory_completeness.py:108-145, and their fixture
    fit JSONs gaining outlier_keys / n_tested → `$Q9/ledger_E.tsv`. 4. NCs (`$Q9/nc_8.txt`): table over observed fits →
    T-E1 fails; the length check removed → T-E2 fails; kriging_failed treated as missing field → T-E3 fails.
    5. Commit `feat(ta-r4-W3f): kriging_rss outliers by allele key for every
    production fit (15.9 kriging)` + STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py -q -p no:cacheprovider</automated>
  </verify>
  <done>Every production fit gets a kriging row by allele key with its count over the fit's variants; E5 unchanged.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 9 (Range E): FINAL aggregation's cross-purity Rscript runs under the job guard (R5); targeted suites</name>
  <files>src/python/ta_r4/run_aggregation.py, tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py</files>
  <behavior>
    - T-E5: FINAL run_aggregation calls, through its injectable `guard_runner`, the guard command (commands.gate_command("production", arm=<fit_arm>, config=merged_config_from_files, label=f"aggregation.cross_purity.{fit_arm}", blas_pinned=True)) once per CROSS_PURITY fit arm before the first Rscript of that arm, with CONDA_PREFIX = the job env, and runs `<job env>/bin/Rscript` (realpath equal to the guarded prefix's)
    - T-E6: a guard exit ≠ 0 → run_aggregation exit 3, nothing written; DRAFT (fixtures) runs no guard and writes `# guard=not_run (DRAFT)` as its own header line
  </behavior>
  <action>
    1. Tests first (injected runner / guard callables; no real Rscript) → `$Q9/red_9.txt`.
    2. run_aggregation(…, guard_runner=_run_guard): FINAL resolves the job env via
       conda_job_env.job_env_dir(envs/r_coloc.yml, r4_conda_prefix()), runs the guard per fit arm, then cross-purity
       with that env's Rscript; RSCRIPT="Rscript" remains only for DRAFT. FINAL fixtures in test_run_aggregation.py /
       test_confirmatory_completeness.py pass a recording fake guard_runner (declared, ledger_E). NCs (`$Q9/nc_9.txt`):
       guard call skipped → T-E5 fails; guard failure ignored → T-E6 fails.
    3. Suites under Slurm (cascadelake, `-t 4:00:00 --mem=128G`, `$Q9/targeted_E.sh`): QUICK, PINS, the FULL HEAVY suite
       (`pytest tests/ta_r4 -m r4_heavy`) full tests/m3 and tests/phase2/test_run_qtl_coloc.py, junit `$Q9/targeted_E_<suite>.xml`. Every failure must be
       a ledger-declared id already edited; else STOP.
    4. Commit `feat(ta-r4-W3f): final aggregation runs cross-purity under the job guard (15.9 R5)` + STATE.md.
       Record `E\t<shas>\t0`. Concatenate exactly `ledger_B.tsv ledger_C.tsv ledger_C2.tsv ledger_D.tsv ledger_E.tsv` (each must exist,
       possibly header-only) into `$Q9/ledger_15_9.tsv` (sorted, no duplicate id).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_kriging_all_fits_and_aggregation_guard.py tests/m3/test_source_freeze_pins.py -q -p no:cacheprovider && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import glob,xml.etree.ElementTree as E;fs=glob.glob('data/r4/tmp/w3f/q159/targeted_E_*.xml');assert len(fs)>=4,fs;import sys
for f in fs:
  r=E.parse(f).getroot();s=r if r.tag=='testsuite' else r.find('testsuite');assert int(s.get('tests'))>0 and int(s.get('failures'))+int(s.get('errors'))==0,f"</automated>
  </verify>
  <done>The approved (k) sentence is true of final aggregation; targeted suites green with only declared updates.</done>
</task>

<!-- ============================== RANGE F ============================== -->

<task type="auto">
  <name>Task 10 (Range F): draft the wording package (R1, R9 new; R8, Q7, Q16 replacements); dry run; Q-159WORD question</name>
  <files>(scratch only: $Q9/word_15_9/*, $Q9/word_15_9.py)</files>
  <action>
    1. `$Q9/word_15_9.py` writes each passage to `$Q9/word_15_9/<id>.txt` with `<id>.anchor` (unique DRAFT string it
       follows) or `<id>.old` (the exact unwrapped DRAFT string it replaces), and `word_15_9.sha256`. Numbers are read,
       never typed: priors from config/ta_r4/coloc_priors.yaml; 1,598,153 / 2,755 / 1,595,398 from
       manifests/sumstats_r4_orientation.tsv and eaf_qc_applied.tsv (assert total − absent == the printed denominator);
       COMPLEMENT_TOL imported from ta_r4.orientation_eaf; 109 / 12 / min size from manifests/purity_flip_measurement.tsv;
       20 = the number of distinct fits (kind json) in manifests/prelock_pilot_fits.tsv with set `A3_1kg_newcat`
       (counted, asserted == the fits purity_flip_measurement.tsv draws from).
       - R1 (new, in (f) after `p1 = p2 = 1×10⁻⁴ for every arm.`): coloc.abf (A1 rows, fallback_abf rows and the QTL
         fallback) replaces p1, p2 or p12 by 1/(n + 1) when n × p ≥ 1 for its variant count n (coloc 5.2.3), i.e. p1 and
         p2 from n = <N> variants, N found by calling `coloc:::adjust_prior(p1, n)` in $RS at the boundary (adjusts at
         N, not at N − 1; 10,000 at 1e-4 measured at planning); coloc.susie does not; so A1 and the SuSiE arms, and
         the QTL fallback and the QTL coloc.susie, can use different effective priors; every output records the
         requested and the effective priors.
       - R9 (new, in (k) after `such fits enter colocalization as method \`none\` rows (d).`): a production fit whose
         retry ladder ends without a fit is recorded as an early exit (`ladder_exhausted`, never an identity-LD fit),
         listed in E4 with that note, and enters colocalization as a method `none` row; a coloc.susie error is recorded
         as a method `none` row with its reason; both count in exact coverage. Trait-pair `none` rows are counted by
         reason in `row_drops` (n_none_fit_early_exit, n_none_coloc_susie_error); a QTL coloc.susie error appears in
         `qtl_rows` with none_status `coloc_susie_error` (aggregate_qtl_coloc.method_columns, :59-60). Table names are
         written exactly as run_aggregation.TABLES spells them.
       - Kriging orientation (only if the approved passage 4 would otherwise be ambiguous): one clause stating that the
         allele keys are in the summary statistics' REF:ALT orientation; otherwise none.
       - R8 (replace in passage 1): `30 of 1,595,398 rows` → the same count over "rows present in the variant catalog"
         (wording names the denominator; per-input denominators labelled the same way).
       - Q7 (replace in passage 1): `and those agree` → `and those agree within an allele-frequency difference of 0.1`.
       - Q16 (replace in (h)): `the 109 credible-set components of the 20 production-panel fits` → `the 109
         credible-set components with more than 100 members, in 12 of the 20 production-panel fits`.
       Forbidden words of test_amendment_text.py asserted absent; each passage is plain, no rationale.
    2. Dry run under a shell `trap` that restores `$Q9/nc_bak/DRAFT.pre_15_9.md` on EXIT/ERR: sha256 of the DRAFT before
       (`$Q9/word_15_9/draft_sha_before.txt`); copy; insert all passages in place (anchors / old strings asserted
       unique); run test_amendment_text.py, test_eaf_qc_disclosure.py, test_prelock_pilot_fits.py,
       test_sumstats_orient_draft.py, test_estimands.py → failing ids into `$Q9/word_15_9/expected_spec_updates.txt`
       (each with the string it pins); restore; sha256 after == before and `git diff --quiet` on the DRAFT.
    3. Write `$Q9/word_15_9/question.txt` (one line per <question>) and `$Q9/word_15_9/show.md` (each passage with its
       target clause, old text where replaced, sha256; the expected spec updates; the options in order). Record
       `F\t-\t0`; commit nothing except STATE.md's progress line (`docs(ta-r4-W3f): 15.9 wording drafted; Q-159WORD pending`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -s data/r4/tmp/w3f/q159/word_15_9/question.txt && test -s data/r4/tmp/w3f/q159/word_15_9/word_15_9.sha256 && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>All five passages drafted from measured values with sha256; dry-run spec-update set recorded; DRAFT untouched; question ready.</done>
</task>

<!-- ============================== RANGE G ============================== -->

<task type="checkpoint:human-action" gate="blocking">
  <name>Task 11 (Range G): STOP — Q-159WORD, Carter approves the wording once</name>
  <files>(none written by an executor; the orchestrator writes W3f-carter-15-9-Q-159WORD-reply-<date>.txt)</files>
  <what-built>Code for R1, R4, R5, R6, R9, kriging and the header (Ranges B-E, targeted suites green); five drafted DRAFT passages in $Q9/word_15_9/ with sha256 and the dry-run spec-update set.</what-built>
  <action>
    1. Return the checkpoint. The ORCHESTRATOR shows Carter `$Q9/word_15_9/show.md` once (each passage, its target
       clause, the old text it replaces, its sha256; the expected spec updates) and asks line 1 = `Question Q-159WORD
       (<date>): ` + `$Q9/word_15_9/question.txt`, options in this order, none labelled Recommended:
       1. Hold — do not insert
       2. Approve as written
       3. Reword (give the wording)
       4. Other
    2. This stops even under --auto / yolo / --chain; an automatic first-option pick is `Hold`, which inserts nothing.
       No executor selects, writes a reply file, or edits anything here.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md && test -s data/r4/tmp/w3f/q159/word_15_9/question.txt</automated>
  </verify>
  <done>The question is presented once; no executor wrote a reply; the DRAFT is unchanged.</done>
  <resume-signal>Orchestrator writes $P/W3f-carter-15-9-Q-159WORD-reply-<YYYY-MM-DD>.txt (line 1 as asked; line 2 `Carter reply (verbatim, selected option): <label or text>`) and states its sha256 in the Range H resume message. `Approve as written` → Range H. `Hold` → nothing follows until Carter re-decides. `Reword` / `Other` → a new Range F round with his text, then this STOP again; never an executor edit.</resume-signal>
</task>

<!-- ============================== RANGE H ============================== -->

<task type="auto" tdd="true">
  <name>Task 12 (Range H): gate Q-159WORD; DEC; insert byte for byte; test W; declared spec updates; DRAFT (m)/Pre-Paste</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159WORD-reply-<date>.txt, .planning/DECISIONS.md, .planning/amendments/osf-amendment-r4-DRAFT.md, tests/ta_r4/test_prelock_disclosure_15_9.py, tests/ta_r4/test_eaf_qc_disclosure.py, tests/ta_r4/test_prelock_pilot_fits.py, .planning/STATE.md</files>
  <behavior>
    - Test W (`test_draft_15_9_disclosures_match_code_and_manifests`, quick): each of the five passages appears exactly once (wraps joined) at its anchor / in place of its old string; the old strings of R8 / Q7 / Q16 are absent; every number re-derived as Task 10 reads it; the R1 threshold N is derived by calling `coloc:::adjust_prior(p1, N)` and `(p1, N − 1)` in $RS (adjusts at N, not at N − 1), never by re-deriving the formula; the tolerance equals orientation_eaf.COMPLEMENT_TOL; every table name the passages cite (backticked) is in run_aggregation.TABLES and every column name cited (n_none_*, none_status) is produced by the code (estimands row_drop_table / aggregate_qtl_coloc.method_columns, checked on the Range E fixtures); RED before insertion, GREEN after
  </behavior>
  <action>
    1. Gate: resume-message sha256 == `sha256sum` of the reply, else STOP; 2 lines; line 1 == `Question Q-159WORD (<date>): ` +
       question.txt; line 2 == the Approve label, else STOP with nothing inserted. Add the QID to gate_159.sh (2-line
       mode, NCs exit 2). DEC `DEC-<date>-ta-r4-draft-15-9-wording` quoting the reply by `cat`. Commit reply + DECISIONS.md.
    2. Test W RED → `$Q9/red_12.txt`. Insert with `$Q9/insert_15_9.py` (each passage's unwrapped sha256 == word_15_9.sha256
       before and after; anchors / old strings unique). The failing ids must equal expected_spec_updates.txt, else STOP;
       apply exactly those updates (only the pinned strings change) → `$Q9/ledger_H.tsv`. Test W, test_amendment_text.py,
       test_eaf_qc_disclosure.py, test_prelock_pilot_fits.py, test_sumstats_orient_draft.py green.
    3. NCs on the DRAFT in place (sha256 restore): Q7 tolerance `0.1` → `0.2` → test W fails; Q16 old string restored →
       test W fails; R1 threshold printed as N − 1 → test W fails; `row_drops` renamed `row_drop` in the passage → test W fails (`$Q9/nc_12.txt`).
    4. DRAFT (m) gains the 15.9 code commits with short labels (ladder-none + kriging keys (D-28 lift); effective priors
       and coloc error rows; corename guard; round-trip readers; fit inventory; kriging all-fit table; aggregation under
       the guard); the Pre-Paste gains RESOLVED rows for the 10 items (commit + plan). One script, old strings unique;
       test_amendment_text.py green with its negative control.
    5. Commit `docs(ta-r4-W3f): DRAFT 15.9 disclosures in Carter's approved wording (Q-159WORD); (m)/Pre-Paste` — explicit
       paths + STATE.md. Record `H\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159/gate_159.sh && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_prelock_disclosure_15_9.py tests/ta_r4/test_amendment_text.py tests/ta_r4/test_eaf_qc_disclosure.py tests/ta_r4/test_prelock_pilot_fits.py -q -p no:cacheprovider -k "not rederive"</automated>
  </verify>
  <done>Approved passages inserted byte for byte; test W green with NCs; declared updates exactly the dry-run set; (m)/Pre-Paste current.</done>
</task>

<!-- ============================== RANGE I ============================== -->

<task type="auto">
  <name>Task 13 (Range I): brief-blind Codex review of the changed code and text; bank; dispositions</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md, .planning/amendments/osf-amendment-r4-DRAFT.md (DRAFT-text fixes only, outside approved passages)</files>
  <action>
    1. Invocation as 15.8g (header of ta-r4-W3f-15-8-AMENDMENT-REVIEW-as-received.md: `codex exec --skip-git-repo-check
       --sandbox read-only -m gpt-6.1-sol -`, codex-cli 0.166.0, from the repo root; memory reference_codex_cli_for_gsd_review).
       Prompt `$Q9/codex_prompt.md` = `$Q8/codex_prompt.md`'s prefix before its extract (assert byte-equal) + the new
       extract (`ta_r4.extract_paste_block`) + `$Q8`'s suffix (byte-equal) + ONE appended line
       `Files changed since the previous review: <git diff --name-only $(cat $Q9/start_15_9.txt) HEAD -- src config, space-separated>`.
       Nothing else (no plan, LOG, SUMMARY, finding list, decision text). On CLI failure retry once with the model the
       account cache lists; a second failure is STOP (never skipped).
    2. Bank: 3-line header (date + HEAD, command, prompt sha256); output verbatim with sha256 and byte count == raw
       stdout; disposition table: finding → verified at HEAD file:line → CONFIRMED / PARTLY / REFUTED → "DRAFT fixed" /
       "rejected with evidence" / "OPEN for Carter (needs code)" / "OPEN for Carter (approved wording)"; rows == findings.
    3. DRAFT-text fixes only, never inside an approved passage (re-assert every 15.8 and 15.9 passage sha256); test W,
       test C and test_amendment_text.py green. A finding needing code is OPEN (HANDOFF key W3f159_*), not fixed here.
    4. Commit `docs(ta-r4-W3f): 15.9 brief-blind review banked; dispositions` + STATE.md. Record `I\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test "$(cat data/r4/tmp/w3f/q159/codex_rc.txt)" = 0 && test -s .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_prelock_disclosure_15_9.py tests/ta_r4/test_amendment_text.py -q -p no:cacheprovider</automated>
  </verify>
  <done>Review banked byte for byte; every finding verified and dispositioned; approved passages untouched.</done>
</task>

<!-- ============================== RANGE J ============================== -->

<task type="auto">
  <name>Task 14 (Range J): the single 15.9 FULL under Slurm; per-id reconciliation vs full_15_8g.xml</name>
  <files>(scratch only: $Q9/full_15_9.xml, $Q9/check_15_9.py, $Q9/reconcile_15_9.txt)</files>
  <action>
    1. `sbatch -p compute -A clintonlab_cpu -q normal --constraint=cascadelake --mem=160G -t 9:00:00 $Q9/close.sh 15_9`
       (15.8g: 4:02:59, MaxRSS 100.1 GiB; T = 2 × that, rounded up; if T > `sacctmgr show qos normal format=MaxWall`, use
       MaxWall). Record job id, node, HEAD, elapsed, MaxRSS. OUT_OF_MEMORY or TIMEOUT: resubmit once with --mem=192G or
       MaxWall (recorded); a second failure = STOP. Nothing commits while it runs.
    2. Rebuild `$Q9/ledger_15_9.tsv` from the explicit list `ledger_B.tsv ledger_C.tsv ledger_C2.tsv ledger_D.tsv
       ledger_E.tsv ledger_H.tsv` (each must exist; a missing file = STOP) and assert it contains the Task 9 version.
       `$Q9/check_15_9.py` (from `$Q8/check_15_8g.py`): against `$Q8/full_15_8g.xml` (totals read from the file):
       removed == ledger renames (expected none); added == ledger `new` ids, each passed; ledger `declared` ids passed →
       passed (or added if new); every other id identical outcome; 0 failed; totals == base + N_new. Checker NCs:
       full_15_8g.xml given as the new file fails; a ledger copy with one new id removed fails. Arithmetic line to
       `$Q9/reconcile_15_9.txt`. Any miss = STOP; no close records.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159/check_15_9.py && grep -q "CHECK PASS" data/r4/tmp/w3f/q159/reconcile_15_9.txt</automated>
  </verify>
  <done>One FULL, reconciled per id against full_15_8g.xml with the arithmetic recorded.</done>
</task>

<!-- ============================== RANGE K ============================== -->

<task type="auto">
  <name>Task 15 (Range K): records — HANDOFF, W4a depends_on, PLAN-INDEX, LOG, STATE, SUMMARY; commit (no push)</name>
  <files>.planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-prelock-fixups-SUMMARY.md</files>
  <action>
    1. HANDOFF via `$Q9/handoff_15_9.py` (pattern `$Q8/handoff_15_8g.py`; copy to `$Q9/HANDOFF.pre_15_9.json` first):
       each of the 10 keys → `RESOLVED <date> (15.9, commit <sha>, Carter <label or "no decision needed">)`, old text
       under `<key>_PRE_15_9`; review OPEN items added as `W3f159_*`; `suite_baselines_ta_r4_latest` = the FULL counts
       (old under `_PRE_15_9`); `ta_r4_w3f_15_9_progress` {status, commits per range, full, review, open_for_carter};
       `w4a_checkpoint.read_first` gains the 15.9 review file; `next_step_2026_12_01_decisions` is corrected (the reply
       files were committed at 5c2bc705, not untracked; old text under `next_step_2026_12_01_decisions_PRE_15_9`); `resume_on_reconnect` rewritten (NEXT = W4a-T3 lock
       presentation, or the W3f159_* OPEN items first; NOT PUSHED; locked false; n_regions_min 7). Assert key count ==
       before + added and every pre-existing string value still present.
    2. W4a PLAN frontmatter `depends_on: ["ta-r4-W3f-15-9-prelock-fixups"]`; the one-line `git diff` goes in the LOG.
    3. PLAN-INDEX 15.9 row → COMPLETE (commits, review counts, FULL arithmetic); the 15.9 paragraph's last sentence says
       W4a depends on 15.9. LOG entry (ranges, ledger, reconcile line, OPEN keys). STATE ★ RESUME HERE — LATEST ★ block:
       NEXT = W4a-T3 lock presentation (or OPEN items first); NOT PUSHED; prior block marked SUPERSEDED. SUMMARY with
       `## Commits`, `## Declared spec updates`, `## New test ids` (junit form, from the ledger), `## Deviations`,
       `## OPEN for Carter`, and the statement that no pilot or production fit ran and fit numbers reproduce.
    4. PINS green; `git fsck --connectivity-only`; commit `docs(ta-r4-W3f): 15.9 close — 10 pre-lock items resolved,
       review banked, FULL reconciled, W4a depends_on (no push)` — explicit paths. No push.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && head -8 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md | grep -qF 'depends_on: ["ta-r4-W3f-15-9-prelock-fixups"]' && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import json,yaml;b=json.load(open('.planning/HANDOFF.json'))['w4a_checkpoint']['production_blockers'];K='W3f158g_R1_effective_priors W3f158g_R4_numeric_readers W3f158g_R5_guard_scope W3f158g_R6_fit_inventory W3f158g_R8_denominator_label W3f158g_R9_failure_policy W3f158g_Q7_agree_tolerance W3f158g_Q16_purity_109_scope W3f158g_cs_cross_purity_header W3f158f4_kriging_all_fits_reporting'.split();assert all(b[k].startswith('RESOLVED') and k+'_PRE_15_9' in b for k in K),[k for k in K if not b[k].startswith('RESOLVED')];d=yaml.safe_load(open('config/ta_r4/decision_rules.yaml'));assert d['locked'] is False" && test -z "$(git status --porcelain -- .planning/HANDOFF.json .planning/STATE.md)"</automated>
  </verify>
  <done>The 10 items are RESOLVED with commit shas; W4a depends on 15.9; resume records point at the W4a-T3 lock presentation; nothing pushed.</done>
</task>

</tasks>

<threat_model>
## Trust Boundaries
| Boundary | Description |
|----------|-------------|
| Carter's replies → code / DRAFT | decisions bind by sha256-gated reply files; the executor never writes a reply |
| frozen producer → fits | run_susie_rss.R change must not move any fit number |
| text readers → thresholds | a parse error can flip a boundary call |
| internal records → public text | only a brief-blind reviewer reading code catches a mis-specified claim |

## STRIDE Threat Register
| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-r4-159-01 | Spoofing | Q-159BATCH1/2, Q-159WORD replies | mitigate | gate_159.sh sha256 pins, whole-line label asserts, staging cmp, NCs exit 2 |
| T-r4-159-02 | Tampering | run_susie_rss.R fit numbers | mitigate | Task 3 old-vs-new on every fixture: JSON equal except two fields, RDS identical(), default path byte-identical; R_CODE_REF re-pin with NC |
| T-r4-159-03 | Tampering | silent identity on ladder exhaustion | mitigate | ladder_exhausted early exit; validator still runs every LD check and rejects identity shapes (T-B1/T-B2) |
| T-r4-159-04 | Tampering | shrinking denominators | mitigate | frozen expected_fits.tsv; FINAL exit 3 on missing/extra JSON or missing RDS (T-D4) |
| T-r4-159-05 | Tampering | boundary calls via parse | mitigate | round_trip at every yes-reader (T-D1/T-D2) with NCs |
| T-r4-159-06 | Elevation | aggregation outside the guard | mitigate | guard per fit arm before Rscript on the guarded env; corename refused (T-C6, T-E5/E6) |
| T-r4-159-07 | Repudiation | review provenance | mitigate | prompt/output sha256; banked block == raw stdout; prefix/suffix byte-equal to 15.8g |
| T-r4-159-08 | Tampering | silent test loss | mitigate | per-id reconciliation vs full_15_8g.xml from the ledger; checker NCs |
| T-r4-159-09 | Information disclosure | push / OSF | accept | none in 15.9 |
</threat_model>

<verification>
- gate_159.sh passes for Q-159BATCH1, Q-159BATCH2, Q-159WORD; NCs exit 2.
- Task 3 reproduction table all true; PINS green after the re-pin.
- New tests RED then GREEN with NCs; declared updates == the ledger; targeted suites green.
- Wording inserted only after `Approve as written`, sha256-verified.
- Review banked; FULL reconciled (check_15_9.py CHECK PASS).
- HANDOFF 10 keys RESOLVED; W4a depends_on 15.9; decision_rules.yaml locked false; n_regions_min 7; nothing pushed.
</verification>

<success_criteria>
- Every one of the 10 pre-lock items is resolved in code or approved text as Carter decided, with tests that fail
  without the fix.
- No fit number moves; no pilot or production fit runs.
- One FULL reconciled per id; one fresh brief-blind review banked.
- W4a-T3 lock presentation is next (or the review's OPEN items for Carter).
</success_criteria>

<output>
After completion, create `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9-prelock-fixups-SUMMARY.md`
</output>
