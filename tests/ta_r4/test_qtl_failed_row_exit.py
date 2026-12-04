"""W3f 15.9b Range Q2 (Carter Q-159REVQ: Fix; narrow review F1, W3f159b_REV_F1_qtl_failed_row_rerun).

run_qtl_group_r4: run_row removes the JSON of the row it is about to recompute before running it, so a row that now
fails (FALLBACK FAILED, a none with another reason, SET or PRIORS MISMATCH) leaves no earlier JSON behind; main exits 1
with `ROW FAILED n=<k>` (no done marker) when any row returned None. Rows that succeed write the same bytes as before;
QTL_legacy docs stay byte-identical to the start runner. Stubbed R calls only (no fits).
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from .conftest import REPO_ROOT
from .test_abf_failure_none_consumers import LEGACY_CASES, PRI, REQ, _fb, _r_doc, _start_runner
from .test_abf_failure_none_consumers import _row as _f5_row
from .test_abf_failure_none_consumers import _stub as _f5_stub

from ta_r4 import run_qtl_group_r4 as G
from ta_r4 import verify_inputs

PRE_REF = "ab7a33229b2eaf635b38e22a6330c6a4b2f91241"  # HEAD before Range Q2; never re-pin
RUNNER_REL = "src/python/ta_r4/run_qtl_group_r4.py"
REG, SRC, TIS, QTD = "FIX_1", "eqtl", "Whole_Blood", "QTD1"
OK_GENE, FAIL_GENE = "G1", "G2"
STALE = b'{"stale": "an earlier run"}'
FAILURES = {"fallback_failed": ({"fb": _fb(), "fb_rc": 1}, "FALLBACK FAILED"),
            "none_other_reason": ({"fb": _fb(reason="no_shared_variants")}, "FALLBACK FAILED"),
            "set_mismatch": ({"fb": _fb(n_snps=49)}, "FALLBACK SET MISMATCH"),
            "priors_mismatch": ({"fb": _fb(req={"p1": 2e-4, "p2": 1e-4, "p12": 5e-6})}, "FALLBACK PRIORS MISMATCH")}


def _row(gene, tissue=TIS):
    return {"qtl_row_id": f"{REG}__EUR__tA__{SRC}__{tissue}__{gene}", "region_safe": REG, "trait": "tA",
            "source": SRC, "tissue": tissue, "qtd": QTD, "gene_id": gene, "molecular_trait_id": gene}


ROWS = [_row(OK_GENE), _row(FAIL_GENE)]
OTHER = _row("G9", tissue="Lung")  # another group's row in the same odir: never touched


def _stub(record, fb=None, fb_rc=0, ok_status="success", fail_status="no_qtl_cs"):
    """run_qtl_coloc.R: OK_GENE -> ok_status, FAIL_GENE -> fail_status; run_coloc_pair_r4.R --mode qtl_abf -> fb or
    exit fb_rc (only FAIL_GENE reaches the fallback when ok_status is success)."""
    def run(argv, **kw):
        if "--mode" in argv:
            if fb_rc:
                return subprocess.CompletedProcess(argv, fb_rc, "", "Error: injected fallback failure\n")
            Path(argv[argv.index("--output") + 1]).write_text(json.dumps(fb))
            return subprocess.CompletedProcess(argv, 0, "", "")
        gene = argv[argv.index("--gene-id") + 1]
        d = _r_doc(ok_status if gene == OK_GENE else fail_status, record)
        Path(argv[argv.index("--output") + 1]).write_text(json.dumps({**d, "gene_id": gene}))
        return subprocess.CompletedProcess(argv, 0, "", "")
    return run


def _pre_runner():
    src = subprocess.run(["git", "show", f"{PRE_REF}:{RUNNER_REL}"], cwd=REPO_ROOT, capture_output=True, text=True,
                         check=True).stdout
    ns = {"__name__": "ta_r4._pre_q2_runner"}
    exec(compile(src, f"{PRE_REF}:{RUNNER_REL}", "exec"), ns)
    return ns


def _main(ns, monkeypatch, capsys, tmp, qtl_arm, stub, odir, done, stale=()):
    """Call ns['main'] (G.__dict__ or a compiled runner) for the ROWS group with stubbed inputs and R calls.
    `stale`: genes whose row JSON already exists in odir (bytes STALE). Returns (rc, stderr, {file: bytes})."""
    monkeypatch.chdir(tmp)
    monkeypatch.setattr(verify_inputs, "verify", lambda *a, **k: None)
    orig = ns["run_group"]
    for k, v in {"manifest_rows": lambda m: list(ROWS), "group_rows": lambda rows, *a: list(ROWS),
                 "priors": lambda *a, **k: dict(PRI), "qtl_sdy": lambda *a, **k: 1.0,
                 "region_ids": lambda *a, **k: {REG: REG},
                 "run_group": lambda *a, **kw: orig(*a, **{**kw, "run": stub})}.items():
        monkeypatch.setitem(ns, k, v)
    odir = Path(odir)
    odir.mkdir(parents=True, exist_ok=True)
    (odir / f"{OTHER['qtl_row_id']}.json").write_bytes(STALE)
    for g in stale:
        (odir / f"{_row(g)['qtl_row_id']}.json").write_bytes(STALE)
    capsys.readouterr()
    rc = ns["main"](["--qtl-arm", qtl_arm, "--region", REG, "--source", SRC, "--qtd", QTD, "--manifest", "M",
                     "--out-dir", str(odir), "--done", str(done)])
    err = capsys.readouterr().err
    files = {p.name: p.read_bytes() for p in sorted(odir.iterdir())}
    if Path(done).exists():
        files["DONE"] = Path(done).read_bytes()
    return rc, err, files


def _rid(gene):
    return f"{_row(gene)['qtl_row_id']}.json"


# ---- T-Q2a: rerun over a stale JSON of a row that now fails -----------------------------------------------------------
@pytest.mark.parametrize("qtl_arm", ["QTL_A3", "QTL_A2"])
@pytest.mark.parametrize("case", FAILURES)
def test_tq2a_rerun_failed_row_exits_nonzero_and_drops_the_stale_json(case, qtl_arm, tmp_path, monkeypatch, capsys):
    kw, want = FAILURES[case]
    rc, err, files = _main(G.__dict__, monkeypatch, capsys, tmp_path, qtl_arm, _stub(True, **kw),
                           tmp_path / "out", tmp_path / "g.done", stale=(OK_GENE, FAIL_GENE))
    assert rc != 0 and "ROW FAILED n=1" in err and want in err, err
    assert _rid(FAIL_GENE) not in files  # the stale JSON of the failed row is gone
    assert json.loads(files[_rid(OK_GENE)])["method"] == "coloc_susie"  # recomputed, not the stale bytes
    assert files[f"{OTHER['qtl_row_id']}.json"] == STALE  # rows not recomputed are not touched
    assert "DONE" not in files


def test_tq2a_main_exits_nonzero_on_a_failed_row_even_when_coverage_passes(tmp_path, monkeypatch, capsys):
    """The review repro ($QB/revq_F1_main_repro.txt): run_group stubbed to a failed row and full coverage."""
    monkeypatch.setattr(G, "run_group", lambda *a, **k: ({"coloc_susie": 1, None: 1}, [], []))
    rc = G.main(["--qtl-arm", "QTL_A3", "--region", REG, "--source", SRC, "--qtd", QTD,
                 "--done", str(tmp_path / "g.done")])
    err = capsys.readouterr().err
    assert rc == 1 and "ROW FAILED n=1" in err and "COVERAGE FAILED" not in err, err
    assert not (tmp_path / "g.done").exists()


# ---- T-Q2b: first run with a failed row --------------------------------------------------------------------------------
@pytest.mark.parametrize("case", FAILURES)
def test_tq2b_first_run_failed_row_exits_nonzero(case, tmp_path, monkeypatch, capsys):
    kw, want = FAILURES[case]
    rc, err, files = _main(G.__dict__, monkeypatch, capsys, tmp_path, "QTL_A3", _stub(True, **kw),
                           tmp_path / "out", tmp_path / "g.done")
    assert rc == 1 and "ROW FAILED n=1" in err and want in err, err
    assert _rid(FAIL_GENE) not in files and "DONE" not in files


# ---- T-Q2c: all rows succeed (incl. a coloc_abf_error none row under the flag) -> rc 0, output unchanged ---------------
SUCCESS = {"coloc_susie_and_fallback": {"fb": _fb("ok")},
           "coloc_abf_error_none": {"fb": _fb()}}


@pytest.mark.parametrize("qtl_arm", ["QTL_A3", "QTL_A2"])
@pytest.mark.parametrize("case", SUCCESS)
def test_tq2c_all_rows_succeed_rc0_and_bytes_equal_the_pre_q2_runner(case, qtl_arm, tmp_path, monkeypatch, capsys):
    stub = _stub(True, **SUCCESS[case])
    new = _main(G.__dict__, monkeypatch, capsys, tmp_path, qtl_arm, stub, tmp_path / "new", tmp_path / "new.done",
                stale=(OK_GENE, FAIL_GENE))
    old = _main(_pre_runner(), monkeypatch, capsys, tmp_path, qtl_arm, stub, tmp_path / "old",
                tmp_path / "old.done", stale=(OK_GENE, FAIL_GENE))
    assert new[0] == old[0] == 0, new[1]
    assert "ROW FAILED" not in new[1]
    assert new[2] == old[2]
    assert set(new[2]) == {_rid(OK_GENE), _rid(FAIL_GENE), f"{OTHER['qtl_row_id']}.json", "DONE"}
    want = "none" if case == "coloc_abf_error_none" else "fallback_abf"
    d = json.loads(new[2][_rid(FAIL_GENE)])
    assert d["method"] == want and {k: d[k] for k in REQ} == {k: PRI[k] for k in REQ}
    assert json.loads(new[2]["DONE"]) == {"methods": {"coloc_susie": 1, want: 1}, "n_rows": 2}


# ---- T-Q2d: QTL_legacy byte-identical (tf5i pattern) -------------------------------------------------------------------
def _legacy_row(runner, tmp, case, stale):
    """tf5i's _run_row, optionally over a stale JSON of the same row in odir."""
    odir = Path(tmp) / f"QTL_legacy_{case}"
    odir.mkdir(parents=True)
    out = odir / f"{_f5_row()['qtl_row_id']}.json"
    if stale:
        out.write_bytes(STALE)
    stub = _f5_stub(LEGACY_CASES[case].get("status", "no_qtl_cs"), False,
                    **{k: v for k, v in LEGACY_CASES[case].items() if k != "status"})
    m = runner.run_row("QTL_legacy", _f5_row(), "FIX_1", str(odir), str(odir), PRI, 1.0, run=stub)
    raw = out.read_bytes() if out.exists() else None
    for p in odir.iterdir():
        p.unlink()
    odir.rmdir()  # the same path serves the next runner (argv carry it)
    return m, raw, stub.seen


@pytest.mark.parametrize("case", LEGACY_CASES)
def test_tq2d_legacy_docs_byte_identical_to_the_start_runner(case, tmp_path):
    new = _legacy_row(G, tmp_path, case, stale=True)
    old = _legacy_row(_start_runner(), tmp_path, case, stale=False)
    assert new == old
    assert (new[1] is None) == (case == "fallback_failure")


def test_tq2d_legacy_group_main_byte_identical_to_the_pre_q2_runner(tmp_path, monkeypatch, capsys):
    stub = _stub(False, fb=_fb("ok"))
    new = _main(G.__dict__, monkeypatch, capsys, tmp_path, "QTL_legacy", stub, tmp_path / "new",
                tmp_path / "new.done", stale=(OK_GENE, FAIL_GENE))
    old = _main(_pre_runner(), monkeypatch, capsys, tmp_path, "QTL_legacy", stub, tmp_path / "old",
                tmp_path / "old.done", stale=(OK_GENE, FAIL_GENE))
    assert new[0] == old[0] == 0 and new[2] == old[2]
    assert json.loads(new[2]["DONE"]) == {"methods": {"coloc_susie": 1, "fallback_abf": 1}, "n_rows": 2}
