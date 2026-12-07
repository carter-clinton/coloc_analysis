"""15.9d F1 fixtures: credible-set member pairs placed at chosen |r| around the min_abs_corr thresholds.

Two kinds (synthetic data only; no pilot or production fit):
- synthetic_fit: a saved susie-like object (alpha rows chosen; no IBSS) whose `sets` come from susieR::susie_get_cs on
  the kept matrix (`regularized` = cov2cor(R + eps I) or `panel` = R), the p x p panel matrix, and a fit JSON whose
  min_abs_corr_sweep / L_saturated are serialized as run_susie_rss.R writes them (Xcorr = R).
- script_fit: the CURRENT_SCRIPT (A3_1kg argv) on a toy region (build_fixture inputs with a toy panel), with
  susieR::susie_rss overridden so the ladder keeps a chosen fit (`regularized`: only the R_reg call succeeds,
  non-converged; `panel`: the R_reg call errors, fit2 on R kept; `converged_regularized`: only R_reg, converged).
  By default the script as it was at PRE_15_9D_REF (the code that wrote every measured fit); `script="current"` runs
  the working-tree file (or CSM_SCRIPT_UNDER_TEST, a perturbed copy for negative controls).
Rscript / bgzip / tabix come from test_frozen_script_armed_e2e (or RSCRIPT in the environment).
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from ta_r4 import commands, paths
from ta_r4.arms import ARMS

from ..conftest import REPO_ROOT, merged_config
from ..test_frozen_script_armed_e2e import ANC, HTS_BIN, REGION, TRAIT, _ok, _write_manifest, build_fixture
from ..test_frozen_script_armed_e2e import RSCRIPT as _E2E_RSCRIPT

RSCRIPT = os.environ.get("RSCRIPT") or _E2E_RSCRIPT
ARM = "A3_1kg"
EPS = 1e-4
FROZEN_REL = "src/legacy/region_analysis/scripts/run_susie_rss.R"
#: DIFFERENTIAL SUBSTRATE: run_susie_rss.R at the 15.9d start commit (before F1). Never re-pin.
PRE_15_9D_REF = "8d3270b6c377bc8a96fa6de2007fedba72679a75"

_POLICY = """susie:
  L: {L}
  coverage: {coverage}
  min_abs_corr_default: 0.5
  min_abs_corr_sweep: [0.1, 0.5, 0.9]
  ld_regularization_eps: {eps}
