"""15.9c Task 2b (T-B3, T-B6..T-B10): prelock_tools.measure_qtl_none_statuses, the pre-fit QTL row outcome measurement.

Production code (run_qtl_group_r4.run_row -> run_qtl_coloc.R) runs with coloc::runsusie replaced by the stop-before-fit
profile's stub; the runner fails closed. Fixture data only (the W3e QTL fixture and per-branch copies of it); fits
inside these tests are fixture fits.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from .conftest import REPO_ROOT
from .fixtures import qtl_group_fixture as QF
from .fixtures import qtl_prefit as QP

from ta_r4 import commands, paths
from ta_r4 import run_qtl_group_r4 as G
from ta_r4.arms import CURRENT_SCRIPT, LEGACY_SCRIPT

try:
    from prelock_tools import measure_qtl_none_statuses as M
    _IMPORT_ERROR = None
except ImportError as e:  # RED: the module is not written yet; every test fails on this, none is skipped
    M, _IMPORT_ERROR = None, e

PROFILE = REPO_ROOT / QP.PROFILE_REL
STANDIN = REPO_ROOT / QP.STANDIN_REL
RJ = QP.QTL_RSCRIPT          # run_qtl_coloc.R runs under the job env (R.utils for the .gz QTL files)
RS = QP.RSS_RSCRIPT          # static checks / digests (as Task 3: RS for panel reads)
QTL_ARMED = f"R4_STOP_ARMED runsusie {os.path.realpath(REPO_ROOT / G.QTL_SCRIPT)}"
QTL_INSTALLED = "R4_STOP_INSTALLED coloc::runsusie"
STOP_ENV = ("R_PROFILE", "R4_STOP_BEFORE_FIT", "R4_STOP_SCRIPT", "R4_STOP_REPO", "R4_STOP_OUT", "PATH")


@pytest.fixture(autouse=True)
def _module_present():
    assert M is not None, f"prelock_tools.measure_qtl_none_statuses not importable: {_IMPORT_ERROR}"


# ---- shared fixture trees ---------------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def w3e(tmp_path_factory):
    """The W3e QTL fixture tree with panel sha256 manifests (input verification passes on an unmodified copy)."""
    root = QP.build_qtl(tmp_path_factory.mktemp("w3e") / "root")
    QP.write_panel_manifests(root)
    QP.seed_profile(root)
    return root


def _copy(base, dest):
    shutil.copytree(base, dest, symlinks=True)
    return Path(dest)


def _standin_from(fit, dest):
    """Names-only stand-in of `fit` at `dest`, as the capture path builds it (names -> write_names_standin_fit.R);
    an early-exit RDS (no names) is the stand-in as is."""
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    names = QP.fit_names(fit, RJ)
    if names is None:
        shutil.copy2(fit, dest)
        return dest
    nf = dest.with_suffix(".names.txt")
    nf.write_text("\n".join(names) + "\n")
    w = QP.run([RJ, STANDIN, nf, dest], dest.parent, QP.clean_env(RJ))
    assert w.returncode == 0, w.stderr[-2000:]
    return dest


class _Branches:
    """Per-branch runs, cached: the unarmed reference (no profile), the armed run with the real fixture fit and the
    armed run with the names-only stand-in (both through make_runner + run_row)."""

    def __init__(self, factory, base):
        self.factory, self.base, self.cache = factory, base, {}

    def get(self, name):
        if name not in self.cache:
            self.cache[name] = self._run(name)
        return self.cache[name]

    def _run(self, name):
        root = self.factory.mktemp(f"br_{name}") / "root"
        qtl_arm, row = QP.build_branch(self.base, root, name)
        rid = row["qtl_row_id"]
        ref_out = root / "ref" / f"{rid}.qtl.json"
        p = QP.run(QP.qtl_argv(str(ref_out), qtl_arm, row), root,
                   QP.clean_env(RJ, R_PROFILE_USER=root / "ts_seed.Rprofile"))
        ref = {"rc": p.returncode, "bytes": ref_out.read_bytes() if ref_out.exists() else None,
               "fatal": M.ld_join_fatal_reason(p.stderr), "stderr": p.stderr}
        return {"root": root, "qtl_arm": qtl_arm, "row": row, "ref": ref,
                "real": self._armed(root, qtl_arm, row, "real"), "names": self._armed(root, qtl_arm, row, "names")}

    def _armed(self, root, qtl_arm, row, kind):
        qc = root / f"qc_{kind}"
        fa, trait, reg = G.fit_arm(qtl_arm), row["trait"], row["region_safe"]
        fit = root / paths.fit_rds(fa, trait, "EUR", reg)
        override = None
        if qtl_arm == "QTL_legacy":
            if kind == "names":
                override = qc / "standin_F2" / "fits"
                _standin_from(fit, override / f"{trait}.EUR.{reg}.fit.rds")
        else:
            dest = Path(M.standin_path(qc, fa, trait, reg))
            if kind == "real":
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(fit, dest)
            else:
                _standin_from(fit, dest)
        runner = M.make_runner(qtl_arm, qc=qc, repo=root, rj=RJ, profile=PROFILE, gwas_fit_override=override, cwd=root)
        odir, tmpdir = qc / "docs", qc / "tmp"
        odir.mkdir(parents=True)
        tmpdir.mkdir(parents=True)
        pri = G.priors(root / "config/ta_r4/coloc_priors.yaml")
        m = G.run_row(qtl_arm, row, QF.REGION, str(odir), str(tmpdir), pri, 1.0, run=runner)
        rec = runner.records[row["qtl_row_id"]]
        docp = odir / f"{row['qtl_row_id']}.json"
        doc = json.loads(docp.read_text()) if docp.exists() else None
        return {"qc": qc, "method": m, "record": rec, "doc": doc, "doc_bytes": docp.read_bytes() if doc else None,
                "cls": M.classify(rec, doc), "abort": (qc / "ABORT").exists()}


@pytest.fixture(scope="module")
def branches(tmp_path_factory, w3e):
    return _Branches(tmp_path_factory, w3e)


# ---- T-B3: every pre-fit branch, byte-identical under the stub ------------------------------------------------------
@pytest.mark.parametrize("name", sorted(QP.BRANCHES))
def test_tb3_branch(branches, name):
    b = branches.get(name)
    want_outcome, want_reason = QP.BRANCHES[name][2]
    ref, real = b["ref"], b["real"]
    rec = real["record"]
    assert not real["abort"], (b["root"] / "qc_real/ABORT").read_text()
    assert rec["armed"] == QTL_ARMED and rec["installed"] == QTL_INSTALLED, rec
    outcome, reason = real["cls"]
    assert outcome == want_outcome, (name, real["cls"], ref["stderr"][-1500:])
    if want_reason is None:  # qtl_dataset_invalid: coloc's own message is the reason
        assert reason and reason == M.clean(json.loads(ref["bytes"])["message"]), (reason, ref["bytes"])
    else:
        assert reason == want_reason, real["cls"]
    if want_outcome == "reached_runsusie":
        assert ref["rc"] == 0 and json.loads(ref["bytes"])["status"] not in ("too_few_snps", "qtl_dataset_invalid")
        n_ref = json.loads(ref["bytes"])["n_snps_overlap"]
        assert rec["rc"] == 97 and rec["marker"] == {"n_snps": n_ref}, rec
        if name == "overlap_50":
            assert n_ref == 50
        assert rec["out_bytes"] is None and real["doc"] is None
    else:
        assert rec["rc"] == ref["rc"], (rec["rc"], ref["rc"])
        assert rec["marker"] is None
        if ref["rc"] == 0:
            assert rec["out_bytes"] == ref["bytes"]
        else:
            assert rec["ld_join_fatal"] == ref["fatal"] and ref["fatal"], (rec, ref["fatal"])
    if name.startswith("overlap_49"):
        assert rec["rc"] == 0 and real["cls"] == ("too_few_snps", "fit_qtl_overlap")


# ---- T-B6: names-only stand-in == the real fixture fit --------------------------------------------------------------
@pytest.mark.parametrize("name", sorted(QP.BRANCHES))
def test_tb6_standin_equals_real_fit(branches, name):
    b = branches.get(name)
    real, si = b["real"], b["names"]
    assert not si["abort"]
    r1, r2 = real["record"], si["record"]
    assert (r2["rc"], r2["marker"], r2["out_bytes"], r2["ld_join_fatal"]) == \
        (r1["rc"], r1["marker"], r1["out_bytes"], r1["ld_join_fatal"])
    assert si["cls"] == real["cls"]
    a = {"outcome": real["cls"][0], "reason": real["cls"][1], "json": real["doc_bytes"]}
    c = {"outcome": si["cls"][0], "reason": si["cls"][1], "json": si["doc_bytes"]}
    assert M.compare_docs(a, c) == "PASS"
    gw = r2["argv"][r2["argv"].index("--gwas-fit") + 1]
    assert gw != r1["argv"][r1["argv"].index("--gwas-fit") + 1]   # the stand-in, not the fixture fit, was read
    assert Path(gw).is_relative_to(si["qc"])


# ---- T-B7: argv, env, runner, canary guard ----------------------------------------------------------------------------
KEY = ("bmi", "BMI_5q13_3")


def _cfg(arm):
    from ta_r4.measure_fit_eligibility import arm_config
    return arm_config(arm, REPO_ROOT)


@pytest.mark.parametrize("arm", ["A3_1kg", "A2_identity", "repro_routeL"])
def test_tb7_capture_argv_differs_from_fit_command_only_in_rscript_and_output(arm):
    trait, reg = KEY
    rid = G.region_ids(REPO_ROOT / paths.regions_csv())[reg]
    base = commands.fit_command(arm, trait, "EUR", reg, _cfg(arm), region_id=rid)
    out_dir = f"{M.QC_DEFAULT}/capture/{arm}"
    got = M.capture_argv(arm, trait, reg, _cfg(arm), out_dir, "/x/bin/Rscript", region_id=rid, repo=REPO_ROOT)
    diff = [i for i, (x, y) in enumerate(zip(base, got)) if x != y]
    assert len(got) == len(base) and diff == [2, base.index("--output") + 1], diff
    assert got[2] == "/x/bin/Rscript" and got[1] == f"SUSIE_MAX_VARIANTS={commands.SUSIE_MAX_VARIANTS}"
    assert got[got.index("--output") + 1] == f"{out_dir}/{trait}.EUR.{reg}.json"


@pytest.mark.parametrize("change", ["value", "cap", "extra", "script", "drop"])
def test_tb7_check_capture_argv_refuses_any_other_change(change):
    trait, reg = KEY
    base = commands.fit_command("A3_1kg", trait, "EUR", reg, _cfg("A3_1kg"))
    got = list(base)
    got[2] = "/x/Rscript"
    got[got.index("--output") + 1] = f"{M.QC_DEFAULT}/capture/A3_1kg/o.json"
    M.check_capture_argv(base, got)  # the allowed two differences pass
    if change == "value":
        got[got.index("--policy") + 1] = "config/other.yaml"
    elif change == "cap":
        got[1] = "SUSIE_MAX_VARIANTS=15000"
    elif change == "extra":
        got += ["--extra", "1"]
    elif change == "script":
        got[3] = LEGACY_SCRIPT
    else:
        del got[got.index("--exact-purity"):got.index("--exact-purity") + 2]
    with pytest.raises(ValueError):
        M.check_capture_argv(base, got)


def test_tb7_capture_argv_refuses_a_builder_with_another_cap(monkeypatch):
    real = commands.fit_command

    def other_cap(*a, **k):
        c = real(*a, **k)
        c[1] = "SUSIE_MAX_VARIANTS=15000"
        return c
    monkeypatch.setattr(M.commands, "fit_command", other_cap)
    with pytest.raises(ValueError):
        M.capture_argv("A3_1kg", *KEY, _cfg("A3_1kg"), f"{M.QC_DEFAULT}/capture/A3_1kg", "/x/Rscript",
                       repo=REPO_ROOT)


@pytest.mark.parametrize("out_dir", ["data/r4/results/A3_1kg/fine_mapping/susie", "data/r4/results/x",
                                     "data/r4/tmp", "data/r4/ld/x", "/tmp/elsewhere"])
def test_tb7_capture_argv_refuses_result_dirs_and_outside_tmp(out_dir):
    with pytest.raises(ValueError):
        M.capture_argv("A3_1kg", *KEY, _cfg("A3_1kg"), out_dir, "/x/Rscript", repo=REPO_ROOT)


def _lines(script=G.QTL_SCRIPT, mode="runsusie", pkg="coloc::runsusie", repo=REPO_ROOT):
    return f"R4_STOP_ARMED {mode} {os.path.realpath(Path(repo) / script)}\nR4_STOP_INSTALLED {pkg}\n"


class Fake:
    """subprocess.run stand-in: records argv / env, writes the scenario's outputs, returns its rc and stderr."""

    def __init__(self, rc=0, status="too_few_snps", message="QTL sumstats file is empty", lines=None, stderr_extra="",
                 marker=True):
        self.rc, self.status, self.message, self.marker = rc, status, message, marker
        self.lines = _lines() if lines is None else lines
        self.stderr_extra = stderr_extra
        self.calls = []

    def __call__(self, argv, **kw):
        argv = [str(a) for a in argv]
        env = dict(kw.get("env") or {})
        self.calls.append((argv, env, kw.get("cwd")))
        cwd = Path(kw.get("cwd") or ".")
        if "-e" in argv:   # an R one-liner (early-exit RDS check)
            return subprocess.CompletedProcess(argv, 0, "EARLY\n", "")
        if argv[1].endswith("write_names_standin_fit.R"):
            Path(argv[3]).write_bytes(b"standin")
            return subprocess.CompletedProcess(argv, 0, "", "")
        out = cwd / argv[argv.index("--output") + 1]
        if self.rc == 0:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps({"status": self.status, "message": self.message}))
        if self.rc == 97 and self.marker:
            Path(env["R4_STOP_OUT"]).write_text('{"n_snps": 77}' if "runsusie" in self.lines else "rs1\nrs2\n")
        return subprocess.CompletedProcess(argv, self.rc, "", self.lines + self.stderr_extra)


