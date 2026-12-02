"""W3f 15.9 Range I2 (Codex F1): every QTL_A3 / QTL_A2 row doc written by run_qtl_group_r4.run_row records the
requested priors (p1, p2, p12) and the priors coloc used (p1/p2/p12_effective, priors_adjusted; null where coloc
returned none), on every method path. fallback_abf rows carry coloc.abf's priors (from the fallback output) at the top
level; the `fallback` sub-dict is unchanged. QTL_legacy docs are byte-identical to the pre-I2 runner.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from .conftest import REPO_ROOT

from ta_r4 import run_aggregation as RA
from ta_r4 import run_qtl_group_r4 as G

PRE_I2_REF = "b306c2b960a11cf6f8c7f7b290a1a38c9accfb72"  # HEAD before Range I2; never re-pin
RUNNER_REL = "src/python/ta_r4/run_qtl_group_r4.py"
REQ = ("p1", "p2", "p12")
EFF = ("p1_effective", "p2_effective", "p12_effective", "priors_adjusted")
PRI = {"p1": 1e-4, "p2": 1e-4, "p12": 5e-6, "overlap_min": 0.5, "trim_by_posterior": True, "p12_key": "p12_primary"}
NA_EFF = dict.fromkeys(EFF)
SUSIE_EFF = {"p1_effective": 1e-4, "p2_effective": 1e-4, "p12_effective": 5e-6, "priors_adjusted": False}
# coloc.abf adjusted p1 / p12 (n x p >= 1): distinct from the requested values and from the R no-CS output's NA
ABF_EFF = {"p1_effective": 1 / 12001, "p2_effective": 1e-4, "p12_effective": 1 / 12001, "priors_adjusted": True}
SUMMARY = {"PP.H0.abf": 0.01, "PP.H1.abf": 0.01, "PP.H2.abf": 0.01, "PP.H3.abf": 0.02, "PP.H4.abf": 0.95}

# path: (R exit code, LD_JOIN_FATAL reason or None, R doc status, R doc extra, expected method, expected top-level EFF)
PATHS = {
    "coloc_susie": (0, None, "success", {"n_cs_gwas": 1, "n_cs_qtl": 1, "summary": SUMMARY, **SUSIE_EFF},
                    "coloc_susie", SUSIE_EFF),
    "coloc_susie_empty": (0, None, "success", {"n_cs_gwas": 1, "n_cs_qtl": 1, "summary": [], **SUSIE_EFF},
                          "none", SUSIE_EFF),
    "coloc_susie_no_finite_h4": (0, None, "success", {"n_cs_gwas": 1, "n_cs_qtl": 1,
                                                      "summary": {**SUMMARY, "PP.H4.abf": None}, **SUSIE_EFF},
                                 "none", SUSIE_EFF),
    "fallback_no_qtl_cs": (0, None, "no_qtl_cs", {"n_cs_gwas": 1, "n_cs_qtl": 0, "summary": [], **NA_EFF},
                           "fallback_abf", ABF_EFF),
    "fallback_no_gwas_cs": (0, None, "no_gwas_cs", {"n_cs_gwas": 0, "n_cs_qtl": 0, "summary": [], **NA_EFF},
                            "fallback_abf", ABF_EFF),
    "coloc_susie_error": (0, None, "coloc_susie_error", {"n_cs_gwas": 1, "n_cs_qtl": 1, "summary": [],
                                                         "method": "none", "none_reason": "coloc_susie_error",
                                                         "error_message": "boom", **NA_EFF}, "none", NA_EFF),
    "too_few_snps": (0, None, "too_few_snps", {"n_cs_gwas": None, "n_cs_qtl": None, "summary": [], **NA_EFF},
                     "none", NA_EFF),
    "below_floor_panel_bridge": (1, "panel_bridge_below_threshold", None, None, "none", NA_EFF),
    "below_floor_qtl_orient": (1, "qtl_orient_below_threshold", None, None, "none", NA_EFF),
}


def _row(path):
    f = "G_" + path
    return {"qtl_row_id": f"FIX_1__EUR__tA__eqtl__Whole_Blood__{f}", "region_safe": "FIX_1", "trait": "tA",
            "source": "eqtl", "tissue": "Whole_Blood", "qtd": "QTD1", "gene_id": f, "molecular_trait_id": f}


def _r_doc(path, record):
    """run_qtl_coloc.R's output for `path`: the prior keys only under --record-priors-and-errors true."""
    rc, _, status, extra, _, _ = PATHS[path]
    d = {"status": status, "gene_id": "G_" + path, "tissue": "Whole_Blood", "n_snps_overlap": 50, "all_pairs": [],
         **extra}
    if record:
        d.update({k: PRI[k] for k in REQ})
    else:
        d = {k: v for k, v in d.items() if k not in EFF and k not in ("method", "none_reason", "error_message")}
    return d


