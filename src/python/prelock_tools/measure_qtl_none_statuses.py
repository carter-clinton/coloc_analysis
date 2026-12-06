"""Measures pre-fit QTL row outcomes (15.9c) by running the production QTL code stopped before its first SuSiE call;
it never runs SuSiE.

The stop-before-fit profile (src/snakemake/scripts/prelock_tools/stop_before_fit_profile.R, loaded via R_PROFILE)
replaces susieR::susie_rss (GWAS names capture) or coloc::runsusie (QTL rows) with a stub that records and quits 97.
Every run must print the profile's ARMED and INSTALLED lines; anything that implies a fit ran writes $QC/ABORT and
exits 3. Nothing here writes under data/r4/results.

CLI (cwd = repo root, PYTHONPATH=src/python; RJ / RS / PY and the repo root are passed by argument):
  capture   --qc QC --rj RJ --list KEYS --task N        names capture of one (arm, trait, region) key -> stand-in fit
  canary    --qc QC --rj RJ --fixtures F --trait T --region R --qtl-row-id ID [--check-only]
                                                        the four fixture cases -> $QC/canary_15_9c.tsv
  plan      --qc QC --rj RJ --py PY --tasks N [--weights W]   $QC/runlist.tsv + $QC/run_array.sh (unmeasured groups)
  run       --qc QC --rj RJ --list L --task N [--gwas-fit-override D]   measure the task's groups
  static    --qc QC --rs RS                             $QC/static_15_9c.tsv (empty QTL, unnamed GWAS fits, panels)
  check-s   --qc QC                                     $QC/check_S.txt (last line `S PASS` or `S FAIL <n>`)
  summarise --qc QC --out M [--fallback]                $QC/qtl_row_outcomes.tsv.gz and the counts manifest M
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import os
import posixpath
import re
import shlex
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

from ta_r4 import arms, commands, paths, verify_inputs
from ta_r4 import run_qtl_group_r4 as G
from ta_r4.arms import ARMS, CURRENT_SCRIPT, LEGACY_SCRIPT
from ta_r4.harmonize_qtl_r4 import MANIFEST, QTL_SOURCES, group_index, harmonized_path, manifest_rows
from ta_r4.id_reconcile import reconcile

#: every subprocess goes through this name (tests replace it)
SUBPROCESS_RUN = subprocess.run
MODULE_REPO = Path(__file__).resolve().parents[3]
PROFILE_REL = "src/snakemake/scripts/prelock_tools/stop_before_fit_profile.R"
STANDIN_REL = "src/snakemake/scripts/prelock_tools/write_names_standin_fit.R"
QC_DEFAULT = f"{paths.R4}/tmp/w3f/q159c"
TMP = f"{paths.R4}/tmp"
RESULTS = f"{paths.R4}/results"
ANC = G.ANCESTRY
CAP = commands.SUSIE_MAX_VARIANTS
EARLY = ("no_variants", "too_many_variants")
#: rc-0 statuses run_qtl_coloc.R writes only after coloc::runsusie ran
FIT_RAN = ("success", "no_qtl_cs", "no_gwas_cs", "coloc_susie_error", "qtl_susie_failed")
FIXED_ARMS = ("QTL_A3", "QTL_A2")
QTL_INSTALLED = "R4_STOP_INSTALLED coloc::runsusie"
RSS_INSTALLED = "R4_STOP_INSTALLED susieR::susie_rss"

#: canary_guard: path flags per script and the frozen non-path flags of today's builders (pinned by a test)
FIT_PATH_FLAGS = ("--sumstats", "--ld-dir", "--ld-file", "--variant-list", "--output")
QTL_PATH_FLAGS = ("--gwas-fit", "--qtl-sumstats", "--ld-matrix", "--variant-list", "--output")
FIT_NONPATH_FLAGS = frozenset({
    "--trait", "--ancestry", "--method", "--region", "--regions-csv", "--ld-authoritative", "--ld-allele-aware",
    "--cap-after-ld-restriction", "--require-unique-allele-key", "--exact-purity", "--ladder-exhausted-none",
    "--kriging-outlier-keys", "--credible-set", "--policy"})
QTL_NONPATH_FLAGS = frozenset({
    "--qtl-source", "--tissue", "--gene-id", "--region", "--ancestry", "--sdy", "--sample-size", "--policy",
    "--ld-allele-join", "--record-priors-and-errors", "--json-full-precision", "--qtl-orient", "--exact-purity"})

#: run_qtl_coloc.R too_few_snps messages, in the script's exit order (the overlap exit precedes every LD-panel exit)
TOO_FEW = (
    (re.compile(r"QTL sumstats file is empty"), "empty_qtl"),
    (re.compile(r"Cannot extract SNP names from GWAS fit"), "gwas_unnamed"),
    (re.compile(r"Only \d+ overlapping SNPs \(need >= 50\)"), "fit_qtl_overlap"),
    (re.compile(r"LD matrix has no row/col names and no variants metadata"), "ld_unnamed_variants"),
    (re.compile(r"LD rownames length \d+ != nrow \d+"), "ld_rownames_length"),
    (re.compile(r"LD matrix has no row/col names"), "ld_unnamed"),
    (re.compile(r"LD \.rds has unexpected class: .+"), "ld_class"),
    (re.compile(r"Only \d+ SNPs after LD intersection \(need >= 50\)"), "ld_overlap"),
)
TOO_FEW_REASONS = tuple(r for _, r in TOO_FEW)
#: exits before the LD panel is read: these rows are not compared with the panel branch (check S)
PRE_PANEL_REASONS = ("empty_qtl", "gwas_unnamed", "fit_qtl_overlap")
PANEL_TOO_FEW = ("ld_unnamed_variants", "ld_rownames_length", "ld_unnamed", "ld_class")
PANEL_HARD = ("use_identity_under_gate", "panel_variants_absent", "panel_variants_out_of_step")
PANEL_REASONS = PANEL_TOO_FEW + PANEL_HARD
ROW_COLS = ["qtl_arm", "arm_stage", "qtl_row_id", "region_safe", "trait", "outcome", "reason", "message", "rc"]
FULL_OUTCOMES = ("too_few_snps", "qtl_dataset_invalid", "reached_runsusie", "hard_fail") + tuple(
    f"ld_join_fatal:{r}" for r in G.BELOW_FLOOR)
FALLBACK_OUTCOMES = ("too_few_snps", "too_few_snps_or_hard_fail", "not_measured")


class CaptureStop(RuntimeError):
    """A names capture ended in neither names (rc 97) nor an allowed early exit (rc 0): STOP for that key."""

    def __init__(self, record):
        super().__init__(f"capture {record.get('key')}: rc={record.get('rc')}\n{record.get('stderr_tail', '')}")
        self.record = record


# ---- small helpers ---------------------------------------------------------------------------------------------------
def clean(s):
    """One line: every whitespace run (tabs, newlines) becomes one space."""
    return " ".join(str(s if s is not None else "").split())


def arm_stage(qtl_arm):
    return arms.arm_stage(G.fit_arm(qtl_arm))


def _run(run):
    return run or SUBPROCESS_RUN


def _real(p, base="."):
    return os.path.realpath(os.path.join(str(base), str(p)))


def _inside(p, d, base="."):
    rp, rd = _real(p, base), _real(d, base)
    return os.path.commonpath([rp, rd]) == rd


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


_SHA_CACHE = {}


def _sha256_cached(path):
    st = os.stat(path)
    k = (os.path.realpath(path), st.st_size, st.st_mtime_ns)
    if k not in _SHA_CACHE:
        _SHA_CACHE[k] = _sha256(path)
    return _SHA_CACHE[k]


def r_env(parent=None):
    """The parent env without any R4_STOP_* key (R one-liners never arm the profile)."""
    return {k: v for k, v in (parent if parent is not None else os.environ).items() if not k.startswith("R4_STOP_")}


def _rcall(rscript, code, args, run=None):
    p = _run(run)([str(rscript), "-e", code, *map(str, args)], capture_output=True, text=True, env=r_env())
    if p.returncode != 0:
        raise RuntimeError(f"R call failed rc={p.returncode}: {p.stderr[-2000:]}")
    return p.stdout


def ld_join_fatal_reason(stderr):
    m = re.search(r"LD_JOIN_FATAL reason=(\S+)", stderr or "")
    return m.group(1) if m else None


def stop_lines(stderr):
    lines = (stderr or "").splitlines()
    return ([ln for ln in lines if ln.startswith("R4_STOP_ARMED")],
            [ln for ln in lines if ln.startswith("R4_STOP_INSTALLED")])


def abort(qc, rid, why):
    """Write $QC/ABORT (row id + why) and exit 3: no count is produced from an aborted run."""
    Path(qc).mkdir(parents=True, exist_ok=True)
    with open(Path(qc) / "ABORT", "a") as fh:
        fh.write(f"{rid}\t{clean(why)}\n")
    sys.stderr.write(f"[measure_qtl_none_statuses] ABORT {rid}: {why}\n")
    raise SystemExit(3)


def check_abort(qc):
    if (Path(qc) / "ABORT").exists():
        sys.stderr.write(f"[measure_qtl_none_statuses] {qc}/ABORT present; stopping\n")
        raise SystemExit(3)


def _result_roots(bases):
    rels = [RESULTS, *paths.result_dirs("fits"), *paths.result_dirs("coloc")]
    return {_real(d, b) for b in bases for d in rels}


def write_guard(p, repo=".", cwd=None):
    """ValueError when `p` (relative to cwd, repo or the module's repo) lies under data/r4/results or any
    paths.result_dirs(...)."""
    s = posixpath.normpath(str(p))
    rels = [RESULTS, *paths.result_dirs("fits"), *paths.result_dirs("coloc")]
    if not os.path.isabs(s) and any(s == d or s.startswith(d + "/") for d in rels):
        raise ValueError(f"{p} lies in a result dir")
    bases = {os.getcwd(), str(repo), str(MODULE_REPO)} | ({str(cwd)} if cwd else set())
    roots = _result_roots(bases)
    for b in bases:
        rp = _real(s, b)
        if any(os.path.commonpath([rp, r]) == r for r in roots):
            raise ValueError(f"{p} lies in a result dir ({rp})")


def child_env(parent, *, rj, profile, mode, script, repo, out):
    """Parent env minus EVERY R4_STOP_* key (incl. R4_STOP_TEST_*), plus the profile's keys and RJ's bin first."""
    env = {k: v for k, v in parent.items() if not k.startswith("R4_STOP_")}
    env.update(R_PROFILE=os.path.abspath(str(profile)), R4_STOP_BEFORE_FIT=mode, R4_STOP_SCRIPT=script,
               R4_STOP_REPO=os.path.abspath(str(repo)), R4_STOP_OUT=os.path.abspath(str(out)),
               PATH=f"{os.path.dirname(str(rj))}:{parent.get('PATH', '')}")
    return env


def _armed_line(mode, script, repo):
    return f"R4_STOP_ARMED {mode} {os.path.realpath(os.path.join(str(repo), script))}"


# ---- GWAS names capture -----------------------------------------------------------------------------------------------
def check_capture_argv(base, got):
    """ValueError unless `got` differs from fit_command's `base` only in the interpreter and the --output value."""
    if base[:3] != ["env", f"SUSIE_MAX_VARIANTS={CAP}", "Rscript"]:
        raise ValueError(f"unexpected fit_command prefix {base[:3]} (cap must be {CAP})")
    if len(got) != len(base):
        raise ValueError(f"capture argv length {len(got)} != fit_command {len(base)}")
    allowed = {2, base.index("--output") + 1}
    diff = [i for i, (x, y) in enumerate(zip(base, got)) if x != y]
    if not set(diff) <= allowed:
        raise ValueError(f"capture argv differs from fit_command at {[(i, base[i], got[i]) for i in diff]}")
    if got[3] not in (CURRENT_SCRIPT, LEGACY_SCRIPT):
        raise ValueError(f"script {got[3]} is neither CURRENT_SCRIPT nor LEGACY_SCRIPT")


def capture_argv(arm, trait, region_safe, config, out_dir, rscript, *, region_id=None, repo="."):
    """commands.fit_command(...) with only `Rscript` -> rscript and `--output` -> out_dir/<trait>.EUR.<region>.json;
    out_dir must lie under data/r4/tmp/ (and not in a result dir)."""
    tmp = _real(TMP, repo)
    od = _real(out_dir, repo)
    if od == tmp or os.path.commonpath([od, tmp]) != tmp:
        raise ValueError(f"out_dir {out_dir} must lie under {TMP}/")
    write_guard(out_dir, repo)
    base = commands.fit_command(arm, trait, ANC, region_safe, config, region_id=region_id)
    cmd = list(base)
    if len(cmd) > 2:
        cmd[2] = str(rscript)
    cmd[cmd.index("--output") + 1] = f"{posixpath.normpath(str(out_dir))}/{trait}.{ANC}.{region_safe}.json"
    check_capture_argv(base, cmd)
    return cmd


def standin_path(qc, arm, trait, region_safe):
    return str(Path(qc) / "standins" / arm / f"{trait}.{ANC}.{region_safe}.fit.rds")


def rds_is_early_exit(rds, rj, run=None):
    code = ('f <- readRDS(commandArgs(TRUE)[1]); '
            'cat(if (is.list(f) && is.null(f$alpha) && is.null(names(f$pip))) "EARLY" else "FIT", "\\n")')
    return _rcall(rj, code, [rds], run).strip().endswith("EARLY")


def capture_run(argv, *, qc, repo, rj, profile, names_out, cwd=None, run=None, _test_env=None):
    """Run a capture argv under the susie_rss stub. Returns the record (outcome `names` or `early_exit`); a missing
    ARMED / INSTALLED line or any fit output writes $QC/ABORT and exits 3; any other rc raises CaptureStop."""
    argv = [str(a) for a in argv]
    script = argv[3]
    out = argv[argv.index("--output") + 1]
    out_p = Path(cwd or ".", out)
    rds_p = Path(str(out_p)[: -len(".json")] + ".fit.rds")
    key = out_p.name[: -len(".json")]
    write_guard(out, repo, cwd)
    write_guard(names_out, repo, cwd)
    names_out = Path(names_out)
    names_out.parent.mkdir(parents=True, exist_ok=True)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    names_out.unlink(missing_ok=True)
    env = child_env(os.environ, rj=rj, profile=profile, mode="susie_rss", script=script, repo=repo, out=names_out)
    if _test_env:
        env.update(_test_env)
    p = _run(run)(argv, capture_output=True, text=True, env=env, cwd=cwd)
    armed, installed = stop_lines(p.stderr)
    rec = {"key": key, "argv": argv, "rc": p.returncode, "armed": armed, "installed": installed,
           "outcome": None, "names": None, "json": str(out_p), "rds": str(rds_p), "stderr_tail": p.stderr[-3000:]}
    if armed != [_armed_line("susie_rss", script, repo)] or installed != [RSS_INSTALLED]:
        abort(qc, key, f"capture rc={p.returncode}: ARMED/INSTALLED lines {armed + installed}")
    if p.returncode == 97:
        if out_p.exists() or rds_p.exists():
            abort(qc, key, "capture rc 97 with a fit output present")
        if not names_out.is_file() or names_out.stat().st_size == 0:
            abort(qc, key, "capture rc 97 without a names file")
        rec.update(outcome="names", names=str(names_out))
        return rec
    if p.returncode == 0:
        status = json.loads(out_p.read_text()).get("status") if out_p.is_file() else None
        if status not in EARLY or not rds_p.is_file() or names_out.exists() or not rds_is_early_exit(rds_p, rj, run):
            abort(qc, key, f"capture rc 0 is not an allowed early exit (status {status}): a fit may have run")
        rec.update(outcome="early_exit")
        return rec
    raise CaptureStop(rec)


def build_standin(names, out_rds, *, rj, repo=".", run=None):
    Path(out_rds).parent.mkdir(parents=True, exist_ok=True)
    p = _run(run)([str(rj), os.path.join(str(repo), STANDIN_REL), str(names), str(out_rds)], capture_output=True,
                  text=True, env=r_env())
    if p.returncode != 0:
        raise RuntimeError(f"stand-in writer failed for {names}: {p.stderr[-2000:]}")
    return str(out_rds)


# ---- the fail-closed QTL runner ---------------------------------------------------------------------------------------
def make_runner(qtl_arm, *, qc, rj, profile, repo=".", gwas_fit_override=None, standins=None, cwd=None, run=None,
                _guard=None, _test_env=None):
    """run= for run_qtl_group_r4.run_row. Accepts only QTL_SCRIPT argv; rewrites only --gwas-fit (QTL_A3 / QTL_A2:
    the stand-in; any arm: <gwas_fit_override>/<fit name> when, and only when, the override is given); arms the
    runsusie stub; checks every run (tripwire). `runner.records[qtl_row_id]` holds each run's record."""
    standins = Path(standins) if standins is not None else Path(qc) / "standins"
    if not _inside(standins, qc):
        raise ValueError(f"stand-in dir {standins} is not under {qc}")
    if gwas_fit_override is not None and not _inside(gwas_fit_override, qc):
        raise ValueError(f"--gwas-fit-override {gwas_fit_override} is not under {qc}")
    fa = G.fit_arm(qtl_arm)
    fit_dir = posixpath.dirname(paths.fit_rds(fa, "t", ANC, "r"))
    want_armed = _armed_line("runsusie", G.QTL_SCRIPT, repo)
    records = {}

    def runner(argv, **kw):
        argv = [str(a) for a in argv]
        out = argv[argv.index("--output") + 1] if "--output" in argv[:-1] else "?"
        rid = Path(out).name[: -len(".qtl.json")] if out.endswith(".qtl.json") else Path(out).name
        if len(argv) < 2 or argv[0] != "Rscript" or argv[1] != G.QTL_SCRIPT:
            abort(qc, rid, f"runner refused a non-QTL_SCRIPT argv: {argv[:2]}")
        write_guard(out, repo, cwd)
        new = list(argv)
        i = new.index("--gwas-fit") + 1
        if posixpath.dirname(new[i]) != fit_dir:
            raise ValueError(f"--gwas-fit {new[i]} is not a {fa} fit")
        name = posixpath.basename(new[i])
        if gwas_fit_override is not None:
            new[i] = str(Path(gwas_fit_override) / name)
        elif qtl_arm in FIXED_ARMS:
            new[i] = str(standins / fa / name)
        if new[i] != argv[i] and not (Path(new[i]).is_file() and _inside(new[i], qc)):
            raise ValueError(f"stand-in {new[i]} missing or not under {qc}")
        out_p = Path(cwd or ".", out)
        marker = Path(os.path.abspath(out_p.parent / f"{rid}.reached_runsusie.json"))
        env = child_env(os.environ, rj=rj, profile=profile, mode="runsusie", script=G.QTL_SCRIPT, repo=repo,
                        out=marker)
        if _test_env:
            env.update(_test_env)
        if _guard is not None:
            _guard(new)
        marker.unlink(missing_ok=True)
        p = _run(run)(new, **{**kw, "env": env, "cwd": cwd})
        armed, installed = stop_lines(p.stderr)
        fatal = ld_join_fatal_reason(p.stderr)
        rec = {"rid": rid, "argv": new, "rc": p.returncode, "armed": armed[0] if len(armed) == 1 else armed or None,
               "installed": installed[0] if len(installed) == 1 else installed or None, "ld_join_fatal": fatal,
               "marker": None, "out_bytes": None, "stderr_tail": (p.stderr or "")[-2000:]}
        records[rid] = rec
        rc = p.returncode
        if armed != [want_armed] or installed != [QTL_INSTALLED]:
            abort(qc, rid, f"rc={rc}: ARMED/INSTALLED lines {armed + installed}")
        if rc == 98:
            abort(qc, rid, "rc 98 (profile refused)")
        if rc not in (0, 97, 1) and not fatal:
            abort(qc, rid, f"unexpected rc {rc}")
        if rc == 97:
            if not marker.is_file() or out_p.exists():
                abort(qc, rid, "rc 97 without the runsusie marker, or with an output JSON")
            try:
                rec["marker"] = json.loads(marker.read_text())
            except ValueError:
                abort(qc, rid, "unreadable runsusie marker")
        elif marker.exists():
            abort(qc, rid, f"runsusie marker present with rc {rc}")
        if rc == 0:
            if not out_p.is_file():
                abort(qc, rid, "rc 0 without an output JSON")
            b = out_p.read_bytes()
            try:
                st = json.loads(b).get("status")
            except ValueError:
                abort(qc, rid, "rc 0 with an unreadable output JSON")
            if st in FIT_RAN:
                abort(qc, rid, f"status {st}: runsusie ran")
            rec["out_bytes"] = b
        elif rc != 97 and out_p.exists():
            abort(qc, rid, f"rc {rc} with an output JSON (written after the fit)")
        return p

    runner.records = records
    return runner


# ---- classification ---------------------------------------------------------------------------------------------------
def too_few_reason(message):
    for rx, reason in TOO_FEW:
        if rx.fullmatch(clean(message)):
            return reason
    raise ValueError(f"unknown too_few_snps message: {message!r}")


def classify(record, doc=None):
    """(outcome, reason) of one run: too_few_snps / <reason>; qtl_dataset_invalid / <coloc message>;
    ld_join_fatal:<r> / <r> (below-floor rows); reached_runsusie / runsusie (rc 97: where qtl_susie_failed could
    occur); hard_fail / <LD_JOIN_FATAL reason or rc=<n>>. Unknown status or message -> ValueError."""
    rc = record["rc"]
    if rc == 97:
        if not record.get("marker"):
            raise ValueError("rc 97 without a runsusie marker")
        return "reached_runsusie", "runsusie"
    if rc == 0:
        d = doc if doc is not None else json.loads(record["out_bytes"])
        st, msg = d.get("status"), d.get("message")
        if st in FIT_RAN:
            raise ValueError(f"status {st} implies a fit ran")
        if st == "too_few_snps":
            return "too_few_snps", too_few_reason(msg)
        if st == "qtl_dataset_invalid":
            return "qtl_dataset_invalid", clean(msg)
        raise ValueError(f"unknown rc-0 status {st!r}")
    fatal = record.get("ld_join_fatal")
    if fatal in G.BELOW_FLOOR:
        return f"ld_join_fatal:{fatal}", fatal
    if fatal:
        return "hard_fail", fatal
    return "hard_fail", f"rc={rc}"


def _message(record, doc):
    if record["rc"] == 97:
        return json.dumps(record["marker"])
    if doc is not None:
        return clean(doc.get("message"))
    if record.get("out_bytes"):
        return clean(json.loads(record["out_bytes"]).get("message"))
    lines = [ln for ln in (record.get("stderr_tail") or "").splitlines()
             if ln.strip() and not ln.startswith("R4_STOP_")]
    return clean(next((ln for ln in lines if "LD_JOIN_FATAL" in ln), lines[-1] if lines else ""))


def _write_tsv(path, cols, rows):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, cols, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)


