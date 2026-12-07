"""15.9d F1: run_susie_rss.R computes the min_abs_corr sweep and L saturation on the retained fit's correlation matrix.

When the ladder keeps fit3 (fitted on regularize_ld(R)), the sweep's Xcorr must equal, in values and dim, the Xcorr
susieR used when it built fit3's own sets; every other ladder outcome, and the simulation harness, must give the same
bytes as the script at PRE_15_9D_REF. Synthetic toy regions only (tests/ta_r4/fixtures/cs_matrix.py); susie_rss is
overridden so the ladder keeps a chosen fit, as the Range B measurement fixtures do.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pytest

from .conftest import REPO_ROOT
from .fixtures import cs_matrix as CM
from .test_simulation_harness import FIXTURE_PANELS_R, HARNESS, POLICY, PRIORS, SIM_CFG, r_json

#: DIFFERENTIAL SUBSTRATE: run_susie_rss.R at the 15.9d start commit (before F1). Never re-pin.
PRE_15_9D_REF = CM.PRE_15_9D_REF
OLD, NEW = "pre_15_9d", "current"
SWEEP_KEYS = ("min_abs_corr_sweep", "L_saturated")
#: repro-style argv: no exact purity, no kriging keys, identity fallback allowed (seeds from R_PROFILE_USER)
REPRO = {"--exact-purity": "false", "--kriging-outlier-keys": "false", "--ladder-exhausted-none": "false"}

#: records the Xcorr of every susie_get_cs call: internal (susie_suff_stat passes check_symmetric = FALSE) or not
CAPTURE_PRE = (
    '.csm_cap <- list(); .csm_gcs <- susieR::susie_get_cs; '
    'assignInNamespace("susie_get_cs", function(res, X = NULL, Xcorr = NULL, ..., check_symmetric = TRUE) { '
    '.csm_cap[[length(.csm_cap) + 1L]] <<- list(internal = !isTRUE(check_symmetric), Xcorr = Xcorr); '
    '.csm_gcs(res, X = X, Xcorr = Xcorr, ..., check_symmetric = check_symmetric) }, "susieR"); ')

COMPARE_R = r'''
cap <- readRDS("__CAP__"); int <- vapply(cap, function(x) isTRUE(x$internal), TRUE)
sw <- which(!int); last_int <- max(which(int)[which(int) < min(sw)])
a <- cap[[last_int]]$Xcorr
same <- vapply(sw, function(k) { b <- cap[[k]]$Xcorr; identical(c(a), c(b)) && identical(dim(a), dim(b)) }, TRUE)
dmax <- max(vapply(sw, function(k) max(abs(c(a) - c(cap[[k]]$Xcorr))), 0))
f <- readRDS("__RDS__")
cat(jsonlite::toJSON(list(n_internal = sum(int), n_sweep = length(sw), same = same, max_abs_diff = dmax,
                          diag_a = unique(diag(a)), n_sets = length(f$sets$cs)), auto_unbox = TRUE, digits = NA))
'''


def _env(root):
    prof = Path(root) / "seed_1.Rprofile"
    prof.write_text("set.seed(1L)\n")
    return dict(CM._env(), R_PROFILE_USER=str(prof))


def _r(code, cwd):
    p = CM._ok(subprocess.run([CM.RSCRIPT, "-e", code], cwd=cwd, env=CM._env(), capture_output=True, text=True))
    return json.loads(p.stdout.strip().splitlines()[-1])


def _case(factory, name, keep, *, flags=None, n_missing=False, capture=False):
    root = factory.mktemp(f"csm_{name}")
    CM.toy_region(root, pairs=((1, 2, 0.50002),), n_missing=n_missing)
    out = {"root": root}
    for script in (OLD, NEW):
        cap = root / f"cap_{script}.rds"
        row = CM.script_fit(root, keep, script=script, flags=flags, env=_env(root),
                            pre=CAPTURE_PRE if capture else "",
                            post=f'saveRDS(.csm_cap, "{cap}")' if capture else "")
        js, rds = root / row["fit"], root / row["rds"]
        keep_rds = root / f"{script}.fit.rds"
        keep_rds.write_bytes(rds.read_bytes())
        out[script] = {"json": js.read_bytes(), "rds": rds.read_bytes(), "doc": row["json_doc"], "rds_path": keep_rds}
        if capture:
            out[script]["xcorr"] = _r(COMPARE_R.replace("__CAP__", str(cap)).replace("__RDS__", str(keep_rds)), root)
        js.unlink()
        rds.unlink()
    return out


@pytest.fixture(scope="module")
def runs(tmp_path_factory):
    f = tmp_path_factory
    return {
        "conv_reg": _case(f, "conv_reg", "converged_regularized", capture=True),
        "conv_reg_no_n": _case(f, "conv_reg_no_n", "converged_regularized", n_missing=True, capture=True),
        "fit3_kept": _case(f, "fit3_kept", "all_non_converged", capture=True),
        "fit3_kept_no_n": _case(f, "fit3_kept_no_n", "all_non_converged", n_missing=True, capture=True),
        "fit3_err": _case(f, "fit3_err", "panel"),
        "primary_prod": _case(f, "primary_prod", "converged_primary"),
        "primary_repro": _case(f, "primary_repro", "converged_primary", flags=REPRO),
        "max_iter_prod": _case(f, "max_iter_prod", "converged_max_iter"),
        "max_iter_repro": _case(f, "max_iter_repro", "converged_max_iter", flags=REPRO),
        "identity": _case(f, "identity", "identity_fallback", flags=REPRO),
    }


def _sweep(doc, m):
    return [r for r in doc["min_abs_corr_sweep"] if r["min_abs_corr"] == m][0]


def _n_sets(rds_path, cwd):
    return _r(f'cat(length(readRDS("{rds_path}")$sets$cs))', cwd)


def _only_sweep_differs(c):
    old, new = dict(c[OLD]["doc"]), dict(c[NEW]["doc"])
    for k in SWEEP_KEYS:
        old.pop(k), new.pop(k)
    return old == new and c[OLD]["rds"] == c[NEW]["rds"]


def _regularized_case(c, status):
    new, old = c[NEW]["doc"], c[OLD]["doc"]
    assert new["convergence_status"] == status and old["convergence_status"] == status
    n_sets = _n_sets(c[NEW]["rds_path"], c["root"])
    assert n_sets == 0
    assert _sweep(new, 0.5)["n_CS"] == n_sets and new["L_saturated"] is False
    assert _sweep(old, 0.5)["n_CS"] == 1 and old["L_saturated"] is True
    assert _only_sweep_differs(c)


# ---- T-F1a / T-F1b: the retained fit3's sweep and L saturation agree with its own sets -------------------------------

def test_tf1a_converged_regularized_sweep_matches_fit_sets(runs):
    _regularized_case(runs["conv_reg"], "converged_regularized")


def test_tf1a_converged_regularized_without_n(runs):
    _regularized_case(runs["conv_reg_no_n"], "converged_regularized")


def test_tf1b_non_converged_keeping_fit3(runs):
    _regularized_case(runs["fit3_kept"], "non_converged")


def test_tf1b_non_converged_keeping_fit3_without_n(runs):
    _regularized_case(runs["fit3_kept_no_n"], "non_converged")


# ---- T-F1c / T-F1d / T-F1e: every other ladder outcome is byte-identical to the start-commit script ------------------

@pytest.mark.parametrize("case,status", [
    ("fit3_err", "non_converged"),
    ("primary_prod", "converged_primary"),
    ("primary_repro", "converged_primary"),
    ("max_iter_prod", "converged_max_iter"),
    ("max_iter_repro", "converged_max_iter"),
    ("identity", "converged_regularized;identity_fallback"),
])
def test_tf1cde_json_and_rds_byte_identical(runs, case, status):
    c = runs[case]
    assert c[NEW]["doc"]["convergence_status"] == status
    assert c[NEW]["json"] == c[OLD]["json"]
    assert c[NEW]["rds"] == c[OLD]["rds"]


# ---- T-F1h: the sweep's Xcorr is the Xcorr susieR used for fit3's sets (values and dim) -----------------------------

@pytest.mark.parametrize("case", ["conv_reg", "conv_reg_no_n", "fit3_kept", "fit3_kept_no_n"])
def test_tf1h_sweep_xcorr_identical_to_susie_fit3_xcorr(runs, case):
    x = runs[case][NEW]["xcorr"]
    assert x["n_internal"] >= 1 and x["n_sweep"] == 4, x
    assert all(x["same"]) and x["max_abs_diff"] == 0, x
    o = runs[case][OLD]["xcorr"]
    assert not any(o["same"]), o   # the start-commit sweep used the panel R: the capture is not vacuous


# ---- T-F1f: run_susie_with_ladder reports whether the kept fit is fit3 ----------------------------------------------

LADDER_R = r'''
env <- new.env(parent = globalenv())
for (e in parse("__SCRIPT__", keep.source = FALSE))
  if (is.call(e) && identical(e[[1]], as.name("<-")) && is.name(e[[2]]) &&
      as.character(e[[2]]) %in% c("%||%", "regularize_ld", "run_susie_with_ladder")) eval(e, env)
fake <- function(case) function(z, R, ..., max_iter) {
  reg <- any(diag(R) != 1)
  conv <- switch(case, conv_reg = reg, non_conv_fit3 = FALSE, fit3_err = { if (reg) stop("x"); FALSE },
                 primary = TRUE)
  structure(list(converged = conv, reg = reg), class = "susie")
}
out <- list()
for (case in c("conv_reg", "non_conv_fit3", "fit3_err", "primary")) {
  assignInNamespace("susie_rss", fake(case), "susieR")
  lo <- env$run_susie_with_ladder(z = rnorm(3), R = diag(3),
                                  policy = list(L = 1, coverage = 0.95, max_iter_primary = 100,
                                                max_iter_retry = 200, ld_regularization_eps = 1e-4), n = 100)
  out[[case]] <- list(status = lo$status, regularized = if (is.null(lo$regularized)) "NULL" else lo$regularized,
                      fit_reg = lo$fit$reg)
}
cat(jsonlite::toJSON(out, auto_unbox = TRUE))
'''


def test_tf1f_ladder_returns_regularized(tmp_path):
    script = CM.script_path(tmp_path, NEW)
    script = script if os.path.isabs(script) else str(REPO_ROOT / script)
    o = _r("suppressPackageStartupMessages(library(susieR)); " + LADDER_R.replace("__SCRIPT__", script), tmp_path)
    assert {k: (v["status"], v["regularized"]) for k, v in o.items()} == {
        "conv_reg": ("converged_regularized", True), "non_conv_fit3": ("non_converged", True),
        "fit3_err": ("non_converged", False), "primary": ("converged_primary", False)}
    assert o["non_conv_fit3"]["fit_reg"] is True and o["fit3_err"]["fit_reg"] is False


# ---- T-F1g: the simulation harness (parses the ladder from the frozen file) is byte-identical -------------------------

def _sim_root(tmp_path, script_bytes):
    root = tmp_path
    for rel in ("config", "src/snakemake"):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).symlink_to(REPO_ROOT / rel)
    (root / CM.FROZEN_REL).parent.mkdir(parents=True, exist_ok=True)
    (root / CM.FROZEN_REL).write_bytes(script_bytes)
    r_json(FIXTURE_PANELS_R.format(fit=root / "ld/EUR_1kg_isect_r4", ukb=root / "ld/EUR_ukb337k_isect_r4"))
    return root


def _sim(root, scenario, gen, out):
    ld = root / "ld"
    cmd = [CM.RSCRIPT, REPO_ROOT / HARNESS, "--fit-panel", ld / "EUR_1kg_isect_r4/SH2B3_12q24.rds",
           "--gen-panel", ld / (("EUR_1kg_isect_r4" if gen == "gen_1kg" else "EUR_ukb337k_isect_r4")
                                + "/SH2B3_12q24.rds"),
           "--gen", gen, "--scenario", scenario, "--region", "SH2B3_12q24", "--config", SIM_CFG, "--priors", PRIORS,
           "--policy", POLICY, "--credible-set", "0.95", "--out", out, "--reps-override", "2"]
    CM._ok(subprocess.run([str(c) for c in cmd], cwd=root, capture_output=True, text=True))
    return Path(out).read_bytes()


@pytest.mark.r4_heavy
def test_tf1g_simulation_output_byte_identical(tmp_path):
    old = subprocess.run(["git", "show", f"{PRE_15_9D_REF}:{CM.FROZEN_REL}"], cwd=REPO_ROOT, capture_output=True,
                         check=True).stdout
    cur = Path(CM.script_path(tmp_path, NEW))
    cur = cur if cur.is_absolute() else REPO_ROOT / cur
    roots = {"old": _sim_root(tmp_path / "old", old), "new": _sim_root(tmp_path / "new", cur.read_bytes())}
    assert old != cur.read_bytes()
    for sc, gen in (("H4", "gen_ukb"), ("H3_r2_0.6", "gen_1kg")):
        a = _sim(roots["old"], sc, gen, roots["old"] / f"{sc}.tsv")
        b = _sim(roots["new"], sc, gen, roots["new"] / f"{sc}.tsv")
        assert a == b and len(a.splitlines()) > 2
