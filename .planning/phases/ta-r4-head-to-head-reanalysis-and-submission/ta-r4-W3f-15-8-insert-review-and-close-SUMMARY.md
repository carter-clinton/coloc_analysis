---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.8g
subsystem: ta-r4 W3f 15.8 close (Carter Q-158DISC "Approve as written")
tags: [osf-amendment, eaf-qc, disclosure, brief-blind-review, codex, full-suite, per-id-reconciliation, handoff]
requires: [15.8a, 15.8a2, 15.8a3, 15.8a4, 15.8b, 15.8c, 15.8c2, 15.8d, 15.8e, 15.8f, 15.8f2, 15.8f3, 15.8f4]
provides: [DRAFT (c)/(e) allele-frequency and kriging passages, test C, 15.8 (m)/Pre-Paste, 15.8 brief-blind review, single 15.8 FULL]
affects: [W4a-T3]
key-files:
  created:
    - tests/ta_r4/test_eaf_qc_disclosure.py
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-AMENDMENT-REVIEW-as-received.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158DISC-reply-2026-11-29.txt
  modified:
    - .planning/amendments/osf-amendment-r4-DRAFT.md
    - tests/ta_r4/test_sumstats_orient_draft.py
    - .planning/DECISIONS.md
    - .planning/HANDOFF.json
    - .planning/STATE.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4a-amendment-draft-review-locks-PLAN.md
decisions:
  - DEC-2026-11-29-ta-r4-q158disc-reply-date-rule (Carter option b, orchestrator-recorded)
  - DEC-2026-11-29-ta-r4-draft-eaf-qc-and-kriging-wording
metrics:
  completed: 2026-11-29
---

# Phase ta-r4 Plan 15.8g: 15.8 insert, review and close Summary

Carter's four Q-158DISC passages (allele-frequency finding + C4 correction, filtered-input list, counts row, kriging
post-lock diagnostic) are in the DRAFT byte for byte; (m) and the Pre-Paste carry every 15.8 commit and RESOLVED row;
a brief-blind Codex re-review is banked with 32 dispositioned findings; and the single 15.8 FULL (2,779 = 2,726 P / 53 S /
0 F) reconciles per id against full_15_7j.xml over 13 SUMMARYs and against full_15_8f2.xml.

## Commits (none pushed)

| Task | Commit | Content |
|---|---|---|
| 1 | 3a7e136f | Q-158DISC reply as received; DECISIONS.md (reply-date-rule DEC + DISC wording DEC) |
| 1 | 3c2447ea | DRAFT passages; test C; 2 declared spec updates |
| 2 | e230c871 | DRAFT (m)/Pre-Paste + 2 review fixes; review file |
| 4 | (records commit) | HANDOFF, STATE, LOG, PLAN-INDEX, W4a depends_on, this SUMMARY |

## Verify rc

Task 1 0; Task 2 0; Task 3 0; Task 4 run before the records commit (see LOG).

## Results

- Q-158DISC gate: first run rc 2 (line-1 date 2026-11-28 != file date 2026-11-29; STOP reported). Under
  DEC-2026-11-29-ta-r4-q158disc-reply-date-rule the DISC block of $Q8/gate_158.sh requires one reply file and line-1 date
  <= file date <= today; 6 NCs rc 2, real gate rc 0; gate_reply.py unchanged. 15.8f4 gates re-run OVERALL FAIL=0.
- Test C RED (anchor absent) → GREEN (Slurm 2143319); NCs (iv) n_ao + 1, (v) passage 4 removed, (vi) one filtered sha256
  character: each fails.
- Review: 32 findings = 32 rows: DRAFT fixed 2, OPEN for Carter 9, rejected with evidence 1, noted 20.
- FULL Slurm 2143402: (a) 2694 + 84 + 1 = 2779; (b) 2770 + 8 + 1 = 2779; 0 removed, 0 outcome changes; PASS.

## Declared spec updates

- tests.ta_r4.test_sumstats_orient_draft::test_draft_inputs_list_the_oriented_sha256 — NEW_INPUTS and the `Production jobs read …` expectation are passage 2's new text (15.8f4 expected set).
- tests.ta_r4.test_sumstats_orient_draft::test_draft_eligibility_counts_match_the_manifest — reads w3f_fit_eligibility_eafqc.tsv; m counts fits whose pre-LD rows equal the orientation manifest less the C4 removals per trait × region; expects passage 3's new clause (15.8f4 expected set).

## New test ids

tests.ta_r4.test_eaf_qc_disclosure::test_draft_eaf_qc_disclosure_matches_the_manifests

## Deviations from Plan

1. **[Gate] Q-158DISC reply date.** gate_reply.py requires equal dates; the reply (2026-11-29) is dated after its
   question (2026-11-28). STOP reported; Carter chose option (b); implemented for Q-158DISC only.
2. **[Rule 1 - spec wording] "the oriented sha256 are still each required once".** Not satisfiable in the approved
   passage 2: the 5 inputs the rule leaves unchanged have filtered sha256 == oriented sha256 and are listed twice. The
   spec test requires each oriented sha256 once in the "before the filter" list plus the whole list once; test C checks
   the (c)-wide count is 2 exactly where n_removed == 0.
3. **[Rule 3] eaf_qc_applied.tsv has no region column.** Per-region removals come from eaf_qc_candidates_removed.tsv
   (C4 true, non-palindromic), asserted to sum to eaf_qc_applied.tsv n_removed per input.
4. **[Rule 3] 15.8f4 SUMMARY has no frontmatter.** check_15_8g.py matches its title "(15.8f4)"; short-form declared
   ids are resolved to tests.ta_r4.* and must exist in the base.
5. **Q-158F4D** was replaced by Q-158BATCH3 in 15.8f4 and is gated there.
6. The 11 baseline-known tests/phase5 failures are outside the FULL's scope (close.sh), so they are not reconciled.

## OPEN for Carter

W3f158f4_kriging_all_fits_reporting; W3f158g_R1_effective_priors; W3f158g_R4_numeric_readers; W3f158g_R5_guard_scope;
W3f158g_R6_fit_inventory; W3f158g_R8_denominator_label; W3f158g_Q7_agree_tolerance; W3f158g_Q16_purity_109_scope;
W3f158g_R9_failure_policy; W3f158g_cs_cross_purity_header.

## Known Stubs

None. Passage 4 pre-registers post-lock reporting whose code does not exist yet (OPEN W3f158f4_kriging_all_fits_reporting).
