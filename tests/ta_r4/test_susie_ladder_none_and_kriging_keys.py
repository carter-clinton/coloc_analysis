"""W3f 15.9 R9 / kriging (DEC-2026-12-01-run-susie-rss-ladder-none-and-kriging-keys-unfreeze).

Under --ladder-exhausted-none true run_susie_rss.R records an exhausted retry ladder as the early exit
`ladder_exhausted` (no identity-LD fit); under --kriging-outlier-keys true d3_ld_quality carries outlier_keys and
n_tested. Both default false (Track B / repro unchanged); commands.fit_command passes both true for every non-legacy
arm. Fixture: the W0c region (test_frozen_script_armed_e2e.build_fixture), A3_1kg.

TB_SCRIPT (env, optional): run a perturbed copy of the script instead of the repo one (negative controls only).
"""
from __future__ import annotations

import gzip
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from .conftest import REPO_ROOT, merged_config
from .test_frozen_script_armed_e2e import (ANC, FROZEN_REL, HTS_BIN, REGION, RSCRIPT, TRAIT, _ok, _receipt_line,
                                           _run, build_fixture)

from ta_r4 import commands, paths
from ta_r4.arms import ARMS, CURRENT_SCRIPT

ARM = "A3_1kg"
LADDER = "--ladder-exhausted-none"
KRIG = "--kriging-outlier-keys"
NON_LEGACY = {"A3_1kg", "A2_identity", "A3_ukb", "A3_ukb_isect", "A3_1kg_isect", "AFR661_A3", "AFR661_A2",
              "AFR504_A3"}
ONE_OUTLIER = (43,)       # 1-based fixture variants whose BETA sign is flipped (measured: exactly these flag)
MANY_OUTLIERS = (9, 12)   # position order != string order, so the sort is exercised

_NON_IDENTITY_STOPS = (
    '.tb_susie <- susieR::susie_rss; assignInNamespace("susie_rss", function(z, R, ...) { '
    'if (!isTRUE(all(R == diag(nrow(R))))) stop("TB1_FORCED"); .tb_susie(z = z, R = R, ...) }, "susieR"); ')
_KRIGING_STOPS = 'assignInNamespace("kriging_rss", function(...) stop("TB3B_FORCED"), "susieR"); '


def _argv(flags=True, extra=()):
    cfg = merged_config("config/ta_r4/overlay_base.yaml", f"config/ta_r4/overlay_{ARM}.yaml")
    cmd = commands.fit_command(ARM, TRAIT, ANC, REGION, cfg, region_id=REGION)
    for f in (LADDER, KRIG):
        while f in cmd:
            i = cmd.index(f)
            del cmd[i:i + 2]
    if flags:
        cmd += [LADDER, "true", KRIG, "true"]
    return cmd + list(extra)


def _wrapped(cmd, pre):
    i = cmd.index("Rscript")
    code = "suppressPackageStartupMessages(library(susieR)); " + pre + f'source("{cmd[i + 1]}")'
    return cmd[:i] + [RSCRIPT, "-e", code] + cmd[i + 2:]


def _plant(root, variants):
    """Flip the BETA sign of fixture variants (1-based) in the bgzipped sumstats; re-index."""
    ss = root / paths.sumstats_path(TRAIT, ANC, ARM)
    lines = gzip.open(ss, "rt").read().splitlines()
    hdr = lines[0].split("\t")
    b = hdr.index("BETA")
    for v in variants:
        f = lines[v].split("\t")
        f[b] = f[b][1:] if f[b].startswith("-") else "-" + f[b]
        lines[v] = "\t".join(f)
    plain = ss.with_suffix("")
    plain.write_text("\n".join(lines) + "\n")
    with open(ss, "wb") as fh:
        _ok(subprocess.run([f"{HTS_BIN}/bgzip", "-f", "-c", str(plain)], stdout=fh, stderr=subprocess.PIPE))
    plain.unlink()
    _ok(_run([f"{HTS_BIN}/tabix", "-f", "-s", "1", "-b", "2", "-e", "2", "-S", "1", ss], root))


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    root = tmp_path_factory.mktemp("ladder_kriging")
    build_fixture(root)
    _ok(_run(commands.receipt_command(ARM, TRAIT, ANC, REGION), root))
    script = Path(os.environ.get("TB_SCRIPT") or REPO_ROOT / FROZEN_REL)
    link = root / FROZEN_REL
    link.unlink()
    link.symlink_to(script)
    return root


