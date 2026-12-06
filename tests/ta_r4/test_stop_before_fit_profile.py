"""15.9c Task 2a (T-B1, T-B2, T-B4, T-B5): the stop-before-fit R profile (R_PROFILE) and the names stand-in writer.

The profile (src/snakemake/scripts/prelock_tools/, outside the locked tree) is inert unless R4_STOP_BEFORE_FIT is set.
Armed, it acts only on an exact script path (CURRENT_SCRIPT or LEGACY_SCRIPT for susie_rss, run_qtl_coloc.R for
runsusie), prints `R4_STOP_ARMED <mode> <script>` and, after a verified install of its stub,
`R4_STOP_INSTALLED <pkg>::<fn>`; the stub records names (susie_rss) or the dataset size (runsusie) and quits 97 before
any fit. Any mismatch or unverified install quits 98. Fixture data only.

TS_PROFILE (env, optional): run a perturbed copy of the profile (negative controls only).
"""
from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

import pytest

from .conftest import REPO_ROOT
from .fixtures import qtl_prefit as QP

from ta_r4 import run_qtl_group_r4 as G
from ta_r4.arms import CURRENT_SCRIPT, LEGACY_SCRIPT

PROFILE = Path(os.environ.get("TS_PROFILE") or REPO_ROOT / QP.PROFILE_REL)
STANDIN = REPO_ROOT / QP.STANDIN_REL
REAL = {"current": os.path.realpath(REPO_ROOT / CURRENT_SCRIPT),
        "legacy": os.path.realpath(REPO_ROOT / LEGACY_SCRIPT),
        "qtl": os.path.realpath(REPO_ROOT / G.QTL_SCRIPT)}
INSTALLED = {"susie_rss": "R4_STOP_INSTALLED susieR::susie_rss", "runsusie": "R4_STOP_INSTALLED coloc::runsusie"}
RSS_PKG = ("susieR", "susie_rss")
QTL_PKG = ("coloc", "runsusie")


def _armed(mode, which):
    return f"R4_STOP_ARMED {mode} {REAL[which]}"


def _assert_legacy_pinned():
    f = REPO_ROOT / LEGACY_SCRIPT
    assert f.is_file(), f"{LEGACY_SCRIPT} absent: the legacy capture cannot be tested (fail, never skip)"
    assert QP.sha256(f) == QP.LEGACY_SHA256, f"{LEGACY_SCRIPT} sha256 != the pinned {QP.LEGACY_SHA256}"


# ---- fixtures --------------------------------------------------------------------------------------------------------
def _rss_fixture(which, tmp_path_factory):
    """One fixture tree per script and its reference fit (no profile at all)."""
    if which == "legacy":
        _assert_legacy_pinned()
    base = tmp_path_factory.mktemp(f"prefit_{which}")
    argv = QP.build_rss(base, which)
    QP.seed_profile(base)
    ref = base / "ref"
    shutil.copytree(base, ref, symlinks=True, ignore=shutil.ignore_patterns("ref"))
    p = QP.run(argv, ref, QP.clean_env(QP.RSS_RSCRIPT, R_PROFILE_USER=ref / "ts_seed.Rprofile"))
    assert p.returncode == 0, p.stderr[-3000:]
    js, rds = QP.rss_outputs(ref, which)
    names = QP.fit_names(rds)
    assert names, "reference fit has no names"
    assert "1:12000" in names and f"{QP.DUP_ID}.1" in names, f"fixture does not exercise blank / duplicate: {names}"
    return {"which": which, "base": base, "argv": argv, "ref_json": js.read_bytes(), "ref_rds": rds, "names": names}


@pytest.fixture(scope="module")
def rss_current(tmp_path_factory):
    return _rss_fixture("current", tmp_path_factory)


@pytest.fixture(scope="module")
def rss_legacy(tmp_path_factory):
    return _rss_fixture("legacy", tmp_path_factory)


