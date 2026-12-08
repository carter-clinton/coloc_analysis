"""15.9d F3 (writer): the job guard records the lock and exec sha, and every result-writing rule ends with a done
record listing its outputs' sha256, written only after the job's command succeeded (T-F3a..T-F3e).

Fixture repos are tmp_path only (make_fixture_repo / write_fixture_lock); the rendered shells come from `$SMK -n -p`
on the gate fixture repo of test_in_job_gate (r4_heavy)."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

import pytest

from ta_r4 import commands, job_guard, paths, r4_lock_gate
from ta_r4 import harmonize_qtl_r4 as H
from ta_r4 import run_qtl_group_r4 as Q
from ta_r4.r4_lock_gate import LOCK_RECORD_REL, LockGateError

from .fixtures.make_fixture_repo import git, make_fixture_repo, write_fixture_lock
from .test_job_guard import CASCADELAKE

ARM = "A3_1kg"
JOB = "8101"
LABEL = "r4_run_finemap.ancestry=EUR_region=CUR0_trait=asthma"
RES = "data/r4/results"
#: the keys of the check record before 15.9d (test_job_guard.test_guard_writes_the_record reads each of them)
CHECK_KEYS_PRE_15_9D = {"label", "arm", "host", "slurm_job_id", "cpu", "checked", "blas", "openblas_env",
                        "config_files", "config_sha256", "credible_set", "ld_flags"}


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _env(job=JOB):
    return {"PATH": "/usr/bin", "SLURM_JOB_ID": job}


def _write(repo, rel, data=b"result\n"):
    p = Path(repo) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return rel


@pytest.fixture
def locked(tmp_path):
    """A fixture repo under a fixture lock (production lock gate passes)."""
    repo = make_fixture_repo(tmp_path)
    write_fixture_lock(repo)
    r4_lock_gate._clear_cache()
    return repo


def _guard(repo, job=JOB, label=LABEL):
    cfg = job_guard.merged_config_from_files(repo, ARM)
    return job_guard.check(repo, ARM, job_guard.config_digest(cfg), environ=_env(job), cpuinfo=CASCADELAKE,
                           record_dir=repo / commands.GUARD_RECORD_DIR, label=label, blas_pinned=False)


def _done(repo, outputs, *, stage="production", job=JOB, label=LABEL):
    return job_guard.done(repo, environ=_env(job), record_dir=repo / commands.GUARD_RECORD_DIR, label=label,
                          outputs=outputs, stage=stage)


def _outs(repo):
    return [_write(repo, f"{RES}/{ARM}/fine_mapping/susie/asthma.EUR.CUR0.json", b'{"status": "ok"}\n'),
            _write(repo, f"{RES}/{ARM}/fine_mapping/susie/asthma.EUR.CUR0.fit.rds", b"rds bytes\n")]


# ---- T-F3a: the check record --------------------------------------------------------------------------------------

def test_tf3a_check_record_gains_lock_and_exec_sha(locked):
    rec = _guard(locked)
    lock = json.loads((locked / LOCK_RECORD_REL).read_text())["lock_sha"]
    assert rec["lock_sha"] == lock
    assert rec["exec_sha"] == git(locked, "rev-parse", "HEAD")
    assert set(rec) == CHECK_KEYS_PRE_15_9D | {"lock_sha", "exec_sha"}
    on_disk = json.loads((locked / commands.GUARD_RECORD_DIR / f"{JOB}.{LABEL}.json").read_text())
    assert on_disk == rec


# ---- T-F3b: production done ---------------------------------------------------------------------------------------

def test_tf3b_done_after_check_writes_the_record(locked):
    _guard(locked)
    outs = _outs(locked)
    rec = _done(locked, list(reversed(outs)))
    path = locked / commands.GUARD_RECORD_DIR / f"{JOB}.{LABEL}.done.json"
    assert path.read_text() == json.dumps(rec, indent=2, sort_keys=True) + "\n"
    guard = locked / commands.GUARD_RECORD_DIR / f"{JOB}.{LABEL}.json"
    assert rec["status"] == "success" and rec["stage"] == "production" and rec["label"] == LABEL
    assert rec["slurm_job_id"] == JOB
    assert rec["lock_sha"] == json.loads((locked / LOCK_RECORD_REL).read_text())["lock_sha"]
    assert rec["exec_sha"] == git(locked, "rev-parse", "HEAD")
    assert rec["guard_record_sha256"] == _sha(guard)
    assert rec["outputs"] == [{"path": o, "sha256": _sha(locked / o), "size": (locked / o).stat().st_size}
                              for o in sorted(outs)]


def test_tf3b_no_guard_record_is_refused(locked):
    outs = _outs(locked)
    with pytest.raises(job_guard.JobGuardError, match="guard record"):
        _done(locked, outs)
    assert not list((locked / commands.GUARD_RECORD_DIR).glob("*.done.json"))


def test_tf3b_guard_record_of_another_job_is_refused(locked):
    _guard(locked, job="9999")
    outs = _outs(locked)
    with pytest.raises(job_guard.JobGuardError, match="guard record"):
        _done(locked, outs)
    # a guard record file renamed to this job id still names the other job
    d = locked / commands.GUARD_RECORD_DIR
    (d / f"9999.{LABEL}.json").rename(d / f"{JOB}.{LABEL}.json")
    with pytest.raises(job_guard.JobGuardError, match="slurm_job_id"):
        _done(locked, outs)
    assert not list(d.glob("*.done.json"))


def test_tf3b_head_moved_since_the_guard_record_is_refused(locked):
    _guard(locked)
    outs = _outs(locked)
    git(locked, "commit", "-q", "--allow-empty", "-m", "HEAD moves after the guard")
    r4_lock_gate._clear_cache()
    with pytest.raises(job_guard.JobGuardError, match="exec_sha"):
        _done(locked, outs)


@pytest.mark.parametrize("case", ["missing", "outside"])
def test_tf3b_output_missing_or_outside_results_is_refused(locked, case):
    _guard(locked)
    outs = _outs(locked)
    if case == "missing":
        outs.append(f"{RES}/{ARM}/fine_mapping/susie/asthma.EUR.CUR0.ld_receipt.json")
        match = "not a regular file"
    else:
        outs.append(_write(locked, "data/r4/tmp/x.json"))
        match = "outside"
    with pytest.raises(job_guard.JobGuardError, match=match):
        _done(locked, outs)
    assert not list((locked / commands.GUARD_RECORD_DIR).glob("*.done.json"))


def test_tf3b_lock_gate_failing_at_done_time_raises(locked):
    _guard(locked)
    outs = _outs(locked)
    sim = locked / "config/ta_r4/simulation.yaml"
    sim.write_text(sim.read_text() + "# drift after the guard\n")
    with pytest.raises(LockGateError, match="drifted"):
        _done(locked, outs)
    assert not list((locked / commands.GUARD_RECORD_DIR).glob("*.done.json"))


# ---- T-F3b0: the results root through the data/r4 symlink ---------------------------------------------------------

def _symlinked(tmp_path):
    repo = tmp_path / "repo"
    (repo / "data").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    real = tmp_path / "elsewhere" / "r4"
    (real / "results").mkdir(parents=True)
    (repo / "data/r4").symlink_to(real)
    return repo


def test_tf3b0_output_through_the_data_r4_symlink_is_accepted(tmp_path):
    repo = _symlinked(tmp_path)
    out = _write(repo, f"{RES}/QTL_legacy/qtl_tiers.tsv")
    rec = _done(repo, [out], stage="repro", label="r4_qtl_tiers.qtl_arm=QTL_legacy")
    assert [o["path"] for o in rec["outputs"]] == [out]


@pytest.mark.parametrize("rel", [f"{RES}/../tmp/x.tsv", "data/r4/tmp/x.tsv"])
def test_tf3b0_path_resolving_outside_the_results_root_is_refused(tmp_path, rel):
    repo = _symlinked(tmp_path)
    _write(repo, "data/r4/tmp/x.tsv")
    with pytest.raises(job_guard.JobGuardError, match="outside"):
        _done(repo, [rel], stage="repro", label="r4_qtl_tiers.qtl_arm=QTL_legacy")


# ---- T-F3c: repro done --------------------------------------------------------------------------------------------

def test_tf3c_repro_done_needs_no_guard_record_and_records_null_lock_without_a_lock(tmp_path):
    repo = make_fixture_repo(tmp_path)
    out = _write(repo, f"{RES}/QTL_legacy/qtl_coloc_summary.tsv")
    rec = _done(repo, [out], stage="repro", label="r4_qtl_aggregate.qtl_arm=QTL_legacy")
    assert rec["stage"] == "repro" and rec["status"] == "success" and rec["lock_sha"] is None
    assert rec["exec_sha"] == git(repo, "rev-parse", "HEAD")
    assert "guard_record_sha256" not in rec
    assert not list((repo / commands.GUARD_RECORD_DIR).glob(f"*.r4_qtl_aggregate.qtl_arm=QTL_legacy.json"))


def test_tf3c_repro_done_records_the_lock_when_there_is_one(locked):
    out = _write(locked, f"{RES}/QTL_legacy/qtl_coloc_summary.tsv")
    rec = _done(locked, [out], stage="repro", label="r4_qtl_aggregate.qtl_arm=QTL_legacy")
    assert rec["lock_sha"] == json.loads((locked / LOCK_RECORD_REL).read_text())["lock_sha"]


# ---- T-F3d: done_command ------------------------------------------------------------------------------------------

@pytest.mark.parametrize("stage", ["production", "repro"])
def test_tf3d_done_command_is_the_real_done_argv_for_both_stages(stage):
    cmd = commands.done_command(stage, LABEL, ["b.json", "a.rds"])
    assert cmd != ["true"]
    assert cmd == ["env", "PYTHONPATH=src/python", sys.executable, "-m", "ta_r4.job_guard", "done", "--stage", stage,
                   "--record-dir", commands.GUARD_RECORD_DIR, "--label", LABEL, "--output", "b.json", "--output",
                   "a.rds"]
    q = commands.done_command(stage, "r4_qtl_group.x", [], qtl_group=("QTL_A3", "R", "eqtl", "QTD1", "m.tsv"))
    assert q[q.index("--label") + 2:] == ["--qtl-group", "QTL_A3", "R", "eqtl", "QTD1", "--manifest", "m.tsv"]
    with pytest.raises(ValueError):
        commands.done_command("bogus", LABEL, ["a"])
    with pytest.raises(ValueError):
        commands.done_command(stage, LABEL, [])


# ---- T-F3d2: the QTL group enumerator -----------------------------------------------------------------------------

def _qtl_manifest(path, region="FIXR", src="eqtl", qtd="QTD9", genes=("G1", "G2", "G3")):
    rows = []
    for g in genes:
        rows.append({"qtl_row_id": f"{region}__EUR__tA__{src}__Whole_Blood__{g}", "region_safe": region,
                     "ancestry": "EUR", "trait": "tA", "source": src, "tissue": "Whole_Blood", "qtd": qtd,
                     "gene_id": g, "molecular_trait_id": g, "chr38": "1", "start38": "1", "end38": "2",
                     "n_qtl_variants_in_window": "10"})
    other = dict(rows[0], qtl_row_id=f"OTHER__EUR__tA__{src}__Whole_Blood__G9", region_safe="OTHER", gene_id="G9",
                 molecular_trait_id="G9")
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows + [other])
    return [r["qtl_row_id"] for r in rows]


@pytest.mark.parametrize("qtl_arm", sorted(Q.QTL_ARMS))
def test_tf3d2_group_outputs_are_the_group_row_jsons_and_its_done_file(tmp_path, qtl_arm):
    man = tmp_path / "m.tsv"
    ids = _qtl_manifest(man)
    got = Q.group_outputs(qtl_arm, "FIXR", "eqtl", "QTD9", manifest=str(man))
    want = sorted(f"{Q.out_dir(qtl_arm)}/{i}.json" for i in ids) + [Q.done_path(qtl_arm, "FIXR", "eqtl", "QTD9")]
    assert got == want
    rows = Q.group_rows(H.manifest_rows(str(man)), "FIXR", "eqtl", "QTD9")
    assert [o[: -len(".json")].rsplit("/", 1)[1] for o in got[:-1]] == sorted(r["qtl_row_id"] for r in rows)
    assert Q.group_outputs(qtl_arm, "FIXR", "eqtl", "QTD9", manifest=str(man), odir="X/q") == sorted(
        f"X/q/{i}.json" for i in ids) + ["X/q/FIXR.eqtl.QTD9.done"]
    with pytest.raises(ValueError):
        Q.group_outputs(qtl_arm, "NOPE", "eqtl", "QTD9", manifest=str(man))


def _cli(repo, *args, env=None):
    return subprocess.run(["env", "PYTHONPATH=src/python", sys.executable, "-m", "ta_r4.job_guard", "done", *args],
                          cwd=repo, capture_output=True, text=True, env=env or dict(os.environ, SLURM_JOB_ID=JOB))


def test_tf3d2_cli_qtl_group_lists_every_row_json_and_the_done_file_and_refuses_a_missing_row(tmp_path):
    repo = make_fixture_repo(tmp_path)
    ids = _qtl_manifest(repo / "data/m.tsv")
    for i in ids:
        _write(repo, f"{Q.out_dir('QTL_legacy')}/{i}.json", f'{{"id": "{i}"}}\n'.encode())
    _write(repo, Q.done_path("QTL_legacy", "FIXR", "eqtl", "QTD9"), b'{"methods": {}, "n_rows": 3}\n')
    label = "r4_qtl_group.qtd=QTD9_qtl_arm=QTL_legacy_region=FIXR_source=eqtl"
    argv = commands.done_command("repro", label, [], qtl_group=("QTL_legacy", "FIXR", "eqtl", "QTD9", "data/m.tsv"))
    assert argv[:4] == commands._PY
    p = _cli(repo, *argv[argv.index("done") + 1:])
    assert p.returncode == 0, p.stderr
    rec = json.loads((repo / commands.GUARD_RECORD_DIR / f"{JOB}.{label}.done.json").read_text())
    want = Q.group_outputs("QTL_legacy", "FIXR", "eqtl", "QTD9", manifest=str(repo / "data/m.tsv"))
    assert [o["path"] for o in rec["outputs"]] == sorted(want)
    assert all(o["sha256"] == _sha(repo / o["path"]) for o in rec["outputs"])
    (repo / commands.GUARD_RECORD_DIR / f"{JOB}.{label}.done.json").unlink()
    (repo / f"{Q.out_dir('QTL_legacy')}/{ids[1]}.json").unlink()
    p = _cli(repo, *argv[argv.index("done") + 1:])
    assert p.returncode == 1 and ids[1] in p.stderr, p.stderr
    assert not list((repo / commands.GUARD_RECORD_DIR).glob("*.done.json"))


def test_tf3d2_cli_qtl_group_needs_the_manifest(tmp_path):
    repo = make_fixture_repo(tmp_path)
    p = _cli(repo, "--stage", "repro", "--record-dir", commands.GUARD_RECORD_DIR, "--label", "x",
             "--qtl-group", "QTL_legacy", "FIXR", "eqtl", "QTD9")
    assert p.returncode != 0 and "--manifest" in p.stderr


# ---- T-F3d / T-F3e: rendered rule shells (r4_heavy) -----------------------------------------------------------------

F3_RULES = ("r4_run_finemap", "r4_coloc_pair", "r4_coloc_A1", "r4_qtl_group", "r4_qtl_aggregate", "r4_qtl_tiers",
            "r4_sim")


def _blocks(out):
    """[(rule, {attr: value}, raw shell text)] from a `-n -p` listing (shell text as Snakemake rendered it)."""
    body = out.split("\nJob stats:", 2)
    text = body[1] if len(body) > 2 else out
    res = []
    for blk in re.split(r"(?m)^\[[^\]\n]+\]$", text)[1:]:
        lines = blk.strip("\n").splitlines()
        m = re.fullmatch(r"(?:local)?rule (\w+):", lines[0])
        if not m:
            continue
        attrs, i = {}, 1
        while i < len(lines) and re.match(r"^    \w+: ", lines[i]):
            k, v = lines[i].strip().split(": ", 1)
            attrs[k] = v
            i += 1
        res.append((m.group(1), attrs, "\n".join(lines[i:]).split("\nJob stats:")[0]))
    return res


def _shell_lines(raw):
    return [ln.strip() for ln in raw.splitlines() if ln.strip() and ln.strip() != "set -euo pipefail"]


def _wildcards(attrs):
    return dict(kv.split("=", 1) for kv in attrs["wildcards"].split(", "))


def _assert_done_last(rule, attrs, raw, stage):
    lines = _shell_lines(raw)
    body = [ln for ln in lines if not ln.endswith("|| true")]
    assert lines[len(body):] == [ln for ln in lines if ln.endswith("|| true")], (rule, lines)
    w = _wildcards(attrs)
    label = commands.job_label(rule, w)
    if rule == "r4_qtl_group":
        want = commands.done_command(stage, label, [], qtl_group=(w["qtl_arm"], w["region"], w["source"], w["qtd"],
                                                                  H.MANIFEST))
    else:
        want = commands.done_command(stage, label, sorted(attrs["output"].split(", ")))
    got = shlex.split(body[-1])
    assert got[:got.index("--label") + 2] == want[:want.index("--label") + 2], (rule, body[-1])
    assert sorted(got[got.index("--label") + 2:]) == sorted(want[want.index("--label") + 2:]), (rule, body[-1])
    if rule != "r4_qtl_group":
        outs = [got[i + 1] for i, a in enumerate(got) if a == "--output"]
        assert sorted(outs) == sorted(attrs["output"].split(", ")), (rule, outs, attrs["output"])
    assert sum("ta_r4.job_guard done" in ln for ln in lines) == 1, (rule, lines)
    return body


@pytest.mark.r4_heavy
def test_tf3d_every_production_result_rule_runs_done_last(rendered):  # noqa: F811
    blocks = _blocks(rendered[3])
    seen = set()
    for rule, attrs, raw in blocks:
        if rule not in F3_RULES:
            continue
        seen.add(rule)
        body = _assert_done_last(rule, attrs, raw, "production")
        assert "ta_r4.job_guard check" in body[0], (rule, body[0])
    assert seen == set(F3_RULES), seen


def _legacy_repo(tmp_path):
    from .test_in_job_gate import build_gate_repo
    repo, _, _ = build_gate_repo(tmp_path)
    rows = H.manifest_rows(str(repo / H.MANIFEST))
    (src, qtd, reg), = H.groups(rows)
    fa = Q.fit_arm("QTL_legacy")
    traits = sorted({r["trait"] for r in rows})
    leaves = [H.done_path(src, qtd, reg), paths.panel_path(fa, reg, Q.ANCESTRY)]
    for t in traits:
        leaves += [paths.fit_rds(fa, t, Q.ANCESTRY, reg), paths.fit_json(fa, t, Q.ANCESTRY, reg),
                   paths.ld_receipt_json(fa, t, Q.ANCESTRY, reg), paths.sumstats_path(t, Q.ANCESTRY, fa)]
    leaves += Q.coloc_inputs("QTL_legacy", pair_manifest=str(repo / "config/ta_r4/pair_manifest.tsv"),
                             manifest=str(repo / Q.MANIFEST))
    old = time.time() - 7200
    for f in leaves:
        (repo / f).parent.mkdir(parents=True, exist_ok=True)
        if not (repo / f).exists():
            (repo / f).write_text("fixture\n")
        os.utime(repo / f, (old, old))
    return repo


@pytest.mark.r4_heavy
def test_tf3d_qtl_legacy_repro_rules_run_the_repro_done_last(tmp_path):
    from .test_lock_gate import SMK
    repo = _legacy_repo(tmp_path)
    cfg = ["config/pipeline.yaml", "config/ta_r4/overlay_base.yaml", "config/ta_r4/overlay_repro_routeL.yaml"]
    p = subprocess.run([SMK, f"{RES}/QTL_legacy/qtl_tiers.tsv", "-s", "Snakefile.ta_r4", "-d", ".", "-n", "-p",
                        "--configfile", *cfg], cwd=repo, capture_output=True, text=True)
    out = p.stdout + p.stderr
    assert p.returncode == 0, out[-3000:]
    blocks = [b for b in _blocks(out) if b[0] in ("r4_qtl_group", "r4_qtl_aggregate", "r4_qtl_tiers")]
    assert sorted(b[0] for b in blocks) == ["r4_qtl_aggregate", "r4_qtl_group", "r4_qtl_tiers"], [b[0] for b in blocks]
    for rule, attrs, raw in blocks:
        assert _wildcards(attrs)["qtl_arm"] == "QTL_legacy"
        body = _assert_done_last(rule, attrs, raw, "repro")
        assert body[0] == "true", (rule, body[0])


@pytest.mark.r4_heavy
def test_tf3e_failed_job_leaves_a_guard_record_and_no_done_record(rendered):  # noqa: F811
    repo = rendered[0]
    (rule, attrs, raw), = [b for b in _blocks(rendered[3]) if b[0] == "r4_qtl_aggregate"]
    label = commands.job_label(rule, _wildcards(attrs))
    for o in attrs["output"].split(", "):  # outputs of an earlier run are present
        _write(repo, o, b"stale\n")
    log = repo / attrs["log"]
    log.mkdir(parents=True)  # the job's command cannot open its log: it exits non-zero
    env = {k: v for k, v in os.environ.items() if k != "CONDA_PREFIX"}
    env["SLURM_JOB_ID"] = "tf3e"
    try:
        p = subprocess.run(["bash", "-c", raw], cwd=repo, capture_output=True, text=True, env=env)
    finally:
        log.rmdir()
    rd = repo / commands.GUARD_RECORD_DIR
    assert p.returncode != 0
    assert (rd / f"tf3e.{label}.json").is_file(), p.stderr[-2000:]
    assert not (rd / f"tf3e.{label}.done.json").exists()


@pytest.fixture(scope="module")
def rendered(tmp_path_factory):
    """test_in_job_gate's gate repo dry-run, with the raw listing kept: (repo, row, jobs, listing)."""
    from .test_in_job_gate import build_gate_repo, dry_run, jobs
    repo, row, targets = build_gate_repo(tmp_path_factory.mktemp("gate_done"))
    rc, out = dry_run(repo, targets)
    assert rc == 0, out[-3000:]
    return repo, row, jobs(out), out
