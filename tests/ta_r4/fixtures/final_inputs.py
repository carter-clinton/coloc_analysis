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
