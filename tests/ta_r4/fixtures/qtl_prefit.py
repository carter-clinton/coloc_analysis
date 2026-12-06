"""15.9c fixtures for the stop-before-fit profile (Task 2a): the two GWAS fine-mapping scripts (CURRENT_SCRIPT under
A3_1kg flags, LEGACY_SCRIPT under repro_routeL) on the W0c fixture region with one blank and one duplicated SNP_ID, and
run_qtl_coloc.R on the W3e QTL fixture. Every command is the production argv shape (commands.fit_command,
run_qtl_group_r4.qtl_command) with only `Rscript` replaced. No machine path literal: Rscript / bgzip / tabix come from
the existing fixture modules or the RSCRIPT env var.

TS_LEGACY_SCRIPT (env, optional): the file the fixture's LEGACY_SCRIPT path links to (negative controls only: a copy
must be refused by the profile's exact-path check)."""
from __future__ import annotations

import gzip
import hashlib
import json
import os
import subprocess
from pathlib import Path

from ta_r4 import commands, paths
from ta_r4 import run_qtl_group_r4 as G
from ta_r4.arms import CURRENT_SCRIPT, LEGACY_SCRIPT

from .. import test_frozen_script_armed_e2e as FE
from ..conftest import REPO_ROOT, merged_config
from . import qtl_group_fixture as QF

