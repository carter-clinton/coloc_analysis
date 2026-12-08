"""W3f 15.9b F2: FINAL refuses a fit whose cross-purity comparison panel is missing (the D-24 A3_ukb HLA_6p21 fits
excepted: note no_comparator_panel) and re-hashes every panel, sumstats file and catalog cross-purity will read
against its checksum manifest before any guard call or Rscript.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
import pytest

from .fixtures.final_inputs import path_bytes, write_provenance_records
from .test_run_aggregation import _run, final_repo
from .test_kriging_all_fits_and_aggregation_guard import _recorders

from ta_r4 import expected_fits, paths, verify_inputs

RES = "data/r4/results"


def _read(p):
    return pd.read_csv(p, sep="\t", comment="#", dtype=str, keep_default_na=False)


def _empty(out):
    return not out.exists() or not any(out.iterdir())


def _fit_jsons(repo, arm, region):
    return sorted((Path(repo) / RES / arm / "fine_mapping/susie").glob(f"*.EUR.{region}.json"))


def _set_n_cs_zero(repo, arm, region):
    for js in _fit_jsons(repo, arm, region):
        d = json.loads(js.read_text())
        d["credible_sets"] = {}
        d["min_abs_corr_sweep"] = [{"min_abs_corr": 0.5, "n_CS": 0, "cs_sizes": []}]
        js.write_text(json.dumps(d))


# ---- T-F2a: a missing non-HLA comparison panel ----------------------------------------------------------------------
@pytest.mark.parametrize("n_cs", ["n_cs_ge_1", "n_cs_0"])
def test_tf2a_final_refuses_a_missing_comparison_panel_draft_notes_it(tmp_path, capsys, n_cs):
    repo = final_repo(tmp_path)
    panel = paths.panel_path("A3_ukb", "CUR1")  # comparison panel of the A3_1kg CUR1 fits only
    if n_cs == "n_cs_0":
        _set_n_cs_zero(repo, "A3_1kg", "CUR1")
        write_provenance_records(repo)  # 15.9d F3: the mutated fits get their records again
    (repo / panel).unlink()
    events = []
    guard, purity = _recorders(events)
    out = tmp_path / "out"
    capsys.readouterr()
    assert _run(repo, out, guard_runner=guard, purity_runner=purity) == 3
    assert _empty(out) and not events
    err = capsys.readouterr().err
    assert "comparison panel missing" in err and "A3_1kg asthma.EUR.CUR1" in err and panel in err, err
    assert _run(repo, out, draft=True) == 0
    t = _read(out / "e4_cross_purity.tsv")
    sub = t[(t.fit_arm == "A3_1kg") & (t.panel_arm == "A3_ukb") & (t.region_safe == "CUR1")]
    assert len(sub) == len(_fit_jsons(repo, "A3_1kg", "CUR1")) > 0 and set(sub.note) == {"panel_missing"}
    if n_cs == "n_cs_0":
        e4 = _read(out / "e4_finemap_structure.tsv")
        assert set(e4[(e4.arm == "A3_1kg") & (e4.region_safe == "CUR1")].n_cs) == {"0"}


# ---- T-F2b: the D-24 exemption is keyed on (arm, region) ------------------------------------------------------------
def test_tf2b_hla_fit_without_comparator_panel_passes_with_its_note(tmp_path):
    repo = final_repo(tmp_path)
    arm, region = expected_fits.HLA
    js = repo / paths.fit_json(arm, "asthma", "EUR", region)
    assert len(json.loads(js.read_text())["credible_sets"]) > 0
    assert not (repo / paths.panel_path("A3_1kg", region)).exists()
    out = tmp_path / "out"
    assert _run(repo, out) == 0
    t = _read(out / "e4_cross_purity.tsv").set_index(["fit_arm", "panel_arm", "trait", "region_safe"])
    assert t.loc[(arm, "A3_1kg", "asthma", region), "note"] == "no_comparator_panel"


def _add_a3_1kg_hla_fit(repo):
    region = expected_fits.HLA[1]
    src = repo / paths.fit_json("A3_1kg", "asthma", "EUR", "CUR0")
    dst = repo / paths.fit_json("A3_1kg", "asthma", "EUR", region)
    dst.write_text(src.read_text())
    inv = repo / expected_fits.REL
    rows = inv.read_text().splitlines()
    inv.write_text("\n".join([rows[0], *sorted(rows[1:] + [f"A3_1kg\tasthma\tEUR\t{region}\tfalse"])]) + "\n")


def test_tf2b_a3_1kg_fit_at_the_hla_region_without_its_panel_is_refused(tmp_path, capsys):
    repo = final_repo(tmp_path, prepare=_add_a3_1kg_hla_fit)
    region = expected_fits.HLA[1]
    panel = paths.panel_path("A3_ukb", region)
    (repo / panel).unlink()
    events = []
    guard, purity = _recorders(events)
    out = tmp_path / "out"
    capsys.readouterr()
    assert _run(repo, out, guard_runner=guard, purity_runner=purity) == 3
    assert _empty(out) and not events
    err = capsys.readouterr().err
    assert "comparison panel missing" in err and f"A3_1kg asthma.EUR.{region}" in err and panel in err, err


# ---- T-F2c: a changed or unlisted input -----------------------------------------------------------------------------
INPUTS = {"panel": paths.panel_path("A3_ukb", "CUR0"),  # comparison panel only (no A3_ukb CUR0 fit)
          "fit_panel": paths.panel_path("A2_identity", "CUR0"),  # fit panel only (A2_identity is no panel arm)
          "sumstats": paths.sumstats_path("bmi", "EUR", "A3_1kg"),
          "catalog": paths.catalog_path("r4", "CUR0")}


@pytest.mark.parametrize("kind", list(INPUTS))
def test_tf2c_a_changed_input_is_refused_before_any_guard_or_rscript(tmp_path, capsys, kind):
    import hashlib

    repo = final_repo(tmp_path)
    rel = INPUTS[kind]
    want = hashlib.sha256(path_bytes(rel)).hexdigest()
    p = repo / rel
    b = bytearray(p.read_bytes())
    b[0] ^= 1
    p.write_bytes(bytes(b))
    got = hashlib.sha256(bytes(b)).hexdigest()
    events = []
    guard, purity = _recorders(events)
    out = tmp_path / "out"
    capsys.readouterr()
    assert _run(repo, out, guard_runner=guard, purity_runner=purity) == 3
    assert _empty(out) and not events
    err = capsys.readouterr().err
    assert f"{rel}: expected sha256 {want}, observed {got}" in err, err


@pytest.mark.parametrize("kind", list(INPUTS))
def test_tf2c_an_unlisted_input_is_refused(tmp_path, capsys, kind):
    rel = INPUTS[kind]
    repo = final_repo(tmp_path, omit={rel})
    events = []
    guard, purity = _recorders(events)
    out = tmp_path / "out"
    capsys.readouterr()
    assert _run(repo, out, guard_runner=guard, purity_runner=purity) == 3
    assert _empty(out) and not events
    assert f"{rel}: not in manifest" in capsys.readouterr().err


# ---- T-F2d: the verified set is the set the purity runner reads ------------------------------------------------------
def _wrap_verify(monkeypatch):
    calls = []
    real = verify_inputs.verify

    def wrapped(files, manifests, repo="."):
        calls.append((list(files), list(manifests)))
        return real(files, manifests, repo)

    monkeypatch.setattr(verify_inputs, "verify", wrapped)
    return calls


def test_tf2d_verified_set_equals_the_purity_runner_inputs(tmp_path, monkeypatch):
    repo = final_repo(tmp_path)
    calls = _wrap_verify(monkeypatch)
    seen = []

    def purity(repo_, rds, panel, allow_absent, *, fit_sumstats, fit_catalog, fit_panel, rscript="Rscript", **kw):
        seen.extend([panel, fit_panel, fit_sumstats, fit_catalog])
        return pd.DataFrame(columns=["cs"])

    assert _run(repo, tmp_path / "out", purity_runner=purity) == 0
    verified = {os.path.normpath(f) for files, _ in calls for f in files}
    handed = {os.path.normpath(os.path.relpath(p, repo)) for p in seen}
    assert verified == handed and len(handed) > 4
    calls.clear()
    seen.clear()
    assert _run(repo, tmp_path / "draft", draft=True, purity_runner=purity) == 0
    assert seen and not calls


# ---- T-F2e: direct _cross_purity callers keep panel_missing ----------------------------------------------------------
def test_tf2e_direct_cross_purity_keeps_the_panel_missing_note(tmp_path):
    from ta_r4.run_aggregation import _cross_purity

    hla_arm, hla_region = expected_fits.HLA
    keys = [("A2_identity", "R1"), ("A3_1kg", hla_region), (hla_arm, hla_region)]
    for arm, region in keys:
        rds = tmp_path / paths.fit_rds(arm, "bmi", "EUR", region)
        rds.parent.mkdir(parents=True, exist_ok=True)
        rds.write_text("x")
    fits = pd.DataFrame([{"arm": a, "status": "ok", "trait": "bmi", "ancestry": "EUR", "region_safe": r}
                         for a, r in keys])
    called = []
    for final in (True, False):
        t = _cross_purity(tmp_path, fits, lambda *a, **k: called.append(a), final=final)
        assert dict(zip(t.fit_arm, t.note)) == {"A2_identity": "panel_missing", "A3_1kg": "panel_missing",
                                                hla_arm: "no_comparator_panel"}
    t = _cross_purity(tmp_path, fits.iloc[:1], lambda *a, **k: called.append(a))  # the default (final) call
    assert t.note.tolist() == ["panel_missing"] and not called


# ---- T-F2f: an empty plan verifies nothing ---------------------------------------------------------------------------
def test_tf2f_empty_plan_verifies_nothing_and_reaches_build_tables(tmp_path, monkeypatch, capsys):
    from ta_r4 import run_aggregation as RA

    calls = _wrap_verify(monkeypatch)
    monkeypatch.setattr(RA.estimands, "output_status", lambda repo: "FINAL")
    monkeypatch.setattr(RA.estimands, "load_rules", lambda repo: {})
    monkeypatch.setattr(RA.estimands, "load_manifest", lambda repo: None)
    monkeypatch.setattr(RA.estimands, "load_rows", lambda repo, man: None)
    monkeypatch.setattr(RA.estimands, "load_fits", lambda repo, inventory: (RA.estimands.fit_frame([]), [], []))
    monkeypatch.setattr(RA.expected_fits, "load", lambda repo: [])
    monkeypatch.setattr(RA, "_coverage", lambda repo, man: ("", {}))
    monkeypatch.setattr(RA, "_qtl_coverage", lambda repo: [])
    monkeypatch.setattr(RA, "final_result_files", lambda repo, fits=None: [])  # 15.9d F3: no result files here
    monkeypatch.setattr(RA, "_provenance_problems", lambda repo, files: [])
    reached = []

    def boom(*a, **k):
        reached.append(1)
        raise RA.CrossPurityInputMismatch("reached build_tables")

    monkeypatch.setattr(RA, "build_tables", boom)
    assert RA.run_aggregation(tmp_path, tmp_path / "out") == 3
    assert reached and not calls
    assert "reached build_tables" in capsys.readouterr().err
