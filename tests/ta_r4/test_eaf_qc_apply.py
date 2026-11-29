"""15.8f4: the allele-frequency QC rule applied to the 8 r4 sumstats inputs (filtered copies)."""
from __future__ import annotations

import csv
import gzip
import hashlib
import importlib
import os
import re
import subprocess
import sys

import pytest
import yaml

from .conftest import MAN_DIR, REPO_ROOT

PHASE = ".planning/phases/ta-r4-head-to-head-reanalysis-and-submission"
RULE = REPO_ROOT / "config/ta_r4/eaf_qc_rule.yaml"
REMOVED = MAN_DIR / "eaf_qc_candidates_removed.tsv"
FIT_KEYS = MAN_DIR / "eaf_qc_candidates_fit_keys.tsv"
APPLIED = MAN_DIR / "eaf_qc_applied.tsv"
PINS = MAN_DIR / "sumstats_r4_sha256.tsv"


def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _rule():
    return yaml.safe_load(RULE.read_text())


def _mod():
    return importlib.import_module("ta_r4.eaf_qc_apply")


def _pins():
    with open(PINS) as f:
        return {r[0]: r[1] for r in csv.reader(f, delimiter="\t") if r and not r[0].startswith("#")}


def test_rule_parameter_equals_the_gated_replies():
    m = _mod()
    from ta_r4 import orientation_eaf
    r = _rule()
    for k in ("reply", "batch2_reply", "batch3_reply"):
        assert r[f"{k}_sha256"] == _sha(REPO_ROOT / r[f"{k}_file"]), k
    qc = (REPO_ROOT / r["reply_file"]).read_text().splitlines()
    assert r["label"] == qc[1].split("selected option):", 1)[1].strip()
    spec = m.RULE_LABELS[r["label"]]
    assert {k: r[k] for k in ("candidate", "scope", "tol_name", "palindromes")} == spec
    mod, name = r["tol_name"].split(".")
    const = getattr(importlib.import_module(f"ta_r4.{mod}"), name)
    assert float(r["tol_value"]) == const
    assert float(r["tol_value"]) == (0.2 if r["candidate"] == "C2" else 0.1)
    assert orientation_eaf.COMPLEMENT_TOL == 0.1
    b3 = (REPO_ROOT / r["batch3_reply_file"]).read_text()
    for key in ("catalog_absent_rows", "a1_qtl_input", "min_ld_crossing_answer"):
        assert key in r
    assert "Q2" in b3 and "Q3" in b3 and "Q4" in b3
    labels = []
    for x in re.findall(r"\. (C[1-5](?: (?:ancestry|arm) scope)?)", qc[0]):
        if x not in labels:
            labels.append(x)
    assert set(m.RULE_LABELS) == set(labels), (sorted(m.RULE_LABELS), labels)
    assert m.load_rule(str(REPO_ROOT))["label"] == r["label"]


HDR = "CHR\tPOS\tSNP_ID\tREF\tALT\tEAF\tBETA\tSE\tP\tN\n"


def _synthetic(tmp_path):
    lines = [HDR]
    for i in range(60):
        pos = 1000 + i * 10
        ref, alt = (("A", "T") if i % 7 == 0 else ("A", "G")) if i % 11 else ("AC", "A")
        lines.append(f"1\t{pos}\t1:{pos}\t{ref}\t{alt}\t0.{10 + i}\t0.01\t0.02\t0.5\t1000\n")
    src = tmp_path / "in.tsv.gz"
    with gzip.open(src, "wt") as f:
        f.writelines(lines)
    # 3 windows: lines 2-21, 22-41, 42-51; lines 52-61 are outside every window
    flags = {}
    for ln in range(2, 52):
        reg = "r1" if ln < 22 else ("r2" if ln < 42 else "r3")
        cls = "exact_SNV" if ln % 2 else "absent_indel"
        flags[(reg, ln)] = (ln % 5 == 0, cls, ln % 3 != 0)
    return src, lines, flags