def _runner_qc(tmp_path, arms=("A3_1kg", "A2_identity")):
    qc = tmp_path / "qc"
    for fa in arms:
        for t in QF.TRAITS:
            p = Path(M.standin_path(qc, fa, t, QF.REGION))
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"standin")
    return qc


def _call(runner, qtl_arm, tmp_path, row=None):
    out = tmp_path / "tmp" / f"{(row or QP.branch_row())['qtl_row_id']}.qtl.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    argv = G.qtl_command(qtl_arm, row or QP.branch_row(), str(out), 1.0)
    return argv, runner(argv, capture_output=True, text=True)


@pytest.mark.parametrize("qtl_arm", ["QTL_A3", "QTL_A2"])
def test_tb7_runner_changes_only_gwas_fit_for_the_fixed_arms(tmp_path, qtl_arm):
    qc = _runner_qc(tmp_path)
    fake = Fake()
    r = M.make_runner(qtl_arm, qc=qc, repo=REPO_ROOT, rj=RJ, profile=PROFILE, run=fake)
    argv, _ = _call(r, qtl_arm, tmp_path)
    got = fake.calls[0][0]
    i = argv.index("--gwas-fit") + 1
    assert [k for k, (x, y) in enumerate(zip(argv, got)) if x != y] == [i] and len(got) == len(argv)
    assert got[i] == M.standin_path(qc, G.fit_arm(qtl_arm), "tA", QF.REGION)


