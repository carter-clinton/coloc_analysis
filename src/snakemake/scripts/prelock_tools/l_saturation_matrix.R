# Pre-lock measurement only (15.9d F1); not part of the locked tree. From saved fits, measures which correlation
# matrix the min_abs_corr sweep and L saturation are computed on (panel R vs the retained fit's regularized matrix).
# It never fits: susieR::susie, susie_rss, susie_suff_stat and coloc::runsusie are replaced by stubs that write the
# sentinel and quit 97 before anything else runs; an install that does not verify (identical()) quits 98.
# The only susieR calls are susie_get_cs / in_CS on saved fit objects.
#
# Usage: Rscript l_saturation_matrix.R <spec.json> <out.json>
# spec: sentinel, exact_r (file holding measure_fit_eligibility._EXACT_R), variant_match, tabix, policies, seed,
#       ulp_rel, fits: [{label, json, rds, fit_coverage, exact_purity, allow_duplicate_rows, xcorr_rds}]
# xcorr_rds (synthetic fixtures): the fit's p x p panel matrix, used instead of mapping names to the panel.
# Test-only env: R4_LSAT_TEST_BAD_INSTALL=1 (the install assigns the original), R4_LSAT_TEST_CALL=<pkg::fn>.
.lsat_args <- commandArgs(trailingOnly = TRUE)
if (length(.lsat_args) != 2L) {
  cat("usage: l_saturation_matrix.R <spec.json> <out.json>\n", file = stderr())
  quit(save = "no", status = 2, runLast = FALSE)
}
.lsat_spec <- jsonlite::fromJSON(.lsat_args[1], simplifyVector = FALSE)

local({
  die <- function(why) {
    try(cat(sprintf("LSAT_STUB_FAIL %s\n", why), file = stderr()), silent = TRUE)
    quit(save = "no", status = 98, runLast = FALSE)
  }
  sentinel <- .lsat_spec$sentinel
  if (is.null(sentinel) || !nzchar(sentinel)) die("no sentinel path in the spec")
  bad <- identical(Sys.getenv("R4_LSAT_TEST_BAD_INSTALL"), "1")
  for (t in list(c("susieR", "susie"), c("susieR", "susie_rss"), c("susieR", "susie_suff_stat"),
                 c("coloc", "runsusie"))) {
    pkg <- t[1]; fn <- t[2]
    stub <- local({
      what <- paste0(pkg, "::", fn); s <- sentinel
      function(...) {
        writeLines(what, s)
        quit(save = "no", status = 97, runLast = FALSE)
      }
    })
    ok <- tryCatch({
      ns <- asNamespace(pkg)
      utils::assignInNamespace(fn, if (bad) get(fn, envir = ns) else stub, ns = pkg)
      identical(get(fn, envir = ns), stub) &&
        (!(fn %in% getNamespaceExports(pkg)) || identical(getExportedValue(pkg, fn), stub))
    }, error = function(e) die(sprintf("install %s::%s: %s", pkg, fn, conditionMessage(e))))
    if (!isTRUE(ok)) die(sprintf("%s::%s not replaced", pkg, fn))
    cat(sprintf("LSAT_STUB_INSTALLED %s::%s\n", pkg, fn), file = stderr())
  }
})
local({
  tc <- Sys.getenv("R4_LSAT_TEST_CALL")
  if (nzchar(tc)) eval(parse(text = paste0(tc, "()")))
})

suppressPackageStartupMessages({ library(data.table); library(jsonlite) })
`%||%` <- function(x, y) if (is.null(x)) y else x
spec <- .lsat_spec
source(spec$variant_match)
tabix <- spec$tabix
SEED <- as.integer(spec$seed %||% 1L)
ULP_REL <- as.numeric(spec$ulp_rel %||% 1e-12)

# creg and read_window, taken from measure_fit_eligibility's R text (that file is not edited)
.exact <- parse(file = spec$exact_r, keep.source = FALSE)
pick <- function(name) {
  for (e in .exact) if (is.call(e) && identical(e[[1]], as.name("<-")) && identical(e[[2]], as.name(name)))
    return(e[[3]])
  stop(sprintf("LSAT: %s not found in %s", name, spec$exact_r), call. = FALSE)
}
.creg_expr <- pick("creg")
read_window <- eval(pick("read_window"))
creg_for <- function(eps) {
  env <- new.env(parent = globalenv())
  env$eps <- eps
  eval(.creg_expr, env)
}

