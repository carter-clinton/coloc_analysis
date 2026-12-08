"""W3f 15.9 Range E: kriging_all_fits (one row per inventory fit, outliers by allele key) and FINAL aggregation's
cross-purity Rscript run under the job guard on the job env (R5).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from .conftest import REPO_ROOT
from .fixtures.conda_prefix import r4_conda_prefix
from .fixtures.final_inputs import write_provenance_records
from .test_run_aggregation import PY, _run, build_tree, final_repo

from ta_r4 import estimands, expected_fits, paths

PRE_159E_REF = "ce9edfd05143745319133c60aec4809f09bf4108"  # HEAD before Range E
KCOLS = ["arm", "trait", "ancestry", "region_safe", "exploratory", "status", "n_tested", "n_outliers", "outlier_keys",
         "kriging_error", "note"]
RES = "data/r4/results"
FIT = f"{RES}/A3_1kg/fine_mapping/susie/asthma.EUR.CUR0.json"


def _read(p):
    return pd.read_csv(p, sep="\t", comment="#", dtype=str, keep_default_na=False)


def _inv(repo):
    return [tuple(r) for r in expected_fits.load(repo)]


def _ok(keys, n_tested=40, n_outliers=None):
    return {"status": "ok", "credible_sets": {}, "d3_ld_quality": {
        "n_outliers": len(keys) if n_outliers is None else n_outliers, "max_logLR": 3.0, "outlier_keys": keys,
        "n_tested": n_tested}}


def _table(docs):
    """kriging_all_fits over a one-region inventory of the given fit docs (arm A3_1kg, traits t0, t1, ...)."""
    inv = [("A3_1kg", f"t{i}", "EUR", "R1", "false") for i in range(len(docs))]
    fits = estimands.fit_frame([(*k[:4], d) for k, d in zip(inv, docs)])
    return estimands.kriging_all_fits(fits, inv)


def _set_d3(repo, rel, **d3):
    p = Path(repo) / rel
    d = json.loads(p.read_text())
    for k, v in d3.items():
        if v is KeyError:
            d["d3_ld_quality"].pop(k)
        else:
            d["d3_ld_quality"][k] = v
    p.write_text(json.dumps(d))


# ---- T-E1: one row per inventory fit ---------------------------------------------------------------------------------
def test_te1_one_row_per_fit_of_the_committed_inventory():
    inv = _inv(REPO_ROOT)
    fits = estimands.fit_frame([(*k[:4], _ok(["1:1:A:G"])) for k in inv])
    t = estimands.kriging_all_fits(fits, inv)
    assert list(t.columns) == KCOLS
    assert list(zip(t.arm, t.trait, t.ancestry, t.region_safe, t.exploratory)) == inv
    assert {"A2_identity", "AFR661_A2", "A3_ukb"} <= set(t.arm)
    hla = t[(t.arm == expected_fits.HLA[0]) & (t.region_safe == expected_fits.HLA[1])]
    assert len(hla) > 0 and set(hla.exploratory) == {"true"}


def test_te1_draft_table_keeps_every_inventory_fit_and_is_last(tmp_path):
    from ta_r4.run_aggregation import TABLES

    repo = tmp_path / "repo"
    build_tree(repo)
    (repo / FIT).unlink()
    out = tmp_path / "out"
    assert _run(repo, out, draft=True) == 0
    assert TABLES[-1] == "kriging_all_fits"
    text = (out / "kriging_all_fits.tsv").read_text()
    assert any(ln.startswith("# outlier_keys=CHR:POS:REF:ALT in the summary statistics' REF:ALT orientation")
               for ln in text.splitlines()[:4])
    t = _read(out / "kriging_all_fits.tsv")
    assert list(t.columns) == KCOLS
    inv = _inv(repo)
    assert list(zip(t.arm, t.trait, t.ancestry, t.region_safe, t.exploratory)) == inv
    k = t.set_index(["arm", "trait", "ancestry", "region_safe"])
    miss = k.loc[("A3_1kg", "asthma", "EUR", "CUR0")]
    assert (miss.status, miss.note, miss.n_tested, miss.n_outliers, miss.outlier_keys) == (
        "missing", "missing", "NA", "NA", "NA")
    hla = k.loc[("A3_ukb", "asthma", "EUR", "HLA_6p21")]
    assert (hla.exploratory, hla.n_outliers, hla.outlier_keys) == ("true", "1", "1:5:A:G")


def test_te1_keys_sorted_and_joined_empty_for_none():
    t = _table([_ok(["2:1:A:C", "10:5:G:T", "1:9:C:A"]), _ok([])])
    assert t.outlier_keys.tolist() == ["10:5:G:T;1:9:C:A;2:1:A:C", ""]
    assert t.n_outliers.tolist() == [3, 0] and t.note.tolist() == ["", ""]


# ---- T-E2: counts agree --------------------------------------------------------------------------------------------
def test_te2_counts_agree_on_every_fixture_row(tmp_path):
    repo = tmp_path / "repo"
    build_tree(repo)
    assert _run(repo, tmp_path / "out", draft=True) == 0
    t = _read(tmp_path / "out/kriging_all_fits.tsv")
    assert len(t) == len(_inv(repo)) and set(t.note) == {""}
    for r in t.itertuples():
        keys = r.outlier_keys.split(";") if r.outlier_keys else []
        assert int(r.n_outliers) == len(keys) <= int(r.n_tested)


@pytest.mark.parametrize("d3", [{"n_outliers": 2}, {"n_tested": 0}], ids=["n_outliers", "n_tested"])
def test_te2_count_mismatch_is_refused_in_final(tmp_path, capsys, d3):
    assert _table([_ok(["1:1:A:G"], **d3)]).note.tolist() == ["outlier_keys_count_mismatch"]
    repo = final_repo(tmp_path)
    _set_d3(repo, FIT, **d3)
    out = tmp_path / "out"
    assert _run(repo, out) == 3
    assert not out.exists() or not any(out.iterdir())
    assert "asthma.EUR.CUR0" in capsys.readouterr().err
    assert _run(repo, out, draft=True) == 0
    row = _read(out / "kriging_all_fits.tsv").set_index(["arm", "trait", "region_safe"]).loc[
        ("A3_1kg", "asthma", "CUR0")]
    assert row.note == "outlier_keys_count_mismatch"


# ---- T-E3: early exits, kriging failures, fits made without the flag -------------------------------------------------
def test_te3_early_exits_get_their_status_and_na_counts():
    t = _table([{"status": s} for s in estimands.EARLY_EXIT])
    assert t.note.tolist() == list(estimands.EARLY_EXIT)
    assert "ladder_exhausted" in t.note.tolist()
    assert t.n_tested.isna().all() and t.n_outliers.isna().all() and t.outlier_keys.isna().all()


def test_te3_kriging_failed_is_a_note_not_an_error(tmp_path):
    t = _table([{"status": "ok", "d3_ld_quality": {"n_outliers": None, "outlier_keys": None, "n_tested": None,
                                                   "kriging_error": "kriging_rss failed"}}])
    assert t.note.tolist() == ["kriging_failed"] and t.n_tested.isna().all() and t.n_outliers.isna().all()
    repo = final_repo(tmp_path)
    _set_d3(repo, FIT, n_outliers=None, outlier_keys=None, n_tested=None, kriging_error="kriging_rss failed")
    write_provenance_records(repo)  # 15.9d F3: the mutated fit gets its record again
    out = tmp_path / "out"
    assert _run(repo, out) == 0
    row = _read(out / "kriging_all_fits.tsv").set_index(["arm", "trait", "region_safe"]).loc[
        ("A3_1kg", "asthma", "CUR0")]
    assert (row.note, row.n_tested, row.n_outliers) == ("kriging_failed", "NA", "NA")


def test_te3_fit_without_the_field_is_refused_in_final(tmp_path, capsys):
    t = _table([{"status": "ok", "d3_ld_quality": {"n_outliers": 1, "max_logLR": 3.0}}])
    assert t.note.tolist() == ["no_outlier_keys"]
    repo = final_repo(tmp_path)
    _set_d3(repo, FIT, outlier_keys=KeyError, n_tested=KeyError)
    out = tmp_path / "out"
    assert _run(repo, out) == 3
    assert not out.exists() or not any(out.iterdir())
    assert "asthma.EUR.CUR0" in capsys.readouterr().err
    assert _run(repo, out, draft=True) == 0
    row = _read(out / "kriging_all_fits.tsv").set_index(["arm", "trait", "region_safe"]).loc[
        ("A3_1kg", "asthma", "CUR0")]
    assert (row.note, row.n_outliers) == ("no_outlier_keys", "NA")


# ---- T-E4: e5_diagnostics unchanged -----------------------------------------------------------------------------------
def _body(p):
    return "".join(ln for ln in Path(p).read_text().splitlines(keepends=True) if not ln.startswith("#"))


def test_te4_e5_diagnostics_body_unchanged(tmp_path):
    repo = tmp_path / "repo"
    build_tree(repo)
    assert _run(repo, tmp_path / "new", draft=True) == 0
    old_src = tmp_path / "old_src"
    shutil.copytree(REPO_ROOT / "src/python/ta_r4", old_src / "ta_r4", ignore=shutil.ignore_patterns("__pycache__"))
    for f in ("estimands.py", "run_aggregation.py"):
        (old_src / "ta_r4" / f).write_text(subprocess.run(
            ["git", "show", f"{PRE_159E_REF}:src/python/ta_r4/{f}"], cwd=REPO_ROOT, capture_output=True, text=True,
            check=True).stdout)
    code = ("import sys; sys.path[:0] = [sys.argv[1], sys.argv[4]]; import ta_r4; "
            "assert ta_r4.__file__.startswith(sys.argv[1]), ta_r4.__file__; "
            "from ta_r4.run_aggregation import run_aggregation; "
            "sys.exit(run_aggregation(sys.argv[2], sys.argv[3], draft=True))")
    p = subprocess.run([PY, "-B", "-c", code, str(old_src), str(repo), str(tmp_path / "old"),
                        str(REPO_ROOT / "src/python")], capture_output=True, text=True, cwd=tmp_path)
    assert p.returncode == 0, p.stderr[-3000:]
    new, old = _body(tmp_path / "new/e5_diagnostics.tsv"), _body(tmp_path / "old/e5_diagnostics.tsv")
    assert new == old and len(new.splitlines()) > 1


# ---- T-E5 / T-E6: FINAL cross-purity under the job guard -------------------------------------------------------------
@pytest.fixture
def guarded_repo(tmp_path):
    """final_repo: every fit records its catalog and panel and every input it reads is present and listed
    (fixtures.final_inputs, which also commits bin/r4_fire.sh before the lock): its cross-purity reaches the Rscript."""
    return final_repo(tmp_path)


def _scored(repo):
    """{fit arm: n fits} of the fixture fits FINAL scores, in CROSS_PURITY order: every inventory fit of a
    CROSS_PURITY fit arm except early exits and the D-24 HLA fits (no comparator panel)."""
    from ta_r4.run_aggregation import CROSS_PURITY

    out = {}
    for fit_arm, _, _ in CROSS_PURITY:
        for arm, trait, anc, region, _ in _inv(repo):
            if arm != fit_arm or (arm, region) == expected_fits.HLA:
                continue
            d = json.loads((Path(repo) / paths.fit_json(arm, trait, anc, region)).read_text())
            if d.get("status") not in estimands.EARLY_EXIT:
                out[arm] = out.get(arm, 0) + 1
    return out


def _recorders(events, rc=0):
    def guard(cmd, *, cwd, env):
        events.append(("guard", cmd, Path(cwd), env.get("CONDA_PREFIX")))
        return rc

    def purity(repo, rds, panel, allow_absent, *, rscript="Rscript", **kw):
        events.append(("rscript", Path(rds).parts[-4], rscript))
        return pd.DataFrame(columns=["cs"])

    return guard, purity


def test_te5_final_guards_each_fit_arm_before_its_first_rscript(guarded_repo, tmp_path):
    from ta_r4 import commands, job_guard
    from ta_r4.conda_job_env import job_env_dir

    repo = guarded_repo
    prefix = str(job_env_dir(repo / "envs/r_coloc.yml", r4_conda_prefix()))
    events = []
    guard, purity = _recorders(events)
    out = tmp_path / "out"
    assert _run(repo, out, guard_runner=guard, purity_runner=purity) == 0
    guards = [e for e in events if e[0] == "guard"]
    rs = [e for e in events if e[0] == "rscript"]
    scored = _scored(repo)
    assert list(dict.fromkeys(e[1] for e in rs)) == list(scored) and len(rs) == sum(scored.values()) > 2
    want = {a: commands.gate_command("production", arm=a, config=job_guard.merged_config_from_files(repo, a),
                                     label=f"aggregation.cross_purity.{a}", blas_pinned=True) for a in scored}
    assert [g[1] for g in guards] == [want[a] for a in dict.fromkeys(e[1] for e in rs)]
    for a in want:
        first_r = next(i for i, e in enumerate(events) if e[0] == "rscript" and e[1] == a)
        assert [i for i, e in enumerate(events) if e[0] == "guard" and e[1] == want[a]][0] < first_r
    assert all(g[2] == repo and g[3] == prefix for g in guards)
    assert all(os.path.realpath(Path(e[2]).parent.parent) == os.path.realpath(prefix) and Path(e[2]).name == "Rscript"
               for e in rs)
    head = (out / "kriging_all_fits.tsv").read_text().splitlines()
    assert head[0] == "# status=FINAL" and head[2] == "# guard=passed " + ",".join(scored)


def test_te6_guard_failure_is_exit_3_nothing_written(guarded_repo, tmp_path, capsys):
    events = []
    guard, purity = _recorders(events, rc=1)
    out = tmp_path / "out"
    assert _run(guarded_repo, out, guard_runner=guard, purity_runner=purity) == 3
    assert not out.exists() or not any(out.iterdir())
    assert not [e for e in events if e[0] == "rscript"]
    assert "job guard" in capsys.readouterr().err


def test_te6_draft_runs_no_guard_and_says_so(guarded_repo, tmp_path):
    from ta_r4.run_aggregation import TABLES

    events = []
    guard, purity = _recorders(events)
    out = tmp_path / "out"
    assert _run(guarded_repo, out, draft=True, guard_runner=guard, purity_runner=purity) == 0
    assert not [e for e in events if e[0] == "guard"]
    assert {e[2] for e in events if e[0] == "rscript"} == {"Rscript"}
    for t in TABLES:
        assert (out / f"{t}.tsv").read_text().splitlines()[2] == "# guard=not_run (DRAFT)", t


def test_te6_default_guard_runner_returns_the_exit_code(tmp_path):
    from ta_r4.run_aggregation import _run_guard

    assert _run_guard(["true"], cwd=tmp_path, env=dict(os.environ)) == 0
    assert _run_guard(["false"], cwd=tmp_path, env=dict(os.environ)) == 1