def _fb_doc(record_eff=ABF_EFF, req=None):
    """run_coloc_pair_r4.R --mode qtl_abf output: requested priors + coloc.abf's $priors as *_effective."""
    return {"method": "fallback_abf", "mode": "qtl_abf", "n_snps": 50, **(req or {k: PRI[k] for k in REQ}),
            **record_eff, **{f"pp_h{i}": 0.2 for i in range(5)}}


def _stub(path, record, fb=None):
    rc, reason = PATHS[path][:2]

    def run(argv, **kw):
        if rc:
            return subprocess.CompletedProcess(argv, rc, "", f"[run_qtl_coloc] LD_JOIN_FATAL reason={reason} "
                                                             "region=FIX_1 ancestry=EUR\n")
        out = Path(argv[argv.index("--output") + 1])
        out.write_text(json.dumps((fb or _fb_doc()) if "--mode" in argv else _r_doc(path, record)))
        return subprocess.CompletedProcess(argv, 0, "", "")
    return run


def _run_row(runner, qtl_arm, path, tmp, fb=None):
    odir = Path(tmp) / qtl_arm / path
    odir.mkdir(parents=True)
    record = G.QTL_ARMS[qtl_arm]["record_priors_and_errors"] == "true"
    m = runner.run_row(qtl_arm, _row(path), "FIX_1", str(odir), str(odir), PRI, 1.0, run=_stub(path, record, fb))
    out = odir / f"{_row(path)['qtl_row_id']}.json"
    raw = out.read_bytes() if out.exists() else None
    shutil.rmtree(odir)
    return m, raw


@pytest.mark.parametrize("path", PATHS)
@pytest.mark.parametrize("qtl_arm", ["QTL_A3", "QTL_A2"])
def test_every_path_records_requested_and_used_priors(qtl_arm, path, tmp_path):
    m, raw = _run_row(G, qtl_arm, path, tmp_path)
    d = json.loads(raw)
    assert m == d["method"] == PATHS[path][4]
    assert {k: d[k] for k in REQ} == {k: PRI[k] for k in REQ}
    assert {k: d[k] for k in EFF} == PATHS[path][5]


@pytest.mark.parametrize("path", ["fallback_no_qtl_cs", "fallback_no_gwas_cs"])
def test_fallback_top_level_is_the_fallback_output_and_sub_dict_unchanged(path, tmp_path):
    m, raw = _run_row(G, "QTL_A3", path, tmp_path)
    d = json.loads(raw)
    assert d["fallback"] == _fb_doc()
    assert {k: d[k] for k in EFF} == {k: d["fallback"][k] for k in EFF}
    assert d["status"] == PATHS[path][2] and d["pp_h4"] == 0.2


def test_fallback_with_other_requested_priors_is_refused(tmp_path, capsys):
    fb = _fb_doc(req={"p1": 2e-4, "p2": 1e-4, "p12": 5e-6})
    m, raw = _run_row(G, "QTL_A3", "fallback_no_qtl_cs", tmp_path, fb=fb)
    assert m is None and raw is None
    assert "FALLBACK PRIORS MISMATCH" in capsys.readouterr().err


