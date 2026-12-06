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


# ---- Task 2b: run_qtl_coloc.R pre-fit branch fixtures (T-B3, T-B6, T-B9) -------------------------------------------
#: branch -> (qtl_arm, edits, expected (outcome, reason)). Edits rewrite one input of a copy of the W3e fixture tree:
#: qtl_head = keep the first n QTL rows (0 = header only); qtl_maf = set one row's maf; fit = early-exit GWAS RDS;
#: panel = an LD .rds of the named shape; catalog_ids = keep only the first n catalog SNP_IDs (others renamed).
BRANCHES = {
    "empty_qtl": ("QTL_A3", {"qtl_head": 0}, ("too_few_snps", "empty_qtl")),
    "gwas_early_exit": ("QTL_A3", {"fit": "early_exit"}, ("too_few_snps", "gwas_unnamed")),
    "overlap_49": ("QTL_A3", {"qtl_head": 49}, ("too_few_snps", "fit_qtl_overlap")),
    "overlap_50": ("QTL_legacy", {"qtl_head": 50}, ("reached_runsusie", "runsusie")),
    "ld_list_no_names_no_variants": ("QTL_legacy", {"panel": "list_no_variants"}, ("too_few_snps", "ld_unnamed_variants")),
    "ld_rownames_length": ("QTL_legacy", {"panel": "list_short_variants"}, ("too_few_snps", "ld_rownames_length")),
    "ld_bare_matrix_no_names": ("QTL_legacy", {"panel": "bare_matrix"}, ("too_few_snps", "ld_unnamed")),
    "ld_unexpected_class": ("QTL_legacy", {"panel": "character"}, ("too_few_snps", "ld_class")),
    "offgate_ld_overlap_49": ("QTL_legacy", {"panel": "list_49_named"}, ("too_few_snps", "ld_overlap")),
    "gated_bridge_below_floor": ("QTL_A3", {"catalog_ids": 49},
                                 ("ld_join_fatal:panel_bridge_below_threshold", "panel_bridge_below_threshold")),
    "maf_na": ("QTL_legacy", {"qtl_maf": "NA"}, ("qtl_dataset_invalid", None)),
    "maf_one": ("QTL_legacy", {"qtl_maf": "1"}, ("qtl_dataset_invalid", None)),
    "gated_identity_panel": ("QTL_A3", {"panel": "identity"}, ("hard_fail", "use_identity_under_gate")),
    "overlap_49_unexpected_class": ("QTL_legacy", {"qtl_head": 49, "panel": "character"},
                                    ("too_few_snps", "fit_qtl_overlap")),
    "overlap_49_gated_identity": ("QTL_A3", {"qtl_head": 49, "panel": "identity"},
                                  ("too_few_snps", "fit_qtl_overlap")),
    "tb2_reaches_runsusie": ("QTL_A3", {}, ("reached_runsusie", "runsusie")),
}
#: the static panel branch each branch's panel takes under its arm's flags (T-B9)
PANEL_BRANCH = {"ld_list_no_names_no_variants": "too_few_snps:ld_unnamed_variants",
                "ld_rownames_length": "too_few_snps:ld_rownames_length",
                "ld_bare_matrix_no_names": "too_few_snps:ld_unnamed",
                "ld_unexpected_class": "too_few_snps:ld_class",
                "overlap_49_unexpected_class": "too_few_snps:ld_class",
                "gated_identity_panel": "hard_fail:use_identity_under_gate",
                "overlap_49_gated_identity": "hard_fail:use_identity_under_gate"}
BRANCH_TRAIT, BRANCH_FEATURE = "tA", QF.FEATURES[0]

_PANEL_R = {
    "list_no_variants": "saveRDS(list(R = R), out)",
    "list_short_variants": "saveRDS(list(R = R, variants = v[-1, c('SNP_ID', 'CHR', 'POS')]), out)",
    "bare_matrix": "saveRDS(R, out)",
    "character": "saveRDS('not a panel', out)",
    "list_49_named": "v$SNP_ID[-(1:49)] <- sprintf('zz%d', seq_len(nrow(v) - 49L)); saveRDS(list(R = R, variants = v), out)",
    "identity": "saveRDS(list(R = NULL, use_identity = TRUE, status = 'variants_exceed_threshold', variants = v), out)",
}