"""

_SYNTH_R = r'''
suppressPackageStartupMessages(library(jsonlite))
s <- fromJSON(commandArgs(TRUE)[1], simplifyVector = TRUE)
R <- matrix(as.numeric(s$R), s$p, s$p)
alpha <- matrix(as.numeric(s$alpha), ncol = s$p)
stopifnot(identical(dim(as.matrix(s$alpha)), dim(alpha)), isSymmetric(R))
fit <- list(alpha = alpha, V = rep(1, nrow(alpha)), pip = 1 - apply(1 - alpha, 2, prod))
class(fit) <- "susie"
X <- if (s$kept == "regularized") { Rr <- R; diag(Rr) <- diag(Rr) + s$eps; stats::cov2cor((Rr + t(Rr)) / 2) } else R
set.seed(s$seed)
fit$sets <- susieR::susie_get_cs(fit, coverage = s$fit_coverage, Xcorr = X, min_abs_corr = 0.5,
                                 check_symmetric = FALSE, n_purity = s$npur)
saveRDS(fit, s$rds); saveRDS(R, s$xcorr)
pol <- yaml::read_yaml(s$policy)
COV <- pol$susie$coverage; L <- pol$susie$L
sweep <- lapply(pol$susie$min_abs_corr_sweep, function(m) {
  cs_m <- tryCatch(susieR::susie_get_cs(fit, Xcorr = R, coverage = COV, min_abs_corr = m, n_purity = s$npur),
                   error = function(e) list(cs = list()))
  n_cs <- length(cs_m$cs %||% list())
  list(min_abs_corr = m, n_CS = n_cs,
       cs_sizes = if (n_cs > 0) as.integer(sapply(cs_m$cs, length)) else integer(0),
       cs_pip_sum = if (n_cs > 0) as.numeric(sapply(cs_m$cs, function(idx) sum(fit$pip[idx]))) else numeric(0))
})
n_def <- length(susieR::susie_get_cs(fit, Xcorr = R, coverage = COV, min_abs_corr = pol$susie$min_abs_corr_default,
                                     n_purity = s$npur)$cs %||% list())
res <- list(trait = "toy", convergence_status = s$status, ld_status = "ld_loaded;overlap_ok",
            ld_overlap_zero_fallback = s$overlap_zero, min_abs_corr_sweep = sweep, L_used = L,
            L_saturated = isTRUE(n_def >= L), policy_hash = digest::digest(pol, algo = "sha1"))
write(toJSON(res, auto_unbox = TRUE, pretty = TRUE, na = "null"), file = s$json)
cat("SYNTH_OK\n")
'''

_TOY_R = r'''
s <- jsonlite::fromJSON(commandArgs(TRUE)[1], simplifyVector = TRUE)
m <- s$m
R <- diag(m)
for (k in seq_len(nrow(s$pairs))) { i <- s$pairs[k, 1]; j <- s$pairs[k, 2]; R[i, j] <- R[j, i] <- s$pairs[k, 3] }
pos <- 1000L + 400L * (seq_len(m) - 1L)
v <- data.frame(SNP_ID = sprintf("rs%d", 8000000L + seq_len(m)), CHR = "1", POS = pos, A1 = "C", A2 = "A",
                REF = "A", ALT = "C", stringsAsFactors = FALSE)
saveRDS(list(R = R, variants = v, ld_source = "fixture_r4", region_id = "FIX_1", ancestry = "EUR"), s$panel)
ss <- data.frame(CHR = "1", POS = pos, REF = "A", ALT = "C", BETA = as.numeric(s$beta), SE = 0.01, P = 1e-5,
                 EAF = 0.3, N = if (isTRUE(s$n_missing)) NA_integer_ else 10000L, SNP_ID = sprintf("1:%d", pos), TRAIT = "hypertension", ANCESTRY = "EUR",
                 BUILD = "GRCh37")
plain <- sub("\\.bgz$", "", s$sumstats)
write.table(ss, plain, sep = "\t", quote = FALSE, row.names = FALSE)
stopifnot(system2(s$bgzip, c("-f", "-c", plain), stdout = s$sumstats) == 0); unlink(plain)
stopifnot(system2(s$tabix, c("-f", "-s", "1", "-b", "2", "-e", "2", "-S", "1", s$sumstats)) == 0)
write.table(ss[, c("CHR", "POS", "REF", "ALT", "SNP_ID")], s$catalog, sep = "\t", quote = FALSE, row.names = FALSE)
cat("TOY_OK\n")
'''

#: susie_rss overrides; `.csm_o` is the original. Forced non-convergence: max_iter = 1.
OVERRIDES = {
    "regularized": ('.csm_o <- susieR::susie_rss; assignInNamespace("susie_rss", function(z, R, ...) { a <- list(...); '
                    'if (all(diag(R) == 1)) stop("CSM_FORCED"); a$max_iter <- 1; '
                    'do.call(.csm_o, c(list(z = z, R = R), a)) }, "susieR"); '),
    "panel": ('.csm_o <- susieR::susie_rss; assignInNamespace("susie_rss", function(z, R, ...) { a <- list(...); '
              'if (any(diag(R) != 1)) stop("CSM_FORCED"); a$max_iter <- 1; '
              'do.call(.csm_o, c(list(z = z, R = R), a)) }, "susieR"); '),
    "converged_regularized": ('.csm_o <- susieR::susie_rss; assignInNamespace("susie_rss", function(z, R, ...) { '
                              'if (all(diag(R) == 1)) stop("CSM_FORCED"); .csm_o(z = z, R = R, ...) }, "susieR"); '),
    # fit1, fit2 and fit3 all run and none converges (fit3 kept)
    "all_non_converged": ('.csm_o <- susieR::susie_rss; assignInNamespace("susie_rss", function(z, R, ...) { '
                          'a <- list(...); a$max_iter <- 1; do.call(.csm_o, c(list(z = z, R = R), a)) }, "susieR"); '),
    # fit1 does not converge, fit2 (max_iter retry) does
    "converged_max_iter": ('.csm_o <- susieR::susie_rss; .csm_k <- 0L; assignInNamespace("susie_rss", '
                           'function(z, R, ...) { a <- list(...); .csm_k <<- .csm_k + 1L; '
                           'if (.csm_k == 1L) a$max_iter <- 1; do.call(.csm_o, c(list(z = z, R = R), a)) }, "susieR"); '),
    "converged_primary": "",
    # every call on the panel R errors and so does the first two on diag(p): the identity ladder keeps fit3
    "identity_fallback": ('.csm_o <- susieR::susie_rss; assignInNamespace("susie_rss", function(z, R, ...) { '
                          'if (any(R[upper.tri(R)] != 0) || all(diag(R) == 1)) stop("CSM_FORCED"); '
                          '.csm_o(z = z, R = R, ...) }, "susieR"); '),
}


def _env():
    return dict(os.environ, PATH=f"{Path(RSCRIPT).parent}:{os.environ['PATH']}")


def _rrun(code, spec, cwd):
    sp = Path(cwd) / f"spec_{abs(hash(json.dumps(spec, sort_keys=True)))}.json"
    sp.write_text(json.dumps(spec))
    rp = Path(cwd) / "builder.R"
    rp.write_text("`%||%` <- function(x, y) if (is.null(x)) y else x\n" + code)
    return _ok(subprocess.run([RSCRIPT, str(rp), str(sp)], cwd=cwd, env=_env(), capture_output=True, text=True))


def write_policy(path, *, L=1, coverage=0.95, eps=EPS):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(_POLICY.format(L=L, coverage=coverage, eps=eps))
    return str(path)


def pair_matrix(p, pairs, block=None):
    """p x p identity with R[i, j] = R[j, i] = r for (i, j, r) in pairs (1-based); block = (members, r) first."""
    R = [[1.0 if i == j else 0.0 for j in range(p)] for i in range(p)]
    if block:
        mem, r = block
        for i in mem:
            for j in mem:
                if i != j:
                    R[i - 1][j - 1] = r
    for i, j, r in pairs:
        R[i - 1][j - 1] = R[j - 1][i - 1] = r
    return R


def alpha_row(p, weights):
    """One alpha row: {variant (1-based): weight}, the rest spread evenly over the other variants."""
    rest = 1.0 - sum(weights.values())
    others = [k for k in range(1, p + 1) if k not in weights]
    return [weights.get(k, rest / len(others) if others else 0.0) for k in range(1, p + 1)]


def synthetic_fit(root, name, *, R, alpha, kept="regularized", status="non_converged", fit_coverage=0.95,
                  coverage=0.95, L=1, npur=100, seed=1, overlap_zero=False, eps=EPS):
    """Write <name>.json / <name>.fit.rds / <name>.R.rds / <name>.policy.yaml under root; return a run-list row."""
    root = Path(root)
    pol = write_policy(root / f"{name}.policy.yaml", L=L, coverage=coverage, eps=eps)
    spec = {"p": len(R), "R": R, "alpha": alpha, "kept": kept, "eps": eps, "fit_coverage": fit_coverage, "npur": npur,
            "seed": seed, "status": status, "overlap_zero": overlap_zero, "policy": pol,
            "rds": str(root / f"{name}.fit.rds"), "xcorr": str(root / f"{name}.R.rds"), "json": str(root / f"{name}.json")}
    assert "SYNTH_OK" in _rrun(_SYNTH_R, spec, root).stdout
    return {"fit": f"{name}.json", "rds": f"{name}.fit.rds", "xcorr_rds": f"{name}.R.rds", "policy": f"{name}.policy.yaml",
            "exact_purity": "true" if npur != 100 else "false", "fit_coverage": repr(float(fit_coverage)),
            "allow_duplicate_rows": "false"}


def toy_region(root, *, m=20, pairs=((1, 2, 0.50002),), strong=(1, 2), beta=0.08, weak=0.001, L=1, n_missing=False):
    """build_fixture(root) with a toy panel (identity plus `pairs`), BETA `beta` at `strong`, policy L; N all NA if
    n_missing."""
    root = Path(root)
    panel = build_fixture(root)
    spec = {"m": m, "n_missing": bool(n_missing), "pairs": [list(x) for x in pairs], "beta": [beta if k in strong else weak for k in range(1, m + 1)],
            "panel": str(root / panel), "sumstats": str(root / paths.sumstats_path(TRAIT, ANC, ARM)),
            "catalog": str(root / paths.catalog_path(ARMS[ARM]["route"], REGION)), "bgzip": f"{HTS_BIN}/bgzip",
            "tabix": f"{HTS_BIN}/tabix"}
    assert "TOY_OK" in _rrun(_TOY_R, spec, root).stdout
    (root / paths.panel_manifest_path(ARM, ANC)).unlink()
    _write_manifest(root, ARM, panel, REGION)
    pol = root / ARMS[ARM]["policy"]
    txt = pol.read_text()
    assert txt.count("  L: 10\n") == 1
    pol.write_text(txt.replace("  L: 10\n", f"  L: {L}\n"))
    return panel


def fit_argv(extra=()):
    cfg = merged_config("config/ta_r4/overlay_base.yaml", f"config/ta_r4/overlay_{ARM}.yaml")
    return list(commands.fit_command(ARM, TRAIT, ANC, REGION, cfg, region_id=REGION)) + list(extra)


def script_path(root, script):
    """The run_susie_rss.R text to run: `pre_15_9d` (git show PRE_15_9D_REF, written under root) or `current`."""
    if script == "current":
        return os.environ.get("CSM_SCRIPT_UNDER_TEST") or FROZEN_REL
    assert script == "pre_15_9d", script
    dst = Path(root) / "run_susie_rss.pre_15_9d.R"
    if not dst.exists():
        dst.write_bytes(subprocess.run(["git", "show", f"{PRE_15_9D_REF}:{FROZEN_REL}"], cwd=REPO_ROOT,
                                       capture_output=True, check=True).stdout)
    return str(dst)


def set_flags(cmd, flags):
    """argv with each `--flag value` in flags replaced (the flag must be present once)."""
    cmd = list(cmd)
    for f, v in (flags or {}).items():
        assert cmd.count(f) == 1, f
        cmd[cmd.index(f) + 1] = v
    return cmd


def script_fit(root, keep, *, extra=(), script="pre_15_9d", flags=None, pre="", post="", env=None):
    """Run run_susie_rss.R (`script`, see script_path) on the toy region with the `keep` override; `pre` / `post` R
    code around the source; return a run-list row (paths rel. root)."""
    cmd = set_flags(fit_argv(extra), flags)
    i = cmd.index("Rscript")
    code = ("suppressPackageStartupMessages(library(susieR)); " + OVERRIDES[keep] + pre
            + f'source("{script_path(root, script)}"); ' + post)
    argv = cmd[:i] + [RSCRIPT, "-e", code] + cmd[i + 2:]
    _ok(subprocess.run([str(c) for c in argv], cwd=root, env=env or _env(), capture_output=True, text=True))
    js = paths.fit_json(ARM, TRAIT, ANC, REGION)
    a = list(cmd)
    return {"fit": js, "rds": paths.fit_rds(ARM, TRAIT, ANC, REGION), "policy": ARMS[ARM]["policy"],
            "exact_purity": "true" if "--exact-purity" in a and a[a.index("--exact-purity") + 1] == "true" else "false",
            "fit_coverage": a[a.index("--credible-set") + 1], "allow_duplicate_rows": "false",
            "json_doc": json.loads((Path(root) / js).read_text())}


def repo_root():
    return REPO_ROOT
