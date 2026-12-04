"""W3f 15.9b F5 consumers (Carter Q-159REV Q4; Q-159REVINT Q2 'Like R9 rows', Q3 'Data outcomes only').

run_qtl_group_r4: QTL_A3 / QTL_A2 fallbacks run with --abf-error-none true; a fallback output with method none and
none_reason coloc_abf_error (exit 0) is a recorded none row (status coloc_abf_error) once the FALLBACK SET / PRIORS
MISMATCH checks pass; any other fallback outcome stays a hard failure. QTL_legacy argv and docs are byte-identical to
the start commit's runner. estimands: no_shared_variants and coloc_abf_error are NONE_REASONS; the rows count in the
drop table (n_output, n_method_none, n_none_*) and in exact coverage, and are in no rate denominator.
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest
import yaml

from .conftest import REPO_ROOT
from .fixtures.estimand_fixtures import doc, manifest, mrow

from ta_r4 import estimands
from ta_r4 import run_qtl_group_r4 as G

START_REF = "22983f3715330ded6ec90a6d9843acfafa9050d8"  # data/r4/tmp/w3f/q159/fo/start_15_9b.txt; never re-pin
RUNNER_REL = "src/python/ta_r4/run_qtl_group_r4.py"
FLAG = "--abf-error-none"
K = "p12_primary"
REQ = ("p1", "p2", "p12")
EFF = ("p1_effective", "p2_effective", "p12_effective", "priors_adjusted")
PRI = {"p1": 1e-4, "p2": 1e-4, "p12": 5e-6, "overlap_min": 0.5, "trim_by_posterior": True, "p12_key": K}
RULES = yaml.safe_load((REPO_ROOT / "config/ta_r4/decision_rules.yaml").read_text())
A1_RULE = RULES["confirmatory"]["both_have_cs"]["A1_matched_vs_A3_1kg"]
NEW = ("no_shared_variants", "coloc_abf_error")


def _row(f="G1"):
    return {"qtl_row_id": f"FIX_1__EUR__tA__eqtl__Whole_Blood__{f}", "region_safe": "FIX_1", "trait": "tA",
            "source": "eqtl", "tissue": "Whole_Blood", "qtd": "QTD1", "gene_id": f, "molecular_trait_id": f}


def _start_runner():
    src = subprocess.run(["git", "show", f"{START_REF}:{RUNNER_REL}"], cwd=REPO_ROOT, capture_output=True, text=True,
                         check=True).stdout
    ns = {"__name__": "ta_r4._start_15_9b_runner"}
    exec(compile(src, f"{START_REF}:{RUNNER_REL}", "exec"), ns)
    return type("Start", (), {"run_row": staticmethod(ns["run_row"]), "abf_command": staticmethod(ns["abf_command"])})


# ---- T-F5g: argv -----------------------------------------------------------------------------------------------------
def test_tf5g_flag_passed_for_qtl_a3_and_a2_only():
    for qtl_arm in G.QTL_ARMS:
        cmd = G.abf_command(qtl_arm, _row(), "FIX_1", "OUT", 1.0, "qtl_n_cs==0")
        if qtl_arm == "QTL_legacy":
            assert FLAG not in cmd
        else:
            assert cmd.count(FLAG) == 1 and cmd[cmd.index(FLAG) + 1] == "true", qtl_arm


def test_tf5g_legacy_argv_equals_the_start_commits():
    old = _start_runner()
    for reason in ("qtl_n_cs==0", "gwas_n_cs==0&qtl_n_cs==0"):
        assert (G.abf_command("QTL_legacy", _row(), "FIX_1", "OUT", 1.0, reason)
                == old.abf_command("QTL_legacy", _row(), "FIX_1", "OUT", 1.0, reason))


# ---- T-F5h / T-F5i: run_row on injected R outputs --------------------------------------------------------------------
def _r_doc(status, record):
    n_cs = (1, 1) if status == "success" else (1, 0)
    d = {"status": status, "gene_id": "G1", "tissue": "Whole_Blood", "n_snps_overlap": 50, "all_pairs": [],
         "n_cs_gwas": n_cs[0], "n_cs_qtl": n_cs[1], "summary": []}
    if status == "success":
        d["summary"] = {"PP.H0.abf": 0.01, "PP.H1.abf": 0.01, "PP.H2.abf": 0.01, "PP.H3.abf": 0.02, "PP.H4.abf": 0.95}
    if record:
        d.update({k: PRI[k] for k in REQ})
        d.update({"p1_effective": 1e-4, "p2_effective": 1e-4, "p12_effective": 5e-6, "priors_adjusted": False}
                 if status == "success" else dict.fromkeys(EFF))
    return d


def _fb(kind="none", n_snps=50, req=None, reason="coloc_abf_error"):
    """run_coloc_pair_r4.R --mode qtl_abf output: a success, or the coloc.abf-error none output (T-F5e)."""
    d = {"row_id": "r", "arm": "QTL_A3", "mode": "qtl_abf", "method": "fallback_abf" if kind == "ok" else "none"}
    if kind != "ok":
        d.update(none_reason=reason, error_message="abf-injected")
    d.update({"fallback_reason": "qtl_n_cs==0", **(req or {k: PRI[k] for k in REQ})})
    if kind == "ok":
        d.update({"p1_effective": 1 / 12001, "p2_effective": 1e-4, "p12_effective": 1 / 12001, "priors_adjusted": True,
                  "n_snps": n_snps, "variant_set_sha256": "ab", **{f"pp_h{i}": 0.2 for i in range(5)}})
    else:
        d.update({**dict.fromkeys(EFF), "n_snps": n_snps, "variant_set_sha256": "ab",
                  **dict.fromkeys(f"pp_h{i}" for i in range(5))})
    return {**d, "summary": [] if kind != "ok" else {"nsnps": n_snps}}


def _stub(status, record, fb=None, fb_rc=0, ld_fatal=None):
    seen = []

    def run(argv, **kw):
        seen.append(list(argv))
        if ld_fatal and "--mode" not in argv:
            return subprocess.CompletedProcess(argv, 1, "", f"[run_qtl_coloc] LD_JOIN_FATAL reason={ld_fatal} "
                                                            "region=FIX_1 ancestry=EUR\n")
        if "--mode" in argv and fb_rc:
            return subprocess.CompletedProcess(argv, fb_rc, "", "Error: injected fallback failure\n")
        out = Path(argv[argv.index("--output") + 1])
        out.write_text(json.dumps(fb if "--mode" in argv else _r_doc(status, record)))
        return subprocess.CompletedProcess(argv, 0, "", "")
    run.seen = seen
    return run


def _run_row(runner, qtl_arm, tmp, status="no_qtl_cs", fb=None, fb_rc=0, ld_fatal=None, tag="x"):
    odir = Path(tmp) / f"{qtl_arm}_{tag}"
    odir.mkdir(parents=True)
    record = G.QTL_ARMS[qtl_arm]["record_priors_and_errors"] == "true"
    stub = _stub(status, record, fb, fb_rc, ld_fatal)
    m = runner.run_row(qtl_arm, _row(), "FIX_1", str(odir), str(odir), PRI, 1.0, run=stub)
    out = odir / f"{_row()['qtl_row_id']}.json"
    raw = out.read_bytes() if out.exists() else None
    shutil.rmtree(odir)  # the same path serves the next runner (argv carry it)
    return m, raw, stub.seen


@pytest.mark.parametrize("qtl_arm", ["QTL_A3", "QTL_A2"])
def test_tf5h_coloc_abf_error_fallback_is_a_recorded_none_row(qtl_arm, tmp_path):
    fb = _fb()
    m, raw, seen = _run_row(G, qtl_arm, tmp_path, fb=fb)
    assert m == "none" and raw is not None
    d = json.loads(raw)
    assert (d["method"], d["status"], d["none_reason"]) == ("none", "coloc_abf_error", "coloc_abf_error")
    assert d["error_message"] == "abf-injected"
    assert d["fallback_reason"] == "qtl_n_cs==0" and d["fallback"] == fb
    assert d["fallback_argv"] == seen[1] and FLAG in d["fallback_argv"]
    assert all(d[k] is None for k in EFF) and all(d[f"pp_h{i}"] is None for i in range(5))
    assert {k: d[k] for k in REQ} == {k: PRI[k] for k in REQ}
    import aggregate_qtl_coloc as A
    assert A.method_columns(d, "x.json")["none_status"] == "coloc_abf_error"


@pytest.mark.parametrize("case", ["set_mismatch", "priors_mismatch", "other_reason", "nonzero_exit"])
def test_tf5h_other_fallback_outcomes_stay_hard_failures(case, tmp_path, capsys):
    kw = {"set_mismatch": {"fb": _fb(n_snps=49)},
          "priors_mismatch": {"fb": _fb(req={"p1": 2e-4, "p2": 1e-4, "p12": 5e-6})},
          "other_reason": {"fb": _fb(reason="no_shared_variants")},
          "nonzero_exit": {"fb": _fb(), "fb_rc": 1}}[case]
    m, raw, _ = _run_row(G, "QTL_A3", tmp_path, **kw)
    assert m is None and raw is None
    err = capsys.readouterr().err
    want = {"set_mismatch": "FALLBACK SET MISMATCH", "priors_mismatch": "FALLBACK PRIORS MISMATCH",
            "other_reason": "FALLBACK FAILED", "nonzero_exit": "FALLBACK FAILED"}[case]
    assert want in err, err


LEGACY_CASES = {"success": {"status": "success", "fb": None},
                "no_cs_fallback": {"status": "no_qtl_cs", "fb": _fb("ok")},
                "below_floor": {"ld_fatal": "panel_bridge_below_threshold"},
                "fallback_failure": {"status": "no_qtl_cs", "fb": _fb("ok"), "fb_rc": 1}}


@pytest.mark.parametrize("case", LEGACY_CASES)
def test_tf5i_legacy_docs_byte_identical_to_the_start_runner(case, tmp_path):
    new = _run_row(G, "QTL_legacy", tmp_path, tag=case, **LEGACY_CASES[case])
    old = _run_row(_start_runner(), "QTL_legacy", tmp_path, tag=case, **LEGACY_CASES[case])
    assert new[:2] == old[:2] and new[2] == old[2]
    assert (new[1] is None) == (case == "fallback_failure")
    assert all(FLAG not in a for a in new[2])


# ---- T-F5j: none reasons, drop table, denominators -------------------------------------------------------------------
def test_tf5j_none_reasons_hold_what_the_producer_emits():
    from .test_abf_failure_none import _core

    c = _core()
    emitted = {c[k]["none_reason"] for k in ("nokey_a1", "nokey_fb", "err_a1", "err_fb")}
    assert emitted == set(NEW)
    assert set(NEW) <= set(estimands.NONE_REASONS)


def _none(row_id, label, reason, **kw):
    d = doc(row_id, label, K, 0.0, method=None if label.startswith("A1_") else "none", n_cs=kw.pop("n_cs", (1, 1)))
    d.update(method="none", pp_h4=None, pp_h4_max=None, none_reason=reason, **kw)
    return d


def _fixture():
    """R1, 3 rows; X = A1_matched, ref = A3_1kg.
    r1: A1 matched,                       A3 coloc_susie   -> paired, finite
    r2: A1 none no_shared_variants,       A3 coloc_susie   -> paired, not finite
    r3: A1 matched,                       A3 none coloc_abf_error (zero-CS fallback) -> paired, not finite"""
    m = manifest([mrow("R1", "EUR", p) for p in (("asthma", "bmi"), ("asthma", "t2d"), ("bmi", "t2d"))])
    r1, r2, r3 = m.row_id
    docs = [doc(r1, "A1_matched", K, 0.9), doc(r1, "A3_1kg", K, 0.85),
            _none(r2, "A1_matched", "no_shared_variants", n_snps=0), doc(r2, "A3_1kg", K, 0.3),
            doc(r3, "A1_matched", K, 0.2),
            _none(r3, "A3_1kg", "coloc_abf_error", n_cs=(0, 2), fallback_reason="n_cs_a==0", error_message="e")]
    return m, estimands.build_rows(docs, m)


def test_tf5j_drop_table_counts_the_new_none_rows():
    m, rows = _fixture()
    t = estimands.row_drop_table(rows, m, [("A1_matched", "A3_1kg", "matched", A1_RULE)], [K],
                                 a1_varset="matched").set_index("side")
    x, r = t.loc["x"], t.loc["ref"]
    got = lambda s, cols: [int(s[c]) for c in cols]  # noqa: E731
    cols = ["n_expected", "n_output", "n_a1", "n_coloc_susie", "n_fallback", "n_method_none",
            "n_none_no_shared_variants", "n_none_coloc_abf_error", "n_paired", "n_paired_finite"]
    assert got(x, cols) == [3, 3, 2, 0, 0, 1, 1, 0, 3, 1]
    assert got(r, cols) == [3, 3, 0, 2, 0, 1, 0, 1, 3, 1]
    e1 = estimands.e1_paired_delta(rows, "A1_matched", "A3_1kg", K, A1_RULE, set(m.row_id), "matched")
    assert e1["all_rows"].row_id.tolist() == [m.row_id[0]]  # the none rows are in no delta denominator
    for rid in m.row_id[1:]:
        s = rows[rows.row_id == rid]
        assert s.region_stat.isna().sum() == 1 and not s.is_fallback.any()


def test_tf5j_drop_table_has_the_new_columns_when_no_row_has_them():
    m = manifest([mrow("R1", "EUR", ("asthma", "bmi"))])
    rows = estimands.build_rows([doc(m.row_id[0], "A3_ukb", K, 0.9), doc(m.row_id[0], "A3_1kg", K, 0.8)], m)
    t = estimands.row_drop_table(rows, m, [("A3_ukb", "A3_1kg", "native", "both methods coloc_susie")], [K])
    for c in NEW:
        assert t[f"n_none_{c}"].tolist() == [0, 0], c


def test_tf5j_negative_control_rates_exclude_them_from_every_share():
    pairs = [("asthma", "bmi"), ("asthma", "t2d"), ("bmi", "t2d")]
    m = manifest([mrow("NC_ABO", "EUR", p, row_class="negative_control", nc_set="blood_group") for p in pairs])
    r1, r2, r3 = m.row_id
    rows = estimands.build_rows([doc(r1, "A2_identity", K, 0.9),
                                 _none(r2, "A2_identity", "no_shared_variants", n_cs=(0, 1), n_snps=0),
                                 _none(r3, "A2_identity", "coloc_abf_error", n_cs=(0, 1), error_message="e")], m)
    t = estimands.negative_control_rates(rows, 0.8).set_index("method")
    assert t.loc["none", ["n_rows", "n_h4"]].astype(int).tolist() == [2, 0] and math.isnan(t.loc["none", "share_h4"])
    wp = t.loc["with_posterior"]
    assert (int(wp.n_rows), int(wp.n_h4), wp.share_h4) == (1, 1, 1.0)


# ---- T-F5k: FINAL with the new none rows -----------------------------------------------------------------------------
def test_tf5k_final_accepts_the_new_none_rows(tmp_path):
    from ta_r4 import coloc_coverage
    from ta_r4 import run_aggregation as RA

    from .test_run_aggregation import QTL_IDS, _read, _run, final_repo

    state = {}

    def prepare(repo):
        res = repo / "data/r4/results"
        man = pd.read_csv(repo / "config/ta_r4/pair_manifest.tsv", sep="\t", dtype=str, keep_default_na=False)
        rid = man[(man.row_class == "primary") & (man.ancestry == "EUR")].row_id.iloc[0]
        p = res / f"A1_EUR/coloc/{rid}.matched.{K}.json"
        d = json.loads(p.read_text())
        d.update(method="none", none_reason="no_shared_variants", n_snps=0, variant_set_sha256=None, pp_h4_max=None,
                 error_message=None, **dict.fromkeys(f"pp_h{i}" for i in range(5)))
        p.write_text(json.dumps(d))
        qid = QTL_IDS[1]
        q = res / f"QTL_A3/qtl/{qid}.json"
        q.write_text(json.dumps({"qtl_row_id": qid, "qtl_arm": "QTL_A3", "method": "none", "status": "coloc_abf_error",
                                 "none_reason": "coloc_abf_error", "error_message": "e",
                                 "fallback_reason": "qtl_n_cs==0", "fallback": {"method": "none"}}))
        s = res / "QTL_A3/qtl_coloc_summary.tsv"
        lines = s.read_text().splitlines(keepends=True)
        f = lines[2].rstrip("\n").split("\t")
        assert f[0] == qid and f[-8] == "fallback_abf"  # METHOD_COLS: method .. pp_h4, the last 8 columns
        f[-8:] = ["none", "qtl_n_cs==0", "coloc_abf_error", "", "", "", "", ""]
        lines[2] = "\t".join(f) + "\n"
        s.write_text("".join(lines))
        state["rid"] = rid

    repo = final_repo(tmp_path, prepare=prepare)
    man = pd.read_csv(repo / "config/ta_r4/pair_manifest.tsv", sep="\t", dtype=str, keep_default_na=False)
    missing, extra = coloc_coverage.check(coloc_coverage.expected_ids(man, "EUR"), repo)
    assert (missing, extra) == (set(), set())
    assert RA._qtl_coverage(repo) == []
    out = tmp_path / "out"
    assert _run(repo, out) == 0
    rd = _read(out, "row_drops")
    for c in NEW:
        assert f"n_none_{c}" in rd.columns, c
    x = rd[(rd.family == "confirmatory") & (rd.label == "A1_matched") & (rd.p12_key == K)].iloc[0]
    assert (int(x.n_output), int(x.n_method_none), int(x.n_none_no_shared_variants)) == (int(x.n_expected), 1, 1)
    q = _read(out, "qtl_rows")
    row = q[(q.qtl_arm == "QTL_A3") & (q.qtl_coloc_id == QTL_IDS[1])].iloc[0]
    assert (row.method, row.none_status) == ("none", "coloc_abf_error")