policies <- list()
for (p in spec$policies) {
  pol <- yaml::read_yaml(p)
  policies[[digest::digest(pol, algo = "sha1")]] <- list(path = p, policy = pol)
}

# the script's sweep and L saturation, Xcorr = X
sweep_on <- function(fit, X, cov, macs, def, npur, L) {
  rows <- lapply(macs, function(macor) {
    cs_m <- tryCatch(susieR::susie_get_cs(fit, Xcorr = X, coverage = cov, min_abs_corr = macor, n_purity = npur),
                     error = function(e) list(cs = list()))
    n_cs <- length(cs_m$cs %||% list())
    list(min_abs_corr = macor, n_CS = n_cs,
         cs_sizes = if (n_cs > 0) as.integer(sapply(cs_m$cs, length)) else integer(0),
         cs_pip_sum = if (n_cs > 0) as.numeric(sapply(cs_m$cs, function(idx) sum(fit$pip[idx]))) else numeric(0))
  })
  n_def <- tryCatch(length((susieR::susie_get_cs(fit, Xcorr = X, coverage = cov, min_abs_corr = def,
                                                 n_purity = npur)$cs) %||% list()),
                    error = function(e) NA_integer_)
  list(sweep = rows, L_saturated = isTRUE(n_def >= L))
}
ser <- function(sw, L, digits = 4) {
  if (is.na(digits)) digits <- NA
  as.character(toJSON(list(min_abs_corr_sweep = sw, L_saturated = L), auto_unbox = TRUE, na = "null",
                      digits = digits))
}

# do the stored sets (fit$sets) come from the purity filter on X? fit coverage, susie default min_abs_corr 0.5,
# components larger than the fit's n_purity accepted as stored (their purity was a subsample)
kept_check <- function(fit, X, cov, npur) {
  st <- fit$sets
  sidx <- as.integer(st$cs_index %||% integer(0))
  if (length(st$cs %||% list()) != length(sidx)) return(FALSE)
  g <- susieR::susie_get_cs(fit, Xcorr = X, coverage = cov, min_abs_corr = 0, n_purity = ncol(X))
  idx <- as.integer(g$cs_index %||% integer(0))
  pur <- as.numeric(g$purity$min.abs.corr %||% numeric(0))
  size <- as.integer(lengths(g$cs %||% list()))
  if (!all(sidx %in% idx)) return(FALSE)
  ics <- susieR:::in_CS(fit$alpha, cov)
  for (j in seq_along(sidx))
    if (!identical(as.integer(unname(st$cs[[j]])), as.integer(which(ics[sidx[j], ] != 0)))) return(FALSE)
  exact <- size <= npur
  for (i in seq_along(idx)) if (exact[i] && ((pur[i] >= 0.5) != (idx[i] %in% sidx))) return(FALSE)
  if (all(exact[match(sidx, idx)])) {
    keep <- idx %in% sidx
    want <- idx[keep][order(pur[keep], decreasing = TRUE)]
    if (!identical(want, sidx)) return(FALSE)
  }
  TRUE
}

# member pairs of the sweep candidate sets in a window m <= |r| < m (1 + eps); ulp: within ULP_REL * m of a bound
windows <- function(sets, R, ms, eps, npur) {
  pairs <- list(); hx <- 0L; hs <- 0L; ulp <- 0L; hit_m <- numeric(0)
  for (s in sets) {
    s <- as.integer(s)
    if (length(s) < 2L) next
    A <- abs(R[s, s, drop = FALSE])
    ut <- which(upper.tri(A), arr.ind = TRUE)
    a <- A[ut]
    hit <- rep(FALSE, length(a)); near <- rep(FALSE, length(a))
    for (m in ms) {
      h <- a >= m & a < m * (1 + eps)
      if (any(h)) hit_m <- c(hit_m, m)
      hit <- hit | h
      near <- near | abs(a - m) <= ULP_REL * m | abs(a - m * (1 + eps)) <= ULP_REL * m
    }
    if (length(s) > npur) hs <- hs + sum(hit) else hx <- hx + sum(hit)
    ulp <- ulp + sum(near)
  }
  list(n_window_pairs = hx + hs, hits_exact = hx, hits_subsampled = hs, n_ulp_pairs = ulp,
       window_m = sort(unique(hit_m)))
}

