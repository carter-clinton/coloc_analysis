Date: 2026-12-04 (W3f 15.9b Task 11 round 2 (after the Range Q2 fix), narrow review; reviewed checkout 1cdb1823, DRAFT committed)
Command: codex exec --skip-git-repo-check --sandbox read-only -m gpt-6.1-sol - < data/r4/tmp/w3f/q159/fo/codex_prompt_r2.md  (codex-cli 0.166.0, run from the repo root)
Prompt sha256: b885ff4ae4ba0e0bc619adb0602b76b89e507582ae03eaa4f2483d0c27b36f61 (15.8g prefix + extract of osf-amendment-r4-DRAFT.md, extract sha256 6a8dae1745d612f010247ff4890b84b7bc0b7b41206f2db0976590c9c0f5367a, + 15.8g suffix + changed-paths line + scope line, base ab7a3322)

--- CODEX OUTPUT, VERBATIM (sha256 a87a07e1157110391e26c86a0520ea71ca8de8999cba2fba1b2928d85f515524, 2,222 bytes) ---
**No remaining contradiction, unsupported claim, or post-hoc choice found in the claims affected by the changes since `ab7a3322`.** The earlier failed-rerun loophole is closed.

| Affected claim | Evidence and assessment |
|---|---|
| **(k): Other QTL fallback errors make the job fail.** | Supported. The runner deletes the row’s previous JSON before recomputing it, preventing stale output from satisfying coverage ([run_qtl_group_r4.py:173](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:173)). It now returns failure whenever any row failed, independently of coverage ([same file:395](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:395)). |
| **(k), (l): A QTL fallback `coloc.abf` error is retained as method `none`.** | Supported. `coloc_abf_error` remains an accepted, recorded outcome; other fallback `none` reasons fail ([same file:212](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:212)). The new failure check distinguishes Python `None` (failed execution) from the string `"none"` (recorded output). |
| **(l): Successful zero-credible-set fallbacks remain exported as `fallback_abf`.** | Supported. That output path remains intact ([same file:233](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:233)). Regression tests compare successful output bytes with `ab7a3322`, including accepted error rows ([test_qtl_failed_row_exit.py:139](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/tests/ta_r4/test_qtl_failed_row_exit.py:139)). |

The new tests explicitly cover stale-output reruns and failure despite complete coverage ([test_qtl_failed_row_exit.py:101](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/tests/ta_r4/test_qtl_failed_row_exit.py:101), [line 112](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/tests/ta_r4/test_qtl_failed_row_exit.py:112)).

Validation: **26 in-memory checks passed** against the repository functions, with subprocess and filesystem operations stubbed. I inspected the added pytest suite but did not execute it because the workspace is read-only. No R fits were run.
--- END CODEX OUTPUT ---

## Disposition (executor, 2026-12-04; everything below is NOT part of the review)

Run notes: codex-cli 0.166.0 (scratch prefix /gpfs_common/share01/clintonlab/ckclinto/tmp/codex-cli-0.166.0), model
`gpt-6.1-sol`, read-only sandbox, run from the repo root with PATH prefixed by /rs1/researchers/c/ckclinto/miniconda3/bin,
rc 0 on the first launch (no retry), 2026-12-04 12:04:27 → 12:06:32 EST, 85,034 tokens (stderr also logs a timed-out
model-list refresh; the run used gpt-6.1-sol). Reviewed checkout 1cdb1823 (Range Q2 fix; DRAFT committed). The prompt
is 15.8g's prefix (359 B) and suffix (35 B), byte-equal to `$Q8/codex_prompt.md` around its extract, around a fresh
extract (`ta_r4.extract_paste_block`, 46,181 B; differs from round 1's by the Range Q DRAFT fix), plus two lines: the 2
paths under src, config and tests changed since ab7a3322 (src/python/ta_r4/run_qtl_group_r4.py
tests/ta_r4/test_qtl_failed_row_exit.py) and "Review only the claims affected by the changes since commit ab7a3322.";
nothing else. Raw files: `data/r4/tmp/w3f/q159/fo/codex_{prompt_r2.md,prompt_r2.sha256,out_r2.md,err_r2.log,rc_r2.txt,start_r2.txt,end_r2.txt,head_r2.txt}`;
builder `build_prompt_15_9b_r2.py`, bank `bank_15_9b_r2.py`, F1 repro `revq_F1_main_repro_r2.{py,txt}`.

Labels as in round 1: numbered findings and claim-table rows whose assessment adds a qualification are findings; rows
assessed only as "Supported" are not. The review states "No remaining contradiction, unsupported claim, or post-hoc
choice found"; its three claim-table rows are all "Supported" with no qualification. So there are no findings.

| # | Finding | Verified at HEAD (quote) | Verdict | Disposition |
|---|---|---|---|---|
| — | (none: the review raised no finding) | — | — | — |

The three "Supported" rows were checked at HEAD 1cdb1823 all the same (by quote, not on the reviewer's say-so):
- (k) other fallback errors fail the job: run_row `Path(odir, f"{rid}.json").unlink(missing_ok=True)` before
  `argv = qtl_command(...)`; main `failed = counts.get(None, 0)` … `if failed or missing or extra:` → `return 1`.
- (k),(l) a QTL `coloc.abf` error stays method `none`: `if abf_error and not (record and fb.get("none_reason") ==
  "coloc_abf_error"):` → `FALLBACK FAILED` … `return None`; else `doc.update(method="none", status="coloc_abf_error", …)`;
  the row returns the string "none", which `counts.get(None, 0)` does not count.
- (l) zero-CS fallbacks stay `fallback_abf`: `doc.update(method="fallback_abf", fallback_reason=reason, …)` unchanged;
  test_qtl_failed_row_exit T-Q2c compares the row JSON bytes with the ab7a3322 runner.

Round-1 F1 (W3f159b_REV_F1_qtl_failed_row_rerun) is CLOSED at HEAD. Evidence: the review's stubbed repro
(`run_group` → `({None: 1}, [], [])`, `main --qtl-arm QTL_A3 … --done <tmp>`), re-run by `$QB/revq_F1_main_repro_r2.py`
(sha256 07329a00…c777), gives at HEAD 1cdb1823 `rc 1`, no done marker, stderr `[run_qtl_group_r4] ROW FAILED n=1`;
the same call on the ab7a3322 runner (NC) gives `rc 0` and writes the done marker (as in round 1's
`revq_F1_main_repro.txt`). The reviewer independently calls the loophole closed. Q-159REVQ (Fix) is thereby discharged;
no wording change was needed (DEC-2026-12-04-ta-r4-w3f-15-9b-qtl-failed-row-exit).

Known Carter-decided items (W3f-carter-15-9b-followups-decided-2026-12-04.txt: E4 `none` rows as no-CS pair rows; QTL
qtl_susie_failed / qtl_dataset_invalid / too_few_snps as `none`, planned 15.9c; `no_kriging_error` SUMMARY note): not
raised by the review. No DRAFT change in this round.

Reconciliation: 0 numbered findings + 0 qualifications = 0 findings = 0 rows. DRAFT fixed 0; OPEN for Carter 0;
noted 0; rejected 0. 0 + 0 + 0 + 0 = 0. `$QB/open_rows_15_9b_r2.tsv` is header-only; no revq2_question.txt.