def test_apply_deletes_exactly_the_flagged_lines(tmp_path):
    m = _mod()
    from ta_r4 import eaf_qc_candidates as c
    src, lines, flags = _synthetic(tmp_path)
    out = tmp_path / "out.tsv"
    rep = m.apply(str(src), str(out), flags)
    drop = {ln for (_, ln), v in flags.items() if v[0]}
    want = [x for i, x in enumerate(lines, 1) if i not in drop]
    assert out.read_text() == "".join(want)
    assert any(not v[2] and v[0] for v in flags.values())  # off-catalog window lines filtered too
    out2 = tmp_path / "out2.tsv"
    with gzip.open(tmp_path / "out.tsv.gz", "wt") as f:
        f.write(out.read_text())
    m.apply(str(tmp_path / "out.tsv.gz"), str(out2), {})
    assert out2.read_text() == out.read_text()  # apply twice == once (nothing left flagged)
    n = sum(v["n_rows"] for k, v in rep["counts"].items() if k[1] != "total")
    assert n == len(flags)
    assert m.palindrome_ambiguous is c.palindrome_ambiguous
    assert m.RULE_LABELS["C4"]["palindromes"] == "keep" and m.RULE_LABELS["C3"]["palindromes"] == "keep"
    for lab in ("C1 ancestry scope", "C2 arm scope"):
        assert m.RULE_LABELS[lab]["palindromes"] == "rule"


def test_apply_refuses_bad_paths_headers_and_rules(tmp_path):
    m = _mod()
    src, lines, flags = _synthetic(tmp_path)
    for bad in ("data/r4/tmp/x.r4_eafqc.tsv.bgz", "data/r4/sumstats/asthma.EUR.r4_oriented.tsv.bgz",
                "data/r4/sumstats/asthma.EUR.r4_eafqc.tsv.bgz.tbi"):
        assert m.main(["apply", "--src", str(src), "--out", bad, "--dry-run"]) == 2, bad
    badh = tmp_path / "badh.tsv.gz"
    with gzip.open(badh, "wt") as f:
        f.write("X\tY\n1\t2\n")
    with pytest.raises(SystemExit) as e:
        m.apply(str(badh), str(tmp_path / "o.tsv"), {})
    assert e.value.code == 2
    r = _rule()
    for mut in ({"label": "C9"}, {"tol_value": "0.15"}, {"reply_sha256": "0" * 64}):
        d = tmp_path / "repo"
        (d / "config/ta_r4").mkdir(parents=True, exist_ok=True)
        y = dict(r, **mut)
        (d / "config/ta_r4/eaf_qc_rule.yaml").write_text(yaml.safe_dump(y))
        for k in ("reply_file", "batch2_reply_file", "batch3_reply_file"):
            p = d / r[k]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((REPO_ROOT / r[k]).read_bytes())
        with pytest.raises(SystemExit) as e:
            m.load_rule(str(d))
        assert e.value.code == 2, mut


@pytest.mark.r4_heavy
def test_qc_inputs_equal_the_measured_removals():
    m = _mod()
    from ta_r4 import paths
    r = m.load_rule(str(REPO_ROOT))
    pins = _pins()
    outs = m.qc_outputs(r)
    assert len(outs) in (8, 16)
    reports = []
    for trait, anc, ref, out in outs:
        for p in (out, out + ".tbi"):
            assert pins[p] == _sha(REPO_ROOT / p), p
        src = paths.oriented_sumstats_path(trait, anc)
        assert pins[src] == _sha(REPO_ROOT / src), src
        reports.append(m.verify_removal(str(REPO_ROOT / src), str(REPO_ROOT / out), None))
    removed = sorted(k for rep in reports for k in rep["removed_keys"])
    with open(REMOVED) as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    col = m.RULE_COLUMN[(r["candidate"], r["scope"] if r["scope"] != "none" else "-")]
    want = sorted((x["trait"], x["ancestry"], x["region_safe"], x["CHR"], x["POS"], x["REF_oriented"],
                   x["ALT_oriented"]) for x in rows
                  if x[col] == "true" and (r["palindromes"] == "rule" or not x["class"].endswith("palindromic_SNV")))
    assert len(want) == int(r["expected_removed_rows"])
    assert set(removed) - set(want) == set() and set(want) - set(removed) == set()
    assert removed == want
    assert APPLIED.read_text() == m.applied_manifest(reports)


