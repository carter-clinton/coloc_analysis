"""argv for each step of rule r4_run_finemap. The rule joins these with shlex.join and the e2e tests run
them as-is, so the tests exercise exactly what the rule runs. All paths are repo-relative (cwd = repo)."""
from __future__ import annotations

import csv
import os
import shlex
import sys
from pathlib import Path

from ld_read_path import ld_allele_aware, ld_file_authoritative
from ta_r4 import job_guard, paths, verify_inputs
from ta_r4.arms import ARMS, CURRENT_SCRIPT

SUSIE_MAX_VARIANTS = 16000  # finemap.smk params.susie_max_variants default
METHOD = "susie"
_PY = ["env", "PYTHONPATH=src/python", sys.executable, "-m"]


def _legacy(arm):
    return ARMS[arm]["validator_mode"] == "legacy_any"


def ld_dir(arm):
    """Production: a dir that must not exist (no --ld-dir fallback). Repro: the legacy {ld_dir}/{anc}/ layout."""
    if not _legacy(arm):
        return paths.ld_dir_unused()
    d = ARMS[arm]["panel_dir"]
    if d not in paths.MULTI_ANCESTRY_PANEL_DIRS:
        raise ValueError(f"{arm}: legacy panel dir {d} is not in the {{ld_dir}}/{{ancestry}}/ layout")
    return f"{paths.R4}/ld/{d}"


def fit_command(arm, trait, ancestry, region_safe, config, *, region_id=None):
    """The frozen script's argument list (finemap.smk run_finemap order), under SUSIE_MAX_VARIANTS."""
    row = ARMS[arm]
    script = row["script"]
    cmd = ["env", f"SUSIE_MAX_VARIANTS={SUSIE_MAX_VARIANTS}", "Rscript", script,
           "--sumstats", paths.sumstats_path(trait, ancestry, arm),
           "--trait", trait, "--ancestry", ancestry, "--method", METHOD,
           "--region", region_id or region_safe, "--regions-csv", paths.regions_csv(),
           "--ld-dir", ld_dir(arm)]
    if script == CURRENT_SCRIPT:
        auth, aware = ld_file_authoritative(ancestry, config), ld_allele_aware(ancestry, config)
        want = "false" if _legacy(arm) else "true"
        if (auth, aware) != (want, want):
            raise ValueError(f"{arm} {ancestry}: ld_authoritative={auth} ld_allele_aware={aware}, need {want}")
        cmd += ["--ld-file", paths.panel_path(arm, region_safe, ancestry),
                "--ld-authoritative", auth, "--ld-allele-aware", aware]
        if not _legacy(arm):
            cmd += ["--cap-after-ld-restriction", "true", "--require-unique-allele-key", "true",
                    "--exact-purity", "true", "--ladder-exhausted-none", "true", "--kriging-outlier-keys", "true"]
    cmd += ["--variant-list", paths.catalog_path(row["route"], region_safe),
            "--credible-set", str(config.get("finemap", {}).get("credible_set", 0.95)),
            "--policy", row["policy"],
            "--output", paths.fit_json(arm, trait, ancestry, region_safe)]
    return cmd


K2D_RECORD = ".planning/amendments/IDENTITY-LD-K2D-FIT-SUMMARY.tsv"
REPRO_FIT_ARMS = {"repro_routeC": "real_ld", "repro_routeL": "real_ld",
                  "repro_k2d_routeC": "k2d", "repro_k2d_routeL": "k2d"}


def safe_region_id(region_id):
    return region_id.replace(".", "_").replace("/", "_")


