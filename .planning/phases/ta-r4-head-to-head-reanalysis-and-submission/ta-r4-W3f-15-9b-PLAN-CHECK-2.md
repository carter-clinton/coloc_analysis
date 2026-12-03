# 15.9b plan-check round 2 (2026-12-03, gsd-plan-checker, read-only, plan at 0a191e89, 809 lines). Verdict: BLOCK

Round-1 items 2-15 verified closed at HEAD. Open:
1. BLOCK — final_inputs.py/final_repo design incomplete: (a) fit JSONs need variant_catalog_path + ld_file_declared (else _fit_input_problems → CrossPurityInputMismatch at FINAL; guarded_repo sets them by d.update); (b) final_repo lacks bin/r4_fire.sh (_Guard.rscript → job_env reads FIRE_SCRIPT; not in make_fixture_repo.COPY_FILES) → GuardRefused exit 3; (c) write_fixture_lock stages only the 3 configs → untracked manifests (locked paths) → gate (h) DRAFT, FINAL rc 2. Helper must write the paths, add r4_fire.sh, git add + commit manifests before write_fixture_lock. Task 3 step 2's "pre-existing FINAL ids still pass" is false as written.
2. BLOCK — fake runners "for FINAL only" is wrong: after 1(a) DRAFT runs on final_repo reach real _rscript_purity on empty RDS (CalledProcessError): test_run_aggregation ~:209, test_confirmatory_completeness ~:145, test_qtl_coverage_at_aggregation ~:75. _run defaults to fake purity/guard runners in every mode unless a test passes its own.
3. FLAG — verify_inputs.verify raises on no files/no manifests; call only for non-empty groups (test_cs_cross_purity_resolution ~:350 expects exit 3 with "bmi.EUR.BMI_5q13_3"); add an empty-plan T-F2 case.
4. FLAG — Range M runs QUICK with junit $QB/m_QUICK.xml.
5. nit — conditional files (aggregate_qtl_coloc.py, test_coloc_none_states, …) as conditional files_modified entries so Range J SCOPE OK holds.
6. nit — Task 11b skip row: name who writes it (orchestrator).
7. nit — env_lock() read stays inside `if blas_pinned:` (test_unflagged_guard_records_not_checked_and_reads_no_blas).