def test_production_reads_the_filtered_copies_and_diagnostics_the_oriented(tmp_path, monkeypatch):
    from ta_r4 import arms, commands, paths
    from ta_r4 import eaf_qc_candidates as c
    from ta_r4 import measure_fit_eligibility as mfe
    from ta_r4 import orientation_eaf as oe
    from ta_r4 import run_qtl_group_r4 as QG
    from ta_r4 import sumstats_orient as so
    from . import test_sumstats_orient_consumers as K
    m = _mod()
    r = m.load_rule(str(REPO_ROOT))
    arm_scope = r["scope"] == "arm"
    assert paths.EAFQC_ARM_REFERENCE == (c.ARM_REFERENCE if arm_scope else None)
    pins = _pins()
    inputs = [(t, a) for t, a, _ in so.CATALOG_SOURCES]
    assert inputs == K.PAIRS
    prod = sorted(arms.production_arms())
    assert len(prod) == 8
    filtered = set()
    for arm in prod:
        ref = paths.EAFQC_ARM_REFERENCE[arm] if arm_scope else None
        for t, anc in inputs:
            if anc in arms.arm_ancestries(arm):
                p = paths.sumstats_path(t, anc, arm)
                assert p == paths.eafqc_sumstats_path(t, anc, ref) == m.eafqc_out_path(t, anc, ref)
                assert p in pins, p
                filtered.add(p)
    # rendered argv: fit / verify / coloc (all modes) / QTL_A3 / QTL_A2 / cross-purity name only filtered copies
    argvs = []
    for arm in prod:
        cfg, anc = mfe.arm_config(arm), arms.arm_ancestries(arm)[0]
        for t, a in inputs:
            if a == anc:
                argvs += [commands.fit_command(arm, t, a, K.REGION, cfg), commands.verify_command(arm, t, a, K.REGION)]
        for row in K._rows(anc):
            modes = commands.COLOC_MODES if commands.A1_FIT_ARMS.get(arm) == anc else ("susie",)
            for mode in modes:
                argvs += [commands.coloc_command(arm, row, "p12_primary", mode),
                          commands.coloc_verify_command(arm, row, mode)]
    for q in ("QTL_A3", "QTL_A2"):
        rows = [{"qtl_row_id": f"{K.REGION}__EUR__{t}__eqtl__Whole_Blood__g", "region_safe": K.REGION, "trait": t,
                 "source": "eqtl", "tissue": "Whole_Blood", "qtd": "QTD000356", "gene_id": "g",
                 "molecular_trait_id": "g"} for t, a in inputs if a == "EUR"]
        argvs += [QG.abf_command(q, x, K.REGION, "o.json", 1.0, "qtl_n_cs==0") for x in rows]
        files = QG.group_inputs(q, rows)
        ref = paths.EAFQC_ARM_REFERENCE[QG.fit_arm(q)] if arm_scope else None
        assert sorted(f for f in files if "sumstats" in f) == sorted(
            paths.eafqc_sumstats_path(t, "EUR", ref) for t, a in inputs if a == "EUR")
        argvs.append(files)
    purity = K._cross_purity_sumstats(tmp_path)
    assert purity and set(purity) <= filtered, purity
    argvs.append(purity)
    named = [x for v in argvs for x in v if "data/r4/sumstats/" in x]
    assert len(named) > 100 and set(named) <= filtered, sorted(set(named) - filtered)
    assert not [x for v in argvs for x in v if x.startswith("data/processed") or ".r4_oriented." in x]
    # repro arms, catalog_source_sumstats_path and oriented_sumstats_path are unchanged
    for arm in arms.ARMS:
        for t, anc in inputs:
            old = (paths.oriented_sumstats_path(t, anc) if arms.ARMS[arm]["route"] == "r4"
                   else f"data/processed/sumstats_harmonized/{t}.{anc}.tsv.bgz")
            assert paths.pre_qc_sumstats_path(t, anc, arm) == old
            if arms.ARMS[arm]["route"] != "r4":
                assert paths.sumstats_path(t, anc, arm) == old
    assert len(arms.ARMS) == 13
    for (t, anc), src in zip(inputs, K.SOURCES):
        assert paths.catalog_source_sumstats_path(t, anc) == src
        assert paths.oriented_sumstats_path(t, anc) == f"data/r4/sumstats/{t}.{anc}.r4_oriented.tsv.bgz"

    # the step 6 probe at function level: with paths.sumstats_path raising, the diagnostics still resolve
    class Reached(Exception):
        pass

    def boom(*a, **k):
        raise AssertionError("paths.sumstats_path called by a diagnostic")

    monkeypatch.setattr(paths, "sumstats_path", boom)
    monkeypatch.setattr(mfe, "fit_keys", lambda repo: [])
    monkeypatch.setattr(so, "windows", lambda repo: [])
    monkeypatch.setattr(so, "catalog_keys_by_region", lambda w, repo: {})
    real = oe._read_tsv_dicts

    def rd(p, **k):
        if p.endswith("prelock_pilot_fits.tsv"):
            raise Reached
        return real(p, **k)

    monkeypatch.setattr(oe, "_read_tsv_dicts", rd)
    pk = tmp_path / "pk.tsv"
    pk.write_text("panel_path\tkey\nx\ty\n")
    with pytest.raises(Reached):
        oe.exposure_data(str(REPO_ROOT), [], str(pk), str(pk))
    seen = []

    def rows_(repo, tabix, p, *a):
        seen.append(p)
        raise Reached

    monkeypatch.setattr(oe, "_rows", rows_)
    with pytest.raises(Reached):
        c._window_rows(str(REPO_ROOT), "tabix", "t2d", "EUR", [("r", "1", 1, 2)], {})
    assert seen == [so.source_path("t2d", "EUR")]