def _pre_i2_runner():
    src = subprocess.run(["git", "show", f"{PRE_I2_REF}:{RUNNER_REL}"], cwd=REPO_ROOT, capture_output=True,
                         text=True, check=True).stdout
    ns = {"__name__": "ta_r4._pre_i2_runner"}
    exec(compile(src, f"{PRE_I2_REF}:{RUNNER_REL}", "exec"), ns)
    return type("PreI2", (), {"run_row": staticmethod(ns["run_row"])})


@pytest.mark.parametrize("path", PATHS)
def test_legacy_docs_byte_identical_to_the_pre_i2_runner(path, tmp_path):
    new = _run_row(G, "QTL_legacy", path, tmp_path)
    old = _run_row(_pre_i2_runner(), "QTL_legacy", path, tmp_path)
    assert new == old and new[1] is not None
    assert not set(EFF) & set(json.loads(new[1]))


def test_consumers_accept_every_path_doc(tmp_path):
    repo = tmp_path / "repo"
    jd = repo / RA.QTL_JSON_DIR
    jd.mkdir(parents=True)
    ids = []
    for path in PATHS:
        _, raw = _run_row(G, "QTL_A3", path, tmp_path / "docs")
        rid = _row(path)["qtl_row_id"]
        (jd / f"{rid}.json").write_bytes(raw)
        ids.append(rid)
    (repo / "config/ta_r4").mkdir(parents=True)
    (repo / RA.QTL_MANIFEST).write_text("qtl_row_id\n" + "".join(f"{i}\n" for i in sorted(ids)))
    for arm in RA.QTL_ARMS:
        out = repo / RA.QTL_SUMMARY.format(arm=arm)
        p = subprocess.run([sys.executable, str(REPO_ROOT / "src/python/aggregate_qtl_coloc.py"), "--json-dir",
                            str(jd), "--manifest", str(repo / RA.QTL_MANIFEST), "--output", str(out),
                            "--with-method-columns"], capture_output=True, text=True)
        assert p.returncode == 0, p.stderr[-2000:]
        (repo / RA.QTL_TIERS.format(arm=arm)).write_text("\t".join(RA.TIER_COLS) + "\n")
    t = RA._read_tsv(repo / RA.QTL_SUMMARY.format(arm="QTL_A3")).set_index("qtl_coloc_id")
    assert {p: t.loc[_row(p)["qtl_row_id"], "method"] for p in PATHS} == {p: v[4] for p, v in PATHS.items()}
    assert RA._qtl_coverage(repo) == []


# ---- heavy: the real R scripts on the W3e fixture group -----------------------------------------------------------
@pytest.mark.r4_heavy
@pytest.mark.parametrize("qtl_arm", ["QTL_A3", "QTL_A2"])
def test_real_group_rows_record_requested_and_used_priors(qtl_arm, tmp_path):
    import os

    from .fixtures import qtl_group_fixture as F

    root = F.build(tmp_path / "root")
    old, env = os.getcwd(), os.environ.get("PATH")
    os.environ["PATH"] = F.r_env()["PATH"]
    os.chdir(root)
    try:
        counts, missing, extra = G.run_group(qtl_arm, F.REGION, "eqtl", F.QTD,
                                             manifest="config/ta_r4/qtl_manifest.tsv")
    finally:
        os.chdir(old)
        os.environ["PATH"] = env
    assert (counts, missing, extra) == ({"coloc_susie": 1, "fallback_abf": 3}, [], [])
    docs = [json.loads(p.read_text()) for p in sorted((root / G.out_dir(qtl_arm)).glob("*.json"))]
    assert len(docs) == 4
    for d in docs:
        assert [d[k] for k in REQ] == [PRI[k] for k in REQ], d["qtl_row_id"]
        if d["method"] == "fallback_abf":
            fb = d["fallback"]
            assert {k: d[k] for k in EFF} == {k: fb[k] for k in EFF}, d["qtl_row_id"]
            assert [fb[k] for k in REQ] == [d[k] for k in REQ]
            assert d["p1_effective"] is not None and d["priors_adjusted"] is not None
        else:
            assert d["method"] == "coloc_susie" and d["p1_effective"] is not None, d["qtl_row_id"]
