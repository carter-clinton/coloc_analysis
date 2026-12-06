"""Measures, from saved fits and without fitting, which correlation matrix L saturation and the min_abs_corr sweep are
computed on (15.9d F1).

For every fit whose kept fit can come from the regularized matrix (convergence_status converged_regularized or
non_converged, with or without ;identity_fallback) the R side (src/snakemake/scripts/prelock_tools/
l_saturation_matrix.R, run under RJ) finds the kept matrix (`regularized` = creg(R_fit), `panel_fallback` = R_fit, or
`ambiguous`), recomputes the sweep and L_saturated on R_fit (OLD, the script's R_cs) and on the kept matrix (NEW), and
lists candidate-set member pairs inside a threshold window m <= |r| < m (1 + eps). susieR::susie, susie_rss,
susie_suff_stat and coloc::runsusie are stubbed there (sentinel + quit 97; unverified install quits 98); a sentinel or
rc 97 / 98 raises NoFitViolation. Nothing is written under data/r4/results or a LOCKED_PATHS entry.

CLI (cwd = repo root, PYTHONPATH=src/python; RJ, PY and the repo root by argument):
  plan      --fits F1_FITS_TSV --out-dir D --rj RJ --py PY [--argv-file F ...]   D/f1_runlist.tsv + D/f1_array.sh
  run       --list L --task N --out-dir D --rj RJ                                D/f1_out/task_<N>.json
  summarise --list L --out-dir D --manifest M --head SHA                         D/f1_rows.tsv.gz, M, D/f1_counts.txt
"""
from __future__ import annotations

import argparse
import csv
import fnmatch
import gzip
import hashlib
import io
import json
import os
import posixpath
import shlex
import subprocess
import sys
from collections import Counter
from pathlib import Path

from ta_r4 import arms, commands, r4_lock_gate
from ta_r4 import measure_fit_eligibility as mfe

MODULE_REPO = Path(__file__).resolve().parents[3]
R_FILE = MODULE_REPO / "src/snakemake/scripts/prelock_tools/l_saturation_matrix.R"
RESULTS = "data/r4/results"
IN_SCOPE = ("converged_regularized", "non_converged")
SCRIPT_CLASS = {arms.CURRENT_SCRIPT: "CURRENT_SCRIPT", arms.LEGACY_SCRIPT: "LEGACY_SCRIPT",
                arms.R2_SCRIPT: "R2_SCRIPT"}
POLICY_GLOBS = ("config/susie_policy*.yaml", "config/ta_r4/susie_policy*.yaml")
ARGV_FILES = ("data/r4/measure_asthma_fix/fit_cmds.txt", "data/r4/measure_asthma_fix/det_cmds.txt")
#: one recorded command for every fit under a directory (run.sh rewrites only --output): dir -> command file
ARGV_TEMPLATES = {"data/r4/measure_asthma_fix/bmi_determinism/fits": "data/r4/measure_asthma_fix/bmi_determinism/base_cmd.txt"}
PILOT_ROOT = "data/r4/measure_asthma_fix/fits"
MANIFEST_COLS = ["fit", "script", "arm", "convergence_status", "kept_matrix", "verdict", "old_L_saturated",
                 "new_L_saturated", "sweep_old", "sweep_new", "n_window_pairs", "fidelity", "fit_rds_sha256",
                 "json_sha256", "panel_sha256"]
RUNLIST_COLS = ["task", "fit", "rds", "panel", "source", "arm", "script", "convergence_status", "exact_purity",
                "fit_coverage", "allow_duplicate_rows"]
FIDELITY = ("PASS", "FAIL", "FAIL_INFO", "NOT_EXACT", "NOT_MEASURED")
TRIGGER_PREFIXES = ("affected", "possibly_affected", "not_measurable")


class NoFitViolation(RuntimeError):
    """The measurement R session entered (or could not verify the stub of) a fitting entry point."""


