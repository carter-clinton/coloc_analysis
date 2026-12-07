#!/usr/bin/env Rscript
# A6 RESOLUTION (01-01-07 result 2026-04-12): coloc.susie requires annotate_susie-style
# field additions (named pip, named sets, sld). Rather than switching to coloc::runsusie
# (which takes a coloc dataset list, not raw z/R/n -- plan pre-spec was factually incorrect),
# we call coloc:::annotate_susie(fit, snp_names, R) on each fit before saveRDS. This
# produces a .fit.rds that coloc.susie can consume directly in Wave 3. Task 1-01-02 notes.
suppressPackageStartupMessages({
  library(optparse)
  library(data.table)
  library(susieR)
  library(jsonlite)
  library(Matrix)
  library(yaml)
  library(digest)
  library(coloc)
})

`%||%` <- function(x, y) {
  if (!is.null(x)) x else y
}

# Helpers: regularize LD + structured retry ladder (REQ-2 convergence policy).
# MIN_LD_* constants are now loaded from YAML policy at runtime (see below).

regularize_ld <- function(R, eps = 1e-4) {
  R_reg <- R + diag(eps, nrow(R))
  (R_reg + t(R_reg)) / 2
}

run_susie_with_ladder <- function(z, R, policy, n) {
  L_ <- policy$L
  cov_ <- policy$coverage
  max1 <- policy$max_iter_primary
  max2 <- policy$max_iter_retry
  eps  <- policy$ld_regularization_eps

  susie_call <- function(R_use, max_it) {
    # NOTE 2026-04-29: susieR::susie_rss has no `max_iterations` formal — it forwards
    # `...` to susie_suff_stat (sufficient-statistics path) whose iteration cap is
    # `max_iter` (default 100). The previous `max_iterations = max_it` argument name
    # was silently swallowed and ignored, causing every fit to run with the default
    # max_iter=100 regardless of policy. Use `max_iter = max_it` so it propagates.
    # Bug surfaced 2026-04-29 during niter=500 re-fire (W1 Carter option-a) when the
    # patched policy YAMLs failed to lift the cap; verified against susieR 0.14.2.
    args <- list(z = z, R = R_use, L = L_, coverage = cov_, max_iter = max_it)
    if (!is.null(n) && !is.na(n) && is.finite(n)) args$n <- n
    if (!is.null(policy$n_purity)) args$n_purity <- policy$n_purity
    do.call(susieR::susie_rss, args)
  }

  fit1 <- tryCatch(susie_call(R, max1), error = function(e) NULL)
  if (!is.null(fit1) && isTRUE(fit1$converged))
    return(list(fit = fit1, status = "converged_primary", regularized = FALSE))

  fit2 <- tryCatch(susie_call(R, max2), error = function(e) NULL)
  if (!is.null(fit2) && isTRUE(fit2$converged))
    return(list(fit = fit2, status = "converged_max_iter", regularized = FALSE))

  R_reg <- regularize_ld(R, eps)
  fit3 <- tryCatch(susie_call(R_reg, max2), error = function(e) NULL)
  if (!is.null(fit3) && isTRUE(fit3$converged))
    return(list(fit = fit3, status = "converged_regularized", regularized = TRUE))

  fit_keep <- fit3 %||% fit2 %||% fit1
  if (!is.null(fit_keep) && !inherits(fit_keep, "susie"))
    class(fit_keep) <- c("susie", class(fit_keep))
  list(fit = fit_keep, status = "non_converged", regularized = !is.null(fit3))
}

# Correlation matrix of the retained fit: susie_suff_stat's own Xcorr for a kept fit3, else the ladder's matrix M.
retained_fit_cs_matrix <- function(M, regularized, n, eps) {
  if (!isTRUE(regularized)) return(M)
  M_reg <- regularize_ld(M, eps)
  if (!is.null(n) && !is.na(n) && is.finite(n)) {
    XtX <- (n - 1) * M_reg
    rm(M_reg)
    csd <- sqrt(diag(XtX) / (n - 1))
    csd[csd == 0] <- 1
    R_cs <- stats::cov2cor(t((1 / csd) * XtX) / csd)
  } else {
    R_cs <- stats::cov2cor(M_reg)
  }
  rm(list = intersect(c("XtX", "M_reg", "csd"), ls()))
  invisible(gc())
  R_cs
}

safe_region_id <- function(region_id) {
  gsub("[^A-Za-z0-9_]", "_", region_id)
}

