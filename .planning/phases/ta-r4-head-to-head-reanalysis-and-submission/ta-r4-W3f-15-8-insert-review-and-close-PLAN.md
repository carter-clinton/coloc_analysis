---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.8g
slug: W3f-15-8-insert-review-and-close
type: execute
wave: 15.8g
depends_on: ["ta-r4-W3f-15-8-review-suite-and-close", "ta-r4-W3f-asthma-eur-eaf-complement-check", "ta-r4-W3f-eaf-qc-rule-design", "ta-r4-W3f-eaf-qc-rule-implement"]
gap_closure: true
files_modified:
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158DISC-reply-<date>.txt   # written by the orchestrator; committed as received
  - .planning/DECISIONS.md                                                                                   # Q-158DISC DEC
  - .planning/amendments/osf-amendment-r4-DRAFT.md
  - tests/ta_r4/test_eaf_qc_disclosure.py                                                                    # NEW: test C (1 junit id)
  - tests/ta_r4/test_sumstats_orient_draft.py                                                                # declared spec updates (C1–C4 only; the set 15.8f4's dry run fixed)
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-AMENDMENT-REVIEW-as-received.md
  - .planning/HANDOFF.json
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md   # frontmatter depends_on only
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
  - .planning/STATE.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-SUMMARY.md
autonomous: true
requirements:
  - REQ-OSF-PREREG
  - REQ-SNAKEMAKE-CI

