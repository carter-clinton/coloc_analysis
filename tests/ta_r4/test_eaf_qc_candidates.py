"""EAF QC candidate rules measured on all 8 r4 sumstats inputs (W3f 15.8f3; Carter Q-158EAFC "Treat as a data defect:
plan a correction"; DEC-2026-11-27-ta-r4-eaf-complement-correction-planned). Diagnostic only; no rule is applied."""
from __future__ import annotations

import ast
import csv
import gzip
import hashlib
import os
import subprocess
import sys

import pytest
import yaml

from .conftest import MAN_DIR, REPO_ROOT

BIN = "/rs1/researchers/c/ckclinto/conda_envs/hlp_haplogroups/bin"
TABIX, SAMTOOLS, BGZIP = f"{BIN}/tabix", f"{BIN}/samtools", f"{BIN}/bgzip"
PLINK = "/rs1/researchers/c/ckclinto/conda_envs/smk_job_envs/ta_r4/55c377a7e8fce799d92381bcc5138d7f_/bin/plink"
PLINK_VERSION = "PLINK v1.90b6.21 64-bit (19 Oct 2020)"
MODULE = REPO_ROOT / "src/python/ta_r4/eaf_qc_candidates.py"
HOUSE = "rel_path\tsize_bytes\tsha256\tsource"
Q8 = "data/r4/tmp/w3f/q158"
REMOVED = MAN_DIR / "eaf_qc_candidates_removed.tsv"
CROSSTAB = MAN_DIR / "eaf_qc_candidates_crosstab.tsv"
FIT_KEYS = MAN_DIR / "eaf_qc_candidates_fit_keys.tsv"
ADDENDUM = MAN_DIR / "sumstats_r4_orientation_eaf_asthma_eur_grch37_addendum.tsv"
INPUTS_MAN = MAN_DIR / "eaf_qc_inputs_sha256.tsv"
DERIVED_MAN = MAN_DIR / "eaf_qc_derived_sha256.tsv"
NEALE_MAN = MAN_DIR / "neale_ukb_variants_sha256.tsv"
HS37_MAN = MAN_DIR / "grch37_fasta_hs37d5_sha256.tsv"
PER_ROW = MAN_DIR / "sumstats_r4_orientation_eaf_asthma_eur_complement.tsv"
PER_ROW_SHA = "cea895fc9b445bf511107a3068325aa78ad7b478c0458153281ceed579ef3ffc"
CROSSTAB_F2 = MAN_DIR / "sumstats_r4_orientation_eaf_asthma_eur_complement_crosstab.tsv"
CROSSTAB_F2_SHA = "531cfe77ccad8a05fd57e435f427f462776fe8293c20f1e992418e9148ddf433"
EAF_MAN_SHA = "7ad5ce50abfb6255da90c7eec98d760308a96c2d1eac348d4b8194e6239080c0"
ELIG = MAN_DIR / "w3f_fit_eligibility.tsv"
PANEL_KEYS_F2 = f"{Q8}/eafc_panel_keys_15_8f2.tsv"
PANEL_KEYS_F2_SHA = "73e181256b90f972747434760d4497f2e3e722af49be9f25d3b0f4a09ac6bb4d"
REC_F2 = f"{Q8}/eafc_recommendation_15_8f2.txt"
REC_F2_SHA = "d8ba1465e9847f05411b214d1728ef0cbbe60e0f79958f220a35c924a50e8daf"
PANEL_KEYS = f"{Q8}/eafqc_panel_keys_15_8f3.tsv"
REF_DIR = f"{Q8}/eafqc_ref"
CHAINS = {"EUR": ("data/processed/sumstats_harmonized/asthma.EUR.tsv.bgz",
                  "data/r4/sumstats/liftover_strand/work_EUR/lifted.bed",
                  "data/raw/region_analysis/sumstats/asthma.EUR.raw.gz"),
          "AFR": ("data/processed/sumstats_harmonized/asthma.AFR.grch38_backup.tsv.bgz",
                  "data/r4/sumstats/liftover_strand/work_AFR/lifted.bed",
                  "data/raw/region_analysis/sumstats/asthma.AFR.raw.gz")}
SAMPLES = {"afr661": "data/r4/ref/samples/AFR661.samples", "afr504": "data/r4/ref/samples/AFR504.samples"}
NEALE = "data/r4/inputs/neale_ukb_round2/variants.tsv.bgz"
HS37 = "data/r4/inputs/grch37_fasta/hs37d5.fa.gz"


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def _house(path):
    lines = open(path, newline="").read().split("\n")
    assert lines[-1] == "", f"{path}: no final newline"
    assert lines[0] == HOUSE, f"{path}: line 1 {lines[0]!r}"
    out = {}
    for ln in lines[1:-1]:
        rel, size, sha, src = ln.split("\t")
        assert rel not in out and src
        out[rel] = (int(size), sha)
    return out