# m3-04c Task 1b (DEC-2026-08-05-m3-ld-read-path): `ld_file` is the LD .rds that
# Snakemake DECLARED as run_finemap's `input.ld_matrix`, i.e. whatever
# src/python/ld_panel.py::resolve_ld_path selected.
#
# WHY: before this, the declared input was never passed to this script, so a
# declared `input:` absent from the rule's `shell:` was a DAG DECLARATION ONLY
# (BLOCKER-1). This function rebuilt its own path as
# file.path(ld_dir, ancestry, region_id + ".rds") -- where `ancestry` is "AFR"
# and never "AFR_aou" -- so the AoU panel was UNREACHABLE and every AFR fit fell
# silently through to the identity matrix below.
#
# 260805-23d Task 2 (m3-04c blast radius, BLOCKER-A + BLOCKER-B). The declared
# file is NO LONGER merely "tried FIRST" -- that made it a PREFERENCE, and the
# loop only `return`ed a candidate that CLEARED the quality gate, so a sub-gate
# declared panel fell through to the --ld-dir reconstruction and a plausible fit
# was emitted on the 1kG panel under a SUCCESS status (proven at the production
# thresholds 50 / 0.5 / 10). Now:
#
#   authoritative = TRUE  and the declared file EXISTS
#       -> it is the SOLE candidate. dir_candidates are NOT EVEN CONSTRUCTED in
#          that branch: a fallback that is never built cannot be silently taken.
#          Rejection is returned STRUCTURED (declared_rejected / reject_reason)
#          instead of a bare `next`.
#   authoritative = FALSE
#       -> `ld_file` is IGNORED ENTIRELY (it is not even tested for existence),
#          so every expression below reproduces 3f431ab character-for-character.
#          THIS -- not the shell rendering -- is what contains EUR / TRANS: the
#          two extra argv tokens are inert BY CONSTRUCTION. m3-04c Task 1b had
#          un-pinned EUR for every ancestry; measured on two deliberately
#          different EUR panels, r[1,2] moved 0.1 -> 0.9 while `ld_status`
#          stayed BYTE-IDENTICAL. Track A is in submission.
#
# --ld-dir is now the back-compat path for callers that pass no declared file OR
# that run with authoritative = FALSE. The value comes from config
# ld_read_path.ancestries via finemap.smk's params.ld_authoritative.
#
# SIGNATURE ORDER IS LOAD-BEARING -- do NOT "tidy" it. `authoritative` is
# inserted BEFORE `ld_file` because tests/m3/test_ld_read_path.py::T2.2 asserts
# `ld_file` is the LAST formal (so existing positional callers are unaffected),
# and it defaults to TRUE because T2.3 / T2.5 call this with `ld_file` and NO
# `authoritative` argument and require the declared file to be OPENED. TRUE is
# also the fail-loud direction for any ad-hoc caller.
#
# 260805-o7o Task 1 (m3-04c blast radius, FINDING H). `allele_aware` arms the
# 4-key (chr:pos:REF:ALT) sumstats<->panel matcher below. WHY IT EXISTS: the
# legacy CHR:POS `match()` at the fallback branch takes the FIRST panel row at a
# position and IGNORES REF/ALT entirely. Measured at HEAD, the SNP_ID branch
# matches ZERO rows against an AoU panel -- the panel's SNP_ID is
# `chr:pos:REF:ALT` (ld_npz_to_rds.R parse_variants_frame) while the AFR
# sumstats carry either an rsid or `chr:pos` -- so 100% of every AFR join fell
# through to that first-hit position match. On a multiallelic site that binds a
# variant's z to another ALT's LD row; on a transposed site it binds z to an LD
# column signed on the OPPOSITE allele, and SuSiE fits a mirrored LD structure
# with no error and no flag.
#
# WHY THE DEFAULT IS FALSE. The caller-relative fail-safe here is CHANGE NOTHING
# ([[feedback_failsafe_default_is_caller_relative]]): this argument decides which
# LD ROW a z-score is bound to, so "unspecified -> assume the new join" would
# silently move numbers for every ad-hoc caller. It is also what keeps the 22
# pre-existing tests/m3/test_ld_declared_authoritative.py fixtures and the 8
# tests/m3/test_ld_read_path.py fixtures -- none of which carry REF/ALT columns
# at all -- passing WITHOUT a single edit. The production value comes from
# config ld_read_path.allele_aware via finemap.smk's params.ld_allele_aware,
# gated on the SAME ancestry allow-list that contains AFR (and NOT EUR/TRANS).
#
# POSITION IS LOAD-BEARING TOO: `allele_aware` goes BEFORE `ld_file` because
# test_ld_read_path.py:290 asserts `ld_file` is the LAST formal, and :285 matches
# the signature with `\(([^)]*)\)` -- so NO default here may contain a
# parenthesis.
load_ld_matrix <- function(ld_dir, ancestry, region_id, subset,
                           authoritative = TRUE, allele_aware = FALSE, ld_file = NULL) {
  # THE TRAP (m3-04c Task 1b): the pre-change guard tested ld_dir ALONE, so a
  # naive --ld-file addition would still bail here whenever ld_dir was absent --
  # i.e. it would do nothing in exactly the case it exists for. Bail only when
  # NEITHER source is usable. The status string stays byte-identical for the
  # both-absent case so nothing downstream moves.
  #
  # `isTRUE(authoritative) &&` FIRST: when the declared file is not authoritative
  # it is never even stat()ed, so no branch below can observe it.
  have_ld_file <- isTRUE(authoritative) && !is.null(ld_file) &&
    nzchar(ld_file) && file.exists(ld_file)
  have_ld_dir  <- !is.null(ld_dir) && ld_dir != "" && file.exists(ld_dir)
  # A supplied-but-ABSENT declared file keeps the legacy guard (pre-existing
  # T2.6 GHOST: byte-identical "ld_dir_missing" at rc 0) -- the loud path arms
  # only when the declared file EXISTS. Leave a stderr trace so the one residual
  # silent shape is at least visible in the job log.
  if (isTRUE(authoritative) && !is.null(ld_file) && nzchar(ld_file) &&
      !file.exists(ld_file)) {
    warning(sprintf(
      "LD_DECLARED_ABSENT: declared=%s region=%s ancestry=%s -- falling back to --ld-dir",
      ld_file, region_id, ancestry), call. = FALSE)
  }
  if (!have_ld_file && !have_ld_dir) {
    return(list(R = NULL, source = NULL, status = "ld_dir_missing"))
  }

  # ---------------------------------------------------------------------
  # 260805-o7o Task 1 (FINDING H): the ALLELE-AWARE matcher.
  #
  # THE ORIENTATION CONTRACT, verified in source and load-bearing:
  #   * PANEL. src/python/plink_ld_to_npz.py:29-35 -- under plink
  #     --keep-allele-order the .bim A1 == ALT == alleles[1] and A2 == REF, and
  #     the canonical vid is {chr}:{bp}:{REF}:{ALT}. plink --r signs the
  #     correlation on A1 dosage, i.e. on ALT. --keep-allele-order is HARDCODED
  #     on every LD call (aou_ld_panel.py:2905, "MANDATORY: sign-correct LD vs
  #     GWAS z (susieR)").
  #   * SUMSTATS. harmonize_sumstats.py:255-262 sets ALT from RISK_ALLELE;
  #     harmonize_mvp.py:96-98 maps REF->OA and ALT->EA; EAF is the ALT
  #     frequency. ALT is the EFFECT allele and BETA is signed to it.
  #   => Both sides code on ALT. When the two ALTs AGREE, z and R are
  #      consistent. When they are TRANSPOSED, z must be NEGATED.
  #
  # DISPOSITIONS (all counted; a write-only counter is not observability, so
  # every one of these reaches the region JSON, the per-region estimate_s
  # receipt and finemap_summary.tsv):
  #   chr:pos hit + (REF,ALT) exact      -> KEEP, orient +1   `exact`
  #   chr:pos hit + (REF,ALT) transposed -> KEEP, orient -1   `flipped`
  #   palindromic (A/T, T/A, C/G, G/C)   -> DROP              `dropped_palindromic`
  #   position present, no compatible pair-> DROP             `dropped_mismatch`
  #   >1 panel row shares the 4-key      -> DROP              `dropped_ambiguous`
  #   REF/ALT missing / "" / "N" / NA    -> DROP              `dropped_unusable`
  #   position absent from the panel     -> ordinary non-overlap, NOT counted
  #
  # WHY PALINDROMES ARE DROPPED RATHER THAN KEPT, and why that is specific to
  # THIS panel rather than boilerplate: ld_npz_to_rds.R:348-361 (liftover_one)
  # lifts GRCh38->GRCh37 and re-forms the vid carrying `ref` and `alt` through
  # VERBATIM -- it does not complement them. A strand-inverted chain block
  # therefore yields a panel REF/ALT reverse-complemented relative to GRCh37.
  # For a NON-palindromic variant that surfaces as an allele MISMATCH:
  # detectable, countable, droppable. For a PALINDROMIC variant it surfaces as
  # an EXACT MATCH that is silently sign-wrong -- the ONE class whose error is
  # invisible from the allele codes alone. Dropping them removes the sole
  # undetectable failure mode. It is deliberately NOT configurable: a knob here
  # is just another silent lever.
  #
  # Two match() calls on 4-keys, no loop: multiallelics are disambiguated BY
  # CONSTRUCTION rather than by a tie-break someone has to trust.
  .up <- function(x) toupper(trimws(as.character(x)))
  .usable <- function(x) {
    x <- .up(x)
    !is.na(x) & nzchar(x) & x != "N"
  }
  .allele_counts0 <- function(reject = NULL) {
    list(exact = 0L, flipped = 0L, dropped_ambiguous = 0L,
         dropped_palindromic = 0L, dropped_mismatch = 0L,
         dropped_unusable = 0L, reject = reject)
  }
  match_indices_allele_aware <- function(subset_dt, variants_dt) {
    empty <- function(reject = NULL) list(
      keep = integer(0), ld = integer(0), orient = numeric(0),
      counts = .allele_counts0(reject))

    need <- c("CHR", "POS", "REF", "ALT")
    # THE TWO VERIFICATION-IMPOSSIBLE CASES. These are STRUCTURED REJECTIONS,
    # never a fallback: silently degrading to a position-only match in either
    # is PRECISELY finding H. They route through the pre-existing
    # assert_declared_ld_authoritative(), which stops on declared_rejected
    # regardless of reason and therefore needs no edit.
    if (is.null(variants_dt) || !all(need %in% names(variants_dt))) {
      return(empty("alleles_unavailable_panel"))
    }
    if (is.null(subset_dt) || !all(need %in% names(subset_dt))) {
      return(empty("alleles_unavailable_sumstats"))
    }
    pan_ref <- .up(variants_dt$REF)
    pan_alt <- .up(variants_dt$ALT)
    pan_ok <- .usable(pan_ref) & .usable(pan_alt)
    if (!any(pan_ok)) return(empty("alleles_unavailable_panel"))
    sub_ref <- .up(subset_dt$REF)
    sub_alt <- .up(subset_dt$ALT)
    sub_ok <- .usable(sub_ref) & .usable(sub_alt)
    if (!any(sub_ok)) return(empty("alleles_unavailable_sumstats"))

    pan_pos <- suppressWarnings(as.integer(variants_dt$POS))
    sub_pos <- suppressWarnings(as.integer(subset_dt$POS))
    pan_chr <- .up(variants_dt$CHR)
    sub_chr <- .up(subset_dt$CHR)
    pos_key_pan <- paste(pan_chr, pan_pos, sep = ":")
    pos_key_sub <- paste(sub_chr, sub_pos, sep = ":")
    # paste() renders NA as the literal "NA", so an unparseable coordinate would
    # otherwise become a REAL key that can collide. Null them explicitly.
    pos_key_pan[is.na(pan_chr) | is.na(pan_pos)] <- NA_character_
    pos_key_sub[is.na(sub_chr) | is.na(sub_pos)] <- NA_character_

    k4_pan <- paste(pos_key_pan, pan_ref, pan_alt, sep = ":")
    k4_pan[!pan_ok | is.na(pos_key_pan)] <- NA_character_
    # AMBIGUITY GUARD. A 4-key that appears twice in the panel cannot be bound
    # to a single LD row, so it is removed from the match TABLE entirely -- the
    # same "a fallback that is never constructed cannot be silently taken"
    # discipline 260805-23d applied to dir_candidates.
    dup4 <- duplicated(k4_pan) | duplicated(k4_pan, fromLast = TRUE)
    dup_pos <- unique(pos_key_pan[dup4 & !is.na(k4_pan)])
    k4_pan[dup4] <- NA_character_
    # match(NA, table) HITS an NA in the table, so every nulled panel key gets a
    # unique unmatchable sentinel instead of staying NA.
    na_pan <- which(is.na(k4_pan))
    if (length(na_pan) > 0) {
      k4_pan[na_pan] <- paste0("NO_PANEL_KEY", na_pan)
    }

    k4_exact <- paste(pos_key_sub, sub_ref, sub_alt, sep = ":")
    k4_swap <- paste(pos_key_sub, sub_alt, sub_ref, sep = ":")
    bad_sub <- !sub_ok | is.na(pos_key_sub)
    k4_exact[bad_sub] <- NA_character_
    k4_swap[bad_sub] <- NA_character_

    m_exact <- match(k4_exact, k4_pan)
    m_swap <- match(k4_swap, k4_pan)
    m_exact[is.na(k4_exact)] <- NA_integer_
    m_swap[is.na(k4_swap)] <- NA_integer_

    pal <- nchar(sub_ref) == 1L & nchar(sub_alt) == 1L &
      paste0(sub_ref, sub_alt) %in% c("AT", "TA", "CG", "GC")
    pal[is.na(pal)] <- FALSE
    unus <- bad_sub
    posin <- !is.na(pos_key_sub) & (pos_key_sub %in% pos_key_pan[!is.na(pos_key_pan)])
    amb <- posin & is.na(m_exact) & is.na(m_swap) & (pos_key_sub %in% dup_pos)

    keep_mask <- !unus & !pal & (!is.na(m_exact) | !is.na(m_swap))
    m_use <- ifelse(!is.na(m_exact), m_exact, m_swap)
    orient_all <- ifelse(!is.na(m_exact), 1, -1)

    keep_idx <- which(keep_mask)
    ld_idx <- as.integer(m_use[keep_mask])
    orient <- as.numeric(orient_all[keep_mask])
    # THE SAME order(keep_idx) discipline the legacy body uses -- applied to
    # keep_idx, ld_idx AND orient TOGETHER. Letting `orient` fall out of step
    # with `keep_idx` is the one way this fix could itself produce a sign error.
    if (length(keep_idx) > 0) {
      ord <- order(keep_idx)
      keep_idx <- keep_idx[ord]
      ld_idx <- ld_idx[ord]
      orient <- orient[ord]
    }

    counts <- list(
      exact = as.integer(sum(keep_mask & !is.na(m_exact))),
      flipped = as.integer(sum(keep_mask & is.na(m_exact))),
      dropped_ambiguous = as.integer(sum(amb)),
      dropped_palindromic = as.integer(sum(!unus & pal & posin)),
      dropped_mismatch = as.integer(sum(!unus & !pal & posin &
                                          is.na(m_exact) & is.na(m_swap) & !amb)),
      # NOTE: `dropped_unusable` is the SUMSTATS-side allele-less class. A row
      # whose PANEL counterpart has the unusable alleles cannot bind either and
      # is counted under `dropped_mismatch` -- still dropped, still counted,
      # only the label differs.
      dropped_unusable = as.integer(sum(unus & posin)),
      reject = NULL
    )
    list(keep = keep_idx, ld = ld_idx, orient = orient, counts = counts)
  }

  match_indices <- function(subset_dt, variants_dt) {
    # 260805-o7o Task 1: under allele_aware the legacy CHR:POS match() below is
    # NOT CONSTRUCTED AT ALL. The legacy body is left character-for-character
    # untouched, which is what makes allele_aware = FALSE provably byte-identical
    # to 0378ec8 (asserted with identical() on the WHOLE returned list in
    # tests/m3/test_ld_allele_aware_join.py).
    if (isTRUE(allele_aware)) {
      return(match_indices_allele_aware(subset_dt, variants_dt))
    }
    keep_idx <- integer(0)
    ld_idx <- integer(0)

    if (!is.null(variants_dt) &&
        "SNP_ID" %in% names(variants_dt) &&
        "SNP_ID" %in% names(subset_dt)) {
      subset_ids <- subset_dt$SNP_ID
      variant_ids <- variants_dt$SNP_ID
      valid_subset <- which(!is.na(subset_ids) & subset_ids != "")
      if (length(valid_subset) > 0) {
        valid_variants <- which(!is.na(variant_ids) & variant_ids != "")
        if (length(valid_variants) > 0) {
          matches <- match(subset_ids[valid_subset], variant_ids[valid_variants])
          matched <- !is.na(matches)
          if (any(matched)) {
            keep_idx <- c(keep_idx, valid_subset[matched])
            ld_idx <- c(ld_idx, valid_variants[matches[matched]])
          }
        }
      }
    }

    remaining <- setdiff(seq_len(nrow(subset_dt)), keep_idx)
    if (!is.null(variants_dt) &&
        all(c("CHR", "POS") %in% names(variants_dt)) &&
        length(remaining) > 0) {
      key_subset <- paste(subset_dt$CHR[remaining], subset_dt$POS[remaining], sep = ":")
      key_ld <- paste(variants_dt$CHR, variants_dt$POS, sep = ":")
      matches <- match(key_subset, key_ld)
      matched <- !is.na(matches)
      if (any(matched)) {
        keep_idx <- c(keep_idx, remaining[matched])
        ld_idx <- c(ld_idx, matches[matched])
      }
    }

    if (length(keep_idx) > 0) {
      ord <- order(keep_idx)
      keep_idx <- keep_idx[ord]
      ld_idx <- ld_idx[ord]
    }
    list(keep = keep_idx, ld = ld_idx)
  }

  safe_id <- safe_region_id(region_id)
  # Build the ld_dir reconstruction ONLY when ld_dir is usable: R's
  # file.path(NULL, "AFR", "x.rds") returns character(0) and
  # file.path("", "AFR", "x.rds") returns an absolute "/AFR/x.rds" -- both wrong.
  dir_candidates <- if (have_ld_dir) unique(c(
    file.path(ld_dir, ancestry, paste0(region_id, ".rds")),
    file.path(ld_dir, ancestry, paste0(safe_id, ".rds"))
  )) else character(0)
  # 260805-23d Task 2 (BLOCKER-A). The DECLARED file is not merely FIRST -- when
  # it is authoritative it is the SOLE candidate. Putting it first only made it a
  # PREFERENCE: the loop below returns a candidate only once it CLEARS the gate,
  # so a sub-gate declared panel fell through to `dir_candidates` and the fit was
  # computed on the 1kG panel under a success status. A fallback that is never
  # CONSTRUCTED cannot be silently taken.
  #
  # When !have_ld_file this is `dir_candidates` -- already `unique()`d above and
  # character-for-character 3f431ab's list.
  candidates <- if (have_ld_file) ld_file else dir_candidates

  # declared_mode == "the single candidate IS the declared, authoritative panel",
  # i.e. every failure below is a rejection to be REPORTED, not a `next` to be
  # taken. Off the allow-list this is FALSE and every legacy branch runs verbatim.
  declared_mode <- have_ld_file
  reject_reason <- NULL
  reject_overlap <- 0
  reject_coverage <- 0

  n_subset <- nrow(subset)
  best_partial <- NULL
  seen_candidate <- FALSE
  best_overlap <- 0

  for (candidate in candidates) {
    if (!file.exists(candidate)) {
      next
    }
    seen_candidate <- TRUE
    obj <- tryCatch(readRDS(candidate), error = function(e) NULL)
    if (is.null(obj)) {
      # 260805-23d Task 2 (BLOCKER-A, defect 4). A truncated .rds from an
      # interrupted conversion used to be a BARE `next`: no message, no warning,
      # no JSON field, no non-zero exit -- full compute burned on the 1kG panel.
      if (declared_mode) reject_reason <- "unreadable"
      next
    }
    overlap <- 0
    coverage <- 0
    if (is.list(obj)) {
      use_identity <- isTRUE(obj$use_identity)
      status_label <- obj$status %||% "ld_loaded"
      R <- obj$R
      variants <- obj$variants
      if (use_identity && is.null(R)) {
        # 260805-23d Task 2 (BLOCKER-A, defect 3). This return fires BEFORE the
        # gate, and the caller then records ld_matrix = ld_result$source -- so
        # the receipt read ld_matrix == ld_file_declared (a FORGED green match)
        # while SuSiE ran on diag(n). make_identity_ld_refs.R:64 really does
        # write this payload, so it is a live shape, not a hypothetical.
        # The legacy early return is KEPT VERBATIM off the allow-list.
        if (declared_mode) {
          reject_reason <- "use_identity"
          next
        }
        return(list(R = NULL, source = candidate, status = status_label, variants = variants))
      }
      if (is.null(R)) {
        if (declared_mode) reject_reason <- "no_matrix"
        next
      }
      if (is.null(variants) && !is.null(obj$variants)) {
        variants <- obj$variants
      }
    } else if (is.matrix(obj) || inherits(obj, "Matrix")) {
      R <- obj
      variants <- NULL
    } else {
      if (declared_mode) reject_reason <- "no_matrix"
      next
    }

    match_info <- match_indices(subset, variants)
    keep_idx <- match_info$keep
    ld_idx <- match_info$ld
    # 260805-o7o Task 1 (FINDING H). NULL under allele_aware = FALSE, so every
    # legacy return below is unchanged and the JSON counters render as `null`
    # (= "not measured") rather than a misleading 0 (= "measured clean").
    allele_orient <- match_info$orient
    allele_counts <- match_info$counts
    # THE TWO VERIFICATION-IMPOSSIBLE CASES. In declared mode they become a
    # STRUCTURED rejection that assert_declared_ld_authoritative() turns into a
    # hard stop(); off the allow-list allele_aware is FALSE so `reject` can never
    # be set, and even a hand-built allele_aware = TRUE / authoritative = FALSE
    # caller only SKIPS this candidate -- it can never abort a region.
    if (!is.null(allele_counts) && !is.null(allele_counts$reject)) {
      if (declared_mode) {
        reject_reason <- allele_counts$reject
        reject_overlap <- 0
        reject_coverage <- 0
      }
      next
    }
    overlap <- length(keep_idx)
    coverage <- if (n_subset > 0) overlap / n_subset else 0
    best_overlap <- max(best_overlap, overlap)
    # Carry the REALIZED numbers out of the loop so a rejection can report them
    # (an operator needs overlap/coverage vs the thresholds to act on it).
    if (declared_mode) {
      reject_overlap <- overlap
      reject_coverage <- coverage
    }

    if (!is.null(variants) && length(keep_idx) > 0 && !is.null(ld_idx)) {
      variants <- variants[ld_idx, , drop = FALSE]
      if (!is.null(R)) {
        R <- R[ld_idx, ld_idx, drop = FALSE]
      }
    } else if (nrow(R) != length(keep_idx)) {
      if (overlap < MIN_LD_MIN_USE) {
        next
      }
    }

    if (overlap >= MIN_LD_OVERLAP && coverage >= MIN_LD_COVERAGE) {
      status_final <- status_label
      if (grepl("^ld_loaded", status_label)) {
        status_final <- sprintf("ld_loaded;overlap_ok;%d;%.3f", overlap, coverage)
      }
      # 260805-o7o Task 1: ADDITIVE, and attached ONLY when non-NULL.
      # `list(allele_orient = NULL)` CREATES a NULL element in R (unlike
      # `x$k <- NULL`, which deletes one), so writing them inline would make the
      # allele_aware = FALSE result structurally DIFFERENT from 0378ec8's and
      # break the identical()-on-the-whole-object containment proof. Caught by
      # tests/m3/test_ld_allele_aware_join.py's permanent negative control,
      # which observed identical() == FALSE before this shape was adopted.
      out <- list(
        R = as.matrix(R),
        source = candidate,
        status = status_final,
        variants = variants,
        subset_idx = keep_idx,
        overlap = overlap,
        coverage = coverage
      )
      # allele_orient is aligned to subset_idx -- same length, same order -- so
      # the caller can apply it AFTER the shrink.
      if (!is.null(allele_orient)) out$allele_orient <- allele_orient
      if (!is.null(allele_counts)) out$allele_counts <- allele_counts
      return(out)
    }

    # 260805-23d Task 2 (BLOCKER-A, defect 2): keep the BEST overlap, not the
    # LAST. The unconditional assignment made a declared panel at 40/100 LOSE to
    # a dir candidate at 20/100 -- the fit silently took the WORSE panel.
    # Applied UNCONDITIONALLY (not gated on `authoritative`) because "prefer the
    # better-overlapping panel" is correct on every path. It is INERT for
    # EUR/TRANS today: every LD-panel producer under {ld_dir}/{ancestry}/ names
    # its output by the SAFE slug (ld_reference.smk::build_ld_rds_1kg_eur writes
    # {region_safe}.rds), so the region_id-form dir candidate never exists and
    # `dir_candidates` collapses to at most one REAL file.
    if (overlap >= MIN_LD_MIN_USE &&
        (is.null(best_partial) || overlap > best_partial$overlap)) {
      status_partial <- status_label
      if (grepl("^ld_loaded", status_label)) {
        status_partial <- sprintf("ld_loaded;partial_overlap;%d;%.3f", overlap, coverage)
      }
      best_partial <- list(
        R = as.matrix(R),
        source = candidate,
        status = status_partial,
        variants = variants,
        subset_idx = keep_idx,
        overlap = overlap,
        coverage = coverage
      )
      # 260805-o7o Task 1: ADDITIVE, attached only when non-NULL (see the
      # gate-pass return above for why `list(k = NULL)` is not safe here), and
      # captured HERE rather than at the return below so the orientation vector
      # travels with the candidate whose keep_idx it was computed from.
      if (!is.null(allele_orient)) best_partial$allele_orient <- allele_orient
      if (!is.null(allele_counts)) best_partial$allele_counts <- allele_counts
    }
  }

  if (!is.null(best_partial)) {
    return(best_partial)
  }

  # 260805-23d Task 2 (BLOCKER-A). An AUTHORITATIVE declared panel that produced
  # neither a gate pass nor a usable partial is a STRUCTURED REJECTION, not a
  # fall-through. Reaching here in declared_mode means the SOLE candidate failed;
  # there is deliberately nothing else to try.
  #
  # This function stays PURE -- it returns the rejection, it does not raise. The
  # loud decision belongs to assert_declared_ld_authoritative() (260805-23d
  # Task 3), which keeps the whole thing behaviourally testable.
  #
  # Fields are ADDITIVE: existing callers read $R / $source / $status / $overlap
  # / $coverage / $variants / $subset_idx and are unaffected.
  if (declared_mode) {
    reason <- reject_reason %||% "overlap_below_min_use"
    return(list(
      R = NULL,
      source = ld_file,
      status = sprintf("ld_declared_rejected;%s", reason),
      declared_rejected = TRUE,
      reject_reason = reason,
      declared = ld_file,
      overlap = reject_overlap,
      coverage = reject_coverage
    ))
  }

  if (seen_candidate && best_overlap > 0) {
    return(list(
      R = NULL,
      source = NULL,
      status = "ld_overlap_insufficient",
      overlap = best_overlap,
      coverage = if (n_subset > 0) best_overlap / n_subset else 0
    ))
  }

  list(R = NULL, source = NULL, status = "ld_missing", overlap = 0, coverage = 0)
}

