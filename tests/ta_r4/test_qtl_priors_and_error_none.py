"""W3f 15.9 R1 / R9 on the QTL layer (Task 4b; DEC-2026-12-01-ta-r4-w3f-15-9-prelock-fixups).

Under `--record-priors-and-errors true` (QTL_A3 / QTL_A2 only) run_qtl_coloc.R records the priors coloc.susie used:
requested = the coloc.bf_bf defaults (read at run time from formals(coloc::coloc.bf_bf)), effective = coloc.susie's
`$priors` (NA on the early outputs); a coloc.susie error is written as status / none_reason coloc_susie_error, method
none, error_message, exit 0. Default false: QTL_legacy and Track B are byte-identical to the pre-15.9 script.

TC_QTL_SCRIPT (env, optional): run a perturbed copy of run_qtl_coloc.R (negative controls only).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from .conftest import REPO_ROOT
from .fixtures import qtl_group_fixture as QF

from ta_r4 import run_aggregation as RA
from ta_r4 import run_qtl_group_r4 as G

FLAG = "--record-priors-and-errors"
QTL_REL = "src/snakemake/scripts/run_qtl_coloc.R"
SCRIPT = Path(os.environ.get("TC_QTL_SCRIPT") or REPO_ROOT / QTL_REL)
START_REF = "43a8e57d6435833238f867f8d81519a7af17f97f"  # data/r4/tmp/w3f/q159/start_15_9.txt; never re-pin
PRIOR_KEYS = ("p1", "p2", "p12", "p1_effective", "p2_effective", "p12_effective", "priors_adjusted")
NEW_KEYS = {*PRIOR_KEYS, "method", "none_reason", "error_message"}
F1, F2 = QF.FEATURES

_BF_DUMP = ('trace("coloc.bf_bf", exit = quote(saveRDS(returnValue()$priors, "__DUMP__")), where = asNamespace("coloc"), '
            'print = FALSE); ')
_P1_CHANGED = ('local({ f <- coloc::coloc.bf_bf; formals(f)$p1 <- 2e-4; '
               'utils::assignInNamespace("coloc.bf_bf", f, "coloc") }); ')
_SUSIE_STOPS = ('trace("coloc.susie", tracer = quote(stop("TC7_FORCED")), where = asNamespace("coloc"), '
                'print = FALSE); ')


def _row(trait="tA", feature=F1):
    return {"qtl_row_id": f"{QF.REGION}__EUR__{trait}__eqtl__{QF.TISSUE}__{feature}", "region_safe": QF.REGION,
            "trait": trait, "source": "eqtl", "tissue": QF.TISSUE, "qtd": QF.QTD, "gene_id": feature,
            "molecular_trait_id": feature}


def _strip(cmd, flag):
    cmd = list(cmd)
    while flag in cmd:
        i = cmd.index(flag)
        del cmd[i:i + 2]
    return cmd


def _env(root):
    prof = Path(root) / "tc_seed.Rprofile"
    prof.write_text("set.seed(1L)\n")
    return dict(QF.r_env(), R_PROFILE_USER=str(prof))


def _run(root, cmd, pre=None, script=SCRIPT):
    if pre is None:
        argv = [QF.RSCRIPT, str(script), *cmd[2:]]
    else:
        argv = [QF.RSCRIPT, "-e", "suppressPackageStartupMessages(library(coloc)); " + pre + f'source("{script}")',
                *cmd[2:]]
    return subprocess.run(argv, cwd=root, env=_env(root), capture_output=True, text=True)


def _doc(root, cmd, pre=None):
    out = Path(root) / cmd[cmd.index("--output") + 1]
    if out.exists():
        out.unlink()
    p = _run(root, cmd, pre)
    assert p.returncode == 0, p.stdout[-2000:] + p.stderr[-3000:]
    return json.loads(out.read_text())


def _formals():
    p = subprocess.run([QF.RSCRIPT, "-e", 'f <- formals(coloc::coloc.bf_bf); cat(f$p1, f$p2, f$p12)'],
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return [float(x) for x in p.stdout.split()]


@pytest.fixture(scope="module")
def qfx(tmp_path_factory):
    return QF.build(tmp_path_factory.mktemp("tc6") / "root")


# ---- T-C8: argv (quick) ----------------------------------------------------------------------------------------------
def test_tc8_flag_passed_for_qtl_a3_and_a2_only():
    for qtl_arm in G.QTL_ARMS:
        cmd = G.qtl_command(qtl_arm, _row(), "OUT", 1.0)
        if qtl_arm == "QTL_legacy":
            assert FLAG not in cmd
        else:
            assert cmd.count(FLAG) == 1 and cmd[cmd.index(FLAG) + 1] == "true", qtl_arm
            assert cmd.index(FLAG) < cmd.index("--qtl-orient"), qtl_arm


def test_tc8_flag_rejects_values_other_than_true_false(qfx):
    cmd = G.qtl_command("QTL_A3", _row(), "out/bad.json", 1.0)
    for bad in ("TRUE", "yes", "1"):
        c = list(cmd)
        c[c.index(FLAG) + 1] = bad
        p = _run(qfx, c)
        assert p.returncode != 0 and f"{FLAG} must be exactly 'true' or 'false', got '{bad}'" in p.stderr, bad


# ---- T-C6: requested and effective priors ----------------------------------------------------------------------------
@pytest.mark.r4_heavy
@pytest.mark.parametrize("qtl_arm", ["QTL_A3", "QTL_A2"])
def test_tc6_success_records_requested_and_effective(qfx, qtl_arm):
    dump = qfx / f"tc6_{qtl_arm}.rds"
    d = _doc(qfx, G.qtl_command(qtl_arm, _row(), f"out/tc6_{qtl_arm}.json", 1.0),
             pre=_BF_DUMP.replace("__DUMP__", str(dump)))
    assert d["status"] == "success" and d["n_cs_gwas"] > 0 and d["n_cs_qtl"] > 0
    assert [d["p1"], d["p2"], d["p12"]] == _formals() == [1e-4, 1e-4, 5e-6]
    p = subprocess.run([QF.RSCRIPT, "-e", f'cat(sprintf("%.17g", readRDS("{dump}")[c("p1", "p2", "p12")]))'],
                       capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    assert [d["p1_effective"], d["p2_effective"], d["p12_effective"]] == [float(x) for x in p.stdout.split()]
    assert d["priors_adjusted"] is False


@pytest.mark.r4_heavy
def test_tc6_requested_is_read_from_the_package_formals(qfx):
    d = _doc(qfx, G.qtl_command("QTL_A3", _row(), "out/tc6_formals.json", 1.0), pre=_P1_CHANGED)
    assert d["status"] == "success"
    assert (d["p1"], d["p2"], d["p12"]) == (2e-4, 1e-4, 5e-6)
    assert (d["p1_effective"], d["p2_effective"], d["p12_effective"]) == (2e-4, 1e-4, 5e-6)
    assert d["priors_adjusted"] is False


@pytest.mark.r4_heavy
@pytest.mark.parametrize("trait, feature, status", [("tA", F2, "no_qtl_cs"), ("tB", F1, "no_gwas_cs")])
def test_tc6_no_cs_early_output_records_na_effective(qfx, trait, feature, status):
    d = _doc(qfx, G.qtl_command("QTL_A3", _row(trait, feature), f"out/tc6_{status}.json", 1.0))
    assert d["status"] == status
    assert [d["p1"], d["p2"], d["p12"]] == _formals()
    assert all(d[k] is None for k in ("p1_effective", "p2_effective", "p12_effective", "priors_adjusted"))


@pytest.mark.r4_heavy
def test_tc6_default_output_is_byte_identical_to_the_pre_15_9_script(qfx, tmp_path):
    pre_dir = tmp_path / "pre_scripts"
    pre_dir.mkdir()
    for f in (REPO_ROOT / "src/snakemake/scripts").iterdir():
        if f.name != "run_qtl_coloc.R":
            (pre_dir / f.name).symlink_to(f)
    pre = subprocess.run(["git", "show", f"{START_REF}:{QTL_REL}"], cwd=REPO_ROOT, capture_output=True, text=True,
                         check=True).stdout
    assert FLAG not in pre
    (pre_dir / "run_qtl_coloc.R").write_text(pre)
    statuses = set()
    for qtl_arm in ("QTL_A3", "QTL_legacy"):
        for feature in (F1, F2):
            outs = []
            for which, script in (("new", SCRIPT), ("old", pre_dir / "run_qtl_coloc.R")):
                cmd = _strip(G.qtl_command(qtl_arm, _row(feature=feature), f"out/d_{which}_{qtl_arm}_{feature}.json",
                                           1.0), FLAG)
                p = _run(qfx, cmd, script=script)
                assert p.returncode == 0, p.stderr[-2000:]
                outs.append((qfx / cmd[-1]).read_bytes())
            assert outs[0] == outs[1], (qtl_arm, feature)
            d = json.loads(outs[0])
            assert not NEW_KEYS & set(d), (qtl_arm, feature)
            statuses.add(d["status"])
    assert statuses == {"success", "no_qtl_cs"}


# ---- T-C7: a coloc.susie error -----------------------------------------------------------------------------------
@pytest.mark.r4_heavy
def test_tc7_coloc_susie_error_is_a_recorded_none_output(qfx):
    d = _doc(qfx, G.qtl_command("QTL_A3", _row(), "out/tc7.json", 1.0), pre=_SUSIE_STOPS)
    assert (d["status"], d["method"], d["none_reason"]) == ("coloc_susie_error", "none", "coloc_susie_error")
    assert "TC7_FORCED" in d["error_message"]
    assert d["summary"] == [] and d["all_pairs"] == [] and d["n_cs_gwas"] > 0 and d["n_cs_qtl"] > 0
    assert d["gene_id"] == F1 and d["n_snps_overlap"] > 0 and d["ld_allele_join"] == "true"
    assert [d["p1"], d["p2"], d["p12"]] == _formals()
    assert all(d[k] is None for k in ("p1_effective", "p2_effective", "p12_effective", "priors_adjusted"))


@pytest.mark.r4_heavy
def test_tc7_without_the_flag_the_error_still_stops(qfx):
    cmd = _strip(G.qtl_command("QTL_A3", _row(), "out/tc7_off.json", 1.0), FLAG)
    out = qfx / "out/tc7_off.json"
    if out.exists():
        out.unlink()
    p = _run(qfx, cmd, pre=_SUSIE_STOPS)
    assert p.returncode != 0 and "TC7_FORCED" in p.stderr and not out.exists()


# ---- T-C9: the runner and the consumers keep the recorded none row ---------------------------------------------------
@pytest.mark.r4_heavy
def test_tc9_runner_aggregate_and_coverage_keep_the_none_row(qfx, tmp_path):
    src = qfx / "out/tc9_src.json"
    _doc(qfx, G.qtl_command("QTL_A3", _row(), "out/tc9_src.json", 1.0), pre=_SUSIE_STOPS)
    seen = []

    def fake_run(argv, **kw):
        seen.append(argv)
        Path(argv[argv.index("--output") + 1]).write_bytes(src.read_bytes())
        return subprocess.CompletedProcess(argv, 0, "", "")

    odir, tmpd = tmp_path / "odir", tmp_path / "tmpd"
    odir.mkdir()
    tmpd.mkdir()
    pri = {"p1": 1e-4, "p2": 1e-4, "p12": 5e-6, "overlap_min": 0.5, "trim_by_posterior": True,
           "p12_key": "p12_primary"}
    rid = _row()["qtl_row_id"]
    assert G.run_row("QTL_A3", _row(), QF.REGION, str(odir), str(tmpd), pri, 1.0, run=fake_run) == "none"
    assert len(seen) == 1 and FLAG in seen[0]
    doc = json.loads((odir / f"{rid}.json").read_text())
    assert (doc["status"], doc["method"], doc["none_reason"]) == ("coloc_susie_error", "none", "coloc_susie_error")
    assert all(doc[f"pp_h{i}"] is None for i in range(5))
    import aggregate_qtl_coloc as A
    assert A.method_columns(doc, f"{rid}.json")["none_status"] == "coloc_susie_error"
    repo = tmp_path / "repo"
    (repo / "config/ta_r4").mkdir(parents=True)
    (repo / RA.QTL_MANIFEST).write_text(f"qtl_row_id\n{rid}\n")
    jd = repo / RA.QTL_JSON_DIR
    jd.mkdir(parents=True)
    (jd / f"{rid}.json").write_text(json.dumps(doc))
    for arm in RA.QTL_ARMS:
        out = repo / RA.QTL_SUMMARY.format(arm=arm)
        p = subprocess.run([sys.executable, str(REPO_ROOT / "src/python/aggregate_qtl_coloc.py"), "--json-dir", str(jd),
                            "--manifest", str(repo / RA.QTL_MANIFEST), "--output", str(out), "--with-method-columns"],
                           capture_output=True, text=True)
        assert p.returncode == 0, p.stderr[-2000:]
        (repo / RA.QTL_TIERS.format(arm=arm)).write_text("\t".join(RA.TIER_COLS) + "\n")
    t = RA._read_tsv(repo / RA.QTL_SUMMARY.format(arm="QTL_A3"))
    assert t.qtl_coloc_id.tolist() == [rid] and t.method.tolist() == ["none"]
    assert t.none_status.tolist() == ["coloc_susie_error"]
    assert RA._qtl_coverage(repo) == []
