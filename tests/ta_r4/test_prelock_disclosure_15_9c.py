"""W3f 15.9c (Q-159CWORD): the DRAFT (l) passage Carter approved, disclosing the QTL rows kept with method `none`
(too_few_snps, qtl_dataset_invalid, qtl_susie_failed) with their pre-fit counts, is in place once, right after its
anchor, and every name and number it prints is the code's or the counts manifest's
(DEC-2026-12-06-ta-r4-draft-15-9c-wording).

Status names come from run_qtl_coloc.R on the T-B3 branch fixtures (tests/ta_r4/fixtures/qtl_prefit.build_branch),
through run_qtl_group_r4.run_row and aggregate_qtl_coloc.method_columns; `qtl_susie_failed` from the same script on the
W3e fixture with coloc::runsusie forced to fail (no pre-fit branch reaches it). Counts, totals and the exact / bound
classes come from manifests/qtl_none_status_counts.tsv; arm stages from arms.arm_stage. Fixture data only.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest

from .conftest import REPO_ROOT
from .fixtures import qtl_group_fixture as QF
from .fixtures import qtl_prefit as QP
from .test_eaf_qc_disclosure import _joined

import aggregate_qtl_coloc as aqc  # noqa: E402
from ta_r4 import arms, run_qtl_group_r4 as G  # noqa: E402

MANIFEST = (REPO_ROOT / ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests"
            / "qtl_none_status_counts.tsv")
ANCHOR = "So are rows for which `coloc.susie` returns no summary or no finite PP.H4."
RJ = QP.QTL_RSCRIPT
SCRIPT = REPO_ROOT / G.QTL_SCRIPT
#: one T-B3 branch per status / reason the passage names (branch -> expected classify outcome in qtl_prefit.BRANCHES)
STATUS_BRANCHES = ("overlap_49", "gwas_early_exit", "maf_na", "gated_bridge_below_floor")
_RUNSUSIE_FAILS = 'assignInNamespace("runsusie", function(...) stop("W3_FORCED"), "coloc"); '


# ---- counts manifest -------------------------------------------------------------------------------------------------
def _manifest():
    lines = MANIFEST.read_text().splitlines()
    body = [ln for ln in lines if ln and not ln.startswith("#")]
    hdr = body[0].split("\t")
    assert hdr == ["qtl_arm", "arm_stage", "outcome", "reason", "n_rows"], hdr
    rows = [dict(zip(hdr, ln.split("\t"))) for ln in body[1:]]
    for r in rows:
        r["n_rows"] = int(r["n_rows"])
    (mode,) = [ln.split()[2] for ln in lines if ln.startswith("# mode ")]
    total = {ln.split()[2]: int(ln.split()[3]) for ln in lines if ln.startswith("# total ")}
    exact = {t for ln in lines if ln.startswith("# exact ") for t in ln.split()[2:]}
    bound = dict(t.split("=", 1) for ln in lines if ln.startswith("# bound ") for t in ln.split()[2:])
    return rows, mode, total, exact, bound


# ---- status names from code behaviour --------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def statuses(tmp_path_factory):
    """{branch: (method, none_status, doc)} for the T-B3 branches the passage names, plus `runsusie_fails` (the W3e
    fixture with coloc::runsusie forced to fail on the first call and on the retry). Unarmed runs: every branch ends
    before coloc::runsusie; the forced branch's runsusie is a stub that only raises."""
    base = QP.build_qtl(tmp_path_factory.mktemp("w3e") / "root")
    QP.write_panel_manifests(base)
    out = {}

    def run_one(name, root, qtl_arm, row, pre=""):
        seed = QP.seed_profile(root)
        env = QP.clean_env(RJ, R_PROFILE_USER=seed)

        def runner(argv, **kw):
            assert argv[:2] == ["Rscript", G.QTL_SCRIPT], argv  # the qtl_abf fallback argv is never run here
            r_argv = ([RJ, "-e", f"suppressPackageStartupMessages(library(coloc)); {pre}source(\"{SCRIPT}\")",
                       *argv[2:]] if pre else [RJ, str(SCRIPT), *argv[2:]])
            return subprocess.run(r_argv, cwd=root, env=env, **kw)

        odir, tmpdir = root / "docs", root / "tmp"
        odir.mkdir()
        tmpdir.mkdir()
        pri = G.priors(root / "config/ta_r4/coloc_priors.yaml")
        m = G.run_row(qtl_arm, row, QF.REGION, str(odir), str(tmpdir), pri, 1.0, run=runner)
        docp = odir / f"{row['qtl_row_id']}.json"
        doc = json.loads(docp.read_text()) if docp.exists() else None
        out[name] = (m, aqc.method_columns(doc, str(docp))["none_status"] if doc else None, doc)

    for name in STATUS_BRANCHES:
        root = tmp_path_factory.mktemp(f"br_{name}") / "root"
        qtl_arm, row = QP.build_branch(base, root, name)
        run_one(name, root, qtl_arm, row)
    root = tmp_path_factory.mktemp("br_runsusie_fails") / "root"
    qtl_arm, row = QP.build_branch(base, root, "tb2_reaches_runsusie")
    run_one("runsusie_fails", root, qtl_arm, row, pre=_RUNSUSIE_FAILS)
    return out


