"""W3f 15.9b F5 producer (Carter Q-159REV Q4; Q-159REVINT Q3; DEC-2026-12-03-ta-r4-w3f-15-9b-review-followon).

run_coloc_pair_r4.R writes a trait pair with no shared variant (A1_matched, the zero-CS fallback, A1_allvars) as
method none, none_reason no_shared_variants, and a coloc.abf error as method none, none_reason coloc_abf_error with
error_message; both exit 0. In --mode qtl_abf only a coloc.abf error becomes a none output, and only under
--abf-error-none true; without it the error still stops, and a failed bridge always stops.

ABF_SCRIPT (env, optional): run a perturbed copy of run_coloc_pair_r4.R (negative controls only).
"""
from __future__ import annotations

import csv
import gzip
import json
import os
import random
import secrets
import shutil
import subprocess
from pathlib import Path

import pytest

from .conftest import REPO_ROOT
from .fixtures import qtl_group_fixture as QF
from .fixtures.build_toy_workflow import ANC, RSCRIPT, TRAIT_A, TRAIT_B, ok, pair_row, pair_session_root, run

from ta_r4 import commands, paths
from ta_r4 import run_qtl_group_r4 as G

ARM = "A3_1kg"
SAME, NULL = pair_row("FIXP_SAME"), pair_row("FIXP_NULL")
SCRIPT = Path(os.environ.get("ABF_SCRIPT") or REPO_ROOT / commands.COLOC_SCRIPT)
START_REF = "22983f3715330ded6ec90a6d9843acfafa9050d8"  # data/r4/tmp/w3f/q159/fo/start_15_9b.txt; never re-pin
FLAG = "--abf-error-none"
MSG = f"abf-{secrets.token_hex(6)}"
PP = ("pp_h0", "pp_h1", "pp_h2", "pp_h3", "pp_h4")
EFF = ("p1_effective", "p2_effective", "p12_effective", "priors_adjusted")

_CORE = r'''
suppressPackageStartupMessages({library(data.table); library(jsonlite); library(coloc)})
E <- new.env(); sys.source("__SCRIPT__", envir = E)
pri <- list(p1 = 1e-4, p2 = 1e-4, p12 = 5e-6, overlap_min = 0.5, trim = TRUE)
ti <- list(type = "quant", sdY = 1, N = 10000)
mk <- function(k, n_cs) list(fit = list(sets = list(cs = if (n_cs) list(L1 = 1L) else list()),
                                        lbf_variable = matrix(0, 1, length(k), dimnames = list(NULL, k))),
                             keys = k, rows = data.table(BETA = seq_along(k) * 0.01, SE = rep(0.05, length(k))))
g <- function(x) list(method = x$method, none_reason = x$out$none_reason, error_message = x$out$error_message,
                      fallback_reason = x$out$fallback_reason, pp = x$pp, pp_h4_max = x$out$pp_h4_max,
                      n_snps = x$r$n_snps, keys = x$r$keys, eff = x$out[c("p1_effective", "p2_effective",
                      "p12_effective", "priors_adjusted")], names = names(x))
a <- sprintf("1:%d", 1:20); b <- sprintf("2:%d", 1:20); s <- sprintf("3:%d", 1:20)
nokey_a1 <- E$coloc_pair_core(mk(a, 1), mk(b, 1), ti, ti, pri, "A1_matched")
nokey_fb <- E$coloc_pair_core(mk(a, 1), mk(b, 0), ti, ti, pri, "susie")
ok_a1 <- suppressWarnings(E$coloc_pair_core(mk(s, 1), mk(s, 1), ti, ti, pri, "A1_matched"))
E$coloc.abf <- function(...) stop("__MSG__")
err_a1 <- E$coloc_pair_core(mk(s, 1), mk(s, 1), ti, ti, pri, "A1_matched")
err_fb <- E$coloc_pair_core(mk(s, 1), mk(s, 0), ti, ti, pri, "susie")
cat(toJSON(list(nokey_a1 = g(nokey_a1), nokey_fb = g(nokey_fb), ok_a1 = g(ok_a1), err_a1 = g(err_a1),
                err_fb = g(err_fb)), auto_unbox = TRUE, digits = I(17), na = "null", null = "null"), "\n")
'''

