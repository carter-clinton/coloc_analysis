# Stop-before-fit R profile (loaded via R_PROFILE). Pre-lock measurement only (15.9c); not part of the locked tree.
# Does nothing unless R4_STOP_BEFORE_FIT is set. When set it fails closed: anything unexpected quits with status 98.
#   R4_STOP_BEFORE_FIT  susie_rss | runsusie
#   R4_STOP_SCRIPT      repo-relative script; susie_rss: CURRENT_SCRIPT or LEGACY_SCRIPT, runsusie: run_qtl_coloc.R
#   R4_STOP_REPO        repo root; normalize(R4_STOP_REPO/R4_STOP_SCRIPT) must equal normalize(--file=) exactly
#   R4_STOP_OUT         susie_rss: SNP names, one per line; runsusie: {"n_snps": <length(d$snp)>}
# stderr: "R4_STOP_ARMED <mode> <script>" once the checks pass, "R4_STOP_INSTALLED <pkg>::<fn>" once the stub is
# installed and verified. The stub writes R4_STOP_OUT and quits 97, so no SuSiE fit runs.
# Test-only: R4_STOP_TEST_PREHOOK=<file> is sourced before the hook registers; R4_STOP_TEST_BAD_INSTALL=1 makes the
# install assign a different object.
local({
  mode <- Sys.getenv("R4_STOP_BEFORE_FIT")
  if (!nzchar(mode)) return(invisible(NULL))

  die <- function(why) {
    try(cat(sprintf("R4_STOP_FAIL %s\n", why), file = stderr()), silent = TRUE)
    quit(save = "no", status = 98, runLast = FALSE)
  }
  allowed <- list(
    susie_rss = c("src/legacy/region_analysis/scripts/run_susie_rss.R", "data/r4/legacy_code/run_susie_rss_3dd76df.R"),
    runsusie = "src/snakemake/scripts/run_qtl_coloc.R")
  target <- list(susie_rss = c("susieR", "susie_rss"), runsusie = c("coloc", "runsusie"))
  if (!mode %in% names(allowed)) die(sprintf("unknown mode '%s'", mode))
  script <- Sys.getenv("R4_STOP_SCRIPT")
  repo <- Sys.getenv("R4_STOP_REPO")
  out <- Sys.getenv("R4_STOP_OUT")
  if (!nzchar(out)) die("R4_STOP_OUT unset")
  if (!nzchar(repo)) die("R4_STOP_REPO unset")
  if (!script %in% allowed[[mode]]) die(sprintf("script '%s' not allowed for mode %s", script, mode))
  file_arg <- sub("^--file=", "", grep("^--file=", commandArgs(FALSE), value = TRUE))
  if (length(file_arg) != 1L) die("no single --file= argument")
  declared <- file.path(repo, script)
  if (!file.exists(file_arg) || !file.exists(declared)) die("script file missing")
  running <- normalizePath(file_arg, mustWork = TRUE)
  if (!identical(running, normalizePath(declared, mustWork = TRUE)))
    die(sprintf("running %s, declared %s", running, declared))
  cat(sprintf("R4_STOP_ARMED %s %s\n", mode, running), file = stderr())

  write_out <- function(lines) {
    tmp <- paste0(out, ".tmp")
    writeLines(lines, tmp)
    if (!file.rename(tmp, out)) stop("rename failed")
  }
  stub <- if (mode == "susie_rss") {
    function(...) {
      tryCatch({
        subset <- get("subset", envir = globalenv())
        # The scripts' own naming after the fit (run_susie_rss.R and LEGACY_SCRIPT, identical text), quoted:
        snp_names <- if ("SNP_ID" %in% names(subset) && !all(is.na(subset$SNP_ID))) {
          ifelse(is.na(subset$SNP_ID) | subset$SNP_ID == "",
                 sprintf("%s:%s", subset$CHR, subset$POS),
                 as.character(subset$SNP_ID))
        } else {
          sprintf("%s:%s", subset$CHR, subset$POS)
        }
        snp_names <- make.unique(snp_names)
        write_out(snp_names)
      }, error = function(e) die(sprintf("susie_rss stub: %s", conditionMessage(e))))
      quit(save = "no", status = 97, runLast = FALSE)
    }
  } else {
    function(d, ...) {
      tryCatch(write_out(sprintf('{"n_snps": %d}', length(d$snp))),
               error = function(e) die(sprintf("runsusie stub: %s", conditionMessage(e))))
      quit(save = "no", status = 97, runLast = FALSE)
    }
  }
  pkg <- target[[mode]][1]
  fn <- target[[mode]][2]
  bad <- identical(Sys.getenv("R4_STOP_TEST_BAD_INSTALL"), "1")
  install <- function(...) {
    tryCatch({
      ns <- asNamespace(pkg)
      utils::assignInNamespace(fn, if (bad) get(fn, envir = ns) else stub, ns = pkg)
      ok <- identical(get(fn, envir = ns), stub)
    }, error = function(e) die(sprintf("install %s::%s: %s", pkg, fn, conditionMessage(e))))
    if (!isTRUE(ok)) die(sprintf("%s::%s not replaced", pkg, fn))
    cat(sprintf("R4_STOP_INSTALLED %s::%s\n", pkg, fn), file = stderr())
  }

  prehook <- Sys.getenv("R4_STOP_TEST_PREHOOK")
  if (nzchar(prehook))
    tryCatch(sys.source(prehook, envir = new.env(parent = globalenv())),
             error = function(e) die(sprintf("prehook: %s", conditionMessage(e))))
  if (isNamespaceLoaded(pkg)) install() else setHook(packageEvent(pkg, "onLoad"), install)
  invisible(NULL)
})
