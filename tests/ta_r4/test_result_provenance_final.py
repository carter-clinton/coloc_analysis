"""15.9d F3 (FINAL binding): FINAL refuses any result file without a successful done record, written after the
lock by a job whose exec sha descends from it, whose guard record is intact and whose sha256 matches the file now
(T-F3f..T-F3l). DRAFT prints the problems and writes its tables. Fixture repos under tmp_path only."""
from __future__ import annotations

import builtins
import io
import json
import os
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from ta_r4 import commands
from ta_r4 import run_aggregation as RA
from ta_r4.r4_lock_gate import LOCK_RECORD_REL

from .fixtures.final_inputs import PROVENANCE_JOB, write_provenance_records
from .fixtures.make_fixture_repo import git
from .test_run_aggregation import TABLES, _fake_guard, _fake_purity, _run, build_tree, final_repo

SIM = "data/r4/results/sim/CUR0.H3_r2_0.6.gen_1kg.tsv"
RDS = "data/r4/results/A3_1kg/fine_mapping/susie/asthma.EUR.CUR0.fit.rds"
LEG = "data/r4/results/QTL_legacy"


def _rd(repo):
    return Path(repo) / commands.GUARD_RECORD_DIR


def _rec(repo, top, kind="done"):
    return _rd(repo) / f"{PROVENANCE_JOB}.fixture_results.{top}.{'done.json' if kind == 'done' else 'json'}"


def _edit(path, **kw):
    d = json.loads(path.read_text())
    d.update(kw)
    path.write_text(json.dumps(d, indent=2, sort_keys=True) + "\n")


def _written(out):
    return sorted(p.name for p in out.iterdir()) if out.exists() else []


def test_tf3f_clean_final_fixture_writes_its_tables(tmp_path, capsys):
    repo = final_repo(tmp_path)
    out = tmp_path / "out"
    assert _run(repo, out) == 0, capsys.readouterr().err[-3000:]
    assert _written(out) == sorted(f"{t}.tsv" for t in TABLES)
    assert "provenance" not in capsys.readouterr().err


def _pre_lock_sha(repo):
    lock = json.loads((repo / LOCK_RECORD_REL).read_text())["lock_sha"]
    return git(repo, "rev-parse", f"{lock}~1")


def _break(repo, case):
    """Apply one provenance break to a final_repo fixture; return the result path the refusal must name."""
    if case == "pre_lock_lock_sha":
        _edit(_rec(repo, "sim"), lock_sha=_pre_lock_sha(repo))
        return SIM
    if case == "exec_sha_not_after_the_lock":
        _edit(_rec(repo, "sim"), exec_sha=_pre_lock_sha(repo))
        return SIM
    if case == "missing_record":
        _rec(repo, "sim").unlink()
        _rec(repo, "sim", "guard").unlink()
        return SIM
    if case == "failed_job":
        _rec(repo, "sim").unlink()  # the guard ran, the job failed before its done step
        return SIM
    if case == "status_not_success":
        _edit(_rec(repo, "sim"), status="failed")
        return SIM
    if case == "byte_changed":
        with open(repo / RDS, "ab") as fh:
            fh.write(b"\x00")
        return RDS
    if case == "guard_deleted":
        _rec(repo, "sim", "guard").unlink()
        return SIM
    if case == "guard_changed":
        _edit(_rec(repo, "sim", "guard"), host="elsewhere")
        return SIM
    if case == "repro_record_for_a_production_result":
        _edit(_rec(repo, "sim"), stage="repro")
        return SIM
    raise ValueError(case)


CASES = ["pre_lock_lock_sha", "exec_sha_not_after_the_lock", "missing_record", "failed_job", "status_not_success",
         "byte_changed", "guard_deleted", "guard_changed", "repro_record_for_a_production_result"]


@pytest.mark.parametrize("case", CASES)
def test_tf3g_final_refuses_and_tf3h_draft_lists_a_provenance_break(tmp_path, capsys, case):
    repo = final_repo(tmp_path)
    assert _rec(repo, "sim").is_file() and _rec(repo, "sim", "guard").is_file()
    name = _break(repo, case)
    out = tmp_path / "out"
    assert _run(repo, out) == 3
    assert _written(out) == []
    err = capsys.readouterr().err
    assert name in err and "FINAL refused" in err, err[-3000:]
    # T-F3h: DRAFT on the same broken fixture prints the problem and writes its tables
    assert _run(repo, out, draft=True) == 0
    assert name in capsys.readouterr().err
    assert _written(out) == sorted(f"{t}.tsv" for t in TABLES)


