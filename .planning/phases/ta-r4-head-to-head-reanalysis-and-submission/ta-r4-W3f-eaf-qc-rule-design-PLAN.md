---
phase: ta-r4-head-to-head-reanalysis-and-submission
plan: 15.8f3
slug: W3f-eaf-qc-rule-design
type: execute
wave: 15.8f3
depends_on: ["ta-r4-W3f-asthma-eur-eaf-complement-check"]
gap_closure: true
files_modified:
  - .planning/DECISIONS.md                                                                                         # Q-158EAFC DEC
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-reply-2026-11-27.txt    # orchestrator-written, committed as received
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-as-shown-2026-11-27.txt # orchestrator-banked text Carter saw, committed as received
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-PLAN.md              # this plan, committed in Task 1
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-PLAN.md    # frontmatter depends_on + hold-note paragraph only
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_inputs_sha256.tsv                # new input pins
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158UKAF-reply-2026-11-27.txt     # orchestrator-written, committed as received
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/neale_ukb_variants_sha256.tsv           # Neale UKB round 2 variants pin
  - config/ta_r4/data_sources.yaml                                                                                  # two added entries: neale_ukb_round2_variants, grch37_fasta_hs37d5
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH-reply-2026-11-27.txt    # orchestrator-written, committed as received
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH2-reply-2026-11-27.txt   # orchestrator-written, committed as received
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt   # orchestrator-written, committed as received
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/grch37_fasta_hs37d5_sha256.tsv                  # hs37d5 pin
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_orientation_eaf_asthma_eur_grch37_addendum.tsv  # recorded GRCh37 addendum to 15.8f (15.8f manifests not rewritten)
  - src/python/ta_r4/eaf_qc_candidates.py                                                                           # NEW diagnostic module (no existing file edited)
  - tests/ta_r4/test_eaf_qc_candidates.py                                                                           # new; tests F and G
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_derived_sha256.tsv               # pins of the derived reference tables
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_removed.tsv
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_crosstab.tsv
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_fit_keys.tsv
  - .planning/HANDOFF.json
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md
  - .planning/STATE.md
  - .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-SUMMARY.md
autonomous: false
requirements:
  - REQ-OSF-PREREG
  - REQ-SNAKEMAKE-CI

must_haves:
  truths:
    - "Every gate of 15.8f2 Task 1 passes again (gate_157j.sh; gate_158.sh with the eleven QIDs through Q-158AEIW; gate_158r2.sh; gate_158a2.sh Q-158OR Q-158PAL Q-158EL; the tracked-file checks), and Q-158EAFC, added to gate_158.sh by full file name (`F[]`, question `sed`-copied from line 1), passes with sha256 290560519175a02fc0af28514d81a34cec72c8eb0b1d006d748f05236447ca7c and label `Treat as a data defect: plan a correction`; its `tail -n 1` == `Carter reply (verbatim, selected option): Treat as a data defect: plan a correction`; the two table sha256 values in its line 1 equal `sha256sum` of both 15.8f2 manifests and `$Q8/eafc_tables_15_8f2.sha256`; its three NCs exit 2; and Q-158UKAF, added the same way, passes with sha256 fe20dcbe3c36882edd169b5345a10b02916651fb26d8541808031383858a5e81, label `Neale lab UKB variants (Recommended)` and `tail -n 1` == `Carter reply (verbatim, selected option): Neale lab UKB variants (Recommended)`; its three NCs exit 2; and the 9-line Q-158BATCH file passes its own gate (sha256 bbb5b982ce37bb9e98058e691df33146b4ce1317bc4b4a7011d1bbc9ab012ed5; its four `Carter reply Q<n> (verbatim, selected option): …` lines each equal to the label of <question>; `tail -n 1` == the Q4 line), with three NCs exiting 2; Q-158BATCH2 is gated the same way (sha256 184c639a85fe35ca1a23f1d2e232b74c6ab42d6a49593414dd7d50c73e9494e4, a mismatch = STOP; its four reply lines and `tail -n 1`), three NCs exiting 2; Q-158BATCH3 likewise (sha256 d26fb8245e6fc8f9fbc30266c8a1d1ccde528f77dbc9830053011db0772b042b, a mismatch = STOP; its own block in gate_158batch.sh), three NCs exiting 2"
    - "DEC-2026-11-27-ta-r4-eaf-complement-correction-planned quotes the Q-158EAFC reply with `cat` between ```text fences, the extracted quote is `cmp`-equal to the reply file and the rest of DECISIONS.md is byte-equal to the pre copy; every number in it is read by script from the two 15.8f2 manifests (sha256 re-checked); it records that Carter chose from the orchestrator's chat summary (option labels identical to the file's; question text = that summary, not line 1 of the file) and pins and quotes that summary, W3f-carter-15-8-Q-158EAFC-as-shown-2026-11-27.txt (sha256 e5c10036472e962f7f4a39292f5022301e0432896cafa3bd6f79422c8455e852), with `cat` + `cmp` beside the reply file; and it states that Q-158EAFC may supersede the no-frequency-filter stance of Q-158PAL A / Q-158AEI (\"Disclose, no filter\"), decided at Q-158QC, while flipping by allele key (Q-158PAL A) stands and nothing in production changes until a rule is chosen and implemented; a second entry, DEC-2026-11-27-ta-r4-ukb-af-neale-download, quotes the Q-158UKAF reply (`cat` + `cmp`), records that its chosen option was shown labelled `(Recommended)` by the orchestrator, and authorizes exactly one download (the Neale lab UKB round 2 variants file) for the A3_ukb / A3_ukb_isect reference; a third entry, DEC-2026-11-27-ta-r4-q158batch, quotes the Q-158BATCH file (`cat` + `cmp`), records that Q1, Q2 and Q4 were shown with their chosen option labelled `(Recommended)` by the orchestrator, and records: one FULL at 15.8g (none in 15.8f3; 15.8f4 too if it only adds code), the hs37d5 download, both arm-scope options kept for Q-158QC, and that 15.8f4 drafts the disclosure sentence and has the single wording stop; a fourth entry, DEC-2026-11-27-ta-r4-q158batch2, quotes the Q-158BATCH2 file (`cat` + `cmp`; all four chosen options were shown labelled `(Recommended)`) and records: 15.8f4 applies the chosen rule by rewriting the oriented sumstats; under a C1 / C2 rule ambiguous palindromic SNVs are removed (measured here); Q-158QC offers only the 0.1 tolerance; kriging_rss is pre-registered as a post-lock diagnostic, reported and never used to drop variants, its clause drafted in 15.8f4; and the orchestrator's 2026-11-27 decisions (hs37d5 local decompress accepted as the same sequence; the Neale ETag is recorded, not a STOP; the 83-row identity stays a STOP; pre-lock pilot fits are not re-run after the correction; R2 is informational); a fifth entry, DEC-2026-11-27-ta-r4-q158batch3, quotes the Q-158BATCH3 file (`cat` + `cmp`) and records its four answers, that the C2 palindrome union (own test OR complement OR MAF window) is the orchestrator's reading of the BATCH2 wording, and the orchestrator's decisions for 15.8f4 (catalogs not rebuilt; targeted tests + its r4_heavy input test, 15.8g's FULL the single full check; its disclosure states the pre-lock pilot fits predate the correction)"
    - "15.8g's frontmatter depends_on == [\"ta-r4-W3f-15-8-review-suite-and-close\", \"ta-r4-W3f-asthma-eur-eaf-complement-check\", \"ta-r4-W3f-eaf-qc-rule-design\", \"ta-r4-W3f-eaf-qc-rule-implement\"] and its <hold_note> gains one dated paragraph; `git diff --numstat` of that file is 1 deletion and 1 + the paragraph's lines added; PLAN-INDEX has a 15.8f3 row, a 15.8f4 row `PLANNED; gated on Q-158QC` for ta-r4-W3f-eaf-qc-rule-implement-PLAN.md (the file exists; its own missing-sha STOP is kept), and the 15.8g row says it depends on both"
    - "Five candidate rules C1–C5 (with the C1/C2 scopes `ancestry` and `arm`) are implemented as functions of a row's EAF, a reference EAF, a source flag or a multi-source EAF map only: no trait, ancestry, file or region argument and no trait or ancestry string in their bodies (ast check), and applied by one code path to every one of the 8 r4 oriented sumstats inputs read from sumstats_r4_sha256.tsv (asserted 8); a permutation check (each input's rows re-labelled as every other trait) gives byte-identical removal sets; C3 and C4 also report per input whether they CAN act (source flag present; ≥ 3 sources), so a rule that is trait-agnostic in form but acts on few inputs is shown as such; every candidate also reports the production arms whose variant inputs it changes (`acts on <n> of 8 production arms; <arms> unchanged`), because only input-level rules (C1/C2 ancestry scope, C3, C4, C5) keep the arms on identical variant inputs and an arm-scope rule turns the LD-reference contrast into a QC contrast (stated in the LOG and the question)"
    - "The reference allele frequency of every arm is measured and recorded (cross-tab table reference_af_source): A3_1kg / A3_1kg_isect = plink 1.90b6.21 `--freq counts` on the 489-sample 1000G EUR bfiles the panels were built from (ref_1000G_EUR_plink_sha256.tsv); A2_identity = the matched A3_1kg values (its payload has no genotypes); A3_ukb / A3_ukb_isect = `ukb_neale`: the Neale lab UK Biobank round 2 variants.tsv.bgz (downloaded once in Task 1 step 5, pinned in manifests/neale_ukb_variants_sha256.tsv, symlinked as data/r4/inputs/neale_ukb_round2/variants.tsv.bgz, registered in data_sources.yaml), joined by its chr:pos:ref:alt (GRCh37, verified) with AF of the alt allele = AC / (2 · n_called) (the allele verified from the file's own columns and any README found, and recorded); it is an approximation, since the Neale sample (n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release description, cited, not measured)) is not the 337k unrelated white-British UKB LD panel sample (per Weissbrod et al. 2020 / PolyFun, the panel manifest's source, cited, not measured) and no panel AF exists to check against, so the plan reports instead its coverage of the UKB arms' variant sets (exact / swapped / ambiguous / missing) and its agreement with 1000G EUR_AF on shared SNVs (median |Δ|, share > 0.1); the recorded search `$Q8/ukb_af_search_15_8f3.txt` (every command, root, depth, rc, hit) is a record only, never a STOP; AFR661_A3 / AFR661_A2 and AFR504_A3 = plink `--freq counts` on the pinned 1000G Phase 3 VCF windows with AFR661.samples / AFR504.samples and the panel's own variant filters minus `--maf`; ancestry scope = 1000G Phase 3 VCF INFO EUR_AF (503) / AFR_AF (661), exact allele key as `orientation_eaf.onekg_eaf`; for eur489 / afr661 / afr504, every panel variant key (readRDS(panel)$variants only) is present in its arm's frequency table (else STOP); for ukb_neale, coverage is measured, not gated; and AFR661 plink frequencies agree with VCF AFR_AF to its 4-decimal rounding (|Δ| ≤ 0.00005 + 1e-12 at every panel SNV, else STOP; the distribution of |Δ| reported)"
    - "hs37d5 (the GRCh37 reference the 1000G VCF headers name) is downloaded once (Q-158BATCH Q2), pinned, symlinked as data/r4/inputs/grch37_fasta and registered; all 25 primary contigs (1–22, X, Y, MT) have the length the pinned 1000G VCF `##contig` header gives (read, not typed; any difference = STOP); GRCh37 bases are re-decided from it for every 15.8f flipped / control row that was GRCh37-undetermined (count read from the 15.8f manifests and compared with the brief's 6 + 617) and in_repeat_grch37 is computed for every indel of all 8 inputs; the 15.8f result is reported as a recorded addendum manifest, the 15.8f manifests are not rewritten; the findings state explicitly whether the re-decided bases change any 15.8f2 verdict, K or the 15.8f2 branch-2 repeat condition; HANDOFF W3f158_asthma_eur_grch37_fasta is closed"
    - "For each candidate × scope (primary tolerance, plus C1/C4 at 0.05 and 0.15 and C2 at 0.10/0.15/0.25/0.30 as counts) the measurement reports, with every n beside its denominator: rows removed per input × region × class (SNV / indel / palindromic_SNV) × group (flipped / unflipped) × in_repeat; removals per production fit key (all fit_keys(), 815 read not typed) from its reconstructed pre-LD subset and post-LD variant set; every bound crossing (CAP = commands.SUSIE_MAX_VARIANTS, n == 0, and min_ld_overlap / min_ld_coverage / min_ld_min_use read from each arm's policy file) in either direction; the overlap, key by key, with the 15.8f2 sets (69 complement_t2d, 19 / 11 outlier, 18 / 11 outlier with 1000G, the known rows K); contradicted removals (the removed row's ≥ 3-source verdict is all_agree or another source's outlier); unverifiable removals (removed rows with fewer than 3 sources in c4_eafs); arm invariance on every same-ancestry arm pair's shared variant set; for C1 / C2 at ancestry scope, the removals and unverifiable rows within the A3_ukb and A3_ukb_isect variant sets and the share of those sets with no exact 1000G EUR match; palindromic SNVs treated as 15.8f2 did (kept, rules and verdicts computed, reported only as their own class and never folded into the non-palindromic headline counts, K, R1 or R4; for C1 / C2 the palindrome rule of Q-158BATCH2 Q2 is measured per trait × ancestry and per fit key, separately, and is part of what each C1 / C2 option removes)"
    - "Identities, each a STOP if it fails: the reconstructed n_variants_pre_ld and n_variants equal w3f_fit_eligibility.tsv for every measured row (83, read); C4 on asthma EUR equals, key by key, the 15.8f2 per-row rows with verdict_with_1kg == asthma_outlier; C4 on t2d EUR restricted to keys of the asthma join equals the rows with verdict_with_1kg == t2d_outlier; the EUR panel keys of the 145 EUR panels equal $Q8/eafc_panel_keys_15_8f2.tsv per panel; the reconstructed variant-set membership of the K rows equals the 15.8f2 n_prod_variant_sets columns; |K_asthma| and |K_t2d| equal the counts in $Q8/eafc_recommendation_15_8f2.txt; every identity is a module function taking its reference files by path (`identity_checks`), so an NC on a scratch copy (one measured n_variants changed; one 15.8f2 verdict_with_1kg changed) is seen to fail that named check and no other; the fit-key counts reuse measure_fit_eligibility's helpers (fit_keys, _manifest, _panel_rows / panel_n_var, pinned_inputs, eligible, CAP) rather than re-implementing them"
    - "No fit is run and no fit object, PIP, LD matrix or result file is read; panels are read as readRDS(panel)$variants only (getParseData check: no `$R` / `[[\"R\"]]` access; NC seen to fail); susieR kriging_rss / estimate_s_rss are NOT run here (pre-registered as a post-lock diagnostic per Q-158BATCH2 Q4, clause drafted in 15.8f4; they read z with the LD matrix; this plan treats that as a result-equivalent read pre-lock); the only pilot-fit information used is the names-only $Q8/eafc_pilot_members_15_8f2.tsv (sha256 57e1d9a1…a932), counted by a separate scratch script into the LOG only: never in the manifests, the findings, the question line or the conditions rule"
    - "Three committed manifests in house format (line 1 column header, tab, no comment line, no sha256 column): eaf_qc_candidates_removed.tsv, eaf_qc_candidates_crosstab.tsv (table, candidate, scope, input, region_safe, class, stratum, value, n, denominator; values in each block sum to the denominator), eaf_qc_candidates_fit_keys.tsv (one row per fit key × candidate × scope); four pin manifests in house reference format (`rel_path\\tsize_bytes\\tsha256\\tsource`): eaf_qc_inputs_sha256.tsv, eaf_qc_derived_sha256.tsv, neale_ukb_variants_sha256.tsv and grch37_fasta_hs37d5_sha256.tsv; and the GRCh37 addendum manifest sumstats_r4_orientation_eaf_asthma_eur_grch37_addendum.tsv"
    - "src change is one new file: `git diff --numstat <start> HEAD -- src` is exactly one line, src/python/ta_r4/eaf_qc_candidates.py, 0 deletions; orientation_eaf.py and every other src file byte-unchanged; nothing in src, workflow, Snakefile* or config references the new module; it imports constants from orientation_eaf (AGREE_TOL, COMPLEMENT_TOL, DELTA_MIN, SENSITIVITY_TOLS) and never redefines them"
    - "Tests F (r4_heavy) and G (quick) are RED before the code, GREEN in one dedicated sbatch run (cascadelake; junit parsed); every NC (in-place mutation, restored by copy, sha256-equal after; PYTHONDONTWRITEBYTECODE=1) makes its test fail; 15.8f2's tests D and E still pass"
    - "No FULL in 15.8f3: FULL is deferred to 15.8g per Q-158BATCH Q1 (stated in this plan, the LOG and the SUMMARY). Instead one targeted run under Slurm (cascadelake, --mem=128G, -t from measured times) of: the 2 new ids; every test file that imports or reads anything this plan touches (selected by script from `git grep -l` over tests/ for orientation_eaf, measure_fit_eligibility, data_sources.yaml, eaf_qc_candidates, fetch_verified, grch37 / hs37d5, neale, and the manifests it adds, plus test_storage_on_rs1.py (test_manifests_parse) and test_live_pins.py; the list recorded before any edit); the QUICK tier (`tests/ta_r4 -m 'not r4_heavy'`) and PINS (tests/m3/test_source_freeze_pins.py). Reconciled per id against the same ids in full_15_8f2.xml: the collected id set equals the set collected by the same selection at the start SHA plus exactly the 2 new ids (0 removed); the 2 new ids pass; 0 outcome changes on every other id. The SUMMARY keeps `## New test ids` and `## Declared spec updates` so 15.8g's one FULL can union them"
    - "The findings and conditions lines are written by `$Q8/eafqc_text_15_8f3.py` from the committed manifests with the rule of <question>, fixed here before measurement; the conditions line lists every candidate meeting R1, R3 and R4 (R2 crossings listed for every candidate, informational), unranked, with its counts (no candidate is picked: the priority order is Carter's call); the plan ends at the blocking STOP Q-158QC: options `Hold` first, none labelled Recommended; the orchestrator writes the reply and states its sha256; the executor never writes or answers it"
    - "No production change: no sumstats re-write, catalog, panel, fit, config (except the two added data_sources.yaml entries) or DRAFT edit; two downloads only (the pinned Neale file and the pinned hs37d5 FASTA); decision_rules.yaml locked: false; n_regions_min 7; no push, OSF, fit or W4a-T3 lock; Slurm only, except the two login-node fetches of Task 1 steps 5 and 6 (compute nodes cannot reach the hosts, 15.7h); explicit paths only in every commit"
    - "Off-catalog rows (Q-158BATCH3 Q2, `Apply to them too`): every window row of each input outside the r4 catalog (row_class absent; the A1 all-variants table reads them) gets every candidate applied, and its removals are measured per candidate × scope × trait × ancestry × region in their own block (`removed_off_catalog`), reported in the findings and line 1, so the counts Carter sees cover everything the rule removes from the files; palindromic SNVs are already excluded from every fit by the allele-aware join (run_susie_rss.R:186-300, `dropped_palindromic`), so for C1 / C2 the palindrome rule changes the files and each fit key's pre-LD subset / coverage only: the palindromic (fit key, variant) count is asserted 0 and palindromic removals are reported as subset / coverage only, split complementary / MAF-ambiguous / C2-only / both"
  artifacts:
    - path: "src/python/ta_r4/eaf_qc_candidates.py"
      provides: "candidate rule functions, reference-frequency readers, per-fit-key reconstruction, manifests renderers"
      exports: ["C2_SENSITIVITY", "PALINDROME_MAF_MIN", "palindrome_ambiguous", "c1_remove_palindromic", "c2_remove_palindromic", "CANDIDATES", "SCOPES", "ARM_REFERENCE", "ref_eaf", "c1_remove", "c2_remove", "c3_remove", "c4_remove", "c4_eafs", "contradicted", "plink_freq_table", "vcf_pop_af_window", "neale_freq_table", "input_rows", "fit_key_sets", "bounds", "identity_checks", "candidate_manifests", "render_removed", "render_crosstab", "render_fit_keys"]
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_removed.tsv"
      provides: "every input row removed by at least one candidate at any measured tolerance, with its flags, references and 15.8f2 set memberships (no pilot column)"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_crosstab.tsv"
      provides: "counts with denominators over all input rows"
    - path: ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_fit_keys.tsv"
      provides: "per production fit key: counts before / after each candidate and every bound crossing"
    - path: "tests/ta_r4/test_eaf_qc_candidates.py"
      provides: "tests F and G"
  key_links:
    - from: "tests/ta_r4/test_eaf_qc_candidates.py"
      to: "src/python/ta_r4/eaf_qc_candidates.py"
      via: "import; byte rebuild of the three candidate manifests"
      pattern: "from ta_r4 import eaf_qc_candidates"
    - from: "src/python/ta_r4/eaf_qc_candidates.py"
      to: "src/python/ta_r4/orientation_eaf.py"
      via: "import of the pinned tolerances, eaf_pattern, verdict, verdict_with_1kg, onekg_eaf, grch38_rows, in_repeat"
      pattern: "from ta_r4 import orientation_eaf"
    - from: "Q-158QC question line"
      to: "manifests/eaf_qc_candidates_crosstab.tsv"
      via: "every number filled by script; sha256 of all three manifests stated"
      pattern: "Q-158QC"