def measure_group(qtl_arm, region, source, qtd, out, *, qc, rj, profile, repo=".", odir=None, tmpdir=None,
                  gwas_fit_override=None, manifest=MANIFEST, run=None):
    """Verify the group's inputs and panel, then run_qtl_group_r4.run_row for every row with the fail-closed runner;
    write <out>/rows.tsv (ROW_COLS) and return the rows. Paths relative to `repo`."""
    repo = str(repo)
    absr = (lambda p: Path(p) if os.path.isabs(str(p)) else Path(repo, p))
    out = Path(out)
    odir = Path(odir) if odir is not None else out / "docs"
    tmpdir = Path(tmpdir) if tmpdir is not None else out / "tmp"
    for p in (out, odir, tmpdir):
        write_guard(p, repo)
    check_abort(qc)
    rows = G.group_rows(manifest_rows(absr(manifest)), region, source, qtd)
    if not rows:
        raise ValueError(f"no manifest rows for {region} {source} {qtd}")
    fa = G.fit_arm(qtl_arm)
    verify_inputs.verify(G.group_inputs(qtl_arm, rows), G.INPUT_MANIFESTS, repo=repo)
    verify_inputs.verify([paths.panel_path(fa, region, ANC)], [paths.panel_manifest_path(fa, ANC)], repo=repo)
    runner = make_runner(qtl_arm, qc=qc, rj=rj, profile=profile, repo=repo, gwas_fit_override=gwas_fit_override,
                         cwd=repo, run=run)
    odir, tmpdir = absr(odir), absr(tmpdir)
    odir.mkdir(parents=True, exist_ok=True)
    tmpdir.mkdir(parents=True, exist_ok=True)
    pri = G.priors(absr(commands.COLOC_PRIORS))
    sdy = G.qtl_sdy(source, absr(QTL_SOURCES))
    region_id = G.region_ids(absr(paths.regions_csv()))[region]
    stage = arm_stage(qtl_arm)
    results = []
    for row in sorted(rows, key=lambda r: r["qtl_row_id"]):
        check_abort(qc)
        rid = row["qtl_row_id"]
        G.run_row(qtl_arm, row, region_id, str(odir), str(tmpdir), pri, sdy, run=runner)
        rec = runner.records.get(rid)
        if rec is None:
            abort(qc, rid, "row produced no runner record")
        docp = odir / f"{rid}.json"
        doc = json.loads(docp.read_text()) if docp.exists() else None
        if doc is not None and doc.get("status") in FIT_RAN:
            abort(qc, rid, f"row doc status {doc.get('status')}")
        outcome, reason = classify(rec, doc)
        results.append({"qtl_arm": qtl_arm, "arm_stage": stage, "qtl_row_id": rid, "region_safe": region,
                        "trait": row["trait"], "outcome": outcome, "reason": reason, "message": _message(rec, doc),
                        "rc": str(rec["rc"])})
    _write_tsv(absr(out) / "rows.tsv", ROW_COLS, results)
    return results