@pytest.fixture(params=["current", "legacy"])
def rss(request):
    return request.getfixturevalue(f"rss_{request.param}")


@pytest.fixture(scope="module")
def qtl(tmp_path_factory):
    """The W3e QTL fixture and its reference run_qtl_coloc.R output (no profile): status success."""
    root = QP.build_qtl(tmp_path_factory.mktemp("prefit_qtl") / "root")
    seed = QP.seed_profile(root)
    argv = QP.qtl_argv("out/ref.json")
    p = QP.run(argv, root, QP.clean_env(QP.QTL_RSCRIPT, R_PROFILE_USER=seed))
    assert p.returncode == 0, p.stderr[-3000:]
    doc = QP.read_json(root / "out/ref.json")
    assert doc["status"] == "success" and doc["n_snps_overlap"] >= 50, doc.get("status")
    return {"root": root, "seed": seed, "ref_bytes": (root / "out/ref.json").read_bytes(), "ref": doc}


def _case(rss, tmp_path):
    r = tmp_path / "r"
    shutil.copytree(rss["base"], r, symlinks=True, ignore=shutil.ignore_patterns("ref"))
    return r


def _rss_env(root, which, *, mode="susie_rss", script=None, out=None, unset=(), profile=True, **extra):
    env = {"R_PROFILE_USER": root / "ts_seed.Rprofile"}
    if profile:
        env.update(R_PROFILE=PROFILE, R4_STOP_BEFORE_FIT=mode, R4_STOP_SCRIPT=script or QP.RSS_SCRIPTS[which],
                   R4_STOP_REPO=REPO_ROOT, R4_STOP_OUT=out or root / "names.txt")
    env.update(extra)
    for k in unset:
        env.pop(k, None)
    return QP.clean_env(QP.RSS_RSCRIPT, **env)


def _qtl_env(qtl, out, *, unset=(), **extra):
    env = dict(R_PROFILE_USER=qtl["seed"], R_PROFILE=PROFILE, R4_STOP_BEFORE_FIT="runsusie", R4_STOP_SCRIPT=G.QTL_SCRIPT,
               R4_STOP_REPO=REPO_ROOT, R4_STOP_OUT=out)
    env.update(extra)
    for k in unset:
        env.pop(k, None)
    return QP.clean_env(QP.QTL_RSCRIPT, **env)


def _no_fit_output(root, which):
    js, rds = QP.rss_outputs(root, which)
    return not js.exists() and not rds.exists()


# ---- T-B1: inert unless armed ----------------------------------------------------------------------------------------
def test_tb1_rss_profile_inert_without_flag(rss, tmp_path):
    assert PROFILE.is_file(), PROFILE
    which, r = rss["which"], _case(rss, tmp_path)
    env = _rss_env(r, which, unset=("R4_STOP_BEFORE_FIT",), R4_STOP_TEST_BAD_INSTALL="1")
    assert "R_PROFILE" in env and "R4_STOP_BEFORE_FIT" not in env
    p = QP.run(rss["argv"], r, env)
    assert p.returncode == 0, p.stderr[-3000:]
    assert QP.stop_lines(p.stderr) == [] and "R4_STOP" not in p.stderr
    js, rds = QP.rss_outputs(r, which)
    assert js.read_bytes() == rss["ref_json"]
    code = f'cat(identical(readRDS("{rds}"), readRDS("{rss["ref_rds"]}")))'
    q = QP.run([QP.RSS_RSCRIPT, "-e", code], r, QP.clean_env(QP.RSS_RSCRIPT))
    assert q.returncode == 0 and q.stdout.strip() == "TRUE", q.stdout + q.stderr[-2000:]
    assert not (r / "names.txt").exists()