def test_tb7_runner_keeps_the_legacy_argv_byte_identical(tmp_path):
    fake = Fake()
    r = M.make_runner("QTL_legacy", qc=tmp_path / "qc", repo=REPO_ROOT, rj=RJ, profile=PROFILE, run=fake)
    argv, _ = _call(r, "QTL_legacy", tmp_path)
    assert fake.calls[0][0] == argv


@pytest.mark.parametrize("qtl_arm", ["QTL_A3", "QTL_legacy"])
def test_tb7_runner_refuses_the_qtl_abf_fallback_argv(tmp_path, qtl_arm):
    qc = _runner_qc(tmp_path)
    fake = Fake()
    r = M.make_runner(qtl_arm, qc=qc, repo=REPO_ROOT, rj=RJ, profile=PROFILE, run=fake)
    fargv = G.abf_command(qtl_arm, QP.branch_row(), QF.REGION, str(tmp_path / "a.json"), 1.0, "qtl_n_cs==0")
    assert fargv[1] == commands.COLOC_SCRIPT
    with pytest.raises(SystemExit) as e:
        r(fargv, capture_output=True, text=True)
    assert e.value.code == 3 and fake.calls == [] and (qc / "ABORT").exists()


@pytest.fixture
def dirty_parent(monkeypatch, tmp_path):
    for k, v in (("R4_STOP_TEST_PREHOOK", str(tmp_path / "hook.R")), ("R4_STOP_TEST_BAD_INSTALL", "1"),
                 ("R4_STOP_SCRIPT", "x"), ("R4_STOP_OUT", "y"), ("R4_STOP_BEFORE_FIT", "susie_rss")):
        monkeypatch.setenv(k, v)
    return _parent()


def _parent():
    """os.environ minus every R4_STOP_* key, read at call time (PYTEST_CURRENT_TEST changes between phases)."""
    return {k: v for k, v in os.environ.items() if not k.startswith("R4_STOP_")}


def _want_env(parent, mode, script, out, repo=REPO_ROOT):
    return {**parent, "R_PROFILE": os.path.abspath(PROFILE), "R4_STOP_BEFORE_FIT": mode, "R4_STOP_SCRIPT": script,
            "R4_STOP_REPO": os.path.abspath(repo), "R4_STOP_OUT": os.path.abspath(out),
            "PATH": f"{Path(RJ).parent}:{parent['PATH']}"}


def test_tb7_runner_child_env_strips_every_inherited_stop_key(tmp_path, dirty_parent):
    fake = Fake()
    r = M.make_runner("QTL_legacy", qc=tmp_path / "qc", repo=REPO_ROOT, rj=RJ, profile=PROFILE, run=fake)
    _call(r, "QTL_legacy", tmp_path)
    env = fake.calls[0][1]
    marker = tmp_path / "tmp" / f"{QP.branch_row()['qtl_row_id']}.reached_runsusie.json"
    assert env == _want_env(_parent(), "runsusie", G.QTL_SCRIPT, marker)
    assert not [k for k in env if k.startswith("R4_STOP_TEST_")]


def test_tb7_capture_child_env_strips_every_inherited_stop_key(tmp_path, dirty_parent):
    fake = Fake(rc=97, lines=_lines(CURRENT_SCRIPT, "susie_rss", "susieR::susie_rss"))
    argv = ["env", "SUSIE_MAX_VARIANTS=16000", RJ, CURRENT_SCRIPT, "--output", str(tmp_path / "cap/o.json")]
    rec = M.capture_run(argv, qc=tmp_path / "qc", repo=REPO_ROOT, rj=RJ, profile=PROFILE,
                        names_out=tmp_path / "cap/o.names.txt", run=fake)
    assert rec["outcome"] == "names" and Path(rec["names"]).read_text() == "rs1\nrs2\n"
    assert fake.calls[0][1] == _want_env(_parent(), "susie_rss", CURRENT_SCRIPT, tmp_path / "cap/o.names.txt")


def test_tb7_child_env_rule():
    parent = {"PATH": "/a:/b", "HOME": "h", "R4_STOP_TEST_PREHOOK": "p", "R4_STOP_OUT": "o", "R4_STOP_X": "x"}
    env = M.child_env(parent, rj="/r/bin/Rscript", profile="/p.R", mode="runsusie", script=G.QTL_SCRIPT, repo="/repo",
                      out="/o/m.json")
    assert env == {"PATH": "/r/bin:/a:/b", "HOME": "h", "R_PROFILE": "/p.R", "R4_STOP_BEFORE_FIT": "runsusie",
                   "R4_STOP_SCRIPT": G.QTL_SCRIPT, "R4_STOP_REPO": "/repo", "R4_STOP_OUT": "/o/m.json"}


def test_tb7_cli_run_never_sets_a_test_key(tmp_path, w3e, monkeypatch, dirty_parent):
    root = _copy(w3e, tmp_path / "root")
    monkeypatch.chdir(root)
    qc = _runner_qc(tmp_path)
    fake = Fake()
    monkeypatch.setattr(M, "SUBPROCESS_RUN", fake)
    lst = tmp_path / "runlist.tsv"
    lst.write_text(f"1\tQTL_A3|{QF.REGION}|eqtl|{QF.QTD}\n")
    rc = M.main(["run", "--qc", str(qc), "--rj", RJ, "--repo", str(root), "--list", str(lst), "--task", "1"])
    assert rc == 0 and len(fake.calls) == 4
    for _, env, _ in fake.calls:
        assert not [k for k in env if k.startswith("R4_STOP_TEST_")] and env["R4_STOP_BEFORE_FIT"] == "runsusie"
    rows = list(csv.DictReader(open(qc / f"rows/QTL_A3/{QF.REGION}.eqtl.{QF.QTD}/rows.tsv"), delimiter="\t"))
    assert {(r["outcome"], r["reason"]) for r in rows} == {("too_few_snps", "empty_qtl")} and len(rows) == 4


def test_tb7_cli_capture_never_sets_a_test_key(tmp_path, monkeypatch, dirty_parent):
    repo = QP.fake_repo(tmp_path / "repo")
    qc = repo / M.QC_DEFAULT
    fake = Fake(rc=97, lines=_lines(CURRENT_SCRIPT, "susie_rss", "susieR::susie_rss", repo=repo))
    monkeypatch.setattr(M, "SUBPROCESS_RUN", fake)
    lst = tmp_path / "keys.tsv"
    lst.write_text("arm\ttrait\tregion\nA3_1kg\tbmi\tBMI_5q13_3\n")
    rc = M.main(["capture", "--qc", str(qc), "--rj", RJ, "--repo", str(repo), "--list", str(lst), "--task", "1"])
    assert rc == 0
    assert any(c[0][3] == CURRENT_SCRIPT for c in fake.calls)
    for _, env, _ in fake.calls:
        assert not [k for k in env if k.startswith("R4_STOP_TEST_")]
    assert Path(M.standin_path(qc, "A3_1kg", "bmi", "BMI_5q13_3")).read_bytes() == b"standin"