# ---- static checks ----------------------------------------------------------------------------------------------------
def _has_data_row(path):
    with open(path, "rb") as fh:
        gz = fh.read(2) == b"\x1f\x8b"
    with (gzip.open(path, "rt") if gz else open(path)) as fh:
        fh.readline()
        return any(ln.strip() for ln in fh)


def static_empty_qtl(rows, repo="."):
    """qtl_row_ids whose harmonized QTL file has 0 data rows (run_qtl_coloc.R's first exit)."""
    files = {}
    for r in rows:
        f = harmonized_path(r["source"], r["qtd"], r["molecular_trait_id"], r["region_safe"])
        files.setdefault(f, []).append(r["qtl_row_id"])
    return {rid for f, ids in files.items() if not _has_data_row(os.path.join(str(repo), f)) for rid in ids}


_GWAS_NAMES_R = (
    'for (f in commandArgs(TRUE)) { x <- readRDS(f); s <- NULL; '
    'if (!is.null(x$alpha) && !is.null(colnames(x$alpha))) s <- colnames(x$alpha) '
    'else if (!is.null(names(x$pip))) s <- names(x$pip); '
    'cat(if (is.null(s)) "UNNAMED" else "NAMED", "\\n", sep = "") }')


def static_gwas_unnamed(fits, *, rscript, run=None):
    """{fit RDS: True when run_qtl_coloc.R would find no SNP names (its second exit)}; one R call."""
    fits = [str(f) for f in fits]
    if not fits:
        return {}
    out = [ln for ln in _rcall(rscript, _GWAS_NAMES_R, fits, run).split() if ln in ("NAMED", "UNNAMED")]
    if len(out) != len(fits):
        raise RuntimeError(f"static_gwas_unnamed: {len(out)} answers for {len(fits)} fits")
    return {f: v == "UNNAMED" for f, v in zip(fits, out)}