panel_matrix <- function(d, fit, members, allow_dup) {
  panel <- d$ld_file_declared %||% d$ld_matrix
  if (is.null(panel) || !file.exists(panel)) return(list(why = "missing_panel"))
  if (is.null(d$variant_catalog_path) || !file.exists(d$variant_catalog_path)) return(list(why = "missing_catalog"))
  if (is.null(d$sumstats) || !file.exists(d$sumstats)) return(list(why = "missing_sumstats"))
  P <- readRDS(panel)
  if (is.null(P$R)) return(list(why = "panel_without_matrix"))
  n <- ncol(fit$alpha)
  nm <- colnames(fit$alpha) %||% names(fit$pip)
  if (is.null(nm) || length(nm) != n) return(list(why = "fit_without_names"))
  idx <- integer(0)
  if (length(members)) {
    res <- resolve_fit_names(nm[members], read_window(d), fread(d$variant_catalog_path, colClasses = "character"),
                             P$variants, isTRUE(allow_dup))
    p <- panel_alleles(P$variants); pk <- paste(p$chr, p$pos, p$ref, p$alt, sep = ":")
    idx <- vapply(seq_len(nrow(res)), function(j) {
      if (res$status[j] != "ok") return(NA_integer_)
      h <- which(pk == paste(res$chr[j], res$pos[j], res$ref[j], res$alt[j], sep = ":"))
      if (!length(h)) h <- which(pk == paste(res$chr[j], res$pos[j], res$alt[j], res$ref[j], sep = ":"))
      if (length(h) == 1) h else NA_integer_
    }, integer(1))
    if (anyNA(idx)) return(list(why = sprintf("unmapped_names:%d", sum(is.na(idx))),
                                unmapped = head(nm[members][is.na(idx)], 10)))
  }
  R_fit <- diag(n)
  if (length(members)) {
    sub <- as.matrix(P$R)[idx, idx, drop = FALSE]
    sub <- (sub + t(sub)) / 2; diag(sub) <- 1
    R_fit[members, members] <- sub
  }
  rm(P); invisible(gc(verbose = FALSE))
  list(R = R_fit, panel = panel)
}

