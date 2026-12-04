"""W3f 15.9 (Q-159WORD): the five DRAFT passages Carter approved (R1, R9 new; R8, Q7, Q16 replacements) are in place
once and every value they print is re-derived from the code, the r_coloc env and the committed manifests
(DEC-2026-12-02-ta-r4-draft-15-9-wording)."""
from __future__ import annotations

import csv
import os
import re
import subprocess

import pandas as pd
import yaml

from .conftest import MAN_DIR, REPO_ROOT
from .test_eaf_qc_disclosure import _joined
from .test_run_aggregation import _run, build_tree

import aggregate_qtl_coloc as aqc  # noqa: E402
from ta_r4 import estimands, orientation_eaf as oe, run_aggregation as ra  # noqa: E402

RSCRIPT = os.environ.get("RSCRIPT", "/rs1/researchers/c/ckclinto/conda_envs/r_coloc/bin/Rscript")
SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
NON_TABLE_TOKENS = {"coloc.abf", "coloc.susie", "fallback_abf", "none"}
R9_ANCHOR = "such fits enter colocalization as method `none` rows (d)."
R9_RE = re.compile(
    r"A production fit whose retry ladder ends without a fit is recorded as an early exit with status `(\w+)` \(it "
    r"is not refitted with R = I\), is listed in E4 with that status and enters colocalization as a method `none` "
    r"row; a trait-pair `coloc\.susie` error is recorded as a method `none` row with reason `(\w+)` and the error "
    r"message\. A trait pair whose two traits share no variant in an A1 analysis \(matched or all variants\) or in "
    r"`fallback_abf` is recorded as a method `none` row with reason `(\w+)`, and a trait-pair `coloc\.abf` error as a "
    r"method `none` row with reason `(\w+)` and the error message\. All of these count as outputs for exact coverage\. "
    r"Trait-pair `none` rows are counted by reason in `(\w+)` \((\w+), (\w+), (\w+), (\w+)\) and, like the other "
    r"`none` rows, enter no estimate computed from posteriors \(those of a fine-mapped arm remain pair rows of that "
    r"arm's no-credible-set rates in \(e\)\); a QTL_A3 or QTL_A2 `coloc\.susie` error appears in `(\w+)` with (\w+) "
    r"`(\w+)`, and an error of the `coloc\.abf` call of their fallback with none_status `(\w+)`\. Any other error of "
    r"a trait-pair colocalization or of a QTL_A3 or QTL_A2 fallback, including a fallback whose two inputs share no "
    r"variant, makes the job fail\.")


def _rows(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader((ln for ln in fh if not ln.startswith("#")), delimiter="\t"))


def _sci(v):
    m, e = f"{v:e}".split("e")
    return f"{m.rstrip('0').rstrip('.')}×10{str(int(e)).translate(SUP)}"


def _r1(p1, n, ver):
    return (f"`coloc.abf` (A1 rows, `fallback_abf` rows and the QTL fallback) replaces p1, p2 or p12 by 1/(n + 1) "
            f"when n × p ≥ 1, n being the number of variants in that trait's data (p1, p2) or shared by both (p12) "
            f"(coloc {ver}); at p1 = p2 = {_sci(p1)} this applies from n = {n:,} variants. `coloc.susie` does not "
            f"adjust the priors, so A1 and fallback rows can use different effective priors from `coloc.susie` rows, "
            f"in the trait-pair and the QTL layer alike. Every trait-pair output and every QTL_A3 / QTL_A2 output "
            f"records the requested priors and the priors coloc used (NA where coloc returned none, as for method "
            f"`none` rows).")


