"""W3f 15.9b F3 (Carter Q-159REV Q2): with --blas-pinned the job guard also refuses a pinned libopenblas whose sha256
differs from the env lock's `libopenblas_sha256` row and a conda-meta (name, version, build, md5) set other than the
lock's `package` rows; a missing or malformed lock is the named JobGuardError ENV_LOCK_UNREADABLE.

Every test routes the guard to a tmp env lock by monkeypatching job_guard.ENV_LOCK_TSV (main and the fixtures use the
real repo root)."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import shutil

import pytest

from ta_r4 import job_guard, r4_lock_gate
from ta_r4.conda_job_env import job_env_dir

from .conftest import REPO_ROOT
from .fixtures.conda_prefix import r4_conda_prefix
from .test_job_guard import ARM, CASCADELAKE, CLEAN_ENV, LABEL, blas_prefix, blas_stubs, env_lock_path

PIN = job_guard.libopenblas_pin(REPO_ROOT)
R4_CONDA_PREFIX = r4_conda_prefix()
_needs_rs1 = pytest.mark.skipif(not os.path.isdir(R4_CONDA_PREFIX), reason="/rs1 job-env prefix absent")


@pytest.fixture
def gate_passes(monkeypatch):
    monkeypatch.setattr(r4_lock_gate, "check_lock_gate", lambda repo, stage: None)


def _digest():
    return job_guard.config_digest(job_guard.merged_config_from_files(REPO_ROOT, ARM))


def _guard(tmp_path, monkeypatch, prefix, lock=None):
    """job_guard.check(REPO_ROOT, --blas-pinned) on the fake prefix, the lock routed to `lock` (default: its own)."""
    monkeypatch.setattr(job_guard, "ENV_LOCK_TSV", str(lock or env_lock_path(prefix)))
    sp, sr = blas_stubs(prefix, PIN)
    return job_guard.check(REPO_ROOT, ARM, _digest(), environ={**CLEAN_ENV, "CONDA_PREFIX": str(prefix)},
                           cpuinfo=CASCADELAKE, record_dir=tmp_path / "rec", label=LABEL, blas_pinned=True,
                           blas_probe=sp, r_blas_probe=sr)


def _rows(path):
    with open(path) as fh:
        return list(csv.DictReader((ln for ln in fh if not ln.startswith("#")), delimiter="\t"))


def _rewrite(path, edit):
    """Rewrite the lock's data lines through edit(list of lines) -> list of lines (comment + header kept)."""
    lines = path.read_text().splitlines(keepends=True)
    path.write_text("".join(lines[:2] + edit(lines[2:])))


# ---- T-F3a: the pinned library's sha256 ------------------------------------------------------------------------------

def test_tf3a_library_sha256_must_equal_the_lock_row(tmp_path, gate_passes, monkeypatch):
    prefix = blas_prefix(tmp_path / "p", PIN)
    want = [r["value"] for r in _rows(env_lock_path(prefix)) if r["kind"] == "libopenblas_sha256"]
    rec = _guard(tmp_path, monkeypatch, prefix)
    assert rec["blas"]["status"] == "pinned"
    so = prefix / "lib" / f"libopenblasp-r{PIN}.so"
    so.write_text("another build of the same version\n")
    seen = hashlib.sha256(so.read_bytes()).hexdigest()
    assert seen != want[0]
    with pytest.raises(job_guard.JobGuardError, match=rf"sha256 {seen}.*{want[0]}"):
        _guard(tmp_path, monkeypatch, prefix)


# ---- T-F3b: the conda-meta package set -------------------------------------------------------------------------------

def _meta(prefix, name):
    (f,) = [f for f in (prefix / "conda-meta").glob("*.json") if json.loads(f.read_text())["name"] == name]
    return f


def _change(prefix, name, **kw):
    f = _meta(prefix, name)
    f.write_text(json.dumps({**json.loads(f.read_text()), **kw}))


CASES = {
    "missing": ("r-base", lambda p, lock: _meta(p, "r-base").unlink()),
    "extra": ("zlib", lambda p, lock: (p / "conda-meta" / "zlib-1.3.1-hb9d3cd8_2.json").write_text(json.dumps(
        {"name": "zlib", "version": "1.3.1", "build": "hb9d3cd8_2", "channel": "conda-forge", "md5": "a" * 32}))),
    "version": ("r-base", lambda p, lock: _change(p, "r-base", version="4.4.3")),
    "build": ("r-base", lambda p, lock: _change(p, "r-base", build="hc737e89_3")),
    "md5": ("r-base", lambda p, lock: _change(p, "r-base", md5="0" * 32)),
}