_PANEL_R = r'''
a <- commandArgs(TRUE); gate <- identical(a[2], "true")
`%||%` <- function(x, y) if (is.null(x)) y else x
bn <- function(obj) {
  if (!is.list(obj) || is.null(obj$variants) || !is.data.frame(obj$variants)) return(NULL)
  v <- obj$variants
  if ("SNP_ID" %in% names(v) && any(!is.na(v$SNP_ID) & v$SNP_ID != "" & v$SNP_ID != "NA")) return(as.character(v$SNP_ID))
  if (all(c("CHR", "POS") %in% names(v))) return(sprintf("%s:%s", v$CHR, v$POS))
  NULL
}
o <- readRDS(a[1])
res <- if (is.list(o) && !is.matrix(o)) {
  ui <- isTRUE(o$use_identity) || is.null(o$R)
  if (ui && gate) "hard_fail:use_identity_under_gate" else if (ui) "ok" else {
    R <- o$R
    nm <- rownames(R) %||% colnames(R) %||% bn(o)
    if (is.null(nm)) "too_few_snps:ld_unnamed_variants"
    else if ((is.null(rownames(R)) || is.null(colnames(R))) && length(nm) != nrow(R)) "too_few_snps:ld_rownames_length"
    else if (!gate) "ok"
    else if (is.null(o$variants) || !is.data.frame(o$variants)) "hard_fail:panel_variants_absent"
    else if (nrow(o$variants) != nrow(R)) "hard_fail:panel_variants_out_of_step"
    else "ok"
  }
} else if (is.matrix(o) || inherits(o, "Matrix")) {
  if (is.null(rownames(o) %||% colnames(o))) "too_few_snps:ld_unnamed"
  else if (gate) "hard_fail:panel_variants_absent" else "ok"
} else "too_few_snps:ld_class"
cat("BRANCH", res, "\n")
'''


def panel_branch(panel, ld_allele_join, *, rscript, run=None):
    """The branch run_qtl_coloc.R's LD-panel block takes for `panel` under the arm's --ld-allele-join flag:
    `ok`, `too_few_snps:<ld reason>` or `hard_fail:<LD_JOIN_FATAL reason>`. Reached only by overlap-passing rows."""
    out = _rcall(rscript, _PANEL_R, [panel, "true" if ld_allele_join else "false"], run)
    hit = [ln.split()[1] for ln in out.splitlines() if ln.startswith("BRANCH ")]
    if len(hit) != 1:
        raise RuntimeError(f"panel_branch {panel}: {out[-500:]}")
    return hit[0]


def static_panel_checks(qtl_arm, region, *, rscript, repo=".", run=None):
    fa = G.fit_arm(qtl_arm)
    return panel_branch(os.path.join(str(repo), paths.panel_path(fa, region, ANC)),
                        G.QTL_ARMS[qtl_arm]["ld_allele_join"] == "true", rscript=rscript, run=run)


def check_S(rows, static):
    """Mismatches (empty list = PASS): (i) measured empty_qtl == static empty QTL files, per arm, row by row;
    (ii) measured gwas_unnamed == static unnamed fits (non-empty rows); (iii) every row that passed the overlap check
    (reason not in PRE_PANEL_REASONS): a non-`ok` region branch must be the row's reason, an `ok` branch must not
    leave a panel-structure reason. Rows that exited before the panel are not compared."""
    bad = []
    for a in sorted({r["qtl_arm"] for r in rows}):
        ar = [r for r in rows if r["qtl_arm"] == a]
        ids = {r["qtl_row_id"] for r in ar}
        st_empty = set(static["empty_qtl"]) & ids
        m_empty = {r["qtl_row_id"] for r in ar if r["reason"] == "empty_qtl"}
        if m_empty != st_empty:
            bad.append(f"{a} empty_qtl: measured-only {sorted(m_empty - st_empty)[:5]} "
                       f"static-only {sorted(st_empty - m_empty)[:5]}")
        st_un = {rid for aa, rid in static.get("gwas_unnamed", ()) if aa == a} & (ids - st_empty)
        m_un = {r["qtl_row_id"] for r in ar if r["reason"] == "gwas_unnamed"}
        if m_un != st_un:
            bad.append(f"{a} gwas_unnamed: measured-only {sorted(m_un - st_un)[:5]} "
                       f"static-only {sorted(st_un - m_un)[:5]}")
        for r in ar:
            if r["reason"] in PRE_PANEL_REASONS:
                continue
            br = static["panel"].get((a, r["region_safe"]))
            if br is None:
                bad.append(f"{a} {r['qtl_row_id']}: no static panel branch for {r['region_safe']}")
            elif br == "ok":
                if r["reason"] in PANEL_REASONS:
                    bad.append(f"{a} {r['qtl_row_id']}: panel reason {r['reason']} but branch ok")
            else:
                kind, why = br.split(":", 1)
                if r["reason"] != why or not r["outcome"].startswith(kind):
                    bad.append(f"{a} {r['qtl_row_id']}: {r['outcome']}/{r['reason']} != branch {br}")
    return bad


def summarise_fallback(rows, static):
    """Pre-declared fallback labels, in the script's exit order: empty_qtl (exact) -> gwas_unnamed (exact) ->
    region branch too_few_snps:<r> -> too_few_snps / fit_qtl_overlap_or_<r> (outcome exact, reason not separable) ->
    region branch hard_fail:<r> -> too_few_snps_or_hard_fail / fit_qtl_overlap_or_<r> (a bound) -> not_measured."""
    out = []
    for r in rows:
        a, rid = r["qtl_arm"], r["qtl_row_id"]
        br = static["panel"].get((a, r["region_safe"]))
        if br is None:
            raise ValueError(f"no static panel branch for {(a, r['region_safe'])}")
        if rid in static["empty_qtl"]:
            o, why = "too_few_snps", "empty_qtl"
        elif (a, rid) in static.get("gwas_unnamed", ()):
            o, why = "too_few_snps", "gwas_unnamed"
        elif br.startswith("too_few_snps:"):
            o, why = "too_few_snps", f"fit_qtl_overlap_or_{br.split(':', 1)[1]}"
        elif br.startswith("hard_fail:"):
            o, why = "too_few_snps_or_hard_fail", f"fit_qtl_overlap_or_{br.split(':', 1)[1]}"
        elif br == "ok":
            o, why = "not_measured", "-"
        else:
            raise ValueError(f"unknown panel branch {br!r}")
        out.append({**r, "arm_stage": arm_stage(a), "outcome": o, "reason": why, "message": "", "rc": ""})
    return out


