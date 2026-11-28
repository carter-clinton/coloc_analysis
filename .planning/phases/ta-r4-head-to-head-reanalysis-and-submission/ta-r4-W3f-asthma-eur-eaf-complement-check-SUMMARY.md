---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.8f2
subsystem: ta-r4 W3f (Carter Q-158AEIW "Hold — do not insert": asthma EUR EAF complement check)
tags: [orientation, eaf-diagnostic, complement, 1000-genomes, indel-representation, exposure, names-only]
requires: [ta-r4-W3f-15-8-review-suite-and-close]
provides: [orientation_eaf.py complement-check functions (additive), per-row complement manifest, complement cross-tab, GBMI raw pin, Q-158EAFC question]
affects: [15.8g (HELD), any later DRAFT (c) sentence or correction plan]
tech-stack:
  added: []
  patterns: ["symmetric outlier verdict over >= 3 sources, reported beside a verdict that requires the independent source (1000G) to agree", "names-only pilot membership enforced by getParseData with NCs", "dry run on any node, record run on the pinned node class; byte-identical"]
key-files:
  created:
    - tests/ta_r4/test_asthma_eur_eaf_complement.py
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/asthma_eur_gbmi_raw_sha256.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_orientation_eaf_asthma_eur_complement.tsv
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_orientation_eaf_asthma_eur_complement_crosstab.tsv
  modified:
    - src/python/ta_r4/orientation_eaf.py
    - .planning/DECISIONS.md
    - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-PLAN.md
decisions:
  - "Q-158AEIW (Hold — do not insert) recorded in DEC-2026-11-27-ta-r4-asthma-eur-eaf-sentence-held; the 15.8f sentence is withdrawn; 15.8g held behind 15.8f2"
  - "Pre-fixed recommendation rule fired branch 2 (Treat as a data defect: plan a correction) for both the asthma and the t2d file; Carter decides at Q-158EAFC"
metrics:
  completed: 2026-11-27
  duration: "2026-11-27 10:39 - 19:40 EST (FULL 2h57m)"
---

# Phase ta-r4 Plan 15.8f2: asthma EUR EAF complement check Summary

All 376,093 joined asthma EUR rows of the 31 r4 windows now carry an EAF pattern against the EUR t2d, hypertension,
BMI and stroke files and 1000 Genomes EUR, a symmetric outlier verdict, the GBMI raw → GRCh38 → lifted → oriented chain,
the indel form, and exposure in production fit keys and pre-lock pilot fits (names only). Against t2d, 69 of 216,330
non-palindromic rows are complementary. Of the 60 with at least three sources, the asthma file is the outlier at 19
and the t2d file at 11 (18 and 11 with 1000G agreeing). None of the 69 rows is a credible-set member in any pilot fit.
The plan ends at the blocking Q-158EAFC STOP, and the executor wrote no reply.

## Commits

| Task | Commit | What |
|------|--------|------|
| 1 | 1ad84091 | AEIW reply + DEC; this PLAN; 15.8g depends_on + hold note; PLAN-INDEX |
| 1 | 4aeef4a5 | GBMI asthma EUR raw pin |
| 2 | 5cdc9262 | orientation_eaf.py (additive), tests D/E, both complement manifests |
| 3 | (records) | HANDOFF, STATE, LOG, PLAN-INDEX, this SUMMARY |

## Slurm jobs

2122206 raw pin (+NC) · 2122231 storage tests · 2122289 RED + manifests-parse NC (mis-built) · 2122302 identity,
manifests-parse NC (redo), driver keys (panel step failed: R bug) · 2122322 panel keys (parse check failed on
`mk_tab$fit`) · 2122357 parse check + NCs, pilot PC, pilot real · 2122489 dry build (any node) · 2122668 dry text ·
2122764 Task 1 verify · 2122468 build (cascadelake) · 2123720 green D/E · 2123721 test A · 2123970 NCs · 2124632 E-NC
failure lines · 2124637 Task 2 verify · 2124638 FULL · 2125646 check + checker NC.

## Results