def _case(base, tmp_path, plant=()):
    r = tmp_path / "r"
    shutil.copytree(base, r, symlinks=True)
    if plant:
        _plant(r, plant)
    return r


def _fit(root, cmd):
    out = root / paths.fit_json(ARM, TRAIT, ANC, REGION)
    p = _run(cmd, root)
    return p, (json.loads(out.read_text()) if p.returncode == 0 and out.exists() else None)


def _rds_status(root):
    rds = root / paths.fit_rds(ARM, TRAIT, ANC, REGION)
    p = _ok(_run([RSCRIPT, "-e", f'f <- readRDS("{rds}"); cat(jsonlite::toJSON(list(status = f$status, '
                                 f'has_pip = !is.null(f$pip), cls = class(f)), auto_unbox = TRUE))'], root))
    return json.loads(p.stdout.strip().splitlines()[-1])


_INDEPENDENT = r'''
suppressMessages({library(data.table); library(susieR)})
a <- commandArgs(trailingOnly = TRUE); p <- readRDS(a[1]); ss <- fread(cmd = paste("zcat", a[2]))
v <- data.table(CHR = as.character(p$variants$CHR), POS = p$variants$POS, PREF = p$variants$REF,
                PALT = p$variants$ALT, i = seq_len(nrow(p$variants)))
m <- merge(ss[, .(CHR = as.character(CHR), POS, REF, ALT, BETA, SE, N)], v, by = c("CHR", "POS"))
m <- m[!(paste0(REF, ALT) %in% c("AT", "TA", "CG", "GC"))]
m[, o := fifelse(REF == PREF & ALT == PALT, 1, fifelse(REF == PALT & ALT == PREF, -1, NA_real_))]
m <- m[!is.na(o)]
k <- kriging_rss(m$BETA / m$SE * m$o, p$R[m$i, m$i], n = mean(m$N))$conditional_dist
w <- which(k$logLR > 2 & abs(k$z) > 2)
cat(jsonlite::toJSON(list(keys = I(paste(m$CHR, m$POS, m$REF, m$ALT, sep = ":")[w]), n = nrow(m)), auto_unbox = TRUE), "\n")
'''


def _independent(root):
    p = _ok(_run([RSCRIPT, "-e", _INDEPENDENT, root / paths.panel_path(ARM, REGION, ANC),
                  root / paths.sumstats_path(TRAIT, ANC, ARM)], root))
    return json.loads(p.stdout.strip().splitlines()[-1])


# --- T-B1 ladder exhaustion -------------------------------------------------------------------------

@pytest.mark.r4_heavy
def test_tb1_ladder_exhausted_is_an_early_exit(base, tmp_path):
    root = _case(base, tmp_path)
    p, d = _fit(root, _wrapped(_argv(), _NON_IDENTITY_STOPS))
    _ok(p)
    assert d["status"] == "ladder_exhausted", d.get("status")
    assert d["ladder_status"] == "non_converged"
    for k in ("ld_matrix", "ld_status", "convergence_status"):
        assert "identity" not in str(d.get(k) or ""), (k, d.get(k))
    assert d["ld_matrix"] == d["ld_file_declared"] == paths.panel_path(ARM, REGION, ANC)
    assert "pip" not in d and "credible_sets" not in d
    r = _rds_status(root)
    assert r["status"] == "ladder_exhausted" and r["has_pip"] is False and "susie" not in r["cls"]
    v = _run(commands.validate_command(ARM, TRAIT, ANC, REGION), root)
    _ok(v)
    assert "early_exit=1" in v.stdout and "violations=0" in v.stdout, v.stdout
    log = tmp_path / "receipt.log"
    line = (_receipt_line(REPO_ROOT / "src/snakemake/rules/ta_r4_finemap.smk").replace("{PYTHON_BIN}", sys.executable)
            .replace("{output.json}", str(root / paths.fit_json(ARM, TRAIT, ANC, REGION)))
            .replace("{wildcards.region}", REGION).replace("{wildcards.ancestry}", ANC)
            .replace("{log.ld_z_consistency}", str(log)))
    subprocess.run(["bash", "-c", line], check=True)
    txt = log.read_text()
    assert "status ladder_exhausted" in txt and "ld_receipt_verdict ld_fields_present" in txt, txt


