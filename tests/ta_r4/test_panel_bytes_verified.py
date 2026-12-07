"""15.9d F2: the QTL group, coloc and simulation jobs verify LD-panel bytes against the panel manifests.

Python steps run on small fixture trees (arbitrary file bytes, fixture manifests).
"""
from __future__ import annotations

import csv
import hashlib
import importlib.util
import json
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from .conftest import REPO_ROOT
from .fixtures import qtl_group_fixture as QF
from .fixtures.build_toy_workflow import RSCRIPT, write_input_manifests

from ta_r4 import commands, paths, verify_inputs
from ta_r4 import run_qtl_group_r4 as G
from ta_r4.harmonize_qtl_r4 import QTL_SOURCES, harmonized_path

#: DIFFERENTIAL SUBSTRATE: the 15.9d start commit (before F2). Never re-pin.
PRE_15_9D_REF = "8d3270b6c377bc8a96fa6de2007fedba72679a75"
QTL_ARMS = ("QTL_A3", "QTL_A2", "QTL_legacy")
COLOC_SCRIPT = commands.COLOC_SCRIPT
ANC = "EUR"


def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _flip(p):
    """One byte of `p` changed in place."""
    b = bytearray(Path(p).read_bytes())
    b[len(b) // 2] ^= 0x01
    Path(p).write_bytes(bytes(b))


def _write(p, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data if isinstance(data, bytes) else data.encode())


def _write_panel_manifest(root, rel_manifest, panels):
    _write(Path(root) / rel_manifest, "ancestry\tregion_safe\tpath\tsha256\n" + "".join(
        f"{ANC}\t{Path(p).stem}\t{p}\t{_sha(Path(root) / p)}\n" for p in sorted(panels)))


def _rows(regions=(QF.REGION,)):
    hdr = QF.MCOLS
    out = []
    for reg in regions:
        for r in QF.manifest_rows():
            d = dict(zip(hdr, map(str, r)))
            d["region_safe"] = reg
            d["qtl_row_id"] = d["qtl_row_id"].replace(QF.REGION, reg, 1)
            out.append(d)
    return out


def _old_group_module():
    src = subprocess.run(["git", "show", f"{PRE_15_9D_REF}:src/python/ta_r4/run_qtl_group_r4.py"], cwd=REPO_ROOT,
                         capture_output=True, check=True).stdout
    spec = importlib.util.spec_from_loader("_run_qtl_group_r4_pre_15_9d", loader=None)
    mod = importlib.util.module_from_spec(spec)
    exec(compile(src, "run_qtl_group_r4@pre_15_9d", "exec"), mod.__dict__)
    return mod


# --- T-F2a / T-F2d: QTL group ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("qtl_arm", QTL_ARMS)
def test_tf2a_group_inputs_unchanged_from_start_commit(qtl_arm):
    old = _old_group_module()
    rows = _rows(("FIX_1", "FIX_2"))
    assert G.group_inputs(qtl_arm, rows) == old.group_inputs(qtl_arm, rows)
    assert G.INPUT_MANIFESTS == old.INPUT_MANIFESTS


@pytest.mark.parametrize("qtl_arm", QTL_ARMS)
def test_tf2a_panel_inputs_are_the_fit_arms_panels_of_the_rows_regions(qtl_arm):
    rows = _rows(("FIX_2", "FIX_1"))
    fa = G.fit_arm(qtl_arm)
    want = sorted({paths.panel_path(fa, "FIX_1", ANC), paths.panel_path(fa, "FIX_2", ANC)})
    assert G.panel_inputs(qtl_arm, rows) == want and len(want) == 2


@pytest.mark.parametrize("qtl_arm", QTL_ARMS)
def test_tf2a_input_manifests_add_the_fit_arms_panel_manifest(qtl_arm):
    pm = paths.panel_manifest_path(G.fit_arm(qtl_arm), ANC)
    assert G.input_manifests(qtl_arm) == G.INPUT_MANIFESTS + (pm,)


def test_tf2d_qtl_legacy_verifies_its_repro_panel():
    assert G.input_manifests("QTL_legacy")[-1] == f"{paths.MAN}/panels_legacy_repro.tsv"
    assert G.panel_inputs("QTL_legacy", _rows()) == [f"{paths.R4}/ld/legacy_repro/EUR/{QF.REGION}.rds"]


@pytest.fixture
def qrepo(tmp_path, monkeypatch):
    """One QTL group (FIX_1, eqtl, QF.QTD; 2 traits x 2 features) with every input file and its manifest row."""
    root = tmp_path / "q"
    rows = _rows()
    files = set()
    for qa in QTL_ARMS:
        files |= set(G.group_inputs(qa, rows)) | set(G.panel_inputs(qa, rows))
    for f in sorted(files):
        _write(root / f, f"fixture bytes of {f}\n")
    write_input_manifests(root, sumstats=[f for f in files if "sumstats" in f],
                          catalogs=[f for f in files if "/variants_" in f],
                          harmonized=[f for f in files if "/qtl/harmonized/" in f])
    for qa in QTL_ARMS:
        _write_panel_manifest(root, paths.panel_manifest_path(G.fit_arm(qa), ANC), G.panel_inputs(qa, rows))
    with open(root / "qtl_manifest.tsv", "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(QF.MCOLS)
        w.writerows([[r[c] for c in QF.MCOLS] for r in rows])
    for rel in (commands.COLOC_PRIORS, QTL_SOURCES):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / rel, root / rel)
    _write(root / paths.regions_csv(), f"region_id,ancestry,chr,start,end\n{QF.REGION},EUR,{QF.CHR},1,2\n")
    monkeypatch.chdir(root)
    return root, rows


class _Calls:
    def __init__(self, monkeypatch):
        self.events, real = [], verify_inputs.verify

        def rec(files, manifests, repo="."):
            self.events.append(("verify", list(files), tuple(manifests)))
            return real(files, manifests, repo)
        monkeypatch.setattr(verify_inputs, "verify", rec)

    def run(self, argv, **kw):
        self.events.append(("run", argv[1]))
        return subprocess.CompletedProcess(argv, 3, "", "fixture: row not run\n")


def _group(qtl_arm, root, calls):
    return G.run_group(qtl_arm, QF.REGION, "eqtl", QF.QTD, manifest="qtl_manifest.tsv", odir=str(root / "out"),
                       run=calls.run)


@pytest.mark.parametrize("qtl_arm", QTL_ARMS)
def test_tf2a_run_group_verifies_group_and_panel_inputs_once_before_any_row(qrepo, monkeypatch, qtl_arm):
    root, rows = qrepo
    calls = _Calls(monkeypatch)
    counts, missing, extra = _group(qtl_arm, root, calls)
    ev = calls.events
    assert ev[0] == ("verify", G.group_inputs(qtl_arm, rows) + G.panel_inputs(qtl_arm, rows),
                     G.input_manifests(qtl_arm))
    assert [e[0] for e in ev] == ["verify"] + ["run"] * len(rows)
    assert counts == {None: len(rows)} and len(missing) == len(rows) and extra == []


@pytest.mark.parametrize("qtl_arm", QTL_ARMS)
def test_tf2a_changed_panel_byte_refused_before_any_row(qrepo, monkeypatch, qtl_arm):
    root, rows = qrepo
    calls = _Calls(monkeypatch)
    panel, = G.panel_inputs(qtl_arm, rows)
    want = _sha(root / panel)
    _flip(root / panel)
    with pytest.raises(verify_inputs.InputIntegrityError) as e:
        _group(qtl_arm, root, calls)
    msg = str(e.value)
    assert f"{panel}: expected sha256 {want}, observed {_sha(root / panel)}" in msg and "1 of " in msg, msg
    assert [x[0] for x in calls.events] == ["verify"]
    assert not (root / "out").exists()


@pytest.mark.parametrize("qtl_arm", QTL_ARMS)
def test_tf2a_unlisted_panel_refused(qrepo, monkeypatch, qtl_arm):
    root, rows = qrepo
    calls = _Calls(monkeypatch)
    panel, = G.panel_inputs(qtl_arm, rows)
    _write_panel_manifest(root, paths.panel_manifest_path(G.fit_arm(qtl_arm), ANC), [])
    with pytest.raises(verify_inputs.InputIntegrityError) as e:
        _group(qtl_arm, root, calls)
    assert f"{panel}: not in manifest" in str(e.value), str(e.value)
    assert [x[0] for x in calls.events] == ["verify"]


def test_tf2a_cli_exit_1_names_the_changed_panel(qrepo):
    root, rows = qrepo
    panel, = G.panel_inputs("QTL_A3", rows)
    _flip(root / panel)
    p = subprocess.run([sys.executable, "-m", "ta_r4.run_qtl_group_r4", "--qtl-arm", "QTL_A3", "--region", QF.REGION,
                        "--source", "eqtl", "--qtd", QF.QTD, "--manifest", "qtl_manifest.tsv",
                        "--out-dir", str(root / "out"), "--done", str(root / "g.done")],
                       cwd=root, capture_output=True, text=True,
                       env={"PATH": "/usr/bin:/bin", "PYTHONPATH": str(REPO_ROOT / "src/python")})
    assert p.returncode == 1 and "InputIntegrityError" in p.stderr and panel in p.stderr, p.stderr[-2000:]
    assert not (root / "g.done").exists() and not (root / "out").exists()


# --- T-F2b: coloc ---------------------------------------------------------------------------------------------------

ROW = {"row_id": "FIX_1__EUR__tA_vs_tB", "ancestry": ANC, "region_id": "FIX_1", "region_safe": "FIX_1",
       "trait_a": "tA", "trait_b": "tB"}


def _coloc_files(arm, row=ROW):
    return [paths.sumstats_path(row["trait_a"], ANC, arm), paths.sumstats_path(row["trait_b"], ANC, arm)]


@pytest.mark.parametrize("mode", ["susie", "A1_matched"])
def test_tf2b_coloc_verify_includes_the_panel_for_modes_with_ld_panel(mode):
    arm = "A3_1kg"
    cmd = commands.coloc_verify_command(arm, ROW, mode)
    panel = paths.panel_path(arm, ROW["region_safe"], ANC)
    assert panel in commands.coloc_command(arm, ROW, "p12_primary", mode)
    want = commands._PY + ["ta_r4.verify_inputs", "--manifest", verify_inputs.SUMSTATS,
                           "--manifest", paths.panel_manifest_path(arm, ANC)]
    for f in _coloc_files(arm) + [panel]:
        want += ["--file", f]
    assert cmd == want


def test_tf2b_a1_allvars_verifies_the_sumstats_only():
    arm = "A3_1kg"
    cmd = commands.coloc_verify_command(arm, ROW, "A1_allvars")
    want = commands._PY + ["ta_r4.verify_inputs", "--manifest", verify_inputs.SUMSTATS]
    for f in _coloc_files(arm):
        want += ["--file", f]
    assert cmd == want and "--ld-panel" not in commands.coloc_command(arm, ROW, "p12_primary", "A1_allvars")


@pytest.mark.parametrize("mode", ["susie", "A1_matched", "A1_allvars"])
def test_tf2b_repro_arm_is_true(mode):
    assert commands.coloc_verify_command("repro_routeC", ROW, mode) == ["true"]


def _link_src(root):
    (root / "src").mkdir(parents=True, exist_ok=True)
    (root / "src/python").symlink_to(REPO_ROOT / "src/python")


def test_tf2b_command_refuses_a_changed_panel_byte(tmp_path):
    arm, root = "A3_1kg", tmp_path / "c"
    files = _coloc_files(arm)
    panel = paths.panel_path(arm, ROW["region_safe"], ANC)
    for f in files + [panel]:
        _write(root / f, f"fixture bytes of {f}\n")
    write_input_manifests(root, sumstats=files)
    _write_panel_manifest(root, paths.panel_manifest_path(arm, ANC), [panel])
    _link_src(root)
    cmd = commands.coloc_verify_command(arm, ROW, "susie")
    ok = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert ok.returncode == 0 and "verify_inputs OK: 3 files" in ok.stdout, ok.stderr
    want = _sha(root / panel)
    _flip(root / panel)
    p = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert p.returncode == 1, p.stdout
    assert f"{panel}: expected sha256 {want}, observed {_sha(root / panel)}" in p.stderr, p.stderr


# --- T-F2c: simulation ----------------------------------------------------------------------------------------------

def test_tf2c_sim_verify_command_names_both_panels_with_their_manifests():
    fit, gen = "data/r4/ld/EUR_1kg_isect_r4/R1.rds", "data/r4/ld/EUR_ukb337k_isect_r4/R1.rds"
    assert commands.sim_verify_command(fit, gen) == commands._PY + [
        "ta_r4.verify_inputs", "--manifest", f"{paths.MAN}/panels_EUR_1kg_isect_r4.tsv",
        "--manifest", f"{paths.MAN}/panels_EUR_ukb337k_isect_r4.tsv", "--file", fit, "--file", gen]
    same = commands.sim_verify_command(fit, fit)
    assert same == commands._PY + ["ta_r4.verify_inputs", "--manifest", f"{paths.MAN}/panels_EUR_1kg_isect_r4.tsv",
                                   "--file", fit]


def test_tf2c_every_simulation_panel_is_listed_in_the_manifest_the_command_names():
    import yaml
    sim = yaml.safe_load((REPO_ROOT / "config/ta_r4/simulation.yaml").read_text())
    for reg in sim["regions"]:
        for gen_dir in sim["gen_panels"].values():
            fit, gen = f"data/r4/ld/{sim['fit_panel']}/{reg}.rds", f"data/r4/ld/{gen_dir}/{reg}.rds"
            cmd = commands.sim_verify_command(fit, gen)
            mans = [cmd[i + 1] for i, a in enumerate(cmd) if a == "--manifest"]
            files = [cmd[i + 1] for i, a in enumerate(cmd) if a == "--file"]
            listed = verify_inputs.recorded(mans, REPO_ROOT)
            assert all(f in listed for f in files), (reg, files)


def test_tf2c_sim_verify_refuses_a_changed_generation_panel_byte(tmp_path):
    root = tmp_path / "s"
    fit, gen = "data/r4/ld/EUR_1kg_isect_r4/R1.rds", "data/r4/ld/EUR_ukb337k_isect_r4/R1.rds"
    for f in (fit, gen):
        _write(root / f, f"fixture bytes of {f}\n")
        _write_panel_manifest(root, commands.sim_panel_manifest(f), [f])
    _link_src(root)
    cmd = commands.sim_verify_command(fit, gen)
    assert subprocess.run(cmd, cwd=root, capture_output=True, text=True).returncode == 0
    want = _sha(root / gen)
    _flip(root / gen)
    p = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    assert p.returncode == 1 and f"{gen}: expected sha256 {want}, observed {_sha(root / gen)}" in p.stderr, p.stderr
    assert fit not in p.stderr


def _sim_rule_repo(tmp_path):
    """Fixture repo with the simulation scripts, real-bytes panels for every config region + their manifests, locked."""
    import yaml
    from .fixtures.make_fixture_repo import git, make_fixture_repo, write_fixture_lock
    repo = make_fixture_repo(tmp_path)
    for rel in ("src/snakemake/scripts/ta_r4", "config/susie_policy.yaml"):
        src, dst = REPO_ROOT / rel, repo / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        (shutil.copytree if src.is_dir() else shutil.copy2)(src, dst)
    sim = yaml.safe_load((repo / "config/ta_r4/simulation.yaml").read_text())
    by_dir = {}
    for reg in sim["regions"]:
        for d in {sim["fit_panel"], *sim["gen_panels"].values()}:
            f = f"data/r4/ld/{d}/{reg}.rds"
            _write(repo / f, f"fixture panel {d} {reg}\n")
            by_dir.setdefault(d, []).append(f)
    for d, fs in by_dir.items():
        _write_panel_manifest(repo, f"{paths.MAN}/panels_{d}.tsv", fs)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", "sim fixture scripts and panel manifests")
    write_fixture_lock(repo)
    return repo, sim


@pytest.mark.r4_heavy
def test_tf2c_rendered_r4_sim_runs_gate_verify_then_simulation(tmp_path):
    from .test_in_job_gate import _strip_redirect, jobs
    from .test_simulation_harness import _dry
    repo, sim = _sim_rule_repo(tmp_path)
    reg = "SH2B3_12q24"
    out = f"data/r4/results/sim/{reg}.H4.gen_ukb.tsv"
    rc, text = _dry(repo, out)
    assert rc == 0, text[-3000:]
    (rule, attrs, cmds), = [j for j in jobs(text) if j[0] == "r4_sim"]
    fit, gen = f"data/r4/ld/{sim['fit_panel']}/{reg}.rds", f"data/r4/ld/{sim['gen_panels']['gen_ukb']}/{reg}.rds"
    assert "ta_r4.job_guard" in shlex.split(cmds[0]) and len(cmds) == 3, cmds
    assert _strip_redirect(cmds[1]) == commands.sim_verify_command(fit, gen)
    assert shlex.split(cmds[2])[:2] == ["Rscript", "src/snakemake/scripts/ta_r4/simulate_coloc_r4.R"]
    log = shlex.split(cmds[1])[shlex.split(cmds[1]).index(">") + 1]
    assert cmds[2].endswith(f">> {log} 2>&1"), cmds[2]
    # gate passed (rendered under the fixture lock); the verify step then refuses a changed generation panel and the
    # simulation never starts
    (repo / log).parent.mkdir(parents=True, exist_ok=True)
    want = _sha(repo / gen)
    _flip(repo / gen)
    p = subprocess.run(["bash", "-c", "set -euo pipefail\n" + cmds[1] + "\n" + cmds[2]], cwd=repo,
                       capture_output=True, text=True)
    assert p.returncode != 0
    assert not (repo / out).exists()
    txt = (repo / log).read_text()
    assert f"{gen}: expected sha256 {want}, observed {_sha(repo / gen)}" in txt and "simulate" not in txt, txt
