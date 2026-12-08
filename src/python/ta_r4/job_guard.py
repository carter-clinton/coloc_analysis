"""First command of every production job (W3f 15.7a, review F1). Runs the lock gate, then refuses to run unless the
job's run configuration, CPU type and OpenBLAS env are the committed ones, and writes a JSON record of what it checked.

  python -m ta_r4.job_guard check --stage production --arm ARM --config-sha256 HEX --record-dir DIR --label LABEL [--blas-pinned]

With --blas-pinned (gated rules whose conda env is envs/r_coloc.yml; 15.8b, Carter Q-158R6G A) it also refuses a job
whose CONDA_PREFIX does not load the libopenblas version pinned in envs/r_coloc.yml, or whose OpenBLAS corename is not
the `corename` row of the env lock manifest (15.9 R5); without it the BLAS is not read and the record says so.
--blas-pinned also enforces the env lock manifest itself (15.9b F3): the pinned library's sha256 must equal its
`libopenblas_sha256` row and the env's conda-meta (name, version, build, md5) set must equal its `package` rows.

The digest is the one commands.gate_command rendered from the job's merged Snakemake config; the guard recomputes it
from the three committed configuration files, so a --config / --configfile / profile override fails here.

  python -m ta_r4.job_guard done --stage production|repro --record-dir DIR --label LABEL --output F ... [--outputs-from FILE]
      [--qtl-group QTL_ARM REGION SOURCE QTD --manifest M [--out-dir D]]

`done`, the last command of every result-writing job (15.9d F3), writes <job>.<label>.done.json listing each output
under data/r4/results with its sha256 and size; for production it first requires this job's guard record, the same
lock and HEAD as that record and a passing lock gate.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
from pathlib import Path

from ta_r4 import r4_lock_gate
from ta_r4.r4_lock_gate import LockGateError

ALLOWED_OPENBLAS_ENV = ("OPENBLAS_VERBOSE", "OPENBLAS_NUM_THREADS")
CASCADELAKE = {"family": 6, "model": 85, "required": ("avx512_vnni",), "absent": ("avx512_bf16",)}
R_COLOC_YML = "envs/r_coloc.yml"
ENV_LOCK_TSV = ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission/manifests/env_lock_r_coloc_job.tsv"
BLAS_NOT_CHECKED_REASON = ("no --blas-pinned: the rule's conda env is not envs/r_coloc.yml, so the job runs no R and "
                           "its BLAS is not pinned (Q-158R6G A)")
PACKAGE_FIELDS = ("name", "version", "build", "md5")
_PIN_LINE = re.compile(r"^\s*-\s*libopenblas\b(.*)$")
_PIN_EXACT = re.compile(r"^=([0-9][0-9A-Za-z.]*)\s*(#.*)?$")
_PROBE = ("import ctypes,sys\n"
          "l=ctypes.CDLL(sys.argv[1]); l.openblas_get_config.restype=ctypes.c_char_p; "
          "l.openblas_get_corename.restype=ctypes.c_char_p\n"
          "print(l.openblas_get_config().decode()); print(l.openblas_get_corename().decode())\n")


class JobGuardError(Exception):
    pass


def CONFIG_FILES(arm):
    """The committed configuration files of an arm, in Snakemake merge order (bin/r4_fire.sh --configfile)."""
    return ["config/pipeline.yaml", "config/ta_r4/overlay_base.yaml", f"config/ta_r4/overlay_{arm}.yaml"]


def merged_config_from_files(repo, arm):
    """The merged config Snakemake builds from CONFIG_FILES(arm) (snakemake.utils.update_config, in order)."""
    from snakemake.io import load_configfile
    from snakemake.utils import update_config

    cfg = {}
    for rel in CONFIG_FILES(arm):
        update_config(cfg, load_configfile(str(Path(repo) / rel)) or {})
    return cfg


def config_digest(cfg):
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, separators=(",", ":"), default=str).encode()).hexdigest()


def _cpus(cpuinfo):
    out = []
    for blk in cpuinfo.strip().split("\n\n"):
        kv = {}
        for line in blk.splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                kv[k.strip()] = v.strip()
        if "processor" in kv:
            out.append(kv)
    return out


def _cpu_summary(cpu):
    return {"family": int(cpu.get("cpu family", -1)), "model": int(cpu.get("model", -1)),
            "model_name": cpu.get("model name", ""), "flags": sorted(set(cpu.get("flags", "").split()))}


def cpu_is_cascadelake(cpuinfo):
    """Every processor is Cascade Lake: family 6, model 85, avx512_vnni present, avx512_bf16 absent (Skylake-SP is
    model 85 without avx512_vnni; Cooper Lake is model 85 with avx512_bf16)."""
    cpus = _cpus(cpuinfo)
    if not cpus:
        return False
    for c in map(_cpu_summary, cpus):
        if (c["family"], c["model"]) != (CASCADELAKE["family"], CASCADELAKE["model"]):
            return False
        if not all(f in c["flags"] for f in CASCADELAKE["required"]) or any(f in c["flags"] for f in CASCADELAKE["absent"]):
            return False
    return True


def kernel_env_violations(environ):
    """OPENBLAS_* variables other than OPENBLAS_VERBOSE / OPENBLAS_NUM_THREADS (e.g. OPENBLAS_CORETYPE), sorted."""
    return sorted(k for k in environ if k.startswith("OPENBLAS_") and k not in ALLOWED_OPENBLAS_ENV)


def libopenblas_pin(repo):
    """The version of the single `- libopenblas=<version>` dependency line of envs/r_coloc.yml."""
    lines = [m.group(1) for ln in (Path(repo) / R_COLOC_YML).read_text().splitlines() if (m := _PIN_LINE.match(ln))]
    exact = [m.group(1) for rest in lines if (m := _PIN_EXACT.match(rest.rstrip()))]
    if len(lines) != 1 or len(exact) != 1:
        raise JobGuardError(f"{R_COLOC_YML} must have exactly one `- libopenblas=<version>` line, found {len(lines)} "
                            f"libopenblas line(s)")
    return exact[0]


def env_lock(repo):
    """The env lock manifest ENV_LOCK_TSV: {"corename", "libopenblas": {name, version, sha256}, "packages":
    {name: (name, version, build, md5)}}. Missing, unreadable or malformed -> JobGuardError ENV_LOCK_UNREADABLE."""
    path = Path(repo) / ENV_LOCK_TSV
    try:
        with open(path) as fh:
            rows = list(csv.DictReader((ln for ln in fh if not ln.startswith("#")), delimiter="\t"))
        lib = [r for r in rows if r["kind"] == "libopenblas_sha256"]
        pkgs = [tuple(r["value" if f == "md5" else f] for f in PACKAGE_FIELDS) for r in rows if r["kind"] == "package"]
    except (OSError, UnicodeDecodeError, csv.Error, KeyError, TypeError) as e:
        raise JobGuardError(f"ENV_LOCK_UNREADABLE: {ENV_LOCK_TSV}: {e!r}") from None
    names = [p[0] for p in pkgs]
    dup = sorted({n for n in names if names.count(n) > 1})
    if len(lib) != 1 or not pkgs or dup:
        raise JobGuardError(f"ENV_LOCK_UNREADABLE: {ENV_LOCK_TSV} must have one libopenblas_sha256 row (found "
                            f"{len(lib)}) and package rows with distinct names (found {len(pkgs)}, duplicated {dup})")
    values = [r["value"] for r in rows if r["kind"] == "corename"]
    if len(values) != 1 or not values[0]:
        raise JobGuardError(f"{ENV_LOCK_TSV} must have exactly one non-empty corename row, found {len(values)} "
                            f"corename rows")
    return {"corename": values[0],
            "libopenblas": {"name": lib[0]["name"], "version": lib[0]["version"], "sha256": lib[0]["value"]},
            "packages": {p[0]: p for p in pkgs}}


def expected_corename(repo):
    """The value of the single `corename` row of the env lock manifest ENV_LOCK_TSV."""
    return env_lock(repo)["corename"]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def default_blas_probe(library):
    """(openblas_get_config, openblas_get_corename) of `library`, called in a fresh `sys.executable -I` process (the
    guard's own interpreter; the r_coloc env has no python3), so the guard never loads that OpenBLAS itself."""
    out = subprocess.run([sys.executable, "-I", "-c", _PROBE, library], capture_output=True, text=True, check=True)
    config, corename = out.stdout.splitlines()[:2]
    return config, corename


def default_r_blas_probe(rscript):
    """The BLAS library R reports, in its own process (extSoftVersion()[["BLAS"]])."""
    return subprocess.run([rscript, "-e", 'cat(extSoftVersion()[["BLAS"]])'], capture_output=True,
                          text=True, check=True).stdout.strip()


def blas_facts(prefix, probe=None, r_probe=None):
    """What the conda env at `prefix` loads: conda-meta libopenblas versions, the realpaths of lib/libblas.so.3 and
    lib/liblapack.so.3, the runtime config and corename of the libblas library and the BLAS R reports."""
    facts = {"prefix": prefix}
    if not prefix:
        return facts
    root = Path(prefix)
    versions = []
    for f in sorted((root / "conda-meta").glob("libopenblas-*.json")):
        try:
            m = json.loads(f.read_text())
        except (OSError, ValueError) as e:
            versions.append(f"unreadable {f.name}: {e}")
            continue
        if m.get("name") == "libopenblas":
            versions.append(str(m.get("version")))
    facts["conda_meta_versions"] = versions
    packages, errors = [], []
    for f in sorted((root / "conda-meta").glob("*.json")):
        try:
            m = json.loads(f.read_text())
            packages.append(tuple(str(m[k]) if m.get(k) is not None else None for k in PACKAGE_FIELDS))
        except (OSError, ValueError, AttributeError) as e:
            errors.append(f"unreadable {f.name}: {e}")
    facts["packages"], facts["package_errors"] = packages, errors
    for so in ("libblas.so.3", "liblapack.so.3"):
        p = root / "lib" / so
        facts[so] = os.path.realpath(p) if p.exists() else None
    facts["config"] = facts["corename"] = facts["probe_error"] = None
    if facts["libblas.so.3"]:
        try:
            facts["config"], facts["corename"] = (probe or default_blas_probe)(facts["libblas.so.3"])
        except (OSError, ValueError, subprocess.CalledProcessError) as e:
            facts["probe_error"] = repr(e)
    rscript = root / "bin" / "Rscript"
    facts["rscript"] = str(rscript) if rscript.is_file() else None
    facts["r_blas"] = facts["r_blas_error"] = None
    if facts["rscript"]:
        try:
            facts["r_blas"] = (r_probe or default_r_blas_probe)(facts["rscript"])
        except (OSError, subprocess.CalledProcessError) as e:
            facts["r_blas_error"] = repr(e)
    return facts


def package_violations(facts, lock):
    """How the env's conda-meta (PACKAGE_FIELDS) set differs from the lock's package rows (channel not compared): names
    missing, extra or changed, first 10 each."""
    env = {}
    for p in facts.get("packages", []):
        env.setdefault(p[0], []).append(p)
    want = lock["packages"]
    missing = sorted(n for n in want if n not in env)
    extra = sorted(n for n in env if n not in want)
    changed = sorted(f"{n} {env[n] if len(env[n]) > 1 else env[n][0]} != {want[n]}" for n in env
                     if n in want and env[n] != [want[n]])
    errors = facts.get("package_errors", [])
    if not (missing or extra or changed or errors):
        return []
    return [f"conda-meta packages differ from the env lock {ENV_LOCK_TSV} ({', '.join(PACKAGE_FIELDS)}): missing "
            f"{missing[:10]} ({len(missing)}), extra {extra[:10]} ({len(extra)}), changed {changed[:10]} "
            f"({len(changed)})" + (f", unreadable {errors[:10]}" if errors else "")]


def blas_violations(facts, pin, lock):
    """Every way `facts` differs from the pinned OpenBLAS and its env lock `lock` (env_lock: corename, libopenblas
    sha256, package set; one distinct message per check); [] = pinned."""
    corename = lock["corename"]
    prefix = facts.get("prefix")
    if not prefix:
        return ["CONDA_PREFIX is unset: the job's conda env, and so its BLAS, is unknown"]
    out = []
    want = os.path.realpath(Path(prefix) / "lib" / f"libopenblasp-r{pin}.so")
    versions = facts["conda_meta_versions"]
    if len(versions) != 1:
        out.append(f"conda-meta has {len(versions)} libopenblas records {versions}, not one at pin {pin}")
    elif versions[0] != pin:
        out.append(f"conda-meta libopenblas version {versions[0]} != pin {pin}")
    lib = lock["libopenblas"]
    if (lib["name"], lib["version"]) != (f"libopenblasp-r{pin}.so", pin):
        out.append(f"the libopenblas_sha256 row of {ENV_LOCK_TSV} is for {lib['name']} {lib['version']}, not "
                   f"libopenblasp-r{pin}.so {pin}")
    if not os.path.isfile(want):
        out.append(f"the pinned library {want} does not exist")
    else:
        seen = sha256_file(want)
        if seen != lib["sha256"]:
            out.append(f"the pinned library {want} has sha256 {seen}, not {lib['sha256']}, the libopenblas_sha256 "
                       f"row of {ENV_LOCK_TSV}")
    out.extend(package_violations(facts, lock))
    for so in ("libblas.so.3", "liblapack.so.3"):
        if facts[so] != want:
            out.append(f"lib/{so} resolves to {facts[so]}, not the pinned {want}")
    config = facts["config"]
    tokens = config.split() if config else []
    if len(tokens) < 2 or tokens[0] != "OpenBLAS" or tokens[1] != pin:
        out.append(f"OpenBLAS runtime version of {facts['libblas.so.3']}: config {config!r} is not version {pin}"
                   + (f" ({facts['probe_error']})" if facts["probe_error"] else ""))
    if facts["corename"] != corename:
        out.append(f"OpenBLAS corename {facts['corename']!r} of {facts['libblas.so.3']} != {corename!r}, the corename "
                   f"row of {ENV_LOCK_TSV}")
    if not facts["rscript"]:
        out.append(f"{prefix}/bin/Rscript is missing: the BLAS R loads cannot be checked")
    elif not facts["r_blas"] or os.path.realpath(facts["r_blas"]) != want:
        out.append(f"R reports BLAS {facts['r_blas']!r}, not the pinned {want}"
                   + (f" ({facts['r_blas_error']})" if facts["r_blas_error"] else ""))
    return out


def _ld_flags(arm, cfg):
    from ld_read_path import ld_allele_aware, ld_file_authoritative
    from ta_r4.arms import arm_ancestries

    return {a: {"ld_authoritative": ld_file_authoritative(a, cfg), "ld_allele_aware": ld_allele_aware(a, cfg)}
            for a in arm_ancestries(arm)}


def check(repo, arm, digest, *, environ, cpuinfo, record_dir, label, blas_pinned, blas_probe=None, r_blas_probe=None):
    """Lock gate first (raises LockGateError), then digest, CPU, kernel env and, if blas_pinned, the OpenBLAS of
    $CONDA_PREFIX against the envs/r_coloc.yml pin (raise JobGuardError); on success writes
    <record_dir>/<SLURM_JOB_ID or local>.<label>.json and returns the record. blas_pinned=False reads no BLAS."""
    r4_lock_gate.check_lock_gate(Path(repo), "production")
    if not label or "/" in label or label.startswith("."):
        raise JobGuardError(f"label {label!r}: must be a non-empty file-name component")
    if blas_pinned is not True and blas_pinned is not False:
        raise JobGuardError(f"blas_pinned {blas_pinned!r}: must be True or False")
    cfg = merged_config_from_files(repo, arm)
    want = config_digest(cfg)
    if digest != want:
        raise JobGuardError(f"run configuration digest {digest} != {want}, the digest of the committed files "
                            f"{CONFIG_FILES(arm)}: the job was built under an overridden configuration")
    cpus = _cpus(cpuinfo)
    if not cpu_is_cascadelake(cpuinfo):
        seen = sorted({(c["family"], c["model"], c["model_name"]) for c in map(_cpu_summary, cpus)})
        raise JobGuardError(f"CPU is not Cascade Lake (family 6, model 85, avx512_vnni, no avx512_bf16): {seen}")
    bad = kernel_env_violations(environ)
    if bad:
        raise JobGuardError(f"OpenBLAS variables other than {list(ALLOWED_OPENBLAS_ENV)} are set: {bad}")
    if blas_pinned:
        pin = libopenblas_pin(repo)
        lock = env_lock(repo)
        facts = blas_facts(environ.get("CONDA_PREFIX"), blas_probe, r_blas_probe)
        bad = blas_violations(facts, pin, lock)
        if bad:
            raise JobGuardError(f"BLAS is not the libopenblas {pin} pinned in {R_COLOC_YML}: " + "; ".join(bad))
        blas = {"status": "pinned", "version": pin, "library": facts["libblas.so.3"], "config": facts["config"],
                "corename": facts["corename"], "r_blas": facts["r_blas"], "sha256": sha256_file(facts["libblas.so.3"]),
                "n_packages": len(facts["packages"])}
    else:
        blas = {"status": "not_checked", "reason": BLAS_NOT_CHECKED_REASON}
    cpu = _cpu_summary(cpus[0])
    job = environ.get("SLURM_JOB_ID") or "local"
    rec = {
        "label": label, "arm": arm, "host": socket.gethostname(), "slurm_job_id": environ.get("SLURM_JOB_ID"),
        "lock_sha": _lock_sha_or_none(repo), "exec_sha": _head_or_none(repo),
        "cpu": {"family": cpu["family"], "model": cpu["model"], "model_name": cpu["model_name"], "n_processors": len(cpus),
                "avx512_vnni": "avx512_vnni" in cpu["flags"], "avx512_bf16": "avx512_bf16" in cpu["flags"]},
        "checked": {"lock_gate": True, "config_digest": True, "cpu_cascadelake": True, "kernel_env": True,
                    "blas_pinned": True if blas_pinned else "not_checked"},
        "blas": blas,
        "openblas_env": {k: environ[k] for k in sorted(environ) if k.startswith("OPENBLAS_")},
        "config_files": CONFIG_FILES(arm), "config_sha256": want,
        "credible_set": cfg.get("finemap", {}).get("credible_set"),
        "ld_flags": _ld_flags(arm, cfg),
    }
    out = Path(record_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{job}.{label}.json").write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
    return rec


RESULTS_REL = "data/r4/results"
DONE_SUFFIX = ".done.json"
DONE_STAGES = ("production", "repro")


def _lock_sha_or_none(repo):
    """The lock record's lock_sha, or None when there is no readable, committed lock record."""
    try:
        return r4_lock_gate.read_lock_sha(Path(repo))
    except LockGateError:
        return None


def _head_or_none(repo):
    rc, out, _ = r4_lock_gate._git(Path(repo), "rev-parse", "HEAD")
    return out.strip() if rc == 0 and out.strip() else None


def _output_rows(repo, outputs):
    """[{path, sha256, size}] sorted by path; each output must be a regular file whose resolved path lies under the
    resolved data/r4/results (data/r4 may be a symlink)."""
    repo = Path(repo)
    root = (repo / RESULTS_REL).resolve()
    rows = {}
    for out in outputs:
        full = Path(out) if Path(out).is_absolute() else repo / out
        if not full.resolve().is_relative_to(root):
            raise JobGuardError(f"output {out} resolves outside {RESULTS_REL} ({root})")
        if not full.is_file():
            raise JobGuardError(f"output {out} is not a regular file")
        rel = os.path.relpath(os.path.normpath(full), repo)
        rows[rel] = {"path": rel, "sha256": sha256_file(full), "size": full.stat().st_size}
    if not rows:
        raise JobGuardError("done: no outputs")
    return [rows[k] for k in sorted(rows)]


def done(repo, *, environ, record_dir, label, outputs, stage):
    """After the job's command succeeded: writes <record_dir>/<SLURM_JOB_ID or local>.<label>.done.json = {stage,
    label, slurm_job_id, lock_sha, exec_sha, guard_record_sha256 (production), status "success", outputs [{path,
    sha256, size}]} and returns it. Production: the lock gate passes now, and this job's guard record
    <job>.<label>.json exists, names this SLURM_JOB_ID and holds the lock_sha and HEAD of now (JobGuardError /
    LockGateError otherwise). Repro: no guard record; lock_sha / exec_sha as found (None without a lock record)."""
    repo = Path(repo)
    if stage not in DONE_STAGES:
        raise JobGuardError(f"stage {stage!r}: must be one of {DONE_STAGES}")
    if not label or "/" in label or label.startswith("."):
        raise JobGuardError(f"label {label!r}: must be a non-empty file-name component")
    job = environ.get("SLURM_JOB_ID") or "local"
    out = Path(record_dir)
    rec = {"stage": stage, "label": label, "slurm_job_id": environ.get("SLURM_JOB_ID")}
    if stage == "production":
        r4_lock_gate._clear_cache()  # re-run the gate on the tree as it is now
        r4_lock_gate.check_lock_gate(repo, "production")
        guard = out / f"{job}.{label}.json"
        if not guard.is_file():
            raise JobGuardError(f"no guard record {guard} for job {job}: the job's check did not run or ran in "
                                f"another job")
        try:
            g = json.loads(guard.read_text())
        except ValueError as e:
            raise JobGuardError(f"guard record {guard} is not JSON: {e}") from None
        lock, head = r4_lock_gate.read_lock_sha(repo), _head_or_none(repo)
        if g.get("slurm_job_id") != environ.get("SLURM_JOB_ID") or g.get("label") != label:
            raise JobGuardError(f"guard record {guard} has slurm_job_id {g.get('slurm_job_id')!r} / label "
                                f"{g.get('label')!r}, not this job's {environ.get('SLURM_JOB_ID')!r} / {label!r}")
        if g.get("lock_sha") != lock:
            raise JobGuardError(f"guard record lock_sha {g.get('lock_sha')!r} != the lock record's {lock}")
        if g.get("exec_sha") != head:
            raise JobGuardError(f"guard record exec_sha {g.get('exec_sha')!r} != HEAD {head}: HEAD moved during "
                                f"the job")
        rec.update(lock_sha=lock, exec_sha=head, guard_record_sha256=sha256_file(guard))
    else:
        rec.update(lock_sha=_lock_sha_or_none(repo), exec_sha=_head_or_none(repo))
    rec.update(status="success", outputs=_output_rows(repo, outputs))
    out.mkdir(parents=True, exist_ok=True)
    dst = out / f"{job}.{label}{DONE_SUFFIX}"
    tmp = dst.with_name(dst.name + ".tmp")
    tmp.write_text(json.dumps(rec, indent=2, sort_keys=True) + "\n")
    os.replace(tmp, dst)
    return rec


def _done_outputs(a, ap):
    outs = list(a.output)
    if a.outputs_from:
        outs += [ln.strip() for ln in Path(a.outputs_from).read_text().splitlines() if ln.strip()]
    if a.qtl_group:
        if not a.manifest:
            ap.error("--qtl-group requires --manifest")
        from ta_r4.run_qtl_group_r4 import group_outputs

        try:
            outs += group_outputs(*a.qtl_group, manifest=a.manifest, odir=a.out_dir)
        except ValueError as e:
            raise JobGuardError(f"--qtl-group {' '.join(a.qtl_group)}: {e}") from None
    return outs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m ta_r4.job_guard", description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check")
    c.add_argument("--stage", required=True, choices=["production"])
    c.add_argument("--arm", required=True)
    c.add_argument("--config-sha256", required=True)
    c.add_argument("--record-dir", required=True)
    c.add_argument("--label", required=True)
    c.add_argument("--blas-pinned", action="store_true")
    d = sub.add_parser("done")
    d.add_argument("--stage", required=True, choices=list(DONE_STAGES))
    d.add_argument("--record-dir", required=True)
    d.add_argument("--label", required=True)
    d.add_argument("--output", action="append", default=[])
    d.add_argument("--outputs-from")
    d.add_argument("--qtl-group", nargs=4, metavar=("QTL_ARM", "REGION", "SOURCE", "QTD"))
    d.add_argument("--manifest")
    d.add_argument("--out-dir")
    args = ap.parse_args(argv)
    repo = Path(__file__).resolve().parents[3]  # as r4_lock_gate.main
    rd = Path(args.record_dir)
    if args.command == "done":
        try:
            rec = done(repo, environ=dict(os.environ), record_dir=rd if rd.is_absolute() else repo / rd,
                       label=args.label, outputs=_done_outputs(args, ap), stage=args.stage)
        except (LockGateError, JobGuardError) as e:
            print(f"{type(e).__name__}: {e}", file=sys.stderr)
            return 1
        print(f"job guard done ({args.stage}, {len(rec['outputs'])} output(s), label {args.label})")
        return 0
    try:
        with open("/proc/cpuinfo") as fh:
            cpuinfo = fh.read()
        rec = check(repo, args.arm, args.config_sha256, environ=dict(os.environ), cpuinfo=cpuinfo,
                    record_dir=rd if rd.is_absolute() else repo / rd, label=args.label, blas_pinned=args.blas_pinned)
    except LockGateError as e:
        print(f"LockGateError: {e}", file=sys.stderr)
        return 1
    except JobGuardError as e:
        print(f"JobGuardError: {e}", file=sys.stderr)
        return 1
    print(f"job guard OK (lock gate, config {rec['config_sha256'][:12]}, {rec['cpu']['model_name']}, "
          f"blas {rec['blas']['status']}, label {args.label})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