# fit_b keeps only names fit_a does not: the two fits share no variant
_DISJOINT = r'''
fa <- readRDS("__A__"); fb <- readRDS("__B__")
real <- function(f) { n <- colnames(f$lbf_variable); n[n != "null"] }
ka <- real(fa)[c(TRUE, FALSE)]
kb <- setdiff(real(fb), ka)
cut <- function(f, keep) {
  keep <- c(keep, "null")
  for (s in c("alpha", "lbf_variable", "mu", "mu2")) {
    if (!is.null(f[[s]]) && !is.null(colnames(f[[s]]))) f[[s]] <- f[[s]][, colnames(f[[s]]) %in% keep, drop = FALSE]
  }
  if (!is.null(names(f$pip))) f$pip <- f$pip[names(f$pip) %in% keep]
  f
}
saveRDS(cut(fa, ka), "__A__"); saveRDS(cut(fb, kb), "__B__")
cat(length(ka), length(kb), length(intersect(ka, kb)), "\n")
'''


def _core():
    code = _CORE.replace("__SCRIPT__", str(SCRIPT)).replace("__MSG__", MSG)
    p = subprocess.run([RSCRIPT, "-e", code], cwd=REPO_ROOT, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-3000:]
    return json.loads(p.stdout.strip().splitlines()[-1])


@pytest.fixture(scope="module")
def core():
    return _core()


def _none_ok(x, reason):
    assert x["method"] == "none" and x["none_reason"] == reason, x
    assert all(v is None for v in x["pp"]) and x["pp_h4_max"] is None and x["keys"] is None
    assert all(x["eff"][k] is None for k in EFF), x
    assert x["names"] == ["method", "pp", "r", "out"]


# ---- core (quick) ----------------------------------------------------------------------------------------------------
def test_tf5a_core_a1_matched_no_shared_key_is_none(core):
    x = core["nokey_a1"]
    _none_ok(x, "no_shared_variants")
    assert x["n_snps"] == 0 and x["error_message"] is None and x["fallback_reason"] is None


def test_tf5b_core_zero_cs_fallback_no_shared_key_is_none(core):
    x = core["nokey_fb"]
    _none_ok(x, "no_shared_variants")
    assert x["n_snps"] == 0 and x["fallback_reason"] == "n_cs_b==0"


@pytest.mark.parametrize("case, fallback", [("err_a1", None), ("err_fb", "n_cs_b==0")])
def test_tf5d_core_coloc_abf_error_is_none(core, case, fallback):
    x = core[case]
    _none_ok(x, "coloc_abf_error")
    assert MSG in x["error_message"] and x["n_snps"] == 20 and x["fallback_reason"] == fallback


def test_tf5d_core_success_is_unchanged(core):
    x = core["ok_a1"]
    assert x["method"] == "A1_abf_matched" and x["none_reason"] is None and x["error_message"] is None
    assert len(x["keys"]) == x["n_snps"] == 20 and all(v is not None for v in x["pp"])


# ---- main (fits: heavy; light: quick) --------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def fits(tmp_path_factory):
    return pair_session_root(tmp_path_factory)


@pytest.fixture(scope="module")
def light(tmp_path_factory):
    return pair_session_root(tmp_path_factory, with_fits=False)


def _cmd(mode, row=SAME, out=None):
    cmd = commands.coloc_command(ARM, row, "p12_primary", mode)
    cmd[1] = str(SCRIPT)
    if out is not None:
        cmd[cmd.index("--output") + 1] = out
    return cmd


def _out(root, cmd):
    return Path(root) / cmd[cmd.index("--output") + 1]


def _doc(root, cmd, abf_stops=False):
    out = _out(root, cmd)
    if out.exists():
        out.unlink()
    argv = ([RSCRIPT, "-e", f'source("{SCRIPT}"); coloc.abf <- function(...) stop("{MSG}"); main()', *cmd[2:]]
            if abf_stops else [RSCRIPT, *cmd[1:]])
    p = run(argv, root)
    ok(p)
    return json.loads(out.read_text())


def _disjoint_root(fits, tmp_path, row):
    root = tmp_path / f"dis_{row['region_id']}"
    shutil.copytree(fits, root, symlinks=True)
    rds = [root / paths.fit_rds(ARM, t, ANC, row["region_id"]) for t in (row["trait_a"], row["trait_b"])]
    for f in rds:
        if f.is_symlink():
            real = f.resolve()
            f.unlink()
            shutil.copy2(real, f)
    p = ok(run([RSCRIPT, "-e", _DISJOINT.replace("__A__", str(rds[0])).replace("__B__", str(rds[1]))], root))
    na, nb, shared = (int(v) for v in p.stdout.split())
    assert na > 0 and nb > 0 and shared == 0
    return root


def _doc_none(d, reason):
    assert d["method"] == "none" and d["none_reason"] == reason, d
    assert all(d[k] is None for k in PP) and d["pp_h4_max"] is None and d["variant_set_sha256"] is None
    assert all(d[k] is None for k in EFF) and d["summary"] == []