# ---------------------------------------------------------------------------
# 260805-23d Task 3 (m3-04c blast radius, BLOCKER-A). The declared LD panel is a
# MANDATE, not a preference. When --ld-authoritative is true and the declared
# panel is unreadable / has no matrix / is a use_identity placeholder / cannot
# clear MIN_LD_MIN_USE, we ABORT the region rather than fall through to the
# --ld-dir reconstruction and emit a plausible fit computed on a different
# panel. Measured before this landed: a corrupt declared .rds under
# --ld-authoritative true ran to completion at rc 0 on diag(n) ("No LD matrix
# found ... Falling back to identity"), writing a JSON that reads as a result.
#
# WHY A HARD stop() AND NOT A STATUS FIELD. The alternative -- "a loud,
# machine-detectable status the DAG can gate on" -- requires the JSON to be
# written and the process to exit 0, so Snakemake marks the job DONE and
# `snakemake all` completes green; the gate then degrades into a post-hoc scan
# someone must remember to run. That is the exact failure class of this whole
# sweep: the `resolved == opened` receipt ALREADY EXISTS in every region's JSON
# and estimate_s log, and nobody read it. Write-only observability is not
# observability. A stop() makes the DAG itself the gate, and with --keep-going
# the blast radius is ONE region rather than the fire.
#
# NO OVERRIDE FLAG EXISTS ON PURPOSE -- a per-run override just re-creates the
# silent path. The kill switch is the allow-list in config/pipeline.yaml
# (ld_read_path.ancestries / ld_read_path.enabled), one line for every ancestry.
#
# BOTH GUARDS FAIL OPEN, deliberately: a too-eager gate is historically the
# worse failure in this repo than the defect it guards (cf. the P3 gsutil
# precedent, where a too-narrow absent-detection would have stopped every
# legitimate first region). Only an explicitly TRUE `declared_rejected` under an
# explicitly TRUE `authoritative` aborts. In particular an ABSENT declared panel
# never reaches here as a rejection -- load_ld_matrix arms declared_mode only
# when the file EXISTS -- so the AoU .rds arriving over weeks cannot stop every
# AFR region before the fire has run.
#
# PLACEMENT IS LOAD-BEARING -- do NOT move this below `option_list <-`.
# tests/m3/test_stitch_subregions_to_rds.py::_loader_functions_only() slices this
# script at the FIRST line starting `option_list <-` so the loader family can be
# sourced without triggering argument parsing. Defined below that marker, this
# function would be unreachable from every behavioural test and its suite would
# silently degrade to source-grep theatre.
assert_declared_ld_authoritative <- function(ld_result, authoritative, region_id, ancestry,
                                             min_overlap, min_coverage, min_use) {
  if (!isTRUE(authoritative)) return(invisible(TRUE))
  if (!isTRUE(ld_result$declared_rejected)) return(invisible(TRUE))
  stop(sprintf(
    paste0("LD_DECLARED_REJECTED: reason=%s declared=%s region=%s ancestry=%s ",
           "overlap=%s coverage=%s min_ld_overlap=%s min_ld_coverage=%s min_ld_min_use=%s ",
           "remedy=rebuild or re-crosswalk the declared panel, or clear this ancestry ",
           "from config ld_read_path.ancestries; the --ld-dir fallback is DELIBERATELY ",
           "not taken so no fit is produced on a panel other than the one declared"),
    ld_result$reject_reason %||% "unknown",
    ld_result$declared %||% ld_result$source %||% "<NULL>",
    region_id, ancestry,
    ld_result$overlap %||% NA, ld_result$coverage %||% NA,
    min_overlap, min_coverage, min_use), call. = FALSE)
}

