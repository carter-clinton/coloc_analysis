---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 17
slug: W4b-amendment-final-and-posting-gate
subsystem: ta-r4 W4b lock commit, lock record, FINAL/PUBLIC amendment, production gate
tags: [lock, osf-amendment, lock-gate, signoff]
requires: [W4a-T3 sign-off (9df57e2d)]
provides: [commit A 76f9181efc48f10925ffed94e0b2fa814fccdefa (locked configs), R4-LOCK.json, osf-amendment-r4-FINAL.md, osf-amendment-r4-PUBLIC.md]
affects: [W4b-T3 (Carter), W5 production (gated)]
key-files:
  created:
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/R4-LOCK.json
    - .planning/amendments/osf-amendment-r4-FINAL.md
    - .planning/amendments/osf-amendment-r4-PUBLIC.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W4b-amendment-final-and-posting-gate-SUMMARY.md
  modified:
    - config/ta_r4/coloc_priors.yaml
    - config/ta_r4/decision_rules.yaml
    - config/ta_r4/simulation.yaml
    - tests/ta_r4/test_branch_classifier.py
    - tests/ta_r4/test_simulation_harness.py
    - tests/ta_r4/test_overlay_semantics.py
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
    - .planning/STATE.md
decisions:
  - "Orchestrator RULINGS 1-3 under --auto --chain, 2026-12-12 (verbatim below)"
  - "FINAL Date = 2026-12-12, the lock date (the placeholder named a posting date; W4a-T3 has none; nothing is posted)"