@pytest.mark.r4_heavy
def test_tf5a_main_a1_matched_disjoint_fits_is_none(fits, tmp_path):
    root = _disjoint_root(fits, tmp_path, SAME)
    d = _doc(root, _cmd("A1_matched"))
    _doc_none(d, "no_shared_variants")
    assert d["n_snps"] == 0 and d["error_message"] is None and d["mode"] == "A1_matched"


@pytest.mark.r4_heavy
def test_tf5b_main_zero_cs_fallback_disjoint_fits_is_none(fits, tmp_path):
    root = _disjoint_root(fits, tmp_path, NULL)
    d = _doc(root, _cmd("susie", NULL))
    _doc_none(d, "no_shared_variants")
    assert d["n_snps"] == 0 and d["fallback_reason"] == "n_cs_b==0" and d["n_cs_b"] == 0


def _allvars_root(light, tmp_path, m=30):
    """FIXP_SAME sumstats: m positions, trait A alleles A/G and trait B C/T at each: no matched variant."""
    root = tmp_path / "allvars"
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
    for t, (ref, alt) in ((TRAIT_A, ("A", "G")), (TRAIT_B, ("C", "T"))):
        f = root / paths.sumstats_path(t, ANC, ARM)
        f.unlink()
        body = "".join(f"1\t{i}\t1:{i}\t{ref}\t{alt}\t{rng.gauss(0, 1) * 0.05!r}\t0.05\n" for i in range(1, m + 1))
        with gzip.open(f, "wt") as fh:
            fh.write("CHR\tPOS\tSNP_ID\tREF\tALT\tBETA\tSE\n" + body)
    return root


def test_tf5c_a1_allvars_no_matched_variant_is_none_with_counts(light, tmp_path):
    root = _allvars_root(light, tmp_path)
    d = _doc(root, _cmd("A1_allvars"))
    _doc_none(d, "no_shared_variants")
    assert d["n_snps"] == 0 and d["error_message"] is None
    assert (d["n_matched_allele"], d["n_matched_pos_only"], d["n_allele_mismatch"], d["n_dropped_duplicate"],
            d["n_dropped_unusable"]) == (0, 0, 30, 0, 0)


def test_tf5d_a1_allvars_coloc_abf_error_is_none(light):
    d = _doc(light, _cmd("A1_allvars", out="data/r4/tmp/tf5d_allvars.json"), abf_stops=True)
    _doc_none(d, "coloc_abf_error")
    assert MSG in d["error_message"] and d["n_snps"] > 0 and d["n_matched_allele"] > 0


@pytest.mark.r4_heavy
@pytest.mark.parametrize("mode, row, fallback", [("A1_matched", SAME, None), ("susie", NULL, "n_cs_b==0")])
def test_tf5d_main_coloc_abf_error_is_none(fits, mode, row, fallback):
    d = _doc(fits, _cmd(mode, row, out=f"data/r4/tmp/tf5d_{mode}.json"), abf_stops=True)
    _doc_none(d, "coloc_abf_error")
    assert MSG in d["error_message"] and d["n_snps"] > 0 and d["fallback_reason"] == fallback


# ---- qtl_abf ---------------------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def qfx(tmp_path_factory):
    return QF.build(tmp_path_factory.mktemp("tf5e") / "root")


ROW = {"qtl_row_id": f"{QF.REGION}__EUR__tA__eqtl__{QF.TISSUE}__{QF.FEATURES[1]}", "region_safe": QF.REGION,
       "trait": "tA", "source": "eqtl", "tissue": QF.TISSUE, "qtd": QF.QTD, "gene_id": QF.FEATURES[1],
       "molecular_trait_id": QF.FEATURES[1]}


def _qargv(out, flag):
    """The QTL_A3 fallback argv with --abf-error-none set to `flag` (None: absent)."""
    argv = G.abf_command("QTL_A3", ROW, QF.REGION, out, 1.0, "qtl_n_cs==0")
    while FLAG in argv:
        i = argv.index(FLAG)
        del argv[i:i + 2]
    argv[1] = str(SCRIPT)
    return argv + ([FLAG, flag] if flag is not None else [])


def _qrun(root, argv, abf_stops=False):
    out = Path(root) / argv[argv.index("--output") + 1]
    if out.exists():
        out.unlink()
    cmd = ([QF.RSCRIPT, "-e", f'source("{SCRIPT}"); coloc.abf <- function(...) stop("{MSG}"); main()', *argv[2:]]
           if abf_stops else [QF.RSCRIPT, *argv[1:]])
    p = subprocess.run(cmd, cwd=root, capture_output=True, text=True, env=QF.r_env())
    return p, (out.read_bytes() if out.exists() else None)


def test_tf5e_flag_rejects_values_other_than_true_false(qfx):
    for bad in ("yes", "TRUE", "1"):
        p, raw = _qrun(qfx, _qargv("out/bad.json", bad))
        assert p.returncode != 0 and raw is None
        assert f"{FLAG} must be exactly 'true' or 'false', got '{bad}'" in p.stderr, (bad, p.stderr[-1000:])


