# DECISIONS.md

Load-bearing decisions made during project setup. Every entry is dated,
names the alternatives considered, and states the **why** — so that future-
Carter and future-Claude can re-derive or override the choice with
context.

**2026-04-29 reconciliation note (quick task `260429-l1e`):** This file
was reconciled to Amendment §12 spec on 2026-04-29 against the
authoritative source at
`.planning/amendments/PROJECT-AMENDMENT-2026-04-22-genome-wide-reframe.md`.
**Zero substantive drift** identified from the post-pivot ADR landings.
The four §12 ADR entries land as standalone DEC entries in this file; the
fifth (ADR-2026-04-22-05) is captured implicitly via REQUIREMENTS.md and
flagged for Carter's review rather than promoted unilaterally.

| §12 ADR | Status | Landing |
|---------|--------|---------|
| ADR-2026-04-22-01 "Genome-wide reframe" | Standalone DEC | DEC-2026-04-22-01 (this file, line 373) |
| ADR-2026-04-22-02 "AoU AFR LD default" | Standalone DEC | DEC-2026-04-22-04 (this file, line 483) |
| ADR-2026-04-22-03 "Track A as validation subset" | Standalone DEC | DEC-2026-04-23-01 (this file, line 533) |
| ADR-2026-04-22-04 "MTAG --overlap non-negotiable" | Standalone DEC | DEC-2026-04-22-03 (this file, line 447) |
| ADR-2026-04-22-05 "Novel-variant discovery as co-equal aim w/ locked comparator catalogs" | **Implicit (Decision pending)** | REQUIREMENTS.md REQ-NOVELTY-CLASS-1 through -5 + REQ-CATALOG-VERSION-LOCK + Amendment §7 OSF pre-registration anchor |

ADR-2026-04-22-05 has not been promoted to a standalone DEC-* entry. Its
substantive commitments live across REQUIREMENTS.md REQ-NOVELTY-CLASS-1
through -5, REQ-CATALOG-VERSION-LOCK, and Amendment §7 (the OSF
pre-registration anchor for the five discovery classes with locked
comparator catalogs: GWAS Catalog, Pickrell 2016, Watanabe 2019, Open
Targets Genetics L2G, ClinVar). **Flagged for Carter's review** — do not
promote unilaterally; if Carter wants a standalone DEC-2026-04-22-05
entry to mirror the four above, that is a separate quick task with
explicit approval.

Pre-pivot decisions (e.g., the 2026-04-09 "Scope tier: T1 spine in full
+ T1→T2 checkpoint" entry below at line 32; the 2026-04-21 Phase 2
Recovery entry; etc.) are **preserved verbatim** per Carter's standing
"preserve all decisions from pre-pivot" directive — these reflect
decisions made under the pre-pivot frame, are dated, and remain
immutable historical record. Pair this reconciliation with the
2026-04-28 `260428-pj4` pass on PROJECT.md + REQUIREMENTS.md (commits
`70db503`, `56fd413`, `927b5eb`); together these close the M0
documentation alignment for all four `.planning/` files Amendment §12
names.

---

## 2026-04-09 — Repo scope: canonical here, data symlinked

**Decision:** `/gpfs_common/share01/clintonlab/ckclinto/coloc_analysis/` is
the **canonical git repo**. It tracks code (`src/`), config, small tables,
planning state, and symlinks that point at data on `/rs1`. Actual data bytes
never live in the repo.

**Alternatives considered:** (a) Canonical on `/rs1` where the code already
lived, with a thin GPFS pointer; (b) Full code + data mirror into GPFS
(~32 GB); (c) Two-repo split (planning on GPFS, code on `/rs1`).

**Why:** GSD already had planning artifacts in the GPFS directory and the
user wants **one** auditable home for the manuscript code. Data is already
on `/rs1` and there's no reason to duplicate 30 GB of harmonized sumstats.
Symlinks let a fresh clone on the same HPC inherit the data layout without
any mirror step.

**How to apply:** Any new code, config, or planning artifact goes in this
directory and is committed. Any new data goes to `/rs1` and is symlinked in.

---

## 2026-04-09 — Scope tier: T1 spine in full + T1→T2 checkpoint

**Decision:** Plan T1 phases (Phase 0, 1, 2, 5, 9) in full detail up front.
Plan T2 phases (3, 4, 8) as conditional — planned at Checkpoint #1 if T1
results support Nature Genetics ambition. T3 (6, 7, 10) planned only if
Checkpoint #2 lights green.

**Alternatives considered:** (a) T1 + T2 full for Nature Genetics target;
(b) All tiers including T3.

**Why:** Rigor over speed is the binding constraint, but scope creep is
the biggest risk. Every T2 and T3 phase depends on T1 outputs, so nothing
is lost by gating them. The T1 set alone is an honest AJHG submission, and
the decision to go for Nature Genetics vs. AJHG should be evidence-based,
not ambition-based.

**How to apply:** `/gsd-plan-phase` is run for T1 phases now and T2/T3
phases only after the corresponding checkpoint .md file is written with a
"go" verdict.

---

## 2026-04-09 — Data access runs in parallel from Day 1 (Phase 0 Track 0a)

**Decision:** DUA applications for UK Biobank, UKB-PPP, deCODE pQTL,
FinnGen, MVP, All of Us, BBJ, and Pan-UKBB are a dedicated **parallel
sub-track** inside Phase 0 (Track 0a) that **kicks off on the first
working day** and does **not** block any other phase work.

**Alternatives considered:** (a) Treat DUAs as a serial gate before
Phase 2 (3-way QTL coloc); (b) Defer DUAs until after T1 is complete and
the Nature Genetics pivot is decided.

**Why:** DUAs take weeks to months. Treating them as gates would stall
Phase 2 indefinitely and drag out the revision. Treating them as parallel
work lets Phase 0 infrastructure + Phase 1 fine-mapping proceed while
applications sit in queues. This was `GSD_BRIEFING.md` §5.2 gap #1 — the
single longest critical path in the project. REQ-1 enforces it.

**How to apply:** `.planning/data_access.md` is the tracker. Every DUA
row has `date_submitted`, `expected_lead_time`, `tracking_id`, `status`,
and `contact`. `/gsd-progress` surfaces "blocked on DUA X" for any phase
downstream of a pending DUA.

---

## 2026-04-09 — Data access verified — critical path dissolves

**Decision:** Six of the eight data providers originally treated as DUA
gates are actually **open-access summary statistics**. Only UK Biobank
main (individual-level, not needed for sumstats coloc) and All of Us
Controlled Tier (gated on an NC State institutional DURA) are real
access gates. **Data access is no longer the longest critical path**
in this revision.

**What verification found** (full details in `data_access.md`):

| Source | Was assumed | Actually is |
|---|---|---|
| UKB-PPP pQTL | Full UKB DUA + PPP-specific application, weeks | Open on Synapse `syn51364943` with a certified-user profile, same-day |
| deCODE pQTL | Email request, weeks | Open direct download at `decode.com/summarydata`, no account |
| FinnGen | DUA, weeks | Click-wrap registration form, same-day to next-day |
| Pan-UKBB | DUA per the UKB umbrella | Open CC-BY-4.0 anonymous S3 download |
| BBJ | JSPS-routed DUA, weeks | Open NBDC download `hum0197-v3`, no account |
| MVP | VA approval, 8-16 weeks | **Individual-level is CLOSED to non-VA researchers** — but sumstats are on dbGaP `phs001672` with no DAR, same-day |
| UK Biobank main | DUA, ~15 weeks, £3-9K+ | Still a real DUA — but **not needed** for sumstats-level coloc, MR, or replication work. Deferred to "not-needed-unless". |
| All of Us Controlled Tier | DUA, 4-6 weeks | Requires NCSU to have a signed institutional DURA. If in place, ~2 business days for account activation. **This is the one real gate.** |

**Why this matters:**

- Phase 2 (3-way QTL coloc — the highest-leverage methodological change in
  the revision) is no longer DUA-gated. All three QTL spines (GTEx, UKB-PPP,
  deCODE) can be downloaded on Day 1.
- Phase 9 (replication) has no DUA-gated sources in its primary path
  (FinnGen, GBMI, BBJ, Pan-UKBB, MVP dbGaP are all open).
- The only surviving gate is All of Us access for Phase 8 PRS work, and
  that's a T2 phase anyway — it doesn't block the T1 spine at all.

**The single Day-1 action that matters:** Contact NC State's Signing
Official to confirm whether an All of Us institutional DURA is in place
for NCSU. If yes, AoU access is ~2 days of per-researcher training +
account activation. If no, starting a DURA at NC State is now the
single slowest step in the revised access tracker.

**Alternatives considered:** (a) Treat everything as DUAs anyway and
submit them all on Day 1 regardless — wasteful; (b) Only verify the ones
that matter for the next phase — leaves landmines in later phases. Doing
the verification up front was the right call.

**How to apply:**

1. REQ-1 has been amended to describe the verified Day-1 checklist instead
   of a blanket "submit all DUAs in parallel".
2. `.planning/data_access.md` lists verified URLs, access models, and a
   revised gates table.
3. Phase 0 planning should include the Day-1 checklist as slices instead
   of "track DUA applications".
4. Phase 8 planning (T2, gated on CP#1) must start with "confirm AoU DURA
   status with NC State's Signing Official" as slice 0 — everything else
   in Phase 8 depends on it.
5. UK Biobank main DUA stays deferred. Revisit only at Phase 8 planning
   if the PRS work decides Pan-UKBB sumstats are insufficient.

**Limit of the verification:** A verification pass via web research is not
the same as actually completing the registrations, so the Day-1 checklist
is still real work — it's just "download and register" work, not
"apply-and-wait" work. Also, the research agent could not scrape the
deCODE summarydata portal (client-side rendering), so that one still needs
a manual browser visit before pipeline paths are hardcoded.

---

## 2026-04-09 — Legacy code reuse: refactor in place, extend the Snakemake workflow

**Decision:** Treat the recovered `src/legacy/` tree as the seed for the
revision, not as a read-only museum. Phase 0 audits what works; Phase 1
upgrades `run_coloc.R` (coloc.abf) to coloc.susie by extending the existing
`run_susie_rss.R`; MR / PGS Snakemake rules get fleshed out from their
current stubs rather than rewritten from scratch.

**Alternatives considered:** (a) Preserve `src/legacy/` as read-only and
write an entirely new pipeline in `src/R`, `src/python`, `src/snakemake`;
(b) Hybrid — keep the Snakemake rule structure, rewrite specific scripts
where `Revision_Plan.md` identifies methodological problems.

**Why:** The exploration discovered the prior code is **far more mature
than the planning docs hinted**: 182 files, ~11.5 MB, a complete Snakemake
workflow with modular rules (`finemap`, `mr`, `pgs`, `qc`, `ld_reference`,
`sumstats`, `regions`, `multitrait`), working `run_susie_rss.R`, and a
~7,150-row genome-wide coloc manifest. Rewriting from scratch would waste
weeks on infrastructure that already works (sumstats harmonization, LD
building, locuszoom plotting). The revision's **methodological** problems
— not the pipeline's engineering — are the target.

**How to apply:** New/rewritten scripts land in `src/R/`, `src/python/`,
or `src/snakemake/`. Legacy scripts under `src/legacy/` are never edited;
they're either (a) the reference that the new version replaces, (b) a
dependency imported until the new version lands, or (c) a module that's
fine as-is and stays under `src/legacy/` indefinitely (e.g. the LD-builder
utilities). The phase plans are explicit about which category each legacy
file falls into.

---

## 2026-04-09 — Historical backup tarball stays on /rs1

**Decision:** The 77 GB `coloc-attempt1-backup.tar.gz` and the 532 GB
`region_analysis/tmp/` scratch workspace at `/rs1/researchers/c/ckclinto/
coloc_analysis/` are **not extracted, not copied, and not referenced
from git**. They're referenced from this file and from
`src/legacy/README.md` and `archive/pre-revision-2026/prior-packages/
README.md` so they can be found if needed.

**Alternatives considered:** (a) Extract and diff against the live tree to
find unique files; (b) Delete to free space.

**Why:** Zero-cost preservation is the right trade-off. We already have
the live `/rs1/.../coloc_analysis/` tree as the authoritative source; the
backup tarball is redundant unless we discover something missing. Extracting
77 GB would cost scratch space and time for an unknown return. Deleting
would discard the only place where the *exact* pre-revision state is frozen.

**How to apply:** Do not touch. If the live `/rs1` tree changes, this
file should be updated with the new delta.

---

## 2026-04-09 — GSD mode: solo + branch isolation (not worktree)

**Decision:** GSD runs in `mode: solo` with `git.isolation: branch`.
Worktree isolation is disabled.

**Alternatives considered:** `mode: solo` + `git.isolation: worktree`
(GSD default).

**Why:** GPFS shared filesystems and git worktrees are a known-bad pairing
(`GSD_BRIEFING.md` §4). Locking semantics on GPFS produce spurious worktree
corruption. Branch isolation keeps everything in the main repo and moves
between branches for phase isolation, which GPFS handles fine.

**How to apply:** `.planning/config.yaml` (produced by `/gsd-new-project`)
must set these values. Do not accept the default worktree mode.

---

## 2026-04-09 — Target journal order

**Decision:** Nature Genetics → American Journal of Human Genetics → Nature
Metabolism → Cell Genomics → Genome Medicine.

**Alternatives considered:** The original Revision_Plan listed only NG →
AJHG → CellGen → GenMed; Nat Metab was missing despite being a natural fit
for a cardiometabolic paper with a PRS deliverable (REQ-10, from
`GSD_BRIEFING.md` §5.2 gap #10).

**Why:** Nature Metabolism is the right home for this paper if T1+T2 lands
but doesn't support a Nature Genetics pitch. It's a step up from AJHG on
the metabolism axis and a step down from Nat Genet on the human-genetics
axis. Slotting it between AJHG and Nat Genet in the ranked order matches
the expected outcomes at each tier decision checkpoint.

**How to apply:** `manuscript/cover_letter/` has one versioned cover
letter per target journal. Checkpoint #2 decides between Nat Genet
(T1+T2+T3) and Nat Metab (T1+T2). REQ-10 locks this in.

---

## 2026-04-09 — All of Us: already have Controlled Tier; workbench-in / summary-out strategy

**Decision:** Carter already has All of Us Controlled Tier access. AoU
individual-level data stays inside the Researcher Workbench (Google Cloud).
Summary statistics and aggregate metrics can be exported. The pipeline
architecture for AoU-touching phases is:

- **Phase 9 (replication, T1):** Export GWAS summary statistics from AoU
  (either pre-computed or by running GWAS inside the workbench), bring them
  back to HPC, and run replication comparison alongside FinnGen / BBJ /
  MVP / etc. on HPC.
- **Phase 8 (PRS, T2):** Upload PRS-CSx weight files (~MBs, trained on HPC
  from public sumstats) into the workbench → score AoU participants against
  the weights inside the workbench → compute all validation metrics
  (R², AUC, Hosmer-Lemeshow, calibration slopes, NRI, DCA) inside the
  workbench → export summary-level performance tables and plots.

**Alternatives considered:** (a) Skip AoU entirely — we have 5+ replication
cohorts, but AoU uniquely adds Hispanic representation, which is valuable
for the cross-ancestry equity story; (b) Move the entire pipeline into the
workbench — overkill, expensive, and loses Snakemake reproducibility.

**Why:** The Researcher Workbench is a walled garden for individual-level
data. The upload-weights / score-inside / export-summaries pattern is the
standard approach for external PRS validation against AoU and keeps 95% of
the pipeline on HPC where Snakemake reproducibility is enforced.

**How to apply:** Phase 8 planning must include workbench-specific slices:
(1) package PRS weights for upload, (2) write a workbench-compatible scoring
script (PLINK2 or Hail — both available in AoU), (3) write a validation
metrics script that runs inside the workbench, (4) define the summary-level
export format. Phase 9 planning needs a slice for AoU GWAS sumstat export.

---

## 2026-04-09 — Git config scope: local only, no global changes

**Decision:** `git config user.name` and `user.email` are set **locally**
for this repo only (`Carter K. Clinton`, `ckclinto@ncsu.edu`). Global git
config was left untouched.

**Why:** No durable instruction exists to modify Carter's global git
config. Local scope is sufficient and reversible.

**How to apply:** If the institutional email is wrong, run
`git config user.email <correct>` inside this directory to override.

---

## 2026-04-09 — Public-data-only policy

**Decision:** Every GWAS / QTL / single-cell / reference dataset used in
this project must be **publicly available** or available under **standard
academic DUAs**. No wet-lab work, no industry data, no proprietary sources.

**Why:** This constraint was set before the GSD session started
(`GSD_BRIEFING.md` §4). It's enforced by Phase 10's "computational
substitute for wet-lab validation" design (Enformer + Borzoi + Sei +
AlphaMissense + public MPRA).

**How to apply:** Every new data source added to
`config/data_sources.yaml` must have a `license` field and a `public: true`
field. DUAs count as public for this purpose as long as they're open to
academic researchers.

---

## 2026-04-21 — Phase 2 Recovery: Z -> SuSiE -> Y -> CP#1-final sequence

**Decision:** Phase 2 first-production (2026-04-20) returned 0 Tier A signals from 1,010 colocalizations. Rather than sign CP#1-final on this state and trigger the AJHG fallback, adopt a 4-stage recovery plan authored in `.planning/phases/02-3-way-qtl-colocalization/RECOVERY_PLAN.md`:

1. **Stage 1 (Z):** Diagnose + fix the trait-pair coloc gap (`results/multitrait/coloc_summary.tsv` = 1 byte) via `/gsd-debug multitrait_coloc_empty`.
2. **Stage 2:** Raise Phase 1 SuSiE credible-set yield from 12/96 to >= 40/96 via `/gsd-debug susie_credible_set_yield` — address Category A (identity-LD fallback) by computing proper LD from 1000G, Category C (variant mismatch) via rsid/chr:pos harmonization, and introduce coloc.abf fallback for true-no-signal regions (Wallace 2021).
3. **Stage 3 (Y):** Expand gene scope via new sub-plan `02-07-distal-gene-scope-expansion` (`/gsd-plan-phase`) — add published distal regulatory targets (FTO->IRX3/IRX5, CDKN2A/B->ANRIL, APOE->TOMM40/APOC1, SH2B3->ATXN2/BRAP). Pre-register expansion criterion BEFORE re-running.
4. **Stage 4:** Full pipeline re-run + tier re-evaluation + CP#1-final decision via `/gsd-execute-phase` tail + `/gsd-verify-work`.

**Alternatives considered:**
- **X (Accept + AJHG):** Sign CP#1-final as-is, pivot to methods paper. Compliance-clean but discards substantial scientific value — the 26-row FTO signal with PP.H3=0.86, PP.H4=0.11 is textbook "shared locus, distinct causal variants" pointing at IRX3/IRX5 rather than FTO. Signing on a scope artifact would misrepresent the pipeline's output as a biological null.
- **Y alone (skip Z + SuSiE diagnostic):** Expand gene scope without fixing trait-pair coloc or SuSiE yield. Would likely still produce 0 Tier A because tiering joins QTL coloc onto trait-pair coloc and 88% of regions lack credible sets regardless of gene scope.

**Why this sequence:**
- **Z first** because it's cheap and diagnostic (2-4 hrs) — establishes whether the trait-pair gap is (a) cascading from empty tier3, (b) a missing Snakemake target, or (c) downstream run errors.
- **SuSiE second** because it's the structural bottleneck — gene-scope expansion only pays off at regions producing credible sets; trait-pair coloc gate is tied to finemap_tier3_coloc.tsv.
- **Y third** because with credible sets in place at more regions, expanded gene queries have something to colocalize against.
- **CP#1-final last** so the signing decision is made on corrected data, not artifact.

**Pre-registration obligation:** Stage 3's gene-scope expansion MUST be pre-registered as an OSF amendment BEFORE re-running, to avoid p-hacking critique. Criterion: "For each curated region, add distal regulatory gene targets supported by at least one of: (a) published Hi-C or promoter-capture-Hi-C enhancer-promoter link, (b) ABC model score > 0.015, (c) published CRISPRi or MPRA evidence, (d) eQTL coloc in at least one GTEx tissue with PP.H4 > 0.5, each published in a peer-reviewed article with DOI prior to 2026-04-21."

**How to apply:** Every step lands via a GSD command (`/gsd-debug`, `/gsd-plan-phase`, `/gsd-execute-phase`, `/gsd-verify-work`) with atomic commits. No direct source edits outside GSD workflows. All stage artifacts live under `.planning/phases/02-3-way-qtl-colocalization/` and `.planning/debug/`. Checkpoint outcomes update STATE.md and this file.

---

## 2026-04-21 — Pre-registration: Distal gene-scope expansion (RECOVERY_PLAN Stage 3, Option C)

**Decision:** Amend the QTL colocalization manifest to include **distal regulatory gene targets** for the two curated regions with existing GWAS-pair successes. First-pass scope is minimal (no Phase 1 re-fits): **IRX3 at FTO_16q12, ATXN2 at SH2B3_12q24**. Expansion to IRX5 / BRAP deferred pending first-pass tier outcome.

**Rationale (strategic scope — "Option C", 2026-04-21):**
- FTO_16q12 EUR has `PP.H4=0.1142` with `PP.H3=0.8633` at FTO/Muscle_Skeletal eQTL: textbook "shared locus, distinct causal variants" signature. Literature attributes the obesity GWAS mechanism to distal IRX3 / IRX5 regulation via SNP-disrupted adipocyte-progenitor enhancer (Smemo 2014 *Nature* 507:371-375; Claussnitzer 2015 *NEJM* 373:895-907).
- SH2B3_12q24 EUR has PP.H4=1.0 for two trait pairs (`hypertension↔stroke` @ 12:111910219 and `bmi↔hypertension` @ 12:111884608) at Tier C because the QTL manifest maps SH2B3_12q24 → SH2B3, but literature implicates ATXN2 / BRAP in cardiometabolic pleiotropy at this locus (Machiela 2011 *Nature Genet* 43:1217-1218; Kato 2011 *Nature Genet* 43:531-538).
- Expected yield from this minimal expansion: up to 3 Tier A signals (2 SH2B3 pairs + 1 FTO pair) clearing the CP#1-final threshold.

**Alternatives considered:**
- **Full scope (IRX3+IRX5+ATXN2+BRAP):** requires extending region windows and re-fitting ~20 Phase 1 SuSiE fits (~20 min compute). Deferred to second pass if first pass is under-threshold.
- **All 52 regions expanded:** violates the "strategic scope" guidance and amplifies multiple-testing without corresponding scientific justification.

**Pre-registration criterion (applied verbatim from RECOVERY_PLAN.md Step 3.3):**

> For each curated region, add distal regulatory gene targets supported by at least one of:
> (a) published Hi-C or promoter-capture-Hi-C enhancer-promoter link,
> (b) ABC model score > 0.015,
> (c) published CRISPRi or MPRA evidence,
> (d) eQTL coloc in at least one GTEx tissue with PP.H4 > 0.5,
> each published in a peer-reviewed article with DOI prior to 2026-04-21.

**First-pass gene additions (criterion satisfaction):**

| Region | Gene | Ensembl ID (GRCh38, verified Ensembl REST) | TSS position | Evidence | Criterion |
|---|---|---|---|---|---|
| FTO_16q12 | IRX3 | ENSG00000177508 | chr16:54,283,304 | Smemo 2014 *Nature* 507:371-375 (Hi-C + transgenic zebrafish); Claussnitzer 2015 *NEJM* 373:895-907 (CRISPR-Cas9 editing of causal enhancer) | (a), (c) |
| SH2B3_12q24 | ATXN2 | ENSG00000204842 | chr12:111,443,485 | Machiela 2011 *Nature Genet* 43:1217-1218 (ATXN2 variant rs653178 as sentinel in cross-trait pleiotropy); Kato 2011 *Nature Genet* 43:531-538 (ATXN2 BP association + eQTL coloc) | (d) |

**Authoritative Ensembl ID provenance:** Verified 2026-04-21 against Ensembl REST `/lookup/id/{ensg}?expand=0` (assembly=GRCh38). Commit record includes the REST response summaries in the manifest-builder comment.

**Window-extension policy:** NO window extensions in this pre-registration. Gene TSS must fall within the existing `start_grch38`/`end_grch38` region window:
- IRX3 @ chr16:54,283,304 falls inside FTO_16q12 window 53,766,088–54,366,088 ✓
- ATXN2 @ chr12:111,443,485 falls inside SH2B3_12q24 window 110,962,196–111,562,196 ✓
- IRX5 @ chr16:54,930,865 (outside by 565 kb) and BRAP @ chr12:111,642,146 (outside by 80 kb) are EXCLUDED from this pass.

**OSF amendment obligation:** Post this amendment to OSF (osf.io/az52u) before committing tier outputs with IRX3/ATXN2 rows included. Window policy and criterion wording above are the locked language.

**How to apply:** First-pass runs QTL coloc for IRX3 × 49 tissues × {eqtl, sqtl} at FTO_16q12 (196 new rows) + ATXN2 × 49 tissues × {eqtl, sqtl} at SH2B3_12q24 (196 new rows) = 392 new manifest rows. If any of the 3 existing GWAS-pair successes at SH2B3 / the FTO QTL signal flip to Tier A, sign CP#1-final. Else amend criterion for window-extension second pass (IRX5+BRAP + 20 Phase 1 re-fits) and re-OSF-post.

---

## 2026-04-22 — DEC-2026-04-22-01: Candidate-locus design abandoned (Amendment §2)

**Decision:** Abandon the 50-region candidate-locus design as the primary
discovery vehicle. Adopt genome-wide, hypothesis-agnostic region generation
(MTAG + CPASSOC + per-trait PLINK clumping union) as the Track B discovery
mode. The candidate-locus outputs survive as Track A's pre-specified methods
validation subset per Amendment §8.

**Alternatives considered:** (a) Keep candidate-locus as primary + expand
region windows; (b) Abandon entirely with no Track A salvage; (c) Pivot to
Track B + publish Track A as short-form methods paper (adopted).

**Why:** The candidate-locus design is circular by construction — regions
were chosen from prior literature that already reported cross-trait signal,
so the test is not discovering pleiotropy but estimating the replication
rate of prior claims under a new method (Amendment §2.1, §2.3). Stage 2
real-LD production fire 2026-04-22 made the circularity quantitative: SH2B3
× asthma EUR collapsed from identity-LD PP.H4 = 1.0 to real-LD n_cs_a = 0
(TRACK-A-FROZEN-NUMBERS.md §Stage 2 trait-pair coloc.susie), and 0 of 233
Tier assignments reached Tier A (§Tier assignments). Nature Genetics calibre
requires (a) genome-wide hypothesis-agnostic region generation, (b)
joint-signal discovery methods, (c) matched-ancestry real LD, (d)
multi-method triangulation, (e) non-EUR ancestry at non-footnote power,
(f) explicit comparator-catalog novelty claims (Amendment §2.1). The
candidate-locus design fails (a), (b), (e), (f).

**How to apply:** Track B M0–M6 execution follows Amendment §3. Track A
finalization ships the candidate-locus real-LD audit independently per
ID-VS-REF-LD-STRATEGY.md. The 205 analysis windows and 96 Stage 2 coloc cells are
reusable per Amendment §8 as (i) Track A's primary data and (ii) Track B's
candidate-locus validation appendix.

---

## 2026-04-22 — DEC-2026-04-22-02: 9-trait × up-to-2-ancestry inventory locked (Amendment §4)

**Decision:** Lock Track B trait inventory at 9 traits: BMI, T2D, stroke,
SBP, asthma, CAD, lipids (LDL primary; HDL/TG/TC secondary), eGFR, HbA1c.
Ancestry coverage follows Amendment §4 column "Ancestry" (EUR primary for
all nine; AFR via ancestry-stratified subfiles from DIAMANTE-AFR,
GIGASTROKE-AA, Giri 2019 MVP-AFR, GBMI-AFR, GLGC-AFR, CKDGen-AFR /
Morris 2019, MAGIC-AFR, PAGE / Loh 2022 BMI-AFR, Aragam 2022 CAD-AFR where
released). Phenotype definitions locked per §4 "Phenotype lock" column
(stroke = all-stroke, not ischemic-only; LDL-C continuous primary; eGFR
creatinine-based continuous).

**Alternatives considered:** (a) Keep 5 traits (BMI, T2D, SBP, stroke,
asthma) from pre-pivot; (b) Expand to 12 traits including three additional
cardiometabolic phenotypes (CRP, fasting glucose, fasting insulin); (c)
Lock at 9 per Amendment §4 (adopted).

**Why:** 5 traits underpowers MTAG / HyPrColoc joint-signal discovery
(Turley 2018 reported ~30–80 MTAG-novel loci per 4-trait run; more traits
in the correlated cardiometabolic block yield higher Class 1 novelty —
Amendment §7.3). 12 traits adds fasting-glucose / fasting-insulin overlap
with HbA1c and CAD–CRP correlations that inflate `--overlap` correction
burden without proportional discovery gain. 9 traits covers the shared
cardiometabolic architecture span (anthropometry → glycemic → blood
pressure → lipids → renal → inflammatory-respiratory-diabetes cross-talk
via asthma) while keeping the LDSC intercept matrix tractable
(9 × 9 = 81 pairs vs 12 × 12 = 144 pairs).

**Decision pending** (open human-action item in PROJECT.md): BMI EUR
primary source is Loh 2022 (n ≈ 1.1M, GRCh38, GIANT+23andMe) vs Yengo 2022
GIANT+UKBB (n ≈ 700k, GRCh37). SUMSTATS-UPGRADE.tsv rows 2–3 list both;
Amendment §9.3 draft text cites Yengo 2022. To be locked at M1 kickoff
before LDSC munge.

**How to apply:** M1 sumstats harmonization per SUMSTATS-UPGRADE.tsv;
`config/trait_inventory.yaml` enumerates 9 traits × ancestry coverage;
REQUIREMENTS.md REQ-TRAIT-INVENTORY enforces.

---

## 2026-04-22 — DEC-2026-04-22-03: MTAG + CPASSOC joint-signal method stack adopted (Amendment §3 M2)

**Decision:** Adopt MTAG (Turley 2018, *Nature Genetics*) with `--overlap`
correction using LDSC pairwise intercept matrix as the primary joint-signal
discovery method. Adopt CPASSOC (Zhu 2015, *AJHG*) SHom / SHet statistics
as an orthogonal joint-signal test for cross-method corroboration. Retain
mtCOJO (Zhu 2018) as an overlap-correction sensitivity check for trait
pairs with extreme cohort overlap (e.g., UKB-heavy triples).

**Alternatives considered:** (a) S-MultiXcan (Barbeira 2019) —
interpretability constraints with shared eQTL tissues complicate
cross-ancestry application; (b) GFM / Generalized Factor Model — strong
parametric assumptions and less tested at genome-wide scale; (c) mtCOJO
alone as the primary discovery method — mtCOJO is overlap-correction-focused
rather than joint-signal-discovery focused; (d) MTAG alone — does not
corroborate under `--overlap` mis-calibration (Amendment §10 risks);
(e) MTAG + CPASSOC adopted as the joint-signal method stack with mtCOJO as
sensitivity check.

**Why:** MTAG's constant-covariance assumption is violated when trait-pair
cohort overlap inflates correlated noise; `--overlap` with LDSC intercept
matrix is the Turley-2018-recommended correction for UKB / MVP dominance
across the 9-trait block. CPASSOC's SHom / SHet do not assume constant
covariance and provide the orthogonal corroboration filter per Amendment
§7.1 Class 1 high-confidence definition (MTAG ∩ CPASSOC). mtCOJO rounds out
the robustness story on top-N MTAG-novel loci. S-MultiXcan / GFM are
rejected on interpretability and overlap-handling grounds (Amendment §6
method-stack justification).

**How to apply:** M2 (m2-ldsc-mtag-cpassoc-discovery) executes: LDSC
pairwise rg → MTAG per-trait with `--overlap` → CPASSOC per-locus → PLINK
clump (p=5e-8, r²<0.01, 1Mb) → union region list. REQUIREMENTS.md
REQ-MTAG-OVERLAP + REQ-CPASSOC-ORTHOGONAL enforce.

---

## 2026-04-22 — DEC-2026-04-22-04: All-of-Us controlled-tier WGS as AFR LD source with egress-aware summary-only pipeline (Amendment §3 M3; AOU-LD-PIPELINE.md)

**Decision:** Adopt All-of-Us v7 controlled-tier WGS as the Track B AFR LD
reference panel. Build per-region LD matrices inside the AoU Researcher
Workbench (Terra) from ~60–95k AFR-ancestry participants (post-QC). Export
only summary-level artifacts (LD matrix + AF metadata) per AoU data-egress
policy. 1000G AFR (n = 661) is retained as a validation-only fallback and
as the comparator for AOU-LD-PIPELINE.md §9 Check 4 (AoU-AFR vs
identity-placeholder A/B).

**Alternatives considered:** (a) 1000G AFR (n=661) as primary — Amendment
§2.2 and TRACK-A-FROZEN-NUMBERS.md (AFR regions remained on
identity-placeholder under Stage 2 for this reason) document that n=661
produces LD SEs ~1/sqrt(n) ≈ 0.04 per off-diagonal, incompatible with
SuSiE-RSS fixed-LD assumption; (b) H3Africa (~3,500 continental African
samples) — same continental-vs-admixed mismatch as 1000G AFR, bigger N but
wrong population for MVP / AoU / PAGE targets; (c) PAGE (~50k admixed) —
right population, slower access, smaller than AoU; (d) AoU controlled-tier
(adopted) — ~150× 1000G AFR N, population-matched to a Track B target
cohort (AoU itself) and near-match for MVP-AFR / PAGE-AFR.

**Why:** n ≈ 60k AFR WGS collapses LD SE to ~1/sqrt(60,000) ≈ 0.004, three
orders of magnitude below 1000G AFR and adequate for SuSiE-RSS
credible-set construction. Population match matters more than panel size
in admixed populations — 1000G AFR YRI/LWK/ESN/GWD/MSL/ACB/ASW does not
reflect MVP-AFR / AoU-AFR haplotype structure. AoU summary-only export is
AoU-data-egress-policy-compliant (AOU-LD-PIPELINE.md §7); the export is
aggregate summary statistics where every LD cell is computed from all n
participants (trivially ≥20 per-cell suppression floor). Using AoU WGS for
AFR LD is a methodological novelty axis in its own right (Amendment §5);
to our knowledge no published pleiotropy fine-mapping at genome-wide scale
has used it.

**Risks acknowledged** (AOU-LD-PIPELINE.md §12):
- R1 AoU export classification must be confirmed in writing before any
  Dataproc compute (Amendment §10 risk row).
- R3 compute cost: staged launch (10-region dev → 500-region priority
  batch → remaining) caps exposure.
- R10 critical-path risk: 10-region dev pipeline completes BEFORE M2
  region generation to de-risk M4 start.

**How to apply:** M3 (m3-aou-afr-ld-panel-build) executes per
AOU-LD-PIPELINE.md §§2–14. REQUIREMENTS.md REQ-AOU-LD-EGRESS +
REQ-AOU-LD-VALIDATION enforce. AoU P&P registered at draft stage before
any cluster spend. Local layout per AOU-LD-PIPELINE.md §8.1 under
`data/processed/ld_reference/AFR_aou/` (gitignored); `.rds` conversion per
§8.2.

---

## 2026-04-23 — DEC-2026-04-23-01: Two-track publication strategy adopted

**Decision:** Track A (short-form methods paper on real-LD audit of 50
curated cardiometabolic regions) and Track B (genome-wide 9-trait
joint-signal discovery + 5 novel-variant classes on upgraded sumstats)
ship as scientifically independent, co-primary outputs of the
coloc_analysis program. Track A targets Genome Medicine (primary), AJHG
short report (fallback 1), Bioinformatics Applications Note (fallback 2).
Track B targets Nature Genetics. Track A preprint (bioRxiv) establishes
priority on the real-LD-audit framing independently of the Track B
discovery timeline.

**Alternatives considered:** (a) Single Nature Genetics manuscript
combining the candidate-locus audit and the genome-wide discovery —
rejected because the two aims have incompatible scope claims (Amendment §2
circularity argument); (b) Track A only (candidate-locus audit as sole
deliverable) — rejected because it would leave the pipeline investment in
M1 sumstats and the AoU-AFR LD methodological novelty unpublished;
(c) Track B only (genome-wide only) — rejected because it discards the
Stage 2 real-LD identity-LD-inflation finding (SH2B3 × asthma EUR
PP.H4 = 1.0 → n_cs_a = 0) which is itself a publishable methods
contribution (TRACK-A-FROZEN-NUMBERS.md §Usage); (d) Two-track (adopted).

**Why:** Track A quantifies how published candidate-locus pleiotropy claims
survive fully-pre-registered real-LD re-analysis — a forward-looking,
pre-specified methods validation contribution targeting cardiometabolic
genetics audiences at Genome Medicine / AJHG. Track B pursues genome-wide
hypothesis-agnostic joint-signal discovery across 9 traits × 2 ancestries
with AoU-AFR LD — the Nature Genetics contribution. Scheduling the Track A
preprint in 2026-05 / 2026-06 (per Amendment §11) ahead of Track B M6
(2027-04 / 2027-05) establishes priority on the real-LD-audit framing and
positions Track A as "pre-specified validation ahead of discovery" rather
than a post-hoc carve-out (Amendment §8).

**How to apply:**
- Track A finalization proceeds per ID-VS-REF-LD-STRATEGY.md and the ROADMAP
  "Track-A-finalization" sub-task checklist.
- Track B proceeds per Amendment §3 M0–M6 with the OSF amendment posted
  at end of M1 and before any M2 MTAG/CPASSOC run.
- Each manuscript has its own cover letter under `manuscript/cover_letter/`
  per REQ-10-equivalent carry-forward.
- Pre-pivot spine artifacts (Phases 0, 1, 2, 5, 9) serve both tracks per
  Amendment §8 preservation commitment.

---

## 2026-04-24 — DEC-2026-04-24-01: GRCh37 canonical target for M1 harmonized sumstats (override of Amendment §3 M1 "GRCh38" wording)

**Decision:** Keep GRCh37 as the canonical analytic plane across all M1
harmonized sumstats per CONTEXT D-08. Amendment §3 M1 text reading
"Harmonize to GRCh38" is overridden. Two b38-native sources (Loh 2022 BMI
rows 3-4 of `SUMSTATS-UPGRADE.tsv`; GBMI asthma rows 18-20) undergo
b38→b37 liftover at harmonize step using `pyliftover` plus
`data/external/liftover/hg38ToHg19.over.chain.gz` (UCSC chain staged
2026-04-25 in Wave 0 Task 2; SHA-256
`14a712e8e147d9fc8e9d87d51977b46f6f8ddb93efbe5d0843d86b6205f587b1`) with
a 5% drop-rate hard-fail ceiling per
`sumstats_utils.liftover_to_grch37`. All other 42 source files are b37
native.

**Alternatives considered:** (a) GRCh38 per Amendment §3 literal — would
require lifting 42 sources instead of 2 + forcing LDSC reference LD
re-keying + breaking Evangelou 2018 T1-spine reuse;
(b) GRCh37 per D-08 (adopted).

**Why:** 42 of 47 source files (TSV rows 2, 5–13, 14–17, 21–48 minus the
five b38 rows) are b37 native. 1000G Phase 3 reference LD panels at
`data/external/ldscore/eur_w_ld_chr/` (Phase 5 staged 2026-04-14 via
Zenodo URL-rot workaround per `feedback_url_rot_workarounds.md`) are b37.
Evangelou 2018 SBP-EUR at
`data/processed/sumstats_harmonized/hypertension.EUR.tsv.bgz` (T1 spine
reuse per Amendment §8) is b37. Flipping canonical to b38 would force 42
liftovers and a reference-LD rebuild for 0 analytic gain.

**How to apply:** Harmonizer modules for Loh 2022
(`harmonize_yengo.py` loh-variant path) and GBMI asthma (extended
`harmonize_gbmi.py` with opt-in liftover flag) call
`sumstats_utils.liftover_to_grch37(df,
chain_file="data/external/liftover/hg38ToHg19.over.chain.gz",
max_drop_rate=0.05)`. Filename convention appends `.GRCh37` token
unconditionally per CONTEXT D-09. The tests/m1/test_liftover.py
round-trip test gates the chain file. `OSF-AMENDMENT-TEXT-2026-04-22.md`
pre-paste check (Wave 0 Task 3) confirmed no lingering "GRCh38"
assertion in the OSF body — no edit required.

---

## 2026-04-24 — DEC-2026-04-24-02: AoU Researcher Workbench compute scope expansion into M1 (override of DEC-2026-04-22-04 M3-only scope)

**Decision:** Adopt AoU Researcher Workbench AFR-SBP derivation as the M1
D-06 fallback path. Wave 0 Probe 2 (2026-04-25, GWAS-Catalog Giri 2019
publication-page check at `ebi.ac.uk/gwas/publications/30578418`)
returned **NO-SUMMARY-FOUND** (zero GCST accession matches in 63,005-byte
HTML body); the D-06 primary path (public summary-only download) is
therefore unavailable as of M1 kickoff. This adds an AoU compute path
to M1 that DEC-2026-04-22-04 had previously scoped to M3 (LD panel
build) only. Egress-audit scaffolding from `AOU-LD-PIPELINE.md` §2
P1–P7 is reusable for AFR-SBP derivation with minimal adaptation. Dual
egress-audit entries are required (one for M1 AFR-SBP if the derivation
fires, one for M3 AFR-LD).

**Alternatives considered:** (a) Keep M1 AoU-free by dropping AFR-BP —
rejected per CONTEXT D-06 ("drop AFR-BP from M1 is off-table";
Amendment §4 locked inventory holds);
(b) dbGaP phs001672 DUA submission — rejected per CONTEXT D-06
(critical-path killer; REQ-PUBLIC-DATA-ONLY path avoids DUA where
possible);
(c) Expand scope per CONTEXT D-07 (adopted).

**Why:** Amendment §4 lock on the 45-row trait × ancestry inventory is
binding. D-06 primary (GWAS-Catalog public summary-only) is the
preferred path; with that path closed (Probe 2 outcome), D-06 fallback
(AoU) is the only REQ-PUBLIC-DATA-ONLY-compatible option. dbGaP is
explicitly off-table. Scope expansion to M1 is a pragmatic acceptance
of the cost (single AFR-SBP derivation, ~1–2 weeks AoU compute, reuses
the P1–P7 scaffolding M3 was going to require anyway).

**How to apply:** Wave 1 download rule for `SUMSTATS-UPGRADE.tsv` row 13
(MVP-Giri SBP × AFR) emits `status=deferred_d06_fallback` with a
`.placeholder` file pointing to the AoU derivation SOP at
`AOU-LD-PIPELINE.md` §2 P1–P7. Carter initiates the AoU Workbench
derivation out of band (this is REQ-AOU-LD-EGRESS-equivalent for M1;
not an `/gsd-execute-phase` task). M1 closeout does NOT block on
AFR-SBP; the Wave 3 LDSC bivariate-intercept matrix has at most 44
keys instead of 45 until the AoU artifact lands. M2 MTAG / CPASSOC may
proceed on the 44-key matrix; the AFR-SBP row joins post-derivation
without reorchestrating Waves 1–4.

---

## 2026-04-25 — DEC-2026-04-25-01: results_identity_ld/ tracking — document, don't commit

**Decision:** The 160 MB `results_identity_ld/` tree (95 SuSiE fit JSONs + 95 RDS objects + 1 manifest TSV at `results_identity_ld/fine_mapping/`, produced by the 2026-04-24 k2d identity-LD re-fire at LSF PID 830748) is excluded from git via a dedicated `.gitignore` rule (`results_identity_ld/` line in the "# --- Results / logs: regeneratable, except legacy symlinks ---" section). The empirical CS-yield content of the 95 fits is captured in a tracked, deterministic 96-line summary at `.planning/amendments/IDENTITY-LD-K2D-FIT-SUMMARY.tsv` (13 columns: trait, ancestry, region_id, chr, start, end, status, n_CS, cs_sizes, pip_sum_total, ld_overlap, ld_overlap_fraction, sumstats_path). The on-disk `results_identity_ld/` tree remains untouched at project root where figure scripts (`src/R/figures/fig3_sh2b3_eur_collapse_forest.R`) read JSONs at runtime; reproducibility is preserved through the existing k2d re-fire artifacts (`scripts/fire_identity_ld_rerun.sh`) and the identity-LD payload regenerator (`src/snakemake/scripts/make_identity_ld_refs.R` over `data/processed/ld_reference_identity/`).

**Alternatives considered:** (a) commit the full tree (~160 MB into git history) — rejected; violates the `.gitignore` header convention "Results and logs are regeneratable; not committed" and inflates clone size for every downstream contributor; (b) commit JSONs but not RDS (~86 MB) — rejected; partial commit creates inconsistent reconstructibility (half the fit state in git, half on disk) and figure scripts that read JSONs are unaffected by the choice anyway; (c) git-lfs the binary fits — rejected; introduces an LFS dependency for a single ad-hoc artifact set when the data is fully reproducible from harmonized sumstats + identity-LD payloads in ~1 hour LSF wall, and Track A is solo-author public-data-only with no LFS infrastructure in place; (d) document via .gitignore + canonical CS-yield summary TSV — adopted.

**Why:** Project convention (`.gitignore` line 9 header) governs results trees: "Results and logs are regeneratable; not committed." Reproducibility provenance is intact through three independent paths: (i) the re-fire driver `scripts/fire_identity_ld_rerun.sh` (committed at `08beb4c`) deterministically regenerates the 95 fits from the harmonized sumstats at `data/processed/sumstats_harmonized/` and the identity-LD payloads at `data/processed/ld_reference_identity/`; (ii) the identity-LD payload regenerator `src/snakemake/scripts/make_identity_ld_refs.R` rebuilds those payloads from the locked region grid in `config/pipeline_identity_overlay.yaml` if the payloads themselves are lost; (iii) the canonical CS-yield summary at `.planning/amendments/IDENTITY-LD-K2D-FIT-SUMMARY.tsv` captures the empirical n_CS / pip_sum / status content (95 rows × 13 cols) that the figure scripts hard-code as `EXPECTED_ID_CS` scalars and that Track A's frozen-numbers record at `.planning/amendments/TRACK-A-FROZEN-NUMBERS.md` quotes verbatim. The summary TSV is the long-term canonical record: future quick tasks comparing identity-LD vs real-LD CS yields read it via cheap text-join instead of parsing 95 binary RDS fits.

**How to apply:**
- To regenerate the binary fit tree: `bash scripts/fire_identity_ld_rerun.sh` from project root (LSF serial queue, ~1 hour wall, idempotent under the k2d driver).
- To regenerate identity-LD LD payloads (if `data/processed/ld_reference_identity/` is lost): re-run `src/snakemake/scripts/make_identity_ld_refs.R` against the 12 region × {EUR, AFR} grid encoded in `config/pipeline_identity_overlay.yaml`.
- Figure scripts that read the on-disk JSONs (currently `src/R/figures/fig3_sh2b3_eur_collapse_forest.R` with locked `EXPECTED_ID_CS` scalars at SH2B3_12q24 EUR) operate on the un-gitignored on-disk tree — no script changes required as long as `results_identity_ld/` exists at project root after a re-fire.
- For comparative analyses (identity-LD vs real-LD CS yield, ancestry-stratified CS distributions, status-vocabulary audits), prefer reading the summary TSV at `.planning/amendments/IDENTITY-LD-K2D-FIT-SUMMARY.tsv` — schema is stable, deterministic-sorted by (trait, ancestry, region_id), and avoids the binary-RDS load path.
- Closes the `results_identity_ld/` half of the post-k2d deferral logged at STATE.md L27 (Fig 1A + Fig 3 builders half closed independently via quick task `260425-1vy`, commits `105484d` and `f862f55`).

---

## 2026-04-25 — DEC-2026-04-25-02: OSF M1 amendment posting form — supplementary file on existing az52u amendment record (not a new amendment record on pvb5j)

**Decision:** Post the M1 OSF amendment body (`.planning/amendments/OSF-AMENDMENT-TEXT-2026-04-22.md`, paste-body lines 32–109, commit `61315de`) as a **supplementary file uploaded to the existing `osf.io/az52u` amendment record** rather than as a new amendment record on the parent pre-registration `osf.io/pvb5j`. The resulting public, timestamped, citable URL is [osf.io/az52u/files/k8w7n](https://osf.io/az52u/files/k8w7n). The 45-row raw-sumstats SHA-256 manifest at `.planning/amendments/sha256_manifest_m1_frozen.tsv` was attached as the supplementary reproducibility receipt. Amendment §9.1 hard gate is RELEASED; M2 LDSC + MTAG + CPASSOC discovery may now commit. Local receipt: `.planning/amendments/osf-amendment-m1-2026-04-25.md`. Gate-release commit: `d55c1d1`.

**Alternatives considered:** (a) Create a new top-level amendment record on parent `osf.io/pvb5j` — what the m1-PHASE-CLOSEOUT.md instructions anticipated; rejected by Carter for OSF-UI ergonomics (creating a new amendment record involves more form-filling than uploading a file to an existing record); (b) Post the body as a PDF export of `PROJECT-AMENDMENT-2026-04-22-genome-wide-reframe.md` (the design rationale doc) rather than the bracketed paste-ready markdown — rejected because the paste-ready text is the authoritative pre-registration body, while the rationale doc is local-only working artifact; (c) Upload as supplementary file on existing `osf.io/az52u` amendment record (adopted).

**Why:** The Phase 1 closeout amendment posted 2026-04-13 at `osf.io/az52u` (distal-gene expansion, PDF) is the single existing post-pvb5j amendment record, and OSF semantically allows it to host follow-on amendments as supplementary files. This groups all post-pvb5j amendments under one OSF record (one URL to cite in the manuscript's pre-registration paragraph instead of two), matches the precedent set by the 2026-04-13 PDF posting, and satisfies Amendment §9.1's literal requirement ("OSF amendment posted at `osf.io/pvb5j` per Amendment §9") since `az52u` is the publicly-linked amendment-record child of `pvb5j`. Pre-registration discipline is preserved: the body content is identical to what would have been pasted into a new amendment record, the timestamp is OSF-issued at upload time, and the SHA-256 manifest pins the M1 raw inputs reproducibly.

**How to apply:**
- Manuscript pre-registration paragraph (Track A short report + Track B Nature Genetics submission) cites the parent registration `osf.io/pvb5j` (DOI [10.17605/OSF.IO/PVB5J](https://doi.org/10.17605/OSF.IO/PVB5J)) and the amendment record `osf.io/az52u` with the M1 amendment file at `osf.io/az52u/files/k8w7n` referenced in a footnote or supplementary reproducibility section.
- Future amendments (M5 catalog-lock follow-up, any post-discovery deviations logged to `.planning/osf_deviations.md`) follow the same pattern: upload to `osf.io/az52u` as supplementary files with descriptive filenames, then record the new file URL in a new DEC-YYYY-MM-DD-NN entry.
- M5 catalog-lock follow-up is the next anticipated upload: when the M5-deferred catalog rows in `data/catalogs/catalog_lock_manifest.tsv` (Pickrell 2016, GWAS Catalog, Open Targets Genetics L2G, Watanabe 2019) are fetched and SHA-256-locked, append the M5 lock-refresh commit hash to a follow-up text file and upload it to `az52u` per the disclosure paragraph at the bottom of the M1 amendment body (commit `61315de`).
- DECISIONS.md is the canonical record of OSF posting form choices for the project; do NOT rely solely on commit messages or STATE.md for this decision (those are ephemeral / scrolling artifacts; DECISIONS.md is durable).

---

## 2026-04-27 — DEC-2026-04-27-01: Conclusion-1 method-namespace reframe (audit-V2 sweep HQ3)

**Decision:** Conclusion claim 1 (manuscript L252–254 in `docs/manuscript/id-vs-ref-LD.md`) is reframed from "Identity-LD `coloc.abf` fine-mapping inflates cross-trait PP.H4 ..." to the audit-V2 drop-in paragraph that names the actual method contrast under audit (SuSiE-RSS + `coloc.susie` identity-LD vs SuSiE-RSS + `coloc.susie` real-LD), discloses the structural-shift evidence (PIP redistribution / lead-rank instability via Figure S2, n = 48 paired non-empty fits), names the SH2B3 niter=100 non-convergence and FTO `ld_overlap_fraction = 0` + Benner-threshold structural findings, and explicitly notes that the canonical SH2B3 EUR BMI–HTN / HTN–stroke pairs were not executed under matched-coverage real-LD `coloc.susie` (Stage 2 trait-pair scoping was restricted to `SH2B3_12q24__EUR__asthma_vs_t2d`). Landed via commit `a345f5e` (quick-260427-azv, audit-V2 sweep commit 2 of 12).

**Alternatives considered:**
- (a) Keep "coloc.abf inflates" as-is — rejected: method-namespace conflation per `AUDIT-REVIEW-V2-2026-04-26.md` §HQ3 (`coloc.abf` is single-causal-variant and does not fine-map; the 1.06× count-level contrast is between SuSiE-RSS + `coloc.susie` under two LD references, not between `coloc.abf` under two LD references).
- (b) Soften to "inflates cross-trait PP.H4 in some pipelines" — rejected: too vague; reviewers will rightly ask which pipeline.
- (c) Audit-V2 drop-in paragraph (adopted) — names the actual method contrast and the structural-shift evidence with citation to Figure S2.

**Why:** The published method under audit is `coloc.abf`-on-identity-LD. The comparator implemented in this paper is `SuSiE-RSS + coloc.susie` under two LD references — not `coloc.abf` under two LD references. The strongest defensible Conclusion 1 names the actual method namespace under contrast and explicitly notes that direct re-testing of the published `coloc.abf`-under-identity-LD claims at the canonical SH2B3 EUR pairs requires a pre-registered pairwise re-fire that is correctly scoped as future work (HQ#2(iii), DEFERRED-COMPUTE).

**How to apply:**
- Future doc updates touching the Conclusion or Abstract pleiotropy claims must use the SuSiE-RSS + `coloc.susie` namespace; the legacy `coloc.abf`-inflation framing is retired from the Track A manuscript.
- Cross-references to `coloc.abf` claims in the published literature stay in Discussion §Identity-LD Inflation as the comparison target, not as the audited method itself.
- The 50-curated-locus scope statement ("at these 50 curated loci, no Tier A or Tier B cross-trait colocalization survives under real-LD `coloc.susie`") must remain bounded to 50 curated loci until genome-wide real-LD discovery (Track B M3) lands.

---

## 2026-04-27 — DEC-2026-04-27-02: Paired-fit structural inflation supplementary figure (audit-V2 sweep HQ2)

**Decision:** Build Figure S2 (paired-fit structural inflation: PIP-of-top-variant Δ, lead-variant rank, credible-set-member Jaccard) across all 48 paired non-empty SuSiE-RSS fits, computed entirely from on-disk per-fit JSONs at `results/fine_mapping/susie/*.json` and `results_identity_ld/fine_mapping/susie/*.json` — no LSF, no re-SuSiE fire. Emit locked scalars to `.planning/amendments/TRACK-A-FROZEN-NUMBERS.md` LIVE block. Landed via commits `d87416a` (script), `cc943bd` (render + PROJECT_ROOT fix), `9cb007d` (manuscript caption), `11ef400` (FROZEN-NUMBERS LIVE block).

**Alternatives considered:**
- (a) Defer to a post-bioRxiv compute slot — rejected: the HQ3 Conclusion-1 reframe (DEC-2026-04-27-01) is load-bearing on a structural-inflation claim that needs to be quantified in the same submission; deferring would require the Conclusion to be load-bearing on an unmeasured assertion.
- (b) Per-pair paneled small-multiples figure — rejected: 48 panels at single-column width is illegible; summary distributions are submission-grade.
- (c) Snakemake rule integration — deferred: figure generation is currently run via direct Rscript invocation per `fig2_cs_yield.R` precedent; building a `figures.smk` rule is a separate refactor task that should encompass all figure scripts at once.
- (d) Direct on-disk JSON computation + 4-panel composite (adopted) — runs in ~5–10 seconds end-to-end, no LSF, fully reproducible from the existing JSONs.

**Why:** HQ3 Conclusion-1 reframe needs a concrete structural-shift figure to back the "PIP redistribution and lead-variant rank instability" claim; this figure provides it within the no-LSF / no-egress / no-OSF-portal-action constraint. The 48-pair population is the audit-V2 invariant, verified at runtime by a hard-fail assertion in the script.

**How to apply:**
- Future text mentioning "structural posterior shifts" in the Track A manuscript must cite Figure S2 by name. The 48-pair population is the intersection of real-LD non-empty (51) and identity-LD non-empty (48) fits; the identity-LD non-empty subset is fully contained in the real-LD non-empty set.
- If either tree's non-empty count changes (e.g., HQ#2(i) L = 20 re-fire lands), Figure S2 must be re-rendered and the FROZEN-NUMBERS LIVE block updated atomically.
- The script's hard-fail assertions (`real_total == 96`, `ident_total == 95`, `real_ne == 51`, `ident_ne == 48`, `n_paired == 48`) protect against silent drift; if any assertion fails on a future re-render, investigate before updating manuscript-cited scalars.

---

## 2026-04-27 — DEC-2026-04-27-03: Audit-driven comparator-tightening narrative location (audit-V2 sweep QI2)

**Decision:** The audit-process narrative ("We tightened the comparator from 12/96 to 48/95 and the inflation magnitude shifted from 4.25× to 1.06×") moves OUT of Methods §Fine-Mapping Integration / §Identity-LD vs Real-LD Comparison (manuscript L82) and INTO a new Discussion subsection §Audit-driven Comparator Tightening, inserted between §Identity-LD Inflation and Its Mechanism and §Reframing of Cardiometabolic Pleiotropy Claims (≈ L222–223 post-edit). Landed via commit `cb5db17` (quick-260427-azv, audit-V2 sweep commit 4 of 12).

**Alternatives considered:**
- (a) Move to OSF deviation log only — rejected: readers without OSF access wouldn't see the comparator-tightening provenance; the manuscript's argument depends on knowing which baseline the inflation magnitude is computed against.
- (b) Leave in Methods — rejected: `AUDIT-REVIEW-V2-2026-04-26.md` §QI2 is correct that Methods should describe the analysis as it stands, not as a meta-commentary on what was done in a previous freeze. Methods L82 now reads as a clean per-LD-branch yield description.
- (c) New Discussion subsection (adopted) — keeps the comparator-tightening provenance discoverable in-manuscript while removing the meta-commentary from Methods.
- (d) Both Discussion subsection AND OSF deviation pointer — partial adoption: the OSF deviation pointer was already landed at Methods L90 via Eval 3.2(c) commit `06b817b` (quick-260426-06n) and remains in place; the Discussion subsection is additive, not redundant, because it focuses on the comparator-tightening narrative whereas the L90 OSF pointer focuses on the QTL-coloc data-quality caveat.

**Why:** Methods readability + reviewer-friendliness; the comparator-tightening narrative is a Discussion-grade audit-trail observation, not an experimental procedure. The §Audit-driven Comparator Tightening subsection title also makes the comparator-tightening provenance discoverable to reviewers via the table-of-contents / section-heading scan, which a buried Methods parenthetical would not.

**How to apply:**
- Future Methods edits should describe the analysis as currently configured (k2d full-coverage 48/95 vs Stage 2 real-LD 51/96) without meta-commentary about the previous Stage 1d freeze.
- The OSF deviation log retains its own pointer (already landed via Eval 3.2(c) commit `06b817b`); future OSF deviation entries continue to log there, with cross-references from Methods L90.
- If a future closure flips the comparator denominator again (e.g., HQ#2(i) L = 20 re-fire lands and the matched-coverage population changes), update the Discussion §Audit-driven Comparator Tightening subsection in place rather than re-introducing Methods meta-commentary.

---

## 2026-04-28 — DEC-2026-04-28-01: M3 Sci Data data-descriptor venue commitment (quick-260428-ppz)

**Decision:** The M3 deliverable — ancestry-matched LD reference panels for AFR (and parallel EUR sensitivity) computed from All of Us controlled-tier whole-genome sequencing — will be submitted as a data descriptor to ***Scientific Data*** (Springer Nature). This commitment supersedes the previously-flagged Sci Data candidacy (raised during the quick-260426-aow AoU workspace registration build, 2026-04-26) and locks the venue.

**Alternatives considered:**
- (a) ***Scientific Data*** (adopted) — canonical venue for genomic resource data descriptors; pairs natively with a Zenodo deposit; satisfies AoU publication policy egress framing for aggregate-only LD matrices; complementary (not competitive) with the Track B *Nature Genetics* discovery paper.
- (b) *Genome Research* methods note — rejected: Genome Research's methods format is geared toward novel methodology, not resource deposits; the M3 contribution is primarily a resource (AoU-derived AFR LD panels), not a new method.
- (c) *Bioinformatics* applications note — rejected: applications-note format is short-form and does not accommodate the per-region resource table, validation memo, and reproducibility code release that a Sci Data data descriptor naturally houses.
- (d) Zenodo-only deposit (no peer review) — rejected: a peer-reviewed data descriptor is the citable artifact other groups will use to find and trust the panel; Zenodo alone provides DOI but not editorial review.
- (e) Defer venue lock until Track B M6 — rejected: locking now lets the AoU P&P registration (Block 2 in `AOU-PP-REGISTRATION.md`) name a concrete venue, which is the AoU portal's declared expectation. Re-targeting later is allowed by AoU policy via P&P record update; locking is not irreversible.

**Why:** The M3 panel build is the single largest novel resource produced by this project, and AoU explicitly anticipates resource-deposit publications from controlled-tier WGS users. *Scientific Data*'s editorial scope, peer-review model (focused on completeness and reusability of the data, not novelty of conclusions), and tight Zenodo / FAIR-data alignment match the M3 deliverable directly. Carrying the commitment in DECISIONS.md (rather than only in the Amendment) makes it discoverable to all future GSD orchestration; carrying it in the AoU P&P registration (Block 2) preserves the AoU portal record. Carter accepted this commitment in conversation 2026-04-28 in the same turn as the AoU portal-bundle direction.

**How to apply:**
- Track B *Nature Genetics* manuscript Methods + Data Availability sections cite the M3 *Scientific Data* deposit as the LD reference source. Cross-link is locked in `AOU-PP-REGISTRATION.md` §1.15 / §2.15.
- AOU-WORKBENCH-REGISTRATION.md §11 already names *Scientific Data* as the M3 venue (committed at registration-build time, now locked here).
- Future communications (preprints, abstracts, talks) frame M3 as a "data descriptor" with *Scientific Data* as the named target venue.
- M3 phase artifacts (planning + execution) should structure the per-region resource table, the validation memo (per AOU-LD-PIPELINE.md §9 Checks 1–4), and the Zenodo-deposit checksum table to match the Sci Data data-descriptor template at submission time.
- If Sci Data declines the manuscript at submission, fallback considered (a → c → b in Alternatives ordering, with d as the floor-case Zenodo-only deposit). Re-targeting requires a P&P record update per AOU-LD-PIPELINE.md §12 R6.

---

## 2026-05-01 — DEC-2026-05-01-01: M3 CDR v7→v8 adoption (O2 trigger fired)

**Decision:** Bump `CDR_VERSION` in `src/python/aou_ld_panel.py` from `"v7"` to `"v8"`. All four AUX-derived path constants (`AUX_BASE`, `RELATED_SAMPLES_PATH`, `RELATEDNESS_FULL_PATH`, `ANCESTRY_PREDS_PATH`) re-derive automatically via the `f"{AUX_BASE}/..."` interpolation pattern. The M3 AoU AFR LD panel build — and every downstream Track B Wave 4 production-fire artifact that consumes the panel for the *Nature Genetics* manuscript and the *Scientific Data* data descriptor — will be computed against AoU CDR **v8** WGS + ancestry + relatedness inputs.

**Alternatives considered:**
- (a) **Bump to v8 (adopted)** — aligns the entire pipeline with the workspace default (`WGS_ACAF_THRESHOLD_MULTI_HAIL_PATH` resolves to `gs://fc-aou-datasets-controlled/v8/.../hail.mt`); larger participant roster (~+69 % on `ancestry_preds.tsv` size, ≈ +60–80 k participants by rough byte-size estimate) → tighter LD precision, especially for AFR where v7 N was the binding constraint per A-2 in [m3-RESEARCH.md](./phases/m3-aou-afr-ld-panel-build/m3-RESEARCH.md); future-proof against eventual v7 deprecation; native parity with AoU's own published guidance for new v8-bound workspaces.
- (b) **Pin WGS to v7 explicitly** to retain v7 throughout — rejected: would require overriding `WGS_ACAF_THRESHOLD_MULTI_HAIL_PATH` at AOU-1 import time AND betting that AoU keeps v7 indefinitely (no public deprecation notice yet but v7 is the prior-prior CDR; v8 has been default since at least the v8 dataset workspace banner went up). Buys planning-N stability at the cost of accepting noisier LD and a future forced migration.
- (c) **Mixed mode** (v8 WGS + v7 ancestry preds, the state at the moment of trigger) — rejected as unsafe: sample IDs may not be 1:1 across CDR versions; AoU may have re-derived ancestry inference for v8 (v8 ships `eigenvalues.txt`, `rf_classifier.pkl`, `training_pca.tsv` siblings to `ancestry_preds.tsv`, suggesting the inference pipeline re-ran). Mixed mode would silently under-count cohorts where v8 samples lack v7 ancestry rows and would silently mis-assign ancestry where v7 → v8 inference outputs differ.
- (d) **Defer adoption** until end-of-Wave-2 dev-fire — rejected: per `feedback_rigor_over_speed.md`, gray-area trade-offs go to the more rigorous option. Deferring would mean firing dev10 (and likely dev100) against v7 then re-firing against v8, doubling cluster-hours and creating a disposable v7-derived audit trail.

**Why:** The O2 trigger ("if v8 lands during Wave 1-3"), pre-registered in [aou_ld_panel.py:70](../src/python/aou_ld_panel.py) (line retired in this commit) and called out in [m3-W1-AUX-PATH-VERIFICATION.md](./phases/m3-aou-afr-ld-panel-build/m3-W1-AUX-PATH-VERIFICATION.md) "Closing notes" item 5, fired during the AOU-1 Cell 1 import sanity check on 2026-05-01: the workspace `WGS_ACAF_THRESHOLD_MULTI_HAIL_PATH` env var defaulted to v8 (`gs://fc-aou-datasets-controlled/v8/wgs/short_read/snpindel/acaf_threshold/multiMT/hail.mt`), creating a v8-WGS / v7-ancestry mismatch hazard. Carter's gsutil verification (Run 2 in the AUX path verification spec) confirmed v8 has a parallel AUX layout with the same three load-bearing files (`ancestry_preds.tsv`, `relatedness_flagged_samples.tsv`, `relatedness.tsv`) at the analogous v8 paths, plus 3 new ancestry-inference artifacts (`eigenvalues.txt`, `rf_classifier.pkl`, `training_pca.tsv`). v7 paths still resolve, so this is a soft default change rather than a forced migration — but the rigor-correct path is to align fully with v8.

**How to apply:**
- The CDR_VERSION bump is the entire code change for this decision; the AUX_BASE-derived constants re-derive via f-string interpolation. No callsite refactor needed in `aou_ld_panel.py`, `select_ld_regions_dev.py`, `build_ld_region_manifest.py`, or `ld_panel.py`.
- Wave 5 close-out tasks (m3-05-W5 PLAN) must add a one-paragraph addendum to [PROJECT-AMENDMENT-2026-04-22-genome-wide-reframe.md](./amendments/PROJECT-AMENDMENT-2026-04-22-genome-wide-reframe.md) §5 (AoU-AFR LD pipeline section) recording the v7→v8 transition with the cohort-N delta observed at AOU-1 fire time.
- Manuscript Methods + Data Availability sections (Track B *Nature Genetics* and M3 *Scientific Data*) cite **v8** as the CDR version. The exact phrase "All of Us Controlled Tier CDR v8" must appear in both manuscripts and in the Zenodo metadata at submission.
- Per `feedback_original_research_framing.md`, do **not** retroactively rewrite v7-pinned numbers in [m3-RESEARCH.md](./phases/m3-aou-afr-ld-panel-build/m3-RESEARCH.md) or [m3-CONTEXT.md](./phases/m3-aou-afr-ld-panel-build/m3-CONTEXT.md). Those documents reflect the planning-time analysis under v7; Wave 5 close-out re-baselines from disk numbers and adds a delta-summary footnote rather than rewriting the planning prose.
- The 3 new v8 ancestry-inference siblings (`eigenvalues.txt`, `rf_classifier.pkl`, `training_pca.tsv`) are NOT consumed by the M3 pipeline at adoption time, but flag as candidate inputs for a future RESEARCH O5 ancestry-reproducibility sensitivity analysis; track under m3-RESEARCH.md O5 if/when scope expands.
- Next CDR-version reverify trigger: if **v9** lands during Wave 4–5, repeat the Run-N AUX path verification protocol. Lock CDR version at submission time per spec convention.

---

## 2026-05-01 — DEC-2026-05-01-02: W4 cache-staleness hypothesis refuted; 78.9% qtl_coloc rate adopted as canonical Layer-2 finding

**Decision:** Re-dispose Track A wave 4 (`ta-sh2b3-canonical-and-cache-refresh` phase) outcome from mechanical `FAILED` (per the W4 PLAN PASS/FAIL gate `too_few_snps ≥ 800`) to strategic `HONEST_FINDING`. Adopt **`too_few_snps = 1005 / 1274 = 78.9%`** as the canonical Track A Layer-2 yield finding, parallel to the canonical Layer-1 finding **`51 / 96 = 53.1%`** SuSiE-RSS strict-gate convergence rate from the SH2B3 anchor sweep (D-TA-Wave1-headline). Skip the W4.5-B SuSiE-RSS-rebuild fallback. Preserve `FAILED` as the `historical_outcome` field in `wave4_dispatch_tracker_v7.json` for forensic traceability (the W4 PLAN PASS/FAIL gate semantic is reviewer-defensible as-mechanically-defined; the strategic re-disposition lives in `W4-DISPOSITION-REVISED.md`).

**Alternatives considered:**
- (a) **Re-dispose to HONEST_FINDING + skip W4.5-B (adopted)** — the W4.5-A continuation (quick task `260501-r1q`) executed the cache-staleness hypothesis test cleanly: drained the final 4 missing run_qtl_coloc JSONs (1270 → 1274), forced a fresh aggregator pass, and observed too_few_snps = 1005 → 1005 (Δ=0). Hypothesis refuted. The 78.9% is structural (LD-panel coverage + region-window choices) not artifactual (V4-era stale aggregator outputs). Adopting 78.9% as canonical Layer-2 finding strengthens reviewer-defensibility via transparent attrition disclosure parallel to Layer-1's "non-convergence treated as data" framing (Audit-V2 Eval 2(a); see `ta-sh2b3-DISCUSSION-LOG.md` line 51). Zero TRACK-A-FROZEN md5 risk. Compute cost: 0.
- (b) **Fire W4.5-B SuSiE-RSS rebuild** with `--forcerun run_finemap` at higher niter or different L for the 1005 too_few_snps regions — rejected: the data identifies LD coverage, not iteration budget, as the constraint. `too_few_snps` is emitted by `run_qtl_coloc.R` when the GWAS×QTL SNP intersection at the region falls below the colocalization-feasibility threshold; adding fine-mapping iterations cannot create SNPs that don't exist in the QTL panel. Expected impact on too_few_snps count: near zero. TRACK-A-FROZEN md5 risk: high (96 `.fit.rds` files regenerated; even at niter=1000, stochastic floating-point drift in optimizer convergence paths can shift md5s; the 3 SH2B3 anchor md5s — bmi=462ada6a, htn=8255c1ac, stk=a041eecc — would need re-pinning). Reviewer questions invited: "Why did you rebuild SuSiE if too_few_snps was the constraint? Were you fishing?" — undermines the rigor narrative.
- (c) **Pool the 78.9% silently into a single Layer-3 yield** (32/1274 = 2.5% headline) and drop Layer-2 disclosure — rejected per `feedback_original_research_framing.md` and the established Layer-1 framing precedent. The historical pattern of reporting only Layer 3 (the "32 hits") and treating Layer 1 + Layer 2 attritions as silent both undersells the methodological rigor and obscures the ceiling on what coloc can recover at current public-data LD coverage. Reviewer-defensibility hinges on transparent disclosure of all three layers.
- (d) **Expand region windows for the 1005 too_few_snps cases** to recover SNP coverage — out of scope here; would require a new wave with explicit LD-bleed risk analysis (cross-locus contamination at wider windows) and a new hypothesis (wider-windows-recover-coverage-without-bleed). Tracked as carried-forward consideration in `W4-DISPOSITION-REVISED.md` §3 out-of-scope item (a) but not adopted now.
- (e) **Switch GTEx → AoU-AFR-LD or other denser LD panel** — out of scope here; tracked under M3 (`m3-aou-afr-ld-panel-build` phase, currently at Wave 1 portal pre-conditions per `260428-stv` D-M3-09 ruling). Would address the LD-coverage constraint at the source but is a multi-wave M3 deliverable, not a Track A W4 patch.

**Why:** The cache-staleness hypothesis embedded in tracker v6 (`monitoring_directives.post_completion_3rd_pass_needed: "YES — fire snakemake again (no --forcerun) so the natural mtime cascade triggers aggregator rebuild. Without 3rd pass, qtl_coloc/qtl_coloc_summary.tsv + tier_assignments.tsv + gene_tissue_matrix.tsv + gene_tissue_long.tsv + pph4_threshold_sweep.tsv remain stale at V4 timestamps despite 1274 fresh per-id JSONs."`) was the only standing alternative explanation for the high too_few_snps count observed against V4-era aggregator outputs (~12:40–12:45 EDT 2026-04-30). The W4.5-A continuation (commits `f165e57` + `bf2a18a`) executed that test by draining the final 4 missing JSONs and forcing a fresh aggregator pass against the resulting 1274-JSON cache. The post-3rd-pass `qtl_coloc_summary.tsv` (mtime 1777680429 = 2026-05-01T20:07 EDT, well past the W4.5-a re-fire baseline 1777589595) reports the same 1005 too_few_snps as the V4-era aggregator output. Δ=0. The hypothesis is refuted; the only remaining explanation for the 78.9% is that it is a structural property of the GWAS×QTL panel intersection at current LD-panel + region-window choices.

Once cache-staleness is refuted, the rigor-correct disposition (per `feedback_rigor_over_speed.md`) is to adopt the structural finding rather than chase a low-payoff rebuild that risks the TRACK-A-FROZEN invariants. The 53.1% Layer-1 / 78.9% Layer-2 / 2.5% Layer-3 contrast architecture is reviewer-defensible: each layer's attrition is reported transparently with a structural rationale, paralleling the Audit-V2 "non-convergence treated as data" precedent already established for Layer-1.

**How to apply:**
- `wave4_dispatch_tracker_v7.json` is updated atomically with this decision: top-level `outcome_disposition: "HONEST_FINDING"` is added; the existing top-level `status: "FAILED"` is preserved verbatim; a new `historical_outcome` field captures the FAILED→HONEST_FINDING transition with a pointer to this DEC entry and to `W4-DISPOSITION-REVISED.md`. The `outcome_summary.w4_pass_gate.outcome` field stays `FAILED` (mechanical gate result; immutable forensic record). Future readers see both labels.
- `W4-DISPOSITION-REVISED.md` is the active narrative document for this disposition. Reviewer-facing artifacts (manuscript Methods, supplementary tables, OSF deviation log) cite the 3-layer contrast architecture from §2 of that document.
- Manuscript Methods §"Colocalization yield" (Track A *Nature Genetics* — when written) reports all three layers with their structural attrition framing: Layer 1 (51/96 = 53.1% strict-gate convergence), Layer 2 (269/1274 = 21.1% structural feasibility, equivalently 78.9% too_few_snps), Layer 3 (32/1274 = 2.5% substantive coloc). The Layer-2 framing follows the established Layer-1 precedent: "non-convergence treated as data" → "structural attrition disclosed as data".
- OSF deviation log: a new entry tied to this DEC documents the W4 disposition revision. Adds to the existing W7 closeout pipeline (entry_11 in tracker v6 was "W4.5-a re-fire outcome (PASSED/FAILED) + 3rd-pass aggregator refresh — tracker v7 will record"); now resolves as "FAILED on mechanical gate; HONEST_FINDING on strategic disposition; cache-staleness hypothesis refuted; 78.9% qtl_coloc rate adopted as canonical Layer-2 finding".
- Wave 5 fires from the orchestrator after the m3 AOU-1 dev fire returns and STATE.md frontmatter refreshes both tracks atomically (Track A + Track B). Wave 5 is **not** triggered by this disposition; this disposition is a closing landmark on the W4 work, not a Wave 5 advance signal.
- Per `feedback_rigor_over_speed.md`, do not revisit the W4.5-B rebuild option in subsequent sessions unless new evidence emerges that the constraint is iteration-budget-related rather than LD-coverage-related (e.g., a sensitivity check on the 32 successes showing PP.H4 is unstable across niter values — currently no such evidence exists).
- Per `feedback_original_research_framing.md`, all public artifacts (manuscript, OSF deviation log, Zenodo metadata, Sci Data data descriptor) frame the 78.9% as a structural property of the input data + analysis design, not as a "failure" or "limitation" or "issue". The phrase "structural Layer-2 attrition driven by LD-panel coverage" is the canonical reviewer-facing framing.
- The 4 newly-landed JSONs from the drain pass (`CXADR_F2RL1_6p21_*`, `FTO_16q12_*`, `MC4R_18q21_*`, `SH2B3_12q24_*` — see tracker v7 `outcome_summary.drain_pass.missing_4_qtl_coloc_ids`) are not separately analyzed in isolation; they are absorbed into the 1274-JSON canonical set per the disposition.

---

## 2026-05-03 — DEC-2026-05-03-vcl-Item1: Track A venue locked at *Genome Medicine*

**Decision:** Lock the Track A primary submission venue at ***Genome Medicine*** (BMC, IF ≈ 13). Fallback ladder: *AJHG* short report → *Bioinformatics* applications note. bioRxiv preprint Day 1 regardless of venue selection. Quick task `260503-vcl` Pass 2 atomic commit consolidates this lock as the editorial trail closes the prior open-decision-pending posture in the manuscript body.

**Alternatives considered:**
- (a) **Genome Medicine (adopted)** — original-research article format aligns with the 5-figure roster + Figs S1–S7 supplementary scope; BMC house style accepts the disclosure-honest empty-row Table 1 framing; impact factor matches the audit's contribution profile (post-pivot real-LD audit of curated cardiometabolic pleiotropy claims at scale, with Wave 2 R2 SH2B3 BRANCH_C SURVIVE counter-example).
- (b) ***AJHG* short report (fallback)** — short-form format would compress the §SH2B3 case study + §Identity-LD Inflation mechanism prose; preserved as the second-rung fallback if Genome Medicine declines.
- (c) ***Bioinformatics* applications note (floor fallback)** — applications-note format is geared toward novel software methodology, not audit-of-published-claims; preserved as the floor fallback.
- (d) bioRxiv-only (no peer-review submission) — rejected: the Track A pivot's contribution is reviewer-defensibility of the candidate-locus design's real-LD survival rate, which requires peer-review imprimatur to land in the cardiometabolic pleiotropy literature ecosystem.

**Why:** Per `feedback_original_research_framing.md`, Track A is hypothesis-driven original research (real-LD audit of curated cardiometabolic pleiotropy claims), not a methods paper or a re-analysis-only commentary; *Genome Medicine* is the appropriate venue for the contribution profile. Locking the venue now closes the manuscript body's standing open-decision item and unblocks the Pass-6 bundle regeneration.

**How to apply:**
- Manuscript Methods §Software and Data Availability (L128) cites the canonical GitHub URL `https://github.com/carter-clinton/coloc_analysis` (aligned in Pass 1 of `260503-vcl`); the bundle build target `bin/build_id_vs_ref_ld_submission_bundle.sh` renders the manuscript per *Genome Medicine* house style.
- The fallback ladder is preserved in `.planning/amendments/ID-VS-REF-LD-STRATEGY.md`; revisit only if Genome Medicine declines at submission.
- Cross-reference: `.planning/amendments/track_a_decision_items_resolution_log.md` Item 1 (editorial trail).

---

## 2026-05-03 — DEC-2026-05-03-vcl-Item2: Aggregator freeze locked at Wave 5 R2-merge state (md5 558fca45…)

**Decision:** Lock the aggregator freeze for `results/qtl_coloc/tier_assignments.tsv` and `results/multitrait/coloc_summary.tsv` at the **Wave 5 R2-merge state** landed via quick task `260501-wdn`. The proposed 2026-04-26 freeze date (in the original manuscript decision-pending item 2) was advanced to capture the Wave 2 R2 SH2B3 EUR canonical-pair `coloc.susie` re-fire merge (3 substantive Tier-A signals at PP.H4 = 1.0 at rs3184504); the Wave 5 freeze is the canonical post-R2-merge state. `coloc_summary.tsv` md5 = `558fca45…` (37 rows total: 28 R1 canonical-locus + 9 R2 SH2B3 EUR canonical-and-lattice).

**Alternatives considered:**
- (a) **Wave 5 R2-merge freeze (adopted)** — captures the Wave 2 R2 substantive Tier-A pass at SH2B3 EUR (BRANCH_C SURVIVE per Wave 3 outcome decision token `D-TA-WAVE3-OUTCOME-BRANCH_C_SURVIVE`); aligns with the Stage 2 SH2B3 anchor `.fit.rds` md5 invariants (bmi.EUR=`462ada6a…`, hypertension.EUR=`8255c1ac…`, stroke.EUR=`a041eecc…`); zero TRACK-A-FROZEN risk.
- (b) Pre-R2-merge 2026-04-26 freeze (the original proposal) — rejected: would lock the manuscript body to the all-empty-PP.H4 R1 slice without the substantive 3-Tier-A SH2B3 R2 re-fire results, materially weakening the audit's reviewer-defensibility (the SH2B3 BRANCH_C SURVIVE is the load-bearing counter-example to a uniform-inflation reading).
- (c) Defer freeze until Track B M2 discovery returns — rejected: Track B M2 is many waves out (currently at m3-W2 in the m3-aou-afr-ld-panel-build phase per STATE.md); deferring freeze blocks Track A submission indefinitely; per `feedback_rigor_over_speed.md`, gray-area trade-offs go to the more rigorous + nearer-term path.

**Why:** The Wave 5 freeze is the canonical post-R2-merge state and matches the Stage 2 anchor md5 invariants exactly; per `feedback_state_md_keep_current.md`, locking aggregator state atomically with the relevant work prevents disconnect-resilient resume from drifting.

**How to apply:**
- Manuscript Table 1 row count derives from the Wave 5 freeze (3 SH2B3 EUR R2 Tier-A rows + R1 slice empty-body footer; see manuscript L168 + L276-279).
- `bin/build_id_vs_ref_ld_submission_bundle.sh` Pass-6 regeneration in `260503-vcl` packages the Wave 5 freeze state inside the submission zip.
- `.planning/amendments/TRACK-A-FROZEN-NUMBERS.md` §Pre-bioRxiv placeholder-fill (2026-04-27) — LIVE captures the per-cell scalars consistent with the Wave 5 freeze.
- Cross-reference: `.planning/amendments/track_a_decision_items_resolution_log.md` Item 2 (editorial trail).

---

## 2026-05-03 — DEC-2026-05-03-vcl-Item3: GitHub repository name locked at carter-clinton/coloc_analysis

**Decision:** Lock the canonical Track A GitHub repository at `https://github.com/carter-clinton/coloc_analysis`. The legacy `The-ASHES-Laboratory` organization slug (referenced verbatim in earlier manuscript drafts) is superseded; no public-facing redirect is required because the legacy slug never went live as the canonical repo (the rename pre-dated the manuscript draft). Manuscript L128 was aligned to the canonical URL in Pass 1 of `260503-vcl` (T1 commit `a9d72eb`).

**Alternatives considered:**
- (a) **carter-clinton/coloc_analysis (adopted)** — already STATE.md L23 canonical (`**GitHub remote:** https://github.com/carter-clinton/coloc_analysis`); already AoU Workbench `git clone` target for Wave 2 of m3 phase per STATE.md; matches the post-pivot honest-framing convention per `feedback_original_research_framing.md` (the original-research framing precludes legacy-suffix references in public-facing artifacts).
- (b) Keep the legacy slug carrying the historical org/suffix nomenclature — rejected: would propagate the legacy nomenclature into manuscript prose at L128 and into the bundle manifest, breaking the honest-framing-lock chain on the public submission package.
- (c) Add a public redirect from the legacy slug to the canonical slug — rejected as unnecessary: the legacy slug never went live, so there is no broken-link surface to redirect from.

**Why:** Per `feedback_original_research_framing.md`, the canonical URL in the public submission package must not carry the legacy nomenclature; the alignment is mechanical (one URL replacement at manuscript L128) and was completed atomically in Pass 1 of `260503-vcl`.

**How to apply:**
- Manuscript L128 is the canonical insertion point; aligned in Pass 1 commit `a9d72eb`.
- All future references to the analysis-code source point at `https://github.com/carter-clinton/coloc_analysis`.
- Cross-reference: `.planning/amendments/track_a_decision_items_resolution_log.md` Item 3 (editorial trail).

---

## 2026-05-03 — DEC-2026-05-03-vcl-Item4: Table 1 row count locked at 3 Tier-A SH2B3 EUR R2 rows + R1 slice empty-body footer

**Decision:** Lock Table 1 at **3 substantive Tier-A rows** (Wave 2 R2 SH2B3 EUR canonical-and-lattice pairs, all at PP.H4 = 1.0 at lead rs3184504, nsnps = 168: BMI–hypertension, hypertension–stroke, hypertension–T2D) plus the **R1 slice empty-body footer** (28 canonical-locus trait-pair rows under disclosure-honest empty-PP.H4 framing). Final row count = 3 substantive rows + 1 disclosure-honest summary row footer. Closes the original manuscript decision-pending item 4 (which was already partially resolved on 2026-04-27 via quick task `260427-e8n` for the R1 slice; the R2 re-fire results landed subsequently and complete the resolution).

**Alternatives considered:**
- (a) **3 Tier-A R2 rows + R1 empty-body footer (adopted)** — substantively reflects the disk-authoritative Wave 2 R2 outcome (3 of 9 canonical-and-lattice pairs SURVIVE at the pre-registered Tier-A threshold per Wave 3 outcome `D-TA-WAVE3-OUTCOME-BRANCH_C_SURVIVE`); preserves the disclosure-honest empty-row framing for the R1 slice that has no non-empty PP.H4 columns; matches manuscript L168 narrative + L276-279 rendered table + L262 Conclusion §1 SURVIVE callout.
- (b) Original 10–20 row target (the manuscript decision-pending item 4 phrasing) — rejected: presupposes a non-zero base survival rate at PP.H4 ≥ 0.8 across the 28 R1 canonical-locus rows (which all returned empty PP.H4 columns); fabricating rows would violate `feedback_original_research_framing.md` rigor.
- (c) Empty-only Table 1 (suppress the 3 SH2B3 R2 Tier-A rows) — rejected: the SH2B3 BRANCH_C SURVIVE is the substantive Tier-A pass that anchors the §SH2B3 case study and the §Reframing of Cardiometabolic Pleiotropy Claims dual-evidence narrative; suppressing it would understate the audit's positive findings.

**Why:** The disclosure-honest framing is reviewer-defensible per `feedback_original_research_framing.md`; the 3 SH2B3 R2 Tier-A rows are substantive findings that survive matched-coverage real-LD `coloc.susie`; both row classes are reported transparently. The combined framing makes Table 1 informative on both axes (positive findings + structural attrition disclosure).

**How to apply:**
- Manuscript Table 1 (L274-279): 3 substantive rows (rendered) + 1 footer row (R1 slice empty-body summary referring to `results/track_a_aggregations/table1_surviving_rows.tsv`).
- Source TSV: `results/track_a_aggregations/table1_surviving_rows.tsv`.
- Wave 2 R2 commit: `b3395d9` (Snakemake target `bin/fire_canonical_susie_pairs.sh`).
- Wave 3 outcome decision token: `D-TA-WAVE3-OUTCOME-BRANCH_C_SURVIVE` (`.planning/phases/ta-sh2b3-canonical-and-cache-refresh/ta-sh2b3-CONTEXT.md` `<decisions>` block).
- Quick task R1 slice resolution: `260427-e8n`.
- Cross-reference: `.planning/amendments/track_a_decision_items_resolution_log.md` Item 4 (editorial trail).

---

## 2026-05-03 — DEC-2026-05-03-vcl-Item5: OSF amendment posted at osf.io/az52u + 10-entry consolidated deviation log

**Decision:** Lock the OSF amendment posting at `osf.io/az52u` (DOI `10.17605/OSF.IO/PVB5J`), originally landed via `/gsd-quick 260424-mxp` on 2026-04-24, and consolidated into a 10-entry deviation log via quick task `260503-kfq` (Wave 7 closeout) at `.planning/amendments/osf_deviations.md` (entries 8–17 covering the Track B m3 + m2-post-m3 + earlier quick-task cascade). Closes the original manuscript decision-pending item 5; coordination with Track B amendment posting is preserved as a Track B M2-discovery-time gate per `PROJECT-AMENDMENT-2026-04-22-genome-wide-reframe.md` §9.1.

**Alternatives considered:**
- (a) **Maintain consolidated 10-entry log at .planning/amendments/osf_deviations.md (adopted)** — single source of truth for OSF deviations; entries 1–7 cover pre-Wave-7 history; entries 8–17 cover Wave 4 + Wave 4.5 + m3 + m2-post-m3 + W7 closeout; matches the manuscript L128 cross-reference path (post-Pass-1 alignment).
- (b) Per-wave deviation logs (one log file per wave) — rejected: fragments the audit trail across 17+ files, breaks single-source-of-truth reviewer-discoverability.
- (c) Pre-register only the original 2026-04-24 amendment text and skip the W7 consolidation — rejected: the 10-entry consolidation captures Wave 4 cache-staleness refutation + Wave 1 SuSiE-RSS L-sweep PRESERVE-WITH-DISCLOSURE + m3 CDR v7→v8 adoption, all of which are substantive deviations from the original Project Plan that must appear in the OSF log for reviewer-defensibility.

**Why:** The OSF amendment + consolidated deviation log are the public pre-registration anchor for Track A's submission. Per `feedback_original_research_framing.md`, deviation transparency is a correctness requirement, not an optional feature; the W7 consolidation locks the Track A deviation surface ahead of *Genome Medicine* submission.

**How to apply:**
- Manuscript L128 (post-Pass-1 alignment) cross-references `.planning/amendments/osf_deviations.md` as the canonical deviation log path.
- Future Track A deviations append to `.planning/amendments/osf_deviations.md` as entries 18+ (preserve append-only convention).
- Track B M2-discovery-time OSF amendment is a separate gate per `PROJECT-AMENDMENT-2026-04-22-genome-wide-reframe.md` §9.1.
- Cross-reference: `.planning/amendments/track_a_decision_items_resolution_log.md` Item 5 (editorial trail).

---

## 2026-05-03 — DEC-2026-05-03-vcl-Item6: Figure roster locked at 5 main + 7 supplementary (S2 + S7 landed; S1, S3–S6 caption-only)

**Decision:** Lock the Track A figure roster at **5 main-text figures** (Figure 1A + 1B, Figure 2, Figure 3, Figure 4 demoted to Figure S5, Figure 5) plus **7 supplementary figures** (Figure S1, S2, S3, S4, S5, S6, S7). Substantively rendered: Figs 1A, 1B, 2, 3, S2, S7. Caption-only at this freeze: Figs S1, S3, S4, S5, S6. Figure 4 was demoted to Figure S5 because the pathway-enrichment input set is empty at the manuscript's PP.H4 ≥ 0.5 confidence threshold (see Results §Pathway Enrichment Analysis). Figure 5 is partial-descriptive-only by design (Tier A+B = 0; only Tier C descriptors).

**Alternatives considered:**
- (a) **5 main + 7 supplementary (adopted)** — matches the disk-authoritative figure landing cascade documented in `track_a_decision_items_resolution_log.md` Item 6 per-figure provenance table; matches the manuscript Figure legends section L342-L356; preserves the audit-driven additions Figure S2 (paired-fit structural inflation, audit-v2 §HQ2) and Figure S7 (LD-reference-quality dose-response, audit-v2 HQ#3).
- (b) Render all S1, S3–S6 placeholders before submission — rejected for this freeze: the captioned-but-unrendered slots are non-load-bearing for the audit's primary claims (per-region pairwise test counts at S1 is metadata; NEGR1/TMEM18 detail at S3/S4 is contingent on hub survival which did not occur at this freeze; S5/S6 are identity-LD comparison + negative-control behavior which are described in main-text Results); future Track B work covers these slots when the genome-wide signal set populates.
- (c) Drop Figure 5 entirely (since Tier A+B = 0) — rejected: the partial-descriptive Figure 5 with explicit "Tier A+B = 0; only Tier C descriptors" panel labeling is itself the figure's argument (the visible emptiness at the Tier A+B level is consistent with the §Discussion "primarily an LD-inflation artifact" framing per the Figure 5 caption at L350).

**Why:** The 5-main + 7-supplementary roster is the disk-authoritative figure landing state per the Wave 5 closeout (quick task `260501-wdn`). All audit-author High-Quality recommendations (HQ#2 Figure S2, HQ#3 Figure S7) are addressed with rendered outputs. The caption-only supplementary placeholders are reviewer-discoverable but do not block submission; future Track B work (the genome-wide MTAG/CPASSOC/HyPrColoc + AoU-AFR-LD discovery program) is the appropriate setting for populating S1/S3/S4/S5/S6 slots when the discovery signal set is non-empty.

**How to apply:**
- Manuscript Figure legends section (L342-L356) renders the 5-main + 7-supplementary captions; the rendered outputs at `docs/manuscript/figures/*.pdf` + `*.png` are the disk-authoritative artifacts.
- Pass-6 bundle regeneration (`bin/build_id_vs_ref_ld_submission_bundle.sh`) packages the rendered figures inside the *Genome Medicine* submission zip.
- Future caption-only S1, S3–S6 rendering tracked under Track B M2-discovery-time work, not Track A submission.
- Cross-reference: `.planning/amendments/track_a_decision_items_resolution_log.md` Item 6 (editorial trail).

## 2026-05-05 — DEC-2026-05-05-osf-r3-defer: OSF amendment posting deferred for TA-R3 audit-v2-driven phase; operator override; W5 closeout follow-up

**Decision:** Bypass the pre-execute hard gate `D-TA-R3-OSF-COVERAGE: COVERED` in the `ta-r3-audit-v2-driven-psd-and-r1-refire` phase by setting the token to `OVERRIDDEN at 2026-05-05T13:49:10Z` in `.planning/phases/ta-r3-audit-v2-driven-psd-and-r1-refire/ta-r3-CONTEXT.md`. The amendment text at `.planning/amendments/osf-amendment-r3-2026-05-04.md` (drafted 2026-05-04) is committed locally; the OSF web-UI posting to `osf.io/az52u` is deferred. W5 closeout brief flags this deviation to Cowork-side for v5 disclosure decision. This permits W1 LSF dispatch (15 PSD-regularized SuSiE-RSS fits) to fire on 2026-05-05 without serializing on the OSF posting workflow.

**Alternatives considered:**
- (a) **Override + defer to W5 disclosure decision (adopted)** — keeps HPC compute moving on 2026-05-05; preserves the option for Cowork-side to decide retroactive posting vs. cover-letter disclosure at v5 ship time; honors the project's "rigor over speed" principle (`feedback_rigor_over_speed.md`) by surfacing the deviation in the disk-authoritative deviation log + DECISIONS.md row + W5 closeout brief — i.e., the rigor concern (pre-registration timing) is addressed via *transparent disclosure*, not by *not running the analysis*.
- (b) Block W1 dispatch until OSF posting clears — rejected: serializes ~15 min of HPC parallelizable wall on a manual web-UI workflow; the analysis content is fully specified and locked on disk; the cost of posting *first* vs. *with disclosure* is asymmetric (the analysis itself does not change).
- (c) Skip the amendment entirely — rejected: this would violate `feedback_original_research_framing.md` (deviations from pre-registration must be transparently disclosed); the override is a *timing* deviation, not a *disclosure* deviation.

**Why:** The audit-v2 finding HQ#2(i) on the SH2B3 12q24 EUR LD matrix (23.46% negative eigenvalues / 50.4% effective rank / 6.7% variant coverage with all 3 backing per-trait SuSiE fits flagged `convergence_status = non_converged`) is the primary substrate driving the v5 manuscript revision; the W1 PSD-regularized re-fit is the analytical response. The decision matrix (FIRM / PARTIAL / COLLAPSE / NON_CONVERGE) is pre-specified in the on-disk amendment text and not Claude-selectable. Deferring the posting trades a small registration-timing concession for ~15 min of immediate HPC progress, with full transparency preserved via the deviation log + DECISIONS.md row + W5 closeout brief. Per `feedback_rigor_over_speed.md`, rigor is preserved through transparent disclosure rather than through speed-blocking the analysis.

**How to apply:**
- W1-W5 LSF dispatch under `ta-r3-audit-v2-driven-psd-and-r1-refire` proceeds without waiting on OSF posting.
- W5 closeout brief surfaces `DEC-2026-05-05-osf-r3-defer` and `D-TA-R3-OSF-COVERAGE: OVERRIDDEN` explicitly in the Cowork-side handoff package.
- Cowork-side decides at v5 ship time: (i) retroactive OSF posting + post-hoc deviation note, or (ii) v5 cover-letter disclosure as pre-registration limitation. Both are acceptable.
- Cross-references: `.planning/osf_deviations.md` (under "Deviations (OSF amendment required)"); `.planning/phases/ta-r3-audit-v2-driven-psd-and-r1-refire/ta-r3-CONTEXT.md` D-TA-R3-OSF-COVERAGE token; `.planning/amendments/osf-amendment-r3-2026-05-04.md` amendment text.


## 2026-06-01 — DEC-2026-06-01-aou-r8-env-derive: R9→R8 CDR switch + env-derive/suffix-discover AoU AUX paths (Track B m3)

**Decision:** (1) Switch the AoU workspace CDR reference from the unresolvable `C2024Q3R9` to `C2024Q3R8` (cdrv8; + `prep_C2024Q3R8`). (2) Make `src/python/aou_ld_panel.py` resolve the AUX ancestry/relatedness tables fully from the runtime environment instead of hardcoded literals: `_resolve_aux_base` env-derives the AUX base from `$WGS_ACAF_THRESHOLD_MULTI_HAIL_PATH`, and `_resolve_aux_file` discovers each table by its canonical filename SUFFIX. Commits `f4c495c`, `e196ac1`, `9646ac9` (env-derive base + close CHECK-C gate), `3ee42c8`, `09c1e32` (suffix-discover filenames).

**Context (all confirmed live this session):**
- R9 was bound in workspace metadata but **unresolvable by the env-creation CDR binder** — a genuine Standard Analysis (Jupyter) env's startup log threw `cdrv8 - R9 not found` (not a featherweight artifact). R8 binds cleanly (`WORKSPACE_CDR=…C2024Q3R8`). R8 and R9 are both **cdrv8/v8** → genomically identical for the pure-Hail LD build (the R-revision refreshes the curated/BigQuery tier we do not use + applies participant withdrawals).
- The RW 2.0 controlled genomic bucket is **`gs://vwb-aou-datasets-controlled/`** (was `fc-aou-datasets-controlled`). `_resolve_aux_base` absorbed the rename with no code edit (`ENV-DERIVED: True`).
- The R8 aux files carry **pipeline-version filename prefixes** (`aux/ancestry/echo_v4_r2.ancestry_preds.tsv`, `aux/relatedness/samples_relatedness_flagged_samples.tsv`); schemas unchanged (research_id/ancestry_pred; sample_id — verified by byte-range header peek). `_resolve_aux_file` discovers them by suffix; `samples_relatedness.tsv` (pairwise i.s/j.s/kin) is correctly NOT selected.

**Alternatives considered:**
- Keep the R9 pin and re-probe (rejected — R9 is a broken pin; a broken pin is not a valid pin; reopen-trigger of the q04 keep-pin lock was met).
- Hardcode the new R8 literals (bucket + `echo_v4_r2.`/`samples_` filenames) (rejected — these are platform/pipeline-version strings that already drifted twice (fc→vwb, bare→prefixed) and will drift again; "discover, don't pin" per [[feedback_extract_reusable_utilities]] / [[feedback_rigor_over_speed]]).
- Auto-tie-break ancestry ambiguity (rejected — silently picking among >1 ancestry-prediction files could corrupt the cohort; hard-fail and stop instead).

**Why:** R9 will not bind, so it cannot be the analysis CDR; R8 is genomically equivalent for this pure-Hail build and is the pre-migration revision. Env-derivation + suffix-discovery make the whole AoU path surface (bucket / CDR version / filename prefix) a no-op for future platform changes, removing the manual CHECK-C gate from the critical path while keeping the code reviewer-defensible.

**How to apply (Track B reproducibility / OSF disclosure):**
- Disclose the **CDR-revision deviation (C2024Q3R9 → C2024Q3R8, both cdrv8)** in the Track B methods/deviation trail; note R8/R9 are genomically identical for the LD build.
- Provenance sidecars record the RESOLVED (discovered, prefixed) aux paths, so the exact files used are captured per fire.
- Adjudicated adversarial-review dispositions (2 rounds) recorded in `.planning/quick/260601-cca-env-derive-aux-base-close-check-c/SUMMARY.md`.
- Reopen only if a future CDR fails to expose WGS/AUX at AOU-0 (same trigger as the prior keep-pin lock).

## 2026-08-05 — DEC-2026-08-05-m3-ld-read-path: BLOCKER-1 remedy locked at threading `{input.ld_matrix}` into `run_susie_rss.R` behind a new `--ld-file`

**Decision:** Fix the AFR_aou LD-panel unreachability by **passing `{input.ld_matrix}` into `run_susie_rss.R` through a new `--ld-file` argument**, making `resolve_ld_path` the single source of truth for which LD matrix a fit reads. The `--ld-dir`-based reconstruction stays as a fallback so no existing caller breaks. Carter's call, taken at a `/gsd-resume-work` on 2026-08-04/05; the two alternatives were rejected (below). **This is the gate on the ~11-day / $385–1,084 AoU fire** and the premise m3-04c must be REPLANNED around — the existing m3-04c plan's Task 1 cannot deliver its headline `must_have` as written.

**Context (re-verified firsthand this session, not inherited from the handoff):**
- `run_finemap`'s `shell:` block passes only `--ld-dir {params.ld_dir}` and `--region {params.region_id}`. It **never passes `{input.ld_matrix}`** — that input is a **DAG declaration only**. Repo-wide, the sole `shell:` block consuming that variable is `qtl_coloc.smk:316`, a different rule.
- `run_susie_rss.R:125-127` **rebuilds its own path** as `file.path(ld_dir, ancestry, paste0(region_id, ".rds"))`, where `ancestry` is `AFR` and never `AFR_aou`; no rule anywhere promotes `AFR_aou/*.rds` into `AFR/`. On a miss it falls **silently to an identity matrix** (`:472-474`).
- ⇒ The m3-04c curated→M2 crosswalk is **NECESSARY BUT NOT SUFFICIENT**. Proven by simulating the post-fire world: with the panel present, `resolve_ld_path` returns `…/AFR_aou/m2_region_00067.rds` (exists) while SuSiE opens `…/AFR/FTO_16q12.rds` (absent). The 2026-08-03 diagnosis was right but **one layer too shallow** — it verified three ways, all at the declaration layer.
- ⚠ `run_finemap.params.region_id` is now at **`finemap.smk:206`**, not the `:158` the m3-04c plan and older docs cite. m3-04b inserted +48 lines above `params:`, so **every `finemap.smk` line number in the m3-04c plan is stale** and its do-not-touch guard now points at the block the executor must edit. Re-anchor to `2bda675`.

**Alternatives considered:**
- **A promote/symlink rule** materializing `AFR_aou/*.rds` into the `AFR/` directory the R script already reads (rejected — leaves the declare-vs-read split alive, mixes two provenances inside one directory, and adds a materialization step that can go stale silently; it papers over the defect instead of removing it).
- **A per-ancestry `ld_dir`** so `params.ld_dir` already points at `AFR_aou` for AFR fits (rejected — smallest diff and no R edit, but the resolver and the dir logic would then encode the same `AFR → AFR_aou` mapping in two places, worsening the existing duplicated-path-defaults problem the blast radius logged as MEDIUM-4).

**Why:** The chosen remedy kills the declare-vs-read split **permanently** rather than routing around it, and makes the artifact Snakemake declares provably identical to the artifact the script opens. Both alternatives leave a second, independent place where the mapping can drift — the precise failure mode that produced this blocker. It does touch a frozen-adjacent R script, which is why it required Carter's authorization rather than an agent's judgment. Consistent with [[feedback_declared_input_is_not_the_read_path]] and [[feedback_rigor_over_speed]].

**How to apply:**
- **Do NOT fire the loop until this lands.** Otherwise the ~$385–1,084 buys a panel that the fine-mapping DAG silently ignores — the exact outcome the m3-04 replan existed to prevent.
- **REPLAN m3-04c around this decision**: re-anchor every `finemap.smk` line number to `2bda675`; fold the BLOCKER-2 test rewrite in as an **explicit reviewed task** (`test_occlusion_lockstep_wiring.py:410` asserts the exact string m3-04c must replace, and the real `params.region_id` pin sits immediately above it at `:406` — so "just make tests/m3 pass" baits an executor at the one line that must never change); strike the `snakemake --dry-run --quiet` acceptance criterion as unsatisfiable pre-fire, citing D-04b-03.
- **Only the `resolve_ld_path(region_id=)` argument may change.** `run_finemap.params.region_id` stays untouched.
- Acceptance test for the remedy: prove `resolved == what-the-script-opens` — grep the rule's `shell:` for `{input.ld_matrix}`, then assert the R script opens that exact path. A green DAG is not evidence.
- Cross-refs: `.planning/phases/m3-aou-afr-ld-panel-build/m3-04b-BLAST-RADIUS.md` §4 (recommended sequence) and §3 (gate binding).

---

## 2026-08-06 — DEC-2026-08-06-sr4-freeze-scope: the source freeze is a CODE pin, not a byte pin; comments are deliberately FREE

**Decision:** The **source-file** freeze in this repository pins **CODE**, not
bytes. Comments, Python docstrings, blank lines and trailing whitespace are
**deliberately outside** every freeze gate. Landed by `quick-260806-sr4` under
`AUTH-SR4-RESCOPE`, `AUTH-SR4-K3` and `AUTH-SR4-EXTEND` (Carter, 2026-08-06).

**What is pinned:**

- The **CODE** of `src/legacy/region_analysis/scripts/run_susie_rss.R` at
  `bf04199` — a whole-file code-only **floor** plus five named numeric-bearing
  symbols (`regularize_ld`, `run_susie_with_ladder`, `safe_region_id`,
  `load_ld_matrix`, `assert_declared_ld_authoritative`). The symbol pins are
  **diagnostics** (they name *which* block moved); **the floor is the safety
  net**, and it is not optional: `:659-1357` — roughly 700 lines including the
  fitting flow and all three `toJSON` emits — lives inside **no function at
  all**.
- The **CODE** of `src/python/plink_ld_to_npz.py`,
  `src/python/condition_ld_matrix.py` and `src/python/occlusion_span_filter.py`
  at `bf16289` — whole-file plus all **22** top-level symbols (13 + 3 + 6),
  **derived from the source at the pin, never hand-transcribed**. Before this,
  `bf16289` was enforced by **zero** tests anywhere in the repository.

**What is deliberately FREE:** comments, docstrings, blank lines, trailing
whitespace. **Fixing a wrong comment in a frozen file now costs nothing** — no
unfreeze, no re-pin, no decision.

**Why a guard exists at all:** `BLOCKER-1` proved this pipeline can move Track A
numbers **silently** — fixing the LD read path moved EUR `r[1,2]` 0.1 → 0.9,
credible sets 3 → 10, nonzero PIPs 200 → 78, while `ld_status` and
`ld_overlap_fraction` (the two fields anyone would check to argue nothing moved)
stayed **byte-identical**. And there is no cheap regression oracle: re-checking
the AFR side needs the AoU perimeter and the ~11-day billed fire. **Silent
numeric drift with no cheap oracle is the threat.** The guard is not weakened
here; it is aimed at the right target.

**Context — the cost of the old scope was concrete.** The byte pin
(`git diff --exit-code <SHA> -- <file>`) appeared in **no** `DECISIONS.md` entry;
it grew up downstream as a proxy for Track A's frozen NUMBERS. It made shipping a
**known-false** census figure the *cheaper* option: finding **K-3** shipped
`1,944` (correct `1,909`) inside a comment at `run_susie_rss.R:1018-1019` because
correcting a comment would have "cost an unfreeze". **A rule that makes shipping
a falsehood cheaper than fixing it is mis-scoped.** K-3 is closed in the same
window as the proof that the new mechanism permits it: the correction landed and
**the pin did not move**.

**What this is NOT.** This does **not** touch
`.planning/amendments/TRACK-A-FROZEN-NUMBERS.md`, the aggregator md5 lock
recorded in `DEC-2026-05-03-vcl-Item2`, or the three SH2B3 EUR `.fit.rds` md5
pins. (Those md5 literals are deliberately NOT restated here: they are recorded
in exactly the two places that own them, and a copy in a third entry is a second
source of truth waiting to drift.) Those are frozen **NUMBERS** — Carter's recorded decisions — and they are a
**different thing that happens to share a word**. Conflating the two either
breaks a recorded decision or manufactures one.

**Alternatives considered:**

- (a) **Keep whole-file byte pins** — rejected. It makes shipping a known
  falsehood the cheaper option, which is *how K-3 happened*, and
  `[[feedback_fixed_sha_whole_file_pin_is_a_timebomb]]` names the failure mode
  (a fixed-SHA whole-file pin is green once and red forever after; b77's stalled
  a task one day after the pin was written).
- (b) **Symbol pins only, no whole-file floor** — rejected. ~700 lines of
  `run_susie_rss.R`, including all three `toJSON` emits, live inside no function,
  so an enumerate-the-symbols design has a silent hole. **Proven by NC-SR4, not
  argued:** perturbing the `:1357` emit goes RED on the floor while all five
  symbol pins stay GREEN.
- (c) **A naive `#`-to-end-of-line stripper** — rejected. It makes a code change
  concealed after an in-string `#` **invisible**. **Proven by NC-SR3, not
  argued:** the same synthetic fixture is RED under the utility and *identical*
  under the naive stripper, in **both** languages. That would have converted the
  guard into the structurally-incapable-assertion class this project has been
  bitten by eight times.
- (d) **Gate all 8 files `HANDOFF.json` calls frozen** — rejected. **Five have
  demonstrably moved** and declaring a moving file frozen is a **decision**, not
  an inference.

**Why:** The guard's justification is real and is preserved; only its *aim* was
wrong. It pinned BYTES when what needs protecting is NUMERIC BEHAVIOUR.

**How to apply:**

- The forward gate is `pytest tests/m3/test_source_freeze_pins.py`. The utility
  is `tests/m3/source_freeze.py`. `git diff --exit-code` on `run_susie_rss.R`
  survives nowhere in `tests/`.
- **THE RE-PIN PROTOCOL, IN ONE SENTENCE:** an authorized **code** change updates
  **exactly one constant per FROZEN SUBJECT** — `R_CODE_REF` for
  `run_susie_rss.R`, `PY_CODE_REF` for the three Python modules — to the landing
  commit's SHA, **and nothing else**. `FROZEN_R_CODE_REV` and `FREEZE_CODE_REF`
  are **import aliases** of `R_CODE_REF`, so they follow automatically.
  **Comment and docstring changes update nothing.**
- **THE NEVER-RE-PIN RULE, as a DERIVED GATE rather than a hand-written list.**
  Differential substrates are not pins, and a sweep that bumps one silently
  destroys a control (`[[feedback_fixing_a_split_unpins_what_it_pinned]]`). A
  hand-enumeration is the wrong shape — there are **eight** `PRE_CHANGE_REF`s
  plus `BASE_COMMIT` and two `BASELINE_REV`s across `tests/m3/`, and any omission
  *licenses* a sweeper to bump the ones left out. So: **every `*_REF` / `*_REV` /
  `BASE_COMMIT` / `BASELINE_REV` constant in `tests/m3/` must carry a `#:` bucket
  annotation from {CODE PIN | DIFFERENTIAL SUBSTRATE | HISTORICAL NARRATIVE}, and
  only CODE PINs ever move.** Enforced permanently by
  `test_source_freeze_pins.py::test_every_pin_constant_declares_its_bucket` (17
  constants found on 2026-08-06), not by this prose.
- `K3_PRE_FIX_REF` is a **DIFFERENTIAL SUBSTRATE** by name: it is what makes the
  acceptance proof survive the first re-pin. Today it and `R_CODE_REF` both hold
  `bf04199` — a **coincidence of this window** — and they diverge **by design**
  the moment a code change moves `R_CODE_REF`.
- **Extending the freeze to a new file** is a one-line addition to the pin table
  **plus a recorded decision that the file is frozen.**
- **The stripper inventory — this is not the first stripper.** **NINE** ad-hoc
  comment-strippers already existed when `source_freeze.py` was written
  (`strip_py_comments`, `r_code_only`, `code_only`, `_code_lines`,
  `_strip_py_comments`, `_strip_r_comments`, `_code_only`, `_strip_comments`,
  `_strip_hash_comments`), and `_code_lines` in
  `test_variant_catalog_fallback_legacy_semantics.py` is a hand-rolled instance
  of this very utility. They are **registered and superseded going forward**;
  **none is refactored**, because each backs a different assertion with
  deliberate semantics (`strip_py_comments` KEEPS triple-quoted strings because a
  Snakemake `shell:` body IS one; `code_only` DELETES them) and rewiring them is
  unauthorized and carries real regression risk. `r_code_only` is deliberately
  **kept** and consumed as an **independent R cross-check** of the new mask.
  What existed **nowhere** was the **FREEZE convention** itself — no
  `DECISIONS.md` entry, and `bf16289` enforced by zero tests.
- **What this does NOT cover, stated as a limit rather than sold as coverage:**
  the pins are over **source text** only. They detect *that code moved*, never
  *whether a number moved*. No fit is run and no `.rds`, `.npz` or region JSON is
  produced or compared. YAML support was deliberately **not** built.
- Cross-refs: `[[feedback_extract_reusable_utilities]]`,
  `[[feedback_fixed_sha_whole_file_pin_is_a_timebomb]]`,
  `[[feedback_green_assertion_needs_a_negative_control]]`,
  `[[feedback_negative_control_defeated_by_bytecode_cache]]`,
  `[[feedback_fixing_a_split_unpins_what_it_pinned]]`; K-3 in
  `.planning/phases/m3-aou-afr-ld-panel-build/deferred-items.md`;
  `DEC-2026-08-05-m3-ld-read-path` (BLOCKER-1 — the reason a guard exists).

## 2026-08-07 — DEC-2026-08-07-e2-orientation-disposition: E-2 disposed as option A (leave the code, DISCLOSE a MATERIAL exposure)

**Decision:** Adopt **option A** for blast-radius item **E-2** (the QTL-beta ↔
panel-ALT orientation). The code is **NOT** changed. The exposure is **disclosed
as a stated limitation** in the manuscript and the OSF record. Carter's call,
2026-08-07, on measured evidence.

**Why A and not B, on the evidence:**

1. **B is currently unexercisable.** `build_qtl_coloc_manifest.py::_ancestry_for_region`
   returns `"EUR"` unconditionally (**E-4**), so **zero** AFR QTL-coloc jobs exist.
   A fix gated to AFR would be the **third** correct-but-inert closure in this arc
   after findings **E** and **G**.
2. **B moves Track A numbers**, and Track A is **in submission**.
3. **The only substrate available to validate B is an identity-LD stub tree**
   (`use_identity = TRUE`, `R` NULL, EUR/AFR/TRANS byte-identical). Making a
   Track-A-moving correction validated against stubs would be worse than the
   defect.

**⚠ THE EXPOSURE IS MATERIAL, NOT MINOR — DO NOT SOFTEN THIS IN THE WRITE-UP.**
Measured 2026-08-07 with the shipped `ld_allele_join_indices()` over the 207 real
region variant catalogs (`e2-exposure-measure.R`, `e2-exposure-real-corpus.tsv`).
Across the **five regions Track A's coloc numbers actually depend on**:

| Track A region | exact | flipped | ratio |
|---|---|---|---|
| `CXADR_F2RL1_6p21` | 28,415 | 18 | **0.06%** |
| `MC4R_18q21` | 14,141 | 10 | **0.07%** |
| `SH2B3_12q24` | 11,826 | 333 | **2.74%** (tiles 1–2 = **0.00%**; **tile 3 = 20.33%**) |
| `APOL1_22q12` | 4,910 | 1,108 | **18.41%** |
| `FTO_16q12` | 7,188 | 2,245 | **23.80%** |
| **pooled** | 66,480 | 3,714 | **5.29%** |

Whole corpus: per-region **median 17.82%**, max 38.68%, **195 of 206** regions
affected.

**⚠ A CORRECTION TO THE RECORD.** An interim report stated SH2B3 tile 3 was
"0.20%". It is **20.33%** — a ratio of `0.2033` misread as a percentage, a 100×
error in the reassuring direction, in the very claim this decision was first
proposed on. The corrected numbers are the ones above. **The anchor tiles (1, 2)
are genuinely 0.00%; tile 3 is not.**

**What the number means, precisely.** It is the share of bindable variants whose
REF/ALT are **transposed between the region variant catalog and the panel's
`variants` frame at the same coordinate** — i.e. the **population in which an
orientation error can occur**, not a count of realized sign errors. It does not
by itself demonstrate that any published `PP.H4` is wrong. It does mean **"we
checked and it is immaterial" is NOT a defensible statement** for `APOL1_22q12`
or `FTO_16q12`.

**Obligations this decision creates (none discharged yet):**

1. A manuscript **limitation** paragraph carrying the real per-region numbers —
   naming `APOL1_22q12` (18.41%) and `FTO_16q12` (23.80%) explicitly rather than
   quoting only the flattering 5.29% pooled figure.
2. An **OSF record** entry, consistent with the standing "state it, do not let a
   reader find it by diffing" discipline.
3. ⚠ **An open question that is above an executor's authority and is NOT settled
   by this decision: is this a LIMITATION or a CORRECTION?** Two of five coloc
   regions carrying ~18–24% transposed variants is large enough that a reviewer
   may reasonably read it as the latter. Registered for Carter.

**Rejected alternatives:**
- **B now (correct the orientation)** — rejected: inert without E-4, moves
  Track A numbers mid-submission, and validatable only against stub panels.
- **Quote the pooled 5.29% alone** — rejected: it is dragged down by the two
  clean large regions and hides that two regions sit near 20%. A fit is
  per-region; the per-region figures are the honest unit.

**When B becomes right:** bundled with **E-4**, after the AoU panel exists, with
a real-LD re-measurement, a before/after comparison and the OSF disclosure the
E-2 entry already specifies. **E-2 and E-4 are coupled; neither alone is a
complete change.**

**Cross-refs:** `.planning/phases/m3-aou-afr-ld-panel-build/deferred-items.md`
(E-2, E-4 and the 2026-08-07 evidence update);
`.planning/amendments/TRACK-A-FROZEN-NUMBERS.md` (untouched by this decision);
`[[feedback_a_count_is_a_claim_scope_and_reconcile]]`.

## 2026-08-11 — DEC-2026-08-11-e2-framing-correction: E-2 is framed as a CORRECTION (framing B); the matched pair ms-correction + osf-correction is selected

**Decision:** E-2's disclosure is framed as **B — CORRECTION**. The complete
matched pair `ms-correction` (the manuscript paragraph) + `osf-correction` (the
OSF record entry) from the `260811-oku` drafts is **selected**. Carter's call,
**2026-08-11**, delegated to the standing recommendation on the oku decision
surface:

> "Based on your recommendation, choose the pair for E-2, and for SR4-OPEN,
> correct the handoff language"

This **resolves obligation (3)** of `DEC-2026-08-07-e2-orientation-disposition`
— *"is this a LIMITATION or a CORRECTION?"* — which that entry registered as an
open question above executor authority. Obligation (3) is **DISCHARGED**.

**⚠ THE AXIS GUARD — framing B is NOT disposition option B.**
`DEC-2026-08-07-e2-orientation-disposition` disposed E-2 as **option A**, and
that disposition stands unmoved: the code is still not changed, no Track A
number moves, and nothing here reopens it. Only the **framing** axis moved. The
two Bs sit on different axes, and an entry that let them blur would read as an
undeclared reversal of a Carter decision.

**Why B — the four grounds, as recorded on the decision surface:**

1. **Accuracy.** A limitation is something the data cannot do; this is something
   the pipeline **did wrongly** — matching on coordinates while ignoring the
   alleles. Filing it under Limitations describes it inaccurately, and inaccuracy
   in the **reassuring** direction is exactly the class of error this arc has
   already committed twice (the 100× tile-3 misread; the `46/182` fixture quoted
   as a measurement).
2. **The magnitude claim is bounded either way.** Both bodies carry the same
   identity-LD-stub caveat and the same "population, not realised errors"
   sentence. B corrects the **convention** — provable in code, substrate-
   independent — while **bounding** the magnitude, which is stub-bound. It does
   not over-claim the size of anything.
3. **B's extra obligation is one the E-4 bundle already carries.** The real-LD
   re-measurement, the before/after comparison and the further OSF update are
   already the stated conditions under which the code change becomes right. B
   puts them on the public record instead of in a planning file.
4. **The asymmetry favours B.** Over-correcting costs a paragraph. Under-calling
   a measured 18–24% exposure that a real panel later confirms costs the record
   showing the softer word was chosen **after** measuring 18.41% and 23.80%.
   Standing posture: rigor over speed in any gray-area trade-off.

**⚠ PRE-PLACEMENT VERIFICATION STEP — Carter's, and it happens before placement.**
It is a step, not an unresolved question, and it is not a reason to reopen the
framing. The target journal's policy is the one input to this decision that is
not in this repository. Before the paragraph is placed, check whether the
journal's process reads a "correction" framing on a manuscript **in submission**
as a formal **post-publication correction notice**. If it does, keep **B's
CONTENT** and use **A's PLACEMENT** — the Limitations section — per the flip
condition recorded on the oku decision surface. That is a **placement** change
only: it does not reopen the framing, does not change a number, and does not
change a sentence of either selected body.

**What becomes PUBLIC on posting.** The `osf-correction` body closes with a
commitment: the join is made allele-aware; the exposure is re-measured on the
real panel; the affected African-ancestry results are **regenerated and
re-reported** with a before-and-after comparison; and both are posted as a
further update **whether or not the reported conclusions change**. Today that is
an **internal** E-4 obligation. **Posting converts it into a public commitment**,
and at that point it must be registered as a tracked obligation of the E-4 work
(oku post-paste checklist item 6) so it cannot be lost.

**Discharge status:**

| Obligation | Status | Discharges when |
|---|---|---|
| **(3)** LIMITATION vs CORRECTION | ✅ **DISCHARGED** by this entry | the framing is chosen **and** recorded in `.planning/DECISIONS.md` — done here |
| **(1)** manuscript paragraph | ⛔ **OPEN** — Carter's external action | `ms-correction` is placed in the Track A (`id-vs-ref-LD`) manuscript, after the pre-placement journal-policy check above |
| **(2)** OSF record entry | ⛔ **OPEN** — Carter's external action | `osf-correction` is posted as a **NEW supplementary file** on `osf.io/az52u` — never a new version of `trsx5` or `tcujq` — **and** its URL + timestamp are recorded in `.planning/osf_deviations.md` |

⚠ **The oku OSF draft's post-paste checklist item 3 does NOT conflict with this,
and must not be reported as conflicting.** That checklist sequences the same
recording *after* posting and asks it to cite the entry's URL. Obligation (3)
discharges **here**, per the discharge table on the oku decision surface — the
framing is chosen and recorded. The URL cross-reference is an addition made when
**(2)** discharges, and it does not un-discharge (3).

**How to apply:**

- The paste-ready selected pair is
  `.planning/quick/260811-tf3-record-carter-decisions-e-2-framing-b-co/260811-tf3-SELECTED-PAIR-correction.md`.
  Its two bodies are **byte-identical** to their oku source blocks, proven by
  `cmp` against a machine extraction rather than by inspection.
- ⛔ **No agent posts to OSF, edits a manuscript file, or edits the body of a
  posted amendment.** OSF bodies are append-only. Obligations (1) and (2)
  discharge only by Carter's external actions.
- ⛔ **Never quote the pooled 5.29% alone.** It is **dragged** down by the two
  clean large regions; name 18.41% (`APOL1_22q12`) and 23.80% (`FTO_16q12`) in
  the same breath.
- ⛔ **Never cite these as the real-LD exposure.** Every panel measured is an
  identity-LD stub, so they are catalog↔panel-frame transposition rates for
  variant bookkeeping and nothing more.
- The unselected `ms-limitation` / `osf-limitation` texts stay in the oku
  directory as the record of what was considered, and are **not** to be posted.
- The oku harness `260811-oku-check-drafts.sh` was **green at selection time**,
  and the tf3 extraction is byte-identical to its blocks, so the extraction
  inherits that clause evidence by identity instead of re-asserting it.

**Alternatives considered:**

- (a) **Framing A — LIMITATION.** Rejected on grounds 1 and 4. It is not a wrong
  description of the *magnitude* — both bodies bound that identically — it is a
  wrong description of the *defect*.
- (b) **Defer the framing until a real panel exists.** Rejected. Obligations (1)
  and (2) cannot be written in no framing at all, Track A is in submission now,
  and the one future fact that would have argued for A — a near-0% real-panel
  measurement — is already covered as a further OSF update rather than as a
  retraction.
- (c) **B's content with A's placement.** **NOT rejected.** It is held as the
  conditional outcome of the pre-placement journal-policy check above.

**Cross-refs:** `DEC-2026-08-07-e2-orientation-disposition` (obligation (3));
the three oku deliverables —
`.planning/quick/260811-oku-discharge-e-2-disclosure-obligations-dra/260811-oku-e2-framing-decision-surface.md`,
`…/260811-oku-e2-manuscript-limitation-drafts.md`,
`…/260811-oku-e2-osf-entry-drafts.md`;
`.planning/phases/m3-aou-afr-ld-panel-build/deferred-items.md` (E-2 and E-4);
`[[feedback_a_count_is_a_claim_scope_and_reconcile]]`,
`[[feedback_rigor_over_speed]]`.

## 2026-08-11 — DEC-2026-08-11-sr4-disposition: SR4-OPEN is answered NEVER ACTUALLY FROZEN; the handoff language was wrong and is corrected

**Decision:** the five files were **NEVER ACTUALLY FROZEN**. The handoff's
"frozen/pinned at `bf16289`" language for them was **wrong**, and it is
**corrected, not defended**. **No drift review is required.** Carter's call,
**2026-08-11**:

> "Based on your recommendation, choose the pair for E-2, and for SR4-OPEN,
> correct the handoff language"

The five, with their measured drift vs `bf16289`:
`src/python/occlusion_manifest.py` **+46 / −8** ·
`src/python/occlusion_present_rate_scan.py` **+154 / −21** ·
`src/python/drop_occluded_from_sumstats.py` **+97 / −24** ·
`src/scripts/ld_npz_to_rds.R` **+313 / −62** ·
`src/snakemake/schemas/pipeline.schema.yaml` **+119 / −0**.

**Evidence.** The dossier at
`.planning/quick/260811-pmv-sr4-open-evidence-dossier-were-the-five-/260811-pmv-DOSSIER.md`,
landed by `f78bbc1` (T1), `399c50f` (T2) and `2b13dce`. Four independent
measurements agree, and none contradicts:

1. **`bf16289` is not a freeze commit.** It is a `docs(handoff)` session-close
   commit that changed **one** file — `.continue-here.md`, +19 / −3 — and touched
   **none** of the eight. A pin that never touched what it pinned was a
   **bookmark**, not an act of freezing.
2. **The freeze convention did not exist in the register until after all the
   drift.** `DEC-2026-08-06-sr4-freeze-scope` is the only freeze entry;
   `grep -c '<basename>' .planning/DECISIONS.md` returned **0** for all five;
   and `bf16289` matched **zero** files under `tests/ src/ config/ Snakefile` at
   **every one of the 8 drift commits** — measured at the drift commits
   themselves rather than inferred from today.
3. **All 8 distinct drift commits are traceable.** For each, the task token
   resolves to a real artifact directory **and** the commit's short SHA is named
   inside that artifact (13 grep hits). There is no untraceable commit, so
   nothing is forced to `DRIFT-NEEDS-REVIEW`; every one landed under a planned,
   executed and summarised GSD task.
4. **The label was COLLECTIVE, and it was a status report, not a prohibition.**
   The five were never declared frozen individually. Four of them appear only
   inside one sentence — *"All 7 pinned files 0-line diff vs `bf16289`"* — whose
   grammatical content is an observation that they were currently unchanged, not
   an instruction that they must not change.

**⚠ The two facts that cut the other way — stated, not buried:**

- **F1–F4: that collective label PREDATED the drift.** `2bda675` is dated
  **2026-08-03**, and `git merge-base --is-ancestor` confirms it precedes
  `3bb8783`, `bf963df`, `fac9a93` and `57b381f`. Something *had* been written
  about these files before they moved, and they moved anyway. This is **genuine
  contrary evidence** and is weighed rather than dismissed. Three things bound
  how much it carries: it is a **status report** (*"0-line diff"*), not a freeze
  instruction; it lives in a **handoff narrative** rather than in the decision
  register, and this project has already baked the rule that an invariant with
  no named enforcer is a belief; and it was enforced by **measured zero** at each
  drift commit.
- **F5 (`src/snakemake/schemas/pipeline.schema.yaml`) was NEVER in the "7 pinned
  files" roster at all** — that roster is 4 m3-07 modules + 3 frozen contracts —
  and its only individual label (`HANDOFF.json` `freeze_state` at `63453db`,
  2026-08-06) **postdates all of its drift**. It was called frozen only after it
  had stopped moving, so **there is nothing to review**.

**Stated limits.** `NEVER ACTUALLY FROZEN` is a statement about **process and
intent**, and it is **not a code review**: nobody read the `+46 / −8` or the
`+313 / −62` to judge whether the changes were right. The narrative
first-appearance dates are **LOWER BOUNDS** — 17 `HANDOFF.json`, 29 `STATE.md`
and 22 `.continue-here.md` history objects could not be read (missing loose git
objects, a known recurring GPFS failure), and the unreadable set skews **old**,
which is exactly where an earlier freeze label would live. ⚠ **Recovering an
earlier label would not move this disposition**, because nothing enforced it at
any drift commit and every drift commit is traceable to a reviewed SUMMARY.

**Consequences:**

- **No drift review.** The set that is deliberately *not* being reviewed is named
  so it is explicit: `3bb8783`, `bf963df`, `fac9a93`, `aeed8c0`, `57b381f`,
  `64f420a`, `2563451`, `d7dfa67` — 8 commits across the tasks `260804-rtc`,
  `260805-23d`, `260805-o7o`, `260805-w7u` and `m3-04b`.
- **The three genuinely 0-diff files stay gated.** `src/python/plink_ld_to_npz.py`,
  `src/python/condition_ld_matrix.py` and `src/python/occlusion_span_filter.py`
  remain gated by `tests/m3/source_freeze.py` at `PY_CODE_REF`, unchanged by this
  entry.
- **NO NEW PIN is created by this decision.** None of the five is added to
  `PY_FROZEN_RELS`, and
  `test_the_handoff_frozen_claim_is_recorded_as_partly_false` stays green
  asserting that they are **out** of the pinned set.
- **Any future pin is its own task**, and it costs: a recorded decision that the
  file is frozen; a `#:` bucket annotation on the new constant; a **negative
  control** OBSERVED red; a change to the handoff-claim test, which goes RED the
  moment a file is added; and — for F5 only — a YAML code-stripper that
  `tests/m3/source_freeze.py` does not have, since it supports `LANG_R` and
  `LANG_PY` only.
- ⚠ **An honest note on what a pin would buy.** A pin at `bf16289` is **not
  available** for these five: they have moved, so it would be red at birth. Any
  pin would therefore be the weaker claim *"these must not change from here"*
  rather than *"these have not changed since the freeze."* That is legitimate to
  want and legitimate to decline.

**How to apply:**

- `HANDOFF.json` and `.planning/STATE.md:39` already carry the explicit
  retraction of *"All 7 pinned files 0-line diff vs `bf16289`"*. **Do not repeat
  the retracted claim.**
- ⚠ **Residual live sites, OUT of the write scope of the task that landed this
  entry and registered here as the follow-up:** `.planning/STATE.md:15` and
  `.planning/ROADMAP.md:1077` both still assert `ld_npz_to_rds.R` is
  frozen/unchanged when it is **+313 / −62**. Correcting them is a separate task.
- ⚠ **The dated historical `>` blocks are NOT correction sites**
  (`STATE.md:266`, `:278`, `:297`, `:301`, `:311`, `:349`, `:362`;
  `.continue-here.md:57`, `:113`, `:205`, `:217`, `:233`, `:249`, `:252`). They
  correctly describe what was believed when they were written, and rewriting them
  would destroy the record this disposition rests on.

**Alternatives considered:**

- (a) **FROZEN-AND-DRIFTED**, i.e. review the 8 commits — rejected on the
  evidence. F5 would be its least defensible member: never in the roster, and its
  label postdates its drift, so there is no window in which changing it violated
  anything.
- (b) **Answer NEVER-FROZEN and pin the five at today's HEAD in the same breath**
  — rejected as a bundled decision. Declining today forecloses nothing: the pin
  question is independent of the SR4-OPEN answer and can be taken up whenever it
  is worth its own recorded decision and its own observed-red control.

**Cross-refs:** `DEC-2026-08-06-sr4-freeze-scope`;
`.planning/phases/m3-aou-afr-ld-panel-build/deferred-items.md` (SR4-OPEN);
the `260811-pmv` dossier;
`[[feedback_a_claimed_invariant_needs_a_named_enforcer]]`,
`[[feedback_green_assertion_needs_a_negative_control]]`,
`[[feedback_fixed_sha_whole_file_pin_is_a_timebomb]]`.


---

## 2026-08-12 — DEC-2026-08-12-adversarial-review-remediation: the five-way review is remediated; ONE canonical stale-site table supersedes the three divergent lists

**Decision:** the 2026-08-11/12 five-way adversarial review of commit range
`7d575a5..42c060e` is **remediated in three parts** — a **v2** E-2 outgoing
disclosure pair, the **260811-rcw PRE-FIRE gate review corrected in place**, and
a **claim-level sweep** of the record surfaces. This entry is the register of
what was found, what was fixed, and what was **deliberately left**. Carter's
call, **2026-08-11**: *"Run it"* (following *"100% certain we have all our bases
covered ... comprehensive adversarial review using codex and
/assess-blast-radius"*).

**⛔ THE TWO 2026-08-11 DECISIONS STAND UNCHANGED AND ARE NOT REOPENED.**
`DEC-2026-08-11-e2-framing-correction` (E-2 framing = **B, CORRECTION**) and
`DEC-2026-08-11-sr4-disposition` (**never actually frozen**). The review found no
reason to revisit either. **This work fixes texts and surfaces, never decisions.**

### The review, including what it CLEARED

Reviewers: **Codex CLI v0.141.0** (external, read-only sandbox) plus **four blind
parallel read-only investigators** (D1 record-surface consistency, D2 fire-surface
fidelity, D3 disclosure content, D4 guard integrity + repo health). Every finding
was evidence-cited by at least one reviewer; the blockers were independently
confirmed by two.

**What it CLEARED is load-bearing and is recorded so it is not re-litigated:**
all eleven outgoing figures re-derive to the digit from the two `e2-exposure`
TSVs (three independent re-derivations); the pooled 5.29% never appears alone;
the identity-LD-stub caveat is present in both outgoing bodies; the
46/182 = 25.3% synthetic-fixture and the 100× misread are correctly labelled and
were never externally reported; **no posted OSF body was contradicted or
touched**; no frozen number moved; the word "revision" appears nowhere; the
`260811-pmv` SR4 dossier's evidence chain held under attack; DECISIONS.md was
provably append-only (252/0) and HANDOFF.json parsed; §5 of the rcw review is
faithful to m3-04c PLAN Task 3; **zero perimeter contact proven by log grep**;
no source/test/config drift in the whole range; `origin == 42c060e`; the standing
`test_source_freeze_pins.py` gate untouched with 39 passed; and STATE.md's
frontmatter byte-identical with its pre-existing unparseability **not aggravated**.

### What it FOUND, and what was done (by part and finding ID)

**PART A — the outgoing E-2 disclosure pair. A **v2** pair now supersedes v1.**

| ID | Finding | Fix |
|---|---|---|
| **A-BLOCKER-1** | v1 said the catalog↔panel join *"matched on coordinates alone and ignored the alleles"*. **False of that join.** `src/snakemake/scripts/ld_allele_join.R:205-270` is a 4-key allele-aware matcher (`k4_exact` + `k4_swap`, palindromes dropped at `:232-239`, duplicated 4-keys removed from the match table at `:211-219`) and **its own `flipped` counter PRODUCED every disclosed percentage** | v2 attributes the numbers to the shipped matcher; names the disclosed property as the orientation **measured and reported but deliberately NOT APPLIED** to the QTL beta at `run_qtl_coloc.R:478-479` (a recorded decision, `DEC-2026-08-07-e2-orientation-disposition` option A); and confines the allele-blind CHR:POS description to the **fine-map-side** join, **fixed for AFR only and still position-only on EUR today** because `config/pipeline.yaml`'s `ld_read_path` is ancestry-scoped |
| **A-BLOCKER-2** | v1 committed to *"the join is made allele-aware"* — **already shipped** — and to regenerating *"the affected African-ancestry results"* — an ancestry with **zero** coloc jobs (E-4: `_ancestry_for_region` returns `"EUR"` unconditionally) | v2 names the **real** three-part remedy (apply the measured orientation to the QTL beta; a GRCh38→GRCh37 allele reconciliation on the QTL side; an ancestry gate if Track A must not move) and scopes the re-report to **every affected ancestry that HAS results at remediation time, explicitly including EUR**. Condition-bounded on E-4 + a real non-identity panel; **no schedule** |
| **A-BLOCKER-3** | the ms paragraph had lost its bounding and nowhere said the code was unchanged — a Methods reader could infer a fix had been made and results regenerated | v2 restores all three: population-**not**-realised-errors; **the analysis code is unchanged by this disclosure**; and no PP.H4 is shown wrong. (Framing B is **not** disposition option B) |
| **A-HIGH-1** | unit equivocation: the **tile-row** median was labelled per-region | v2 states **both** units, labelled: per TILE-ROW **195 of 206**, median **17.82%**, max **38.68%**; per LOCUS **49 of 51**, median **0.4234%**, max **38.6824%**; the five-region table is labelled LOCUS-unit |
| **A-MEDIUM** | missing measurement basis + provenance pointer; "published" → "**reported**" direction of effect; the trsx5 interaction merely **asserted** unaffected; no original-research framing sentence; `(3 cells)` | all five fixed. The trsx5 interaction is now **reasoned**: the posted 2026-07-10 body premises a **position-based** join (`:47`) and lockstep exclusion (`:57`), and palindrome-dropping is a **new one-sided drop class** relative to that premise — recorded as a **premise update**, bounded at **144,176** palindromic drops = **19.34%** of the bindable set, and **counted** in `dropped_palindromic`, therefore auditable |
| **A-HARNESS** | the v1 harness could not have caught any of it: token-presence not number↔label fidelity; a file-scoped pooled guard; no word boundaries on (UN)DISCHARGED; `expect_red` hard-wired to the `ms` group | `260812-09a-check-v2-pair.sh` — 45 clauses, 3 groups, **16 controls all OBSERVED RED**, including an APOL1↔CXADR label swap, a block-scoped pooled-alone isolator with an out-of-block companion, and an UNDISCHARGED→DISCHARGED flip |

**PART B — the PRE-FIRE gate review. It FALSE-PASSED its own check.**

**B-BLOCKER-1** is the one that could have cost money. The document Carter reads
immediately before a ~11-day / **$385–1,084** fire told him to poll with
`gsutil ls gs://${WORKSPACE_BUCKET}/ld/AFR_aou/*.npz | wc -l`. `WORKSPACE_BUCKET`
**already carries `gs://`** (`SKILL.md:43`), so that double-prefixes: gsutil errors
to **stderr**, stdout is **empty**, `wc -l` prints **0** — which is exactly what
the pre-fire *"expected: 0"* row EXPECTS, and which during STEP B polling reads a
**healthy fire as dead**. Same defect class the project already fixed once in
**quick-260611-tbw** (gap C3). Corrected **at all three points of use** (§4 row 1,
the liveness-arbiter block and STEP B — the latter two previously carried **no
command at all**), in the literal-bucket primary form, with a correctly-quoted env
alternate and a never-prefix warning at each site.

**B-HIGH-1**: **276 is not a pass bar** — restored to both the liveness paragraph
and STEP B. **B-MEDIUM 1–5**: the open-items table refreshed and dated; the
`<panel-uri>` placeholder replaced by a URI **derived from the producer**
(`run_native_ld_panel.py:122/:732/:734` + `SKILL.md:12`) rather than from the
reviewer's guess; the real-`.bim` row now says honestly that no runnable command
can be written from NC State and that the 0-vs-1-based index origin is **OPEN**;
three §2 rows labelled last-known with an explicit re-verification ruling each,
plus a **new §4 row 5** for the cohort MTs; and a new **§2.1(9)** recording the
m3-04c PLAN's branch (ii)/(iii) self-contradiction with the **code-correct**
reading. **B-LOW 1–4**: three wrong line anchors fixed and their echoes chased,
"four" negative-control tests → **three**, and `L-11` / `L-09` / `L-16` rescoped
to claim exactly what their commands prove. A dated
`## Corrections (2026-08-12)` changelog names every finding ID.

⚠ **Three of the review order's own anchors were wrong at HEAD** (`:1494-1497`,
`:920-926`, `:942`) and one range was short (`:715-718` vs the measured
`:716-718`). **The measured values were used and the disagreements are recorded**
in the changelog rather than propagated.

### The scoped SR4 grep restatement (Codex #4) — the evidence, honestly bounded

The `260811-pmv` dossier reported **0 hits** for each of the five basenames in
`.planning/DECISIONS.md`. That measurement was taken at **`0e7e309`**
(`git cat-file -t 0e7e309` → commit), **before `DEC-2026-08-11-sr4-disposition`
itself named those basenames**. Re-measured **at HEAD, 2026-08-12**, the same
`grep -c` now counts:

| basename | @ `0e7e309` | @ HEAD |
|---|---|---|
| `occlusion_manifest.py` | 0 | **1** |
| `occlusion_present_rate_scan.py` | 0 | **1** |
| `drop_occluded_from_sumstats.py` | 0 | **1** |
| `ld_npz_to_rds.R` | 0 | **2** |
| `pipeline.schema.yaml` | 0 | **2** |

Every hit at HEAD is **self-reference by the disposition entry**. **This does not weaken the disposition** — the finding it supported was that *nothing in
`src/`, `tests/`, `config/` or `Snakefile` ever enforced the `bf16289` pin*, which
is unchanged. It scopes the **evidence** honestly, so that no future reader re-runs the grep, gets a non-zero count, and concludes the dossier was wrong.

### The oku harness caveat (D4-10) — what "enforced by" actually bought

Two surfaces read `260811-oku-check-drafts.sh` as **standing enforcement of 29
control-backed clauses**. The measured figure is **4 observed-red of 29 clauses,
and all six of its controls target the `ms` group alone**; the other 25 clauses
were **never observed failing**, so they are green without a negative control.
The harness is also **task-local and was never in CI**. Both STATE.md surfaces are
rescoped to **"gated at selection time by (task-local, not CI)"**. The
defeat-resistant replacement is `260812-09a-check-v2-pair.sh`.
⛔ **The closed `260811-oku` SUMMARY and VERIFICATION are deliberately NOT
edited** — a closed task's record stands; the caveat is recorded here instead.

### ★ THE ONE CANONICAL RESIDUAL / STALE-SITE TABLE

**This table SUPERSEDES the three divergent lists that had grown across
`DECISIONS.md`, `HANDOFF.json` and `STATE.md`.** There is now one list, and it is
**RENDERED FROM** `.planning/quick/260812-09a-adversarial-review-remediation-v2-disclo/260812-09a-stale-claim-sweep.tsv`
— never retyped — so the register and its evidence cannot diverge into a fourth.

⚠ **Scope, stated so the counts reproduce.** `grep -r` does **not** follow
symlinks on this GPFS tree (it silently **under**-counts) and recursing from the
repo root silently **over**-counts, so the sweep used an **explicit file list**:
`.planning/*.md`, `.planning/*.json`,
`.planning/phases/m3-aou-afr-ld-panel-build/*.md` **plus `.continue-here.md`**
(which the glob misses), and `.claude/skills/*/SKILL.md` — **83 files**.
⚠ The TSV is **tab-separated and not CSV-quoted**: its excerpts contain quote
characters, and a `QUOTE_MINIMAL` csv reader merges rows (it read 130 back as 118
during authoring). Split on TAB.
⚠ **One scope exclusion, and it is not a convenience.** `DECISIONS.md` is swept
**up to this very heading**. This entry is the **record of** the enumeration, not a
subject of it — it necessarily *quotes* every stale claim in order to register it,
so counting itself would make the sweep circular and self-inflating. That is the
same scoping discipline the `260811-rcw` review states for its own Reconciliation
log. **Everything before this heading IS swept** — and it contributes 9 of the 86
left rows (C1 ×3, C4 ×1, C5 ×5). The generator and
`260812-09a-check-sweep.sh` apply the **identical** cut, or the residual assertion
would be meaningless.

| Claim | The stale claim | fixed | left | elim. | Where it is LEFT, and why |
|---|---|---|---|---|---|
| **C1** | the RETRACTED "all 7 pinned files 0-line diff vs `bf16289`" freeze claim | 3 | 38 | 0 | `STATE.md` ×12; `.continue-here.md` ×6; `m3-04b-W4-occlusion-catalog-and-consume-seam-PLAN.md` ×5; `m3-04b-W4-SUMMARY.md` ×4; `DECISIONS.md` ×3; `m3-07a-UAT.md` ×2; `HANDOFF.json` ×1; `deferred-items.md` ×1; `m3-04b-BLAST-RADIUS.md` ×1; `m3-04c-W4-panel-reachability-egress-and-fire-PLAN.md` ×1; `m3-07c-W7-present-rate-and-lockstep-PLAN.md` ×1; `m3-07c-W7-present-rate-and-lockstep-SUMMARY.md` ×1 — DECISIONS.md is STRICTLY APPEND-ONLY / INSIDE THE FRONTMATTER FENCE (measured: lines 1-24). The frontmatter must stay byte-identical and its YAML is pre-existing-unparseable / dated deferred-items entry that already carries the correct disposition inline; superseded by DEC-2026-08-12 / dated historical block or quick-task ledger row / dated phase record (PLAN/SUMMARY/REVIEW/BLAST-RADIUS/UAT/CONTEXT/RESEARCH/VALIDATION) stating what that plan asserted on its own date; rewriting it would falsify the historical record / explicitly DATED key (headline_2026_08_0X) / inside a dated historical '>' block |
| **C2** | "ZERO Carter decisions outstanding" carrying a stale outstanding-list | 8 | 0 | 0 | **none** — no surviving un-annotated hit anywhere in scope |
| **C3** | "THREE E-2 obligations / all UNDISCHARGED" after (3) was discharged | 3 | 0 | 0 | **none** — no surviving un-annotated hit anywhere in scope |
| **C4** | the LIMITATION-vs-CORRECTION framing question presented as OPEN | 3 | 3 | 0 | `DECISIONS.md` ×1; `STATE.md` ×1; `deferred-items.md` ×1 — DECISIONS.md is STRICTLY APPEND-ONLY / dated deferred-items entry that already carries the correct disposition inline; superseded by DEC-2026-08-12 / dated historical block or quick-task ledger row |
| **C5** | SR4-OPEN presented as an open question after it was decided | 13 | 11 | 0 | `DECISIONS.md` ×5; `STATE.md` ×2; `.continue-here.md` ×2; `deferred-items.md` ×2 — DECISIONS.md is STRICTLY APPEND-ONLY / dated deferred-items entry that already carries the correct disposition inline; superseded by DEC-2026-08-12 / dated historical block or quick-task ledger row / inside a dated historical '>' block |
| **C6** | `ld_npz_to_rds.R` asserted frozen / unchanged / byte-unchanged | 4 | 32 | 0 | `STATE.md` ×7; `m3-06-W6-ld-nan-psd-conditioning-PLAN.md` ×5; `m3-07b-W7-span-filter-and-manifest-PLAN.md` ×4; `m3-06-W6-ld-nan-psd-conditioning-SUMMARY.md` ×3; `m3-07c-W7-present-rate-and-lockstep-PLAN.md` ×3; `.continue-here.md` ×2; `m3-04c-W4-panel-reachability-egress-and-fire-PLAN.md` ×2; `m3-04b-W4-SUMMARY.md` ×1; `m3-04b-W4-occlusion-catalog-and-consume-seam-PLAN.md` ×1; `m3-07-CONTEXT.md` ×1; `m3-07-RESEARCH.md` ×1; `m3-07-VALIDATION.md` ×1; `m3-07c-W7-present-rate-and-lockstep-SUMMARY.md` ×1 — INSIDE THE FRONTMATTER FENCE (measured: lines 1-24). The frontmatter must stay byte-identical and its YAML is pre-existing-unparseable / dated historical block or quick-task ledger row / dated phase record (PLAN/SUMMARY/REVIEW/BLAST-RADIUS/UAT/CONTEXT/RESEARCH/VALIDATION) stating what that plan asserted on its own date; rewriting it would falsify the historical record / inside a dated historical '>' block |
| **C7** | the superseded suite figure 548P/31S/0F quoted as current | 3 | 1 | 0 | `m3-04c-BLAST-RADIUS.md` ×1 — dated phase record (PLAN/SUMMARY/REVIEW/BLAST-RADIUS/UAT/CONTEXT/RESEARCH/VALIDATION) stating what that plan asserted on its own date; rewriting it would falsify the historical record |
| **C8** | the TILE-ROW median 17.82% mislabelled as a per-region median | 2 | 0 | 0 | **none** — no surviving un-annotated hit anywhere in scope |
| **C9** | superseded gate narratives (panel_reachability / blocker1_ld_read_path / aou_loop_refire) | 3 | 1 | 0 | `STATE.md` ×1 — dated historical block or quick-task ledger row |
| **C10** | the 260811-oku harness read as standing 29-clause enforcement | 0 | 0 | 2 | **none** — no surviving un-annotated hit anywhere in scope |
| **TOTAL** | 10 claims, **130** recorded hits over **83** scanned surfaces | **42** | **86** | **2** | |

**`fixed`** = a dated 2026-08-12 supersession note sits within ±6 lines of the
hit. **`left`** = deliberately untouched, reason recorded. **`eliminated`** = the
wording was rewritten, so the pattern no longer matches anywhere in scope.

**The classes of site deliberately LEFT, and why:**

1. **Dated phase records** (`m3-*-PLAN.md`, `-SUMMARY.md`, `-BLAST-RADIUS.md`,
   `-UAT.md`, `-CONTEXT.md`, `-RESEARCH.md`, `-VALIDATION.md`) — each states what
   that plan asserted **on its own date**. Rewriting them would falsify the record.
2. **The dated historical `>` blocks** in `STATE.md` (`:266`, `:278`, `:297`,
   `:301`, `:311`, `:349`, `:362`) and `.continue-here.md` (`:57`, `:113`, `:205`,
   `:217`, `:233`, `:249`, `:252`) — **explicitly protected by
   `DEC-2026-08-11-sr4-disposition`**: *"rewriting them would destroy the record
   this disposition rests on."* Verified before editing that **none** of this
   task's STATE.md targets (`:47`, `:48`, `:49`, `:55`, the oku ledger row, Session
   Continuity) is in that set, and that all seven protected lines begin with `>`
   while no target does. For `.continue-here.md` **the fix IS the prepend+demote**.
3. **`STATE.md:233` and the `:1625/:1626` quick-task ledger rows** — dated ledger
   entries, **no action needed**, listed here so their absence from the fix set is
   deliberate rather than an omission.
4. **`DECISIONS.md` itself** — strictly append-only, and every hit is a
   retraction or decision entry *stating* the claim in order to retract or answer
   it. Correct as written.
5. **`STATE.md`'s frontmatter** — see the reported item below.
6. **`HANDOFF.json`'s explicitly dated keys** (`headline_2026_08_05`,
   `headline_2026_08_05c`) — snapshots of their own date, not live status fields.
   ⚠ The **undated** `headline` key **was** corrected, because it is live.
7. **The `HANDOFF.json` entry-[0] double-✅ skim risk** — cosmetic; **no action**.

### ⚠ ONE ITEM REPORTED RATHER THAN FIXED

**`STATE.md:15` — the false *"Frozen contracts byte-unchanged (… `ld_npz_to_rds.R`
…)"* claim was NOT edited, and it cannot be as specified.** Measured at HEAD,
STATE.md's frontmatter runs **lines 1–24** (`---` at `:1` and `:24`), so `:15`
sits **inside** the fence, as does `:17` `last_activity`. Editing it would break
the **frontmatter byte-identity** requirement this task is bound by, in a
frontmatter whose YAML is already pre-existing-unparseable. It is therefore
recorded as a **body-side note** in STATE.md's Session Continuity, in
`HANDOFF.json` `carter_decisions_outstanding[2]`, and here. The claim is false:
`ld_npz_to_rds.R` is **+313 / −62** and **never-frozen** per
`DEC-2026-08-11-sr4-disposition`. ⚠ The remediation plan had treated `:15` as an
ordinary comment block outside the frontmatter; **it is not**.

### What the claim-level sweep caught that a file-by-file one would not

Sweeping by **claim** rather than by **file** found five live sites the
file-by-file scope had not named: **`ROADMAP.md:213`** (a second
`ld_npz_to_rds.R … UNCHANGED` assertion), **`STATE.md:28`** (the live
RESUME-HERE heading still self-labelling 2026-08-07 as LATEST), and three live
`HANDOFF.json` fields — **`headline`** (asserting three undischarged obligations,
an open question, and the per-region unit error), and
**`carter_decisions_outstanding[0]`** and **`[2]`** (the first still routing a
reader to the **superseded v1 paste-ready pair**, which is the one that could
have caused a wrong posting). All five are corrected.

### Standing facts about this remediation

⛔ **Nothing was posted to OSF. No manuscript file was touched. No posted
amendment body was edited. No file under `src/`, `tests/`, `config/`, `Snakefile`
or `results/` moved. ZERO perimeter contact** — no `gsutil`, `gcloud`, `bq` or
`wb`, not even read-only control-plane. **Nothing was fired.** The v1 artifacts in
`260811-oku` and `260811-tf3` are **byte-untouched**, proven by
`git diff --exit-code` with that gate itself observed red on a deliberate v1
mutation. `HANDOFF.json` parses after every edit and its changes are confined by a
containment walker to exactly the intended paths. `DECISIONS.md` remains
append-only, byte-prefix-identical to `42c060e`. STATE.md's frontmatter is
byte-identical, with a negative control proving the gate can fail.

**Cross-refs:** `DEC-2026-08-11-e2-framing-correction`;
`DEC-2026-08-11-sr4-disposition`; `DEC-2026-08-07-e2-orientation-disposition`;
`DEC-2026-08-06-sr4-freeze-scope`;
`.planning/quick/260812-09a-adversarial-review-remediation-v2-disclo/` (the v2
pair, the three harnesses, the sweep TSV, `260812-09a-REVIEW-FINDINGS.md`);
`.planning/quick/260811-rcw-…/260811-rcw-PRE-FIRE-GATE-REVIEW.md`
`## Corrections (2026-08-12)`;
`[[feedback_a_count_is_a_claim_scope_and_reconcile]]`,
`[[feedback_a_claimed_invariant_needs_a_named_enforcer]]`,
`[[feedback_green_assertion_needs_a_negative_control]]`,
`[[feedback_scope_a_guard_to_the_property_not_a_proxy]]`.

---

## 2026-08-12 — DEC-2026-08-12-e2-obligation1-venue-and-obligation2-skip: obligation (1) prepped placement-ready with a Nature-first venue ladder; obligation (2) SKIPPED by direction (deferred, not discharged)

**The directive, verbatim (Carter, 2026-08-12, 17:48 EDT):**

> "For E-2 obligation (1), we will write a draft and then determine the
> best/most rigorous/reputable journal to submit to (we will aim for nature
> but we can adjust for others). skip this E-2 obligation (2)."

**Directive 1 — obligation (1) prepped placement-ready; venue re-targeted
Nature-first.** The placement SPEC
`.planning/quick/260812-ot2-e-2-obligation-1-placement-draft-and-jou/260812-ot2-placement-draft-ms-correction-v2.md`
carries the `ms-correction-v2` block **byte-verified** against the v2 pair
file (machine extraction + recorded `cmp`, with the negative control observed
red first), the exact manuscript anchors (after the `### Ethics Statement`
body, before `## Results`; new heading `### Correction and Disclosure:
Variant-Orientation Exposure`), and the Limitations pointer sentence (item
(7)). Venue selection is re-targeted **Nature-first** per
`.planning/quick/260812-ot2-e-2-obligation-1-placement-draft-and-jou/260812-ot2-journal-selection-memo.md`
(Nature flagship with the formal transfer cascade → optional Nature Genetics
→ Nature Communications → AJHG / Genome Biology → Genome Medicine → PLOS
Genetics / HGG Advances; honest top-3 recorded), **superseding the manuscript
header's incumbent *Genome Medicine* line as ADVICE** — the header itself is
untouched, and updating it is Carter's own edit. **Obligation (1) remains
OPEN** — it discharges only at Carter's placement; this entry records
preparation, not discharge.

**Directive 2 — obligation (2) SKIPPED by direction.** No OSF drafting, no
posting prep, no `.planning/osf_deviations.md` work was performed. Status:
skipped-by-direction = **DEFERRED, NOT DISCHARGED** — the v2 file §4 row for
(2) stays **UNDISCHARGED**, and its discharge condition (posting as a NEW
supplementary file on `osf.io/az52u` **and** the URL + timestamp record in
`.planning/osf_deviations.md`) is unchanged. The **E-4 public-commitment
obligation is NOT registered** by this entry — its trigger is posting, which
is skipped.

**The coherence consequence, and the P-1/P-2 fork.** The v2 block's final
sentence claims a posted supplementary entry on `osf.io/az52u`; with (2)
skipped, that claim is **false at placement time**. The fork is recorded in
the SPEC's section 5 — Carter chooses at placement:

- **P-1 (pair-coherent — RECOMMENDED):** place the block byte-intact and
  treat (2) as **deferred-to-submission** — the OSF entry must exist by the
  time the manuscript is submitted. Grounds: the rigor-over-speed standing
  rule, and the v2 file §3 item 4 pair-matching check assumes the two halves
  of the pair agree.
- **P-2 (skip-permanent):** replace ONLY the final sentence with the marked
  variant in the SPEC ("P-2 VARIANT — NOT part of the gated v2 pair;
  Carter-directed deviation"). After P-2 the placed text is **no longer "the
  v2 pair half"**; the deviation is Carter-directed and recorded here.

**Discharge status (statuses restated for the record; none moves in this
entry):**

| Obligation | Status |
|---|---|
| **(3)** LIMITATION vs CORRECTION | ✅ **DISCHARGED** — `DEC-2026-08-11-e2-framing-correction` |
| **(1)** manuscript paragraph | ⛔ **OPEN** — placement-ready per the ot2 SPEC; discharges at Carter's placement |
| **(2)** OSF record entry | ⛔ **OPEN** — deferred by direction; discharge condition unchanged |

**How to apply:**

- Carter places `ms-correction-v2` per the SPEC (a <=2-minute action),
  choosing **P-1 or P-2** at placement; venue actions follow the memo's
  ladder.
- ⛔ No agent edits `docs/manuscript/id-vs-ref-LD.md`, posts to OSF, or edits
  the body of a posted amendment. Obligations (1) and (2) discharge only by
  Carter's external actions.
- The standing number rules of the v2 file §4 bind anything quoted out of the
  pair bodies; this entry quotes no figures.

**Cross-refs:** `DEC-2026-08-11-e2-framing-correction`;
`DEC-2026-08-07-e2-orientation-disposition`; the v2 pair file
`.planning/quick/260812-09a-adversarial-review-remediation-v2-disclo/260812-09a-SELECTED-PAIR-correction-v2.md`;
the two ot2 deliverables
(`260812-ot2-placement-draft-ms-correction-v2.md`,
`260812-ot2-journal-selection-memo.md`);
`260812-ot2-CONTEXT.md` / `260812-ot2-RESEARCH.md`.

## 2026-08-12 — DEC-2026-08-12-e2-venue-ladder-adopted: Carter adopted the recommended ladder — Nature first (format-flexible, no restructuring), pre-committed transfer to Nature Communications, AJHG anchor

**Decision (CARTER, 2026-08-12 21:36 EDT):** *"what's your recommendation for
venue? let's go with that recommendation."* The recommendation adopted, from
`260812-ot2-journal-selection-memo.md` §3:

1. **Rung 1 — Nature (flagship),** submitted format-flexible as the manuscript
   stands (~15.4k words; Nature Portfolio accepts format-neutral initial
   submissions, so this rung costs a fast desk decision — days to ~2 weeks —
   and NO restructuring work). Satisfies the Nature-first directive at
   near-zero cost.
2. **On decline — accept the formal Manuscript Transfer Service referral to
   Nature Communications** (referee reports travel if gathered). The realistic
   Nature-brand landing for corrective/benchmark genomics at this scale.
3. **If the Nature-brand path exhausts — AJHG** (anchor; best
   reputation-per-realistic-odds; ancestry equity is a core editorial theme;
   $0 subscription route), with **Genome Biology** beside it. Genome Medicine
   and PLOS Genetics / HGG Advances remain the memo's lower rungs, unchanged.

**Placement interaction:** `ms-correction-v2` placement stays the §1 default
(Methods correction-and-disclosure note + Limitations pointer). The
pre-placement check answered NO-MACHINERY at every surveyed venue; Nature's
Methods word cap binds only at accepted-format stage, which would trigger a
full reformat anyway.

**Standing condition (stated once, not asserted either way):** the ladder is
valid only if NO submission of this manuscript is pending anywhere — dual
submission is prohibited at every venue. If a prior submission (e.g. the
2026-05-12 package) is under review, the ladder waits on withdrawal/decision.

**At placement (Carter's edits, per the SPEC):** update the manuscript Status
header's target-venue line (SPEC §8 — it still names *Genome Medicine*); run
the SPEC §3 steps INCLUDING Step 0 (the P-1/P-2 closing-sentence fork).

**Cross-refs:** `DEC-2026-08-12-e2-obligation1-venue-and-obligation2-skip`
(the Nature-first re-target + obligation-(2) skip this refines);
`260812-ot2-journal-selection-memo.md` (facts + flags);
`260812-ot2-RESEARCH.md` (per-venue verification trail).

## 2026-08-12 — DEC-2026-08-12-e2-p1-closing-sentence: Step 0 fork CHOSEN — P-1, the v2 block placed byte-intact; obligation (2) becomes post-by-submission-day

**Decision (CARTER, 2026-08-12, interactive choice at the Step 0 fork):** **P-1**
— the `ms-correction-v2` paste block is placed **byte-intact**, including its
closing sentence referencing the osf.io/az52u supplementary entry.

**Consequence, stated plainly:** obligation (2) is no longer skipped-indefinitely;
it is **deferred WITH A DEADLINE = submission day**. Before/at submitting the
manuscript anywhere (rung 1 = Nature per
`DEC-2026-08-12-e2-venue-ladder-adopted`), Carter posts `osf-correction-v2` as a
NEW supplementary file on osf.io/az52u AND records its URL + timestamp in
`.planning/osf_deviations.md` — so the placed closing sentence is true at
submission. At that posting, the E-4 public commitment the osf body carries gets
registered as a tracked obligation (v2 pair §4). ⛔ No agent posts to OSF; the
posting and the record are Carter's external actions.

**Not chosen:** P-2 (the marked variant sentence) — remains in the SPEC §5 as the
record of what was considered; not to be placed.

**Pair coherence preserved:** the placed manuscript half is exactly the gated v2
pair's §1 body; the framing-B pair-matching check (v2 §3 item 4) holds.

**Cross-refs:** `DEC-2026-08-12-e2-obligation1-venue-and-obligation2-skip` (the
skip this converts to a dated deferral); `DEC-2026-08-11-e2-framing-correction`
(framing B, unmoved); the ot2 placement SPEC §3 Step 0 / §5.

## 2026-08-12 — DEC-2026-08-12-e2-obligation1-placed: ms-correction-v2 PLACED — obligation (1) DISCHARGED; placement executed by the agent under Carter's explicit directive

**Authorization, recorded because it overrides a standing rule:** Carter's
mid-turn directive *"complete these steps with --auto --chain"* (2026-08-12
~21:40 EDT), issued immediately after adopting the venue ladder and choosing
P-1, explicitly authorized agent execution of the ot2 SPEC §3 placement steps
and the §8 header update. This is a Carter-authorized exception to the standing
*"no agent edits a manuscript file"* rule, scoped to exactly these edits. The
rule otherwise STANDS: no agent posts to OSF, edits a posted amendment body, or
submits a manuscript anywhere — those remain Carter's external actions.

**What was placed (commit carries the diff):**
1. **Methods note** — new subsection `### Correction and Disclosure:
   Variant-Orientation Exposure` between §Ethics Statement and `## Results`,
   containing the `ms-correction-v2` paste block **byte-intact** (P-1 per
   `DEC-2026-08-12-e2-p1-closing-sentence`). **Gate run at point of placement:**
   the placed 13 content lines are cmp-identical to the v2 pair's
   PASTE-BEGIN/END content (sha256 `302fa89cc936…` both sides).
2. **Limitations pointer** — the SPEC §6 sentence appended as item **(7)**;
   present exactly once (grep = 1).
3. **Header venue lines** (SPEC §8) — Status (:3) and Target-venue (:7) now
   carry the adopted ladder (`DEC-2026-08-12-e2-venue-ladder-adopted`),
   superseding the *Genome Medicine* primary.

**Consequence: E-2 obligation (1) is DISCHARGED 2026-08-12.** The v2 pair's
discharge condition — the paragraph placed in the Track A manuscript — is met;
its "Carter's external action / no agent performs it" agency clause was
overridden by the directive above, on the record here. The v2 file's §4 status
table and the SPEC's §1/§4 framing predate this discharge and stay byte-intact
as dated records (the v2 file is a harness-gated artifact; the ledger is the
canonical status).

**Still open, with its deadline:** obligation **(2)** — post `osf-correction-v2`
on osf.io/az52u + record URL/timestamp in `.planning/osf_deviations.md` —
**before/at submission day** (P-1 makes the placed closing sentence true only
then). The E-4 public commitment registers at that posting. ⛔ Agent never posts.

**Cross-refs:** `DEC-2026-08-12-e2-p1-closing-sentence`;
`DEC-2026-08-12-e2-venue-ladder-adopted`; `DEC-2026-08-11-e2-framing-correction`
(framing B, unmoved); `DEC-2026-08-07-e2-orientation-disposition` (option A,
code unchanged — still true: this is a docs-only placement).

## 2026-08-12 — DEC-2026-08-12-no-preprint: NO bioRxiv preprint — the standing "Day 1 regardless" plan is REVOKED

**Decision (CARTER, 2026-08-12 22:37 EDT, verbatim):** *"No we aer not making a
bioRxiv preprint. hell no!"*

**Effect:** the manuscript header's standing *"bioRxiv preprint Day 1
regardless"* plan (present since the 2026-04 pivot draft) is REVOKED; both
header tails in `docs/manuscript/id-vs-ref-LD.md` (:3, :7) now state NO
preprint. No preprint is posted at any rung of the adopted venue ladder.
**Ladder interaction:** none of the adopted rungs requires a preprint (Nature /
Nature Communications / AJHG / Genome Biology all merely PERMIT one); the only
venue that REQUIRES a preprint is eLife, which was already a non-rung
"parallel-philosophy option" in the memo — it is now additionally EXCLUDED by
this directive. The `§Pre-bioRxiv placeholder-fill` citations elsewhere in the
manuscript are the NAME of a frozen-record section in
`TRACK-A-FROZEN-NUMBERS.md` (historical), not a preprint plan — untouched.

**Cross-refs:** `DEC-2026-08-12-e2-venue-ladder-adopted` (unchanged);
`260812-ot2-journal-selection-memo.md` (its per-venue preprint-policy column is
FACT research and stands; its Day-1-compatibility framing is now moot).

## 2026-08-16 — DEC-2026-08-16-aou-credit-request-denied: AoU DENIES the compute-credit request (final) — and in denying it, CONFIRMS our `_SUCCESS` root cause

**Source:** All of Us support ticket **57144**, Kyera Actkins (AoU), **2026-07-24
16:35 CDT**; relayed by Carter 2026-08-16. Covers the **2026-05-21 empty-MT
catastrophe** (~$2,100 of compute against a `_SUCCESS`-stamped, 0-byte MT).

**Outcome: DENIED, final.** No credits or refunds are issued for compute charges
associated with user-run analyses. There is no further appeal path and none will
be pursued. **The money is spent.**

### THEIR POSITION (the vendor's account — recorded, not adopted)

1. ★ **Verbatim, and this is the load-bearing sentence:** *"Hail's mt.checkpoint()
   will still write a dataset and produce _SUCCESS markers even if the underlying
   MatrixTable being checkpointed is empty."* They recommend verifying the MT
   contained data prior to checkpoint (e.g. `mt.count()` before the write).
2. **Job configuration / scale.** A large job on relatively few workers plus a
   "highly customized Spark configuration (spark.executor.cores=1,
   spark.executor.memory=5g)" can affect execution and "introduce unintended side
   effects that are difficult to diagnose or reproduce."
3. **Paused/resumed environment.** The job may not have completed as expected, or
   logs may have been lost; without a complete log or a reproducible run they
   cannot isolate a root cause.
4. **Forward recommendation:** *"validate workflows on smaller subsets of data and
   with default configurations before scaling up to long-running, high-cost jobs."*
5. **Offer:** they will review a smaller reproducible example (notebook/script),
   and point to the Hail community (discuss.hail.is / hail.zulipchat.com).

### OUR READING (ours, not theirs — what we accept and what we do not)

1. ★ **ACCEPTED, and it is the valuable part.** Their (1) **independently
   corroborates the root cause we reached forensically on 2026-05-21**, before we
   ever filed this ticket. Two standing project rules already encode it —
   `[[feedback_aou_success_marker_not_evidence_of_data]]` (`_SUCCESS` is NOT
   evidence of data) and `[[feedback_hail_checkpoint_contract_violation]]` (Hail
   writes `_SUCCESS` on driver-side task accounting, not contents validation).
   Those rules are hereby upgraded from **"our forensics"** to **"our forensics,
   confirmed by the platform team."** Recorded in the `aou-ld-pipeline` skill so
   the operational invariant can cite vendor confirmation.
2. ⚠ **UNACCEPTED — their two explanations are in tension.** If `checkpoint()`
   stamps `_SUCCESS` over empty contents **by design** — their own words — then
   the pause/resume + lost-logs story in their (3) is **superfluous** to explaining
   what we observed. Their (1) already fully accounts for it.
3. ⚠ **UNACCEPTED — the custom-Spark-config critique is soft.**
   `hl.init(spark_conf=...)` is **silently overridden on YARN**
   (`[[feedback_aou_dataproc_pyspark_submit_args]]`), which is precisely why the
   `PYSPARK_SUBMIT_ARGS` route existed. That was a documented workaround for real
   platform behavior, not gratuitous tuning. Now moot — the Hail producer is dead,
   superseded by the native-plink path.
4. **Their framing is NOT the accepted account of the catastrophe.** It is recorded
   here as the vendor's position, set beside ours, with the corroborated part called
   out as corroborated and the remainder as unaccepted.
5. **Their forward recommendation (4) is ALREADY IMPLEMENTED.** The staged ramp —
   Stage A region-1 → Stage B 4-region de-risk (including the deliberate worst case
   `m2_region_00071`) → measured cost gate → Stage C full 276 — is exactly
   "validate on smaller subsets before scaling to long-running, high-cost jobs."
   Independent corroboration of a design Carter asked for.

**Their repro-example offer: DECLINED-BY-LAPSE.** The offer targets the **killed
Hail producer**, superseded by the native-plink path. Building a reproducible
example for a code path we will never run again spends real time off the critical
path for no recoverable benefit (the refund is final either way). Recorded here so
the decline is a decision and not a silent omission. If the Hail producer is ever
revived, this offer is the first thing to re-open.

**Operational consequence — carried into the fire runbook.** With refunds denied,
there is **no credit backstop** behind GATE 1. Stage B's **measured** cost
extrapolation is what must carry the Stage-C go/no-go — an overrun is
unrecoverable, not reimbursable. Noted at item 6 of
`260812-ox1-READY-TO-FIRE.md`.

**Cross-refs:** `[[feedback_aou_success_marker_not_evidence_of_data]]`;
`[[feedback_hail_checkpoint_contract_violation]]`;
`[[feedback_aou_dataproc_pyspark_submit_args]]`;
`.claude/skills/aou-ld-pipeline/SKILL.md` (invariant 1, vendor-confirmed line);
`260812-ox1-READY-TO-FIRE.md` §6 (GATE 1).

---

## 2026-08-17 — DEC-2026-08-17-trsx5-gate-released: the trsx5 adjudication is RESOLVED and the fire gate is RELEASED on substance

**Decision (CARTER, 2026-08-17 22:32 EDT, verbatim):** "yes release the trsx5
gate and yes run the /gsd-quick that banks all of this. I'm ready to fire.
let's go"

The trsx5 fire gate — which has HELD the $385-1,084 irreversible AoU LD fire since
2026-08-13 — is **RELEASED on substance**. The adjudication of the posted trsx5
body is **RESOLVED**: the 9,695-byte body on OSF is a **byte-exact plain-text
rendering of the COMPLETE 9,907-byte lineage**. It is not a truncation, and it is
not a third body. The phrase "unexplained third body" is **RETIRED** — by the
person who coined it and by our own independent replication.

**The transform, and the byte accounting.** Six steps: remove `**` bold (58
pairs); remove single-asterisk italic pairs (2); remove all backticks (74); remove
the leading `- ` from each bullet (13 × 2 = 26 B); insert a blank line before each
de-bulleted item that follows non-blank content (paragraph re-flow, +8 B / +8
lines); no trailing newline. 120 of the 121 asterisks are markup — one literal
asterisk survives. Total removed 220 B, blank lines added 8 B, **net −212 B =
9,907 − 9,695, exactly**.

### Basis — three independent legs

1. **Seth's byte-exact reconstruction**, published **BEFORE** receiving our
   reading. The independence constraint held: Carter shipped him the 9,695-B
   download on 2026-08-15 and he formed and sent his characterization without
   seeing ours. He states the transform explicitly so it can be re-run, and he
   assigns every byte.
2. **Our firsthand replication**, from the **git object store** at `3684413`
   (source 9,907 B / `425d925a88ab474ec2396cbea25e665c` / sha256
   `40831cdebcc71de21cd536fa67f0e29873877864c78f455acfe4776708f46045`) — not from
   the worktree. Implemented **from his prose spec alone**, run **once**, **no
   iteration and no fitting toward the target digests**. First attempt matched:
   9,695 B / `c19be8b2ad7cd6a45fee1d668d8a9cf9` / sha256
   `1ba83e4e633cd11c7f0896969cd6a419dada7b442365a5a0a3ea7307a342aab4`, with every
   intermediate count equal to his accounting table. Transcript:
   `260817-vbu-replication-transcript.txt`; script:
   `260817-vbu-verify_seth_transform.py`.
3. **Carter's own authenticated OSF download at STEP 6b on 2026-08-16**, which
   measured `wc -c` 9,695 and md5 `c19be8b2ad7cd6a45fee1d668d8a9cf9` firsthand —
   *before* the reconstruction arrived. **Leg (3) is what makes this a closed
   chain rather than a claim about someone else's file:** banked 9,907 lineage
   (arrival-verified, object-store re-derived) → stated transform (implemented by
   us) → exactly the bytes Carter measured himself. No leg rests on the other
   side's report.

Why our 72-candidate formatting-strip sweep missed it, for the record: the sweep
varied asterisks, backticks, bullets and the trailing newline — all **subtractive**.
It never varied **internal blank-line insertion**, which is step 5 and worth +8
bytes. A subtractive-only sweep cannot land on a transform that both subtracts and
adds; our closest candidate (9,686 B) was short by exactly those 8 bytes plus one.

### Scope of the release

- The **fire is UNBLOCKED at the Step 3 GATE**. PRE-FIRE 1b is ALREADY SIGNED
  (`2f0b607`) and must not be re-signed. The staged ramp is unchanged: Stage A
  region-1 → Stage B 4-region → **measured** cost gate → Stage C 276. There is
  **no credit backstop** behind runbook GATE 1
  (`DEC-2026-08-16-aou-credit-request-denied`), so Stage B's measured
  extrapolation must carry the Stage-C go/no-go.
- **Obligation-(2) posting is FREED by the gate release but REMAINS DEFERRED** to
  **manuscript submission day** per `DEC-2026-08-12-e2-p1-closing-sentence`. The
  gate was one of two things holding it; the deferral deadline is the other, and
  **this decision does not change it**.

### Not taken — the re-post

Seth's earlier "re-post required" was correct **under the truncation hypothesis**
and he has **withdrawn** it. A re-post is a **legibility improvement, not a
correction**: every load-bearing commitment is present on the public record
(exclude, lockstep, manifest, 0.0005, "0.05 percent", the three BRANCH_AFR_OCC_*
tokens, gate `5fd58a5`, Date 2026-07-10, ORCID, rs182965575, tcujq,
psd_regularize_eigclip, the raw-panel NaN-raise contract, present-rate reporting),
and nothing on it is scientifically wrong or absent. **The re-post is NOT taken.**
If it is ever revisited it remains a NEW OSF VERSION, never a silent swap.

### What the gate proves about gates

Record this explicitly so the **next** gate is not argued down on cost: this gate
held a **$385-1,084 irreversible spend** against a pre-registration **nobody had
actually read** for four days, and the verification came back **clean**. A clean
verification is a gate **succeeding**, not a false alarm. The correct reading is
that the four days bought certainty about the public record at the exact moment
the spend became unrecoverable — the cheapest four days in the arc. "It came back
clean, so the gate was unnecessary" is the survivorship error this paragraph
exists to pre-empt.

### Ledger discipline

The resolution is **appended**, never substituted. `gates.trsx5_posted_body` now
carries **three** dated sub-entries — `⚠ BYTE-LEVEL-CONTESTED 2026-08-13`,
`⚠ CORRECTED 2026-08-14`, `✅ RESOLVED 2026-08-17` — in that order, with the first
two byte-intact. They were the honest state of knowledge at their dates and stay
visible. This is **enforced, not merely intended**: `260814-guk-verify.sh record`
check **R2** fails if `c19be8b2…`, `9,758`, `9,907` or `CORRECTED 2026-08-14` ever
leave that field.

### Consequence for the STEP 6b card

All three copies of the card now adjudicate **SIZE-FIRST against 9,695**, and
**9,758 or 9,907 observed at download time is ITSELF a STOP** — it would mean the
posted record changed since this adjudication. `c19be8b2ad7cd6a45fee1d668d8a9cf9`
is no longer "advisory, Seth-reported, unverified"; it is a **verified anchor**
measured on both sides. The old `{9,758, 9,907}` two-body card is **SUPERSEDED**,
and its enforcer (`260814-guk-verify.sh fire`) is superseded with it — the live
enforcer is `260817-vbu-verify.sh`, whose every check has been **seen red** through
its own shipped sub-modes before being trusted.

**Cross-refs:** `DEC-2026-08-12-e2-p1-closing-sentence`;
`DEC-2026-08-16-aou-credit-request-denied`;
`.planning/quick/260817-vbu-release-trsx5-gate-bank-resolved-adjudic/260817-vbu-SETH-COURIER-reconstruction-as-received.md`;
`…/260817-vbu-replication-transcript.txt`;
`…/260817-vbu-trsx5-posted-9695-reconstructed.txt`;
`…/260817-vbu-verify.sh`.

## 2026-08-19 — DEC-2026-08-19-occlusion-recalibration-adopted: the CALIBRATION branch is ADOPTED — the gate moves to occluded SITES with ROWS accounting, the ceiling is re-derived as 3x the measured site-basis median, and the correction goes to OSF as a new version

**Decision (CARTER, 2026-08-19 21:45 EDT, verbatim):** "adopt"

That one word is the formal branch adoption Seth's C1/C2/C3 convergence note was
explicitly awaiting ("Awaiting only Carter's formal branch adoption"). Every
adjudication branch had converged; nothing was open but the decision. It is taken
here so that a future session reads this entry instead of re-deriving the
adjudication from five banked chat transcripts.

### What was adopted — five commitments

1. **The CALIBRATION branch. The NORMALIZATION branch is WITHDRAWN by Seth (C1).**
   A plink `.bim` row is biallelic *by construction*, so a correctly-normalized
   split-multiallelic callset **necessarily** renders one k-allelic site as k
   same-position rows. Split-biallelic same-position rows are therefore the
   *obligatory* representation for this substrate, not a defect; `bcftools norm -m +`
   would merge them back into multiallelic records plink cannot represent — the wrong
   direction. Seth: "I withdraw the normalization branch."

2. **The anomaly GATE is re-defined on occluded SITES; the exclusion ACCOUNTING stays
   on ROWS; BOTH numbers are reported (C2).** Site-basis is representation-invariant —
   the same deletion over the same site counts 3 at multiplicity 3 and 18 at
   multiplicity 18, so a row-basis gate fires differently on identical biology
   depending on how the caller split multiallelics, which is not measuring the
   substrate. But rows are what leave the panel: the manifest records rows and the
   lockstep sumstats drop is row-keyed on (CHR,POS), so reporting exclusions in sites
   would understate what left the panel and break the manifest's audit purpose. Gate on
   sites, exclude and report rows, state both.

3. **The ceiling = 3x the measured SITE-BASIS median**, purpose-anchored per Seth's C3
   derivation, carrying an explicit **never-calibrate-to-pass** clause. The multiplier
   is anchored on a location statistic rather than on where the sample happened to
   stop, so extending the sample moves it only if the population's centre moves; it
   still fires on anything >= 3x typical. x8 and x10 also pass 21/21 and are REJECTED
   precisely because they would have been chosen for clearing the data — the original
   error inverted. That 3x-median happens to pass 21/21 must be a *consequence* of the
   derivation, never its justification.

4. **The site-basis re-measurement (PENDING PASTE #3) instantiates the numbers ONCE**,
   before Seth's brief-blind review of the draft. Derivation and purpose text are
   basis-agnostic and are drafted now; the numbers are substituted later, from one
   measurement pass. Never draft against row basis and then re-do it (C3 §5).

5. **The amendment states a CORRECTED EMPIRICAL CLAIM, not a threshold tweak**, and
   posts as a **NEW OSF version / new supplementary file — never a silent swap**. Seth's
   framing, adopted as the amendment's headline: *we did not discover that our policy
   was wrong; we discovered that our estimate of how often the policy applies was wrong
   by a factor of 38.* Only the second claim is true, and it is the one that goes on the
   record.

### The measured basis — every literal carries its basis label

- **STEP 7, first real-data contact (region 1, row basis).** **231** occluded rows
  against the settled 5-member oracle; `oracle_subset_of_observed: True` with
  `oracle_missing_from_observed: []` — the oracle sits at **exact** indices inside the
  observed set, so index-origin validation (STEP 7's actual purpose) **PASSED**. The
  window inventory is **7,951** multi-base-REF rows against the oracle's asserted 7. The
  clause-(d) ceiling of **51.2** rows was exceeded **4.5x**.
- **Pre-committed systematic-by-span 21-region sample, ROW basis:** min **0.1323%**,
  median **0.1888%**, max **0.3527%**, robust sigma (1.4826*MAD) **0.0393%**;
  **21/21 defer** at the pre-registered 0.0005; flat across small / medium / large with
  no size trend. **Harness cross-check:** m2_region_00001 had to reproduce **231**
  exactly or all 21 results were to be discarded — it did, so all 21 are trusted.
  Detector = the frozen `occlusion_span_filter` via its own `load_bim_rows`, the
  identical code path as the failed gated test.
- **Same-position composition, measured LARGE everywhere.** Duplicate-position rows are
  **~7-11%** of `n_rows` in all 21 sampled regions, per-site multiplicities up to **21**;
  region-1 mean multiplicity **3.16** (8,358 dup rows at 2,645 dup sites). "Same-position
  = 0" was a fixture-scope claim promoted to window scope and is window-FALSE
  everywhere sampled — a representation convention, not a defect.
- **§4, region 1:** **span-dominant 37/39** single-occluder runs (2 chain, 37 span).
  Seth's chain prediction is REFUTED; his own §5 result explains why — a same-position
  stack has zero bp extent, so local density is effectively unbounded exactly where
  occlusion happens, and one deletion span over a stack yields a long consecutive-index
  run with a single occluder.

### The §8 provenance, as Seth stated it

0.0005 was **Seth's** figure, derived in July as "~10x headroom over the observed 6 NaN
pairs at n_var 102,421" — i.e. **calibrated against observed NaN count**, on **one
region** (n=1), for a policy that then got **re-purposed to geometric exclusions without
re-derivation**. The premise (~6 per 100,000 = 0.0059%) is low by **~38x** against the
measured 231 per 102,421 = 0.2255% (row basis). Seth calls the re-purposing "the deepest
error." This goes into the amendment **VERBATIM**, not paraphrased — the confession is
the amendment's ethical core and softening it in transit is exactly the failure the
`quote` guard section exists to prevent.

### The false sentence in the POSTED record

`.planning/amendments/osf-amendment-afr-occlusion-exclude-UPDATE-2026-07-10.md:45` —
*"Region 1 alone contains 7 distinct overlapping deletions (60/29/7/31/31/17/29 bp)"* —
is the inventory of the deletions implicated in the **six NaN pairs**, written as if it
were the **window** inventory. The measured window inventory is **7,951** multi-base-REF
rows in 102,421 records (7.76%), the ordinary WGS figure. The asserted 7-in-102,421 is
0.0068% — ~1,140x below the measured value and three orders of magnitude below any
published WGS callset. **The correction is REQUIRED regardless of which branch was
adopted.** Note that the *same bullet's* other claim — *"Zero pairs are same-position
multiallelic records"* — was correctly scoped to the six NaN pairs and **SURVIVES**;
what does not survive is any window-scale reading of it.

### What is NOT changed, and why each stays untouched

- **Clause (a), the occlusion CRITERION** (`[POS, POS+len(REF)-1]` covers a neighbour's
  POS) — untouched. `:77` fences *changing the criterion to obtain a result*;
  recalibrating the GATE (clause d) is a different object and is not fenced. Keeping that
  distinction crisp is what keeps the action defensible.
- **Clause (b), exclude-in-lockstep** across panel and harmonized sumstats; panel-only
  exclusion and NaN->0 both still prohibited.
- **Clause (c), the mandatory per-variant provenance manifest** — a lockstep exclusion
  without a manifest entry stays prohibited.
- **The defer-not-exclude protocol** — it fired on first real-data contact and stopped the
  fire before a banked byte. That is the machinery working and it must not be touched.
- **Clause (e), genome-wide present-rate reporting.**
- **The three outcome tokens** `BRANCH_AFR_OCC_NONE` / `BRANCH_AFR_OCC_EXCLUDED` /
  `BRANCH_AFR_OCC_DEFERRED`.
- **PSD regularization and lambda** (eigclip lambda_floor=1e-6 primary; ridge lambda in
  {0.001, 0.01, 0.1} robustness), the fully-NaN-row drop rule, and the **raw-panel
  NaN-raise contract**.

### The honest limitation, recorded rather than buried

n=21 of 276. The sample was pre-committed and systematic-by-span and the distribution is
flat across size classes, but **the upper tail is unmeasured**. A full 276-region sweep is
~39 h of VM time (8.6 min/region measured) and is **deliberately not spent** ahead of the
amendment; every region computes its own count during the actual fire, so the full
distribution folds in at closeout and is reported there. The ceiling's margin over the
observed maximum is the instrument that respects the unmeasured tail.

### The §6 caveat is recorded SEPARATELY

Seth's new §6 — same-position rows are alternate ALTs at one site, so their dosages are
structurally anti-correlated and the panel carries a substantial population of
near-deterministic off-diagonals, which is a fine-mapping (near-collinearity) consideration
rather than an occlusion problem — is recorded in its own note file at Seth's own
preference: "If you think it belongs in a separate note rather than this amendment, I
agree — I would rather it be recorded somewhere than folded in awkwardly."

### Gate posture set by this decision

The shipped constant `_OCCLUSION_ANOMALY_FRACTION` = 0.0005 is **row basis** and its
calibration premise is **dead**. It is **NOT** to be edited in code until the recalibrated
amendment is **POSTED** — silent modification is excluded by `:81`, by `:98`, and by the
shipped source's own comment at `run_native_ld_panel.py:129-130`. Stage A stays
unreachable. The amendment draft is UNINSTANTIATED until PENDING PASTE #3 lands, and that
is enforced by a named check, not by intention:
`bash .planning/quick/260819-u8d-record-occlusion-recalibration-adoption-/260819-u8d-placeholder-guard.sh all <amendment>`.

**Cross-refs:** `.planning/debug/260819-SETH-C1C2C3-convergence-as-received.md`;
`.planning/debug/260819-SETH-VERDICT-adjudication-confirmed-as-received.md`;
`.planning/debug/260819-occ-measure-sweep-results-as-received.md`;
`.planning/debug/260819-supplement-results-as-received.md`;
`.planning/debug/260819-PENDING-PASTE-3-site-basis-sweep.md`;
`.planning/debug/fire-morning-occlusion-oracle-vs-geometry.md`;
`DEC-2026-08-17-trsx5-gate-released` (the "NEW OSF VERSION, never a silent swap"
commitment this decision inherits);
`.planning/amendments/osf-amendment-occlusion-gate-recalibration-2026-08-XX.md`;
`.planning/amendments/note-same-position-collinearity-2026-08-19.md`.

## 2026-08-22 — DEC-2026-08-22-occlusion-recalibration-posted: the recalibration amendment is POSTED (mk7ze, 2026-08-22T02:58:55Z) — the m3-07 OSF gate for clause (d) is CLEARED; the code-constant change is AUTHORISED, and ONLY as the TWO-condition gate

**Decision (CARTER, 2026-08-21 22:51–23:07 EDT):** Carter uploaded the extracted amendment
body to the OSF project as a NEW file — not as a new version of anything — and captured the
four record items an agent is forbidden to go and fetch. No agent contacted OSF at any point,
before, during or after; the captures below are the sole OSF-side source of truth for this
entry and for the deviation record it accompanies.

### The four captures, quoted exactly

- **GUID `mk7ze`**, `https://osf.io/mk7ze`, on parent record `az52u`. It sits on the
  project's OSF Storage ROOT as its own file (breadcrumb Az52u / Files / Mk7ze) — a SIBLING
  of `trsx5`, not a child of it. Stored filename, exact lowercase:
  `osf-amendment-occlusion-gate-recalibration-2026-08-22.md`.
- **Authoritative UTC stamp `2026-08-22T02:58:55Z`**, from the Recent Activity log entry
  "Carter Clinton added file osf-amendment-occlusion-gate-recalibration-2026-08-22.md to OSF
  Storage" (rendered "Aug 21, 2026 10:58 PM" ET). The file page's "Date created" read
  `2026-08-22T02:58:53Z` — the object's own creation, 2 s earlier. The prepared template had
  predicted the PARENT RECORD's 2026-04-10 date there; **that expectation was NOT borne out**
  and the observed value is recorded rather than smoothed over.
- **OSF-stored md5 `13a49f543cabcc27ce9f1e589783c060`**, 22,945 bytes, version 1 — equal to
  the repo's paste block.
- **`trsx5` still shows exactly 1 revision** ("1. Jul 10, 2026 09:32 AM" ET; the API confirms
  one version created `2026-07-10T13:32:21Z`). The append-only commitment holds.

### Two caveats carried forward, not compressed away

- **The posted body is the reviewed body up to ONE line.** Seth's final pass cleared
  22,945 B / `422f1f28d6a3b76c7657fadec05a0237`; the body actually posted is 22,945 B /
  `13a49f543cabcc27ce9f1e589783c060`. `diff` between them reports exactly `4c4` — the
  `**Date:**` line and nothing else, moved 2026-08-21 → 2026-08-22 by the instantiation
  engine's Class-P pass (commit `c61d179`) when the UTC day rolled before Carter uploaded.
  No scientific statement, number or commitment differs.
- **The integrity hash is OSF's, but it is API-reported and not a re-download.** A scripted
  byte-for-byte re-download from inside the OSF page was REFUSED by OSF's file server (private
  project; cross-origin authenticated fetch rejected), so the md5 above was read from the
  file's API record after upload rather than recomputed from a downloaded byte stream. A local
  md5 of a manually re-downloaded copy was NOT performed. That check is an OPTIONAL,
  NON-BLOCKING follow-up — "it matches" here means OSF's own computation over the stored
  object equals the repo paste block, which is strong, but it is not a re-download and must
  not be written up as one.

### Alternatives considered and REJECTED

- **Not posting, and changing the constant anyway.** Rejected. The false 0.0005 premise would
  remain the LIVE pre-registration while the code silently ran a different gate — exactly the
  post-hoc-calibration failure the pre-registration exists to prevent, and precisely the
  silent modification excluded by `:81` and `:98`.
- **Uploading as a new VERSION of `trsx5`.** Rejected. That is a silent swap: it alters the
  record being corrected and destroys the append-only property that cleared the July posting.
  `trsx5` must — and does — still show exactly 1 revision; the correction lives at a second,
  distinct GUID.
- **Hand-editing the posting date when the UTC day rolled.** Rejected. `POSTING_DATE` appears
  three times in lockstep and the engine's anchors are computed over them, so a hand edit
  breaks the lockstep and de-anchors the document. The engine's Class-P pass moved all three
  at once (`c61d179`), leaving a `4c4` one-line diff that can be stated exactly.

### Why

The posted body is the reviewed body up to one date line; the correction of the false trsx5
sentence and the recalibration of clause (d) are on the public record BEFORE the corrected
gate ever executes rather than after; and precedence is MEASURED, not asserted — HEAD
`c61d179` was committed `2026-08-22T02:48:03Z`, ten minutes before the OSF stamp, with
`src/python/run_native_ld_panel.py:133` still reading `_OCCLUSION_ANOMALY_FRACTION = 0.0005`,
`git diff --stat 2689cae HEAD -- src/ tests/ config/` empty, and no recalibrated-gate output
anywhere.

### Consequences — the operative part

The m3-07 clause-(d) OSF gate is **CLEARED**. The remediation batch is **AUTHORISED**, with
its scope fixed here so a later session cannot widen it:

- **The producer gate becomes a TWO-condition rule.** DEFER if the occluded-**site** fraction
  is **> 0.5056%** **OR** the occluded-site **row/site inflation ratio is > 3.42x**. BOTH
  conditions ship. **The ceiling alone is NOT authorised** — a site-basis metric is
  multiplicity-invariant and therefore multiplicity-BLIND, and the multiplicity-blind
  single-metric gate is exactly what this revision replaced.
- **Exclusion accounting stays ROW-keyed**, and **both** numbers are emitted — occluded
  sites, occluded rows, and the inflation ratio. Either condition routes to the same
  `BRANCH_AFR_OCC_DEFERRED` token; there is **no fourth branch**.
- **Order of work**, as a `/gsd-quick --validate` TDD task with RED tests first: producer gate
  (`_OCCLUSION_ANOMALY_FRACTION` at `run_native_ld_panel.py:133` and its comparison ~line 853,
  constants in ONE pinned place) → test oracle in `tests/m3/test_occlusion_span_filter.py`
  (settled-5 as a SUBSET at exact indices; the measured 231 / 7,951 pins labelled
  MEASURED-NOT-DERIVED) → `src/python/fire_verifier.py` `expected_records` → runbook EXPECT
  retirement outside the pinned 6b ranges → suite re-baseline from 992/32/0, reconciled
  component-exact.
- **Stage A stays HELD** until the remediation lands and STEP 7 passes in-perimeter.
  **AN AGENT NEVER FIRES.**
- **The posted body is now PUBLIC and FROZEN.** The paste block between the two PASTE markers
  (22,945 B / `13a49f543cabcc27ce9f1e589783c060`) must never change again, for any reason,
  including a typo. If an error is found inside it, the remedy is a further OSF record, never
  a repo edit.

**Cross-refs:** the deviation entry `## 2026-08-22 — AFR native-panel occlusion anomaly-gate
RECALIBRATION …` in `.planning/osf_deviations.md`; git tag
`AFR-OCCLUSION-GATE-RECALIBRATION-OSF-POSTED-2026-08-22` on the record commit (July sibling
`AFR-OCCLUSION-EXCLUDE-OSF-UPDATE-POSTED-2026-07-10`);
`DEC-2026-08-19-occlusion-recalibration-adopted` (the branch adoption this posting discharges);
the seven supporting records `.planning/debug/260819-SETH-VERDICT-adjudication-confirmed-as-received.md`,
`.planning/debug/260819-SETH-C1C2C3-convergence-as-received.md`,
`.planning/debug/260819-occ-measure-sweep-results-as-received.md`,
`.planning/debug/260819-supplement-results-as-received.md`,
`.planning/debug/260820-site-basis-sweep-results-as-received.md`,
`.planning/debug/260820-SETH-ATTACK-instantiated-amendment-as-received.md`,
`.planning/debug/260821-SETH-FINAL-PASS-no-blocking-objection-as-received.md`;
Carter's posting procedure `.planning/debug/260821-POSTING-CARD-for-carter.md`;
`.planning/amendments/osf-amendment-occlusion-gate-recalibration-2026-08-20.md`.

## 2026-09-16 — DEC-2026-09-16-condition-ld-matrix-freeze-code-only: condition_ld_matrix.py's freeze is CODE-only; its whole-file numstat pin is retired so an additive WITHDRAWN-by-trsx5 docstring notice is free

**Decision (CARTER, 2026-09-16 ~17:45 EDT, AskUserQuestion):** Carter chose the option
labelled **"Both files + rescope pin (Recommended)"**. Its description, verbatim:
*"Additive WITHDRAWN-by-trsx5 notice in the docstrings of BOTH modules (history kept, code
strings :153/:200 untouched so the code pin stays green). Records a decision that
condition_ld_matrix.py's freeze is CODE-only: replace its whole-file numstat assertion at
:194-199 with the existing code pin, proven able to fail. Named enforcer test for the
notices. Matches the scope-a-guard-to-the-property rule."* (The line numbers inside that
quote are those of the files at `0231cbf`. They are quoted, not re-cited: the notices move
every later line.)

**Landed by `quick-260916-oyq`** in three commits: this entry plus the rescoped assertion;
the named enforcer, committed RED; the additive notices, which turn it GREEN.

### The premise, corrected (MEASURED at `0231cbf`)

1. **The recorded defect list was incomplete.** The recorded list was
   `condition_ld_matrix.py:4,153` and `write_conditioned_ld_npz.py:4,17,85`, all described as
   docstring text. Every `pre-registered` / `pre-registration` occurrence, classified by `ast`
   docstring spans plus `tokenize` (case-insensitive), at `0231cbf`:
   - `src/python/condition_ld_matrix.py`: **DOCSTRING** lines 1, 3, 26, 123, 130;
     **CODE-STRING** (f-strings inside `raise ValueError`) lines 153, 200; COMMENT none.
     (Line 4 holds no occurrence: that sentence starts on line 3.)
   - `src/python/write_conditioned_ld_npz.py`: **DOCSTRING** lines 4, 17, 18; **COMMENT**
     line 85; CODE-STRING none.
2. **"`condition_ld_matrix.py` is CODE-pinned, so docstring edits are free" was WRONG.**
   `tests/m3/test_source_freeze_pins.py::test_the_handoff_frozen_claim_is_recorded_as_partly_false`
   also required `git diff --numstat bf16289 HEAD -- <rel>` to be EMPTY for all three
   `PY_FROZEN_RELS`. That compares a COMMIT to a COMMIT: a working-tree-only edit leaves it
   GREEN, and only a COMMITTED edit turns it RED. So the premise was measured in a
   `git clone --shared` scratch clone, never by editing the shared tree. **Proof A** (a
   committed one-line docstring probe on `condition_ld_matrix.py`, OLD assertion):
   `AssertionError: src/python/condition_ld_matrix.py is NO LONGER 0-diff vs bf16289 ('1\t1\tsrc/python/condition_ld_matrix.py'); it left the measured basis for AUTH-SR4-EXTEND`
   (1 failed), while the 3 module + 22 symbol CODE pins stayed GREEN (25 passed). At
   `0231cbf`, `git diff --numstat bf16289 HEAD` was empty for `condition_ld_matrix.py`,
   `write_conditioned_ld_npz.py`, `plink_ld_to_npz.py` and `occlusion_span_filter.py`.
3. **The raise messages are CODE, not docstrings.** `condition_ld_matrix.py` has 4 `raise`
   sites. Exactly 2 messages say "pre-registered" (the unsupported-policy raise and the
   over-ceiling raise), and exactly 1 of those 2 names `BRANCH_AFR_COND_DEFERRED`;
   `write_conditioned_ld_npz.py` has 2 `raise` sites and neither says it. They are code
   string constants, and editing one trips the code pins (Proof B2 below).
4. **"pre-registered" was TRUE when written.** The policy was posted as OSF file `tcujq` on
   `az52u` at 2026-07-04T04:14:46Z and withdrawn by the amendment-update OSF file `trsx5`,
   posted 2026-07-10T13:32:22Z. The posted trsx5 body, line 19 (counted with
   `str.splitlines()`; the file has no trailing newline), reads: *"The off-diagonal NaN→0
   conditioning of isolated pairwise-undefined entries (prior amendment tcujq item (a)
   isolated-off-diagonal-pair branch and item (b) the per-region zeroing ceiling), together
   with its BRANCH_AFR_COND_CLEAN / BRANCH_AFR_COND_APPLIED / BRANCH_AFR_COND_DEFERRED outcome
   branches, is withdrawn."* Deleting the historical wording would falsify the record, so the
   correction is **additive, never a deletion**. trsx5 also **RETAINS** PSD regularization
   (posted line 35), the fully-NaN-row → drop rule (line 37; this module's fully-NaN-row
   raise directs that drop) and the raw-panel NaN-raise contract (line 39). The notice is
   therefore scoped to what trsx5 actually withdrew — the isolated-pair zeroing, the zeroing
   ceiling and `BRANCH_AFR_COND_*` — not to "the module" wholesale.

### What changes

- **The rescoped assertion.** In `test_the_handoff_frozen_claim_is_recorded_as_partly_false`,
  `condition_ld_matrix.py` is now held to `assert_code_frozen(rel, PY_CODE_REF, LANG_PY)`,
  REUSED from `tests/m3/source_freeze.py` (no new stripper, no control seam), inside
  `for rel in code_only:`. A subset assertion keeps `code_only` inside `PY_FROZEN_RELS`, and
  an exact assertion pins the remaining byte-pinned list. It was proven able to fail BEFORE
  commit, each probe COMMITTED in a fresh scratch clone with the rescoped test copied in:
  - **B1** docstring-only probe on `condition_ld_matrix.py`: rescoped form GREEN (1 passed)
    with the 25 code pins GREEN; the OLD form, in the same clone, RED ("NO LONGER 0-diff").
  - **B2** raise-string probe (`is pre-registered` → `is pre-registeredX`): RED, "the CODE of
    src/python/condition_ld_matrix.py (whole file) has MOVED off its pin bf16289", with the
    first difference naming `pre-registeredX`. The symbol pins went 1 failed (the
    `condition_ld_matrix` symbol) / 2 passed. Code strings are CODE.
  - **B3** `ceiling_frac` default `0.0005` → `0.0006`: RED (MOVED off its pin).
  - **B4 / B5** docstring-only probes on `plink_ld_to_npz.py` / `occlusion_span_filter.py`:
    RED ("NO LONGER 0-diff"). Their numstat pin is retained.
- **Semantics note.** The rescoped check (`assert_code_frozen`) reads the **WORKING TREE** for
  its actual side, whereas the retired numstat compared two **COMMITS** (`bf16289`..HEAD).
  Consequences: an uncommitted CODE edit to `condition_ld_matrix.py` now turns it RED
  immediately (stronger, for code), while a committed docstring or comment edit no longer
  does (the intended freedom).
- **The additive notices.** A WITHDRAWN POLICY NOTICE block at the top of the module
  docstrings of `src/python/condition_ld_matrix.py` and `src/python/write_conditioned_ld_npz.py`,
  a short notice in the `condition_ld_matrix()` function docstring, and one new comment line
  at the conditioning call in `write_conditioned_ld_npz.py` (quick-260916-oyq, Task 3). No
  existing line is modified or removed.
- **The named enforcer** `tests/m3/test_tcujq_withdrawal_notices.py` (quick-260916-oyq,
  Task 2): `ast` docstring checks (never a grep), the posted-trsx5 byte anchor, a
  pipeline-caller scan with positive controls, and committed negative controls.

### What does NOT change

- `PY_CODE_REF` stays `bf16289` (no re-pin). `PY_FROZEN_RELS` and the 22 derived symbols are
  unchanged.
- `test_python_module_code_is_frozen` and `test_python_symbol_code_is_frozen` are unchanged.
- Every line of code, code string, import, constant, signature and behaviour of both modules
  is unchanged, **both "pre-registered" raise messages included**.
- **`src/python/plink_ld_to_npz.py` and `src/python/occlusion_span_filter.py` KEEP their
  whole-file numstat pin.** They are named here explicitly as unchanged: a recorded
  non-change, not an oversight.
- OSF records, `.planning/amendments/` and `.planning/osf_deviations.md` are untouched.
- `DEC-2026-08-06-sr4-freeze-scope` is NOT edited (append-only). This entry is the correction
  of record for that entry's sentence that docstrings are "deliberately **outside** every
  freeze gate", as it applied to the three `PY_FROZEN_RELS`: while the numstat assertion
  existed that sentence was false for all three, and it stays false for
  `plink_ld_to_npz.py` and `occlusion_span_filter.py`.

### Observation for Carter (NOT decided here)

The same proxy-vs-property question applies to `plink_ld_to_npz.py` and
`occlusion_span_filter.py`: a committed docstring edit to either is still RED (Proofs B4/B5).
The module docstring of `tests/m3/test_source_freeze_pins.py` now carries a caveat saying so,
where it previously said "Every pin here is a CODE pin". At `0231cbf`,
`.planning/HANDOFF.json:261` still carries the wrong "docstring edits are FREE" premise, and
`.planning/STATE.md:82` carries it too (it was `:61` when this task was planned at `11f61e8`;
the correction is already noted beneath it). Both are orchestrator-owned and were not edited
here.

**Cross-refs:** `DEC-2026-08-06-sr4-freeze-scope`; `.planning/osf_deviations.md` entries
`## 2026-07-04 — AFR native-panel LD NaN→0 + PSD conditioning amendment (999.1 OSF gate)` and
`## 2026-07-10 — AFR native-panel occlusion exclude-in-lockstep amendment-update (WITHDRAWS the 2026-07-04 NaN→0 policy; m3-07 OSF gate)`;
the posted body
`.planning/quick/260817-vbu-release-trsx5-gate-bank-resolved-adjudic/260817-vbu-trsx5-posted-9695-reconstructed.txt`
(9,695 B / `c19be8b2ad7cd6a45fee1d668d8a9cf9`);
`.planning/amendments/osf-amendment-afr-native-ld-nan-psd-2026-07-03.md` (the tcujq
project-side copy); `quick-260916-oyq`; `[[feedback_scope_a_guard_to_the_property_not_a_proxy]]`
("scope a guard to the property, not a proxy") and
`[[feedback_a_claimed_invariant_needs_a_named_enforcer]]` ("a claimed invariant needs a named
enforcer").

## 2026-09-16 — DEC-2026-09-16-ram1-launcher-measurement: RAM-1's recorded Popen+os.wait4 fix is falsified by measurement; `_run_plink` measures plink's own peak RSS in an isolated launcher

**Decision (CARTER, 2026-09-16, AskUserQuestion):** Carter chose the option labelled verbatim
**"Small launcher process (Recommended)"** (`260916-ocb-PLAN.md:14`, `:97`; echoed at
`260916-ocb-SUMMARY.md:8`, `:70`).

**The falsified premise, with its measurements.**
`.planning/debug/260824-STAGE-B-HALT-region57-boundary-adjacent-pairwise-NaN.md:124` prescribed
"`subprocess.Popen` + `os.wait4(pid, 0)`, whose `rusage` is that child's own". **That is false in
this environment**: at `exec`, Linux folds the SPAWNER's memory into the child's `ru_maxrss`.
Measured on NCSU login03 2026-09-16 and banked at `260916-ocb-PLAN.md:112`-`:113`, `:115`:

- CPython **3.11** (`subprocess._USE_VFORK=True`) / `os.posix_spawn` — floor = the spawner's
  LIFETIME high-water: parent VmHWM **523,060 KiB** (VmRSS 11,400 KiB), and a trivial child then
  read **523,060 KiB**.
- CPython **3.9** (fork) — floor = the spawner's CURRENT resident size: with the parent holding
  400 MiB, `/usr/bin/true` read **413,992 KiB**.
- The unmodified `_run_plink`'s FIRST tiny child read **106.8 MiB** (VmHWM 109,504 KiB) — the
  importer's own numpy/pandas footprint, so even a first child is not a clean reading.

**Why it matters in production:** right before every spawn the driver runs `_window_bim_n_var`,
which does `read_text().splitlines()` over the whole cohort `.bim` (**20,767,864 lines**), and it
converts `.ld.bin` in-process afterwards — so a direct `Popen` + `os.wait4` would report the
DRIVER's high-water and the `peak_ram_gib` column would flat-line again.

**Negative control (observed, not assumed):** NC01 implemented the recorded fix exactly and was
observed **RED** — A2 **362.59** MiB / A3 **362.92** MiB (`260916-ocb-SUMMARY.md:44`).
**The naive-probe trap, recorded so it is not repeated:** a `MAP_SHARED` probe does NOT show the
3.9 effect, because fork does not copy shared page tables — so a naive probe "refutes" a premise
that is true (`.planning/STATE.md:65`).

**What changes.** `_run_plink` starts an isolated `-I -S` Python launcher, which forks plink from
its own small image, `os.wait4`s it, and returns plink's `ru_maxrss` over a pipe. Measured launcher
bias **11,264 KiB (3.11) / 4,352 KiB (3.9)**, independent of driver memory
(`260916-ocb-PLAN.md:121`, `:203`). The `subprocess.run(check=True)` contract, fd and
signal-disposition parity, and SIGTERM / `timeout` behaviour are preserved and pinned (36/36
contract checks per interpreter). Landed by `quick-260916-ocb`: `f8ff9cd`
(RED — `tests/m3/test_run_plink_peak_rss.py`, 21 functions / 25 items, **9 RED on the unmodified
driver**, observed `collected=25 failed=9 passed=16`) and `9a3eb97` (fix); close-out `0231cbf`;
**verified 9/9 by an independent verifier**.

**What does NOT change.**
- **No pre-registered behaviour moved.** Docstring-stripped top-level AST diff of
  `src/python/run_native_ld_panel.py`, `c93e97b` vs HEAD `621701c` (re-derived 2026-09-16 with
  `ast.parse` + docstring stripping + per-node `ast.dump(include_attributes=False)`): exactly **one
  CHANGED node (`_run_plink`)** and **one ADDED node (`_PLINK_PEAK_RSS_LAUNCHER`)**; top-level node
  count 59 → 60; the `if __name__ == "__main__"` block's dump is byte-identical and differs only in
  its positional key.
- **No deviation-log entry is required.** No posted or pre-registered body registers a peak-RAM
  measurement or its column: 0 case-insensitive hits for
  `peak.?ram|peak.?rss|ru_maxrss|maxrss|\bRAM\b|resident set` in the posted trsx5 body
  (`260817-vbu-trsx5-posted-9695-reconstructed.txt`), the mk7ze amendment
  (`osf-amendment-occlusion-gate-recalibration-2026-08-20.md`), the tcujq amendment
  (`osf-amendment-afr-occlusion-exclude-UPDATE-2026-07-10.md`) and the trsx5 project copy
  (`osf-amendment-afr-native-ld-nan-psd-2026-07-03.md`) — all re-measured 2026-09-16. ⚠ The one
  nuance, stated narrowly and honestly: `.planning/amendments/AOU-LD-PIPELINE.md` DOES say "RAM" at
  `:471`, `:488` and `:492` — "~1.6 TB worker RAM", "`n1-highmem-16` … RAM-bound", "fit in one
  cluster's worth of RAM". That is **cluster-sizing prose in an internal protocol, not a
  measurement contract and not a posted OSF text**. `.planning/osf_deviations.md` is therefore
  **NOT amended by this decision**.
- `fire_verifier.check_peak_ram` (`src/python/fire_verifier.py:733`) is an **UNCHANGED consumer**;
  it now receives plink-only values.

**Consequences recorded, not decided (for Carter).**
- `src/python/condition_ld_matrix.py:159`-`:160` says trsx5 "retains the fully-NaN-row drop rule
  that this raise directs", but **in PRODUCTION that retained rule is carried out by `--mac 1` plus
  the raw-panel NaN-raise, NOT by this module**. It is a code-adjacent docstring in a frozen file
  (blast-radius finding B10, report-only), so it was not edited here.
- **COST-1 must use post-fix `peak_ram_gib` only.** No pre-fix value — region 17's 2.9689,
  region 1's 30.6591, `00040__sub14` / `00057`'s 26.5745 — is a proven plink-only measurement.
- **Record `python3 -V` on the AoU VM before Stage C**: the launcher binds
  `os.waitstatus_to_exitcode` (3.9+).
- `pgrep -f` / `pkill -f plink1.9` now also match the launcher (its argv contains plink's argv);
  `pgrep -x plink1.9` matches only plink.

**Cross-refs:** `.planning/debug/260824-STAGE-B-HALT-region57-boundary-adjacent-pairwise-NaN.md`
(its `⚠ SUPERSEDED 2026-09-16` section); `quick-260916-ocb` PLAN / SUMMARY / VERIFICATION;
`DEC-2026-09-16-condition-ld-matrix-freeze-code-only` (its sibling from the same day);
`.planning/debug/260916-BLAST-RADIUS-c93e97b-to-621701c.md`;
`[[feedback_error_message_named_cause_is_not_the_measurement]]`;
`[[feedback_green_assertion_needs_a_negative_control]]`.

**Provenance.** Appended at EOF by `quick-260916-vqp` on 2026-09-16 after the blast-radius review
(finding B10, "RAM-1 has no `DEC-*` entry"). INSERTION ONLY: no pre-existing line of this file is
edited. Nothing fired; no OSF, Seth, cloud or network contact; `$0`.

**⚠ CORRECTED 2026-09-17 (append-only, by the orchestrator at quick-260916-vqp close-out).** This
entry's citation `.planning/STATE.md:65` for the MAP_SHARED trap was correct at commit `5a2b437`
and moved to **`.planning/STATE.md:66`** when this same quick task's next commit (`3f418df`)
inserted one line above it. The quoted sentence is unchanged: "A `MAP_SHARED` probe does NOT show
the 3.9 effect: fork doesn't copy shared page tables, so a naive probe 'refutes' a true premise."
Found by the task's own independent verifier — a task whose subject was stale citations moved two
of its own. Prefer quotes to line numbers.

## 2026-09-18 — DEC-2026-09-18-stage-c-nan-posture-adopted: the Stage C raw-panel NaN raise is ADOPTED as Option A's behaviour (T1 executing), with Option C's stop reserved for an UNCLASSIFIED raise; B, F-as-drafted and E are REJECTED, D only after posting; NO OSF amendment

**Decision (CARTER, 2026-09-18):** Carter decided the Stage C posture for a raw-panel NaN
raise after reading the project's external reviewer's **brief-blind Stage C adjudication**
of **2026-09-18**. That adjudication was written against the options draft v2 (read by him
at `57a3105`) and the code at `74f962d`, and is banked as received — **not byte-verified**
against his original; it was pasted into the session by Carter at ~18:46 EDT and chat
rendering may have altered blank lines — at
`.planning/quick/260918-qz0-bank-the-stage-c-adjudication-and-record/260918-qz0-SETH-STAGEC-ADJUDICATION-as-received.md`
(scratch source md5 `5e35a093a1920ad0f453ae64b353f2e4`, 23,225 B, 141 lines).
**This entry records the decision and the reasons. It changes NO code:** the two authorized
pre-fire code changes are `quick-260918-qz5`, planned separately.

### ADOPTED — the treatment

**Option A's behaviour: the raise stands, the region banks nothing, the loop continues** —
**because that is the pre-registered T1 contract executing**, not a disposition chosen at
fire time. The reviewer's framing correction is adopted with it: *"T1 is the disposition, at
the only level the posted text speaks to: a NaN-bearing panel is not banked and is not
coerced. What is unregistered is narrower — the label the region carries in the record and
the closeout accounting."*

**WITH Option C's stop reserved for an UNCLASSIFIED raise** — a raise whose mechanism is
**not** the known boundary-adjacent pairwise-undefined class (the `m2_region_00057` shape: a
confined symmetric pair, `nan_count` 1 per row, diagonal 1.0). Continue on a known-class
raise; **STOP on an unclassified one**, because it may be a different defect and the
remaining regions must not bank behind it. The operable form of this rule is written into
the fire runbook (`.planning/quick/260812-ox1-m3-04c-task-3-fire-prep-pre-fire-1-per-r/260812-ox1-AGENT-PROMPT.md`,
the `STAGE-C RAISE POSTURE` block), together with the resume rule: **re-diagnosis classifies
a raise; it never changes the region's inputs or the criterion**, and **a stop that is not
resumed truncates the present-rate denominator and is a closeout disclosure**.

⚠ **One clause of that runbook block is OURS and corrects the adjudication.** Its **Q3**
(*"Does the posted text speak to an operator stop?"*) says
*"Resume recomputes only `error:` regions (C5)"*, which NARROWS the claim the byte-frozen
draft states correctly at C5. **MEASURED at `74f962d`:** the skip guard is
`_existing_region_npz_gs(region_id, gs_out_dir)` **in gs mode** (the local branch of the same
range calls `alp._existing_region_npz`), keyed on `{region_id}.npz` and its
`_MIN_REGION_NPZ_BYTES` floor (`:945-958`) so a truncated-but-present `.npz` recomputes too,
and it is the **only** skip condition; the
occlusion-anomaly deferral returns early having shipped **only its gate sidecar** (`:1100-1110`:
*"no .npz, no .afreq, no excludelist, no occlusion manifest"*), and the infeasible-square
deferral (`:1009-1015`) ships nothing at all. So **`error:`, `verify_failed` and BOTH
`deferred_*` classes recompute on resume** — not only `error:` ones. The runbook carries the
corrected sentence; a narrowed one in a pre-fire instruction would have been a false mechanism
sentence in the one document an operator follows mid-fire.

### REJECTED — with the reviewer's reasons, not ours

- **B (route a raise to `BRANCH_AFR_OCC_DEFERRED`) — REJECTED, and disqualified on one
  reason alone.** B converts the contract raise into a **verifier PASS** whose stated
  rationale reads **"THE GATES WORKING"**, so **the first time the raise fires in production
  the check-in is green and no human is told**. That is weakening the raw contract at the
  **verifier** layer — the thing **trsx5 posted line 39** forbids at the **reader** layer,
  moved one file downstream. (The definitional objection also holds — `DEFERRED` is defined
  by its trigger, the gate did not fire, and "deferred for re-diagnosis" presupposes a path
  back to banking that does not exist — but the silence is the disqualifier.)
- **F as drafted (a `deferred_*` status prefix) — REJECTED as drafted.** A `deferred_*` prefix
  **asserts a pending outcome that does not exist**: the only routes back to banking are
  **coercion**, which is prohibited, or a **criterion change**, which is fixed. A T1 raise is
  a **terminal** outcome, not a pending one. ⭐ **Its recording intent is ADOPTED** — via a
  **NON-deferral prefix** instead, in `quick-260918-qz5`.
- **E (change the occlusion criterion for a stated methodological reason) — REJECTED, and
  the question it turns on is moot.** Any change to the criterion is **an amendment before
  code** under **trsx5 posted line 53**, which fixes the criterion among the five objects
  fixed before any occlusion-handling code fires — **regardless** of whether widening the
  predicate is the **trsx5 posted line 49** fenced act (it is not the literal fenced act; it
  is the same act one level up). And **there is no case for such an amendment at n≈2**.
- **D (measure the expected raise list over the full panel before deciding) — legitimate in
  exactly ONE order: post the disclosure → D → Stage C.** Run before the disclosure is
  posted, it **spends the prospective prediction**: the prediction's falsifiable content is
  *both sides* and *boundary-adjacent only*, a full-panel scan tests both, and a forecast
  written after the result is known is the record-integrity failure the disclosure's own
  "posted BEFORE production testing" sequencing rule exists to prevent.

### NO OSF AMENDMENT IS REQUIRED FOR THIS

Per the adjudication, in his words: *"T1 pre-registered the treatment; the rest is
accounting, and it rides on the disclosure."* **T1 pre-registered the treatment**; what was
**unregistered** is the **label and the accounting**, and that rides on the disclosure which
must be posted **before production anyway**. The accounting paragraph is landed as **§(11)
of the 2026-09-03 entry** in `.planning/osf_deviations.md`, which **stays DRAFTED — NOT
POSTED**; nothing was posted, reserved or uploaded by this decision.

### Carter's three implementation decisions (2026-09-18)

1. **Both pre-fire code changes AUTHORIZED** — `quick-260918-qz5`, planned and executed
   separately: (i) the **coordinate-only occlusion artifacts** (excludelist, manifest, gate
   sidecar) are uploaded **whether or not the region banks**, because as shipped a raising
   region's occluded-site inflation never leaves the VM and **mk7ze P248-250's "both complete
   distributions" is false in code for every raising region** — see determination **(c)**
   below for why the adjudication's own prescribed edit does not reach that class; and (ii) a
   **distinct non-deferral producer status** for the NaN raise, with its own verifier class,
   its C6 vocabulary entry and a `raised_nan_class_coverage` check, so the closeout count is
   mechanical rather than parsed out of message text.
2. **The LOW-1 per-region pre-check as CLASSIFIER is DEFERRED — not rejected — until COST-1
   returns a MEASURED per-region wall time.** The adjudication's **~7%** overhead figure
   divides measured scan runtimes by a **July planning figure** for the plink pass, which he
   states himself is *"a planning figure I carried from an earlier session, not a Stage-B
   measurement"*. A ratio whose denominator is a planning number cannot authorize adding a
   pass to an ~11-day fire path. ⚠ COST-1's own target region is currently invalidated
   (`m2_region_00071` deferred at `n_var` 169,803 > 120,000), so this deferral has no date
   attached to it — it is contingent on a measurement, not on a schedule.
3. **Gate semantics = STATEFUL.** The Stage-C gate exits 1 **only when a NEW region fails in
   any failure class since the last check-in**; acknowledged raises are **reported as counted
   findings** rather than holding the light red for the rest of the fire. The reason is the
   one the adjudication gives: *"A gate that is always red is a gate no one reads — the
   second failure arrives on a light that is already on."* ⚠ This is a decision about
   semantics **recorded before the fire**, and it is implemented in `quick-260918-qz5`; it is
   **not** in force until that task lands.

### OUR determinations — three items, ours and not his, each open to his objection

⚠ **All three of the following are OUR measurements and OUR readings, recorded here so they
are attributable. None of them is his, and none is closed against his objection.**

- **(a) His §3e "check" — VERIFIED GREEN, with a correction to the mechanism he guessed.** He
  asked whether a raising region's panel TSV row carries `n_var` and span, saying *"I believe
  it does via `pre_window_n_var`, but I did not verify the column, so: check."* **It does
  carry it, and not by that route.** `run_native_ld_panel.py` sets `result["n_var"] = n_var`
  (`:1228` at `74f962d`, cited by symbol because the line drifts) **before** the raise, which
  originates downstream in the `pln.plink_ld_to_npz(...)` call (`:1233`) via
  `plink_ld_to_npz.py`'s *"square LD carries NaN"* raise (`:222`); the `except Exception`
  handler (`:1287-1288`) only rewrites `status`, and `append_panel_row(...)` (`:1291`) runs
  **unconditionally** afterwards. The shipped column list is `_PANEL_COLUMNS`, whose third
  entry is **`n_var`**; **there is no `pre_window_n_var` column** — that name is a local
  variable used only on the deferral path. ⭐ **And it was OBSERVED on the production
  artifact, not only read out of the code:** Carter's pasted VM terminal output of **2026-09-17**
  (the COST-1 card) reported the production panel TSV at
  `gs://rw-migration-aou-rw-476cdac2/ld/AFR_aou/m3-W2-native-plink-panel.tsv` as **6 lines
  (header + 5)**, with the raising row reading, **as transcribed from that paste**,
  `m2_region_00057 chr15 2854 error: square LD carries NaN …` — so a raising row carries
  its
  `n_var`, **2,854** for `m2_region_00057`, in the real panel. ⚠ **What kind of evidence that
  is, stated rather than implied:** it is a **chat paste**, it is **NOT byte-verified**, and **no
  panel TSV is tracked in this repo** — so the in-repo verification is the **code path above**,
  and the same figure is independently corroborated by the Stage-B halt record's forensics
  (`.planning/debug/260824-STAGE-B-HALT-region57-boundary-adjacent-pairwise-NaN.md`).
- **(b) His open `.afreq` question — MEASURED, and the antecedent of his conditional is
  FALSE.** He asked whether the `.afreq` sidecar should also move out of the `if ok:` block,
  *"if from plink --freq independent of the LD pass"*. **It is not from a `--freq` pass at
  all.** `build_plink_ld_command` never passes `--freq`: the square branch emits
  `--mac 1 --nonfounders --write-snplist --r square bin4` and nothing else, plink **1.9**'s
  `--freq` would write `{prefix}.frq`, and `.afreq` is plink **2.0**'s name — already recorded
  in this project as **AF-1** in `.planning/phases/m3-aou-afr-ld-panel-build/deferred-items.md`.
  So `af_sidecar = Path(f"{out_prefix}.afreq")` (`:1230`) is an **existence-gated OPTIONAL
  INPUT**, `af_arg` is **None** in the current build, and the `.afreq` upload inside `if ok:`
  (`:1252`) is **existence-gated DEAD CODE on the fire path today**. ⭐ That is MEASURED, not
  inferred: the `260812-ox1` evidence log records *"WARNING: no --allele-freq sidecar for
  region 'm2_region_00001'"* for REAL regions — 5 such warnings, over `m2_region_00001` and
  `m2_region_00002` — which is the producer announcing the sidecar's absence on the fire path.
  What IS true is the part his reasoning turns on: the
  sidecar is consumed as an **input** (`:1233-1236`) **before** `ok` is computed (`:1238`), so
  its per-variant allele frequencies do not depend on the `r` matrix verifying. ⭐ **Carter's
  decision stands — it moves out of `if ok:` with the other three in `quick-260918-qz5`** —
  and the determination attached to it is that the move is **harmless and consistent** (the
  same egress class as the other three) but **DORMANT — it banks nothing in the current
  build**, and **must not be counted as closing any part of the mk7ze P248-250 gap**. ⛔ A
  stray `.afreq` **cannot fake a banked region**: the gs:// resume
  guard is `_existing_region_npz_gs`, which keys on `{region_id}.npz` and its
  `_MIN_REGION_NPZ_BYTES` floor.
- **(c) His Q5 FIX, AS PRESCRIBED, DOES NOT REACH THE CLASS HIS Q5 IS ABOUT — our
  measurement, and it makes his requirement HARDER, not weaker.** His Q5 asks that the three
  coordinate-only occlusion artifacts move *"out of the `if ok:` block"*. **That edit is
  insufficient**, because a **raising** region never reaches that block at all. Measured call
  order in `process_region` at `74f962d`: `result["n_var"] = n_var` (`:1228`) →
  `pln.plink_ld_to_npz(...)` (`:1233`), which calls `read_square_bin`
  (`plink_ld_to_npz.py:311`) and **RAISES there** → `content_verify_npz` (`:1238`) →
  `if gs_mode:` (`:1244`) → `if ok:` (`:1245`). An exception at `:1233` jumps straight to the
  outer `except` (`:1287`), **skipping the whole `if gs_mode:` block** — so de-indenting the
  three uploads by one level fixes **`verify_failed` only**, and leaves **mk7ze P248-250 false
  for exactly the raising class the adjudication is about**. ⭐ **His diagnosis and his
  requirement are both right; only the prescribed edit was too small.** The fix planned in
  `quick-260918-qz5` **will** therefore upload the coordinate-only artifacts from a **helper
  called BEFORE the reader runs**, plus a **guarded call in the `except`** for an exception
  raised earlier still, with the **deferral path re-pointed at the same helper**. ⛔ None of
  that exists yet: this entry records the decision, not a shipped change.

### The draft's own arithmetic slip — recorded WITHOUT editing v2

⛔ **The options draft v2 is the COURIERED artifact and stays BYTE-FROZEN.** The slip is
recorded here and in the bank file's header, and **v2 is not edited**. The reviewer caught it:
the draft's **Q3 planning number scales 1-in-21 to ≈13 regions** using **`m2_region_00149`**
— the **PREDICTED** case — as if it were the observed one, i.e. **it counts the predicted
case as the observed rate**. The **observed** Stage-B denominator is **the regions actually
run**, with **`m2_region_00057`** the one observed raise — a different denominator. ⚠ In
fairness to the draft, it labels the figure *"For planning only, not a calibrated rate"* and
flags in the same bullet that *"the one case is predicted, not observed"*; the defect is that
it then scales that case as the rate anyway. **Neither figure is calibrated**, and neither is
a pre-committed expectation. The measured count emerges at fire time and is owed at closeout
(`R5-RAISED-NAN` in `.planning/phases/m3-aou-afr-ld-panel-build/deferred-items.md`).

**Cross-references:** the adjudication as received (path above); `§(11)` of the 2026-09-03
entry in `.planning/osf_deviations.md`; `R5-RAISED-NAN` and its `R4-COVERAGE`/C7 template
in `.planning/phases/m3-aou-afr-ld-panel-build/deferred-items.md`; the
`STAGE-C RAISE POSTURE` block in
`.planning/quick/260812-ox1-m3-04c-task-3-fire-prep-pre-fire-1-per-r/260812-ox1-AGENT-PROMPT.md`;
`.planning/debug/260916-STAGE-C-NaN-ERROR-POSTURE-options-DRAFT-v2.md` (v2, byte-frozen);
`.planning/debug/260824-STAGE-B-HALT-region57-boundary-adjacent-pairwise-NaN.md`;
`DEC-2026-08-17-trsx5-gate-released`; `DEC-2026-08-19-occlusion-recalibration-adopted`;
`[[feedback_error_message_named_cause_is_not_the_measurement]]`;
`[[feedback_rigor_downstream_of_an_unchecked_premise]]`.

**Provenance.** Appended at EOF by `quick-260918-qz0` on 2026-09-18. INSERTION ONLY: no
pre-existing line of this file is edited, so every line reference into this file re-resolves
unchanged. No code was written; nothing fired; no OSF, reviewer, cloud or network contact;
`$0`. The executor wrote neither `STATE.md` nor `HANDOFF.json` — close-out is the
orchestrator's.

## 2026-10-21 — DEC-2026-10-21-ta-r4-e2-fix-supersedes-option-a: E-2 is FIXED for Track A (supersedes DEC-2026-08-07 option A for Track A only)

- **Decider:** Carter, 2026-10-21 (ta-r4 discuss-phase D-06).
- **Supersedes** `DEC-2026-08-07-e2-orientation-disposition` (option A) **for Track A only**.
  Option A's premise ("Track A is in submission; fixing would move numbers in a manuscript
  under submission", reason 2 of that entry) is recorded as **FALSE**: the 2026-05-12 package
  was never submitted.
- **The fix** has three TDD units: BMI allele restoration; panel REF/ALT emission with plink
  `--keep-allele-order`; QTL-beta orientation behind `--qtl-orient`, default false.
- All R4 arms run on fixed code. Frozen (pre-fix) and fixed numbers are reported side by side.
- **Track B is unaffected:** AFR-gated paths stay byte-identical with the flags at their defaults.

## 2026-10-21 — DEC-2026-10-21-osf-correction-v2-retired-unposted: osf-correction-v2 is retired UNPOSTED; the R4 pre-registration amendment carries the E-2 finding and fix

- **Decider:** Carter, 2026-10-21 (ta-r4 D-19).
- **Supersedes the P-1 posting obligation** of
  `## 2026-08-12 — DEC-2026-08-12-e2-p1-closing-sentence: Step 0 fork CHOSEN — P-1, the v2 block placed byte-intact; obligation (2) becomes post-by-submission-day`
  (post `osf-correction-v2` on osf.io/az52u by submission day). That posting is no longer owed.
- Its stated premise ("code is unchanged") is false under D-06
  (`DEC-2026-10-21-ta-r4-e2-fix-supersedes-option-a`).
- The R4 pre-registration amendment carries the E-2 finding and fix as one public record. The
  manuscript's Methods correction note is rewritten in ta-r4 W8a.

## 2026-10-21 — DEC-2026-10-21-sh2b3-known-answer-premise: the SH2B3 PP.H4 = 1.0 known answer is the EXACT R2 configuration (L=15 @ max_iter 500/1000 for BMI/HTN/stroke + Stage-2 L=10 for asthma/T2D), not max_iter 100

- **Decider:** Carter, 2026-10-21 (ta-r4 D-17, correcting D-12(b)).
- **Provenance (verified by reading):**
  `.planning/phases/ta-sh2b3-canonical-and-cache-refresh/ta-sh2b3-W2-canonical-pair-coloc-susie-SUMMARY.md:155`
  — the Stage-2 BMI/HTN/stroke SH2B3 fits were swapped (cp -p) for the W1 V2 L=15 lsweep fits
  before the R2 coloc.susie fire, with asthma and T2D left at Stage-2 L=10 (3+2 split); `:102`
  — the BMI–HTN PP.H4 = 1.0 was computed on the L=15/niter=1000 BMI fit.
- The known-answer reproduction targets that exact mix. The standard L=10 / max_iter 100 SH2B3
  run is a separate measurement, reported as such.
- The manuscript states the true provenance of the 1.0.

## 2026-10-28 — DEC-2026-10-28-ta-r4-w5-gate-git-lock-not-osf: the ta-r4 production gate is the git lock (lock commit ancestor of HEAD + no locked file drift + Carter's W4b-T3 lock_sha); OSF is not required

- **Decider:** Carter, 2026-10-28. He has no OSF token and does not want one; W5 must not depend on OSF.
- **Supersedes** D-05 / D-27 and PLAN-INDEX rigor upgrade 3 **for production gating only**. `repro` is unchanged.
- **The gate** (`ta_r4.r4_lock_gate`, offline, no network, no environment variables, no bypass): the
  git-tracked, committed `$P/R4-LOCK.json` names `lock_sha` (W4b commit A); `lock_sha` is an ancestor of HEAD;
  `coloc_priors`, `decision_rules` and `simulation` are `locked: true` at `lock_sha`; no `LOCKED_PATHS` file
  differs from `lock_sha` (committed, working copy or untracked); a valid, tracked W4b-T3 sign-off records
  the same `lock_sha`.
- **Consequence accepted by Carter:** R4 cannot claim "pre-registered on OSF". Public wording is
  "analysis locked in commit <sha> before production".
- Earlier OSF registrations (pvb5j, az52u, k8w7n) are untouched. Posting the R4 amendment to OSF is optional
  and never blocks W5.
- **Implementing commits (quick-261028-kkg):** `26b358e2` (gate + W4b-T3 `lock_sha` schema), `b119c34e` (call sites
  switched, `r4_osf_gate` removed).

## 2026-11-03 — DEC-2026-11-03-run-susie-rss-json-cs-purity-unfreeze: D-28 lifted once for the JSON credible-set fix in run_susie_rss.R

- **Decider:** Carter, 2026-11-03. Reply saved verbatim at
  `.planning/quick/261102-log-ta-r4-w3-mismatch-fixes-credible-set-pur/carter-d28-reply.txt`
  (sha256 `9db087ad50631a2fd3c10c37c9653ead9aa5ac945348b4e9c0f444b2bdef1199`): "carter-approved 2026-11-03 / d28: unfreeze".
- **Scope (spent by `53106f8f`):** JSON `credible_sets` = `fit$sets` (what coloc.susie reads); the min_abs_corr sweep and
  `n_cs_default` use the LD the fit used (identity in the ladder-exhausted branch). Nothing else; D-28 is otherwise in force.
- **Deviation from the proposed wording:** `fit$sets` instead of recomputing `susie_get_cs(fit, Xcorr = R_cs, ...)`,
  which would use `R` where a `converged_regularized` fit used `R_reg`. Same intent, equal by construction.
- **Not changed:** the fit and `.fit.rds` (md5 identical pre/post on the fixture and on repro_routeC t2d.EUR.SH2B3_12q24);
  Route L / 02c4404 legacy copies; W3a/W3b outputs (not re-run). Route C JSON now differs from Route L JSON on impure-set fits.
- **Re-pin:** `R_CODE_REF` → `53106f8`. The K-3 containment test diffed `bf04199` against the live file (would go red on any
  authorized code change); it now diffs `bf04199..656529a` (`K3_FIX_REF`, differential substrate).

## 2026-11-04 — DEC-2026-11-04-ta-r4-w3f-fix-all: W3f fix-up of the brief-blind review findings before the lock (Carter)

- **Decider:** Carter, 2026-11-04. Reply saved verbatim (line 1) at
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-decisions-2026-11-04.txt`
  (sha256 `4d4aa34ded2fba61cdee801375c3bac58ee15562703e26d20b7d86a964134963`):
  "fix all as recommended. whats the recommendation for N7?"
- **Rule:** where an item offered "narrow the text OR widen the code", widen the code.
- Findings from `ta-r4-W4-AMENDMENT-REVIEW-as-received.md`:

| Item | Target state | Plan |
|------|--------------|------|
| N1 | Under `--cap-after-ld-restriction true` the 16,000-variant cap applies to the panel-restricted subset; default false keeps Track B, repro arms and the simulation harness unchanged; every non-legacy R4 fit passes the flag | 15.1 |
| N2 | Fit names align to summary statistics through the fit's LD panel with an allele check; any unmapped name is a hard error (susie, A1_matched, qtl_abf); SH2B3 hypertension x stroke 0 unmapped | 15.1 |
| N3 | LOCKED_PATHS covers every live analytical dependency (susie_policy.yaml, pipeline.yaml, qtl_orient.R, qtl_sources.yaml, build_tissue_n_lookup.py, pph4_thresholds.yaml) | 15.2 |
| N4 | Every production fit, coloc and QTL job verifies the sha256 of its inputs against the committed manifests before reading them | 15.2 |
| N5 | Every production job re-runs the offline lock gate as its first shell command | 15.2 |
| N6 | The confirmatory estimator refuses on any missing manifest row; run_aggregation refuses FINAL tables on any missing or extra output | 15.3 |
| N7 | Exact region-level sign-flip direction test plus n_regions_min 7 (DEC-2026-11-04-ta-r4-n7-region-signflip-and-floor) | 15.3 |
| N8 | Early-exit fits and empty / no-finite-H4 coloc.susie summaries are method none rows with none_reason (15.1); a row_drops table reports them (15.4) | 15.1, 15.4 |
| N9 | E4 cross-purity for every fit with credible sets, all native pairs both directions; no-CS rate per pair row, region and fit with named denominator | 15.4 |
| N10 | E6 recomputes E1-E5 on the sensitivity contrasts with drop counts | 15.4 |
| N12 | QTL fallback_abf rows keep method label and posteriors; tiering filters method == coloc_susie; every QTL row exported | 15.4 |
| N14 | The simulation never refits with R = I; rates reported by method; aggregation requires all 100 cells | 15.4 |
| T1 | data_sources.yaml labels AFR T2D as T2DGGI (Suzuki 2024), matching trait_manifest.tsv | 15.2 |

- N11, N13, N15–N18 and T2–T11 were fixed in DRAFT text at W4a; T12 rejected; T13 noted.
- The D-28 unfreeze for N1 is not part of this entry: "fix all as recommended" is not an explicit unfreeze.

## 2026-11-04 — DEC-2026-11-04-ta-r4-n7-region-signflip-and-floor: the confirmatory direction test is an exact region-level sign-flip test; n_regions_min 7 (Carter)

- **Decider:** Carter, 2026-11-04. Reply saved verbatim (line 2) at
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-decisions-2026-11-04.txt`
  (sha256 `4d4aa34ded2fba61cdee801375c3bac58ee15562703e26d20b7d86a964134963`):
  "go with the recommendation to 'do both' . remmeber we will always choose rigor over speed"
- **Test:** d_r = b_r − c_r per region on the both_have_cs subset at threshold_primary (b = X calls H4 and A3 does
  not, c = the reverse); T = Σ_r d_r. All 2^k sign assignments over the k regions with d_r ≠ 0 are enumerated exactly
  when k ≤ 20, else seeded Monte Carlo with B = bootstrap_B and seed = bootstrap_seed, p = (1 + #{|T*| ≥ |T|}) / (B + 1).
  Two-sided p = P(|T*| ≥ |T|); direction = sign(T). Category names sig_X_gt_A3 / sig_A3_gt_X / ns and alpha 0.025
  unchanged. Row-level exact McNemar b, c, p are kept as descriptive output only.
- **Floor:** `n_regions_min: 7` = distinct regions with ≥ 1 both_have_cs row, checked with n_both_min in n_both_ok
  (failing → NON_INFORMATIVE). Counting contributing regions (not discordant ones) lets perfect agreement classify as
  no difference.
- **Justification:** the floor is necessary, not sufficient. The minimum attainable two-sided p is 2/2^k where k =
  regions with non-zero d_r; k = 6 gives 0.03125 > 0.025, k = 7 gives 0.015625. So 7 contributing regions with one
  d_r = 0 (k = 6) still cannot reach significance.
- **Placement:** inside the `confirmatory:` block, so it is bound by `confirmatory_sha256`, which Carter confirms at
  W4a-T3; the W4a-T3 schema is unchanged.
- A pre-lock measurement suggesting < 7 contributing regions, or < 7 likely discordant regions (k), is a flag for
  Carter; the floor is not lowered.

## 2026-11-04 — DEC-2026-11-04-run-susie-rss-cap-after-ld-restriction-unfreeze: D-28 lifted once for the N1 cap move in run_susie_rss.R

- **Decider:** Carter, 2026-11-04. Reply saved verbatim at
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-n1-unfreeze-reply.txt`
  (sha256 `869ac2bac5c1ca1f0b6b0366efe5ac7fd3cc96d7f2d6909f780547f460609591`): "N1: unfreeze, Allow".
  The ", Allow" part is his separate approval of the plan 15.5 measurement run.
- **Scope:** new option `--cap-after-ld-restriction` (default `false`). `true` moves the SUSIE_MAX_VARIANTS check to
  after the panel restriction and records `n_variants_pre_ld` and `cap_stage` in the early-exit JSON and RDS.
  Default `false` keeps Track B finemap.smk, the repro arms and the simulation harness on the 53106f8 behaviour (D-15).
  Nothing else; D-28 is otherwise in force.
- **Re-pin:** `R_CODE_REF` → the N1 code commit.

## 2026-11-17 — DEC-2026-11-17-ta-r4-catalog-unique-allele-key: r4 catalogs carry one row per normalized CHR:POS:REF:ALT; run_susie_rss.R refuses a duplicate (Carter)

- **Decider:** Carter, 2026-11-17. Reply saved verbatim at
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-dupkey-fix-reply-2026-11-17.txt`
  (sha256 `72a6254ade39b0180b241725be2bf4d981ae1fc2f5b8a5a303a496bce8846653`):

```text
1. Fix both ends (recommended).
```

- **Option selected** (15.5 hand-back `data/r4/tmp/w3f/elig_20261116/CHECKPOINT_15.5_handback.md`, sha256
  `cb52ce1a8ad5b7e8dd4020ad064e022b7998bdeca2716be5eb6806423f0d5ebd`, lines 109-111, copied with `sed -n '109,111p'`):

```text
  1. **(Recommended) Fix both ends.** The catalog builder writes one row per CHR:POS:REF:ALT for the r4 route (fixes the producer). `run_susie_rss.R` stops if the joined subset still has a duplicate 4-key (a guard, not a silent dedup).
     - Cost: rebuild the 31 r4 catalogs and re-pin `catalogs_sha256`, plus any catalog-derived panel whose bytes change; a RED-first fixture with duplicated keys; a run_susie_rss.R unfreeze, as with N1, and an `R_CODE_REF` re-pin.
     - Then re-measure (about 1–2 h on the cascadelake queue) and finish 15.5.
```

- **Key:** (strip(CHR) with a leading chr/CHR removed, int(strip(POS)), strip(REF).upper(), strip(ALT).upper()).
  Multi-allelic sites (same CHR:POS, different ordered REF/ALT, including a REF/ALT swap) are different keys and are all kept.
- **Choice rule** within a key group, in order: (1) SNP_ID form `^rs[0-9]+$` < `^[0-9XYMT]+:[0-9]+$` < other non-empty
  < empty; (2) among rsids, the smallest integer; (3) a row whose CHR/POS/REF/ALT bytes already equal their normalized
  form; (4) the lexicographically smallest SNP_ID; (5) first occurrence. Kept lines are byte-identical to the input
  and stay in input order.
- The kept row is often not the first occurrence (planning measurement: 234,677 of 248,248 groups), so the choice
  rule, not file order, decides it.
- **Why the rsid:** in the QTL bridge (`run_coloc_pair_r4.R` catalog_snp_id / catalog_chrpos spaces) the chr:pos form
  is always recoverable as catalog_chrpos; an rsid is not.
- **Alternates are not kept in the catalog.** The 5-column schema (`CHR POS REF ALT SNP_ID`) is unchanged because
  every consumer reads it. Dropped rows go byte-for-byte to `data/r4/ld/variants_r4_dropped/<region>.tsv`, with the
  raw catalog at `data/r4/ld/variants_r4_raw/<region>.tsv`; both shas are in `$MAN/catalogs_r4_unique_key.tsv`.
- **Scope:** r4 route only. `collect_region_variants.py`, the legacy catalogs (`variants_legacy`) and Track B are
  unchanged (D-15). The legacy catalogs' 29,363 normalized duplicate rows (planning measurement) are out of scope;
  repro arms join them on SNP_ID (`--ld-allele-aware false`).

## 2026-11-17 — DEC-2026-11-17-run-susie-rss-unique-allele-key-guard-unfreeze: D-28 lifted once for the duplicate-key guard in run_susie_rss.R

- **Decider:** Carter, 2026-11-17. Same reply file and sha256 as DEC-2026-11-17-ta-r4-catalog-unique-allele-key
  ("1. Fix both ends (recommended)."). Selecting option 1 authorizes the unfreeze, because its text names "a
  run_susie_rss.R unfreeze, as with N1, and an `R_CODE_REF` re-pin".
- **Scope:** new option `--require-unique-allele-key` (default `false`). With `true`, the script stops non-zero with
  `DUPLICATE_ALLELE_KEYS` when any normalized (CHR,POS,REF,ALT) repeats in the fit subset, checked after the panel
  restriction and before the post-restriction cap. Nothing is dropped.
- **Why default false:** `config/pipeline.yaml` sets `ld_read_path.allele_aware: true`, so Track B allele-aware fits
  read legacy-builder catalogs that also carry duplicates; an unconditional guard would stop Track B (D-15). Repro arms
  run with `--ld-allele-aware false` and never take the allele-key join. The simulation harness does not pass the flag.
- Nothing else changes; D-28 is otherwise in force.
- **Re-pin:** `R_CODE_REF` → the guard commit.

## 2026-11-18 — DEC-2026-11-18-ta-r4-ukb-native-multiallelic-a1: UKB native panels keep the single SNV at a multi-variant CHR:POS, else drop the position; no --snps-only (Carter)

- **Decider:** Carter, 2026-11-18, three replies saved verbatim.
- 15.5a M2 options (15.5a SUMMARY, M1 / M2 / M3): (a) biallelic-only UKB panels; (b) coloc keys on the full allele key;
  (c) drop the indel in the affected fits only. Reply 1, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-m2-biallelic-ukb-reply-2026-11-18.txt` (sha256
  `4d0b22414174958ee942d7a536955f7a8e08ff522b4cc34d7927bbf8f2028738`):

```text
go with (a), biallelic-only UKB panels
```

- Reply 2, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-ukb-no-snps-only-reply-2026-11-18.txt` (sha256
  `38f9bfdcd051c3437827666e12f6c7f765ea1b1296c2cc6f9b922b256dedd7db`):

```text
biallelic only, no --snps-only
```

- The a1/a2 sub-question and reply 3, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-ukb-a1-keep-snv-reply-2026-11-18.txt` (sha256
  `597b6602b975dc9661d1acf2ad552a92997b202677b6f0dd3c1e33056d9bd177`):

```text
Question (2026-11-18): For the UKB panel fix (plan 15.5b): at the 31 positions where UKB has an SNV and an indel, should the panel keep the SNV, as 1000G effectively does (a1), or drop both variants (a2)? Both options fix the coloc CHR:POS stop.

Carter reply (verbatim, selected option): a1: keep the SNV (Recommended)
```

- **Rule** (per CHR:POS of the assembled native variant frame, after `build_native`'s catalog allele filter).
  SNV := len(REF) == 1, len(ALT) == 1, REF and ALT in {A,C,G,T}.
  - One variant at the position: kept, whatever its type (indels stay; no `--snps-only`).
  - 2+ variants, exactly one SNV: the SNV is kept, the others dropped (`one_snv`).
  - 2+ variants, zero SNVs: all dropped (`no_snv`).
  - 2+ variants, 2+ SNVs: all dropped (`multi_snv`). This is not a tie-break; there is no single SNV to keep.
- **1000G comparison.** PLINK `--biallelic-only strict` skips VCF records with 2+ ALT alleles; 1000G Phase 3 stores an
  SNV and an indel at one position as two one-ALT records, and `--snps-only just-acgt` then drops the indel and keeps
  the SNV (AFR661_1kg_r4 PYHIN1_1q23 keeps rs184461353 at 1:160680184). EUR_1kg_r4 (LDSC 1000G.EUR.QC bfiles) has 0
  indels and 0 duplicated positions. Remaining difference, disclosed: UKB panels keep indels at single-variant positions.
- **Scope:** the native builder (new module `src/python/ta_r4/ukb_native_multiallelic.py`, called by
  `r4_panel_ukb_native`), the 30 native panels, `panels_EUR_ukb337k_r4.tsv` and the native stats, a resolution
  manifest, the A3_ukb rows of `w3f_fit_eligibility.tsv`, and the DRAFT.
- **Not authorized:** `run_coloc_pair_r4.R`, `ukb337k_tiles.py`, the 1000G / AFR / identity / isect panels, the
  catalogs, Track B.
- Lifts nothing under D-28.

## 2026-11-19 — DEC-2026-11-19-trackb-legacy-semantics-pins-ignore-indentation: the two K-1 pins ignore leading whitespace; the one N1 emit line is allowed (Carter)

- **Decider:** Carter, 2026-11-19, two replies saved verbatim.
- Reply 1 (Q1, and Q2 on the 15.5b push, done), `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-trackb-pins-and-push-reply-2026-11-19.txt` (sha256
  `55d716a4ce809fcad7d4c83a4ceaa2606fc6852aff401b65a1339f81985da61d`):

```text
Question 1 (2026-11-19): Plan 15.6 will stop on the 2 known Track B test failures in tests/m3 (N1 cap move wrapped the default too_many_variants payload in `if (!cap_after_ld) { ... }`, indenting it two spaces; fields and values identical to dc4bbd2). How should I handle these two tests before 15.6?
Carter reply (verbatim, selected option): Ignore indentation (Recommended)

Question 2 (2026-11-19): Plan 15.5b is done and verified; its 5 commits are local only. Push them to origin now?
Carter reply (verbatim, selected option): Push now (Recommended)
```

- Reply 2 (Q3), `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-trackb-n1-emit-line-reply-2026-11-19.txt` (sha256
  `19c38aafbef0e7459c5a582d397d423a5f088a791615aa1f9806741967f54f12`):

```text
Question 3 (2026-11-19): Plan 15.5c. With indentation ignored, the diff test's removed side is correct: it removes only `variant_catalog_fallback <- TRUE`, as K-1 intended. The added side still has one line, `variant_catalog_fallback = variant_catalog_fallback`, in the flag-true too_many_variants payload that N1 added (run_susie_rss.R:1102). That line writes the key into the JSON output; it doesn't set it. How should the test treat that line?
Carter reply (verbatim, selected option): A: Allow the one N1 emit line (Recommended)
```

- **Scope.** `tests/m3/test_variant_catalog_fallback_legacy_semantics.py` only (gap from the N1 re-indent,
  DEC-2026-11-04-run-susie-rss-cap-after-ld-restriction-unfreeze), with `PRE_K1_REF` still `dc4bbd2`:
  - `too_many_variants_payload` is compared line by line after stripping leading spaces/tabs only (equal line count;
    interior and trailing characters exact). The other four MUST-NOT-MOVE regions stay byte-exact.
  - In the symbol-scoped diff, a removed and an added line in the same hunk that differ only in leading whitespace
    cancel as a re-indentation. Removed must be exactly `variant_catalog_fallback <- TRUE`; added must be exactly the
    one N1 emit line `variant_catalog_fallback = variant_catalog_fallback` (Carter, Q3 A).
- Two further checks are the planner's, stricter than Carter's choice and not attributed to him: that emit line must
  sit in the N1 flag-true payload, and the file must carry exactly one more emit line than `dc4bbd2` (2 -> 3).
- **Not authorized:** any `src/` edit (including `run_susie_rss.R`), changing `PRE_K1_REF`, the module's other 9
  tests, the other four regions.
- **15.5c's own §C exceptions (authorized here):** 2 pre-existing tests/m3 outcome changes (failed -> passed); 20 new
  tests/m3 ids; QUICK and HEAVY not run separately (no src/ or tests/ta_r4 file changes; FULL contains every HEAVY
  id, re-checked); PINS runs inside FULL.
- Lifts nothing under D-28.

## 2026-11-20 — DEC-2026-11-20-ta-r4-w3f-15-7-code-fixup: plan 15.7 fixes the 12 W3f re-review production blockers before W4a-T3 (Carter)

- **Decider:** Carter, 2026-11-20. Fifteen decision files, saved verbatim and quoted here with `cat`.

- The 15.6 reply (Q1 push, done; Q2 opens 15.7), `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-6-push-and-15-7-reply-2026-11-20.txt` (sha256
  `e1e2de77cd035eaa29e3e0ac7ee2ac34b2286b39eaf1d3db712bf18e05fabbfc`):

```text
Question 1 (2026-11-20): W3f 15.6 is complete and checked; 5 commits fb08a75f..553c8fc8 (15.5c and 15.6) are local only. Push them to origin?
Carter reply (verbatim, selected option): Push now (Recommended)

Question 2 (2026-11-20): The brief-blind Codex review of the DRAFT found 12 items recorded as production blockers before W4a-T3 (11 need code: F1, F2, F3, F4, F6, F7, F8, F9, F10, F11, F12; 1 disclosure: F15). How do you want to handle them?
Carter reply (verbatim, selected option): Plan 15.7 code fix-up (Recommended)
```

- Q-F2, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F2-reply-2026-11-20.txt` (sha256
  `5788606334769a728a4fbf4456db987f923c98f15b10556067bfaea3adc52e5a`):

```text
Question Q-F2 (2026-11-20): For credible sets with more than 100 variants, susieR 0.14.2 computes purity on a random 100-variant subsample, and run_susie_rss.R sets no seed. In the 20 corrected-input pilot fits, 109 components in 12 fits got a random purity, and all were dropped in that draw. That draw decides coloc_susie vs fallback_abf. Track B is unchanged under every option. Which fix?
Carter reply (verbatim, selected option): A: Exact purity, third unfreeze (Recommended)
```

- Q-F2Q, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F2Q-reply-2026-11-20.txt` (sha256
  `63a54f5f70736d5a06bc75c07647ba2c93bd2a18975f1d36cac3d1c9e3ab790e`):

```text
Question Q-F2Q (2026-11-20): coloc::runsusie in run_qtl_coloc.R, which Track B also uses, has the same random purity on the QTL side. How should it be handled?
Carter reply (verbatim, selected option): i: Same treatment on the QTL side (Recommended)
```

- Q-F3, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F3-reply-2026-11-20.txt` (sha256
  `f869486010dd063adadc2190d08574e793f5e372700560ec6093d71058664703`):

```text
Question Q-F3 (2026-11-20): The QTL PP.H4 threshold sweep calls assign_tier(best_pph4, best_pph4, ...) at assign_tiers.py:96, using the QTL value as the GWAS value. assign_tiers.py is shared with Track B. All three options replace the DRAFT (l) sentence that describes the faulty sweep. Which fix?
Carter reply (verbatim, selected option): B: Fix the sweep for Track B too
```

- Q-F3B, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F3B-reply-2026-11-20.txt` (sha256
  `b744a8288ae8aff40ab4128a3eb3dbbd59c3b986deb3b4d3758b07b654b1cc1b`):

```text
Question Q-F3B (2026-11-20): Under your Q-F3 B, the QTL sweep uses the GWAS table wherever one is given. Track B's pph4_threshold_sweep rule (negative_controls.smk) and 6 tests in tests/phase2 call the sweep with no GWAS table, where the tier definitions can't be applied. What should that no-table call do?
Carter reply (verbatim, selected option): A: Keep it as today, logged as the legacy rule (Recommended)
```

- Q-DEN, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-DEN-reply-2026-11-20.txt` (sha256
  `0775b93555759dcea462f83a9cfe11b7364672021934a9daa8aac4766d5b832c`):

```text
Question Q-DEN (2026-11-20): How should rows with no posterior or no credible-set count enter rates? Today an early exit on either side sets both n_cs to NA, which drops the pair from the no-CS rate; this affects 14/100 A3_ukb primary rows and 4/30 per AFR arm. Negative-control rates aren't split by method, and 'none' rows count as non-calls.
Carter reply (verbatim, selected option): A: Known states only (Recommended)
```

- Q-F9, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F9-reply-2026-11-20.txt` (sha256
  `c2cc991553859fa2e40537edfff92677d16439a5956796d08f1fe81d337cc089`):

```text
Question Q-F9 (2026-11-20): The 10 null windows were drawn (seed 20261021) from a 2,865-candidate pool built on the superseded, unlifted asthma inputs. On the corrected inputs the same rule gives 2,886 candidates (2,745 shared). All 10 current windows still qualify, but the same seed now keeps only 2 of 10 (11:21500001 and 13:71000001). No fits have been run on null windows, so either choice is outcome-blind. Re-running needs 6 UKB tiles not on disk (~7 GB, public Broad S3, checksummed). Which?
Carter reply (verbatim, selected option): A: Re-run the selection on the production inputs (Recommended)
```

- Q-PROXY, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-PROXY-reply-2026-11-20.txt` (sha256
  `f07eece8e40ba0c5e43ac024a21c5fd4b89a00f54bb7b6ef1e5db98a4829bcdf`):

```text
Question Q-PROXY (2026-11-20): n_regions_min brief (option D): re-measure the region-contribution proxy after the 15.7 fixes and before the lock? It would use exact purity (15.7f) and the corrected asthma inputs. This is read-only and outcome-blind, the same kind of run as the existing proxy, and it tells you whether the A2_identity 'likely 3 of 10' concern is real. n_regions_min stays 7.
Carter reply (verbatim, selected option): Add to 15.7j (Recommended)
```

- Q-PROXYA, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-PROXYA-reply-2026-11-20.txt` (sha256
  `6597d02e356f41f8c89fd11716277eefa0317a4308338d14371f614ba49908c5`):

```text
Question Q-PROXYA (2026-11-20): Correction: when I asked Q-PROXY, I said the proxy re-run would use the corrected asthma inputs. That was wrong. The existing repro fits read the superseded asthma file, so the re-run can only add exact purity, computed after the fact from the stored fits with no refits. Including asthma would need 20 new pilot fits (asthma × 10 regions × 2 repro arms, up to ~40 min and 27–48 GB each). Those would also make the '146' in your F15 paragraph wrong. What should 15.7j do?
Carter reply (verbatim, selected option): B: Run the 20 asthma fits
```

- Q-PROXYB, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-PROXYB-reply-2026-11-20.txt` (sha256
  `651c901c7a28462b686ca738c7f33e3f3a2f14a3a95412899a08deb112826f80`):

```text
Question Q-PROXYB (2026-11-20): 15.7h2: the repro arms apply the 16,000-variant cap BEFORE panel restriction, and corrected asthma EUR is over 16,000 rows in 6 of the 10 confirmatory windows (PYHIN1 41,040; BMI_5q13_3 39,606; SLC2A9 27,374; 9p21 22,998; APOE 20,472; CXADR 16,519). So up to 12 of your 20 asthma fits will stop before fitting and count as 'unknown'; asthma would add a credible-set state at only about 4 regions (FTO, MC4R, SH2B3, APOL1). The other 80 proxy fits used the same cap rule (9 of them early-exited). How do you want to proceed?
Carter reply (verbatim, selected option): A: Run as planned (Recommended)
```

- Q-NREG (free text), `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-NREG-reply-2026-11-20.txt` (sha256
  `2ca9b987cce73317a294db4b024879800d7b5d2dade7d2d49410606fcc05ce18`):

```text
Question Q-NREG (2026-11-20): n_regions_min decision brief: A keep 7 (recommended), B lower to 5 or 3, C add confirmatory regions for A2, D re-measure the proxy after 15.7 before the lock (recommended alongside A).
Carter reply (verbatim): yes, A and add D to 15.7j and keep 7
```

- Q-F15, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15-reply-2026-11-20.txt` (sha256
  `aaff9960248a711c4d2e5c7b4fd77ad24a84c784fe25c1a673c4646d50895877`):

```text
Question Q-F15 (2026-11-20): The DRAFT says the lock comes 'before any production fit exists', but 146 corrected-input pilot fits exist outside the production directories (plus 17 kernel-experiment runs). They were inspected, never colocalized. 15.7f will also recompute exact purity on 109 of their credible-set components, to measure the F2 subsampling. How should the DRAFT disclose this?
Carter reply (verbatim, selected option): A: Full disclosure + manifest (Recommended)
```

- Q-F15W, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15W-reply-2026-11-20.txt` (sha256
  `5bd31c68a69f2adf34a10aa363017ec02b3804506d4138cc55ba69a763ffef05`):

```text
Question Q-F15W (2026-11-20): The F15 paragraph you approved says the purity 'of their credible-set components was also recomputed exactly'. 'Their' could be read as all 146 pilot fits, but the measurement covers only the 20 production-panel fits (109 components). Fix the wording?
Carter reply (verbatim, selected option): Clarify to the 20 fits (Recommended)
```

- F15 wording v1 (superseded by v2, kept), `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15-wording-as-approved-2026-11-20.txt` (sha256
  `c60e434669cdca6578e3c0445d91f83760c11f66d5a9e47b03c0699438d8439a`):

```text
**Pre-lock pilot fits.** While the asthma inputs were being
corrected (c), 146 fits were run outside the production result
directories: 20 with the production 1000 Genomes EUR panel and
L = 10 (the five EUR traits at APOL1_22q12, FTO_16q12,
MC4R_18q21 and SH2B3_12q24, on the variant catalog of that
time), 18 of the same kind on the earlier catalog, and 108
reproduction-route fits; and 17 runs of one reproduction fit
for the numerical-kernel experiment in (k). For these, run
status, LD overlap, allele classes and the number and size of
purity-filtered credible sets were inspected: 7 of the 20
production-panel fits have at least one set (asthma at
FTO_16q12; BMI at FTO_16q12, MC4R_18q21 and SH2B3_12q24;
hypertension and stroke at SH2B3_12q24; type 2 diabetes at
FTO_16q12). To measure the purity subsampling in (k), the
purity of their credible-set components was also recomputed
exactly (manifests/purity_flip_measurement.tsv). No
colocalization was run on any pilot fit. Every production fit
is run after the lock. The pilot fits are listed with
checksums in manifests/prelock_pilot_fits.tsv.
```

- F15 wording v2, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15-wording-as-approved-v2-2026-11-20.txt` (sha256
  `65c3851d21ee0cc0b044c9ee4c4d413dd3eb1c95423ea4d861c12792198b243b`):

```text
**Pre-lock pilot fits.** While the asthma inputs were being
corrected (c), 146 fits were run outside the production result
directories: 20 with the production 1000 Genomes EUR panel and
L = 10 (the five EUR traits at APOL1_22q12, FTO_16q12,
MC4R_18q21 and SH2B3_12q24, on the variant catalog of that
time), 18 of the same kind on the earlier catalog, and 108
reproduction-route fits; and 17 runs of one reproduction fit
for the numerical-kernel experiment in (k). For these, run
status, LD overlap, allele classes and the number and size of
purity-filtered credible sets were inspected: 7 of the 20
production-panel fits have at least one set (asthma at
FTO_16q12; BMI at FTO_16q12, MC4R_18q21 and SH2B3_12q24;
hypertension and stroke at SH2B3_12q24; type 2 diabetes at
FTO_16q12). To measure the purity subsampling in (k), the
purity of the 109 credible-set components of the 20 production-panel fits was also recomputed
exactly (manifests/purity_flip_measurement.tsv). No
colocalization was run on any pilot fit. Every production fit
is run after the lock. The pilot fits are listed with
checksums in manifests/prelock_pilot_fits.tsv.
```

- The fifteen sha256 values as recorded in `data/r4/tmp/w3f/q157/replies.sha256` (scratch, under the data/r4 symlink):

```text
e1e2de77cd035eaa29e3e0ac7ee2ac34b2286b39eaf1d3db712bf18e05fabbfc  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-6-push-and-15-7-reply-2026-11-20.txt
5788606334769a728a4fbf4456db987f923c98f15b10556067bfaea3adc52e5a  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F2-reply-2026-11-20.txt
63a54f5f70736d5a06bc75c07647ba2c93bd2a18975f1d36cac3d1c9e3ab790e  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F2Q-reply-2026-11-20.txt
f869486010dd063adadc2190d08574e793f5e372700560ec6093d71058664703  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F3-reply-2026-11-20.txt
b744a8288ae8aff40ab4128a3eb3dbbd59c3b986deb3b4d3758b07b654b1cc1b  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F3B-reply-2026-11-20.txt
0775b93555759dcea462f83a9cfe11b7364672021934a9daa8aac4766d5b832c  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-DEN-reply-2026-11-20.txt
c2cc991553859fa2e40537edfff92677d16439a5956796d08f1fe81d337cc089  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F9-reply-2026-11-20.txt
f07eece8e40ba0c5e43ac024a21c5fd4b89a00f54bb7b6ef1e5db98a4829bcdf  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-PROXY-reply-2026-11-20.txt
6597d02e356f41f8c89fd11716277eefa0317a4308338d14371f614ba49908c5  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-PROXYA-reply-2026-11-20.txt
651c901c7a28462b686ca738c7f33e3f3a2f14a3a95412899a08deb112826f80  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-PROXYB-reply-2026-11-20.txt
2ca9b987cce73317a294db4b024879800d7b5d2dade7d2d49410606fcc05ce18  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-NREG-reply-2026-11-20.txt
aaff9960248a711c4d2e5c7b4fd77ad24a84c784fe25c1a673c4646d50895877  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15-reply-2026-11-20.txt
5bd31c68a69f2adf34a10aa363017ec02b3804506d4138cc55ba69a763ffef05  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15W-reply-2026-11-20.txt
c60e434669cdca6578e3c0445d91f83760c11f66d5a9e47b03c0699438d8439a  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15-wording-as-approved-2026-11-20.txt
65c3851d21ee0cc0b044c9ee4c4d413dd3eb1c95423ea4d861c12792198b243b  .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15-wording-as-approved-v2-2026-11-20.txt
```

- **Scope (strictly sequential 15.7a → 15.7h → 15.7h2 → 15.7i → 15.7j; PLAN-INDEX 15.7 shared protocol):**
  - 15.7a `ta-r4-W3f-runtime-config-guard`: F1 (production fire refuses config/profile overrides; in-job config
    digest, CPU type and OpenBLAS env check). Opens 15.7 under the 15.6 reply, Q2.
  - 15.7b `ta-r4-W3f-completeness-by-identity`: F4, F6, F7.
  - 15.7c `ta-r4-W3f-cross-purity-variant-resolution`: F10.
  - 15.7d `ta-r4-W3f-a1-allvars-secondary`: F12.
  - 15.7e `ta-r4-W3f-none-rows-denominators`: F8, F11; Q-DEN A (known states only).
  - 15.7f `ta-r4-W3f-purity-determinism`: F2; Q-F2 A (exact purity, third D-28 lift of run_susie_rss.R); Q-F2Q i
    (same treatment on the QTL side).
  - 15.7g `ta-r4-W3f-qtl-sweep-gwas-pph4`: F3; Q-F3 B (fix the sweep for Track B too); Q-F3B A (the no-table call kept
    as today, logged as the legacy rule).
  - 15.7h `ta-r4-W3f-null-window-reselection`: F9; Q-F9 A (re-run the selection on the production inputs).
  - 15.7h2 `ta-r4-W3f-proxy-asthma-refit`: n_regions_min option D; Q-PROXY "Add to 15.7j", moved to 15.7h2 by
    Q-PROXYA B (run the 20 asthma pilot fits, so the F15 recount includes them); Q-PROXYB A (run as planned despite
    the expected early exits); Q-NREG free text.
  - 15.7i `ta-r4-W3f-pilot-fit-disclosure`: F15; Q-F15 A (full disclosure + manifest); Q-F15W (clarify to the 20
    fits): wording v2 supersedes v1, subject to 15.7i's recount (a differing recount stops for a v3 approval).
  - 15.7j `ta-r4-W3f-15-7-review-suite-and-close`: DRAFT (m) / Pre-Paste, brief-blind re-review, FULL reconciled per id
    against full_W3f.xml, HANDOFF, W4a depends_on.
- **n_regions_min stays 7** (Q-NREG: "yes, A and add D to 15.7j and keep 7").
- **Not authorized:** a production fit, the W4a-T3 lock (decision_rules.yaml stays `locked: false`), OSF posting, a
  change to n_regions_min, a push from any 15.7 plan, a re-pin other than of an artifact a plan rebuilds or a file it is
  authorized to change.
- Lifts nothing under D-28 itself; 15.7f's lift is the one Q-F2 A names.

## 2026-11-20 — DEC-2026-11-20-ta-r4-none-rows-denominators: pair no-CS and negative-control rates use known states only (Carter, Q-DEN A)

- **Decider:** Carter, 2026-11-20, reply saved verbatim, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-DEN-reply-2026-11-20.txt` (sha256
  `0775b93555759dcea462f83a9cfe11b7364672021934a9daa8aac4766d5b832c`; committed in 15.7a; gate_reply.py Q-DEN passed in 15.7e):

```text
Question Q-DEN (2026-11-20): How should rows with no posterior or no credible-set count enter rates? Today an early exit on either side sets both n_cs to NA, which drops the pair from the no-CS rate; this affects 14/100 A3_ukb primary rows and 4/30 per AFR arm. Negative-control rates aren't split by method, and 'none' rows count as non-calls.
Carter reply (verbatim, selected option): A: Known states only (Recommended)
```

- **Scope (plan 15.7e, F8 and F11).**
  - `run_coloc_pair_r4.R`: a pair whose one fit exited early keeps the completed side's `n_cs` (its number of
    credible sets) and records `early_exit_a` / `early_exit_b`; the early-exit side stays NA.
  - `estimands.e4_no_cs_rate` (pair_row and region levels): a row is no-CS when either side has a known 0; a row with
    no known 0 and a side of unknown state is counted in `n_unknown`. `no_cs_rate` stays over all pair rows of the arm;
    `no_cs_rate_known = n_no_cs / (n_rows - n_unknown)` is added. The fit level is unchanged.
  - `estimands.negative_control_rates`: one row per method per (nc_set, label, p12_key) (coloc_susie, fallback_abf,
    A1_abf_matched, A1_abf_allvars, none), plus `with_posterior` (every method except none, fallback counted in
    `n_fallback_abf`). Rows with method `none` are counted and are in no share denominator.
  - DRAFT (e) and (l) sentences for these two rates.
- **Not authorized:** region_stat, the confirmatory subset rules, the fit-level no-CS rule, `decision_rules.yaml`
  (stays `locked: false`), a production fit, OSF posting, a push.
- Lifts nothing under D-28.

## 2026-11-20 — DEC-2026-11-20-run-susie-rss-exact-purity-unfreeze: D-28 lifted once more for exact credible-set purity in run_susie_rss.R (Carter, Q-F2 A)

- **Decider:** Carter, 2026-11-20, reply saved verbatim, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F2-reply-2026-11-20.txt` (sha256
  `5788606334769a728a4fbf4456db987f923c98f15b10556067bfaea3adc52e5a`; committed in 15.7a; gate_reply.py Q-F2 passed in 15.7f):

```text
Question Q-F2 (2026-11-20): For credible sets with more than 100 variants, susieR 0.14.2 computes purity on a random 100-variant subsample, and run_susie_rss.R sets no seed. In the 20 corrected-input pilot fits, 109 components in 12 fits got a random purity, and all were dropped in that draw. That draw decides coloc_susie vs fallback_abf. Track B is unchanged under every option. Which fix?
Carter reply (verbatim, selected option): A: Exact purity, third unfreeze (Recommended)
```

- **Why:** susieR 0.14.2 `get_purity` scores a credible set of more than `n_purity = 100` variants on
  `sample(pos, 100)`, and run_susie_rss.R sets neither a seed nor `n_purity`, so whether such a set passes
  min_abs_corr 0.5 (and so coloc_susie vs fallback_abf) is a random draw (review F2).
- **Scope (plan 15.7f).** The third §B.6 (D-28) lift in W3f, after N1 and 15.5a. New option `--exact-purity`
  (default `false`; any value but true/false stops). With `true`, `n_purity` = the number of fitted variants is passed
  to `susie_rss` (ladder policy) and to the post-hoc min_abs_corr sweep and L-saturation `susie_get_cs` calls, so
  purity is the minimum over all pairs of set members. Non-legacy production arms pass `true`; the repro arms, the
  Track B finemap.smk rule and every other caller do not, and their default path is unchanged. Nothing else; D-28 is
  otherwise in force.
- **Re-pin:** `R_CODE_REF` → the 15.7f code commit, in its own commit.
- **Not authorized:** decision_rules.yaml (stays `locked: false`), a production fit, OSF posting, a push.

## 2026-11-20 — DEC-2026-11-20-ta-r4-qtl-exact-purity-flag: run_qtl_coloc.R gets an opt-in exact-purity flag for the r4 QTL arms (Carter, Q-F2Q i)

- **Decider:** Carter, 2026-11-20, reply saved verbatim, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F2Q-reply-2026-11-20.txt` (sha256
  `63a54f5f70736d5a06bc75c07647ba2c93bd2a18975f1d36cac3d1c9e3ab790e`; committed in 15.7a; gate_reply.py Q-F2Q passed in 15.7f):

```text
Question Q-F2Q (2026-11-20): coloc::runsusie in run_qtl_coloc.R, which Track B also uses, has the same random purity on the QTL side. How should it be handled?
Carter reply (verbatim, selected option): i: Same treatment on the QTL side (Recommended)
```

- **Scope (plan 15.7f).** run_qtl_coloc.R is not D-28 frozen but is shared with Track B, so the change is an opt-in
  flag with its own entry. New option `--exact-purity` (default `false`; any value but true/false stops). With `true`
  both `coloc::runsusie` calls (first try and the max_iter 200 retry) pass `n_purity` = the number of bridged variants.
  `run_qtl_group_r4.qtl_command` passes `true` for QTL_A3 and QTL_A2 only; QTL_legacy, Track B qtl_coloc.smk and
  sample_null_loci.py do not, and their default path is unchanged.
- Lifts nothing under D-28. Not authorized: the same list as DEC-2026-11-20-run-susie-rss-exact-purity-unfreeze.

## 2026-11-20 — DEC-2026-11-20-ta-r4-qtl-sweep-gwas-pph4: the PP.H4 threshold sweep uses the GWAS PP.H4 wherever a GWAS table is given, Track B included (Carter, Q-F3 B, Q-F3B A)

- **Decider:** Carter, 2026-11-20, replies saved verbatim (committed in 15.7a; gate_reply.py Q-F3 and Q-F3B passed in 15.7g):
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F3-reply-2026-11-20.txt` (sha256
  `f869486010dd063adadc2190d08574e793f5e372700560ec6093d71058664703`) and
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F3B-reply-2026-11-20.txt` (sha256
  `b744a8288ae8aff40ab4128a3eb3dbbd59c3b986deb3b4d3758b07b654b1cc1b`):

```text
Question Q-F3 (2026-11-20): The QTL PP.H4 threshold sweep calls assign_tier(best_pph4, best_pph4, ...) at assign_tiers.py:96, using the QTL value as the GWAS value. assign_tiers.py is shared with Track B. All three options replace the DRAFT (l) sentence that describes the faulty sweep. Which fix?
Carter reply (verbatim, selected option): B: Fix the sweep for Track B too
```

```text
Question Q-F3B (2026-11-20): Under your Q-F3 B, the QTL sweep uses the GWAS table wherever one is given. Track B's pph4_threshold_sweep rule (negative_controls.smk) and 6 tests in tests/phase2 call the sweep with no GWAS table, where the tier definitions can't be applied. What should that no-table call do?
Carter reply (verbatim, selected option): A: Keep it as today, logged as the legacy rule (Recommended)
```

- **Scope (plan 15.7g, review F3).**
  - `assign_tiers.py` (shared with Track B): with a non-empty GWAS table (`--gwas-coloc`; Track B rule `assign_tiers`
    and r4 rule `r4_qtl_tiers`), the sweep applies the full-mode tier definitions at each threshold to (best GWAS
    PP.H4, best QTL PP.H4) per (region, ancestry), over the GWAS regions, with tier_b_min from the config. **Track B's
    `assign_tiers` sweep output changes by Carter's choice.**
  - Without a GWAS table (Track B rule `pph4_threshold_sweep`; 6 phase2 tests) the sweep keeps today's QTL-as-GWAS
    rule unchanged and logs a warning naming it as the legacy rule (Q-F3B A); logged in deferred-items.md.
  - NaN rule, r4 only: `--nan-gwas-below-threshold` (passed only by `r4_qtl_tiers`, through
    `run_qtl_group_r4.tiers_argv`) makes a NaN or missing best GWAS PP.H4 below_threshold in full mode and the
    GWAS-table sweep. Without the flag full mode is unchanged. The number of NaN-GWAS groups is logged in every mode.
  - DRAFT (l) sentence for the sweep.
- **Not authorized:** Track B rule files (`qtl_coloc.smk`, `negative_controls.smk`), `config/pph4_thresholds.yaml`,
  `decision_rules.yaml` (stays `locked: false`), a production fit, OSF posting, a push.
- Lifts nothing under D-28.

- **Addendum 2026-11-25 (15.7j).** Carter confirmed the r4-only NaN rule after the fact (Q-F3N),
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F3N-reply-2026-11-24.txt` (sha256
  `eaafba6ea92203ac546e031951897d306b2b6b77e2e998837ed46086f9a0d3e3`; gate_reply.py rc 0, data/r4/tmp/w3f/q157/gate_15_7j_qf3n.txt):

```text
Question Q-F3N (2026-11-24): Separate from the sweep fix you approved, the planner found a second, adjacent defect: when a region's best GWAS PP.H4 is NaN (no coloc_susie posterior), assign_tier currently gives it 'Tier C' rather than below_threshold. The plan fixes this for r4 only, behind a new flag (--nan-gwas-below-threshold) in the Track-B-shared assign_tiers.py. Track B output stays byte-identical, and E7's frozen comparator QTL_legacy does not get the flag. I approved that design myself earlier, but it changes r4 tiering beyond your Q-F3 answer, so it's your call. What should 15.7g do?
Carter reply (verbatim, selected option): A: Fix it for r4 via the flag (Recommended)
```

  The question's premise was wrong: it says E7's frozen comparator QTL_legacy "does not get the flag". In the code it does:
  r4_qtl_tiers runs for every R4 QTL arm, QTL_legacy included (fit arm repro_routeL), and `tiers_argv` always passes
  `--nan-gwas-below-threshold` (found by the 15.7j text-vs-code check). Carter answered the corrected question on 2026-11-25
  (Q-F3NL, "Keep legacy rule for QTL_legacy (Recommended)"; reply file committed by 15.8a). The QTL_legacy change needs code
  and is carried to 15.8; until then this DEC's flag reaches QTL_legacy as the code stands.

## 2026-11-20 — DEC-2026-11-20-ta-r4-null-window-reselection: the null-window selection is re-run on the production inputs with the unchanged rule and seed (Carter, Q-F9 A)

- **Decider:** Carter, 2026-11-20, reply saved verbatim (committed in 15.7a; gate_reply.py Q-F9 passed in 15.7h):
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F9-reply-2026-11-20.txt` (sha256
  `c2cc991553859fa2e40537edfff92677d16439a5956796d08f1fe81d337cc089`):

```text
Question Q-F9 (2026-11-20): The 10 null windows were drawn (seed 20261021) from a 2,865-candidate pool built on the superseded, unlifted asthma inputs. On the corrected inputs the same rule gives 2,886 candidates (2,745 shared). All 10 current windows still qualify, but the same seed now keeps only 2 of 10 (11:21500001 and 13:71000001). No fits have been run on null windows, so either choice is outcome-blind. Re-running needs 6 UKB tiles not on disk (~7 GB, public Broad S3, checksummed). Which?
Carter reply (verbatim, selected option): A: Re-run the selection on the production inputs (Recommended)
```

- **Scope (plan 15.7h, review F9).**
  - `select_null_windows.py` runs on the 8 production inputs (sha256 checked against `sumstats_r4_sha256.tsv` by
    `path`) with the unchanged rule (window 250,000, pmax 1e-5, min_variants 200, n_select 10) and seed 20261021.
    The driver also accepts manifests keyed by `path`; no rule change.
  - The superseded selection (2,865 candidates, built on the unlifted asthma inputs and the original BMI file) is kept
    as `manifests/null_windows_selection.superseded-2026-10-21.tsv` and disclosed in DRAFT (l).
  - The 6 UKB tiles the new windows need are fetched from the public Broad S3 bucket with `fetch_tile`
    (ETag/MD5, Content-Length, magic bytes) and appended to `ukb337k_tiles_sha256.tsv`.
  - `regions_r4.csv` is re-emitted; the NC_NULL catalogs and the 5 EUR panel sets are rebuilt for the changed
    windows only and their rows re-pinned; NC_NULL fit eligibility is re-measured (no fitting).
- **Not authorized:** a change of rule or seed, any fit or colocalization on a null window, catalogs or panels of any
  other region, Track B paths, `decision_rules.yaml` (stays `locked: false`), n_regions_min, OSF posting, a push.
- Lifts nothing under D-28.

## 2026-11-20 — DEC-2026-11-20-ta-r4-proxy-asthma-refit-keep-n-regions-min-7: n_regions_min stays 7; the region-contribution proxy is re-measured with exact purity over all 5 EUR traits, asthma on 20 pre-lock pilot fits (Carter, Q-NREG A+D, Q-PROXY, Q-PROXYA B, Q-PROXYB A)

- **Decider:** Carter, 2026-11-20, replies saved verbatim (gate_reply.py Q-PROXY, Q-PROXYA, Q-PROXYB and Q-NREG passed
  in 15.7h2):
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-PROXY-reply-2026-11-20.txt` (sha256
  `f07eece8e40ba0c5e43ac024a21c5fd4b89a00f54bb7b6ef1e5db98a4829bcdf`)
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-PROXYA-reply-2026-11-20.txt` (sha256
  `6597d02e356f41f8c89fd11716277eefa0317a4308338d14371f614ba49908c5`)
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-PROXYB-reply-2026-11-20.txt` (sha256
  `651c901c7a28462b686ca738c7f33e3f3a2f14a3a95412899a08deb112826f80`)
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-NREG-reply-2026-11-20.txt` (sha256
  `2ca9b987cce73317a294db4b024879800d7b5d2dade7d2d49410606fcc05ce18`)

```text
Question Q-NREG (2026-11-20): n_regions_min decision brief: A keep 7 (recommended), B lower to 5 or 3, C add confirmatory regions for A2, D re-measure the proxy after 15.7 before the lock (recommended alongside A).
Carter reply (verbatim): yes, A and add D to 15.7j and keep 7
```

```text
Question Q-PROXY (2026-11-20): n_regions_min brief (option D): re-measure the region-contribution proxy after the 15.7 fixes and before the lock? It would use exact purity (15.7f) and the corrected asthma inputs. This is read-only and outcome-blind, the same kind of run as the existing proxy, and it tells you whether the A2_identity 'likely 3 of 10' concern is real. n_regions_min stays 7.
Carter reply (verbatim, selected option): Add to 15.7j (Recommended)
```

```text
Question Q-PROXYA (2026-11-20): Correction: when I asked Q-PROXY, I said the proxy re-run would use the corrected asthma inputs. That was wrong. The existing repro fits read the superseded asthma file, so the re-run can only add exact purity, computed after the fact from the stored fits with no refits. Including asthma would need 20 new pilot fits (asthma × 10 regions × 2 repro arms, up to ~40 min and 27–48 GB each). Those would also make the '146' in your F15 paragraph wrong. What should 15.7j do?
Carter reply (verbatim, selected option): B: Run the 20 asthma fits
```

```text
Question Q-PROXYB (2026-11-20): 15.7h2: the repro arms apply the 16,000-variant cap BEFORE panel restriction, and corrected asthma EUR is over 16,000 rows in 6 of the 10 confirmatory windows (PYHIN1 41,040; BMI_5q13_3 39,606; SLC2A9 27,374; 9p21 22,998; APOE 20,472; CXADR 16,519). So up to 12 of your 20 asthma fits will stop before fitting and count as 'unknown'; asthma would add a credible-set state at only about 4 regions (FTO, MC4R, SH2B3, APOL1). The other 80 proxy fits used the same cap rule (9 of them early-exited). How do you want to proceed?
Carter reply (verbatim, selected option): A: Run as planned (Recommended)
```

- **Scope (plan 15.7h2, n_regions_min option D).**
  - n_regions_min stays 7 (Q-NREG A): `measure_fit_eligibility.N_REGIONS_MIN == 7`; `decision_rules.yaml` unchanged.
  - Q-PROXY named 15.7j; Q-PROXYA B moved the work into 15.7h2, before 15.7i, so the F15 recount sees the new fits.
  - 20 asthma fits (asthma × EUR × the 10 confirmatory regions × {repro_routeC, repro_k2d_routeC}) on the corrected
    asthma EUR file, each with its arm's `commands.fit_command` argv except `--sumstats` and `--output`, written under
    `data/r4/measure_asthma_fix/fits/proxy_asthma_<arm>/`. They are **pre-lock pilot fits**: never under
    `data/r4/results`, never a lock input, no colocalization; sha256-manifested; 15.7i recounts and discloses them.
  - The proxy is re-measured over all 5 EUR traits with exact purity, recomputed after the fact from the stored fits
    (15.7f's rule); it is read-only with respect to production, outcome-blind and never a lock input.
- **Not authorized:** production fits or the fire script, re-running the existing 4-trait repro fits, any
  colocalization, writing under `data/r4/results`, changing n_regions_min or `decision_rules.yaml` (stays
  `locked: false`), OSF posting, a push.
- Lifts nothing under D-28.

## 2026-11-21 — DEC-2026-11-21-ta-r4-proxy-exact-purity-scored-matrix: the proxy's exact purity is recomputed on the matrix each fit was scored on (Carter, Q-PURITY A)

- **Decider:** Carter, 2026-11-21, reply saved verbatim (committed in d2b01ee1; Q-PURITY gate passed in 15.7h2:
  ls-files, diff --quiet HEAD, sha256, last line):
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7h2-purity-matrix-reply-2026-11-21.txt` (sha256
  `bf5185dc954e8eb9f246fbddccdedb057908c2b8635ab4aa68b968fdd8f614a6`):

```text
Question (2026-11-21): 15.7h2 stopped before running any fits. A premise in its plan is false: a fit that doesn't converge keeps the run scored on regularised LD (R + 1e-4·I), so its stored purities are the panel value ÷ (1+1e-4). That breaks the plan's exact-match purity check on 6 existing repro fits. The fit output doesn't record which run was kept. How should the check work?

Options offered:
A: use the scored matrix (Recommended) — Recompute each fit's purity on the matrix it was scored on: panel R for converged fits, cov2cor(R + eps·I) for regularised or non-converged ones. If the regularised matrix doesn't match (a regularised run that errored and was replaced by the unregularised retry), try panel R. Record which matrix matched for each fit; STOP if neither matches to 1e-12.
B: panel R + ratio check
C: exempt non-converged

Carter reply (verbatim, selected option): A: use the scored matrix (Recommended)
```

- **False premise (plan 15.7h2 as at d1498dff).** The exact-purity must-have said "so only n_purity differs from fit
  time." and checked one matrix per fit: "Identity checks first, per fit: the 95% sets recomputed from alpha equal the
  stored sets, and for stored sets of ≤ 100 members the recomputed purity equals the stored min.abs.corr within 1e-12;
  either failing → STOP". Under POLICY_REPRO (max_iter_primary = max_iter_retry = 100) a non_converged fit keeps fit3,
  scored by susieR 0.14.2 on cov2cor of regularize_ld(R_fit, eps) (run_susie_rss.R:25-27, :51-64); on 6 sets of 5
  EUR repro_routeC non_converged fits stored / panel purity = 0.9999000100 = 1/(1+eps)
  (data/r4/tmp/w3f/q157/g157h2/probe_regularized_purity{,_all}.txt). The run stopped before any code or fit.
- **Rule (plan 15.7h2 revised at 947a7b4a).** Candidates per fit, in order: identity_fallback → identity only;
  converged_primary / converged_max_iter → R_fit only; converged_regularized → C_reg = cov2cor(sym(R_fit + eps·I))
  only; non_converged → C_reg, then R_fit only if C_reg fails (labelled panel_fallback: fit3 errored, fit2 kept). The
  first candidate passing the per-component identity check (stored sets via sets$cs_index equal the recomputed
  coverage sets; stored sets of ≤ 100 members match stored min.abs.corr within 1e-12; included non-stored components of
  ≤ 100 members have purity < 0.5; > 100-member components exempt) is the scored matrix, recorded per fit; none
  passing → STOP. eps = POLICY_REPRO susie.ld_regularization_eps read from the YAML (absent → STOP); coverage =
  fit$sets$requested_coverage asserted equal to the --credible-set value (config/pipeline.yaml finemap.credible_set);
  tolerance 1e-12. A non-discriminating fit whose count differs on the other candidate → STOP.
- **Not authorized:** as DEC-2026-11-20-ta-r4-proxy-asthma-refit-keep-n-regions-min-7 (no production fit, no
  colocalization, nothing under data/r4/results, n_regions_min stays 7, decision_rules.yaml stays locked: false, no OSF
  posting, no push).
- Lifts nothing under D-28.

## 2026-11-21 — DEC-2026-11-21-ta-r4-proxy-k2d-identity-and-56g: k2d pilot fits at --mem=56G with a 90%-of-allocation MaxRSS gate; identity-LD fits skip panel-row mapping (Carter, Q-MEMK2D 1 and 2 A)

- **Decider:** Carter, 2026-11-21, replies saved verbatim (committed with this DEC; Q-MEMK2D gate passed in 15.7h2:
  sha256, line 3, line 7):
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7h2-mem-and-k2d-mapping-reply-2026-11-21.txt` (sha256
  `c2783c9b526f29be6a9d576ae89a10e83b8b4bc595e0d5e7b7f153d1acf1030c`):

```text
Question 1 (2026-11-21): 15.7h2 stop 1: one of the 2 sample pilot fits (k2d asthma APOE_19q13) peaked at 40.6 GiB (about 43.6 GB), above the plan's 40 GB memory limit. It completed in 51 min within its 48G allocation. 12 fits remain to run; at most 6 are k2d fits of this size, about 5.4 h in total. How should the memory limit be handled?

Carter reply (verbatim, selected option): Raise to 56G (Recommended)

Question 2 (2026-11-21): 15.7h2 stop 2: in the read-only dry run, 22 of 34 k2d fits came out 'unmapped'. The k2d identity panels list each variant twice (e.g. 16:53800200 and rs9940278), so the unique-row lookup fails. k2d's LD is the identity matrix, so the mapping can't change any purity, but 'unmapped' turns those fits' counts into 'unknown' and collapses the A2_identity proxy (likely 3 / unknown 2 / unlikely 5 → likely 1 / unknown 8 / unlikely 1). What should the rule be?

Carter reply (verbatim, selected option): A: skip mapping (Recommended)
```

- **Memory (Q-MEMK2D 1).** repro_k2d_routeC pilot fits run at `--mem=56G`; repro_routeC stays at `--mem=48G`. The cost
  gate becomes: any fit's MaxRSS over 90% of its own allocation (48G → 45,298,483 KiB; 56G → 52,848,230 KiB) → STOP.
  Measured: the k2d sample asthma.EUR.APOE_19q13 (Slurm 2026078, --mem=48G) peaked at MaxRSS 42,565,388 KiB (40.6 GiB,
  43.6 GB) in 50:45, over the earlier 40 GB gate; the routeC sample peaked at 9.1 GiB in 3:17. Both samples are kept.
  Question 1 says "12 fits remain to run; at most 6 are k2d"; after the 2 samples, 10 fits remain, 5 of them k2d (plus
  8 early exits). The overstatement is in the conservative direction; the decision stands and the reply file is not
  edited.
- **Identity panels (Q-MEMK2D 2 A).** Xcorr is the identity iff the fit's JSON records it: ld_status identity or
  ld_missing, ld_overlap_zero_fallback TRUE, or convergence_status containing identity_fallback. The recorded LD
  identity (ld_status / ld_overlap_zero_fallback) must agree with the declared panel's `use_identity && is.null(R)`;
  disagreement → STOP. identity_fallback is identity without that cross-check. For an identity Xcorr panel-row mapping
  is skipped: R_fit = I(n), the only candidate is the identity (its per-component identity check still runs) and
  scored_matrix = identity. Measured: 22 of 34 repro_k2d_routeC rows came back unmapped in the read-only dry run (Slurm
  2026120), because the k2d identity panels list two rows per allele key (e.g. 16:53800200 and rs9940278).
- This extends DEC-2026-11-21-ta-r4-proxy-exact-purity-scored-matrix's "identity_fallback → identity only" clause
  (f1f17bef) to fits whose JSON records identity LD, with the recorded-vs-panel cross-check.
- **Not authorized:** as DEC-2026-11-20-ta-r4-proxy-asthma-refit-keep-n-regions-min-7.
- Lifts nothing under D-28.

## 2026-11-22 — DEC-2026-11-22-ta-r4-proxy-drop-asthma-build-mix: asthma stays excluded from the region-contribution proxy; the 20 pilot commands are kept as disclosed pre-lock pilot fits only (Carter, Q-DROPASTHMA)

- **Decider:** Carter, 2026-11-22, reply saved verbatim (committed with this DEC; Q-DROPASTHMA gate passed in 15.7h2:
  sha256, last line):
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7h2-drop-asthma-reply-2026-11-22.txt` (sha256
  `072f52793cbc0672bc2261fb34aed17d8bd3212f0df9ebe08f2be71c9a0bb402`):

```text
Question (2026-11-22): 15.7h2 stop B — the 12 corrected-asthma pilot fits mix two builds (window chosen in the corrected GRCh37 frame; positions overwritten from the legacy catalog, which carries the old mislabelled GRCh38 asthma positions). Options discussed: drop asthma from the region-contribution proxy and disclose (recommended); rebuild the legacy catalog in GRCh37 and refit; use as-is, disclosed. Also offered: check whether the production r4 catalog is GRCh37 for asthma.

Carter reply (verbatim): yes, drop asthma and check the production catalog
```

- **Narrows Q-PROXYA B** ("Run the 20 asthma fits", DEC-2026-11-20-ta-r4-proxy-asthma-refit-keep-n-regions-min-7): the
  20 pilot commands ran (12 fits, 8 early exits; Slurm 2026078, 2036650, 2036651), but their use in the proxy is
  withdrawn. They are kept and sha256-manifested as pre-lock pilot fits, never a proxy or lock input; 15.7i counts and
  discloses the 12 fits (24 files).
- **Reason.** The legacy catalog (data/r4/ld/variants_legacy) carries the superseded GRCh38 asthma positions, so a
  corrected-asthma fit through the legacy route mixes builds: run_susie_rss.R windows the sumstats on their own (GRCh37)
  positions, then joins variants_legacy by SNP_ID and overwrites CHR/POS (run_susie_rss.R:913-918);
  config/ta_r4/data_sources.yaml:66 records the legacy route's input as the GRCh38 file;
  data/r4/tmp/w3f/q157/g157h2/coordinate_frames.txt (sha256 652b5d7c…f3ab).
- **Build check (Slurm 2039532),** data/r4/tmp/w3f/q157/g157h2/buildcheck/build_check.tsv (sha256
  651163d3d44bd35aaf9fa640608bcc58d685c092c18e7841a6ee3ceeba32a63e), committed as manifests/w3f_157h2_build_check.tsv:
  in all 31 regions the production catalog variants_r4 is at the GRCh37 positions of the production
  asthma.EUR.grch37_lifted_strand file, so the production arms are unaffected; variants_legacy is in the GRCh38 frame.
- **Proxy.** The recorded proxy is the exact-purity run with asthma excluded (no --asthma-fit-root); it must equal the
  69 non-asthma rows of job 2037096 in every column. A fit with unmapped coverage-set members is labelled unmapped,
  counted unknown and listed.
- **Not authorized:** as DEC-2026-11-20-ta-r4-proxy-asthma-refit-keep-n-regions-min-7; no rebuild of the legacy
  catalog, no refit.
- Lifts nothing under D-28.

## 2026-11-22 — DEC-2026-11-20-ta-r4-prelock-pilot-fit-disclosure: the DRAFT discloses every pre-lock pilot fit with a sha256 manifest, in the wording Carter approved (Carter, Q-F15 A and Q-F15W)

- **Decider:** Carter, 2026-11-20; replies saved verbatim (gates passed in 15.7i: gate_reply.py label + sha256;
  data/r4/tmp/w3f/q157/gate_15_7i.txt, with wrong-sha / wrong-label / wrong-v2-sha negative controls RED).
- Q-F15, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15-reply-2026-11-20.txt` (sha256
  `aaff9960248a711c4d2e5c7b4fd77ad24a84c784fe25c1a673c4646d50895877`):

```text
Question Q-F15 (2026-11-20): The DRAFT says the lock comes 'before any production fit exists', but 146 corrected-input pilot fits exist outside the production directories (plus 17 kernel-experiment runs). They were inspected, never colocalized. 15.7f will also recompute exact purity on 109 of their credible-set components, to measure the F2 subsampling. How should the DRAFT disclose this?
Carter reply (verbatim, selected option): A: Full disclosure + manifest (Recommended)
```

- Q-F15W, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15W-reply-2026-11-20.txt` (sha256
  `5bd31c68a69f2adf34a10aa363017ec02b3804506d4138cc55ba69a763ffef05`):

```text
Question Q-F15W (2026-11-20): The F15 paragraph you approved says the purity 'of their credible-set components was also recomputed exactly'. 'Their' could be read as all 146 pilot fits, but the measurement covers only the 20 production-panel fits (109 components). Fix the wording?
Carter reply (verbatim, selected option): Clarify to the 20 fits (Recommended)
```

- F15 wording v2, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15-wording-as-approved-v2-2026-11-20.txt` (sha256
  `65c3851d21ee0cc0b044c9ee4c4d413dd3eb1c95423ea4d861c12792198b243b`; v1 superseded):

```text
**Pre-lock pilot fits.** While the asthma inputs were being
corrected (c), 146 fits were run outside the production result
directories: 20 with the production 1000 Genomes EUR panel and
L = 10 (the five EUR traits at APOL1_22q12, FTO_16q12,
MC4R_18q21 and SH2B3_12q24, on the variant catalog of that
time), 18 of the same kind on the earlier catalog, and 108
reproduction-route fits; and 17 runs of one reproduction fit
for the numerical-kernel experiment in (k). For these, run
status, LD overlap, allele classes and the number and size of
purity-filtered credible sets were inspected: 7 of the 20
production-panel fits have at least one set (asthma at
FTO_16q12; BMI at FTO_16q12, MC4R_18q21 and SH2B3_12q24;
hypertension and stroke at SH2B3_12q24; type 2 diabetes at
FTO_16q12). To measure the purity subsampling in (k), the
purity of the 109 credible-set components of the 20 production-panel fits was also recomputed
exactly (manifests/purity_flip_measurement.tsv). No
colocalization was run on any pilot fit. Every production fit
is run after the lock. The pilot fits are listed with
checksums in manifests/prelock_pilot_fits.tsv.
```

- **Rule.** v2 is inserted only if every value in it equals a recount from disk. 15.7h2 added 20 asthma pilot
  outputs (12 fits, 8 early exits; DEC-2026-11-22-ta-r4-proxy-drop-asthma-build-mix), so a differing recount stops
  15.7i at a human-action checkpoint for Carter to approve a v3 paragraph; nothing is written to the DRAFT before that.
- **Re-approval (15.7i Task 2).** The recount differed from v2 (data/r4/tmp/w3f/q157/pilot_recount.txt: 146 → 166 pilot
  fits, 108 → 128 reproduction-route fits, 39 of the 128 stopped before fitting = 31 + 8). Gates passed
  (data/r4/tmp/w3f/q157/gate_15_7i_v3.txt; plan label, wrong-sha and wrong-v3-sha controls RED).
- Q-F15V3, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15V3-reply-2026-11-24.txt` (sha256
  `d195a0a43fbdc54ad24c030887f07108e295ed94e4d673cdca7983ae2da4e049`):

```text
Question Q-F15V3 (2026-11-24): The recount gives 166 pre-lock pilot fits (was 146) and 128 reproduction-route fits (was 108), because 15.7h2 added 20 asthma repro fits. Those 20 were withdrawn from the proxy after Q-DROPASTHMA, so the plan's template wording would have been false; the executor redrafted it. One more gap: v2 never said that 31 of the original 108 repro fits stopped before fitting (24 too_many_variants, 7 no_variants). Which paragraph goes into DRAFT (h)? Use the preview to compare the two versions.
Carter reply (verbatim, selected option): v3 + all early exits (Recommended)
```

- F15 wording v3 (supersedes v2; this is the paragraph inserted in DRAFT (h)), `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7-Q-F15-wording-as-approved-v3-2026-11-24.txt` (sha256
  `67cb9a11142b806478694f5dc43c14d69e30ab7f545c61b6021d401f2f4c83a1`):

```text
**Pre-lock pilot fits.** While the asthma inputs were being
corrected (c) and afterwards, 166 fits were run outside the
production result directories: 20 with the production 1000
Genomes EUR panel and L = 10 (the five EUR traits at
APOL1_22q12, FTO_16q12, MC4R_18q21 and SH2B3_12q24, on the
variant catalog of that time), 18 of the same kind on the
earlier catalog, and 128 reproduction-route fits; and 17 runs
of one reproduction fit for the numerical-kernel experiment in
(k); 39 of the 128 reproduction-route fits stopped before
fitting (more than 16,000 variants, or no variants). For
these, run status, LD overlap, allele classes and the number
and size of purity-filtered credible sets were inspected: 7 of
the 20 production-panel fits have at least one set (asthma at
FTO_16q12; BMI at FTO_16q12, MC4R_18q21 and SH2B3_12q24;
hypertension and stroke at SH2B3_12q24; type 2 diabetes at
FTO_16q12). To measure the purity subsampling in (k), the
purity of the 109 credible-set components of the 20
production-panel fits was also recomputed exactly
(manifests/purity_flip_measurement.tsv). 20 of the
reproduction-route fits are of asthma on the corrected inputs
(10 regions × 2 reproduction routes), run after the floor was
fixed at 7 regions to measure the region-contribution proxy
for the confirmatory region floor; 8 of them are among the 39
that stopped before fitting. The earlier catalog that route
reads carries the superseded asthma positions, so these fits
mix genome builds, and they were withdrawn from that proxy
(manifests/w3f_region_contribution_proxy.tsv), which uses the
other four EUR traits only; for it the purity of the credible
sets of 69 existing reproduction-route fits of those traits
was recomputed exactly after fitting, without refitting. No
colocalization was run on any pilot fit. Every production fit
is run after the lock. The pilot fits are listed with
checksums in manifests/prelock_pilot_fits.tsv.
```

- **Not authorized:** no production fit, no OSF posting, no W4a-T3 lock; n_regions_min stays 7. Lifts nothing under D-28.

## 2026-11-25 — DEC-2026-11-24-ta-r4-w3f-15-8-open-items: the 15.7j re-review's open items R2–R7 and the Q-F3N premise are closed by plans 15.8a–15.8f as Carter chose (Carter, Q-157J, Q-158DIG, Q-158R6S, Q-158E7R, Q-F3NL, Q-158R7)

- **Decider:** Carter, 2026-11-24 (Q-157J) and 2026-11-25 (the other five); replies saved verbatim and gated in 15.8a
  through byte-identical staging copies (data/r4/tmp/w3f/q158/gate_157j.sh, gate_158.sh; output gate_15_8a.txt;
  negative controls gate_nc_15_8a.txt: one byte changed in a copy, and the Q-157J free text with one space in
  "pin  libopenblas", each exit 2).
- Q-157J, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7j-open-items-reply-2026-11-24.txt` (sha256
  `805afcd812902605dd9797d63c15fb201eae1fd2870db348182c1d38a640503e`): R2 → 15.8a; R3 → 15.8d; R4 → 15.8c; R5 + R7 → 15.8e; R6 → 15.8b.

```text
Question Q-157J (2026-11-24): 15.7j brief-blind re-review OPEN items R2 (collector drops unaudited), R3 (E7 count definitions), R4 (QTL posteriors rounded to 4 decimals before thresholds), R5 (multi-key member refusal not fatal), R6 (BLAS library not pinned/checked), R7 (chronology wording). How should each be handled?
Carter reply (verbatim): continue with your recomendations for the open items R4, R6: pin  libopenblas, R2: measured and audited, R3: yes it should be counted, R5 and R7: go with recommendation
```

- Q-158DIG, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158DIG-reply-2026-11-25.txt` (sha256
  `ea8fe4cdaf4bbcf802d65e68c75e66d3b095777f0e518e9ed57c088d3246ceb4`): R4 → 15.8c (exact round-trip for every r4 thresholded writer).

```text
Question Q-158DIG (2026-11-25): Q-158DIG (R4): I recommended 'full precision (digits = NA)'. That was wrong too: in jsonlite, digits = NA means 15 significant digits, not full precision. 0.79999999999999993 is written as 0.8, and only 8.1% of random doubles round-trip; I(17) round-trips 100%. The r4 GWAS pair JSON and the simulation posterior table have the same 15-digit limit, and both feed thresholds. Which fix?
Carter reply (verbatim, selected option): A: Exact round-trip everywhere r4 thresholds (Recommended)
```

- Q-158R6S, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158R6S-reply-2026-11-25.txt` (sha256
  `7b3d1045f770bdea49123a85d58866501a46dbe62b0d9ddf5f9ac6bf36875b2d`): R6 → 15.8b (libopenblas pinned in envs/r_coloc.yml only).

```text
Question Q-158R6S (2026-11-25): R6 reaches Track B: envs/r_coloc.yml is shared with Track B and m3. Pinning libopenblas there changes their env hash, so their next run rebuilds the env from the r4 pin file. The jobs already load 0.3.34, so the version shouldn't change. Also, the guard checks the BLAS pin in every gated r4 job env; python_stats, plink and qtl_processing are unpinned but currently 0.3.34, so the guard fails closed if any of them drifts. Proceed?
Carter reply (verbatim, selected option): Proceed, pin r_coloc only (Recommended)
```

- Q-158E7R, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158E7R-reply-2026-11-25.txt` (sha256
  `43a4d89900c7225576a9edef1980716db999ca8c3193694305fca2c42376bd09`): E7 matched-rounding column → 15.8c2.

```text
Question Q-158E7R (2026-11-25): E7 QTL tiers will mix in rounding: under R4, QTL_A3 posteriors become exact, while QTL_legacy keeps 4-decimal posteriors, matching the earlier pipeline. So E7's qtl_tier 'changed' partly reflects rounding, the same kind of problem as R3. The plan only discloses this. What do you want?
Carter reply (verbatim, selected option): Add a matched-rounding column (Recommended)
```

- Q-F3NL, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-F3NL-reply-2026-11-25.txt` (sha256
  `9b4c0bb009e5262c38262da953e2a009b8c1859447bbb0975a24c68c9162b6a1`): QTL_legacy keeps the earlier NaN GWAS PP.H4 rule → 15.8c2.

```text
Question Q-F3NL (2026-11-25): Q-F3N again: my earlier question was wrong. I told you E7's frozen comparator QTL_legacy 'does not get the flag'. In the code it does: tiers_argv always passes --nan-gwas-below-threshold, and r4_qtl_tiers runs for every R4 QTL arm, QTL_legacy included. So QTL_legacy's tiers also treat a NaN GWAS PP.H4 as below_threshold. What should QTL_legacy do?
Carter reply (verbatim, selected option): Keep legacy rule for QTL_legacy (Recommended)
```

- Q-158R7, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158R7-reply-2026-11-25.txt` (sha256
  `a9a6866eb9c4b518c7a98206273ddd55fe0cbd4e2e49c1b3d7264d2f69a261b8`): R7 Purpose wording → 15.8e.

```text
Question Q-158R7 (2026-11-25): R7 (15.8e): the planner wrote the Purpose wording you approved under 'go with recommendation', and it will go into public text. It removes '(the pre-lock pilot fits are listed in (h))' and adds the sentence shown in the preview after the 'before any production-arm fit exists' sentence. Approve it?
Carter reply (verbatim, selected option): Approve as written (Recommended)
```

- **Mapping.** R2 (collector drops) → 15.8a; R6 (BLAS pin) → 15.8b (Q-158R6S); R4 (QTL/JSON precision) → 15.8c
  (Q-158DIG); E7 matched rounding + QTL_legacy NaN rule → 15.8c2 (Q-158E7R, Q-F3NL); R3 (E7 count definitions) →
  15.8d; R5 (multi-key fatal) + R7 (chronology wording) → 15.8e (Q-158R7); brief-blind review and close → 15.8f.
- **Not authorized:** no production fit, no OSF posting, no W4a-T3 lock; decision_rules.yaml stays locked: false;
  n_regions_min stays 7; no re-pin to make a check pass. Lifts nothing under D-28.
- **R2 outcome (15.8a, 2026-11-25).** The collector replay audit (manifests/catalog_collector_drops.tsv) found
  162,724 dropped rows with real alleles whose allele key is not in the final r4 catalog (67,626 distinct keys;
  65,753 of them have the swapped key in the catalog), so 15.8a stopped at Task 2. The orchestrator then measured
  (read-only, Slurm 2092423) that the fit's catalog join (run_susie_rss.R allele_key branch) is exact on
  CHR,POS,REF,ALT with nomatch=0, so a sumstats row written in the other orientation than the catalog's is dropped
  from that trait's fit; share of rows dropped over the 31 r4 regions: hypertension EUR 33.5%, stroke EUR 33.6%,
  stroke AFR 29.4%, t2d AFR 21.9%, asthma AFR 1.5%, asthma EUR 0.6%, bmi EUR 0%, t2d EUR 0%; exact + both ==
  joined_rows in 105/105 fits of the 21 regions unchanged since 15.5a (the 8 NC_NULL windows re-selected in 15.7h
  are the only mismatches). Measurement: data/r4/tmp/w3f/q158/orient_by_fit.tsv (sha256
  `b154b0fa789c997e4f3ba2497bdfef6a7a0b8f50d8b8cfe6ffe7b9d2fa05c4f1`), script data/r4/tmp/w3f/q158/measure_orient.py
  (sha256 `6d41729163fd63b1661460b354636d2cf94e817c094405453b0c66d57b1a347e`).
- Q-158R2, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158R2-reply-2026-11-25.txt` (sha256
  `4183859f21ffe016b3384043a352a5363def84ab4b9820b410d865508d19bacb`; gated in 15.8a through a staging copy, data/r4/tmp/w3f/q158/gate_158r2.sh,
  gate_158r2_15_8a.txt; one-byte-changed copy, wrong question text and label A each exit 2):

```text
Question Q-158R2 (2026-11-25): Q-158R2 (revised after a measurement). The fit's catalog join (run_susie_rss.R) is exact on CHR:POS:REF:ALT. The catalog kept each variant in the orientation of the first trait file that had it, and the other trait files write many variants the other way round, so the join silently drops those rows. Measured over the 31 r4 regions (validated 105/105 against the fits' own join counts), the share of each trait's sumstats rows dropped this way is: hypertension EUR 33.5%, stroke EUR 33.6%, stroke AFR 29.4%, t2d AFR 21.9%, asthma AFR 1.5%, asthma EUR 0.6%, bmi EUR 0%, t2d EUR 0%. No production fit has run yet, but every hypertension, stroke and AFR t2d fit would lose about a fifth to a third of its variants. How should this be fixed?
Carter reply (verbatim, selected option): D: Harmonize r4 sumstats to one orientation (Recommended)
```

- **R2: audit done; the lost-key consequence is the orientation drop; fix = Carter D, plan 15.8a2.** 15.8a closes on
  its B path: the audit module, tests 1-6 and the manifest stay; no test 7; DRAFT (c) is not edited here (15.8a2
  harmonizes the r4 sumstats to one orientation, then rebuilds catalogs and panels downstream, and rewrites (c)).
  The review row R2 stays OPEN until 15.8a2.

## 2026-11-25 — DEC-2026-11-25-ta-r4-sumstats-orientation: the 8 r4 sumstats inputs are written in the r4 catalog's orientation, A/T and C/G SNPs flipped by allele key like any other SNP; catalogs unchanged (Carter, Q-158R2 D, Q-158OR A, Q-158PAL A)

- **Decider:** Carter, 2026-11-25; replies saved verbatim by the orchestrator and gated in 15.8a2 through
  byte-identical staging copies (data/r4/tmp/w3f/q158/gate_158r2.sh, gate_158a2.sh; negative controls
  a2/gate_nc_15_8a2.txt: one byte changed in a copy, one character changed in the question text, the question typed
  with its leading QID, a non-Recommended label, one sha256 character changed, each exit 2).
- Q-158R2, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158R2-reply-2026-11-25.txt` (sha256 `4183859f21ffe016b3384043a352a5363def84ab4b9820b410d865508d19bacb`): fix the exact-key orientation drop by harmonizing the r4 sumstats.

```text
Question Q-158R2 (2026-11-25): Q-158R2 (revised after a measurement). The fit's catalog join (run_susie_rss.R) is exact on CHR:POS:REF:ALT. The catalog kept each variant in the orientation of the first trait file that had it, and the other trait files write many variants the other way round, so the join silently drops those rows. Measured over the 31 r4 regions (validated 105/105 against the fits' own join counts), the share of each trait's sumstats rows dropped this way is: hypertension EUR 33.5%, stroke EUR 33.6%, stroke AFR 29.4%, t2d AFR 21.9%, asthma AFR 1.5%, asthma EUR 0.6%, bmi EUR 0%, t2d EUR 0%. No production fit has run yet, but every hypertension, stroke and AFR t2d fit would lose about a fifth to a third of its variants. How should this be fixed?
Carter reply (verbatim, selected option): D: Harmonize r4 sumstats to one orientation (Recommended)
```

- Q-158OR, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158OR-reply-2026-11-25.txt` (sha256 `b4a87020eb0ec2965b6239c7c37941dc10207854852e9e7dc555b4990ae6646a`): canonical orientation = the r4 catalog's.

```text
Question Q-158OR (2026-11-25): (15.8a2, which orientation). Measured: t2d EUR is written in GRCh37 reference orientation (REF equals the 1000 Genomes REF at 658 of 658 anchor SNPs) and asthma nearly so (653 of 658), but bmi, hypertension, stroke and t2d AFR put the effect allele in ALT (about half of anchors reversed). The r4 catalog took each variant's orientation from the first file that named it (mostly bmi for rsids, t2d EUR for chr:pos names), so it is a mix, and 45,383 variants appear in it twice, once each way, under two names. No LD panel is in one orientation either (the 1000G EUR panel has the reference allele as REF at 502 of 656 anchors; UK Biobank and the AFR VCF panels have their own order), and every step after the catalog join already accepts either orientation (panel joins match exact or swapped; coloc matches positions or unordered alleles and does not depend on the sign); only the catalog join is exact. A: flip each trait's rows to the catalog's orientation; catalogs and panels stay byte-identical (checked by rebuilding the catalogs from the flipped files), and each double-entered variant stays, each trait using the entry that matches it. B: flip every file and the catalogs to the GRCh37 reference allele; needs a pinned GRCh37 FASTA, rebuilds and re-pins all 31 catalogs, re-runs the 15.8a audit, and needs a rule for rows whose alleles do not include the reference base; apart from that rule the fits join the same variants either way. Which?
Carter reply (verbatim, selected option): A: Catalog orientation, catalogs unchanged (Recommended)
```

- Q-158PAL, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158PAL-reply-2026-11-25.txt` (sha256 `b5cde5c3f787a5c3bdd74c2863398898097183cf07bc85f429d9fbd8394fec13`): A/T and C/G SNPs flipped by allele key.

```text
Question Q-158PAL (2026-11-25): (15.8a2, A/T and C/G SNPs). Of the 159,969 rows to flip, 28,637 are A/T or C/G SNPs (2,387 with allele frequency 0.4-0.6), where a swap cannot be told apart from a strand flip. Every r4 step that uses an effect's sign already drops these SNPs: the fits' allele-aware panel join (all production arms), and through the fits the cross-panel purity and the QTL bridge. The only step that reads them, A1 on all variants, matches alleles as an unordered pair and uses coloc.abf, which does not depend on the sign. So no reported posterior depends on how they are oriented; the rule changes only the fits' join counters. A: flip them like any other SNP, by allele key (keeps every row; no swapped row is left). B: flip only when the allele frequency is outside 0.4-0.6 and agrees with an unflipped file of the same ancestry; drop the rest from the r4 files. C: drop every A/T or C/G row that would be flipped. Which?
Carter reply (verbatim, selected option): A: Flip by allele key like other SNPs (Recommended)
```

- **Decision.** Canonical orientation = the r4 catalog's (Q-158OR A): a sumstats row in an r4 region window whose
  normalized CHR:POS:REF:ALT key is absent from that region's catalog while the swapped key is present
  (swapped_only) is flipped (REF and ALT exchanged, BETA sign toggled, EAF := 1 − EAF); every other row is unchanged.
  A/T and C/G SNPs follow the same rule (Q-158PAL A). The oriented copies are written to
  data/r4/sumstats/<trait>.<anc>.r4_oriented.tsv.bgz (15.8a2) and pinned in manifests/sumstats_r4_sha256.tsv; the
  pinned inputs, the 31 r4 catalogs, the panels and Track B's data/processed files are not changed. This supersedes
  the 15.8a DEC's note that 15.8a2 would rebuild catalogs and panels: under Q-158OR A the catalogs stay
  byte-identical (15.8a3 proves it as a fixed point). Production consumers switch to the oriented copies in 15.8a3;
  the eligibility re-measurement and the DRAFT text follow in 15.8a4 (Q-158EL, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EL-reply-2026-11-25.txt`, sha256
  `f4ecd06606a6f9eb828b57a304da1663078e888494853818ba124ea3618b409c`, committed here and gated there). R2 stays OPEN until 15.8a4.
- **Not authorized:** no production fit, no OSF posting, no W4a-T3 lock; decision_rules.yaml stays locked: false;
  n_regions_min stays 7; no re-pin to make a check pass. Lifts nothing under D-28 (no frozen file is edited).
- Q-158EL, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EL-reply-2026-11-25.txt` (sha256 `f4ecd06606a6f9eb828b57a304da1663078e888494853818ba124ea3618b409c`): the 16,000-variant
  cap applies as pre-registered and the DRAFT counts are updated, conditional on the measured set equalling the
  estimate set; gated in 15.8a4 (gate_158a2.sh Q-158EL; negative controls a4/gate_nc_15_8a4.txt: one byte changed in
  a copy, another label, one sha256 character changed, the question typed with its leading QID, each exit 2).

```text
Question Q-158EL (2026-11-25): (15.8a4, the 16,000-variant cap). With the oriented inputs more rows reach the fits, and the pre-registered cap (16,000 variants after panel restriction; above it the fit is not run and its pair rows are method none) is re-measured. My estimate from the panels (not a fit; it reproduces the current pinned counts exactly): type 2 diabetes AFR x BMI_5q13_3 goes over the cap in AFR661_A3 (14,398 to about 16,966 variants), AFR661_A2 (the same variants) and AFR504_A3 (14,343 to about 16,841), so those 3 fits would not run and in each AFR arm the stroke x type 2 diabetes row of BMI_5q13_3 becomes method none (4 to 5 of 30 rows per arm); type 2 diabetes AFR x PYHIN1_1q23 rises to about 15,832 and 15,718, just under. All other measured fits stay under the cap; every EUR fit's eligibility is unchanged. If the re-measurement shows exactly this set, should the cap apply as pre-registered, with the counts updated in the DRAFT? A different set stops for you again.
Carter reply (verbatim, selected option): A: Apply the cap as pre-registered and update the counts (Recommended)
```

## 2026-11-26 — DEC-2026-11-26-ta-r4-blas-guard-r-coloc-rules-only: the job guard checks the libopenblas pin only in gated jobs of rules whose conda env is envs/r_coloc.yml; r4_qtl_aggregate and r4_qtl_tiers record that the BLAS was not checked (Carter, Q-158R6G A)

- **Decider:** Carter, 2026-11-26, answering the 15.8b Task 1 step 3 STOP ("a gated production rule has no conda
  env": r4_qtl_aggregate, r4_qtl_tiers). Gated in 15.8b Task 2 by its full file name (data/r4/tmp/w3f/q158/gate_158.sh
  Q-158R6G, `F[Q-158R6G]`, not a glob; record gate_15_8b_r6g.txt); negative controls gate_nc_15_8b.txt (one byte
  changed in the copy, another label, one sha256 character changed, the question with a leading QID added and with its
  leading QID dropped, each exit 2; the real gate rc 0 after).
- **The same decision, given twice.** The question was presented twice and Carter chose option A both times; both
  reply files are committed and quoted below verbatim (`cat`, then `cmp` of each fenced block with its file).
  - Decision record (gated): `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158R6G-reply-2026-11-26.txt`
    (sha256 `e766bbbd642280d55e7e176b5887be2b033b9ac65d219a66e102b86a995d8a24`), label
    `A: BLAS check only for r_coloc rules (Recommended)`.
  - Earlier presentation of the same question: `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158R6G-reply-2026-11-25.txt`
    (sha256 `1cdfc554367b6dbac915b12aba3b4693ddb30c6e021883a9c29593bb544b55fa`), label
    `A: check only r_coloc rules (Recommended)`; also passes gate_reply.py in its own staging copy (gate_15_8b_r6g.txt).
- **Mapping.** R6 → 15.8b. Narrows DEC-2026-11-24-ta-r4-w3f-15-8-open-items for the guard only: the BLAS check runs
  in gated jobs of rules whose conda directive is envs/r_coloc.yml (r4_run_finemap, r4_coloc_pair, r4_coloc_A1,
  r4_sim, r4_qtl_group); r4_qtl_aggregate and r4_qtl_tiers (no conda env; smoke_dev Python, no R) keep today's guard
  and their job record carries `checked.blas_pinned = "not_checked"` with a reason. The pin stays r_coloc only
  (Q-158R6S).
- **How the flag is set.** `commands.rule_gate` derives `--blas-pinned` from Snakemake's own record of each rule's
  conda directive (`workflow.get_rule(rule).conda_env` → `is_r_coloc_env`); no hand-kept rule list decides it. The
  measured partition (flagged: the five rules above; unflagged: aggregate, tiers) is pinned by
  tests.ta_r4.test_in_job_gate::test_gate_blas_flag_follows_each_rules_conda_directive.
- **Not authorized:** no production fit, no OSF posting, no W4a-T3 lock; decision_rules.yaml stays locked: false;
  n_regions_min stays 7; no re-pin to make a check pass. Lifts nothing under D-28 (no frozen file is edited).

```text
Question Q-158R6G (2026-11-26): Q-158R6G (15.8b stopped at its own check). Two gated production QTL rules, r4_qtl_aggregate and r4_qtl_tiers, have no conda env. They run in the Snakemake interpreter (smoke_dev Python 3.11; pandas uses pip numpy/scipy's own bundled OpenBLAS), and they load no R and no conda BLAS. The BLAS guard as planned requires the r_coloc pin and an Rscript in CONDA_PREFIX, so it would refuse every production run of these two rules. Or, if fired from a shell with r_coloc active, it would pass by checking a BLAS they never load. How should the guard treat them?
Carter reply (verbatim, selected option): A: BLAS check only for r_coloc rules (Recommended)
```

Earlier presentation (2026-11-25 file), same decision:

```text
Question Q-158R6G (2026-11-25): Plan 15.8b (pinning the OpenBLAS build that R uses for production fits) stopped at a checkpoint its own plan defines. Two gated QTL rules, r4_qtl_aggregate and r4_qtl_tiers, run the production job guard but have no conda env. They run plain Python under the Snakemake interpreter (smoke_dev, whose numpy/scipy ship their own OpenBLAS) and load no R. The new BLAS check as written requires the r_coloc env's libopenblas and Rscript. It would refuse every production run of these two rules, or pass by checking a BLAS they never load. How should the BLAS guard treat them?
Carter reply (verbatim, selected option): A: check only r_coloc rules (Recommended)
```

## 2026-11-26 — DEC-2026-11-26-ta-r4-draft-k-blas-wording: DRAFT (k) states the OpenBLAS pin for jobs in the R environment and the not_checked record of the QTL aggregation and tier jobs, in the wording Carter approved (Carter, Q-158KW)

- **Decider:** Carter, 2026-11-26. Gated in 15.8b Task 2 step 0 by its full file name (data/r4/tmp/w3f/q158/gate_158.sh
  Q-158KW, `F[Q-158KW]`; record gate_15_8b_kw.txt, which also re-runs gate_157j.sh, Q-158R6S and Q-158R6G, all rc 0);
  negative controls gate_nc_15_8b.txt (one byte changed in the copy, label `Other (free text)`, one sha256 character
  changed, the question with a leading `Q-158KW` added, each exit 2; the real three-QID gate rc 0 after). The gate
  records of the earlier plan version that DEC-2026-11-26-ta-r4-blas-guard-r-coloc-rules-only names are archived in
  data/r4/tmp/w3f/q158/b/prior_caa5e6e3/ (MANIFEST.txt); this run's re-gate is gate_15_8b_kw.txt.
- **Follows** DEC-2026-11-26-ta-r4-blas-guard-r-coloc-rules-only (Q-158R6G A); that entry is not edited.
- **Reply file:** `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158KW-reply-2026-11-26.txt`
  (sha256 `1f641dccebaae2f6539a9e563330546e2f6867767093011e12f574e2f378b99a`), label `Approve as written (Recommended)`.
- **Wording.** The approved replacement clause and new sentence go into DRAFT (k) exactly as 15.8b Task 5 step 1
  specifies, extracted from the reply file, never retyped. Any change to that wording is a new question to Carter.
  (The question says "for Task 4"; after the plan's reorder that step is Task 5 step 1; the text is unchanged.)
- **Not authorized:** no production fit, no OSF posting, no W4a-T3 lock; decision_rules.yaml stays locked: false;
  n_regions_min stays 7; no re-pin to make a check pass. Lifts nothing under D-28.

```text
Question Q-158KW (2026-11-26): Revising 15.8b for your answer A adds new public wording to the amendment's SuSiE policy paragraph, (k). Currently: "…each production job refuses to run on another CPU type, with `OPENBLAS_CORETYPE` set, or under a run configuration that differs from the committed configuration files…". Proposed: "…with `OPENBLAS_CORETYPE` set, with an OpenBLAS library other than version 0.3.34 in a job that runs in the R environment (the version is pinned there, with its exact package list), or under a run configuration that differs…", followed by a new sentence: "The QTL aggregation and tier jobs run no R; their job records state that the OpenBLAS library was not checked." Approve this wording for Task 4?
Carter reply (verbatim, selected option): Approve as written (Recommended)
```

## 2026-11-26 — DEC-2026-11-24-ta-r4-qtl-json-full-precision-flag: run_qtl_coloc.R gets an opt-in `--json-full-precision` flag for the r4 QTL arms; the r4 pair JSON and the simulation posteriors are written to exact round-trip (Carter, Q-157J R4, Q-158DIG A)

- **Decider:** Carter. Q-157J, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-7j-open-items-reply-2026-11-24.txt` (sha256 `805afcd812902605dd9797d63c15fb201eae1fd2870db348182c1d38a640503e`),
  the clause `continue with your recomendations for the open items R4`; Q-158DIG, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158DIG-reply-2026-11-25.txt` (sha256
  `ea8fe4cdaf4bbcf802d65e68c75e66d3b095777f0e518e9ed57c088d3246ceb4`), label
  `A: Exact round-trip everywhere r4 thresholds (Recommended)`. Both re-gated in 15.8c Task 1 step 0
  (data/r4/tmp/w3f/q158/gate_157j.sh and gate_158.sh Q-158DIG, rc 0; record gate_15_8c.txt). Both quoted below from
  the files by data/r4/tmp/w3f/q158/dec_15_8c.py and `cmp`ed against them.
- **Measured (15.8c Task 1, r_coloc job env, jsonlite 2.0.0, data.table 1.16.4; data/r4/tmp/w3f/q158/writers_15_8c.tsv,
  parsed in Python from R's `%a` values).** Of 10⁵ uniform doubles, jsonlite's default (4 decimals) round-trips 0%,
  `digits = NA`, fwrite and write.table 8.07%, `digits = I(17)` and `sprintf("%.17g")` 100%; 0.8 − 2⁻⁵³ round-trips
  only through the last two.
- **Scope (plan 15.8c).** run_qtl_coloc.R is not D-28 frozen but is shared with Track B, so the change is an opt-in
  flag, as in DEC-2026-11-20-ta-r4-qtl-exact-purity-flag. New option `--json-full-precision` (default `false`; any value
  but true/false stops). With `true` the four result writes pass `digits = I(17)`; with `false` each is the pre-15.8c
  call unchanged. `run_qtl_group_r4.qtl_command` passes `true` for QTL_A3 and QTL_A2 only, before `--qtl-orient`;
  QTL_legacy (the E7 comparator), Track B qtl_coloc.smk and sample_null_loci.py do not, and their output is
  byte-identical. run_coloc_pair_r4.R (r4-only) writes both result JSONs with `digits = I(17)`; simulate_coloc_r4.R
  writes pp_h0 … pp_h4_max and r2_causal with `sprintf("%.17g")` (NA stays NA). The other r4 writers are not
  thresholded (writers_15_8c.tsv) and are unchanged; run_susie_rss.R stays D-28 frozen.
- Lifts nothing under D-28. **Not authorized:** no production fit, no OSF posting, no W4a-T3 lock; decision_rules.yaml
  stays locked: false; n_regions_min stays 7; no re-pin to make a check pass.

```text
Question Q-157J (2026-11-24): 15.7j brief-blind re-review OPEN items R2 (collector drops unaudited), R3 (E7 count definitions), R4 (QTL posteriors rounded to 4 decimals before thresholds), R5 (multi-key member refusal not fatal), R6 (BLAS library not pinned/checked), R7 (chronology wording). How should each be handled?
Carter reply (verbatim): continue with your recomendations for the open items R4, R6: pin  libopenblas, R2: measured and audited, R3: yes it should be counted, R5 and R7: go with recommendation
```

```text
Question Q-158DIG (2026-11-25): Q-158DIG (R4): I recommended 'full precision (digits = NA)'. That was wrong too: in jsonlite, digits = NA means 15 significant digits, not full precision. 0.79999999999999993 is written as 0.8, and only 8.1% of random doubles round-trip; I(17) round-trips 100%. The r4 GWAS pair JSON and the simulation posterior table have the same 15-digit limit, and both feed thresholds. Which fix?
Carter reply (verbatim, selected option): A: Exact round-trip everywhere r4 thresholds (Recommended)
```

## 2026-11-26 — DEC-2026-11-25-ta-r4-qtl-legacy-nan-rule-and-e7-matched-rounding: QTL_legacy keeps the earlier NaN-GWAS rule (no --nan-gwas-below-threshold); E7 adds the QTL_A3 tier re-derived from 4-decimal posteriors (Carter, Q-F3NL, Q-158E7R)

- **Decider:** Carter. Q-F3NL, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-F3NL-reply-2026-11-25.txt` (sha256 `9b4c0bb009e5262c38262da953e2a009b8c1859447bbb0975a24c68c9162b6a1`),
  label `Keep legacy rule for QTL_legacy (Recommended)`; Q-158E7R, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158E7R-reply-2026-11-25.txt` (sha256
  `43a4d89900c7225576a9edef1980716db999ca8c3193694305fca2c42376bd09`), label
  `Add a matched-rounding column (Recommended)`. Both gated in 15.8c2 Task 1 step 0 (data/r4/tmp/w3f/q158/gate_157j.sh
  and gate_158.sh Q-F3NL Q-158E7R, rc 0; record gate_15_8c2.txt), quoted below from the files by
  data/r4/tmp/w3f/q158/dec_15_8c2.py and `cmp`ed against them.
- **Scope (plan 15.8c2).** `run_qtl_group_r4.QTL_ARMS` gains a per-arm `nan_gwas_below_threshold` key (True for QTL_A3
  and QTL_A2, False for QTL_legacy); `tiers_argv(qtl_arm, …)` appends `--nan-gwas-below-threshold` only when it is
  True, and the r4_qtl_tiers rule passes the wildcard arm. The argument order is otherwise unchanged. assign_tiers.py
  is not touched.
- **E7.** qtl_tier rows gain `fixed_value_qtl_4dp` (the QTL_A3 tier re-derived by assign_tiers.py with QTL_A3's own
  argv on a temporary copy of QTL_A3's qtl_coloc_summary_tierable.tsv whose PP.H0.abf … PP.H4.abf are rounded as
  jsonlite's default toJSON writes them, `estimands.round_like_jsonlite_default`) and `changed_qtl_4dp`
  (frozen_value != fixed_value_qtl_4dp). `changed` is unchanged. Other sections leave both empty; both are empty when
  QTL_A3's tierable summary is absent. The matched run writes only under a temporary directory.
- **W6 tripwire.** The 15.7g HANDOFF do_not string is kept; a new string supersedes it (render the QTL_legacy
  r4_qtl_tiers command and check it lacks the flag; record N from QTL_legacy's `NaN-GWAS groups: N` log line in E7's
  notes).
- Lifts nothing under D-28. **Not authorized:** no production fit, no OSF posting, no W4a-T3 lock; decision_rules.yaml
  stays locked: false; n_regions_min stays 7; no re-pin to make a check pass.

```text
Question Q-F3NL (2026-11-25): Q-F3N again: my earlier question was wrong. I told you E7's frozen comparator QTL_legacy 'does not get the flag'. In the code it does: tiers_argv always passes --nan-gwas-below-threshold, and r4_qtl_tiers runs for every R4 QTL arm, QTL_legacy included. So QTL_legacy's tiers also treat a NaN GWAS PP.H4 as below_threshold. What should QTL_legacy do?
Carter reply (verbatim, selected option): Keep legacy rule for QTL_legacy (Recommended)
```

```text
Question Q-158E7R (2026-11-25): E7 QTL tiers will mix in rounding: under R4, QTL_A3 posteriors become exact, while QTL_legacy keeps 4-decimal posteriors, matching the earlier pipeline. So E7's qtl_tier 'changed' partly reflects rounding, the same kind of problem as R3. The plan only discloses this. What do you want?
Carter reply (verbatim, selected option): Add a matched-rounding column (Recommended)
```

## 2026-11-26 — DEC-2026-11-26-ta-r4-asthma-eur-eaf-disclose-no-filter: asthma EUR rows stay flipped by allele key with no frequency filter; the EAF diagnostic is disclosed in DRAFT (c) after it is measured, in wording Carter approves (Carter, Q-158AEI, Q-158AEIM)

- **Decider:** Carter, 2026-11-26. Q-158AEI, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158AEI-reply-2026-11-26.txt`
  (sha256 `fa00fcb41adf4e9e5778e67e68ba6408a815a5a369795cdb5f96d539f37396ea`), label `Disclose, no filter (Recommended)`; its correction Q-158AEIM,
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158AEIM-reply-2026-11-26.txt` (sha256 `b2a13e9c8366d6296c42b50438188c34d1b5ce6e3aaebbe082628e1277c590e8`),
  label `Measure it first` (last line asserted with `tail -n 1`). Both gated in 15.8f Task 1 step 1 by full file name
  (data/r4/tmp/w3f/q158/gate_158.sh Q-158AEI Q-158AEIM, `F[]`; record gate_15_8f.txt); negative controls
  gate_nc_15_8f.txt (one byte changed in the copy, label `Other (free text)`, one sha256 character changed, each exit 2;
  the real gate rc 0 after). Both quoted below from the files by data/r4/tmp/w3f/q158/dec_15_8f.py and `cmp`ed against them.
- **Policy.** The flip rule stays by allele key, with no frequency filter (Q-158PAL A; unflipped rows are not filtered
  by EAF either). The asthma EUR EAF diagnostic is disclosed in DRAFT (c) after the reference measurement of plan 15.8f;
  the wording is Carter's decision at Q-158AEIW and is inserted only by 15.8g after approval.
- **Correction.** The Q-158AEI question's explanation, that the asthma EUR indels above 0.2 sit "at places where the
  GRCh38→GRCh37 lift changed the reference allele", was a planner's guess
  (ta-r4-W3f-sumstats-orientation-harmonize-PLAN.md:154-155), not a measurement; the lift script changes only positions
  and keeps the GRCh38 REF/ALT. Q-158AEIM corrects it and asks for the measurement first. Only the counts measured in
  15.8f may enter the sentence.
- **Not authorized:** no production fit, no OSF posting, no W4a-T3 lock; decision_rules.yaml stays locked: false;
  n_regions_min stays 7; no re-pin to make a check pass; no DRAFT edit in 15.8f. Lifts nothing under D-28.

```text
Question Q-158AEI (2026-11-26): Asthma EUR flipped rows (found in 15.8a2, recorded in 15.8a4). After orientation, asthma EUR's 225 flipped rows agree less well with an unflipped same-ancestry file on allele frequency than its other rows do: median |ΔEAF| 0.027 vs 0.005, and 19 of 225 above 0.2. 14 of those 19 are indels, at places where the GRCh38→GRCh37 lift changed the reference allele; SNVs alone look close to normal (5 above 0.2). Every other trait's flipped rows match its unflipped ones. The flip rule (your Q-158PAL A) goes by allele key and filters nothing by frequency. Do you want a rule for these?
Carter reply (verbatim, selected option): Disclose, no filter (Recommended)
```

```text
Question Q-158AEIM (2026-11-26): Correction to your Q-158AEI question (Nov 26). It said 14 of the 19 asthma EUR flipped rows above 0.2 are indels "at places where the GRCh38→GRCh37 lift changed the reference allele". The 14 indels were measured, but the lift explanation never was: it was a planner's guess, and the lift script only changes positions (it keeps the GRCh38 REF/ALT). Your choice to disclose with no filter still stands. How should the DRAFT (c) sentence handle the explanation?
Carter reply (verbatim, selected option): Measure it first
```

## 2026-11-27 — DEC-2026-11-27-ta-r4-asthma-eur-eaf-sentence-held: the filled DRAFT (c) asthma EUR EAF sentence is not inserted; 15.8g waits on the complement check 15.8f2 and a newly approved sentence (Carter, Q-158AEIW)

- **Decider:** Carter, 2026-11-27. Q-158AEIW, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158AEIW-reply-2026-11-27.txt`
  (sha256 `c06539ae941b756927a4567d7a522c67d73527796c7bf7af2fb454910e63ae2e`), label `Hold — do not insert` (last line asserted with `tail -n 1`). Gated in 15.8f2 Task 1
  step 1 by full file name (data/r4/tmp/w3f/q158/gate_158.sh Q-158AEIW, `F[]`; record gate_15_8f2.txt); negative
  controls gate_nc_15_8f2.txt (one byte changed in the copy, label `Approve as written`, one sha256 character changed,
  each exit 2; the real gate rc 0 after; a wrong expected tail line and a wrong table sha256 each fail). The two table
  sha256 values in its line 1 equal `sha256sum` of aeiw_crosstab_15_8f.tsv and aeiw_rows_15_8f.tsv and
  aeiw_tables_15_8f.sha256. Quoted below from the file by data/r4/tmp/w3f/q158/dec_15_8f2.py and `cmp`ed against it.
- **Measured (15.8f; lift_changed_ref true, read by dec_15_8f2.py from data/r4/tmp/w3f/q158/aeiw_crosstab_15_8f.tsv,
  sha256 `ce4a15cf6cadf7976c47a142f0c3573cff7e7d06b8b4a51be9875f7d0bb2b844`, re-checked):** flipped indels above 0.2: 0 of 14 (9 false, 5 undetermined); flipped indels at or below 0.2: 0 of 7; flipped SNVs above 0.2: 1 of 5; flipped SNVs at or below 0.2: 196 of 199; unflipped control: 0 of 4,525.
- **Relayed context (not in the reply file; not a measurement):** the orchestrator's hand check that 16 of the 19
  flipped rows above 0.2 (12 of the 14 indels) have |EAF + EAF_t2d − 1| < 0.1, and the 5:73331273 example (oriented
  asthma GA/G EAF 0.993201; t2d.EUR GA/G EAF 0.0151), are context for plan 15.8f2, which measures them key by key.
- **Consequence:** the 15.8f sentence (data/r4/tmp/w3f/q158/aeiw_sentence_15_8f.txt, sha256 `238768d4a3b2c5157ed128d4f4041b797ee893eefe0b8253f50546b7b736e776`) is
  withdrawn. Any later DRAFT (c) sentence is filled from 15.8f2's manifests (and any correction Carter orders at
  Q-158EAFC) and approved in its own question; 15.8g is held behind 15.8f2 and re-planned after that approval.
- **Not authorized:** no production fit, no OSF posting, no push, no W4a-T3 lock; decision_rules.yaml stays
  locked: false; n_regions_min stays 7; no re-pin to make a check pass; no DRAFT edit. Lifts nothing under D-28.

```text
Question Q-158AEIW (2026-11-27): DRAFT (c) asthma EUR EAF sentence, filled from the measurement you asked for in Q-158AEIM. Sentence: «As a diagnostic, not a filter: in asthma EUR the 225 rows flipped to the catalog's orientation agree less well in effect-allele frequency with the EUR type 2 diabetes file than its other rows (median |ΔEAF| 0.027 vs 0.005; 19 of 225 above 0.2, 14 of them indels). The file's REF allele matches the GRCh38 reference at 219 of the 225 (6 do not; 0 could not be checked against GRCh38); of the 15 matching rows above 0.2 the GRCh37 reference at the lifted position differs from that REF at 1, and of the 204 at or below 0.2 at 196 (5 matching rows could not be checked against the 1000 Genomes Phase 3 GRCh37 records). In a seeded sample of 4,525 of the file's unflipped rows (all 525 above 0.2 and up to 2,000 per allele class at or below it), the REF matches GRCh38 at 4,525 (0 do not; 0 could not be checked against GRCh38); of the 525 matching rows above 0.2 the GRCh37 reference differs at 0, and of the 4,000 at or below 0.2 at 0 (617 could not be checked against the GRCh37 records). Rows are flipped by allele key and no frequency filter is applied.». Insert this sentence? Tables: data/r4/tmp/w3f/q158/aeiw_crosstab_15_8f.tsv sha256 ce4a15cf6cadf7976c47a142f0c3573cff7e7d06b8b4a51be9875f7d0bb2b844; data/r4/tmp/w3f/q158/aeiw_rows_15_8f.tsv sha256 b21e4235dd6695baa9f07297e3a35172b9c0f229c02440cbc6efb8dee5aacc54
Carter reply (verbatim, selected option): Hold — do not insert
```

## 2026-11-27 — DEC-2026-11-27-ta-r4-eaf-complement-correction-planned: the complementary-frequency rows found in 15.8f2 are treated as a data defect; candidate allele-frequency QC rules applied to all 8 r4 sumstats inputs are measured in 15.8f3 and one is chosen at Q-158QC, then implemented in 15.8f4; no rule is applied before then (Carter, Q-158EAFC)

- **Decider:** Carter, 2026-11-27. Q-158EAFC, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-reply-2026-11-27.txt` (sha256 `290560519175a02fc0af28514d81a34cec72c8eb0b1d006d748f05236447ca7c`), label
  `Treat as a data defect: plan a correction` (last line asserted with `tail -n 1`). Gated in 15.8f3 Task 1 step 1 by
  full file name (data/r4/tmp/w3f/q158/gate_158.sh Q-158EAFC, `F[]`, question `sed`-copied from line 1); gate record data/r4/tmp/w3f/q158/gate_15_8f3.txt; negative controls data/r4/tmp/w3f/q158/gate_nc_15_8f3.txt (one byte changed in the staged copy, label `Hold`, one sha256 character changed: each exit 2; the real gate rc 0 after); a
  wrong expected tail line and a wrong table sha256 each fail. The two table sha256 values in its line 1 equal
  `sha256sum` of both 15.8f2 manifests and data/r4/tmp/w3f/q158/eafc_tables_15_8f2.sha256.
- **How the choice was made:** Carter chose from the orchestrator's chat summary, whose option labels were identical
  to the file's; the question text he read was that summary, not line 1 of the file. The summary is pinned as
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158EAFC-as-shown-2026-11-27.txt` (sha256 `e5c10036472e962f7f4a39292f5022301e0432896cafa3bd6f79422c8455e852`) and quoted below after the reply. The gated record is the
  reply file.
- **Measured (read by data/r4/tmp/w3f/q158/dec_15_8f3.py from the two 15.8f2 manifests, sha256 `cea895fc9b445bf511107a3068325aa78ad7b478c0458153281ceed579ef3ffc` per-row and
  `531cfe77ccad8a05fd57e435f427f462776fe8293c20f1e992418e9148ddf433` cross-tab, re-checked):** against the EUR t2d file 69 of 216,330 joined non-palindromic asthma EUR rows are complementary; of the 60 with at least three sources the asthma file is the outlier at 19 and t2d at 11 (18 and 11 with 1000 Genomes agreeing); in production variant sets: 10 asthma rows of the 18 (in 18 asthma EUR fit keys; 7 of the 7 indels in a repeat (in_repeat_grch38); the 3 SNVs rs2235425, rs6475608, rs2349730 have GBMI raw_is_diff_AF_gnomAD set at 3 of 3) and 2 t2d rows of the 11 (rs132666, 6:82871839; in 10 t2d EUR fit keys); pre-lock pilot credible-set members among the 69 rows: 0 (asthma/t2d pilot fits, names only).
- **Caveats (same manifests):** hypertension, BMI and stroke have no EAF at any joined indel (unavailable 25,088 / 25,088, 25,088 / 25,088, 25,088 / 25,088), so for EUR indels the sources are asthma, t2d and 1000 Genomes only; 1000 Genomes itself is the outlier at 48 of 25,056 unflipped asthma-join indels (cross-tab `verdict`, unflipped, indel, 1kg_outlier); EAF cannot show which allele BETA refers to, so every rule measured is a frequency rule.
- **May supersede:** Q-158EAFC may supersede the no-frequency-filter stance of Q-158PAL A / Q-158AEI; decided at Q-158QC.
  (Q-158PAL A in DEC-2026-11-25-ta-r4-sumstats-orientation; Q-158AEI "Disclose, no filter" in
  DEC-2026-11-26-ta-r4-asthma-eur-eaf-disclose-no-filter.) Flipping by allele key (Q-158PAL A) stands. Both earlier
  entries stay as written (append-only).
- **Not authorized:** no fit, OSF posting, push or W4a-T3 lock; no production change (sumstats, catalog, panel, fit) until 15.8f4; decision_rules.yaml stays locked: false; n_regions_min stays 7; no DRAFT edit; no re-pin to make a check pass. Lifts nothing under D-28.

```text
Question Q-158EAFC (2026-11-27): asthma EUR effect-allele frequency complement check (15.8f2), measured after your Q-158AEIW Hold. Against the EUR type 2 diabetes file, 69 of 216,330 joined asthma EUR rows have complementary frequencies (|EAF + EAF_ref − 1| ≤ 0.1 with |ΔEAF| > 0.2): 16 of 225 flipped (12 of 21 indels) and 53 of 216,105 unflipped (5 of 17,536 indels); palindromic SNVs, reported apart, 90 of 35,986. Complement / rows with an EAF against the other sources: hypertension 1 / 78,177, BMI 0 / 11,080, stroke 1 / 81,220, 1000 Genomes EUR (exact allele key) 176 / 262,691. Of the 60 complement-vs-type 2 diabetes rows with at least three sources, the asthma file is the outlier at 19 (9 indels), the type 2 diabetes file at 11, another source at 0; all agree at 0, mixed 30; 9 have fewer than three sources. Counted only where 1000 Genomes is among the agreeing sources: asthma outlier at 18, type 2 diabetes outlier at 11 (1 outlier rows have no 1000 Genomes frequency). The four sumstats references are not independent: all four passed through this project's harmonizer, and, per the published study descriptions (not measured here), the type 2 diabetes, hypertension and BMI files include UK Biobank, as does the GBMI asthma file. Tolerance 0.05 / 0.15: asthma outlier at 9 / 22. Of the 19 asthma-outlier rows, 19 are in the GBMI raw file with the same alleles and the same frequency as our GRCh38 input (0 are not), GBMI flags is_diff_AF_gnomAD at 5 of them and is_strand_flip at 0; 5 are insertions and 4 deletions, 9 in a repeat (indels of the whole join: 8,701 / 16,387, 15,813 in a repeat). They fall in 7 of the 31 windows; 30 of the 145 production asthma EUR fit keys cover such a window (30 eligible) and 18 have such a row in their variant set; they are credible-set members at 0 rows in 0 of the 36 asthma EUR pre-lock pilot fits. The 11 type 2 diabetes-outlier rows fall in 3 windows; 10 of the 145 production t2d EUR fit keys cover such a window (10 eligible) and 10 have such a row in their variant set; they are credible-set members at 0 rows in 0 of the 32 t2d EUR pre-lock pilot fits. The executor recommends Treat as a data defect: plan a correction: the asthma file is the outlier with 1000 Genomes agreeing at 18 rows, 10 of them in the variant set of 18 production fit keys, 7 of those in a repeat; the type 2 diabetes file is the outlier with 1000 Genomes agreeing at 11 rows, 2 of them in the variant set of 10 production fit keys, 0 of those in a repeat. What next? Tables: .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_orientation_eaf_asthma_eur_complement_crosstab.tsv sha256 531cfe77ccad8a05fd57e435f427f462776fe8293c20f1e992418e9148ddf433; .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/sumstats_r4_orientation_eaf_asthma_eur_complement.tsv sha256 cea895fc9b445bf511107a3068325aa78ad7b478c0458153281ceed579ef3ffc
Carter reply (verbatim, selected option): Treat as a data defect: plan a correction
```
```text
Question as shown to Carter in chat (2026-11-27), copied from the orchestrator's AskUserQuestion call:
Q-158EAFC: how should the asthma/t2d opposite-allele frequency finding be handled? (Asthma outlier at 18 rows and t2d at 11, both with 1000G agreeing. 10 asthma rows and 2 t2d rows are in production variant sets; 0 are pilot credible-set members. All asthma rows match the GBMI raw file. The pre-fixed rule says 'Treat as a data defect'. The indel evidence rests on 1000G alone; the 3 SNVs are flagged by GBMI itself.)
Options shown: Hold — Change nothing yet; 15.8g stays held. | Disclose only — Keep every variant as is. Write a new DRAFT sentence giving these counts, for your approval, then re-plan 15.8g. | Treat as a data defect: plan a correction — Plan a pre-lock, trait-agnostic QC rule (e.g. drop variants whose EAF complements the reference). The rule's exact form comes back to you before any change, then disclosure and 15.8g.
Selected: Treat as a data defect: plan a correction
```

## 2026-11-27 — DEC-2026-11-27-ta-r4-ukb-af-neale-download: the UKB arms' reference allele frequency is the Neale lab UK Biobank round 2 variants file, downloaded once and pinned, so the arm-scope candidates check every arm against its own panel's population (Carter, Q-158UKAF)

- **Decider:** Carter, 2026-11-27. Q-158UKAF, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158UKAF-reply-2026-11-27.txt` (sha256 `fe20dcbe3c36882edd169b5345a10b02916651fb26d8541808031383858a5e81`), label
  `Neale lab UKB variants (Recommended)` (last line asserted with `tail -n 1`). Gated in 15.8f3 Task 1 step 1 by full
  file name (gate_158.sh Q-158UKAF, `F[]`, question `sed`-copied); gate record data/r4/tmp/w3f/q158/gate_15_8f3.txt; negative controls data/r4/tmp/w3f/q158/gate_nc_15_8f3.txt (one byte changed in the staged copy, label `Hold`, one sha256 character changed: each exit 2; the real gate rc 0 after).
- **Shown:** the chosen option was labelled `(Recommended)` by the orchestrator.
- **What it authorizes:** exactly one download, the Neale lab UK Biobank round 2 variants file
  (https://broad-ukb-sumstats-us-east-1.s3.amazonaws.com/round2/annotations/variants.tsv.bgz; 15.8f3 Task 1 step 5),
  for the A3_ukb / A3_ukb_isect reference; one config/ta_r4/data_sources.yaml entry (`neale_ukb_round2_variants`);
  nothing else.
- **Approximation:** n_called 361,194 (measured; ~361k white British per the Neale lab release description, cited,
  not measured) vs the 337k unrelated white-British UKB LD panel sample (per Weissbrod et al. 2020 / PolyFun, the
  panel manifest's source, cited, not measured); no panel AF exists to check against, so the file's coverage of the
  UKB arms' variant sets and its agreement with 1000 Genomes EUR_AF are measured instead. (n_called is the planner's
  2026-11-27 range read; 15.8f3 Task 1 step 5 re-reads it over every row and the LOG records the result.)
- **Consequence:** arm scope acts on every arm but with a different reference population per arm, so arm-scope rules
  still give the arms different variant inputs; only input-level rules keep them identical.
- **Not authorized:** no fit, OSF posting, push or W4a-T3 lock; no production change (sumstats, catalog, panel, fit) until 15.8f4; decision_rules.yaml stays locked: false; n_regions_min stays 7; no DRAFT edit; no re-pin to make a check pass. Lifts nothing under D-28.

```text
Question Q-158UKAF (2026-11-27): Carter asked (chat, 2026-11-27, verbatim): "no let's do this: The alternative would be to download UKB's own frequencies (the UKB imputation MFI files, or Pan-UKB). Each arm could then be checked against its own panel's population." Follow-up shown to Carter: Which UKB allele-frequency source should be downloaded and pinned for the UKB arms? The UKB LD tiles are from the ~337k unrelated white-British set, so the closest population match is best. Options: Neale lab UKB variants (Recommended) — public Neale lab GWAS variant file with allele frequency over ~361k white-British samples; closest public match to the 337k panel; no UKB access needed. | Pan-UKB EUR — public Pan-UKB variant manifest, EUR frequency over ~420k European-ancestry samples. | UKB imputation MFI — UKB's own imputation info files; needs UKB application access; cohort differs from the 337k panel subset.
Carter reply (verbatim, selected option): Neale lab UKB variants (Recommended)
```

## 2026-11-27 — DEC-2026-11-27-ta-r4-q158batch: one FULL at 15.8g; hs37d5 downloaded and pinned now; both arm-scope options stay for Q-158QC; 15.8f4 drafts the disclosure sentence with the single wording stop (Carter, Q-158BATCH)

- **Decider:** Carter, 2026-11-27. Q-158BATCH, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH-reply-2026-11-27.txt` (sha256 `bbb5b982ce37bb9e98058e691df33146b4ce1317bc4b4a7011d1bbc9ab012ed5`); labels Q1
  `One FULL at 15.8g (Recommended)`, Q2 `Download hs37d5 now (Recommended)`, Q3 `Keep both, decide at Q-158QC`, Q4
  `Draft it in 15.8f4 (Recommended)`, each asserted as its whole `Carter reply Q<n> (verbatim, selected option): …`
  line; `tail -n 1` == the Q4 line. Gated by data/r4/tmp/w3f/q158/gate_158batch.sh (its own block); gate record data/r4/tmp/w3f/q158/gate_15_8f3.txt; negative controls data/r4/tmp/w3f/q158/gate_nc_15_8f3.txt (one byte changed in the staged copy, label `Hold`, one sha256 character changed: each exit 2; the real gate rc 0 after).
- **Shown:** Q1, Q2 and Q4 were shown with the chosen option labelled `(Recommended)` by the orchestrator; Q3 was not.
- **Consequences:** no FULL in 15.8f3, nor in 15.8f4 if it only adds code; 15.8g's single FULL reconciles per id
  across every 15.8 plan; hs37d5 (the GRCh37 reference the 1000 Genomes VCF headers name) is the one further download
  (15.8f3 Task 1 step 6, one data_sources.yaml entry `grch37_fasta_hs37d5`); Q3 (both arm-scope options stay) and Q4
  (15.8f4 drafts the disclosure sentence from the measured numbers and has the single wording stop) change nothing in
  15.8f3.
- **Not authorized:** no fit, OSF posting, push or W4a-T3 lock; no production change (sumstats, catalog, panel, fit) until 15.8f4; decision_rules.yaml stays locked: false; n_regions_min stays 7; no DRAFT edit; no re-pin to make a check pass. Lifts nothing under D-28.

```text
Questions Q-158BATCH (2026-11-27), asked together after Carter asked to settle everything at once ("Let's make sure everything is satisfied now so we don't have to go back and do it again"):
Q1 (FULL runs): Drop the ~3 h FULL from the measurement-only plans (15.8f3, and 15.8f4 if it only adds code) and run targeted tests plus the quick tier instead, with one FULL at the 15.8g close reconciled per test id across every 15.8 plan?
Carter reply Q1 (verbatim, selected option): One FULL at 15.8g (Recommended)
Q2 (GRCh37 FASTA): Download and pin the 1000G hs37d5 FASTA (~3 GB, public; the reference the 1000G VCFs name) now, so the measurement is complete in one pass?
Carter reply Q2 (verbatim, selected option): Download hs37d5 now (Recommended)
Q3 (Rule scope): Should Q-158QC still offer the arm-scope rules, or only input-level rules?
Carter reply Q3 (verbatim, selected option): Keep both, decide at Q-158QC
Q4 (Disclosure): Should 15.8f4 draft the disclosure sentence from the measured numbers and stop once for your approval, rather than a separate round in 15.8g?
Carter reply Q4 (verbatim, selected option): Draft it in 15.8f4 (Recommended)
```

## 2026-11-27 — DEC-2026-11-27-ta-r4-q158batch2: 15.8f4 rewrites the oriented sumstats; C1 / C2 remove ambiguous palindromic SNVs; Q-158QC offers 0.1 only; kriging_rss pre-registered as a post-lock diagnostic (Carter, Q-158BATCH2)

- **Decider:** Carter, 2026-11-27. Q-158BATCH2, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH2-reply-2026-11-27.txt` (sha256 `184c639a85fe35ca1a23f1d2e232b74c6ab42d6a49593414dd7d50c73e9494e4`); labels Q1
  `Rewrite oriented sumstats (Recommended)`, Q2 `Remove ambiguous ones (Recommended) — remove palindromic SNVs whose
  frequency is complementary to the reference or whose MAF is 0.4-0.6`, Q3 `Offer only 0.1 (Recommended)`, Q4
  `Pre-register as diagnostic (Recommended)`, each asserted as its whole line (labels `sed`-copied, byte-compared);
  `tail -n 1` == the Q4 line. Gated by gate_158batch.sh (its own block); gate record data/r4/tmp/w3f/q158/gate_15_8f3.txt; negative controls data/r4/tmp/w3f/q158/gate_nc_15_8f3.txt (one byte changed in the staged copy, label `Hold`, one sha256 character changed: each exit 2; the real gate rc 0 after).
- **Shown:** all four chosen options were labelled `(Recommended)` by the orchestrator.
- **Consequences for 15.8f3:** the palindrome rule of C1 / C2 is measured (per trait × ancestry and per fit key,
  separately) and is part of what each C1 / C2 option removes; Q-158QC offers each candidate at the 0.1 tolerance only
  (C2 at 0.2); the 0.05 / 0.15 counts stay as context.
- **Consequences for 15.8f4:** it applies the chosen rule by rewriting the oriented sumstats; it drafts the kriging_rss
  post-lock diagnostic clause (reported, never used to drop variants) and the disclosure sentence.
- **Orchestrator decisions 2026-11-27:** an hs37d5 local decompress + index is accepted as the same sequence (both
  pinned; contig lengths must match); the Neale multipart ETag is recorded, not a STOP (size + sha256 + the per-row
  identities suffice); the 83-row fit-key identity stays a STOP, built with the imported measure_fit_eligibility
  helpers; pre-lock pilot fits are not re-run after the correction; R2 (bound crossings) is informational.
- **Not authorized:** no fit, OSF posting, push or W4a-T3 lock; no production change (sumstats, catalog, panel, fit) until 15.8f4; decision_rules.yaml stays locked: false; n_regions_min stays 7; no DRAFT edit; no re-pin to make a check pass. Lifts nothing under D-28. kriging_rss / estimate_s_rss are not run before the lock.

```text
Questions Q-158BATCH2 (2026-11-27), asked together so that 15.8f4 does not stop mid-run:
Q1 (Apply how): How should 15.8f4 apply the chosen QC rule? (Only matters for an input-level rule; C5 changes nothing.)
Carter reply Q1 (verbatim, selected option): Rewrite oriented sumstats (Recommended)
Q2 (Palindromes): Palindromic SNVs (A/T, C/G) are measured separately because a complementary frequency there is indistinguishable from a strand flip. If you choose a C1/C2 rule, should it also remove palindromic SNVs?
Carter reply Q2 (verbatim, selected option): Remove ambiguous ones (Recommended) — remove palindromic SNVs whose frequency is complementary to the reference or whose MAF is 0.4-0.6
Q3 (Tolerance): Should Q-158QC offer only 0.1, or also the 0.05 and 0.15 variants as options?
Carter reply Q3 (verbatim, selected option): Offer only 0.1 (Recommended)
Q4 (kriging_rss): Pre-register kriging_rss now as a POST-lock diagnostic (reported, never used to drop variants)?
Carter reply Q4 (verbatim, selected option): Pre-register as diagnostic (Recommended)
```

## 2026-11-27 — DEC-2026-11-27-ta-r4-q158batch3: the palindrome rule stands with MAF from the reference; the rule applies to off-catalog window rows too; A1 / QTL secondaries read their arm's filtered copy under an arm-scope rule; a min-LD crossing → 15.8f4 plans the code fix (Carter, Q-158BATCH3)

- **Decider:** Carter, 2026-11-27. Q-158BATCH3, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158BATCH3-reply-2026-11-27.txt` (sha256 `d26fb8245e6fc8f9fbc30266c8a1d1ccde528f77dbc9830053011db0772b042b`); labels Q1
  `Keep it, MAF from reference (Recommended)`, Q2 `Apply to them too (Recommended)`, Q3 `Their arm's filtered copy
  (Recommended)`, Q4 `Plan the code fix`, each asserted as its whole line; `tail -n 1` == the Q4 line. Gated by
  gate_158batch.sh (its own block); gate record data/r4/tmp/w3f/q158/gate_15_8f3.txt; negative controls data/r4/tmp/w3f/q158/gate_nc_15_8f3.txt (one byte changed in the staged copy, label `Hold`, one sha256 character changed: each exit 2; the real gate rc 0 after).
- **Shown:** Q1–Q3 were labelled `(Recommended)` by the orchestrator; Q4 was not. Q1 was asked after Carter was told
  that palindromic SNVs are already out of every fit by the allele-aware join.
- **Answers:** Q1 the palindrome rule stands, MAF = min(r, 1 − r) of the scope's reference frequency; Q2 off-catalog
  window rows (read by the A1 all-variants table) get every candidate applied and are measured; Q3 under an arm-scope
  rule A1 and QTL secondaries read their fit arm's filtered copy; Q4 a min-LD bound crossing → 15.8f4 plans the code fix.
- **Reading:** the C2 palindrome union (own test OR complement OR MAF window) is the orchestrator's reading of the
  BATCH2 wording.
- **Orchestrator decisions for 15.8f4:** catalogs are NOT rebuilt after the rewrite, and 15.8f4 proves they are
  byte-identical and that each fit subset equals catalog ∩ filtered input; 15.8f4 runs targeted tests plus its
  r4_heavy input test, and 15.8g's FULL is the single full check; 15.8f4's disclosure states that the pre-lock pilot
  fits predate the correction.
- **Not authorized:** no fit, OSF posting, push or W4a-T3 lock; no production change (sumstats, catalog, panel, fit) until 15.8f4; decision_rules.yaml stays locked: false; n_regions_min stays 7; no DRAFT edit; no re-pin to make a check pass. Lifts nothing under D-28.

```text
Questions Q-158BATCH3 (2026-11-27), asked so that 15.8f3 and 15.8f4 run without a mid-run stop:
Q1 (Palindromes): Since palindromic SNVs are already dropped from every fit by the allele-aware join, the BATCH2 palindrome rule only changes the rewritten sumstats files and each window's subset/coverage count. How should it stand?
Carter reply Q1 (verbatim, selected option): Keep it, MAF from reference (Recommended)
Q2 (Off-catalog): The chosen QC rule is measured on the catalog variants every fit uses. But the A1 'all variants' secondary table also reads window rows that aren't in the catalog. Should the rule apply to those rows too?
Carter reply Q2 (verbatim, selected option): Apply to them too (Recommended)
Q3 (Arm scope): Only if you pick an arm-scope rule: should the A1 and QTL secondary analyses read their fit arm's filtered copy, or the unfiltered oriented copy?
Carter reply Q3 (verbatim, selected option): Their arm's filtered copy (Recommended)
Q4 (Min-LD): If the chosen rule pushes a fit below a min-LD bound (overlap, coverage or min-use), the fit job would error instead of recording 'method none'. 15.8f3 reports any such crossing before you choose. If one occurs, what should 15.8f4 do?
Carter reply Q4 (verbatim, selected option): Plan the code fix
```

## 2026-11-28 — DEC-2026-11-28-ta-r4-ukb-af-neale-ncalled-correction: correction to DEC-2026-11-27-ta-r4-ukb-af-neale-download (Neale n_called is not constant; orchestrator amendment 2026-11-28)

- **Correction:** the Approximation bullet of DEC-2026-11-27-ta-r4-ukb-af-neale-download writes `n_called 361,194
  (measured; …)` as if constant. Measured over every row of the pinned file in 15.8f3 Task 1 step 5(c) (Slurm 2127850,
  data/r4/tmp/w3f/q158/neale_verify_15_8f3_2127850.out): n_called varies by variant: 361,194 at 12,413,380 of
  13,791,467 rows (modal; 133 distinct values) (measured). Every later record uses this wording; the earlier entry
  stays as written (append-only).
- **Not authorized:** nothing beyond the corrected entry; no production change.

## 2026-11-28 — DEC-2026-11-28-ta-r4-eaf-qc-rule-chosen: C4 is the allele-frequency QC rule for the 8 r4 sumstats inputs (Carter, Q-158QC); implemented in 15.8f4

- **Decider:** Carter, 2026-11-28. Q-158QC, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158QC-reply-2026-11-28.txt` (sha256 `c096cf6e2449d2dbf917709ade2c55bec4fb76ffd05a096ff01726f2773003d4`), written by the orchestrator; line 2
  `Carter reply (verbatim, selected option): C4`. Line 1 with the `Question Q-158QC (2026-11-28): ` prefix stripped is
  cmp-equal to data/r4/tmp/w3f/q158/eafqc_question_15_8f3.txt (body sha256
  `19f4ba628c705fd493eb1a11089a82557ad118fbca124ce1390c166dee6f603b`), and its three `path sha256` pairs equal
  sha256sum now and eafqc_tables_15_8f3.sha256. Carter's typed chat reply is recorded in `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158QC-typed-2026-11-28.txt` (sha256
  `5c7a0b69fcb4590b70e298b896e834d046e93b202cc2986ca8e9444d70ba316a`): an orchestrator provenance line, then `Proceed with C4`. Gated by gate_158.sh (Q-158QC block, its full
  file name); gate record data/r4/tmp/w3f/q158/gate_15_8f4.txt; negative controls
  data/r4/tmp/w3f/q158/gate_nc_15_8f4.txt (one byte changed in the staged copy, label `Hold`, one sha256 character
  changed: each rc 2; real gate rc 0 after). The option list of the 15.8f3 PLAN equals this plan's branch-table labels.
- **Rule:** candidate C4, input-level, no reference scope. Tolerance `orientation_eaf.COMPLEMENT_TOL` = 0.1
  (imported). Removal set: the raw `C4` column of manifests/eaf_qc_candidates_removed.tsv (sha256
  `54d167366ab7eab8b5f72917c6944b80b18fdb32c1d97b90e53d5862b1a3e15f`) is `true` on 107 rows, 77 of them
  `class == palindromic_SNV`; C4 keeps palindromic rows (branch table: `C4` (palindromic rows kept); Q-158BATCH2 Q2's
  palindrome removal is defined for C1 / C2 only). Removed rows = `C4 == true AND class != palindromic_SNV` = 30
  rows: asthma EUR 18, t2d EUR 11, stroke AFR 1; 20 SNV + 10 indel; all in_catalog (data/r4/tmp/w3f/q158/minld_expected_15_8f4.txt).
  The 15.8f3 recommendation conditions line reads (quoted): `C4 (removes 30 file rows incl. 0 palindromic and 0 off-catalog, 35 (fit key, variant)`. Min-LD crossings expected under C4: 0
  (minld_expected_15_8f4.txt, from eaf_qc_candidates_fit_keys.tsv); Task 3 measures them. Off-catalog window rows
  are filtered by the same rule (Q-158BATCH3 Q2); A1 / QTL arm-copy question (Q3) does not apply (no arm scope).
  Parameter file: config/ta_r4/eaf_qc_rule.yaml.
- **Supersedes:** the no-frequency-filter stance of Q-158PAL A / Q-158AEI, as
  DEC-2026-11-27-ta-r4-eaf-complement-correction-planned anticipated.
- **Q-158BATCH3:** already recorded as DEC-2026-11-27-ta-r4-q158batch3 (committed 5bd8a4a4, quoting the file); not
  re-appended. Re-gated here by gate_158batch.sh (unchanged; sha256 d26fb824…042b asserted).
- **Not authorized:** no fit, no re-run of pre-lock pilot fits, no OSF, push or lock; DRAFT wording only after
  Q-158DISC.

```text
Question Q-158QC (2026-11-28): allele-frequency QC rule for the 8 r4 sumstats inputs (15.8f3), measured after your Q-158EAFC answer. C1 ancestry scope: removes 423 of 1,362,294 input rows (5 of 8 inputs touched; 329 indels, 321 in a repeat), 147 (fit key, variant) pairs from 74 of 815 production fit keys; bound crossings 1 (A3_ukb|t2d|EUR|NC_NULL_02:coverage_ok:false_to_true); known rows removed 32 of 32 (row, fit key) pairs; contradicted removals in production variant sets 42; unverifiable removals (fewer than 3 sources) 265 of 423; arm pairs differing 0 of 1,540; acts on 5 of 8 inputs (132,406 rows without a reference) and on 8 of 8 production arms (none unchanged); palindromic SNVs removed under this rule (no fit changes; files and subset/coverage only): 15,045 of 233,104 (complementary 122, MAF 0.4–0.6 14,916, C2-only 0, both 7; C2-only is 0 for C1), lowering the pre-LD subset of 800 fit keys; no reference (unverifiable, kept) 22,733; by input bmi EUR: 550 of 3,703; t2d EUR: 2,731 of 53,719; t2d AFR: 1,881 of 38,033; hypertension EUR: 1,845 of 15,543; asthma EUR: 2,598 of 53,863; asthma AFR: 2,162 of 37,770; stroke EUR: 1,864 of 16,152; stroke AFR: 1,414 of 14,321. outside the catalog (A1 all-variants rows): removes 33 of 2,755 window rows (28 palindromic); by input bmi EUR: 0 of 0; t2d EUR: 0 of 0; t2d AFR: 1 of 218; hypertension EUR: 5 of 124; asthma EUR: 14 of 1,271; asthma AFR: 6 of 821; stroke EUR: 3 of 98; stroke AFR: 4 of 223; in total this rule removes 15,501 rows from the files and 147 (fit key, variant) pairs. Within the A3_ukb / A3_ukb_isect variant sets: removes 101 / 7 of 350,782 / 258,404, unverifiable 43 / 0; 84 / 0 of them have no exact 1000 Genomes EUR match. C1 arm scope (each arm against its own panel's population; arms get different variant inputs): removes 45 of 1,362,294 input rows (5 of 8 inputs touched; 29 indels, 29 in a repeat), 73 (fit key, variant) pairs from 54 of 815 production fit keys; bound crossings 1 (A3_ukb|t2d|EUR|NC_NULL_02:coverage_ok:false_to_true); known rows removed 24 of 32 (row, fit key) pairs; contradicted removals in production variant sets 0; unverifiable removals (fewer than 3 sources) 27 of 45; arm pairs differing 46 of 1,540; acts on 5 of 8 inputs (864,316 rows without a reference) and on 8 of 8 production arms (none unchanged); palindromic SNVs removed under this rule (no fit changes; files and subset/coverage only): 8,806 of 233,104 (complementary 14, MAF 0.4–0.6 8,791, C2-only 0, both 1; C2-only is 0 for C1), lowering the pre-LD subset of 796 fit keys; no reference (unverifiable, kept) 142,885; by input bmi EUR: 487 of 3,703; t2d EUR: 1,560 of 53,719; t2d AFR: 961 of 38,033; hypertension EUR: 1,322 of 15,543; asthma EUR: 1,539 of 53,863; asthma AFR: 1,005 of 37,770; stroke EUR: 1,334 of 16,152; stroke AFR: 598 of 14,321. outside the catalog (A1 all-variants rows): removes 15 of 2,755 window rows (15 palindromic); by input bmi EUR: 0 of 0; t2d EUR: 0 of 0; t2d AFR: 1 of 218; hypertension EUR: 4 of 124; asthma EUR: 5 of 1,271; asthma AFR: 1 of 821; stroke EUR: 3 of 98; stroke AFR: 1 of 223; in total this rule removes 8,866 rows from the files and 73 (fit key, variant) pairs. C2 ancestry scope: removes 1,275 of 1,362,294 input rows (7 of 8 inputs touched; 438 indels, 392 in a repeat), 942 (fit key, variant) pairs from 175 of 815 production fit keys; bound crossings 1 (A3_ukb|t2d|EUR|NC_NULL_02:coverage_ok:false_to_true); known rows removed 32 of 32 (row, fit key) pairs; contradicted removals in production variant sets 42; unverifiable removals (fewer than 3 sources) 657 of 1,275; arm pairs differing 0 of 1,540; acts on 7 of 8 inputs (132,406 rows without a reference) and on 8 of 8 production arms (none unchanged); palindromic SNVs removed under this rule (no fit changes; files and subset/coverage only): 15,171 of 233,104 (complementary 122, MAF 0.4–0.6 14,916, C2-only 126, both 7; C2-only is 0 for C1), lowering the pre-LD subset of 800 fit keys; no reference (unverifiable, kept) 22,733; by input bmi EUR: 550 of 3,703; t2d EUR: 2,789 of 53,719; t2d AFR: 1,888 of 38,033; hypertension EUR: 1,845 of 15,543; asthma EUR: 2,632 of 53,863; asthma AFR: 2,165 of 37,770; stroke EUR: 1,864 of 16,152; stroke AFR: 1,438 of 14,321. outside the catalog (A1 all-variants rows): removes 47 of 2,755 window rows (32 palindromic); by input bmi EUR: 0 of 0; t2d EUR: 0 of 0; t2d AFR: 1 of 218; hypertension EUR: 5 of 124; asthma EUR: 25 of 1,271; asthma AFR: 7 of 821; stroke EUR: 3 of 98; stroke AFR: 6 of 223; in total this rule removes 16,493 rows from the files and 942 (fit key, variant) pairs. Within the A3_ukb / A3_ukb_isect variant sets: removes 351 / 105 of 350,782 / 258,404, unverifiable 89 / 16; 89 / 0 of them have no exact 1000 Genomes EUR match. C2 arm scope (each arm against its own panel's population; arms get different variant inputs): removes 276 of 1,362,294 input rows (5 of 8 inputs touched; 42 indels, 38 in a repeat), 686 (fit key, variant) pairs from 147 of 815 production fit keys; bound crossings 1 (A3_ukb|t2d|EUR|NC_NULL_02:coverage_ok:false_to_true); known rows removed 26 of 32 (row, fit key) pairs; contradicted removals in production variant sets 2; unverifiable removals (fewer than 3 sources) 100 of 276; arm pairs differing 146 of 1,540; acts on 5 of 8 inputs (864,226 rows without a reference) and on 8 of 8 production arms (none unchanged); palindromic SNVs removed under this rule (no fit changes; files and subset/coverage only): 8,843 of 233,104 (complementary 14, MAF 0.4–0.6 8,791, C2-only 37, both 1; C2-only is 0 for C1), lowering the pre-LD subset of 796 fit keys; no reference (unverifiable, kept) 142,875; by input bmi EUR: 487 of 3,703; t2d EUR: 1,581 of 53,719; t2d AFR: 961 of 38,033; hypertension EUR: 1,322 of 15,543; asthma EUR: 1,545 of 53,863; asthma AFR: 1,005 of 37,770; stroke EUR: 1,334 of 16,152; stroke AFR: 608 of 14,321. outside the catalog (A1 all-variants rows): removes 16 of 2,755 window rows (15 palindromic); by input bmi EUR: 0 of 0; t2d EUR: 0 of 0; t2d AFR: 1 of 218; hypertension EUR: 4 of 124; asthma EUR: 6 of 1,271; asthma AFR: 1 of 821; stroke EUR: 3 of 98; stroke AFR: 1 of 223; in total this rule removes 9,135 rows from the files and 686 (fit key, variant) pairs. C3: removes 3,456 of 1,362,294 input rows (2 of 8 inputs touched; 172 indels, 98 in a repeat), 1,792 (fit key, variant) pairs from 151 of 815 production fit keys; bound crossings 0 (none); known rows removed 15 of 32 (row, fit key) pairs; contradicted removals in production variant sets 236; unverifiable removals (fewer than 3 sources) 1,051 of 3,456; arm pairs differing 0 of 1,540; acts on 2 of 8 inputs (817,472 rows without a reference) and on 8 of 8 production arms (none unchanged); palindromic SNVs, reported apart: removes 533 of 233,104, unverifiable 186. outside the catalog (A1 all-variants rows): removes 55 of 2,755 window rows (0 palindromic); by input bmi EUR: 0 of 0; t2d EUR: 0 of 0; t2d AFR: 0 of 218; hypertension EUR: 0 of 124; asthma EUR: 42 of 1,271; asthma AFR: 13 of 821; stroke EUR: 0 of 98; stroke AFR: 0 of 223; in total this rule removes 3,511 rows from the files and 1,792 (fit key, variant) pairs. C4: removes 30 of 1,362,294 input rows (3 of 8 inputs touched; 10 indels, 10 in a repeat), 35 (fit key, variant) pairs from 31 of 815 production fit keys; bound crossings 0 (none); known rows removed 32 of 32 (row, fit key) pairs; contradicted removals in production variant sets 0; unverifiable removals (fewer than 3 sources) 0 of 30; arm pairs differing 0 of 1,540; acts on 3 of 8 inputs (411,739 rows without a reference) and on 8 of 8 production arms (none unchanged); palindromic SNVs, reported apart: removes 77 of 233,104, unverifiable 0. outside the catalog (A1 all-variants rows): removes 0 of 2,755 window rows (0 palindromic); by input bmi EUR: 0 of 0; t2d EUR: 0 of 0; t2d AFR: 0 of 218; hypertension EUR: 0 of 124; asthma EUR: 0 of 1,271; asthma AFR: 0 of 821; stroke EUR: 0 of 98; stroke AFR: 0 of 223; in total this rule removes 30 rows from the files and 35 (fit key, variant) pairs. C5 (no filter, disclose only): removes 0 of 1,362,294 input rows (0 of 8 inputs touched; 0 indels, 0 in a repeat), 0 (fit key, variant) pairs from 0 of 815 production fit keys; bound crossings 0 (none); known rows removed 0 of 32 (row, fit key) pairs; contradicted removals in production variant sets 0; unverifiable removals (fewer than 3 sources) 0 of 0; arm pairs differing 0 of 1,540; acts on 0 of 8 inputs (0 rows without a reference) and on 0 of 8 production arms (A2_identity, A3_1kg, A3_1kg_isect, A3_ukb, A3_ukb_isect, AFR504_A3, AFR661_A2, AFR661_A3 unchanged); palindromic SNVs, reported apart: removes 0 of 233,104, unverifiable 0. outside the catalog (A1 all-variants rows): removes 0 of 2,755 window rows (0 palindromic); by input bmi EUR: 0 of 0; t2d EUR: 0 of 0; t2d AFR: 0 of 218; hypertension EUR: 0 of 124; asthma EUR: 0 of 1,271; asthma AFR: 0 of 821; stroke EUR: 0 of 98; stroke AFR: 0 of 223; in total this rule removes 0 rows from the files and 0 (fit key, variant) pairs. UK Biobank reference (Neale lab, n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release description, cited, not measured; not the 337k panel sample, per Weissbrod et al. 2020 / PolyFun, cited, not measured): covers 505,733 of 609,186 UKB-arm variant-set rows exactly, 48,909 swapped, 54,544 missing; against 1000 Genomes EUR_AF on 99,772 shared SNVs median |Δ| 0.0052, 40 above 0.1. GRCh37 reference (hs37d5): 623 of 623 15.8f rows that were GRCh37-undetermined now decided (1 REF differs, 622 REF matches); in_repeat_grch37 decided for 72,755 of 72,966 indels of the 8 inputs; 15.8f2 verdicts unchanged (1,070 rows recomputed), K unchanged, the 15.8f2 branch-2 repeat condition unchanged (verdicts and K read no reference bases; recomputed, not assumed). Bounds verified against the R measurement at 83 of 815 keys (the others are reconstructed). Reference frequencies per arm: A3_1kg: eur489; A3_1kg_isect: eur489; A2_identity: eur489; A3_ukb: ukb_neale; A3_ukb_isect: ukb_neale; AFR661_A3: afr661; AFR661_A2: afr661; AFR504_A3: afr504. Meeting R1 known rows, R3 arm invariance and R4 no contradicted removal, unranked: C4 (removes 30 file rows incl. 0 palindromic and 0 off-catalog, 35 (fit key, variant) pairs, unverifiable 0, R2 keys crossing 0). Not meeting them: C1 ancestry scope (R1 32/32, R3 0, R4 42, unverifiable 265, R2 keys crossing 1); C1 arm scope (each arm against its own panel's population; arms get different variant inputs) (R1 24/32, R3 46, R4 0, unverifiable 27, R2 keys crossing 1); C2 ancestry scope (R1 32/32, R3 0, R4 42, unverifiable 657, R2 keys crossing 1); C2 arm scope (each arm against its own panel's population; arms get different variant inputs) (R1 26/32, R3 146, R4 2, unverifiable 100, R2 keys crossing 1); C3 (R1 15/32, R3 0, R4 236, unverifiable 1,051, R2 keys crossing 0); C5 (no filter, disclose only) (R1 0/32, R3 0, R4 0, unverifiable 0, R2 keys crossing 0). Arm-scope rules act on every production arm, but each arm is checked against a different reference population (1000 Genomes EUR 489 for the 1kg and identity EUR arms, the Neale lab UK Biobank frequencies (n_called varies by variant: 361,194 at 12,413,380 of 13,791,467 rows (modal; 133 distinct values) (measured); ~361k white British per the Neale lab release description, cited, not measured) for the UKB arms, 1000 Genomes AFR661 or AFR504 for the AFR arms), so they give the arms different variant inputs and turn the LD-reference contrast into a QC contrast; only input-level rules (C1 ancestry scope, C2 ancestry scope, C3, C4, C5) keep every arm on identical variant inputs. Palindromic SNVs are already excluded from every fit by the allele-aware join; the C1 / C2 palindrome rule changes the rewritten files and each window's subset / coverage count only (no fit changes). The counts include window rows outside the catalog (read by the A1 all-variants table), shown separately. Under any C1–C4 rule, the QTL_A3/QTL_A2 and production fits read the filtered inputs while QTL_legacy and the legacy route stay unfiltered, so E7 and the frozen-vs-current comparisons include the QC removals as an additional source of change; C5 changes nothing. kriging_rss is not run before the lock; it is pre-registered as a post-lock diagnostic, never used to drop variants. Which rule? Tables: .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_crosstab.tsv sha256 8ce8dd51a19da8da5f65c366a9e3d701387944a5c4b1c28be0e466d0af1a58b4; .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_removed.tsv sha256 54d167366ab7eab8b5f72917c6944b80b18fdb32c1d97b90e53d5862b1a3e15f; .planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/eaf_qc_candidates_fit_keys.tsv sha256 6e7bc8ce6ae6bdfaf15e65ddd757b3d8c6306fcce97b2a7b010b9e756c35ce08
Carter reply (verbatim, selected option): C4
```

```text
Carter's typed reply in chat (2026-11-28), after the orchestrator showed him the full Q-158QC line 1 (body sha256 19f4ba628c705fd493eb1a11089a82557ad118fbca124ce1390c166dee6f603b) and the exact option labels:
Proceed with C4
```

## 2026-11-28 — DEC-2026-11-28-ta-r4-eafqc-nc-table-corrected: 15.8f4 Task 2 step-9 NC table, two enforcer mappings corrected; G allow-set includes eaf_qc_rule.yaml (Carter)

- **Decider:** Carter, 2026-11-28, in chat (options "Re-map (v), drop A" and "Keep yaml, record DEC").
- **Measured:** step-9 NCs, Slurm 2136894 (data/r4/tmp/w3f/q158/nc_15_8f4.txt, sha256 prefix fb536d7ed1d85d07): 11 of 13
  failed as required; (v) rc=0 and (xi) rcs=[1, 0] did not. (ix) was covered in Task 2 step 4 (nc_15_8f4_task2.txt NC-B).
- **(v):** the mapped test (T2, test_apply_deletes_exactly_the_flagged_lines) never calls c1_remove_palindromic (C4 does
  not use it). Re-targeted at test_eaf_qc_candidates::test_eaf_qc_candidate_rules_trait_agnostic_and_hygiene, the same
  mutation fails as required (Slurm 2137178, nc_15_8f4_v_retarget.txt, sha256 prefix 96c26db65e2e34a4; line 201).
- **(xi):** test A (test_asthma_eur_flipped_eaf_manifests_rederive) runs but cannot reach orientation_eaf.exposure_data()
  (its _join reads so.oriented_path). Test 5 fails as required and is (xi)'s only enforcer. A is dropped from (xi).
- **G allow-set:** the PLAN's "exactly {eaf_qc_candidates.py, eaf_qc_apply.py}" was wrong: config/ta_r4/eaf_qc_rule.yaml
  names the eaf_qc_candidates_removed.tsv manifest. Allow-set = those two plus the yaml.
- **Impact before/after** (impact_before_15_8f4.xml vs impact_after2_15_8f4.xml, Slurm 2135822): one id changed outcome,
  the hygiene test (failure → pass), a declared spec update. The 11 failures are identical before and after (tests/phase5,
  baseline_known_failures_15_8f4.txt).
- **Not authorized:** nothing beyond the table correction; no fits, no push.

## 2026-11-28 — DEC-2026-11-28-ta-r4-eafqc-minld-before-rule-corrected: 15.8f4 Task 3 step 1 min-LD before-run rule re-specified (Carter)

- **Decider:** Carter, 2026-11-28, in chat (option "Gate on min_use; measure crossings").
- **Measured premise failure:** the PLAN's "before runs: rc 0 exactly where the 15.8f3 *_ok_before flags are all true"
  fired on 50 of 119 keys (coverage 0.16-0.49, overlap and min_use passing, rc 0; manifests/eaf_qc_ld_bounds.tsv,
  array 2140000). Frozen src/legacy/region_analysis/scripts/run_susie_rss.R accepts a panel at line 501 only with
  overlap >= min_ld_overlap and coverage >= min_ld_coverage, but lines 538-563 still return the best panel with overlap
  >= min_ld_min_use as a partial overlap (rc 0); LD_DECLARED_REJECTED is only reached when no such panel exists.
- **Rule:** before runs: rc 0 exactly where min_use_ok_before is true (else STOP). Overlap and coverage are recorded as
  measured values and must equal the 15.8f3 overlap/coverage flags as an identity per key (else STOP); they do not gate
  rc. A crossing is evaluated per bound from the before vs after measured value, not from rc; an observed crossing not
  in minld_expected_15_8f4.txt = STOP.
- **Test 6:** written in full per <new_tests> before NCs (xii)/(xiii) are run.
- **Not authorized:** no frozen-script change; no fits; no push.

## 2026-11-28 — DEC-2026-11-28-ta-r4-eafqc-untouched-scope-corrected: 15.8f4 Task 3 step 2 untouched-proof file set adds the PLAN and .continue-here.md (orchestrator, under Carter's --auto --chain)

- **Decider:** orchestrator, 2026-11-28, under Carter's "Proceed --auto --chain"; a scope correction of an enforcer, no
  production or numeric effect.
- **Measured:** `git diff --name-only a22888d0 HEAD` (start_15_8f4.txt) has two paths outside the PLAN's files_modified:
  (1) ta-r4-W3f-eaf-qc-rule-implement-PLAN.md, first added in 07bd774d (after the start commit), so the check could
  never pass for it; (2) .continue-here.md, touched only by 35f8c486 (session-close handoff). Every other part of the
  untouched proof passed (296/296 pre-existing pins, 1173 results-tree entries, the 5 differing files, pin prefix).
- **Rule:** the subset check allows exactly those two extra paths; any other path outside files_modified = STOP.
- **Not authorized:** nothing else.

## 2026-11-29 — DEC-2026-11-29-ta-r4-q158disc-reply-date-rule: the Q-158DISC reply gate accepts a file-name date on or after the question date (Carter)

- **Decider:** Carter, 2026-11-29, in chat (option "Allow reply date ≥ question").
- **Measured:** `bash $Q8/gate_158.sh Q-158DISC` rc 2, `GATE FAIL: date in line 1 2026-11-28 != file name date 2026-11-29`
  (15.8g Task 1 step 2). Line 1 is byte-equal to data/r4/tmp/w3f/q158/disc_question_15_8f4.txt (dated 2026-11-28 by
  15.8f4); Carter answered after midnight, so the reply file is W3f-carter-15-8-Q-158DISC-reply-2026-11-29.txt
  (sha256 be346a9c2c018131df229a70f419d165f5eb8b4ff960fe2042ee0ae59809239f). Every other DISC check passed.
- **Rule (Q-158DISC only; the shared gate_reply.py rule is unchanged for every other reply):** line-1 date <= file-name
  date <= the gate run's date, and exactly one W3f-carter-15-8-Q-158DISC-reply-*.txt exists. All other checks (sha256,
  label, line 1 byte-equal to the question, passages, manifests) unchanged. Negative controls: a file-name date before the
  line-1 date, a date after today, and a second reply file each make the gate fail.
- **Not authorized:** nothing else.

## 2026-11-29 — DEC-2026-11-29-ta-r4-draft-eaf-qc-and-kriging-wording: DRAFT (c)/(e) allele-frequency finding, correction and kriging post-lock diagnostic inserted in the wording Carter approved (Q-158DISC); 15.8g

- **Decider:** Carter, 2026-11-29, in chat, after the orchestrator showed him the full line 1. Q-158DISC,
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-8-Q-158DISC-reply-2026-11-29.txt` (sha256 `be346a9c2c018131df229a70f419d165f5eb8b4ff960fe2042ee0ae59809239f`, stated in the 15.8g resume message), written by the orchestrator, committed as received;
  line 2 `Carter reply (verbatim, selected option): Approve as written`. Line 1 is cmp-equal to
  data/r4/tmp/w3f/q158/disc_question_15_8f4.txt (sha256 `047cb4c2bdbec90e568e3f80d05fb92e3f6ddd918b9e3bb939080ecd5558e7d4`). Gated by
  gate_158.sh (Q-158DISC block, full file name) under DEC-2026-11-29-ta-r4-q158disc-reply-date-rule; record
  data/r4/tmp/w3f/q158/gate_disc_15_8g.txt (NCs: file-name date before line 1, date after today, a second reply file,
  label `Hold — do not insert`, one byte changed, one sha256 character changed: each rc 2; real gate rc 0).
- **Passages (sha256 of the 15.8f4 files, == the passages parsed from line 1 between « and », == HANDOFF
  W3f158f4_Q158DISC_pending):** (1) disc_sentence_15_8f4.txt `e7909438ac65d5b741063627dd4eaf6e7d9d1e19f3c29a2ed21d46d66eff9371`; (2)
  disc_clause_15_8f4.txt `bfae7d87acfca20c42a38f8eede4bb4bd741c8fd1124359c058d576f64083b83`; (3) disc_counts_15_8f4.txt
  `4b99390c486e70a19910471cc980cfc73dce3c613e051248d46d137265045892`; (4) disc_kriging_15_8f4.txt `4b2533ab3ccd14e359b98d5e4f6a919e5c2285a213bd3d024859d42dbe0a6fbc`. Every manifest
  sha256 in line 1 equals sha256sum now (data/r4/tmp/w3f/q158/disc_checks_15_8g.txt).
- **Orchestrator note (verify of 15.8f4 Task 3):** that <verify> returned rc 1 only because it greps passage 1 for
  `pilot`, while the 15.8f4 PLAN's own <disclosure> template requires "The pre-lock pilot fits (Purpose) were run
  before this check and are not re-run." Carter approved the text containing it. The grep was the mis-specified part;
  every other verify check returned rc 0.
- **Passage 4 commits to code that does not exist yet:** reporting `kriging_rss` for every production fit by allele key
  needs the frozen run_susie_rss.R and run_aggregation.py changed before the lock. Tracked as HANDOFF OPEN
  `W3f158f4_kriging_all_fits_reporting` for Carter; not written here.
- **Carried 15.8f4 DECs (re-gated through gate_15_8g.txt):** DEC-2026-11-28-ta-r4-eafqc-nc-table-corrected,
  DEC-2026-11-28-ta-r4-eafqc-minld-before-rule-corrected, DEC-2026-11-28-ta-r4-eafqc-untouched-scope-corrected.
- **Not authorized:** any other wording; any src, frozen-script, fit or pilot change; OSF, push or lock.

```text
Question Q-158DISC (2026-11-28): wording of the DRAFT allele-frequency and kriging text (15.8f4), after your Q-158QC answer "C4". Each passage is filled by script from the committed manifests listed at the end; values marked "cited, not measured" come from the literature or a release description, and every other number is measured here. (1) New sentences in (c), after the sentence ending "so no catalog or panel changed.": «Allele-frequency check: of the 216,330 asthma EUR rows that share an oriented allele key with a type 2 diabetes EUR row, 69 have complementary effect-allele frequencies (the two sum to within 0.1 of 1 and differ by more than 0.2); at the 60 of them with at least three frequency sources (the other EUR inputs and 1000 Genomes Phase 3 EUR, 503 samples), the asthma value is the outlier at 19 and the type 2 diabetes value at 11 (18 and 11 where 1000 Genomes agrees with the others), and each of the 19 asthma values equals the GBMI release file. Before fitting, one rule is applied to the 8 summary-statistics inputs: a row is removed where, with at least three frequency sources at the same allele key (the other inputs of the same ancestry and 1000 Genomes), its EAF is complementary to every other source and those agree, 1000 Genomes among them. In the 31 region windows it removes 30 of 1,595,398 rows (asthma EUR 18 of 376,093, asthma AFR 0 of 260,362, BMI EUR 0 of 24,881, hypertension EUR 0 of 103,923, stroke EUR 0 of 107,674, stroke AFR 1 of 91,998, type 2 diabetes EUR 11 of 376,940, type 2 diabetes AFR 0 of 253,527; A/T and C/G SNVs are not filtered by this rule; 0 of them outside the variant catalog), changing 35 (fit, variant) pairs in 31 of 815 production fits; no fit's eligibility under the 16,000-variant cap or its LD-overlap bounds changes; variant catalogs and LD panels are unchanged. The production fits, colocalizations and QTL_A3 / QTL_A2 read the filtered inputs; QTL_legacy and the earlier-pipeline (legacy) route read the unfiltered files, so E7 and every comparison of earlier-pipeline with current results include these removals as an additional source of difference. Frequency agreement does not show which allele BETA refers to; the check is a frequency check. The pre-lock pilot fits (Purpose) were run before this check and are not re-run.» (2) In (c), replaces «Inputs (sha256 recorded before production; production jobs read the oriented copies of these summary statistics listed below, and every production fit, colocalization and QTL job verifies the sha256 of those copies, the variant catalogs and the harmonized QTL files it reads; a mismatch or an unlisted input fails the job):» with «Inputs (sha256 recorded before production; production jobs read the oriented, frequency-filtered copies of these summary statistics listed below, and every production fit, colocalization and QTL job verifies the sha256 of those copies, the variant catalogs and the harmonized QTL files it reads; a mismatch or an unlisted input fails the job):», and «Production jobs read, and verify by sha256 in every production job, copies of these files written in the variant catalog's allele orientation (below): asthma EUR `2634c5b4128a1c872bf5daea7bc905c9012c964f9acb3980032f9dd85b4ccbce`; asthma AFR `ef8896f6ef295cafcac8e1abf13508b2291c248b99e5c6ed10800ee74748ac78`; BMI EUR `ed3a72763964870d0dbfaaa989e7b72fd002301ff31102e085ee38c702f6fee8`; hypertension EUR `49a337bc77fa23bb21c581155bd18d16aa7e7b3044c801887b1d2047955e80d1`; stroke EUR `4b8d42ce93f356872adaa2260c259c5aba00581b7a33fd36013a4291f4fa035e`; stroke AFR `27b6e32ebc70e520d495fe4593db745f8cf3418394342d0b533b77f9f585617e`; type 2 diabetes EUR `039d1c010cbc49d19e7d7d999df367843dda9c0f0e0de0ecd59154ca71fb7880`; type 2 diabetes AFR `33568f858525e3d8373079928d80474b71302de3c59f0f4ac1b38a58f37e697d`.» with «Production jobs read, and verify by sha256 in every production job, copies of these files written in the variant catalog's allele orientation (below) and then filtered by the allele-frequency rule (below): asthma EUR `dbd48b516537c9c962def17d3e7b637a950510f8c10a309d9a0086ab1dc23fc8`; asthma AFR `ef8896f6ef295cafcac8e1abf13508b2291c248b99e5c6ed10800ee74748ac78`; BMI EUR `ed3a72763964870d0dbfaaa989e7b72fd002301ff31102e085ee38c702f6fee8`; hypertension EUR `49a337bc77fa23bb21c581155bd18d16aa7e7b3044c801887b1d2047955e80d1`; stroke EUR `4b8d42ce93f356872adaa2260c259c5aba00581b7a33fd36013a4291f4fa035e`; stroke AFR `a19be6c499a3b12b9b06bec922c99c1b453385368993be4aa130d9e0a759e72f`; type 2 diabetes EUR `2dd457a0d1cc34c6fd6f082f9b99f515ea35b65b9e463e4500a4c42177de5b7d`; type 2 diabetes AFR `33568f858525e3d8373079928d80474b71302de3c59f0f4ac1b38a58f37e697d`; the oriented copies before the filter: asthma EUR `2634c5b4128a1c872bf5daea7bc905c9012c964f9acb3980032f9dd85b4ccbce`; asthma AFR `ef8896f6ef295cafcac8e1abf13508b2291c248b99e5c6ed10800ee74748ac78`; BMI EUR `ed3a72763964870d0dbfaaa989e7b72fd002301ff31102e085ee38c702f6fee8`; hypertension EUR `49a337bc77fa23bb21c581155bd18d16aa7e7b3044c801887b1d2047955e80d1`; stroke EUR `4b8d42ce93f356872adaa2260c259c5aba00581b7a33fd36013a4291f4fa035e`; stroke AFR `27b6e32ebc70e520d495fe4593db745f8cf3418394342d0b533b77f9f585617e`; type 2 diabetes EUR `039d1c010cbc49d19e7d7d999df367843dda9c0f0e0de0ecd59154ca71fb7880`; type 2 diabetes AFR `33568f858525e3d8373079928d80474b71302de3c59f0f4ac1b38a58f37e697d`.». (3) In the measured-counts row, replaces «above 16,000: A2_identity 0 of 145; A3_1kg 0 of 145; A3_1kg_isect 0 of 145; A3_ukb 4 of 145; A3_ukb_isect 0 of 145; AFR504_A3 3 of 30; AFR661_A2 3 of 30; AFR661_A3 3 of 30; total 13; pre-LD rows equal the orientation manifest in 83/83 measured fits.» with «above 16,000: A2_identity 0 of 145; A3_1kg 0 of 145; A3_1kg_isect 0 of 145; A3_ukb 4 of 145; A3_ukb_isect 0 of 145; AFR504_A3 3 of 30; AFR661_A2 3 of 30; AFR661_A3 3 of 30; total 13; pre-LD rows equal the orientation manifest less the rows the allele-frequency rule removes in 83/83 measured fits.». (4) In (e), after the E5 sentence, adds «After the lock, the per-fit `kriging_rss` result is also reported for every production fit (variants with logLR > 2 and |z| > 2, by allele key, with their count over the fit's variants) as a diagnostic of allele and LD mismatch in the summary statistics; it is never used to remove variants or to change a fit.» (reporting it for every production fit by allele key needs code before the lock, not made here: run_susie_rss.R, a frozen script, records only the outlier count and maximum logLR, and the E5 table covers the real-LD arms only). Rule parameter: config/ta_r4/eaf_qc_rule.yaml sha256 77ed3a49193929b1390d0d96dad3847e201d7d6de7f612087591c98f00a13495. Insert as written? Manifests: sumstats_r4_orientation_eaf_asthma_eur_complement.tsv cea895fc9b445bf511107a3068325aa78ad7b478c0458153281ceed579ef3ffc; sumstats_r4_orientation_eaf_asthma_eur_complement_crosstab.tsv 531cfe77ccad8a05fd57e435f427f462776fe8293c20f1e992418e9148ddf433; eaf_qc_candidates_removed.tsv 54d167366ab7eab8b5f72917c6944b80b18fdb32c1d97b90e53d5862b1a3e15f; eaf_qc_candidates_crosstab.tsv 8ce8dd51a19da8da5f65c366a9e3d701387944a5c4b1c28be0e466d0af1a58b4; eaf_qc_candidates_fit_keys.tsv 6e7bc8ce6ae6bdfaf15e65ddd757b3d8c6306fcce97b2a7b010b9e756c35ce08; eaf_qc_applied.tsv 5dfd269faea00132066f08a7131ddc9a793edb96abfe5724cef9c7db604cc770; w3f_fit_eligibility_eafqc.tsv 140aedd3ffc85e6476213587ae2cf0fcd4b182c37c36f4aba3e78e3494db1d02; w3f_fit_eligibility.tsv 1058dd643d97d2ddae71011f30ecafcc73d3c920f369d535e77ad673dde2554f; eaf_qc_ld_bounds.tsv 8013735889cd1d3bf7b40f968f2d5ec06f7fb2821186853e316fee8382e32a64; sumstats_r4_sha256.tsv b62afc891e750561cfbe36a13322c02576582b98d49bf95c4137e4cd587f119d; sumstats_r4_orientation.tsv 1859babb79432b4e3bb33f77b29f78fde2a2b10b6a331b918d852d6d128986c9
Carter reply (verbatim, selected option): Approve as written
```

## 2026-12-01 — DEC-2026-12-01-ta-r4-w3f-15-9-prelock-fixups: the 10 open pre-lock items are closed in 15.9 as Carter decided them (Carter, Q-159BATCH1, Q-159BATCH2)

- **Decider:** Carter, 2026-12-01. Replies written by the orchestrator and committed as received at 5c2bc705:
  Q-159BATCH1, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159BATCH1-reply-2026-12-01.txt` (9 lines, sha256 `fbfacc3f648b501652abd010cbaec4049c58d89a3320cf6965ae6459369b523a`); labels Q1
  `Record and disclose (Recommended)`, Q2 `Extend the guard (Recommended)`, Q3 `Record 'none', disclose (Recommended)`,
  Q4 `Implement as approved (Recommended)`. Q-159BATCH2, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159BATCH2-reply-2026-12-01.txt` (7 lines, sha256
  `a98a8c5babe0889936507b09262a8f3053db0e7da6f8266142b8090337488326`); labels Q1 `Relabel denominator (Recommended)`, Q2 `State the 0.1 tolerance (Recommended)`,
  Q3 `Correct the scope (Recommended)`. Each label asserted as its whole `Carter reply Q<n> (verbatim, selected option): …`
  line, `tail -n 1` == the last Q line. Gated by data/r4/tmp/w3f/q159/gate_159.sh; record data/r4/tmp/w3f/q159/gate_15_9.txt
  (real gate rc 0; NCs one byte changed in the staged copy, Q1 label `Other`, sha256 pin replaced: each rc 2, on both
  files; real gate rc 0 after).
- **Mapping (plan ta-r4-W3f-15-9-prelock-fixups):**
  - Q-159BATCH1 Q1 → W3f158g_R1_effective_priors: run_coloc_pair_r4.R and the r4 QTL path of run_qtl_coloc.R record
    the requested and the effective priors (Tasks 4, 4b); disclosed in the DRAFT (Ranges F-H).
  - Q-159BATCH1 Q2 → W3f158g_R5_guard_scope: job_guard refuses an OpenBLAS corename other than the env lock's; FINAL
    aggregation's cross-purity Rscript runs under the guard (Tasks 5, 9).
  - Q-159BATCH1 Q3 → W3f158g_R9_failure_policy: an exhausted retry ladder writes an early exit `ladder_exhausted`, not an
    identity-LD fit; a coloc.susie error is recorded as method none, `coloc_susie_error` (Tasks 2, 4, 4b, 7); disclosed
    in the DRAFT.
  - Q-159BATCH1 Q4 → W3f158f4_kriging_all_fits_reporting: fit JSONs carry the kriging outlier keys and n_tested; table
    kriging_all_fits covers every production fit (Tasks 2, 8).
  - Q-159BATCH2 Q1 → W3f158g_R8_denominator_label; Q2 → W3f158g_Q7_agree_tolerance; Q3 → W3f158g_Q16_purity_109_scope:
    DRAFT wording only, drafted in Range F and shown to Carter once at Q-159WORD before any insertion.
- **No decision needed (planned fixes):** W3f158g_R4_numeric_readers (round-trip parse at the threshold readers, Task 6),
  W3f158g_R6_fit_inventory (config/ta_r4/expected_fits.tsv; FINAL aggregation refuses a missing or extra fit, Task 7),
  W3f158g_cs_cross_purity_header (comment only, Task 5).
- **Files changed:** run_susie_rss.R (D-28 lift, own DEC below), commands.py, validate_r4_fits.py,
  run_coloc_pair_r4.R, run_qtl_coloc.R, run_qtl_group_r4.py, aggregate_qtl_coloc.py (only if Task 4b's probe needs it),
  job_guard.py, cs_cross_purity.R (header), assign_tiers.py, run_aggregation.py, estimands.py, new expected_fits.py and
  config/ta_r4/expected_fits.tsv, tests, the DRAFT, records. Every one of these code and config files is in
  r4_lock_gate.LOCKED_PATHS (measured 2026-12-01, 30 entries), which binds only after the lock (git diff from the lock
  commit); no pin exists for them except run_susie_rss.R's, and none is created. The only re-pin is R_CODE_REF
  (tests/m3/test_source_freeze_pins.py).
- **D-15 (Track B):** run_qtl_coloc.R is shared with Track B and changes only behind `--record-priors-and-errors`
  (default false; r4 QTL_A3 / QTL_A2 pass true; QTL_legacy and Track B qtl_coloc.smk do not). assign_tiers.py's
  round-trip parse also applies to Track B tier jobs: a parse-exactness change, so a value can differ from before only
  in its last bits and only where the old parse was inexact. Full tests/m3 runs in Ranges C and E as the isolation
  check.
- **Not authorized:** decision_rules.yaml (stays `locked: false`; n_regions_min 7), a production fit or pilot re-run,
  OSF posting, a push, the W4a-T3 lock; DRAFT text other than what Carter approves at Q-159WORD.

```text
Questions Q-159BATCH1 (2026-12-01), the 15.9 pre-lock decisions asked in one batch (HANDOFF w4a_checkpoint.production_blockers):
Q1 (R1 priors): coloc.abf (arm A1) silently lowers p1/p2 to 1/(nsnps+1) when nsnps·p ≥ 1; coloc.susie (the SuSiE arms) does not, and run_coloc_pair_r4.R records the requested, not the used, priors. What should 15.9 do?
Carter reply Q1 (verbatim, selected option): Record and disclose (Recommended)
Q2 (R5 guard): the approved (k) text says every production job refuses another CPU/BLAS, but the final aggregation's cross-purity step runs outside the guard, and the guard records the OpenBLAS core type without refusing a wrong one.
Carter reply Q2 (verbatim, selected option): Extend the guard (Recommended)
Q3 (R9 policy): what happens when a real-data fit exhausts its retry ladder, or coloc.susie errors, after the lock?
Carter reply Q3 (verbatim, selected option): Record 'none', disclose (Recommended)
Q4 (kriging): the approved passage promises a per-fit, by-allele-key report for every production fit, but run_susie_rss.R records only counts and aggregation reports only the real-LD arms.
Carter reply Q4 (verbatim, selected option): Implement as approved (Recommended)
```

```text
Questions Q-159BATCH2 (2026-12-01), wording corrections to already-approved DRAFT text (15.8g review findings):
Q1 (R8): the approved DRAFT passage says '30 of 1,595,398 rows'; that denominator counts only rows present in the catalog (1,598,153 total minus 2,755 off-catalog). Correct the wording?
Carter reply Q1 (verbatim, selected option): Relabel denominator (Recommended)
Q2 (Q7): the approved passage says the other sources 'agree' without saying how close. The code uses a pairwise EAF difference of at most 0.1. State the tolerance?
Carter reply Q2 (verbatim, selected option): State the 0.1 tolerance (Recommended)
Q3 (Q16): the approved pilot-fit paragraph says 'the 109 credible-set components of the 20 production-panel fits'; the 109 are the components with more than 100 members, in 12 of the 20 fits. Correct it?
Carter reply Q3 (verbatim, selected option): Correct the scope (Recommended)
```

## 2026-12-01 — DEC-2026-12-01-run-susie-rss-ladder-none-and-kriging-keys-unfreeze: D-28 lifted a fourth time for two opt-in options in run_susie_rss.R (Carter, Q-159BATCH1 Q3, Q4)

- **Decider:** Carter, 2026-12-01, Q-159BATCH1 (file and sha256 in DEC-2026-12-01-ta-r4-w3f-15-9-prelock-fixups;
  gated by gate_159.sh):

```text
Q3 (R9 policy): what happens when a real-data fit exhausts its retry ladder, or coloc.susie errors, after the lock?
Carter reply Q3 (verbatim, selected option): Record 'none', disclose (Recommended)
Q4 (kriging): the approved passage promises a per-fit, by-allele-key report for every production fit, but run_susie_rss.R records only counts and aggregation reports only the real-LD arms.
Carter reply Q4 (verbatim, selected option): Implement as approved (Recommended)
```

- **Scope (plan 15.9, Range B).** The fourth W3f §B.6 (D-28) lift, after N1, 15.5a and 15.7f
  (DEC-2026-11-20-run-susie-rss-exact-purity-unfreeze). Exactly two new options, each strict true/false (any other
  value stops), default `false`:
  - `--ladder-exhausted-none`: with `true`, a fit whose retry ladder returns no fit writes an early-exit JSON / RDS
    with status `ladder_exhausted` and its ladder status, never an identity-LD fit.
  - `--kriging-outlier-keys`: with `true`, d3_ld_quality also carries `outlier_keys` (sorted CHR:POS:REF:ALT of the
    variants n_outliers counts, in the summary statistics' REF:ALT orientation after the allele-aware join; always a
    JSON array) and `n_tested`; no other field and no fit number changes.
  commands.fit_command passes `true` for both for every non-legacy production arm, next to `--exact-purity true`.
  With the default `false` the Track B finemap.smk rule, the repro arms, the E8 simulation's in-process use of the
  script's functions and every other caller keep today's path unchanged. D-28 is otherwise in force.
- **Re-pin:** `R_CODE_REF` → the Range B landing commit, in its own commit.
- **Not authorized:** decision_rules.yaml (stays `locked: false`), a production fit, OSF posting, a push.

## 2026-12-02 — DEC-2026-12-02-ta-r4-draft-15-9-wording: DRAFT (c)/(f)/(h)/(k) 15.9 disclosures inserted in the wording Carter approved (Q-159WORD)

- **Decider:** Carter, 2026-12-02, after the orchestrator showed him data/r4/tmp/w3f/q159/word_15_9/show.md once. Q-159WORD,
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159WORD-reply-2026-12-02.txt` (2 lines, sha256 `c051899c657c7652055e2e89c50f427fe1ee246106576bfb6ff07c37ed469afd`, stated in the Range H resume message), written by the orchestrator;
  line 2 `Carter reply (verbatim, selected option): Approve as written`. Line 1 == `Question Q-159WORD (2026-12-02): ` +
  data/r4/tmp/w3f/q159/word_15_9/question.txt (sha256 `49087044f297306817f66ccfb4527c5555c60fa9a26552cbe9525b65cb9088e4`). Gated by gate_159.sh (Q-159WORD,
  2-line mode); record data/r4/tmp/w3f/q159/gate_15_9_H.txt (NCs: one byte changed in the staged copy, label
  `Hold — do not insert`, sha256 pin replaced, question text replaced: each rc 2; real gate rc 0 before and after).
- **Passages (data/r4/tmp/w3f/q159/word_15_9, sha256 pinned in word_15_9.sha256):** (1) R1, new in (f) after the
  R1.anchor sentence, R1.txt `e1f5c69315de300b2d0bc152ca6032e4831d679bc065b46fc6c3ad53ea97c9ba`; (2) R9, new in (k) after the R9.anchor sentence, R9.txt
  `e7eeb0df9973ee3e8b4ddd6d2f453cbf3a546ede0eafa46a18172b5aee15a4e1`; (3) R8, in (c), R8.old → R8.txt `2388b1611bf77d2f4de161fca747b136157c9b55c2d11fe1802ff2b95cd49ff2`; (4) Q7, in (c), Q7.old → Q7.txt
  `2fb973f7931bd2921a2f625598602daa69402e6d70dd8be5b6158bd9c021872c`; (5) Q16, in (h), Q16.old → Q16.txt `c06745cc37c201940668c757fad48b2f77a33c09a9cb40cd2ccfce0067e22a2a`. Inserted byte for byte in Range H (Task 12) after this record; no executor rewording.
- **Declared spec updates (the dry-run set, word_15_9/expected_spec_updates.txt):** test_eaf_qc_disclosure.py CORRECTION
  template (Q7 tolerance clause, R8 denominator label); test_prelock_pilot_fits.py approved-paragraph test applies the
  approved Q16 replacement to the F15 record inside the test (the approved F15 record file is not edited).
- **Not authorized:** any other wording; any src, frozen-script, fit or pilot change; OSF, push or lock.

```text
Question Q-159WORD (2026-12-02): wording of the five 15.9 DRAFT changes (your Q-159BATCH1/2 answers), filled by script from the code and committed manifests; nothing is inserted before your answer. (1) New, in (f) after "p1 = p2 = 1×10⁻⁴ for every arm.": «`coloc.abf` (A1 rows, `fallback_abf` rows and the QTL fallback) replaces p1, p2 or p12 by 1/(n + 1) when n × p ≥ 1, n being the number of variants in that trait's data (p1, p2) or shared by both (p12) (coloc 5.2.3); at p1 = p2 = 1×10⁻⁴ this applies from n = 10,000 variants. `coloc.susie` does not adjust the priors, so A1 and fallback rows can use different effective priors from `coloc.susie` rows, in the trait-pair and the QTL layer alike. Every trait-pair output and every QTL_A3 / QTL_A2 output records the requested priors and the priors coloc used (NA where coloc returned none, as for method `none` rows).» (2) New, in (k) after "such fits enter colocalization as method `none` rows (d).": «A production fit whose retry ladder ends without a fit is recorded as an early exit with status `ladder_exhausted` (it is not refitted with R = I), is listed in E4 with that status and enters colocalization as a method `none` row; a trait-pair `coloc.susie` error is recorded as a method `none` row with reason `coloc_susie_error` and the error message. Both count as outputs for exact coverage. Trait-pair `none` rows are counted by reason in `row_drops` (n_none_fit_early_exit, n_none_coloc_susie_error); a QTL_A3 or QTL_A2 `coloc.susie` error appears in `qtl_rows` with none_status `coloc_susie_error`.» (3) In (c), replaces «30 of 1,595,398 rows (» with «30 of the 1,595,398 rows present in the variant catalog (per input, of its rows present in the catalog: » (4) In (c), replaces «and those agree» with «and those agree within an allele-frequency difference of 0.1» (5) In (h), replaces «the 109 credible-set components of the 20 production-panel fits» with «the 109 credible-set components with more than 100 members, in 12 of the 20 production-panel fits,» The approved kriging sentence in (e) is true of the code as it stands (table `kriging_all_fits`, one row per fit of the 820-fit inventory), so no clause is added to it. Two existing DRAFT tests that pin the old strings of (3)-(5) get matching updates.
Carter reply (verbatim, selected option): Approve as written
```

## 2026-12-03 — DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon: the four 15.9 review findings left OPEN (F2-F5) are closed in 15.9b as Carter decided them (Carter, Q-159REV, Q-159REVINT)

- **Decider:** Carter, 2026-12-03. Replies written by the orchestrator and committed as received:
  Q-159REV at 1089f5f5, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REV-reply-2026-12-03.txt` (9 lines, sha256
  `bc28170e4b1a715314c0be86dfefb6c4beadc5e19c940ed02389c69d92054ec9`); labels Q1 `Refuse + verify hashes (Recommended)`, Q2 `Freeze + check digest (Recommended)`,
  Q3 `Keep error, count it (Recommended)`, Q4 `Extend R9: record 'none' (Recommended)`. Q-159REVINT at 9ca4465d,
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVINT-reply-2026-12-03.txt` (7 lines, sha256
  `55b6adc553b3a6743190f3074c71e1fe6a082f5663921ecbc47674213b6480b5`); labels Q1 `Named exemption (Recommended)`, Q2 `Like R9 rows (Recommended)`,
  Q3 `Data outcomes only (Recommended)`. Each label asserted as its whole `Carter reply Q<n> (verbatim, selected option): …`
  line (`grep -qxF`), `tail -n 1` == the last Q line. Gated by data/r4/tmp/w3f/q159/fo/gate_159b.sh (scratch, not
  committable; sha256 `3fb89458b0aab0b22ce9d6f8f4652aeca6c1fbdcfd9553cea7ded29e72e6d2b9`); record data/r4/tmp/w3f/q159/fo/gate_15_9b.txt (parent gate_159.sh rc 0 first;
  real gate rc 0; NCs one byte changed in the staged copy, Q1 label replaced, sha256 pin replaced: each rc 2, on both
  files; the empty Q-159REVWORD and Q-159REVQ slots exit 2).
- **Mapping (plan ta-r4-W3f-15-9b-review-followon):**
  - Q-159REV Q1 → F2: FINAL cross-purity refuses a missing comparison panel and re-verifies the sha256 of every LD
    panel, summary-statistics file and variant catalog it reads before any guard call, Rscript or table (Range M2).
  - Q-159REV Q2 → F3: the env lock manifests/env_lock_r_coloc_job.tsv is frozen (r4_lock_gate.LOCKED_PATHS, added
    with the DRAFT text naming it, Range P) and job_guard --blas-pinned checks the libopenblas digest and the
    (name, version, build, md5) package set against it (Range M).
  - Q-159REV Q3 → F4: run_susie_rss.R keeps the kriging_rss error text (`d3_ld_quality.kriging_error`) and
    aggregation counts kriging failures (Range N; D-28 lift in its own DEC below).
  - Q-159REV Q4 → F5: no-shared-variant A1 pairs and coloc.abf errors are recorded as method `none` rows with a reason
    (Range N2).
  - Q-159REVINT Q1 (Carter's decision): the five A3_ukb × HLA_6p21 fits (D-24; expected_fits `HLA`) have no A3_1kg
    comparison panel by design and get the cross-purity note `no_comparator_panel`, a named exemption from the F2
    refusal. Measured in Range L (data/r4/tmp/w3f/q159/fo/panel_coverage_15_9b.tsv): 820 inventory fits, every one in a
    CROSS_PURITY pair, none lacks its own panel, exactly 5 lack a comparison panel, all (A3_ukb, *, EUR, HLA_6p21).
  - Q-159REVINT Q2 (Carter's decision): the new `none` rows count like the R9 rows: in row_drops (n_none_* by reason)
    and in exact coverage (n_output / n_method_none), and in no rate denominator.
    - **Correction note (appended 2026-12-04, 15.9b Range K; the line above is kept as written):** "in no rate
      denominator" is imprecise. The new `none` rows (no_shared_variants, coloc_abf_error), like the R9 rows, enter no
      estimate computed from posteriors, but the `none` rows of a fine-mapped arm remain pair rows of that arm's E4
      no-credible-set rates in (e), as the approved F5 passage (Q-159REVWORD) states. The Q-159REVINT Q2 question's
      phrasing ("Q-DEN A keeps 'none' rows out of every rate denominator") was imprecise; Carter's answer "Like R9 rows"
      is what the code does. Confirmed by Carter 2026-12-04, no code change
      (`.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9b-followups-decided-2026-12-04.txt`
      item 1, committed b8fb6375).
  - Q-159REVINT Q3 (Carter's decision): on the QTL fallback only a coloc.abf error becomes method `none`
    (`coloc_abf_error`); a QTL no-shared-variant result and every other fallback exit stay hard failures.
- **Planner choices (one line each):** every non-HLA `panel_missing` is refused at FINAL whatever its n_cs (the literal
  Q1); a `kriging_failed` fit without the `kriging_error` field (old producer) gets note `no_kriging_error`, refused at
  FINAL; the E8 simulation inherits F5 through coloc_pair_core (no simulate_coloc_r4.R edit); the LOCKED_PATHS change
  lands in the same commit as the DRAFT text naming the env lock (Range P).
- **D-15 (Track B):** run_qtl_coloc.R is untouched; the qtl_abf change is opt-in (`--abf-error-none`, passed only for
  QTL_A3 / QTL_A2); QTL_legacy byte-identical.
- **Range L records (scratch, sha256 of the scripts):** data/r4/tmp/w3f/q159/fo/scripts/ inv_panels_inputs.py
  `a1e77553f7c50bfbabcefbf3ccf6e7bb45688cb8c97f32477f1e60fea2a2a681`, env_lock_measure.py `7ded6f028905cee4ace287bb9808efd0fa0784279fe58ae2ac53d81f0ac3c057`,
  fixture_sites.py `456fe5c7dcac5f88e53e1564ca1504c2f6f1a9f755ae317c3d01402be1c1ddf2`, none_sites.py `adafddd76956df6c36502ebaae8f68fba206fe8cd049383200363dbf4cd556f4`,
  draft_sites.py `f145780679e4f01e5ff7982850c2dc225aa5e9ab68d505c38c77aff76c499435`, citations.py `66ff5ceb1142c6d72290ff67ae3838fe1d2193fba297af522a75d4d92c060f88`.
- **Not authorized:** decision_rules.yaml (stays `locked: false`; n_regions_min 7), a production fit or pilot re-run,
  OSF posting, a push, the W4a-T3 lock; DRAFT text other than what Carter approves at Q-159REVWORD.

```text
Questions Q-159REV (2026-12-03), the four 15.9 review findings left OPEN for Carter (ta-r4-W3f-15-9-AMENDMENT-REVIEW-as-received.md):
Q1 (F2): the FINAL cross-purity step carries on (with a note) when a comparison panel is missing, and nothing re-checks the checksums of panels, sumstats or catalogs at FINAL. What should FINAL do?
Carter reply Q1 (verbatim, selected option): Refuse + verify hashes (Recommended)
Q2 (F3): the job guard reads its expected OpenBLAS core type from manifests/env_lock_r_coloc_job.tsv, which is not a locked path, and checks version/paths/core type but not the library digest or full package list.
Carter reply Q2 (verbatim, selected option): Freeze + check digest (Recommended)
Q3 (F4): a kriging_rss failure in a fit is noted as 'kriging_failed' and its error text discarded; the approved passage promises kriging is reported for every production fit.
Carter reply Q3 (verbatim, selected option): Keep error, count it (Recommended)
Q4 (F5): no-shared-variant A1 pairs, a coloc.abf error and a failed QTL fallback are hard failures with no stated disposition (your R9 policy covered only ladder exhaustion and coloc.susie errors).
Carter reply Q4 (verbatim, selected option): Extend R9: record 'none' (Recommended)
```

```text
Questions Q-159REVINT (2026-12-03), three readings of the Q-159REV answers that the 15.9b planner found the code does not support literally (asked before Range M; ta-r4-W3f-15-9b-review-followon-PLAN.md):
Q1 (F2): five A3_ukb x HLA_6p21 fits have no A3_1kg comparison panel by design (D-24); a literal refusal would block FINAL whenever one has a credible set. How should FINAL treat those five fits?
Carter reply Q1 (verbatim, selected option): Named exemption (Recommended)
Q2 (F5): Q-DEN A keeps 'none' rows out of every rate denominator. Should the new 'none' rows count in the drop-table and exact-coverage counts only, the same as the existing R9 rows?
Carter reply Q2 (verbatim, selected option): Like R9 rows (Recommended)
Q3 (F5): which failed-QTL-fallback outcomes become method 'none' with a reason?
Carter reply Q3 (verbatim, selected option): Data outcomes only (Recommended)
```

## 2026-12-03 — DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze: D-28 lifted again to keep the kriging_rss error text in run_susie_rss.R (Carter, Q-159REV Q3)

- **Decider:** Carter, 2026-12-03, Q-159REV (file and sha256 in DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon; gated by
  gate_159b.sh):

```text
Q3 (F4): a kriging_rss failure in a fit is noted as 'kriging_failed' and its error text discarded; the approved passage promises kriging is reported for every production fit.
Carter reply Q3 (verbatim, selected option): Keep error, count it (Recommended)
```

- **Earlier D-28 lifts:** DEC-2026-11-03-run-susie-rss-json-cs-purity-unfreeze,
  DEC-2026-11-04-run-susie-rss-cap-after-ld-restriction-unfreeze, DEC-2026-11-17-run-susie-rss-unique-allele-key-guard-unfreeze,
  DEC-2026-11-20-run-susie-rss-exact-purity-unfreeze, DEC-2026-12-01-run-susie-rss-ladder-none-and-kriging-keys-unfreeze.
- **Scope (plan 15.9b, Range N).** Only under `--kriging-outlier-keys true`: d3_ld_quality gains `kriging_error`
  (null when kriging_rss succeeds; the error message when it errors; `kriging_rss returned no conditional_dist` when
  its result has no usable conditional_dist). With the default `false` the path is byte-identical; no fit number
  changes. D-28 is otherwise in force.
- **Re-pin:** `R_CODE_REF` (tests/m3/test_source_freeze_pins.py) → the Range N landing commit, in its own commit.
- **Not authorized:** decision_rules.yaml (stays `locked: false`), a production fit, OSF posting, a push.

## 2026-12-04 — DEC-2026-12-04-ta-r4-draft-15-9b-wording: DRAFT (d)/(e)/(k)/(l)/(m) 15.9b disclosures inserted in the wording Carter approved (Q-159REVWORD); env lock frozen

- **Decider:** Carter, 2026-12-04, in person, after the orchestrator showed him data/r4/tmp/w3f/q159/fo/word_15_9b/show.md
  once. Q-159REVWORD, `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVWORD-reply-2026-12-04.txt` (2 lines, sha256 `0204482e2376540c38429abfedde1ead019554fbb6f1da07d1566b1387de2805`, stated in the Range P resume message), written by the
  orchestrator; line 2 `Carter reply (verbatim, selected option): Approve as written`. Line 1 == `Question Q-159REVWORD (2026-12-04): ` +
  data/r4/tmp/w3f/q159/fo/word_15_9b/question.txt (sha256 `0803e5e0ff57d1c181fdedbc984d0d64295fc8c0f4ab13392bc87e7f4fdd178b`). Gated by gate_159b.sh (Q-159REV,
  Q-159REVINT, Q-159REVWORD; Q-159REVWORD in 2-line mode); record data/r4/tmp/w3f/q159/fo/gate_15_9b_P.txt (real gate rc 0;
  NCs: one byte changed in the staged copy, label `Hold — do not insert`, sha256 pin replaced, question text replaced:
  each rc 2).
- **Passages (data/r4/tmp/w3f/q159/fo/word_15_9b, round-4 final, sha256 pinned in word_15_9b.sha256):** (1) F2, new in (e)
  after the F2.anchor sentence, F2.txt `d27edda84e780fc7751075b8351c3580acb61b0f446d77b331dc1e3a0b9e4274`; (2) F3, in (k), F3.old → F3.txt
  `d7fe11cf474ff527d3d60d2b00c9cff65ccf901b2d32ccf2aee0813ea0c3d0c5`; (3) F4, new in (e) after Q-158DISC passage 4, F4.txt
  `b57d0386fc70e1e5fb80e618e9c3b4d48f04ddd66e1da3aceaf45d3f05b2899c`; (4) F5, in (k), the Q-159WORD R9 passage (F5.old) → F5.txt
  `cc6833f0c3d184f799f4a9ba170b2947cf6f2a82794c8a15eed8a851efecebd1`; (5) D, new in (d) after D.anchor, D.txt
  `1581778c2d21aa2ec098845cca2fe7de48ad19c81cfba9741e1967460ad92b4f`; (6) L, new in (l) after L.anchor, L.txt
  `55ddec11f17ac35970af50a460f2470c69bc381981721b7cbd9fb5fa5385744b`; (m) frozen list M.old → M.txt
  `facee3a8d83f95e9fd771378de5da2a50e55e38ec067dc5b82a470d0a9caba97`; Pre-Paste PP.old → PP.txt
  `e06c9f2e5f822b8dcdbfc40b7088068847e6a82c6dc0b9aeab77e8d045bb20e4` (31 entries). Inserted byte for byte in Range P (Task 10)
  after this record; no executor rewording.
- **Env lock frozen:** `manifests/env_lock_r_coloc_job.tsv` added to `r4_lock_gate.LOCKED_PATHS` (after
  `qtl_harmonized_sha256.tsv`) in the same commit as the DRAFT text that names it.
- **Declared spec update (the dry-run set, word_15_9b/expected_spec_updates.txt):** test_prelock_disclosure_15_9.py
  `test_draft_15_9_disclosures_match_code_and_manifests` R9_RE (pins the replaced R9 passage; F5 replaces it).
- **Not authorized:** any other wording; any src change other than the LOCKED_PATHS line; a fit or pilot change; OSF,
  push or lock; config/ta_r4/*.yaml.

```text
Question Q-159REVWORD (2026-12-04): wording of the 15.9b DRAFT changes (your Q-159REV / Q-159REVINT answers on F2-F5), filled by script from the code; nothing is inserted before your answer. (1) F2, new, in (e) after "Fits that exited early, or have no credible set, are listed with that note.": «Final aggregation writes no table if the comparison panel of any fit that did not exit early is missing, except for the 5 exploratory `A3_ukb` fits at HLA_6p21, which have no admissible comparison panel; those that did not exit early are listed with note `no_comparator_panel`; before computing cross-evaluated purity it re-checks the sha256 of every LD panel, summary-statistics file and variant catalog that purity reads against `manifests/panels_*.tsv`, `manifests/sumstats_r4_sha256.tsv` and `manifests/catalogs_sha256.tsv`, and writes no table if any is not listed or differs.» (2) F3, in (k), replaces «(the version is pinned there, with its exact package list)» with «(the version is pinned there, and the environment's exact package list is recorded in the environment lock `manifests/env_lock_r_coloc_job.tsv`; such a job also refuses an OpenBLAS library whose sha256, or an environment whose package records (name, version, build, md5), differ from that lock)»; (m)'s frozen list gains the env lock (replaces «and the earlier fits' set-count table `manifests/fit_cs_json_vs_rds.tsv`.» with «and the earlier fits' set-count table `manifests/fit_cs_json_vs_rds.tsv`, and the environment lock of the production jobs that run in the R environment `manifests/env_lock_r_coloc_job.tsv`.») and the internal reference table's count becomes «`r4_lock_gate.LOCKED_PATHS` (31 entries; env lock added W3f 15.9b)». (3) F4, new, in (e) after the approved kriging sentence: «A fit for which `kriging_rss` fails is listed with note `kriging_failed`, without counts and with the error message (`kriging_error`); the number of such fits is stated in the header of table `kriging_all_fits`, and the analysis continues.» (4) F5, in (k), replaces the approved R9 passage with: «A production fit whose retry ladder ends without a fit is recorded as an early exit with status `ladder_exhausted` (it is not refitted with R = I), is listed in E4 with that status and enters colocalization as a method `none` row; a trait-pair `coloc.susie` error is recorded as a method `none` row with reason `coloc_susie_error` and the error message. A trait pair whose two traits share no variant in an A1 analysis (matched or all variants) or in `fallback_abf` is recorded as a method `none` row with reason `no_shared_variants`, and a trait-pair `coloc.abf` error as a method `none` row with reason `coloc_abf_error` and the error message. All of these count as outputs for exact coverage. Trait-pair `none` rows are counted by reason in `row_drops` (n_none_fit_early_exit, n_none_coloc_susie_error, n_none_no_shared_variants, n_none_coloc_abf_error) and, like the other `none` rows, enter no estimate computed from posteriors (those of a fine-mapped arm remain pair rows of that arm's no-credible-set rates in (e)); a QTL_A3 or QTL_A2 `coloc.susie` error appears in `qtl_rows` with none_status `coloc_susie_error`, and an error of the `coloc.abf` call of their fallback with none_status `coloc_abf_error`. Any other error of a trait-pair colocalization or of a QTL_A3 or QTL_A2 fallback, including a fallback whose two inputs share no variant, makes the job fail.» (5) D, new, in (d) after "by construction it equals A1 on that set": «(where the two traits share no variant on that set, or `coloc.abf` fails, the row is a method `none` row, (k))» (6) L, new, in (l) after "exported with method `fallback_abf` and their posteriors in the aggregate QTL table": «(QTL_A3 / QTL_A2 rows whose fallback `coloc.abf` call fails: method `none`, (k))» One existing DRAFT test that pins the old R9 passage gets a matching update.
Carter reply (verbatim, selected option): Approve as written
```

## 2026-12-04 — DEC-2026-12-04-ta-r4-w3f-15-9b-qtl-failed-row-exit: the QTL group job fails on any failed row and drops a stale row JSON first (Carter, Q-159REVQ: Fix)

- **Decider:** Carter, 2026-12-04, answering Q-159REVQ himself (Task 11b; the one OPEN-for-Carter row of the narrow
  15.9b review, ta-r4-W3f-15-9b-REVIEW-as-received.md F1, W3f159b_REV_F1_qtl_failed_row_rerun). Reply file
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9-Q-159REVQ-reply-2026-12-04.txt` (2 lines,
  sha256 `6e9d882e5d909e10e74fe0b461ff23a73ce1f8c00645015aa6c7e8a0bbd7b720`, stated in the Range Q2 resume message),
  committed as written; line 2 `Carter reply (verbatim, selected option): Fix (give the instruction)`. Line 1 ==
  `Question Q-159REVQ (2026-12-04): ` + data/r4/tmp/w3f/q159/fo/revq_question.txt (sha256
  `fd7b011266b79dab1816d8b24e55b931fc31744147ab79951a29c25d5383f207`). Gated by gate_159b.sh (all 4 QIDs; Q-159REVQ slot filled in Range Q2
  with F, S, D and label `Fix (give the instruction)`); record data/r4/tmp/w3f/q159/fo/gate_15_9b_Q2.txt (real gate rc 0;
  NCs on Q-159REVQ: one byte changed in the staged copy, label `Accept as disclosed (no change)`, sha256 pin replaced,
  question text replaced: each rc 2).
- **Instruction (the option description Carter selected):** "A new small range: main exits non-zero on any failed row,
  stale row JSON is removed first, with tests. Then a review, then J."
- **Range Q2 implements it:** `run_qtl_group_r4.run_row` removes `{odir}/{qtl_row_id}.json` of the row it is about to
  recompute before running it (no other file is touched), so a row that now fails leaves no JSON behind; `main` returns
  1 with the stderr line `ROW FAILED n=<k>` (and writes no done marker) when any row returned None. The coverage check is
  kept. Applies to every QTL arm; the JSON bytes a row writes are unchanged (QTL_legacy byte-identical on the start-runner
  cases; a stale JSON of a row that now fails is removed for every arm, which is the fix). Tests first in
  tests/ta_r4/test_qtl_failed_row_exit.py (T-Q2a..T-Q2d). No wording change: the approved (k) sentence "makes the job
  fail" becomes true on reruns.
- **Not authorized:** any DRAFT wording change; config/ta_r4/*.yaml; LOCKED_PATHS; a fit, pilot or production run; OSF,
  push or lock. Next: a review of the Q2 diff, then Range J.

```text
Question Q-159REVQ (2026-12-04): Narrow 15.9b review finding F1 (W3f159b_REV_F1_qtl_failed_row_rerun): the approved (k) wording says any QTL_A3 / QTL_A2 fallback error other than a coloc.abf error "makes the job fail", but run_qtl_group_r4.run_row only returns None on such a failure (FALLBACK FAILED, a none with another reason, SET or PRIORS MISMATCH) without deleting that row's earlier JSON, coverage() checks only that the expected file names exist, and main exits 0 unless a file is missing or extra, so a rerun into an output directory that still holds the row's older JSON exits 0 (stubbed run_group ({None: 1}, [], []) gave rc 0; a first run with no older JSON does fail via coverage; the behaviour predates 15.9b, 0ca16af9); a fix needs code in the frozen path src/python/ta_r4/run_qtl_group_r4.py (main exits non-zero when any row failed, and/or run_row removes the row JSON before trying it) plus tests and a new range, with no change to the approved wording.
Carter reply (verbatim, selected option): Fix (give the instruction)
```

## 2026-12-05 — DEC-2026-12-05-ta-r4-w3f-15-9c-qtl-none-statuses: qtl_susie_failed, qtl_dataset_invalid and too_few_snps stay method `none`; 15.9c measures their counts without any SuSiE fit and discloses them in DRAFT (l) (Carter, Q-159C)

- **Decider:** Carter, 2026-12-04 17:32 EST, in person (Q-159C). Record
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-qtl-susie-failed-decided-2026-12-04.txt`
  (orchestrator-written, committed 83a867a2; 7 lines, sha256 `db056536a2b791825ceb5de1343bb1347b1573b97cfefb6a06ed88708fcd02a1`;
  unchanged since 83a867a2). Quoted below from `git show HEAD:` (cmp-equal to the committed blob). Origin of the question:
  Carter's 15.9b follow-ups, item 2,
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9b-followups-decided-2026-12-04.txt` (b8fb6375;
  14 lines, sha256 `957f747ff08ceb16546bb14f964dd624418941392c533e9a8a44b0956bb7aec6`), line 4:
  `Carter's reply (verbatim): "go with thewe recommendations. i agree"` (typo is Carter's).
  Both gated by data/r4/tmp/w3f/q159c/gate_159c.sh (decision-record mode; sha256
  `e44f79ccbcf8300b8d41f9be2add5bc4f450fd43743c443e354e2cb450fae4b8`), which first runs gate_159b.sh (Q-159REV, Q-159REVINT,
  Q-159REVWORD, Q-159REVQ; rc 0); record data/r4/tmp/w3f/q159c/gate_15_9c_A.txt (real gate rc 0; NCs one byte changed in the
  staged copy, asserted line 4 replaced, sha256 pin replaced: each rc 2 for both records; the Q-159CWORD slot exits 2 until
  filled).
- **Decision:** QTL rows with status `qtl_susie_failed`, `qtl_dataset_invalid` and `too_few_snps` stay method `none`. No
  code change. The three statuses are disclosed in DRAFT clause (l). The measured counts are shown to Carter once, with the
  (l) wording, at Q-159CWORD, where he may revisit Q-159C (`Revisit` → the plan STOPs and a new plan is written).
- **Planner choices (ta-r4-W3f-15-9c-qtl-none-statuses-PLAN.md, revision 5, plan-checks 1–4):**
  - Measurement = the production R scripts stopped just before the first SuSiE call: an R_PROFILE stub replaces
    `susieR::susie_rss` / `coloc::runsusie`; it acts only on an exact script path, verifies the install, prints
    `R4_STOP_ARMED` / `R4_STOP_INSTALLED` lines, fails closed (rc 98); a fit-ran tripwire aborts the whole measurement.
  - Measurement code outside `r4_lock_gate.LOCKED_PATHS`: src/python/prelock_tools and src/snakemake/scripts/prelock_tools;
    no production code changes.
  - Names-only stand-in GWAS fits for A3_1kg / A2_identity (captured names, no fit); the existing repro_routeL fits for
    QTL_legacy (a repro arm).
  - Fidelity before any count is used: F1 (legacy script) – F4 (current script, pilot fits) from named provenance sources;
    F2 real vs stand-in on a pre-declared sample; F3 early exits vs eligibility; S over overlap-passing rows only.
  - An RJ canary on fixtures with the production argv shapes (rc 97 + both stderr lines + no sentinel) before any real-data run.
  - Cost threshold 1,000 core-hours for the three arms (≈ 4.3 × the committed 232.8 core-hour production estimate) or more
    than 6 sequential array submissions → the pre-declared fallback: only `empty_qtl` and `gwas_unnamed` exact per row;
    panel-branch rows outcome-exact (`too_few_snps`) or bounds (`too_few_snps_or_hard_fail`); everything else `not_measured`.
  - run_coloc_pair_r4.R `qtl_bridge` is not a none-row source (hard failure via `fail("BRIDGE", …)`); not measured.
  - `qtl_susie_failed` is not measurable before the fits; `reached_runsusie` is its upper bound.
- **Push-state records corrected (Range A):** origin m3-W2-aou-deltas at 43f325c8 (ls-remote 2026-12-05; da5c19e2 an
  ancestor). HANDOFF `ta_r4_w3f_15_9_progress.pushed` and `ta_r4_w3f_15_9b_progress_2026_12_04.pushed` (old under
  `pushed_PRE_15_9c_push`); 15.9b SUMMARY push line (CORRECTED note appended, old words kept). 83a867a2's earlier correction
  (`*_PRE_15_9c_close`, STATE SUPERSEDED heading) confirmed present and not rewritten.
- **Not authorized:** any SuSiE call on real data; any change under LOCKED_PATHS or to manifests/prelock_pilot_fits.tsv; a new
  file under data/r4/results; config/ta_r4/*.yaml (locked: false; confirmatory.n_regions_min 7); OSF, push or lock.

```text
Carter decision on 15.9c question Q-159C (2026-12-04 17:32 EST), recorded by the orchestrator.

Question (from W3f-carter-15-9b-followups-decided-2026-12-04.txt item 2): should QTL rows with status qtl_susie_failed stay method `none` or make the job fail?
Carter's reply (verbatim, typed in person in the main session): "it stays none"

Context: Carter answered before the 15.9c status counts were measured. The counts will be shown to him in the (l) wording approval (Q-159CWORD), and he can revisit this answer there.
Consequence: no code change for qtl_susie_failed; all three statuses (qtl_susie_failed, qtl_dataset_invalid, too_few_snps) stay method `none` and are disclosed in DRAFT clause (l).
```

## 2026-12-06 — DEC-2026-12-06-ta-r4-draft-15-9c-wording: DRAFT (l) discloses the QTL none statuses (too_few_snps, qtl_dataset_invalid, qtl_susie_failed) with their pre-fit counts, in the wording Carter approved (Q-159CWORD)

- **Decider:** Carter, 2026-12-06 10:50 EST, in person in the main session, after the orchestrator showed him
  data/r4/tmp/w3f/q159c/word_15_9c/show.md (sha256 `e8c312f5be3a18578bab893297e2c4ae470e4645ebf79d52122eaeee41371ef1`) once. Carter typed
  "Approev", which the orchestrator read as option 2, `Approve as written` (options in plan order, none Recommended:
  1 Hold — do not insert, 2 Approve as written, 3 Reword, 4 Revisit Q-159C: qtl_susie_failed fails the job, 5 Other).
  Q-159CWORD reply `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9c-Q-159CWORD-reply-2026-12-06.txt` (2 lines, sha256 `a83f58d1cbb97b906971d8fed6b296eb9a20d14917c7fef0b20c844d0d97ae2b`, stated in the Range D2 resume message and
  equal to `sha256sum` of the file), written by the orchestrator, committed as written; line 2
  `Carter reply (verbatim, selected option): Approve as written`. Line 1 == `Question Q-159CWORD (2026-12-06): ` + data/r4/tmp/w3f/q159c/word_15_9c/question.txt (sha256
  `4ed7a47786ea2e078006ada2cab58f9ffe3db9a79431495062d80804a550be87`). Gated by data/r4/tmp/w3f/q159c/gate_159c.sh (Q-159CWORD slot filled
  in Range D2, 2-line mode; with Q-159C and FOLLOWUPS-159B in decision-record mode and gate_159b.sh rc 0); record
  data/r4/tmp/w3f/q159c/gate_15_9c_D2.txt (real gate rc 0; NCs on Q-159CWORD: one byte changed in the staged copy, label
  `Hold — do not insert`, sha256 pin replaced, question text replaced: each rc 2).
- **Q-159C stands:** Carter did not revisit Q-159C ("it stays none", DEC-2026-12-05-ta-r4-w3f-15-9c-qtl-none-statuses).
  `qtl_susie_failed`, `qtl_dataset_invalid` and `too_few_snps` stay method `none`; no code change.
- **Passage (data/r4/tmp/w3f/q159c/word_15_9c, round 3, audited APPROVE AS WRITTEN, sha256 pinned in word_15_9c.sha256):**
  l_qtl_none.txt `2c1bfe68a2f8a0a10bc9a6bb3435253ac77e9477b1f73ecc17f71616bccc77e7` (2469 bytes), new in (l) right after the
  anchor l_qtl_none.anchor `87ab89c7916e4fc4eab50ecf41b075b7b61e0cb44a7990a086c9a64531787354` ("So are rows for which `coloc.susie` returns no summary or no finite PP.H4.").
  Written by data/r4/tmp/w3f/q159c/word_15_9c.py (sha256 `81af33c6ce5fa50bbdd38804c15457e533f5fa4219be54e9e3a9f25f2d6b0ad6`) from code behaviour
  (T-B3 branch fixtures, word_15_9c_fixtures.py) and manifests/qtl_none_status_counts.tsv (# mode full). Inserted byte for
  byte in Range D2 (Task 8) after this record by data/r4/tmp/w3f/q159c/insert_15_9c.py; no executor rewording.
- **Declared spec updates:** none (the dry-run set data/r4/tmp/w3f/q159c/word_15_9c/expected_spec_updates.txt is empty).
- **New test:** tests/ta_r4/test_prelock_disclosure_15_9c.py (test W3): the passage once, right after the anchor; status
  names from the T-B3 fixtures through run_row and aggregate_qtl_coloc.method_columns; counts, totals and exact / bound
  classes from manifests/qtl_none_status_counts.tsv; arm stages from arms.arm_stage. Not r4_heavy (runs in QUICK).
- **Pre-Paste:** one RESOLVED row for W3f159c_qtl_none_statuses (Carter Q-159C, Q-159CWORD; commits; plan).
- **Not authorized:** any other wording; any src change; any change under r4_lock_gate.LOCKED_PATHS (the DRAFT is not in
  it); a fit, pilot or production run; config/ta_r4/*.yaml (locked: false; confirmatory.n_regions_min 7); OSF, push or lock.

```text
Question Q-159CWORD (2026-12-06): Should the audited (l) passage in show.md, which discloses the QTL rows kept with method `none` (too_few_snps, qtl_dataset_invalid, qtl_susie_failed) with their pre-fit counts, be inserted into DRAFT clause (l) as written?
Carter reply (verbatim, selected option): Approve as written
```

## 2026-12-06 — DEC-2026-12-06-ta-r4-w3f-15-9d-prelock-review-fixes: the pre-lock review's F1–F3 are fixed in code before the lock and D1–D4, D6 disclosed; D5 keeps the approved Q-158DISC sentence unless Range A's check says otherwise (Carter, in person, 2026-12-06)

- **Decider:** Carter, 2026-12-06, in person (AskUserQuestion), recorded by the orchestrator in
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-prelock-review-decided-2026-12-06.txt`
  (committed 8d3270b6; 11 lines; sha256 `c1cb188fde30ddb20e72ac8711883bf30a88284edf9abe43133fc24720096c5b`, equal to the Range A resume message). Quoted from `git show HEAD:`
  (cmp-equal to the working-tree file). Gated by data/r4/tmp/w3f/q159d/gate_159d.sh (sha256
  `d7b90eafdfe554432c63ac08027cc38d3530ebe77181b7ad7cc1b52f0f0cafe9`; decision-record mode: staging copy of the committed blob + cmp, sha256 pin, no CR, N = 11, lines 4, 8 and 9
  asserted whole and at their line numbers; it first runs `gate_159c.sh Q-159C FOLLOWUPS-159B Q-159CWORD`, rc 0). Record
  data/r4/tmp/w3f/q159d/gate_15_9d_A.txt: real gate rc 0; NCs one byte changed in the staged copy, line 8's label
  replaced, sha256 pin replaced: each rc 2; the 2-line slots Q-159DF1, Q-159DWORD, Q-159DD5, Q-159DAPPR exit 2 until
  filled.

```text
Carter's in-person answers, 2026-12-06 (AskUserQuestion; recorded by the orchestrator, verbatim selected options)

Question 1 (~16:17 EST): Before the W4a-T3 lock: the last outside (Codex) review of the whole draft was the 15.9b one. 15.9c then added one passage to (l), which went through 3 wording audits but was never reviewed as part of the full draft. Run one more whole-draft review before you lock the values?
Carter reply (verbatim, selected option): Review first
Selected option text: Run the same brief-blind Codex review on the current draft, record what it finds and how each finding is handled, commit and push. Then show you the lock values. Takes about 30–60 min.

Question 2 (~16:40 EST): The pre-lock Codex review of the full draft (28 findings, pushed as f39c4452) left 9 open items, none in your approved 15.9c passage. Three are gaps between the code and the draft: F1, L_saturated counts credible sets against the raw LD matrix while a regularized fit's sets use R_reg; F2, LD panel bytes are not hash-checked in the simulation or QTL jobs; F3, FINAL does not tie each result to a successful post-lock job. Five are omissions (D1 SuSiE n is a mean N; D2 how the simulation samples causal variants; D3 simulation rates pooled over regions; D4 E7 flipped share summed over fits; D6 the sign-flip symmetry assumption). One is D5, '31 of 815' vs the 820-fit inventory, in your approved Q-158DISC wording. How should these be handled before the T3 lock?
Carter reply (verbatim, selected option): Fix F1–F3 in code
Selected option text: Change the code for F1 (a frozen path, which could change fits), F2 and F3 before the lock, and disclose D1–D4 and D6. Slower, and F1 may mean re-running fits.

Orchestrator reading (not Carter's words): D5 is not named in the selected option; it keeps the approved Q-158DISC sentence unless Carter says otherwise.
```

- **Decisions (Carter's):** "Review first" (done: f39c4452). "Fix F1–F3 in code": change the code for F1, F2 and F3
  before the lock and disclose D1–D4 and D6. Line 11 of the record is the orchestrator's reading, not Carter's words.
- **D5 reading (planner; no Carter question by default):** D5 is not in the selected option, so the approved Q-158DISC
  sentence stays as approved: 815 is the admissible-fit denominator of that measurement and (e) names the 5 exploratory
  A3_ukb HLA_6p21 fits elsewhere. Range A checked the one fact that could make the sentence inaccurate (data/r4/tmp/w3f/q159d/
  d5_check_15_9d.tsv; script d5_check_15_9d.py sha256 `084b575e8c805664d45db58199c4a1c4a70d7e6ebefe7ef2cf78493743afd5db`):
  step 1, the 15.8f4 counting logic (data/r4/tmp/w3f/q158/disc_text_15_8f4.py, sha256
  `e88eeba774d41de9de06995ba75f048e87a27126c2bfbefc755ec9aef53c2fdf`, on the committed eaf_qc_candidates_fit_keys.tsv), gives
  35/31/815 (expected 35/31/815: OK); step 2, n_var_removed re-derived per fit key with
  ta_r4.eaf_qc_candidates' own functions (window rows, catalog, panel keys, fit_key_sets) equals the manifest for
  815 of 815 keys (0 mismatches: OK); step 3 applies the same derivation to the 5 exploratory
  fits (HLA panel keys extracted by the 15.8f3 extractor after its sha256 check, Slurm 2359298). Result: `D5 hla_changed_pairs=2 hla_changed_fits=1` (asthma n_var_removed=2; bmi n_var_removed=0; hypertension n_var_removed=0; stroke n_var_removed=0; t2d n_var_removed=0): the rule removes 2 (fit, variant) pairs from 1 of the 5 exploratory fits, which the approved sentence ("31 of 815 production fits") does not count. By the plan this triggers Q-159DD5 at the wording STOP (Task 12; the executor proposes, Carter decides); until then the approved Q-158DISC sentence stays unchanged.
- **Planner choices (ta-r4-W3f-15-9d-prelock-review-fixes-PLAN.md, revision 3, plan-check passed):**
  - F1 is measured first, on saved fits, with no SuSiE fit: post-hoc `susie_get_cs` / `in_CS` / `get_purity` on saved
    fit objects only; `susieR::susie`, `susie_rss`, `susie_suff_stat` and `coloc::runsusie` stubbed to a sentinel + quit 97
    (verified install); the measurement code lives outside LOCKED_PATHS (src/python/prelock_tools,
    src/snakemake/scripts/prelock_tools).
  - F1 fix: for a retained fit3, R_cs is susieR's own standardized form, `M_reg = regularize_ld(R, LD_REG_EPS)`;
    `XtX = (mean_n - 1) * M_reg; csd = sqrt(diag(XtX) / (mean_n - 1)); csd[csd == 0] = 1; cov2cor(t((1 / csd) * XtX) / csd)`
    when n is passed, else `cov2cor(M_reg)`; otherwise R_cs = R (identity path: its own matrix). Values and dim equal
    susieR's own Xcorr (attributes stripped). Rejected: plain `cov2cor((n - 1) * M_reg)` (up to 2.2e-16 off); Xcorr = raw
    R_reg (a no-op, its off-diagonals equal R's); scaling min_abs_corr by (1 + eps) (right counts, not the fit's matrix);
    deriving only L_saturated from fit$sets (leaves the sweep on the other matrix).
  - F2: verify_inputs on the LD panels in the QTL group, coloc (modes with --ld-panel) and simulation jobs against the panel
    manifests, plus a receipt-byte check in run_coloc_pair_r4.R check_fit_panel; writing the verified digest into job
    outputs is not in scope (the option names verification only).
  - F3: a done record after success for every job whose outputs FINAL reads, production AND repro stage (QTL_legacy's
    r4_qtl_group / r4_qtl_aggregate / r4_qtl_tiers in the repro_routeL invocation); QTL group outputs enumerated by
    `group_outputs` (runner bytes unchanged); FINAL binds each result file to a success record matching its bytes
    (production: lock_sha == the lock, exec_sha a descendant, guard record sha256); no repro exemption; DRAFT tolerates a
    missing lock record.
  - Q-159DF1 is asked only if the measurement finds a CURRENT_SCRIPT fit `affected`, `possibly_affected_*` or
    `not_measurable`; otherwise recorded as skipped by rule.
  - Wording audited by fresh read-only agents until APPROVE AS WRITTEN (cap 5 rounds), shown to Carter once (Q-159DWORD).
- **Execution notes from the rev-3 plan-check (orchestrator's resume message; binding on later ranges):**
  - I-1: the plan's memory premise for F1 ("R_cs plus one temporary") is not accurate: a measured cov2cor build peaks at
    about 7 p × p matrices and the susie fit at about 7.3. The premise is corrected here; Task 6 records the measured value.
  - I-2: run_susie_rss.R cleans up after forming R_cs with `rm(list = intersect(c("XtX","M_reg","csd"), ls()))` and
    `invisible(gc())`.
  - I-3: test_run_aggregation `final_repo` takes `provenance_skip=()` as an explicit parameter before `**inputs`.
- **Range A measurements (data/r4/tmp/w3f/q159d/):** RJ unchanged from 15.9c (rj.txt; susieR 0.14.2). F1 fits in scope
  (f1_fits_15_9d.tsv): CURRENT_SCRIPT 67 pilot non_converged JSONs (planner counted 65; bmi_determinism has 17, not 15)
  + 22 repro_routeC; LEGACY_SCRIPT 22 (repro_routeL); R2_SCRIPT 3 (repro_sh2b3_r2); converged_regularized 0; all RDS and
  panels present. Pins (pins_15_9d.tsv): every CODE pin on run_susie_rss.R follows R_CODE_REF; historical refs untouched.
  F2 (f2_panels_15_9d.tsv): 186 distinct panels read by production fit / coloc / QTL / simulation jobs and QTL_legacy,
  all listed in their manifests and sha256-equal on re-hash (Slurm 2359155, f2_rehash.tsv); every production caller of
  check_fit_panel reads fits with an LD receipt (f2_callers_15_9d.tsv). F3 (f3_reads_15_9d.tsv, confirmed by an
  instrumented FINAL fixture run): FINAL reads production fit JSON / RDS, coloc and A1 JSON, QTL_A3 / QTL_A2 summary and
  tiers, QTL_A3 row JSONs, tierable summary and GWAS-for-tiers table, simulation cells, and the repro-stage QTL_legacy
  summary and tier table; 7 rules write them (f3_rules_15_9d.tsv). Citations: every quoted <context> fact present
  (citations_15_9d.tsv). Push state: origin/m3-W2-aou-deltas at f39c4452dbd1d3902e09e184675a7750e0a7e59a (git ls-remote); f39c4452 IS pushed; 8d3270b6 and
  later are local only.
- **Not authorized:** any SuSiE / coloc fit on real data, a change under data/r4/results, config/ta_r4 values
  (locked: false; confirmatory.n_regions_min 7), OSF, a lock, a push.

## 2026-12-06 — DEC-2026-12-06-run-susie-rss-cs-matrix-unfreeze: D-28 lifted again so the min_abs_corr sweep and L saturation in run_susie_rss.R use the retained fit's correlation matrix (Carter, in person, 2026-12-06)

- **Decider:** Carter, 2026-12-06, record `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-prelock-review-decided-2026-12-06.txt` (sha256 `c1cb188fde30ddb20e72ac8711883bf30a88284edf9abe43133fc24720096c5b`; file and gate in
  DEC-2026-12-06-ta-r4-w3f-15-9d-prelock-review-fixes), lines 8 and 9:

```text
Carter reply (verbatim, selected option): Fix F1–F3 in code
Selected option text: Change the code for F1 (a frozen path, which could change fits), F2 and F3 before the lock, and disclose D1–D4 and D6. Slower, and F1 may mean re-running fits.
```

- **Earlier D-28 lifts:** DEC-2026-11-03-run-susie-rss-json-cs-purity-unfreeze,
  DEC-2026-11-04-run-susie-rss-cap-after-ld-restriction-unfreeze, DEC-2026-11-17-run-susie-rss-unique-allele-key-guard-unfreeze,
  DEC-2026-11-20-run-susie-rss-exact-purity-unfreeze, DEC-2026-12-01-run-susie-rss-ladder-none-and-kriging-keys-unfreeze,
  DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze.
- **Scope (plan 15.9d, Range C):** `run_susie_with_ladder` returns a `regularized` element, and R_cs is assigned after each
  ladder call (with the I-2 cleanup). Nothing else in the file changes: kriging_rss, estimate_s_rss and annotate_susie
  stay on R; no new JSON key; fits whose kept fit is not fit3 are byte-identical. D-28 is otherwise in force.
- **Re-pin:** `R_CODE_REF` (tests/m3/test_source_freeze_pins.py) → the Range C landing commit, in its own commit; historical
  differential refs are never re-pinned.
- **Not authorized:** LEGACY_SCRIPT (data/r4/legacy_code/run_susie_rss_3dd76df.R) or any data/r4/legacy_code file, config
  values, any fit on real data, OSF, a push, the lock.

## 2026-12-06 — DEC-2026-12-06-ta-r4-w3f-15-9d-q159df1-rerun-later: Q-159DF1 answered "Re-run affected fits later" (= plan option 3); F1 code lands in 15.9d Range C, no fit runs in 15.9d, the affected and not-measurable pre-lock fits are re-run in a new plan after 15.9d (Carter, in person, 2026-12-06)

- **Decider:** Carter, 2026-12-06, in person (AskUserQuestion), recorded by the ORCHESTRATOR in
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DF1-reply-2026-12-06.txt` (2 lines; sha256
  `1640b34c6782c370d9d326d55690785bbaf3603f3871b588bc7507e1a0b6640e`, equal to the Range C resume message).
  The reply file was written and committed by the orchestrator in 62a27cff (before Range C started); Range C did not
  write, edit or stage it. Quoted by `cat` (cmp-equal to `git show 62a27cff:` and to HEAD's blob):

```text
Question Q-159DF1 (2026-12-06): The F1 measurement of the pre-lock fits (no SuSiE fit; manifest l_saturation_matrix_measurement.tsv) finds 35 fits from the current run_susie_rss.R that meet the rule for this question: 31 affected (in each, only the order of the credible sets listed in min_abs_corr_sweep changes; the set counts, set sizes and L_saturated stay the same) and 4 not measurable (credible-set variant names that could not be matched to the LD panel). No production fit exists yet. How should these pre-lock fits be handled?
Carter reply (verbatim, selected option): Re-run affected fits later
```

- **Label mapping:** the orchestrator showed Carter shortened option labels ("Hold — do not proceed", "Disclose",
  "Re-run affected fits later", plus Other); the verbatim selected label `Re-run affected fits later` is the plan's
  option 3, `Re-run the affected fits in a new plan after 15.9d` (<question>, Q-159DF1). The description Carter saw:
  "Fix the code in Range C. The affected and unmeasured fits are re-run in a new plan after 15.9d, since 15.9d runs no
  fits."
- **Gate:** data/r4/tmp/w3f/q159d/gate_159d.sh Q-159DF1 slot filled with this file, its sha256, date 2026-12-06 and
  L1 = `Re-run affected fits later` (only that slot line changed; gate sha256 `aa935260b81fc3ec66e1a3cc604b6b62f6f5959ba2359d81596987dbabe3728c`, was
  `d7b90eaf…afe9`). Run BEFORE any code change (data/r4/tmp/w3f/q159d/gate_15_9d_C.txt): `gate_159d.sh DECIDED-159D
  Q-159DF1` rc 0 (gate_159c.sh Q-159C FOLLOWUPS-159B Q-159CWORD rc 0 first); NCs MUTATE, LABEL (`Disclose (keep the
  recorded pre-lock values)`), SHA and QUESTION each rc 2; the unfilled Q-159DWORD slot rc 2; the reply is tracked and
  in 62a27cff.
- **Outcome (plan <question>, option 3):** proceed to Range C; F1 code lands; NO fit runs in 15.9d (re-running a
  pre-lock fit is a SuSiE fit on real data). Range H records the OPEN HANDOFF item `W3f159d_F1_prelock_rerun`:
  the 31 `affected` CURRENT_SCRIPT fits plus the 4 `not_measurable` ones of
  manifests/l_saturation_matrix_measurement.tsv (sha256 aa5cf4f4…33cf; per the orchestrator's independent check, all
  31 differ only in credible-set order in min_abs_corr_sweep: 0 order-insensitive differences, L_saturated false→false).
- **Not authorized:** any fit on real data, a change under data/r4/results, config values, OSF, the lock, a push.
- **Range C Task 5 (F1 code; executor notes under DEC-2026-12-06-run-susie-rss-cs-matrix-unfreeze):**
  `run_susie_with_ladder` returns `regularized` (TRUE for converged_regularized and for non_converged with fit3 not
  NULL; FALSE otherwise); a small function `retained_fit_cs_matrix(M, regularized, n, eps)` (placed after the ladder)
  forms R_cs from the ladder's own matrix M exactly as the plan states (susie_suff_stat's standardized form when n
  passes the ladder's n test, else `stats::cov2cor(regularize_ld(M, eps))`; M itself when not regularized) and ends
  with the I-2 cleanup `rm(list = intersect(c("XtX", "M_reg", "csd"), ls()))` + `invisible(gc())`; M_reg is also
  removed as soon as XtX exists. It is called after each ladder call (main path: R; identity fallback: diag(p)); the
  old `R_cs <- R` / `R_cs <- diag(nrow(subset))` lines are gone. One function instead of the same block twice; values
  identical either way. T-F1h: the sweep's Xcorr is `identical()` in values and dim to the Xcorr susieR passed when it
  built fit3's sets (attributes stripped), max |difference| 0, with n and without n, for converged_regularized and
  non_converged-keeping-fit3 fixtures. susie_get_cs's own `check_symmetric` step cannot alter it under RJ / RS: Rfast
  is not installed, so `is_symmetric_matrix` is the tolerance-based `Matrix::isSymmetric`.

## 2026-12-07 — DEC-2026-12-07-ta-r4-w3f-15-9d-q159dmem-accept-memory: Q-159DMEM answered "Accept the higher memory"; the plan's memory-regression rule is waived for the F1 change in cdbb7624 only, the code stays as committed, and the later re-run plan requests about 32 GB for fits near the variant cap (Carter, in person, 2026-12-07)

- **Decider:** Carter, 2026-12-07, in person (AskUserQuestion, two rounds the same day), recorded by the ORCHESTRATOR in
  `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DMEM-reply-2026-12-07.txt` (4 lines; sha256
  `14b91cbe327d270b500cfd04b935333354d521f173fe266b05eb8ed6db3f5ef7`, equal to the resume message). Written and committed
  by the orchestrator in 919b35f6; Range C did not write, edit or stage it. Quoted by `cat` (cmp-equal to
  `git show 919b35f6:` and to HEAD's blob):

```text
Question Q-159DMEM (2026-12-07): Q-159DMEM, about cost: I can't see any dollar charge from here. On this cluster, memory is a 'billing' number Slurm uses for fair-share priority: 1 per CPU plus 0.25 per requested GB, so a 64 GB job counts 17. The clintonlab_cpu account has no usage cap set. Asking for more memory therefore doesn't cost money that I can see, but heavy use lowers queue priority, and the lab's fair-share is already low (0.05), so jobs wait longer. What counts is the memory a job requests, not what it uses. Also, the old script already needs about 20 GB at the cap, well above the 8 GB default, so the later re-run must ask for more memory whichever way you choose. Accepting the higher memory means asking for about 32 GB instead of about 24 GB for the largest fits. With that in mind, how should Range C proceed?
Carter reply (verbatim, selected option): Accept the higher memory
Round 1 question (same day, asked first): Q-159DMEM (15.9d Range C stopped): the F1 fix raises peak memory too much on the largest fits. On a synthetic fit at the variant cap whose kept fit is fit3, peak memory goes from 19.9 GB to 26.2 GB at 16,000 variants. That is about 6 GB more, and the plan's limit was 3.9 GB. The F1 fix itself is committed and its tests pass (cdbb7624), and no fit ran on real data. The extra memory is used in the sweep step, where the min-abs-corr check makes symmetry-check copies of the new matrix. A leaner way to build the matrix doesn't fix it (still +4.7 to +5.2 GB). Two one-place edits do, but both change lines outside the run_susie_rss.R area you unfroze. How should Range C proceed?
Carter round 1 reply (verbatim, free text instead of an option): does it cost money to increase to the higher memory?
```

- **Why asked:** plan 15.9d Task 6 step 2 regression rule (new − old MaxRSS > 2 × 8 p² bytes at a probed size = STOP for
  Carter). Range C stopped at 9e07c482 (progress row `C6 STOP-memory-regression 2`).
- **Measured (synthetic only, no real-data fit; data/r4/tmp/w3f/q159d/mem_15_9d.tsv, Slurm 2359845; probe harness
  c6/mem_probe.py sha256 `130efeb3…245f`; ladder forced to keep fit3, n passed, production argv A3_1kg; MiB):**
  p = 16,000: old 19,855.8, new 26,199.4, new − old +6,343.7 (limit 3,906.2);
  p = 15,458: old 18,551.5, new 24,490.2, +5,938.7 (limit 3,646.1);
  p = 15,236: old 18,031.8, new 23,917.4, +5,885.6 (limit 3,542.1).
  The extra memory is in the sweep (susie_get_cs's symmetry check copies the now-separate R_cs). Options measured
  (mem_options_15_9d.tsv): a gc() / column-block builder inside the unfrozen scope still +4.7 to +5.2 GB; E
  (`check_symmetric = FALSE` in the 4 sweep / L-saturation calls) and F (one `gc()` before the sweep) were within the
  limit but each widened the unfreeze. Carter chose neither.
- **Waiver and scope:** the plan's memory rule (Task 6 step 2, T-r4-159d-07) is waived for THIS F1 change only (commit
  cdbb7624, run_susie_rss.R sha256 `99515ad0…bda3`). cdbb7624 is unchanged: no E or F edit, no other edit to
  run_susie_rss.R; the unfreeze scope of DEC-2026-12-06-run-susie-rss-cs-matrix-unfreeze is unchanged. The rule stays in
  force for any later change.
- **Baseline finding (data/r4/tmp/w3f/q159d/mem_baseline_finding.txt):** the OLD script (start 8d3270b6) already peaks
  at 18–20 GB at the cap (19,855.8 MiB at 16,000; 18,031.8 MiB at 15,236), far above config/pipeline.yaml
  `default_mem_mb: 8000`, independent of F1 (instrumented run: kriging_rss and estimate_s_rss each eigen-decompose the
  p × p R; old peak after estimate_s_rss).
- **Consequence:** the later re-run plan (HANDOFF item `W3f159d_F1_prelock_rerun`, OPEN, recorded in Range H) and any
  production fit job near the variant cap must request about 32 GB (new peak ~26 GB at 16,000 variants plus headroom;
  the old script alone would need ~24 GB). config/pipeline.yaml is NOT changed now: it is outside this plan's scope
  (and a config change is forbidden by the plan). The finding is carried to Range H in
  data/r4/tmp/w3f/q159d/mem_finding_for_range_H.txt.
- **Carter's cost question (round 1, verbatim line 4) and the answer he was given before round 2:** on this cluster
  memory is a Slurm billing weight used for fair-share priority, not a dollar charge seen from here: partition compute
  `TRESBillingWeights=CPU=1.0,Mem=0.25G` (1 per CPU + 0.25 per requested GB); no GrpTRES / GrpTRESMins / MaxTRES cap on
  the clintonlab_cpu association; lab fair-share ~0.05 (higher requests lower queue priority). Evidence re-read
  2026-12-07: data/r4/tmp/w3f/q159d/memq/billing_check_C2.txt.
- **Gate:** data/r4/tmp/w3f/q159d/gate_159d.sh gains the Q-159DMEM slot (file, sha256, date 2026-12-07,
  L1 = `Accept the higher memory`, N = 4 with lines 3–4 asserted whole; the tail-line check now applies to N = 2 slots
  only); gate sha256 `05115e5593d031a5c4815de574d29c42c14dc460ca8281f7db0f3aef1a6a0bcf` (was `aa935260…728c`). Record data/r4/tmp/w3f/q159d/gate_15_9d_C2.txt:
  `gate_159d.sh DECIDED-159D Q-159DF1 Q-159DMEM` rc 0; NCs MUTATE, LABEL (`E: skip sweep symmetry check`), SHA, QUESTION,
  line-4 text and a wrong-slot label each rc 2; the reply's sha256 equal before and after.
- **Not authorized:** any fit on real data, a change under data/r4/results, config values (config/pipeline.yaml,
  config/ta_r4/*, config/susie_policy.yaml), any further run_susie_rss.R edit, OSF, the lock, a push.

## 2026-12-08 — DEC-2026-12-08-ta-r4-draft-15-9d-wording: DRAFT discloses D1–D4, D6 and the F1–F3 code changes in the eight passages Carter approved as written (Q-159DWORD); the approved Q-158DISC clause stays byte-identical (Q-159DD5: Keep the approved sentence) (Carter, in person, 2026-12-08)

- **Decider:** Carter, 2026-12-08, in person (AskUserQuestion, two separate questions), after the orchestrator showed
  him data/r4/tmp/w3f/q159d/word_15_9d/show.md (sha256 `0235a7fc391e461257fd834a20d9aef776d0749451fa97654ee82287964e49fa`)
  once. Both reply files were written by the ORCHESTRATOR and committed in 12125450; no executor wrote, edited or
  staged them. Each has 3 lines: line 1 `Question <QID> (2026-12-08): ` + the package question text (question.txt
  `cfc6cd0a…10f0` / question_d5.txt `59d446ca…ee3a`), line 2 Carter's selected option, line 3 the question text as shown
  in person (adds the show.md path and the audit / dry-run status for Q-159DWORD, the replacement clause inline for
  Q-159DD5).
  - Q-159DWORD: `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DWORD-reply-2026-12-08.txt`, sha256 `b789f2d2791508f4e23fc8298dea2fdb2f983447348b0ea8e17f780714db24aa` (equal to the resume message) — **Approve as written**.
  - Q-159DD5: `.planning/phases/ta-r4-head-to-head-reanalysis-and-submission/W3f-carter-15-9d-Q-159DD5-reply-2026-12-08.txt`, sha256 `66ff18e94296ee80d68cd3aaf5450e8cf496c1ede558fe62cc940d21f0dfd514` (equal to the resume message) — **Keep the approved sentence**.
- **Gate:** data/r4/tmp/w3f/q159d/gate_159d.sh gains 3-line slots for Q-159DWORD and Q-159DD5 (file, sha256, date
  2026-12-08, label; line 1 checked exactly against the package question text, line 2 against the label, line 3
  asserted whole against line 3 of the blob committed at 12125450, whose sha256 is pinned: Q-159DWORD
  `11404500…baaf`, Q-159DD5 `e47fba2c…c1bc`); gate sha256 `188c41507a1f70aa5e0a9f6318c6d9f0b4425fc476bc29e70a56561b8a598c23` (was `05115e55…bcf`, kept as
  gate_159d.pre_F2.sh). Record data/r4/tmp/w3f/q159d/gate_15_9d_F2.txt: `gate_159d.sh DECIDED-159D Q-159DF1 Q-159DMEM
  Q-159DWORD Q-159DD5` rc 0 (gate_159c.sh Q-159C FOLLOWUPS-159B Q-159CWORD rc 0 first); NCs on each new slot — one byte
  changed in the staged copy, label `Hold — do not insert`, sha256 pin replaced, question text replaced — each rc 2;
  line-3 sha pin changed (temp copy) rc 2; both replies' sha256 equal and `git status` clean after the NCs.
- **Passages (data/r4/tmp/w3f/q159d/word_15_9d, round 3 audited `VERDICT: APPROVE AS WRITTEN`, list
  word_15_9d.sha256 `60ad10a6e782d193ba4166a8f31bae693b57daba177a8e6c8d4fb9c478a51114`), inserted byte for byte in Range F2
  as `anchor + " " + passage` in the order d1, f1, d4, d2, d3, d6, f2, f3 (f1's anchor is the d1 passage):
  d1.txt `1081dc4cffd3e7f12913380d14dc5ff121a485d9be950663544ff62ee4a62c19` (285 bytes), after d1.anchor `e2d1793e…`;
  f1.txt `029fffcba217fbe1050a4a9a301844ea04a737dd24bb57bec12ebffbefa208f0` (648 bytes), after f1.anchor `1081dc4c…`;
  d4.txt `00f7fca11616b484f7f5a47164f43f68ab62a6e9e266981dc91f5a1f5c774c99` (323 bytes), after d4.anchor `ef772de1…`;
  d2.txt `8454b2d85048e954efb43b8a2da0519b8109e055f33b4b683b00dbf01f6ce23f` (347 bytes), after d2.anchor `3ace1f92…`;
  d3.txt `a6cbdf473bafa30511a41f706ec757fcdeecb60275c1b4e5c978530e13f0aff0` (323 bytes), after d3.anchor `21715e0c…`;
  d6.txt `f7b0e7c5884272bfa32eb22c0c972302890d48cf2a7c07ba87d89e4033fb582c` (139 bytes), after d6.anchor `45f590d5…`;
  f2.txt `662b2495dd7734f0eb4c9f73d7289d4cad53fb98fbbe3bac03dcd6171e0a1f05` (728 bytes), after f2.anchor `4b94225d…`;
  f3.txt `d6439399488b7fc0f4c9b6d431d5f4d79e5f71acb614f4bd6f17f757baaa2dd4` (1474 bytes), after f3.anchor `b82c0121…`;
  Written by data/r4/tmp/w3f/q159d/word_15_9d.py (sha256 `07b18fd3d5544239898c2f3d9e9d28b2a70f96341155adc874f8b5d8cad281f6`) from code and config at HEAD and from
  fixtures; no executor rewording.
- **D5:** the approved Q-158DISC clause "changing 35 (fit, variant) pairs in 31 of 815 production fits" stays
  byte-identical; word_15_9d/d5_new_clause.txt is NOT used and the earlier-passage check keeps expecting the approved
  clause. Recorded fact (Range A D5 check, data/r4/tmp/w3f/q159d/d5_check_15_9d.tsv): the allele-frequency rule also
  changes 2 (fit, variant) pairs in 1 of the 5 exploratory A3_ukb HLA_6p21 fits (asthma; above the 16,000-variant cap
  with or without them, so skipped as too_many_variants either way); by Carter's answer they stay unstated in the DRAFT.
- **Q-159DAPPR not triggered:** word_15_9d/approved_check.tsv — 0 sentences of an approved passage (Q-158DISC,
  Q-159WORD, Q-159REVWORD, Q-159CWORD) made untrue by F1–F3. Flag carried to the later re-run plan (HANDOFF
  `W3f159d_F1_prelock_rerun`): the approved sentence "The pre-lock pilot fits (Purpose) were run before this check and
  are not re-run." must be revisited there if that plan re-runs pilot fits (show.md section 7: 30 of the 35 affected /
  not-measurable CURRENT_SCRIPT fits are pilot fits).
- **Declared spec updates:** none expected (the dry-run set word_15_9d/expected_spec_updates.txt is empty; dry run
  Slurm 2408399: 37 tests, 0 failed).
- **New test:** tests/ta_r4/test_prelock_disclosure_15_9d.py (test W4; not r4_heavy).
- **Pre-Paste:** one RESOLVED row per W4aPL key (9).
- **Not authorized:** any other wording; any change to an approved passage; any src change; any change under
  r4_lock_gate.LOCKED_PATHS (the DRAFT is not in it); a fit, pilot or production run; config/ta_r4/*.yaml (locked: false;
  confirmatory.n_regions_min 7); OSF, push or lock.

```text
Question Q-159DWORD (2026-12-08): Should the eight audited passages in show.md be inserted into the DRAFT as written, each right after its anchor: the disclosures D1 (the sample size n given to SuSiE), D2 (how simulated causal variants are drawn), D3 (simulation rates pool regions), D4 (how the E7 flipped share is pooled) and D6 (the sign-flip test's assumption), and the code changes F1 (L saturation and the min_abs_corr sweep use the retained fit's matrix), F2 (LD-panel bytes verified in QTL, simulation and colocalization jobs) and F3 (final aggregation refuses a result without a successful job record matching its bytes)?
Carter reply (verbatim, selected option): Approve as written
Question as shown to Carter in person (AskUserQuestion, options Hold / Approve as written / Reword (give the wording) with the descriptions in options.txt): Q-159DWORD: Should the eight audited passages in show.md (data/r4/tmp/w3f/q159d/word_15_9d/show.md) be inserted into the DRAFT as written, each right after its anchor? The disclosures are D1 (the sample size n given to SuSiE), D2 (how simulated causal variants are drawn), D3 (simulation rates pool regions), D4 (how the E7 flipped share is pooled) and D6 (the sign-flip test's assumption). The code changes are F1 (L saturation and the min_abs_corr sweep use the retained fit's matrix), F2 (LD-panel bytes verified in QTL, simulation and colocalization jobs) and F3 (final aggregation refuses a result without a successful job record matching its bytes). The audit's third round approved them with no findings, and the dry run failed no test.
```

```text
Question Q-159DD5 (2026-12-08): Range A's D5 check finds that the allele-frequency rule also changes 2 (fit, variant) pairs in 1 of the 5 exploratory A3_ukb HLA_6p21 fits (asthma; above the 16,000-variant cap with or without them, so it is skipped as too_many_variants either way), which the approved Q-158DISC clause "changing 35 (fit, variant) pairs in 31 of 815 production fits" does not count. Should the approved clause stay as approved, or be replaced by the wording shown in show.md?
Carter reply (verbatim, selected option): Keep the approved sentence
Question as shown to Carter in person (AskUserQuestion, options Hold / Keep the approved sentence / Replace it with the shown wording with the descriptions in options_d5.txt): Q-159DD5: Range A's D5 check finds that the allele-frequency rule also changes 2 (fit, variant) pairs in 1 of the 5 exploratory A3_ukb HLA_6p21 fits (asthma; above the 16,000-variant cap with or without them, so it is skipped as too_many_variants either way). The approved Q-158DISC clause "changing 35 (fit, variant) pairs in 31 of 815 production fits" does not count them. The shown replacement is: "changing 35 (fit, variant) pairs in 31 of the 815 admissible production fits and 2 in 1 of the 5 exploratory A3_ukb HLA_6p21 fits (asthma, above the 16,000-variant cap with or without them); no fit's eligibility under the 16,000-variant cap or its LD-overlap bounds changes;". Should the approved clause stay as approved, or be replaced by this wording?
```

## 2026-12-12 — DEC-2026-12-12-ta-r4-prereg-locks: R4 pre-registration lock values (Carter)

- **Checkpoint:** W4a-T3 (checkpoint:human-action). Recorded by `python -m ta_r4.signoff record W4a-T3 --raw-file
  ../../data/r4/tmp/signoff_W4a-T3.txt --min-date 2026-12-08` (min-date = the last DRAFT commit e0d43f03, so the
  approval post-dates the approved DRAFT); `signoff verify W4a-T3` exit 0. Sign-off: `signoffs/W4a-T3.yaml`,
  raw_sha256 dfd499993e90b100c828f2035320602a91c2f81b2b984d306833558d3eb38e1c.
- **Approved DRAFT:** .planning/amendments/osf-amendment-r4-DRAFT.md sha256
  ccd8e268fed2a57c13139c1888afbaff5e4c0b1566ad199dc83765efe9628c47 (HEAD 67a641ad).
- **Confirmatory block:** canonical sha256 9fa410aa411fc2c682a4886dd25ca98d5dfd37f6968ecffc1a0a8860003888d5 (recomputed
  from config/ta_r4/decision_rules.yaml before the reply), matching the reply.
- **Values equal the current config:** coloc_priors.yaml p12_primary 5.0e-6; decision_rules.yaml kappa_cut 0.6,
  n_both_min 10, partial_rule ×4 HETEROGENEOUS. config/ta_r4 stays `locked: false` here; W4b applies the lock.
- Carter typed the reply in person after being shown the 10 lines filled with the current config values.

```text
carter-approved 2026-12-12
p12_primary: 5e-6
kappa_cut: 0.6
n_both_min: 10
partial_rule.ci_pos_mcnemar_ns: HETEROGENEOUS
partial_rule.ci_pos_mcnemar_opposite: HETEROGENEOUS
partial_rule.ci_neg_mcnemar_ns: HETEROGENEOUS
partial_rule.ci_neg_mcnemar_opposite: HETEROGENEOUS
confirmatory_sha256: 9fa410aa411fc2c682a4886dd25ca98d5dfd37f6968ecffc1a0a8860003888d5
draft: approved
```