# ---- counts -----------------------------------------------------------------------------------------------------------
def _validate(r, mode):
    o, why = r["outcome"], r["reason"]
    if mode == "full":
        if o not in FULL_OUTCOMES:
            raise ValueError(f"{r['qtl_row_id']}: unknown outcome {o!r}")
        if o == "too_few_snps" and too_few_reason(r.get("message", "")) != why:
            raise ValueError(f"{r['qtl_row_id']}: reason {why} != the message's {r.get('message')!r}")
        if o == "reached_runsusie" and why != "runsusie":
            raise ValueError(f"{r['qtl_row_id']}: reached_runsusie reason {why}")
        if o.startswith("ld_join_fatal:") and why != o.split(":", 1)[1]:
            raise ValueError(f"{r['qtl_row_id']}: {o} reason {why}")
        if not why:
            raise ValueError(f"{r['qtl_row_id']}: empty reason")
    else:
        if o not in FALLBACK_OUTCOMES:
            raise ValueError(f"{r['qtl_row_id']}: outcome {o!r} not a fallback label")
        ok = {"too_few_snps": ("empty_qtl", "gwas_unnamed", *(f"fit_qtl_overlap_or_{x}" for x in PANEL_TOO_FEW)),
              "too_few_snps_or_hard_fail": tuple(f"fit_qtl_overlap_or_{x}" for x in PANEL_HARD),
              "not_measured": ("-",)}[o]
        if why not in ok:
            raise ValueError(f"{r['qtl_row_id']}: fallback {o}/{why} not allowed")


def summarise(rows, manifest_ids, *, mode="full", meta=None, arms_=tuple(G.QTL_ARMS)):
    """The counts manifest text: per (qtl_arm, arm_stage, outcome, reason) row counts; each arm must carry every
    manifest id exactly once (`# total <arm> <n>`); `# mode`, `# exact` / `# outcome_exact` / `# bound` lines."""
    if mode not in ("full", "fallback"):
        raise ValueError(mode)
    by = {a: [] for a in arms_}
    for r in rows:
        if r["qtl_arm"] not in by:
            raise ValueError(f"unknown qtl_arm {r['qtl_arm']}")
        if r["arm_stage"] != arm_stage(r["qtl_arm"]):
            raise ValueError(f"{r['qtl_row_id']}: arm_stage {r['arm_stage']} != {arm_stage(r['qtl_arm'])}")
        _validate(r, mode)
        by[r["qtl_arm"]].append(r)
    for a in arms_:
        rec = reconcile(manifest_ids, [r["qtl_row_id"] for r in by[a]])
        if not rec.ok:
            raise ValueError(f"{a}: rows vs manifest: {rec.summary()}")
    n = Counter((r["qtl_arm"], r["arm_stage"], r["outcome"], clean(r["reason"])) for r in rows)
    present = {(k[2], k[3]) for k in n}
    lines = ["# qtl_none_status_counts: pre-fit QTL row outcomes per arm (15.9c); no SuSiE fit ran",
             f"# mode {mode}"]
    for k in ("measured_at", "inputs_sha256", "rows_tsv_sha256"):
        if meta and k in meta:
            lines.append(f"# {k} {meta[k]}")
    lines += [f"# total {a} {len(by[a])}" for a in arms_]
    if mode == "full":
        exact = sorted({f"{o}/{w}" for o, w in present if o in ("too_few_snps",) or o.startswith("ld_join_fatal:")})
        exact += [f"{o}/*" for o in ("qtl_dataset_invalid", "hard_fail") if any(p[0] == o for p in present)]
        lines.append("# exact " + " ".join(exact))
        lines.append("# bound reached_runsusie/runsusie=upper_bound_of:qtl_susie_failed")
    else:
        lines.append("# exact too_few_snps/empty_qtl too_few_snps/gwas_unnamed")
        oe = sorted(f"{o}/{w}" for o, w in present if o == "too_few_snps" and w.startswith("fit_qtl_overlap_or_"))
        lines.append("# outcome_exact " + " ".join(oe))
        bd = sorted(f"{o}/{w}" for o, w in present if o == "too_few_snps_or_hard_fail")
        lines.append("# bound " + " ".join(bd + ["not_measured/-"]))
    lines.append("\t".join(["qtl_arm", "arm_stage", "outcome", "reason", "n_rows"]))
    order = {a: i for i, a in enumerate(arms_)}
    for (a, s, o, w), c in sorted(n.items(), key=lambda kv: (order[kv[0][0]], kv[0][2], kv[0][3])):
        lines.append("\t".join([a, s, o, w, str(c)]))
    return "\n".join(lines) + "\n"


# ---- comparators and comparability ------------------------------------------------------------------------------------
def fit_names(rds, rscript, run=None):
    """colnames(alpha) minus `null`, in order; None when the RDS has no named alpha (early exit / un-annotated)."""
    code = ('f <- readRDS(commandArgs(TRUE)[1]); x <- if (is.list(f)) colnames(f$alpha) else NULL; '
            'if (is.null(x)) cat("NO_NAMES\\n") else cat("NAMES", x[x != "null"], sep = "\\n")')
    out = _rcall(rscript, code, [rds], run).splitlines()
    if out[:1] != ["NAMES"]:
        return None
    return out[1:] or None


def compare_names(captured, names):
    """Ordered, exact equality of the captured names with colnames(fit$alpha) minus `null`."""
    return "PASS" if list(captured) == [x for x in names if x != "null"] else "FAIL"


def _strip_argv(b):
    if b is None:
        return None
    s = b.decode() if isinstance(b, (bytes, bytearray)) else str(b)
    key = '\n "argv": '
    if s.count(key) > 1:
        raise ValueError("two top-level argv keys")
    i = s.find(key)
    if i < 0:
        return s.encode()
    _, end = json.JSONDecoder().raw_decode(s, i + len(key))
    if s[end:end + 1] == ",":
        end += 1
    return (s[:i] + s[end:]).encode()


def compare_docs(a, b):
    """PASS when (outcome, reason) are equal and the row JSON bytes are equal after removing the top-level argv."""
    if (a["outcome"], a["reason"]) != (b["outcome"], b["reason"]):
        return "FAIL"
    return "PASS" if _strip_argv(a.get("json")) == _strip_argv(b.get("json")) else "FAIL"


def _git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def _table_at(repo, rev, path, delim="\t"):
    p = _git(repo, "show", f"{rev}:{path}")
    if p.returncode != 0:
        return None
    return list(csv.DictReader(io.StringIO(p.stdout), delimiter=delim))


def _rows_for(rows, value, keys=("path", "rel_path")):
    v = posixpath.normpath(str(value))
    return [r for r in rows or [] if any(posixpath.normpath(r.get(k) or "") == v for k in keys if k in r)]


_DIGEST_CACHE = {}


def policy_digest(policy, rscript, run=None):
    """digest::digest(yaml::read_yaml(policy), algo = "sha1") -- the scripts' policy_hash rule (one R call per
    distinct policy content)."""
    k = _sha256(policy)
    if k not in _DIGEST_CACHE:
        out = _rcall(rscript, 'cat("DIGEST", digest::digest(yaml::read_yaml(commandArgs(TRUE)[1]), algo = "sha1"), '
                              '"\\n")', [policy], run)
        hit = [ln.split()[1] for ln in out.splitlines() if ln.startswith("DIGEST ")]
        if len(hit) != 1:
            raise RuntimeError(f"policy digest failed for {policy}: {out[-300:]}")
        _DIGEST_CACHE[k] = hit[0]
    return _DIGEST_CACHE[k]


def _check_script(arm, sha, repo):
    script = ARMS[arm]["script"]
    if script == LEGACY_SCRIPT:
        pinned = [r["sha256"] for r in _rows_for(_table_at(repo, sha, f"{paths.MAN}/legacy_code_sha256.tsv"),
                                                 LEGACY_SCRIPT)]
        f = os.path.join(str(repo), LEGACY_SCRIPT)
        today = _sha256_cached(f) if os.path.isfile(f) else None
        return f"ok sha256={today}" if pinned and today and all(p == today for p in pinned) else \
            f"script_sha pinned={pinned} today={today}"
    if script == CURRENT_SCRIPT:
        rc = _git(repo, "diff", "--quiet", sha, "HEAD", "--", CURRENT_SCRIPT).returncode
        return "ok unchanged_since_git_sha" if rc == 0 else f"script_sha git_diff_rc={rc}"
    return f"script_sha unknown script {script}"


def _check_inputs(arm, sha, repo, doc, rec):
    bad = []
    for key, man in (("sumstats", verify_inputs.SUMSTATS), ("variant_catalog_path", verify_inputs.CATALOGS)):
        val = doc.get(key)
        if not val:
            bad.append(f"{key}:absent")
            continue
        at, head = _rows_for(_table_at(repo, sha, man), val), _rows_for(_table_at(repo, "HEAD", man), val)
        f = os.path.join(str(repo), val)
        if not at or at != head:
            bad.append(f"{key}:manifest_row")
        elif not os.path.isfile(f) or any(r.get("sha256") != _sha256_cached(f) for r in at):
            bad.append(f"{key}:sha256")
    decl = rec.get("declared")
    f = os.path.join(str(repo), decl) if decl else None
    if not decl or not os.path.isfile(f) or rec.get("sha256") != _sha256_cached(f):
        bad.append("ld:sha256")
    pm = paths.panel_manifest_path(arm, ANC)
    at, head = _rows_for(_table_at(repo, sha, pm), decl or ""), _rows_for(_table_at(repo, "HEAD", pm), decl or "")
    if not at or at != head:
        bad.append("panel_manifest_row")
    return "ok" if not bad else "inputs " + ",".join(bad)