def test_tb1_qtl_profile_inert_without_flag(qtl):
    assert PROFILE.is_file(), PROFILE
    root, out = qtl["root"], "out/tb1.json"
    p = QP.run(QP.qtl_argv(out), root, _qtl_env(qtl, root / "tb1.marker", unset=("R4_STOP_BEFORE_FIT",)))
    assert p.returncode == 0, p.stderr[-3000:]
    assert QP.stop_lines(p.stderr) == [] and "R4_STOP" not in p.stderr
    assert (root / out).read_bytes() == qtl["ref_bytes"]
    assert not (root / "tb1.marker").exists()


# ---- T-B2: runsusie stub ---------------------------------------------------------------------------------------------
def test_tb2_runsusie_stub_stops_before_the_qtl_fit(qtl):
    root, out, marker = qtl["root"], "out/tb2.json", qtl["root"] / "tb2.marker.json"
    p = QP.run(QP.qtl_argv(out), root, _qtl_env(qtl, marker))
    assert p.returncode == 97, f"rc={p.returncode}\n{p.stderr[-3000:]}"
    assert QP.stop_lines(p.stderr) == [_armed("runsusie", "qtl"), INSTALLED["runsusie"]], p.stderr[-3000:]
    assert QP.read_json(marker) == {"n_snps": qtl["ref"]["n_snps_overlap"]}
    assert not (root / out).exists()


@pytest.mark.parametrize("eager", [False, True], ids=["onload_hook", "already_loaded"])
def test_tb2_runsusie_real_function_never_entered(qtl, tmp_path, eager):
    root, out = qtl["root"], f"out/tb2s_{eager}.json"
    sent = tmp_path / "sentinel"
    hook = QP.prehook(tmp_path / "prehook.R", *QTL_PKG, sent, eager=eager)
    ctl = QP.run(QP.qtl_argv(f"out/tb2c_{eager}.json"), root,
                 QP.clean_env(QP.QTL_RSCRIPT, R_PROFILE_USER=hook))     # control: the prehook does wrap the real fn
    assert ctl.returncode == 0 and sent.exists(), ctl.stderr[-2000:]
    sent.unlink()
    p = QP.run(QP.qtl_argv(out), root, _qtl_env(qtl, tmp_path / "m.json", R4_STOP_TEST_PREHOOK=hook))
    assert p.returncode == 97, f"rc={p.returncode}\n{p.stderr[-3000:]}"
    assert QP.stop_lines(p.stderr) == [_armed("runsusie", "qtl"), INSTALLED["runsusie"]]
    assert not sent.exists() and not (root / out).exists()


# ---- T-B4: names capture (current + legacy script) and stand-in writer ----------------------------------------------
def test_tb4_legacy_fixture_runs_the_real_pinned_script(rss):
    if rss["which"] != "legacy":
        assert os.path.realpath(rss["base"] / CURRENT_SCRIPT) == REAL["current"]
        return
    _assert_legacy_pinned()
    assert os.path.realpath(rss["base"] / LEGACY_SCRIPT) == REAL["legacy"]


def test_tb4_capture_equals_fit_names(rss, tmp_path):
    which, r = rss["which"], _case(rss, tmp_path)
    names = r / "names.txt"
    p = QP.run(rss["argv"], r, _rss_env(r, which, out=names))
    assert p.returncode == 97, f"rc={p.returncode}\n{p.stderr[-3000:]}"
    assert QP.stop_lines(p.stderr) == [_armed("susie_rss", which), INSTALLED["susie_rss"]], p.stderr[-3000:]
    assert names.read_text().splitlines() == rss["names"]
    assert _no_fit_output(r, which)