def test_tb7_frozen_nonpath_flags_equal_the_current_builders():
    trait, reg = KEY
    fit = set()
    for arm in ("A3_1kg", "A2_identity", "repro_routeL"):
        fit |= {x for x in commands.fit_command(arm, trait, "EUR", reg, _cfg(arm)) if x.startswith("--")}
    qtl = set()
    for qa in G.QTL_ARMS:
        qtl |= {x for x in G.qtl_command(qa, QP.branch_row(), "o", 1.0) if x.startswith("--")}
    assert M.FIT_NONPATH_FLAGS == frozenset(fit - set(M.FIT_PATH_FLAGS))
    assert M.QTL_NONPATH_FLAGS == frozenset(qtl - set(M.QTL_PATH_FLAGS))
    assert set(M.FIT_PATH_FLAGS) <= fit and set(M.QTL_PATH_FLAGS) <= qtl


def _guard_setup(tmp_path):
    canary = tmp_path / "qc" / "canary"
    fx = canary / "fixtures"
    for d in ("current", "legacy", "qtl"):
        (fx / d).mkdir(parents=True)
    return canary, fx


def _fit_canary_argv(which, fx, canary):
    arm = {"current": "A3_1kg", "legacy": "repro_routeL"}[which]
    base = commands.fit_command(arm, *KEY[:1], "EUR", KEY[1], _cfg(arm))
    base[2] = RJ
    base[base.index("--output") + 1] = str(canary / "out" / which / "o.json")
    return M.swap_inputs(base, M.FIT_PATH_FLAGS, fx / which)


def _qtl_canary_argv(fx, canary):
    base = G.qtl_command("QTL_A3", QP.branch_row(), str(canary / "out" / "q.json"), 1.0)
    return M.swap_inputs(base, M.QTL_PATH_FLAGS, fx / "qtl")


@pytest.mark.parametrize("which", ["current", "legacy", "qtl"])
def test_tb7_canary_guard_passes_the_swapped_production_shapes(tmp_path, which):
    canary, fx = _guard_setup(tmp_path)
    if which == "qtl":
        argv, script = _qtl_canary_argv(fx, canary), G.QTL_SCRIPT
    else:
        argv, script = _fit_canary_argv(which, fx, canary), {"current": CURRENT_SCRIPT, "legacy": LEGACY_SCRIPT}[which]
    M.canary_guard(argv, script, fx, canary, cwd=fx / which)
    # relative fixture paths resolved against cwd pass; --regions-csv / --policy keep their repo-relative values
    rel = list(argv)
    flag = "--qtl-sumstats" if which == "qtl" else "--sumstats"
    rel[rel.index(flag) + 1] = os.path.relpath(rel[rel.index(flag) + 1], fx / which)
    M.canary_guard(rel, script, fx, canary, cwd=fx / which)
    if which == "current":
        v = argv[argv.index("--ld-dir") + 1]
        assert not Path(v).exists() and Path(v).is_relative_to(fx)
    flags = [x for x in argv if x.startswith("--")]
    nonpath = [(f, argv[argv.index(f) + 1]) for f in flags if f not in M.FIT_PATH_FLAGS + M.QTL_PATH_FLAGS]
    assert ("--policy", "config/susie_policy.yaml") in nonpath or which != "legacy"


_FIT_FLAGS = [(w, f) for w in ("current", "legacy") for f in M.FIT_PATH_FLAGS] if M else []
_QTL_FLAGS = list(M.QTL_PATH_FLAGS) if M else []


@pytest.mark.parametrize("which, flag", _FIT_FLAGS or [("current", "--sumstats")])
def test_tb7_canary_guard_refuses_each_unreplaced_fit_path(tmp_path, which, flag):
    canary, fx = _guard_setup(tmp_path)
    argv = _fit_canary_argv(which, fx, canary)
    script = {"current": CURRENT_SCRIPT, "legacy": LEGACY_SCRIPT}[which]
    if flag not in argv:   # LEGACY_SCRIPT's argv has no --ld-file: a real path under that flag is refused too
        assert (which, flag) == ("legacy", "--ld-file"), (which, flag, argv)
        argv = argv[:-2] + [flag, "placeholder"] + argv[-2:]
    for bad in (str(REPO_ROOT / paths.regions_csv()), str(tmp_path / "outside" / "x")):
        a = list(argv)
        a[a.index(flag) + 1] = bad
        with pytest.raises(ValueError):
            M.canary_guard(a, script, fx, canary, cwd=fx / which)


@pytest.mark.parametrize("flag", _QTL_FLAGS or ["--gwas-fit"])
def test_tb7_canary_guard_refuses_each_unreplaced_qtl_path(tmp_path, flag):
    canary, fx = _guard_setup(tmp_path)
    argv = _qtl_canary_argv(fx, canary)
    for bad in (str(REPO_ROOT / paths.regions_csv()), str(tmp_path / "outside" / "x"), "data/r4/results/x.rds"):
        a = list(argv)
        a[a.index(flag) + 1] = bad
        with pytest.raises(ValueError):
            M.canary_guard(a, G.QTL_SCRIPT, fx, canary, cwd=REPO_ROOT)


@pytest.mark.parametrize("case", ["unknown_flag", "symlink_escape", "script", "prefix", "dangling_flag"])
def test_tb7_canary_guard_refuses(tmp_path, case):
    canary, fx = _guard_setup(tmp_path)
    argv = _fit_canary_argv("current", fx, canary)
    if case == "unknown_flag":
        argv = argv[:-2] + ["--bogus", "1"] + argv[-2:]
    elif case == "symlink_escape":
        link = fx / "current" / "escape.tsv.bgz"
        link.symlink_to(REPO_ROOT / paths.regions_csv())
        argv[argv.index("--sumstats") + 1] = str(link)
    elif case == "script":
        argv[3] = LEGACY_SCRIPT
    elif case == "prefix":
        argv[1] = "SUSIE_MAX_VARIANTS=0x"
        argv.insert(0, "nice")
    else:
        argv.append("--trait")
    with pytest.raises(ValueError):
        M.canary_guard(argv, CURRENT_SCRIPT, fx, canary, cwd=fx / "current")


def test_tb7_runner_gwas_fit_override(tmp_path):
    qc = _runner_qc(tmp_path)
    d = qc / "standin_F2" / "fits"
    d.mkdir(parents=True)
    (d / f"tA.EUR.{QF.REGION}.fit.rds").write_bytes(b"s")
    for qtl_arm in ("QTL_legacy", "QTL_A3"):
        fake = Fake()
        r = M.make_runner(qtl_arm, qc=qc, repo=REPO_ROOT, rj=RJ, profile=PROFILE, gwas_fit_override=d, run=fake)
        argv, _ = _call(r, qtl_arm, tmp_path)
        got = fake.calls[0][0]
        i = argv.index("--gwas-fit") + 1
        assert [k for k, (x, y) in enumerate(zip(argv, got)) if x != y] == [i]
        assert got[i] == str(d / f"tA.EUR.{QF.REGION}.fit.rds")
    fake = Fake()
    r = M.make_runner("QTL_legacy", qc=qc, repo=REPO_ROOT, rj=RJ, profile=PROFILE, run=fake)
    argv, _ = _call(r, "QTL_legacy", tmp_path)
    assert fake.calls[0][0] == argv                     # no override unless given
    outside = tmp_path / "outside"
    outside.mkdir()
    with pytest.raises(ValueError):
        M.make_runner("QTL_legacy", qc=qc, repo=REPO_ROOT, rj=RJ, profile=PROFILE, gwas_fit_override=outside)
    with pytest.raises(ValueError):
        M.make_runner("QTL_A3", qc=qc, repo=REPO_ROOT, rj=RJ, profile=PROFILE, standins=outside)
    esc = qc / "standin_F2" / "esc"
    esc.mkdir()
    (esc / f"tA.EUR.{QF.REGION}.fit.rds").symlink_to(outside)
    fake = Fake()
    r = M.make_runner("QTL_legacy", qc=qc, repo=REPO_ROOT, rj=RJ, profile=PROFILE, gwas_fit_override=esc, run=fake)
    with pytest.raises(ValueError):
        _call(r, "QTL_legacy", tmp_path)
    assert fake.calls == []


