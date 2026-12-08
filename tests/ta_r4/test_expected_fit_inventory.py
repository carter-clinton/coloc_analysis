"""W3f 15.9 R6: the frozen expected-fit inventory and the aggregation's reconciliation of fits against it.

config/ta_r4/expected_fits.tsv = measure_fit_eligibility.fit_keys (every production arm x trait of every admissible
pair-manifest row) + the A3_ukb HLA_6p21 exploratory fits (traits of the EUR HLA_6p21 pair-manifest rows). FINAL
aggregation exits 3 on a missing or extra fit JSON or a missing RDS of a fit that is not an early exit; DRAFT prints
and builds the fit tables over the inventory. EARLY_EXIT / NONE_REASONS hold what the producers emit.
"""
from __future__ import annotations

import csv
import json
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from .conftest import REPO_ROOT
from .fixtures.estimand_fixtures import doc, manifest, mrow
from .fixtures.final_inputs import write_provenance_records
from .test_run_aggregation import PY, TABLES, _run, build_tree, final_repo
from .test_susie_ladder_none_and_kriging_keys import base  # noqa: F401  (T-B1 fixture, T-D6)

from ta_r4 import estimands, paths

PRE_159D_REF = "4a6e0feac50c2c12ffea0aac5921ce215ad908bd"  # HEAD before Range D (load_fits over observed fits)
FIT_TABLES = ("e4_finemap_structure", "e4_no_cs_rate", "e5_diagnostics", "hla_exploratory")
#: W5a: 145 per EUR arm, A3_ukb 150 (145 + 5 HLA_6p21 exploratory), 730 EUR; W5c: 30 per AFR arm, 90 AFR
W5_COUNTS = {"A3_1kg": 145, "A2_identity": 145, "A3_ukb": 150, "A3_ukb_isect": 145, "A3_1kg_isect": 145,
             "AFR661_A3": 30, "AFR661_A2": 30, "AFR504_A3": 30}