---

<objective>
Carter answered Q-158EAFC `Treat as a data defect: plan a correction`. Record that, then design and MEASURE candidate
allele-frequency QC rules, each applied identically to all 8 r4 sumstats inputs, so that Carter can choose one at
Q-158QC knowing what each removes, from which fits, whether any fit changes eligibility, whether it removes the rows
15.8f2 found and whether it removes rows that the other sources support. Measurement only: no rule is applied. A later
plan (15.8f4, ta-r4-W3f-eaf-qc-rule-implement) implements the rule he picks; 15.8g waits on both.
Output: EAFC DEC; 15.8g held behind 15.8f3 and 15.8f4; input and derived-table pins; a new diagnostic module; three
manifests; the hs37d5 pin and the GRCh37 addendum; tests F and G with NCs; a targeted run reconciled (FULL deferred to
15.8g, Q-158BATCH Q1); records; the Q-158QC question. No push.
</objective>

<execution_context>
@$HOME/.claude/get-shit-done/workflows/execute-plan.md
@$HOME/.claude/get-shit-done/templates/summary.md
</execution_context>

<question>
All replies gated in 15.8f2 are re-gated exactly as there (Q-157J; the 2026-11-25 replies; Q-158R2, Q-158OR, Q-158PAL,
Q-158EL; Q-158DIG … Q-158AEIM; Q-158AEIW, tracked since 1ad84091).

Q-158EAFC (answered; gated and recorded here):
| QID | file | sha256 | label | tracked |
|---|---|---|---|---|
| Q-158EAFC | `W3f-carter-15-8-Q-158EAFC-reply-2026-11-27.txt` | `290560519175a02fc0af28514d81a34cec72c8eb0b1d006d748f05236447ca7c` | `Treat as a data defect: plan a correction` | untracked; committed in Task 1 step 3 |
Its question text = line 1 after `Question Q-158EAFC (2026-11-27): `, copied by `sed`, never retyped. Its last line is
asserted with `tail -n 1`. Carter chose from the orchestrator's chat summary: its option labels were identical to the
file's, and the question text he read was that summary, not line 1 of the file. The orchestrator banked that text as
`W3f-carter-15-8-Q-158EAFC-as-shown-2026-11-27.txt` (phase dir, untracked, sha256
`e5c10036472e962f7f4a39292f5022301e0432896cafa3bd6f79422c8455e852`). The reply file is the gated record; the as-shown
file is pinned by sha256, quoted beside it in the DEC (`cat` + `cmp`) and committed with the DEC.

Q-158UKAF (answered 2026-11-27, after this plan was written; gated and recorded here):
| QID | file | sha256 | label | tracked |
|---|---|---|---|---|
| Q-158UKAF | `W3f-carter-15-8-Q-158UKAF-reply-2026-11-27.txt` | `fe20dcbe3c36882edd169b5345a10b02916651fb26d8541808031383858a5e81` | `Neale lab UKB variants (Recommended)` | untracked; committed in Task 1 step 3 |
Its question text = line 1 after `Question Q-158UKAF (2026-11-27): `, copied by `sed`. Carter asked for UKB's own allele
frequencies so each arm is checked against its own panel's population; the option he chose was shown labelled
`(Recommended)` by the orchestrator (recorded in its DEC, not repeated in Q-158QC).

Q-158BATCH (answered 2026-11-27; four questions in one 9-line file; gated by its own block, not gate_reply.py, whose
two-line format it does not have):
| QID | file | sha256 | tracked |
|---|---|---|---|
| Q-158BATCH | `W3f-carter-15-8-Q-158BATCH-reply-2026-11-27.txt` | `bbb5b982ce37bb9e98058e691df33146b4ce1317bc4b4a7011d1bbc9ab012ed5` | untracked; committed in Task 1 step 3 |
Labels (each asserted as the whole line `Carter reply Q<n> (verbatim, selected option): <label>`): Q1 `One FULL at 15.8g
(Recommended)`; Q2 `Download hs37d5 now (Recommended)`; Q3 `Keep both, decide at Q-158QC`; Q4 `Draft it in 15.8f4
(Recommended)`; `tail -n 1` == the Q4 line. Effects here: Q1 → no FULL (targeted run, Task 3); Q2 → hs37d5 (Task 1 step
6, Task 2); Q3 → no change (both arm-scope options stay); Q4 → no change here; the records say 15.8f4 drafts the
disclosure sentence from the measured numbers and has the single wording stop.

Q-158BATCH2 (answered 2026-11-27; 9-line file; gated by the same script as Q-158BATCH):
| QID | file | sha256 | tracked |
|---|---|---|---|
| Q-158BATCH2 | `W3f-carter-15-8-Q-158BATCH2-reply-2026-11-27.txt` | `184c639a85fe35ca1a23f1d2e232b74c6ab42d6a49593414dd7d50c73e9494e4` | untracked; committed in Task 1 step 3 |
A sha256 mismatch is STOP. Reply lines (each asserted as the whole line `Carter reply Q<n> (verbatim, selected option):
<label>`, the label copied from the file by `sed` and compared with these, byte for byte): Q1 `Rewrite oriented
sumstats (Recommended)`; Q2 `Remove ambiguous ones (Recommended) — remove palindromic SNVs whose frequency is complementary to the reference or whose MAF is 0.4-0.6` (the dash is U+2014); Q3 `Offer only 0.1 (Recommended)`; Q4 `Pre-register as
diagnostic (Recommended)`; `tail -n 1` == the Q4 line. Effects here: Q1 → recorded only (15.8f4 rewrites the oriented
sumstats); Q2 → the palindrome handling of C1 / C2 is measured (<context>) and is part of what each C1 / C2 option
removes; Q3 → each option is the 0.1 tolerance only (C2 at 0.2), sensitivity stays as context; Q4 → recorded only
(15.8f4 drafts the post-lock diagnostic clause).

Q-158BATCH3 (answered 2026-11-27; 9-line file; gated by the same script, its own block):
| QID | file | sha256 | tracked |
|---|---|---|---|
| Q-158BATCH3 | `W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt` | `d26fb8245e6fc8f9fbc30266c8a1d1ccde528f77dbc9830053011db0772b042b` | untracked; committed in Task 1 step 3 |
A sha256 mismatch is STOP. Reply lines (whole-line asserts, labels copied by `sed` and compared byte for byte): Q1 `Keep
it, MAF from reference (Recommended)`; Q2 `Apply to them too (Recommended)`; Q3 `Their arm's filtered copy
(Recommended)`; Q4 `Plan the code fix`; `tail -n 1` == the Q4 line. Q1 was asked after Carter was told palindromic
SNVs are already out of every fit by the allele-aware join. Effects here: Q1 → the palindrome rule stands with MAF from
the scope's reference; its counts are split complementary / MAF-ambiguous / C2-only / both and shown as "no fit
changes; files and subset/coverage only"; the C2 union (own test OR complement OR MAF window) is recorded as the
orchestrator's reading of the BATCH2 wording; Q2 → off-catalog removals are measured (<context>) and shown; Q3 (A1 and
QTL secondaries read their fit arm's filtered copy under an arm-scope rule) and Q4 (a min-LD crossing → 15.8f4 plans the
code fix) → recorded only, 15.8f4's concern.