# ---- T-B8: tripwire, armed check, write guard ------------------------------------------------------------------------
def _group(tmp_path, w3e, monkeypatch, fake, qtl_arm="QTL_A3", **kw):
    root = _copy(w3e, tmp_path / "root")
    monkeypatch.chdir(root)
    qc = _runner_qc(tmp_path)
    out = qc / "rows" / qtl_arm / "g"
    return qc, (lambda: M.measure_group(qtl_arm, QF.REGION, "eqtl", QF.QTD, out, qc=qc, repo=root, rj=RJ,
                                         profile=PROFILE, run=fake, **kw))


@pytest.mark.parametrize("status", ["success", "no_qtl_cs", "no_gwas_cs", "coloc_susie_error", "qtl_susie_failed"])
def test_tb8_fit_status_aborts(tmp_path, w3e, monkeypatch, status):
    fake = Fake(rc=0, status=status, message="x")
    qc, go = _group(tmp_path, w3e, monkeypatch, fake)
    with pytest.raises(SystemExit) as e:
        go()
    assert e.value.code == 3 and (qc / "ABORT").exists() and len(fake.calls) == 1


@pytest.mark.parametrize("rc, lines", [(0, "R4_STOP_INSTALLED coloc::runsusie\n"), (0, f"{QTL_ARMED}\n"),
                                       (97, "R4_STOP_INSTALLED coloc::runsusie\n"), (97, f"{QTL_ARMED}\n"),
                                       (1, ""), (1, f"{QTL_ARMED}\n"), (0, "")],
                         ids=["rc0_no_armed", "rc0_no_installed", "rc97_no_armed", "rc97_no_installed", "rc1_none",
                              "rc1_no_installed", "rc0_none"])
def test_tb8_missing_armed_or_installed_line_aborts(tmp_path, w3e, monkeypatch, rc, lines):
    fake = Fake(rc=rc, lines=lines)
    qc, go = _group(tmp_path, w3e, monkeypatch, fake)
    with pytest.raises(SystemExit) as e:
        go()
    assert e.value.code == 3 and (qc / "ABORT").exists()


@pytest.mark.parametrize("rc", [98, 2, 137, -9])
def test_tb8_other_rc_aborts(tmp_path, w3e, monkeypatch, rc):
    fake = Fake(rc=rc)
    qc, go = _group(tmp_path, w3e, monkeypatch, fake)
    with pytest.raises(SystemExit) as e:
        go()
    assert e.value.code == 3 and (qc / "ABORT").exists()


def test_tb8_rc97_without_marker_aborts(tmp_path, w3e, monkeypatch):
    fake = Fake(rc=97, marker=False)
    qc, go = _group(tmp_path, w3e, monkeypatch, fake)
    with pytest.raises(SystemExit):
        go()
    assert (qc / "ABORT").exists()


def test_tb8_rc1_with_both_lines_is_hard_fail(tmp_path, w3e, monkeypatch):
    fake = Fake(rc=1, stderr_extra="Error: something pre-fit\n")
    qc, go = _group(tmp_path, w3e, monkeypatch, fake)
    rows = go()
    assert not (qc / "ABORT").exists() and len(rows) == 4
    assert {(r["outcome"], r["reason"]) for r in rows} == {("hard_fail", "rc=1")}


def test_tb8_ld_join_fatal_rows(tmp_path, w3e, monkeypatch):
    fake = Fake(rc=1, stderr_extra="Error: [run_qtl_coloc] LD_JOIN_FATAL reason=panel_bridge_below_threshold x\n")
    qc, go = _group(tmp_path, w3e, monkeypatch, fake)
    rows = go()
    assert {(r["outcome"], r["reason"]) for r in rows} == \
        {("ld_join_fatal:panel_bridge_below_threshold", "panel_bridge_below_threshold")}
    fake = Fake(rc=1, stderr_extra="Error: [run_qtl_coloc] LD_JOIN_FATAL reason=use_identity_under_gate x\n")
    qc, go = _group(tmp_path / "b", w3e, monkeypatch, fake)
    assert {(r["outcome"], r["reason"]) for r in go()} == {("hard_fail", "use_identity_under_gate")}


def test_tb8_reached_runsusie_rows(tmp_path, w3e, monkeypatch):
    fake = Fake(rc=97)
    qc, go = _group(tmp_path, w3e, monkeypatch, fake)
    rows = go()
    assert {(r["outcome"], r["reason"]) for r in rows} == {("reached_runsusie", "runsusie")}
    got = list(csv.DictReader(open(qc / "rows/QTL_A3/g/rows.tsv"), delimiter="\t"))
    assert [r["qtl_row_id"] for r in got] == sorted(r[0] for r in QF.manifest_rows())
    assert {r["message"] for r in got} == {'{"n_snps": 77}'}


def test_tb8_present_abort_stops_before_the_first_row(tmp_path, w3e, monkeypatch):
    fake = Fake()
    qc, go = _group(tmp_path, w3e, monkeypatch, fake)
    (qc / "ABORT").write_text("earlier\n")
    with pytest.raises(SystemExit) as e:
        go()
    assert e.value.code == 3 and fake.calls == []


def test_tb8_input_verification_runs_before_any_row(tmp_path, w3e, monkeypatch):
    fake = Fake()
    qc, go = _group(tmp_path, w3e, monkeypatch, fake)
    panel = Path(paths.panel_path("A3_1kg", QF.REGION, "EUR"))
    panel.write_bytes(panel.read_bytes() + b"x")
    from ta_r4.verify_inputs import InputIntegrityError
    with pytest.raises(InputIntegrityError):
        go()
    assert fake.calls == []


@pytest.mark.parametrize("where", ["odir", "tmpdir", "out", "odir_fits", "tmpdir_coloc"])
def test_tb8_write_guard(tmp_path, w3e, monkeypatch, where):
    fake = Fake()
    bad = {"odir": "data/r4/results/QTL_A3/qtl", "tmpdir": "data/r4/results/tmp",
           "out": "data/r4/results/QTL_A3/rows", "odir_fits": paths.result_dirs("fits")[0],
           "tmpdir_coloc": paths.result_dirs("coloc")[-1]}[where]
    root = _copy(w3e, tmp_path / "root")
    monkeypatch.chdir(root)
    listing = lambda: sorted(str(p.relative_to(root)) for p in (root / "data/r4/results").rglob("*"))
    before = listing()
    qc = _runner_qc(tmp_path)
    kw = {"odir": qc / "d", "tmpdir": qc / "t"}
    out = qc / "rows" / "g"
    if where.startswith("odir"):
        kw["odir"] = bad
    elif where.startswith("tmpdir"):
        kw["tmpdir"] = bad
    else:
        out = bad
    with pytest.raises(ValueError):
        M.measure_group("QTL_A3", QF.REGION, "eqtl", QF.QTD, out, qc=qc, repo=root, rj=RJ, profile=PROFILE, run=fake,
                        **kw)
    assert fake.calls == []
    assert listing() == before          # nothing created under the fixture's results tree


@pytest.mark.parametrize("p", ["data/r4/results/QTL_A3/qtl", "data/r4/results", "abs_real_results",
                               "abs_real_fits", "relative_dotdot"])
