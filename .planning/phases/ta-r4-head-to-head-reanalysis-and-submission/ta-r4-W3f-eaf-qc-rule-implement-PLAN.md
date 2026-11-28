---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.8f4
slug: W3f-eaf-qc-rule-implement
type: execute
wave: 15.8f4
depends_on: ["ta-r4-W3f-eaf-qc-rule-design"]
gap_closure: true
files_modified:
  # every branch
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158QC-reply-<date>.txt     # orchestrator-written, committed as received
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158QC-typed-2026-11-28.txt     # orchestrator-written typed record of the Q-158QC reply
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt  # orchestrator-written, committed as received
  - .planning/DECISIONS.md                                                                                       # Q-158QC + Q-158BATCH3 DECs
  - .planning/HANDOFF.json
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
  - .planning/STATE.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-implement-SUMMARY.md
  # rule branches C1 / C2 (either scope), C3, C4 only (the C5 branch touches none of these)
  - config/ta_r4/eaf_qc_rule.yaml                                                                                # NEW: the rule parameter, from the gated replies
  - config/ta_r4/data_sources.yaml                                                                               # r4_eafqc sub-entries of the 8 sumstats entries
  - src/python/ta_r4/eaf_qc_apply.py                                                                             # NEW: producer of the filtered copies
  - src/python/ta_r4/paths.py                                                                                    # sumstats_path switch + pre_qc_sumstats_path + eafqc_sumstats_path
  - src/python/ta_r4/orientation_eaf.py                                                                          # only if the Task 2 probe shows a read through sumstats_path (diagnostic repoint)
  - src/python/ta_r4/eaf_qc_candidates.py                                                                        # only if the Task 2 probe shows a read through sumstats_path (diagnostic repoint)
  - tests/ta_r4/test_eaf_qc_apply.py                                                                             # NEW: 6 junit ids
  - tests/ta_r4/test_sumstats_orient_consumers.py                                                                # declared spec update
  - tests/ta_r4/test_sumstats_orient_draft.py                                                                    # declared spec update
  - tests/ta_r4/test_sumstats_orient.py                                                                          # declared spec update (orchestrator ruling 2026-11-28)
  - tests/ta_r4/test_measure_fit_eligibility.py                                                                  # declared spec update (lines 50 and 140-141 literals)
  - tests/ta_r4/test_eaf_qc_candidates.py                                                                        # declared spec update (G hygiene grep)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_sha256.tsv               # rows appended only
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_applied.tsv                   # NEW
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/w3f_fit_eligibility_eafqc.tsv        # NEW (w3f_fit_eligibility.tsv unchanged)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_ld_bounds.tsv                 # NEW
  # data outputs (not git-tracked; pinned): data/r4/sumstats/<trait>.<anc>.r4_eafqc[_<ref>].tsv.bgz and .tbi
autonomous: false
requirements:
  - REQ-OSF-PREREG
  - REQ-SNAKEMAKE-CI

must_haves:
  truths:
    - "Every gate of 15.8f3 passes again exactly as `$Q8/gate_15_8f3.txt` records them (gate_157j.sh; gate_158.sh with every QID through Q-158EAFC and Q-158UKAF; gate_158batch.sh for Q-158BATCH and Q-158BATCH2; the tracked-file checks; gate_158r2.sh; gate_158a2.sh Q-158OR Q-158PAL Q-158EL). Q-158QC is added to gate_158.sh by full file name (`F[]`) with the sha256 the orchestrator stated in the 15.8f4 resume message (a missing value or a mismatch is STOP), its question `sed`-copied from line 1, `tail -n 1` asserted and three NCs exiting 2; Q-158BATCH3 is added to gate_158batch.sh with sha256 d26fb8245e6fc8f9fbc30266c8a1d1ccde528f77dbc9830053011db0772b042b and each of its four reply lines asserted, three NCs exiting 2. Q-158QC's line 1, from after its `Question Q-158QC (<date>): ` prefix, equals `$Q8/eafqc_question_15_8f3.txt` from after the same prefix if that file has one (the comparison holds whether or not the file carries the prefix and whatever date either names), and its three table sha256 values equal `sha256sum` of the three committed 15.8f3 candidate manifests now"
    - "The Q-158QC label selects the branch by the fixed table in <question>. `Hold`, or `Other` in its free-text form, means STOP before any edit. Each of the seven candidate labels selects its branch. The label list in this plan equals the `Options, in this order` list of the committed 15.8f3 PLAN (parsed; else STOP and re-plan). The executor never writes, answers or edits a reply file"
    - "Branches C1 / C2 / C3 / C4: the rule is a parameter, config/ta_r4/eaf_qc_rule.yaml, written once by `$Q8/rule_15_8f4.py` from the gated replies. It holds the label, candidate, scope, the tolerance constant's name and value read from orientation_eaf (0.1 for C1 / C4 and 0.2 for C2's DELTA_MIN, the only values offered, Carter Q-158BATCH2 Q3; asserted), the palindrome handling (C1 / C2: the 15.8f3 palindrome rule, Carter Q-158BATCH2 Q2; kept as is by Carter Q-158BATCH3 Q1, `Keep it, MAF from reference`; C3 / C4: not part of the option, palindromic rows kept, as 15.8f3 defines them), the Q-158BATCH3 answers (off-catalog rows filtered; A1 / QTL read the fit arm's filtered copy; min-LD crossings proceed with a planned code fix), and every reply path and sha256. eaf_qc_apply.py reads the rule only from that file; nothing in it is typed by the executor"
    - "Input-level branches (C1 ancestry scope, C2 ancestry scope, C3, C4) write 8 filtered copies, data/r4/sumstats/<trait>.<anc>.r4_eafqc.tsv.bgz (+ .tbi), one per oriented input (Carter Q-158BATCH2 Q1: rewrite the oriented sumstats). Arm-scope branches (C1 / C2 arm scope) write 16, data/r4/sumstats/<trait>.<anc>.r4_eafqc_<ref>.tsv.bgz, for each ref in ARM_REFERENCE of the input's ancestry (EUR: eur489, ukb_neale; AFR: afr661, afr504). Every copy equals its oriented input with exactly the removed lines deleted: header, every other line and its order byte-equal; no flip, no rewrite. An independent re-read (`verify_removal`) that shares no selection code with `apply` checks this"
    - "The removed lines equal, key by key and by count per (input, reference, region, class), the 15.8f3 removed-manifest rows whose rule column (C1_anc / C1_arm_<ref> / C2_anc / C2_arm_<ref> / C3 / C4) is `true`. For palindromic rows under C1 / C2 that column already is the palindrome rule (removed iff the candidate test removes them, or the scope's reference MAF ≥ 0.4). Under C3 / C4 palindromic rows are not removed. Window rows outside the variant catalog are filtered too (Carter Q-158BATCH3 Q2 `Apply to them too`; the whole file is rewritten, so every consumer, A1 allvars included, reads the filtered input): their removals equal, key by key, 15.8f3's off-catalog measurement (the manifest rows / block its SUMMARY names for them) and an independent recount through the rule functions. Any difference = STOP. Catalogs are NOT rebuilt (orchestrator 2026-11-27): they stay byte-identical, and for every one of the 815 production fit keys the pre-LD subset reconstructed from the filtered copy equals catalog ∩ filtered input and equals the 15.8f3 fit-keys manifest's after-value (STOP on any difference)"
    - "Production reads the filtered copies through ONE switch, paths.sumstats_path for route r4. Input-level: eafqc_sumstats_path(trait, anc). Arm scope: eafqc_sumstats_path(trait, anc, EAFQC_ARM_REFERENCE[arm]), where EAFQC_ARM_REFERENCE is a literal equal to eaf_qc_candidates.ARM_REFERENCE. No frozen script, R script, rule file or Snakefile is edited in any branch (both scopes resolve through paths.py, which no freeze pin covers; checked by PINS). Repro / legacy routes, catalog_source_sumstats_path and oriented_sumstats_path are unchanged. The 15.8f / 15.8f2 / 15.8f3 diagnostics keep reading the oriented inputs (pre_qc_sumstats_path), and their manifest rebuild tests A, B, D, E, F, G pass byte for byte after the switch"
    - "Everything else is byte-identical, proved by `$Q8/untouched_15_8f4.py` before the first edit and after the last commit (sbatch). Every catalog in catalogs_sha256.tsv and every panel in the panels_*.tsv manifests equals its pin on disk. Every pre-existing row of sumstats_r4_sha256.tsv equals disk, and the old manifest bytes are a prefix of the new (`cmp -n`). w3f_fit_eligibility.tsv, the 15.8f / f2 / f3 manifests, the DRAFT, and config/ta_r4 except the two named files are unchanged (`git diff --quiet <start> HEAD`). The data/r4/results tree's names, sizes and mtimes are equal before and after (no content read). `git diff --name-only <start> HEAD` ⊆ files_modified"
    - "Eligibility is re-measured on the filtered inputs by measure_fit_eligibility plan / run / summarise (cap 0, early exit, no fit, as 15.5 and 15.8a4) into the new manifest w3f_fit_eligibility_eafqc.tsv: 815 rows, measured set == the 83 of w3f_fit_eligibility.tsv. Identities, each a STOP: (a) bound rows differ from w3f_fit_eligibility.tsv only in sumstats_sha256, which equals the filtered copy's pin; (b) for every measured row, n_variants_pre_ld(new) == n_variants_pre_ld(old) − (removed lines in that key's reconstructed pre-LD subset); (c) n_variants(new) == n_variants(old) − (removed lines in its variant set); (d) both equal the 15.8f3 fit-keys manifest's after-values for the chosen candidate × scope; (e) the fit keys whose 16,000-cap eligibility changes are exactly the 15.8f3 `eligible` crossings for that candidate × scope. A cap crossing is informational (orchestrator 2026-11-27: R2 is informational) and is reported, not a STOP; only a mismatch with 15.8f3 is a STOP"
    - "Min-LD bounds (min_ld_overlap, min_ld_coverage, min_ld_min_use, read from each arm's policy, never typed) are measured, not reconstructed. The keys are every production fit key whose variant input the rule changes, plus the 83. The same cap-0 argv runs twice under Slurm, with `--sumstats` = the oriented copy and = the filtered copy. The min-LD gate (assert_declared_ld_authoritative, run_susie_rss.R:1080) runs before the cap exit, but the cap-0 early-exit JSON carries only n_variants, n_variants_pre_ld and cap_stage. So for rc 0, ld_status = `accepted`, overlap = n_variants and coverage = n_variants / n_variants_pre_ld (the overlap / coverage definitions at run_susie_rss.R:406 and :481); for rc ≠ 0, ld_status = `LD_DECLARED_REJECTED` and overlap / coverage / reason are parsed from the `LD_DECLARED_REJECTED: reason=… overlap=… coverage=…` stderr line (any other non-zero exit = STOP). These go per key into manifests/eaf_qc_ld_bounds.tsv. A `before` run must have rc 0 exactly where 15.8f3's *_ok_before flags for that key are all true; a key whose 15.8f3 flags say a bound already fails before is recorded, not a STOP, and a before-result disagreeing with those flags = STOP. An `after` crossing that the run observes but 15.8f3 did not list = STOP; a crossing 15.8f3 listed that the run does not observe is recorded in the LOG and eaf_qc_ld_bounds.tsv, not a STOP. An observed listed crossing does not stop this plan (Carter Q-158BATCH3 Q4 `Plan the code fix`): the crossing fits are recorded in eaf_qc_ld_bounds.tsv and the LOG, and a follow-on plan, ta-r4-W3f-minld-method-none (run_susie_rss.R records method none on a min-LD crossing; a frozen-script change in its own plan), is opened as a PLAN-INDEX row `NOT YET PLANNED` and HANDOFF OPEN `W3f158f4_minld_method_none_followon`, naming the crossing fits and stating that 15.8g and W4a must depend on it; with no crossing neither is created"
    - "Branch C5: no code, config, sumstats, pin or eligibility change (`git diff --quiet <start> HEAD -- src config tests data/r4/sumstats .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests`); no new test id"
    - "The DRAFT is not edited (`git diff --quiet <start> HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md`). `$Q8/disc_text_15_8f4.py` writes the disclosure passages from the committed 15.8f2, 15.8f3 and 15.8f4 manifests (sha256 checked against HEAD's blobs), using the templates of <disclosure>: (1) the finding and the correction, or for C5 the finding with no filter; (2)–(3) the (c) input-list and measured-counts updates (C1–C4); (4) the kriging_rss post-lock diagnostic clause (every branch, Carter Q-158BATCH2 Q4). Every number is read and none typed. Measured values are unlabelled; every literature or release-description value carries `(cited, not measured)`. Forbidden words are asserted absent. A dry run inserts all passages in place, runs test_amendment_text.py, test_prelock_pilot_fits.py, test_sumstats_orient_draft.py and test_estimands.py, records the failing ids, asserts they equal the expected 15.8g spec-update set of <disclosure>, and restores the DRAFT (sha256 equal after)"
    - "Tests: 6 new junit ids (branches C1–C4; 0 in branch C5), RED before the code and GREEN in one dedicated sbatch run; every NC fails its test. Declared spec updates are exactly those found by running, before and after the switch, every test file that names sumstats_path, oriented_sumstats_path or `r4_oriented`. Each must be a test whose claim is `production reads the oriented copies`, or the 15.8f3 G grep clause; anything else failing = STOP. Then the targeted tests, QUICK (`pytest tests/ta_r4 -m 'not r4_heavy'`), this plan's r4_heavy test 4 and PINS run under Slurm. No FULL (Carter Q-158BATCH Q1; the only FULL is 15.8g's)"
    - "The plan ends at ONE blocking human-action STOP, Q-158DISC. Options: `Hold — do not insert` (first) / `Approve as written` / `Reword (give the wording)` / `Other`, none labelled Recommended. Line 1 stands on its own. The orchestrator writes the reply and states its sha256; the executor never writes or answers it"
    - "No fit, PIP, fit object, coloc or result content is read. No pilot information is read, and the pre-lock pilot fits are not re-run after the correction (orchestrator 2026-11-27); the disclosure states that they predate the correction. No download; no OSF, lock or push; decision_rules.yaml locked: false; n_regions_min 7. Slurm only for compute; explicit paths in every commit"
  artifacts:
    - path: "src/python/ta_r4/eaf_qc_apply.py"
      provides: "rule loader, apply / verify_removal, pin, CLI; rule functions imported from eaf_qc_candidates"
      exports: ["RULE_LABELS", "RULE_COLUMN", "load_rule", "row_flags", "apply", "verify_removal", "qc_outputs", "applied_manifest", "main"]
    - path: "config/ta_r4/eaf_qc_rule.yaml"
      provides: "the chosen rule as a parameter, bound to the gated replies by sha256"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_applied.tsv"
      provides: "per (input, reference, region, class): rows evaluated, removed, kept; source and output sha256"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/w3f_fit_eligibility_eafqc.tsv"
      provides: "N1 eligibility on the filtered inputs"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_ld_bounds.tsv"
      provides: "measured min-LD status before / after per changed fit key"
    - path: "tests/ta_r4/test_eaf_qc_apply.py"
      provides: "6 tests"
  key_links:
    - from: "src/python/ta_r4/paths.py sumstats_path"
      to: "data/r4/sumstats/*.r4_eafqc*.tsv.bgz"
      via: "route r4 switch"
      pattern: "eafqc_sumstats_path"
    - from: "src/python/ta_r4/eaf_qc_apply.py"
      to: "config/ta_r4/eaf_qc_rule.yaml"
      via: "load_rule"
      pattern: "eaf_qc_rule.yaml"
    - from: "Q-158DISC question line"
      to: "manifests/eaf_qc_applied.tsv, the 15.8f2 / 15.8f3 manifests"
      via: "every number filled by script; sha256 listed"
      pattern: "Q-158DISC"
