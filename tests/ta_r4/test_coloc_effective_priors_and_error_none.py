"""W3f 15.9 R1 / R9 consumer (Task 4; DEC-2026-12-01-ta-r4-w3f-15-9-prelock-fixups).

run_coloc_pair_r4.R records the requested priors (p1, p2, p12, from --priors) and the priors coloc used
(p1_effective, p2_effective, p12_effective: coloc.abf's `$priors`, coloc.susie's `$priors` when it returns one, else
NA) with priors_adjusted (any effective != requested). A coloc.susie error is method none, none_reason
coloc_susie_error, error_message; a ladder_exhausted fit is an early exit (none_reason fit_early_exit:...).

TC_SCRIPT (env, optional): run a perturbed copy of the script instead of the repo one (negative controls only).
"""
from __future__ import annotations

import csv
import gzip
import json
import math
import os
import random
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from .conftest import REPO_ROOT
from .fixtures import qtl_group_fixture as QF
from .fixtures.build_toy_workflow import ANC, RSCRIPT, TRAIT_A, TRAIT_B, ok, pair_row, pair_session_root, run

from ta_r4 import commands, paths
from ta_r4 import run_qtl_group_r4 as G

ARM = "A3_1kg"
SAME = pair_row("FIXP_SAME")
PRI = yaml.safe_load(open(REPO_ROOT / commands.COLOC_PRIORS))
SCRIPT = Path(os.environ.get("TC_SCRIPT") or REPO_ROOT / commands.COLOC_SCRIPT)
PP = ("pp_h0", "pp_h1", "pp_h2", "pp_h3", "pp_h4")
EFF = ("p1_effective", "p2_effective", "p12_effective")
NEW_KEYS = {*EFF, "priors_adjusted", "error_message"}

_HEAD = r'''
suppressPackageStartupMessages({library(data.table); library(jsonlite); library(coloc)})
E <- new.env(); sys.source("__SCRIPT__", envir = E)
pri <- list(p1 = __P1__, p2 = __P2__, p12 = __P12__, overlap_min = __OM__, trim = TRUE)
eff <- function(x) x$out[c("p1_effective", "p2_effective", "p12_effective", "priors_adjusted")]
mk <- function(k, peak) { L <- matrix(0, 1, length(k), dimnames = list(NULL, k)); L[1, peak] <- 12
  structure(list(lbf_variable = L, sets = list(cs = list(L1 = match(peak, k)), cs_index = 1L)),
            class = c("susie", "list")) }
side <- function(fit, k) list(fit = fit, keys = k, rows = data.table(BETA = rep(0.1, length(k)), SE = 0.05))
ti <- list(type = "quant", sdY = 1, N = 10000)
out <- function(x) cat(toJSON(x, auto_unbox = TRUE, digits = I(17), na = "null", null = "null"), "\n")
'''

_BOUNDARY = r'''
hit <- vapply(1:20000, function(k) suppressWarnings(coloc:::adjust_prior(pri$p1, k)) != pri$p1, logical(1))
n <- which(hit)[1]
set.seed(20261202)
rows <- lapply(c(n, n - 1L), function(m) {
  k <- sprintf("1:%d", seq_len(m)); za <- rnorm(m); zb <- rnorm(m)
  sd <- function(z) list(fit = NULL, keys = k, rows = data.table(BETA = z * 0.05, SE = rep(0.05, m)))
  x <- suppressWarnings(E$coloc_pair_core(sd(za), sd(zb), ti, ti, pri, "A1_matched"))
  ds <- function(z) list(beta = z * 0.05, varbeta = rep(0.05^2, m), snp = k, type = "quant", N = 10000, sdY = 1)
  d <- suppressWarnings(coloc.abf(ds(za), ds(zb), p1 = pri$p1, p2 = pri$p2, p12 = pri$p12))
  list(m = m, method = x$method, eff = eff(x), direct = as.list(d$priors))
})
out(list(n = n, rows = rows))
'''