@pytest.mark.parametrize("case", list(CASES))
def test_tf3b_package_set_must_equal_the_lock(tmp_path, gate_passes, monkeypatch, case):
    prefix = blas_prefix(tmp_path / "p", PIN)
    name, mutate = CASES[case]
    mutate(prefix, env_lock_path(prefix))
    with pytest.raises(job_guard.JobGuardError, match=rf"conda-meta packages differ from the env lock.*{name}"):
        _guard(tmp_path, monkeypatch, prefix)


def test_tf3b_identical_set_and_channel_only_difference_pass(tmp_path, gate_passes, monkeypatch):
    prefix = blas_prefix(tmp_path / "p", PIN)
    assert _guard(tmp_path, monkeypatch, prefix)["blas"]["status"] == "pinned"
    lock = env_lock_path(prefix)
    _rewrite(lock, lambda ls: [ln.replace("https://conda.anaconda.org/conda-forge/linux-64", "conda-forge/noarch")
                               for ln in ls])
    assert {r["channel"] for r in _rows(lock) if r["kind"] == "package"} == {"conda-forge/noarch"}
    assert _guard(tmp_path, monkeypatch, prefix)["blas"]["status"] == "pinned"


# ---- T-F3c: a missing or malformed lock is ENV_LOCK_UNREADABLE --------------------------------------------------------

UNREADABLE = {
    "missing": lambda lock: lock.unlink(),
    "no_libopenblas_row": lambda lock: _rewrite(lock, lambda ls: [ln for ln in ls if not ln.startswith("libopenblas_sha256\t")]),
    "two_libopenblas_rows": lambda lock: _rewrite(lock, lambda ls: ls + [ln for ln in ls if ln.startswith("libopenblas_sha256\t")]),
    "no_package_rows": lambda lock: _rewrite(lock, lambda ls: [ln for ln in ls if not ln.startswith("package\t")]),
    "duplicate_package_name": lambda lock: _rewrite(lock, lambda ls: ls + [ln.replace("\t4.4.2\t", "\t4.4.3\t")
                                                                           for ln in ls if ln.startswith("package\tr-base\t")]),
}


@pytest.mark.parametrize("case", list(UNREADABLE))
def test_tf3c_unreadable_lock_is_named(tmp_path, monkeypatch, case):
    prefix = blas_prefix(tmp_path / "p", PIN)
    lock = env_lock_path(prefix)
    UNREADABLE[case](lock)
    monkeypatch.setattr(job_guard, "ENV_LOCK_TSV", str(lock))
    with pytest.raises(job_guard.JobGuardError, match=r"^ENV_LOCK_UNREADABLE: "):
        job_guard.env_lock(REPO_ROOT)


def test_tf3c_two_corename_rows_keep_the_corename_message(tmp_path, monkeypatch):
    prefix = blas_prefix(tmp_path / "p", PIN)
    lock = env_lock_path(prefix)
    _rewrite(lock, lambda ls: ls + [ln for ln in ls if ln.startswith("corename\t")])
    monkeypatch.setattr(job_guard, "ENV_LOCK_TSV", str(lock))
    with pytest.raises(job_guard.JobGuardError, match="must have exactly one non-empty corename row, found 2 corename rows"):
        job_guard.env_lock(REPO_ROOT)
    with pytest.raises(job_guard.JobGuardError, match="2 corename rows"):
        job_guard.expected_corename(REPO_ROOT)