must_haves:
  truths:
    - "Runs only if the frontmatter depends_on equals the four-element list that 15.8f3 Task 1 step 3 writes (…, \"ta-r4-W3f-eaf-qc-rule-design\", \"ta-r4-W3f-eaf-qc-rule-implement\"), 15.8f4's SUMMARY exists, and its Task 4 ended at Q-158DISC; else STOP"
    - "Every gate of 15.8f4 passes again as `$Q8/gate_15_8f4.txt` records it: Q-157J … Q-158UKAF, Q-158BATCH, Q-158BATCH2, Q-158QC, Q-158F4D, the tracked-file checks, gate_158r2.sh, gate_158a2.sh"
    - "Q-158DISC is added to gate_158.sh by full file name with the sha256 stated in the 15.8g resume message (a missing value or a mismatch is STOP); line 2 == `Carter reply (verbatim, selected option): Approve as written`, and any other label or a free-text reply is STOP with nothing inserted (Hold, Reword and Other are a new approval round, never an executor edit); line 1 `cmp`-equal to `$Q8/disc_question_15_8f4.txt`; its manifest sha256 values equal `sha256sum` now; three NCs exit 2; the executor never writes the reply"
    - "Each approved passage is inserted byte for byte, and its sha256 is asserted before insertion (== `$Q8/disc_15_8f4.sha256` == the passage parsed from line 1 of the reply) and after (the DRAFT text, hard wraps joined, contains it exactly once): passage 1 after the (c) sentence ending `so no catalog or panel changed.`; for C1–C4, passages 2 and 3 replace their `old` strings; passage 4 after the (e) E5 sentence. Every anchor and `old` string is asserted unique. DEC-<date>-ta-r4-draft-eaf-qc-and-kriging-wording quotes the reply `cmp`-equal"
    - "Test C, tests/ta_r4/test_eaf_qc_disclosure.py::test_draft_eaf_qc_disclosure_matches_the_manifests, re-derives every number of passages 1–4 from the committed manifests (none typed) and requires each passage exactly once. It is RED before insertion and GREEN after; NCs (iv) one finding count changed in the DRAFT and (v) passage 4 removed each make it fail. For C1–C4 the declared spec updates are exactly 15.8f4's `## Expected 15.8g spec updates`: test_draft_inputs_list_the_oriented_sha256 now expects passage 2's text and the filtered sha256; test_draft_eligibility_counts_match_the_manifest reads w3f_fit_eligibility_eafqc.tsv and the orientation manifest less eaf_qc_applied.tsv's removals. Each edit is limited to its expected strings / table path. C5: none"
    - "DRAFT (m) lists the 15.8 code commits that exist, with short labels: collector drop audit (15.8a); r4 sumstats in the catalog's orientation (15.8a2); production on the oriented inputs, catalogs a fixed point (15.8a3); eligibility re-measured on the oriented inputs (15.8a4); OpenBLAS pin + guard (15.8b); exact-precision writers (15.8c); QTL_legacy NaN rule + E7 matched rounding (15.8c2); E7 filtered counts (15.8d); multi-key fatal (15.8e); asthma EUR EAF diagnostic (15.8f); asthma EUR EAF complement check (15.8f2); EAF QC candidates measured, Neale UKB and hs37d5 references pinned (15.8f3); allele-frequency rule applied to the inputs (15.8f4; C1–C4 only)"
    - "The Pre-Paste gains RESOLVED rows: R2 (15.8a2–a4 under Carter's Q-158R2 D, with the 15.8a audit as its measurement, not 15.8a alone), R3, R4, R5, R6, R7, Q-F3N, and the allele-frequency QC (Q-158EAFC → Q-158QC → Q-158DISC, 15.8f2–f4), each with commit and plan. The edits are made by one script, with old strings asserted unique; test_amendment_text.py is green with its negative control"
    - "Before the review, a text-vs-code table in the LOG maps each item to its code / manifest file:line at HEAD and to its DRAFT clause: R2–R7, Q-F3N, matched rounding, passages 1–4 (each number → the manifest column it is read from) and the 15.8e header flag (src/snakemake/scripts/ta_r4/cs_cross_purity.R:13, whose error list omits REFUSED_MULTI_KEY). A mismatch is fixed in the DRAFT only if the code is what a plan approved; a needed code fix (the :13 header included) is OPEN for Carter, not a STOP and not an edit here"
    - "A brief-blind Codex review runs exactly as 15.7j's did: the same W4a instruction and wrapper lines, codex-cli and model as recorded in disposition_15_7j.md, read-only sandbox, prompt = instruction + extract only, run from the repo root. Its output is banked byte for byte (sha256 and byte count) in ta-r4-W3f-15-8-AMENDMENT-REVIEW-as-received.md, with a disposition table whose row count equals the finding count. Each finding is verified at the reviewed HEAD with file:line. A finding on Carter's approved wording, or one that needs code, is OPEN for Carter (a HANDOFF entry, not a STOP)"
    - "The SINGLE 15.8 FULL (Carter Q-158BATCH Q1) runs under Slurm: cascadelake, --mem=128G, -t from measured runtimes. Reconciliation (a), per id against data/r4/tmp/w3f/q157/full_15_7j.xml over the thirteen SUMMARYs 15.8a, a2, a3, a4, b, c, c2, d, e, f, f2, f3, f4 (fourteen when the min-LD follow-on ta-r4-W3f-minld-method-none exists; <context>) plus this plan: removed == the declared renames (none expected); added == the union of their `New test ids` plus test C; every declared spec update is passed → passed, or, when its id is itself new within 15.8, checked as added and passed; nothing else changes; 0 failed; totals == base read from full_15_7j.xml + Σ N_new read from the SUMMARYs (expected 2,694 + 76 + 2 + N_f4 + N_minld + 1, N_minld = 0 without the follow-on, i.e. 2,779 = 2,726 P / 53 S / 0 F for C1–C4, or 2,773 = 2,720 P / 53 S / 0 F for C5). Reconciliation (b), against the last FULL, full_15_8f2.xml (2,770): removed 0; added == the 15.8f3, 15.8f4, (follow-on,) and 15.8g New ids, each passed; the 15.8f3 / f4 / g declared spec updates passed → passed; every other id identical"
    - "HANDOFF w4a_checkpoint.production_blockers: the seven keys W3f157_R2 … W3f157_R7 and W3f157_QF3N_premise must exist (any missing is STOP), and each becomes RESOLVED (plan, commit, Carter label) with its old text kept under <key>_PRE_2026_11_24. Every other ^W3f158 key becomes RESOLVED / CLOSED (or stays so if already) with old text under <key>_PRE_15_8g, except named OPEN items for Carter: W3f158f4_kriging_all_fits_reporting if present, and each review OPEN item added as W3f158g_*. Every pre-existing string value is still present; resume_on_reconnect is rewritten"
    - "ta-r4-W4a-amendment-draft-review-locks-PLAN.md frontmatter depends_on == [\"ta-r4-W3f-15-8-insert-review-and-close\"]; `git diff` of that file is that one line"
    - "No stop inside this plan except STOPs on a gate or identity mismatch; no src edit; no fit or pilot re-run; decision_rules.yaml locked: false; n_regions_min 7; no push, OSF, production fit or W4a-T3 lock"
  artifacts:
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-AMENDMENT-REVIEW-as-received.md"
      provides: "banked brief-blind review + dispositions"
    - path: "tests/ta_r4/test_eaf_qc_disclosure.py"
      provides: "test C"
  key_links:
    - from: "DRAFT (c) / (e) passages"
      to: "W3f-carter-15-8-Q-158DISC-reply-<date>.txt"
      via: "sha256 of each approved passage asserted at insertion"
      pattern: "Allele-frequency check: of the"
    - from: "HANDOFF w4a_checkpoint.production_blockers"
      to: "the 15.8 SUMMARYs and the new review"
      via: "RESOLVED / OPEN entries"
      pattern: "W3f158|RESOLVED 2026-1"
