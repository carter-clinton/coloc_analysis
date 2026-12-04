"""W3f 15.9b (Q-159REVWORD): the DRAFT passages Carter approved (F2, F4, D, L new; F3, F5, (m) entry and the
Pre-Paste count replacements) are in place once, the replaced strings are gone, and every name and count they print
is the code's (DEC-2026-12-04-ta-r4-draft-15-9b-wording)."""
from __future__ import annotations

import fnmatch
import re

import pandas as pd

from .conftest import REPO_ROOT
from .test_abf_failure_none import _core
from .test_abf_failure_none_consumers import _fb, _fixture, _run_row, A1_RULE, K
from .test_eaf_qc_disclosure import _joined
from .test_run_aggregation import _run, final_repo

import aggregate_qtl_coloc as aqc  # noqa: E402
from ta_r4 import (estimands, expected_fits, job_guard, r4_lock_gate, run_aggregation as ra,  # noqa: E402
                   run_qtl_group_r4 as rq, verify_inputs)

R9_OLD = (
    "A production fit whose retry ladder ends without a fit is recorded as an early exit with status "
    "`ladder_exhausted` (it is not refitted with R = I), is listed in E4 with that status and enters colocalization as "
    "a method `none` row; a trait-pair `coloc.susie` error is recorded as a method `none` row with reason "
    "`coloc_susie_error` and the error message. Both count as outputs for exact coverage. Trait-pair `none` rows are "
    "counted by reason in `row_drops` (n_none_fit_early_exit, n_none_coloc_susie_error); a QTL_A3 or QTL_A2 "
    "`coloc.susie` error appears in `qtl_rows` with none_status `coloc_susie_error`.")
KW_OLD = "(the version is pinned there, with its exact package list)"
M_OLD = "and the earlier fits' set-count table `manifests/fit_cs_json_vs_rds.tsv`."


def _public(rel):
    """A phase-directory path as the public text names it."""
    return "manifests/" + rel.split("/manifests/", 1)[1]


def _read(p):
    return pd.read_csv(p, sep="\t", comment="#", dtype=str, keep_default_na=False)


def _after(d, anchor, passage):
    assert d.count(anchor) == 1, anchor
    assert d.count(passage) == 1 and d.count(f"{anchor} {passage}") == 1, f"not directly after {anchor[:60]!r}"


def _replaced(d, old, new):
    assert d.count(new) == 1, new[:80]
    assert old not in d, f"replaced string still present: {old[:80]!r}"