def test_draft_15_9_disclosures_match_code_and_manifests(tmp_path):
    d = _joined()

    # ---- R1: effective priors; N checked by coloc:::adjust_prior at N and N - 1 in r_coloc --------------------------
    pri = yaml.safe_load((REPO_ROOT / "config/ta_r4/coloc_priors.yaml").read_text())
    p1 = float(pri["p1"])
    assert float(pri["p2"]) == p1
    r1_anchor = f"p1 = p2 = {_sci(p1)} for every arm."
    assert d.count(r1_anchor) == 1
    tail = d[d.index(r1_anchor) + len(r1_anchor):]
    m = re.match(r" `coloc\.abf` .*?this applies from n = ([\d,]+) variants\.", tail)
    assert m, "R1 passage is not directly after its anchor"
    n = int(m.group(1).replace(",", ""))
    code = (f"p <- {p1!r}; a <- function(n) suppressWarnings(coloc:::adjust_prior(p, n)); "
            f"cat(as.character(packageVersion('coloc')), a({n}) != p, a({n} - 1) == p, '\\n')")
    out = subprocess.run([RSCRIPT, "-e", code], capture_output=True, text=True, check=True).stdout.split()
    ver = out[0]
    assert out[1:] == ["TRUE", "TRUE"], f"adjust_prior does not switch on between n = {n - 1} and n = {n}: {out}"
    r1 = _r1(p1, n, ver)
    assert set(re.findall(r"`([^`]+)`", r1)) <= NON_TABLE_TOKENS
    assert d.count(r1) == 1 and d.count(f"{r1_anchor} {r1}") == 1, "R1 passage differs from the approved wording"

    # ---- R9: failure policy; every cited status, reason, table and column is the code's ----------------------------
    assert d.count(R9_ANCHOR) == 1
    tail = d[d.index(R9_ANCHOR) + len(R9_ANCHOR):]
    assert tail.startswith(" A production fit whose retry ladder"), "R9 passage is not directly after its anchor"
    m = R9_RE.match(tail[1:])
    assert m, "R9 passage does not match the approved wording"
    for tok in re.findall(r"`([^`]+)`", m.group(0)):
        assert (tok in ra.TABLES or tok in estimands.EARLY_EXIT or tok in estimands.NONE_REASONS
                or tok in NON_TABLE_TOKENS), f"R9 cites `{tok}`, which is no table, status or reason of the code"
    status, reason, r_nokey, r_abf, t_drops, c1, c2, c3, c4, t_qtl, c_qtl, qtl_status, qtl_abf = m.groups()
    assert status in estimands.EARLY_EXIT and reason in estimands.NONE_REASONS and qtl_status == reason
    assert {r_nokey, r_abf} <= set(estimands.NONE_REASONS) and qtl_abf == r_abf  # Q-159REVWORD F5
    assert t_drops in ra.TABLES and t_qtl in ra.TABLES
    assert (c1, c2) == ("n_none_fit_early_exit", f"n_none_{reason}") and "fit_early_exit" in estimands.NONE_REASONS
    assert (c3, c4) == (f"n_none_{r_nokey}", f"n_none_{r_abf}")
    assert aqc.method_columns({"method": "none", "status": qtl_status}, "x.json")[c_qtl] == qtl_status
    assert c_qtl in aqc.METHOD_COLS
    out = tmp_path / "out"
    build_tree(tmp_path / "repo")
    assert _run(tmp_path / "repo", out, draft=True) == 0
    rd = pd.read_csv(out / f"{t_drops}.tsv", sep="\t", comment="#")
    assert {c1, c2, c3, c4} <= set(rd.columns) and len(rd) > 0
    assert c_qtl in pd.read_csv(out / f"{t_qtl}.tsv", sep="\t", comment="#").columns
    assert d.count(m.group(0)) == 1

    # ---- R8: denominator = rows present in the variant catalog --------------------------------------------------------
    ori = _rows(MAN_DIR / "sumstats_r4_orientation.tsv")
    den = sum(int(r["n_rows"]) for r in ori) - sum(int(r["absent"]) for r in ori)
    removed = sum(int(r["n_removed"]) for r in _rows(MAN_DIR / "eaf_qc_applied.tsv"))
    r8 = f"{removed} of the {den:,} rows present in the variant catalog (per input, of its rows present in the catalog: "
    assert d.count(r8) == 1 and d.count(f"{removed} of {den:,} rows (") == 0

    # ---- Q7: agreement tolerance = orientation_eaf.COMPLEMENT_TOL ------------------------------------------------------
    m = re.search(r"its EAF is complementary to every other source and those agree within an allele-frequency "
                  r"difference of (\d+(?:\.\d+)?), 1000 Genomes among them\.", d)
    assert m and float(m.group(1)) == oe.COMPLEMENT_TOL, "Q7 tolerance differs from COMPLEMENT_TOL"
    q7 = f"and those agree within an allele-frequency difference of {oe.COMPLEMENT_TOL}"
    assert d.count(q7) == 1 and d.count("and those agree") == 1 and "and those agree," not in d

    # ---- Q16: the 109 components with more than 100 members, in 12 of the 20 production-panel fits -------------------
    pfm_path = MAN_DIR / "purity_flip_measurement.tsv"
    pfm = _rows(pfm_path)
    cut = int(re.search(r"95% set > (\d+) variants", pfm_path.read_text()).group(1))
    assert min(int(r["set_size"]) for r in pfm) > cut
    pilot = {r["path"] for r in _rows(MAN_DIR / "prelock_pilot_fits.tsv")
             if r["set"] == "A3_1kg_newcat" and r["kind"] == "json"}
    assert {r["fit_rds"].replace(".fit.rds", ".json") for r in pfm} <= pilot
    q16 = (f"the {len(pfm)} credible-set components with more than {cut} members, in {len({r['fit'] for r in pfm})} "
           f"of the {len(pilot)} production-panel fits,")
    assert d.count(q16) == 1, "Q16 passage differs from the manifests"
    assert d.count(f"the {len(pfm)} credible-set components of the {len(pilot)} production-panel fits") == 0
    h = [ln for ln in d.split("\n") if ln.startswith("(h) **Known-answer results (before the lock).**")]
    assert len(h) == 1 and q16 in h[0]