def _check_policy(arm, repo, doc, rec, rscript, run):
    f = os.path.join(str(repo), ARMS[arm]["policy"])
    if not os.path.isfile(f):
        return "policy file_missing"
    s = _sha256(f)
    ok = s == rec.get("policy_sha256")
    parts = [f"sha256={s}"]
    if "policy_hash" in doc:
        d = policy_digest(f, rscript, run)
        parts.append(f"digest={d}")
        ok = ok and d == doc["policy_hash"]
    return ("ok " if ok else "policy ") + " ".join(parts)


def _check_regions(sha, region, repo):
    def rows(rev):
        t = _table_at(repo, rev, paths.regions_csv(), ",")
        return [r for r in t or [] if commands.safe_region_id(r.get("region_id", "")) == region]
    at, head = rows(sha), rows("HEAD")
    return "ok" if at and at == head else f"regions_csv at={len(at)} head={len(head)} equal={at == head}"


def comparability(arm, trait, region, *, repo=".", rscript, fit_json=None, receipt=None, fit_rds=None, run=None):
    """{comparable, why ('' or NOT_COMPARABLE:<why>), detail} from named sources only, checked in order: names (fit RDS
    has colnames(alpha)), provenance (receipt git_sha in the repo), script, inputs, policy (sha256 == receipt
    policy_sha256 and, where the fit JSON has policy_hash, == the scripts' R digest rule), regions_csv."""
    repo = str(repo)
    fj = fit_json or os.path.join(repo, paths.fit_json(arm, trait, ANC, region))
    rj = receipt or os.path.join(repo, paths.ld_receipt_json(arm, trait, ANC, region))
    rds = fit_rds or os.path.join(repo, paths.fit_rds(arm, trait, ANC, region))
    v = {}
    v["names"] = "ok" if os.path.isfile(rds) and fit_names(rds, rscript, run) else "no_names"
    doc = json.loads(Path(fj).read_text()) if os.path.isfile(fj) else {}
    rec = json.loads(Path(rj).read_text()) if os.path.isfile(rj) else {}
    sha = rec.get("git_sha") or ""
    prov = bool(re.fullmatch(r"[0-9a-f]{7,40}", sha)) and _git(repo, "cat-file", "-e", f"{sha}^{{commit}}").returncode == 0
    v["provenance"] = f"ok git_sha={sha}" if prov else f"no_provenance git_sha={sha or '-'}"
    if prov:
        v["script"] = _check_script(arm, sha, repo)
        v["inputs"] = _check_inputs(arm, sha, repo, doc, rec)
        v["regions_csv"] = _check_regions(sha, region, repo)
    v["policy"] = _check_policy(arm, repo, doc, rec, rscript, run)
    order = (("names", "no_names"), ("provenance", "no_provenance"), ("script", "script_sha"), ("inputs", "inputs"),
             ("policy", "policy"), ("regions_csv", "regions_csv"))
    why = ""
    for k, w in order:
        if not v.get(k, "").startswith("ok"):
            why = f"NOT_COMPARABLE:{w}"
            break
    detail = "; ".join(f"{k}={v.get(k, 'not_checked')}" for k, _ in order)
    return {"comparable": not why, "why": why, "detail": detail}


# ---- canary (Task 3 step 1b) ------------------------------------------------------------------------------------------
def swap_inputs(argv, path_flags, root):
    """argv with every path flag's value except --output replaced by root/<value> (relative values only)."""
    out = [str(a) for a in argv]
    for f in path_flags:
        if f != "--output" and f in out[:-1]:
            i = out.index(f) + 1
            out[i] = os.path.join(str(root), out[i])
    return out


def _is_interp(x):
    return os.path.basename(str(x)) == "Rscript"


def canary_guard(argv, script, fixtures, out, cwd):
    """ValueError unless: the prefix is [interp] or [env, SUSIE_MAX_VARIANTS=<n>, interp] followed by `script`; every
    later element is a known flag + value; every path value (realpath, relative to cwd) lies under `fixtures`, except
    --output, which lies under `out`. Deny by default."""
    argv = [str(a) for a in argv]
    if script in (CURRENT_SCRIPT, LEGACY_SCRIPT):
        pflags, nflags = FIT_PATH_FLAGS, FIT_NONPATH_FLAGS
    elif script == G.QTL_SCRIPT:
        pflags, nflags = QTL_PATH_FLAGS, QTL_NONPATH_FLAGS
    else:
        raise ValueError(f"no canary rules for {script}")
    if script not in argv:
        raise ValueError(f"script {script} not in argv")
    si = argv.index(script)
    pre = argv[:si]
    if not ((len(pre) == 1 and _is_interp(pre[0])) or
            (len(pre) == 3 and pre[0] == "env" and re.fullmatch(r"SUSIE_MAX_VARIANTS=\d+", pre[1]) and
             _is_interp(pre[2]))):
        raise ValueError(f"unexpected prefix {pre}")
    rest = argv[si + 1:]
    if len(rest) % 2:
        raise ValueError("flag without a value")
    fx, od = os.path.realpath(str(fixtures)), os.path.realpath(str(out))
    seen = set()
    for f, val in zip(rest[::2], rest[1::2]):
        if not f.startswith("--") or f in seen:
            raise ValueError(f"bad or repeated flag {f}")
        seen.add(f)
        if f in pflags:
            rp = os.path.realpath(os.path.join(str(cwd), val))
            root = od if f == "--output" else fx
            if os.path.commonpath([rp, root]) != root:
                raise ValueError(f"{f} {val} -> {rp} is not under {root}")
        elif f not in nflags:
            raise ValueError(f"unknown flag {f}")


def _prehook(path, pkg, fn, sentinel):
    wrap = (f'local({{ ns <- asNamespace("{pkg}"); real <- get("{fn}", envir = ns); '
            f'utils::assignInNamespace("{fn}", function(...) {{ file.create("{sentinel}"); real(...) }}, "{pkg}") }})')
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(f'setHook(packageEvent("{pkg}", "onLoad"), function(...) {wrap})\n')
    return str(path)


CANARY_COLS = ["case", "script", "argv", "expected", "rc", "armed", "installed", "sentinel", "fit_output", "result"]