Q-158QC (this plan's question, asked at the Task 4 STOP). Reply file, exactly two lines:
- line 1: `Question Q-158QC (<YYYY-MM-DD>): ` + the body. The executor writes ONLY the body to
  `$Q8/eafqc_question_15_8f3.txt` (no prefix, no date); the orchestrator prepends `Question Q-158QC (<its date>): `
  when it writes the reply, and 15.8f4 compares line 1 from after that prefix (chosen: option 1 of the checker's B5; no
  date has to match). Body: `allele-frequency QC rule for the 8 r4 sumstats inputs (15.8f3), measured
  after your Q-158EAFC answer. <$Q8/eafqc_findings_15_8f3.txt, verbatim> <$Q8/eafqc_recommendation_15_8f3.txt,
  verbatim> Arm-scope rules act on every production arm, but each arm is checked against a different reference population (1000 Genomes EUR 489 for the 1kg and identity EUR arms, the Neale lab UK Biobank frequencies (n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release description, cited, not measured) for the UKB arms, 1000 Genomes AFR661 or AFR504 for the AFR arms), so they give the arms different variant inputs and turn the LD-reference contrast into a QC contrast; only input-level rules (C1 ancestry scope, C2 ancestry scope, C3, C4, C5) keep every arm on identical variant inputs. Palindromic SNVs are already excluded from every fit by the allele-aware
  join; the C1 / C2 palindrome rule changes the rewritten files and each window's subset / coverage count only (no fit
  changes). The counts include window rows outside the catalog (read by the A1 all-variants table), shown separately.
  Under any C1–C4 rule, the QTL_A3/QTL_A2 and production fits read the filtered inputs while QTL_legacy and the legacy
  route stay unfiltered, so E7 and the frozen-vs-current comparisons include the QC removals as an additional source of
  change; C5 changes nothing.
  kriging_rss is not run before the lock; it is pre-registered as a post-lock diagnostic, never used to drop variants. Which rule? Tables: <the three candidate manifests, each `path sha256 <…>`, from $Q8/eafqc_tables_15_8f3.sha256>`
- line 2: `Carter reply (verbatim, selected option): <label>`, or for Other `Carter reply (verbatim): <text>`
  (gate_reply.py free-text form; Task 1 re-runs its dry run on a scratch reply, accept rc 0, mismatch rc 2).
Options, in this order (yolo / auto-advance selects the FIRST option at a blocking gate, so the first is non-approving):
`Hold` / `C1 ancestry scope` / `C1 arm scope (each arm against its own panel's population; arms get different variant inputs)` / `C2 ancestry scope` /
`C2 arm scope (each arm against its own panel's population; arms get different variant inputs)` / `C3` / `C4` / `C5 (no filter, disclose only)` / `Other`. No
option is labelled Recommended. Each label means the candidate as defined in <context> at the primary tolerance (0.1;
C2 at 0.2), the only tolerance offered (Q-158BATCH2 Q3); the 0.05 / 0.15 counts are context; a combination is `Other`.
Each C1 / C2 option's counts include its palindrome rule (Q-158BATCH2 Q2); the labels stay byte-identical. The orchestrator shows Carter line 1 itself, not a summary, so line 1
must stand alone.

Findings (`$Q8/eafqc_findings_15_8f3.txt`, one line, by script from the three manifests; numbers never typed; every
numerator with its denominator; zeros printed; forbidden words asserted absent: because, error(s), mislabel(l)ed,
wrong, mistake, cause(s/d), due, lead(s), Recommended, pilot, credible). Per candidate × scope, in the option order,
non-palindromic rows: `<label>: removes <r> of <R> input rows (<r_in> of <I> inputs touched; <r_ind> indels, <r_rep> in
a repeat), <v> (fit key, variant) pairs from <k> of <K> production fit keys; bound crossings <b> (<list
key:bound:direction or none>); known rows removed <k1> of <k1_n> (row, fit key) pairs; contradicted removals in
production variant sets <c>; unverifiable removals (fewer than 3 sources) <u> of <r>; arm pairs differing <d> of <D>;
acts on <a> of 8 inputs (<no-reference rows> rows without a reference) and on <m> of 8 production arms (<arms or none>
unchanged); palindromic SNVs, reported apart: removes <r_pal> of <R_pal>, unverifiable <u_pal>.` For C1 / C2 at each
scope the palindromic clause is instead the palindrome rule of <context> (Q-158BATCH2 Q2): `palindromic SNVs removed
under this rule (no fit changes; files and subset/coverage only): <r_pal> of <R_pal> (complementary <a>, MAF 0.4–0.6
<b>, C2-only <c2>, both <c>; C2-only is 0 for C1), lowering the pre-LD subset of <k_pal> fit keys; no reference
(unverifiable, kept) <u_pal>; by input <trait ancestry: n of N; …>.` Every candidate then gets `outside the catalog
(A1 all-variants rows): removes <o> of <O> window rows (<o_pal> palindromic); by input <trait ancestry: n of N; …>; in
total this rule removes <r + r_pal + o> rows from the files and <v> (fit key, variant) pairs.` followed by two
clauses (C1 / C2 ancestry scope also get `within the A3_ukb / A3_ukb_isect variant sets: removes <x> / <x'> of <X> /
<X'>, unverifiable <y> / <y'>; <z> / <z'> of them have no exact 1000 Genomes EUR match`), then `UK Biobank reference
(Neale lab, n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release description, cited, not measured; not the
337k panel sample, per Weissbrod et al. 2020 / PolyFun, cited, not measured): covers <c> of <C> UKB-arm variant-set rows exactly, <s>
swapped, <m> missing; against 1000 Genomes EUR_AF on <n> shared SNVs median |Δ| <med>, <q> above 0.1.`,
`GRCh37 reference (hs37d5): <d> of <D> 15.8f rows that were GRCh37-undetermined now decided (<t> REF differs, <f>
REF matches); in_repeat_grch37 decided for <i> of <I> indels of the 8 inputs; 15.8f2 verdicts <unchanged | changed at
<n> rows>, K <unchanged | changed>, the 15.8f2 branch-2 repeat condition <unchanged | changed: …> (verdicts and K read
no reference bases; recomputed, not assumed).`,
`Bounds verified against the R measurement at <83> of <815> keys (the others are reconstructed).` and
`Reference frequencies per arm: <arm>: <source> for each production arm.` (both counts read, never typed).

Conditions line (`$Q8/eafqc_recommendation_15_8f3.txt`, one line; rule fixed here before measurement; the executor logs
every count it used, including the unverifiable removals per candidate, to the R-log `$Q8/eafqc_text_15_8f3.log`;
Carter decides, and the priority among qualifying candidates is his call).
Definitions: K = the (row, production fit key) pairs counted as n_Sv in 15.8f2 (S ∈ {asthma, t2d}; the asthma and t2d
EUR outlier rows with 1000 Genomes agreeing whose key is in a variant set of a production fit key of S's trait), re-derived
from the 15.8f2 per-row manifest by the selection of `$Q8/eafc_text_15_8f2.py` and asserted equal in row count to the
two n_Sv values printed in `$Q8/eafc_recommendation_15_8f2.txt`. For a candidate X at its primary tolerance
(non-palindromic rows, as 15.8f2):
- R1 known rows: X removes every pair in K (the row from that fit key's variant set);
- R2 bounds (informational, orchestrator 2026-11-27: listed for every candidate, never a qualifying condition): the
  production fit keys that cross any bound, in either direction, after everything the rule removes (palindromic rows
  included for C1 / C2);
- R3 arm invariance: for every pair of production arms of one ancestry and every (trait, region), the removal sets
  restricted to the intersection of the two variant sets are equal;
- R4 no contradicted removal: no removed row in any production variant set has a ≥ 3-source verdict (c4_eafs, primary
  tolerance) of `all_agree` or `<source>_outlier` with source ≠ the input itself.
Line (candidates C1 ancestry scope, C1 arm scope, C2 ancestry scope, C2 arm scope, C3, C4, C5 evaluated; listed in the
option order, which is not a ranking):
- If at least one meets R1, R3 and R4 → `Meeting R1 known rows, R3 arm invariance and R4 no contradicted removal,
  unranked: <label> (removes <r + r_pal + o> file rows incl. <r_pal> palindromic and <o> off-catalog, <v> (fit key,
  variant) pairs,
  unverifiable <u>, R2 keys crossing <b>); … for EVERY qualifying candidate. Not meeting them: <label> (R1
  <removed>/<|K|>, R3 <pairs differing>, R4 <contradicted>, unverifiable <u>, R2 keys crossing <b>); … for every other
  candidate.`
- If none does → `No candidate meets R1, R3 and R4: <label> (R1 …, R3 …, R4 …, unverifiable <u>, R2 keys crossing <b>);
  … for every candidate.`
R3 is evaluated on the fit variant sets (palindromes never enter them); R2 on everything the rule removes from each
fit key's pre-LD subset (palindromic rows included for C1 / C2); R1 and R4 on non-palindromic rows, as 15.8f2.
No candidate is picked or ordered by this line; the executor makes no recommendation. C5 cannot meet R1 while |K| > 0
(stated by its counts). Pilot credible-set membership is never an input to the line.
The ORCHESTRATOR writes the reply byte-for-byte as `W3f-carter-15-8-Q-158QC-reply-<YYYY-MM-DD>.txt` and states its sha256
in the next resume message. The executor never writes, answers or edits it.
</question>

<context>
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-asthma-eur-eaf-complement-check-PLAN.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-asthma-eur-eaf-complement-check-SUMMARY.md
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-reply-2026-11-27.txt
@.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-sumstats-orientation-eligibility-and-draft-SUMMARY.md
@data/r4/tmp/w3f/q158/eafc_findings_15_8f2.txt
@data/r4/tmp/w3f/q158/eafc_text_15_8f2.py
@data/r4/tmp/w3f/q158/eafc_panels_15_8f2.R

`$Q8` = data/r4/tmp/w3f/q158; `PY=/rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11`;
`RSCRIPT=/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript`; `BIN=/rs1/researchers/c/ckclinto/conda_envs/hlp_haplogroups/bin`
(tabix, samtools, as test_asthma_eur_eaf_disclosure.py); `PLINK=/rs1/researchers/c/ckclinto/conda_envs/smk_job_envs/ta_r4/55c377a7e8fce799d92381bcc5138d7f_/bin/plink`
(`--version` == `PLINK v1.90b6.21 64-bit (19 Oct 2020)`, the version in every panel build log; its sha256 goes to the
LOG). Start SHA b031935a expected (`git rev-parse HEAD > $Q8/start_15_8f3.txt`; if HEAD differs, record it and check that
`git diff --name-only b031935a HEAD` touches none of this plan's inputs, else STOP).

**Standing rules:** 15.8 shared protocol (15.8a `<protocol>`, ta-r4-W3f-collector-drop-audit-PLAN.md); memories
feedback_a_test_must_discriminate_between_hypotheses (R4 contradicted removals; the 1000G-outlier indels as a control),
feedback_aggregate_agreement_hides_component_errors (K, the C4 identities and the 83 measured fit keys checked one by
one), feedback_green_assertion_needs_a_negative_control, feedback_negative_control_defeated_by_bytecode_cache,
feedback_gsd_automode_bypasses_blocking_fire_gates (QC option order), feedback_a_count_is_a_claim_scope_and_reconcile,
feedback_grep_gate_matches_text_not_meaning (ast / exit code pins), feedback_fix_the_producer_not_just_the_consumer (no
consumer edit here at all), feedback_slurm_not_lsf (`sbatch -p compute -A clintonlab_cpu -q normal -t …`, RSCRIPT absolute).

**Measured in 15.8f2 (read from its manifests; sha256 cea895fc…3ffc per-row, 531cfe77…f433 cross-tab).** Against t2d
EUR 69 of 216,330 joined asthma EUR rows are complementary. Of the 60 with ≥ 3 sources the asthma file is the outlier at
19 and t2d at 11 (18 and 11 with 1000G agreeing). In production variant sets: 10 asthma rows (in 18 asthma EUR fit
keys; 7 of the 10 indels in a repeat; the 3 SNVs rs2235425, rs6475608, rs2349730 have GBMI is_diff_AF_gnomAD set) and 2
t2d rows (rs132666, 6:82871839; in 10 fit keys). 0 are pilot credible-set members. All 19 asthma-outlier rows equal the
GBMI raw file. Caveats carried into this plan: hypertension, BMI and stroke have no EAF at any joined indel (for EUR
indels the sources are asthma, t2d and 1000G only); 1000G itself is the outlier at 48 of 25,056 unflipped asthma-join
indels (cross-tab `verdict`, unflipped, indel, 1kg_outlier); EAF cannot show which allele BETA refers to, so every rule
here is a frequency rule and the question says frequency, never effect.

**Planner facts to be measured, not assumed (Task 2 STOPs if any is false):** the 8 inputs are the `.r4_oriented.`
rows of sumstats_r4_sha256.tsv (asthma, t2d, stroke × EUR, AFR; hypertension, bmi EUR); fit_keys() = 815 (EUR 29
regions × 5 traits × 5 arms; AFR 10 × 3 × 3); w3f_fit_eligibility.tsv has 83 measured rows, 13 with eligible false, and
measured n_variants just around the cap (15,718 and 15,832 eligible; 16,841 … 22,217 not); the EUR_1kg_r4 panel bim
files carry no indel (planner: APOE_19q13, 0 of 7,734), so the 7 repeat indels of K sit in UKB-arm variant sets only;
UKB tile .gz header is `rsid chromosome position allele1 allele2` (planner: one tile; recorded by the Task 2 step 3
search); the Neale file answers HTTP 200 at
https://broad-ukb-sumstats-us-east-1.s3.amazonaws.com/round2/annotations/variants.tsv.bgz with Content-Length
916,143,947, ETag `"92bb78786e37a20b65f35ba319dce260-110"` (multipart, 110 parts), Last-Modified 2021-02-03, and its
header is `variant chr pos ref alt rsid varid consequence consequence_category info call_rate AC AF minor_allele
minor_AF p_hwe n_called n_not_called n_hom_ref n_het n_hom_var n_non_ref r_heterozygosity r_het_hom_var
r_expected_het_frequency` (planner HEAD request and a 256 KiB range read, 2026-11-27; on its first data rows AC = n_het
+ 2 · n_hom_var and AF = AC / (2 · n_called) with n_called 361,194); GBMI asthma EUR and AFR raw files carry
is_diff_AF_gnomAD and is_strand_flip, and no other raw file under data/raw/region_analysis/sumstats has a QC flag
(headers: bmi `CHR POS SNP Tested_Allele Other_Allele Freq_Tested_Allele_in_HRS BETA SE P N`; hypertension `MarkerName
Allele1 Allele2 Freq1 Effect StdErr P TotalSampleSize N_effective`; stroke EUR/AFR, t2d EUR and t2d AFR have no flag
column); config/susie_policy.yaml min_ld_overlap 50, min_ld_coverage 0.5, min_ld_min_use 10 (read per arm policy, never
typed).

**Reference frequencies (`ARM_REFERENCE`).**
- arm scope (ARM_REFERENCE): A3_1kg, A3_1kg_isect → `eur489`; A2_identity → `eur489` (matched payload); A3_ukb, A3_ukb_isect → `ukb_neale`;
  AFR661_A3, AFR661_A2 → `afr661`; AFR504_A3 → `afr504`.
- `eur489`: per region, `plink --bfile data/r4/ref/1000G_EUR_Phase3_plink/1000G.EUR.QC.<chr> --chr --from-bp --to-bp
  --keep-allele-order --freq counts --make-just-bim` (the r4_panel_eur_1kg window, no other filter); `afr661` / `afr504`: per region,
  `tabix -h` of data/r4/inputs/1kg_vcf/chr<C>.vcf.gz over the window into a tmp bgzipped VCF, then `plink --vcf … --keep
  <samples> --snps-only just-acgt --biallelic-only strict --set-missing-var-ids '@:#:$1:$2' --keep-allele-order --freq
  counts --make-just-bim` (the r4_panel_afr_1kg flags minus `--maf 0.01` and the range extract, so the table covers the panel and more).
  `.frq.counts` has no POS, so `plink_freq_table(frq_counts_path, bim_path)` joins the window `.bim` written by the
  same call line by line (same row count and SNP id per line asserted; ids are not unique, so never joined by id):
  key (CHR, POS from the bim, REF = A2, ALT = A1), AF of ALT = C1 / (C1 + C2) (A1 = bim ALT under keep-allele-order,
  the panel's ALT), exact, no rounding; C1 + C2 == 0 → no reference, checked before dividing. Both files written to
  `$Q8/eafqc_ref/<ref>/<region_safe>.frq.counts` and `.bim`, both pinned in eaf_qc_derived_sha256.tsv. B4 scope: the
  arm tables (eur489, ukb_neale, afr661, afr504) are built only for fit-key regions (29 EUR, 10 AFR, read from
  fit_keys()); the ancestry-scope VCF AFs cover all 31 windows.
- `ukb_neale`: `neale_freq_table(path, windows)` streams data/r4/inputs/neale_ukb_round2/variants.tsv.bgz once (header
  asserted == the planner header above, else STOP) and keeps rows in the EUR windows: key (chr, pos, ref, alt) as the
  file writes them (GRCh37; `variant` == `chr:pos:ref:alt` asserted per row), AF of alt = AC / (2 · n_called) exact
  (n_called == 0 → no reference, checked before any division); on autosomes, per row AC == n_het + 2 · n_hom_var and
  |AF − AC / (2 · n_called)| within the printed 6-significant-digit rounding (any autosomal row failing = STOP: the
  allele the AF refers to is not the one assumed); chrX rows (hemizygous males make those identities differ) get counts
  only (rows, rows failing each identity), never a STOP. Region
  tables to `$Q8/eafqc_ref/ukb_neale/<region_safe>.tsv`, pinned in eaf_qc_derived_sha256.tsv. Build check: of the
  window rows whose rsid is a 1000G record ID in the same window, the share at the same POS with the same REF is
  reported; below 0.99 = STOP (not GRCh37). Unlike eur489 / afr661 / afr504, panel keys need not all be present:
  coverage of each UKB arm's variant set (exact / swapped / swapped_multiallelic / ambiguous / missing) is measured, not
  gated. Agreement with
  1000G EUR_AF (exact key, shared SNVs in the windows): n, median and max |Δ|, share > 0.1; median > 0.05 = STOP (a
  planner sanity threshold for a wrong allele or build, not a quality gate). The sample's n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release description, cited, not measured) and the
  panel is the 337k unrelated white-British UKB LD panel sample (per Weissbrod et al. 2020 / PolyFun, the panel manifest's source, cited, not measured), so ukb_neale approximates the panel population; there is no panel AF to check it
  against, and every report says so. Wording rule for these two sample descriptions (findings, DECs, LOG, HANDOFF): if Task 1
  step 5 finds a README or manifest that describes the Neale sample, its wording is quoted (with its URL) in place of
  the cited label; otherwise each description carries `per <source>, cited, not measured`; only n_called is measured.
- ancestry scope: `vcf_pop_af_window` = `_onekg_window` with the INFO field `EUR_AF` (EUR inputs) or `AFR_AF` (AFR
  inputs) and `orientation_eaf.onekg_eaf` matching (exact key → AF; swapped → 1 − Σ; ambiguous / none / no_af → no
  reference). EUR_AF covers 503 samples, the 489-sample panel is a subset; AFR_AF covers the 661 Phase 3 AFR samples =
  AFR661.samples (afr_samples_sha256.tsv), which gives the afr661 identity check of must_haves truth 5.
- `ref_eaf(key, table)`: exact (CHR, POS, REF, ALT) → AF; swapped → 1 − Σ AF over every table row at that (CHR, POS)
  with the same REF (the onekg_eaf rule: the frequency of the table's REF), which is 1 − AF when the position has one
  alt; a swapped match at a position with more than one alt (Neale writes one row per alt; a bfile may too) is counted
  `swapped_multiallelic`; both exact and swapped present → ambiguous (none); else none. No normalisation, no nearby
  matching.

**Candidates (primary tolerance first; constants imported from orientation_eaf).**
- C1 `c1_remove(e, r, tol)`: `eaf_pattern(e, r, tol, tol) == "complement"` (|e + r − 1| ≤ tol and |e − r| > DELTA_MIN);
  primary tol = COMPLEMENT_TOL (AGREE_TOL equal); sensitivity 0.05, 0.15. None in e or r → keep, counted.
- C2 `c2_remove(e, r, d=DELTA_MIN)`: |e − r| > d; `C2_SENSITIVITY = (0.10, 0.15, 0.25, 0.30)` counted in the cross-tab
  only.
- C3 `c3_remove(flag_value, true_tokens)`: the source raw record's is_diff_AF_gnomAD is a true token. Applicable only
  where the input's raw file has the column (asthma EUR, asthma AFR); the chain row → GRCh38 input line (lifted.bed,
  `grch38_rows`; input_bgz data/processed/sumstats_harmonized/asthma.EUR.tsv.bgz for EUR and data/processed/sumstats_harmonized/asthma.AFR.grch38_backup.tsv.bgz for AFR, orchestrator amendment 2026-11-28 (Rule-4 STOP 1)) → raw row (`raw_fields`, exact REF/ALT/POS) as 15.8f2; raw_match ≠ exact → `chain_unresolved`, kept,
  counted. The distinct values of the column over the chained rows are printed; the true-token set must be exactly one
  of {"True"}, {"true"}, {"TRUE"}, {"1"}, {"yes"} with every other value in the matching false set ({"no"} for {"yes"}; orchestrator amendment 2026-11-28 (Rule-4 STOP 2): the measured values are yes / no in both GBMI raw files), else STOP. is_strand_flip is
  reported beside it, never a removal; its values must also lie in {yes, no} (else STOP).
- C4 `c4_remove(eafs)`: `eafs = c4_eafs(...)` = {"target": the input's EAF} ∪ {"o<i>": EAF of each other input of the
  same ancestry at the same oriented key (last row wins, the 15.8f2 rule)} ∪ {"1kg": the ancestry-scope VCF AF};
  remove iff `verdict_with_1kg(eafs) == "target_outlier"` (≥ 3 sources, the input complement to every other, the
  others agreeing, 1000G among them). Sensitivity at 0.05 / 0.15 (verdict_with_1kg tolerances). Applicability per
  input = rows with ≥ 3 sources.
- C5: removes nothing (the baseline; its fit-key rows give the before-values).
- Palindromic SNVs (`so.is_palindromic`) as in 15.8f2: kept in every join, every rule and verdict computed on them, and
  reported only as their own class (`palindromic_SNV` strata, their own findings clause); they are never folded into
  the non-palindromic headline counts, K, R1 or R4.
- Palindrome rule of C1 / C2 (Q-158BATCH2 Q2, "Remove ambiguous ones"): at each scope, a palindromic SNV is removed iff
  the candidate's own test removes it (`c1_remove` / `c2_remove` against that scope's reference) OR its frequency is
  complementary to that reference (`c1_remove`; for C1 this is its own test) OR `palindrome_ambiguous(r)` (Carter's Q2
  terms are added on top of the rule's own test (for C2 this union is the orchestrator's reading of the BATCH2 wording,
  recorded as such; Carter kept the rule with MAF from the reference, Q-158BATCH3 Q1); for C2 the complement term is implied by |Δ| > 0.2, since complement
  requires |Δ| > DELTA_MIN, and is kept explicit so the code states Carter's rule): MAF = min(r, 1 − r) of that scope's
  reference frequency r, ambiguous iff MAF ≥ PALINDROME_MAF_MIN = 0.4 (i.e. r in [0.4, 0.6], inclusive). No reference
  for that scope → `unverifiable`, kept and counted (the rule cannot tell). The input's own EAF does not enter the MAF.
  Measured per candidate C1 / C2 × scope × trait × ancestry × region and per production fit key, in columns and
  cross-tab blocks separate from the non-palindromic counts (`removed_palindromic`), with the split complementary /
  MAF-ambiguous / C2-only / both. Palindromes never enter a fit variant set (allele-aware join, `dropped_palindromic`),
  so per fit key they change n_subset and coverage only; n_var_removed_pal is asserted 0 for every fit key (else STOP).
- Off-catalog rows (Q-158BATCH3 Q2): `off_catalog_rows(repo, tabix, trait, anc)` = every oriented window row with
  row_class `absent` (the A1 all-variants table reads them), numeric-EAF flag, class, group = `off_catalog`. Every
  candidate is applied to them exactly as to catalog rows (references by the same keys; C3 through the same chain;
  C4 with the other inputs at the same key); they are in no fit variant set or subset; removals in the cross-tab block
  `removed_off_catalog` and the removed manifest (`in_catalog` false). Arm scope for an off-catalog row uses the arm
  tables of its region; rows in a window with no fit key of that ancestry have no arm reference (`no_reference`). C3, C4, C5 keep the 15.8f2 treatment (measured apart, not part of their option).
- Unverifiable removal = a removed row whose c4_eafs has fewer than 3 sources (no outlier verdict possible); counted
  per candidate × scope × input × class.
- Arm coverage: a candidate "acts on" a production arm iff it changes that arm's variant input in at least one fit key
  (input-level rules act on every arm of an input they change; arm-scope rules act on an arm through its own
  reference; a row without a reference in that arm's table is kept and counted `no_reference`).
- `contradicted(eafs)` (R4) = verdict(eafs) is `all_agree` or `o<i>_outlier` or `1kg_outlier`.
- In repeat: `in_repeat_grch37` for every indel of all 8 inputs at its GRCh37 (oriented-file) position, from hs37d5
  (the 15.8f2 rule with GRCh37 bases; one `samtools faidx` per window, sliced in memory by `window_bases`, not one call
  per row); asthma EUR / AFR also keep `in_repeat_grch38` via their GRCh38 lift (`grch38_rows` + `in_repeat`, FASTA
  pinned in grch38_reference_sha256.tsv), reported beside it with the cross-tab of the two. The `removed` strata use
  in_repeat_grch37 (the same build for every input).
- GRCh37 addendum (to 15.8f, recorded, not a rewrite): for every row of the 15.8f flipped and control manifests whose
  GRCh37 check was undetermined (from the VCF records), `grch37_bases` is replaced by the hs37d5 bases and
  lift_changed_ref is re-decided with the 15.8f `ref_match` / `k_and` / `k_not` rules; written to
  manifests/sumstats_r4_orientation_eaf_asthma_eur_grch37_addendum.tsv (house format; one row per re-decided row with
  the old and new values) and the cross-tab table `grch37_addendum` (old vs new counts per 15.8f stratum, with
  denominators). Every 15.8f row that was decided from VCF records is also re-checked against hs37d5 and any
  disagreement is listed (it would mean the VCF records and hs37d5 differ; reported, not a STOP).

**Input rows and fit-key sets.** `input_rows(repo, tabix, trait, anc)`: every oriented row of the 31 windows with
`row_class ≠ absent` (catalog row), with numeric-EAF flag, class (`orientation_eaf._row_class3`), group (flipped iff
swapped_only). `fit_key_sets(repo, key, rows, panel_keys)` mirrors run_susie_rss.R: pre-LD subset = the arm's
sumstats rows (paths.sumstats_path) with CHR == region chr and start ≤ POS ≤ end of config/ta_r4/regions_r4.csv
(run_susie_rss.R:809-814), then, when the arm policy has allele_aware: true and BOTH the catalog and the region rows have
≥ 10 usable REF/ALT pairs (uppercased, trimmed, not NA / "" / "N"), an exact, uppercased, no-swap inner join on
(CHR, POS, REF, ALT) to the r4 catalog that keeps duplicate sumstats rows, in catalog order (run_susie_rss.R:827-870,
regime `allele_key`); with fewer than 10 on either side the catalog restriction is skipped (`skipped_alleles_unusable`)
and the regime is recorded per fit key. Variant set = the allele-aware LD join of that subset to the panel
(run_susie_rss.R:186-300): KEEP exact and transposed (REF, ALT) matches at the position; DROP palindromic
(`dropped_palindromic`), `dropped_mismatch`, `dropped_ambiguous` (> 1 panel row shares the 4-key) and `dropped_unusable`
rows; positions absent from the panel are non-overlap. Each disposition is counted per fit key. K is computed both
ways: by these real semantics and by the 15.8f2 rule (catalog key and key-or-swap in the panel keys); the K identity
(truth 8) stays on the 15.8f2 rule, and every pair in which the two differ is listed. Reuse, by import, measure_fit_eligibility's
fit_keys, _manifest, _panel_rows / panel_n_var, pinned_inputs, eligible and CAP (and any 15.8a4 estimate helper that lives
in src); re-implement only what has no helper, and list which in the LOG. The executor first reads how 15.8a4 estimated
these counts and how run_susie_rss.R builds `subset` (duplicates, NA BETA/SE, region bounds) and uses the same
semantics; the 83 measured rows are the identity check (truth 8). Panel keys: one R extractor, `$Q8/eafqc_panels_15_8f3.R`
(from eafc_panels_15_8f2.R, every production panel of fit_keys(): 175 = 145 EUR + 30 AFR, read not typed, sha256 vs the
panel manifest), output `$Q8/eafqc_panel_keys_15_8f3.tsv` (header `panel_path\tkey`), pinned in
eaf_qc_derived_sha256.tsv. Its getParseData check `$Q8/eafqc_panels_parse_15_8f3.R`: `variants` is the only `$` field
of the readRDS value and no SYMBOL / STR_CONST (quotes stripped) equals `R`; NC: appending `x <- readRDS(pp)$R` fails.
`bounds(arm, n_subset, n_var)`: eligible iff n_var ≤ CAP; `no_variants` iff n_subset == 0; overlap ≥ min_ld_overlap;
n_var / n_subset ≥ min_ld_coverage; overlap ≥ min_ld_min_use; thresholds from `arms.ARMS[arm]["policy"]` (yaml), CAP =
commands.SUSIE_MAX_VARIANTS. A crossing = any bound's truth value differs before and after.

**Not measured, and why.** susieR 0.14.2 in r_coloc has `kriging_rss` and `estimate_s_rss` (planner check). They take
the analysis z-scores (BETA/SE) with the fit panel's LD matrix R and return per-variant conditional-z residuals and an
LD-mismatch estimate. That is not a SuSiE fit or a PIP, but (a) reading R is an LD read, which 15.8f2 excluded, and (b)
the flagged set depends on the association signal, so choosing the rule after seeing it lets the analysed associations
shape the variant set before the lock. This plan treats it as a result-equivalent read before the lock and leaves it
OUT. Carter pre-registered it as a post-lock diagnostic, reported and never used to drop variants (Q-158BATCH2 Q4);
15.8f4 drafts that clause; nothing here runs it.

**Forbidden:** any edit to an existing src file, a catalog, sumstats, panel, fit or the DRAFT; any 15.8g edit
beyond depends_on and the hold-note paragraph; removing any HANDOFF string; any download except the pinned Neale file of Task 1 step 5 (Carter Q-158UKAF) and the pinned hs37d5 FASTA of
Task 1 step 6 (Carter Q-158BATCH Q2); any config edit except their two data_sources.yaml entries; any rewrite of a
15.8f / 15.8f2 manifest; any fit, LD-matrix, PIP or
result read; reading any pilot-fit object (only the existing names-only members file). **Carve-out:** the new module
src/python/ta_r4/eaf_qc_candidates.py under 15.8f's module rules (returns data; manifests written by a `$Q8` driver;
tool and reference paths are arguments; no /rs1, /share or /gpfs_common literal; no import of tests; referenced by
nothing in src, workflow, Snakefile* or config).
</context>

<interfaces>
From src/python/ta_r4/orientation_eaf.py (use, do not modify):
```python
AGREE_TOL = 0.1; COMPLEMENT_TOL = 0.1; DELTA_MIN = 0.2; SENSITIVITY_TOLS = (0.05, 0.10, 0.15)
def eaf_pattern(e, r, agree_tol=AGREE_TOL, complement_tol=COMPLEMENT_TOL) -> str   # agree / complement / other / unavailable
def verdict(eafs, agree_tol=..., complement_tol=...) -> str        # lt3_sources / all_agree / mixed / <S>_outlier
def verdict_with_1kg(eafs, agree_tol=..., complement_tol=...) -> str  # <S>_outlier only if S != "1kg" and "1kg" has an EAF
def onekg_eaf(ref, alt, records) -> tuple[str, float | None]       # records = (POS, REF, ALT list, AF list)
def _onekg_window(vcf_dir, tabix, chrom, start, end) -> dict       # EUR_AF only; the new vcf_pop_af_window takes the field
def grch38_rows(rows, input_bgz, lifted_bed) -> list[dict]; def in_repeat(ref, alt, chrom38, pos38, fasta, samtools) -> str
def input_fields(input_bgz, lines) -> dict; def raw_fields(raw_gz, positions) -> dict; def _row_class3(ref, alt) -> str
def _num(x) -> float | None; def _rows(repo, tabix, path, c, s, e) -> list[list[str]]
```
From sumstats_orient.py: `HEADER`, `CATALOG_SOURCES`, `oriented_path`, `source_path`, `windows`, `catalog_keys_by_region`,
`row_class`, `is_palindromic`, `safe_region_id`. From collector_drop_audit.py: `norm_key`. From measure_fit_eligibility.py:
`fit_keys(repo)`, `CAP`, `_manifest(repo)`. From arms.py: `ARMS`, `arm_ancestries`, `production_arms`. From paths.py:
`sumstats_path`, `catalog_path`, `panel_path`, `panel_manifest_path`, `regions_csv`. From commands.py: `SUSIE_MAX_VARIANTS`.

New module (all paths repo-relative under `repo`; tools and reference roots are arguments):
```python
C2_SENSITIVITY = (0.10, 0.15, 0.25, 0.30)
CANDIDATES = ("C1", "C2", "C3", "C4", "C5"); SCOPES = {"C1": ("ancestry", "arm"), "C2": ("ancestry", "arm"), "C3": ("-",), "C4": ("-",), "C5": ("-",)}
ARM_REFERENCE = {"A3_1kg": "eur489", "A3_1kg_isect": "eur489", "A2_identity": "eur489", "A3_ukb": "ukb_neale", "A3_ukb_isect": "ukb_neale",
                 "AFR661_A3": "afr661", "AFR661_A2": "afr661", "AFR504_A3": "afr504"}   # asserted == set(production_arms())
def ref_eaf(key: tuple, table: dict) -> tuple[str, float | None]          # exact / swapped / swapped_multiallelic / ambiguous / none
def c1_remove(e, r, tol=COMPLEMENT_TOL) -> bool | None                    # None = cannot act (missing e or r)
def c2_remove(e, r, d=DELTA_MIN) -> bool | None
PALINDROME_MAF_MIN = 0.4
def palindrome_ambiguous(r, maf_min=PALINDROME_MAF_MIN) -> bool | None    # None = no reference
def c1_remove_palindromic(e, r, tol=COMPLEMENT_TOL) -> bool | None        # c1_remove or palindrome_ambiguous
def c2_remove_palindromic(e, r, d=DELTA_MIN) -> bool | None               # c2_remove or c1_remove (complement) or palindrome_ambiguous
def c3_remove(flag_value: str | None, true_tokens: frozenset) -> bool | None
def c4_eafs(e, others: list, onekg) -> dict                               # keys "target", "o0".., "1kg"
def c4_remove(eafs: dict, tol=COMPLEMENT_TOL) -> bool | None              # None = < 3 sources
def contradicted(eafs: dict, tol=COMPLEMENT_TOL) -> bool
def plink_freq_table(frq_counts_path: str, bim_path: str) -> dict        # {(CHR, POS from bim, REF=A2, ALT=A1): AF of ALT}
def off_catalog_rows(repo, tabix, trait, anc) -> list[dict]               # window rows with row_class absent
def vcf_pop_af_window(vcf_dir, tabix, chrom, start, end, field) -> dict   # field in ("EUR_AF", "AFR_AF")
def neale_freq_table(path: str, windows) -> dict                          # {(CHR, POS, ref, alt): AC / (2 n_called)}
def window_bases(chrom, start, end, fasta, samtools) -> str | None        # one faidx call per window, uppercased
def in_repeat_bases(ref, alt, pos, bases, start) -> str                   # the 15.8f2 in_repeat rule on sliced bases
def grch37_addendum(repo, fasta37, samtools) -> list[dict]                # re-decided 15.8f rows (old and new values)
def input_rows(repo, tabix, trait, anc) -> list[dict]
def fit_key_sets(repo, key, rows, panel_keys) -> dict                     # subset / variant_set row indices
def bounds(policy: dict, n_subset: int, n_var: int) -> dict
def identity_checks(repo, results, eligibility_tsv, per_row_tsv, panel_keys_15_8f2_tsv, rec_15_8f2_txt) -> dict  # {check name: [differences]}
def candidate_manifests(repo, tabix, vcf_dir, ref_dir, fasta, samtools, panel_keys_tsv) -> tuple[str, str, str]
def render_removed(...) -> str; def render_crosstab(...) -> str; def render_fit_keys(...) -> str
```
The c*_remove functions take no trait / ancestry / path / region argument (truth 4).

Removed manifest columns (line 1, in order): trait ancestry region_safe CHR POS SNP_ID REF_oriented ALT_oriented in_catalog group
class in_repeat_grch37 in_repeat_grch38 EAF ref_vcf ref_vcf_match ref_arm_eur489 ref_arm_ukb_neale ref_arm_afr661 ref_arm_afr504 raw_is_diff_AF_gnomAD
raw_is_strand_flip chain n_sources c4_verdict c4_verdict_with_1kg contradicted C1_anc C1_anc_tol_0.05 C1_anc_tol_0.15
C1_arm_eur489 C1_arm_ukb_neale C1_arm_afr661 C1_arm_afr504 C2_anc C2_arm_eur489 C2_arm_ukb_neale C2_arm_afr661 C2_arm_afr504 C3 C4 C4_tol_0.05 C4_tol_0.15
in_15_8f2_complement_t2d in_15_8f2_outlier in_15_8f2_outlier_with_1kg in_K n_prod_fit_keys n_prod_variant_sets
unverifiable pal_ambiguous_anc pal_ambiguous_eur489 pal_ambiguous_ukb_neale pal_ambiguous_afr661 pal_ambiguous_afr504
(palindromic rows only; else empty). The C1_* / C2_* flags of a palindromic row are those of the palindrome rule. Flags `true` / `false` / `na` (cannot act); EAF and reference values as `repr(float)` (EAF as read);
missing = empty; rows in input order (CATALOG_SOURCES order, then window order, then file order).
Cross-tab columns: table candidate scope input region_safe class stratum value n denominator. Tables: `removed`
(stratum = group|in_repeat_grch37; value true / false / na), `grch37_addendum`, `in_repeat_builds` (asthma
indels: grch37 × grch38 values), `removed_sensitivity` (C1, C4 at 0.05 / 0.15; C2 at C2_SENSITIVITY), `removed_off_catalog` (per candidate × scope ×
input × region × class; denominators = off-catalog window rows), `ld_join_disposition` (per fit key: exact / flipped /
dropped_palindromic / dropped_mismatch / dropped_ambiguous / dropped_unusable / non-overlap, and the catalog-join
regime), `k_two_ways` (K by the real semantics vs the 15.8f2 rule, every differing pair),
`reference_af_source` (input × arm → source and coverage), `reference_identity` (afr661 vs AFR_AF; eur489 vs EUR_AF,
reported not gated), `applicability` (C3 flag present, C4 ≥ 3 sources), `overlap_15_8f2` (per 15.8f2 set, key by key
counts), `contradicted`, `arm_invariance` (arm pair × trait × region), `trait_agnostic` (permutation check result),
`known_rows` (per K pair), `unverifiable`, `reference_coverage` (arm × region → exact / swapped / swapped_multiallelic /
ambiguous / missing over the arm's variant set), `ukb_arm_ancestry_scope` (C1 / C2 ancestry scope within A3_ukb / A3_ukb_isect
variant sets: removed, unverifiable, no exact 1000G EUR match), `arm_coverage` (candidate × production arm → changed / unchanged).
Fit-keys manifest columns: arm trait ancestry region_safe candidate scope reference n_subset_before n_var_before
n_subset_removed n_var_removed n_subset_after n_var_after measured_n_subset measured_n_var eligible_before
eligible_after no_variants_before no_variants_after overlap_ok_before overlap_ok_after coverage_ok_before
coverage_ok_after min_use_ok_before min_use_ok_after n_subset_removed_pal n_var_removed_pal crosses (semicolon list of bounds after everything the rule removes, or empty).
For C1 / C2 the after-counts include the palindromic removals; n_*_removed exclude them.
</interfaces>

<new_tests>
tests/ta_r4/test_eaf_qc_candidates.py; 2 junit ids, no parametrize. Tool paths as test_asthma_eur_eaf_disclosure.py plus
PLINK of <context> (its `--version` asserted).
- F. `test_eaf_qc_candidate_manifests_rederive` (r4_heavy): (a) sha256 + size of every input opened: the 8 oriented
  inputs and the asthma EUR harmonized input vs sumstats_r4_sha256.tsv; the 1000G VCFs vs grch37_reference_sha256.tsv;
  the EUR bfiles vs ref_1000G_EUR_plink_sha256.tsv; the sample files vs afr_samples_sha256.tsv; the FASTA / .fai / EUR
  lifted.bed vs grch38_reference_sha256.tsv; the GBMI EUR raw vs asthma_eur_gbmi_raw_sha256.tsv; GBMI AFR raw, the asthma AFR GRCh38 harmonized input (data/processed/sumstats_harmonized/asthma.AFR.grch38_backup.tsv.bgz; orchestrator amendment 2026-11-28 (Rule-4 STOP 1)) and AFR
  lifted.bed vs eaf_qc_inputs_sha256.tsv; the Neale file (through its data/r4/inputs symlink) vs
  neale_ukb_variants_sha256.tsv; hs37d5 (.fa.gz, .fai, .gzi, and any locally derived file) vs
  grch37_fasta_hs37d5_sha256.tsv; the panel-keys TSV vs eaf_qc_derived_sha256.tsv; (b) every reference frequency table regenerated into tmp_path (plink `--freq counts --make-just-bim` for eur489 /
  afr661 / afr504, both files byte-equal to their pins; neale_freq_table for ukb_neale) and byte-equal to its pin; (c) the
  three candidate manifests and the GRCh37 addendum manifest rebuilt byte for byte; (d) the identities of truth 8, read never typed (83 measured fit
  keys; C4 vs the 15.8f2 per-row manifest, both directions; |K| vs eafc_recommendation_15_8f2.txt); (e)
  render_eaf_manifest(eaf_diffs()) sha256 7ad5ce50…80c0 and both 15.8f2 complement manifests' sha256 unchanged. F
  evaluates every sub-check (a)–(e) into a dict {name: failure or None} before asserting, and its single final assert
  prints every failing name, so a pin failure cannot hide an identity failure (NC (vi) and (xi) require the named
  identity check to be among the failures).
- G. `test_eaf_qc_candidate_rules_trait_agnostic_and_hygiene` (quick): c1_remove (0.993201, 0.0151196734364025) true;
  (0.5, 0.55) false; (0.58, 0.42) false (|Δ| 0.16); (0.96, 0.12) true at 0.10 and false at 0.05; (None, 0.3) None.
  c2_remove (0.5, 0.71) true, (0.5, 0.7) false (|Δ| = 0.19999999999999996 printed), (0.3, None) None. palindrome_ambiguous: 0.45 true; 0.62 false (MAF 0.38); 0.4 true (MAF exactly 0.4, inclusive);
  0.6 true (min(0.6, 0.4)); None None; c1_remove_palindromic (0.5, 0.45) true (MAF), (0.9, 0.12) true (complementary),
  (0.2, 0.15) false; c2_remove_palindromic (0.69, 0.3) true (complementary: |0.69 + 0.3 − 1| = 0.01; c1_remove,
  c2_remove and the result each asserted, palindrome_ambiguous(0.3) false), (0.5, 0.45) true (MAF), (0.2, 0.15) false.
  c3_remove with
  {"True"}: "True" true, "False" false, None None; with {"yes"}: "yes" true, "no" false; `c3_true_tokens` of {"yes", "no"} is {"yes"} and of {"yes", "no", "maybe"} raises (orchestrator amendment 2026-11-28 (Rule-4 STOP 2)). c4_remove: target complement to two agreeing others and 1kg → true;
  target agrees, 1kg outlier → false (and contradicted true: the verdict is 1kg_outlier); target complement but 1kg absent → false
  (outlier_without_1kg); two sources → None. contradicted: all agree → true; o0_outlier → true; target_outlier →
  false. ref_eaf: exact; swapped → 1 − AF; swapped at a position with two alts (table rows (1, 100, A, G) 0.1 and (1, 100,
  A, T) 0.2, key (1, 100, G, A)) → (`swapped_multiallelic`, 0.7); both keys present → ambiguous. plink_freq_table on a tmp `.frq.counts`
  + `.bim` pair (POS from the bim; A1 = ALT, C1 / (C1 + C2); C1 + C2 == 0 → absent; a bim with a different row count or
  SNP id at a line raises). neale_freq_table on a tmp bgzipped file with the planner header:
  AF = AC / (2 · n_called) of alt (fixture AC = 10, n_called = 100 → 0.05, so an inverted formula gives 0.95 and
  fails); a row with AC ≠ n_het + 2 · n_hom_var raises; n_called 0 → absent; a wrong header
  raises. in_repeat_bases on a fixed bases string: insertion and deletion, each in and out of a repeat, unanchored →
  undetermined. Trait-agnostic: ast of every c*_remove / c4_eafs / contradicted has
  no parameter named trait / ancestry / anc / path / region and no string constant equal to any trait or ancestry of
  CATALOG_SOURCES; behaviour: the removal sets of a synthetic 40-row input are equal under all 8 (trait, ancestry)
  labels. Constants: imported objects are orientation_eaf's (identity `is`), C2_SENSITIVITY value, ARM_REFERENCE keys
  == set(production_arms()). Hygiene: imports from an empty tmp cwd with no file written; ast has no /rs1, /share or
  /gpfs_common literal and no tests import; `git grep -l eaf_qc_candidates -- src workflow 'Snakefile*' config` is only
  the module itself.
No FULL in 15.8f3 (Q-158BATCH Q1): the targeted run of truth 13 is reconciled against full_15_8f2.xml. For 15.8g's
single FULL this plan adds 2 ids (full_15_8f2.xml 2,770 + 2, plus 15.8f4's ids).
</new_tests>

<tasks>

<task type="auto">
  <name>Task 1: gates incl. Q-158EAFC, Q-158UKAF, Q-158BATCH, Q-158BATCH2 and Q-158BATCH3; five DECs; 15.8g held behind 15.8f3 and 15.8f4; PLAN-INDEX rows; input pins; the two downloads, Neale UKB and hs37d5 (no code)</name>
  <files>.planning/DECISIONS.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH-reply-2026-11-27.txt, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH2-reply-2026-11-27.txt, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-as-shown-2026-11-27.txt, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/grch37_fasta_hs37d5_sha256.tsv, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158UKAF-reply-2026-11-27.txt, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/neale_ukb_variants_sha256.tsv, config/ta_r4/data_sources.yaml, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-reply-2026-11-27.txt, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-PLAN.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_inputs_sha256.tsv</files>
  <read_first>
    - 15.8f2 SUMMARY (gates, commits); $Q8/gate_158.sh (the Q-158AEIW block); $Q8/gate_15_8f2.txt; $Q8/dec_15_8f2.py and $Q8/hold_15_8f2.py (patterns)
    - DECISIONS.md entries DEC-2026-11-25-ta-r4-sumstats-orientation, DEC-2026-11-26-ta-r4-asthma-eur-eaf-disclose-no-filter, DEC-2026-11-27-ta-r4-asthma-eur-eaf-sentence-held
  </read_first>
  <action>
    1. `git rev-parse HEAD > $Q8/start_15_8f3.txt` (start check in <context>). Re-run every gate of 15.8f2 Task 1 step 1
       exactly as $Q8/gate_15_8f2.txt records them (gate_157j.sh; gate_158.sh with its QIDs and Q-158AEIW; the
       tracked-file checks, AEIW now tracked in 1ad84091; gate_158r2.sh; gate_158a2.sh Q-158OR Q-158PAL Q-158EL). Add a
       Q-158EAFC block to gate_158.sh written as the Q-158AEIW block (`sed`-copied question after `Question Q-158EAFC
       (2026-11-27): `, S = 29056051…7ca7c, L = `Treat as a data defect: plan a correction`, F[] full file name, GATE_NC_*
       hooks); copy gate_158.sh to `$Q8/gate_158.pre_15_8f3.sh` first and show `diff` adds only that block. `bash
       $Q8/gate_158.sh Q-158EAFC` rc 0; `tail -n 1` assert; the two table sha256 values in its line 1 == `sha256sum` of
       the two 15.8f2 manifests and == `$Q8/eafc_tables_15_8f2.sha256`; `sha256sum` of
       W3f-carter-15-8-Q-158EAFC-as-shown-2026-11-27.txt == e5c10036…e852 (else STOP). Three NCs (GATE_NC_MUTATE=1, GATE_NC_LABEL=`Hold`,
       one GATE_NC_SHA character) → exit 2 each; real gate rc 0 after → `$Q8/gate_nc_15_8f3.txt`. Q-158UKAF the same way
       (its own block after the EAFC one; S = fe20dcbe…5e81, L = `Neale lab UKB variants (Recommended)`, `tail -n 1`
       assert, three NCs with GATE_NC_LABEL=`Hold`), into the same two files; the `diff` vs the pre copy adds only the two
       blocks. Q-158BATCH has 9 lines and four reply lines, so it gets its own script `$Q8/gate_158batch.sh` (copy + `cmp`
       as the protocol's staging; sha256 == bbb5b982…2ed5; `sed -n` of each `Carter reply Q<n>` line == the <question>
       label line; `tail -n 1` == the Q4 line); NCs (one byte changed in the staged copy; one label changed; one sha256
       character) → exit 2 each; real rc 0 after; into the same two files. The same script gates Q-158BATCH2 in its own
       block (sha256 == 184c639a85fe35ca1a23f1d2e232b74c6ab42d6a49593414dd7d50c73e9494e4, a mismatch = STOP; its four reply lines and `tail -n 1` per <question>; the same three NCs), and Q-158BATCH3 in a third block (sha256 ==
       d26fb8245e6fc8f9fbc30266c8a1d1ccde528f77dbc9830053011db0772b042b, a mismatch = STOP; its four reply lines and `tail -n 1`; the same three NCs).
       Then, before any edit, record the targeted
       selection of truth 13 at the start SHA: the file list (`$Q8/targeted_files_15_8f3.txt`) and `pytest
       --collect-only -q` of that selection plus the QUICK and PINS selections (`$Q8/targeted_ids_start_15_8f3.txt`, under
       Slurm). gate_reply.py free-text
       dry run on a scratch Q-158QC reply in a tmp `--dir` (accept rc 0, mismatching text rc 2) →
       `$Q8/gate_reply_freetext_15_8f3.txt`. All in `$Q8/gate_15_8f3.txt`. Any failure = STOP, nothing edited.
    2. `$Q8/dec_15_8f3.py` (from dec_15_8f2.py; DECISIONS.md copied to `$Q8/DECISIONS.pre_15_8f3.md` first): append
       `## 2026-11-27 — DEC-2026-11-27-ta-r4-eaf-complement-correction-planned: the complementary-frequency rows found in
       15.8f2 are treated as a data defect; candidate allele-frequency QC rules applied to all 8 r4 sumstats inputs are
       measured in 15.8f3 and one is chosen at Q-158QC, then implemented in 15.8f4; no rule is applied before then (Carter,
       Q-158EAFC)`. Bullets: Decider (Carter 2026-11-27, file, sha256, label, last line asserted, gate record and NCs);
       How the choice was made (Carter chose from the orchestrator's chat summary, whose option labels were identical to
       the file's; the question text he read was that summary, not line 1 of the file; the summary is pinned as
       W3f-carter-15-8-Q-158EAFC-as-shown-2026-11-27.txt, sha256 e5c10036…e852, and quoted; the gated record is the reply
       file); Measured (read by the script from the two 15.8f2 manifests after their
       sha256 check, each with its denominator: 69 of 216,330 complement vs t2d; outlier 19 / 11, with 1000G 18 / 11; in
       production variant sets 10 asthma rows in 18 fit keys, 7 indels in a repeat, the 3 SNVs by SNP_ID with
       raw_is_diff_AF_gnomAD; 2 t2d rows by SNP_ID or key in 10 fit keys; 0 pilot credible-set members); Caveats (no EAF at
       any joined indel for hypertension, BMI, stroke; 1000G outlier at 48 of 25,056 unflipped indels; EAF cannot show
       which allele BETA refers to); May supersede (exact wording: `Q-158EAFC may supersede the no-frequency-filter stance
       of Q-158PAL A / Q-158AEI; decided at Q-158QC.` — Q-158PAL A in DEC-2026-11-25-ta-r4-sumstats-orientation, Q-158AEI
       "Disclose, no filter" in DEC-2026-11-26-ta-r4-asthma-eur-eaf-disclose-no-filter; flipping by allele key stands;
       both earlier entries stay as written, append-only); Not authorized (no fit, OSF, push or W4a-T3 lock;
       no production change until 15.8f4; decision_rules.yaml locked: false; n_regions_min 7; no DRAFT edit; lifts nothing
       under D-28). Quote the reply and, after it, the as-shown file, each with `cat` between its own ```text fences;
       extract each back and `cmp` with its file. Then append a second entry, `## 2026-11-27 —
       DEC-2026-11-27-ta-r4-ukb-af-neale-download: the UKB arms' reference allele frequency is the Neale lab UK Biobank
       round 2 variants file, downloaded once and pinned, so the arm-scope candidates check every arm against its own
       panel's population (Carter, Q-158UKAF)`. Bullets: Decider (file, sha256, label, last line asserted, gate record and
       NCs); Shown (the option was labelled `(Recommended)` by the orchestrator); What it authorizes (exactly one download,
       Task 1 step 5; one data_sources.yaml entry; nothing else); Approximation (n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release description, cited, not measured) vs the 337k unrelated white-British UKB LD panel sample (per Weissbrod et al. 2020 / PolyFun, the panel manifest's source, cited, not measured); no panel AF to check against; coverage and the 1000G EUR agreement are measured instead); Consequence (arm
       scope acts on every arm but with a different reference population per arm, so arm-scope rules still give the arms
       different variant inputs; only input-level rules keep them identical). Quote the UKAF reply with `cat` between
       ```text fences; extract back and `cmp`. Then a third entry, `## 2026-11-27 — DEC-2026-11-27-ta-r4-q158batch: one FULL
       at 15.8g; hs37d5 downloaded and pinned now; both arm-scope options stay for Q-158QC; 15.8f4 drafts the disclosure
       sentence with the single wording stop (Carter, Q-158BATCH)`. Bullets: Decider (file, sha256, the four labels, last
       line, gate record and NCs); Shown (Q1, Q2 and Q4 were shown with the chosen option labelled `(Recommended)` by the
       orchestrator; Q3 was not); Consequences (no FULL in 15.8f3, nor in 15.8f4 if it only adds code; 15.8g's FULL
       reconciles per id across every 15.8 plan; hs37d5 is the one further download; Q3 and Q4 change nothing in 15.8f3).
       Quote it with `cat` between ```text fences; extract back and `cmp`. Then a fourth entry, `## 2026-11-27 —
       DEC-2026-11-27-ta-r4-q158batch2: 15.8f4 rewrites the oriented sumstats; C1 / C2 remove ambiguous palindromic SNVs;
       Q-158QC offers 0.1 only; kriging_rss pre-registered as a post-lock diagnostic (Carter, Q-158BATCH2)`. Bullets:
       Decider (file, sha256, the four labels, last line, gate record and NCs); Shown (all four chosen options were
       labelled `(Recommended)` by the orchestrator); Consequences for 15.8f3 (the palindrome rule is measured; options
       at 0.1 only) and for 15.8f4 (rewrite of the oriented sumstats; the kriging_rss clause and the disclosure sentence
       drafted there); Orchestrator decisions 2026-11-27 (hs37d5 local decompress + index accepted as the same sequence,
       both pinned, contig lengths must match; the Neale ETag is recorded, not a STOP, size + sha256 + per-row identities
       suffice; the 83-row identity stays a STOP, built with the imported helpers; pre-lock pilot fits are not re-run
       after the correction; R2 is informational). Quote it with `cat` between ```text fences; extract back and `cmp`.
       Then a fifth entry, `## 2026-11-27 — DEC-2026-11-27-ta-r4-q158batch3: the palindrome rule stands with MAF from the
       reference; the rule applies to off-catalog window rows too; A1 / QTL secondaries read their arm's filtered copy
       under an arm-scope rule; a min-LD crossing → 15.8f4 plans the code fix (Carter, Q-158BATCH3)`. Bullets: Decider
       (file, sha256, four labels, last line, gate record and NCs); Shown (Q1–Q3 labelled `(Recommended)`; Q1 asked after
       Carter was told palindromes are already out of every fit); Reading (the C2 palindrome union — own test OR
       complement OR MAF window — is the orchestrator's reading of the BATCH2 wording); Orchestrator decisions for 15.8f4
       (catalogs are NOT rebuilt after the rewrite, and 15.8f4 proves they are byte-identical and that each fit subset
       equals catalog ∩ filtered input; 15.8f4 runs targeted tests plus its r4_heavy input test and 15.8g's FULL is the
       single full check; 15.8f4's disclosure states that the pre-lock pilot fits predate the correction). Quote it with
       `cat` between ```text fences; extract back and `cmp`. Finally the prefix `cmp -n` of DECISIONS.md with the pre copy
       (else STOP).
    3. 15.8g (one script `$Q8/hold_15_8f3.py`, old strings asserted unique): the depends_on line → `depends_on:
       ["ta-r4-W3f-15-8-review-suite-and-close", "ta-r4-W3f-asthma-eur-eaf-complement-check", "ta-r4-W3f-eaf-qc-rule-design",
       "ta-r4-W3f-eaf-qc-rule-implement"]`; before `</hold_note>` insert one paragraph: `2026-11-27: Carter answered
       Q-158EAFC "Treat as a data defect: plan a correction" (DEC-2026-11-27-ta-r4-eaf-complement-correction-planned).
       15.8f3 measures candidate QC rules and stops at Q-158QC; 15.8f4 (ta-r4-W3f-eaf-qc-rule-implement, planned after
       Q-158QC) implements the chosen rule before this plan. The re-plan adds Q-158EAFC and Q-158QC to the gate list, runs
       the single 15.8 FULL (Q-158BATCH Q1) reconciled per id against full_15_8f2.xml over every 15.8 SUMMARY, and uses
       the disclosure sentence 15.8f4 drafts and Carter approves (Q-158BATCH Q4).`; `git diff --numstat` == 1
       deletion + 1 + the paragraph's lines (asserted). PLAN-INDEX: a 15.8f3 row after 15.8f2
       (`ta-r4-W3f-eaf-qc-rule-design-PLAN.md`, objective, `PLANNED`, gates Q-157J … Q-158EAFC; Q-158QC STOP), a 15.8f4 row
       (`ta-r4-W3f-eaf-qc-rule-implement-PLAN.md`, `PLANNED; gated on Q-158QC`; the file exists and keeps its own
       missing-sha STOP); the 15.8g row's status text gains
       `; depends on 15.8f3 and 15.8f4 (Carter Q-158EAFC)`; the 15.8 paragraph gains `Amended 2026-11-27 (Carter Q-158EAFC):
       order … → 15.8f2 → 15.8f3 → 15.8f4 → 15.8g.` Commit `docs(ta-r4-W3f): Carter Q-158EAFC (data defect) reply + DEC;
       plan 15.8f3; 15.8g held behind 15.8f3 and 15.8f4 (15.8f3)`, explicit paths: DECISIONS.md, the EAFC reply, the EAFC
       as-shown file, the UKAF reply, the BATCH, BATCH2 and BATCH3 replies, this PLAN, the 15.8g PLAN, PLAN-INDEX.
    4. Input pins (sbatch, `-t 00:30:00 --mem=4G`): assert the GBMI AFR raw header equals the EUR one (15.8f2 RAW_HEADER);
       a seeded check (`random.Random(20261127)`, 1,000 data lines of data/processed/sumstats_harmonized/asthma.AFR.grch38_backup.tsv.bgz (orchestrator amendment 2026-11-28 (Rule-4 STOP 1): the GRCh38 input of the AFR lift, job_AFR.sh, sha256 == data_sources.yaml asthma AFR lifted_from; asthma.AFR.tsv.bgz is GRCh37, 19,695,660 lines vs the raw file's 20,274,980)
       across all chromosomes, per-chromosome counts printed): each has exactly one raw row with the same (CHR, POS, REF,
       ALT) and float(all_meta_AF) == float(EAF) (any miss = STOP). Write manifests/eaf_qc_inputs_sha256.tsv in house
       format with data/processed/sumstats_harmonized/asthma.AFR.grch38_backup.tsv.bgz (`GRCh38 input of the AFR lift (job_AFR.sh); data_sources.yaml asthma AFR lifted_from`; orchestrator amendment 2026-11-28 (Rule-4 STOP 1)), data/raw/region_analysis/sumstats/asthma.AFR.raw.gz (source as 15.8f2's EUR row, AFR file name per
       config/datasets.yaml) and data/r4/sumstats/liftover_strand/work_AFR/lifted.bed (`script_used.sh liftOver output;
       AFR`); planner sha256 80d59a04…fec7b and 324137d1…023e, recomputed in-job (a difference is recorded, the measured
       value pinned, and noted in the LOG). test_storage_on_rs1.py::test_manifests_parse green. Commit `chore(ta-r4-W3f):
       GBMI asthma AFR raw file and AFR lift record pinned (15.8f3)`, explicit path: the manifest.
    5. Neale UKB download (Carter Q-158UKAF; the Neale download). Compute nodes cannot reach S3 (15.7h,
       Slurm 2017274), so this fetch alone runs on the login node, under `nice -n 19`, as 15.7h did; everything after it
       runs under Slurm. (a) `curl -sI` of https://broad-ukb-sumstats-us-east-1.s3.amazonaws.com/round2/annotations/variants.tsv.bgz:
       HTTP status, Content-Length, ETag, Last-Modified recorded in `$Q8/neale_fetch_15_8f3.txt`; status ≠ 200 = STOP for
       Carter (no other URL or source is tried). Look for the file's own definitions: an S3 listing of
       `round2/annotations/` (`?list-type=2&prefix=round2/annotations/`) and any README / manifest it holds, recorded with
       status; whatever is found is quoted in the LOG; if nothing documents AF, the column identities of step (c) are the
       recorded definition. (b) `ta_r4.fetch_verified.fetch_verified(url, "data/r4/downloads/neale_ukb_round2",
       size=<Content-Length of (a)>, magic=("gzip",))`; then the repo-relative symlink data/r4/inputs/neale_ukb_round2 →
       `../downloads/neale_ukb_round2` (`ln -s`, relative, asserted by `readlink`). (c) Under Slurm (`-t 01:00:00
       --mem=8G`): size, md5, sha256 re-read from disk; the multipart ETag reproduced with 8 MiB parts (110 parts is what
       the size implies; if it is not reproduced, try the part sizes 15.7h used and record each; not reproduced is
       recorded, NOT a STOP — size + sha256 + the per-row identities suffice, orchestrator 2026-11-27); header == the <context> header; one full streaming pass asserting AC == n_het + 2 · n_hom_var and AF
       == AC / (2 · n_called) to printed rounding on every autosomal row (chrX counted only; n_called == 0 checked before
       dividing), `variant` == `chr:pos:ref:alt`; the GRCh37 build check of
       <context> on the EUR windows. Any failure (missing per-variant AF, alleles not as assumed, not GRCh37) = STOP for
       Carter, no substitute. (d) Write manifests/neale_ukb_variants_sha256.tsv in house format
       (`rel_path\tsize_bytes\tsha256\tsource`, one row data/r4/inputs/neale_ukb_round2/variants.tsv.bgz, source = URL,
       ETag, Last-Modified, fetch date) and add to config/ta_r4/data_sources.yaml one entry `neale_ukb_round2_variants`
       (name `Neale lab UK Biobank GWAS round 2 variant annotations (variants.tsv.bgz)`, url = data/r4/inputs/neale_ukb_round2
       (the house convention of the local entries, e.g. grch38_fasta_mapdamage), source_url = the https URL, license = the public-release terms as found in (a), else `Neale
       lab public UK Biobank GWAS round 2 summary data (public release)`, public: true, build: GRCh37, checksum: the
       sha256); `git diff --numstat -- config` == one line, data_sources.yaml, 0 deletions; test_storage_on_rs1.py
       (manifests parse, data sources public, no /rs1 literal in config) and test_data_sources_labels.py green. Commit `chore(ta-r4-W3f): Neale lab UKB
       round 2 variants pinned as the UKB arms' reference allele frequency (Carter Q-158UKAF) (15.8f3)`, explicit paths:
       the manifest, data_sources.yaml.
    6. hs37d5 download (Carter Q-158BATCH Q2), on the login node under `nice -n 19` like step 5. Planner check 2026-11-27
       (HEAD requests and a directory listing): the 1000G VCF header line `##reference=` names
       ftp://ftp.1000genomes.ebi.ac.uk//vol1/ftp/technical/reference/phase2_reference_assembly_sequence/hs37d5.fa.gz;
       over https at https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/technical/reference/phase2_reference_assembly_sequence/
       the files answer 200: hs37d5.fa.gz 892,326,179 bytes (ETag `"352fd123-54ad737508080"`, Last-Modified 2017-03-16),
       hs37d5.fa.gz.fai 2,813, hs37d5.fa.gz.gzi 778,760, README_human_reference_20110707 4,948; the listing has no
       md5 / M5 file. (a) Re-check: the VCF `##reference=` line read from the pinned chr1 VCF; HEAD of the four files
       (status, size, ETag, Last-Modified → `$Q8/hs37d5_fetch_15_8f3.txt`); status ≠ 200 or a size different from the
       planner values = STOP for Carter, no substitute. (b) `fetch_verified` needs an empty destination directory, so
       one directory per file: data/r4/downloads/hs37d5/{fa,fai,gzi,readme} (sizes from (a); magic ("gzip",) for the
       .fa.gz, magic=() for the .fai, .gzi and README). Then a real directory data/r4/inputs/grch37_fasta holding per-file
       relative symlinks: hs37d5.fa.gz → ../../downloads/hs37d5/fa/hs37d5.fa.gz, hs37d5.fa.gz.fai →
       ../../downloads/hs37d5/fai/hs37d5.fa.gz.fai, hs37d5.fa.gz.gzi → ../../downloads/hs37d5/gzi/hs37d5.fa.gz.gzi (each
       asserted by `readlink`); the README stays at its downloads path. (c) Under Slurm (`-t 01:00:00 --mem=8G`): size and sha256 re-read; `samtools faidx` on a
       25-contig probe through the published .fai / .gzi. The README says the file was compressed with razip; the .gzi
       (2017) suggests a later bgzip. If samtools reads it, the .fa.gz is used as is; if not, it is decompressed with
       `bgzip -dc` (rc 0 required; `gzip -dc` accepted only if its sole stderr is the README's documented `decompression
       OK, trailing garbage ignored`) to data/r4/downloads/hs37d5/derived/hs37d5.fa and indexed with `samtools faidx`, with
       symlinks hs37d5.fa and hs37d5.fa.fai in data/r4/inputs/grch37_fasta (readlink asserted); the derived .fa and .fai
       are pinned beside the downloads, and the derived .fai lengths of all contigs equal the published .fai. This is the
       same sequence, not a substitute (accepted by the orchestrator 2026-11-27), and is recorded. (d) Contigs: the 25 primary contigs (1–22, X, Y, MT) have
       lengths in the FASTA .fai equal to the `##contig=<ID=…,assembly=b37,length=…>` lines of the pinned 1000G VCF
       header (read, never typed); any difference = STOP for Carter. No per-contig md5 list is published (planner
       listing), so per-contig md5 is computed and recorded in the LOG, not checked; a found M5 list would be checked.
       (e) manifests/grch37_fasta_hs37d5_sha256.tsv in house format (`rel_path\tsize_bytes\tsha256\tsource`, rows for
       data/r4/inputs/grch37_fasta/hs37d5.fa.gz, .fa.gz.fai, .fa.gz.gzi (and hs37d5.fa, .fa.fai if derived) and
       data/r4/downloads/hs37d5/readme/README_human_reference_20110707, source = URL, ETag, Last-Modified, or the derivation command) and one
       data_sources.yaml entry `grch37_fasta_hs37d5` (name `GRCh37 FASTA hs37d5 (1000 Genomes phase 2 reference, as named
       by the 1000G Phase 3 VCF headers)`, url = data/r4/inputs/grch37_fasta, source_url = the https URL, license `1000
       Genomes Project reference (public, Fort Lauderdale / 1000G data reuse terms)`, public: true, build: GRCh37,
       checksum: the .fa.gz sha256). `git diff --numstat -- config` == one line, data_sources.yaml, 0 deletions (both
       entries); the same tests green. HANDOFF `W3f158_asthma_eur_grch37_fasta` is closed in Task 3. Commit
       `chore(ta-r4-W3f): hs37d5 GRCh37 FASTA pinned (Carter Q-158BATCH Q2) (15.8f3)`, explicit paths: the manifest,
       data_sources.yaml.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && bash data/r4/tmp/w3f/q158/gate_157j.sh && bash data/r4/tmp/w3f/q158/gate_158.sh Q-158AEIW Q-158EAFC Q-158UKAF && test "$(tail -n 1 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158UKAF-reply-2026-11-27.txt)" = "Carter reply (verbatim, selected option): Neale lab UKB variants (Recommended)" && test "$(sha256sum < .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158UKAF-reply-2026-11-27.txt | cut -d' ' -f1)" = fe20dcbe3c36882edd169b5345a10b02916651fb26d8541808031383858a5e81 && git ls-files --error-unmatch .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158UKAF-reply-2026-11-27.txt && grep -qF 'DEC-2026-11-27-ta-r4-ukb-af-neale-download' .planning/DECISIONS.md && test "$(head -1 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/neale_ukb_variants_sha256.tsv)" = "$(printf 'rel_path\tsize_bytes\tsha256\tsource')" && test -L data/r4/inputs/neale_ukb_round2 && test -d data/r4/inputs/grch37_fasta && test ! -L data/r4/inputs/grch37_fasta && test "$(readlink data/r4/inputs/grch37_fasta/hs37d5.fa.gz)" = ../../downloads/hs37d5/fa/hs37d5.fa.gz && test "$(readlink data/r4/inputs/grch37_fasta/hs37d5.fa.gz.fai)" = ../../downloads/hs37d5/fai/hs37d5.fa.gz.fai && test "$(readlink data/r4/inputs/grch37_fasta/hs37d5.fa.gz.gzi)" = ../../downloads/hs37d5/gzi/hs37d5.fa.gz.gzi && test -s data/r4/downloads/hs37d5/readme/README_human_reference_20110707 && bash data/r4/tmp/w3f/q158/gate_158batch.sh && test "$(sha256sum < .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt | cut -d' ' -f1)" = d26fb8245e6fc8f9fbc30266c8a1d1ccde528f77dbc9830053011db0772b042b && git ls-files --error-unmatch .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt && grep -qF 'DEC-2026-11-27-ta-r4-q158batch3' .planning/DECISIONS.md && test "$(head -1 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/grch37_fasta_hs37d5_sha256.tsv)" = "$(printf 'rel_path\tsize_bytes\tsha256\tsource')" && bash data/r4/tmp/w3f/q158/gate_158batch.sh && test "$(sha256sum < .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH2-reply-2026-11-27.txt | cut -d' ' -f1)" = 184c639a85fe35ca1a23f1d2e232b74c6ab42d6a49593414dd7d50c73e9494e4 && git ls-files --error-unmatch .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH2-reply-2026-11-27.txt && grep -qF 'DEC-2026-11-27-ta-r4-q158batch2' .planning/DECISIONS.md && test "$(sha256sum < .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH-reply-2026-11-27.txt | cut -d' ' -f1)" = bbb5b982ce37bb9e98058e691df33146b4ce1317bc4b4a7011d1bbc9ab012ed5 && git ls-files --error-unmatch .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH-reply-2026-11-27.txt && grep -qF 'DEC-2026-11-27-ta-r4-q158batch' .planning/DECISIONS.md && test -s data/r4/tmp/w3f/q158/targeted_ids_start_15_8f3.txt && test "$(readlink data/r4/inputs/neale_ukb_round2)" = ../downloads/neale_ukb_round2 && test "$(tail -n 1 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-reply-2026-11-27.txt)" = "Carter reply (verbatim, selected option): Treat as a data defect: plan a correction" && test "$(sha256sum < .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-reply-2026-11-27.txt | cut -d' ' -f1)" = 290560519175a02fc0af28514d81a34cec72c8eb0b1d006d748f05236447ca7c && git ls-files --error-unmatch .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-reply-2026-11-27.txt .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-as-shown-2026-11-27.txt && test "$(sha256sum < .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-as-shown-2026-11-27.txt | cut -d' ' -f1)" = e5c10036472e962f7f4a39292f5022301e0432896cafa3bd6f79422c8455e852 && grep -qF 'DEC-2026-11-27-ta-r4-eaf-complement-correction-planned' .planning/DECISIONS.md && head -8 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-15-8-insert-review-and-close-PLAN.md | grep -qF '"ta-r4-W3f-eaf-qc-rule-design", "ta-r4-W3f-eaf-qc-rule-implement"]' && test "$(head -1 .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_inputs_sha256.tsv)" = "$(printf 'rel_path\tsize_bytes\tsha256\tsource')" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -m pytest tests/ta_r4/test_storage_on_rs1.py -q -p no:cacheprovider && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md src</automated>
  </verify>
  <done>All gates pass, Q-158EAFC, Q-158UKAF, Q-158BATCH, Q-158BATCH2 and Q-158BATCH3 included, five DECs committed with cmp-equal quotes, with their NCs failing; the targeted selection is recorded at the start SHA; hs37d5 is fetched once, its 25 primary contig lengths equal the VCF header, pinned, symlinked and registered (or the task STOPped for Carter); the Neale file is fetched once, verified (size, sha256, ETag, columns, alt-allele AF, GRCh37), symlinked, pinned and registered, or the task STOPped for Carter; the EAFC DEC is committed with cmp-equal quotes of the reply and the as-shown file, and the "may supersede … decided at Q-158QC" wording; 15.8g depends on 15.8f3 and 15.8f4 with the hold-note paragraph; PLAN-INDEX has the 15.8f3 and 15.8f4 rows; the AFR raw file and AFR lift record are pinned; no src or test file changed.</done>
</task>

<task type="auto" tdd="true">
  <name>Task 2: new module; tests F and G (RED, then GREEN with NCs); reference tables, panel keys, measurement driver → three candidate manifests, the derived pin manifest and the GRCh37 addendum (four pin manifests in all with Task 1's); identities (no rule applied, no DRAFT edit)</name>
  <files>src/python/ta_r4/eaf_qc_candidates.py, tests/ta_r4/test_eaf_qc_candidates.py, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_derived_sha256.tsv, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_removed.tsv, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_crosstab.tsv, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_fit_keys.tsv, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_orientation_eaf_asthma_eur_grch37_addendum.tsv</files>
  <read_first>
    - src/python/ta_r4/orientation_eaf.py (all, especially all_rows, exposure_data, complement_manifests); tests/ta_r4/test_asthma_eur_eaf_complement.py (pin helpers)
    - src/legacy/region_analysis/scripts/run_susie_rss.R (how `subset`, the panel restriction, overlap / coverage and the cap are computed); 15.8a4 SUMMARY and its estimate script (count semantics)
    - src/snakemake/rules/ta_r4_panels.smk r4_panel_eur_1kg, src/snakemake/rules/ta_r4_panels_afr_ukb.smk r4_panel_afr_1kg (plink flags)
    - $Q8/eafc_panels_15_8f2.R, $Q8/eafc_text_15_8f2.py (the K selection); src/python/ta_r4/measure_fit_eligibility.py (helpers to import)
  </read_first>
  <behavior>
    - F and G RED before the module exists (ImportError) and before the manifests exist; GREEN after
    - c1_remove(0.993201, 0.0151196734364025) is True; c1_remove(0.96, 0.12, 0.05) is False; c2_remove(0.5, 0.7) is False; c4_remove of {"target": 0.99, "o0": 0.02, "o1": 0.03, "1kg": 0.02} is True and of {"target": 0.02, "o0": 0.03, "1kg": 0.98} is False
    - relabelling a synthetic input as each of the 8 (trait, ancestry) pairs gives the same removal set for every candidate
    - C4 on asthma EUR reproduces, key by key, the 15.8f2 rows with verdict_with_1kg == asthma_outlier
  </behavior>
  <action>
    1. RED: write F and G per <new_tests>; run under sbatch (cascadelake, junit) → `$Q8/red_15_8f3.txt`.
    2. Module: create src/python/ta_r4/eaf_qc_candidates.py per <interfaces> and <context>. Hygiene asserts as 15.8f
       (git grep pipeline empty; no tests import; test_storage_on_rs1.py green). `$Q8/newfile_check_15_8f3.py`: `git diff
       --numstat <start> HEAD -- src` is exactly one line, the new path, 0 deletions; `git diff --quiet <start> HEAD --
       src/python/ta_r4/orientation_eaf.py`; NC: a scratch tree diff with one byte changed in orientation_eaf.py fails it
       (`$Q8/newfile_nc_15_8f3.txt`).
    3. UKB frequency search first (login-node `find` is not allowed; sbatch `-t 00:30:00 --mem=2G`): `find -L` over
       data/r4/downloads/ukb337k (no depth limit), data/r4/inputs (-maxdepth 4), data/r4/ref (-maxdepth 4), data/raw
       (-maxdepth 5) and data/r4/ld/work/ukb337k for names matching (case-insensitive) `*mfi*`, `*info*`, `*.frq*`,
       `*freq*`, `*_af*`, `*maf*`, `*pan*ukb*`, `*panukb*`, `*ukb*af*`, and `zcat | head -1` of every UKB tile `.gz` (all
       tiles, header set printed) → `$Q8/ukb_af_search_15_8f3.txt` (each command, root, depth, rc, every hit path). Each
       hit is inspected (header) and recorded; the search is a record, not a STOP: any UKB frequency file other than the
       pinned Neale file is listed in the LOG and the question context and is not used. Then panel keys (sbatch,
       RSCRIPT absolute, `-t 03:00:00 --mem=48G`): parse check + its NC first
       (`$Q8/eafqc_panels_parse_15_8f3.txt`; failure = STOP), then `$Q8/eafqc_panels_15_8f3.R` on the wanted list of all
       production panels of fit_keys() → `$Q8/eafqc_panel_keys_15_8f3.tsv`; then assert per EUR panel the key set equals
       that of `$Q8/eafc_panel_keys_15_8f2.tsv` (sha256 73e18125…bb4d) (else STOP). Reference tables (sbatch, `-t 02:00:00
       --mem=16G`): eur489 and ukb_neale per EUR fit-key region (29) and afr661 / afr504 per AFR fit-key region (10),
       both counts read from fit_keys(), into `$Q8/eafqc_ref/` per <context> (each plink table with its window `.bim`); ukb_neale coverage of each UKB arm's variant set and its agreement with EUR_AF recorded (median > 0.05 =
       STOP); each 1kg / AFR panel's keys ⊆ its arm's table (by key or swap; else STOP); afr661 vs VCF AFR_AF at every panel SNV (|Δ| ≤
       0.00005 + 1e-12, the VCF's 4-decimal rounding; else STOP); eur489 vs EUR_AF reported (median and max |Δ|, count
       > 0.05), not gated. Write manifests/eaf_qc_derived_sha256.tsv (house format; the panel-keys TSV, every `.frq.counts`
       file and its `.bim`, and every ukb_neale region table, each with its producing command as source).
    4. Measurement driver `$Q8/eafqc_15_8f3.py` (sbatch, cascadelake, `--mem=64G`, `-t 06:00:00` for the first run, its
       elapsed time and MaxRSS recorded): `candidate_manifests(...)` → the three manifests via the render functions, and `grch37_addendum(...)` → the
       addendum manifest (its re-decided row count compared with the brief's 6 + 617 and with the 15.8f manifests'
       undetermined counts; a difference is recorded, not a STOP, since the files are the record). Then,
       before anything is built on them, the STOP checks of must_haves truth 8 via `identity_checks(...)` (reference files
       passed by path), each key by key and printed to `$Q8/eafqc_identities_15_8f3.txt`: the 83 measured fit keys (n_variants_pre_ld and n_variants both; a mismatch
       lists every differing key and is STOP — the semantics are fixed by reading run_susie_rss.R, never tuned to the
       table); C4 asthma EUR == 15.8f2 asthma_outlier-with-1000G rows, and C4 t2d EUR on asthma-join keys == the
       t2d_outlier-with-1000G rows (both set differences printed, both empty); K rows and their fit keys == 15.8f2
       n_prod_variant_sets; |K_asthma|, |K_t2d| == the two n_Sv of eafc_recommendation_15_8f2.txt. Reconcile: each
       cross-tab block sums to its denominator; the per-input row denominators, catalog and off-catalog, equal an independent recount by
       `$Q8/eafqc_recount_15_8f3.py` (reads the oriented files and catalogs directly, not the module); every
       n_var_removed_pal is 0 (else STOP); K by both ways written to `k_two_ways`; the removed-manifest
       row count equals the cross-tab count of rows removed by at least one listed flag; fit_keys rows == 815 × the 7
       candidate-scopes (read). Any miss = STOP. The trait-agnostic permutation on the real inputs (each input's rows
       relabelled as every other (trait, ancestry); removal sets byte-equal) → cross-tab `trait_agnostic`; a difference =
       STOP.
    5. Tests F and G green in one dedicated sbatch run (cascadelake; stdout `$Q8/green_fg_15_8f3_<jobid>.out`, junit
       `$Q8/green_fg_15_8f3_<jobid>.xml`, the only match of `green_fg_15_8f3_*.xml`; `-t` = 2× the driver time plus the
       reference-table time; F's runtime recorded and used to budget later jobs). 15.8f2 tests D and E run once after
       (green). NCs (`$Q8/nc_15_8f3.txt`; in-place mutation of the file the test reads, sha256 before, restored by copy
       from `$Q8/nc_bak/`, sha256 equal after; PYTHONDONTWRITEBYTECODE=1; each NC job `-t` ≥ 2× F's green time,
       `--mem=64G`), cheap pin NC first: (i) one sha256 character in eaf_qc_inputs_sha256.tsv → F fails; (ii) one sha256
       character of a `.frq.counts` row in eaf_qc_derived_sha256.tsv → F fails; (iii) one C1_anc value in the removed
       manifest → F fails; (iv) one cross-tab n and, separately, one denominator → F fails (two runs); (v) one n_var_after
       in the fit-keys manifest → F fails; (vi) C4 identity, on a scratch copy given by path: one verdict_with_1kg value
       `asthma_outlier` → `mixed` in a copy of the 15.8f2 per-row manifest, `identity_checks(..., per_row_tsv=<copy>)`
       returns a non-empty `c4_asthma` entry naming that key and empty entries for every other check; and once in place
       (restored; sha256 equal after) F fails with `c4_asthma` among its listed failures, not only the sha256 pin; (xi)
       83-row identity, same two ways: one measured n_variants changed in a copy of w3f_fit_eligibility.tsv →
       `identity_checks(..., eligibility_tsv=<copy>)` returns a non-empty `measured_fit_keys` entry naming that key and
       nothing else; in place, F lists `measured_fit_keys` among its failures; (vii) `if
       len(eafs) and "asthma" in str(eafs): return False` inserted at the top of c4_remove → G fails (ast string rule);
       (viii) `DELTA_MIN` → `0.25` in c2_remove's default → G fails; (ix) the swapped rule `1 - sum(...)` → `sum(...)` in ref_eaf → G
       fails; (x) `open("nc_side_effect", "w").close()` appended to the module → G fails (the restore deletes
       nc_side_effect in the repo root and tmp cwd and asserts `test ! -e nc_side_effect`); (xii) one sha256 character in
       neale_ukb_variants_sha256.tsv → F fails; (xiii) one sha256 character of a ukb_neale region-table row in
       eaf_qc_derived_sha256.tsv → F fails; (xiv) `AC / (2 * n_called)` → `1 - AC / (2 * n_called)` in neale_freq_table
       → G fails on the AC = 10, n_called = 100 fixture (0.95 ≠ 0.05); (xv) the swapped rule `1 - sum(...)` → `1 - af`
       in ref_eaf → G fails on the two-alt case (0.9 ≠ 0.7); (xvi) one sha256 character in
       grch37_fasta_hs37d5_sha256.tsv → F fails; (xvii) one new lift_changed_ref value in the GRCh37 addendum manifest
       → F fails; (xviii) in in_repeat_bases, the insertion offset `pos + 1` → `pos` → G fails (G gains insertion and
       deletion in / out of a repeat cases on a sliced-bases fixture); (xix) `>=` → `>` in palindrome_ambiguous → G fails
  on the 0.4 case; (xx) one pal_ambiguous_anc value in the removed manifest → F fails; (xxi) one off-catalog
  removal flag in the removed manifest → F fails; (xxii) plink_freq_table reading POS from the wrong bim column → G
  fails on the bim fixture; (xxiii) one n_var_removed_pal set to 1 in the fit-keys manifest → F fails (the asserted
  palindrome zero). In all: 23 named NCs, 24 NC runs ((iv) is two), plus the two by-path identity NCs of (vi) and (xi). A test that does not fail on
       its NC = STOP.
    6. Commit `feat(ta-r4-W3f): EAF QC candidate rules, measured on all 8 r4 sumstats inputs (C1-C5; arm and ancestry
       reference scopes; per-fit-key bounds; GRCh37 addendum to 15.8f; no rule applied) (15.8f3)`, explicit paths: module,
       test file, the four manifests and the GRCh37 addendum manifest. Then `$Q8/newfile_check_15_8f3.py` passes (else STOP).
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q158/newfile_check_15_8f3.py && git diff --quiet $(cat data/r4/tmp/w3f/q158/start_15_8f3.txt) HEAD -- src/python/ta_r4/orientation_eaf.py && test "$(sha256sum < .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_orientation_eaf_asthma_eur_complement.tsv | cut -d' ' -f1)" = cea895fc9b445bf511107a3068325aa78ad7b478c0458153281ceed579ef3ffc && test -z "$(git grep -l eaf_qc_candidates -- src workflow 'Snakefile*' config | grep -vx src/python/ta_r4/eaf_qc_candidates.py)" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import glob,xml.etree.ElementTree as E;f=glob.glob('data/r4/tmp/w3f/q158/green_fg_15_8f3_*.xml');assert len(f)==1,f;N={'test_eaf_qc_candidate_manifests_rederive','test_eaf_qc_candidate_rules_trait_agnostic_and_hygiene'};c=[t for t in E.parse(f[0]).iter('testcase') if t.get('name') in N];assert len(c)==2 and not [x for t in c for x in t if x.tag in ('failure','error','skipped')],c" && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -m pytest tests/ta_r4/test_eaf_qc_candidates.py tests/ta_r4/test_storage_on_rs1.py -q -p no:cacheprovider -k "not rederive" && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md config</automated>
  </verify>
  <done>One new src file, orientation_eaf.py unchanged; every identity holds key by key; the three candidate manifests, the derived pins and the GRCh37 addendum are committed and rebuilt by F (with the four pin manifests checked); F and G are green in their own sbatch run with every NC failing; 15.8f2's D and E still pass; no rule applied; the DRAFT and config are unchanged.</done>
</task>

<task type="auto">
  <name>Task 3: findings and the conditions line by the pre-fixed rule; targeted run under Slurm (FULL deferred to 15.8g, Q-158BATCH Q1), reconciled; records; commit (no push)</name>
  <files>.planning/HANDOFF.json, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-PLAN-INDEX.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-LOG.md, .planning/STATE.md, .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-SUMMARY.md (scratch: $Q8/eafqc_text_15_8f3.py, $Q8/targeted_15_8f3.sh, $Q8/check_15_8f3.py, $Q8/reconcile_15_8f3.txt)</files>
  <action>
    1. `$Q8/eafqc_text_15_8f3.py` (from eafc_text_15_8f2.py): reads only the three committed manifests (sha256 checked
       against HEAD's blobs); writes `$Q8/eafqc_findings_15_8f3.txt` and `$Q8/eafqc_recommendation_15_8f3.txt` (the conditions
       line; templates and rule of <question>; forbidden words asserted absent; no candidate ranked or picked), `$Q8/eafqc_tables_15_8f3.sha256` (crosstab, removed,
       fit_keys), `$Q8/eafqc_question_15_8f3.txt` (the line-1 BODY only, without `Question Q-158QC (<date>): `; asserted not to start
       with `Question`) and `$Q8/eafqc_text_15_8f3.log` (R1–R4, R2 informational, and the
       unverifiable removals per candidate with their counts; which candidates qualify). Pilot membership: a separate
       script `$Q8/eafqc_pilot_log_15_8f3.py` counts removed rows that are names-only members in
       `$Q8/eafc_pilot_members_15_8f2.tsv` (sha256 checked) and writes only to the LOG entry; the text script never
       opens that file (asserted by ast: no string constant naming it). NC: a scratch copy of the fit-keys manifest
       with one `crosses` value set makes the script's R2 for that candidate change, shown in the log (then discarded).
    2. No FULL (deferred to 15.8g per Q-158BATCH Q1). `$Q8/targeted_15_8f3.sh` under sbatch (`--constraint=cascadelake`,
       `--mem=128G`; `-t` = 2× the measured times of the selected heavy tests (F, 15.8f2's D, and the selected files' own
       durations read from full_15_8f2.xml) + QUICK + PINS): pytest on the file list `$Q8/targeted_files_15_8f3.txt` plus
       the two new ids, then QUICK (`tests/ta_r4 -m 'not r4_heavy'`) and PINS (tests/m3/test_source_freeze_pins.py), each
       with `--junitxml=$Q8/targeted_15_8f3_<part>.xml`; MaxRSS recorded; tests/m3/sparse_parent_benchmark.tsv restored
       after.
    3. `$Q8/check_15_8f3.py` (from check_15_8f2.py, per id): (a) the collected id set == `$Q8/targeted_ids_start_15_8f3.txt`
       ∪ this plan's 2 ids, so 0 removed and exactly 2 added; (b) the 2 new ids passed; (c) every other id has the outcome
       it has in full_15_8f2.xml (0 outcome changes; an id absent there is STOP); (d) 0 failed. Checker NCs:
       full_15_8f2.xml with one selected id's outcome changed to failure makes (c) fail; the start id list with one id
       removed makes (a) fail. Arithmetic in `$Q8/reconcile_15_8f3.txt`. Any miss = STOP.
    4. HANDOFF (one script, data/r4/tmp/w3f/handoff_edit.py pattern): `W3f158f2_Q158EAFC_pending` → `ANSWERED 2026-11-27
       (Carter Q-158EAFC "Treat as a data defect: plan a correction", DEC-2026-11-27-ta-r4-eaf-complement-correction-planned);
       see 15.8f3`, old text kept under `W3f158f2_Q158EAFC_pending_PRE_15_8f3`; add `W3f158f3_Q158QC_pending` (findings
       sha256, the three table sha256, the qualifying candidates; reference source per arm; kriging_rss not run and why);
       `W3f158_asthma_eur_grch37_fasta` → `CLOSED 2026-11-27 (Carter Q-158BATCH Q2, DEC-2026-11-27-ta-r4-q158batch): hs37d5
       pinned (manifests/grch37_fasta_hs37d5_sha256.tsv); 15.8f GRCh37 addendum recorded`, old text kept under
       `W3f158_asthma_eur_grch37_fasta_PRE_15_8f3`; add `W3f158f3_full_deferred` (FULL deferred to 15.8g per
       Q-158BATCH Q1; 15.8g unions every 15.8 SUMMARY's `## New test ids`); add `W3f158f4_disclosure` (15.8f4 drafts the
       disclosure sentence from the measured numbers and has the single wording stop, Q-158BATCH Q4; it also rewrites the
       oriented sumstats, Q-158BATCH2 Q1, and drafts the kriging_rss post-lock diagnostic clause, Q-158BATCH2 Q4; pre-lock
       pilot fits are not re-run; catalogs are NOT rebuilt after the rewrite and 15.8f4 proves them byte-identical and
       each fit subset == catalog ∩ filtered input; 15.8f4 runs targeted tests plus its r4_heavy input test, 15.8g's FULL
       is the single full check; its disclosure states the pre-lock pilot fits predate the correction; A1 / QTL
       secondaries read their arm's filtered copy under an arm-scope rule, Q-158BATCH3 Q3; a min-LD crossing → plan the
       code fix, Q-158BATCH3 Q4); add `W3f158f3_ukb_af_absent` = `RESOLVED 2026-11-27 (Carter Q-158UKAF,
       DEC-2026-11-27-ta-r4-ukb-af-neale-download): Neale lab UKB round 2 variants pinned (sha256, manifest) as the
       A3_ukb / A3_ukb_isect reference; an approximation of the 337k panel sample (n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release
       description and 337k per Weissbrod et al. 2020 / PolyFun, both cited, not measured)`; `resume_on_reconnect` = await Carter Q-158QC (orchestrator writes
       the reply and its sha256), then plan 15.8f4 for the chosen rule (Hold → nothing; Other → as written), then re-plan
       15.8g; `suite_baselines_ta_r4_latest` unchanged (full_15_8f2.xml; the targeted run is recorded under
       `W3f158f3_targeted_run`, not as a baseline). Key count after == before + added; every
       pre-existing string value still present.
    5. PLAN-INDEX 15.8f3 row `COMPLETE (ends at the Q-158QC STOP)` with commits, headline counts per candidate (each with
       its denominator), the qualifying candidates, the targeted run and `FULL deferred to 15.8g (Q-158BATCH Q1)`. STATE ★ RESUME HERE — LATEST ★ (NEXT = Carter Q-158QC; 15.8f4 not yet planned;
       15.8g HELD; NOT PUSHED); prior block SUPERSEDED. LOG entry: gates (EAFC added, NCs); DEC; the 15.8g diff; input pins
       and the AFR seeded check; plink path, version and sha256; reference tables and the identity checks (afr661 vs
       AFR_AF; eur489 vs EUR_AF reported); panel keys (parse check, NC, EUR equality with 15.8f2); every truth-7 identity;
       the recount; the permutation result; the UKB frequency search record; the Neale fetch record (status, size, ETag,
       definitions found), its column identities, build check, coverage and EUR_AF agreement, and the approximation; which measure_fit_eligibility helpers were
       imported and what was re-implemented; the sentence `Arm-scope rules act on every production arm, but each arm is checked against a different reference population (1000 Genomes EUR 489 for the 1kg and identity EUR arms, the Neale lab UK Biobank frequencies (n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release description, cited, not measured) for the UKB arms, 1000 Genomes AFR661 or AFR504 for the AFR arms), so they give the arms different variant inputs and turn the LD-reference contrast into a QC contrast; only input-level rules (C1 ancestry scope, C2 ancestry scope, C3, C4, C5) keep every arm on identical variant inputs.`; the pilot-membership
       count, the members file sha256, and that it appears nowhere else; kriging_rss not run here and
       pre-registered as a post-lock diagnostic (Q-158BATCH2 Q4); F/G green job id and runtimes; NC results; the rule and the qualifying candidates with counts; hs37d5 fetch, contig check, per-contig md5 and the GRCh37
       addendum; `FULL deferred to 15.8g per Q-158BATCH Q1` with the targeted run's selection and reconciliation; Q3 (both
       arm-scope options kept) and Q4 (15.8f4 drafts the disclosure sentence and has the single wording stop); Q-158BATCH2
       (15.8f4 rewrites the oriented sumstats; the palindrome rule and its measured counts; 0.1 only at Q-158QC;
       kriging_rss pre-registered as a post-lock diagnostic, clause in 15.8f4) and the orchestrator's 2026-11-27
       decisions (hs37d5 fallback, Neale ETag not a STOP, 83-row identity a STOP, pilot fits not re-run, R2
       informational); Q-158BATCH3 (palindrome rule kept, MAF from reference, the C2 union as the orchestrator's reading;
       off-catalog removals measured; Q3 / Q4 for 15.8f4) and the orchestrator's 15.8f4 decisions (catalogs not rebuilt
       and proven byte-identical; targeted tests + r4_heavy input test, single FULL at 15.8g; disclosure says the pilot
       fits predate the correction); the LOCKED_PATHS fact: the new module (src/python/ta_r4) and the two data_sources.yaml
       entries (config/ta_r4) sit under r4_lock_gate.LOCKED_PATHS, so they are frozen at the W4a-T3 lock like everything
       else there (no change made for it); the real fit semantics used (B2) and K two ways. SUMMARY with `## New test ids` (the 2
       ids, junit form) and `## Declared spec updates`: none.
    6. PINS (`pytest tests/m3/test_source_freeze_pins.py`); `git fsck --connectivity-only` before and after; commit
       `docs(ta-r4-W3f): 15.8f3 — EAF QC candidate rules measured, targeted run reconciled (FULL at 15.8g), records; stops
       at Q-158QC (no push)`,
       explicit paths. No push.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 data/r4/tmp/w3f/q158/check_15_8f3.py && test -s data/r4/tmp/w3f/q158/eafqc_findings_15_8f3.txt && test -s data/r4/tmp/w3f/q158/eafqc_recommendation_15_8f3.txt && ! grep -qiwE 'lead|because|recommended' data/r4/tmp/w3f/q158/eafqc_findings_15_8f3.txt && /rs1/researchers/c/ckclinto/conda_envs/smoke_dev/bin/python3.11 -c "import json,yaml;h=json.load(open('.planning/HANDOFF.json'));s=json.dumps(h);assert 'W3f158f3_Q158QC_pending' in s and 'W3f158f2_Q158EAFC_pending_PRE_15_8f3' in s;d=yaml.safe_load(open('config/ta_r4/decision_rules.yaml'));assert d['locked'] is False;assert 'n_regions_min: 7' in open('config/ta_r4/decision_rules.yaml').read()" && test -z "$(git status --porcelain -- .planning/HANDOFF.json .planning/STATE.md .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-SUMMARY.md)" && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>Findings and the conditions line written by the pre-fixed rule (every qualifying candidate listed, unranked; no pilot count outside the LOG); targeted run reconciled per id against full_15_8f2.xml (0 removed, 2 added passing, 0 outcome changes; FULL deferred to 15.8g); records committed with explicit paths; HANDOFF points at Q-158QC; 15.8g held; the DRAFT is unchanged; nothing pushed.</done>
</task>

<task type="checkpoint:human-action" gate="blocking">
  <name>Task 4: STOP — Q-158QC, Carter chooses the QC rule (or Hold)</name>
  <files>(none written by the executor; the orchestrator writes W3f-carter-15-8-Q-158QC-reply-<date>.txt)</files>
  <what-built>Three candidate manifests (sha256 in `$Q8/eafqc_tables_15_8f3.sha256`), reference-frequency tables and panel keys pinned, findings and conditions lines. Q-158EAFC recorded; 15.8g held behind 15.8f3 and 15.8f4.</what-built>
  <action>
    1. Return the checkpoint with Q-158QC in the two-line format of <question> (line 1 = `Question Q-158QC (<date>): ` + the body in
       `$Q8/eafqc_question_15_8f3.txt`, not retyped; the orchestrator adds the prefix with its own date and shows Carter
       line 1 itself), and for the
       orchestrator to show: per candidate × scope the cross-tab
       blocks `removed` (by input and class), `overlap_15_8f2`, `known_rows`, `contradicted`, `arm_invariance`,
       `applicability`, `arm_coverage`, `unverifiable`, `reference_af_source`, `reference_identity`; every fit-keys row with a non-empty `crosses`; the
       removed rows of K; what `na`, `no_reference`, `chain_unresolved` and `undetermined` mean; that EAF cannot show which
       allele BETA refers to; that the UKB arms' reference is the Neale lab frequency (n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release description, cited, not measured)), an approximation
       of the 337k unrelated white-British UKB LD panel sample (per Weissbrod et al. 2020 / PolyFun, the panel manifest's source, cited, not measured), with its coverage and 1000G EUR agreement (`reference_coverage`, `reference_identity`);
       that arm-scope rules act on every arm but against a different reference population per arm, so they still give
       the arms different variant inputs, and only input-level rules keep them identical; the `ukb_arm_ancestry_scope`
       block; for C1 / C2 the `removed_palindromic` block and that the counts shown include the palindrome rule (what the
       rule will actually remove); R2 crossings (informational); that kriging_rss was not run and is pre-registered as a
       post-lock diagnostic (Q-158BATCH2 Q4);
       that C3 can act on 2 of 8 inputs. Options in the <question> order, `Hold` first, none labelled Recommended. No pilot
       credible-set information is shown.
    2. Stops even under --auto / yolo / --chain; the executor selects nothing, writes no reply file and edits nothing.
  </action>
  <verify>
    <automated>cd /gpfs_common/share01/clintonlab/ckclinto/coloc_analysis && test -z "$(ls .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158QC-reply-*.txt 2>/dev/null)" && git diff --quiet HEAD -- .planning/amendments/osf-amendment-r4-DRAFT.md</automated>
  </verify>
  <done>The question is presented; no reply file was written by the executor; 15.8f3 is complete. The orchestrator writes Carter's reply, states its sha256, and plans 15.8f4 for the rule he names.</done>
  <resume-signal>Orchestrator: Carter's reply file written and its sha256 stated. `Hold` → nothing follows until Carter re-decides; a candidate label (the two arm-scope labels in full) → plan 15.8f4 (ta-r4-W3f-eaf-qc-rule-implement) to implement it on all 8 inputs at its primary tolerance; `C5 (no filter, disclose only)` → 15.8f4 drafts the disclosure sentence for its own approval question; `Other` → as Carter writes.</resume-signal>
</task>

</tasks>

<threat_model>
## Trust Boundaries
| Boundary | Description |
|----------|-------------|
| relayed choice context → record | Carter read a chat summary, not line 1 of the reply file; only the file is gated, the relay is labelled as context |
| external files → measurement | hs37d5 (one download, pinned by sha256, contig lengths checked against the VCF header), the Neale UKB variants file (one download, pinned by sha256 + ETag, columns and build verified), 1000G VCFs and EUR bfiles, sample lists, GBMI EUR / AFR raw files, the AFR lift record, the 8 inputs, panels (variant tables only); each opened file pinned by sha256 and re-checked by test F |
| executor → Carter's decision | a ranking could steer the choice; the conditions rule is fixed in this plan before measurement, lists every qualifying candidate unranked, and no option is labelled Recommended |
| pre-lock blindness | QC rules could be tuned to the analysed associations; no z, LD matrix, fit or PIP is read; the names-only pilot-member count goes to the LOG only |

## STRIDE Threat Register
| Threat ID | Category | Component | Disposition | Mitigation Plan |
|-----------|----------|-----------|-------------|-----------------|
| T-r4-158f3-01 | Tampering | reference, raw and derived files | mitigate | house-format pins; test F re-checks size + sha256 of every input and regenerates every plink table byte for byte; NCs (i), (ii) |
| T-r4-158f3-02 | Tampering | a rule tailored to one trait | mitigate | c*_remove take no trait / ancestry argument (ast) and one code path runs all 8 inputs; real-data permutation check; applicability reported; NC (vii) |
| T-r4-158f3-03 | Tampering | reconstructed counts drifting from the fit's semantics | mitigate | the 83 measured fit keys are a key-by-key identity (STOP), semantics read from run_susie_rss.R, never tuned to the table |
| T-r4-158f3-04 | Elevation | auto-mode answering Q-158QC | mitigate | first option `Hold`; executor never writes the reply; orchestrator states its sha256 |
| T-r4-158f3-05 | Information disclosure | pre-lock results via kriging_rss or pilot fits | mitigate | kriging_rss not run (pre-registered post-lock diagnostic); panels read as $variants only (getParseData + NC); no fit object read; the 15.8f2 names-only members table is counted into the LOG only |
| T-r4-158f3-06 | Repudiation | supersession of Q-158PAL A / Q-158AEI | mitigate | append-only DEC naming both entries and the clause superseded; cmp-equal quote; earlier entries byte-unchanged (prefix cmp) |
| T-r4-158f3-07 | Information disclosure | push / OSF | accept | none in 15.8 |
</threat_model>

<verification>
- Gates pass incl. Q-158EAFC with NCs; the EAFC DEC committed with a cmp-equal quote, the relay and the supersession;
  15.8g depends on 15.8f3 and 15.8f4 with the hold-note paragraph; one new src file and orientation_eaf.py unchanged;
  every truth-7 identity holds key by key; three manifests rebuilt by F; F and G green with every NC failing; the targeted
  run reconciled against full_15_8f2.xml (FULL deferred to 15.8g); hs37d5 pinned and the GRCh37 addendum recorded; records committed; Q-158QC presented with `Hold` first; no rule applied; DRAFT and config unchanged;
  decision_rules.yaml locked false; n_regions_min 7; nothing pushed.
</verification>

<success_criteria>
- Carter can see, for each candidate rule applied identically to all 8 inputs (and which production arms it changes), what it removes (by input, region, class,
  repeat), from which production fits, whether any fit's eligibility or LD-overlap bound changes, whether it removes
  every known defective row in every fit that holds it, whether it removes rows the other sources support, and whether
  it is the same across arms, before any correction is implemented.
</success_criteria>

<output>
After completion, create `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/ta-r4-W3f-eaf-qc-rule-design-SUMMARY.md`
</output>