def branch_row():
    return qtl_row(BRANCH_TRAIT, BRANCH_FEATURE)


def write_panel_manifests(root):
    """Panel sha256 manifests (paths.panel_manifest_path) for the three QTL fit arms of the W3e fixture."""
    root = Path(root)
    for arm in ("A3_1kg", "A2_identity", "repro_routeL"):
        rel = paths.panel_path(arm, QF.REGION, "EUR")
        mp = root / paths.panel_manifest_path(arm, "EUR")
        mp.parent.mkdir(parents=True, exist_ok=True)
        rows = [r for r in mp.read_text().splitlines()[1:]] if mp.exists() else []
        rows = [r for r in rows if r.split("\t")[2] != rel]
        rows.append("\t".join(["EUR", QF.REGION, rel, sha256(root / rel)]))
        mp.write_text("ancestry\tregion_safe\tpath\tsha256\n" + "\n".join(rows) + "\n")


def build_branch(base, dest, name):
    """Copy of the W3e fixture tree `base` at `dest` with branch `name`'s edits applied; returns (qtl_arm, row)."""
    import shutil
    qtl_arm, edits, _ = BRANCHES[name]
    shutil.copytree(base, dest, symlinks=True)
    dest = Path(dest)
    row = branch_row()
    fa = G.fit_arm(qtl_arm)
    env = clean_env(QTL_RSCRIPT)
    qfile = dest / G.harmonized_path(row["source"], row["qtd"], row["molecular_trait_id"], row["region_safe"])
    if "qtl_head" in edits or "qtl_maf" in edits:
        lines = gzip.open(qfile, "rt").read().splitlines()
        if "qtl_head" in edits:
            lines = lines[: 1 + edits["qtl_head"]]
        if "qtl_maf" in edits:
            hdr = lines[0].split("\t")
            f = lines[10].split("\t")
            f[hdr.index("maf")] = edits["qtl_maf"]
            lines[10] = "\t".join(f)
        with gzip.open(qfile, "wt") as fh:
            fh.write("\n".join(lines) + "\n")
    if edits.get("fit") == "early_exit":
        rds = dest / paths.fit_rds(fa, row["trait"], "EUR", row["region_safe"])
        _ok(run([QTL_RSCRIPT, "-e", f'saveRDS(list(status = "too_many_variants", n_variants = 20000L), "{rds}")'],
                dest, env))
    if "panel" in edits:
        panel = dest / paths.panel_path(fa, row["region_safe"], "EUR")
        code = (f'out <- "{panel}"; p <- readRDS(out); R <- p$R; dimnames(R) <- NULL; '
                f'v <- p$variants; {_PANEL_R[edits["panel"]]}')
        _ok(run([QTL_RSCRIPT, "-e", code], dest, env))
    if "catalog_ids" in edits:
        cat = dest / G.catalog(qtl_arm, row["region_safe"])
        lines = cat.read_text().splitlines()
        j = lines[0].split("\t").index("SNP_ID")
        for i in range(1 + edits["catalog_ids"], len(lines)):
            f = lines[i].split("\t")
            f[j] = f"zz{i}"
            lines[i] = "\t".join(f)
        cat.write_text("\n".join(lines) + "\n")
    return qtl_arm, row


def fake_repo(root, real=REPO_ROOT):
    """A repo root for argv / output-location checks: src, config and data/r4/legacy_code symlinked to the real repo,
    data/r4/tmp a real directory. Returns the root."""
    root = Path(root)
    for rel in ("src", "config", "data/r4/legacy_code"):
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.symlink_to(Path(real) / rel)
    (root / "data/r4/tmp").mkdir(parents=True, exist_ok=True)
    return root