_SUSIE = r'''
s <- sprintf("s%d", 1:30); a <- sprintf("a%d", 1:30); b <- sprintf("b%d", 1:30)
run1 <- function(fa, fb) suppressWarnings(E$coloc_pair_core(side(fa, colnames(fa$lbf_variable)),
                                                             side(fb, colnames(fb$lbf_variable)), ti, ti, pri, "susie"))
dir1 <- function(fa, fb) suppressWarnings(coloc.susie(fa, fb, p1 = pri$p1, p2 = pri$p2, p12 = pri$p12,
                                                      overlap.min = pri$overlap_min, trim_by_posterior = pri$trim))
f <- function(x) list(method = x$method, none_reason = x$out$none_reason, eff = eff(x))
fitted <- run1(mk(s, "s10"), mk(s, "s10"))
trim <- run1(mk(c(a, s), "a5"), mk(c(s, b), "s5"))
E$coloc.susie <- function(...) data.table(nsnps = NA)
nocs <- run1(mk(s, "s10"), mk(s, "s10"))
out(list(fitted = f(fitted), fitted_direct = as.list(dir1(mk(s, "s10"), mk(s, "s10"))$priors),
         trim = f(trim), trim_direct_names = I(names(dir1(mk(c(a, s), "a5"), mk(c(s, b), "s5")))),
         nocs = f(nocs)))
'''

_ERROR = r'''
s <- sprintf("s%d", 1:30); a <- sprintf("a%d", 1:30); b <- sprintf("b%d", 1:30)
g <- function(x) list(method = x$method, none_reason = x$out$none_reason, error_message = x$out$error_message,
                      pp = x$pp, n_snps = x$r$n_snps, eff = eff(x), names = names(x))
disjoint <- suppressWarnings(E$coloc_pair_core(side(mk(a, "a5"), a), side(mk(b, "b5"), b), ti, ti, pri, "susie"))
E$coloc.susie <- function(...) stop("TC4_FORCED")
forced <- E$coloc_pair_core(side(mk(s, "s10"), s), side(mk(s, "s10"), s), ti, ti, pri, "susie")
out(list(disjoint = g(disjoint), forced = g(forced)))
'''

_MISMATCH = r'''
s <- sprintf("s%d", 1:30)
E$coloc.susie <- function(...) { r <- coloc::coloc.susie(...); r$priors[["p12"]] <- 1e-5; r }
x <- tryCatch(suppressWarnings(E$coloc_pair_core(side(mk(s, "s10"), s), side(mk(s, "s10"), s), ti, ti, pri, "susie")),
              error = function(e) conditionMessage(e))
out(list(result = if (is.character(x)) x else "NO_ERROR"))
'''


def _core(body):
    code = _HEAD + body
    for k, v in {"SCRIPT": SCRIPT, "P1": PRI["p1"], "P2": PRI["p2"], "P12": PRI["p12_primary"],
                 "OM": PRI["overlap_min"]}.items():
        code = code.replace(f"__{k}__", repr(v) if isinstance(v, float) else str(v))
    p = subprocess.run([RSCRIPT, "-e", code], cwd=REPO_ROOT, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-3000:]
    return json.loads(p.stdout.strip().splitlines()[-1])


def _cmd(root, mode, row=SAME, out=None):
    cmd = commands.coloc_command(ARM, row, "p12_primary", mode)
    cmd[1] = str(SCRIPT)
    if out is not None:
        cmd[cmd.index("--output") + 1] = out
    return cmd


def _doc(root, cmd):
    p = run(cmd, root)
    ok(p)
    return json.loads((root / cmd[cmd.index("--output") + 1]).read_text())


def _requested_ok(d):
    assert (d["p1"], d["p2"], d["p12"]) == (PRI["p1"], PRI["p2"], PRI["p12_primary"]), d


@pytest.fixture(scope="module")
def fits(tmp_path_factory):
    return pair_session_root(tmp_path_factory)