one <- function(f) {
  nm <- function(why, extra = list()) c(list(label = f$label, not_measurable = why), extra)
  if (!file.exists(f$json)) return(nm("missing_json"))
  if (!file.exists(f$rds)) return(nm("missing_rds"))
  d <- fromJSON(f$json, simplifyVector = FALSE)
  fit <- readRDS(f$rds)
  if (is.null(fit$alpha) || !is.matrix(fit$alpha)) return(nm("rds_not_a_fit"))
  pp <- policies[[d$policy_hash %||% ""]]
  if (is.null(pp)) return(nm("policy_unknown"))
  pol <- pp$policy
  COVERAGE <- pol$susie$coverage %||% 0.95
  eps <- as.numeric(pol$susie$ld_regularization_eps %||% 1e-4)
  SWEEP <- as.numeric(unlist(pol$susie$min_abs_corr_sweep %||% c(0.1, 0.5, 0.9)))
  DEF <- as.numeric(pol$susie$min_abs_corr_default %||% 0.5)
  L <- as.numeric(d$L_used)
  fit_cov <- as.numeric(f$fit_coverage %||% COVERAGE)
  rc <- fit$sets$requested_coverage
  if (!is.null(rc) && !isTRUE(all.equal(as.numeric(rc), fit_cov, tolerance = 0)))
    return(nm("coverage_mismatch", list(requested_coverage = rc, fit_coverage = fit_cov)))
  n <- ncol(fit$alpha)
  exact <- isTRUE(f$exact_purity)
  npur <- if (exact) n else 100
  conv <- as.character(d$convergence_status %||% "")
  base <- sub(";identity_fallback$", "", conv)
  if (!base %in% c("converged_regularized", "non_converged")) return(nm(sprintf("out_of_scope_status:%s", conv)))
  identity <- grepl("identity_fallback", conv) ||
    sub(";.*$", "", as.character(d$ld_status %||% "")) %in% c("identity", "ld_missing") ||
    isTRUE(d$ld_overlap_zero_fallback)
  sw_cand <- susieR::susie_get_cs(fit, coverage = COVERAGE)$cs %||% list()
  kp_cand <- susieR::susie_get_cs(fit, coverage = fit_cov)$cs %||% list()
  members <- sort(unique(as.integer(unlist(c(sw_cand, kp_cand)))))
  panel <- NA_character_
  if (identity) {
    R_fit <- diag(n)
  } else if (!is.null(f$xcorr_rds)) {
    if (!file.exists(f$xcorr_rds)) return(nm("missing_panel"))
    R_fit <- readRDS(f$xcorr_rds)
    if (!identical(dim(R_fit), c(n, n))) return(nm("panel_dim_mismatch"))
    panel <- f$xcorr_rds
  } else {
    pm <- panel_matrix(d, fit, members, f$allow_duplicate_rows)
    if (!is.null(pm$why)) return(nm(pm$why, list(unmapped = pm$unmapped)))
    R_fit <- pm$R; panel <- pm$panel
  }
  creg <- creg_for(eps)
  if (identity) {
    kept <- "identity"; okR <- NA; okP <- NA
  } else {
    Xreg <- creg(R_fit)
    okR <- kept_check(fit, Xreg, fit_cov, npur)
    okP <- kept_check(fit, R_fit, fit_cov, npur)
    kept <- if (base == "converged_regularized") { if (okR) "regularized" else NA_character_ }
            else if (okR && okP) "ambiguous" else if (okR) "regularized" else if (okP) "panel_fallback" else NA_character_
    if (is.na(kept)) return(nm("kept_matrix_unmatched", list(kept_regularized_ok = okR, kept_panel_ok = okP)))
  }
  set.seed(SEED); OLD <- sweep_on(fit, R_fit, COVERAGE, SWEEP, DEF, npur, L)
  Xnew <- if (kept %in% c("regularized", "ambiguous")) Xreg else R_fit
  set.seed(SEED); NEW <- sweep_on(fit, Xnew, COVERAGE, SWEEP, DEF, npur, L)
  w <- windows(sw_cand, R_fit, sort(unique(c(SWEEP, DEF))), eps, npur)
  rec <- ser(d$min_abs_corr_sweep, d$L_saturated)
  out <- c(list(label = f$label, not_measurable = NULL, kept_matrix = kept, kept_regularized_ok = okR,
                kept_panel_ok = okP, convergence_status = conv, n_variants = n, exact_purity = exact, n_purity = npur,
                eps = eps, coverage = COVERAGE, fit_coverage = fit_cov, panel = panel,
                sweep_candidate_sizes = I(as.integer(lengths(sw_cand))),
                kept_candidate_sizes = I(as.integer(lengths(kp_cand))),
                subsampled = any(lengths(sw_cand) > npur),
                old_L_saturated = OLD$L_saturated, new_L_saturated = NEW$L_saturated,
                old_n_cs = I(vapply(OLD$sweep, function(r) r$n_CS, integer(1))),
                new_n_cs = I(vapply(NEW$sweep, function(r) r$n_CS, integer(1))),
                old_ser = ser(OLD$sweep, OLD$L_saturated), new_ser = ser(NEW$sweep, NEW$L_saturated),
                old_full = ser(OLD$sweep, OLD$L_saturated, NA), new_full = ser(NEW$sweep, NEW$L_saturated, NA),
                rec_ser = rec), w)
  out$window_m <- I(w$window_m)
  rm(R_fit, Xnew); if (exists("Xreg")) rm(Xreg); invisible(gc(verbose = FALSE))
  out[!vapply(out, is.null, logical(1))]
}

res <- lapply(spec$fits, function(f) {
  r <- one(f)
  cat(sprintf("LSAT_FIT %s %s\n", f$label, r$not_measurable %||% r$kept_matrix), file = stderr())
  r
})
writeLines(toJSON(res, auto_unbox = TRUE, digits = NA, na = "null", null = "null"), .lsat_args[2])
cat("LSAT_DONE\n", file = stderr())