def test_tf3i_final_result_files_are_the_results_final_opens(tmp_path, monkeypatch):
    repo = final_repo(tmp_path)
    res = (repo / "data/r4/results").resolve()
    reads = set()

    def note(p):
        try:
            q = Path(os.fspath(p))
        except TypeError:
            return
        q = (q if q.is_absolute() else Path.cwd() / q).resolve()
        if q.is_relative_to(res):
            reads.add(str(q.relative_to(repo.resolve())))

    _open, _popen, _rt, _rb, _rcsv = builtins.open, Path.open, Path.read_text, Path.read_bytes, pd.read_csv

    def w_open(f, mode="r", *a, **k):
        if isinstance(f, (str, bytes, os.PathLike)) and "r" in mode and "+" not in mode:
            note(f)
        return _open(f, mode, *a, **k)

    def w_popen(self, mode="r", *a, **k):
        if "r" in mode and "+" not in mode:
            note(self)
        return _popen(self, mode, *a, **k)

    def w_rt(self, *a, **k):
        note(self)
        return _rt(self, *a, **k)

    def w_rb(self, *a, **k):
        note(self)
        return _rb(self, *a, **k)

    def w_rcsv(f, *a, **k):
        if isinstance(f, (str, os.PathLike)):
            note(f)
        return _rcsv(f, *a, **k)

    def purity(repo_, fit_rds, panel_rds, allow_absent, **kw):
        note(fit_rds)
        note(panel_rds)
        return _fake_purity(repo_, fit_rds, panel_rds, allow_absent, **kw)

    want = set(RA.final_result_files(repo))
    seen = {}
    real = RA._provenance_problems

    def no_hashing(repo_, files):  # FINAL's own hashing of `files` is not a read of the results it uses
        seen["files"] = sorted(files)
        return []

    monkeypatch.setattr(RA, "_provenance_problems", no_hashing)
    for obj, name, fn in ((builtins, "open", w_open), (io, "open", w_open), (Path, "open", w_popen),
                          (Path, "read_text", w_rt), (Path, "read_bytes", w_rb), (pd, "read_csv", w_rcsv)):
        monkeypatch.setattr(obj, name, fn)
    rc = RA.run_aggregation(repo, tmp_path / "out", guard_runner=_fake_guard, purity_runner=purity)
    monkeypatch.undo()
    assert rc == 0
    assert seen["files"] == sorted(want)
    assert want == reads, (sorted(want - reads), sorted(reads - want))
    assert real(repo, sorted(want)) == []
    assert {Path(p).parts[3] for p in want} >= {"A3_1kg", "A2_identity", "A1_EUR", "QTL_A3", "QTL_legacy", "sim"}


def test_tf3k_qtl_legacy_needs_its_repro_done_record_written_by_the_real_done_step(tmp_path, capsys):
    repo = final_repo(tmp_path, provenance_skip=("QTL_legacy",))
    recs = [json.loads(p.read_text()) for p in _rd(repo).glob("*.done.json")]
    assert recs and not [r for r in recs for o in r["outputs"] if o["path"].startswith(f"{LEG}/")]
    out = tmp_path / "out"
    assert _run(repo, out) == 3
    err = capsys.readouterr().err
    assert f"{LEG}/qtl_tiers.tsv" in err and "FINAL refused" in err, err[-3000:]
    assert _written(out) == []
    for rel in ("qtl_coloc_summary_tierable.tsv", "gwas_coloc_for_tiers.tsv", "qtl_tiers_sweep.tsv"):
        if not (repo / LEG / rel).exists():  # outputs of the two jobs that FINAL does not read
            (repo / LEG / rel).write_text("fixture\n")
    jobs = (("r4_qtl_aggregate", ["qtl_coloc_summary.tsv", "qtl_coloc_summary_tierable.tsv"]),
            ("r4_qtl_tiers", ["gwas_coloc_for_tiers.tsv", "qtl_tiers.tsv", "qtl_tiers_sweep.tsv"]))
    for rule, outs in jobs:
        argv = commands.done_command("repro", commands.job_label(rule, {"qtl_arm": "QTL_legacy"}),
                                     [f"{LEG}/{o}" for o in outs])
        assert argv[argv.index("--stage") + 1] == "repro" and argv != ["true"]
        p = subprocess.run(argv, cwd=repo, capture_output=True, text=True,
                           env={k: v for k, v in os.environ.items() if k != "SLURM_JOB_ID"})
        assert p.returncode == 0, p.stderr
    assert _run(repo, out) == 0, capsys.readouterr().err[-3000:]
    capsys.readouterr()
    with open(repo / LEG / "qtl_tiers.tsv", "ab") as fh:
        fh.write(b"\n")
    out2 = tmp_path / "out2"
    assert _run(repo, out2) == 3
    assert f"{LEG}/qtl_tiers.tsv" in capsys.readouterr().err
    assert _written(out2) == []


def test_tf3l_draft_without_a_lock_record_prints_the_problems_and_writes(tmp_path, capsys):
    repo = tmp_path / "repo"
    build_tree(repo)
    assert not (repo / LOCK_RECORD_REL).exists() and not _rd(repo).exists()
    out = tmp_path / "out"
    assert _run(repo, out, draft=True) == 0
    err = capsys.readouterr().err
    assert "no lock record to bind" in err and ": no done record lists it" in err, err[-3000:]
    assert "DRAFT result provenance" in err
    assert _written(out) == sorted(f"{t}.tsv" for t in TABLES)


def test_tf3l_draft_lists_a_production_record_as_unbound_without_a_lock_record(tmp_path, capsys):
    repo = final_repo(tmp_path)
    (repo / LOCK_RECORD_REL).unlink()
    out = tmp_path / "out"
    assert _run(repo, out, draft=True) == 0
    err = capsys.readouterr().err
    assert ": no valid done record (fixture.fixture_results." in err, err[-3000:]
    assert ".done.json: no lock record to bind)" in err, err[-3000:]
