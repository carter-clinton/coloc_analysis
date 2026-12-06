# Names-only stand-in GWAS fit (15.9c pre-lock measurement; not part of the locked tree).
# Usage: Rscript write_names_standin_fit.R <names.txt> <out.rds>
# names.txt: one SNP name per line, as the stop-before-fit profile captures them. The stand-in carries only what
# run_qtl_coloc.R reads before coloc::runsusie: class "susie", colnames(alpha) and names(pip). No credible sets.
a <- commandArgs(trailingOnly = TRUE)
if (length(a) != 2L) stop("usage: write_names_standin_fit.R <names.txt> <out.rds>", call. = FALSE)
nm <- readLines(a[1], warn = FALSE)
n <- length(nm)
if (n == 0L) stop("no names in ", a[1], call. = FALSE)
if (anyNA(nm) || any(!nzchar(nm))) stop("blank name in ", a[1], call. = FALSE)
if (anyDuplicated(nm)) stop("duplicated name in ", a[1], call. = FALSE)
fit <- structure(list(alpha = matrix(0, 1, n, dimnames = list(NULL, nm)),
                      pip = setNames(numeric(n), nm)), class = "susie")
saveRDS(fit, a[2])