---
<hold_note>
2026-11-27: Carter answered Q-158AEIW "Hold — do not insert"
(DEC-2026-11-27-ta-r4-asthma-eur-eaf-sentence-held). This plan does not run as written. The 15.8f sentence
($Q8/aeiw_sentence_15_8f.txt) is withdrawn; a new (c) sentence must be filled from 15.8f2's manifests (and any
correction Carter orders at Q-158EAFC) and re-approved by Carter in its own question, after which this plan is
re-planned: its gate list adds Q-158AEIW and Q-158EAFC, its FULL base becomes full_15_8f2.xml and its SUMMARY
set adds 15.8f2.
2026-11-27: Carter answered Q-158EAFC "Treat as a data defect: plan a correction"
(DEC-2026-11-27-ta-r4-eaf-complement-correction-planned). 15.8f3 measures candidate QC rules and stops at Q-158QC;
15.8f4 (ta-r4-W3f-eaf-qc-rule-implement, planned after Q-158QC) implements the chosen rule before this plan. The
re-plan adds Q-158EAFC and Q-158QC to the gate list, runs the single 15.8 FULL (Q-158BATCH Q1) reconciled per id
against full_15_8f2.xml over every 15.8 SUMMARY, and uses the disclosure sentence 15.8f4 drafts and Carter approves
(Q-158BATCH Q4).
</hold_note>

<replan_note>
2026-11-27, re-planned after Q-158EAFC, Q-158BATCH and Q-158BATCH2.
- The withdrawn 15.8f sentence and its test C (in test_asthma_eur_eaf_disclosure.py) are dropped. The text inserted
  here is 15.8f4's passages (finding, correction, input list, counts row, kriging clause), as Carter approves them at
  Q-158DISC.
- The gate list adds Q-158AEIW, Q-158EAFC, Q-158UKAF, Q-158BATCH, Q-158BATCH2, Q-158QC, Q-158F4D and Q-158DISC.
- The single 15.8 FULL (Q-158BATCH Q1) is reconciled against full_15_7j.xml over all thirteen 15.8 SUMMARYs, and
  against the last FULL, full_15_8f2.xml (15.8f3 and 15.8f4 run none).
- The frontmatter depends_on line is left as written for 15.8f3 Task 1 step 3. That step replaces it with the
  four-element list ending in ta-r4-W3f-eaf-qc-rule-implement, and inserts its paragraph at the end of the hold note;
  Task 1 below asserts the result.
</replan_note>

<objective>
Close 15.8 after Carter approves the Q-158DISC wording:
- insert the approved passages;
- bring DRAFT (m) and the Pre-Paste up to date;
- re-run the brief-blind Codex review on the changed extract, as 15.7j did;
- run the single 15.8 FULL, reconciled per id against full_15_7j.xml over all 15.8 SUMMARYs and against
  full_15_8f2.xml;
- refresh the resume records so that W4a-T3 (or any new OPEN item for Carter) is next.
Output: the DISC DEC; the passages; test C (+ the declared spec updates); (m)/Pre-Paste; the banked review; the
reconciled FULL; HANDOFF / STATE / LOG / PLAN-INDEX / W4a depends_on; SUMMARY. No push.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<question>
All replies of 15.8f4's <question> are re-gated exactly as there. They are Q-157J; the five 2026-11-25 replies;
Q-158R2, Q-158OR, Q-158PAL, Q-158EL; Q-158R6G, Q-158KW, Q-158DFX, Q-158AEI, Q-158AEIM; Q-158AEIW; Q-158EAFC;
Q-158UKAF; Q-158BATCH; Q-158BATCH2; Q-158QC; Q-158F4D.

Q-158DISC: question and options as in 15.8f4's <question>.
- File: `W3f-carter-15-8-Q-158DISC-reply-<YYYY-MM-DD>.txt`, written by the orchestrator.
- sha256: the value stated in the 15.8g resume message. The executor copies it into gate_158.sh and the LOG; a
  missing value or a mismatch is STOP.
- Proceed only on the label `Approve as written`.
</question>

<context>
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-implement-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-implement-SUMMARY.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-SUMMARY.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-7-review-suite-and-close-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-7-AMENDMENT-REVIEW-as-received.md
@data/r4/tmp/w3f/q157/disposition_15_7j.md

**Standing rules.**
- 15.8 shared protocol.
- Carter Q-158BATCH Q1: the single FULL is here.
- Orchestrator 2026-11-27: pilot fits are not re-run; R2 is informational.
- Memories: feedback_internal_validation_cannot_catch_misspecified_premise (the review is brief-blind and is not
  skipped); reference_codex_cli_for_gsd_review; feedback_aggregate_agreement_hides_component_errors (reconcile per id,
  never on totals alone); feedback_green_assertion_needs_a_negative_control.