metrics:
  completed: 2026-12-12
  tasks: 2 of 3 (Task 3 = Carter's W4b-T3 checkpoint, pending)
---

# Phase ta-r4 Plan W4b: Amendment final and posting gate Summary

Carter's W4a-T3 values are now locked in commit A (76f9181efc48f10925ffed94e0b2fa814fccdefa). That commit only flips `locked: true` in the three configs; the values themselves were already set to his sign-off. The lock record names commit A. FINAL cites "analysis locked in commit 76f9181e… before production", and PUBLIC is byte-identical to extract(FINAL). The production gate stays closed until Carter records W4b-T3.

## Orchestrator rulings (orchestrator ruling under --auto --chain, 2026-12-12; verbatim)

> RULING 1 (plan defect, test-only fix, its own commit BEFORE commit A): replace each of the three `locked is False` assertions with: the value is a bool, and if True then the W4a-T3 sign-off verifies (use the repo's own verifier, e.g. ta_r4.signoff's verify function for "W4a-T3", the same one `python -m ta_r4.signoff verify W4a-T3` uses — read src/python/ta_r4/signoff.py; do not reimplement parsing). Value equality between configs and the sign-off stays the job of test_signoffs.check_locks (do not duplicate or weaken it).

> RULING 2 (check_lock_record window): test_signoffs.py::test_real_repo[check_lock_record] failing once R4-LOCK.json is tracked and before Carter's W4b-T3 sign-off is the DESIGNED closed-gate state (its unit test line ~326 asserts exactly this). Do not change that test. For any §C/QUICK run after R4-LOCK.json is staged, deselect exactly that one node id with `--deselect`, record the deselection, and separately run that single test alone and paste its failure message (must name W4b-T3) as part of the gate-closed proof, alongside `r4_lock_gate check --stage production` (must exit non-zero with the '(i) W4b-T3' refusal). Any OTHER failure → STOP and report.

> RULING 3 (orchestrator, --auto --chain, 2026-12-12): take your recommendation. test_lock_gate::test_real_repo_state refusing a STAGED-but-uncommitted R4-LOCK.json at check (c) is correct gate behaviour, not a defect; do not change it and do not deselect it.

## Commits (none pushed; Carter pushes on his own word)

| Step | Commit | Files |
|---|---|---|
| RULING 1 test fix | f60212004e3293ff988176283d35e4d770cc3498 | the three tests/ta_r4 files above |
| Task 1, commit A | 76f9181efc48f10925ffed94e0b2fa814fccdefa | config/ta_r4/coloc_priors.yaml, decision_rules.yaml, simulation.yaml (each `-locked: false` / `+locked: true`) |
| Task 2, commit B | this commit | R4-LOCK.json, FINAL, PUBLIC, LOG, STATE, this SUMMARY |

## Evidence

- **RULING 1 TDD** (records in data/r4/tmp/w4b/tdd_*.txt):
  - RED: locked true with the old assertions: 3 failed, `assert True is False` at :31, :72 and :104.
  - GREEN: 3 passed with locked true and 3 passed with locked false.
  - NC: locked true, verifier pointed at a tampered scratch copy (kappa_cut 0.6→0.7): 3 failed with `SignoffError: WAIT: … raw_sha256 does not match raw`. The real W4a-T3.yaml was not touched (sha256 check OK).
- **Task 1:** `signoff verify W4a-T3` rc 0. test_signoffs + test_estimands + test_branch_classifier: 69 passed, 0 skipped. Confirmatory canonical sha256 is 9fa410aa411fc2c682a4886dd25ca98d5dfd37f6968ecffc1a0a8860003888d5 (equals W4a-T3) and n_regions_min is 7. Locked values: p12_primary 5e-6, kappa_cut 0.6, n_both_min 10, partial_rule ×4 HETEROGENEOUS.
- **Task 2 amendment:**
  - FINAL has no placeholder left in the extract and makes no "pre-registered on OSF" claim.
  - All 86 shas in (m) are ancestors of HEAD.
  - DRAFT is unchanged (sha256 ccd8e268…8c47); the diff is in data/r4/tmp/w4b/final_vs_draft.diff.
  - PUBLIC sha256 is 827cdfe3b82a024721871a368a4af8622c64990f3b3855be09dcb98c5195331b.
  - test_amendment_text.py: 24 passed, 0 skipped. The FINAL/PUBLIC checks ran.
- **Pre-commit QUICK** (record staged; deselected `test_signoffs.py::test_real_repo[check_lock_record]`):
  - The `-x` run stopped at test_lock_gate.py::test_real_repo_state with `(c) lock record has uncommitted changes`. Under RULING 3 this is correct gate behaviour, not a defect.
  - Diagnostic run without `-x` (also deselecting test_real_repo_state): 1446 passed, 0 skipped, 419 deselected, 0 failed, in 21m16s on the login node.
  - PINS: 39 passed.
- **Post-commit QUICK and gate-closed proof** (check_lock_record alone must fail naming W4b-T3; `r4_lock_gate check --stage production` must refuse with '(i) W4b-T3'): recorded in data/r4/tmp/w4b/ and the follow-up LOG entry.

## Deviations from Plan

1. [Rule 1/plan defect, RULING 1] The three pre-lock `locked is False` test pins were rewritten (test-only commit f6021200).
2. [RULING 2/3] QUICK deselects only `test_signoffs.py::test_real_repo[check_lock_record]` while W4b-T3 is not yet recorded. That failure is the designed closed-gate state.
3. FINAL Date set to the lock date, 2026-12-12 (judgement call).
4. The FINAL title, header line and pre-paste checklist were annotated. All of these are outside the extract.
5. HEAVY and FULL were not run here (they need Slurm). They are owed and the orchestrator will run them on Slurm after commit B.
6. Nothing was pushed (orchestrator override); the plan's push steps are left to Carter.

## Next: Task 3 (W4b-T3, Carter in person)

Carter checks `git show --stat 76f9181efc48f10925ffed94e0b2fa814fccdefa` and replies:

```
carter-approved YYYY-MM-DD
lock_sha: 76f9181efc48f10925ffed94e0b2fa814fccdefa
```

Any other reply means WAIT, and that includes a bare "approved". Once a valid reply arrives, run `signoff record W4b-T3` on the verbatim reply (min_date = 2026-12-12), commit it, and then `r4_lock_gate check --stage production` must exit 0.

## Task 3 (W4b-T3): recorded 2026-12-13

Carter's reply, pasted verbatim (resume payload; saved to data/r4/tmp/signoff_W4b-T3.txt):

```
carter-approved 2026-12-13
lock_sha: 76f9181efc48f10925ffed94e0b2fa814fccdefa
```

raw_sha256 36097922ec10f47b9d301f6ac4e650a4d14ec958e3a563fe8aab399475c1577a. parse_signoff (min_date 2026-12-12) valid; lock_sha equals R4-LOCK.json.
`signoff record W4b-T3` rc 0; `signoff verify W4b-T3` rc 0. Before the commit the gate refused with `(i) W4b-T3 sign-off untracked` (rc 1), as designed;
the gate result on the committed sign-off is in the LOG.