option_list <- list(
  make_option("--sumstats", type = "character", help = "Path to harmonized sumstats (.tsv.bgz)"),
  make_option("--trait", type = "character", help = "Trait name"),
  make_option("--ancestry", type = "character", help = "Ancestry label"),
  make_option("--method", type = "character", help = "Fine-mapping method"),
  make_option("--region", type = "character", help = "Region ID"),
  make_option("--regions-csv", type = "character", help = "CSV defining regions"),
  make_option("--ld-dir", type = "character", help = "Directory containing ancestry-specific LD (optional)"),
  # m3-04c Task 1b (DEC-2026-08-05-m3-ld-read-path): the resolved LD .rds that
  # Snakemake declared as run_finemap's input.ld_matrix (i.e. resolve_ld_path's
  # answer). AUTHORITATIVE when readable -- it is tried FIRST -- and the
  # --ld-dir reconstruction is the back-compat fallback for callers that omit
  # it. Without this the declared input was a DAG declaration only and the
  # AFR_aou panel was unreachable (BLOCKER-1).
  make_option("--ld-file", type = "character", default = NULL,
              help = paste("Resolved LD .rds declared by Snakemake as input.ld_matrix.",
                           "Authoritative when readable; --ld-dir is the fallback.")),
  # 260805-23d Task 1 (m3-04c blast radius, BLOCKER-B): the ancestry allow-list
  # verdict, computed by src/python/ld_read_path.py and rendered by
  # finemap.smk's params.ld_authoritative. NOT named --ld-file-authoritative:
  # neither --ld-file nor --ld-dir may be a prefix of it or optparse's long-option
  # matching goes ambiguous.
  make_option("--ld-authoritative", type = "character", default = "true",
              help = paste("'true' | 'false'. When true the declared LD panel is the",
                           "SOLE candidate and any rejection is a hard stop(). When",
                           "false the declared panel is IGNORED and the loader behaves",
                           "exactly as it did at 3f431ab. Set from config",
                           "ld_read_path.ancestries.")),
  # 260805-o7o (m3-04c blast radius, FINDING H): the allele-aware-join verdict,
  # computed by src/python/ld_read_path.py::ld_allele_aware and rendered by
  # finemap.smk's params.ld_allele_aware. Same anti-ambiguity note as
  # --ld-authoritative above: neither --ld-file, --ld-dir nor --ld-authoritative
  # may be a prefix of this name or optparse's long-option matching goes
  # ambiguous. Default "false" -- the caller-relative fail-safe is CHANGE
  # NOTHING, because this flag decides which LD ROW a z is bound to and whether
  # that z is NEGATED.
  make_option("--ld-allele-aware", type = "character", default = "false",
              help = paste("'true' | 'false'. When true the sumstats<->panel join",
                           "matches on chr:pos:REF:ALT, negates z for a transposed",
                           "orientation, and DROPS palindromic / mismatched /",
                           "ambiguous / allele-less variants (all counted). When",
                           "false the legacy CHR:POS match() runs, first hit,",
                           "REF/ALT ignored. Set from config",
                           "ld_read_path.allele_aware.")),
  # W3f N1 (DEC-2026-11-04-run-susie-rss-cap-after-ld-restriction-unfreeze).
  make_option("--cap-after-ld-restriction", type = "character", default = "false",
              help = paste("'true' | 'false'. When true SUSIE_MAX_VARIANTS is checked",
                           "after the LD panel restriction instead of before LD loading.")),
  # W3f 15.5a (DEC-2026-11-17-run-susie-rss-unique-allele-key-guard-unfreeze).
  make_option("--require-unique-allele-key", type = "character", default = "false",
              help = paste("'true' | 'false'. When true the script stops with DUPLICATE_ALLELE_KEYS if a",
                           "normalized CHR:POS:REF:ALT repeats in the panel-restricted subset.")),
  # W3f 15.7f (DEC-2026-11-20-run-susie-rss-exact-purity-unfreeze).
  make_option("--exact-purity", type = "character", default = "false",
              help = paste("'true' | 'false'. When true credible-set purity is the minimum |r| over all pairs of",
                           "set members (n_purity = the number of variants), not a random 100-member subsample.")),
  # W3f 15.9 (DEC-2026-12-01-run-susie-rss-ladder-none-and-kriging-keys-unfreeze).
  make_option("--ladder-exhausted-none", type = "character", default = "false",
              help = paste("'true' | 'false'. When true an exhausted retry ladder writes the early exit",
                           "status ladder_exhausted instead of refitting on identity LD.")),
  make_option("--kriging-outlier-keys", type = "character", default = "false",
              help = paste("'true' | 'false'. When true d3_ld_quality carries outlier_keys (CHR:POS:REF:ALT)",
                           "and n_tested.")),
  make_option("--variant-list", type = "character", help = "Optional TSV restricting variants (CHR,POS,REF,ALT)"),
  make_option("--credible-set", type = "double", default = 0.95, help = "Credible set probability"),
  make_option("--policy", type = "character", default = "config/susie_policy.yaml",
              help = "Path to SuSiE policy YAML"),
  make_option("--output", type = "character", help = "Output JSON path")
)

opt <- parse_args(OptionParser(option_list = option_list))
SUSIE_MAX_VARIANTS <- as.integer(Sys.getenv("SUSIE_MAX_VARIANTS", "6000"))

# Load policy from YAML (REQ-2 #2). Replaces former env-var lookups (MIN_LD_OVERLAP, MIN_LD_COVERAGE, MIN_LD_MIN_USE).
# Defaults preserve backward compatibility if policy is missing fields.
policy <- yaml::read_yaml(opt$policy)
MIN_LD_OVERLAP       <- policy$susie$min_ld_overlap       %||% 50L
MIN_LD_COVERAGE      <- policy$susie$min_ld_coverage      %||% 0.5
MIN_LD_MIN_USE       <- policy$susie$min_ld_min_use       %||% 10L

