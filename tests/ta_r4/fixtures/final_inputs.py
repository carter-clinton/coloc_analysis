"""FINAL fixture inputs (15.9b F2): every fit JSON of a fixture tree records the catalog and panel cross-purity
resolves it with; each fit panel, CROSS_PURITY comparison panel (the D-24 HLA comparator excepted), fit sumstats and
region catalog is written once with bytes derived from its path; the panel / sumstats / catalog checksum manifests
(one row per distinct path) and bin/r4_fire.sh are committed, so a later fixture lock covers them."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import shutil
from pathlib import Path

from .make_fixture_repo import REPO_ROOT, git

FIRE_SCRIPT = "bin/r4_fire.sh"


def path_bytes(rel) -> bytes:
    return f"r4 fixture input {rel}\n".encode()


def _fits(repo):
    """(arm, trait, ancestry, region_safe, json path) of every fit JSON under data/r4/results."""
    from ta_r4.arms import ARMS

    out = []
    for js in sorted(Path(repo).glob("data/r4/results/*/fine_mapping/susie/*.json")):
        parts = js.name[: -len(".json")].split(".")
        if js.parts[-4] in ARMS and len(parts) == 3:
            out.append((js.parts[-4], *parts, js))
    return out


def final_input_files(repo) -> dict:
    """{repo-relative path: checksum manifest} of every input write_final_inputs writes."""
    from ta_r4 import paths, verify_inputs
    from ta_r4.arms import ARMS
    from ta_r4.expected_fits import HLA
    from ta_r4.run_aggregation import CROSS_PURITY

    files = {}
    for arm, trait, anc, region, _ in _fits(repo):
        files[paths.panel_path(arm, region)] = paths.panel_manifest_path(arm, anc)
        files[paths.sumstats_path(trait, anc, arm)] = verify_inputs.SUMSTATS
        files[paths.catalog_path(ARMS[arm]["route"], region)] = verify_inputs.CATALOGS
        for fit_arm, panel_arm, _ in CROSS_PURITY:
            if fit_arm == arm and (arm, region) != HLA:
                files[paths.panel_path(panel_arm, region)] = paths.panel_manifest_path(panel_arm, anc)
    return files


def write_final_inputs(repo, *, omit=()) -> dict:
    """Write the inputs and manifests (a path in `omit` is written but left out of its manifest), copy
    bin/r4_fire.sh, git add + commit them. Returns final_input_files(repo)."""
    from ta_r4 import paths
    from ta_r4.arms import ARMS

    repo = Path(repo)
    for arm, _, _, region, js in _fits(repo):
        d = json.loads(js.read_text())
        d.update(variant_catalog_path=str(repo / paths.catalog_path(ARMS[arm]["route"], region)),
                 ld_file_declared=str(repo / paths.panel_path(arm, region)))
        js.write_text(json.dumps(d))
    files = final_input_files(repo)
    rows = {}
    for rel, man in files.items():
        p = repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(path_bytes(rel))
        if rel not in omit:
            rows.setdefault(man, []).append((rel, hashlib.sha256(path_bytes(rel)).hexdigest()))
    for man in sorted(set(files.values())):
        buf = io.StringIO()
        w = csv.writer(buf, delimiter="\t", lineterminator="\n")
        w.writerow(["rel_path" if man.endswith("catalogs_sha256.tsv") else "path", "sha256"])
        w.writerows(sorted(rows.get(man, [])))
        (repo / man).parent.mkdir(parents=True, exist_ok=True)
        (repo / man).write_text(buf.getvalue())
    (repo / FIRE_SCRIPT).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO_ROOT / FIRE_SCRIPT, repo / FIRE_SCRIPT)
    git(repo, "add", FIRE_SCRIPT, *sorted(set(files.values())))
    git(repo, "commit", "-q", "-m", "fixture final inputs: checksum manifests + bin/r4_fire.sh")
    return files


PROVENANCE_JOB = "fixture"


def _result_stage(rel):
    """The stage of the job that writes a result: QTL arms on their fit arm's stage (QTL_legacy: repro), fit arms on
    their own, anything else (sim, A1_*) production."""
    from ta_r4 import arms, run_qtl_group_r4

    top = Path(rel).parts[3]
    if top in run_qtl_group_r4.QTL_ARMS:
        return arms.arm_stage(run_qtl_group_r4.fit_arm(top))
    return arms.ARMS[top]["stage"] if top in arms.ARMS else "production"


def write_provenance_records(repo, *, skip_arms=()) -> dict:
    """15.9d F3: the job guard's done records for every file under data/r4/results present now (QTL_legacy's as
    repro-stage records), one job per (stage, results sub-directory), through ta_r4.job_guard.done itself; production
    jobs first get a guard record of the fixture lock and HEAD. Files under a sub-directory in `skip_arms` get no
    record. Returns {label: done record}."""
    from ta_r4 import commands, job_guard

    repo = Path(repo)
    res = repo / "data/r4/results"
    groups = {}
    for f in sorted(res.rglob("*")) if res.is_dir() else []:
        if not f.is_file():
            continue
        rel = str(f.relative_to(repo))
        top = Path(rel).parts[3]
        if top in skip_arms:
            continue
        stage = _result_stage(rel)
        groups.setdefault((stage, top), []).append(rel)
    rd = repo / commands.GUARD_RECORD_DIR
    environ = {"SLURM_JOB_ID": PROVENANCE_JOB}
    lock, head = job_guard._lock_sha_or_none(repo), job_guard._head_or_none(repo)
    out = {}
    for (stage, top), files in sorted(groups.items()):
        label = f"fixture_results.{top}"
        if stage == "production":
            rd.mkdir(parents=True, exist_ok=True)
            (rd / f"{PROVENANCE_JOB}.{label}.json").write_text(json.dumps(
                {"label": label, "slurm_job_id": PROVENANCE_JOB, "lock_sha": lock, "exec_sha": head,
                 "fixture": "tests/ta_r4/fixtures/final_inputs.write_provenance_records"}, indent=2, sort_keys=True)
                + "\n")
        out[label] = job_guard.done(repo, environ=environ, record_dir=rd, label=label, outputs=files, stage=stage)
    return out
