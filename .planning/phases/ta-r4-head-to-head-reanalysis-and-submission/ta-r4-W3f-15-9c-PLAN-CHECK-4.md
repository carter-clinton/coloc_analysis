# 15.9c plan-check round 4 (narrow; 2026-12-05, gsd-plan-checker, read-only; plan = working-tree revision 4, 1,099 lines; HEAD 43f325c8). Verdict: FLAG

Scope: round-3 items B1 / F1 / F2 / N1-N4 against the plan and the code, plus consistency of the sections revision 4 touched. Nothing else was re-checked.

## B1 (policy comparability): FIXED, and measured on real data

Plan Design (lines 379-384), T-B10 (line 593), NC list (line 610), Task 3 step 3 / nc_3 (lines 671, 724), and the Revision 3 F2 row (line 1060, corrected) all use the same rule:
- the policy file is `arms.ARMS[arm]["policy"]`;
- its sha256 must equal the receipt's `policy_sha256`;
- where the fit JSON has `policy_hash`, that value must equal `digest::digest(yaml::read_yaml(policy), algo="sha1")`.

Measured at HEAD:
- arms.py: `POLICY = "config/susie_policy.yaml"`, and `repro_routeL = _repro(..., LEGACY_SCRIPT, POLICY)`.
- Both scripts compute `result$policy_hash <- digest::digest(policy, algo = "sha1")`: LEGACY at line 656, CURRENT at line 1520.
- RS (r_coloc) and RJ (`smk_job_envs/ta_r4/516ec209…_/bin/Rscript`) both have digest 0.6.39 and yaml 2.3.10. Both give `digest::digest(yaml::read_yaml("config/susie_policy.yaml"), algo="sha1")` = 918b50907327f04a416a7744a3624c72cd0d4dd3.
- `sha256sum config/susie_policy.yaml` = 81e21eab…935f. `git hash-object` = 5690c7a4…, which the plan correctly rejects.
- EUR repro_routeL fit JSONs: 41 carry `policy_hash` 918b5090… (19 ok, 22 non_converged). The other 19 are early exits with no policy_hash (15 too_many_variants, 4 no_variants); these are no_names in any case. Every one of the 60 EUR receipts has `policy_sha256` 81e21eab….
- Per trait, the named fits whose policy_hash and adjacent receipt both match are: asthma 5, bmi 11, hypertension 10, stroke 10, t2d 5.

So the policy criterion marks all 41 named keys comparable, and F1 can reach at least one comparable key per EUR trait on this criterion. The other criteria are out of scope.

## F1 (canary_guard): FIXED in intent; FLAG on classification

The guard is applied in the right places:
- Design: Task 3 step 1b (lines 649-652). The guard runs before submission, a failure means STOP with nothing submitted, and the argv is recorded in full. The verify asserts the argv column is non-empty (line 726).
- Tests: T-B7 has the unreplaced-path case (line 590), and the NC is "guard checks only --output" (line 610).

The open issue is that the plan never defines "path-valued argv element". The actual argv shapes are:
- fit_command: `env`, `SUSIE_MAX_VARIANTS=16000`, the Rscript path (replaced by RJ), the script, `--sumstats`, `--regions-csv`, `--ld-dir`, `--ld-file` (CURRENT only), `--variant-list`, `--policy`, `--output`.
- qtl_command: `--gwas-fit`, `--qtl-sumstats`, `--ld-matrix`, `--variant-list` (some arms), `--policy`, `--output`.

Concrete gaps:
- **a. Interpreter and ld_dir_unused.** RJ is an absolute path that lies outside fixtures and is not exempted (only "the script" is). For CURRENT / A3 argv, `--ld-dir` is `paths.ld_dir_unused()` = `data/r4/ld_dir_unused`, which deliberately does not exist. A literal "anything that looks like a path" guard would reject both, so the canary STOPs and Range B cannot proceed. This fails closed and does not give a wrong result.
- **b. Allowlist omissions.** An allowlist that omits `--ld-dir` would let the real legacy LD dir through on `legacy_97`. LEGACY's `load_ld_matrix` reads `file.path(ld_dir, ancestry, <region>.rds)` (line 118). Today only `--sumstats` and `--ld-matrix` are named as test examples. The exposure is limited to the scenario where R_PROFILE is not sourced, and the region is a fixture region.
- **c. Symlinks and relative paths.** data/r4 is a symlink into /rs1. "Resolve" must mean realpath on both the value and `$QC/canary/fixtures`, so that a fixture that is a symlink to real data is rejected. Relative values must be resolved against the subprocess cwd.

