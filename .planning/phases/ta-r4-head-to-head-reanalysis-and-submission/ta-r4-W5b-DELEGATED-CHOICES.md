# Choices Claude made under Carter's away delegation (for Carter to confirm or reverse)

Carter's words, 2026-12-21:
- 00:57 "I'm stepping away. Continue with --auto --chain using your recommendations for any decisions and do as much as you
  can with out me. Push all updated commits when W5b finishes."
- 02:21 "You have my permission to fire W5c. Everything is on the table to be done without me. This needs to be complete this week."

None of these is presented as Carter's own decision.

| # | When | Gate | Choice | Evidence | Reverse by |
|---|---|---|---|---|---|
| 1 | 2026-12-21 03:45 | §C outcome change: test_live_fallback_labelled failed on the first real outputs (80 method-none rows) | Test-only fix 968bf091: accept `none` only with a pre-registered none_reason class, null PPs, valid early-exit sides, fallback_reason only after a failed fallback; +10 cases | Independent read-only review: stale test (METHODS from W0d 99e05961; none added in 7a3415df / bdf1418c / d7e0b35f; amendment FINAL (d) l.127, (k) l.169; tests/ta_r4/test_coloc_none_states.py:74-84 already asserts it) | `git revert 968bf091` (the live gate then fails on the production outputs) |
| 2 | 2026-12-21 02:30 | Proposal held for Carter (latent hang) | Bounded the nested pytest at tests/m3/test_fire_runbook_pins.py:309 (a25367c4); 5 passed before and after | Carter was told on 2026-12-20 the fix would wait for his OK; delegation given at 00:57 | `git revert a25367c4` |
| 3 | 2026-12-20 22:57 (Carter: "Let's go with your recommendation") | — (not delegated; Carter's own word) | AFR pre-scan of all 90 fit keys before W5c (array 2984616): 0 refusals; EUR control refused as in W5a | data/r4/tmp/w5c_prescan/out/prescan_results.tsv | — |
| 4 | 2026-12-21 02:40 | W5c sim resources | Kept the Slurm default for r4_sim (60 min, 8 GB); no profile edit | Timing smoke (not production, tmp only), Slurm 2991569: 10 reps 30–44 s, peak RSS 2.9 GB, so 200 reps ≈ 15 min | edit config/ta_r4/cluster_slurm/config.yaml |
| 5 | 2026-12-21 08:55 | §C outcome change: test_cli_real_repo_reports_expected_and_exits_1 pinned the pre-fire tree (missing=4060); now missing=48 | Test-only: replaced by test_cli_real_repo_matches_committed_coloc_manifest[EUR,AFR] (absent set from the committed coloc manifest; expected pinned 4060/300; EUR absences = the 48 NC_RH bmi outputs); file 7 passed; only the coverage test file was re-run, not all of §C | Independent read-only review: stale, not a defect (missing == blocked 48; manifest ∪ missing == expected; sha256 all re-hash). LOG "W5b close (§C)" | `git revert` the §C commit's test change, or ask for a full §C re-run |

**Outcome of choice 4 (2026-12-21 20:22):** wrong for 7 of 100 cells. The smoke timed only BMI_5q13_3 / SH2B3_12q24; 93 sim jobs
completed in at most 50 min, but 7 gen_ukb cells (APOL1_22q12 H4, H3_r2_0.3/0.6/0.9; CXADR_F2RL1_6p21 H3_r2_0.3/0.9; MC4R_18q21
H3_r2_0.6) hit the 60-min limit (Slurm 3007837, 3007839, 3007840, 3007849, 3007860, 3007861, 3007869: TIMEOUT, infrastructure).
The limit lives in the locked config/ta_r4/cluster_slurm/config.yaml, so the fix needs Carter (lock amendment); not re-run yet.