def test_tb8_write_guard_refuses_the_real_results_tree_from_any_cwd(tmp_path, monkeypatch, p):
    """Pure check (no measure_group, so a broken guard cannot write): the real repo's results tree is refused even
    when repo / cwd are a fixture root."""
    monkeypatch.chdir(tmp_path)
    v = {"abs_real_results": str(REPO_ROOT / "data/r4/results/QTL_A3/qtl"),
         "abs_real_fits": str(REPO_ROOT / paths.result_dirs("fits")[0]),
         "relative_dotdot": "data/r4/tmp/../results/x"}.get(p, p)
    with pytest.raises(ValueError):
        M.write_guard(v, repo=tmp_path)
    M.write_guard(tmp_path / "qc" / "rows", repo=tmp_path)            # a scratch path passes
    M.write_guard(str(REPO_ROOT / M.QC_DEFAULT / "rows"), repo=tmp_path)


def test_tb8_runner_output_guard(tmp_path, monkeypatch):
    """Run from a scratch cwd (subprocess cwd too), so a broken guard can only ever write under tmp_path."""
    monkeypatch.chdir(tmp_path)
    qc = _runner_qc(tmp_path)
    fake = Fake()
    r = M.make_runner("QTL_legacy", qc=qc, repo=REPO_ROOT, rj=RJ, profile=PROFILE, run=fake, cwd=tmp_path)
    argv = G.qtl_command("QTL_legacy", QP.branch_row(), "data/r4/results/QTL_legacy/qtl/x.qtl.json", 1.0)
    with pytest.raises(ValueError):
        r(argv, capture_output=True, text=True)
    assert fake.calls == [] and not (tmp_path / "data/r4/results").exists()


# ---- T-B9: classify, summary, static checks, S, fallback --------------------------------------------------------------
@pytest.mark.parametrize("message, reason", [
    ("QTL sumstats file is empty", "empty_qtl"), ("Cannot extract SNP names from GWAS fit", "gwas_unnamed"),
    ("Only 49 overlapping SNPs (need >= 50)", "fit_qtl_overlap"),
    ("LD matrix has no row/col names and no variants metadata", "ld_unnamed_variants"),
    ("LD rownames length 199 != nrow 200", "ld_rownames_length"), ("LD matrix has no row/col names", "ld_unnamed"),
    ("LD .rds has unexpected class: character", "ld_class"),
    ("Only 49 SNPs after LD intersection (need >= 50)", "ld_overlap")])
def test_tb9_classify_too_few_snps_messages(message, reason):
    rec = {"rc": 0, "marker": None, "ld_join_fatal": None,
           "out_bytes": json.dumps({"status": "too_few_snps", "message": message}).encode()}
    assert M.classify(rec, None) == ("too_few_snps", reason)


@pytest.mark.parametrize("doc", [{"status": "too_few_snps", "message": "Only 3 variants nobody wrote"},
                                 {"status": "something_new", "message": "x"}])
def test_tb9_classify_unknown_message_is_an_error(doc):
    rec = {"rc": 0, "marker": None, "ld_join_fatal": None, "out_bytes": json.dumps(doc).encode()}
    with pytest.raises(ValueError):
        M.classify(rec, None)


def _rows(ids, arms=tuple(G.QTL_ARMS)):
    out = []
    for a in arms:
        for i, rid in enumerate(ids):
            o, r, m = [("too_few_snps", "empty_qtl", "QTL sumstats file is empty"),
                       ("too_few_snps", "fit_qtl_overlap", "Only 12 overlapping SNPs (need >= 50)"),
                       ("reached_runsusie", "runsusie", '{"n_snps": 80}'),
                       ("qtl_dataset_invalid", "The variable MAF has NA values", "The variable MAF has NA values"),
                       ("hard_fail", "use_identity_under_gate", "x")][i % 5]
            out.append({"qtl_arm": a, "arm_stage": M.arm_stage(a), "qtl_row_id": rid, "region_safe": "R",
                        "outcome": o, "reason": r, "message": m, "rc": "0"})
    return out


def test_tb9_summarise_counts_totals_and_exact_bound_lines():
    ids = [f"R__EUR__t__eqtl__T__f{i}" for i in range(12)]
    text = M.summarise(_rows(ids), ids, mode="full", meta={"measured_at": "abc"})
    lines = text.splitlines()
    tot = {l.split()[2]: int(l.split()[3]) for l in lines if l.startswith("# total")}
    assert tot == {a: 12 for a in G.QTL_ARMS}
    assert [l for l in lines if l.startswith("# mode")] == ["# mode full"]
    rows = [l.split("\t") for l in lines if l and not l.startswith("#")]
    assert rows[0] == ["qtl_arm", "arm_stage", "outcome", "reason", "n_rows"]
    got = {(r[0], r[1], r[2], r[3]): int(r[4]) for r in rows[1:]}
    assert got[("QTL_A3", "production", "too_few_snps", "empty_qtl")] == 3
    assert got[("QTL_legacy", "repro", "reached_runsusie", "runsusie")] == 2
    assert {r[1] for r in rows[1:] if r[0] == "QTL_legacy"} == {"repro"}
    assert {r[1] for r in rows[1:] if r[0] != "QTL_legacy"} == {"production"}
    for a in G.QTL_ARMS:
        assert sum(n for k, n in got.items() if k[0] == a) == 12
    exact = [l for l in lines if l.startswith("# exact")]
    bound = [l for l in lines if l.startswith("# bound")]
    assert exact and "too_few_snps/empty_qtl" in exact[0].split() and "reached_runsusie/runsusie" not in exact[0]
    assert bound and "reached_runsusie/runsusie" in bound[0]


@pytest.mark.parametrize("bad", ["duplicate", "missing", "extra", "unknown_message", "unknown_outcome", "stage"])
def test_tb9_summarise_refuses(bad):
    ids = [f"R__EUR__t__eqtl__T__f{i}" for i in range(10)]
    rows = _rows(ids)
    if bad == "duplicate":
        rows.append(dict(rows[0]))
    elif bad == "missing":
        rows.pop(0)
    elif bad == "extra":
        rows.append({**rows[0], "qtl_row_id": "X__EUR__t__eqtl__T__z"})
    elif bad == "unknown_message":
        rows[0] = {**rows[0], "message": "QTL file looked odd"}
    elif bad == "unknown_outcome":
        rows[0] = {**rows[0], "outcome": "qtl_susie_failed"}
    else:
        rows[0] = {**rows[0], "arm_stage": "repro"}
    with pytest.raises(ValueError):
        M.summarise(rows, ids, mode="full")


def test_tb9_static_empty_qtl(branches):
    for name, want in (("empty_qtl", True), ("overlap_49", False), ("tb2_reaches_runsusie", False)):
        b = branches.get(name)
        row = b["row"]
        assert M.static_empty_qtl([row], repo=b["root"]) == ({row["qtl_row_id"]} if want else set()), name
        if want:
            assert b["real"]["cls"] == ("too_few_snps", "empty_qtl")


def test_tb9_static_gwas_unnamed(branches):
    b = branches.get("gwas_early_exit")
    fa, row = G.fit_arm(b["qtl_arm"]), b["row"]
    early = str(b["root"] / paths.fit_rds(fa, row["trait"], "EUR", row["region_safe"]))
    real = str(branches.get("overlap_49")["root"] / paths.fit_rds(fa, row["trait"], "EUR", row["region_safe"]))
    si = M.standin_path(branches.get("overlap_49")["root"] / "qc_names", fa, row["trait"], row["region_safe"])
    assert M.static_gwas_unnamed([early, real, si], rscript=RS) == {early: True, real: False, si: False}
    assert b["real"]["cls"] == ("too_few_snps", "gwas_unnamed")


