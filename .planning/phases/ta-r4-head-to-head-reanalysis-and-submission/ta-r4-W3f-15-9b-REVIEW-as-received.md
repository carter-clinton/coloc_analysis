Date: 2026-12-04 (W3f 15.9b Task 11, narrow review; reviewed checkout 5ec7e213, DRAFT committed)
Command: codex exec --skip-git-repo-check --sandbox read-only -m gpt-6.1-sol - < data/r4/tmp/w3f/q159/fo/codex_prompt.md  (codex-cli 0.166.0, run from the repo root)
Prompt sha256: a22d620adda8d29d4d8de4cdfc6ec67eb7e941c4f104fb737919a520085b1d19 (15.8g prefix + extract of osf-amendment-r4-DRAFT.md, extract sha256 54efdb88aee84106b0a4e1385d737c3109a3d46c47a8a092bd14ad8f8d5ad639, + 15.8g suffix + changed-paths line + scope line)

--- CODEX OUTPUT, VERBATIM (sha256 4628a9e86221c7e23c72112ec9dc539c80154664326a231de3986735f0c63dc2, 6,510 bytes) ---
Reviewed `1603b428..5ec7e213`, limited to claims affected by those changes. **Two issues remain: a contradicted failure guarantee and an ambiguity in the confirmatory subset.** Neither is demonstrated here on production data.

1. **Contradiction — §(k): a failed QTL fallback does not necessarily fail a rerun.**

   The plan says any QTL fallback error other than the registered `coloc_abf_error` outcome “makes the job fail.”

   A failing fallback subprocess instead makes `run_row()` return `None`, without deleting a previously written row JSON. `run_group()` records that failure under `counts[None]`, but coverage checks only whether the expected filenames exist. The CLI rejects missing or extra files; it never rejects `counts[None]`. Consequently, an old JSON can satisfy coverage after the current attempt failed. See [run_qtl_group_r4.py:204](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:204), [coverage at :247](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:247), [failure counting at :285](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:285), and [exit decision at :391](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:391).

   **Reproduction:** with an in-memory stand-in for an existing output filename and a fallback subprocess returning failure, the actual group runner returned `({None: 1}, [], [])`; the CLI returned exit status **0**.

   **Required correction:** reject any failed-row count regardless of filesystem coverage. Preferably also invalidate that row’s previous output before attempting it.

2. **Ambiguity — §(e)’s exact confirmatory block does not fully specify how new A1 failures affect the classifier denominator.**

   The block defines A1’s `both_have_cs` subset solely by **A3 method = `coloc_susie`**, then defines `n_both` and `n_regions` from that subset. The committed configuration repeats that definition: [decision_rules.yaml:19](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/config/ta_r4/decision_rules.yaml:19).

   The implementation applies that method condition, but additionally removes rows without finite posteriors on **both** sides before calculating either count. Newly permitted A1 `coloc_abf_error` rows can therefore satisfy the stated CS condition yet disappear from the classifier’s denominator. See [estimands.py:203](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/estimands.py:203), [finite-posterior restriction at :218](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/estimands.py:218), and [classifier counts at :647](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/estimands.py:647).

   **Reproduction:** 13 rows across seven regions satisfied the configured CS condition. Making the sole A1 row in region seven `none` produced reported counts of **12 rows / six regions**, yielding `NON_INFORMATIVE`.

   Section (k)’s exclusion from posterior estimates supports dropping the failed row, but does not explicitly settle these classifier eligibility counts. **Required clarification:** state that the confirmatory subset also requires finite statistics in both arms, including when counting `n_both` and `n_regions`.

The other affected commitments have identifiable implementation support:

| Affected claim | Supporting implementation |
|---|---|
| §§(b),(f): identical requested priors; QTL below-floor rows record null effective priors; fallback rows record ABF’s effective priors | [run_coloc_pair_r4.R:49](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R:49); [run_qtl_group_r4.py:186](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:186), [:218](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:218) |
| §§(d),(k): trait-pair ABF errors/no shared variants become labelled `none`; drop tables count the reasons | [run_coloc_pair_r4.R:41](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R:41); [estimands.py:395](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/estimands.py:395) |
| §(e): missing comparison panels block FINAL, with the named HLA exception; purity inputs are checksum-verified before computation | [run_aggregation.py:195](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_aggregation.py:195), [:221](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_aggregation.py:221), [:656](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_aggregation.py:656) |
| §(e): kriging failures retain their error message, omit counts, and are counted in the table header | [run_susie_rss.R:1432](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/legacy/region_analysis/scripts/run_susie_rss.R:1432); [estimands.py:470](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/estimands.py:470); [run_aggregation.py:681](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_aggregation.py:681) |
| §§(k),(m): library SHA256 and package-record comparisons; environment lock included among frozen paths | [job_guard.py:214](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/job_guard.py:214), [:247](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/job_guard.py:247); [r4_lock_gate.py:53](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/r4_lock_gate.py:53) |
| §§(k),(l): QTL ABF-call errors become `none`; other fallback failures remain intended hard failures, subject to finding 1 | [run_coloc_pair_r4.R:418](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R:418); [run_qtl_group_r4.py:209](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/run_qtl_group_r4.py:209) |
| E7/§(l): revised legacy-rounding description | [estimands.py:500](/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/src/python/ta_r4/estimands.py:500) |

Validation used source tracing and read-only, in-memory reproductions. The full pytest/R suite was not run; pytest is unavailable in the active Python environment. No repository files were changed.
--- END CODEX OUTPUT ---

## Disposition (executor, 2026-12-04; everything below is NOT part of the review)

Run notes: codex-cli 0.166.0 (scratch prefix /gpfs_common/share01/clintonlab/ckclinto/tmp/codex-cli-0.166.0), model
`gpt-6.1-sol`, read-only sandbox, run from the repo root with PATH prefixed by /rs1/researchers/c/ckclinto/miniconda3/bin,
rc 0, 2026-12-04 09:54:08 → 09:58:57 EST, 156,732 tokens. (A first launch at 09:53 never started codex: the
executor's PATH prefix named a non-existent miniconda3 directory, so the `&&` chain stopped before the CLI ran; no
output was produced and no retry of the CLI was spent.) Reviewed checkout 5ec7e213 (DRAFT committed, sha256
b73b5ab7…f08d). The prompt is 15.8g's prefix (359 B) and suffix (35 B), byte-equal to `$Q8/codex_prompt.md` around its
extract, around the new extract (`ta_r4.extract_paste_block`, 45,930 B), plus two lines: the 21 paths under src,
config and tests changed since 1603b428, and "Review only the claims affected by the changes since commit 1603b428.";
nothing else. Raw files: `data/r4/tmp/w3f/q159/fo/codex_{prompt.md,prompt.sha256,out.md,err.log,rc.txt,start.txt,end.txt,head.txt}`;
builder `build_prompt_15_9b.py`, bank `bank_15_9b.py`, DRAFT fix `draft_fix_15_9b_Q.py`.

Labels: F1, F2 = the review's numbered findings; Q1 = the claim-table row whose assessment adds a qualification (rows
assessed only with "Supporting implementation" are not findings). Verdicts and dispositions as in the 15.9 review.
Each is verified at HEAD 5ec7e213 by the executor, by quote, not on the reviewer's say-so.