- Identities: 225 / 216,105 non-palindromic rows with a t2d EAF equal the aggregate. The flipped > 0.2 split is
  complement 16 / other 3, and the 19 keys of <context> match one by one. Per-row manifest 1,070 rows equals
  per_row_selection. Palindromic 53,863 equals the independent recount.
- Findings: data/r4/tmp/w3f/q158/eafc_findings_15_8f2.txt. Recommendation (branch 2):
  data/r4/tmp/w3f/q158/eafc_recommendation_15_8f2.txt.
- Cross-tab sha256 531cfe77ccad8a05fd57e435f427f462776fe8293c20f1e992418e9148ddf433.
  Per-row sha256 cea895fc9b445bf511107a3068325aa78ad7b478c0458153281ceed579ef3ffc.
- Hypertension, BMI and stroke have no EAF at any joined indel, so for indels 1000G is the only third source.
- Tests: D 600 s and E 2.4 s green (Slurm 2123720). 12 of 12 NCs fail. Test A of 15.8f is green after the change.
- FULL (Slurm 2124638, c022n04, HEAD 5cdc9262, 2h57m, MaxRSS 89.6 GiB):
  2,770 = 2,717 P / 53 S / 0 F (full_15_8f2.xml, sha256 97cc7797…076e).
  check_15_8f2.py gives PASS vs full_15_7j.xml (2,694 + 74 + 2) and vs full_15_8f.xml (+2). The checker NC fails.

## Deviations from Plan

1. **[Measured fact vs planner note] A t2d EUR raw file exists.** It is data/raw/region_analysis/sumstats/t2d.EUR.raw.gz, 522,532,989 bytes.
   The plan expected none, and it is recorded as measured in reference_provenance and the LOG. Nothing in this plan reads it.
2. **[Rule 3] in_repeat signature.** The plan's `in_repeat(ref, alt, pos38, fasta, samtools)` has no chromosome.
   It is implemented as `in_repeat(ref, alt, chrom38, pos38, fasta, samtools)`. Helper functions were added, all
   additive: indel_forms, rowsets, per_row_index, complement_query_keys, exposure_data, complement_manifests. The
   complement_rows arguments are adapted to them.
3. **[Interpretation] Pilot fits use the panel each fit's JSON declares** (EUR_1kg_r4, legacy_repro/EUR, k2d_identity/EUR), not EUR_1kg_r4 for all.
   Resolved members count status ok and duplicate_row, since both carry one key: 169 + 49 of 218.
4. **[Interpretation] Variant sets** are the r4 catalog key AND (the key or its swap) in the fit panel's keys, as panel_keeps builds them.
5. **[Rule 1] A safe region id is used for the regions_r4.csv lookup.** `BMI_5q13.3` would otherwise miss. It is fixed before any run used it.
6. **The first manifests-parse NC was mis-built.** It renamed a header column, which the test does not check. It was redone with a non-hex sha256 character, which fails.
7. **An extra fit-symbol rule in the parse check flagged `mk_tab$fit`.** That is a 15.8e table column. The pilot script was changed to `mk_tab[["fit"]]`, and the check was not loosened.
8. **Job shape.** The pilot work ran in three jobs (an R `key` column bug, then the parse-check flag above). I lowered the
   cascadelake build's -t from 4h to 1h while it was queued, once the dry run had measured 10 min. Test A ran in its own
   job so that D/E kept the plan's -t = 2 × driver time. FULL MaxRSS was 89.6 GiB, close to the 96G request.
9. **Two tiny parses ran on the login node:** one R getParseData and one ast. All measurement and test runs used Slurm.

## Known Stubs

None. The DRAFT is not edited by design: 15.8g is HELD.

## New test ids

tests.ta_r4.test_asthma_eur_eaf_complement::test_asthma_eur_eaf_complement_manifests_rederive
tests.ta_r4.test_asthma_eur_eaf_complement::test_eaf_complement_rules_and_module_hygiene

## Declared spec updates

none

## Self-Check

PASSED: the 5 created/listed files exist; commits 1ad84091, 4aeef4a5 and 5cdc9262 exist; `git diff --numstat 02d11967 HEAD -- src`
is one line (607 / 0, orientation_eaf.py); the DRAFT is unchanged; no Q-158EAFC reply file exists.