def _run_row_floor(qtl_arm, reason, tmp_path):
    """run_row on run_qtl_coloc.R's bridge-floor exit (rc 1 + `LD_JOIN_FATAL reason=<reason>`): (method, none_status)."""
    row = QP.branch_row()

    def fake(argv, **kw):
        return subprocess.CompletedProcess(argv, 1, "", f"[run_qtl_coloc] LD_JOIN_FATAL reason={reason} region=r\n")

    m = G.run_row(qtl_arm, row, 1, str(tmp_path), str(tmp_path), G.priors(REPO_ROOT / G.COLOC_PRIORS), 1.0, run=fake)
    doc = json.loads((tmp_path / f"{row['qtl_row_id']}.json").read_text())
    return m, aqc.method_columns(doc, "x.json")["none_status"]


def _fmt(v):
    return f"{v:,}"


def test_draft_15_9c_qtl_none_passage_matches_code_and_manifest(statuses, tmp_path):
    d = _joined()
    rows, mode, total, exact, bound = _manifest()
    assert mode == "full", f"the approved passage words mode full only (manifest # mode {mode})"

    # ---- status names (behaviour) -------------------------------------------------------------------------------
    for name in STATUS_BRANCHES + ("runsusie_fails",):
        assert statuses[name][0] == "none" and statuses[name][1], (name, statuses[name][:2])
    TFS = statuses["overlap_49"][1]
    assert statuses["gwas_early_exit"][1] == TFS
    assert QP.BRANCHES["overlap_49"][2] == ("too_few_snps", "fit_qtl_overlap")
    QDI = statuses["maf_na"][1]
    BRIDGE = statuses["gated_bridge_below_floor"][1]
    SUSIE = statuses["runsusie_fails"][1]
    assert BRIDGE == f"ld_join_fatal:{G.BELOW_FLOOR[0]}"
    ORIENT = _run_row_floor("QTL_A3", G.BELOW_FLOOR[1], tmp_path)
    assert ORIENT[0] == "none"
    ORIENT = ORIENT[1]
    NS = "none_status"
    assert NS in aqc.METHOD_COLS
    # thresholds from the R messages the fixtures produced
    FLOOR = re.fullmatch(r"Only 49 overlapping SNPs \(need >= (\d+)\)", statuses["overlap_49"][2]["message"]).group(1)
    MAXIT = re.fullmatch(r"runsusie\(\) failed after retry with max_iter=(\d+)",
                         statuses["runsusie_fails"][2]["message"]).group(1)

    # ---- arm stages ---------------------------------------------------------------------------------------------
    stage = {a: arms.arm_stage(G.fit_arm(a)) for a in G.QTL_ARMS}
    for r in rows:
        assert r["arm_stage"] == stage[r["qtl_arm"]], r
    PROD = [a for a in ("QTL_A3", "QTL_A2") if stage[a] == "production"]
    REPRO = [a for a in G.QTL_ARMS if stage[a] == "repro"]
    assert PROD == ["QTL_A3", "QTL_A2"] and REPRO == ["QTL_legacy"], stage
    LEG = REPRO[0]

    # ---- counts, classes --------------------------------------------------------------------------------------------
    assert set(total) == set(G.QTL_ARMS) and len(set(total.values())) == 1, total
    (NTOT,) = set(total.values())
    for a in G.QTL_ARMS:
        assert sum(r["n_rows"] for r in rows if r["qtl_arm"] == a) == total[a], a
    for r in rows:  # mode full: every row class is exact or a declared bound
        key = f"{r['outcome']}/{r['reason']}"
        assert (key in exact) != (key in bound), key
    assert set(bound) == {"reached_runsusie/runsusie"} and bound["reached_runsusie/runsusie"] == \
        f"upper_bound_of:{SUSIE}", bound
    known = {TFS, QDI, BRIDGE, ORIENT, "reached_runsusie"}
    assert {r["outcome"] for r in rows} <= known, {r["outcome"] for r in rows}

    def n(arm, outcome, reason=None):
        return sum(r["n_rows"] for r in rows
                   if r["qtl_arm"] == arm and r["outcome"] == outcome and (reason is None or r["reason"] == reason))

    reason_text = {"gwas_unnamed": "with a GWAS fit without variant names",
                   "fit_qtl_overlap": f"with fewer than {FLOOR} variants shared between the GWAS fit and the QTL file",
                   "ld_overlap": f"with fewer than {FLOOR} shared variants in the LD panel"}

    def tfs(arm, zero=()):
        parts = sorted(((r["n_rows"], r["reason"]) for r in rows if r["qtl_arm"] == arm and r["outcome"] == TFS),
                       reverse=True)
        assert {p[1] for p in parts} <= set(reason_text), parts
        z = "".join(f"; {_fmt(n(arm, TFS, rs))} {reason_text[rs]}" for rs in zero)
        assert all(n(arm, TFS, rs) == 0 for rs in zero)
        if len(parts) == 1:
            return f"{_fmt(n(arm, TFS))} `{TFS}` (all {reason_text[parts[0][1]]}{z})"
        return (f"{_fmt(n(arm, TFS))} `{TFS}` (" + " and ".join(f"{_fmt(v)} {reason_text[rs]}" for v, rs in parts)
                + z + ")")

    prod = [(tfs(a), n(a, BRIDGE), n(a, ORIENT), n(a, QDI), n(a, "reached_runsusie")) for a in PROD]
    assert prod[0] == prod[1], "QTL_A3 and QTL_A2 counts differ: the approved passage states them once ('each')"
    t, br, orr, qd, rr = prod[0]
    leg_r = n(LEG, "reached_runsusie")
    assert not n(LEG, BRIDGE) and not n(LEG, ORIENT)

    passage = (
        f"QTL rows are also kept with method `none` and their status (`{NS}` in the aggregate QTL table; not tiered) "
        f"when the QTL file is empty, the GWAS fit carries no variant names (as an early-exit fit does), fewer than "
        f"{FLOOR} variants are shared between the GWAS fit and the QTL file, the LD panel's variants cannot be named or "
        f"the panel has an unexpected class (neither a list nor a matrix of base R or the `Matrix` package), or, for "
        f"{LEG} (which does not bridge the panel to the fit), fewer than {FLOOR} shared variants are in the LD panel "
        f"(`{TFS}`); when the QTL data fail `coloc::check_dataset` (`{QDI}`); or when the QTL SuSiE fit "
        f"(`coloc::runsusie`) fails and fails again on a retry with max_iter {MAXIT} (`{SUSIE}`). The bridge-floor rows "
        f"({PROD[0]} and {PROD[1]} only) have status `{BRIDGE}` (fewer than {FLOOR} shared variants bound to the LD "
        f"panel) or `{ORIENT}` (fewer than {FLOOR} left after QTL orientation). Unlike a {PROD[0]} or {PROD[1]} "
        f"`coloc.susie` error ((k)), a {LEG} `coloc.susie` error writes no row and makes the job fail, as does any other "
        f"error exit of a QTL row except at the bridge floor (for example `LD_JOIN_FATAL` with another reason); the "
        f"aggregate QTL table is then not built. Measured without running any SuSiE fit, with the {PROD[0]} and "
        f"{PROD[1]} GWAS fits represented by their variant names taken just before the fit and {LEG} using its existing "
        f"GWAS fits, of {_fmt(NTOT)} rows per arm: {PROD[0]} and {PROD[1]} ({stage[PROD[0]]}) each {t}, "
        f"{_fmt(br)} `{BRIDGE}`, {_fmt(orr)} `{ORIENT}` and {_fmt(qd)} `{QDI}`, and {_fmt(rr)} rows reach the QTL fit, "
        f"so `{SUSIE}` is at most {_fmt(rr)} rows (not measurable before the fits); the earlier-pipeline comparator "
        f"{LEG} ({stage[LEG]}) {tfs(LEG, zero=('ld_overlap',))} and {_fmt(n(LEG, QDI))} `{QDI}`, and {_fmt(leg_r)} rows "
        f"reach the QTL fit, so `{SUSIE}` is at most {_fmt(leg_r)} rows. In each arm these outcomes account for every "
        f"row. A {PROD[0]} or {PROD[1]} GWAS fit that ends without variant names would make all its rows `{TFS}` in "
        f"place of their outcomes counted above; the number of rows per arm would not change."
    )

    # ---- placement: once, directly after the (l) anchor ---------------------------------------------------------------
    assert d.count(ANCHOR) == 1, ANCHOR
    assert d.count(passage) == 1, "approved (l) passage not present once with the code's names and the manifest's counts"
    assert d.count(f"{ANCHOR} {passage}") == 1, "the (l) passage is not directly after its anchor"

    # ---- classes: every bound carries its qualifier; no bound printed as exact; stages as arms.arm_stage --------------
    for a, v in ((PROD[0], rr), (LEG, leg_r)):
        assert f"`{SUSIE}` is at most {_fmt(v)} rows" in d, (a, v)
        assert f"{_fmt(v)} `{SUSIE}`" not in d and f"{_fmt(v)} `reached_runsusie`" not in d
    for a in PROD:
        assert f"{a} ({stage[a]})" in passage or f"{PROD[0]} and {PROD[1]} ({stage[a]})" in passage
    assert f"{LEG} ({stage[LEG]})" in passage and f"{LEG} (production)" not in d
    assert f"of {_fmt(NTOT)} rows per arm" in passage