def test_draft_15_9b_disclosures_match_code(tmp_path):
    d = _joined()

    # ---- one FINAL fixture run (fake guard / purity runners): notes, tables, header lines as the code writes them -----
    repo = final_repo(tmp_path)
    out = tmp_path / "out"
    assert _run(repo, out) == 0
    hla_arm, hla_region = expected_fits.HLA
    cp = _read(out / "e4_cross_purity.tsv")
    hla_notes = set(cp[(cp.fit_arm == hla_arm) & (cp.region_safe == hla_region)].note)
    assert len(hla_notes) == 1
    (note_hla,) = hla_notes

    # ---- F2: (e), after the early-exit sentence ------------------------------------------------------------------
    inv = expected_fits.load(REPO_ROOT)
    n_hla = sum((r[0], r[3]) == expected_fits.HLA for r in inv)
    assert n_hla == sum(r[4] == "true" for r in inv) > 0
    glob = [p for p in r4_lock_gate.LOCKED_PATHS if p.endswith("panels_*.tsv")]
    assert len(glob) == 1
    pman = {r4_lock_gate.PHASE_REL + "/manifests/" + p.name
            for p in (REPO_ROOT / r4_lock_gate.PHASE_REL / "manifests").glob("panels_*_r4.tsv")}
    assert pman and all(fnmatch.fnmatch(p, glob[0]) for p in pman)
    f2 = (f"Final aggregation writes no table if the comparison panel of any fit that did not exit early is missing, "
          f"except for the {n_hla} exploratory `{hla_arm}` fits at {hla_region}, which have no admissible comparison "
          f"panel; those that did not exit early are listed with note `{note_hla}`; before computing "
          f"cross-evaluated purity it re-checks the sha256 of every LD panel, summary-statistics file and variant "
          f"catalog that purity reads against `{_public(glob[0])}`, `{_public(verify_inputs.SUMSTATS)}` and "
          f"`{_public(verify_inputs.CATALOGS)}`, and writes no table if any is not listed or differs.")
    _after(d, "Fits that exited early, or have no credible set, are listed with that note.", f2)

    # ---- F3: (k) env lock clause, (m) frozen list, Pre-Paste count --------------------------------------------------
    lock = _public(job_guard.ENV_LOCK_TSV)
    assert job_guard.ENV_LOCK_TSV in r4_lock_gate.LOCKED_PATHS
    f3 = (f"(the version is pinned there, and the environment's exact package list is recorded in the environment "
          f"lock `{lock}`; such a job also refuses an OpenBLAS library whose sha256, or an environment whose package "
          f"records ({', '.join(job_guard.PACKAGE_FIELDS)}), differ from that lock)")
    _replaced(d, KW_OLD, f3)
    m = (f"and the earlier fits' set-count table `manifests/fit_cs_json_vs_rds.tsv`, and the environment lock of the "
         f"production jobs that run in the R environment `{lock}`.")
    _replaced(d, M_OLD, m)
    pp = f"`r4_lock_gate.LOCKED_PATHS` ({len(r4_lock_gate.LOCKED_PATHS)} entries; env lock added W3f 15.9b)"
    _replaced(d, "entries; re-checked W3f 15.8d)", pp)
    assert len(re.findall(r"`r4_lock_gate\.LOCKED_PATHS` \((\d+) entries", d)) == 1

    # ---- F4: (e), after Q-158DISC passage 4 --------------------------------------------------------------------------
    docs = [{"status": "ok", "credible_sets": {}, "d3_ld_quality": {
        "n_outliers": None, "max_logLR": None, "outlier_keys": None, "n_tested": None, "kriging_error": "boom"}}]
    inv1 = [("A3_1kg", "t0", "EUR", "R1", "false")]
    kt = estimands.kriging_all_fits(estimands.fit_frame([(*k[:4], x) for k, x in zip(inv1, docs)]), inv1)
    (note_kf,) = kt.note.tolist()
    (col_ke,) = [c for c in kt.columns if kt[c].astype(str).tolist() == ["boom"]]
    assert note_kf not in estimands.KRIGING_REFUSED
    ktab = "kriging_all_fits"
    assert ktab in ra.TABLES
    head = [ln for ln in (out / f"{ktab}.tsv").read_text().splitlines() if ln.startswith("#")]
    assert any(re.fullmatch(r"# n_kriging_failed=\d+ of \d+ fits", ln) for ln in head), head
    f4 = (f"A fit for which `kriging_rss` fails is listed with note `{note_kf}`, without counts and with the error "
          f"message (`{col_ke}`); the number of such fits is stated in the header of table `{ktab}`, and the "
          f"analysis continues.")
    _after(d, "After the lock, the per-fit `kriging_rss` result is also reported for every production fit (variants "
              "with logLR > 2 and |z| > 2, by allele key, with their count over the fit's variants) as a diagnostic "
              "of allele and LD mismatch in the summary statistics; it is never used to remove variants or to change "
              "a fit.", f4)

    # ---- F5: (k), replaces the R9 passage; reasons from the producer, columns from row_drop_table -------------------
    core = _core()
    r_nokey, r_err = core["nokey_a1"]["none_reason"], core["err_a1"]["none_reason"]
    assert core["nokey_a1"]["method"] == core["err_a1"]["method"] == "none"
    assert r_nokey in estimands.NONE_REASONS and r_err in estimands.NONE_REASONS
    mf, rows = _fixture()
    rd = estimands.row_drop_table(rows, mf, [("A1_matched", "A3_1kg", "matched", A1_RULE)], [K], a1_varset="matched")
    none_cols = [c for c in rd.columns if c.startswith("n_none_")]
    cols = [f"n_none_{c}" for c in ("fit_early_exit", "coloc_susie_error", r_nokey, r_err)]
    assert set(cols) <= set(none_cols)
    rdo = _read(out / "row_drops.tsv")
    assert set(cols) <= set(rdo.columns)
    qdoc = _run_row(rq, "QTL_A3", tmp_path / "q", fb=_fb())[1]
    import json
    q_status = aqc.method_columns(json.loads(qdoc), "x.json")["none_status"]
    assert q_status == r_err and "none_status" in aqc.METHOD_COLS
    assert {"row_drops", "qtl_rows"} <= set(ra.TABLES) and "ladder_exhausted" in estimands.EARLY_EXIT
    f5 = ("A production fit whose retry ladder ends without a fit is recorded as an early exit with status "
          "`ladder_exhausted` (it is not refitted with R = I), is listed in E4 with that status and enters "
          "colocalization as a method `none` row; a trait-pair `coloc.susie` error is recorded as a method `none` row "
          "with reason `coloc_susie_error` and the error message. A trait pair whose two traits share no variant in an "
          "A1 analysis (matched or all variants) or in `fallback_abf` is recorded as a method `none` row with reason "
          f"`{r_nokey}`, and a trait-pair `coloc.abf` error as a method `none` row with reason `{r_err}` and the "
          "error message. All of these count as outputs for exact coverage. Trait-pair `none` rows are counted by "
          f"reason in `row_drops` ({', '.join(cols)}) and, like the other `none` rows, enter no estimate computed "
          "from posteriors (those of a fine-mapped arm remain pair rows of that arm's no-credible-set rates in (e)); "
          "a QTL_A3 or QTL_A2 `coloc.susie` error appears in `qtl_rows` with none_status `coloc_susie_error`, and an "
          f"error of the `coloc.abf` call of their fallback with none_status `{q_status}`. Any other error of a "
          "trait-pair colocalization or of a QTL_A3 or QTL_A2 fallback, including a fallback whose two inputs share "
          "no variant, makes the job fail.")
    _replaced(d, R9_OLD, f5)
    assert d.count(f"such fits enter colocalization as method `none` rows (d). {f5}") == 1

    # ---- D: (d), the fallback_abf rows that become method none -------------------------------------------------------
    assert core["nokey_fb"]["method"] == core["err_fb"]["method"] == "none"
    assert core["nokey_fb"]["fallback_reason"] and core["err_fb"]["fallback_reason"]
    _after(d, "by construction it equals A1 on that set",
           "(where the two traits share no variant on that set, or `coloc.abf` fails, the row is a method `none` "
           "row, (k))")

    # ---- L: (l), QTL_A3 / QTL_A2 fallback coloc.abf error -> method none ----------------------------------------------
    rec = sorted(a for a, v in rq.QTL_ARMS.items() if v["record_priors_and_errors"] == "true")
    assert rec == ["QTL_A2", "QTL_A3"]
    for arm in rec:
        assert _run_row(rq, arm, tmp_path / "l", fb=_fb(), tag=arm)[0] == "none"
    _after(d, "exported with method `fallback_abf` and their posteriors in the aggregate QTL table",
           "(QTL_A3 / QTL_A2 rows whose fallback `coloc.abf` call fails: method `none`, (k))")
