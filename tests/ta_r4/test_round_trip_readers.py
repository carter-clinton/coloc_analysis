"""W3f 15.9 R4: every reader that applies a threshold to a posterior read from text parses round-trip.

pandas' default float parser reads 0.69999999999999996 (the 17-digit text of 0.7) as 0.6999999999999998, which can
flip a boundary call. Readers: assign_tiers.py --input / --gwas-coloc / --neg-ctrl-results, run_aggregation's
cross-purity TSV and simulation cells ($Q9/readers_15_9.tsv).

RT_ASSIGN_TIERS (env, optional): run a perturbed copy of assign_tiers.py instead of the repo one (negative controls).
"""
from __future__ import annotations

import csv
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from .conftest import REPO_ROOT

TOKENS = ("0.69999999999999996", "0.12345678901234566")
SCRIPT = Path(os.environ.get("RT_ASSIGN_TIERS") or REPO_ROOT / "src/python/assign_tiers.py")
QTL_HEAD = "region\tancestry\tqtl_source\ttissue\tgene_id\tPP.H4.abf\n"


def _tsv(p, text):
    p.write_text(text)
    return p


def _assign_tiers(tmp_path, qtl, gwas, neg=None, threshold=None):
    cfg = yaml.safe_load((REPO_ROOT / "config/pph4_thresholds.yaml").read_text())
    if threshold is not None:
        cfg["primary_threshold"] = threshold
    (tmp_path / "pph4.yaml").write_text(yaml.safe_dump(cfg))
    argv = [sys.executable, "-B", str(SCRIPT), "--input", str(_tsv(tmp_path / "qtl.tsv", qtl)),
            "--gwas-coloc", str(_tsv(tmp_path / "gwas.tsv", gwas)), "--pph4-config", str(tmp_path / "pph4.yaml"),
            "--output", str(tmp_path / "tiers.tsv")]
    if neg is not None:
        argv += ["--neg-ctrl-results", str(_tsv(tmp_path / "neg.tsv", neg))]
    p = subprocess.run(argv, capture_output=True, text=True)
    assert p.returncode == 0, p.stderr[-2000:]
    with open(tmp_path / "tiers.tsv", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _qtl_rows(vals):
    return QTL_HEAD + "".join(f"R{i}\tEUR\tgtex\tLung\tG{i}\t{v}\n" for i, v in enumerate(vals))


def _gwas_rows(vals):
    return "region\tancestry\tPP.H4.abf\n" + "".join(f"R{i}\tEUR\t{v}\n" for i, v in enumerate(vals))


def _read_assign_tiers_input(tmp_path):
    rows = _assign_tiers(tmp_path, _qtl_rows(TOKENS), _gwas_rows(["0.9"] * len(TOKENS)))
    return [float(r["best_qtl_pph4"]) for r in sorted(rows, key=lambda r: r["region"])]


def _read_assign_tiers_gwas(tmp_path):
    rows = _assign_tiers(tmp_path, _qtl_rows(["0.9"] * len(TOKENS)), _gwas_rows(TOKENS))
    return [float(r["best_gwas_pph4"]) for r in sorted(rows, key=lambda r: r["region"])]


def _read_assign_tiers_negctrl(tmp_path):
    neg = "region\tqtl_source\tgene_id\tneg_ctrl_set\tPP.H4.abf\n" + "".join(
        f"N{i}\tgtex\tG{i}\tset\t{v}\n" for i, v in enumerate(TOKENS))
    rows = _assign_tiers(tmp_path, _qtl_rows(["0.9"]), _gwas_rows(["0.9"]), neg=neg)
    nc = sorted((r for r in rows if r["tier"] == "negative_control"), key=lambda r: r["region"])
    return [float(r["best_qtl_pph4"]) for r in nc]


def _read_cross_purity(tmp_path, monkeypatch=None):
    from ta_r4 import paths
    from ta_r4 import run_aggregation as RA

    def fake_run(cmd, **kw):
        out = Path(cmd[cmd.index("--output") + 1])
        cols = RA.PURITY_COLS[6:]
        rows = ["\t".join(v if c == "min_abs_corr" else ("1" if c != "note" else "") for c in cols) for v in TOKENS]
        out.write_text("\t".join(cols) + "\n" + "\n".join(rows) + "\n")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(RA.subprocess, "run", fake_run)
    t = RA._rscript_purity(tmp_path, "f.rds", "o.rds", False, fit_sumstats="s.bgz", fit_catalog="c.tsv",
                           region_safe="BMI_5q13_3", regions_csv=REPO_ROOT / paths.regions_csv(), fit_panel="p.rds")
    return t.min_abs_corr.tolist()


def _read_sim(tmp_path, monkeypatch=None):
    from ta_r4.run_aggregation import _sim

    from .test_sim_completeness_identity import CELL, _repo

    _, _, d = _repo(tmp_path)
    p = d / ("%s.%s.%s.tsv" % CELL)
    lines = p.read_text().splitlines()
    head = [i for i, ln in enumerate(lines) if ln.startswith("region\t")][0]
    cols = lines[head].split("\t")
    for j, tok in zip((head + 1, head + 2), TOKENS):
        f = lines[j].split("\t")
        f[cols.index("pp_h4")] = f[cols.index("pp_h4_max")] = tok
        lines[j] = "\t".join(f)
    p.write_text("\n".join(lines) + "\n")
    sim, _ = _sim(tmp_path, final=False)
    c = sim[(sim.region == CELL[0]) & (sim.scenario == CELL[1]) & (sim.gen_panel == CELL[2])].reset_index(drop=True)
    assert c.pp_h4_max.tolist()[:2] == c.pp_h4.tolist()[:2]
    return c.pp_h4.tolist()[:2]


READERS = {
    "assign_tiers_input": _read_assign_tiers_input,
    "assign_tiers_gwas": _read_assign_tiers_gwas,
    "assign_tiers_negctrl": _read_assign_tiers_negctrl,
    "run_agg_cross_purity": _read_cross_purity,
    "run_agg_sim": _read_sim,
}


# ---- T-D1 --------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("reader", sorted(READERS))
def test_td1_reader_recovers_the_written_double(reader, tmp_path, monkeypatch):
    f = READERS[reader]
    got = f(tmp_path, monkeypatch) if reader.startswith("run_agg") else f(tmp_path)
    assert got == [float(t) for t in TOKENS], (reader, [repr(x) for x in got])
    assert got[0] == 0.7


# ---- T-D2 --------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("side", ["qtl", "gwas"])
def test_td2_tier_at_the_boundary(side, tmp_path):
    sys.path.insert(0, str(REPO_ROOT / "src/python"))
    import assign_tiers as T

    tok = TOKENS[0]
    qtl, gwas = (tok, "0.9") if side == "qtl" else ("0.9", tok)
    rows = _assign_tiers(tmp_path, _qtl_rows([qtl]), _gwas_rows([gwas]), threshold=0.7)
    want = T.assign_tier(float(gwas), float(qtl), 0.7, 0.5)
    assert want == "Tier A"
    assert [r["tier"] for r in rows] == [want]