def canary(qc, *, repo, rj, profile, fixtures, trait, region, qtl_row, run=None, test_prehook=True, check_only=False):
    """The four RJ canary cases on fixture trees fixtures/{current,legacy,qtl} (production argv shapes, input paths
    swapped into the fixtures, outputs under $QC/canary/): current_97, legacy_97, runsusie_97, mismatch_98. Every argv
    passes canary_guard before anything runs. Writes $QC/canary_15_9c.tsv; returns its rows."""
    from ta_r4.measure_fit_eligibility import arm_config
    qc, fx = Path(qc), Path(fixtures)
    cdir, outd = qc / "canary", qc / "canary" / "out"
    run = _run(run)
    cases = {}
    for case, which, arm, script in (("current_97", "current", "A3_1kg", CURRENT_SCRIPT),
                                     ("legacy_97", "legacy", "repro_routeL", LEGACY_SCRIPT),
                                     ("mismatch_98", "legacy", "repro_routeL", LEGACY_SCRIPT)):
        od = outd / case
        base = capture_argv(arm, trait, region, arm_config(arm, repo), str(od), rj, region_id=region, repo=repo)
        argv = swap_inputs(base, FIT_PATH_FLAGS, fx / which)
        keep = [i for i, x in enumerate(base) if not (i > 0 and base[i - 1] in FIT_PATH_FLAGS[:-1])]
        if [base[i] for i in keep] != [argv[i] for i in keep]:
            raise ValueError(f"{case}: a non-input element changed")
        canary_guard(argv, script, fx, cdir, cwd=fx / which)
        cases[case] = (argv, script, fx / which, od)
    row = dict(qtl_row)
    fa = G.fit_arm("QTL_A3")
    st = fx / "qtl_standins"
    src = fx / "qtl" / paths.fit_rds(fa, row["trait"], ANC, row["region_safe"])
    dst = st / fa / src.name
    qout = outd / "runsusie_97" / f"{row['qtl_row_id']}.qtl.json"
    qargv = G.qtl_command("QTL_A3", row, str(qout), 1.0)
    pre = list(qargv)
    pre[pre.index("--gwas-fit") + 1] = str(dst)
    canary_guard(pre, G.QTL_SCRIPT, fx, cdir, cwd=fx / "qtl")
    if check_only:
        return []
    rows, aborted = [], False
    for case in ("current_97", "legacy_97"):
        argv, script, root, od = cases[case]
        shutil.rmtree(od, ignore_errors=True)
        sent = cdir / f"sentinel_{case}"
        sent.unlink(missing_ok=True)
        hook = _prehook(cdir / "hooks" / f"{case}.R", "susieR", "susie_rss", sent)
        names = od / "names.txt"
        js = Path(argv[argv.index("--output") + 1])
        rds = Path(str(js)[: -len(".json")] + ".fit.rds")
        rec = {"rc": None, "armed": [], "installed": [], "outcome": None}
        try:
            rec = capture_run(argv, qc=qc, repo=repo, rj=rj, profile=profile, names_out=names, cwd=root, run=run,
                              _test_env={"R4_STOP_TEST_PREHOOK": hook} if test_prehook else None)
        except CaptureStop as e:
            rec = e.record
        except SystemExit:
            aborted = True
        fit_out = js.exists() or rds.exists()
        ok = (rec["rc"] == 97 and rec["outcome"] == "names" and len(rec["armed"]) == 1 and len(rec["installed"]) == 1
              and not sent.exists() and not fit_out and names.is_file() and names.stat().st_size > 0)
        rows.append({"case": case, "script": script, "argv": " ".join(argv),
                     "expected": "rc97 armed installed names no_sentinel no_fit_output", "rc": rec["rc"],
                     "armed": "yes" if rec["armed"] else "no", "installed": "yes" if rec["installed"] else "no",
                     "sentinel": "yes" if sent.exists() else "no", "fit_output": "yes" if fit_out else "no",
                     "result": "PASS" if ok else "FAIL"})
    # runsusie_97: QTL_SCRIPT through the runner (the fixture fit as the QTL_A3 stand-in)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    shutil.rmtree(qout.parent, ignore_errors=True)
    qout.parent.mkdir(parents=True)
    sent = cdir / "sentinel_runsusie_97"
    sent.unlink(missing_ok=True)
    hook = _prehook(cdir / "hooks" / "runsusie_97.R", "coloc", "runsusie", sent)
    runner = make_runner("QTL_A3", qc=qc, rj=rj, profile=profile, repo=repo, standins=st, cwd=fx / "qtl", run=run,
                         _guard=lambda a: canary_guard(a, G.QTL_SCRIPT, fx, cdir, cwd=fx / "qtl"),
                         _test_env={"R4_STOP_TEST_PREHOOK": hook} if test_prehook else None)
    try:
        runner(qargv, capture_output=True, text=True)
    except SystemExit:
        aborted = True
    rec = runner.records.get(row["qtl_row_id"], {"rc": None, "armed": None, "installed": None, "marker": None,
                                                 "argv": qargv})
    ok = rec["rc"] == 97 and rec["marker"] is not None and rec["armed"] and rec["installed"] and not sent.exists() \
        and not qout.exists()
    rows.append({"case": "runsusie_97", "script": G.QTL_SCRIPT, "argv": " ".join(rec["argv"]),
                 "expected": "rc97 armed installed marker no_sentinel no_output_json", "rc": rec["rc"],
                 "armed": "yes" if rec["armed"] else "no", "installed": "yes" if rec["installed"] else "no",
                 "sentinel": "yes" if sent.exists() else "no", "fit_output": "yes" if qout.exists() else "no",
                 "result": "PASS" if ok else "FAIL"})
    # mismatch_98: LEGACY_SCRIPT argv with R4_STOP_SCRIPT = CURRENT_SCRIPT
    argv, script, root, od = cases["mismatch_98"]
    shutil.rmtree(od, ignore_errors=True)
    od.mkdir(parents=True)
    sent = cdir / "sentinel_mismatch_98"
    sent.unlink(missing_ok=True)
    hook = _prehook(cdir / "hooks" / "mismatch_98.R", "susieR", "susie_rss", sent)
    names = od / "names.txt"
    env = child_env(os.environ, rj=rj, profile=profile, mode="susie_rss", script=CURRENT_SCRIPT, repo=repo, out=names)
    if test_prehook:
        env["R4_STOP_TEST_PREHOOK"] = hook
    p = run(argv, capture_output=True, text=True, env=env, cwd=root)
    armed, installed = stop_lines(p.stderr)
    js = Path(argv[argv.index("--output") + 1])
    fit_out = js.exists() or Path(str(js)[: -len(".json")] + ".fit.rds").exists() or names.exists()
    ok = p.returncode == 98 and not armed and not installed and not sent.exists() and not fit_out
    rows.append({"case": "mismatch_98", "script": script, "argv": " ".join(argv),
                 "expected": "rc98 no_armed no_sentinel no_output", "rc": p.returncode,
                 "armed": "yes" if armed else "no", "installed": "yes" if installed else "no",
                 "sentinel": "yes" if sent.exists() else "no", "fit_output": "yes" if fit_out else "no",
                 "result": "PASS" if ok else "FAIL"})
    _write_tsv(qc / "canary_15_9c.tsv", CANARY_COLS, rows)
    if aborted:
        raise SystemExit(3)
    return rows


# ---- CLI --------------------------------------------------------------------------------------------------------------
def _task_line(path, task):
    for ln in Path(path).read_text().splitlines():
        f = ln.split("\t")
        if ln and not ln.startswith("#") and f[0] == str(task):
            return f
    raise ValueError(f"task {task} not in {path}")


def _all_rows(base):
    out = []
    for p in sorted(Path(base, "rows").glob("*/*/rows.tsv")):
        with open(p, newline="") as fh:
            out += list(csv.DictReader(fh, delimiter="\t"))
    return out