@pytest.mark.parametrize("name", sorted(QP.BRANCHES))
def test_tb9_static_panel_checks(branches, name):
    b = branches.get(name)
    got = M.static_panel_checks(b["qtl_arm"], b["row"]["region_safe"], rscript=RS, repo=b["root"])
    assert got == QP.PANEL_BRANCH.get(name, "ok"), (name, got)
    outcome, reason = b["real"]["cls"]
    if reason not in M.PRE_PANEL_REASONS and got != "ok":   # a row that reached the panel exits there
        assert reason == got.split(":", 1)[1] and outcome.startswith(got.split(":", 1)[0]), (name, b["real"]["cls"])


def _measured_set(branches):
    rows, static = [], {"empty_qtl": set(), "gwas_unnamed": set(), "panel": {}}
    for name in sorted(QP.BRANCHES):
        b = branches.get(name)
        rid = f"{name}__EUR__tA__eqtl__T__f"
        o, r = b["real"]["cls"]
        rows.append({"qtl_arm": b["qtl_arm"], "arm_stage": M.arm_stage(b["qtl_arm"]), "qtl_row_id": rid,
                     "region_safe": name, "outcome": o, "reason": r, "message": "", "rc": str(b["real"]["record"]["rc"])})
        if M.static_empty_qtl([b["row"]], repo=b["root"]):
            static["empty_qtl"].add(rid)
        row = b["row"]
        fit = str(b["root"] / paths.fit_rds(G.fit_arm(b["qtl_arm"]), row["trait"], "EUR", row["region_safe"]))
        if M.static_gwas_unnamed([fit], rscript=RS)[fit]:
            static["gwas_unnamed"].add((b["qtl_arm"], rid))
        static["panel"][(b["qtl_arm"], name)] = M.static_panel_checks(b["qtl_arm"], row["region_safe"], rscript=RS,
                                                                       repo=b["root"])
    return rows, static


def test_tb9_check_S_passes_and_skips_rows_that_exited_before_the_panel(branches):
    rows, static = _measured_set(branches)
    by = {r["region_safe"]: r for r in rows}
    assert static["panel"][("QTL_legacy", "overlap_49_unexpected_class")] == "too_few_snps:ld_class"
    assert static["panel"][("QTL_A3", "overlap_49_gated_identity")] == "hard_fail:use_identity_under_gate"
    assert by["overlap_49_unexpected_class"]["reason"] == by["overlap_49_gated_identity"]["reason"] == "fit_qtl_overlap"
    assert M.check_S(rows, static) == []


@pytest.mark.parametrize("bad", ["other_reason_in_failing_region", "panel_reason_in_ok_region", "empty_not_static",
                                 "unnamed_not_static"])
def test_tb9_check_S_fails_on_a_mismatch(branches, bad):
    rows, static = _measured_set(branches)
    rows = [dict(r) for r in rows]
    by = {r["region_safe"]: r for r in rows}
    if bad == "other_reason_in_failing_region":
        by["ld_unexpected_class"].update(reason="ld_overlap")
    elif bad == "panel_reason_in_ok_region":
        by["offgate_ld_overlap_49"].update(reason="ld_class")
    elif bad == "empty_not_static":
        static["empty_qtl"] = set()
    else:
        static["gwas_unnamed"] = set()
    assert M.check_S(rows, static)


def test_tb9_summarise_fallback(branches):
    rows, static = _measured_set(branches)
    base = [{k: r[k] for k in ("qtl_arm", "qtl_row_id", "region_safe")} for r in rows]
    fb = {r["region_safe"]: r for r in M.summarise_fallback(base, static)}
    assert (fb["empty_qtl"]["outcome"], fb["empty_qtl"]["reason"]) == ("too_few_snps", "empty_qtl")
    assert (fb["gwas_early_exit"]["outcome"], fb["gwas_early_exit"]["reason"]) == ("too_few_snps", "gwas_unnamed")
    assert (fb["overlap_49_unexpected_class"]["outcome"], fb["overlap_49_unexpected_class"]["reason"]) == \
        ("too_few_snps", "fit_qtl_overlap_or_ld_class")
    assert (fb["overlap_49_gated_identity"]["outcome"], fb["overlap_49_gated_identity"]["reason"]) == \
        ("too_few_snps_or_hard_fail", "fit_qtl_overlap_or_use_identity_under_gate")
    for name in ("overlap_49", "overlap_50", "maf_na", "tb2_reaches_runsusie", "offgate_ld_overlap_49",
                 "gated_bridge_below_floor"):
        assert fb[name]["outcome"] == "not_measured", (name, fb[name])
    assert not [r for r in fb.values() if r["reason"] in M.PANEL_REASONS or r["outcome"] == "hard_fail"]
    assert {r["outcome"] for r in fb.values()} <= {"too_few_snps", "too_few_snps_or_hard_fail", "not_measured"}
    ids = [r["qtl_row_id"] for r in rows]
    full = []
    for a in G.QTL_ARMS:  # every arm carries every id (summarise's coverage rule)
        sub = M.summarise_fallback([{**r, "qtl_arm": a} for r in base], {**static, "panel": {
            (a, k[1]): v for k, v in static["panel"].items()}})
        full += sub
    text = M.summarise(full, ids, mode="fallback")
    assert "# mode fallback" in text.splitlines()
    assert [l for l in text.splitlines() if l.startswith("# exact")]
    assert [l for l in text.splitlines() if l.startswith("# bound")]


# ---- T-B10: comparators ----------------------------------------------------------------------------------------------
def test_tb10_compare_names():
    a = ["rs1", "rs2", "1:300", "rs4"]
    assert M.compare_names(a, a + ["null"]) == "PASS"
    assert M.compare_names(a[1:], a) == "FAIL"
    assert M.compare_names([a[1], a[0]] + a[2:], a) == "FAIL"
    assert M.compare_names(["rs9"] + a[1:], a) == "FAIL"


def _doc_bytes(**over):
    d = {"qtl_row_id": "r", "argv": ["Rscript", G.QTL_SCRIPT, "--gwas-fit", "a.rds"], "status": "too_few_snps",
         "message": "Only 12 overlapping SNPs (need >= 50)", "n_snps_overlap": 0, "method": "none"}
    d.update(over)
    return json.dumps(d, indent=1).encode()


def test_tb10_compare_docs():
    a = {"outcome": "too_few_snps", "reason": "fit_qtl_overlap", "json": _doc_bytes()}
    b = {**a, "json": _doc_bytes(argv=["Rscript", G.QTL_SCRIPT, "--gwas-fit", "b/other.rds"])}
    assert M.compare_docs(a, b) == "PASS"
    raw = bytearray(a["json"])
    i = raw.index(b"12 overlapping")
    raw[i] = ord("3")
    assert M.compare_docs(a, {**a, "json": bytes(raw)}) == "FAIL"
    raw = bytearray(a["json"])
    raw[raw.index(b'"method"') - 2] = ord("\t")   # a whitespace byte outside argv
    assert M.compare_docs(a, {**a, "json": bytes(raw)}) == "FAIL"
    assert M.compare_docs(a, {**a, "reason": "ld_overlap"}) == "FAIL"
    assert M.compare_docs({**a, "json": None}, {**a, "json": None}) == "PASS"