PROFILE_REL = "src/snakemake/scripts/prelock_tools/stop_before_fit_profile.R"
STANDIN_REL = "src/snakemake/scripts/prelock_tools/write_names_standin_fit.R"
LEGACY_SHA256 = "62fbe9da1ad6ea56b82208bd123eec39040c81d5c5090cba8ca545a03135b7b5"
RSS_RSCRIPT = os.environ.get("RSCRIPT") or FE.RSCRIPT   # run_susie_rss.R / LEGACY_SCRIPT (as the frozen-script tests)
QTL_RSCRIPT = QF.RSCRIPT                                 # run_qtl_coloc.R: the job env (R.utils for .gz QTL files)
RSS_ARMS = {"current": "A3_1kg", "legacy": "repro_routeL"}
RSS_SCRIPTS = {"current": CURRENT_SCRIPT, "legacy": LEGACY_SCRIPT}
TRAIT, ANC, REGION = FE.TRAIT, FE.ANC, FE.REGION
BLANK = 12          # 1-based fixture variant whose SNP_ID is blank (sumstats + catalog; panel id NA so no rsid override)
DUPS = (20, 33)     # 1-based fixture variants sharing SNP_ID DUP_ID
DUP_ID = "dupid"
STOP_KEYS = ("R4_STOP_BEFORE_FIT", "R4_STOP_SCRIPT", "R4_STOP_REPO", "R4_STOP_OUT", "R4_STOP_TEST_PREHOOK",
             "R4_STOP_TEST_BAD_INSTALL")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def clean_env(rscript, **extra):
    """os.environ minus every R4_STOP_* / R_PROFILE* key, Rscript's bin first on PATH, plus `extra`."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("R4_STOP_", "R_PROFILE"))}
    env["PATH"] = f"{Path(rscript).parent}:{env['PATH']}"
    env.update({k: str(v) for k, v in extra.items()})
    return env


def run(argv, cwd, env):
    return subprocess.run([str(a) for a in argv], cwd=cwd, env=env, capture_output=True, text=True)


def _ok(p):
    assert p.returncode == 0, f"rc={p.returncode}\nSTDOUT\n{p.stdout[-3000:]}\nSTDERR\n{p.stderr[-3000:]}"
    return p


def _edit_ids(lines, col, edits):
    hdr = lines[0].split("\t")
    j = hdr.index(col)
    for v, new in edits.items():
        f = lines[v].split("\t")
        f[j] = new
        lines[v] = "\t".join(f)
    return lines


def _plant_ids(root, arm):
    """Blank SNP_ID at BLANK, DUP_ID at DUPS, in the sumstats and the variant catalog; panel id NA at BLANK (no rsid
    override, so the blank reaches the scripts' naming)."""
    edits = {BLANK: "", **{d: DUP_ID for d in DUPS}}
    env = clean_env(RSS_RSCRIPT)
    ss = root / paths.sumstats_path(TRAIT, ANC, arm)
    lines = _edit_ids(gzip.open(ss, "rt").read().splitlines(), "SNP_ID", edits)
    plain = ss.with_suffix("")
    plain.write_text("\n".join(lines) + "\n")
    with open(ss, "wb") as fh:
        _ok(subprocess.run([f"{FE.HTS_BIN}/bgzip", "-f", "-c", str(plain)], stdout=fh, stderr=subprocess.PIPE))
    plain.unlink()
    _ok(run([f"{FE.HTS_BIN}/tabix", "-f", "-s", "1", "-b", "2", "-e", "2", "-S", "1", ss], root, env))
    from ta_r4.arms import ARMS
    cat = root / paths.catalog_path(ARMS[arm]["route"], REGION)
    # catalog: "NA" (read as NA, as the scripts make a blank sumstats id) so LEGACY_SCRIPT's SNP_ID join keeps the row
    cat.write_text("\n".join(_edit_ids(cat.read_text().splitlines(), "SNP_ID", {**edits, BLANK: "NA"})) + "\n")
    panel = paths.panel_path(arm, REGION, ANC)
    _ok(run([RSS_RSCRIPT, "-e", f'p <- readRDS("{root / panel}"); p$variants$SNP_ID[{BLANK}L] <- NA_character_; '
                                f'saveRDS(p, "{root / panel}")'], root, env))
    mp = root / paths.panel_manifest_path(arm, ANC)
    mp.unlink()
    FE._write_manifest(root, arm, panel, REGION)


def build_rss(root, which):
    """Fixture tree for `which` in RSS_ARMS under `root`; returns the production argv (Rscript -> RSS_RSCRIPT).
    LEGACY_SCRIPT is linked at its repo-relative path to the real file (or TS_LEGACY_SCRIPT)."""
    root = Path(os.path.abspath(root))
    arm = RSS_ARMS[which]
    FE.build_fixture(root, arm=arm)
    _plant_ids(root, arm)
    if which == "legacy":
        link = root / LEGACY_SCRIPT
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(Path(os.environ.get("TS_LEGACY_SCRIPT") or REPO_ROOT / LEGACY_SCRIPT))
    return rss_argv(which)


def rss_argv(which, cap=None):
    arm = RSS_ARMS[which]
    cfg = merged_config("config/ta_r4/overlay_base.yaml", f"config/ta_r4/overlay_{arm}.yaml")
    cmd = commands.fit_command(arm, TRAIT, ANC, REGION, cfg, region_id=REGION)
    assert cmd[3] == RSS_SCRIPTS[which], cmd
    cmd[cmd.index("Rscript")] = RSS_RSCRIPT
    if cap is not None:
        cmd[cmd.index(f"SUSIE_MAX_VARIANTS={commands.SUSIE_MAX_VARIANTS}")] = f"SUSIE_MAX_VARIANTS={cap}"
    return cmd


def rss_outputs(root, which):
    arm = RSS_ARMS[which]
    return root / paths.fit_json(arm, TRAIT, ANC, REGION), root / paths.fit_rds(arm, TRAIT, ANC, REGION)


def fit_names(rds, rscript=RSS_RSCRIPT):
    """colnames(alpha) minus `null` of a fit RDS (one per line), or None when the RDS has no alpha (early exit)."""
    code = (f'f <- readRDS("{rds}"); if (is.null(f$alpha)) cat("NO_ALPHA\\n") else '
            f'cat(setdiff(colnames(f$alpha), "null"), sep = "\\n")')
    p = _ok(run([rscript, "-e", code], Path(rds).parent, clean_env(rscript)))
    out = p.stdout.splitlines()
    return None if out == ["NO_ALPHA"] else out


def prehook(path, pkg, fn, sentinel, eager=False):
    """Test prehook: wraps the REAL pkg::fn so that entering it creates `sentinel`. eager=False registers an onLoad
    hook (namespace not loaded when the profile runs); eager=True loads the namespace and wraps at once."""
    wrap = (f'local({{ ns <- asNamespace("{pkg}"); real <- get("{fn}", envir = ns); '
            f'utils::assignInNamespace("{fn}", function(...) {{ file.create("{sentinel}"); real(...) }}, "{pkg}") }})')
    code = (f'loadNamespace("{pkg}"); {wrap}\n' if eager else
            f'setHook(packageEvent("{pkg}", "onLoad"), function(...) {wrap})\n')
    Path(path).write_text(code)
    return path


# ---- run_qtl_coloc.R ------------------------------------------------------------------------------------------------
QTL_ARM = "QTL_A3"


def qtl_row(trait="tA", feature=QF.FEATURES[0]):
    return {"qtl_row_id": f"{QF.REGION}__EUR__{trait}__eqtl__{QF.TISSUE}__{feature}", "region_safe": QF.REGION,
            "trait": trait, "source": "eqtl", "tissue": QF.TISSUE, "qtd": QF.QTD, "gene_id": feature,
            "molecular_trait_id": feature}


def build_qtl(root):
    return QF.build(root)


def qtl_argv(output, qtl_arm=QTL_ARM, row=None):
    cmd = G.qtl_command(qtl_arm, row or qtl_row(), output, 1.0)
    assert cmd[:2] == ["Rscript", G.QTL_SCRIPT], cmd
    return [QTL_RSCRIPT, *cmd[1:]]


def seed_profile(root):
    """R_PROFILE_USER fixing the RNG (as tests/ta_r4/test_qtl_priors_and_error_none.py) so two runs are comparable."""
    p = Path(root) / "ts_seed.Rprofile"
    p.write_text("set.seed(1L)\n")
    return p


def stop_lines(stderr):
    return [ln for ln in stderr.splitlines() if ln.startswith(("R4_STOP_ARMED", "R4_STOP_INSTALLED"))]


def read_json(path):
    return json.loads(Path(path).read_text())