---

<objective>
Implement the allele-frequency QC rule that Carter chooses at Q-158QC (15.8f3) on all 8 r4 sumstats inputs. The rule
is a parameter read from his gated reply. Every production fit, colocalization and QTL job then reads the filtered
rows. Catalogs, panels and every other artifact stay byte-identical. Re-measure eligibility: the 16,000 cap and the
min-LD bounds. Draft, from the measured numbers, the DRAFT text for Carter's single wording approval (Q-158DISC; Carter
Q-158BATCH Q4). It discloses the asthma / type 2 diabetes finding and the correction (for C5, the finding with no
filter). It also pre-registers kriging_rss as a post-lock diagnostic (Q-158BATCH2 Q4). 15.8g then inserts the
approved text, reviews and closes.
Output:
- Q-158QC and Q-158BATCH3 DECs.
- For C1–C4: the rule parameter, the producer module, 8 or 16 filtered copies (pinned), the path switch, the
  eligibility and min-LD manifests, and 6 tests.
- The disclosure passages, the records, and the Q-158DISC question.
No push.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<question>
All replies gated in 15.8f3 are re-gated exactly as there: Q-157J; the 2026-11-25 replies; Q-158R2, Q-158OR, Q-158PAL,
Q-158EL; Q-158DIG … Q-158AEIM; Q-158AEIW; Q-158EAFC; Q-158UKAF; Q-158BATCH
(`bbb5b982ce37bb9e98058e691df33146b4ce1317bc4b4a7011d1bbc9ab012ed5`); Q-158BATCH2
(`184c639a85fe35ca1a23f1d2e232b74c6ab42d6a49593414dd7d50c73e9494e4`). Effects of Q-158BATCH2 here:
- Q1 `Rewrite oriented sumstats (Recommended)`: input-level rules rewrite the 8 oriented files as filtered copies. The
  arm-scope branch uses the same mechanism per reference population, with no frozen-script edit (<context>).
- Q2 `Remove ambiguous ones (Recommended) — …`: C1 / C2 remove palindromic SNVs by the 15.8f3 palindrome rule.
- Q3 `Offer only 0.1 (Recommended)`: tolerance 0.1 (C2 at 0.2), asserted in the rule file.
- Q4 `Pre-register as diagnostic (Recommended)`: passage 4 of <disclosure>.

Q-158QC (asked at the 15.8f3 Task 4 STOP; answered before this plan runs).
- File: `W3f-carter-15-8-Q-158QC-reply-<YYYY-MM-DD>.txt`, written by the orchestrator, sha256 stated in the 15.8f4
  resume message.
- The reply file is found by glob (`W3f-carter-15-8-Q-158QC-reply-*.txt`, exactly one), so its date may be the
  executor's or the orchestrator's.
- Line 1, after stripping a leading `Question Q-158QC (YYYY-MM-DD): ` (regex
  `^Question Q-158QC \(\d{4}-\d{2}-\d{2}\): `), equals `$Q8/eafqc_question_15_8f3.txt` with the same prefix stripped
  if present (15.8f3 may write the file with or without it). Line 2 is the reply line.
- Labels are exactly as 15.8f3 <question> lists them; Task 1 parses that list from the committed 15.8f3 PLAN and
  asserts equality.

Branch table:

| label (line 2 after `Carter reply (verbatim, selected option): `) | branch | candidate | scope | tolerance (imported) | removed-manifest column |
|---|---|---|---|---|---|
| `Hold` | STOP, nothing edited | — | — | — | — |
| `C1 ancestry scope` | input-level | C1 | ancestry | orientation_eaf.COMPLEMENT_TOL (0.1) | `C1_anc` (palindromic rows: the palindrome rule) |
| `C1 arm scope (each arm against its own panel's population; arms get different variant inputs)` | arm | C1 | arm | orientation_eaf.COMPLEMENT_TOL (0.1) | `C1_arm_<ref>` (likewise) |
| `C2 ancestry scope` | input-level | C2 | ancestry | orientation_eaf.DELTA_MIN (0.2) | `C2_anc` (likewise) |
| `C2 arm scope (each arm against its own panel's population; arms get different variant inputs)` | arm | C2 | arm | orientation_eaf.DELTA_MIN (0.2) | `C2_arm_<ref>` (likewise) |
| `C3` | input-level | C3 | - | true-token set as 15.8f3 measured it | `C3` (palindromic rows kept) |
| `C4` | input-level | C4 | - | orientation_eaf.COMPLEMENT_TOL (0.1) | `C4` (palindromic rows kept) |
| `C5 (no filter, disclose only)` | C5 | C5 | - | — | — |
| free text (`Carter reply (verbatim): …`, the `Other` option) | STOP: re-plan for the text | — | — | — | — |