class FidelityStop(RuntimeError):
    """A CURRENT_SCRIPT fit with exact sweep sets does not reproduce its recorded sweep / L_saturated."""


# ---- scope and guards -----------------------------------------------------------------------------------------------

def base_status(status):
    return str(status or "").split(";identity_fallback")[0]


def in_scope(doc):
    return base_status((doc or {}).get("convergence_status")) in IN_SCOPE


def select_fits(docs):
    """[(path, doc)] -> the paths whose convergence_status is converged_regularized / non_converged (± identity)."""
    return [p for p, d in docs if in_scope(d)]


def fit_rds(json_path):
    return str(json_path)[: -len(".json")] + ".fit.rds"


def _rel_candidates(p, repo):
    a = os.path.abspath(os.path.join(str(repo), str(p)))
    out = {posixpath.normpath(os.path.relpath(a, os.path.abspath(str(repo))))}
    r = os.path.realpath(a)
    rr = os.path.realpath(str(repo))
    if os.path.commonpath([r, rr]) == rr:
        out.add(posixpath.normpath(os.path.relpath(r, rr)))
    return out, r


def guard_out(p, repo="."):
    """ValueError when p lies under data/r4/results or is / lies under a LOCKED_PATHS entry."""
    rels, real = _rel_candidates(p, repo)
    res_real = os.path.realpath(os.path.join(str(repo), RESULTS))
    if os.path.commonpath([real, res_real]) == res_real:
        raise ValueError(f"{p} lies under {RESULTS}")
    for rel in rels:
        if rel == RESULTS or rel.startswith(RESULTS + "/"):
            raise ValueError(f"{p} lies under {RESULTS}")
        for lp in r4_lock_gate.LOCKED_PATHS:
            if rel == lp or rel.startswith(lp + "/") or fnmatch.fnmatch(rel, lp):
                raise ValueError(f"{p} is a LOCKED_PATHS entry ({lp})")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


# ---- per-fit argv flags ---------------------------------------------------------------------------------------------

def argv_flags(argv):
    """(exact_purity, credible_set) from a run_susie_rss.R argv; None for an absent flag."""
    if argv is None:
        return None, None
    a = list(argv)
    exact = False
    if "--exact-purity" in a:
        exact = a[a.index("--exact-purity") + 1] == "true"
    cov = float(a[a.index("--credible-set") + 1]) if "--credible-set" in a else None
    return exact, cov


def argv_index(repo=".", files=ARGV_FILES):
    """{realpath of --output: argv} from recorded command files (one command per line)."""
    out = {}
    for f in files:
        p = Path(repo) / f
        if not p.is_file():
            continue
        for ln in p.read_text().splitlines():
            if "--output" not in ln:
                continue
            a = shlex.split(ln)
            o = a[a.index("--output") + 1]
            out[os.path.realpath(os.path.join(str(repo), o))] = a
    return out


def pilot_argv(fit, idx, repo="."):
    """A pilot fit's argv: its recorded command line, the directory template, or the 15.7h2 asthma pilot argv."""
    real = os.path.realpath(os.path.join(str(repo), fit))
    if real in idx:
        return idx[real]
    for d, f in ARGV_TEMPLATES.items():
        root = os.path.realpath(os.path.join(str(repo), d))
        if os.path.commonpath([real, root]) == root and (Path(repo) / f).is_file():
            return shlex.split((Path(repo) / f).read_text().strip())
    try:
        cmds = mfe.asthma_pilot_commands(mfe.region_ids(repo), PILOT_ROOT, repo)
    except Exception:  # noqa: BLE001 - unknown argv is recorded as unknown (treated as subsampled)
        return None
    for argv in cmds.values():
        if os.path.realpath(os.path.join(str(repo), argv[argv.index("--output") + 1])) == real:
            return argv
    return None