@pytest.mark.r4_heavy
def test_tb1_flag_absent_keeps_identity_fallback(base, tmp_path):
    root = _case(base, tmp_path)
    p, d = _fit(root, _wrapped(_argv(flags=False), _NON_IDENTITY_STOPS))
    _ok(p)
    assert "identity_fallback" in d["convergence_status"]
    assert d["ld_matrix"] == "identity_fallback" and "ladder_status" not in d
    assert _rds_status(root)["has_pip"] is True


# --- T-B2 validator ---------------------------------------------------------------------------------

def _fx(**over):
    from .test_no_silent_identity import _fit as nf
    d = nf(**over)
    d["status"] = "ladder_exhausted"
    d["ladder_status"] = "non_converged"
    d.pop("convergence_status")
    return d


def _rc_row():
    from .test_no_silent_identity import _receipt, _row
    return _receipt(), _row()


def test_tb2_ladder_exhausted_good_ld_passes():
    from ta_r4.validate_r4_fits import LADDER_EXHAUSTED, validate_fit
    assert LADDER_EXHAUSTED == ("ladder_exhausted",)
    rc, row = _rc_row()
    assert validate_fit(_fx(), rc, row, "real_ld") == []


@pytest.mark.parametrize("over, name", [
    ({"ld_status": "ld_dir_missing"}, "LD_DIR_MISSING"),
    ({"ld_status": "ld_loaded;overlap_ok;59;0.983;fallback_identity"}, "IDENTITY_FALLBACK"),
    ({"ld_matrix": "identity_fallback"}, "IDENTITY_FALLBACK"),
    ({"ld_matrix": "identity"}, "LD_MATRIX_IDENTITY"),
    ({"convergence_status": "non_converged;identity_fallback"}, "IDENTITY_FALLBACK"),
    ({"ld_status": "LD_DECLARED_ABSENT x"}, "LD_DECLARED_ABSENT"),
    ({"ld_authoritative": False}, "LD_NOT_AUTHORITATIVE"),
    ({"ld_allele_aware": False}, "LD_NOT_ALLELE_AWARE"),
])
def test_tb2_ladder_exhausted_bad_ld_fails(over, name):
    from ta_r4.validate_r4_fits import validate_fit
    rc, row = _rc_row()
    d = _fx()
    d.update(over)
    assert name in validate_fit(d, rc, row, "real_ld")


def test_tb2_ladder_exhausted_without_ld_fields_alarms():
    from ta_r4.validate_r4_fits import validate_fit
    rc, row = _rc_row()
    d = _fx()
    del d["ld_matrix"]
    assert validate_fit(d, rc, row, "real_ld") == ["ALARM_LD_FIELDS_MISSING"]


def test_tb2_cli_counts_ladder_exhausted_as_early_exit(tmp_path):
    from .test_no_silent_identity import _cli, _cli_files
    rc, _ = _rc_row()
    f, r, m = _cli_files(tmp_path, _fx(), rc)
    p = _cli("--mode", "real_ld", "--fit", f, "--receipt", r, "--panel-manifest", m)
    assert p.returncode == 0, p.stdout + p.stderr
    assert "early_exit=1" in p.stdout and "violations=0" in p.stdout and "ld_source_class=real" in p.stdout


# --- T-B3 / T-B3b kriging keys ------------------------------------------------------------------------

@pytest.mark.r4_heavy
def test_tb3_outlier_keys_match_independent_kriging(base, tmp_path):
    root = _case(base, tmp_path, ONE_OUTLIER)
    p, d = _fit(root, _argv())
    _ok(p)
    q = d["d3_ld_quality"]
    ind = _independent(root)
    assert q["n_outliers"] >= 1
    assert q["outlier_keys"] == sorted(ind["keys"])
    assert len(q["outlier_keys"]) == q["n_outliers"]
    assert q["n_tested"] == ind["n"] == d["ld_overlap"]


@pytest.mark.r4_heavy
def test_tb3_flag_absent_no_new_fields(base, tmp_path):
    root = _case(base, tmp_path, ONE_OUTLIER)
    p, d = _fit(root, _argv(flags=False))
    _ok(p)
    q = d["d3_ld_quality"]
    assert q["n_outliers"] >= 1 and "outlier_keys" not in q and "n_tested" not in q