@pytest.mark.parametrize("eager", [False, True], ids=["onload_hook", "already_loaded"])
def test_tb4_real_susie_rss_never_entered(rss, tmp_path, eager):
    which, r = rss["which"], _case(rss, tmp_path)
    sent = tmp_path / "sentinel"
    hook = QP.prehook(tmp_path / "prehook.R", *RSS_PKG, sent, eager=eager)
    ctl = QP.run(rss["argv"], r, QP.clean_env(QP.RSS_RSCRIPT, R_PROFILE_USER=hook))  # control: prehook wraps real fn
    assert ctl.returncode == 0 and sent.exists(), ctl.stderr[-2000:]
    sent.unlink()
    for f in QP.rss_outputs(r, which):
        f.unlink()
    names = r / "names.txt"
    p = QP.run(rss["argv"], r, _rss_env(r, which, out=names, R4_STOP_TEST_PREHOOK=hook))
    assert p.returncode == 97, f"rc={p.returncode}\n{p.stderr[-3000:]}"
    assert QP.stop_lines(p.stderr) == [_armed("susie_rss", which), INSTALLED["susie_rss"]]
    assert not sent.exists() and _no_fit_output(r, which)
    assert names.read_text().splitlines() == rss["names"]


def test_tb4_over_cap_early_exit_is_written_without_names(rss, tmp_path):
    which, r = rss["which"], _case(rss, tmp_path)
    names = r / "names.txt"
    QP.rss_outputs(r, which)[0].parent.mkdir(parents=True, exist_ok=True)   # the early exit writes without mkdir
    p = QP.run(QP.rss_argv(which, cap=10), r, _rss_env(r, which, out=names))
    assert p.returncode == 0, p.stderr[-3000:]
    assert QP.stop_lines(p.stderr) == [_armed("susie_rss", which), INSTALLED["susie_rss"]]
    assert not names.exists()
    js, rds = QP.rss_outputs(r, which)
    assert QP.read_json(js)["status"] == "too_many_variants"
    assert QP.fit_names(rds) is None


def test_tb4_standin_writer_on_captured_names(rss, tmp_path):
    which, r = rss["which"], _case(rss, tmp_path)
    names = r / "names.txt"
    p = QP.run(rss["argv"], r, _rss_env(r, which, out=names))
    assert p.returncode == 97, p.stderr[-3000:]
    out = tmp_path / "standin.fit.rds"
    w = QP.run([QP.RSS_RSCRIPT, STANDIN, names, out], tmp_path, QP.clean_env(QP.RSS_RSCRIPT))
    assert w.returncode == 0, w.stderr[-2000:]
    code = (f'f <- readRDS("{out}"); cat(jsonlite::toJSON(list(cls = class(f), keys = names(f), dim = dim(f$alpha), '
            f'alpha = colnames(f$alpha), pip = names(f$pip), a0 = all(f$alpha == 0), p0 = all(f$pip == 0), '
            f'sets = is.null(f$sets))))')
    q = QP.run([QP.RSS_RSCRIPT, "-e", code], tmp_path, QP.clean_env(QP.RSS_RSCRIPT))
    assert q.returncode == 0, q.stderr[-2000:]
    d = json.loads(q.stdout.strip().splitlines()[-1])
    n = len(rss["names"])
    assert d["cls"] == ["susie"] and sorted(d["keys"]) == ["alpha", "pip"] and d["dim"] == [1, n]
    assert d["alpha"] == rss["names"] and d["pip"] == rss["names"]
    assert d["a0"] == [True] and d["p0"] == [True] and d["sets"] == [True]


# ---- T-B5: fail closed -----------------------------------------------------------------------------------------------
_MISMATCH = {
    "current_run_legacy_declared": ("current", dict(script=LEGACY_SCRIPT), ()),
    "legacy_run_current_declared": ("legacy", dict(script=CURRENT_SCRIPT), ()),
    "current_run_other_file_declared": ("current", dict(script="src/snakemake/scripts/prelock_tools/nothing.R"), ()),
    "current_run_qtl_script_declared": ("current", dict(script=G.QTL_SCRIPT), ()),
    "current_run_runsusie_mode": ("current", dict(mode="runsusie", script=G.QTL_SCRIPT), ()),
    "legacy_run_runsusie_mode": ("legacy", dict(mode="runsusie", script=G.QTL_SCRIPT), ()),
    "current_unknown_mode": ("current", dict(mode="susie"), ()),
    "legacy_unknown_mode": ("legacy", dict(mode="SUSIE_RSS"), ()),
    "current_out_unset": ("current", {}, ("R4_STOP_OUT",)),
    "legacy_out_unset": ("legacy", {}, ("R4_STOP_OUT",)),
    "current_repo_unset": ("current", {}, ("R4_STOP_REPO",)),
    "current_script_unset": ("current", {}, ("R4_STOP_SCRIPT",)),
}