Q-158BATCH3 (answered 2026-11-27; replaces the Q-158F4D questions this plan first drafted). File
`W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt`, sha256 `d26fb8245e6fc8f9fbc30266c8a1d1ccde528f77dbc9830053011db0772b042b`,
9 lines, gated by gate_158batch.sh in its own block (sha256 and each reply line asserted as the whole line). Labels and
effects:
- Q1 `Keep it, MAF from reference (Recommended)`: the BATCH2 palindrome rule of C1 / C2 stands as 15.8f3 defines it
  (reference MAF, never the input's EAF). Palindromic SNVs are already dropped from every fit by the allele-aware join,
  so it changes only the filtered files and the pre-LD subset / coverage counts.
- Q2 `Apply to them too (Recommended)`: off-catalog window rows are filtered by the same rule.
- Q3 `Their arm's filtered copy (Recommended)`: under arm scope, A1 and QTL_A3 / QTL_A2 read their fit arm's filtered
  copy. commands.py and run_qtl_group_r4.py are not edited.
- Q4 `Plan the code fix`: a min-LD crossing does not stop this plan; see must_haves truth 9.

Q-158DISC (this plan's question, asked at the Task 4 STOP). Reply file, exactly two lines:
- line 1: `$Q8/disc_question_15_8f4.txt` verbatim (template in <disclosure>);
- line 2: `Carter reply (verbatim, selected option): <label>`, or for Reword / Other `Carter reply (verbatim): <text>`.
Options, in this order: `Hold — do not insert` / `Approve as written` / `Reword (give the wording)` / `Other`. The
first is non-approving because auto-advance selects the FIRST option at a blocking gate. None is labelled Recommended.
The orchestrator shows Carter line 1 itself, not a summary. The ORCHESTRATOR writes the reply byte-for-byte as
`W3f-carter-15-8-Q-158DISC-reply-<YYYY-MM-DD>.txt` and states its sha256 in the 15.8g resume message.
</question>

<context>
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-SUMMARY.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-asthma-eur-eaf-complement-check-SUMMARY.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-sumstats-orientation-harmonize-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-sumstats-orientation-consumers-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-sumstats-orientation-eligibility-and-draft-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH-reply-2026-11-27.txt
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH2-reply-2026-11-27.txt
@src/python/ta_r4/sumstats_orient.py
@src/python/ta_r4/paths.py
@src/python/ta_r4/measure_fit_eligibility.py

Variables:
- `$Q8` = data/r4/tmp/w3f/q158
- `PY=/rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11`
- `RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript`
- `BIN=/rs1/researchers/c/ckclinto/conda_envs/hlp_haplogroups/bin`: bgzip and tabix, the tools and versions that
  15.8a2's harmonize report JSON recorded; read them from it and assert `--version` equal.

Start: `git rev-parse HEAD > $Q8/start_15_8f4.txt`. HEAD must be 15.8f3's last commit as its SUMMARY records it, or
`git diff --name-only <that> HEAD` must touch none of this plan's inputs (else STOP).

**Standing rules.**
- 15.8 shared protocol: 15.8a `<protocol>`, ta-r4-W3f-collector-drop-audit-PLAN.md.
- Carter Q-158BATCH: Q1, targeted tests + QUICK + PINS here (the only FULL is 15.8g's); Q4, this plan drafts the text
  and holds the single approval stop.
- Carter Q-158BATCH2: Q1–Q4 as in <question>.
- Carter Q-158BATCH3: Q1–Q4 as in <question>.
- Orchestrator 2026-11-27: pre-lock pilot fits are not re-run (the disclosure says they predate the correction); R2
  (eligibility change) is informational; catalogs are not rebuilt; targeted tests + this plan's r4_heavy test, FULL
  only in 15.8g; the new eligibility manifest and the kriging OPEN item are accepted.
- Memories:
  - feedback_fix_the_producer_not_just_the_consumer: one producer, one path switch, no consumer filters.
  - feedback_fixing_a_split_unpins_what_it_pinned: the diagnostics are repointed to the oriented inputs, proved by
    their byte rebuilds.
  - feedback_declared_input_is_not_the_read_path: the switch is proved on rendered argv, not on declarations.
  - feedback_green_assertion_needs_a_negative_control.
  - feedback_negative_control_defeated_by_bytecode_cache: PYTHONDONTWRITEBYTECODE=1, restore by copy, sha256 equal.
  - feedback_grep_gate_matches_text_not_meaning: behaviour / ast / exit-code pins.
  - feedback_a_count_is_a_claim_scope_and_reconcile.
  - feedback_gsd_automode_bypasses_blocking_fire_gates: Q-158DISC option order.
  - feedback_slurm_not_lsf: `sbatch -p compute -A clintonlab_cpu -q normal -t …`; RSCRIPT absolute.
  - feedback_multi_terminal_staging: explicit paths.

**Input-level mechanism (Carter Q-158BATCH2 Q1).**
- One producer writes filtered copies beside the oriented ones. That is the 15.8a2 / a3 pattern.
- Every production consumer already resolves its sumstats through the single function paths.sumstats_path:
  commands.fit_command / verify_command / coloc_command / coloc_verify_command, run_qtl_group_r4, run_aggregation
  cross-purity, and the ta_r4_finemap / ta_r4_coloc / ta_r4_qtl rules. That function returns the filtered copies.
- Pins are appended only; existing rows are never rewritten.
- Catalogs and panels are untouched, because they are built from catalog_source_sumstats_path.
- Every production job's in-job sha256 check covers the filtered bytes it reads.
- No R script, rule shell, Snakefile, LOCKED_PATHS entry or freeze-pinned file changes.

**Arm-scope mechanism (same "no frozen-script edit" preference; none is needed).**
- One filtered copy per (input, reference population): 16 files.
- paths.sumstats_path(trait, anc, arm) picks the copy by EAFQC_ARM_REFERENCE[arm]. That is per-arm variant exclusion
  at the fit-input stage, through the same one function.
- Each arm's fit, coloc (incl. A1 inside A3_1kg / AFR661_A3), QTL and cross-purity commands therefore read its
  reference's copy (Carter Q-158BATCH3 Q3). commands.py and run_qtl_group_r4.py are not edited; paths.py is not
  freeze-pinned (tests/m3/test_source_freeze_pins.py names no ta_r4 file; confirmed by PINS before and after).
- A read-time alternative would add an exclusion-list argument to run_susie_rss.R, run_coloc_pair_r4.R (A1 allvars
  reads raw region rows), run_qtl_coloc.R and cross_purity. That is four frozen scripts, each a place to miss the
  filter, and the in-job sha256 would no longer describe the variant input. It is not used.
- If the executor finds any production consumer that does not resolve sumstats through paths.sumstats_path, so that
  only a frozen-script edit could filter it, that is STOP for Carter. Report the file:line; never edit it.

**Why a new eligibility manifest (decided here).**
- w3f_fit_eligibility.tsv is the record of the oriented inputs. orientation_eaf (15.8f / 15.8f2 exposure), 15.8f3's
  identity checks and the 15.8a4 identities read it, and their manifests must keep rebuilding byte for byte.
- The filtered-input measurement therefore goes to w3f_fit_eligibility_eafqc.tsv (same columns); 15.8g's DRAFT counts
  row reads it.
- No production job reads either table.

**Interfaces (read; extend only as stated).**
```python
# paths.py today
def catalog_source_sumstats_path(trait, anc)        # catalog inputs; unchanged
def oriented_sumstats_path(trait, anc)              # data/r4/sumstats/{t}.{a}.r4_oriented.tsv.bgz; unchanged
def sumstats_path(trait, anc, arm)                  # r4 route -> oriented_sumstats_path; else data/processed/...
# paths.py after (C1-C4)
EAFQC_ARM_REFERENCE = None | {arm: ref}             # literal; None for input-level; == eaf_qc_candidates.ARM_REFERENCE for arm scope
def eafqc_sumstats_path(trait, anc, ref=None)       # .../{t}.{a}.r4_eafqc.tsv.bgz | .../{t}.{a}.r4_eafqc_{ref}.tsv.bgz
def pre_qc_sumstats_path(trait, anc, arm)           # exactly today's sumstats_path body (diagnostics and the oriented-input records)
def sumstats_path(trait, anc, arm)                  # r4 route -> eafqc_sumstats_path(trait, anc, EAFQC_ARM_REFERENCE[arm] if arm scope else None); else unchanged
# sumstats_orient.py (reuse, do not edit): HEADER, CATALOG_SOURCES, windows, catalog_keys_by_region, row_class,
#   is_palindromic, check_out_path (wrapped in eaf_qc_apply), _sha256
# eaf_qc_candidates.py (15.8f3; import, do not re-implement): c1_remove, c2_remove, c3_remove, c4_eafs, c4_remove,
#   the palindrome rule (palindrome_ambiguous, PALINDROME_MAF_MIN), ref_eaf, plink_freq_table, vcf_pop_af_window,
#   neale_freq_table, input_rows, ARM_REFERENCE, CANDIDATES, SCOPES
# measure_fit_eligibility.py (reuse): plan / run / summarise CLI, measurement_argv, audit_argv, run_list, fit_keys,
#   pinned_inputs, ELIG_COLS, CAP
```
New module (paths repo-relative; tools and reference roots are arguments; no /rs1, /share or /gpfs_common literal):
```python
RULE_FILE = "config/ta_r4/eaf_qc_rule.yaml"
RULE_LABELS = {<the seven candidate labels of <question>>: {"candidate", "scope", "tol_name", "palindromes"}}  # palindromes: "rule" (C1/C2) | "keep" (C3/C4)
RULE_COLUMN = {("C1","ancestry"): "C1_anc", ("C1","arm"): "C1_arm_{ref}", ("C2","ancestry"): "C2_anc", ("C2","arm"): "C2_arm_{ref}", ("C3","-"): "C3", ("C4","-"): "C4"}
def load_rule(repo=".") -> dict                       # validates against RULE_LABELS and the orientation_eaf constants (identity)
def row_flags(repo, rule, trait, anc, ref, tools) -> dict   # {(region_safe, line_no): (removed: bool | None, class, in_catalog)} via eaf_qc_candidates
def apply(src, out_tsv, flags) -> dict                # deletes exactly the flagged lines; counts per region x class
def verify_removal(src, out, expected_removed) -> dict  # independent re-read; no import of row_flags / apply
def qc_outputs(rule) -> list[tuple[str, str, str | None, str]]   # (trait, anc, ref, out path), 8 or 16
def applied_manifest(reports) -> str                  # manifests/eaf_qc_applied.tsv text
def main(argv=None) -> int                            # apply / verify / pin subcommands; rc 2 on refusal
```
eaf_qc_applied.tsv columns (line 1, tab, no comment line): trait ancestry reference region_safe class n_rows
n_in_catalog n_evaluated n_removed n_removed_palindromic_complement n_removed_palindromic_maf n_kept
n_removed_catalog_absent n_no_reference src_path src_sha256 out_path out_sha256. Reference is `-` for input-level.
Class is exact / both / absent × SNV / indel / palindromic_SNV, as 15.8f3's _row_class3. Each output has a `total` row.

**Forbidden:**
- Reading: any fit, PIP, fit-object, coloc or result content; any pilot information.
- Running: any pre-lock pilot re-run; any download.
- Editing: sumstats_orient.py, run_susie_rss.R or any R script, a rule file, Snakefile*, a freeze-pinned file, a
  catalog, a panel, an oriented copy, an existing pin row, w3f_fit_eligibility.tsv, any 15.8f / f2 / f3 manifest, the
  DRAFT (except the restored dry run), the 15.8f3 PLAN or the 15.8g PLAN.
- Removing any HANDOFF string.
- Any choice of rule, tolerance, scope or palindrome handling by the executor.
</context>

<disclosure>
Script and outputs:
- `$Q8/disc_text_15_8f4.py` writes passage 1 to `$Q8/disc_sentence_15_8f4.txt`, and passage 4 to
  `$Q8/disc_kriging_15_8f4.txt` as `old<TAB>new`.
- For C1–C4 it also writes passages 2 and 3 to `$Q8/disc_clause_15_8f4.txt` and `$Q8/disc_counts_15_8f4.txt`, each
  `old<TAB>new`.
- It writes every passage's sha256 to `$Q8/disc_15_8f4.sha256`, and the question line to `$Q8/disc_question_15_8f4.txt`.

Inputs: the 15.8f2 per-row and cross-tab manifests, the three 15.8f3 candidate manifests, eaf_qc_applied.tsv,
w3f_fit_eligibility_eafqc.tsv, eaf_qc_ld_bounds.tsv and sumstats_r4_sha256.tsv. Each sha256 must equal HEAD's blob,
else STOP.

Filling rules:
- The script fills every `<…>` placeholder; each n is printed with its denominator.
- Thousands separators as the DRAFT uses them; zeros printed.
- Forbidden words, asserted absent: because, error(s), mislabel(l)ed, wrong, mistake, cause(s/d), due, lead(s),
  Recommended, credible, plus every word test_amendment_text.py's framing scan bans (imported from that test's
  constant, not copied).

Passage 1, every branch. It opens with the finding:
`Allele-frequency check: of the <n_join> asthma EUR rows that share an oriented allele key with a type 2 diabetes EUR row, <n_c> have complementary effect-allele frequencies (the two sum to within 0.1 of 1 and differ by more than 0.2); at the <n_3> of them with at least three frequency sources (the other EUR inputs and 1000 Genomes Phase 3 EUR, 503 samples), the asthma value is the outlier at <n_ao> and the type 2 diabetes value at <n_to> (<n_ao1> and <n_to1> where 1000 Genomes agrees with the others), and each of the <n_ao> asthma values equals the GBMI release file.`

Then, for C1–C4:
`Before fitting, one rule is applied to the 8 summary-statistics inputs: <RULE>. In the 31 region windows it removes <r> of <R> rows (<per input: label r_i of R_i, in (c)'s input order>; <PAL>; <ABS>), changing <v> (fit, variant) pairs in <k> of <K> production fits; <ELIG>; variant catalogs and LD panels are unchanged. <SCOPE>`

Or, for C5:
`No allele-frequency filter is applied; these rows remain in the inputs.`

Then, every branch: `Frequency agreement does not show which allele BETA refers to; the check is a frequency check. The pre-lock pilot fits (Purpose) were run before this check and are not re-run.`

`<RULE>` by branch:
- C1 ancestry: `a row is removed where its EAF and the 1000 Genomes Phase 3 frequency of the same allele (EUR_AF, 503 samples, for EUR inputs; AFR_AF, 661 samples, for AFR inputs) are complementary`
- C2 ancestry: `a row is removed where its EAF and the 1000 Genomes Phase 3 frequency of the same allele (EUR_AF, 503 samples, for EUR inputs; AFR_AF, 661 samples, for AFR inputs) differ by more than 0.2`
- C1 / C2 arm: `a row is removed from an arm's input where its EAF and the frequency of the same allele in that arm's LD reference population are complementary | differ by more than 0.2: 1000 Genomes EUR, 489 samples, for the 1000 Genomes and identity EUR arms; the Neale lab UK Biobank round 2 frequencies (n_called <n_called>; ~361k white British per the Neale lab release description, cited, not measured) for the UK Biobank arms, whose panel is the 337k unrelated white-British sample (Weissbrod et al. 2020, cited, not measured); 1000 Genomes AFR, 661 or 504 samples, for the AFR arms; the arms therefore fit different variant inputs`. If 15.8f3 quoted a README in place of a cited label, its quoted wording replaces that label, as that plan's wording rule says.
- C3: `a row is removed where the GBMI release flags it is_diff_AF_gnomAD (asthma EUR and AFR; the other six inputs carry no such flag)`
- C4: `a row is removed where, with at least three frequency sources at the same allele key (the other inputs of the same ancestry and 1000 Genomes), its EAF is complementary to every other source and those agree, 1000 Genomes among them`

`<PAL>`:
- C1 / C2: `<r_pal> of them are A/T or C/G SNVs, removed where the reference frequency is complementary | differs by more than 0.2 (<a>) or has a minor-allele frequency of 0.4 or more (<b>; <c> both)`
- C3 / C4: `A/T and C/G SNVs are not filtered by this rule`

`<ABS>`:
- `<r_abs> of them outside the variant catalog` (Carter Q-158BATCH3 Q2; these reach only the all-variant A1 analysis)

`<SCOPE>` (C1–C4, appended to the correction sentence; orchestrator decision 2026-11-27, matching 15.8f3's Q-158QC line 1):
`The production fits, colocalizations and QTL_A3 / QTL_A2 read the filtered inputs; QTL_legacy and the earlier-pipeline (legacy) route read the unfiltered files, so E7 and every comparison of earlier-pipeline with current results include these removals as an additional source of difference.`

`<ELIG>`: `no fit's eligibility under the 16,000-variant cap or its LD-overlap bounds changes`, or `the eligibility of <b> fits changes (<arm trait ancestry region: before → after>; …)`, and for each min-LD crossing `<arm trait ancestry region> falls below the minimum LD <overlap | coverage | use> bound and is not fitted; its pair rows are method none`. Read from w3f_fit_eligibility_eafqc.tsv vs w3f_fit_eligibility.tsv and eaf_qc_ld_bounds.tsv.

Passage 2 (C1–C4), in (c):
- `old` = the paragraph's exact NEW_INPUTS text, and `Production jobs read, and verify by sha256 in every production job, copies of these files written in the variant catalog's allele orientation (below): <the 8 oriented sha256 as listed>.` Both are asserted unique.
- `new` = NEW_INPUTS with `the oriented copies` → `the oriented, frequency-filtered copies`, and `Production jobs read, and verify by sha256 in every production job, copies of these files written in the variant catalog's allele orientation (below) and then filtered by the allele-frequency rule (below): <input-level: label `sha`; … | arm scope: label: <reference> `sha`, <reference> `sha`; …>; the oriented copies before the filter: <the 8 oriented sha256 as now>.`

Passage 3 (C1–C4), in the `| Measured post-restriction counts` row:
- `old` = the clause `above 16,000: …; total <t>; pre-LD rows equal the orientation manifest in <m>/<83> measured fits.`
- `new` = the same clause from w3f_fit_eligibility_eafqc.tsv, ending `pre-LD rows equal the orientation manifest less the rows the allele-frequency rule removes in <m'>/<83> measured fits.`

Passage 4 (every branch; Carter Q-158BATCH2 Q4), in (e):
- `old` = the exact E5 sentence `E5: `estimate_s_rss` λ̂ (continuous; no cut-off) and kriging outlier counts (logLR > 2 and |z| > 2) per A3 and A3-UKB fit.` (asserted unique).
- `new` = that sentence followed by: `After the lock, the per-fit `kriging_rss` result is also reported for every production fit (variants with logLR > 2 and |z| > 2, by allele key, with their count over the fit's variants) as a diagnostic of allele and LD mismatch in the summary statistics; it is never used to remove variants or to change a fit.`
- Before writing it, the executor reads run_susie_rss.R's D3 block and estimands.py's kriging columns. It records in
  the LOG which production fits already produce the kriging result (D3 runs in every run_susie_rss.R fit) and which
  arms estimands.py reports it for.
- If reporting "for every production fit" needs an estimands.py change, that change is code under LOCKED_PATHS, needed
  before the lock. It goes to HANDOFF as OPEN `W3f158f4_kriging_all_fits_reporting` for Carter and is named in the
  question line. The text is still drafted as above; the code is not written here.

Insertion points (used by 15.8g):
- Passage 1 goes directly after the (c) sentence ending `so no catalog or panel changed.` (asserted unique).
- Passages 2–4 replace their `old` strings.

Expected 15.8g spec-update set (the dry run must reproduce it exactly):
- C1–C4: tests.ta_r4.test_sumstats_orient_draft::test_draft_inputs_list_the_oriented_sha256 and
  tests.ta_r4.test_sumstats_orient_draft::test_draft_eligibility_counts_match_the_manifest.
- C5: none.
- Passage 4 is expected to add none. If the dry run shows a test that pins the E5 sentence, that id is added to the
  set and named in the question line.

`$Q8/disc_question_15_8f4.txt` (one line):
`Question Q-158DISC (<YYYY-MM-DD>): wording of the DRAFT allele-frequency and kriging text (15.8f4), after your Q-158QC answer "<label>". Each passage is filled by script from the committed manifests listed at the end; values marked "cited, not measured" come from the literature or a release description, and every other number is measured here. (1) New sentences in (c), after the sentence ending "so no catalog or panel changed.": «<passage 1>» [C1–C4: (2) In (c), replaces «<old>» with «<new>». (3) In the measured-counts row, replaces «<old>» with «<new>».] (4) In (e), after the E5 sentence, adds «<passage 4 addition>»[ (reporting it for every production fit needs an estimands.py change before the lock, not made here)]. Rule parameter: config/ta_r4/eaf_qc_rule.yaml sha256 <…> (C1–C4). Insert as written? Manifests: <path sha256 <…>; …>`
</disclosure>

<new_tests>
tests/ta_r4/test_eaf_qc_apply.py, branches C1–C4 only: 6 junit ids, no parametrize. In C5 the file is not created
(0 ids).
1. `test_rule_parameter_equals_the_gated_replies` (quick):
   - eaf_qc_rule.yaml parses.
   - Its reply sha256 values equal `sha256sum` of the tracked Q-158QC, Q-158BATCH2 and Q-158BATCH3 files.
   - Its label equals line 2 of the Q-158QC reply after the prefix.
   - candidate / scope / tol_name / palindromes == RULE_LABELS[label].
   - Its tolerance value `==` the orientation_eaf constant named, and equals 0.1 (C1 / C4) or 0.2 (C2) (Q-158BATCH2 Q3).
   - Its four Q-158BATCH3 answers equal the reply lines.
   - RULE_LABELS keys == the 15.8f3 PLAN option list minus Hold / Other.
2. `test_apply_deletes_exactly_the_flagged_lines` (quick; synthetic 60-line bgzipped input with 3 windows):
   - Output == input minus the flagged lines; header, every other line and order byte-equal.
   - Lines outside the windows are untouched; off-catalog window lines are filtered by the same rule.
   - Under C1 / C2, a palindromic line is removed iff the palindrome rule flags it (complementary, or reference
     MAF 0.4–0.6, inclusive, against the scope's reference). Under C3 / C4 palindromic lines are kept.
   - No field is rewritten (no flip). apply twice == apply once.
   - Per region × class counts sum to n_rows.
3. `test_apply_refuses_bad_paths_headers_and_rules` (quick). Each of these → rc 2:
   - an output outside data/r4/sumstats/, onto an input or oriented path, or a .tbi;
   - an unexpected header;
   - a rule file whose label is not in RULE_LABELS, whose tolerance differs from the named constant, or whose reply
     sha256 differs from the tracked file.
4. `test_qc_inputs_equal_the_measured_removals` (r4_heavy):
   - Every filtered copy and .tbi equals its pin.
   - For each copy, verify_removal against its oriented input.
   - The removed multiset == the 15.8f3 removed-manifest rows with the rule column true (palindromic rows: that column
     is the palindrome rule under C1 / C2, and none are removed under C3 / C4), per (input, reference, region, class).
   - Plus the off-catalog removals (Q-158BATCH3 Q2), equal to 15.8f3's off-catalog measurement and to a recount by
     the test's own reader through the rule functions.
   - For every production fit key, catalog ∩ filtered input (read from the filtered copy and the catalog) equals the
     15.8f3 fit-keys manifest's after-value for the rule.
   - eaf_qc_applied.tsv rebuilds byte for byte; every oriented input still equals its pin.
5. `test_production_reads_the_filtered_copies_and_diagnostics_the_oriented` (quick):
   - For all 8 production arms × their inputs, paths.sumstats_path == eafqc_sumstats_path(...). Arm scope goes by
     EAFQC_ARM_REFERENCE, which == eaf_qc_candidates.ARM_REFERENCE.
   - Rendered fit / verify / coloc (all modes) / QTL_A3 / QTL_A2 / cross-purity argv name only filtered copies. Under
     arm scope, A1 and QTL argv name their fit arm's filtered copy (Q-158BATCH3 Q3). Each such path is pinned in
     sumstats_r4_sha256.tsv.
   - Repro arms, catalog_source_sumstats_path and oriented_sumstats_path are unchanged.
   - pre_qc_sumstats_path == the pre-15.8f4 sumstats_path for every arm (table of the 13 arms).
   - With paths.sumstats_path monkeypatched to raise, the path functions of orientation_eaf's and eaf_qc_candidates'
     manifest builders still return (the Task 2 step 6 probe, at the function level).
6. `test_filtered_eligibility_equals_the_reconstruction` (quick):
   - w3f_fit_eligibility_eafqc.tsv has the 815 keys and the 83 measured keys of w3f_fit_eligibility.tsv.
   - Bound rows differ only in sumstats_sha256, which == the filtered pin.
   - Measured rows satisfy the identities of must_haves truth 8 against w3f_fit_eligibility.tsv, eaf_qc_applied.tsv
     and the 15.8f3 fit-keys manifest.
   - The eligibility-change set == the 15.8f3 `eligible` crossings for the rule.
   - eaf_qc_ld_bounds.tsv has every changed key; `before` rc is 0 exactly where the 15.8f3 *_ok_before flags are all
     true; for rc 0 overlap == n_variants and coverage == n_variants / n_variants_pre_ld; every observed `after`
     crossing is a 15.8f3-listed one (listed-but-unobserved ones are flagged `listed_not_observed`); measured rows that cross a min-LD bound carry status `ld_bound_crossed` (eligible
     `false`) and are exactly those crossings.
Expected count: 6 (C1–C4), 0 (C5). 15.8g reads it from this SUMMARY's `## New test ids`.
</new_tests>

<tasks>

<task type="auto">
  <name>Task 1: gates incl. Q-158QC (orchestrator sha256) and Q-158BATCH3; branch; DECs; rule parameter; PLAN-INDEX row; untouched baseline</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158QC-reply-<date>.txt, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt, .planning/DECISIONS.md, config/ta_r4/eaf_qc_rule.yaml, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md</files>
  <read_first>
    - 15.8f3 SUMMARY (commits, gates, the three manifest sha256, F's runtime, the panel-key and reference-table records, the palindrome-rule columns, how fit_key_sets resolves the arm sumstats)
    - $Q8/gate_158.sh (the Q-158EAFC / Q-158UKAF blocks), $Q8/gate_158batch.sh, $Q8/gate_15_8f3.txt, $Q8/dec_15_8f3.py (pattern)
    - DECISIONS.md entries DEC-2026-11-27-ta-r4-eaf-complement-correction-planned, DEC-2026-11-27-ta-r4-ukb-af-neale-download, DEC-2026-11-27-ta-r4-q158batch, DEC-2026-11-27-ta-r4-q158batch2
  </read_first>
  <action>
    1. Gates.
       - Write the start record (<context>).
       - Re-run every gate of 15.8f3 exactly as `$Q8/gate_15_8f3.txt` records them, incl. gate_158batch.sh for
         Q-158BATCH and Q-158BATCH2 → `$Q8/gate_15_8f4.txt`.
       - Copy gate_158.sh to `$Q8/gate_158.pre_15_8f4.sh`. Add a Q-158QC block written as the Q-158EAFC block:
         `sed`-copied question after `Question Q-158QC (<date>): `, S = the orchestrator's sha256, L = the line-2
         label, F[] full name, GATE_NC_* hooks. `diff` vs the pre copy adds only that block.
       - Gate Q-158BATCH3 with gate_158batch.sh: its own block, S = d26fb824…042b, the four reply lines asserted as
         whole lines. `diff` vs a pre copy adds only that block.
       - `bash $Q8/gate_158.sh Q-158QC` and `bash $Q8/gate_158batch.sh`: rc 0. `tail -n 1` asserts.
       - Q-158QC line 1 vs `$Q8/eafqc_question_15_8f3.txt`, each with any `Question Q-158QC (YYYY-MM-DD): ` prefix
         stripped (<question>): equal, and the stripped texts' sha256 recorded. Its three `path sha256` pairs == `sha256sum` now and
         == `$Q8/eafqc_tables_15_8f3.sha256`.
       - Three NCs per QID exit 2 (`$Q8/gate_nc_15_8f4.txt`).
       - Any failure = STOP, nothing edited.
    2. Branch.
       - Parse line 2. Parse the option list from the committed 15.8f3 PLAN <question> (`Options, in this order`) and
         assert it equals this plan's table labels (else STOP and re-plan).
       - `Hold` → record `$Q8/branch_15_8f4.txt` = Hold and STOP. The orchestrator returns to Carter; no DEC, no
         commit.
       - Free text → STOP for re-plan.
       - Otherwise record the branch.
       - Record, from the 15.8f3 fit-keys manifest, any min-LD crossings for the chosen candidate × scope
         (`$Q8/minld_expected_15_8f4.txt`). They do not stop this plan (Q-158BATCH3 Q4); Task 3 measures them. A
         16,000-cap crossing is informational and does not stop.
    3. DECs: `$Q8/dec_15_8f4.py` (from dec_15_8f3.py; pre copy `$Q8/DECISIONS.pre_15_8f4.md`).
       - Append `## <date> — DEC-<date>-ta-r4-eaf-qc-rule-chosen: <label> is the allele-frequency QC rule for the 8 r4 sumstats inputs (Carter, Q-158QC); implemented in 15.8f4`.
         Bullets:
         - Decider: file, sha256, label, gate record, NCs.
         - Rule: candidate, scope, tolerance constant name and value, and palindrome handling (Q-158BATCH2 Q2), as the
           branch table maps them. The 15.8f3 counts for it are read from the conditions line
           `$Q8/eafqc_recommendation_15_8f3.txt` and quoted, not retyped.
         - Supersedes: the no-frequency-filter stance of Q-158PAL A / Q-158AEI, as
           DEC-2026-11-27-ta-r4-eaf-complement-correction-planned anticipated, for every branch except C5. For C5:
           `confirms no filter; disclosure only`.
         - Not authorized: no fit, no re-run of pre-lock pilot fits, no OSF, push or lock; DRAFT wording only after
           Q-158DISC.
       - Then append `## <date> — DEC-<date>-ta-r4-q158batch3: palindrome rule kept (reference MAF); off-catalog window rows filtered; A1 / QTL read the fit arm's filtered copy; min-LD crossings get a planned code fix (Carter, Q-158BATCH3)`,
         quoting the file.
       - Quote both replies with `cat` between ```text fences; extract them back and `cmp`. Check the prefix with
         `cmp -n` against the pre copy.
    4. Rule parameter (branches C1–C4 only; C5 writes no file).
       - `$Q8/rule_15_8f4.py` writes config/ta_r4/eaf_qc_rule.yaml with keys: qid, reply_file, reply_sha256, label,
         candidate, scope, tol_name, tol_value (repr of the imported constant), palindromes (rule | keep),
         catalog_absent_rows (apply), a1_qtl_input (fit_arm_filtered | not_applicable), min_ld_crossing_answer
         (plan_code_fix), batch2_reply_file, batch2_reply_sha256, batch3_reply_file, batch3_reply_sha256.
       - Every value is read from the gated files or orientation_eaf. Assert tol_value == 0.1 for C1 / C4 and 0.2 for
         C2.
       - Read the file back and assert each field.
    5. PLAN-INDEX.
       - The 15.8f4 row (written by 15.8f3 as `NOT YET PLANNED (after Q-158QC)`; old string asserted unique) →
         `PLANNED <date> (Carter Q-158QC "<label>"); gates Q-157J … Q-158BATCH2, Q-158BATCH3, Q-158QC; Q-158DISC STOP`.
       - The 15.8 paragraph gains `Amended <date> (Carter Q-158BATCH): one FULL, at 15.8g, reconciled per id against full_15_7j.xml and full_15_8f2.xml over the 15.8a–f4 SUMMARYs.`
    6. Untouched baseline: `sbatch -t 02:00:00 --mem=8G $Q8/untouched_15_8f4.py --before` writes the truth-7 baseline
       to `$Q8/untouched_before_15_8f4.json`. Any pin ≠ disk = STOP.
    7. Commit `docs(ta-r4-W3f): Carter Q-158QC (<label>) and Q-158BATCH3 replies + DECs; rule parameter; plan 15.8f4 (15.8f4)`,
       explicit paths: the Q-158QC and Q-158BATCH3 replies, DECISIONS.md, eaf_qc_rule.yaml (C1–C4), this PLAN, PLAN-INDEX.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q158/gate_157j.sh && bash data/r4/tmp/w3f/q158/gate_158.sh Q-158EAFC Q-158UKAF Q-158QC && bash data/r4/tmp/w3f/q158/gate_158batch.sh && test "$(sha256sum < .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt | cut -d' ' -f1)" = d26fb8245e6fc8f9fbc30266c8a1d1ccde528f77dbc9830053011db0772b042b && git ls-files --error-unmatch .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158QC-reply-*.txt .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt && grep -qF 'ta-r4-eaf-qc-rule-chosen' .planning/DECISIONS.md && test -s data/r4/tmp/w3f/q158/untouched_before_15_8f4.json && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md src</automated>
  </verify>
  <done>All gates pass with NCs failing; the branch is fixed by Carter's label; both replies and DECs are committed; for C1–C4 the rule parameter is committed and equals the replies; the untouched baseline is recorded; no src or DRAFT change. Hold or Other stopped the plan here; a listed min-LD crossing is recorded, not a stop.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 2 (C1–C4; C5 skips to Task 3): producer module and tests; filtered copies written, verified, identical to the 15.8f3 removals, pinned; path switch; diagnostics repointed</name>
  <files>src/python/ta_r4/eaf_qc_apply.py, src/python/ta_r4/paths.py, src/python/ta_r4/orientation_eaf.py, src/python/ta_r4/eaf_qc_candidates.py, tests/ta_r4/test_eaf_qc_apply.py, tests/ta_r4/test_sumstats_orient_consumers.py, tests/ta_r4/test_sumstats_orient_draft.py, tests/ta_r4/test_eaf_qc_candidates.py, config/ta_r4/data_sources.yaml, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_sha256.tsv, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_applied.tsv</files>
  <read_first>
    - src/python/ta_r4/eaf_qc_candidates.py (all; how input_rows reads lines, the palindrome rule, the reference tables, how fit_key_sets resolves sumstats)
    - src/python/ta_r4/sumstats_orient.py harmonize / verify_unflip / check_out_path / cmd_pin (the pattern to follow)
    - src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R a1_allvars() (which rows A1 allvars reads)
    - 15.8a3 SUMMARY (the switch, its 64 path changes, its declared spec updates)
  </read_first>
  <behavior>
    - tests 1–6 are RED before the module / switch / files exist (ImportError or assertion), GREEN after
    - apply on the synthetic input deletes exactly the flagged lines and nothing else; twice == once
    - after the switch every production argv names a filtered copy; A, B, D, E, F, G still rebuild byte for byte
  </behavior>
  <action>
    1. RED: write tests 1–6 per <new_tests>; run them under sbatch (cascadelake, junit) → `$Q8/red_15_8f4.txt`.
    2. Impact baseline.
       - `git grep -l -e sumstats_path -e oriented_sumstats_path -e r4_oriented -- tests` → `$Q8/impact_files_15_8f4.txt`.
       - Run those files, plus tests/ta_r4/test_eaf_qc_candidates.py, test_asthma_eur_eaf_disclosure.py and
         test_asthma_eur_eaf_complement.py, under sbatch (junit `$Q8/impact_before_15_8f4.xml`).
       - All must pass or skip as in full_15_8f2.xml and the 15.8f3 targeted run, else STOP.
       - Run PINS once (`$Q8/pins_before_15_8f4.txt`).
       - Consumer census: `$Q8/consumer_census_15_8f4.py` lists every src / workflow site that opens a production r4
         sumstats file, from rendered commands and `git grep` of `.r4_oriented.` and `sumstats`. Any site not resolving
         through paths.sumstats_path = STOP for Carter (<context>).
    3. Module src/python/ta_r4/eaf_qc_apply.py per <context>:
       - Rule functions, the palindrome rule and the reference readers are imported from eaf_qc_candidates, never
         re-implemented.
       - Reference tables are opened only after their sha256 equals eaf_qc_derived_sha256.tsv.
       - Palindrome and catalog-absent handling follow the rule file.
       - check_out_path is wrapped so that only `data/r4/sumstats/*.r4_eafqc*.tsv.bgz` is writable.
       - Hygiene as 15.8f: no tests import; no /rs1, /share or /gpfs_common literal; import from an empty cwd writes
         nothing.
    4. Produce (sbatch, `--mem=32G`, `-t` = 2 × 15.8a2's measured harmonize time, recorded).
       - For each of qc_outputs(rule): `python -m ta_r4.eaf_qc_apply apply` (bgzip + `tabix -s 1 -b 2 -e 2 -S 1` as
         15.8a2), then `verify`. Each report JSON goes to `$Q8/eafqc_apply_15_8f4/`.
       - Identities, each a STOP, to `$Q8/eafqc_identities_15_8f4.txt`:
         - verify_removal is clean for every output;
         - the removed multiset == the 15.8f3 removed-manifest rows with the rule column true, per (input, reference,
           region, class), with both set differences printed and empty. Palindromic rows are split into complement /
           MAF-ambiguous / both and equal the 15.8f3 `removed_palindromic` block. None are removed under C3 / C4;
         - off-catalog removals (Q-158BATCH3 Q2) == 15.8f3's off-catalog measurement and ==
           `$Q8/eafqc_absent_recount_15_8f4.py` (its own reader, the rule functions), key by key;
         - catalogs are not rebuilt: for every one of the 815 fit keys, catalog ∩ filtered input (from the filtered
           copy and the pinned catalog) == the 15.8f3 fit-keys after-value for the rule, key by key
           (`$Q8/subset_identity_15_8f4.txt`);
         - an output with 0 removed lines decompresses byte-equal to its oriented input.
       - Write manifests/eaf_qc_applied.tsv. Its per-output totals must equal an independent `zcat | wc -l`
         difference.
    5. Pins.
       - An eaf_qc_apply `pin` subcommand appends (path, sha256, bytes, `output`) for every output and .tbi to
         sumstats_r4_sha256.tsv. It refuses an existing path; the old bytes must be a prefix of the new (`cmp -n`).
       - data_sources.yaml: each of the 8 sumstats_<trait>_<anc> entries gains
         `r4_eafqc: {path, sha256, from: <oriented path>, rule: config/ta_r4/eaf_qc_rule.yaml}` (arm scope:
         `r4_eafqc_<ref>` per reference). One script, old strings asserted unique.
       - `git diff --numstat -- config` == data_sources.yaml plus eaf_qc_rule.yaml only, with 0 deletions in
         data_sources.yaml. test_storage_on_rs1.py green.
    6. Diagnostics repoint, proved by probe.
       - With paths.sumstats_path monkeypatched to raise, call orientation_eaf's exposure builder and eaf_qc_candidates'
         fit_key_sets / candidate_manifests path resolution on one key each → `$Q8/probe_15_8f4.txt`.
       - Repoint each call that raises to paths.pre_qc_sumstats_path: one call site each, nothing else in those modules
         changes. Record `git diff --numstat` per file.
       - Re-run the probe: none raises.
    7. Switch paths.py per <interfaces> (EAFQC_ARM_REFERENCE literal; pre_qc_sumstats_path = today's body verbatim).
       commands.py and run_qtl_group_r4.py are untouched (Q-158BATCH3 Q3: A1 and QTL read their fit arm's filtered
       copy).
    8. Impact after.
       - Re-run the step 2 set → `$Q8/impact_after_15_8f4.xml`; run PINS again: equal to before.
       - Every id failing now must be one of:
         (a) a test whose assertion is `production reads the .r4_oriented. copies`. Expected:
             test_sumstats_orient_consumers::test_production_arms_read_only_oriented_sumstats, and
             test_sumstats_orient_draft::test_eligibility_manifest_records_the_oriented_sumstats (it compares the
             oriented-input table through paths.sumstats_path). Edit only the expected-path expression: filtered
             copies for production, pre_qc_sumstats_path for the oriented-input table.
         (b) test_eaf_qc_candidates G's grep clause → allow exactly {eaf_qc_candidates.py, eaf_qc_apply.py}.
         (c) test_measure_fit_eligibility::test_argv_reads_the_corrected_asthma_lift line 50 (the measurement argv's
             `--sumstats` literal) and test_measure_fit_eligibility::test_pinned_inputs_come_from_the_committed_manifests
             lines 140-141 (sumstats_path literal and its sha256 prefix) → the filtered copy's path and pinned sha256
             prefix. Line 52's `rep["out"]` is the 15.8a2 harmonize report's output (data/r4/tmp/w3f/q158/a2/report_asthma.EUR.json)
             and stays as is.
         Anything else = STOP. test_verify_inputs.py is expected to stay green with no edit; it passes only because
         steps 4–5 wrote the copies and appended their pins before the switch in step 7 (keep that order).
       - Record each as a declared spec update with its one-line reason.
       - A, B, D, E, F, G rebuild byte-identical (F's run time ≤ 2× its 15.8f3 green time).
    9. GREEN and NCs.
       - Tests 1–5 GREEN in one dedicated sbatch run (cascadelake; junit `$Q8/green_15_8f4_<jobid>.xml`, the only
         match). Test 6 runs after Task 3 step 1.
       - NCs go to `$Q8/nc_15_8f4.txt`. Each mutation is in place, restored by copy from `$Q8/nc_bak/`, sha256 equal
         after; PYTHONDONTWRITEBYTECODE=1.
         (i) eaf_qc_rule.yaml tol_value 0.1 → 0.15 → test 1 fails;
         (ii) label → `C4` while candidate stays → 1 fails;
         (iii) apply skips off-catalog window lines → 2 fails;
         (iv) apply rewrites one kept line's EAF → 2 fails;
         (v) the C1 / C2 palindrome branch drops the MAF clause → 2 fails [corrected 2026-11-28, DEC-2026-11-28-ta-r4-eafqc-nc-table-corrected: 2 never calls
              c1_remove_palindromic; enforcer = test_eaf_qc_candidates hygiene test];
         (vi) the check_out_path wrapper accepts `.r4_oriented.` → 3 fails;
         (vii) one filtered-copy sha256 character in sumstats_r4_sha256.tsv → 4 fails;
         (viii) one n_removed in eaf_qc_applied.tsv → 4 fails;
         (ix) one 15.8f3 removed-manifest rule flag `true` → `false` in a scratch copy given by path to the identity
              function → it names that key and nothing else;
         (x) sumstats_path reverted to oriented for one arm → 5 fails;
         (xi) one diagnostic repoint reverted → 5 fails, and the matching rebuild test (A or F) fails [corrected 2026-11-28, same DEC: A cannot reach
              exposure_data(); enforcer = 5 only];
         (xii), (xiii) for test 6 run after Task 3 (listed there).
       - A test that does not fail on its NC = STOP.
    10. Commit `feat(ta-r4-W3f): allele-frequency QC rule <label> applied to the 8 r4 sumstats inputs (filtered copies,
        pinned; production switched; diagnostics on the oriented inputs) (15.8f4)`, explicit paths: the module,
        paths.py, the repointed modules if any, the four test files,
        data_sources.yaml, the two manifests.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import glob,xml.etree.ElementTree as E;f=glob.glob('data/r4/tmp/w3f/q158/green_15_8f4_*.xml');assert len(f)==1,f;c=[t for t in E.parse(f[0]).iter('testcase') if t.get('classname','').endswith('test_eaf_qc_apply')];assert len(c)>=5 and not [x for t in c for x in t if x.tag in ('failure','error','skipped')],c" && cd src/python && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "from ta_r4 import paths,arms;p=[paths.sumstats_path('asthma',arms.arm_ancestries(m)[0],m) for m in arms.production_arms()];assert all('.r4_eafqc' in x for x in p),p;assert all(paths.sumstats_path('asthma',a,m).startswith('data/processed/') for m in arms.ARMS if arms.ARMS[m]['route']!='r4' for a in arms.arm_ancestries(m))" && cd ../.. && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -m pytest tests/ta_r4/test_eaf_qc_apply.py tests/ta_r4/test_sumstats_orient_consumers.py tests/ta_r4/test_storage_on_rs1.py -q -p no:cacheprovider -m "not r4_heavy" -k "not filtered_eligibility" && git diff --quiet $(cat data/r4/tmp/w3f/q158/start_15_8f4.txt) HEAD -- src/python/ta_r4/sumstats_orient.py src/legacy src/snakemake 'Snakefile*' .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>Filtered copies are written, verified line by line, identical to the 15.8f3 removals (palindrome rule incl.), pinned and registered. Production reads them through the one switch, and no frozen script was edited. The diagnostics still rebuild byte for byte. Tests 1–5 are green in their own sbatch run, with NCs (i)–(xi) failing. Every declared spec update is listed with its reason.</done>
</task>

<task type="auto">
  <name>Task 3: eligibility + min-LD re-measured (C1–C4); untouched proof; disclosure passages by script + DRAFT dry run; QUICK + PINS; records; commit (no push)</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/w3f_fit_eligibility_eafqc.tsv, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_ld_bounds.tsv, .planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-implement-SUMMARY.md (scratch: $Q8/elig_15_8f4/, $Q8/ldb_15_8f4/, $Q8/disc_*_15_8f4.*)</files>
  <action>
    1. Eligibility and min-LD, C1–C4.
       - Eligibility: `measure_fit_eligibility plan --out-dir $Q8/elig_15_8f4 --rscript $RSCRIPT`; the array runs
         under sbatch (`-t` = 2 × 15.8a4's per-task time, `--mem` as 15.8a4); then `summarise --tsv` into
         manifests/w3f_fit_eligibility_eafqc.tsv.
       - Check the identities of must_haves truth 8 key by key → `$Q8/elig_identities_15_8f4.txt` (STOP on any
         mismatch). Cap crossings are reported, not a STOP.
       - Min-LD: `$Q8/ldb_15_8f4.py` takes every production fit key whose variant input changes (eaf_qc_applied.tsv ×
         the 15.8f3 fit_key_sets, read) ∪ the 83. For each it builds the measurement_argv twice: `--sumstats` =
         pre_qc_sumstats_path and = the filtered copy; outputs under `$Q8/ldb_15_8f4/{before,after}/`; audit_argv
         clean. Write the key count to `$Q8/ldb_keys_15_8f4.txt` before submitting. Run as an sbatch array with
         `-t` = 2 × 15.8a4's longest measured per-key time and `--mem` sized from the largest panel in the list (the
         UKB panels; panel bytes from the panel manifest, read), both recorded.
       - Per key, write rc, status first line, ld_status (`accepted` | `LD_DECLARED_REJECTED`), reason, overlap and
         coverage (rc 0: from the early-exit JSON, overlap = n_variants, coverage = n_variants / n_variants_pre_ld;
         rc ≠ 0: parsed from the `LD_DECLARED_REJECTED` stderr line; any other failure = STOP) to
         manifests/eaf_qc_ld_bounds.tsv. Columns: arm trait ancestry region_safe side rc status ld_status reason overlap
         coverage n_variants_pre_ld n_variants expected_crossing observed_crossing.
       - Before runs: rc 0 exactly where the 15.8f3 *_ok_before flags of the key are all true; keys whose flags say a
         bound already fails are recorded, not a STOP; a disagreement with the flags = STOP. After runs: an observed
         crossing not in `$Q8/minld_expected_15_8f4.txt` (the 15.8f3 listed min-LD crossings for the rule) = STOP; a
         listed crossing not observed is recorded (`listed_not_observed`, LOG), not a STOP. A measured (83) key that crosses has a non-zero cap-0 rc, so
         summarise cannot write it: `$Q8/elig_merge_15_8f4.py` writes that row with status `ld_bound_crossed`,
         eligible `false`, from eaf_qc_ld_bounds.tsv, and the LOG lists it.
       - If any crossing exists: PLAN-INDEX gains a row `ta-r4-W3f-minld-method-none-PLAN.md | run_susie_rss.R records
         method none on a min-LD crossing (frozen-script change, own plan; Carter Q-158BATCH3 Q4) | NOT YET PLANNED;
         15.8g and W4a must depend on it`, and HANDOFF gains OPEN `W3f158f4_minld_method_none_followon` (the crossing
         fits, the bound each crosses, and that 15.8g / W4a depends_on must add the plan). This plan does not edit
         15.8g, W4a or any frozen script.
       - Run test 6, then NCs (xii) one n_variants in w3f_fit_eligibility_eafqc.tsv → 6 fails; (xiii) one after rc in
         eaf_qc_ld_bounds.tsv → 6 fails.
       - C5: skip all of the above and assert `git diff --quiet <start> HEAD -- src config tests data/r4/sumstats .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests`.
    2. Untouched proof: `sbatch $Q8/untouched_15_8f4.py --after` (same job shape).
       - Equal to the before record in every entry; the results-tree listing is equal.
       - `git diff --name-only <start> HEAD` ⊆ files_modified → `$Q8/untouched_15_8f4.txt`.
       - Any difference = STOP.
    3. Disclosure per <disclosure>.
       - `$Q8/disc_text_15_8f4.py` checks the manifest sha256 against HEAD's blobs and reads every number. It asserts:
         forbidden words absent; every numerator ≤ its denominator; the C1–C4 removal total == the eaf_qc_applied.tsv
         totals; the finding's numbers == the 15.8f2 manifests by the 15.8f2 definitions, re-derived, not copied from
         its findings line.
       - First record the kriging facts in the LOG (passage 4).
       - Dry run: `$Q8/disc_dryrun_15_8f4.py` copies the DRAFT to `$Q8/nc_bak/` and inserts all passages in place
         (anchors asserted unique). Under sbatch it runs test_amendment_text.py, test_prelock_pilot_fits.py,
         test_sumstats_orient_draft.py and test_estimands.py. It restores the DRAFT by copy and asserts sha256 equal to
         the start.
       - The failing-id set must == the <disclosure> expected 15.8g spec-update set, else STOP. A framing or length
         failure is also STOP: the text is not presentable.
    4. QUICK + PINS under sbatch (cascadelake, `--mem=32G`): `pytest tests/ta_r4 -m 'not r4_heavy'` and
       `pytest tests/m3/test_source_freeze_pins.py`, 0 failed. For C1–C4, also run the heavy tests 4, A, D and F once
       (job id in the LOG), plus the targeted test files of Task 2 step 2. No FULL.
    5. Records.
       - HANDOFF (handoff_edit.py pattern):
         - `W3f158f3_Q158QC_pending` → `ANSWERED <date> (Carter Q-158QC "<label>", DEC-…-eaf-qc-rule-chosen); implemented 15.8f4 <commit> | C5: disclosure only`,
           old text kept under `W3f158f3_Q158QC_pending_PRE_15_8f4`;
         - `W3f158f4_disclosure` (if 15.8f3 added it) → `DRAFTED <date>; awaiting Q-158DISC`, old text under `_PRE_15_8f4`;
         - add `W3f158f4_Q158DISC_pending`: passage sha256, rule file sha256, removal totals, eligibility changes and
           the expected 15.8g spec-update set;
         - add `W3f158f4_kriging_all_fits_reporting` only if passage 4's check found an estimands.py change is needed
           (OPEN for Carter; accepted by the orchestrator 2026-11-27);
         - add `W3f158f4_minld_method_none_followon` only if a min-LD crossing exists (Task 3 step 1);
         - `resume_on_reconnect` = await Carter Q-158DISC (the orchestrator writes the reply and states its sha256),
           then 15.8g;
         - `suite_baselines_ta_r4_latest` is unchanged (no FULL);
         - key count after == before + added; every pre-existing string value is still present.
       - PLAN-INDEX: the 15.8f4 row → `COMPLETE (ends at the Q-158DISC STOP)` with commits, removal totals per input
         (each with its denominator; palindromic split), eligibility and min-LD results, test ids, and QUICK / PINS
         counts.
       - STATE ★ RESUME HERE — LATEST ★: NEXT = Carter Q-158DISC; 15.8g after; NOT PUSHED. Mark the prior block
         SUPERSEDED.
       - LOG entry: gates, branch, DECs, rule file, module, consumer census, outputs and identities, pins, the switch
         and rendered-argv counts, probe and repoints, impact before / after and each declared spec update with its
         reason, eligibility and min-LD identities (stating that no production job reads either eligibility manifest;
         they are records), untouched proof, kriging facts, disclosure passages with sha256,
         dry-run result, NC table, QUICK / PINS, `pre-lock pilot fits not re-run (orchestrator 2026-11-27)`, and any min-LD crossing with its follow-on entries.
       - SUMMARY sections:
         - `## New test ids`: 6 ids in junit form, or `none` for C5;
         - `## Declared spec updates`: the Task 2 step 8 list, or `none`;
         - `## Expected 15.8g spec updates`: the dry-run set.
    6. Run `git fsck --connectivity-only` before and after. Commit `docs(ta-r4-W3f): 15.8f4 — EAF QC rule <label> implemented,
       eligibility re-measured, disclosure drafted, records; stops at Q-158DISC (no push)` (C5: `… C5 confirmed, disclosure
       drafted …`), explicit paths. No push.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -s data/r4/tmp/w3f/q158/disc_sentence_15_8f4.txt && test -s data/r4/tmp/w3f/q158/disc_kriging_15_8f4.txt && test -s data/r4/tmp/w3f/q158/disc_question_15_8f4.txt && ! grep -qiwE 'because|wrong|mistake|recommended|pilot|credible' data/r4/tmp/w3f/q158/disc_sentence_15_8f4.txt && git diff --quiet $(cat data/r4/tmp/w3f/q158/start_15_8f4.txt) HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/w3f_fit_eligibility.tsv && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import json,yaml;h=json.load(open('.planning/HANDOFF.json'));b=h['w4a_checkpoint']['production_blockers'];assert 'W3f158f4_Q158DISC_pending' in b and 'W3f158f3_Q158QC_pending_PRE_15_8f4' in b;d=yaml.safe_load(open('config/ta_r4/decision_rules.yaml'));assert d['locked'] is False;assert 'n_regions_min: 7' in open('config/ta_r4/decision_rules.yaml').read()" && grep -q '^## New test ids' .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-implement-SUMMARY.md && grep -q '^## Expected 15.8g spec updates' .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-implement-SUMMARY.md && test -z "$(git status --porcelain -- .planning/HANDOFF.json .planning/STATE.md)"</automated>
  </verify>
  <done>Eligibility and min-LD are measured on the filtered inputs with every identity holding (or, for C5, nothing changed). Everything untouched is proved byte-identical. The disclosure passages (finding, correction, input list, counts row, kriging clause) are written from the manifests, and the dry run shows they pass the DRAFT's framing tests with exactly the expected 15.8g spec updates. QUICK and PINS are green; records are committed; nothing is pushed.</done>
</task>

<task type="checkpoint:human-action" gate="blocking">
  <name>Task 4: STOP — Q-158DISC, Carter approves the disclosure wording (or Hold / Reword / Other)</name>
  <files>(none written by the executor; the orchestrator writes W3f-carter-15-8-Q-158DISC-reply-<date>.txt)</files>
  <what-built>The chosen rule implemented and pinned (or C5 confirmed), eligibility and min-LD bounds re-measured, the disclosure and kriging passages drafted from the measured numbers, records committed.</what-built>
  <action>
    1. Return the checkpoint with Q-158DISC.
       - Line 1 = `$Q8/disc_question_15_8f4.txt` verbatim; the orchestrator shows Carter line 1 itself.
       - Beside it, for the orchestrator to show: the removal counts per input × class from eaf_qc_applied.tsv
         (palindromic split); the eligibility and min-LD changes, or none (informational); the declared spec updates
         of this plan and the expected 15.8g spec updates; which numbers are measured and which cited; any
         `W3f158f4_kriging_all_fits_reporting` item.
       - Options in the <question> order, `Hold — do not insert` first, none labelled Recommended.
    2. This stops even under --auto / yolo / --chain. The executor selects nothing, writes no reply file and edits
       nothing.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -z "$(ls .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158DISC-reply-*.txt 2>/dev/null)" && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>The question is presented; no reply file was written by the executor; 15.8f4 is complete.</done>
  <resume-signal>Orchestrator: Carter's reply is written as W3f-carter-15-8-Q-158DISC-reply-<date>.txt and its sha256 stated. `Approve as written` → run 15.8g. `Hold — do not insert` → nothing follows until Carter re-decides. `Reword` / `Other` → a new wording round (re-run Task 3 step 3 with his text as the template, then Task 4), never an executor edit.</resume-signal>
</task>

</tasks>

<threat_model>
## Trust Boundaries
| Boundary | Description |
|----------|-------------|
| Carter's reply → production inputs | a label selects which rows every production job reads; the label, not the executor, fixes candidate, scope, tolerance and palindrome handling |
| filtered copies → every production job | the copies are new inputs; each job verifies their sha256 in-job |
| diagnostics ↔ production paths | a shared path function silently moves the 15.8f / f2 / f3 measurements unless repointed and rebuilt |
| internal records → public text | the DRAFT passages carry numbers and literature values to OSF |

## STRIDE Threat Register
| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-r4-158f4-01 | Spoofing | Q-158QC / Q-158BATCH3 replies | mitigate | sha256 stated by the orchestrator and pinned in the gate scripts; label list cross-checked against the 15.8f3 PLAN; the executor never writes replies |
| T-r4-158f4-02 | Tampering | filtered copies | mitigate | independent verify_removal; removal set == the 15.8f3 manifest key by key (palindrome split incl.); pins appended (prefix cmp); test 4; NCs (vii)–(ix) |
| T-r4-158f4-03 | Tampering | a consumer missing the filter | mitigate | consumer census (STOP if any site bypasses paths.sumstats_path); single switch; rendered argv of every production command checked (test 5); NC (x) |
| T-r4-158f4-04 | Tampering | diagnostics drifting to the filtered inputs | mitigate | probe with sumstats_path raising; repoint to pre_qc_sumstats_path; A, B, D, E, F, G byte rebuilds; NC (xi) |
| T-r4-158f4-05 | Tampering | catalogs, panels, pins, results, frozen scripts | mitigate | untouched_15_8f4.py before / after (sha256 vs pins; results listing by name, size and mtime only); PINS before and after; git diff on src/legacy, src/snakemake, Snakefile* |
| T-r4-158f4-06 | Tampering | eligibility drift | mitigate | measured (cap 0), not reconstructed; identities vs the oriented table and the 15.8f3 reconstruction; min-LD measured before and after |
| T-r4-158f4-07 | Elevation | auto-mode answering Q-158DISC | mitigate | first option `Hold — do not insert`; the executor never writes the reply |
| T-r4-158f4-08 | Information disclosure | pre-lock results | mitigate | no fit, PIP, coloc or result content and no pilot information read; no pilot re-run; the cap-0 runs exit before fitting, as in 15.5 / 15.8a4; kriging_rss only pre-registered post-lock |
| T-r4-158f4-09 | Repudiation | supersession of Q-158PAL A / Q-158AEI | mitigate | append-only DEC naming both; cmp-equal quotes |
| T-r4-158f4-10 | Information disclosure | push / OSF | accept | none in 15.8 |
</threat_model>

<verification>
- Gates incl. Q-158BATCH2, Q-158BATCH3 and Q-158QC pass with NCs, and the branch follows Carter's label.
- C1–C4: the filtered copies equal the 15.8f3 removals (palindrome rule incl.), are pinned, and every production job
  reads them through one switch with no frozen-script edit; the diagnostics are unchanged; eligibility and min-LD are
  measured with every identity holding.
- C5: nothing changed.
- The untouched proof is clean.
- The disclosure and kriging passages come from the manifests, and the dry run behaves as expected.
- QUICK and PINS are green.
- Q-158DISC is presented with `Hold — do not insert` first.
- decision_rules.yaml locked false; n_regions_min 7; nothing pushed.
</verification>

<success_criteria>
- Every production job reads inputs filtered by the rule Carter chose (for C5, the unchanged oriented inputs).
- Catalogs, panels and every other artifact are byte-identical.
- Eligibility and min-LD bounds are re-measured.
- Carter can approve the disclosure and the kriging pre-registration in one step.
</success_criteria>

<output>
After completion, create `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-implement-SUMMARY.md`
</output>