def k2d_record_rows():
    with open(K2D_RECORD, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def repro_fit_keys(arm):
    """(trait, ancestry, region_safe) fitted by a W3a repro arm. k2d: the frozen record's rows (95);
    real-LD: every trait.ancestry x region in that record (8 x 12 = 96)."""
    kind = REPRO_FIT_ARMS[arm]
    rows = k2d_record_rows()
    if kind == "k2d":
        keys = [(r["trait"], r["ancestry"], safe_region_id(r["region_id"])) for r in rows]
    else:
        ta = sorted({(r["trait"], r["ancestry"]) for r in rows})
        regs = sorted({safe_region_id(r["region_id"]) for r in rows})
        keys = [(t, a, g) for t, a in ta for g in regs]
    if len(set(keys)) != len(keys):
        raise ValueError(f"{arm}: duplicate fit keys in {K2D_RECORD}")
    return sorted(keys)


def receipt_command(arm, trait, ancestry, region_safe):
    cmd = _PY + ["ta_r4.write_ld_receipt",
                 "--declared", paths.panel_path(arm, region_safe, ancestry),
                 "--arm", arm, "--stage", ARMS[arm]["stage"],
                 "--overlay-files", "config/ta_r4/overlay_base.yaml", f"config/ta_r4/overlay_{arm}.yaml",
                 "--policy", ARMS[arm]["policy"],
                 "--panel-manifest", paths.panel_manifest_path(arm, ancestry),
                 "--ancestry", ancestry, "--region-safe", region_safe,
                 "--out", paths.ld_receipt_json(arm, trait, ancestry, region_safe)]
    return cmd + (["--legacy-any"] if _legacy(arm) else [])


GUARD_RECORD_DIR = "data/r4/logs/job_guard"


def job_label(rule, wildcards):
    """`<rule>.<sorted wildcards k=v joined by _>`: one job guard record per job."""
    return f"{rule}." + "_".join(f"{k}={v}" for k, v in sorted(dict(wildcards.items()).items()))


R_COLOC_YML = "envs/r_coloc.yml"


def is_r_coloc_env(conda_env, basedir):
    """Whether a rule's conda directive (Snakemake's `rule.conda_env`, stored as given: our directives are absolute
    str) is <basedir>/envs/r_coloc.yml. None (no conda env) -> False; relative, callable or other types -> ValueError."""
    if conda_env is None:
        return False
    if callable(conda_env) or not isinstance(conda_env, (str, os.PathLike)) or not os.path.isabs(conda_env):
        raise ValueError(f"conda env {conda_env!r}: expected None or an absolute path")
    return os.path.realpath(conda_env) == os.path.realpath(Path(basedir) / R_COLOC_YML)


def gate_command(stage, arm=None, config=None, label=None, *, blas_pinned=None):
    """First command of every production job (fresh process, no cache): ta_r4.job_guard runs the offline lock gate,
    then checks the job's run-configuration digest (from `config`), the CPU type and the OpenBLAS env; with
    blas_pinned=True (rules whose conda env is envs/r_coloc.yml, Q-158R6G A) also the pinned libopenblas
    (`--blas-pinned`). blas_pinned must be exactly True or False for production. Repro: true."""
    if stage == "repro":
        return ["true"]
    if stage != "production":
        raise ValueError(f"stage {stage!r}")
    if arm is None or config is None or label is None:
        raise ValueError("a production gate_command needs arm, config and label")
    if blas_pinned is not True and blas_pinned is not False:
        raise ValueError(f"a production gate_command needs blas_pinned True or False, not {blas_pinned!r}")
    return _PY + ["ta_r4.job_guard", "check", "--stage", "production", "--arm", arm,
                  "--config-sha256", job_guard.config_digest(config), "--record-dir", GUARD_RECORD_DIR, "--label", label
                  ] + (["--blas-pinned"] if blas_pinned else [])


def rule_gate(workflow, rule, stage, arm, config, wildcards):
    """The gate shell line of one job of `rule`: --blas-pinned iff Snakemake's record of the rule's conda directive
    (workflow.get_rule(rule).conda_env) is envs/r_coloc.yml. workflow.get_rule raises on an unknown rule name."""
    if stage == "repro":
        return shlex.join(["true"])
    conda_env = workflow.get_rule(rule).conda_env
    return shlex.join(gate_command(stage, arm, config, label=job_label(rule, wildcards),
                                   blas_pinned=is_r_coloc_env(conda_env, workflow.basedir)))


def done_command(stage, label, outputs, qtl_group=None):
    """Last command of every result-writing job, production and repro alike (15.9d F3): ta_r4.job_guard done writes
    the job's done record with the sha256 of each output. qtl_group = (qtl_arm, region, source, qtd, manifest): the
    group's outputs are enumerated by run_qtl_group_r4.group_outputs."""
    if stage not in job_guard.DONE_STAGES:
        raise ValueError(f"stage {stage!r}")
    if not label:
        raise ValueError("a done_command needs a label")
    if not outputs and qtl_group is None:
        raise ValueError("a done_command needs outputs or a qtl_group")
    cmd = _PY + ["ta_r4.job_guard", "done", "--stage", stage, "--record-dir", GUARD_RECORD_DIR, "--label", label]
    for o in outputs:
        cmd += ["--output", str(o)]
    if qtl_group is not None:
        qtl_arm, region, source, qtd, manifest = qtl_group
        cmd += ["--qtl-group", qtl_arm, region, source, qtd, "--manifest", str(manifest)]
    return cmd


def rule_done(rule, stage, wildcards, outputs, qtl_group=None):
    """The done shell line of one job of `rule` (label job_label(rule, wildcards), as its gate)."""
    return shlex.join(done_command(stage, job_label(rule, wildcards), list(outputs), qtl_group=qtl_group))


def _verify(arm, manifests, files):
    """Production only: repro catalogs of the NC regions are not in catalogs_sha256.tsv (measured W3f 15.2)."""
    if ARMS[arm]["stage"] != "production":
        return ["true"]
    cmd = _PY + ["ta_r4.verify_inputs"]
    for m in manifests:
        cmd += ["--manifest", m]
    for f in files:
        cmd += ["--file", f]
    return cmd


def verify_command(arm, trait, ancestry, region_safe):
    return _verify(arm, (verify_inputs.SUMSTATS, verify_inputs.CATALOGS),
                   (paths.sumstats_path(trait, ancestry, arm), paths.catalog_path(ARMS[arm]["route"], region_safe)))


def validate_command(arm, trait, ancestry, region_safe):
    return _PY + ["ta_r4.validate_r4_fits", "--mode", ARMS[arm]["validator_mode"],
                  "--fit", paths.fit_json(arm, trait, ancestry, region_safe),
                  "--receipt", paths.ld_receipt_json(arm, trait, ancestry, region_safe),
                  "--panel-manifest", paths.panel_manifest_path(arm, ancestry)]


COLOC_SCRIPT = "src/snakemake/scripts/ta_r4/run_coloc_pair_r4.R"
COLOC_PRIORS = "config/ta_r4/coloc_priors.yaml"
TRAIT_MANIFEST = "config/ta_r4/trait_manifest.tsv"
P12_KEYS = ("p12_primary", "p12_sensitivity")
COLOC_MODES = ("susie", "A1_matched", "A1_allvars")
#: A1 runs inside the invocation of the arm whose fits bind its matched variant set (D-21).
A1_FIT_ARMS = {"A3_1kg": "EUR", "AFR661_A3": "AFR"}


def coloc_output(arm, row, p12_key, mode):
    if mode == "susie":
        return paths.coloc_json(arm, row["row_id"], p12_key)
    return paths.coloc_json(f"A1_{row['ancestry']}", row["row_id"], p12_key, mode.split("_", 1)[1])


def coloc_command(arm, row, p12_key, mode):
    """run_coloc_pair_r4.R for one pair_manifest row. `arm` owns the fits (A1: the A3 arm)."""
    if mode not in COLOC_MODES or p12_key not in P12_KEYS:
        raise ValueError(f"mode {mode!r} / p12_key {p12_key!r}")
    anc, reg = row["ancestry"], row["region_safe"]
    if mode != "susie" and A1_FIT_ARMS.get(arm) != anc:
        raise ValueError(f"A1 runs only within {A1_FIT_ARMS} for its ancestry, not {arm} {anc}")
    a, b = row["trait_a"], row["trait_b"]
    cmd = ["Rscript", COLOC_SCRIPT, "--mode", mode]
    if mode != "A1_allvars":
        cmd += ["--fit-a", paths.fit_rds(arm, a, anc, reg), "--fit-b", paths.fit_rds(arm, b, anc, reg),
                "--ld-panel", paths.panel_path(arm, reg, anc)]
    out_arm = arm if mode == "susie" else f"A1_{anc}"
    return cmd + ["--sumstats-a", paths.sumstats_path(a, anc, arm), "--sumstats-b", paths.sumstats_path(b, anc, arm),
                  "--trait-a", a, "--trait-b", b, "--ancestry", anc, "--region-id", row["region_id"],
                  "--regions-csv", paths.regions_csv(), "--trait-manifest", TRAIT_MANIFEST,
                  "--priors", COLOC_PRIORS, "--p12-key", p12_key, "--row-id", row["row_id"], "--arm", out_arm,
                  "--output", coloc_output(arm, row, p12_key, mode)]


def coloc_verify_command(arm, row, mode):
    """The two sumstats; for the modes that pass --ld-panel also the panel, against the arm's panel manifest."""
    if mode not in COLOC_MODES:
        raise ValueError(f"mode {mode!r}")
    anc = row["ancestry"]
    manifests = [verify_inputs.SUMSTATS]
    files = [paths.sumstats_path(row["trait_a"], anc, arm), paths.sumstats_path(row["trait_b"], anc, arm)]
    if mode != "A1_allvars":
        manifests.append(paths.panel_manifest_path(arm, anc))
        files.append(paths.panel_path(arm, row["region_safe"], anc))
    return _verify(arm, manifests, files)


def sim_panel_manifest(panel):
    """The panel manifest of a simulation panel data/r4/ld/<dir>/<region>.rds: manifests/panels_<dir>.tsv."""
    return f"{paths.MAN}/panels_{Path(panel).parent.name}.tsv"


def sim_verify_command(fit_panel, gen_panel):
    """r4_sim (production only): the fit and generation panels against their panel manifests."""
    files = list(dict.fromkeys([fit_panel, gen_panel]))
    cmd = _PY + ["ta_r4.verify_inputs"]
    for m in dict.fromkeys(sim_panel_manifest(f) for f in files):
        cmd += ["--manifest", m]
    for f in files:
        cmd += ["--file", f]
    return cmd