# 260805-23d Task 1 (BLOCKER-B): parse --ld-authoritative STRICTLY. An
# unrecognised value stop()s rather than silently defaulting: this flag decides
# whether the declared LD panel or the --ld-dir reconstruction supplies the bytes
# a fit is computed on, and a typo that quietly meant "true" would re-open exactly
# the silent read-path substitution this whole change set exists to close.
# ⚠ Task 1 lands the DECLARATION and the PARSE only, so the new shell argument is
# never an unknown flag between commits. load_ld_matrix does not consume
# `ld_authoritative` until Task 2 of 260805-23d; until then the declared panel is
# still tried first for every ancestry.
ld_authoritative <- local({
  v <- tolower(trimws(opt$`ld-authoritative` %||% "true"))
  if (v %in% c("true", "t", "1", "yes"))  return(TRUE)
  if (v %in% c("false", "f", "0", "no"))  return(FALSE)
  stop(sprintf("--ld-authoritative must be true|false, got %s", opt$`ld-authoritative`))
})
# 260805-o7o (FINDING H): parse --ld-allele-aware with the IDENTICAL strict
# shape. An unrecognised value stop()s rather than silently defaulting: this
# flag decides which LD ROW each z is bound to and whether that z is NEGATED, so
# a typo that quietly meant "false" would re-open finding H for a run whose
# operator believed it closed -- and one that quietly meant "true" would move
# numbers for an ancestry nobody put on the allow-list.
ld_allele_aware <- local({
  v <- tolower(trimws(opt$`ld-allele-aware` %||% "false"))
  if (v %in% c("true", "t", "1", "yes"))  return(TRUE)
  if (v %in% c("false", "f", "0", "no"))  return(FALSE)
  stop(sprintf("--ld-allele-aware must be true|false, got %s", opt$`ld-allele-aware`))
})
cap_after_ld <- local({
  v <- tolower(trimws(opt$`cap-after-ld-restriction` %||% "false"))
  if (v %in% c("true", "t", "1", "yes"))  return(TRUE)
  if (v %in% c("false", "f", "0", "no"))  return(FALSE)
  stop(sprintf("--cap-after-ld-restriction must be true|false, got %s", opt$`cap-after-ld-restriction`))
})
require_unique_key <- local({
  v <- tolower(trimws(opt$`require-unique-allele-key` %||% "false"))
  if (v %in% c("true", "t", "1", "yes"))  return(TRUE)
  if (v %in% c("false", "f", "0", "no"))  return(FALSE)
  stop(sprintf("--require-unique-allele-key must be true|false, got %s", opt$`require-unique-allele-key`))
})
exact_purity <- local({
  v <- opt$`exact-purity` %||% "false"
  if (identical(v, "true"))  return(TRUE)
  if (identical(v, "false")) return(FALSE)
  stop(sprintf("--exact-purity must be true|false, got %s", v))
})
ladder_exhausted_none <- local({
  v <- opt$`ladder-exhausted-none` %||% "false"
  if (identical(v, "true"))  return(TRUE)
  if (identical(v, "false")) return(FALSE)
  stop(sprintf("--ladder-exhausted-none must be true|false, got %s", v))
})
kriging_outlier_keys <- local({
  v <- opt$`kriging-outlier-keys` %||% "false"
  if (identical(v, "true"))  return(TRUE)
  if (identical(v, "false")) return(FALSE)
  stop(sprintf("--kriging-outlier-keys must be true|false, got %s", v))
})
L_DEFAULT            <- policy$susie$L                    %||% 10L
COVERAGE             <- policy$susie$coverage             %||% 0.95
MAX_ITER_PRIMARY     <- policy$susie$max_iter_primary     %||% 100L
MAX_ITER_RETRY       <- policy$susie$max_iter_retry       %||% 200L
LD_REG_EPS           <- policy$susie$ld_regularization_eps %||% 1e-4
MIN_ABS_CORR_DEFAULT <- policy$susie$min_abs_corr_default %||% 0.5
MIN_ABS_CORR_SWEEP   <- policy$susie$min_abs_corr_sweep   %||% c(0.1, 0.5, 0.9)

regions <- fread(opt$`regions-csv`)
if (!"region_id" %in% names(regions)) {
  stop("regions CSV must include column 'region_id'")
}
if (!(opt$region %in% regions$region_id)) {
  stop(sprintf("Region %s not found in %s", opt$region, opt$`regions-csv`))
}
reg <- regions[region_id == opt$region][1]

read_cmd <- sprintf("gunzip -c %s", shQuote(opt$sumstats))
sumstats <- fread(cmd = read_cmd)
if (!all(c("CHR", "POS", "BETA", "SE") %in% names(sumstats))) {
  stop("Sumstats must include CHR, POS, BETA, SE columns")
}

if (!"SNP_ID" %in% names(sumstats)) {
  sumstats[, SNP_ID := NA_character_]
} else {
  sumstats[, SNP_ID := as.character(SNP_ID)]
  sumstats[SNP_ID == "" | SNP_ID == "NA", SNP_ID := NA_character_]
}

sumstats[, CHR := as.character(CHR)]
subset <- sumstats[
  CHR == as.character(reg$chr) &
    POS >= as.numeric(reg$start) &
    POS <= as.numeric(reg$end)
]
subset_base <- copy(subset)
ancestry_upper <- toupper(opt$ancestry)
used_variant_catalog <- FALSE
variant_catalog_attempted <- FALSE
variant_catalog_fallback <- FALSE
ld_overlap_zero_fallback <- FALSE  # m3-04c HIGH-2: set only by the Path-2 (ld_overlap==0) revert
# 260805-o7o (FINDING H): WHICH regime restricted `subset` to the variant
# catalog. One of allele_key / snp_id / chr_pos / skipped_alleles_unusable /
# none. Emitted to the region JSON so the join's behaviour is readable without
# opening the source.
allele_catalog_join <- "none"

if (!is.null(opt$`variant-list`) && opt$`variant-list` != "" && file.exists(opt$`variant-list`)) {
  variant_dt <- tryCatch(fread(opt$`variant-list`), error = function(e) NULL)
  if (!is.null(variant_dt) && nrow(variant_dt) > 0) {
    variant_catalog_attempted <- TRUE
    # 260805-o7o (FINDING H), THE SECOND JOIN SITE. The variant-catalog join was
    # allele-blind for exactly the same reason the panel join was: a SNP_ID key
    # neither side reliably shares, falling back to a CHR/POS setkey join that
    # ignores REF/ALT. Under --ld-allele-aware this NEW FIRST BRANCH takes
    # precedence and keys on CHR/POS/REF/ALT.
    .cj_up <- function(x) toupper(trimws(as.character(x)))
    .cj_usable <- function(x) {
      x <- .cj_up(x)
      !is.na(x) & nzchar(x) & x != "N"
    }
    .cj_ok <- function(dt) {
      if (!all(c("CHR", "POS", "REF", "ALT") %in% names(dt))) return(0L)
      sum(.cj_usable(dt$REF) & .cj_usable(dt$ALT))
    }
    use_allele_key <- isTRUE(ld_allele_aware) &&
      .cj_ok(variant_dt) >= 10 && .cj_ok(subset) >= 10
    # THE GATE IS `!isTRUE(ld_allele_aware)`, NOT `!use_allele_key`. Gating on
    # use_allele_key would mean that when ld_allele_aware is ON but the alleles
    # are unusable, the SNP_ID branch runs anyway -- i.e. it degrades to a
    # position/id-only join in EXACTLY the case the allele check just declared
    # unverifiable. That is finding H, applied to the catalog, one line later.
    # Caught by test_unusable_catalog_alleles_skip_the_restriction_rather_than_degrade,
    # which observed ld_allele_catalog_join == "snp_id" before this line changed.
    use_snp_id <- (!isTRUE(ld_allele_aware) &&
      "SNP_ID" %in% names(variant_dt) && "SNP_ID" %in% names(subset))

    if (use_allele_key) {
      variant_dt[, CHR := .cj_up(CHR)]
      variant_dt[, POS := as.integer(POS)]
      variant_dt[, REF := .cj_up(REF)]
      variant_dt[, ALT := .cj_up(ALT)]
      subset[, CHR := .cj_up(CHR)]
      subset[, POS := as.integer(POS)]
      subset[, REF := .cj_up(REF)]
      subset[, ALT := .cj_up(ALT)]
      variant_dt[, idx := .I]
      subset <- subset[variant_dt, on = c("CHR", "POS", "REF", "ALT"),
                       nomatch = 0][order(idx)]
      subset[, idx := NULL]
      used_variant_catalog <- nrow(subset) > 0
      allele_catalog_join <- "allele_key"
    } else if (isTRUE(ld_allele_aware)) {
      # ld_allele_aware is ON but one side has fewer than 10 usable REF/ALT
      # pairs -- collect_region_variants.py:86-88 fills "N" when a trait lacks
      # alleles, so this is a live shape. Do NOT fall back to the SNP_ID /
      # CHR:POS branches: that is finding H's defect applied to the catalog.
      # The catalog is an OPTIONAL RESTRICTION and the panel join now does the
      # real allele-aware work, so NOT restricting is the conservative
      # direction. Skip it entirely, loudly.
      warning(sprintf(paste0("LD_ALLELE_CATALOG_SKIPPED: region=%s ancestry=%s ",
                             "catalog_usable=%d subset_usable=%d -- the variant ",
                             "catalog carries no usable REF/ALT, so the catalog ",
                             "restriction is SKIPPED rather than degraded to a ",
                             "position-only join"),
                     opt$region, opt$ancestry, .cj_ok(variant_dt), .cj_ok(subset)),
              call. = FALSE)
      used_variant_catalog <- FALSE
      allele_catalog_join <- "skipped_alleles_unusable"
    }
    if (use_snp_id) {
      variant_dt[, SNP_ID := as.character(SNP_ID)]
      subset[, SNP_ID := as.character(SNP_ID)]
      variant_nonmissing <- sum(!is.na(variant_dt$SNP_ID) & variant_dt$SNP_ID != "")
      subset_nonmissing <- sum(!is.na(subset$SNP_ID) & subset$SNP_ID != "")
      if (variant_nonmissing < 10 || subset_nonmissing < 10) {
        message("SNP_ID mostly missing; falling back to CHR/POS join.")
        use_snp_id <- FALSE
      }
    }

    # 260805-o7o: both legacy branches are VERBATIM 0378ec8 apart from the
    # `!isTRUE(ld_allele_aware) &&` guard on the CHR/POS one and the regime
    # record. The guard matters: without it a run that took the allele-key
    # branch (use_snp_id FALSE) would fall straight into the position-only join
    # and CLOBBER the allele-keyed subset -- finding H, re-opened one line
    # later.
    if (use_snp_id) {
      variant_dt[, idx := .I]
      subset <- subset[variant_dt, on = "SNP_ID", nomatch = 0][order(idx)]
      subset[, idx := NULL]
      used_variant_catalog <- nrow(subset) > 0
      allele_catalog_join <- "snp_id"
      if ("i.CHR" %in% names(subset)) {
        subset[!is.na(`i.CHR`), CHR := as.character(`i.CHR`)]
        subset[, `i.CHR` := NULL]
      }
      if ("i.POS" %in% names(subset)) {
        subset[!is.na(`i.POS`), POS := as.integer(`i.POS`)]
        subset[, `i.POS` := NULL]
      }
    } else if (!isTRUE(ld_allele_aware) &&
               all(c("CHR", "POS") %in% names(variant_dt))) {
      variant_dt[, CHR := as.character(CHR)]
      variant_dt[, POS := as.integer(POS)]
      variant_dt[, idx := .I]
      setkey(variant_dt, CHR, POS)
      setkey(subset, CHR, POS)
      subset <- subset[variant_dt, nomatch = 0][order(idx)]
      subset[, idx := NULL]
      used_variant_catalog <- nrow(subset) > 0
      allele_catalog_join <- "chr_pos"
    }
  }
}