def _import():
    sys.path.insert(0, str(REPO_ROOT / "src/python"))
    from ta_r4 import eaf_qc_candidates as q

    return q


def _ref_paths():
    src = yaml.safe_load(open(REPO_ROOT / "config/ta_r4/data_sources.yaml"))["sources"]
    return src["onekg_phase3_vcf"]["url"], src["grch38_fasta_mapdamage"]["url"]


def _check_pins(q):
    """{name: failure or None} for every input the measurement opens."""
    from ta_r4 import orientation_eaf as oe
    from ta_r4 import paths
    from ta_r4 import sumstats_orient as so

    res = {}

    def chk(name, rel, size, sha):
        try:
            ok = os.stat(rel).st_size == size and _sha256(rel) == sha
            res[name] = None if ok else f"{rel}: size / sha256 differ from the pin"
        except OSError as e:
            res[name] = f"{rel}: {e}"

    with open(MAN_DIR / "sumstats_r4_sha256.tsv", newline="") as fh:
        pin = {r["path"]: (int(r["bytes"]), r["sha256"]) for r in csv.DictReader(fh, delimiter="\t")}
    opened = {so.oriented_path(t, a) for t, a, _ in so.CATALOG_SOURCES} | {p for *_x, p in so.CATALOG_SOURCES}
    opened.add(CHAINS["EUR"][0])
    for rel in sorted(opened):
        chk(f"pin:sumstats:{rel}", rel, *pin[rel])
    vcf_rel, g38_rel = _ref_paths()
    for man in ("grch37_reference_sha256.tsv", "grch38_reference_sha256.tsv", "asthma_eur_gbmi_raw_sha256.tsv"):
        for rel, (size, sha) in _house(MAN_DIR / man).items():
            chk(f"pin:{man}:{rel}", rel, size, sha)
    for man in (INPUTS_MAN, NEALE_MAN, HS37_MAN, DERIVED_MAN):
        try:
            rows = _house(man)
        except (AssertionError, ValueError, OSError) as e:
            res[f"pin:{man.name}"] = f"unparseable: {e}"
            continue
        for rel, (size, sha) in rows.items():
            chk(f"pin:{man.name}:{rel}", rel, size, sha)
    with open(MAN_DIR / "ref_1000G_EUR_plink_sha256.tsv", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            chk(f"pin:ref_1000G_EUR_plink:{r['rel_path']}", r["rel_path"], int(r["size_bytes"]), r["sha256"])
    with open(MAN_DIR / "afr_samples_sha256.tsv", newline="") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["path"].startswith("data/r4/ref/samples/"):
                res[f"pin:afr_samples:{r['path']}"] = (None if _sha256(r["path"]) == r["sha256"]
                                                       else f"{r['path']}: sha256 differs")
    with open(MAN_DIR / "catalogs_r4_fixed_point.tsv", newline="") as fh:
        cat_pin = {r["region_safe"]: r["final_sha256_pinned"] for r in csv.DictReader(fh, delimiter="\t")}
    for rs, *_ in so.windows("."):
        res[f"pin:catalog:{rs}"] = None if _sha256(paths.catalog_path("r4", rs)) == cat_pin[rs] else "differs"
    for name, rel, sha in (("pin:per_row_15_8f2", PER_ROW, PER_ROW_SHA), ("pin:crosstab_15_8f2", CROSSTAB_F2,
                                                                           CROSSTAB_F2_SHA),
                           ("pin:panel_keys_15_8f2", PANEL_KEYS_F2, PANEL_KEYS_F2_SHA), ("pin:rec_15_8f2", REC_F2,
                                                                                         REC_F2_SHA)):
        res[name] = None if _sha256(rel) == sha else f"{rel}: sha256 differs"
    assert oe  # imported for the 15.8f aggregate check
    return res


@pytest.mark.r4_heavy
def test_eaf_qc_candidate_manifests_rederive(tmp_path):
    q = _import()
    from ta_r4 import orientation_eaf as oe

    os.chdir(REPO_ROOT)
    v = subprocess.run([PLINK, "--version"], capture_output=True, text=True).stdout.strip()
    fails = {"plink_version": None if v == PLINK_VERSION else v}
    # (a) pins of every input opened
    fails.update(_check_pins(q))
    derived = _house(DERIVED_MAN) if fails.get(f"pin:{DERIVED_MAN.name}") is None else {}
    # (b) reference tables regenerated into tmp_path, byte-equal to their pins
    vcf_rel, g38_rel = _ref_paths()
    out, _counts, _dups = q.build_reference_tables(".", str(tmp_path / "ref"), PLINK, TABIX, BGZIP, NEALE,
                                                   bfile_prefix="data/r4/ref/1000G_EUR_Phase3_plink/1000G.EUR.QC",
                                                   vcf_dir=vcf_rel, samples=SAMPLES)
    for p, _cmd in out:
        rel = f"{REF_DIR}/" + os.path.relpath(p, str(tmp_path / "ref"))
        pin = derived.get(rel)
        fails[f"regen:{rel}"] = (None if pin is not None and pin[1] == _sha256(p) else
                                 f"{rel}: regenerated sha256 != pin {pin}")
    # (c) the candidate manifests and the GRCh37 addendum rebuilt byte for byte
    removed, crosstab, fit_keys, addendum, res = q.candidate_manifests(
        ".", TABIX, vcf_rel, REF_DIR, HS37, SAMTOOLS, PANEL_KEYS, fasta38=f"{g38_rel}/GRCh38_mapDamage.fa",
        chains=CHAINS, per_row_tsv=str(PER_ROW), eligibility_tsv=str(ELIG))
    for name, text, path in (("removed", removed, REMOVED), ("crosstab", crosstab, CROSSTAB),
                             ("fit_keys", fit_keys, FIT_KEYS), ("addendum", addendum, ADDENDUM)):
        fails[f"rebuild:{name}"] = None if text.encode() == path.read_bytes() else f"{path.name} differs"
    # (d) identities, read never typed
    for name, diffs in q.identity_checks(".", res, str(ELIG), str(PER_ROW), PANEL_KEYS_F2, REC_F2).items():
        fails[name] = None if not diffs else f"{len(diffs)}: {diffs[:3]}"
    fails["trait_agnostic"] = None if all(res["trait_agnostic"].values()) else str(res["trait_agnostic"])
    # (e) 15.8f / 15.8f2 manifests unchanged
    agg = hashlib.sha256(oe.render_eaf_manifest(oe.eaf_diffs(".", TABIX)).encode()).hexdigest()
    fails["eaf_manifest_15_8f"] = None if agg == EAF_MAN_SHA else agg
    bad = sorted(k for k, v in fails.items() if v is not None)
    assert not bad, "FAILED: " + "; ".join(f"{k} -> {fails[k]}" for k in bad)


def test_eaf_qc_candidate_rules_trait_agnostic_and_hygiene(tmp_path):
    q = _import()
    from ta_r4 import orientation_eaf as oe
    from ta_r4 import sumstats_orient as so
    from ta_r4.arms import production_arms

    # C1
    assert q.c1_remove(0.993201, 0.0151196734364025) is True
    assert q.c1_remove(0.5, 0.55) is False
    assert q.c1_remove(0.58, 0.42) is False
    assert q.c1_remove(0.96, 0.12, 0.10) is True and q.c1_remove(0.96, 0.12, 0.05) is False
    assert q.c1_remove(None, 0.3) is None
    # C2
    assert q.c2_remove(0.5, 0.71) is True
    assert abs(0.5 - 0.7) == 0.19999999999999996 and q.c2_remove(0.5, 0.7) is False
    assert q.c2_remove(0.3, None) is None
    # palindrome rule
    assert q.palindrome_ambiguous(0.45) is True and q.palindrome_ambiguous(0.62) is False
    assert q.palindrome_ambiguous(0.4) is True and q.palindrome_ambiguous(0.6) is True
    assert q.palindrome_ambiguous(None) is None
    assert q.c1_remove_palindromic(0.5, 0.45) is True and q.c1_remove_palindromic(0.9, 0.12) is True
    assert q.c1_remove_palindromic(0.2, 0.15) is False
    assert q.c1_remove(0.69, 0.3) is True and q.c2_remove(0.69, 0.3) is True and q.palindrome_ambiguous(0.3) is False
    assert q.c2_remove_palindromic(0.69, 0.3) is True
    assert q.c2_remove_palindromic(0.5, 0.45) is True and q.c2_remove_palindromic(0.2, 0.15) is False
    # C3 and its token sets
    t = frozenset({"True"})
    assert q.c3_remove("True", t) is True and q.c3_remove("False", t) is False and q.c3_remove(None, t) is None
    y = q.c3_true_tokens({"yes", "no"})
    assert y == frozenset({"yes"}) and q.c3_remove("yes", y) is True and q.c3_remove("no", y) is False
    with pytest.raises(ValueError):
        q.c3_true_tokens({"yes", "no", "maybe"})
    # C4 / contradicted
    assert q.c4_remove({"target": 0.99, "o0": 0.02, "o1": 0.03, "1kg": 0.02}) is True
    e2 = {"target": 0.02, "o0": 0.03, "1kg": 0.98}
    assert q.c4_remove(e2) is False and q.contradicted(e2) is True
    assert q.c4_remove({"target": 0.99, "o0": 0.02, "o1": 0.03, "1kg": None}) is False
    assert q.c4_remove({"target": 0.99, "o0": 0.02, "1kg": None}) is None
    assert q.contradicted({"target": 0.3, "o0": 0.31, "1kg": 0.29}) is True
    assert q.contradicted({"target": 0.3, "o0": 0.7, "o1": 0.31, "1kg": 0.29}) is True
    assert q.contradicted({"target": 0.99, "o0": 0.02, "o1": 0.03, "1kg": 0.02}) is False
    # ref_eaf
    tab = {("1", 100, "A", "G"): 0.1, ("1", 100, "A", "T"): 0.2, ("1", 200, "C", "T"): 0.25}
    assert q.ref_eaf(("1", 200, "C", "T"), tab) == ("exact", 0.25)
    assert q.ref_eaf(("1", 200, "T", "C"), tab) == ("swapped", 0.75)
    m, af = q.ref_eaf(("1", 100, "G", "A"), tab)
    assert m == "swapped_multiallelic" and abs(af - 0.7) < 1e-12
    assert q.ref_eaf(("1", 300, "A", "C"), tab) == ("none", None)
    tab2 = {("1", 5, "A", "C"): 0.1, ("1", 5, "C", "A"): 0.2}
    assert q.ref_eaf(("1", 5, "A", "C"), tab2) == ("ambiguous", None)
    # plink_freq_table
    frq = tmp_path / "w.frq.counts"
    bim = tmp_path / "w.bim"
    frq.write_text(" CHR SNP A1 A2 C1 C2 G0\n   1 rs1 G A 30 70 0\n   1 rs2 T C 0 0 0\n   1 rs1 C T 5 15 0\n")
    bim.write_text("1\trs1\t0.5\t1000\tG\tA\n1\trs2\t0.6\t2000\tT\tC\n1\trs1\t0.7\t3000\tC\tT\n")
    ft = q.plink_freq_table(str(frq), str(bim))
    assert dict(ft) == {("1", 1000, "A", "G"): 0.3, ("1", 3000, "T", "C"): 0.25}
    bad = tmp_path / "bad.bim"
    bad.write_text("1\trs1\t0.5\t1000\tG\tA\n1\trsX\t0.6\t2000\tT\tC\n1\trs1\t0.7\t3000\tC\tT\n")
    with pytest.raises(ValueError):
        q.plink_freq_table(str(frq), str(bad))
    short = tmp_path / "short.bim"
    short.write_text("1\trs1\t0.5\t1000\tG\tA\n")
    with pytest.raises(ValueError):
        q.plink_freq_table(str(frq), str(short))
    # neale_freq_table
    hdr = "\t".join(q.NEALE_HEADER)

    def neale(path, rows):
        with gzip.open(path, "wt") as fh:
            fh.write(hdr + "\n")
            for chrom, pos, ref, alt, ac, af, nc, het, hom in rows:
                f = dict.fromkeys(q.NEALE_HEADER, "NA")
                f.update(variant=f"{chrom}:{pos}:{ref}:{alt}", chr=chrom, pos=str(pos), ref=ref, alt=alt, AC=str(ac),
                         AF=af, n_called=str(nc), n_het=str(het), n_hom_var=str(hom))
                fh.write("\t".join(f[c] for c in q.NEALE_HEADER) + "\n")

    p1 = tmp_path / "n1.tsv.bgz"
    neale(p1, [("1", 150, "A", "G", 10, "5.00000e-02", 100, 6, 2), ("1", 160, "C", "T", 0, "0.00000e+00", 0, 0, 0),
               ("1", 999, "C", "T", 1, "5.00000e-03", 100, 1, 0)])
    nt = q.neale_freq_table(str(p1), [("r", "1", 100, 200)])
    assert dict(nt) == {("1", 150, "A", "G"): 0.05}
    p2 = tmp_path / "n2.tsv.bgz"
    neale(p2, [("1", 150, "A", "G", 10, "5.00000e-02", 100, 7, 2)])
    with pytest.raises(ValueError):
        q.neale_freq_table(str(p2), [("r", "1", 100, 200)])
    p3 = tmp_path / "n3.tsv.bgz"
    with gzip.open(p3, "wt") as fh:
        fh.write("variant\tchr\tpos\n")
    with pytest.raises(ValueError):
        q.neale_freq_table(str(p3), [("r", "1", 100, 200)])
    # in_repeat_bases: positions 100-104 AAAAC, 105-110 CACACA, 111-115 TTTTT
    b = "AAAAC" + "CACACA" + "TTTTT"
    assert q.in_repeat_bases("C", "CCA", 104, b, 100) == oe.TRUE
    assert q.in_repeat_bases("A", "AGG", 102, b, 100) == oe.FALSE
    assert q.in_repeat_bases("CCA", "C", 104, b, 100) == oe.TRUE
    assert q.in_repeat_bases("AAA", "A", 100, b, 100) == oe.FALSE
    assert q.in_repeat_bases("AC", "G", 100, b, 100) == oe.UND
    # trait-agnostic: ast of the rule functions
    traits = {t for t, _a, _p in so.CATALOG_SOURCES} | {a for _t, a, _p in so.CATALOG_SOURCES}
    tree = ast.parse(MODULE.read_text())
    rules = [n for n in tree.body if isinstance(n, ast.FunctionDef) and (
        (n.name.startswith("c") and "_remove" in n.name) or n.name in ("c4_eafs", "contradicted", "palindrome_ambiguous",
                                                                       "c3_true_tokens"))]
    assert len(rules) >= 9, [n.name for n in rules]
    for n in rules:
        params = {a.arg for a in n.args.args + n.args.kwonlyargs}
        assert not params & {"trait", "ancestry", "anc", "path", "region"}, (n.name, params)
        strs = {c.value for c in ast.walk(n) if isinstance(c, ast.Constant) and isinstance(c.value, str)}
        assert not strs & traits, (n.name, strs & traits)
    # behaviour: a synthetic 40-row input under all 8 labels
    import random

    rnd = random.Random(20261127)
    rows = []
    for i in range(40):
        e = rnd.choice([None, rnd.random()])
        rr = rnd.random()
        rows.append({"class": rnd.choice(["SNV", "indel", "palindromic_SNV"]), "e": e,
                     "anc_ref": rnd.choice([None, rr, 1 - (e or 0.5)]),
                     "arm_eur489": ("exact", rnd.choice([None, rnd.random()])), "arm_ukb_neale": ("exact", rr),
                     "eafs": {"target": e, "o0": rnd.random(), "1kg": rnd.choice([None, 1 - (e or 0.5)])},
                     "raw_diff": rnd.choice(["yes", "no"]), "tokens": frozenset({"yes"})})
    base = q.removal_sets(rows, "asthma", "EUR")
    assert any(base.values())
    for tr, an, _p in so.CATALOG_SOURCES:
        assert q.removal_sets(rows, tr, an) == base, (tr, an)
    # constants
    assert q.AGREE_TOL is oe.AGREE_TOL and q.COMPLEMENT_TOL is oe.COMPLEMENT_TOL
    assert q.DELTA_MIN is oe.DELTA_MIN and q.SENSITIVITY_TOLS is oe.SENSITIVITY_TOLS
    assert q.C2_SENSITIVITY == (0.10, 0.15, 0.25, 0.30) and q.PALINDROME_MAF_MIN == 0.4
    assert set(q.ARM_REFERENCE) == set(production_arms())
    # hygiene: import from an empty cwd writes nothing; no absolute storage literal; no tests import; not referenced
    cwd = tmp_path / "empty"
    cwd.mkdir()
    env = dict(os.environ, PYTHONPATH=str(REPO_ROOT / "src/python"), PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-c", "import ta_r4.eaf_qc_candidates"], cwd=cwd, env=env,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert os.listdir(cwd) == []
    lits = [c.value for c in ast.walk(tree) if isinstance(c, ast.Constant) and isinstance(c.value, str)]
    assert not [x for x in lits if any(s in x for s in ("/rs1", "/share", "/gpfs_common"))]
    imps = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
    assert not [n for n in imps if "tests" in (getattr(n, "module", "") or "") or
                any("tests" in a.name for a in n.names)]
    g = subprocess.run(["git", "grep", "--untracked", "-l", "eaf_qc_candidates", "--", "src", "workflow", "Snakefile*", "config"],
                       cwd=REPO_ROOT, capture_output=True, text=True).stdout.split()
    assert set(g) <= {"src/python/ta_r4/eaf_qc_candidates.py", "src/python/ta_r4/eaf_qc_apply.py",
                      "config/ta_r4/eaf_qc_rule.yaml"}, g