def load_static(path, manifest):
    """static_15_9c.tsv -> {empty_qtl: {rid}, gwas_unnamed: {(qtl_arm, rid)}, panel: {(qtl_arm, region): branch}}."""
    rows = manifest_rows(manifest)
    empty, unnamed_fit, panel = set(), set(), {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["kind"] == "empty_qtl" and r["value"] == "true":
                empty.add(r["key"])
            elif r["kind"] == "gwas_fit" and r["value"] == "unnamed":
                unnamed_fit.add((r["qtl_arm"], r["key"]))
            elif r["kind"] == "panel":
                panel[(r["qtl_arm"], r["key"])] = r["value"]
    unnamed = {(a, r["qtl_row_id"]) for a in G.QTL_ARMS for r in rows
               if (a, f"{r['trait']}:{r['region_safe']}") in unnamed_fit}
    return {"empty_qtl": empty, "gwas_unnamed": unnamed, "panel": panel}


def _static(qc, rs, repo, manifest):
    rows = manifest_rows(os.path.join(repo, manifest))
    out = [{"kind": "empty_qtl", "qtl_arm": "*", "key": rid, "value": "true"}
           for rid in sorted(static_empty_qtl(rows, repo))]
    keys = sorted({(r["trait"], r["region_safe"]) for r in rows})
    fits = {}
    for a in G.QTL_ARMS:
        fa = G.fit_arm(a)
        for t, reg in keys:
            fits[(a, t, reg)] = standin_path(qc, fa, t, reg) if a in FIXED_ARMS else \
                os.path.join(repo, paths.fit_rds(fa, t, ANC, reg))
    un = static_gwas_unnamed(sorted(set(fits.values())), rscript=rs)
    out += [{"kind": "gwas_fit", "qtl_arm": a, "key": f"{t}:{reg}", "value": "unnamed" if un[f] else "named",
             "path": f} for (a, t, reg), f in sorted(fits.items())]
    for a in G.QTL_ARMS:
        for reg in sorted({r["region_safe"] for r in rows}):
            out.append({"kind": "panel", "qtl_arm": a, "key": reg,
                        "value": static_panel_checks(a, reg, rscript=rs, repo=repo)})
    _write_tsv(Path(qc) / "static_15_9c.tsv", ["kind", "qtl_arm", "key", "value", "path"], out)
    return 0


def _plan(qc, rj, py, repo, tasks, weights, manifest):
    rows = manifest_rows(os.path.join(repo, manifest))
    w = {}
    if weights:
        with open(weights, newline="") as fh:
            w = {(r["qtl_arm"], r["region"]): float(r["weight_per_row"]) for r in csv.DictReader(fh, delimiter="\t")}
    groups = []
    for a in G.QTL_ARMS:
        for (src, qtd, reg), rs in sorted(group_index(rows).items()):
            if (Path(qc) / "rows" / a / f"{reg}.{src}.{qtd}" / "rows.tsv").exists():
                continue
            groups.append((len(rs) * w.get((a, reg), 1.0), f"{a}|{reg}|{src}|{qtd}"))
    n = max(1, min(tasks, len(groups)))
    bins = [[0.0, []] for _ in range(n)]
    for wt, g in sorted(groups, key=lambda x: (-x[0], x[1])):
        b = min(bins, key=lambda x: x[0])
        b[0] += wt
        b[1].append(g)
    lst = Path(qc) / "runlist.tsv"
    lines = ["# task\tgroups\tweight"] + [f"{i}\t{','.join(b[1])}\t{b[0]:.1f}" for i, b in enumerate(bins, 1) if b[1]]
    lst.write_text("\n".join(lines) + "\n")
    q = lambda s: shlex.quote(os.path.abspath(str(s)))
    (Path(qc) / "run_array.sh").write_text(
        "#!/bin/bash\n# measure_qtl_none_statuses plan; usage: sbatch -t .. --mem=.. --array=1-K run_array.sh [OFFSET]\n"
        "set -uo pipefail\nOFFSET=${1:-0}\nTASK=$((SLURM_ARRAY_TASK_ID + OFFSET))\n"
        f"cd {q(repo)}\ntest -e {q(qc)}/ABORT && exit 3\n"
        f"PYTHONPATH=src/python {q(py)} -B -m prelock_tools.measure_qtl_none_statuses run --qc {q(qc)} --rj {q(rj)} "
        f"--repo {q(repo)} --list {q(lst)} --task \"$TASK\"\n")
    print(f"[measure_qtl_none_statuses] plan: {len(groups)} groups in {sum(1 for b in bins if b[1])} tasks -> {lst}")
    return 0


def _summarise(qc, out, fallback, repo, manifest):
    mrows = manifest_rows(os.path.join(repo, manifest))
    ids = [r["qtl_row_id"] for r in mrows]
    st_path = Path(qc) / "static_15_9c.tsv"
    if fallback:
        static = load_static(st_path, os.path.join(repo, manifest))
        base = [{"qtl_arm": a, "qtl_row_id": r["qtl_row_id"], "region_safe": r["region_safe"], "trait": r["trait"]}
                for a in G.QTL_ARMS for r in mrows]
        rows = summarise_fallback(base, static)
        (Path(qc) / "check_S.txt").write_text("S N/A fallback\n")
    else:
        rows = _all_rows(qc)
    rows = sorted(rows, key=lambda r: (r["qtl_arm"], r["qtl_row_id"]))
    buf = io.StringIO()
    w = csv.DictWriter(buf, ROW_COLS, delimiter="\t", lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    gz = Path(qc) / "qtl_row_outcomes.tsv.gz"
    with open(gz, "wb") as fh, gzip.GzipFile(fileobj=fh, mode="wb", mtime=0) as z:
        z.write(buf.getvalue().encode())
    head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    inp = f"qtl_manifest={_sha256(os.path.join(repo, manifest))} static=" + \
        (_sha256(st_path) if st_path.exists() else "-")
    text = summarise(rows, ids, mode="fallback" if fallback else "full",
                     meta={"measured_at": head, "inputs_sha256": inp, "rows_tsv_sha256": _sha256(gz)})
    Path(out).write_text(text)
    print(f"[measure_qtl_none_statuses] summarise -> {out} ({len(rows)} rows)")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, rj=True):
        p.add_argument("--qc", default=QC_DEFAULT)
        p.add_argument("--repo", default=".")
        p.add_argument("--manifest", default=MANIFEST)
        if rj:
            p.add_argument("--rj", required=True, help="the production job env's Rscript")
            p.add_argument("--profile", help=f"default <repo>/{PROFILE_REL}")
        return p

    c = common(sub.add_parser("capture"))
    c.add_argument("--list", required=True)
    c.add_argument("--task", type=int, required=True)
    k = common(sub.add_parser("canary"))
    k.add_argument("--fixtures", required=True)
    k.add_argument("--trait", required=True)
    k.add_argument("--region", required=True)
    k.add_argument("--qtl-row-id", required=True)
    k.add_argument("--check-only", action="store_true")
    p = common(sub.add_parser("plan"))
    p.add_argument("--py", required=True)
    p.add_argument("--tasks", type=int, required=True)
    p.add_argument("--weights")
    r = common(sub.add_parser("run"))
    r.add_argument("--list", required=True)
    r.add_argument("--task", type=int, required=True)
    r.add_argument("--gwas-fit-override")
    s = common(sub.add_parser("static"), rj=False)
    s.add_argument("--rs", required=True)
    common(sub.add_parser("check-s"), rj=False)
    m = common(sub.add_parser("summarise"), rj=False)
    m.add_argument("--out", required=True)
    m.add_argument("--fallback", action="store_true")
    a = ap.parse_args(argv)
    repo = os.path.abspath(a.repo)
    profile = getattr(a, "profile", None) or os.path.join(repo, PROFILE_REL)
    qc = a.qc if os.path.isabs(a.qc) else os.path.join(repo, a.qc)

    if a.cmd == "capture":
        from ta_r4.measure_fit_eligibility import arm_config
        with open(a.list, newline="") as fh:
            keys = list(csv.DictReader(fh, delimiter="\t"))
        key = keys[a.task - 1]
        arm, trait, reg = key["arm"], key["trait"], key["region"]
        rid = G.region_ids(os.path.join(repo, paths.regions_csv()))[reg]
        od = Path(qc) / "capture" / arm
        argv_ = capture_argv(arm, trait, reg, arm_config(arm, repo), str(od), a.rj, region_id=rid, repo=repo)
        names = od / f"{trait}.{ANC}.{reg}.names.txt"
        recp = od / f"{trait}.{ANC}.{reg}.capture.json"
        try:
            rec = capture_run(argv_, qc=qc, repo=repo, rj=a.rj, profile=profile, names_out=names, cwd=repo)
        except CaptureStop as e:
            recp.write_text(json.dumps(e.record, indent=1) + "\n")
            sys.stderr.write(str(e) + "\n")
            return 2
        st = standin_path(qc, arm, trait, reg)
        if rec["outcome"] == "names":
            build_standin(names, st, rj=a.rj, repo=repo)
        else:
            Path(st).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(rec["rds"], st)
        rec["standin"] = st
        recp.write_text(json.dumps(rec, indent=1) + "\n")
        print(f"[measure_qtl_none_statuses] capture {arm} {trait} {reg}: {rec['outcome']} -> {st}")
        return 0
    if a.cmd == "canary":
        fx = Path(a.fixtures)
        qrows = manifest_rows(fx / "qtl" / MANIFEST)
        row = next(r for r in qrows if r["qtl_row_id"] == a.qtl_row_id)
        rows = canary(qc, repo=repo, rj=a.rj, profile=profile, fixtures=fx, trait=a.trait, region=a.region,
                      qtl_row=row, check_only=a.check_only)
        if a.check_only:
            print("[measure_qtl_none_statuses] canary argv checks passed (nothing run)")
            return 0
        for x in rows:
            print(f"{x['case']}\t{x['rc']}\t{x['result']}")
        return 0 if rows and all(x["result"] == "PASS" for x in rows) else 1
    if a.cmd == "plan":
        return _plan(qc, a.rj, a.py, repo, a.tasks, a.weights, a.manifest)
    if a.cmd == "run":
        groups = _task_line(a.list, a.task)[1].split(",")
        base = Path(qc) / "standin_F2" if a.gwas_fit_override else Path(qc)
        for g in groups:
            qa, reg, src, qtd = g.split("|")
            out = base / "rows" / qa / f"{reg}.{src}.{qtd}"
            try:
                rows = measure_group(qa, reg, src, qtd, out, qc=qc, rj=a.rj, profile=profile, repo=repo,
                                     gwas_fit_override=a.gwas_fit_override, manifest=a.manifest)
            except verify_inputs.InputIntegrityError as e:
                sys.stderr.write(f"[measure_qtl_none_statuses] InputIntegrityError: {e}\n")
                return 1
            print(f"[measure_qtl_none_statuses] {g}: {dict(Counter((r['outcome'], r['reason']) for r in rows))}")
        return 0
    if a.cmd == "static":
        return _static(qc, a.rs, repo, a.manifest)
    if a.cmd == "check-s":
        static = load_static(Path(qc) / "static_15_9c.tsv", os.path.join(repo, a.manifest))
        bad = check_S(_all_rows(qc), static)
        (Path(qc) / "check_S.txt").write_text("".join(f"{b}\n" for b in bad) + (f"S FAIL {len(bad)}\n" if bad else
                                                                                   "S PASS\n"))
        return 1 if bad else 0
    if a.cmd == "summarise":
        return _summarise(qc, a.out, a.fallback, repo, a.manifest)
    return 2


if __name__ == "__main__":
    sys.exit(main())