def _inv_rows(repo=REPO_ROOT):
    with open(Path(repo) / "config/ta_r4/expected_fits.tsv", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


# ---- T-D3: the committed inventory is re-derivable ------------------------------------------------------------------
def test_td3_committed_inventory_equals_build():
    from ta_r4 import expected_fits

    assert (REPO_ROOT / expected_fits.REL).read_text() == expected_fits.build(REPO_ROOT)


def test_td3_rows_are_fit_keys_plus_the_hla_exploratory_fits():
    from ta_r4.measure_fit_eligibility import fit_keys

    with open(REPO_ROOT / "config/ta_r4/pair_manifest.tsv", newline="") as fh:
        hla = {t for r in csv.DictReader(fh, delimiter="\t") if r["ancestry"] == "EUR" and r["region_safe"] == "HLA_6p21"
               for t in (r["trait_a"], r["trait_b"])}
    rows = _inv_rows()
    keys = [(r["arm"], r["trait"], r["ancestry"], r["region_safe"]) for r in rows]
    assert len(rows) == len(set(keys)) == len(fit_keys(REPO_ROOT)) + len(hla)
    assert {k for k, r in zip(keys, rows) if r["exploratory"] == "false"} == set(fit_keys(REPO_ROOT))
    assert {k for k, r in zip(keys, rows) if r["exploratory"] == "true"} == {("A3_ukb", t, "EUR", "HLA_6p21")
                                                                            for t in hla}
    assert keys == sorted(keys)


def test_td3_per_arm_counts_equal_the_w5_statements():
    n = pd.Series([r["arm"] for r in _inv_rows()]).value_counts().to_dict()
    assert n == W5_COUNTS
    assert sum(n.values()) == 820


def test_td3_cli_check():
    p = subprocess.run([PY, "-B", "-m", "ta_r4.expected_fits", "--check", "--repo", str(REPO_ROOT)],
                       cwd=REPO_ROOT / "src/python", capture_output=True, text=True)
    assert p.returncode == 0, p.stdout + p.stderr


# ---- T-D4: FINAL refuses a fit gap ----------------------------------------------------------------------------------
FIT = "data/r4/results/A3_1kg/fine_mapping/susie/asthma.EUR.CUR0.json"


def _gap(repo, case):
    """Apply one gap to a final_repo fixture; return the text the refusal must name."""
    if case == "missing_json":
        (repo / FIT).unlink()
        return "asthma.EUR.CUR0"
    if case == "extra_json":
        p = repo / "data/r4/results/A3_ukb_isect/fine_mapping/susie/asthma.EUR.CUR0.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text((repo / FIT).read_text())
        return "A3_ukb_isect"
    if case == "missing_rds":
        (repo / FIT.replace(".json", ".fit.rds")).unlink()
        return "asthma.EUR.CUR0"
    raise ValueError(case)


@pytest.mark.parametrize("case", ["missing_json", "extra_json", "missing_rds"])
def test_td4_final_refuses_a_fit_gap_and_draft_lists_it(tmp_path, capsys, case):
    repo = final_repo(tmp_path)
    out = tmp_path / "out"
    assert _run(repo, out) == 0
    shutil.rmtree(out)
    capsys.readouterr()
    name = _gap(repo, case)
    write_provenance_records(repo)  # 15.9d F3: the mutated results get their records again
    assert _run(repo, out) == 3
    assert not out.exists() or not any(out.iterdir())
    err = capsys.readouterr().err
    assert name in err and "FINAL refused" in err, err
    assert _run(repo, out, draft=True) == 0
    assert name in capsys.readouterr().err
    assert sorted(p.name for p in out.iterdir()) == sorted(f"{t}.tsv" for t in TABLES)


def test_td4_final_refuses_without_an_inventory(tmp_path, capsys, monkeypatch):
    from ta_r4 import run_aggregation as RA

    repo = tmp_path / "repo"
    build_tree(repo)
    (repo / "config/ta_r4/expected_fits.tsv").unlink()
    out = tmp_path / "out"
    assert _run(repo, out, draft=True) == 0
    assert "expected_fits.tsv" in capsys.readouterr().err
    shutil.rmtree(out)
    monkeypatch.setattr(RA.estimands, "output_status", lambda repo: "FINAL")
    assert _run(repo, out) == 3
    assert not out.exists() or not any(out.iterdir())
    assert "expected_fits.tsv" in capsys.readouterr().err


def test_td4_early_exit_needs_no_rds(tmp_path):
    repo = final_repo(tmp_path)
    (repo / FIT).write_text(json.dumps({"status": "too_many_variants"}))
    (repo / FIT.replace(".json", ".fit.rds")).unlink()
    write_provenance_records(repo)  # 15.9d F3: the mutated results get their records again
    assert _run(repo, tmp_path / "out") == 0


# ---- T-D5: the fit tables are built over the inventory --------------------------------------------------------------
def _body(p):
    return "".join(ln for ln in Path(p).read_text().splitlines(keepends=True) if not ln.startswith("#"))


def _git_show(path):
    return subprocess.run(["git", "show", f"{PRE_159D_REF}:{path}"], cwd=REPO_ROOT, capture_output=True, text=True,
                          check=True).stdout


def test_td5_inventory_tables_equal_the_pre_change_tables(tmp_path):
    repo = tmp_path / "repo"
    build_tree(repo)
    assert _run(repo, tmp_path / "new", draft=True) == 0
    old_src = tmp_path / "old_src"
    shutil.copytree(REPO_ROOT / "src/python/ta_r4", old_src / "ta_r4", ignore=shutil.ignore_patterns("__pycache__"))
    for f in ("estimands.py", "run_aggregation.py"):
        (old_src / "ta_r4" / f).write_text(_git_show(f"src/python/ta_r4/{f}"))
    code = ("import sys; sys.path[:0] = [sys.argv[1], sys.argv[4]]; import ta_r4; "
            "assert ta_r4.__file__.startswith(sys.argv[1]), ta_r4.__file__; "
            "from ta_r4.run_aggregation import run_aggregation; "
            "sys.exit(run_aggregation(sys.argv[2], sys.argv[3], draft=True))")
    p = subprocess.run([PY, "-B", "-c", code, str(old_src), str(repo), str(tmp_path / "old"),
                        str(REPO_ROOT / "src/python")], capture_output=True, text=True, cwd=tmp_path)
    assert p.returncode == 0, p.stderr[-3000:]
    for t in FIT_TABLES:
        assert _body(tmp_path / "new" / f"{t}.tsv") == _body(tmp_path / "old" / f"{t}.tsv"), t


def test_td5_a_missing_fit_keeps_its_inventory_row(tmp_path):
    repo = tmp_path / "repo"
    build_tree(repo)
    inv = [(r["arm"], r["trait"], r["ancestry"], r["region_safe"]) for r in _inv_rows(repo)]
    (repo / FIT).unlink()
    (repo / "data/r4/results/A3_ukb/fine_mapping/susie/bmi.EUR.CUR0.json").write_text((repo / FIT.replace(
        "asthma", "bmi")).read_text())  # an extra fit is not in any table
    out = tmp_path / "out"
    assert _run(repo, out, draft=True) == 0
    e4 = pd.read_csv(out / "e4_finemap_structure.tsv", sep="\t", comment="#", dtype=str, keep_default_na=False)
    assert list(zip(e4.arm, e4.trait, e4.ancestry, e4.region_safe)) == inv
    miss = e4[(e4.arm == "A3_1kg") & (e4.trait == "asthma") & (e4.region_safe == "CUR0")]
    assert miss.status.tolist() == ["missing"]
    e5 = pd.read_csv(out / "e5_diagnostics.tsv", sep="\t", comment="#", dtype=str, keep_default_na=False)
    assert len(e5) == sum(1 for k in inv if k[0] in ("A3_1kg", "A3_ukb"))


# ---- T-D6: the statuses the producers emit are in EARLY_EXIT / NONE_REASONS -----------------------------------------
def _drops(none_reason):
    m = manifest([mrow("REG", "EUR", p) for p in (("asthma", "bmi"), ("asthma", "t2d"))])
    docs = [doc(r, a, "p12_primary", 0.9) for r in m.row_id for a in ("A2_identity", "A3_1kg")]
    if none_reason is not None:
        docs[0].update(method="none", none_reason=none_reason, n_cs_a=None, n_cs_b=None,
                       **{k: None for k in (*estimands.PP_COLS, "pp_h4_max")})
    rows = estimands.build_rows(docs, m)
    t = estimands.row_drop_table(rows, m, [("A2_identity", "A3_1kg", "v", "both methods coloc_susie")],
                                 ("p12_primary",))
    return t.set_index("side")


@pytest.fixture(scope="module")
def coloc_error_reason():
    from .test_coloc_effective_priors_and_error_none import _ERROR, _core

    return _core(_ERROR)["forced"]["none_reason"]


def test_td6_coloc_susie_error_is_a_none_reason(coloc_error_reason):
    assert coloc_error_reason in estimands.NONE_REASONS
    assert _drops(None).loc["x", "n_none_coloc_susie_error"] == 0
    d = _drops(coloc_error_reason)
    assert d.loc["x", "n_none_coloc_susie_error"] == 1 and d.loc["x", "n_method_none"] == 1


def test_td6_ladder_exhausted_coloc_row_is_a_fit_early_exit(tmp_path_factory, tmp_path):
    from .fixtures.build_toy_workflow import pair_session_root
    from .test_coloc_effective_priors_and_error_none import _cmd, _doc, _early_root

    root = _early_root(pair_session_root(tmp_path_factory, with_fits=False), tmp_path,
                       ("ladder_exhausted", "ladder_exhausted"))
    reason = _doc(root, _cmd(root, "susie"))["none_reason"]
    assert reason.split(":", 1)[0] in estimands.NONE_REASONS
    assert _drops(reason).loc["x", "n_none_fit_early_exit"] == 1


@pytest.mark.r4_heavy
def test_td6_ladder_exhausted_fit_status_is_an_early_exit(base, tmp_path):
    from . import test_susie_ladder_none_and_kriging_keys as B
    from ta_r4 import run_aggregation as RA

    root = B._case(base, tmp_path)
    p, d = B._fit(root, B._wrapped(B._argv(), B._NON_IDENTITY_STOPS))
    assert p.returncode == 0, p.stderr[-2000:]
    status = d["status"]
    assert status in estimands.EARLY_EXIT
    fits = estimands.fit_frame([(B.ARM, B.TRAIT, B.ANC, B.REGION, d)])
    t = estimands.e4_no_cs_rate(pd.DataFrame(columns=["label", "row_id", "n_cs_a", "n_cs_b", "ancestry",
                                                      "row_class", "p12_key", "region_safe"]), fits)
    assert t.loc[t.level == "fit", "n_early_exit"].tolist() == [1]
    called = []
    purity = RA._cross_purity(root, fits.assign(arm="A2_identity"), lambda *a, **k: called.append(a), final=True)
    assert purity.note.tolist() == ["early_exit"] and not called