if (
  nrow(subset) == 0 &&
  variant_catalog_attempted &&
  ancestry_upper == "AFR" &&
  nrow(subset_base) > 0
) {
  message(sprintf(
    "Variant catalog removed all SNPs for AFR region %s; using unfiltered region SNPs.",
    opt$region
  ))
  subset <- copy(subset_base)
  used_variant_catalog <- FALSE
  variant_catalog_fallback <- TRUE
}

if (nrow(subset) == 0) {
  warning(sprintf("No variants found for region %s", opt$region))
  result <- list(
    trait = opt$trait,
    ancestry = opt$ancestry,
    method = opt$method,
    region_id = opt$region,
    chrom = reg$chr,
    start = reg$start,
    end = reg$end,
    sumstats = opt$sumstats,
    ld_dir = opt$`ld-dir`,
    status = "no_variants",
    notes = "No variants within region bounds",
    variant_catalog_path = opt$`variant-list`,
    variant_catalog_attempted = variant_catalog_attempted,
    variant_catalog_used = used_variant_catalog,
    variant_catalog_fallback = variant_catalog_fallback
  )
  write(toJSON(result, auto_unbox = TRUE, pretty = TRUE), file = opt$output)
  # Write placeholder .fit.rds so Snakemake's dual-output rule doesn't raise
  # MissingOutputException for regions with no variants.
  fit_rds_path <- sub("\\.json$", ".fit.rds", opt$output)
  saveRDS(list(status = "no_variants", region = opt$region), file = fit_rds_path)
  quit(status = 0)
}

if (!cap_after_ld) {
  if (nrow(subset) > SUSIE_MAX_VARIANTS) {
    warning(sprintf(
      "Region %s contains %d variants (limit %d). Skipping fine-mapping.",
      opt$region,
      nrow(subset),
      SUSIE_MAX_VARIANTS
    ))
    result <- list(
      trait = opt$trait,
      ancestry = opt$ancestry,
      method = opt$method,
      region_id = opt$region,
      chrom = reg$chr,
      start = reg$start,
      end = reg$end,
      sumstats = opt$sumstats,
      ld_dir = opt$`ld-dir`,
      status = "too_many_variants",
      notes = sprintf("n_variants=%d exceeds SUSIE_MAX_VARIANTS=%d", nrow(subset), SUSIE_MAX_VARIANTS),
      variant_catalog_path = opt$`variant-list`,
      variant_catalog_attempted = variant_catalog_attempted,
      variant_catalog_used = used_variant_catalog,
      variant_catalog_fallback = variant_catalog_fallback
    )
    write(toJSON(result, auto_unbox = TRUE, pretty = TRUE), file = opt$output)
    # Write placeholder .fit.rds so Snakemake's dual-output rule doesn't raise
    # MissingOutputException for skipped dense regions (PYHIN1, HLA, etc.)
    fit_rds_path <- sub("\\.json$", ".fit.rds", opt$output)
    saveRDS(list(status = "too_many_variants",
                 region = opt$region,
                 n_variants = nrow(subset),
                 limit = SUSIE_MAX_VARIANTS), file = fit_rds_path)
    quit(status = 0)
  }
}

n_variants_pre_ld <- nrow(subset)

attempt <- 1
repeat {
  # m3-04c Task 1b: --ld-file (the artifact Snakemake DECLARED, via
  # resolve_ld_path) is threaded through and wins over the --ld-dir
  # reconstruction. opt$`ld-dir` at :368/:400/the result list stays as-is: it is
  # provenance, not the read path.
  #
  # 260805-23d Task 3: `authoritative = ld_authoritative` is what makes
  # --ld-authoritative MEAN anything. Between Task 1 and Task 3 the flag was
  # declared, rendered by finemap.smk and strictly parsed here -- and then not
  # consumed, so the formal's TRUE default applied to EVERY ancestry and the
  # real script opened EUR_ukbb_pub under --ld-authoritative false (measured
  # end-to-end: ld_overlap 300, i.e. the declared panel, where 3f431ab's read
  # path yields 200). That is [[feedback_declared_input_is_not_the_read_path]]
  # in its exact dual -- a parsed flag nothing reads -- and it is why the proof
  # for this lives in a FULL-SCRIPT test, not a load_ld_matrix() unit test.
  #
  # ONE LINE, and `ld_file = opt$`ld-file`` stays LAST: the pre-existing
  # tests/m3/test_ld_read_path.py::T2.2 matches the call site with a
  # single-line regex ending in that argument.
  ld_result <- load_ld_matrix(opt$`ld-dir`, opt$ancestry, opt$region, subset, authoritative = ld_authoritative, allele_aware = ld_allele_aware, ld_file = opt$`ld-file`)
  ld_overlap <- ld_result$overlap %||% 0
  if (ld_overlap == 0 && used_variant_catalog && attempt == 1) {
    message("No LD overlap after applying variant catalog filter; retrying without catalog restriction.")
    subset <- copy(subset_base)
    used_variant_catalog <- FALSE
    # m3-04c Task 1b / HIGH-2: this revert used to leave NO distinguishing
    # signal -- used_variant_catalog went FALSE exactly as it does on the Path-1
    # (AFR empty-filtered-subset) revert. It now records itself, and is READ by
    # the per-region estimate_s log, through ld_overlap_zero_fallback ALONE.
    #
    # quick-260806-pd3 (blast-radius FINDING K-1, AUTH-K1-UNFREEZE -- now SPENT;
    # see .planning/phases/m3-aou-afr-ld-panel-build/deferred-items.md): this
    # branch deliberately does NOT set variant_catalog_fallback. That key is
    # PRE-EXISTING and its meaning is the PATH-1 AFR variant-catalog
    # empty-subset revert above (:904-917). m3-04c briefly overloaded it here
    # for "parity", which made a pre-existing key silently acquire a second
    # meaning: every legacy region JSON on this node carries it (1,909 measured
    # 2026-08-06 -- 1,900 false, and the 9 true ones are all AFR Path-1 reverts
    # with NO ld_overlap_zero_fallback key at all), so the overload would have
    # produced a causeless false -> true flip in any before/after comparison.
    # ld_overlap_zero_fallback is the Path-2 discriminator; the pair still
    # separates the two reverts, only the LEGACY half stops being overloaded.
    #
    # SCIENCE BEHAVIOUR IS UNCHANGED: still exactly one retry against
    # subset_base. Only a reporting flag moved.
    ld_overlap_zero_fallback <- TRUE
    attempt <- attempt + 1
    next
  }
  break
}

# 260805-23d Task 3 (BLOCKER-A). THE SOLE CALL SITE, sited here on purpose:
# AFTER the retry loop has settled (so a Path-2 retry cannot outrun the gate)
# and BEFORE the subset shrink below (so no fit can be built, and no output
# written, on a rejected declared panel). Under --ld-authoritative false this is
# a no-op by construction, so EUR / TRANS can never be aborted by it.
assert_declared_ld_authoritative(ld_result, ld_authoritative, opt$region, opt$ancestry,
                                 MIN_LD_OVERLAP, MIN_LD_COVERAGE, MIN_LD_MIN_USE)

if (!is.null(ld_result$subset_idx)) {
  subset <- subset[ld_result$subset_idx]
}

if (require_unique_key) {
  k <- paste(toupper(trimws(as.character(subset$CHR))), as.integer(subset$POS),
             toupper(trimws(as.character(subset$REF))), toupper(trimws(as.character(subset$ALT))), sep = ":")
  d <- duplicated(k) | duplicated(k, fromLast = TRUE)
  if (any(d)) stop(sprintf("DUPLICATE_ALLELE_KEYS: region=%s trait=%s ancestry=%s n_dup_rows=%d of %d; first: %s",
                           opt$region, opt$trait, opt$ancestry, sum(duplicated(k)), length(k),
                           paste(head(unique(k[d]), 5), collapse = ",")), call. = FALSE)
}

if (cap_after_ld && nrow(subset) > SUSIE_MAX_VARIANTS) {
  warning(sprintf(
    "Region %s contains %d variants after LD restriction (%d before; limit %d). Skipping fine-mapping.",
    opt$region, nrow(subset), n_variants_pre_ld, SUSIE_MAX_VARIANTS
  ))
  result <- list(
    trait = opt$trait,
    ancestry = opt$ancestry,
    method = opt$method,
    region_id = opt$region,
    chrom = reg$chr,
    start = reg$start,
    end = reg$end,
    sumstats = opt$sumstats,
    ld_dir = opt$`ld-dir`,
    status = "too_many_variants",
    notes = sprintf("n_variants=%d exceeds SUSIE_MAX_VARIANTS=%d after LD restriction", nrow(subset), SUSIE_MAX_VARIANTS),
    n_variants = nrow(subset),
    n_variants_pre_ld = n_variants_pre_ld,
    cap_stage = "after_ld_restriction",
    variant_catalog_path = opt$`variant-list`,
    variant_catalog_attempted = variant_catalog_attempted,
    variant_catalog_used = used_variant_catalog,
    variant_catalog_fallback = variant_catalog_fallback
  )
  write(toJSON(result, auto_unbox = TRUE, pretty = TRUE), file = opt$output)
  fit_rds_path <- sub("\\.json$", ".fit.rds", opt$output)
  saveRDS(list(status = "too_many_variants",
               region = opt$region,
               n_variants = nrow(subset),
               n_variants_pre_ld = n_variants_pre_ld,
               cap_stage = "after_ld_restriction",
               limit = SUSIE_MAX_VARIANTS), file = fit_rds_path)
  quit(status = 0)
}