@pytest.mark.r4_heavy
@pytest.mark.parametrize("plant, n", [((), 0), (ONE_OUTLIER, 1), (MANY_OUTLIERS, 2)])
def test_tb3b_outlier_keys_always_a_list(base, tmp_path, plant, n):
    root = _case(base, tmp_path, plant)
    p, d = _fit(root, _argv())
    _ok(p)
    keys = d["d3_ld_quality"]["outlier_keys"]
    assert isinstance(keys, list) and len(keys) == n == d["d3_ld_quality"]["n_outliers"], keys
    assert keys == sorted(keys) == sorted(_independent(root)["keys"])
    if n == 2:
        assert [int(k.split(":")[1]) for k in keys] != sorted(int(k.split(":")[1]) for k in keys)


@pytest.mark.r4_heavy
def test_tb3b_kriging_null_writes_nulls(base, tmp_path):
    root = _case(base, tmp_path)
    p, d = _fit(root, _wrapped(_argv(), _KRIGING_STOPS))
    _ok(p)
    q = d["d3_ld_quality"]
    assert "outlier_keys" in q and "n_tested" in q, q
    assert q["outlier_keys"] is None and q["n_tested"] is None and q["n_outliers"] is None


# --- T-B4 argv -------------------------------------------------------------------------------------

def test_tb4_fit_command_flags_per_arm():
    seen = set()
    for arm, row in ARMS.items():
        cfg = merged_config("config/ta_r4/overlay_base.yaml", f"config/ta_r4/overlay_{arm}.yaml")
        anc = row["ancestry"] if isinstance(row["ancestry"], str) else row["ancestry"][0]
        cmd = commands.fit_command(arm, TRAIT, anc, REGION, cfg, region_id=REGION)
        if row["script"] == CURRENT_SCRIPT and row["validator_mode"] != "legacy_any":
            seen.add(arm)
            e = cmd.index("--exact-purity")
            assert cmd[e + 2:e + 6] == [LADDER, "true", KRIG, "true"], arm
            assert cmd.count(LADDER) == 1 and cmd.count(KRIG) == 1, arm
        else:
            assert LADDER not in cmd and KRIG not in cmd, arm
    assert seen == NON_LEGACY


# --- T-B5 strict parse ------------------------------------------------------------------------------

@pytest.mark.r4_heavy
@pytest.mark.parametrize("flag, value", [(KRIG, "yes"), (LADDER, "1")])
def test_tb5_strict_parse(base, tmp_path, flag, value):
    root = _case(base, tmp_path)
    cmd = _argv(flags=False) + [flag, value]
    p = _run(cmd, root)
    assert p.returncode != 0
    assert f"{flag} must be true|false, got {value}" in p.stderr, p.stderr[-2000:]


# --- T-B6 KRIGING_KEYS_NO_ALLELES refusal (allele-less input, legacy join) ------------------------------

def _drop_alleles(root):
    ss = root / paths.sumstats_path(TRAIT, ANC, ARM)
    lines = gzip.open(ss, "rt").read().splitlines()
    hdr = lines[0].split("\t")
    r, a = hdr.index("REF"), hdr.index("ALT")
    out = [lines[0]]
    for ln in lines[1:]:
        f = ln.split("\t")
        f[r] = f[a] = ""
        out.append("\t".join(f))
    plain = ss.with_suffix("")
    plain.write_text("\n".join(out) + "\n")
    with open(ss, "wb") as fh:
        _ok(subprocess.run([f"{HTS_BIN}/bgzip", "-f", "-c", str(plain)], stdout=fh, stderr=subprocess.PIPE))
    plain.unlink()
    _ok(_run([f"{HTS_BIN}/tabix", "-f", "-s", "1", "-b", "2", "-e", "2", "-S", "1", ss], root))


def _legacy_join(cmd):
    cmd = list(cmd)
    cmd[cmd.index("--ld-allele-aware") + 1] = "false"
    return cmd


@pytest.mark.r4_heavy
def test_tb6_kriging_keys_refuse_allele_less_subset(base, tmp_path):
    root = _case(base, tmp_path)
    _drop_alleles(root)
    p, _ = _fit(root, _legacy_join(_argv()))
    assert p.returncode != 0
    assert "KRIGING_KEYS_NO_ALLELES:" in p.stderr, p.stderr[-2000:]
    p, d = _fit(root, _legacy_join(_argv(flags=False)))
    _ok(p)
    assert d["status"] in ("ok", "non_converged") and "outlier_keys" not in d["d3_ld_quality"]