def results_argv(arm, fit, repo="."):
    """commands.fit_command for a data/r4/results fit (trait.ancestry.region_safe.json), or None."""
    try:
        trait, anc, region = Path(fit).name[: -len(".json")].split(".", 2)
        return commands.fit_command(arm, trait, anc, region, mfe.arm_config(arm, repo), region_id=region)
    except Exception:  # noqa: BLE001 - unknown argv is recorded as unknown (treated as subsampled)
        return None


# ---- plan -----------------------------------------------------------------------------------------------------------

def read_inventory(tsv):
    with open(tsv, newline="") as fh:
        return [r for r in csv.DictReader((ln for ln in fh if not ln.startswith("#")), delimiter="\t")]


def plan_rows(inventory, repo=".", argv_files=ARGV_FILES):
    """Run-list rows (one task per panel) for the inventory's in-scope fits; re-checks scope from each JSON."""
    idx = argv_index(repo, argv_files)
    seen, rows = set(), []
    for r in inventory:
        doc = json.loads((Path(repo) / r["fit"]).read_text())
        if in_scope(doc) != (r.get("in_scope", "yes") == "yes"):
            raise ValueError(f"{r['fit']}: inventory in_scope {r.get('in_scope')} != JSON status "
                             f"{doc.get('convergence_status')}")
        if not in_scope(doc):
            continue
        if r["fit"] in seen:
            raise ValueError(f"duplicated fit {r['fit']}")
        seen.add(r["fit"])
        results = r["source"] == "results"
        argv = results_argv(r["arm"], r["fit"], repo) if results else pilot_argv(r["fit"], idx, repo)
        exact, cov = argv_flags(argv)
        rows.append({"fit": r["fit"], "rds": fit_rds(r["fit"]), "panel": r.get("panel") or
                     doc.get("ld_file_declared") or doc.get("ld_matrix"), "source": r["source"], "arm": r["arm"],
                     "script": r["script"], "convergence_status": doc.get("convergence_status"),
                     "exact_purity": "" if exact is None else str(exact).lower(),
                     "fit_coverage": "" if cov is None else repr(cov), "allow_duplicate_rows": str(results).lower()})
    panels = sorted({x["panel"] for x in rows})
    for x in rows:
        x["task"] = str(panels.index(x["panel"]) + 1)
    return sorted(rows, key=lambda x: (int(x["task"]), x["fit"]))


