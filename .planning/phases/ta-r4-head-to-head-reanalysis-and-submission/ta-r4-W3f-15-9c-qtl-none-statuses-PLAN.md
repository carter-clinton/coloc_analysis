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
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md   # tracked since 83a867a2; Range A commits this revision 5
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-1.md   # Range A commits (untracked today)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-2.md   # Range A commits (untracked today)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-3.md   # Range A commits (untracked today)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-4.md   # Range A commits (untracked today)
  - .planning/DECISIONS.md
  - .planning/HANDOFF.json            # Range A (remaining push-state sites, status / resume) and Range F (close); always json indent=1, ensure_ascii=False, trailing newline
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md   # Range A: one CORRECTED note on the push line (insertion only)
  # (the Q-159C decision file W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt was committed by the orchestrator in 83a867a2; Range A only gates its committed blob)
  # Range B (measurement code OUTSIDE r4_lock_gate.LOCKED_PATHS; no production code changes)
  - src/python/prelock_tools/__init__.py                                   # NEW (empty)
  - src/python/prelock_tools/measure_qtl_none_statuses.py                  # NEW
  - src/snakemake/scripts/prelock_tools/stop_before_fit_profile.R          # NEW (R_PROFILE stub; inert unless its env flag is set; fails closed)
  - src/snakemake/scripts/prelock_tools/write_names_standin_fit.R          # NEW
  - tests/ta_r4/test_stop_before_fit_profile.py                            # NEW (Task 2a: profile, capture, stand-in writer)
  - tests/ta_r4/test_measure_qtl_none_statuses.py                          # NEW (Task 2b: module)
  - tests/ta_r4/fixtures/qtl_prefit.py                                     # NEW fixture builder (Task 2a; extended in 2b)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/qtl_none_status_counts.tsv   # NEW, measured counts (committed)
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
    - "gate_159c.sh passes for the committed Q-159C decision blob (sha256 db056536…02a1, 7 lines, line 4 and line 7 asserted whole; blob unchanged since 83a867a2) and the 15.9b follow-ups record (sha256 957f747f…aec6, 14 lines, line 4 asserted whole) before any edit; NCs MUTATE / LABEL / SHA exit 2"
    - "Carter's decision is implemented as decided: qtl_susie_failed, qtl_dataset_invalid and too_few_snps stay method `none`; no file under r4_lock_gate.LOCKED_PATHS changes between the plan's start and its end (git diff over `python -m ta_r4.r4_lock_gate paths` empty); manifests/prelock_pilot_fits.tsv unchanged"
    - "Push records: 83a867a2's correction is asserted present (HANDOFF *_PRE_15_9c_close keys; the 15.9b STATE block reads SUPERSEDED); `git ls-remote` sha recorded and da5c19e2 an ancestor of it; the three remaining stale sites (HANDOFF ta_r4_w3f_15_9_progress.pushed, ta_r4_w3f_15_9b_progress_2026_12_04.pushed, 15.9b SUMMARY push line) corrected with old text kept; HANDOFF status / resume say 15.9c executing"
    - "The stop-before-fit harness fails closed: the profile acts only on an exact script path (CURRENT_SCRIPT or LEGACY_SCRIPT for susie_rss, run_qtl_coloc.R for runsusie) and exits 98 on any mismatch or on a stub that did not install; when armed it prints `R4_STOP_ARMED <mode> <script>` and, after the verified install, `R4_STOP_INSTALLED <pkg>::<fn>` to stderr, and capture / runner write ABORT for any run (rc 0, rc 1, LD_JOIN_FATAL, 97) missing either line; capture / runner strip every inherited `R4_STOP_*` variable (incl. `R4_STOP_TEST_*`) before setting their own; an RJ canary on fixtures with the production argv shapes (Task 3 step 1b) shows rc 97 + both lines + no sentinel + no fit output for CURRENT_SCRIPT, LEGACY_SCRIPT and run_qtl_coloc.R, and rc 98 on a mismatch, before any real-data run; the injected runner refuses any argv whose script is not run_qtl_group_r4.QTL_SCRIPT; any output or status that implies a fit ran (fit RDS with a fit, status success / no_qtl_cs / no_gwas_cs / coloc_susie_error / qtl_susie_failed) aborts the whole array; tests cover the legacy script and NCs cover mismatch, install failure and a missing armed line"
    - "No SuSiE call executes on real data on any path (stubs replace susieR::susie_rss / coloc::runsusie before their first call; sentinel-based tests; fail-closed NCs); data/r4/results listing unchanged"
    - "The stand-ins are shown faithful before counts are used: F1 (legacy script; comparability from named provenance sources — script sha via manifests/legacy_code_sha256.tsv at the receipt git_sha, input hashes, LD sha256, policy, regions_csv; an un-annotated or early-exit fit is `not comparable (no names)`) ≥ 1 comparable PASS per EUR trait, 0 mismatches; F4 (CURRENT_SCRIPT, pilot fits) blocking whenever ≥ 1 fit is comparable, else one NONE_COMPARABLE record; F2 (real vs stand-in, pre-declared sample) all PASS; F3 every row PASS; the F1 / F4 names comparator and the F2 doc comparator each fail their NC"
    - "manifests/qtl_none_status_counts.tsv: per arm (labelled production: QTL_A3, QTL_A2; repro: QTL_legacy), outcome and reason, counts whose per-arm total == the 116,550 rows of config/ta_r4/qtl_manifest.tsv (each qtl_row_id once); static empty-QTL count == measured; check S (static panel branch == LD / hard-fail reason) holds over every measured row that passed the overlap check (the overlap exit precedes every LD-panel exit in run_qtl_coloc.R); qtl_susie_failed recorded as not measurable before the fits with reached_runsusie as its upper bound. If the cost STOP fires, the pre-declared fallback is used and labelled `# mode fallback`: only `empty_qtl` and `gwas_unnamed` are exact per row; other rows of a region whose panel branch yields too_few_snps are `too_few_snps` / `fit_qtl_overlap_or_<ld reason>` (outcome exact, reason not separable); other rows of a region whose panel branch is a hard failure are `too_few_snps_or_hard_fail` (a bound, not measured); every other row is `not_measured`"
    - "(l) wording for all three statuses drafted by script from code behaviour and the committed counts, audited by a fresh read-only agent, shown to Carter ONCE at the blocking STOP Q-159CWORD with the counts and the option to revisit Q-159C (`Revisit` → plan STOPs)"
    - "After `Approve as written`: passage inserted byte for byte; test W3 green with NCs; passages_15_9c_check.py PASS; DRAFT not in LOCKED_PATHS (asserted, unchanged)"
    - "One FULL reconciled per id against data/r4/tmp/w3f/q159/full_15_9.xml (2,997 = 2,944 P / 53 S / 0 F) with ledgers B and D2; diff scope ⊆ this plan; HANDOFF W3f159c_qtl_none_statuses RESOLVED with W3f159c_qtl_none_statuses_PRE_15_9c; no push, OSF, lock or fit; config/ta_r4/*.yaml locked: false; confirmatory.n_regions_min 7"
  artifacts:
    - path: "src/python/prelock_tools/measure_qtl_none_statuses.py"
      provides: "argv builders, stand-in fits, fail-closed runner, per-row measurement through run_qtl_group_r4.run_row, classification, static checks, summary"
    - path: "src/snakemake/scripts/prelock_tools/stop_before_fit_profile.R"
      provides: "env-gated, exact-path, verified-install stubs for susieR::susie_rss (names capture) and coloc::runsusie (marker)"
    - path: "tests/ta_r4/test_stop_before_fit_profile.py"
      provides: "inertness, armed / installed lines, runsusie stub, capture (current + legacy script), fail-closed tests (Task 2a)"
    - path: "tests/ta_r4/test_measure_qtl_none_statuses.py"
      provides: "branch fidelity (incl. overlap-before-LD), stand-in, argv / env / runner, tripwire, write-guard, comparators, summary / S / fallback tests (Task 2b)"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/qtl_none_status_counts.tsv"
      provides: "the measured counts the DRAFT and Carter see"
    - path: "tests/ta_r4/test_prelock_disclosure_15_9c.py"
      provides: "test W3 (passage present, names and numbers == code / manifest)"
  key_links:
    - from: "prelock_tools.measure_qtl_none_statuses.measure_group"
      to: "ta_r4.run_qtl_group_r4.run_row"
      via: "run= injection that accepts only QTL_SCRIPT argv, rewrites only --gwas-fit (QTL_A3/QTL_A2) and adds the profile env"
      pattern: "run_row\\("
    - from: "prelock_tools.measure_qtl_none_statuses.capture_argv"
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
decision on the 15.9c question (W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt, committed 83a867a2: "it stays
none"): QTL rows with status `qtl_susie_failed`, `qtl_dataset_invalid` and `too_few_snps` stay method `none`. They
are not disclosed yet. 15.9c (1) measures how often each status occurs without any SuSiE fit; (2) shows Carter the
counts with the (l) wording, where he may revisit his answer; (3) inserts the approved (l) disclosure. No production
code changes; the measurement code lives outside the locked tree. One FULL. No push.

Range letters follow the planning brief. Range C (conditional code for "fail the job") is ABSENT: Carter decided
"it stays none". If he revisits at Q-159CWORD, this plan STOPs and a new plan is written.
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
| A | 1 | gate (Q-159C blob, follow-ups), remaining push-state sites, status "15.9c executing", DEC, plan commit | gate only |
| B | 2a, 2b, 3, 4 | 2a profile + capture + stand-in writer (TDD); 2b measurement module (TDD); 3 RJ canary, real-data fidelity + costing; 4 full measurement or pre-declared fallback, counts manifest | targeted (junit) per task, QUICK + check_B |
| (C) | — | absent (Carter: "it stays none") | — |
| D | 5, 6, 7 | (l) wording + dry run; independent audit (orchestrator spawns the auditor); STOP Q-159CWORD | dry run |
| D2 | 8 | reply gate, DRAFT insertion, test W3, passages check | wording tests + QUICK + check_D2 |
| E | 9 | single FULL + diff-scope / locked-tree check | FULL |
| F | 10 | close records | PINS |
</execution_model>

<question>
Gated decision records (orchestrator-written; gated in Range A; never written, edited or re-asked by an executor):
- `W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt` (Q-159C; committed 83a867a2). Gate on the COMMITTED BLOB
  (`git show HEAD:<path> | sha256sum`) and assert `git diff --quiet 83a867a2 HEAD -- <path>`. 7 lines, sha256
  `db056536a2b791825ceb5de1343bb1347b1573b97cfefb6a06ed88708fcd02a1`. Asserted whole (`grep -qxF`, once each):
  line 4 `Carter's reply (verbatim, typed in person in the main session): "it stays none"`; line 7 (`tail -n 1`)
  `Consequence: no code change for qtl_susie_failed; all three statuses (qtl_susie_failed, qtl_dataset_invalid,
  too_few_snps) stay method \`none\` and are disclosed in DRAFT clause (l).` (the gate reads line 7 with `sed -n 7p`
  of the blob only AFTER the sha256 check, then asserts it whole).
- `W3f-carter-15-9b-followups-decided-2026-12-04.txt` (b8fb6375), 14 lines, sha256
  `957f747ff08ceb16546bb14f964dd624418941392c533e9a8a44b0956bb7aec6`; line 4 asserted whole:
  `Carter's reply (verbatim): "go with thewe recommendations. i agree"` (typo is Carter's; keep it).
Both use the gate's new **decision-record mode** (N lines, a fixed list of asserted lines; distinct from 15.9b's
multi-Q mode and 2-line mode); its GATE_NC_LABEL replaces the asserted line-4 text.

Q-159CWORD (Range D, Task 7) — the ONLY question of this plan; gate **2-line mode**. Line 1
`Question Q-159CWORD (<YYYY-MM-DD>): ` + `$QC/word_15_9c/question.txt`; options in this order, none Recommended:
1. `Hold — do not insert`  2. `Approve as written`  3. `Reword (give the wording)`
4. `Revisit Q-159C: qtl_susie_failed fails the job`  5. `Other`.
2-line reply file `W3f-carter-15-9c-Q-159CWORD-reply-<date>.txt`, written by the ORCHESTRATOR only after Carter
answers in person (the auto-mode classifier refuses delegated reply files; the away-delegation rule does NOT apply);
sha256 stated in the Range D2 resume message. Proceed only on line 2 ==
`Carter reply (verbatim, selected option): Approve as written`. Revisit → STOP; the orchestrator plans anew.

Not re-asked, ever: Q-159REV, Q-159REVINT, Q-159REVWORD, Q-159REVQ, Q-159C.
</question>

<context>
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-1.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-2.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-3.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-4.md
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
  `RJ` = the production job env's Rscript, resolved in Range A through `ta_r4.conda_job_env` / `bin/r4_fire.sh`
  (15.9b measured `…/smk_job_envs/ta_r4/516ec2091adc39b232503aaa1cee4352_/bin/Rscript`; the env has no
  `lib/R/etc/Rprofile.site`) and recorded in `$QC/rj.txt`. Real-data measurement runs under RJ (PATH prefixed with its
  bin). **No `/rs1/researchers`, `/share/clintonlab` or `/gpfs_common` literal in any new committed file**: RJ / PY /
  repo root are passed by CLI argument or env var (tests/ta_r4/test_storage_on_rs1.py BANNED_LITERALS policy, applied
  to the new files too even though that test scans only the ta_r4 dirs).
  pytest only from smoke_dev, `python -B -m pytest … -p no:cacheprovider`.
- Slurm: `sbatch -p compute -A clintonlab_cpu -q normal -t <T> --mem=<M> [--constraint=cascadelake --array=…]`;
  EVERY sbatch has `-t` and `--mem`. Measured limits (Range A re-reads them read-only into `$QC/qos.txt`):
  MaxArraySize 1001 (array indices ≤ 1000), MaxSubmitPU 1000 jobs per user. Any array: ≤ 900 tasks per submission
  (headroom for other jobs), submitted sequentially (the next only when `squeue -u $USER | wc -l` allows it).
- TDD: each new assertion RED first (`$QC/red_<task>.txt`), then GREEN, with an NC seen to fail (`$QC/nc_<task>.txt`).
  Pin behaviour (return value, exit code, bytes, files written), never grep of source. In-place NCs: copy to
  `$QC/nc_bak/`, sha256 before, restore, sha256 equal after. Python NCs in a fresh `python -B` or by compile().
- Ledgers: `$QC/ledger_<range>.tsv` (`kind\tjunit_id\treason`; kind new / declared / rename). Re-declaration rule as
  15.9b: an id already in `$Q9/ledger_15_9.tsv` keeps its first kind, is not re-entered, and is listed in
  `$QC/redeclared_<range>.tsv`. Per-range `$QC/check_<range>.py` from `$QB/check_Q2.py`, re-based on
  `$Q9/full_15_9.xml` (2,997 ids) with this plan's ledgers only; duplicate-id assertion kept. Suite results read from
  junit XML (tests > 0, failures + errors == 0).
- HANDOFF.json is always written with `json.dump(h, fh, indent=1, ensure_ascii=False)` + a trailing newline (43f325c8
  format); after each write, `git diff --stat` shows only the intended keys' lines changed (no whole-file reflow).
- Commits: explicit paths only (never `git add .` / `-A`; never `.planning/config.json`; never the two deleted
  `data/processed/mtag/AFR/AFR_STROKE_MAX_FDR_ABOVE_THRESHOLD.md` / `data/processed/mtcojo/AFR/AFR_LD_INSUFFICIENT_FOR_MTCOJO.md`);
  `git fsck --connectivity-only` before each; on "invalid object" / "Error building trees" follow memory
  reference_gpfs_git_object_store_loss (restore from the origin mirror, re-add the same paths), never `git reset`;
  unrecovered = STOP. Never push (push only on Carter's own word, relayed by the orchestrator; not in this plan).
- Cite code by quote + unique context, never by line number alone.
- Forbidden: any SuSiE call on real data (no GWAS fit, no QTL fit, no pilot, no production fire); any new file under
  data/r4/results; any change to manifests/prelock_pilot_fits.tsv; any change under r4_lock_gate.LOCKED_PATHS; OSF;
  push; lock; edits to config/ta_r4/*.yaml (locked: false; confirmatory.n_regions_min 7); an executor writing or editing
  a Carter reply / decision file; re-asking an answered question. Fixture fits inside tests (synthetic data, as
  existing tests already do) are allowed; they are not pilot or production fits.
- Keep edits simple; rationale in commit messages, not in code or DRAFT prose.

**Facts measured at HEAD 43f325c8 (2026-12-05; Range A re-measures into `$QC/citations_15_9c.tsv`).**
- Git: HEAD == origin/m3-W2-aou-deltas == 43f325c8 (83a867a2 = 15.9c session close: plan + Q-159C decision file
  committed, HANDOFF headline / status / resume_on_reconnect corrected with old values under `headline_PRE_15_9c_close`,
  `status_PRE_15_9c_close`, `resume_on_reconnect_PRE_15_9c_close`, and the 15.9b STATE block headed
  `## (SUPERSEDED 2026-12-04 17:50 EST by the block above)`; 43f325c8 = HANDOFF one-space indent restored).
- Remaining stale push text: HANDOFF `ta_r4_w3f_15_9_progress.pushed` = "origin/m3-W2-aou-deltas at b7488ec3; the
  Range K records commit is NOT pushed"; `ta_r4_w3f_15_9b_progress_2026_12_04.pushed` = "origin/m3-W2-aou-deltas at
  b7488ec3 (old text under …_PRE_15_9); Range K commit NOT pushed"; ta-r4-W3f-15-9b-review-followon-SUMMARY.md line
  starting "On m3-W2-aou-deltas. Pushed to origin through b7488ec3 before Range K; the Range K records commit is NOT
  pushed." HANDOFF `status` = "15.9b COMPLETE and pushed; 15.9c plan drafted (unchecked); NEXT plan-check 15.9c".
- arms.py: `CURRENT_SCRIPT = "src/legacy/region_analysis/scripts/run_susie_rss.R"`;
  `LEGACY_SCRIPT = "data/r4/legacy_code/run_susie_rss_3dd76df.R"` (repro_routeL's script: its file name does NOT contain
  "run_susie_rss.R"); `arm_stage(arm)`: A3_1kg / A2_identity production, repro_routeL repro. ta_r4_qtl.smk header:
  "QTL_A3 in A3_1kg, QTL_A2 in A2_identity: production, gated; QTL_legacy in repro_routeL: repro".
- run_qtl_coloc.R (all three QTL arms call it via `run_qtl_group_r4.qtl_command`), statuses written by
  `write_status_json(...)` then `quit(status = 0)`, in this order: `"QTL sumstats file is empty"` (too_few_snps);
  `"Cannot extract SNP names from GWAS fit"` (too_few_snps; a GWAS fit RDS without `colnames(alpha)` / `names(pip)`,
  e.g. an early-exit RDS `list(status = "too_many_variants", …)`); `sprintf("Only %d overlapping SNPs (need >= 50)", …)`
  (too_few_snps); LD: `"LD matrix has no row/col names and no variants metadata"`, `"LD rownames length %d != nrow %d"`,
  `"LD matrix has no row/col names"`, `"LD .rds has unexpected class: %s"` (too_few_snps); under `--ld-allele-join
  true` an identity panel is `ld_join_stop("use_identity_under_gate", …)` (hard failure, not in
  run_qtl_group_r4.BELOW_FLOOR → `ROW FAILED`); below-floor bridging `LD_JOIN_FATAL reason=panel_bridge_below_threshold`
  / `qtl_orient_below_threshold` (BELOW_FLOOR → method none, status `ld_join_fatal:<reason>`; already disclosed in (l)
  "Rows below the 50-variant bridge floor are kept with method `none`."); off the gate `"Only %d SNPs after LD
  intersection (need >= 50)"` (too_few_snps); `coloc::check_dataset(qtl_data, req = "LD")` error →
  `write_status_json("qtl_dataset_invalid", conditionMessage(e))`; then `coloc::runsusie` (first call before the
  retry) → `write_status_json("qtl_susie_failed", "runsusie() failed after retry with max_iter=200")`. `library(coloc)`
  and `library(susieR)` at the top. Before runsusie the script reads only the GWAS fit's class and
  colnames(alpha) / names(pip); `$sets` is read after (checker-verified). **The overlap exit precedes every LD-panel exit**: `if (n_snps_overlap < 50) {`
  / `sprintf("Only %d overlapping SNPs (need >= 50)", n_snps_overlap))` comes before `ld_obj <- readRDS(opt$ld_matrix)`,
  `use_identity <- isTRUE(ld_obj$use_identity) || is.null(ld_obj$R)`, `ld_join_stop("use_identity_under_gate",`, the
  no-names / rownames / class exits and the catalog / bridge `ld_join_stop`s. So a row with overlap < 50 is
  `too_few_snps` "Only … overlapping SNPs" whatever its panel (plan-check 2 B1). run_susie_rss.R and LEGACY_SCRIPT both
  `library(susieR)` at the top; run_qtl_coloc.R `library(coloc)` and `library(susieR)` at the top.
- coloc 5.2.3 `check_dataset` stops on: NA in a recognised element (beta, varbeta, MAF, snp, position, N, type, sdY,
  LD), duplicated snp, MAF ≤ 0 or ≥ 1, length mismatch, LD not square / dimnames mismatch / SNPs missing from LD. All
  pre-fit.
- run_qtl_group_r4: `QTL_SCRIPT = "src/snakemake/scripts/run_qtl_coloc.R"`; run_row:
  `Path(odir, f"{rid}.json").unlink(missing_ok=True)`; `p = run(argv, capture_output=True, text=True)`; non-zero rc
  without a BELOW_FLOOR `LD_JOIN_FATAL` → `ROW FAILED`, `return None`; rc 0 → `success` / NO_CS (then a second `run`
  call with the run_coloc_pair_r4.R qtl_abf argv) / else `doc["method"] = "none"` (status kept →
  aggregate_qtl_coloc.method_columns none_status). `run`, odir and tmpdir are injectable.
- run_coloc_pair_r4.R `qtl_bridge` too_few_snps reasons are reached only from `qtl_abf_main` after a NO_CS status;
  non-ok → `fail("BRIDGE", …)` (hard failure). Not a none-row source; not measured.
- run_susie_rss.R (CURRENT_SCRIPT) names the fit after the fit: `snp_names <- if ("SNP_ID" %in% names(subset) &&
  !all(is.na(subset$SNP_ID))) { ifelse(is.na(subset$SNP_ID) | subset$SNP_ID == "", sprintf("%s:%s", subset$CHR,
  subset$POS), as.character(subset$SNP_ID)) } else {…}`, then `snp_names <- make.unique(snp_names)` and
  `coloc:::annotate_susie(fit, snp_names, R)`. `subset` is unchanged between the first `do.call(susieR::susie_rss,
  args)` and that naming, and before that call the script writes only `--output` and its derived files
  (checker-verified). LEGACY_SCRIPT: Task 2a reads it and records whether the same holds (difference = STOP).
  `commands.SUSIE_MAX_VARIANTS = 16000`; fit_command = `["env", "SUSIE_MAX_VARIANTS=16000", "Rscript", script, …,
  "--output", paths.fit_json(arm, …)]`.
- Provenance (checker-measured, re-measured in Task 3): repro_routeL fit JSONs record `sumstats`, `variant_catalog_path`,
  `ld_dir`, `ld_matrix`, `policy_hash` (40 hex) and no script sha; each `*.ld_receipt.json` records `git_sha` (e.g.
  49a8f47b…), `declared` (the LD file), its `sha256`, `policy_sha256`, `panel_manifest_md5`, `stage`.
  manifests/legacy_code_sha256.tsv (present at 49a8f47b) pins data/r4/legacy_code/run_susie_rss_3dd76df.R to 62fbe9da…
  (== today's file). Input manifests: manifests/sumstats_r4_sha256.tsv, catalogs_sha256.tsv, panels_legacy_repro.tsv,
  fits_repro_sha256.tsv (192 repro_routeL rows: 96 `.fit.rds` + 96 `.json`). 60 EUR repro_routeL fit RDS: 41 named
  (asthma 5, bmi 11, hypertension 10, stroke 10, t2d 5), 19 early exits. w3f_fit_eligibility_eafqc.tsv: all 50 keys
  `eligible` true for A3_1kg and A2_identity EUR (0 early exits expected in F3).
- R startup: RJ's lib/R/etc has Renviron but no Rprofile.site; its Renviron does not set R_PROFILE; no ~/.Rprofile or
  ~/.Renviron (checker-verified; proven on the compute node by the Task 3 step 1b canary, not assumed).
- QTL output roots (for the earlier-pipeline evidence): qtl_coloc.smk `QTL_COLOC_DIR = os.path.join(config["paths"]["results_root"], "qtl_coloc")`;
  config/pipeline.yaml `results_root: "results"`; overlay results roots `results_lsweep_L*` (and their `.bak.*` copies);
  ta_r4 `paths.result_dirs("coloc")` = `data/r4/results/<prod arm>/coloc` (+ A1_COLOC_DIRS).
- tests/ta_r4/conftest.py registers the `r4_heavy` marker; QUICK = `pytest tests/ta_r4 -x -q -m 'not r4_heavy'`
  ($Q9/close.sh).
- Results tree: data/r4/results holds only repro_* arms (96 repro_routeL `.fit.rds`; 50 of the 50 QTL (trait, region)
  EUR keys present). No A3_1kg / A2_identity fits exist.
- config/ta_r4/qtl_manifest.tsv: 116,550 rows, 899 groups, 50 (trait, region) keys, 865 rows with
  `n_qtl_variants_in_window` < 50. manifests/qtl_compute_estimate.tsv: est_core_hours 232.8 for all three arms on a
  fixture lower bound (t_row 2.397 s, "UNMEASURED on real data"). Panels (A3): PYHIN1_1q23 797 MB, `readRDS` 8.5 s,
  dense 15,236² (1.77 GB), 27,125 rows; BMI_5q13_3 705 MB, 12,195 rows; APOE_19q13 225 MB, 30,930 rows.
- r4_lock_gate: `python -m ta_r4.r4_lock_gate paths` prints LOCKED_PATHS (31 entries; incl. `src/python/ta_r4`,
  `src/snakemake/scripts/ta_r4`, `src/snakemake/scripts/run_qtl_coloc.R`, `ld_allele_join.R`, `qtl_orient.R`, `envs`,
  `config/ta_r4`, the input sha manifests). The DRAFT is not in it. tests/ta_r4/conftest.py puts src/python on sys.path.
- DRAFT (l) anchor: `So are rows for which \`coloc.susie\` returns no summary or no finite PP.H4.` (once).

**Design (planner; Range A's DEC records it).**
- Location: all new measurement code in `src/python/prelock_tools/` and `src/snakemake/scripts/prelock_tools/` —
  outside LOCKED_PATHS, so the locked, pre-registered tree never contains an R_PROFILE that can disable SuSiE. Tests in
  tests/ta_r4/ import `prelock_tools.measure_qtl_none_statuses`. Their sha256 are recorded in the DEC / SUMMARY.
- Measurement = production code stopped just before the first SuSiE call, failing closed.
  1. `stop_before_fit_profile.R` (loaded via `R_PROFILE`). Does nothing when `R4_STOP_BEFORE_FIT` is unset. When set:
     (a) mode `susie_rss` requires `R4_STOP_SCRIPT` ∈ {CURRENT_SCRIPT, LEGACY_SCRIPT} and mode `runsusie` requires it ==
     run_qtl_coloc.R (both passed as repo-relative paths with `R4_STOP_REPO`); the profile normalizes the `--file=`
     argument of `commandArgs(FALSE)` and `file.path(R4_STOP_REPO, R4_STOP_SCRIPT)`; not identical, missing, unknown
     mode, or `R4_STOP_OUT` unset → `quit(save = "no", status = 98)` immediately; (b) registers
     `setHook(packageEvent(<pkg>, "onLoad"), …)` that `assignInNamespace(<fn>, stub, <pkg>)` and then verifies
     `identical(get(<fn>, envir = asNamespace(<pkg>)), stub)`; not identical (or an error in the hook) → quit 98;
     (c) the susie_rss stub reads `subset` from `globalenv()`, derives names with the SAME expression the script uses
     after the fit (quoted in <context>; the file cites it by quote), writes `R4_STOP_OUT` (one name per line) and
     quits 97; the runsusie stub writes `R4_STOP_OUT` (`{"n_snps": <length(d$snp)>}`) and quits 97;
     (d) after (a) passes it writes `R4_STOP_ARMED <mode> <normalized script path>` to stderr, and after the verified
     install `R4_STOP_INSTALLED <pkg>::<fn>` (if the namespace is already loaded when the profile runs, it installs and
     verifies at once). Test-only knobs `R4_STOP_TEST_PREHOOK=<file>` (sourced before the hook registers; wraps the REAL
     function so it writes a sentinel when entered) and `R4_STOP_TEST_BAD_INSTALL=1` (the hook assigns a different object,
     to prove the 98 path). Production callers never pass them (see 2 and 4: inherited `R4_STOP_*` are stripped).
  2. GWAS names (A3_1kg, A2_identity, EUR; the 50 (trait, region) keys): `capture_argv(arm, trait, region, out_dir,
     rscript)` = `commands.fit_command(...)` with only `Rscript` → RJ and `--output` → `$QC/capture/<arm>/…` (refuses a
     result dir, any other difference, a cap other than 16000). Run with `R4_STOP_BEFORE_FIT=susie_rss`,
     `R4_STOP_SCRIPT=<the argv's script>`; the child env = the parent env minus EVERY `R4_STOP_*` key (incl. inherited
     `R4_STOP_TEST_*`) plus `R_PROFILE`, `R4_STOP_BEFORE_FIT`, `R4_STOP_SCRIPT`, `R4_STOP_REPO`, `R4_STOP_OUT` and PATH
     (RJ's bin first). Every run must show both the ARMED and the INSTALLED line on stderr (both scripts load susieR at
     the top, so the install happens before any early exit); missing → `$QC/ABORT`. rc 97 + names file → names. rc 0 → allowed ONLY if the scratch output JSON
     status ∈ {too_many_variants, no_variants} and the scratch RDS is the early-exit list (no `alpha`); that RDS is the
     stand-in as is. CURRENT_SCRIPT has two `too_many_variants` exits — the cap before LD and the second one after the LD
     restriction (`saveRDS(list(status = "too_many_variants",`); both precede the first susie_rss call, so both are
     allowed early exits, not unexpected. Any other rc 0 output (a fit) → write `$QC/ABORT` and STOP (whole measurement aborted). Any other
     rc (incl. 98) = STOP for that key with stderr recorded.
  3. Stand-in fit: `write_names_standin_fit.R names.txt out.rds` → `structure(list(alpha = matrix(0, 1, n, dimnames =
     list(NULL, names)), pip = setNames(numeric(n), names)), class = "susie")`.
  4. Per row: `measure_group(qtl_arm, region, source, qtd, out)` verifies inputs (`verify_inputs.verify(
     run_qtl_group_r4.group_inputs(arm, rows), run_qtl_group_r4.INPUT_MANIFESTS)` + the region panel against
     `paths.panel_manifest_path(fit_arm, "EUR")`), then `run_qtl_group_r4.run_row(qtl_arm, row, region_id, odir, tmpdir,
     pri, sdy, run=runner)`. `runner(argv, **kw)`: refuses (raises, writes `$QC/ABORT`) any argv whose script element is
     not `run_qtl_group_r4.QTL_SCRIPT` — so the qtl_abf fallback can never run; rewrites ONLY `--gwas-fit` to the
     stand-in for QTL_A3 / QTL_A2 (QTL_legacy keeps the existing repro_routeL RDS); sets `R_PROFILE`,
     `R4_STOP_BEFORE_FIT=runsusie`, `R4_STOP_SCRIPT=QTL_SCRIPT`, `R4_STOP_OUT=<tmpdir>/<rid>.reached_runsusie.json`,
     PATH with RJ's bin, after stripping every inherited `R4_STOP_*` key (same env rule as 2); requires the ARMED and
     INSTALLED lines on every run (run_qtl_coloc.R loads coloc at the top), else `$QC/ABORT`; records (rid, rc, marker,
     LD_JOIN_FATAL reason, the two lines). `make_runner(..., gwas_fit_override=None)`: when (and only when) given a
     stand-in directory, the runner also rewrites `--gwas-fit` for QTL_legacy to `<override>/<trait>.EUR.<region>.fit.rds`
     (must exist and lie under `$QC`); used ONLY by the F2 stand-in pass (Task 3 step 6). The default runner (Task 4,
     costing, F2 real side, canary) never sets it; CLI `run --gwas-fit-override D` is the only way to set it, and the
     stand-in pass writes its row docs and tmp files under `$QC/standin_F2/` only (never `$QC/rows/`, so counts read only
     real-side docs). A write guard refuses odir / tmpdir / output
     under `data/r4/results` or any `paths.result_dirs(...)` before any subprocess.
  5. Fit-ran tripwire: any rc-0 doc whose status ∈ {success, no_qtl_cs, no_gwas_cs, coloc_susie_error,
     qtl_susie_failed} (each needs runsusie to have run), a missing ARMED / INSTALLED line, rc 98, or any rc ∉ {0, 97,
     non-zero-with-LD_JOIN_FATAL, 1} → write `$QC/ABORT` with the row id, exit 3. rc 1 is accepted as a pre-fit R error
     ONLY with both lines present: with coloc::runsusie verified replaced by a stub that quits 97, no code after the first
     runsusie call (coloc.susie, the qtl_abf path) can run, so an rc 1 with a verified install is necessarily pre-fit;
     it is classified `hard_fail` `rc=1`. Every array task checks
     `$QC/ABORT` before each row and exits 3 if present; the executor `scancel`s every array of this plan on seeing it
     and STOPs. No count is produced from an aborted run.
  6. `classify(record, doc)` → (outcome, reason): `too_few_snps` with reason from the message (`empty_qtl`,
     `gwas_unnamed`, `fit_qtl_overlap`, `ld_unnamed_variants`, `ld_rownames_length`, `ld_unnamed`, `ld_class`,
     `ld_overlap`); `qtl_dataset_invalid` (coloc message kept); `ld_join_fatal:<reason>`; rc 97 + marker →
     `reached_runsusie` (where `qtl_susie_failed` could occur: its upper bound); other non-zero → `hard_fail` with the
     LD_JOIN_FATAL reason or `rc=<n>`. Unknown message = error (STOP).
  7. Static checks (cheap, read-only; a cross-check in the main path and the basis of the fallback):
     `static_empty_qtl(rows)` = harmonized QTL files with 0 data rows (first exit: exact per row);
     `static_gwas_unnamed(fit_rds)` = a GWAS fit RDS (stand-in or repro_routeL RDS) without `colnames(alpha)` and
     `names(pip)` (second exit: exact per row whose QTL file is non-empty); `static_panel_checks(arm, region)` (one RS
     call per panel: is.list / is.matrix / Matrix class, use_identity or NULL R, dimnames present, variants frame with
     SNP_ID or CHR/POS, length match) → the panel branch the arm's flags would take: `ok`, `too_few_snps:<ld reason>`
     (ld_unnamed_variants / ld_rownames_length / ld_unnamed / ld_class) or `hard_fail:use_identity_under_gate`. The
     panel branch is reached ONLY by rows that pass the overlap check (overlap ≥ 50).
     Check S (mode full, after Task 4): (i) static_empty_qtl == measured `empty_qtl` per arm, row by row; (ii) for every
     measured row that passed the overlap check (reason ∉ {empty_qtl, gwas_unnamed, fit_qtl_overlap}): if its region's
     branch is non-`ok`, the row's LD reason / hard-fail reason == that branch; if `ok`, the row's reason is not a
     panel-structure reason. Rows that exited before the panel are not compared. Mismatch = STOP.
     `summarise_fallback(rows)`: per row in this order — `empty_qtl` (exact) → `gwas_unnamed` (exact) → region branch
     `too_few_snps:<r>` → outcome `too_few_snps`, reason `fit_qtl_overlap_or_<r>` (outcome exact, reason not separable) →
     region branch `hard_fail:<r>` → outcome `too_few_snps_or_hard_fail`, reason `fit_qtl_overlap_or_<r>` (not measured;
     a bound) → else `not_measured`.
  8. Counts: `summarise` → `manifests/qtl_none_status_counts.tsv` (`qtl_arm arm_stage outcome reason n_rows`;
     `# total <arm> <n>` per arm == the arm's rows in config/ta_r4/qtl_manifest.tsv; `# mode full|fallback`;
     `# exact <outcome>/<reason> …` and `# bound <outcome>/<reason> …` lines naming which rows are exact and which are
     bounds in this mode;
     `# measured_at <HEAD sha>`; `# inputs_sha256 …`; `# rows_tsv_sha256 <sha of $QC/qtl_row_outcomes.tsv.gz>`); each
     qtl_row_id once per arm (`id_reconcile.reconcile`).
- Fidelity (Task 3, before any count is used):
  - Comparability (F1, F4), from named sources only; each key gets `comparable` true or false with
    `NOT_COMPARABLE:<why>`; a non-comparable key is recorded, never a STOP:
    - names: the fit RDS has `colnames(alpha)` (an early-exit RDS or an un-annotated fit → `NOT_COMPARABLE:no_names`);
    - provenance: the adjacent `*.ld_receipt.json` `git_sha` exists in the repo (`git cat-file -e`), else
      `no_provenance`;
    - script: LEGACY_SCRIPT — the `data/r4/legacy_code/run_susie_rss_3dd76df.R` row of
      `git show <git_sha>:$P/manifests/legacy_code_sha256.tsv` == `sha256sum` of today's file (62fbe9da…); CURRENT_SCRIPT —
      `git diff --quiet <git_sha> HEAD -- src/legacy/region_analysis/scripts/run_susie_rss.R`; else `script_sha`;
    - inputs: the fit JSON's `sumstats` and `variant_catalog_path` rows in `manifests/sumstats_r4_sha256.tsv` /
      `catalogs_sha256.tsv` identical at `<git_sha>` and HEAD and == today's file sha256; the receipt's `sha256` == today's
      sha256 of its `declared` LD file; the panel manifest (`panels_legacy_repro.tsv` or the arm's `panels_*.tsv`) row
      identical at `<git_sha>` and HEAD; else `inputs`;
    - policy: the arm's policy file `arms.ARMS[arm]["policy"]` (repro_routeL: `POLICY` = config/susie_policy.yaml; never
      a hard-coded path): `sha256sum` of it == the receipt `policy_sha256`; AND, where the fit JSON has `policy_hash`, it
      == `digest::digest(yaml::read_yaml(<arm policy>), algo = "sha1")` — the scripts' own rule
      (`result$policy_hash <- digest::digest(policy, algo = "sha1")` with `policy <- yaml::read_yaml(opt$policy)`),
      computed by ONE RJ call per policy file and recorded in `detail` (not `git hash-object`, which differs: 5690c7a4… vs
      918b5090…, checker-measured); else `policy`;
    - regions_csv: the region's row of the regions CSV that `commands.fit_command` passes for the arm identical at
      `<git_sha>` and HEAD; else `regions_csv`.
    (policy and regions_csv change `subset`, and so the names, through load_ld_matrix / MIN_LD_*.)
  - Comparators (module functions, unit-tested in T-B10, NC'd on real data in Task 3): `compare_names(captured, fit)` =
    ordered, exact equality with `colnames(fit$alpha)` minus `null`; `compare_docs(a, b)` = equal (outcome, reason) and
    JSON bytes equal after removing `argv`.
  - F1 (LEGACY_SCRIPT): every repro_routeL EUR key; capture with `commands.fit_command("repro_routeL", …)`; comparable
    keys compared with `compare_names`. Required: ≥ 1 comparable PASS per EUR trait (asthma, bmi, hypertension, stroke,
    t2d) and 0 comparable FAIL; else STOP. (41 named fits exist across all five traits; if provenance leaves a trait with
    0 comparable, that is a STOP reported with the per-key `why`, not a silent pass.)
  - F4 (CURRENT_SCRIPT, BLOCKING whenever comparable): manifests/prelock_pilot_fits.tsv fits produced by CURRENT_SCRIPT
    under A3_1kg / A2_identity flags, comparability as above (the pilot JSON / receipt provides git_sha; none →
    `no_provenance`); capture with the fit's own argv (from commands.fit_command, output redirected). ≥ 1 comparable → 0
    FAIL required (else STOP). 0 comparable → exactly one row `F4 - - false NONE_COMPARABLE` ("no real-data check of
    CURRENT_SCRIPT names"), stated in the DEC, show.md and SUMMARY (not a STOP).
  - F2 (real vs stand-in, QTL_legacy; pre-declared sample): regions 9p21_CDKN2A and FTO_16q12. The real-fit side is
    the main QTL_legacy measurement of those two regions (run first, Task 3 step 6). The stand-in side re-runs, with
    stand-ins built from the F1 captures: every row whose real-fit outcome is not `reached_runsusie`, plus the first 5
    `reached_runsusie` rows by qtl_row_id in each (source, qtd) group. Per row (outcome, reason, JSON bytes without
    `argv`) identical; > 0 rows compared; else STOP.
  - F3: one row per (A3_1kg / A2_identity, key), `comparable` `n/a`: capture early exit ⇔ w3f_fit_eligibility_eafqc.tsv
    `eligible` false for the same key → PASS, else FAIL (every row must PASS; 0 early exits expected).
  - S: as defined in Design 7 (overlap-passing rows only; checked after Task 4; mismatch = STOP).
- Costing (Task 3 step 5): time one group per arm for PYHIN1_1q23, BMI_5q13_3 and APOE_19q13 (the two largest panels and
  the most rows) plus SLC2A9_urate (small); extrapolate per region by row count using the nearest-panel-size timing;
  sum → `$QC/timing_15_9c.tsv`. Threshold: **1,000 core-hours** for the three arms. Basis: ≈ 4.3 × the committed
  production estimate for the same rows (manifests/qtl_compute_estimate.tsv est_core_hours 232.8, a fixture lower
  bound), i.e. the measurement may cost up to about four times the planned production QTL pre-fit work before it is
  judged disproportionate to a disclosure count. Also STOP-to-fallback if the chunked arrays (≤ 900 tasks per submission,
  MaxSubmitPU 1000) would need more than 6 sequential submissions.
- Pre-declared fallback (used automatically when the cost threshold fires; no improvisation): no per-row run. Rows are
  labelled by `summarise_fallback` (Design 7): exact per row only `empty_qtl` (static) and `gwas_unnamed` (from the GWAS
  fit RDS, which F3 and the captures make exact); rows of a region whose panel branch is `too_few_snps:<r>` →
  `too_few_snps` / `fit_qtl_overlap_or_<r>` (outcome exact: whether the row stops at the overlap or at the panel it is
  too_few_snps; which one is not separable without the run); rows of a region whose branch is `hard_fail:<r>` →
  `too_few_snps_or_hard_fail` / `fit_qtl_overlap_or_<r>` (not measured: overlap < 50 makes it a none row, ≥ 50 a job
  failure); everything else (overlap, off-gate LD overlap, bridge floor, `qtl_dataset_invalid`, `reached_runsusie`) →
  `not_measured`. The panel branch is never reported as an exact per-row LD reason in fallback. The counts manifest says
  `# mode fallback` and lists exact vs bound rows; show.md and the (l) passage say which numbers are exact, which are
  bounds (too_few_snps ≥ exact rows; too_few_snps ≤ exact + too_few_snps_or_hard_fail + not_measured) and which were not
  measured.
- Not measurable before the fits, stated as such: `qtl_susie_failed`; a GWAS fit whose ladder is exhausted or whose
  annotate_susie fails (both become too_few_snps "Cannot extract SNP names"). Earlier-pipeline evidence (Task 3 step 7)
  is read from existing QTL JSONs only.
- Wording placement: one new passage in (l) right after the anchor; plain; names as the code spells them; counts from
  the committed manifest; arms labelled by arm_stage (QTL_A3, QTL_A2 production; QTL_legacy the repro comparator);
  no rationale. qtl_bridge is not mentioned.
</context>

<interfaces>
From src/python/ta_r4/run_qtl_group_r4.py:
```python
QTL_SCRIPT = "src/snakemake/scripts/run_qtl_coloc.R"
QTL_ARMS = {"QTL_A3": {"fit_arm": "A3_1kg", ...}, "QTL_A2": {"fit_arm": "A2_identity", ...}, "QTL_legacy": {"fit_arm": "repro_routeL", ...}}
BELOW_FLOOR = ("panel_bridge_below_threshold", "qtl_orient_below_threshold")
INPUT_MANIFESTS = (verify_inputs.QTL_HARMONIZED, verify_inputs.SUMSTATS, verify_inputs.CATALOGS)
def qtl_command(qtl_arm, row, output, sdy) -> list
def run_row(qtl_arm, row, region_id, odir, tmpdir, pri, sdy, run=subprocess.run) -> str | None
def group_rows(rows, region, source, qtd) -> list
def group_inputs(qtl_arm, rows) -> list
def region_ids(regions_csv=None) -> dict; def priors(path=COLOC_PRIORS) -> dict; def qtl_sdy(source, cfg_path=QTL_SOURCES) -> float
```
From src/python/ta_r4/arms.py: `CURRENT_SCRIPT`, `LEGACY_SCRIPT`, `ARMS[arm]["script"]`, `def arm_stage(arm) -> str`
From src/python/ta_r4/commands.py: `SUSIE_MAX_VARIANTS = 16000`; `def fit_command(arm, trait, ancestry, region_safe, config, *, region_id=None) -> list`
From src/python/ta_r4/measure_fit_eligibility.py: `def measurement_argv(arm, trait, ancestry, region_safe, config, out_dir, rscript, *, region_id=None)` (pattern to copy: refuse result dirs, check prefix)
From src/python/ta_r4/verify_inputs.py: `def verify(files, manifests, repo=".") -> None` (raises InputIntegrityError); `SUMSTATS, CATALOGS, QTL_HARMONIZED`
From src/python/ta_r4/harmonize_qtl_r4.py: `MANIFEST`; `def manifest_rows(manifest=MANIFEST)`; `def group_index(rows)`; `def harmonized_path(source, qtd, feature, region)`
From src/python/ta_r4/id_reconcile.py: `def reconcile(expected, observed) -> Reconciliation` (`.ok`, `.summary()`)
From src/python/ta_r4/paths.py: `fit_rds`, `fit_json`, `panel_path`, `panel_manifest_path`, `catalog_path`, `result_dirs`
From src/python/ta_r4/r4_lock_gate.py: `LOCKED_PATHS`; CLI `python -m ta_r4.r4_lock_gate paths`
From src/python/aggregate_qtl_coloc.py: `def method_columns(data, json_path) -> dict` (none_status = doc status for method none)
</interfaces>

<tasks>

<!-- ============================== RANGE A ============================== -->

<task type="auto">
  <name>Task 1 (Range A): preconditions; gate_159c.sh (decision-record mode); remaining push-state sites; status "15.9c executing"; DEC; plan commit</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-1.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-2.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-3.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-4.md, .planning/DECISIONS.md, .planning/STATE.md, .planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md</files>
  <action>
    1. `mkdir -p $QC`; `git rev-parse HEAD > $QC/start_15_9c.txt`. Assert (miss = STOP): HEAD is 43f325c8 or a descendant
       with `git diff --name-only 43f325c8 HEAD` ⊆ {this PLAN, ta-r4-W3f-15-9c-PLAN-CHECK-1.md, -PLAN-CHECK-2.md,
       -PLAN-CHECK-3.md, -PLAN-CHECK-4.md} (planning-only; the orchestrator may have committed the checks first);
       PLAN-CHECK-1.md, -2.md, -3.md and -4.md exist (tracked or untracked); no ta-r4 job in `squeue -u $USER`;
       `git status --porcelain -- src config tests .planning/amendments` empty; last `$Q9/progress_15_9.tsv` row starts
       `K\tda5c19e2`; coloc_priors / decision_rules / simulation yaml `locked: false`; decision_rules
       confirmatory.n_regions_min 7; the Q-159C decision file is TRACKED, `git show HEAD:<file> | sha256sum` == the pin,
       `git diff --quiet 83a867a2 HEAD -- <file>`. QOS limits → `$QC/qos.txt` (MaxArraySize, MaxSubmitPU, MaxWall).
    2. `$QC/gate_159c.sh` from `$QB/gate_159b.sh` (staging copy of the committed blob + cmp, sha256 pin, CR check, line
       count, asserted lines present once with `grep -qxF`, `tail -n 1`; hooks GATE_NC_MUTATE / GATE_NC_LABEL /
       GATE_NC_SHA / GATE_NC_QUESTION). New **decision-record mode** (N lines, list of asserted line numbers; LABEL NC
       replaces the asserted line-4 text): QIDs `Q-159C` and `FOLLOWUPS-159B` per <question>. **2-line mode** slot
       `Q-159CWORD` (question `$QC/word_15_9c/question.txt`; exit 2 until filled). It first runs `bash $QB/gate_159b.sh`
       with the QID list recorded in `$QB/gate_15_9b_J.txt` (rc 0). Real gate rc 0; NCs MUTATE, LABEL, SHA exit 2 for
       each of the two QIDs → `$QC/gate_15_9c_A.txt`.
    3. RJ: resolve and record in `$QC/rj.txt` (path, `RJ --version`, sha256 of RJ's libR.so, absence of
       `R_HOME/etc/Rprofile.site`); different from <context> = STOP.
    4. Push state (records only): `git ls-remote origin refs/heads/m3-W2-aou-deltas` → `$QC/ls_remote.txt`; assert
       `git merge-base --is-ancestor da5c19e2 <that sha>` (else STOP, nothing edited). Assert 83a867a2's correction is
       present: HANDOFF has `headline_PRE_15_9c_close`, `status_PRE_15_9c_close`, `resume_on_reconnect_PRE_15_9c_close`;
       STATE.md has `## (SUPERSEDED 2026-12-04 17:50 EST by the block above)` on the 15.9b block. Do NOT rewrite headline
       / STATE heading. Correct only the remaining sites (script `$QC/handoff_A.py`; HANDOFF format per standing rules):
       - `ta_r4_w3f_15_9_progress.pushed` and `ta_r4_w3f_15_9b_progress_2026_12_04.pushed`: old value copied to
         `pushed_PRE_15_9c_push` in the same dict; new value "da5c19e2 (Range K) pushed 2026-12-04 at Carter's direct
         request; origin at <ls-remote sha> on <date> (15.9c Range A)".
       - 15.9b SUMMARY: append to the line starting "On m3-W2-aou-deltas. Pushed to origin through b7488ec3" the note
         ` (CORRECTED <date>, 15.9c Range A: the Range K records commit da5c19e2 was pushed on 2026-12-04 at Carter's
         direct request.)` — old words kept.
       - `headline` → "15.9c executing; see data/r4/tmp/w3f/q159c/progress_15_9c.tsv", old under `headline_PRE_15_9c_A`.
       - `status` → "15.9c executing; progress in data/r4/tmp/w3f/q159c/progress_15_9c.tsv (Range A done)", old under
         `status_PRE_15_9c_A`. Ranges B–E do not touch HANDOFF (accepted: headline / status point at the progress file,
         so they are not stale while ranges run); Range F supersedes both.
         `resume_on_reconnect` items naming "plan-check" replaced by "15.9c executing: resume at the first range missing
         from data/r4/tmp/w3f/q159c/progress_15_9c.tsv", old list under `resume_on_reconnect_PRE_15_9c_A`.
       - `production_blockers.W3f159c_qtl_none_statuses` gains " — PLANNED <date>: ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md
         (revision 5; plan-checks 1–4 addressed); Carter Q-159C 'it stays none' (in person)".
       Assert: key count == before + added; every pre-existing string value still present somewhere in the file;
       `git diff --stat .planning/HANDOFF.json` shows a small diff (no reflow).
       STATE.md: a new ★ RESUME block "15.9c executing (Range A done)" above the 2026-12-04 17:50 block, which gets the
       usual "(SUPERSEDED <date> by the block above)" marker (insertion only).
    5. DECISIONS.md (copy to `$QC/DECISIONS.pre_15_9c.md`; old bytes a prefix, `cmp -n`):
       `DEC-<date>-ta-r4-w3f-15-9c-qtl-none-statuses`: quotes the Q-159C decision file by `git show HEAD:` (cmp-equal) and
       line 4 of the follow-ups record; Carter's decision (three statuses stay method `none`, no code change, disclosed in
       (l), counts shown at Q-159CWORD with a revisit option); planner choices one line each: measurement = production
       code stopped before the first SuSiE call (R_PROFILE stubs, exact-path, verified install, fail-closed, tripwire);
       measurement code outside LOCKED_PATHS (src/python/prelock_tools, src/snakemake/scripts/prelock_tools); names-only
       stand-in GWAS fits for A3_1kg / A2_identity, existing repro_routeL fits for QTL_legacy (a repro arm); fidelity
       F1–F4 (named provenance sources) and S (overlap-passing rows only); armed / installed stderr lines and the RJ
       canary; cost threshold 1,000 core-hours with its basis and the pre-declared fallback (only empty_qtl and
       gwas_unnamed exact per row; panel-branch rows outcome-exact or bounds); qtl_bridge not a none-row source;
       push-state sites corrected. Records sha256 of `$QC/gate_159c.sh`.
    6. `$QC/citations_15_9c.tsv` (`item quote file head_line matches note`): every quoted string of <context> facts by
       `grep -nF` at HEAD; absent or not unique = STOP.
    7. Commit `docs(ta-r4-W3f): 15.9c Range A — plan revision 5 (plan-checks 1–4); decision records gated; remaining
       push-state sites corrected; 15.9c executing` — this PLAN, PLAN-CHECK-1.md, -2.md, -3.md and -4.md (any already
       committed are simply unchanged), DECISIONS.md, STATE.md, HANDOFF.json, the 15.9b SUMMARY;
       explicit paths. Append `A\t<sha>\t0` to `$QC/progress_15_9c.tsv`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159c/gate_159c.sh Q-159C FOLLOWUPS-159B && grep -q "ta-r4-w3f-15-9c-qtl-none-statuses" .planning/DECISIONS.md && test "$(git show HEAD:.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt | sha256sum | cut -d' ' -f1)" = db056536a2b791825ceb5de1343bb1347b1573b97cfefb6a06ed88708fcd02a1 && git diff --quiet 83a867a2 HEAD -- .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt && git merge-base --is-ancestor da5c19e2 "$(cut -f1 data/r4/tmp/w3f/q159c/ls_remote.txt)" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import json;h=json.load(open('.planning/HANDOFF.json'))
assert all(k in h for k in ('headline_PRE_15_9c_close','status_PRE_15_9c_close','resume_on_reconnect_PRE_15_9c_close','headline_PRE_15_9c_A','status_PRE_15_9c_A','resume_on_reconnect_PRE_15_9c_A'))
assert h['headline'].startswith('15.9c executing')
assert h['status'].startswith('15.9c executing')
for k in ('ta_r4_w3f_15_9_progress','ta_r4_w3f_15_9b_progress_2026_12_04'):
  d=h[k];assert 'pushed_PRE_15_9c_push' in d and 'NOT pushed' not in d['pushed'],k
" && grep -q "CORRECTED .*15.9c Range A" .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md && git ls-files --error-unmatch .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-1.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-2.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-3.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-4.md >/dev/null && test -z "$(git status --porcelain -- .planning/DECISIONS.md .planning/HANDOFF.json .planning/STATE.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9b-review-followon-SUMMARY.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-1.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-2.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-3.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-PLAN-CHECK-4.md)"</automated>
  </verify>
  <done>Committed decision blob gated; 83a867a2's correction confirmed; the three remaining push sites corrected with old text kept; headline and status say 15.9c executing; DEC, plan revision 5 and the four plan-check reports committed; no code touched.</done>
</task>

<!-- ============================== RANGE B ============================== -->

<task type="auto" tdd="true">
  <name>Task 2a (Range B): fail-closed stop-before-fit profile with armed / installed lines, names capture (current + legacy script), stand-in writer — tests first</name>
  <files>src/snakemake/scripts/prelock_tools/stop_before_fit_profile.R, src/snakemake/scripts/prelock_tools/write_names_standin_fit.R, tests/ta_r4/test_stop_before_fit_profile.py, tests/ta_r4/fixtures/qtl_prefit.py</files>
  <read_first>run_qtl_coloc.R (library calls at the top, check_dataset and runsusie blocks); run_susie_rss.R and data/r4/legacy_code/run_susie_rss_3dd76df.R (library calls, the ladder's `susie_call`, the `snp_names` block before annotate_susie — record in `$QC/legacy_naming.txt` whether LEGACY_SCRIPT names the fit with the same expression, loads susieR at the top, and writes nothing but --output-derived files before the first susie_rss call; the checker read it and expects PASS; a difference = STOP); tests/ta_r4/test_qtl_orient.py, tests/phase2/test_run_qtl_coloc.py, tests/ta_r4/test_susie_ladder_none_and_kriging_keys.py (`_NON_IDENTITY_STOPS`), tests/ta_r4/test_qtl_priors_and_error_none.py (`_P1_CHANGED`) — existing assignInNamespace stubs and fixture builders; $Q9/capture_rprofile2.R</read_first>
  <behavior>
    - T-B1 (inert): R_PROFILE = the profile, `R4_STOP_BEFORE_FIT` unset → run_qtl_coloc.R and run_susie_rss.R fixture outputs (JSON bytes, RDS `identical()`, rc) equal the runs without R_PROFILE, and stderr has no `R4_STOP_ARMED` / `R4_STOP_INSTALLED` line
    - T-B2 (runsusie stub): a run_qtl_coloc.R fixture that reaches runsusie: without the flag it fits (fixture) and writes a status JSON; with the flag rc 97, marker n_snps == the bridged overlap, no output JSON, stderr has exactly one `R4_STOP_ARMED runsusie <normalized run_qtl_coloc.R path>` and one `R4_STOP_INSTALLED coloc::runsusie`
    - T-B4 (capture + stand-in writer; CURRENT_SCRIPT and LEGACY_SCRIPT, each with one blank and one duplicated SNP_ID): with `R4_STOP_BEFORE_FIT=susie_rss` rc 97, names file == colnames(alpha) minus `null` of the same fixture fitted without the flag; no `.fit.rds` and no JSON at the --output path; both stderr lines present (`susieR::susie_rss`); a sentinel prehook (`R4_STOP_TEST_PREHOOK` wraps the REAL susieR::susie_rss so that it writes a sentinel file when entered) leaves no sentinel under the flag; a fixture over the cap writes its early-exit RDS, rc 0, both lines, no names file. The LEGACY_SCRIPT case runs the real `data/r4/legacy_code/run_susie_rss_3dd76df.R` path (the allow-list rejects a copy) on fixture inputs and FAILS (not skips) if that file is absent or its sha256 != 62fbe9da…. write_names_standin_fit.R on the captured names gives class `susie`, colnames(alpha) == names == names(pip), no `sets`
    - T-B5 (fail closed): script path mismatch (flag set, `R4_STOP_SCRIPT` = another file, or the legacy script run with `R4_STOP_SCRIPT` = CURRENT_SCRIPT) → rc 98, no output, no sentinel, no ARMED line; unknown mode or `R4_STOP_OUT` unset → rc 98; `R4_STOP_TEST_BAD_INSTALL=1` (the hook assigns a different object) → rc 98, ARMED line present, no INSTALLED line, no sentinel
  </behavior>
  <action>
    1. `tests/ta_r4/fixtures/qtl_prefit.py`: the R-side fixtures for T-B1/2/4/5 (reuse existing builders; R objects written
       with RS; a small fixture input tree for the CURRENT and LEGACY scripts). No `/rs1`, `/share`, `/gpfs_common`
       literal in any new file (LEGACY_SCRIPT is repo-relative `data/r4/legacy_code/…`). Write
       test_stop_before_fit_profile.py → `$QC/red_2a.txt` (each id fails for the stated reason).
    2. Implement the profile and the stand-in writer per <context> Design 1 and 3 (incl. (d) the two stderr lines and the
       already-loaded-namespace case). The profile cites the run_susie_rss.R naming expression by quote.
    3. NCs (`$QC/nc_2a.txt`): stub body made a no-op → T-B2 fails (fit happens); exact-path check replaced by a substring
       match on "run_susie_rss" → T-B5 legacy-mismatch case fails; post-install `identical()` check removed → T-B5
       BAD_INSTALL case fails (sentinel written / rc ≠ 98); `make.unique` dropped → T-B4 duplicate case fails; ARMED line
       not printed → T-B2 and T-B4 fail; the LEGACY fixture pointed at a copy of the script → T-B4 legacy case fails
       (rc 98), not skipped.
    4. One sbatch (`-t 1:00:00 --mem=16G`, junit `$QC/b2a_targeted.xml`): test_stop_before_fit_profile.py (all ids, no
       `-m` filter), tests/ta_r4/test_storage_on_rs1.py, tests/m3/test_source_freeze_pins.py. From the junit: the new
       file's test count > 0, none skipped, == its ids written in ledger_B as `new`; failures + errors == 0.
    5. Locked tree untouched: `git diff --name-only $(cat $QC/start_15_9c.txt) HEAD -- $(PYTHONPATH=src/python $PY -m
       ta_r4.r4_lock_gate paths)` empty (after staging, on the index too).
    6. Commit `feat(ta-r4-W3f): stop-before-fit R profile (exact path, verified install, armed line) and names stand-in
       writer, outside the locked tree (15.9c)` — explicit paths + STATE.md. Append `B2a\t<sha>\t0` to progress.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_stop_before_fit_profile.py -q -p no:cacheprovider --junitxml=data/r4/tmp/w3f/q159c/b2a_verify.xml && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import xml.etree.ElementTree as E
cs=list(E.parse('data/r4/tmp/w3f/q159c/b2a_verify.xml').getroot().iter('testcase'))
bad=[c for c in cs if c.find('failure') is not None or c.find('error') is not None or c.find('skipped') is not None]
assert len(cs)>0 and not bad,(len(cs),[c.get('name') for c in bad])
assert any('legacy' in c.get('name','').lower() for c in cs)
" && grep -q PASS data/r4/tmp/w3f/q159c/legacy_naming.txt && test -z "$(git diff --name-only $(cat data/r4/tmp/w3f/q159c/start_15_9c.txt) HEAD -- $(PYTHONPATH=src/python /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -m ta_r4.r4_lock_gate paths))"</automated>
  </verify>
  <done>Profile inert by default; armed and installed lines printed exactly when armed; exact-path and verified-install fail closed (98); capture equals real fixture names for both scripts (legacy at its real path); stand-in writer correct; NCs fail; committed; locked tree untouched.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 2b (Range B): measurement module — argv / env / runner, classification, tripwire, static checks, S, fallback, comparators — tests first</name>
  <files>src/python/prelock_tools/__init__.py, src/python/prelock_tools/measure_qtl_none_statuses.py, tests/ta_r4/test_measure_qtl_none_statuses.py, tests/ta_r4/fixtures/qtl_prefit.py</files>
  <read_first>run_qtl_coloc.R (every write_status_json site in order — note the overlap exit precedes every LD-panel exit — `ld_join_stop`, check_dataset and runsusie blocks); run_qtl_group_r4.py; measure_fit_eligibility.py measurement_argv / audit_argv; Task 2a's profile and fixtures</read_first>
  <behavior>
    - T-B3 (branches, parametrized: empty QTL; early-exit GWAS RDS; overlap 49 and 50; LD list without names and variants; LD rownames length mismatch; bare matrix without names; unexpected class; off-gate LD overlap 49; gated bridge below floor; NA MAF and MAF == 1; gated identity panel; **overlap 49 with an unexpected-class panel; overlap 49 with a gated identity panel**): with the flag, JSON bytes and rc identical to the run without the profile; `classify` returns the stated (outcome, reason) — the two overlap-49 combinations are `too_few_snps` / `fit_qtl_overlap`, rc 0 (the overlap exit precedes the panel)
    - T-B6 (stand-in): for each T-B3 branch and the T-B2 case, run_qtl_coloc.R with the stand-in built from T-B4's names gives the same rc / JSON bytes / marker as with the real fixture fit
    - T-B7 (argv + env + runner): capture_argv == fit_command except `Rscript` and `--output` (under $QC/capture); any other change, an output under a result dir or outside data/r4/tmp → ValueError; the runner changes only `--gwas-fit` (QTL_A3/QTL_A2) and env; QTL_legacy argv byte-identical to qtl_command's; an argv whose script is run_coloc_pair_r4.R (the qtl_abf fallback) → error before any subprocess and an ABORT file; with a parent env holding `R4_STOP_TEST_PREHOOK`, `R4_STOP_TEST_BAD_INSTALL`, `R4_STOP_SCRIPT=x` and `R4_STOP_OUT=y`, the child env passed to `run` (captured by a fake) == parent minus every `R4_STOP_*` key plus exactly {R_PROFILE, R4_STOP_BEFORE_FIT, R4_STOP_SCRIPT, R4_STOP_REPO, R4_STOP_OUT, PATH} with the expected values, for capture and runner; the `capture` / `run` CLI paths never set an `R4_STOP_TEST_*` key (only `canary(..., test_prehook=…)` does); `canary_guard` (rules in Task 3 step 1b) raises before any subprocess, parametrized over EVERY path flag of each script (`--sumstats`, `--ld-dir`, `--ld-file`, `--variant-list`, `--output`; `--gwas-fit`, `--qtl-sumstats`, `--ld-matrix`, `--variant-list`, `--output`) left pointing at a real input / outside `$QC/canary/`, on an unknown flag, and on a fixture path that is a symlink escaping the fixtures dir; it passes the exempt elements (`env`, `SUSIE_MAX_VARIANTS=…`, the interpreter, the script), `--regions-csv` / `--policy`, a relative fixture path resolved against cwd, and a non-existent `--ld-dir` under fixtures; the frozen non-path flag set == the flags of the current fit_command / qtl_command outputs minus the path flags; `make_runner(gwas_fit_override=D)` rewrites only `--gwas-fit` (incl. for QTL_legacy), only when D is given, refuses a D or stand-in outside `$QC`, and without it the QTL_legacy argv stays byte-identical to qtl_command's
    - T-B8 (tripwire + armed check + write guard): a fake runner returning rc 0 with status success / no_qtl_cs / no_gwas_cs / coloc_susie_error / qtl_susie_failed → ABORT file, measure_group exits 3; rc 0 too_few_snps doc or rc 97 marker WITHOUT the ARMED or the INSTALLED line → ABORT; rc 1 with both lines → `hard_fail` `rc=1`, no ABORT; rc 1 without them → ABORT; rc 98 → ABORT; a present ABORT file stops a group before its first row; odir / tmpdir / --output under data/r4/results or any `paths.result_dirs(...)` → ValueError before any subprocess
    - T-B9 (summary, static, S, fallback): summarise over a fixture outcome set → counts per (arm, arm_stage, outcome, reason), `# total` == manifest rows, `# exact` / `# bound` lines; a duplicated or missing qtl_row_id → error; an unknown message → error; static_empty_qtl, static_gwas_unnamed and static_panel_checks equal T-B3's outcomes for the rows that reach each check; check_S on a fixture set that includes the overlap-49 + unexpected-class row and the overlap-49 + gated-identity row PASSES (those rows are not compared) and FAILS when a row that passed overlap carries a reason different from its region's branch; summarise_fallback on the same set: empty and unnamed rows exact; the overlap-49 + unexpected-class row → `too_few_snps` / `fit_qtl_overlap_or_ld_class`; the overlap-49 + gated-identity row → `too_few_snps_or_hard_fail` / `fit_qtl_overlap_or_use_identity_under_gate`; rows of `ok` regions → `not_measured`; no row carries a bare panel reason (`ld_class`, …) or `hard_fail`; header `# mode fallback`
    - T-B10 (comparators): `compare_names` PASS on equal ordered lists; FAIL with one name dropped, one pair reordered, or one name changed; `compare_docs` PASS on docs differing only in `argv`; FAIL with one byte changed elsewhere or a different (outcome, reason); `comparability` on a fixture fit JSON whose `policy_hash` == the RS-computed `digest::digest(yaml::read_yaml(<fixture policy>), algo="sha1")` and a receipt whose `policy_sha256` == sha256 of that file → comparable true; the same with one policy value changed → `NOT_COMPARABLE:policy`
  </behavior>
  <action>
    1. Extend `tests/ta_r4/fixtures/qtl_prefit.py` with the T-B3 branch fixtures (incl. the two overlap-49 + failing-panel
       combinations). Write test_measure_qtl_none_statuses.py → `$QC/red_2b.txt`.
    2. Implement `prelock_tools/measure_qtl_none_statuses.py` per <context> Design 2, 4–8 and the comparators:
       `child_env`, `capture_argv`, `capture_run`, `standin_path`, `make_runner`, `measure_group`, `classify`,
       `static_empty_qtl`, `static_gwas_unnamed`, `static_panel_checks`, `check_S`, `summarise`, `summarise_fallback`,
       `compare_names`, `compare_docs`, `comparability`, `canary_guard`, `canary`; CLI `plan` / `capture` / `canary` / `run --list L --task N [--gwas-fit-override D]` / `static` /
       `check-s` / `summarise [--fallback]`; RJ, PY and repo root by argument / env. Module docstring: one sentence that
       it measures pre-fit QTL row outcomes and never runs SuSiE.
    3. NCs (`$QC/nc_2b.txt`): `classify` maps `ld_overlap` to `fit_qtl_overlap` → T-B3 fails; runner accepts any script →
       T-B7 fallback case fails; `child_env` keeps inherited `R4_STOP_*` → T-B7 env case fails; tripwire set without
       `qtl_susie_failed` → T-B8 fails; armed / installed check removed → T-B8 fails; write guard disabled → T-B8 fails;
       summarise deduplicates ids → T-B9 fails; check_S compares every row (not only overlap-passing rows) → T-B9 B1 case
       fails; summarise_fallback reports the panel branch as an exact reason (`ld_class`) → T-B9 fails; `compare_names`
       by set equality → T-B10 reorder case fails; `compare_docs` comparing (outcome, reason) only → T-B10 byte case fails;
       policy check by `git hash-object` → T-B10 matching-digest case fails; `canary_guard` checking only `--output` →
       T-B7 unreplaced-path case fails; override applied without `gwas_fit_override` → T-B7 fails.
    4. One sbatch (`-t 1:30:00 --mem=16G`, junit `$QC/b2b_targeted.xml`): test_measure_qtl_none_statuses.py and
       test_stop_before_fit_profile.py (all ids, no `-m` filter), tests/ta_r4/test_qtl_group_runner.py, test_qtl_orient.py,
       tests/phase2/test_run_qtl_coloc.py, tests/ta_r4/test_storage_on_rs1.py, tests/m3/test_source_freeze_pins.py. From
       the junit: each new file's test count > 0, none skipped, == its `new` ids in ledger_B; failures + errors == 0. Any
       other failure = STOP.
    5. Locked tree untouched (Task 2a step 5 command).
    6. Commit `feat(ta-r4-W3f): pre-fit QTL outcome measurement module outside the locked tree — production code stopped
       before SuSiE, failing closed (15.9c)` — explicit paths + STATE.md. Append `B2b\t<sha>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_measure_qtl_none_statuses.py tests/ta_r4/test_stop_before_fit_profile.py tests/ta_r4/test_qtl_group_runner.py -q -p no:cacheprovider --junitxml=data/r4/tmp/w3f/q159c/b2b_verify.xml && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import xml.etree.ElementTree as E
cs=list(E.parse('data/r4/tmp/w3f/q159c/b2b_verify.xml').getroot().iter('testcase'))
assert not [c for c in cs if c.find('failure') is not None or c.find('error') is not None]
for f in ('test_measure_qtl_none_statuses','test_stop_before_fit_profile'):
  n=[c for c in cs if f in c.get('classname','')];assert n and not [c for c in n if c.find('skipped') is not None],f
assert any('overlap' in c.get('name','') and ('class' in c.get('name','') or 'identity' in c.get('name','')) for c in cs if 'test_measure_qtl_none_statuses' in c.get('classname',''))
" && test -z "$(git diff --name-only $(cat data/r4/tmp/w3f/q159c/start_15_9c.txt) HEAD -- $(PYTHONPATH=src/python /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -m ta_r4.r4_lock_gate paths))"</automated>
  </verify>
  <done>Every pre-fit branch byte-identical under the stubs (incl. overlap-before-panel); stand-ins faithful on fixtures; env stripped and asserted; fallback argv refused; tripwire and armed check abort; S and the fallback follow the script's exit order; comparators strict; NCs fail; committed; locked tree untouched.</done>
</task>

<task type="auto">
  <name>Task 3 (Range B): invariants; RJ canary; captures; fidelity F1, F4, F3 with NCs; static checks; costing on the largest panels; F2; earlier-pipeline evidence</name>
  <files>(scratch only: $QC/canary/*, $QC/canary_15_9c.tsv, $QC/capture/*, $QC/fidelity_15_9c.tsv, $QC/nc_3.txt, $QC/static_15_9c.tsv, $QC/timing_15_9c.tsv, $QC/qtl_roots.txt, $QC/qtl_status_history.tsv, $QC/mode.txt)</files>
  <action>
    1. Invariants recorded now: `find -L data/r4/results -type f -printf '%p %s %T@\n' | sort | sha256sum` →
       `$QC/results_listing_before.txt` (paths, sizes and mtimes); `sha256sum` of the 96 repro_routeL `.fit.rds` (the files
       QTL_legacy reads) → `$QC/repro_fits_before.sha256` (also compared with the repro_routeL rows of
       manifests/fits_repro_sha256.tsv; differences recorded, not edited); `sha256sum manifests/prelock_pilot_fits.tsv |
       cut -d' ' -f1` → `$QC/pilot_manifest_before.txt`. `rm -f $QC/ABORT`.
    1b. **RJ canary (before ANY real-data run; F1 of plan-check 2).** `$QC/canary.sh` = `measure_qtl_none_statuses canary`
       under RJ, as one sbatch on the capture node type (`-p compute -A clintonlab_cpu -q normal --constraint=cascadelake
       -t 0:30:00 --mem=8G --wait`). It builds the production argv shapes: for susie_rss, `capture_argv` for a real EUR key
       with only input-path values replaced by Task 2a fixture paths (script, flag names, flag order, cap,
       `env SUSIE_MAX_VARIANTS=16000` unchanged — asserted), run through `capture_run` (the same function the real
       captures use); for runsusie, a `qtl_command`-shaped argv for a fixture row through `make_runner`. The canary adds
       only `R4_STOP_TEST_PREHOOK` (sentinel around the REAL function) after `child_env`. For CURRENT_SCRIPT the `--ld-dir` value
       (`paths.ld_dir_unused()`, which does not exist by design) is replaced by a non-existent path under
       `$QC/canary/fixtures`. Before submission, `canary_guard(argv, script, fixtures, out, cwd)` checks every case:
       - exempt positional elements: `env`, `SUSIE_MAX_VARIANTS=…`, the interpreter (RJ), the script;
       - path flags, by script: fit scripts (CURRENT / LEGACY) `--sumstats --ld-dir --ld-file --variant-list --output`;
         QTL_SCRIPT `--gwas-fit --qtl-sumstats --ld-matrix --variant-list --output`;
       - known non-path flags: the remaining flag names that `commands.fit_command` / `run_qtl_group_r4.qtl_command` emit
         today (incl. `--regions-csv`, `--policy`), frozen as module constants and pinned by a test against the
         current builders;
       - any other flag → raise (deny by default);
       - each path value is resolved with `os.path.realpath` (a relative value against the subprocess cwd) and must have
         `os.path.commonpath` == realpath(`$QC/canary/fixtures`), except `--output`, which must be under
         realpath(`$QC/canary/`); a fixture symlink pointing at real data therefore fails.
       Any failure = STOP with nothing submitted. Cases → `$QC/canary_15_9c.tsv`
       (`case script argv expected rc armed installed sentinel fit_output result`; `argv` recorded in full):
       - `current_97`: CURRENT_SCRIPT → rc 97, ARMED + INSTALLED lines, names file, no sentinel, no `.fit.rds` / JSON;
       - `legacy_97`: `data/r4/legacy_code/run_susie_rss_3dd76df.R` → same;
       - `runsusie_97`: QTL_SCRIPT via the runner → rc 97, both lines, marker, no sentinel, no output JSON;
       - `mismatch_98`: LEGACY_SCRIPT argv with `R4_STOP_SCRIPT` = CURRENT_SCRIPT → rc 98, no ARMED line, no sentinel, no
         output.
       Any other result (incl. a missing line, i.e. R_PROFILE not sourced under RJ on the node) = STOP; nothing real runs.
    2. Captures: the 50 (trait, region) EUR keys × {A3_1kg, A2_identity, repro_routeL} = 150 runs, plus F4's comparable
       pilot keys, as ONE sbatch array under RJ (`--constraint=cascadelake -t 2:00:00 --mem=32G --array=1-<n>%50`;
       mem raised once on OOM, second failure = STOP). Each key ends in names (rc 97) or an allowed early exit (rc 0),
       with both stderr lines; rc 98, a missing line, a fit output or anything else = ABORT/STOP with stderr.
    3. Fidelity → `$QC/fidelity_15_9c.tsv` (`check key trait comparable result detail`) per <context> Design: F1 (every
       repro_routeL EUR key; `comparable` true/false; `result` PASS / FAIL / `NOT_COMPARABLE:<why>` from the named
       sources; `detail` = git_sha, script sha, input / LD / policy / regions_csv verdicts), F4 (same; or the single
       `NONE_COMPARABLE` row), F3 (`comparable` `n/a`, PASS / FAIL per key). F1 / F3 failure or an F1 / F4 FAIL = STOP.
       NCs (`$QC/nc_3.txt`, real data, in memory; one row per case `nc\t<check>\t<case>\t<PASS|FAIL>` where FAIL = the
       comparator rejected the perturbation): for one comparable F1 key and (if any) one F4 key, `compare_names` with the
       captured list minus its 1st name (`drop`), with its first two names swapped (`reorder`), and with one name changed
       (`change`); also `policy` (F1 key with one policy value changed → NOT_COMPARABLE:policy).
    4. Static checks (`measure_qtl_none_statuses static`, one sbatch `-t 2:00:00 --mem=32G`, RS for panel reads):
       `$QC/static_15_9c.tsv` (empty QTL files over all manifest rows; GWAS fit unnamed per (arm, key) from the captures
       and the repro_routeL RDS; panel branch per (arm, region)).
    5. Costing: one group per arm for each of PYHIN1_1q23, BMI_5q13_3, APOE_19q13 and SLC2A9_urate (12 timed groups),
       run as one sbatch array from `$QC/timing_array.sh` (`--constraint=cascadelake -t 6:00:00 --mem=48G --array=1-12`) with `/usr/bin/time -v`;
       extrapolate per region × arm by row count from the timed group with the nearest panel size; MaxRSS per region →
       `$QC/timing_15_9c.tsv` with the total and the chunk plan (≤ 900 tasks per submission, tasks = group lists balanced
       by rows × panel MB, per-task `-t` = 2 × its predicted time capped at MaxWall, `--mem` = 1.5 × the region's MaxRSS).
       Total > 1,000 core-hours, or > 6 sequential submissions needed → write `fallback` to `$QC/mode.txt` (pre-declared
       fallback; F2 and Task 4's full run are skipped; Design 7 `summarise_fallback` carries the counts) and continue;
       else write `full`. The timed groups' rows count toward the measurement (kept under `$QC/rows/`).
    Pre-declared split point (N4): if the executor's context runs short, it stops after step 5 (mode fixed in
    `$QC/mode.txt`), records `B3a\t-\t0` in progress and hands back; a fresh executor resumes at step 6 from the
    scratch files. No other split.
    6. F2 (mode full only): QTL_legacy rows of 9p21_CDKN2A and FTO_16q12 measured with the real repro_routeL fits (one
       array, every group of the two regions, `--constraint=cascadelake -t <timing-based> --mem=<timing-based>`), then the
       pre-declared stand-in sample (every non-`reached_runsusie` row + the first 5 `reached_runsusie` rows per (source,
       qtd) group) with stand-ins from F1's captures (one sbatch of `run --gwas-fit-override $QC/standin_F2/fits`, odir /
       tmpdir under `$QC/standin_F2/`, same -t / --mem rule). Compare with `compare_docs` → F2
       rows in the fidelity table; > 0 rows, all PASS, else STOP. The stand-in pass is the ONLY use of
       `make_runner(gwas_fit_override=$QC/standin_F2)` (stand-ins written there from F1's captures). NC (`$QC/nc_3.txt`
       row `nc\tF2\tbyte\tFAIL`): one compared real-fit doc with one byte changed outside `argv` → `compare_docs` FAIL. The real-fit rows are part of Task 4's QTL_legacy measurement.
    7. Earlier-pipeline evidence, read-only and narrowed (no walk of data/ or results/ as a whole): the roots are
       `<results_root>/qtl_coloc` for each `results_root` value in config/pipeline*.yaml, each existing
       `results_lsweep_L*/qtl_coloc` (incl. `.bak.*` copies), `results/legacy/region_analysis/*` subdirectories whose name
       contains `qtl` (found with `find -L results/legacy/region_analysis -maxdepth 3 -type d -iname '*qtl*'`), and
       `data/r4/results/*/coloc` / `data/r4/results/*/qtl_coloc` → `$QC/qtl_roots.txt` (each with exists yes/no). Then
       `find -L <root> -name '*.json'` per existing root inside one sbatch (`-t 0:30:00 --mem=4G`); count `status` values
       (qtl_susie_failed, qtl_dataset_invalid, too_few_snps and others) per directory → `$QC/qtl_status_history.tsv`,
       labelled "earlier pipeline (legacy inputs), not r4"; 0 roots / 0 files is reported as such. Nothing is run or
       rewritten.
    8. Results listing (step 1 command), `sha256sum -c --quiet $QC/repro_fits_before.sha256` and the pilot manifest sha256
       unchanged; `$QC/ABORT` absent. Commit only STATE.md ("15.9c Range B canary + fidelity + costing done; mode
       <full|fallback>").
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test ! -e data/r4/tmp/w3f/q159c/ABORT && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import csv
Q='data/r4/tmp/w3f/q159c/'
c=list(csv.DictReader(open(Q+'canary_15_9c.tsv'),delimiter='\t'))
assert {x['case'] for x in c}=={'current_97','legacy_97','runsusie_97','mismatch_98'} and all(x['result']=='PASS' for x in c),c
r=list(csv.DictReader(open(Q+'fidelity_15_9c.tsv'),delimiter='\t'))
mode=open(Q+'mode.txt').read().strip();assert mode in ('full','fallback'),mode
f1=[x for x in r if x['check']=='F1']
assert {x['trait'] for x in f1 if x['comparable']=='true' and x['result']=='PASS'}>={'asthma','bmi','hypertension','stroke','t2d'}
assert not [x for x in r if x['comparable']=='true' and x['result']!='PASS'], 'mismatch'
assert all(x['result'].startswith('NOT_COMPARABLE:') for x in f1 if x['comparable']=='false') and all(x['comparable']=='false' for x in f1 if x['result'].startswith('NOT_COMPARABLE'))
f3=[x for x in r if x['check']=='F3'];assert len(f3)==100 and all(x['comparable']=='n/a' and x['result']=='PASS' for x in f3),len(f3)
f4=[x for x in r if x['check']=='F4'];assert f4
if not [x for x in f4 if x['comparable']=='true']: assert [x for x in f4 if x['result']=='NONE_COMPARABLE']
if mode=='full':
  f2=[x for x in r if x['check']=='F2'];assert f2 and all(x['result']=='PASS' for x in f2)
nc={tuple(l.split('\t')[1:4]) for l in open(Q+'nc_3.txt').read().splitlines() if l.startswith('nc\t')}
need={('F1',c,'FAIL') for c in ('drop','reorder','change','policy')}|({('F4',c,'FAIL') for c in ('drop','reorder','change')} if [x for x in f4 if x['comparable']=='true'] else set())|({('F2','byte','FAIL')} if mode=='full' else set())
assert need<=nc and not [t for t in nc if t[2]!='FAIL'],(need-nc,nc)
c3=[x for x in c];assert all(x['argv'] for x in c3)
" && test -s data/r4/tmp/w3f/q159c/timing_15_9c.tsv && test -s data/r4/tmp/w3f/q159c/static_15_9c.tsv && test -s data/r4/tmp/w3f/q159c/qtl_roots.txt && test "$(find -L data/r4/results -type f -printf '%p %s %T@\n' | sort | sha256sum)" = "$(cat data/r4/tmp/w3f/q159c/results_listing_before.txt)" && sha256sum -c --quiet data/r4/tmp/w3f/q159c/repro_fits_before.sha256 && test "$(sha256sum .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/prelock_pilot_fits.tsv | cut -d' ' -f1)" = "$(cat data/r4/tmp/w3f/q159c/pilot_manifest_before.txt)"</automated>
  </verify>
  <done>RJ proven to source the profile on the compute node before any real data; captures faithful on real data for the legacy script (every EUR trait, provenance-checked) and, where comparable, the current script; F3 all PASS; comparators fail their NCs; cost known on the largest panels; mode fixed by the pre-declared rule; results tree (sizes, mtimes, repro fit bytes) and pilot manifest unchanged.</done>
</task>

<task type="auto">
  <name>Task 4 (Range B): full measurement (chunked arrays) or pre-declared fallback; counts manifest; QUICK + check_B</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/qtl_none_status_counts.tsv, .planning/STATE.md</files>
  <action>
    1. Mode `full`: `measure_qtl_none_statuses plan` → `$QC/runlist.tsv` (the chunk plan of Task 3 step 5: each task a
       list of (qtl_arm, region, source, qtd) groups; 899 × 3 groups minus those already measured in Task 3) and
       `$QC/run_array.sh`. Sequential submissions under RJ, each `sbatch -p compute -A clintonlab_cpu -q normal
       --constraint=cascadelake -t <per-chunk> --mem=<per-chunk> --array=1-<≤900>%<k> $QC/run_array.sh <chunk list>`,
       the next only after the previous drains enough to respect MaxSubmitPU. Each task: ABORT check, verify inputs,
       rows via run_row with the fail-closed runner, `$QC/rows/<arm>/<group>.tsv`. Failed tasks (TIMEOUT / OOM)
       resubmitted once by id with -t / --mem doubled (≤ MaxWall); a second failure or any InputIntegrityError or ABORT =
       `scancel` all of this plan's arrays and STOP. Record job ids, elapsed, MaxRSS.
       Mode `fallback`: no array; `summarise --fallback` labels every row from the static table of Task 3 step 4 in the
       script's exit order (Design 7 `summarise_fallback`): only `empty_qtl` and `gwas_unnamed` exact; panel-branch rows
       `too_few_snps` / `fit_qtl_overlap_or_<r>` or `too_few_snps_or_hard_fail`; the rest `not_measured`.
    2. `summarise` → `$QC/qtl_row_outcomes.tsv.gz` (every row: qtl_arm, arm_stage, qtl_row_id, outcome, reason, message;
       `not_measured` rows in fallback) and `manifests/qtl_none_status_counts.tsv` per <context> Design 8. Reconcile: per
       arm, rows == the arm's rows in config/ta_r4/qtl_manifest.tsv (116,550), each id once. Mode full:
       `measure_qtl_none_statuses check-s` (Design 7: (i) empty_qtl row by row; (ii) only rows that passed the overlap
       check, against their region's panel branch) → `$QC/check_S.txt`, last line `S PASS` (mismatch = STOP). Mode
       fallback: last line `S N/A fallback`.
    3. Invariants: results listing (Task 3 step 1 command, sizes and mtimes), `sha256sum -c --quiet
       $QC/repro_fits_before.sha256` and prelock_pilot_fits.tsv sha256 unchanged; `find $QC/rows -name '*.fit.rds'`
       empty; no `$QC/ABORT`; locked tree untouched (Task 2a step 5 command).
    4. QUICK under Slurm (`-t 1:30:00 --mem=32G`, junit `$QC/b_QUICK.xml`); `$QC/check_B.py` (base `$Q9/full_15_9.xml`;
       ledger_B) PASS; NC: a copy of b_QUICK.xml with one passed id marked failed → non-zero.
    5. Commit `data(ta-r4-W3f): pre-fit QTL none-status counts (QTL_A3, QTL_A2 production; QTL_legacy repro) (15.9c, no
       fit)` — the manifest + STATE.md. Append `B\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test ! -e data/r4/tmp/w3f/q159c/ABORT && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import csv
p='.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/qtl_none_status_counts.tsv'
L=open(p).read().splitlines();rows=[l.split('\t') for l in L if l and not l.startswith('#')][1:]
tot={l.split()[2]:int(l.split()[3]) for l in L if l.startswith('# total')}
n=sum(1 for _ in csv.DictReader(open('config/ta_r4/qtl_manifest.tsv'),delimiter='\t'))
assert n==116550 and tot=={'QTL_A3':n,'QTL_A2':n,'QTL_legacy':n},(n,tot)
for a in tot: assert sum(int(r[4]) for r in rows if r[0]==a)==n,a
assert {r[1] for r in rows if r[0]=='QTL_legacy'}=={'repro'} and {r[1] for r in rows if r[0]!='QTL_legacy'}=={'production'}
mode=[l.split()[2] for l in L if l.startswith('# mode')][0];assert mode==open('data/r4/tmp/w3f/q159c/mode.txt').read().strip(),mode
PANEL={'ld_unnamed_variants','ld_rownames_length','ld_unnamed','ld_class','use_identity_under_gate'}
S=open('data/r4/tmp/w3f/q159c/check_S.txt').read().splitlines()[-1]
if mode=='fallback':
  assert not [r for r in rows if r[3] in PANEL or r[2] in ('reached_runsusie','hard_fail','qtl_dataset_invalid')],'fallback labels a bound as exact'
  assert {r[2] for r in rows}<={'too_few_snps','too_few_snps_or_hard_fail','not_measured'} and S=='S N/A fallback',S
else:
  assert not [r for r in rows if r[2] in ('not_measured','too_few_snps_or_hard_fail') or r[3].startswith('fit_qtl_overlap_or_')] and S=='S PASS',S
" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159c/check_B.py && test "$(find -L data/r4/results -type f -printf '%p %s %T@\n' | sort | sha256sum)" = "$(cat data/r4/tmp/w3f/q159c/results_listing_before.txt)" && sha256sum -c --quiet data/r4/tmp/w3f/q159c/repro_fits_before.sha256 && test -s data/r4/tmp/w3f/q159c/timing_array.sh && ! grep -q -- --gwas-fit-override data/r4/tmp/w3f/q159c/timing_array.sh && { test ! -e data/r4/tmp/w3f/q159c/run_array.sh || ! grep -q -- --gwas-fit-override data/r4/tmp/w3f/q159c/run_array.sh; } && test -z "$(find data/r4/tmp/w3f/q159c/rows -path '*standin*' 2>/dev/null)"</automated>
  </verify>
  <done>Every manifest row × QTL arm has a pre-fit outcome (in fallback: exact only for empty_qtl / gwas_unnamed, labelled bounds or not_measured otherwise); S PASS over overlap-passing rows in mode full; totals equal the 116,550 manifest rows; counts committed; no fit ran.</done>
</task>

<!-- ============================== RANGE C: ABSENT (Carter Q-159C "it stays none") ============================== -->

<!-- ============================== RANGE D ============================== -->

<task type="auto">
  <name>Task 5 (Range D): draft the (l) passage from code and counts; in-place dry run under a restoring trap; audit brief</name>
  <files>(scratch only: $QC/word_15_9c.py, $QC/word_15_9c/*, $QC/dry_15_9c.sh)</files>
  <action>
    1. `$QC/word_15_9c.py` writes `word_15_9c/l_qtl_none.txt`, `l_qtl_none.anchor` (the <context> anchor) and
       `word_15_9c.sha256`. Status names from code behaviour (the T-B3 fixture outputs), numbers and mode from
       manifests/qtl_none_status_counts.tsv, arm labels from `arms.arm_stage`. Content (plain, no rationale,
       test_amendment_text forbidden words absent): QTL rows are also kept with method `none` and their status
       (`none_status` in the aggregate QTL table, not tiered) when the QTL file is empty, the GWAS fit carries no variant
       names (an early exit), fewer than 50 variants are shared between the GWAS fit and the QTL file, or the LD panel's
       variants cannot be named or intersect in fewer than 50 variants (`too_few_snps`); the QTL data fail
       `coloc::check_dataset` (`qtl_dataset_invalid`); or the QTL SuSiE fit fails after a retry with max_iter 200
       (`qtl_susie_failed`). Measured before any fit (A3 and A2 GWAS fits represented by their variant names): per arm
       — QTL_A3 and QTL_A2 (production) and the earlier-pipeline comparator QTL_legacy (repro) — the too_few_snps and
       qtl_dataset_invalid counts of 116,550 rows and the rows that reach the QTL fit (where `qtl_susie_failed` can occur;
       not measurable before the fits). Which numbers are exact and which are bounds (rule, applied by word_15_9c.py from
       the manifest's `# mode`, `# exact` and `# bound` lines; it also writes `word_15_9c/numbers.tsv` = number, class
       exact / lower_bound / upper_bound / not_measured, manifest rows summed):
       - mode full: every too_few_snps (by reason) and qtl_dataset_invalid count is exact; `qtl_susie_failed` is given only
         as "at most <reached_runsusie>" (an upper bound, not measurable before the fits).
       - mode fallback: exact only — rows with an empty QTL file and rows whose GWAS fit carries no variant names; rows of
         regions whose LD panel cannot be named / read are `too_few_snps` (exact as an outcome, the reason — overlap or
         panel — not separated); too_few_snps overall is stated as "at least <exact sum>"; rows of regions whose panel is
         an identity panel under the allele gate are stated as "<n> rows end either as too_few_snps or as a job failure
         (not separable before the fits)"; qtl_dataset_invalid, the remaining too_few_snps reasons and the rows reaching
         the QTL fit are stated as not measured before the fits. No bound is printed without its qualifier ("at least",
         "at most", "either … or"), and no fallback panel number is called exact.
       hard_fail rows (mode full) are NOT worded (job failure, not a `none` row); they go to show.md as a separate line.
    2. `$QC/dry_15_9c.sh`: sha256 of the DRAFT before; `trap` restoring it from `$QC/nc_bak/` and asserting sha256 equal on
       EXIT/ERR; insert IN PLACE; one sbatch (`-t 1:00:00 --mem=16G`, `--wait`, trap held until it ends) running
       test_amendment_text.py, test_eaf_qc_disclosure.py, test_prelock_disclosure_15_9.py, test_prelock_disclosure_15_9b.py,
       test_prelock_pilot_fits.py, test_sumstats_orient_draft.py; failing ids → `word_15_9c/expected_spec_updates.txt`
       (each with the string it pins); restore; sha256 equal; `git diff --quiet` on the DRAFT. Nothing else runs against
       the tree while the trap is held. Assert the DRAFT path is not in r4_lock_gate.LOCKED_PATHS.
    3. `word_15_9c/audit_brief.md` for the independent auditor: the passage, the anchor sentence and its neighbours, the
       counts manifest, `$QC/fidelity_15_9c.tsv`, `$QC/timing_15_9c.tsv`, `$QC/mode.txt`, and the code paths to check
       (run_qtl_coloc.R, run_qtl_group_r4.py run_row, aggregate_qtl_coloc.method_columns, tierable_summary, arms.arm_stage,
       ta_r4_qtl.smk header, prelock_tools/measure_qtl_none_statuses.py, prelock_tools/stop_before_fit_profile.R).
       Instruction: verify every factual claim of the passage against code and data; one row per claim: CONFIRMED / WRONG
       (evidence by quote) / UNVERIFIABLE; flag omissions a reader of (l) would need; read-only; no edits; no style.
    4. Append `D\t-\t0`; commit only STATE.md (`docs(ta-r4-W3f): 15.9c (l) wording drafted; audit pending`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -s data/r4/tmp/w3f/q159c/word_15_9c/l_qtl_none.txt && test -s data/r4/tmp/w3f/q159c/word_15_9c/word_15_9c.sha256 && test -f data/r4/tmp/w3f/q159c/word_15_9c/expected_spec_updates.txt && test -s data/r4/tmp/w3f/q159c/word_15_9c/audit_brief.md && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>Passage drafted from code behaviour and committed counts (arms labelled by stage) with sha256; dry-run spec-update set recorded; DRAFT restored byte-identical.</done>
</task>

<task type="auto">
  <name>Task 6 (Range D, ORCHESTRATOR-run): independent read-only audit of the wording; disposition; redraft at most twice</name>
  <files>(scratch only: $QC/word_15_9c/audit_round<k>.md, $QC/word_15_9c/audit_disposition.tsv)</files>
  <action>
    1. The ORCHESTRATOR spawns a FRESH general-purpose agent with read-only tools (no Edit / Write / commit; it has not seen
       this plan's execution transcripts) and gives it `audit_brief.md` only. The orchestrator banks the reply verbatim as
       `audit_round1.md` (sha256 + byte count recorded in the first line of `audit_disposition.tsv`).
    2. A Range D executor (new agent) writes `audit_disposition.tsv`: one row per claim (auditor verdict → verified at HEAD
       by quote → accepted / rejected with evidence). Any accepted WRONG or omission → `word_15_9c.py` redraft (new
       sha256), a new dry run (Task 5 step 2) and a new audit round. After round 3 still WRONG → STOP for the orchestrator.
    3. `word_15_9c/question.txt` (one line) and `show.md`: the passage (sha256), target clause and anchor; the counts table
       per arm (with arm_stage) and outcome incl. reached_runsusie, each number tagged exact / lower bound / upper bound /
       not measured from `numbers.tsv`; the mode (full / fallback) and what was not measured;
       RJ canary result; fidelity summary (F1 per trait with the non-comparable keys and their `why`, F4 comparable or
       "no real-data check of CURRENT_SCRIPT names", F2, F3, S); the
       costing; earlier-pipeline evidence; that the measurement code is outside the locked tree; Carter's Q-159C answer
       quoted, stating it was given before the counts existed and can be revisited here; any hard_fail rows as a separate
       line; expected spec updates; the options in order. Commit only STATE.md.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -s data/r4/tmp/w3f/q159c/word_15_9c/audit_round1.md && test -s data/r4/tmp/w3f/q159c/word_15_9c/audit_disposition.tsv && test -s data/r4/tmp/w3f/q159c/word_15_9c/question.txt && test -s data/r4/tmp/w3f/q159c/word_15_9c/show.md && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>An independent read-only audit is banked and dispositioned; the final passage, counts, mode and revisit option are ready to show.</done>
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
    - Test W3 (quick): the Q-159CWORD passage present once (wraps joined) right after the anchor; every status name it prints equals what run_qtl_coloc.R writes on the T-B3 fixtures (via the fixture builder's outputs, not by grepping R source); every count it prints equals manifests/qtl_none_status_counts.tsv; every bound it prints carries its qualifier and no bound is printed as exact (classes derived from the manifest's `# mode` / `# exact` / `# bound` lines); the 116,550 it prints == the manifest's `# total`; arm stage words match arms.arm_stage; `none_status` == aggregate_qtl_coloc.method_columns on a method-none doc. W3 is NOT marked `r4_heavy` (it runs in QUICK: `-m 'not r4_heavy'`). RED before insertion, GREEN after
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
       misspelled → W3 fails; passage moved before the anchor → W3 fails; QTL_legacy called production → W3 fails; a bound's
       qualifier ("at least" / "at most") removed → W3 fails. W3 under `-m r4_heavy` collects 0 tests (not heavy).
    5. Pre-Paste gains one RESOLVED row for W3f159c_qtl_none_statuses (Carter Q-159C "it stays none", Q-159CWORD, commits,
       plan). One script, old strings unique; test_amendment_text green with its NC.
    6. QUICK under Slurm (`-t 1:30:00 --mem=32G`, junit `$QC/d2_QUICK.xml`); `$QC/check_D2.py` (ledgers B D2) PASS.
    7. Commit `docs(ta-r4-W3f): DRAFT (l) discloses the QTL none statuses with pre-fit counts, in Carter's approved wording
       (Q-159CWORD)` — explicit paths + STATE.md. Append `D2\t<shas>\t0`.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q159c/gate_159c.sh Q-159C FOLLOWUPS-159B Q-159CWORD && RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -B -m pytest tests/ta_r4/test_prelock_disclosure_15_9c.py tests/ta_r4/test_prelock_disclosure_15_9b.py tests/ta_r4/test_prelock_disclosure_15_9.py tests/ta_r4/test_amendment_text.py -q -p no:cacheprovider -m "not r4_heavy" --junitxml=data/r4/tmp/w3f/q159c/d2_verify.xml && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "
import xml.etree.ElementTree as E
cs=[c for c in E.parse('data/r4/tmp/w3f/q159c/d2_verify.xml').getroot().iter('testcase') if 'test_prelock_disclosure_15_9c' in c.get('classname','')]
assert cs and not [c for c in cs if c.find('skipped') is not None or c.find('failure') is not None or c.find('error') is not None],len(cs)
" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159c/passages_15_9c_check.py && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159c/check_D2.py</automated>
  </verify>
  <done>Approved passage inserted byte for byte; W3 green with NCs; every approved passage present once; no LOCKED_PATHS change.</done>
</task>

<!-- ============================== RANGE E ============================== -->

<task type="auto">
  <name>Task 9 (Range E): precondition gate; diff-scope and locked-tree check; the single 15.9c FULL; per-id reconciliation vs full_15_9.xml</name>
  <files>(scratch only: $QC/close.sh, $QC/full_15_9c.xml, $QC/check_15_9c.py, $QC/reconcile_15_9c.txt, $QC/diff_scope_15_9c.txt)</files>
  <action>
    1. Precondition: progress rows A B D D2 with rc 0; gate_159c.sh passes for Q-159C, FOLLOWUPS-159B, Q-159CWORD with line 2
       `Carter reply (verbatim, selected option): Approve as written`. Else STOP.
    2. Diff scope: `git diff --name-only $(cat $QC/start_15_9c.txt) HEAD` ⊆ (this plan's files_modified incl. the
       PLAN-CHECK reports, `<date>` as a glob)
       ∪ (test files in ledger_{B,D2} and redeclared_*) → `$QC/diff_scope_15_9c.txt`. Locked tree:
       `git diff --name-only <start> HEAD -- $(PYTHONPATH=src/python $PY -m ta_r4.r4_lock_gate paths)` empty (this covers
       run_qtl_coloc.R, ld_allele_join.R, qtl_orient.R, the ta_r4 Python and R trees, Snakefile.ta_r4, bin/r4_fire.sh,
       envs, config/ta_r4, config/susie_policy.yaml, the input sha manifests); plus `git diff --quiet <start> HEAD --
       src/legacy/region_analysis/scripts/run_susie_rss.R src/python/aggregate_qtl_coloc.py src/snakemake/rules
       .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/prelock_pilot_fits.tsv`. Last line `SCOPE OK`
       only when every check is empty; anything else = STOP.
    3. `$QC/close.sh` from `$Q9/close.sh`, junit `$QC/full_15_9c.xml`, PY = smoke_dev. `sbatch -p compute -A clintonlab_cpu
       -q normal --constraint=cascadelake --mem=160G -t 9:00:00 $QC/close.sh 15_9c`. Record job id, node, HEAD, elapsed,
       MaxRSS. OOM / TIMEOUT: resubmit once with --mem=192G or the QOS MaxWall; a second failure = STOP. Nothing commits
       while it runs.
    4. `$QC/ledger_15_9c.tsv` = `$QC/ledger_B.tsv` + `$QC/ledger_D2.tsv` (each must exist; no duplicate id). `check_15_9c.py`
       (from `$Q9/check_15_9.py`) vs `$Q9/full_15_9.xml`: removed == ledger renames; added == ledger `new`, each passed;
       declared and redeclared ids passed; every other id identical; 0 failed; totals == 2,997 + N_new; arithmetic line with
       `CHECK PASS` → `$QC/reconcile_15_9c.txt`. Checker NCs as 15.9 (`$QC/check_nc_15_9c.txt`).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test "$(tail -n 1 data/r4/tmp/w3f/q159c/diff_scope_15_9c.txt)" = "SCOPE OK" && test -z "$(git diff --name-only $(cat data/r4/tmp/w3f/q159c/start_15_9c.txt) HEAD -- $(PYTHONPATH=src/python /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -m ta_r4.r4_lock_gate paths))" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q159c/check_15_9c.py && grep -q "CHECK PASS" data/r4/tmp/w3f/q159c/reconcile_15_9c.txt</automated>
  </verify>
  <done>Preconditions gated; diff within the plan; the whole locked tree byte-identical; one FULL reconciled per id.</done>
</task>

<!-- ============================== RANGE F ============================== -->

<task type="auto">
  <name>Task 10 (Range F): close records — HANDOFF key RESOLVED, W4a depends_on, PLAN-INDEX, LOG, STATE, SUMMARY</name>
  <files>.planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-SUMMARY.md</files>
  <action>
    1. `git ls-remote origin refs/heads/m3-W2-aou-deltas` → `$QC/ls_remote_F.txt` (sha R). `$QC/handoff_15_9c.py` (format per
       standing rules): `W3f159c_qtl_none_statuses_PRE_15_9c` = the key's current text; the key = `RESOLVED <date> (15.9c,
       commits <B>, <D2>; Carter Q-159C 'it stays none' (in person) and Q-159CWORD 'Approve as written'): the three statuses
       stay method none; pre-fit counts (mode <full|fallback>) in manifests/qtl_none_status_counts.tsv; disclosed in DRAFT
       (l); no production code change; measurement code in src/python/prelock_tools and src/snakemake/scripts/prelock_tools`;
       `headline` / `status` / `resume_on_reconnect` superseded (old under `_PRE_15_9c` keys): NEXT = W4a-T3 lock
       presentation; "origin at R; commits after R (`git rev-list --count R..HEAD` = n) not pushed";
       `suite_baselines_ta_r4_latest` = the 15.9c FULL (old under `_PRE_15_9c`); `w4a_checkpoint.read_first` gains this
       plan's SUMMARY. Assert the key RESOLVED with its `_PRE_15_9c`; key count == before + added; every pre-existing string
       value still present; small diff (no reflow).
    2. W4a PLAN frontmatter `depends_on: ["ta-r4-W3f-15-9c-qtl-none-statuses"]`; one-line diff in the LOG.
    3. PLAN-INDEX 15.9c row (plan, commits, Q-159C / Q-159CWORD, counts summary and mode, FULL arithmetic); LOG entry; STATE
       ★ RESUME HERE (NEXT = W4a-T3 lock presentation; origin at R, commits after R not pushed; locked false;
       n_regions_min 7; prior block SUPERSEDED); SUMMARY (`## Commits`, `## Measurement` (method, fail-closed design,
       fidelity F1 per trait / F4 / F2 / F3 / S, costing and mode, job ids, counts table with arm stages, earlier
       evidence, sha256 of the prelock_tools files), `## Declared spec updates`, `## Re-declared ids`, `## New test ids`,
       `## Diff scope`, `## Scratch scripts by sha256`, `## Deviations`, `## OPEN for Carter` (incl. any hard_fail rows),
       "no SuSiE call ran on real data; no file under LOCKED_PATHS changed").
    4. PINS locally on the login node, as 15.9b Range K (a pins-only run, seconds):
       `$PY -B -m pytest tests/m3/test_source_freeze_pins.py -q -p no:cacheprovider --junitxml=$QC/f_pins.xml`; junit
       tests > 0, failures + errors == 0. `git fsck --connectivity-only`; commit `docs(ta-r4-W3f): 15.9c close — QTL none statuses measured before
       any fit and disclosed in (l); FULL reconciled; W4a depends_on 15.9c (no push)` — explicit paths. Append `F\t<sha>\t0`.
       No push.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && head -8 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md | grep -qF 'depends_on: ["ta-r4-W3f-15-9c-qtl-none-statuses"]' && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import json,yaml;b=json.load(open('.planning/HANDOFF.json'))['w4a_checkpoint']['production_blockers'];k='W3f159c_qtl_none_statuses';assert str(b[k]).startswith('RESOLVED') and k+'_PRE_15_9c' in b;assert all(yaml.safe_load(open(f'config/ta_r4/{f}.yaml'))['locked'] is False for f in ('coloc_priors','decision_rules','simulation'));assert yaml.safe_load(open('config/ta_r4/decision_rules.yaml'))['confirmatory']['n_regions_min']==7" && test -z "$(git status --porcelain -- .planning/HANDOFF.json .planning/STATE.md)"</automated>
  </verify>
  <done>Key RESOLVED with its prior text kept; W4a depends on 15.9c; resume records point at the W4a-T3 lock presentation with the measured push state; nothing pushed.</done>
</task>

</tasks>

<threat_model>
## Trust Boundaries
| Boundary | Description |
|----------|-------------|
| Carter's decisions → plan / DRAFT | bind only through sha256-gated files written by the orchestrator after an in-person answer |
| measurement harness → production code | stubs must change nothing before the first SuSiE call, must fail closed, and must never be part of the locked tree |
| measured counts → public text | DRAFT numbers must equal the committed counts, and the counts must come from faithful stand-ins |
| scratch → results tree | a measurement must not write where production fits or coloc outputs live |

## STRIDE Threat Register
| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-r4-159c-01 | Spoofing | Q-159C / follow-ups / Q-159CWORD records | mitigate | gate_159c.sh on committed blobs: sha256 pins, whole-line asserts, staging cmp, NCs exit 2; Hold first at the STOP; executor never writes a reply |
| T-r4-159c-02 | Tampering | a fit run under the name of a measurement | mitigate | exact-path match (incl. LEGACY_SCRIPT) and verified install, else rc 98 (T-B5 + NCs); `R4_STOP_ARMED` / `R4_STOP_INSTALLED` lines required on every run, else ABORT (T-B8); inherited `R4_STOP_*` stripped (T-B7); RJ canary on the compute node before any real data (Task 3 step 1b); sentinel on the real function stays absent (T-B4, canary); runner refuses the qtl_abf argv (T-B7); fit-ran tripwire aborts every array (T-B8); results listing (sizes, mtimes), repro fit bytes and pilot manifest unchanged |
| T-r4-159c-03 | Tampering | stub frozen into the pre-registered tree / active in production | mitigate | code in src/*/prelock_tools outside LOCKED_PATHS; locked-tree diff empty (Tasks 2a, 2b, 9); profile inert unless the flag is set (T-B1) |
| T-r4-159c-04 | Tampering | unfaithful or mislabelled counts (stand-in ≠ real fit, stub alters a branch, a bound shown as exact) | mitigate | T-B3/T-B6 on fixtures incl. overlap-before-panel; F1 per trait from named provenance sources, F4 blocking where comparable, F2 pre-declared sample, F3 all PASS, comparator NCs; S over overlap-passing rows; fallback labels follow the exit order (T-B9) and Task 4 verify rejects a bound labelled exact; W3 pins qualifiers; failure = STOP before counts |
| T-r4-159c-05 | Tampering | stale or changed inputs measured | mitigate | verify_inputs.verify per group + panel manifest before rows run; InputIntegrityError = STOP |
| T-r4-159c-06 | Repudiation | DRAFT numbers drift from the measurement | mitigate | counts manifest committed with rows-file sha256 and mode; test W3 pins DRAFT numbers and arm stages; passages_15_9c_check |
| T-r4-159c-07 | Information disclosure | push / OSF / lock | accept | none in 15.9c; push only on Carter's own word |
| T-r4-159c-08 | Denial of service | cluster cost of 3 × 116,550 row runs | mitigate | timing on the largest panels; stated 1,000 core-hour basis; chunked arrays ≤ 900 tasks under MaxSubmitPU; pre-declared static fallback; every sbatch has -t and --mem |
| T-r4-159c-09 | Tampering | silent test loss / out-of-scope edits | mitigate | junit test-count asserts, check_<range>.py, re-declaration rule, FULL per id vs full_15_9.xml, diff-scope + locked-tree check |
</threat_model>

<verification>
- gate_159c.sh passes for Q-159C (committed blob), FOLLOWUPS-159B and Q-159CWORD; NCs exit 2; gate_159b.sh still passes.
- New tests RED then GREEN with NCs (fail-closed, legacy script, tripwire); junit shows them run; check_B / check_D2 PASS;
  no file under LOCKED_PATHS changed.
- RJ canary PASS before any real data; fidelity F1 per EUR trait, F4 where comparable, F2 (mode full), F3 all rows, S
  (overlap-passing rows) PASS, comparator NCs fail; counts reconcile per arm to the 116,550
  manifest rows; no SuSiE call on real data; no ABORT; results listing and prelock_pilot_fits.tsv unchanged.
- Audit banked and dispositioned; wording inserted only after `Approve as written`; passages check PASS.
- Diff scope OK; FULL CHECK PASS vs full_15_9.xml; HANDOFF key RESOLVED; W4a depends on 15.9c; locked false;
  n_regions_min 7; nothing pushed.
</verification>

<success_criteria>
- Carter's "it stays none" stands with no code change, and he has seen the counts before the (l) text is inserted.
- Every QTL none status that exists before the fits is counted per arm from production code (or, under the pre-declared
  fallback, the exact static subset with the rest labelled not measured); qtl_susie_failed is honestly bounded.
- (l) names all three statuses, with QTL_legacy labelled as the repro comparator, in wording Carter approved; one FULL
  reconciled; W4a-T3 lock presentation is next.
</success_criteria>

## Revision 2 (plan-check 1)

Plan-check 1 (`ta-r4-W3f-15-9c-PLAN-CHECK-1.md`, BLOCK) and the orchestrator's decisions, each addressed:

| # | Issue | How addressed |
|---|---|---|
| 1 (BLOCK) | Range A stale after 83a867a2 / 43f325c8 | Precondition HEAD 43f325c8 or planning-only descendant; decision file gated as the committed blob and unchanged since 83a867a2 (dropped from Range A's commit and the "untracked" comment); push check = ls-remote sha recorded, da5c19e2 its ancestor; 83a867a2's correction asserted present, not redone; only the three remaining sites corrected (two HANDOFF `.pushed` fields with `pushed_PRE_15_9c_push`, 15.9b SUMMARY CORRECTED note; SUMMARY added to files_modified); status / resume → "15.9c executing" with `_PRE_15_9c_A`; truth 3 and Task 1 verify rewritten; Range F says "origin at R; commits after R not pushed"; HANDOFF written indent=1, ensure_ascii=False, trailing newline in every range |
| 2 (BLOCK) | Stop-before-fit fails open; LEGACY_SCRIPT path would fit | Exact `--file=` path match against `R4_STOP_SCRIPT` ∈ {CURRENT_SCRIPT, LEGACY_SCRIPT} / QTL_SCRIPT, else quit 98; post-`assignInNamespace` `identical()` check, else 98; runner refuses any non-QTL_SCRIPT argv (qtl_abf fallback); fit-ran tripwire (success / no_qtl_cs / no_gwas_cs / coloc_susie_error / qtl_susie_failed, unexpected rc, 98) aborts the whole array via `$QC/ABORT` + scancel; T-B4 on a LEGACY_SCRIPT fixture; T-B5 NCs for mismatch and install failure; Task 2 reads LEGACY_SCRIPT's naming / pre-call writes first |
| 3 | F1 checks only the legacy script | F4 (CURRENT_SCRIPT) blocking whenever ≥ 1 comparable fit; F1 kept for LEGACY_SCRIPT with fits from a different script sha marked not comparable; F1 ≥ 1 comparable PASS per EUR trait or STOP |
| 4 | New code in locked dirs; /rs1 literals | Code moved to `src/python/prelock_tools/` and `src/snakemake/scripts/prelock_tools/` (outside LOCKED_PATHS); sha256 recorded in DEC / SUMMARY; no `/rs1/researchers` / `/share/clintonlab` / `/gpfs_common` literal in new files (RJ, PY, repo by argument / env); test_storage_on_rs1 in Task 2's run |
| 5 | Costing on APOE only; threshold basis; fallback | Timed PYHIN1_1q23, BMI_5q13_3, APOE_19q13, SLC2A9_urate per arm; per-region extrapolation; threshold basis stated (≈ 4.3 × the committed 232.8 core-hour production estimate); pre-declared static fallback (empty QTL files + per-region panel branches exact; overlap / dataset / reached counts `not_measured`) selected automatically by `$QC/mode.txt` |
| 6 | QOS: 2,697 tasks vs 1001 / 1000 | ≤ 900 tasks per submission, tasks = group lists balanced by rows × panel MB, sequential submissions under MaxSubmitPU; > 6 submissions → fallback |
| 7 | F2 and timing pilot without -t / --mem; F2 size | Every sbatch has -t and --mem (captures, static, timing, F2, arrays, QUICK, FULL); F2 pre-declared sample: all non-reached rows + first 5 reached rows per group of 9p21_CDKN2A and FTO_16q12 on the stand-in side; the real-fit side is part of the QTL_legacy measurement |
| 8 | Weak verifies | Task 3 asserts ≥ 1 comparable PASS per EUR trait, no comparable mismatch, F3 present, F2 present and PASS in mode full; Task 4 asserts totals == the 116,550 rows read from config/ta_r4/qtl_manifest.tsv and arm stages; Task 2 asserts from junit that the new file's tests ran (no `-m` filter) |
| 9 | Byte-identity hand list incomplete | Task 2, 4 and 9 diff the whole `python -m ta_r4.r4_lock_gate paths` list (must be empty) plus run_susie_rss.R, aggregate_qtl_coloc.py, src/snakemake/rules, prelock_pilot_fits.tsv |
| 10 | QTL_legacy is a repro arm | `arm_stage` column in the counts manifest; show.md, (l) wording and test W3 (+ NC) label QTL_A3 / QTL_A2 production and QTL_legacy the repro comparator |
| 11 | T-B4 call counter ill-defined | Replaced by a sentinel prehook wrapping the REAL susieR::susie_rss (absent under the flag) plus no fit output at --output; NC with the install check removed writes the sentinel |
| 12 | `find` did not follow data/r4 | `find -L results data …` and `find -L data/r4/results` for the listing |
| 13 (nit) | Commit wording; gate modes | Range A commits the revised PLAN (tracked); decision-record mode named separately from multi-Q and 2-line modes, LABEL NC replaces asserted line 4 |

## Revision 3 (plan-check 2)

Plan-check 2 (`ta-r4-W3f-15-9c-PLAN-CHECK-2.md`, BLOCK on B1) and the orchestrator's decisions, each verified against the
code and addressed:

| # | Issue | How addressed |
|---|---|---|
| B1 (BLOCK) | Fallback called the per-region LD-panel branch exact, and S compared it per (arm, region), but the overlap exit precedes every LD-panel exit (verified: `if (n_snps_overlap < 50)` / "Only %d overlapping SNPs" comes before `ld_obj <- readRDS(opt$ld_matrix)`, `use_identity_under_gate` and every other LD / bridge stop in run_qtl_coloc.R) | <context> fact added. Fallback (Design 7 `summarise_fallback`, Design fallback paragraph, Task 4 step 1, truth 7): only `empty_qtl` and `gwas_unnamed` exact per row; other rows of a too_few_snps-branch region → `too_few_snps` / `fit_qtl_overlap_or_<r>` (outcome exact); of a hard-fail-branch region → `too_few_snps_or_hard_fail` / `fit_qtl_overlap_or_<r>` (bound); else `not_measured`; never a bare panel reason. S redefined: empty_qtl row by row, and the panel branch compared only over rows that passed the overlap check. T-B3 gains the overlap-49 + unexpected-class and overlap-49 + gated-identity fixtures; T-B9 pins S and the fallback on them, with NCs (S over all rows; fallback panel reason labelled exact). Task 4 verify rejects a bound labelled exact and requires `S PASS` (full) / `S N/A fallback`. Task 5 states which numbers are exact and which are bounds (with qualifiers), W3 pins the qualifiers (+ NC), show.md tags each number |
| F1 | Fail-closed layer rests on RJ sourcing R_PROFILE, unproven before real data | Profile prints `R4_STOP_ARMED <mode> <script>` and, after the verified install, `R4_STOP_INSTALLED <pkg>::<fn>`; capture and runner ABORT on any run missing either (T-B2/T-B4 pin the lines, T-B8 the ABORT; NC removes the line); rc 1 accepted as pre-fit only with both lines (reasoned in Design 5). Task 3 step 1b: RJ canary on the compute node with the production argv shapes (capture_run / make_runner on fixture inputs): current_97, legacy_97, runsusie_97 (no sentinel, no fit output) and mismatch_98; anything else = STOP before real data; verify asserts the four cases PASS. Capture / runner strip every inherited `R4_STOP_*` (incl. `R4_STOP_TEST_*`); T-B7 asserts the exact child env, and the CLI paths never set a test knob |
| F2 | F1 comparability under-specified (no script sha in fit JSONs) | Named sources (verified: receipt `git_sha`, `sha256`, `policy_sha256`; fit JSON `sumstats`, `variant_catalog_path`, `policy_hash`; manifests/legacy_code_sha256.tsv present at 49a8f47b with 62fbe9da…): script sha via that manifest at the receipt git_sha (LEGACY) or `git diff --quiet <git_sha> HEAD` (CURRENT); sumstats / catalogs / panel manifest rows at git_sha vs HEAD vs today; receipt LD sha256; policy (corrected in revision 4: sha256 of `arms.ARMS[arm]["policy"]` == receipt `policy_sha256`, and fit `policy_hash` == `digest::digest(yaml::read_yaml(…), algo="sha1")`); the region's regions_csv row. Un-annotated and early-exit fits → `NOT_COMPARABLE:no_names`, never a mismatch. Per-key `why` recorded; a trait left with 0 comparable is a reported STOP |
| F3 | Task 3 verify let F3 / F4 failures through; listing names-only; pilot check missing | Verify asserts 100 F3 rows all PASS (`comparable` n/a; 0 early exits expected from the eligibility table), F4 either comparable rows all PASS or one `NONE_COMPARABLE` row, NOT_COMPARABLE rows consistent, the pilot manifest sha256 vs `pilot_manifest_before.txt`, the listing with sizes and mtimes (`-printf '%p %s %T@\n'`), and `sha256sum -c` of the 96 repro_routeL `.fit.rds`; Task 4 verify repeats listing and repro-fit checks |
| F4 | F1 / F2 / F4 comparators had no NC | Comparators are module functions (`compare_names`, `compare_docs`) with T-B10 and NCs in Task 2b; on real data `$QC/nc_3.txt`: dropped / reordered / changed name → FAIL (F1, F4), one changed byte → FAIL (F2); verify counts the FAILs |
| F5 | PLAN-CHECK-1 / -2 untracked, not in files_modified | Both (and PLAN-CHECK-3 if it exists) added to files_modified and Task 1 `<files>`; Range A commits them by explicit path with the plan; Task 1 precondition widened to `git diff --name-only 43f325c8 HEAD` ⊆ {PLAN, PLAN-CHECK-1, -2, -3}; Task 1 verify asserts they are tracked and clean; Task 9 diff scope includes them; @-context lists both |
| F6 | Task 2 too large for one executor context | Split: Task 2a (profile + stand-in writer + their fixtures; T-B1, T-B2, T-B4, T-B5; new file test_stop_before_fit_profile.py; commit) and Task 2b (module; T-B3, T-B6–T-B10; commit). The RJ canary is Task 3 step 1b (needs 2b's capture_run / make_runner) |
| N1 | HANDOFF headline stale during execution | Range A sets `headline` and `status` to "15.9c executing; see / progress in data/r4/tmp/w3f/q159c/progress_15_9c.tsv" (old under `headline_PRE_15_9c_A` / `status_PRE_15_9c_A`); ranges B–E leave HANDOFF alone (accepted, stated); verify asserts both |
| N2 | PINS launcher | Task 10: PINS locally (pins-only, seconds) as 15.9b Range K, with junit checked |
| N3 | `find -L results data` walked all of data/ | Task 3 step 7 searches only named QTL output roots (`<results_root>/qtl_coloc` from config/pipeline*.yaml, `results_lsweep_L*/qtl_coloc`, `results/legacy/region_analysis` qtl subdirs at maxdepth 3, `data/r4/results/*/coloc` / `qtl_coloc`), recorded in `$QC/qtl_roots.txt`, under a short sbatch |
| N4 | T-B4 legacy case must use the real script path | T-B4 runs `data/r4/legacy_code/run_susie_rss_3dd76df.R` on fixture inputs, fails (not skips) if absent or its sha256 ≠ 62fbe9da…; NC with a copy → rc 98 fails the test; Task 2a verify asserts a legacy test ran and none skipped |
| N5 | W3 vs `-m "not r4_heavy"` | W3 is not marked r4_heavy (stated in its behaviour; NC: `-m r4_heavy` collects 0 W3 tests); Task 8 verify writes junit and asserts W3 tests ran, none skipped |

Verified at planning time (2026-12-05, HEAD 43f325c8): the overlap-before-LD order in run_qtl_coloc.R; `library(susieR)` at
the top of run_susie_rss.R and LEGACY_SCRIPT, `library(coloc)` / `library(susieR)` at the top of run_qtl_coloc.R; receipt and
fit JSON fields; legacy_code_sha256.tsv at 49a8f47b and today's 62fbe9da…; fits_repro_sha256.tsv (192 repro_routeL rows);
no ~/.Rprofile / ~/.Renviron; `QTL_COLOC_DIR = os.path.join(config["paths"]["results_root"], "qtl_coloc")`; the
`r4_heavy` marker in tests/ta_r4/conftest.py and QUICK's `-m 'not r4_heavy'` in $Q9/close.sh.

Not resolvable at planning time (left to execution, each with a defined outcome): whether any pilot fit is comparable for
F4 (0 → one NONE_COMPARABLE row, "no real-data check of CURRENT_SCRIPT names", shown to Carter); whether provenance leaves
each EUR trait ≥ 1 comparable repro_routeL fit (else a reported STOP); whether the timing puts the run in full or
fallback mode; whether LEGACY_SCRIPT's naming matches CURRENT_SCRIPT's (Task 2a read_first; checker read it and expects
PASS; a difference = STOP); whether the RJ canary passes on the compute node (else STOP before real data).

## Revision 4 (plan-check 3)

Plan-check 3 (`ta-r4-W3f-15-9c-PLAN-CHECK-3.md`, BLOCK on B1), each verified against the code and addressed:

| # | Issue | How addressed |
|---|---|---|
| B1 (BLOCK) | Policy comparability used `git hash-object`; both scripts write `result$policy_hash <- digest::digest(policy, algo = "sha1")` of `yaml::read_yaml(opt$policy)` (verified in run_susie_rss.R and LEGACY_SCRIPT, both `library(digest)`), so every named fit would be NOT_COMPARABLE:policy and F1 would STOP | Policy rule: sha256 of `arms.ARMS[arm]["policy"]` (repro_routeL → `POLICY` = config/susie_policy.yaml, verified in arms.py) == receipt `policy_sha256`, and where the fit JSON has `policy_hash`, == `digest::digest(yaml::read_yaml(<arm policy>), algo="sha1")` from one RJ call, recorded in `detail`. `comparability` exported; T-B10 cases (matching digest → comparable; one policy value changed → `NOT_COMPARABLE:policy`) with an NC (git hash-object rule fails the matching case); real-data NC row `nc F1 policy FAIL`. Revision 3 F2 row corrected |
| F1 | Canary did not assert that every input path was replaced | `canary_guard`: every path-valued argv element except the script, `--regions-csv` and `--policy` must resolve under `$QC/canary/fixtures`, `--output` under `$QC/canary/`, checked before submission (failure = STOP, nothing submitted); argv recorded in `canary_15_9c.tsv` (verify asserts non-empty); T-B7 case with one unreplaced real path raising before any subprocess, plus an NC |
| F2 | F2 stand-in side for QTL_legacy contradicted the runner rule | Design 4: explicit `make_runner(..., gwas_fit_override=D)` that rewrites `--gwas-fit` (incl. QTL_legacy) only when given, D and stand-ins under `$QC`; used only by the F2 stand-in pass (Task 3 step 6, `$QC/standin_F2`); default runner (Task 4, costing, F2 real side, canary) never sets it; T-B7 tests it, NC applies it without the argument |
| N1 | Commit / production_blockers text named an outdated check | Both now say revision 4 and plan-checks 1–k, k = the last PLAN-CHECK-<k>.md present; PLAN-CHECK-3 (and -4 if a narrow round 4 runs) in files_modified, precondition, Range A commit and verify; PLAN-CHECK-3 @-referenced |
| N2 | nc_3 verify counted the substring FAIL | Structured rows `nc\t<check>\t<case>\t<PASS\|FAIL>`; verify asserts the expected (check, case) set — F1 drop / reorder / change / policy, F4 drop / reorder / change when F4 has a comparable key, F2 byte in mode full — all FAIL |
| N3 | Second `too_many_variants` exit | Design 2 states both CURRENT_SCRIPT `too_many_variants` exits (cap before LD, and after LD restriction) are pre-fit allowed early exits |
| N4 | Task 3 size | Pre-declared split point after step 5 (mode fixed): `B3a` progress row, fresh executor resumes at step 6; no other split |

## Revision 5 (plan-check 4)

Plan-check 4 (`ta-r4-W3f-15-9c-PLAN-CHECK-4.md`, FLAG only), each addressed:

| # | Issue | How addressed |
|---|---|---|
| F1-guard | "path-valued argv element" undefined; interpreter, `ld_dir_unused`, allowlist gaps, symlinks | Task 3 step 1b defines `canary_guard`: exempt `env`, `SUSIE_MAX_VARIANTS=…`, the interpreter, the script; path flags per script (fit: `--sumstats --ld-dir --ld-file --variant-list --output`; QTL: `--gwas-fit --qtl-sumstats --ld-matrix --variant-list --output`); known non-path flags frozen from the current builders and pinned by a test; any other flag raises; realpath + commonpath (relative values against cwd); CURRENT's `--ld-dir` replaced by a non-existent path under the fixtures. T-B7 parametrized over every path flag, plus unknown-flag and symlink-escape cases |
| F2-CLI | No CLI for the override; stand-in output location | CLI `run --gwas-fit-override D`, used only by the F2 stand-in sbatch; stand-in docs / tmp under `$QC/standin_F2/` only, never `$QC/rows/`; Task 4 verify asserts `timing_array.sh` and `run_array.sh` never pass `--gwas-fit-override` and no stand-in path under `$QC/rows` |
| N1 | PLAN-CHECK-4 conditional; stale "revision 3" | PLAN-CHECK-4 unconditional in files_modified, @-context, Task 1 `<files>`, precondition, Range A commit, and the verify's `ls-files --error-unmatch` and porcelain-clean checks; commit / production_blockers text say revision 5, plan-checks 1–4; files_modified comment and Task 1 `<done>` updated |

<output>
After completion (Range F), create `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-9c-qtl-none-statuses-SUMMARY.md`
</output>