# susie_credible_set_yield (2026-04-21): prefer the LD-side variant identifier
# as the canonical SNP name when the LD panel has authoritative rsids
# (e.g., 1000G EUR Phase 3 plink via build_ld_rds_1kg_eur), but only when
# the sumstats-side SNP_ID is a non-rsid (e.g., "12:111400006" from the
# Evangelou 2018 BP sumstats). This ensures annotate_susie names the fit
# with rsids — the build-invariant cross-source key that run_qtl_coloc.R
# uses for GWAS↔QTL variant matching. Without this, QTL coloc reports
# too_few_snps across all SH2B3/APOE/9p21/etc. rows because chr:pos-style
# SNP_IDs cannot be matched against GRCh38 QTL positions.
if (!is.null(ld_result$variants) &&
    "SNP_ID" %in% names(ld_result$variants) &&
    nrow(ld_result$variants) == nrow(subset)) {
  ld_ids <- as.character(ld_result$variants$SNP_ID)
  current_ids <- as.character(subset$SNP_ID)
  is_rsid_ld      <- grepl("^rs[0-9]+$", ld_ids)
  is_chrpos_sumst <- grepl("^[0-9XY]+:[0-9]+$", current_ids)
  # Override only where LD has a clean rsid and sumstats has a chr:pos or blank
  replace_mask <- is_rsid_ld & (is_chrpos_sumst | is.na(current_ids) | current_ids == "")
  if (any(replace_mask)) {
    message(sprintf(
      "Overriding %d sumstats SNP_IDs with LD-panel rsids (%d already rsid, %d unmatched).",
      sum(replace_mask),
      sum(grepl("^rs[0-9]+$", current_ids)),
      sum(!replace_mask & !grepl("^rs[0-9]+$", current_ids))
    ))
    subset[replace_mask, SNP_ID := ld_ids[replace_mask]]
  }
}

subset[, z := BETA / SE]
# 260805-o7o (m3-04c blast-radius FINDING H). THE ORIENTATION FLIP.
#
# The panel's LD is signed on ALT (plink --keep-allele-order => .bim A1 == ALT;
# src/python/plink_ld_to_npz.py:29-35) and the sumstats BETA is signed on ALT
# (harmonize_sumstats.py:255-262 sets ALT from RISK_ALLELE; harmonize_mvp.py:96-98
# maps REF->OA, ALT->EA). When the two ALTs are TRANSPOSED, z and R disagree in
# sign and SuSiE fits a MIRRORED LD structure with NO error and NO flag.
#
# Flipping z -- not dropping the variant -- is correct and free: a transposed row
# is legitimate data whose only defect is bookkeeping, and SuSiE's PIP is
# invariant to the coding of any single variant.
#
# BETA/SE IN `credible_sets` ARE DELIBERATELY NOT FLIPPED. They stay in sumstats
# effect-allele orientation, so no REPORTED direction of effect moves. Flipping
# them in the output would silently change a published effect direction.
#
# PLACEMENT IS LOAD-BEARING: AFTER the `subset <- subset[ld_result$subset_idx]`
# shrink above (so indices align) and AFTER `z` exists, but BEFORE the retry
# ladder below.
if (isTRUE(ld_allele_aware) && !is.null(ld_result$allele_orient)) {
  if (length(ld_result$allele_orient) != nrow(subset)) {
    stop(sprintf(paste0("LD_ALLELE_ORIENT_LENGTH_MISMATCH: orient=%d subset=%d ",
                        "region=%s ancestry=%s -- the orientation vector is out of ",
                        "step with the subset shrink; refusing to fit"),
                 length(ld_result$allele_orient), nrow(subset), opt$region, opt$ancestry),
         call. = FALSE)
  }
  subset[, z := z * ld_result$allele_orient]
}
mean_n <- suppressWarnings(mean(as.numeric(subset$N), na.rm = TRUE))
if (is.nan(mean_n) || is.infinite(mean_n)) {
  mean_n <- NA
}
ld_overlap_fraction <- ld_result$coverage %||% 0
# 260805-o7o (FINDING H): NULL whenever the allele-aware join did not run, which
# is what makes every counter render as JSON null rather than a misleading 0.
ld_allele_counts <- ld_result$allele_counts
if (is.null(ld_result$R)) {
  message(sprintf("No LD matrix found for %s (%s). Falling back to identity.", opt$region, opt$ancestry))
  R <- diag(nrow(subset))
  ld_source <- ld_result$source %||% "identity"
  ld_status <- ld_result$status
} else {
  R <- ld_result$R
  R <- (R + t(R)) / 2
  diag(R) <- 1
  ld_source <- ld_result$source
  ld_status <- ld_result$status
}

# REQ-2: structured retry ladder driven by YAML policy (Task 1-01-02).
# Replaces former 2-step tryCatch (max_iter bump + local regularize_ld with eps=1e-6).
ladder_policy <- list(
  L = min(L_DEFAULT, nrow(subset)),
  coverage = opt$`credible-set` %||% COVERAGE,
  max_iter_primary = MAX_ITER_PRIMARY,
  max_iter_retry = MAX_ITER_RETRY,
  ld_regularization_eps = LD_REG_EPS
)
if (exact_purity) ladder_policy$n_purity <- nrow(subset)
ladder_out <- run_susie_with_ladder(
  z = subset$z,
  R = R,
  policy = ladder_policy,
  n = mean_n
)
fit <- ladder_out$fit
convergence_status <- ladder_out$status
R_cs <- retained_fit_cs_matrix(R, ladder_out$regularized, mean_n, LD_REG_EPS)
if (is.null(fit) && ladder_exhausted_none) {
  warning(sprintf("Retry ladder exhausted for %s (%s); recording ladder_exhausted (no identity refit).",
                  opt$region, opt$ancestry))
  result <- list(
    trait = opt$trait,
    ancestry = opt$ancestry,
    method = opt$method,
    region_id = opt$region,
    chrom = reg$chr,
    start = reg$start,
    end = reg$end,
    sumstats = opt$sumstats,
    ld_dir = opt$`ld-dir`,
    ld_matrix = ld_source,
    ld_file_declared = opt$`ld-file`,
    ld_authoritative = ld_authoritative,
    ld_allele_aware               = ld_allele_aware,
    ld_allele_exact               = ld_allele_counts$exact %||% NA_integer_,
    ld_allele_flipped             = ld_allele_counts$flipped %||% NA_integer_,
    ld_allele_dropped_ambiguous   = ld_allele_counts$dropped_ambiguous %||% NA_integer_,
    ld_allele_dropped_palindromic = ld_allele_counts$dropped_palindromic %||% NA_integer_,
    ld_allele_dropped_mismatch    = ld_allele_counts$dropped_mismatch %||% NA_integer_,
    ld_allele_dropped_unusable    = ld_allele_counts$dropped_unusable %||% NA_integer_,
    ld_allele_catalog_join        = allele_catalog_join %||% NA_character_,
    ld_status = ld_status,
    ld_overlap = ld_overlap,
    ld_overlap_fraction = ld_overlap_fraction,
    status = "ladder_exhausted",
    ladder_status = convergence_status,
    notes = "retry ladder returned no fit; no identity-LD refit",
    n_variants = nrow(subset),
    variant_catalog_path = opt$`variant-list`,
    variant_catalog_attempted = variant_catalog_attempted,
    variant_catalog_used = used_variant_catalog
  )
  dir.create(dirname(opt$output), showWarnings = FALSE, recursive = TRUE)
  write(toJSON(result, auto_unbox = TRUE, pretty = TRUE, na = "null"), opt$output)
  fit_rds_path <- sub("\\.json$", ".fit.rds", opt$output)
  saveRDS(list(status = "ladder_exhausted",
               region = opt$region,
               ladder_status = convergence_status,
               n_variants = nrow(subset)), file = fit_rds_path)
  quit(status = 0)
}
if (is.null(fit)) {
  # Final identity fallback (preserves prior behavior of always returning a fit object)
  message(sprintf(
    "Retry ladder exhausted for %s (%s); falling back to identity LD.",
    opt$region, opt$ancestry
  ))
  ld_status <- paste(ld_status, "fallback_identity", sep = ";")
  ld_source <- "identity_fallback"
  ladder_out <- run_susie_with_ladder(
    z = subset$z, R = diag(nrow(subset)),
    policy = ladder_policy, n = mean_n
  )
  fit <- ladder_out$fit
  convergence_status <- paste(ladder_out$status, "identity_fallback", sep = ";")
  R_cs <- retained_fit_cs_matrix(diag(nrow(subset)), ladder_out$regularized, mean_n, LD_REG_EPS)
}
cs <- fit$sets

credible_sets <- list()
if (!is.null(cs$cs)) {
  for (i in seq_along(cs$cs)) {
    set_indices <- cs$cs[[i]]
    variants <- subset[set_indices, list(CHR, POS, BETA, SE, pip = fit$pip[set_indices])]
    credible_sets[[paste0("CS", i)]] <- variants
  }
}