@pytest.fixture(scope="module")
def light(tmp_path_factory):
    return pair_session_root(tmp_path_factory, with_fits=False)


# ---- T-C1: the adjust_prior boundary ---------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def boundary():
    return _core(_BOUNDARY)


def test_tc1_boundary_is_where_adjust_prior_fires(boundary):
    assert boundary["n"] == math.ceil(1 / PRI["p1"]) == 10000


@pytest.mark.parametrize("which", [0, 1])
def test_tc1_core_records_coloc_abf_effective_priors(boundary, which):
    r = boundary["rows"][which]
    n = boundary["n"]
    assert r["m"] == n - which and r["method"] == "A1_abf_matched"
    e, d = r["eff"], r["direct"]
    assert [e[k] for k in EFF] == [d["p1"], d["p2"], d["p12"]]
    if which == 0:
        assert e["p1_effective"] == e["p2_effective"] == 1 / (n + 1) and e["p12_effective"] == PRI["p12_primary"]
        assert e["priors_adjusted"] is True
    else:
        assert [e[k] for k in EFF] == [PRI["p1"], PRI["p2"], PRI["p12_primary"]]
        assert e["priors_adjusted"] is False


def _boundary_root(light, tmp_path, m):
    """A copy of the light root whose FIXP_SAME sumstats hold m allele-matched rows (A1_allvars uses all of them)."""
    root = tmp_path / f"b{m}"
    shutil.copytree(light, root, symlinks=True)
    rc = root / paths.regions_csv()
    rows = list(csv.DictReader(open(rc)))
    for r in rows:
        if r["region_id"] == "FIXP_SAME":
            r["start"], r["end"] = "1", str(m + 10)
    rc.unlink()
    with open(rc, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    rng = random.Random(m)
    for t in (TRAIT_A, TRAIT_B):
        f = root / paths.sumstats_path(t, ANC, ARM)
        f.unlink()
        body = "".join(f"1\t{i}\t1:{i}\tA\tG\t{rng.gauss(0, 1) * 0.05!r}\t0.05\n" for i in range(1, m + 1))
        with gzip.open(f, "wt") as fh:
            fh.write("CHR\tPOS\tSNP_ID\tREF\tALT\tBETA\tSE\n" + body)
    return root


@pytest.mark.r4_heavy
@pytest.mark.parametrize("which", [0, 1])
def test_tc1_doc_records_effective_priors_at_the_boundary(light, tmp_path, boundary, which):
    n = boundary["n"]
    root = _boundary_root(light, tmp_path, n - which)
    d = _doc(root, _cmd(root, "A1_allvars"))
    assert d["method"] == "A1_abf_allvars" and d["n_snps"] == n - which
    _requested_ok(d)
    if which == 0:
        assert d["p1_effective"] == d["p2_effective"] == 1 / (n + 1) and d["p12_effective"] == PRI["p12_primary"]
        assert d["priors_adjusted"] is True
    else:
        assert [d[k] for k in EFF] == [PRI["p1"], PRI["p2"], PRI["p12_primary"]] and d["priors_adjusted"] is False


# ---- T-C2: coloc.susie rows ------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def susie():
    return _core(_SUSIE)


def test_tc2_coloc_susie_row_records_its_returned_priors(susie):
    x = susie["fitted"]
    assert x["method"] == "coloc_susie" and x["none_reason"] is None
    d = susie["fitted_direct"]
    assert [x["eff"][k] for k in EFF] == [d["p1"], d["p2"], d["p12"]] == [PRI["p1"], PRI["p2"], PRI["p12_primary"]]
    assert x["eff"]["priors_adjusted"] is False


@pytest.mark.parametrize("case, reason", [("trim", "coloc_susie_no_finite_h4"), ("nocs", "coloc_susie_empty")])
def test_tc2_rows_without_returned_priors_record_na(susie, case, reason):
    x = susie[case]
    assert x["method"] == "none" and x["none_reason"] == reason
    assert all(x["eff"][k] is None for k in (*EFF, "priors_adjusted")), x
    if case == "trim":
        assert susie["trim_direct_names"] == ["summary"]  # trim_by_posterior dropped every pair: no $priors


def test_tc2_returned_priors_must_equal_the_requested():
    r = _core(_MISMATCH)["result"]
    assert r.startswith("PRIORS_EFFECTIVE"), r


@pytest.mark.r4_heavy
def test_tc2_main_docs_carry_the_fields(fits, light):
    for root, mode, method in ((fits, "susie", "coloc_susie"), (fits, "A1_matched", "A1_abf_matched"),
                               (light, "A1_allvars", "A1_abf_allvars")):
        d = _doc(root, _cmd(root, mode))
        assert d["method"] == method and NEW_KEYS <= set(d), (mode, NEW_KEYS - set(d))
        _requested_ok(d)
        assert [d[k] for k in EFF] == [PRI["p1"], PRI["p2"], PRI["p12_primary"]], mode
        assert d["priors_adjusted"] is False and d["error_message"] is None, mode


# ---- T-C3: qtl_abf ---------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def qfx(tmp_path_factory):
    return QF.build(tmp_path_factory.mktemp("tc3") / "root")


_DIRECT_QABF = '''
suppressPackageStartupMessages({{library(coloc); library(jsonlite)}})
d <- fromJSON("{out}")
k <- readRDS("{dump}")
ss <- data.table::fread(cmd = "gunzip -c data/processed/sumstats_harmonized/tA.EUR.tsv.bgz")
q <- data.table::fread("{hq}")
g <- ss[match(k, ss$SNP_ID)]; h <- q[match(k, q$rsid)]
r <- coloc.abf(list(beta = g$BETA, varbeta = g$SE^2, snp = k, type = "quant", N = 50000, sdY = 1),
               list(beta = h$beta, varbeta = h$se^2, snp = k, type = "quant", N = 670, sdY = 1),
               p1 = {p1}, p2 = {p2}, p12 = {p12})
cat(toJSON(as.list(r$priors), auto_unbox = TRUE, digits = I(17)), "\\n")
'''


@pytest.mark.r4_heavy
def test_tc3_qtl_abf_doc_records_coloc_abf_priors(qfx):
    row = {"qtl_row_id": f"{QF.REGION}__EUR__tA__eqtl__{QF.TISSUE}__{QF.FEATURES[1]}", "region_safe": QF.REGION,
           "trait": "tA", "source": "eqtl", "tissue": QF.TISSUE, "qtd": QF.QTD, "gene_id": QF.FEATURES[1],
           "molecular_trait_id": QF.FEATURES[1]}
    argv = G.abf_command("QTL_A3", row, QF.REGION, "out/tc3.json", 1.0, "qtl_n_cs==0")
    argv[1] = str(SCRIPT)
    dump = qfx / "tc3_keys.rds"
    trace = ('suppressPackageStartupMessages(library(coloc)); '
             f'trace("check_dataset", tracer = quote(saveRDS(d$snp, "{dump}")), where = asNamespace("coloc"), '
             f'print = FALSE); source("{argv[1]}"); main()')
    p = subprocess.run([QF.RSCRIPT, "-e", trace, *argv[2:]], cwd=qfx, capture_output=True, text=True,
                       env=QF.r_env())
    assert p.returncode == 0, p.stderr[-2000:]
    d = json.loads((qfx / "out/tc3.json").read_text())
    assert d["method"] == "fallback_abf" and NEW_KEYS - {"error_message"} <= set(d)
    _requested_ok(d)
    hq = QF.harmonized_path("eqtl", QF.QTD, QF.FEATURES[1], QF.REGION)
    r = subprocess.run([QF.RSCRIPT, "-e", _DIRECT_QABF.format(out=qfx / "out/tc3.json", dump=dump, hq=hq,
                                                              p1=PRI["p1"], p2=PRI["p2"], p12=PRI["p12_primary"])],
                       cwd=qfx, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    direct = json.loads(r.stdout.strip().splitlines()[-1])
    assert [d[k] for k in EFF] == [direct["p1"], direct["p2"], direct["p12"]]
    assert d["priors_adjusted"] is ([direct["p1"], direct["p2"], direct["p12"]] !=
                                    [PRI["p1"], PRI["p2"], PRI["p12_primary"]])


# ---- T-C4: a coloc.susie error is a recorded none row ----------------------------------------------------------------
@pytest.fixture(scope="module")
def errors():
    return _core(_ERROR)


@pytest.mark.parametrize("case, text", [("forced", "TC4_FORCED"), ("disjoint", "is.data.table")])
def test_tc4_core_coloc_susie_error_is_method_none(errors, case, text):
    x = errors[case]
    assert x["method"] == "none" and x["none_reason"] == "coloc_susie_error", x
    assert text in x["error_message"] and all(v is None for v in x["pp"])
    assert all(x["eff"][k] is None for k in (*EFF, "priors_adjusted"))
    assert x["names"] == ["method", "pp", "r", "out"]


_MAIN = 'source("%s"); coloc.susie <- function(...) stop("TC4_MAIN_FORCED"); main()'


@pytest.mark.r4_heavy
def test_tc4_main_exits_0_with_a_recorded_none_row(fits):
    cmd = _cmd(fits, "susie", out="data/r4/tmp/tc4_error.json")
    p = run([RSCRIPT, "-e", _MAIN % SCRIPT, *cmd[2:]], fits)
    ok(p)
    d = json.loads((fits / "data/r4/tmp/tc4_error.json").read_text())
    assert d["method"] == "none" and d["none_reason"] == "coloc_susie_error"
    assert "TC4_MAIN_FORCED" in d["error_message"]
    assert all(d[k] is None for k in PP) and d["pp_h4_max"] is None
    assert all(d[k] is None for k in (*EFF, "priors_adjusted"))


# ---- T-C5: a ladder_exhausted fit is an early exit -------------------------------------------------------------------
def _early_root(src, tmp_path, statuses):
    root = tmp_path / "ee"
    shutil.copytree(src, root, symlinks=True)
    for trait, st in zip((SAME["trait_a"], SAME["trait_b"]), statuses):
        if st:
            rds = root / paths.fit_rds(ARM, trait, ANC, "FIXP_SAME")
            rds.parent.mkdir(parents=True, exist_ok=True)
            if rds.is_symlink() or rds.exists():
                rds.unlink()
            ok(run([RSCRIPT, "-e", f'saveRDS(list(status = "{st}", region = "FIXP_SAME"), "{rds}")'], root))
    return root


@pytest.mark.parametrize("mode", ["susie", "A1_matched"])
@pytest.mark.parametrize("statuses, reason", [
    (("ladder_exhausted", "too_many_variants"), "fit_early_exit:ladder_exhausted|too_many_variants"),
    (("no_variants", "ladder_exhausted"), "fit_early_exit:no_variants|ladder_exhausted"),
])
def test_tc5_ladder_exhausted_is_an_early_exit(light, tmp_path, mode, statuses, reason):
    root = _early_root(light, tmp_path, statuses)
    d = _doc(root, _cmd(root, mode))
    assert d["method"] == "none" and d["none_reason"] == reason, d
    assert all(d[k] is None for k in PP) and NEW_KEYS <= set(d)
    assert all(d[k] is None for k in (*EFF, "priors_adjusted", "error_message"))


@pytest.mark.r4_heavy
def test_tc5_ladder_exhausted_beside_a_fitted_side(fits, tmp_path):
    root = _early_root(fits, tmp_path, ("ladder_exhausted", None))
    d = _doc(root, _cmd(root, "susie"))
    assert d["method"] == "none" and d["none_reason"] == "fit_early_exit:ladder_exhausted|NA", d
    assert d["early_exit_a"] == "ladder_exhausted" and d["n_cs_b"] is not None