def test_filtered_eligibility_equals_the_reconstruction():
    """N1 eligibility on the filtered inputs == the 15.8f3 reconstruction; min-LD bounds measured before / after
    (DEC-2026-11-28-ta-r4-eafqc-minld-before-rule-corrected: rc gates on min_use only; overlap / coverage are
    measured values equal to the 15.8f3 flags; crossings per bound from measured before vs after)."""
    from ta_r4 import commands, paths
    from ta_r4 import measure_fit_eligibility as mfe

    def rows(p):
        with open(p, newline="") as f:
            return list(csv.DictReader(f, delimiter="\t"))

    def key(x):
        return (x["arm"], x["trait"], x["ancestry"], x["region_safe"])

    r = _rule()
    scope = r["scope"] if r["scope"] != "none" else "-"
    new = {key(x): x for x in rows(MAN_DIR / "w3f_fit_eligibility_eafqc.tsv")}
    old = {key(x): x for x in rows(MAN_DIR / "w3f_fit_eligibility.tsv")}
    fk = {key(x): x for x in rows(FIT_KEYS) if x["candidate"] == r["candidate"] and x["scope"] == scope}
    pins = _pins()
    assert len(new) == len(old) == len(fk) == 815 and set(new) == set(old) == set(fk)
    meas = {k for k, x in old.items() if x["method"] == "measured"}
    assert len(meas) == 83 and {k for k, x in new.items() if x["method"] in ("measured", "ld_bound_crossed")} == meas

    bounds = rows(MAN_DIR / "eaf_qc_ld_bounds.tsv")
    ldb = {(key(x), x["side"]): x for x in bounds}
    assert len(ldb) == len(bounds)
    crossing = {k for (k, s), x in ldb.items() if s == "after" and x["observed_crossing"] not in ("false",
                                                                                                "listed_not_observed")}
    for k in sorted(new):
        n, o, f = new[k], old[k], fk[k]
        assert n["sumstats_sha256"] == pins[paths.sumstats_path(k[1], k[2], k[0])], k
        if k not in meas:
            assert {c: n[c] for c in n if c != "sumstats_sha256"} == {c: o[c] for c in o if c != "sumstats_sha256"}, k
            continue
        for c in ("panel_n_var", "catalog_sha256", "panel_sha256"):
            assert n[c] == o[c], (k, c)
        if k in crossing:
            assert n["status"] == "ld_bound_crossed" and n["eligible"] == "false", k
            continue
        assert n["method"] == "measured" and n["status"] != "ld_bound_crossed", k
        pre_n, pre_o, v_n, v_o = (int(n["n_variants_pre_ld"]), int(o["n_variants_pre_ld"]), int(n["n_variants"]),
                                  int(o["n_variants"]))
        assert pre_n == pre_o - int(f["n_subset_removed"]), k
        assert v_n == v_o - int(f["n_var_removed"]), k
        assert (pre_o, v_o, pre_n, v_n) == tuple(int(f[c]) for c in ("n_subset_before", "n_var_before",
                                                                     "n_subset_after", "n_var_after")), k
        assert n["eligible"] == str(v_n <= commands.SUSIE_MAX_VARIANTS).lower(), k
    changed = {k for k in new if new[k]["eligible"] != old[k]["eligible"]} - crossing
    assert changed == {k for k, f in fk.items() if f["eligible_before"] != f["eligible_after"]}

    want = {k for k, f in fk.items() if int(f["n_subset_removed"]) > 0 or int(f["n_var_removed"]) > 0} | meas
    assert {k for k, _ in ldb} == want and len(ldb) == 2 * len(want)
    ids, pol = mfe.region_ids(), {}
    listed = {k for k, f in fk.items() if f["crosses"].strip()}  # == minld_expected_15_8f4.txt (Task 1)
    names = (("overlap_ok", "min_ld_overlap", "overlap"), ("coverage_ok", "min_ld_coverage", "coverage"),
             ("min_use_ok", "min_ld_min_use", "overlap"))
    for k in sorted(want):
        if k[0] not in pol:
            cmd = commands.fit_command(*k, mfe.arm_config(k[0], str(REPO_ROOT)), region_id=ids[k[3]])
            pol[k[0]] = yaml.safe_load((REPO_ROOT / cmd[cmd.index("--policy") + 1]).read_text())["susie"]
        ok = {}
        for side in ("before", "after"):
            x = ldb[(k, side)]
            if int(x["rc"]) == 0:
                assert x["ld_status"] == "accepted"
                assert int(x["overlap"]) == int(x["n_variants"])
                assert float(x["coverage"]) == int(x["n_variants"]) / int(x["n_variants_pre_ld"])
            else:
                assert x["ld_status"] == "LD_DECLARED_REJECTED"
            ok[side] = {b: float(x[v]) >= pol[k[0]][t] for b, t, v in names}
            assert ok[side] == {b: fk[k][f"{b}_{side}"] == "true" for b, _, _ in names}, (k, side)
        assert (int(ldb[(k, "before")]["rc"]) == 0) == (fk[k]["min_use_ok_before"] == "true"), k
        crossed = sorted(b for b, _, _ in names if ok["before"][b] != ok["after"][b])
        obs = ldb[(k, "after")]["observed_crossing"]
        assert ldb[(k, "after")]["expected_crossing"] == str(k in listed).lower(), k
        if crossed:
            assert k in listed and obs == ",".join(crossed), k
        else:
            assert obs == ("listed_not_observed" if k in listed else "false"), k
    assert {k for k in crossing if k in meas} == {k for k, x in new.items() if x["status"] == "ld_bound_crossed"}