result <- list(
  trait = opt$trait,
  ancestry = opt$ancestry,
  method = opt$method,
  region_id = opt$region,
  chrom = reg$chr,
  start = reg$start,
  end = reg$end,
    sumstats = opt$sumstats,
    ld_dir = opt$`ld-dir`,
    ld_matrix = ld_source,
    # m3-04c Task 1b: DECLARED beside OPENED. ld_matrix is the path this script
    # actually opened; ld_file_declared is the path Snakemake resolved and
    # passed. Their equality is the per-region receipt for
    # `resolved == what-the-script-opens` AFTER the fire (plan verification 11).
    # Additive JSON keys are safe: summarize_finemap_results.py reads with
    # .get() against a fixed FIELDNAMES list.
    ld_file_declared = opt$`ld-file`,
    # 260805-23d Task 3: WHICH REGIME produced this row. ld_matrix ==
    # ld_file_declared is only meaningful when the declared panel was
    # authoritative; off the allow-list the two are expected to differ and a
    # mismatch is CORRECT (EUR/TRANS containment), not a regression. Without
    # this field a reader cannot tell those two cases apart -- and blast-radius
    # finding I is precisely that finemap_summary.tsv is panel-blind.
    #
    # ld_reject_reason is DELIBERATELY NOT emitted here: a rejection stop()s
    # before this list is built and no rejection can be produced off the
    # allow-list, so the field would be structurally incapable of ever being
    # non-null -- the same vacuous-assertion shape this sweep exists to remove.
    ld_authoritative = ld_authoritative,
    # 260805-o7o (FINDING H): the join's disposition counters. NA -- NOT 0 --
    # when allele_aware is FALSE: toJSON(na = "null") below renders NA as JSON
    # null -> Python None -> an EMPTY TSV cell, so a reader can tell "not
    # measured" (EUR / TRANS, off the allow-list) from "measured, and the join
    # was clean" (AFR, all zeros). A field that can only ever hold one value is
    # not observability -- the same anti-vacuity discipline that kept
    # ld_reject_reason out of this list above.
    ld_allele_aware               = ld_allele_aware,
    ld_allele_exact               = ld_allele_counts$exact %||% NA_integer_,
    ld_allele_flipped             = ld_allele_counts$flipped %||% NA_integer_,
    ld_allele_dropped_ambiguous   = ld_allele_counts$dropped_ambiguous %||% NA_integer_,
    ld_allele_dropped_palindromic = ld_allele_counts$dropped_palindromic %||% NA_integer_,
    ld_allele_dropped_mismatch    = ld_allele_counts$dropped_mismatch %||% NA_integer_,
    ld_allele_dropped_unusable    = ld_allele_counts$dropped_unusable %||% NA_integer_,
    ld_allele_catalog_join        = allele_catalog_join %||% NA_character_,
    ld_status = ld_status,
    ld_overlap = ld_overlap,
    ld_overlap_fraction = ld_overlap_fraction,
    status = "success",
    variant_catalog_path = opt$`variant-list`,
    variant_catalog_attempted = variant_catalog_attempted,
    variant_catalog_used = used_variant_catalog,
    variant_catalog_fallback = variant_catalog_fallback,
    ld_overlap_zero_fallback = ld_overlap_zero_fallback,
    credible_sets = credible_sets,
    pip = fit$pip[fit$pip > 0]
)

# ============================================================
# Task 1-01-02: Fit persistence + D1/D2/D3 diagnostics + post-hoc sweep.
# ============================================================

# A6 fallback: annotate fit with coloc-compatible metadata (named pip, named sets, sld).
# Must come BEFORE saveRDS so Wave 3 coloc.susie can consume the .fit.rds directly.
if (!is.null(fit)) {
  if (!inherits(fit, "susie")) class(fit) <- c("susie", class(fit))
  snp_names <- if ("SNP_ID" %in% names(subset) && !all(is.na(subset$SNP_ID))) {
    ifelse(is.na(subset$SNP_ID) | subset$SNP_ID == "",
           sprintf("%s:%s", subset$CHR, subset$POS),
           as.character(subset$SNP_ID))
  } else {
    sprintf("%s:%s", subset$CHR, subset$POS)
  }
  snp_names <- make.unique(snp_names)
  # t1_phase2_first_production bugfix (qtl_coloc_snp_name_mismatch, 2026-04-20):
  # coloc:::annotate_susie calls .susie_setld(res$sets$cs, LD) which indexes
  # LD by credible-set variant NAMES. When LD is an identity fallback built
  # via diag(nrow(subset)), it has no dimnames and the name-based indexing
  # errors with "no 'dimnames' attribute for array", causing annotate_susie
  # to fail silently (tryCatch returns the un-annotated fit). This then
  # blocks Phase 2 coloc (run_qtl_coloc.R cannot extract SNP names).
  # Fix: attach snp_names as dimnames to R BEFORE annotate_susie so identity
  # LD and real LD take the same code path. No behavioral change for
  # already-named LD (dimnames overwrite is a no-op when length(snp_names)
  # matches nrow(R)).
  if (is.null(dimnames(R)) && nrow(R) == length(snp_names)) {
    dimnames(R) <- list(snp_names, snp_names)
  }
  fit <- tryCatch(
    coloc:::annotate_susie(fit, snp_names, R),
    error = function(e) {
      message(sprintf("annotate_susie failed (%s); saving un-annotated fit.", conditionMessage(e)))
      fit
    }
  )
  fit_rds_path <- sub("\\.json$", ".fit.rds", opt$output)
  dir.create(dirname(fit_rds_path), recursive = TRUE, showWarnings = FALSE)
  saveRDS(fit, file = fit_rds_path)
}

# D1 -- z-score sanity
z_ks <- tryCatch(ks.test(subset$z, "pnorm")$p.value, error = function(e) NA_real_)
d1 <- list(
  ks_pvalue = z_ks,
  max_abs_z = suppressWarnings(max(abs(subset$z), na.rm = TRUE)),
  lambda_gc = median(subset$z^2, na.rm = TRUE) / qchisq(0.5, df = 1)
)

# D2 -- convergence
d2 <- list(
  converged = isTRUE(fit$converged),
  niter = fit$niter %||% NA_integer_,
  elbo_final = if (!is.null(fit$elbo)) tail(fit$elbo, 1) else NA_real_,
  convergence_status = convergence_status
)

# D3 -- LD quality via kriging_rss (never serialize ggplot -- Pitfall 8)
krig_err <- NULL
krig <- tryCatch(
  susieR::kriging_rss(z = subset$z, R = R, n = mean_n),
  error = function(e) { krig_err <<- conditionMessage(e); NULL }
)
d3 <- if (!is.null(krig)) {
  # susieR::kriging_rss returns $conditional_dist (not $conc) in susieR >= 0.12
  conc <- krig$conditional_dist %||% krig$conc
  if (!is.null(conc) && !is.null(conc$logLR) && is.numeric(conc$z)) {
    list(
      n_outliers = sum(conc$logLR > 2 & abs(conc$z) > 2, na.rm = TRUE),
      max_logLR  = suppressWarnings(max(conc$logLR, na.rm = TRUE)),
      lambda     = krig$lambda %||% NA_real_
    )
  } else {
    list(n_outliers = NA_integer_, max_logLR = NA_real_, lambda = NA_real_)
  }
} else list(n_outliers = NA_integer_, max_logLR = NA_real_, lambda = NA_real_)
if (kriging_outlier_keys) {
  if (!all(c("REF", "ALT") %in% names(subset)) ||
      any(is.na(subset$REF) | is.na(subset$ALT) | !nzchar(trimws(subset$REF)) | !nzchar(trimws(subset$ALT))))
    stop(sprintf("KRIGING_KEYS_NO_ALLELES: region=%s trait=%s ancestry=%s", opt$region, opt$trait, opt$ancestry),
         call. = FALSE)
  conc_k <- if (!is.null(krig)) krig$conditional_dist %||% krig$conc else NULL
  if (!is.null(conc_k) && !is.null(conc_k$logLR) && is.numeric(conc_k$z)) {
    k <- paste(toupper(trimws(as.character(subset$CHR))), as.integer(subset$POS),
               toupper(trimws(as.character(subset$REF))), toupper(trimws(as.character(subset$ALT))), sep = ":")
    d3$outlier_keys <- I(sort(k[which(conc_k$logLR > 2 & abs(conc_k$z) > 2)], method = "radix"))
    d3$n_tested <- nrow(subset)
    d3$kriging_error <- NA_character_
  } else {
    d3$outlier_keys <- NA
    d3$n_tested <- NA_integer_
    d3$kriging_error <- krig_err %||% "kriging_rss returned no conditional_dist"
  }
}

# D3b -- m3-02e Move 3 (Zou 2022): SuSiE-RSS estimate_s z-vs-LD consistency guard.
# estimate_s_rss returns a scalar s in [0,1] measuring agreement between the GWAS
# z-scores and the LD matrix. A high s indicates a z-vs-LD mismatch -- exactly the
# allele-flip / encoding failure that the native-plink AFR LD (--keep-allele-order)
# and the public-EUR hg19->hg38 liftover are most exposed to. Serialized per region
# (ld_z_consistency_s) so the finemap rule can flag an LD-source mismatch before it
# silently corrupts fine-mapping. tryCatch -> NA on any susieR-version/shape error
# (additive field; backward compatible with summarize_finemap_results.py).
s_estimate <- tryCatch(
  susieR::estimate_s_rss(z = subset$z, R = R, n = mean_n),
  error = function(e) NA_real_
)
result$d3b_ld_z_consistency_s   <- s_estimate
result$ld_source_mismatch_flag  <- isTRUE(is.numeric(s_estimate) && s_estimate > 0.5)

# Post-hoc min_abs_corr sweep (FREE -- no refit, Pattern 4)
N_PURITY <- if (exact_purity) nrow(R_cs) else 100
sweep_rows <- lapply(MIN_ABS_CORR_SWEEP, function(macor) {
  cs_m <- tryCatch(
    susieR::susie_get_cs(fit, Xcorr = R_cs, coverage = COVERAGE, min_abs_corr = macor, n_purity = N_PURITY),
    error = function(e) list(cs = list())
  )
  n_cs <- length(cs_m$cs %||% list())
  list(
    min_abs_corr = macor,
    n_CS = n_cs,
    cs_sizes = if (n_cs > 0) as.integer(sapply(cs_m$cs, length)) else integer(0),
    cs_pip_sum = if (n_cs > 0) as.numeric(sapply(cs_m$cs, function(idx) sum(fit$pip[idx]))) else numeric(0)
  )
})

# L saturation flag at default macor
n_cs_default <- tryCatch(
  length((susieR::susie_get_cs(fit, Xcorr = R_cs, coverage = COVERAGE,
                               min_abs_corr = MIN_ABS_CORR_DEFAULT, n_purity = N_PURITY)$cs) %||% list()),
  error = function(e) NA_integer_
)
l_saturated <- isTRUE(n_cs_default >= L_DEFAULT)

# Augment result list (backward compatible with summarize_finemap_results.py)
result$min_abs_corr_sweep <- sweep_rows
result$L_used              <- L_DEFAULT
result$L_saturated         <- l_saturated
result$converged           <- d2$converged
result$niter               <- d2$niter
result$elbo_final          <- d2$elbo_final
result$convergence_status  <- convergence_status
result$status              <- if (grepl("non_converged", convergence_status)) "non_converged" else "ok"
result$d1_zscore_sanity    <- d1
result$d2_convergence      <- d2
result$d3_ld_quality       <- d3
result$policy_hash         <- digest::digest(policy, algo = "sha1")

dir.create(dirname(opt$output), showWarnings = FALSE, recursive = TRUE)
write(toJSON(result, auto_unbox = TRUE, pretty = TRUE, na = "null"), file = opt$output)
