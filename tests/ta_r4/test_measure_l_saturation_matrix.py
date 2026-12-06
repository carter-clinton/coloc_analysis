"""15.9d F1 measurement (src/python/prelock_tools/measure_l_saturation_matrix.py + l_saturation_matrix.R).

Pins, on synthetic fixtures (tests/ta_r4/fixtures/cs_matrix.py; no pilot or production fit): the threshold window
m <= |r| < m (1 + eps) and its ulp band, the kept-matrix rule, OLD (Xcorr = R_fit) vs NEW (the kept matrix) sweep and
L_saturated, fidelity against the JSON written with run_susie_rss.R's serializer, subsampling, coverages, the no-fit
stubs and the write guards.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

from .conftest import REPO_ROOT
from .fixtures import cs_matrix as CM

from prelock_tools import measure_l_saturation_matrix as M
from ta_r4.arms import CURRENT_SCRIPT, LEGACY_SCRIPT

RS = CM.RSCRIPT
EPS = CM.EPS


def _run(root, rows, **kw):
    pol = sorted({r["policy"] for r in rows})
    return {x["label"]: x for x in M.run_fits(rows, rscript=RS, repo=root, work=Path(root) / "work", policies=pol,
                                                **kw)}


def _pair(root, name, r, **kw):
    """4 variants; pair (1, 2) at |r|, one 2-member component on it."""
    R = CM.pair_matrix(4, [(1, 2, r)])
    return CM.synthetic_fit(root, name, R=R, alpha=[[0.5, 0.5, 0.0, 0.0]], **kw)


@pytest.fixture(scope="module")
def synth(tmp_path_factory):
    root = tmp_path_factory.mktemp("lsat_synth")
    rows = {
        "w05": _pair(root, "w05", 0.50002),
        "w06": _pair(root, "w06", 0.6),
        "w09": CM.synthetic_fit(root, "w09", R=CM.pair_matrix(6, [(1, 2, 0.90005), (3, 4, 0.50002)]),
                                alpha=[[0.5, 0.5, 0, 0, 0, 0], [0, 0, 0.5, 0.5, 0, 0]]),
        "single": CM.synthetic_fit(root, "single", R=CM.pair_matrix(4, [(1, 2, 0.50002)]),
                                   alpha=[[1.0, 0.0, 0.0, 0.0]]),
        "ulp": _pair(root, "ulp", 0.5 * (1 + EPS) * (1 - 1e-13)),
        "round": CM.synthetic_fit(root, "round", R=CM.pair_matrix(6, [(1, 2, 0.7)]),
                                  alpha=[CM.alpha_row(6, {1: 0.512345, 2: 0.476543})]),
        "sub": CM.synthetic_fit(root, "sub", R=CM.pair_matrix(160, [(1, 2, 0.50002)], block=(range(1, 151), 0.6)),
                                alpha=[[1 / 150 if k <= 150 else 0.0 for k in range(1, 161)]], npur=100),
        "sub_exact": CM.synthetic_fit(root, "sub_exact",
                                      R=CM.pair_matrix(160, [(1, 2, 0.50002)], block=(range(1, 151), 0.6)),
                                      alpha=[[1 / 150 if k <= 150 else 0.0 for k in range(1, 161)]], npur=160),
        "cov": CM.synthetic_fit(root, "cov", R=CM.pair_matrix(8, [(1, 2, 0.7), (1, 3, 0.50002), (2, 3, 0.7),
                                                                 (4, 5, 0.50002)]),
                                alpha=[CM.alpha_row(8, {1: 0.5, 2: 0.42, 3: 0.075}), [0, 0, 0, 0.5, 0.5, 0, 0, 0]],
                                fit_coverage=0.9, coverage=0.95),
        "ident": _pair(root, "ident", 0.50002, status="non_converged;identity_fallback"),
        "ozero": _pair(root, "ozero", 0.50002, overlap_zero=True),
    }
    out = _run(root, list(rows.values()))
    return {"root": root, "rows": rows, "out": {k: out[r["fit"]] for k, r in rows.items()}}


# ---- T-M1 window and OLD / NEW -------------------------------------------------------------------------------------

def test_tm1_window_at_05_old_counts_new_drops(synth):
    o = synth["out"]["w05"]
    assert o["kept_matrix"] == "regularized"
    assert o["window_m"] == [0.5] and o["n_window_pairs"] == 1
    assert o["old_n_cs"] == [1, 1, 0] and o["new_n_cs"] == [1, 0, 0]
    assert o["old_L_saturated"] is True and o["new_L_saturated"] is False
    assert M.verdict(o) == "affected"


def test_tm1_no_window_old_equals_new(synth):
    o = synth["out"]["w06"]
    assert o["n_window_pairs"] == 0 and o["window_m"] == []
    assert o["old_full"] == o["new_full"] and o["old_n_cs"] == [1, 1, 0]


def test_tm1_window_at_09_only(synth):
    o = synth["out"]["w09"]
    assert o["kept_matrix"] == "regularized"
    assert o["window_m"] == [0.5, 0.9] and o["n_window_pairs"] == 2  # the 0.90005 pair hits 0.9 only
    assert o["old_n_cs"] == [2, 2, 1] and o["new_n_cs"] == [2, 1, 0]


def test_tm1_singleton_never_a_hit(synth):
    o = synth["out"]["single"]
    assert o["n_window_pairs"] == 0 and o["old_full"] == o["new_full"]
    assert M.verdict(o) == "unaffected_proven"


# ---- T-M8 ulp and coverages ----------------------------------------------------------------------------------------

def test_tm8_ulp_band(synth):
    o = synth["out"]["ulp"]
    assert o["n_ulp_pairs"] == 1
    assert M.verdict(o) == "possibly_affected_ulp"


def test_tm8_sweep_and_kept_coverages(synth):
    o = synth["out"]["cov"]
    assert o["coverage"] == 0.95 and o["fit_coverage"] == 0.9
    assert sorted(o["sweep_candidate_sizes"]) == [2, 3] and sorted(o["kept_candidate_sizes"]) == [2, 2]
    assert o["kept_matrix"] == "regularized"
    assert o["n_window_pairs"] == 2  # (1, 3) is in the 0.95 set only


# ---- T-M4 subsampling ----------------------------------------------------------------------------------------------

def test_tm4_subsampled_window_is_rng(synth):
    o = synth["out"]["sub"]
    assert o["subsampled"] is True and o["hits_subsampled"] == 1 and o["n_purity"] == 100
    assert M.verdict(o) == "possibly_affected_rng"
    assert M.fidelity(o, CURRENT_SCRIPT) == "NOT_EXACT"


def test_tm4_exact_purity_gives_exact_verdict(synth):
    o = synth["out"]["sub_exact"]
    assert o["subsampled"] is False and o["n_purity"] == 160 and o["hits_exact"] == 1
    assert o["kept_matrix"] == "regularized"
    assert M.verdict(o) == "affected"


# ---- T-M3 fidelity -------------------------------------------------------------------------------------------------

def test_tm3_fidelity_pass_with_4_digit_rounding(synth):
    o = synth["out"]["round"]
    rec = json.loads(o["rec_ser"])["min_abs_corr_sweep"][0]["cs_pip_sum"]
    full = json.loads(o["old_full"])["min_abs_corr_sweep"][0]["cs_pip_sum"]
    assert rec != full  # the recorded value is rounded to 4 digits
    assert M.fidelity(o, CURRENT_SCRIPT) == "PASS"


def _mutated(synth, tmp_path, name, edit):
    root = synth["root"]
    r = dict(synth["rows"][name])
    d = json.loads((root / r["fit"]).read_text())
    edit(d)
    new = f"mut_{name}_{tmp_path.name}.json"
    (root / new).write_text(json.dumps(d, indent=1))
    shutil.copy(root / r["rds"], root / new.replace(".json", ".fit.rds"))
    r.update(fit=new, rds=new.replace(".json", ".fit.rds"))
    return _run(root, [r])[new]


def test_tm3_changed_n_cs_fails(synth, tmp_path):
    def edit(d):
        d["min_abs_corr_sweep"][2]["n_CS"] = 7
    o = _mutated(synth, tmp_path, "round", edit)
    assert M.fidelity(o, CURRENT_SCRIPT) == "FAIL"
    assert any("n_CS" in x for x in M.fidelity_diff(o))


def test_tm3_changed_sizes_fails(synth, tmp_path):
    def edit(d):
        d["min_abs_corr_sweep"][0]["cs_sizes"] = 3
    o = _mutated(synth, tmp_path, "round", edit)
    assert json.loads(o["old_ser"])["min_abs_corr_sweep"][0]["n_CS"] == \
        json.loads(o["rec_ser"])["min_abs_corr_sweep"][0]["n_CS"]
    assert M.fidelity(o, CURRENT_SCRIPT) == "FAIL"


def test_tm3_legacy_mismatch_is_info_only(synth, tmp_path):
    def edit(d):
        d["L_saturated"] = not d["L_saturated"]
    o = _mutated(synth, tmp_path, "round", edit)
    assert M.fidelity(o, LEGACY_SCRIPT) == "FAIL_INFO"
    rec = {"fit": "x.json", "script": LEGACY_SCRIPT, "arm": "repro_routeL", "convergence_status": "non_converged",
           "raw": o, "json_sha256": "a", "fit_rds_sha256": "b", "panel_sha256": "c"}
    rows, _ = M.summarise([rec], manifest=tmp_path / "m.tsv", rows_out=tmp_path / "r.gz", counts_out=tmp_path / "c",
                          head="h", repo=tmp_path)
    assert rows[0]["fidelity"] == "FAIL_INFO"


def test_tm3_current_fail_stops_summary(synth, tmp_path):
    def edit(d):
        d["min_abs_corr_sweep"][2]["n_CS"] = 7
    o = _mutated(synth, tmp_path, "round", edit)
    rec = {"fit": "x.json", "script": CURRENT_SCRIPT, "arm": "repro_routeC", "convergence_status": "non_converged",
           "raw": o, "json_sha256": "a", "fit_rds_sha256": "b", "panel_sha256": "c"}
    with pytest.raises(M.FidelityStop, match="n_CS"):
        M.summarise([rec], manifest=tmp_path / "m.tsv", rows_out=tmp_path / "r.gz", counts_out=tmp_path / "c",
                    head="h", repo=tmp_path)


# ---- T-M6 scope, identity, guards, not measurable ------------------------------------------------------------------

def test_tm6_selection():
    docs = [(s, {"convergence_status": s}) for s in
            ("converged_primary", "converged_max_iter", "converged_regularized", "non_converged",
             "non_converged;identity_fallback", "converged_regularized;identity_fallback",
             "converged_primary;identity_fallback")] + [("none", {"status": "no_variants"}), ("null", None)]
    assert M.select_fits(docs) == ["converged_regularized", "non_converged", "non_converged;identity_fallback",
                                   "converged_regularized;identity_fallback"]


def test_tm6_identity_and_overlap_zero(synth):
    for k in ("ident", "ozero"):
        o = synth["out"][k]
        assert o["kept_matrix"] == "identity" and o["n_window_pairs"] == 0
        assert M.verdict(o) == "unaffected_proven"


@pytest.mark.parametrize("rel", ["data/r4/results/x/out", "data/r4/results", "config/ta_r4/x.tsv",
                                 "src/python/ta_r4/x.json",
                                 ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/"
                                 "panels_EUR_1kg_r4.tsv"])
def test_tm6_write_guard(rel, monkeypatch):
    with pytest.raises(ValueError):
        M.guard_out(rel, REPO_ROOT)
    monkeypatch.setattr(M.subprocess, "run", lambda *a, **k: pytest.fail("subprocess ran"))
    with pytest.raises(ValueError):
        M.run_fits([], rscript=RS, repo=REPO_ROOT, work=REPO_ROOT / rel, policies=[])


def test_tm6_guard_allows_scratch(tmp_path):
    M.guard_out(tmp_path / "x", tmp_path)
    M.guard_out(".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/"
                "l_saturation_matrix_measurement.tsv", REPO_ROOT)


def test_tm6_missing_inputs_not_measurable(synth, tmp_path):
    root = synth["root"]
    a = dict(synth["rows"]["w05"], rds="absent.fit.rds")
    b = dict(synth["rows"]["w05"], xcorr_rds="absent.R.rds")
    out = M.run_fits([a], rscript=RS, repo=root, work=tmp_path / "wa", policies=[a["policy"]])
    out += M.run_fits([b], rscript=RS, repo=root, work=tmp_path / "wb", policies=[b["policy"]])
    assert [M.verdict(o) for o in out] == ["not_measurable:missing_rds", "not_measurable:missing_panel"]
    assert all(M.fidelity(o, CURRENT_SCRIPT) == "NOT_MEASURED" for o in out)


# ---- T-M5 no fit ---------------------------------------------------------------------------------------------------

def test_tm5_measurement_leaves_no_sentinel(synth):
    root = synth["root"]
    assert not (root / "work" / "FIT_SENTINEL").exists()
    err = (root / "work" / "stderr.txt").read_text()
    for fn in ("susieR::susie", "susieR::susie_rss", "susieR::susie_suff_stat", "coloc::runsusie"):
        assert f"LSAT_STUB_INSTALLED {fn}\n" in err


@pytest.mark.parametrize("fn", ["susieR::susie", "susieR::susie_rss", "susieR::susie_suff_stat", "coloc::runsusie"])
def test_tm5_fitting_call_hits_the_stub(synth, tmp_path, fn):
    r = synth["rows"]["w05"]
    with pytest.raises(M.NoFitViolation, match="rc 97; sentinel True"):
        M.run_fits([r], rscript=RS, repo=synth["root"], work=tmp_path / "w", policies=[r["policy"]],
                   env_extra={"R4_LSAT_TEST_CALL": fn})
    assert (tmp_path / "w" / "FIT_SENTINEL").read_text().strip() == fn


def test_tm5_unverified_install_quits_98(synth, tmp_path):
    r = synth["rows"]["w05"]
    with pytest.raises(M.NoFitViolation, match="rc 98"):
        M.run_fits([r], rscript=RS, repo=synth["root"], work=tmp_path / "w", policies=[r["policy"]],
                   env_extra={"R4_LSAT_TEST_BAD_INSTALL": "1"})


# ---- T-M7 summary --------------------------------------------------------------------------------------------------

def _recs(synth, keys, script=CURRENT_SCRIPT):
    return [{"fit": synth["rows"][k]["fit"], "script": script, "arm": "repro_routeC", "task": "1",
             "convergence_status": synth["out"][k]["convergence_status"], "raw": synth["out"][k],
             "json_sha256": "j", "fit_rds_sha256": "r", "panel_sha256": "p"} for k in keys]


def test_tm7_manifest_columns_header_counts(synth, tmp_path):
    recs = _recs(synth, ["w05", "w06", "sub", "round"]) + _recs(synth, ["single"], LEGACY_SCRIPT)
    rows, trig = M.summarise(recs, manifest=tmp_path / "m.tsv", rows_out=tmp_path / "r.gz",
                             counts_out=tmp_path / "c.txt", head="abc123", repo=tmp_path)
    lines = (tmp_path / "m.tsv").read_text().splitlines()
    head = [ln for ln in lines if ln.startswith("#")]
    body = [ln for ln in lines if not ln.startswith("#")]
    assert head[0] == f"# eps {EPS!r}" and head[1] == "# measured_at abc123" and head[2].startswith("# rows_tsv_sha256 ")
    import hashlib
    assert head[2].split()[-1] == hashlib.sha256(("\n".join(body) + "\n").encode()).hexdigest()
    assert body[0].split("\t") == M.MANIFEST_COLS
    assert f"# count\t{CURRENT_SCRIPT}\taffected\t1" in head
    assert f"# count\t{CURRENT_SCRIPT}\tpossibly_affected_rng\t1" in head
    assert {r["fidelity"] for r in rows} <= set(M.FIDELITY)
    assert trig == "Q-159DF1 TRIGGER yes current_affected=1 current_possibly=1 current_not_measurable=0"
    assert (tmp_path / "c.txt").read_text().splitlines()[-1] == trig


def test_tm7_not_measurable_counts_toward_trigger(synth, tmp_path):
    raw = {"label": "x", "not_measurable": "missing_rds"}
    recs = [{"fit": "x.json", "script": CURRENT_SCRIPT, "arm": "a", "convergence_status": "non_converged", "raw": raw,
             "json_sha256": "", "fit_rds_sha256": "", "panel_sha256": ""}] + _recs(synth, ["w06"])
    rows, trig = M.summarise(recs, manifest=tmp_path / "m.tsv", rows_out=tmp_path / "r.gz",
                             counts_out=tmp_path / "c.txt", head="h", repo=tmp_path)
    nm = [r for r in rows if r["fit"] == "x.json"][0]
    assert nm["verdict"] == "not_measurable:missing_rds" and nm["fidelity"] == "NOT_MEASURED"
    assert trig.endswith("current_not_measurable=1") and "TRIGGER yes" in trig


def test_tm7_no_trigger_when_unaffected(synth, tmp_path):
    _, trig = M.summarise(_recs(synth, ["w06", "single"]), manifest=tmp_path / "m.tsv", rows_out=tmp_path / "r.gz",
                          counts_out=tmp_path / "c.txt", head="h", repo=tmp_path)
    assert trig.startswith("Q-159DF1 TRIGGER no ")


def test_tm7_duplicated_fit_is_an_error(synth, tmp_path):
    with pytest.raises(ValueError, match="duplicated"):
        M.summarise(_recs(synth, ["w06", "w06"]), manifest=tmp_path / "m.tsv", rows_out=tmp_path / "r.gz",
                    counts_out=tmp_path / "c.txt", head="h", repo=tmp_path)


# ---- T-M2 / T-M3 on fits written by the CURRENT_SCRIPT (forced ladder) ---------------------------------------------

@pytest.fixture(scope="module")
def scripted(tmp_path_factory):
    out = {}
    for case, keep, r in (("reg", "regularized", 0.50002), ("panel", "panel", 0.50002),
                          ("amb", "regularized", 0.6), ("conv_reg", "converged_regularized", 0.50002)):
        root = tmp_path_factory.mktemp(f"lsat_script_{case}")
        CM.toy_region(root, pairs=((1, 2, r),))
        row = CM.script_fit(root, keep)
        out[case] = {"root": root, "row": row, "raw": _run(root, [row])[row["fit"]]}
    return out


def test_tm2_kept_matrix_regularized(scripted):
    s = scripted["reg"]
    assert s["row"]["json_doc"]["convergence_status"] == "non_converged"
    assert s["raw"]["kept_matrix"] == "regularized"
    assert M.verdict(s["raw"]) == "affected"
    assert s["raw"]["old_n_cs"][1] == 1 and s["raw"]["new_n_cs"][1] == 0


def test_tm2_kept_matrix_panel_fallback(scripted):
    s = scripted["panel"]
    assert s["row"]["json_doc"]["convergence_status"] == "non_converged"
    assert s["raw"]["kept_matrix"] == "panel_fallback"
    assert s["raw"]["old_full"] == s["raw"]["new_full"] and M.verdict(s["raw"]) == "unaffected_proven"


def test_tm2_ambiguous_is_unaffected(scripted):
    s = scripted["amb"]
    assert s["raw"]["kept_matrix"] == "ambiguous" and s["raw"]["n_window_pairs"] == 0
    assert M.verdict(s["raw"]) == "unaffected_proven"


def test_tm2_converged_regularized(scripted):
    s = scripted["conv_reg"]
    assert s["row"]["json_doc"]["convergence_status"] == "converged_regularized"
    assert s["raw"]["kept_matrix"] == "regularized" and M.verdict(s["raw"]) == "affected"


def test_tm3_fidelity_pass_on_script_written_json(scripted):
    for case, s in scripted.items():
        assert s["raw"]["exact_purity"] is True, case
        assert M.fidelity(s["raw"], CURRENT_SCRIPT) == "PASS", (case, s["raw"]["old_ser"], s["raw"]["rec_ser"])


def test_tm6_unmapped_name_is_not_measurable(scripted, tmp_path):
    s = scripted["reg"]
    root = s["root"]
    bad = tmp_path / "bad.fit.rds"
    subprocess.run([RS, "-e", f'f <- readRDS("{root / s["row"]["rds"]}"); colnames(f$alpha)[1:2] <- c("zz:1", "zz:2"); '
                              f'names(f$pip)[1:2] <- c("zz:1", "zz:2"); saveRDS(f, "{bad}")'],
                   check=True, capture_output=True)
    row = dict(s["row"], rds=str(bad))
    row.pop("json_doc")
    o = M.run_fits([row], rscript=RS, repo=root, work=tmp_path / "w", policies=[row["policy"]])[0]
    assert M.verdict(o) == "not_measurable:unmapped_names:2"
    assert M.fidelity(o, CURRENT_SCRIPT) == "NOT_MEASURED"