@pytest.mark.r4_heavy
def test_tf5e_coloc_abf_error_is_none_only_under_the_flag(qfx):
    p, ok_raw = _qrun(qfx, _qargv("out/ok_true.json", "true"))
    assert p.returncode == 0, p.stderr[-2000:]
    p, off_raw = _qrun(qfx, _qargv("out/ok_true.json", None))
    assert p.returncode == 0, p.stderr[-2000:]
    assert ok_raw == off_raw  # the flag leaves a successful fallback output byte-identical
    good = json.loads(ok_raw)
    assert good["method"] == "fallback_abf" and "none_reason" not in good and "error_message" not in good
    p, raw = _qrun(qfx, _qargv("out/err_true.json", "true"), abf_stops=True)
    assert p.returncode == 0, p.stderr[-2000:]
    d = json.loads(raw)
    assert (d["method"], d["mode"], d["none_reason"]) == ("none", "qtl_abf", "coloc_abf_error")
    assert MSG in d["error_message"] and d["n_snps"] == good["n_snps"] > 0
    assert d["variant_set_sha256"] == good["variant_set_sha256"] and d["fallback_reason"] == "qtl_n_cs==0"
    assert all(d[k] is None for k in (*PP, *EFF)) and d["summary"] == []
    assert (d["p1"], d["p2"], d["p12"]) == (good["p1"], good["p2"], good["p12"])
    for flag in (None, "false"):
        p, raw = _qrun(qfx, _qargv("out/err_off.json", flag), abf_stops=True)
        assert p.returncode != 0 and raw is None and MSG in p.stderr, flag


@pytest.mark.r4_heavy
def test_tf5e_failed_bridge_stops_with_or_without_the_flag(qfx):
    h = qfx / QF.harmonized_path("eqtl", QF.QTD, QF.FEATURES[1], QF.REGION)
    keep = h.read_bytes()
    lines = gzip.decompress(keep).decode().splitlines()
    h.write_bytes(gzip.compress(("\n".join(lines[:41]) + "\n").encode()))
    try:
        for flag in ("true", "false", None):
            p, raw = _qrun(qfx, _qargv("out/bridge.json", flag))
            assert p.returncode != 0 and raw is None and "BRIDGE: too_few_snps" in p.stderr, flag
    finally:
        h.write_bytes(keep)


# ---- simulation: output bytes unchanged when coloc.abf does not error ------------------------------------------------
@pytest.mark.r4_heavy
def test_tf5f_simulation_output_bytes_unchanged(tmp_path):
    from .test_simulation_harness import FIXTURE_PANELS_R, HARNESS, POLICY, PRIORS, SIM_CFG, r_json

    ld = tmp_path / "ld"
    r_json(FIXTURE_PANELS_R.format(fit=ld / "EUR_1kg_isect_r4", ukb=ld / "EUR_ukb337k_isect_r4"))
    old = tmp_path / "old"
    ta = old / "src/snakemake/scripts/ta_r4"
    ta.mkdir(parents=True)
    for f in (REPO_ROOT / "src/snakemake/scripts/ta_r4").iterdir():
        if f.name != "run_coloc_pair_r4.R":
            (ta / f.name).symlink_to(f)
    (ta / "run_coloc_pair_r4.R").write_text(subprocess.run(
        ["git", "show", f"{START_REF}:{commands.COLOC_SCRIPT}"], cwd=REPO_ROOT, capture_output=True, text=True,
        check=True).stdout)
    (old / "src/legacy").symlink_to(REPO_ROOT / "src/legacy")
    (old / "config").symlink_to(REPO_ROOT / "config")
    outs = []
    for cwd, tag in ((REPO_ROOT, "new"), (old, "old")):
        o = tmp_path / f"{tag}.tsv"
        p = subprocess.run([RSCRIPT, str(REPO_ROOT / HARNESS), "--fit-panel", str(ld / "EUR_1kg_isect_r4/SH2B3_12q24.rds"),
                            "--gen-panel", str(ld / "EUR_ukb337k_isect_r4/SH2B3_12q24.rds"), "--gen", "gen_ukb",
                            "--scenario", "H4", "--region", "SH2B3_12q24", "--config", SIM_CFG, "--priors", PRIORS,
                            "--policy", POLICY, "--credible-set", "0.95", "--out", str(o), "--reps-override", "2"],
                           cwd=cwd, capture_output=True, text=True)
        assert p.returncode == 0, p.stderr[-3000:]
        outs.append(o.read_bytes())
    assert outs[0] == outs[1] and outs[0].count(b"\n") > 6