Fix (small, Task 2b text plus T-B7 parametrization):
- Name the path-flag set per script exactly: `--sumstats --ld-dir --ld-file --variant-list --output`, and `--gwas-fit --qtl-sumstats --ld-matrix --variant-list --output`.
- Name the exempt positional elements: `env`, `SUSIE_MAX_VARIANTS=…`, the interpreter, the script.
- Deny by default: any flag outside the known path and non-path sets raises.
- Replace `--ld-dir` with a non-existent path under fixtures for CURRENT.
- Compare with realpath and commonpath.
- Parametrize the T-B7 unreplaced case over every path flag, including `--ld-dir` and `--variant-list`, and add one symlink-escape case.

## F2 (gwas_fit_override): FIXED; minor FLAG

The override is defined in Design 4 (lines 326-330). It applies only when given, rewrites QTL_legacy `--gwas-fit` to `<override>/<trait>.EUR.<region>.fit.rds`, requires the file to exist under `$QC`, and is used only in step 6. The default runner (Task 4, costing, F2 real side, canary) never sets it. T-B7 tests "only when D given, refuses outside $QC, else byte-identical", and the NC applies the override without the argument.

I found no route by which it could leak into another run. Even if stand-in docs overwrote real-side docs, F2 requires them to be byte-identical except `argv`, so the counts could not change. Two minor gaps:
- The CLI list (line 601: `run --list L --task N` …) has no option that sets the override, although step 6 runs it as an sbatch. Add `run --gwas-fit-override D`, never passed by Task 4 or the costing scripts, ideally with a grep assert on their sbatch scripts.
- State that the stand-in pass writes its docs under `$QC/standin_F2/` and never into `$QC/rows/`, so the counts read only real-side docs.

## N1-N4

- N1: PARTLY. The commit message (lines 520-524) and the production_blockers text (lines 500-502) are fixed: revision 4, "plan-checks 1-k, name the last present". The precondition (line 468) includes -3 and -4, and files_modified (lines 14-15) has both. Revision 4 left three inconsistencies:
  - (i) Task 1 `<files>` (line 464) does not list PLAN-CHECK-4.
  - (ii) The Task 1 verify (line 534) runs `ls-files --error-unmatch` and a porcelain-clean check on -1/-2/-3 only. The N1 row (line 1092) says -4 is in the verify, but it is not, and this report now exists. If the commit leaves PLAN-CHECK-4 untracked, the verify still passes. Add -4 to both checks, unconditionally, since it now exists.
  - (iii) Stale "revision 3" text remains in the files_modified comment (line 11) and the Task 1 `<done>` (line 536).
- N2: FIXED. Structured `nc\t<check>\t<case>\t<result>` rows; the verify asserts the needed set ⊆ the rows and no non-FAIL rows (lines 723-725). Includes F1 policy.
- N3: FIXED (lines 311-313).
- N4: FIXED. The `B3a` split point after step 5 is at lines 683-685.

## Verdict: FLAG

There is no BLOCK. The B1 rule now passes on the real EUR data for all 41 named fits across the five traits, and nothing introduced in revision 4 can produce a wrong result or a real-data fit. Before execution, fix:
- F1-guard: define the path-flag set, exempt the interpreter, deny by default, use realpath, and handle ld_dir_unused;
- F2-CLI: add the override flag to the CLI and give the stand-in pass a separate output dir;
- N1: add PLAN-CHECK-4 to Task 1 `<files>` and the verify, and fix the stale "revision 3" text.

All three are text edits; no further plan-check round is needed after them.