def write_tsv(path, cols, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def plan(fits_tsv, out_dir, rj, py, repo=".", argv_files=ARGV_FILES):
    guard_out(out_dir, repo)
    rows = plan_rows(read_inventory(fits_tsv), repo, argv_files)
    lst = Path(out_dir) / "f1_runlist.tsv"
    write_tsv(lst, RUNLIST_COLS, rows)
    n = len({r["task"] for r in rows})
    q = lambda s: shlex.quote(os.path.abspath(str(s)))
    (Path(out_dir) / "f1_array.sh").write_text(
        "#!/bin/bash\n# measure_l_saturation_matrix plan; usage: sbatch -p .. -A .. -q .. --constraint=.. -t .. "
        "--mem=.. --array=1-K f1_array.sh\nset -uo pipefail\n"
        f"cd {q(repo)}\n"
        f"PYTHONPATH=src/python {q(py)} -B -m prelock_tools.measure_l_saturation_matrix run --list {q(lst)} "
        f"--task \"$SLURM_ARRAY_TASK_ID\" --out-dir {q(out_dir)} --rj {q(rj)} --repo {q(repo)}\n")
    print(f"[measure_l_saturation_matrix] plan: {len(rows)} fits in {n} tasks -> {lst}")
    return n


# ---- run ------------------------------------------------------------------------------------------------------------

def policy_files(repo="."):
    out = []
    for g in POLICY_GLOBS:
        out += sorted(str(p.relative_to(repo)) for p in Path(repo).glob(g))
    return out


def _spec_fit(r):
    f = {"label": r["fit"], "json": r["fit"], "rds": r.get("rds") or fit_rds(r["fit"]),
         "allow_duplicate_rows": str(r.get("allow_duplicate_rows", "")).lower() == "true"}
    ex = str(r.get("exact_purity", "")).lower()
    f["exact_purity"] = True if ex == "true" else False if ex == "false" else None
    if str(r.get("fit_coverage", "")):
        f["fit_coverage"] = float(r["fit_coverage"])
    if r.get("xcorr_rds"):
        f["xcorr_rds"] = r["xcorr_rds"]
    return f


def run_fits(fits, *, rscript, repo, work, policies=None, seed=1, env_extra=None):
    """Run the R measurement on run-list rows (fit, rds, exact_purity, fit_coverage, ...). Returns the raw rows."""
    guard_out(work, repo)
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    sentinel = work / "FIT_SENTINEL"
    if sentinel.exists():
        raise NoFitViolation(f"sentinel {sentinel} exists before the run")
    exact_r = work / "exact_r.R"
    exact_r.write_text(mfe._EXACT_R)
    spec = {"sentinel": str(sentinel.resolve()), "exact_r": str(exact_r.resolve()),
            "variant_match": str(mfe.REPO_VARIANT_MATCH), "tabix": str(Path(rscript).parent / "tabix"),
            "policies": list(policies if policies is not None else policy_files(repo)), "seed": int(seed),
            "ulp_rel": 1e-12, "fits": [_spec_fit(r) for r in fits]}
    sp, op = work / "spec.json", work / "out.json"
    sp.write_text(json.dumps(spec, indent=1))
    op.unlink(missing_ok=True)
    env = dict(os.environ, PATH=f"{Path(rscript).parent}:{os.environ.get('PATH', '')}")
    env = {k: v for k, v in env.items() if not k.startswith("R4_LSAT_TEST_")}
    env.update(env_extra or {})
    p = subprocess.run([str(rscript), str(R_FILE), str(sp.resolve()), str(op.resolve())], cwd=repo, env=env,
                       capture_output=True, text=True)
    (work / "stderr.txt").write_text(p.stderr)
    if sentinel.exists() or p.returncode in (97, 98):
        raise NoFitViolation(f"rc {p.returncode}; sentinel {sentinel.exists()}: {p.stderr[-2000:]}")
    if p.returncode != 0 or not op.is_file():
        raise RuntimeError(f"l_saturation_matrix.R rc {p.returncode}: {p.stderr[-4000:]}")
    return json.loads(op.read_text())


def run_task(list_path, task, out_dir, rj, repo="."):
    rows = [r for r in read_inventory(list_path) if r["task"] == str(task)]
    if not rows:
        raise ValueError(f"task {task}: no rows in {list_path}")
    out = Path(out_dir) / "f1_out"
    guard_out(out, repo)
    out.mkdir(parents=True, exist_ok=True)

    def shas(r):
        return {k: sha256_file(Path(repo) / r[k]) if (Path(repo) / r[k]).is_file() else ""
                for k in ("fit", "rds", "panel")}
    before = {r["fit"]: shas(r) for r in rows}
    raw = run_fits(rows, rscript=rj, repo=repo, work=out / f"work_{task}")
    after = {r["fit"]: shas(r) for r in rows}
    if before != after:
        raise RuntimeError(f"task {task}: an input changed during the measurement")
    by = {x["label"]: x for x in raw}
    recs = []
    for r in rows:
        x = by[r["fit"]]
        recs.append({**{k: r[k] for k in RUNLIST_COLS}, "raw": x, "json_sha256": before[r["fit"]]["fit"],
                     "fit_rds_sha256": before[r["fit"]]["rds"], "panel_sha256": before[r["fit"]]["panel"]})
    (out / f"task_{task}.json").write_text(json.dumps(recs, indent=1) + "\n")
    return recs


# ---- verdict, fidelity, summary -------------------------------------------------------------------------------------

def verdict(raw):
    """unaffected_proven / affected / possibly_affected_{ulp,rng,ambiguous} / not_measurable:<why>."""
    if raw.get("not_measurable"):
        return f"not_measurable:{raw['not_measurable']}"
    kept = raw["kept_matrix"]
    if kept in ("identity", "panel_fallback"):
        return "unaffected_proven"
    if int(raw.get("n_ulp_pairs", 0)) > 0:
        return "possibly_affected_ulp"
    diff = raw["old_full"] != raw["new_full"]
    hx, hs = int(raw.get("hits_exact", 0)), int(raw.get("hits_subsampled", 0))
    if diff and (hx > 0 or hs == 0):
        v = "affected"
    elif hs > 0:
        v = "possibly_affected_rng"
    else:
        v = "unaffected_proven"
    if kept == "ambiguous" and v == "affected":
        v = "possibly_affected_ambiguous"
    return v


def fidelity(raw, script, v=None):
    """PASS / FAIL (CURRENT_SCRIPT) / FAIL_INFO (other scripts) / NOT_EXACT (a sweep set subsampled) / NOT_MEASURED."""
    v = v or verdict(raw)
    if v.startswith("not_measurable"):
        return "NOT_MEASURED"
    if raw.get("subsampled"):
        return "NOT_EXACT"
    if raw["old_ser"] == raw["rec_ser"]:
        return "PASS"
    return "FAIL" if script == arms.CURRENT_SCRIPT else "FAIL_INFO"


def fidelity_diff(raw):
    """The fields where OLD (re-serialized) differs from the recorded JSON values."""
    a, b = json.loads(raw["old_ser"]), json.loads(raw["rec_ser"])
    out = []
    if a.get("L_saturated") != b.get("L_saturated"):
        out.append(f"L_saturated {b.get('L_saturated')} -> {a.get('L_saturated')}")
    for i, (x, y) in enumerate(zip(a.get("min_abs_corr_sweep", []), b.get("min_abs_corr_sweep", []))):
        for k in sorted(set(x) | set(y)):
            if x.get(k) != y.get(k):
                out.append(f"sweep[{i}].{k} recorded {y.get(k)} recomputed {x.get(k)}")
    return out


def manifest_row(rec):
    raw = rec["raw"]
    v = verdict(raw)
    nm = v.startswith("not_measurable")
    sweep = lambda s: "" if nm else json.dumps(json.loads(s)["min_abs_corr_sweep"], separators=(",", ":"))
    return {"fit": rec["fit"], "script": rec["script"], "arm": rec["arm"],
            "convergence_status": rec["convergence_status"], "kept_matrix": "" if nm else raw["kept_matrix"],
            "verdict": v, "old_L_saturated": "" if nm else str(raw["old_L_saturated"]).lower(),
            "new_L_saturated": "" if nm else str(raw["new_L_saturated"]).lower(),
            "sweep_old": sweep(raw.get("old_ser", "{}")), "sweep_new": sweep(raw.get("new_ser", "{}")),
            "n_window_pairs": "" if nm else str(raw["n_window_pairs"]), "fidelity": fidelity(raw, rec["script"], v),
            "fit_rds_sha256": rec["fit_rds_sha256"], "json_sha256": rec["json_sha256"],
            "panel_sha256": rec["panel_sha256"]}


def trigger(rows):
    cur = [r for r in rows if r["script"] == arms.CURRENT_SCRIPT]
    a = sum(r["verdict"] == "affected" for r in cur)
    p = sum(r["verdict"].startswith("possibly_affected") for r in cur)
    u = sum(r["verdict"].startswith("not_measurable") for r in cur)
    return (f"Q-159DF1 TRIGGER {'yes' if a + p + u > 0 else 'no'} current_affected={a} current_possibly={p} "
            f"current_not_measurable={u}")


def summarise(recs, *, manifest, rows_out, counts_out, head, repo="."):
    for p in (manifest, rows_out, counts_out):
        guard_out(p, repo)
    fits = [r["fit"] for r in recs]
    dup = sorted(f for f, n in Counter(fits).items() if n > 1)
    if dup:
        raise ValueError(f"duplicated fit(s): {dup}")
    rows = sorted((manifest_row(r) for r in recs), key=lambda x: (x["script"], x["fit"]))
    stops = [(r["fit"], fidelity_diff(x["raw"])) for r, x in zip(rows, sorted(recs, key=lambda x: (x["script"],
             x["fit"]))) if r["fidelity"] == "FAIL"]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=MANIFEST_COLS, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    body = buf.getvalue()
    with gzip.open(rows_out, "wt") as fh:
        for r in sorted(recs, key=lambda x: x["fit"]):
            fh.write(json.dumps(r, sort_keys=True) + "\n")
    counts = Counter((r["script"], r["verdict"]) for r in rows)
    fid = Counter((r["script"], r["fidelity"]) for r in rows)
    eps = sorted({repr(float(x["raw"]["eps"])) for x in recs if "eps" in x["raw"]})
    head_lines = [f"# eps {','.join(eps)}", f"# measured_at {head}",
                  f"# rows_tsv_sha256 {hashlib.sha256(body.encode()).hexdigest()}"]
    head_lines += [f"# count\t{s}\t{v}\t{n}" for (s, v), n in sorted(counts.items())]
    head_lines += [f"# fidelity\t{s}\t{f}\t{n}" for (s, f), n in sorted(fid.items())]
    Path(manifest).write_text("\n".join(head_lines) + "\n" + body)
    trig = trigger(rows)
    Path(counts_out).write_text("\n".join([f"{s}\t{v}\t{n}" for (s, v), n in sorted(counts.items())] +
                                          [f"fidelity\t{s}\t{f}\t{n}" for (s, f), n in sorted(fid.items())] +
                                          [trig]) + "\n")
    if stops:
        raise FidelityStop("; ".join(f"{f}: {', '.join(d)}" for f, d in stops))
    return rows, trig


# ---- CLI ------------------------------------------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(prog="measure_l_saturation_matrix")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--fits", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--rj", required=True)
    p.add_argument("--py", required=True)
    p.add_argument("--repo", default=".")
    p.add_argument("--argv-file", action="append")
    r = sub.add_parser("run")
    r.add_argument("--list", required=True)
    r.add_argument("--task", required=True, type=int)
    r.add_argument("--out-dir", required=True)
    r.add_argument("--rj", required=True)
    r.add_argument("--repo", default=".")
    s = sub.add_parser("summarise")
    s.add_argument("--list", required=True)
    s.add_argument("--out-dir", required=True)
    s.add_argument("--manifest", required=True)
    s.add_argument("--head", required=True)
    s.add_argument("--repo", default=".")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        plan(a.fits, a.out_dir, a.rj, a.py, a.repo, tuple(a.argv_file) if a.argv_file else ARGV_FILES)
        return 0
    if a.cmd == "run":
        recs = run_task(a.list, a.task, a.out_dir, a.rj, a.repo)
        print(f"[measure_l_saturation_matrix] task {a.task}: {len(recs)} fits")
        return 0
    lst = read_inventory(a.list)
    tasks = sorted({r["task"] for r in lst}, key=int)
    recs = []
    for t in tasks:
        f = Path(a.out_dir) / "f1_out" / f"task_{t}.json"
        if not f.is_file():
            raise FileNotFoundError(f"task {t} has no output {f}")
        recs += json.loads(f.read_text())
    if sorted(r["fit"] for r in recs) != sorted(r["fit"] for r in lst):
        raise ValueError("measured fits != run list")
    _, trig = summarise(recs, manifest=a.manifest, rows_out=Path(a.out_dir) / "f1_rows.tsv.gz",
                        counts_out=Path(a.out_dir) / "f1_counts.txt", head=a.head, repo=a.repo)
    print(trig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