def _git(repo, *args):
    p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return p.stdout.strip()


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def prov_repo(tmp_path_factory):
    """A small git repo holding every named provenance source of one repro_routeL key (LEGACY_SCRIPT), the fit JSON
    (policy_hash = the R digest rule), its receipt and a named fit RDS."""
    repo = tmp_path_factory.mktemp("prov") / "repo"
    arm, trait, reg = "repro_routeL", "bmi", "FIX_1"
    files = {LEGACY_SCRIPT: "# legacy script stand-in\n", "config/susie_policy.yaml": "L: 10\nmax_iter: 100\n",
             "data/processed/sumstats_harmonized/bmi.EUR.tsv.bgz": "ss\n", "data/r4/ld/variants_legacy/FIX_1.tsv": "c\n",
             "data/r4/ld/legacy_repro/EUR/FIX_1.rds": "panel\n",
             paths.regions_csv(): "region_id,ancestry,chr,start,end\nFIX_1,EUR,1,1,2\nOTHER,EUR,1,3,4\n"}
    for rel, txt in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(txt)
    man = repo / paths.MAN
    man.mkdir(parents=True)
    (man / "legacy_code_sha256.tsv").write_text(f"ref\trel_path\tsha256\n3dd76df\t{LEGACY_SCRIPT}\t"
                                                f"{_sha(repo / LEGACY_SCRIPT)}\n")
    ss, cat, pan = "data/processed/sumstats_harmonized/bmi.EUR.tsv.bgz", "data/r4/ld/variants_legacy/FIX_1.tsv", \
        "data/r4/ld/legacy_repro/EUR/FIX_1.rds"
    (man / "sumstats_r4_sha256.tsv").write_text(f"path\tsha256\n{ss}\t{_sha(repo / ss)}\n")
    (man / "catalogs_sha256.tsv").write_text(f"route\tregion_safe\trel_path\tsha256\nlegacy\tFIX_1\t{cat}\t"
                                             f"{_sha(repo / cat)}\n")
    (repo / paths.panel_manifest_path(arm, "EUR")).write_text(f"ancestry\tregion_safe\tpath\tsha256\nEUR\tFIX_1\t{pan}\t"
                                                              f"{_sha(repo / pan)}\n")
    _git(repo, "init", "-q")
    _git(repo, "add", "-A")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "fixture")
    sha = _git(repo, "rev-parse", "HEAD")
    pol = repo / "config/susie_policy.yaml"
    d = QP.run([RS, "-e", f'cat(digest::digest(yaml::read_yaml("{pol}"), algo = "sha1"))'], repo, QP.clean_env(RS))
    assert d.returncode == 0, d.stderr
    fdir = repo / "fits"
    fdir.mkdir()
    fj, rc, rds = fdir / "fit.json", fdir / "fit.ld_receipt.json", fdir / "fit.fit.rds"
    fj.write_text(json.dumps({"sumstats": ss, "variant_catalog_path": cat, "ld_matrix": pan,
                              "policy_hash": d.stdout.strip()}))
    rc.write_text(json.dumps({"git_sha": sha, "declared": pan, "sha256": _sha(repo / pan),
                              "policy_sha256": _sha(pol), "stage": "repro"}))
    w = QP.run([RS, "-e", f'saveRDS(structure(list(alpha = matrix(0, 1, 2, dimnames = list(NULL, c("rs1", "rs2"))), '
                          f'pip = c(rs1 = 0, rs2 = 0)), class = "susie"), "{rds}")'], repo, QP.clean_env(RS))
    assert w.returncode == 0, w.stderr
    return {"repo": repo, "arm": arm, "trait": trait, "region": reg, "fit_json": fj, "receipt": rc, "rds": rds,
            "policy": pol, "digest": d.stdout.strip()}


def _comp(p, **over):
    kw = dict(repo=p["repo"], rscript=RS, fit_json=p["fit_json"], receipt=p["receipt"], fit_rds=p["rds"])
    kw.update(over)
    return M.comparability(p["arm"], p["trait"], p["region"], **kw)


def test_tb10_comparability_true_on_matching_named_sources(prov_repo):
    got = _comp(prov_repo)
    assert got["comparable"] is True and got["why"] == "", got
    assert prov_repo["digest"] in got["detail"]


def test_tb10_comparability_policy_value_changed(prov_repo, tmp_path):
    pol = prov_repo["policy"]
    old = pol.read_bytes()
    try:
        pol.write_text("L: 10\nmax_iter: 200\n")
        got = _comp(prov_repo)
    finally:
        pol.write_bytes(old)
    assert got["comparable"] is False and got["why"] == "NOT_COMPARABLE:policy", got


def test_tb10_comparability_digest_rule_is_the_scripts_not_git_hash_object(prov_repo, tmp_path):
    fj = tmp_path / "fit.json"
    d = json.loads(prov_repo["fit_json"].read_text())
    blob = _git(prov_repo["repo"], "hash-object", str(prov_repo["policy"]))
    assert blob != prov_repo["digest"]
    fj.write_text(json.dumps({**d, "policy_hash": blob}))
    got = _comp(prov_repo, fit_json=fj)
    assert got["why"] == "NOT_COMPARABLE:policy", got


@pytest.mark.parametrize("case, why", [("no_names", "no_names"), ("no_provenance", "no_provenance"),
                                       ("script", "script_sha"), ("inputs", "inputs"), ("regions", "regions_csv")])
def test_tb10_comparability_not_comparable(prov_repo, tmp_path, case, why):
    p = prov_repo
    over = {}
    restore = []
    if case == "no_names":
        rds = tmp_path / "early.rds"
        assert QP.run([RS, "-e", f'saveRDS(list(status = "too_many_variants"), "{rds}")'], tmp_path,
                      QP.clean_env(RS)).returncode == 0
        over["fit_rds"] = rds
    elif case == "no_provenance":
        r = tmp_path / "r.json"
        r.write_text(json.dumps({**json.loads(p["receipt"].read_text()), "git_sha": "0" * 40}))
        over["receipt"] = r
    else:
        f = p["repo"] / {"script": LEGACY_SCRIPT, "inputs": "data/r4/ld/variants_legacy/FIX_1.tsv",
                         "regions": paths.regions_csv()}[case]
        restore.append((f, f.read_bytes()))
        f.write_text(f.read_text().replace("FIX_1,EUR,1,1,2", "FIX_1,EUR,1,1,3") if case == "regions" else "changed\n")
        if case == "regions":
            _git(p["repo"], "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-am", "regions edit")
    try:
        got = _comp(p, **over)
    finally:
        for f, b in restore:
            f.write_bytes(b)
        if case == "regions":
            _git(p["repo"], "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-am", "regions restore")
    assert got["comparable"] is False and got["why"] == f"NOT_COMPARABLE:{why}", got


# ---- canary (Task 3 step 1b) on fixtures ------------------------------------------------------------------------------
def test_canary_on_fixtures(tmp_path):
    repo = QP.fake_repo(tmp_path / "repo")
    qc = repo / M.QC_DEFAULT
    fx = qc / "canary" / "fixtures"
    for d in ("current", "legacy"):
        (fx / d).mkdir(parents=True)
    QP.build_rss(fx / "current", "current")
    QP.build_rss(fx / "legacy", "legacy")
    QP.build_qtl(fx / "qtl")
    rows = M.canary(qc, repo=repo, rj=RJ, profile=PROFILE, fixtures=fx, trait=QP.TRAIT, region=QP.REGION,
                    qtl_row=QP.qtl_row())
    assert {r["case"]: r["result"] for r in rows} == {c: "PASS" for c in
                                                       ("current_97", "legacy_97", "runsusie_97", "mismatch_98")}, rows
    got = list(csv.DictReader(open(qc / "canary_15_9c.tsv"), delimiter="\t"))
    assert [r["case"] for r in got] == ["current_97", "legacy_97", "runsusie_97", "mismatch_98"]
    assert all(r["argv"] for r in got) and not (qc / "ABORT").exists()
    assert {r["case"]: r["rc"] for r in got} == {"current_97": "97", "legacy_97": "97", "runsusie_97": "97",
                                                 "mismatch_98": "98"}