@pytest.mark.parametrize("case", sorted(_MISMATCH))
def test_tb5_rss_mismatch_exits_98_before_arming(request, tmp_path, case):
    which, kw, unset = _MISMATCH[case]
    rss = request.getfixturevalue(f"rss_{which}")
    r = _case(rss, tmp_path)
    sent, names = tmp_path / "sentinel", r / "names.txt"
    hook = QP.prehook(tmp_path / "prehook.R", *RSS_PKG, sent)
    p = QP.run(rss["argv"], r, _rss_env(r, which, out=names, unset=unset, R4_STOP_TEST_PREHOOK=hook, **kw))
    assert p.returncode == 98, f"rc={p.returncode}\n{p.stderr[-3000:]}"
    assert QP.stop_lines(p.stderr) == []
    assert not sent.exists() and not names.exists() and _no_fit_output(r, which)


def test_tb5_qtl_mismatch_exits_98_before_arming(qtl, tmp_path):
    root, out = qtl["root"], "out/tb5_mm.json"
    for kw in (dict(R4_STOP_SCRIPT=CURRENT_SCRIPT), dict(R4_STOP_BEFORE_FIT="susie_rss"),
               dict(R4_STOP_SCRIPT=LEGACY_SCRIPT, R4_STOP_BEFORE_FIT="susie_rss")):
        p = QP.run(QP.qtl_argv(out), root, _qtl_env(qtl, tmp_path / "m.json", **kw))
        assert p.returncode == 98, f"{kw} rc={p.returncode}\n{p.stderr[-3000:]}"
        assert QP.stop_lines(p.stderr) == [] and not (root / out).exists() and not (tmp_path / "m.json").exists()


@pytest.mark.parametrize("eager", [False, True], ids=["onload_hook", "already_loaded"])
def test_tb5_rss_bad_install_exits_98(rss, tmp_path, eager):
    which, r = rss["which"], _case(rss, tmp_path)
    sent, names = tmp_path / "sentinel", r / "names.txt"
    hook = QP.prehook(tmp_path / "prehook.R", *RSS_PKG, sent, eager=eager)
    p = QP.run(rss["argv"], r, _rss_env(r, which, out=names, R4_STOP_TEST_PREHOOK=hook, R4_STOP_TEST_BAD_INSTALL="1"))
    assert p.returncode == 98, f"rc={p.returncode}\n{p.stderr[-3000:]}"
    assert QP.stop_lines(p.stderr) == [_armed("susie_rss", which)]
    assert not sent.exists() and not names.exists() and _no_fit_output(r, which)


def test_tb5_qtl_bad_install_exits_98(qtl, tmp_path):
    root, out, sent = qtl["root"], "out/tb5_bad.json", tmp_path / "sentinel"
    hook = QP.prehook(tmp_path / "prehook.R", *QTL_PKG, sent)
    p = QP.run(QP.qtl_argv(out), root, _qtl_env(qtl, tmp_path / "m.json", R4_STOP_TEST_PREHOOK=hook,
                                                 R4_STOP_TEST_BAD_INSTALL="1"))
    assert p.returncode == 98, f"rc={p.returncode}\n{p.stderr[-3000:]}"
    assert QP.stop_lines(p.stderr) == [_armed("runsusie", "qtl")]
    assert not sent.exists() and not (root / out).exists() and not (tmp_path / "m.json").exists()