- `$Q8` = data/r4/tmp/w3f/q158; `PY=/rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11`.

**SUMMARY set (thirteen, in order).** 15.8a ta-r4-W3f-collector-drop-audit; 15.8a2 …-sumstats-orientation-harmonize;
15.8a3 …-sumstats-orientation-consumers; 15.8a4 …-sumstats-orientation-eligibility-and-draft; 15.8b
…-openblas-pin-and-guard; 15.8c …-qtl-json-full-precision; 15.8c2 …-qtl-legacy-rule-and-e7-rounding; 15.8d
…-e7-filtered-cs-counts; 15.8e …-multikey-fatal-and-chronology; 15.8f …-15-8-review-suite-and-close; 15.8f2
…-asthma-eur-eaf-complement-check; 15.8f3 …-eaf-qc-rule-design; 15.8f4 …-eaf-qc-rule-implement (all
`ta-r4-W3f-<slug>-SUMMARY.md`). Planner count at 2026-11-27, to be re-read, not typed: N_new = 6, 14, 8, 6, 16, 8, 6,
6, 2, 2, 2 (a–f2: 76, matching reconcile_15_8f2.txt's 2,770 − 2,694), then 15.8f3 2, 15.8f4 6 (C1–C4) or 0 (C5), and
this plan 1. 15.8f2's checker met one declared update whose id was new within 15.8 (checked as added). check_15_8g.py
handles that case the same way.
**Min-LD follow-on (conditional 14th SUMMARY).** If HANDOFF holds OPEN `W3f158f4_minld_method_none_followon`
(15.8f4 Task 3, Carter Q-158BATCH3 Q4), then `ta-r4-W3f-minld-method-none-SUMMARY.md` must exist (else Task 1 STOPs).
It joins the set after 15.8f4 (fourteen SUMMARYs), its `## New test ids` add N_minld to every expected total, and its
`## Declared spec updates` and renames join the unions of Task 3 (a) and (b). Without that key the set stays thirteen
and N_minld = 0.

**Review invocation (as 15.7j).** Read the exact command, CLI path and model from disposition_15_7j.md run notes
(codex-cli 0.166.0, model `gpt-6.1-sol`, read-only sandbox) and from the 15.7j LOG entry, and record them.
1. `cd src/python && $PY -m ta_r4.extract_paste_block --in ../../.planning/amendments/osf-amendment-r4-DRAFT.md --out ../../$Q8/review_input.md`.
2. Build `$Q8/codex_prompt.md` = the W4a instruction verbatim + the W4a wrapper lines + the new extract, nothing else
   (no CONTEXT, LOG, SUMMARY, finding list or 15.7j review). The prefix and suffix must be byte-equal to 15.7j's
   `$Q/codex_prompt.md` around its extract (assert).
3. From the repo root: `codex exec --skip-git-repo-check --sandbox read-only -m <15.7j model> - < $Q8/codex_prompt.md`.
4. On CLI failure: record it and retry once with the model the account's cache lists. A second failure is STOP; the
   review is not skipped.

**FULL job.**
- `sbatch -p compute -A clintonlab_cpu -q normal --constraint=cascadelake --mem=128G -t <T> $Q8/close.sh 15_8g`.
- T = 2 × (177 min, the 15.8f2 FULL, + the green runtimes of test F (15.8f3 SUMMARY) and test 4 (15.8f4 SUMMARY)),
  rounded up to 15 min.
- If T exceeds `sacctmgr show qos normal format=MaxWall`, use MaxWall and record it.
- MaxRSS is recorded; 15.8f2 peaked at 89.6 GiB.
- On OUT_OF_MEMORY or TIMEOUT: resubmit once with --mem=192G or -t = MaxWall (recorded); a second failure is STOP.

**Forbidden:**
- Any src edit; a finding needing code is OPEN for Carter.
- Any fit or pilot re-run.
- Any wording of an inserted passage other than Carter's approved text.
- Any test edit beyond test C and the declared spec updates 15.8f4 fixed.
- W4a PLAN edits beyond depends_on.
- Removing any HANDOFF string.
</context>

<new_tests>
tests/ta_r4/test_eaf_qc_disclosure.py, 1 junit id, no parametrize:

C. `test_draft_eaf_qc_disclosure_matches_the_manifests` (quick). The DRAFT, with hard wraps joined by single spaces:
- contains `Allele-frequency check: of the` exactly once, directly after `so no catalog or panel changed.`;
- passage 1's numbers, parsed by the 15.8f4 <disclosure> template for its branch, equal the values re-derived from the
  15.8f2 per-row / cross-tab manifests (finding) and from eaf_qc_applied.tsv, the 15.8f3 fit-keys manifest,
  w3f_fit_eligibility_eafqc.tsv and eaf_qc_ld_bounds.tsv (correction; C1–C4);
- every printed numerator ≤ its denominator;
- every `(cited, not measured)` label appears where the template puts it, and no measured number carries it;
- passage 4's sentence appears exactly once, after the E5 sentence;
- for C1–C4, `frequency-filtered copies` appears once, and every filtered sha256 of sumstats_r4_sha256.tsv appears
  once;
- for C5, `No allele-frequency filter is applied` appears once.

Declared spec updates (C1–C4 only; exactly 15.8f4 SUMMARY's `## Expected 15.8g spec updates`):
- tests.ta_r4.test_sumstats_orient_draft::test_draft_inputs_list_the_oriented_sha256: NEW_INPUTS and the
  `Production jobs read …` expectation become passage 2's `new` text; the oriented sha256 are still each required once.
- tests.ta_r4.test_sumstats_orient_draft::test_draft_eligibility_counts_match_the_manifest: reads
  w3f_fit_eligibility_eafqc.tsv; its m counts measured fits whose pre-LD rows equal the orientation manifest less
  eaf_qc_applied.tsv's removals in that trait × region; it expects passage 3's `new` clause.

Expected FULL: 2,694 + Σ N_new of the thirteen SUMMARYs + 1 = 2,779 = 2,726 P / 53 S / 0 F (C1–C4) or 2,773 =
2,720 P / 53 S / 0 F (C5). Against full_15_8f2.xml (2,770): +9 (C1–C4) or +3 (C5). With the min-LD follow-on, each
total and each `+` grows by its N_minld (and P by its passed count).
</new_tests>

<tasks>

<task type="auto" tdd="true">
  <name>Task 1: preconditions; gates incl. Q-158DISC (sha256 from the orchestrator); DEC; insert the approved passages; test C and the declared spec updates, with NCs</name>
  <files>.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158DISC-reply-<date>.txt, .planning/DECISIONS.md, .planning/amendments/osf-amendment-r4-DRAFT.md, tests/ta_r4/test_eaf_qc_disclosure.py, tests/ta_r4/test_sumstats_orient_draft.py</files>
  <read_first>
    - 15.8f4 SUMMARY (branch, passage sha256, expected 15.8g spec updates, dry-run record) and its <disclosure> templates
    - ta-r4-W3f-multikey-fatal-and-chronology-PLAN.md (R7 insertion: sha256 of the approved text before and after)
  </read_first>
  <behavior>
    - test C is RED before insertion (anchor count 0) and GREEN after; it fails on NC (iv) and NC (v)
    - C1–C4: the two declared tests fail on the inserted DRAFT before their edit (as the 15.8f4 dry run recorded) and pass after
  </behavior>
  <action>
    1. Preconditions and gates.
       - `git rev-parse HEAD > $Q8/start_15_8g.txt`.
       - Assert the frontmatter depends_on (must_haves truth 1), and that `<hold_note>` holds the 15.8f3 paragraph and
         `<replan_note>` is present.
       - Min-LD follow-on (<context>): if HANDOFF `w4a_checkpoint.production_blockers` has `W3f158f4_minld_method_none_followon`
         with an OPEN value and `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-minld-method-none-SUMMARY.md`
         does not exist, STOP. If it exists, record it as the 14th SUMMARY in `$Q8/summary_set_15_8g.txt`, which
         check_15_8g.py reads.
       - Re-run every gate of 15.8f4 Task 1 step 1 exactly as `$Q8/gate_15_8f4.txt` records them.
    2. Q-158DISC.
       - The resume message's sha256 must equal `sha256sum` of the reply file, else STOP.
       - The file has exactly 2 lines. Line 2 must be `Carter reply (verbatim, selected option): Approve as written`,
         else STOP with nothing inserted. Line 1 must be `cmp`-equal to `$Q8/disc_question_15_8f4.txt`.
       - Each passage parsed from line 1 (between « and ») must have sha256 == its entry in `$Q8/disc_15_8f4.sha256`
         == the 15.8f4 SUMMARY's value.
       - The manifest sha256 values must equal `sha256sum` now.
       - Add the Q-158DISC block to gate_158.sh (pinned sha256, label, `sed`-copied question, `F[]` full name, NC
         hooks). `bash $Q8/gate_158.sh Q-158DISC` rc 0; its three NCs exit 2.
       - Copy DECISIONS.md to `$Q8/DECISIONS.pre_15_8g.md`. Add DEC `DEC-<date>-ta-r4-draft-eaf-qc-and-kriging-wording`
         (follows DEC-…-eaf-qc-rule-chosen, which is not edited; quote by `cat`, `cmp`-equal). The rest of
         DECISIONS.md stays byte-equal to the pre copy.
       - Commit the reply file and DECISIONS.md, explicit paths.
    3. RED: write test C and run it → `$Q8/red_15_8g.txt` (fails: anchor absent).
    4. Insert (one script `$Q8/insert_15_8g.py`; DRAFT copied to `$Q8/nc_bak/DRAFT.pre_15_8g.md`).
       - Passages go in at the <disclosure> points of 15.8f4, wrapped as their paragraphs are. Every anchor / `old`
         string is asserted unique.
       - Each inserted text, unwrapped, has the approved sha256, asserted before and after insertion.
       - Run test_sumstats_orient_draft.py: the failing ids must == the expected set (C1–C4) or be empty (C5), else
         STOP.
       - C1–C4: apply the two declared spec updates per <new_tests> (only the expected strings and table path change;
         `git diff --stat` of the test file recorded). They then pass.
       - Test C, test_amendment_text.py, test_prelock_pilot_fits.py, test_sumstats_orient_draft.py and
         test_estimands.py must be green, and test C green in one dedicated sbatch run (cascadelake; junit
         `$Q8/green_c_15_8g_<jobid>.xml`; job id in the LOG).
    5. NCs on the DRAFT in place (sha256 before; restored from `$Q8/nc_bak/`; sha256 equal after; `$Q8/nc_15_8g.txt`):
       - (iv) the finding's `<n_ao>` changed by 1 → C fails;
       - (v) passage 4 removed → C fails;
       - (vi) C1–C4: one filtered sha256 character in passage 2 → test_draft_inputs_list_the_oriented_sha256 fails.
    6. Commit `docs(ta-r4-W3f): DRAFT (c)/(e) allele-frequency finding, correction and kriging post-lock diagnostic, in Carter's approved wording (Q-158QC/DISC) (15.8g)`,
       explicit paths: the DRAFT and the test files.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && head -8 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-PLAN.md | grep -qF '"ta-r4-W3f-eaf-qc-rule-design", "ta-r4-W3f-eaf-qc-rule-implement"]' && bash data/r4/tmp/w3f/q158/gate_157j.sh && bash data/r4/tmp/w3f/q158/gate_158.sh Q-158EAFC Q-158UKAF Q-158QC Q-158DISC && bash data/r4/tmp/w3f/q158/gate_158batch.sh && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -m pytest tests/ta_r4/test_eaf_qc_disclosure.py tests/ta_r4/test_sumstats_orient_draft.py tests/ta_r4/test_amendment_text.py -q -p no:cacheprovider -k "not rederive" && test -z "$(git diff --name-only $(cat data/r4/tmp/w3f/q158/start_15_8g.txt) HEAD -- src config)"</automated>
  </verify>
  <done>Q-158DISC is gated against the orchestrator's sha256 and recorded. Every passage is byte-for-byte (unwrapped) the approved one. Test C is green in its own sbatch run, with NCs failing. The declared spec updates are exactly 15.8f4's expected set. No src or config change.</done>
</task>

<task type="auto">
  <name>Task 2: DRAFT (m) + Pre-Paste; text-vs-code table; brief-blind review; bank; dispositions (DRAFT text and the review file only)</name>
  <files>.planning/amendments/osf-amendment-r4-DRAFT.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-AMENDMENT-REVIEW-as-received.md</files>
  <read_first>
    - the thirteen 15.8 SUMMARYs (commits, DRAFT sentences, Carter replies)
    - the 15.7j review file (header, verbatim block and disposition format)
  </read_first>
  <action>
    1. DRAFT, one script with old strings asserted unique:
       - (m) gains the 15.8 code commits per must_haves (only those that exist; 15.8f4's for C1–C4 only).
       - The Pre-Paste gains the RESOLVED rows of must_haves.
       - test_amendment_text.py, test_prelock_pilot_fits.py and test C must be green.
    2. Text-vs-code table in the LOG, per must_haves: R2–R7, Q-F3N, matched rounding, passages 1–4 (number → manifest
       column), and the cs_cross_purity.R:13 header line. That header lists DUPLICATE_ROW, BAD_OCCURRENCE, UNRESOLVED
       and AMBIGUOUS as errors but not REFUSED_MULTI_KEY; it is a code comment, so it is OPEN for Carter unless the
       DRAFT is what is wrong.
    3. Run the review per <context>. Save the prompt, its sha256, stdout, stderr, rc, start time and HEAD under
       `$Q8/codex_*`.
    4. Bank the review:
       - a 3-line header: date + reviewed HEAD, command, prompt sha256;
       - the output verbatim, with sha256 and byte count, asserted equal to the raw stdout;
       - the disposition table: finding → verified at HEAD with file:line → CONFIRMED / PARTLY / REFUTED → one of
         "DRAFT fixed" / "rejected with evidence" / "OPEN for Carter (needs code)" / "OPEN for Carter (approved
         wording)";
       - findings == rows, reconciled arithmetically.
    5. Apply DRAFT-text fixes only, never inside an approved passage.
       - test_amendment_text.py must be green, with its negative control (a banned word inserted in (a) fails the
         framing test; restore; sha256 equal).
       - Test C must be green, and every approved passage's unwrapped sha256 still equal its approved value.
       - Commit `docs(ta-r4-W3f): 15.8 DRAFT (m)/Pre-Paste; brief-blind re-review banked; dispositions (15.8g)`,
         explicit paths.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -m pytest tests/ta_r4/test_amendment_text.py tests/ta_r4/test_prelock_pilot_fits.py tests/ta_r4/test_eaf_qc_disclosure.py -q -p no:cacheprovider -k "not rederive" && test "$(cat data/r4/tmp/w3f/q158/codex_rc.txt)" = 0 && test -s .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-AMENDMENT-REVIEW-as-received.md</automated>
  </verify>
  <done>(m) and the Pre-Paste are updated; the review is banked byte for byte; every finding is verified and dispositioned; the approved passages are untouched; findings needing code or touching approved wording are OPEN for Carter.</done>
</task>

<task type="auto">
  <name>Task 3: the single 15.8 FULL under Slurm; per-id reconciliation vs full_15_7j.xml over thirteen SUMMARYs, and vs full_15_8f2.xml</name>
  <files>(scratch only: $Q8/full_15_8g.xml, $Q8/check_15_8g.py, $Q8/reconcile_15_8g.txt)</files>
  <action>
    1. Submit the FULL job per <context> and record the job id, node, HEAD, elapsed time and MaxRSS.
    2. `$Q8/check_15_8g.py` (from check_15_8f2.py and the 15.8f3 targeted checker).
       (a) Against full_15_7j.xml:
           - NEW = the union of the `## New test ids` sections of the SUMMARYs in `$Q8/summary_set_15_8g.txt` (thirteen,
             or fourteen with the min-LD follow-on), plus test C.
           - Declared = the union of their `## Declared spec updates`, plus this plan's.
           - Renames = as declared.
           - Sections are parsed: junit ids one per line. A missing section or a malformed line is STOP; nothing is
             typed.
           - A declared id that is in NEW is checked as added and passed.
           - expect = base totals read from full_15_7j.xml + Σ N_new.
       (b) Against full_15_8f2.xml:
           - removed == 0;
           - added == the 15.8f3 ∪ 15.8f4 ∪ 15.8g New ids, each passed;
           - the 15.8f3 / f4 / g declared updates are passed → passed (or added);
           - every other id is identical.
       Checker NCs: full_15_8f2.xml given as NEW fails (a); a SUMMARY copy with one id removed fails (a).
       Write the arithmetic line, e.g. `2694 + 76 + 2 + 6 + 1 = 2779` as read, to `$Q8/reconcile_15_8g.txt`.
       Any miss → STOP; no clean-close records are written.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q158/check_15_8g.py && grep -q '^(a)' data/r4/tmp/w3f/q158/reconcile_15_8g.txt && grep -q '^(b)' data/r4/tmp/w3f/q158/reconcile_15_8g.txt</automated>
  </verify>
  <done>The single FULL is reconciled per id against 15.7j over all thirteen SUMMARYs and against full_15_8f2.xml; the arithmetic is recorded.</done>
</task>

<task type="auto">
  <name>Task 4: Records — HANDOFF w4a_checkpoint, STATE, LOG, PLAN-INDEX, W4a depends_on (frontmatter only), SUMMARY; commit (no push)</name>
  <files>.planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-SUMMARY.md</files>
  <action>
    1. HANDOFF (one script, `data/r4/tmp/w3f/handoff_edit.py` pattern):
       - apply the must_haves changes;
       - `w4a_checkpoint.read_first` gains the new review file;
       - `suite_baselines_ta_r4_latest` = the full_15_8g.xml counts; remove `W3f158f3_full_deferred`'s OPEN state
         (→ RESOLVED, citing the FULL);
       - assert key count after == before + added keys, and every pre-existing string value still present;
       - list every key left OPEN in the LOG and the SUMMARY.
    2. W4a PLAN: frontmatter `depends_on: ["ta-r4-W3f-15-8-insert-review-and-close"]`; paste the one-line `git diff`
       into the LOG.
    3. PLAN-INDEX, STATE, LOG, SUMMARY:
       - PLAN-INDEX: the 15.8g row → COMPLETE, with the review counts and the FULL arithmetic; the 15.8 paragraph's
         last sentence says W4a now depends on 15.8g.
       - STATE ★ RESUME HERE — LATEST ★: NEXT = W4a-T3 lock presentation, or the OPEN items for Carter first; NOT
         PUSHED. Mark the prior block SUPERSEDED.
       - LOG entry.
       - SUMMARY sections: `## Declared spec updates` (the C1–C4 pair with reasons, or none); `## New test ids` (test C,
         junit form).
    4. Run PINS (`pytest tests/m3/test_source_freeze_pins.py`) and `git status --porcelain` on files_modified. Run
       `git fsck --connectivity-only` before and after. Commit `docs(ta-r4-W3f): 15.8 close — review banked, single
       FULL reconciled, HANDOFF refreshed, W4a depends_on (no push)`, explicit paths. No push.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && head -8 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md | grep -qF 'depends_on: ["ta-r4-W3f-15-8-insert-review-and-close"]' && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import json,yaml;h=json.load(open('.planning/HANDOFF.json'));b=h['w4a_checkpoint']['production_blockers'];K=['W3f157_R2','W3f157_R3','W3f157_R4','W3f157_R5','W3f157_R6','W3f157_R7','W3f157_QF3N_premise'];assert all(k in b and k+'_PRE_2026_11_24' in b and b[k].startswith('RESOLVED') for k in K), [k for k in K if k not in b or k+'_PRE_2026_11_24' not in b];assert all(str(b[k]).startswith(('RESOLVED','CLOSED','ANSWERED','OPEN')) for k in b if k.startswith('W3f158') and '_PRE_' not in k);d=yaml.safe_load(open('config/ta_r4/decision_rules.yaml'));assert d['locked'] is False" && test -z "$(git status --porcelain -- .planning/HANDOFF.json .planning/STATE.md)"</automated>
  </verify>
  <done>Records are committed with explicit paths; W4a depends on 15.8g; the OPEN items for Carter are listed; nothing is pushed.</done>
</task>

</tasks>

<threat_model>
## Trust Boundaries
| Boundary | Description |
|----------|-------------|
| internal records → public text | only a brief-blind reviewer reading code can catch a mis-specified claim |
| Carter's approval → DRAFT | the approval binds the exact passages (sha256) presented in 15.8f4 |
| thirteen plans' test changes → suite | a test silently lost or changed across 15.8 |

## STRIDE Threat Register
| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-r4-158g-01 | Repudiation | review provenance | mitigate | prompt and output sha256; banked block byte-equal to raw stdout; wrapper byte-equal to 15.7j's |
| T-r4-158g-02 | Tampering | silent test loss across 15.8 | mitigate | per-id reconciliation vs full_15_7j.xml over thirteen parsed SUMMARYs and vs full_15_8f2.xml; checker NCs |
| T-r4-158g-03 | Tampering | HANDOFF history | mitigate | old text under _PRE keys; string-preservation assert |
| T-r4-158g-04 | Spoofing | DISC reply | mitigate | sha256 stated by the orchestrator, pinned and gated; line 1 cmp-equal to the presented question; the executor never writes it |
| T-r4-158g-05 | Tampering | inserted passages | mitigate | sha256 of each passage before and after insertion; test C + NCs (iv)–(vi) |
| T-r4-158g-06 | Tampering | spec updates beyond those declared | mitigate | the failing set must equal 15.8f4's dry-run set before any test edit; edits limited to expected strings |
| T-r4-158g-07 | Information disclosure | push / OSF | accept | none in 15.8 |
</threat_model>

<verification>
- The DISC reply is gated against the orchestrator's sha256, and the passages are inserted byte for byte.
- Test C is green with its NCs; the declared spec updates are exactly the expected set.
- The review is banked.
- check_15_8g.py passes both reconciliations.
- The HANDOFF and W4a depends_on asserts pass.
- decision_rules.yaml locked false; n_regions_min 7; nothing pushed.
</verification>

<success_criteria>
- 15.8 closes with:
  - R2–R7 resolved, or carried as Carter-dispositioned items;
  - the asthma / type 2 diabetes allele-frequency finding and its correction (or the disclosed no-filter choice)
    stated in measured numbers, in Carter's approved wording;
  - kriging_rss pre-registered as a post-lock diagnostic;
  - a fresh brief-blind review;
  - one FULL reconciled across every 15.8 plan;
  - W4a-T3 (or the OPEN items for Carter) next.
</success_criteria>

<output>
After completion, create `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-SUMMARY.md`
</output>
