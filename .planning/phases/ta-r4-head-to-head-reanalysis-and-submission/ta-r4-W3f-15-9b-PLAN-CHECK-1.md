# 15.9b plan-check round 1 (2026-12-03, gsd-plan-checker, read-only, HEAD 1089f5f5)

Plan: ta-r4-W3f-15-9b-review-followon-PLAN.md (795 lines, pre-revision, committed as DRAFT). Verdict: **BLOCK** (2 BLOCK, 8 FLAG, 5 nit).
Carter's Q-159REVINT answers (9ca4465d) settle the planner's three interpretations: F2 HLA named exemption; F5 none rows like R9 (drop tables + exact coverage, no rate denominator); F5 QTL data outcomes only.

Premises verified: Q-159REV reply sha256 bc28170e…, 9 lines; panels_EUR_1kg_r4.tsv has no HLA row; expected-fit inventory 820 (725+5+90); LOCKED_PATHS 30 entries; env lock 222 package rows + 1 sha256 + 1 corename; make_fixture_repo already copies the env lock; Range J Slurm params correct.

Required revisions (sent to the planner 2026-12-03 09:26; re-check after):
1. BLOCK — F2 breaks FINAL fixtures: build_tree writes _fit(2) with no panels → exit 3 in test_run_aggregation::test_final_label_with_fixture_lock_and_signoff, test_confirmatory_completeness, test_qtl_coverage_at_aggregation, test_expected_fit_inventory, test_kriging_all_fits_and_aggregation_guard; guarded_repo has panels for 2/8 pairs; test_reporting_widened calls _cross_purity with default final=True. Fix: one final_repo helper writing panels/sumstats/catalogs + committed checksum manifests before write_fixture_lock; fake guard/purity runners in _run; refusal decided in _cross_purity_plan before _Guard; F2 in its own range (M2).
2. BLOCK — check_I2.py asserts no duplicate ledger id; many ids already in parent ledgers. Rule: an id keeps its first kind, is not re-entered, is listed in $QB/redeclared_<range>.tsv and the SUMMARY.
3. FLAG — Range M must declare test_job_guard.py (dummy library, no md5 in conda-meta) and heavy test_real_job_env_passes_and_named_env_is_refused (blas_violations signature); keep "{len(rows)} corename rows" text.
4. FLAG — T-F3c via main() can pass on a non-cascadelake JobGuardError; assert ENV_LOCK_UNREADABLE and stub lock gate / CPU / digest.
5. FLAG — refuse every non-HLA panel_missing at FINAL (incl. n_cs == 0); Range L asserts only the 5 HLA fits lack a comparator, else STOP.
6. FLAG — Range N gate adds QUICK + check_N.py.
7. FLAG — Range O dry run must edit LOCKED_PATHS in place under a sha256-restore trap (conftest shadows PYTHONPATH copies); test_in_job_gate.py is r4_heavy → sbatch, trap held to job end.
8. FLAG — keep set-size and priors-mismatch checks for QTL coloc_abf_error none rows; QTL no_shared_variants is unreachable → hard FALLBACK SET MISMATCH.
9. FLAG — Range Q OPEN-finding STOP must be a real checkpoint:human-action gate="blocking" (Hold first) with a sha256-gated reply Range J reads.
10. FLAG/nit — assert git diff --name-only <15.9b start> HEAD ⊆ files_modified ∪ ledger test files (Track B identity).
11. nit — $Q9/close.sh does not exist; use the parent standing rule (junit $Q9/full_15_9.xml).
12. nit — record PINS red between Task 4 and Task 5 commits in the Range N hand-back.
13. nit — Range L commits the plan by explicit path.
14. nit — D-28 lift ordinal does not reconcile with DECISIONS.md (5 prior unfreeze DECs; 12-01 says "fourth"); reconcile or drop the ordinal.
15. nit — Q-159REVWORD NCs include GATE_NC_QUESTION; show.md names that F3 excludes channel from the package comparison.