| # | Finding | Verified at HEAD (quote) | Verdict | Disposition |
|---|---|---|---|---|
| F1 | (k) "makes the job fail" for any other QTL fallback error is not guaranteed: a failed row returns None, an older row JSON is not removed, coverage checks file names only, and `main` never rejects `counts[None]` | run_qtl_group_r4.py run_row: `if fp.returncode != 0:` … `FALLBACK FAILED {rid}` … `return None` (also the method-none-other-reason, `FALLBACK SET MISMATCH`, `FALLBACK PRIORS MISMATCH` branches); the row JSON is written only at the end (`out = Path(odir) / f"{rid}.json"` … `os.replace(tmp, out)`), never removed first; `coverage(odir, expected_ids)` globs `{reg}__*.json`; `main`: `if missing or extra:` → `return 1`, else `return 0`. Snakemake rule `r4_qtl_group` declares only the done marker as output, so row JSONs of an earlier run survive a rerun. Repro (`$QB/revq_F1_main_repro.txt`): `run_group` stubbed to `({None: 1}, [], [])` → main rc 0, done `{"methods": {"null": 1}, "n_rows": 1}`. On a first run (no older JSON) the missing file makes coverage fail (rc 1). Sentence is in the approved Q-159REVWORD F5 passage | CONFIRMED (only when an earlier row JSON exists, i.e. a rerun into a non-empty output directory; behaviour predates 15.9b, 0ca16af9) | OPEN for Carter (needs code; the claim is approved wording): W3f159b_REV_F1_qtl_failed_row_rerun |
| F2 | (e)'s confirmatory block defines the A1 both-have-CS subset only by A3 method `coloc_susie`, but the code also requires a finite statistic in both arms before n_both / n_regions, so A1 `none` rows (e.g. `coloc_abf_error`) drop out | estimands.py `region_stat`: `if method == "none": return float("nan"), False`; `_both_mask`: `if ref.startswith(who): return p.ref_method == method`; `e1_paired_delta`: `p = p[p.x_stat.notna() & p.ref_stat.notna()]` before `"both_have_cs": p[p.both_have_cs]`; classifier `"n_both": int(len(sub)), "n_regions": int(sub.region_safe.nunique())`; decision_rules.yaml `A1_matched_vs_A3_1kg: "A3 method coloc_susie"`. DRAFT (k) executor sentence (c3e42237, outside every approved passage) already put early-exit and empty / non-finite `coloc.susie` `none` rows "excluded from the both-have-CS subset" but did not name the newer reasons; approved F5 passage: `none` rows "enter no estimate computed from posteriors" | PARTLY (code consistent with the DRAFT's existing exclusion rule; the rule's scope was not explicit for the new reasons or for the counts) | DRAFT fixed (outside approved passages; (k), after the drop-table sentence): "Every method `none` row, whatever its reason ((k)), has no region statistic, so it is outside the both-have-CS subset of every contrast and counts toward neither n_both nor n_regions." config/ta_r4 unchanged |
| Q1 | (k),(l) other QTL fallback failures remain hard failures "subject to finding 1" | as F1 | — | noted (same as F1) |

Other DRAFT fix (not a review finding; known omission): (m) commit list gains "9e7849b1 (requested and used priors on
every QTL_A3 / QTL_A2 row)" after 9ae2ad65 (with the 15.9 commits; the 15.9 I2 code fix of 15.9 review F1, already
named in Pre-Paste). Not in an approved passage.

Known Carter-decided items (W3f-carter-15-9b-followups-decided-2026-12-04.txt: E4 `none` rows as no-CS pair rows; QTL
qtl_susie_failed / qtl_dataset_invalid / too_few_snps as `none`, planned 15.9c; `no_kriging_error` SUMMARY note): not
raised by the review.

Reconciliation: 2 numbered findings + 1 qualification = 3 findings = 3 rows. DRAFT fixed 1 (F2); OPEN for Carter 1
(F1); noted 1 (Q1); rejected 0. 1 + 1 + 1 = 3. After the fixes every Q-158DISC, Q-159WORD and Q-159REVWORD passage and
the Q-158KW clause are present once by sha256 (`$QB/passages_15_9b_check.py`: PASSAGES OK), and test W2
(test_prelock_disclosure_15_9b), test W (test_prelock_disclosure_15_9) and test_amendment_text pass (24 passed, 2
skipped: FINAL / PUBLIC not yet written, W4b).