def test_tf3c_main_missing_lock_returns_1_with_the_name(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(r4_lock_gate, "check_lock_gate", lambda repo, stage: None)
    monkeypatch.setattr(job_guard, "cpu_is_cascadelake", lambda cpuinfo: True)
    monkeypatch.setattr(job_guard, "merged_config_from_files", lambda repo, arm: {})
    monkeypatch.setattr(job_guard, "config_digest", lambda cfg: "0" * 64)
    monkeypatch.setattr(job_guard, "ENV_LOCK_TSV", str(tmp_path / "absent_env_lock.tsv"))
    for k in [k for k in os.environ if k.startswith("OPENBLAS_")]:
        monkeypatch.delenv(k)
    rc = job_guard.main(["check", "--stage", "production", "--arm", ARM, "--config-sha256", "0" * 64,
                         "--record-dir", str(tmp_path / "rec"), "--label", LABEL, "--blas-pinned"])
    err = capsys.readouterr().err
    assert rc == 1 and "JobGuardError: ENV_LOCK_UNREADABLE" in err and "Traceback" not in err, err
    assert not (tmp_path / "rec").exists()


# ---- T-F3d: the record ---------------------------------------------------------------------------------------------

def test_tf3d_record_has_the_sha256_and_package_count(tmp_path, gate_passes, monkeypatch):
    prefix = blas_prefix(tmp_path / "p", PIN)
    rows = _rows(env_lock_path(prefix))
    rec = _guard(tmp_path, monkeypatch, prefix)
    assert rec["blas"]["sha256"] == next(r["value"] for r in rows if r["kind"] == "libopenblas_sha256")
    assert rec["blas"]["n_packages"] == sum(r["kind"] == "package" for r in rows) == 2
    assert json.loads((tmp_path / "rec" / f"local.{LABEL}.json").read_text()) == rec


# ---- T-F3e (r4_heavy): the real job env against the real lock ---------------------------------------------------------

@pytest.mark.r4_heavy
@_needs_rs1
def test_tf3e_real_job_env_passes_the_real_lock_and_one_changed_md5_refuses_it(tmp_path, gate_passes, monkeypatch):
    d = job_env_dir(REPO_ROOT / "envs/r_coloc.yml", R4_CONDA_PREFIX)
    real = REPO_ROOT / job_guard.ENV_LOCK_TSV
    env = {**CLEAN_ENV, "CONDA_PREFIX": str(d)}
    rec = job_guard.check(REPO_ROOT, ARM, _digest(), environ=env, cpuinfo=CASCADELAKE, record_dir=tmp_path / "rec",
                          label=LABEL, blas_pinned=True)
    rows = _rows(real)
    assert rec["blas"]["sha256"] == next(r["value"] for r in rows if r["kind"] == "libopenblas_sha256")
    assert rec["blas"]["n_packages"] == sum(r["kind"] == "package" for r in rows) == 222
    lock = tmp_path / "env_lock_one_md5.tsv"
    shutil.copy2(real, lock)
    victim = next(r for r in rows if r["kind"] == "package" and r["name"] == "r-base")
    _rewrite(lock, lambda ls: [ln.replace(victim["value"], "0" * 32) if ln.startswith("package\tr-base\t") else ln
                               for ln in ls])
    monkeypatch.setattr(job_guard, "ENV_LOCK_TSV", str(lock))
    with pytest.raises(job_guard.JobGuardError, match=r"conda-meta packages differ from the env lock.*r-base"):
        job_guard.check(REPO_ROOT, ARM, _digest(), environ=env, cpuinfo=CASCADELAKE, record_dir=tmp_path / "rec2",
                        label=LABEL, blas_pinned=True)


# ---- T-F3f: the env lock is frozen at the lock commit (Range P, Q-159REVWORD) ----------------------------------------

def test_tf3f_env_lock_is_a_locked_path_and_a_post_lock_edit_is_drift(tmp_path):
    from .fixtures.make_fixture_repo import git, write_fixture_lock

    assert job_guard.ENV_LOCK_TSV in r4_lock_gate.LOCKED_PATHS
    repo = tmp_path / "repo"
    (repo / "config/ta_r4").mkdir(parents=True)
    for n in r4_lock_gate.LOCKABLE:
        (repo / f"config/ta_r4/{n}.yaml").write_text("locked: false\n")
    lock = repo / job_guard.ENV_LOCK_TSV
    lock.parent.mkdir(parents=True)
    shutil.copy2(REPO_ROOT / job_guard.ENV_LOCK_TSV, lock)
    git(repo, "init", "-q")
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "init")
    write_fixture_lock(repo)
    r4_lock_gate._clear_cache()
    try:
        assert r4_lock_gate.check_lock_gate(repo, "production") is None
        _rewrite(lock, lambda ls: [ln.replace("SkylakeX", "Haswell") if ln.startswith("corename\t") else ln
                                   for ln in ls])
        git(repo, "commit", "-qam", "env lock edited after the lock")
        r4_lock_gate._clear_cache()
        with pytest.raises(r4_lock_gate.LockGateError) as ei:
            r4_lock_gate.check_lock_gate(repo, "production")
        assert "(g)" in str(ei.value) and "drifted" in str(ei.value) and job_guard.ENV_LOCK_TSV in str(ei.value)
    finally:
        r4_lock_gate._clear_cache()
