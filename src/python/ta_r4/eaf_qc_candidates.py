"""Diagnostic only (W3f 15.8f3; Carter Q-158EAFC "Treat as a data defect: plan a correction"): candidate allele-frequency
QC rules C1-C5, each applied by one code path to all 8 r4 oriented sumstats inputs, MEASURED (no rule is applied, no
file is filtered or written). Returns data; manifests are rendered as text and written by a scratch driver. Tool and
reference paths are arguments; repo paths are repo-relative under ``repo``. The rule functions take a row's EAF, a
reference EAF, a source flag or a multi-source EAF map only. Fit-key counts mirror run_susie_rss.R (region subset ->
allele-key catalog join -> allele-aware LD join) and never read a fit, PIP or LD matrix.
"""
from __future__ import annotations

import csv
import gzip
import io
import os
import statistics
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal

from ta_r4 import orientation_eaf as oe
from ta_r4 import sumstats_orient as so
from ta_r4.collector_drop_audit import norm_key
from ta_r4.orientation_eaf import AGREE_TOL, COMPLEMENT_TOL, DELTA_MIN, SENSITIVITY_TOLS

C2_SENSITIVITY = (0.10, 0.15, 0.25, 0.30)
PALINDROME_MAF_MIN = 0.4
CANDIDATES = ("C1", "C2", "C3", "C4", "C5")
SCOPES = {"C1": ("ancestry", "arm"), "C2": ("ancestry", "arm"), "C3": ("-",), "C4": ("-",), "C5": ("-",)}
ARM_REFERENCE = {"A3_1kg": "eur489", "A3_1kg_isect": "eur489", "A2_identity": "eur489", "A3_ukb": "ukb_neale",
                 "A3_ukb_isect": "ukb_neale", "AFR661_A3": "afr661", "AFR661_A2": "afr661", "AFR504_A3": "afr504"}
REFS = {"EUR": ("eur489", "ukb_neale"), "AFR": ("afr661", "afr504")}
VCF_FIELD = {"EUR": "EUR_AF", "AFR": "AFR_AF"}
#: candidate-scopes in the option order of Q-158QC (C5 last; Hold and Other are not candidates)
CS = (("C1", "ancestry"), ("C1", "arm"), ("C2", "ancestry"), ("C2", "arm"), ("C3", "-"), ("C4", "-"), ("C5", "-"))
C3_TOKEN_SETS = (("True", "False"), ("true", "false"), ("TRUE", "FALSE"), ("1", "0"), ("yes", "no"))
NEALE_HEADER = ("variant chr pos ref alt rsid varid consequence consequence_category info call_rate AC AF minor_allele "
                "minor_AF p_hwe n_called n_not_called n_hom_ref n_het n_hom_var n_non_ref r_heterozygosity "
                "r_het_hom_var r_expected_het_frequency").split()
NEALE_TABLE_HEADER = ["CHR", "POS", "REF", "ALT", "AC", "n_called", "AF"]
REMOVED_COLUMNS = (
    "trait ancestry region_safe CHR POS SNP_ID REF_oriented ALT_oriented in_catalog group class in_repeat_grch37 "
    "in_repeat_grch38 EAF ref_vcf ref_vcf_match ref_arm_eur489 ref_arm_ukb_neale ref_arm_afr661 ref_arm_afr504 "
    "raw_is_diff_AF_gnomAD raw_is_strand_flip chain n_sources c4_verdict c4_verdict_with_1kg contradicted C1_anc "
    "C1_anc_tol_0.05 C1_anc_tol_0.15 C1_arm_eur489 C1_arm_ukb_neale C1_arm_afr661 C1_arm_afr504 C2_anc C2_arm_eur489 "
    "C2_arm_ukb_neale C2_arm_afr661 C2_arm_afr504 C3 C4 C4_tol_0.05 C4_tol_0.15 in_15_8f2_complement_t2d "
    "in_15_8f2_outlier in_15_8f2_outlier_with_1kg in_K n_prod_fit_keys n_prod_variant_sets unverifiable "
    "pal_ambiguous_anc pal_ambiguous_eur489 pal_ambiguous_ukb_neale pal_ambiguous_afr661 pal_ambiguous_afr504").split()
FLAG_COLUMNS = [c for c in REMOVED_COLUMNS if c[:3] in ("C1_", "C2_") or c in ("C3", "C4", "C4_tol_0.05", "C4_tol_0.15")]
CROSSTAB_COLUMNS = ["table", "candidate", "scope", "input", "region_safe", "class", "stratum", "value", "n",
                    "denominator"]
FIT_KEYS_COLUMNS = (
    "arm trait ancestry region_safe candidate scope reference n_subset_before n_var_before n_subset_removed "
    "n_var_removed n_subset_after n_var_after measured_n_subset measured_n_var eligible_before eligible_after "
    "no_variants_before no_variants_after overlap_ok_before overlap_ok_after coverage_ok_before coverage_ok_after "
    "min_use_ok_before min_use_ok_after n_subset_removed_pal n_var_removed_pal crosses").split()
ADDENDUM_COLUMNS = ["manifest", "region_safe", "CHR", "POS", "SNP_ID", "REF", "ALT", "class", "grch37_bases_old",
                    "grch37_bases_new", "grch37_ref_match_old", "grch37_ref_match_new", "lift_changed_ref_old",
                    "lift_changed_ref_new"]
BOUNDS = ("eligible", "no_variants", "overlap_ok", "coverage_ok", "min_use_ok")
_UNUSABLE = ("", "N", "NA")


# ---------------------------------------------------------------- rule functions (no trait / ancestry / path) ----
def c1_remove(e, r, tol=COMPLEMENT_TOL):
    """Complementary frequency: eaf_pattern(e, r, tol, tol) == complement. None = cannot act (missing e or r)."""
    if e is None or r is None:
        return None
    return oe.eaf_pattern(e, r, tol, tol) == "complement"


def c2_remove(e, r, d=DELTA_MIN):
    """|e - r| > d. None = cannot act."""
    if e is None or r is None:
        return None
    return abs(e - r) > d


def palindrome_ambiguous(r, maf_min=PALINDROME_MAF_MIN):
    """MAF = min(r, 1 - r) of the reference frequency >= maf_min (inclusive). None = no reference."""
    if r is None:
        return None
    return min(r, 1 - r) >= maf_min


def c1_remove_palindromic(e, r, tol=COMPLEMENT_TOL):
    """Palindromic SNVs under C1 (Q-158BATCH2 Q2): c1_remove or palindrome_ambiguous. None = no reference."""
    if r is None:
        return None
    return bool(c1_remove(e, r, tol)) or palindrome_ambiguous(r)


def c2_remove_palindromic(e, r, d=DELTA_MIN):
    """Palindromic SNVs under C2: c2_remove or c1_remove (complement) or palindrome_ambiguous. None = no reference."""
    if r is None:
        return None
    return bool(c2_remove(e, r, d)) or bool(c1_remove(e, r)) or palindrome_ambiguous(r)


def c3_true_tokens(values):
    """The true-token set of a flag column: the values must lie within exactly one (true, false) pair of
    C3_TOKEN_SETS, else ValueError (a STOP)."""
    vals = set(values)
    hits = [p for p in C3_TOKEN_SETS if vals <= set(p)]
    if len(hits) != 1:
        raise ValueError(f"flag values {sorted(vals)} match {len(hits)} token sets")
    return frozenset({hits[0][0]})


def c3_remove(flag_value, true_tokens):
    """The source raw record's flag is a true token. None = no chained raw record."""
    if flag_value is None:
        return None
    return flag_value in true_tokens


def c4_eafs(e, others, onekg):
    """{"target": e, "o0": ..., "1kg": onekg}."""
    out = {"target": e}
    for i, x in enumerate(others):
        out[f"o{i}"] = x
    out["1kg"] = onekg
    return out


def c4_remove(eafs, tol=COMPLEMENT_TOL):
    """verdict_with_1kg == target_outlier. None = fewer than 3 sources."""
    if sum(x is not None for x in eafs.values()) < 3:
        return None
    return oe.verdict_with_1kg(eafs, tol, tol) == "target_outlier"


def contradicted(eafs, tol=COMPLEMENT_TOL):
    """R4: the >= 3-source verdict is all_agree or another source's outlier."""
    v = oe.verdict(eafs, tol, tol)
    return v == "all_agree" or (v.endswith("_outlier") and v != "target_outlier")


# ---------------------------------------------------------------- reference frequencies ----
class FreqTable(dict):
    """{(CHR, POS, REF, ALT): AF of ALT}; ``dups`` = keys seen more than once (dropped, ambiguous)."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.dups = set()
        self._bypos = None

    def bypos(self):
        if self._bypos is None:
            d = defaultdict(list)
            for (c, p, ref, alt), af in self.items():
                d[(c, p, ref)].append(af)
            self._bypos = d
        return self._bypos


def _bypos(table):
    if isinstance(table, FreqTable):
        return table.bypos()
    d = defaultdict(list)
    for (c, p, ref, alt), af in table.items():
        d[(c, p, ref)].append(af)
    return d


def ref_eaf(key, table):
    """(match, AF of key's ALT): exact -> AF; swapped -> 1 - sum AF over the table rows at (CHR, POS) with REF ==
    key ALT (the table REF's frequency), swapped_multiallelic if more than one; both exact and swapped -> ambiguous;
    else none."""
    c, p, ref, alt = key
    dups = getattr(table, "dups", set())
    if key in dups or (c, p, alt, ref) in dups:
        return ("ambiguous", None)
    ex = key in table
    sw = (c, p, alt, ref) in table
    if ex and sw:
        return ("ambiguous", None)
    if ex:
        return ("exact", table[key])
    if sw:
        afs = _bypos(table)[(c, p, alt)]
        return ("swapped_multiallelic" if len(afs) > 1 else "swapped", 1 - sum(afs))
    return ("none", None)


def plink_freq_table(frq_counts_path, bim_path):
    """{(CHR, POS from the bim, REF = A2, ALT = A1): C1 / (C1 + C2)} from a plink --freq counts file and the window
    .bim the same call wrote, joined line by line (same row count and SNP id per line, else ValueError)."""
    t = FreqTable()
    with open(frq_counts_path) as fq, open(bim_path) as fb:
        h = fq.readline().split()
        if h[:6] != ["CHR", "SNP", "A1", "A2", "C1", "C2"]:
            raise ValueError(f"{frq_counts_path}: header {h}")
        bl = fb.readlines()
        fl = fq.readlines()
        if len(bl) != len(fl):
            raise ValueError(f"{bim_path}: {len(bl)} rows vs {len(fl)} in {frq_counts_path}")
        for i, (lf, lb) in enumerate(zip(fl, bl)):
            f, b = lf.split(), lb.split()
            if f[1] != b[1] or f[2] != b[4] or f[3] != b[5]:
                raise ValueError(f"line {i + 1}: frq {f[:4]} vs bim {b}")
            c1, c2 = int(f[4]), int(f[5])
            if c1 + c2 == 0:
                continue
            k = (b[0], int(b[3]), b[5].upper(), b[4].upper())
            if k in t or k in t.dups:
                t.dups.add(k)
                t.pop(k, None)
                continue
            t[k] = c1 / (c1 + c2)
    return t


def vcf_pop_af_window(vcf_dir, tabix, chrom, start, end, field):
    """{POS: [(POS, REF, ALT list, <field> list), ...]} of the 1000G Phase 3 records in [start, end]."""
    if field not in ("EUR_AF", "AFR_AF"):
        raise ValueError(field)
    c = oe._bare(chrom)
    out = {}
    cmd = [tabix, os.path.join(vcf_dir, f"chr{c}.vcf.gz"), f"{c}:{start}-{end}"]
    pre = field + "="
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, text=True) as p:
        for ln in p.stdout:
            f = ln.split("\t", 8)
            af = []
            for kv in f[7].split(";"):
                if kv.startswith(pre):
                    af = kv[len(pre):].split(",")
                    break
            pos = int(f[1])
            out.setdefault(pos, []).append((pos, f[3], f[4].split(","), af))
    if p.returncode:
        raise RuntimeError(f"tabix exit {p.returncode}: {cmd}")
    return out


def _af_rounding_ok(printed, exact):
    d = Decimal(printed)
    tol = Decimal(5) * Decimal(10) ** (d.adjusted() - 6) if d != 0 else Decimal(0)
    return abs(d - Decimal(exact)) <= tol


def neale_freq_table(path, windows):
    """{(CHR, POS, ref, alt): AC / (2 n_called)} of the Neale variants rows inside the windows ((rs, chr, start, end)),
    one streaming pass. Header asserted; per row variant == chr:pos:ref:alt; autosomal AC == n_het + 2 n_hom_var and
    the printed AF equal to AC / (2 n_called) within its 6-significant-digit rounding (else ValueError); n_called == 0
    -> absent (checked before dividing); chrX rows (hemizygous males) are counted only, never raise."""
    bychr = defaultdict(list)
    for _rs, c, s, e in windows:
        bychr[str(c)].append((int(s), int(e)))
    t = FreqTable()
    t.counts = Counter()
    with gzip.open(path, "rt", newline="") as fh:
        h = fh.readline().rstrip("\n").split("\t")
        if h != NEALE_HEADER:
            raise ValueError(f"Neale header {h}")
        I = {c: i for i, c in enumerate(NEALE_HEADER)}
        for ln in fh:
            f = ln.rstrip("\n").split("\t")
            c = f[I["chr"]]
            ws = bychr.get(c)
            if not ws:
                continue
            pos = int(f[I["pos"]])
            if not any(s <= pos <= e for s, e in ws):
                continue
            auto = c not in ("X", "Y", "MT", "XY")
            if f[I["variant"]] != f"{c}:{f[I['pos']]}:{f[I['ref']]}:{f[I['alt']]}":
                raise ValueError(f"variant {f[0]} != chr:pos:ref:alt")
            ac, nc = int(f[I["AC"]]), int(f[I["n_called"]])
            if ac != int(f[I["n_het"]]) + 2 * int(f[I["n_hom_var"]]):
                if auto:
                    raise ValueError(f"{f[0]}: AC != n_het + 2 n_hom_var")
                t.counts["chrX_AC_identity_fail"] += 1
            if nc == 0:
                t.counts["n_called_0"] += 1
                continue
            af = ac / (2 * nc)
            if not _af_rounding_ok(f[I["AF"]], af):
                if auto:
                    raise ValueError(f"{f[0]}: AF {f[I['AF']]} != AC / (2 n_called) {af}")
                t.counts["chrX_AF_identity_fail"] += 1
            k = (c, pos, f[I["ref"]].upper(), f[I["alt"]].upper())
            t.counts["rows"] += 1
            if k in t or k in t.dups:
                t.dups.add(k)
                t.pop(k, None)
                continue
            t[k] = af
            t.raw = getattr(t, "raw", {})
            t.raw[k] = (ac, nc)
    return t


def render_neale_region(table, chrom, start, end):
    """Region table text (header NEALE_TABLE_HEADER; rows in (POS, REF, ALT) order; AF as repr)."""
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(NEALE_TABLE_HEADER)
    for k in sorted(k for k in table if k[0] == str(chrom) and start <= k[1] <= end):
        ac, nc = table.raw[k]
        w.writerow([k[0], k[1], k[2], k[3], ac, nc, repr(table[k])])
    return buf.getvalue()


def read_neale_region(path):
    t = FreqTable()
    with open(path, newline="") as fh:
        r = csv.reader(fh, delimiter="\t")
        if next(r) != NEALE_TABLE_HEADER:
            raise ValueError(path)
        for c, p, ref, alt, _ac, _nc, af in r:
            t[(c, int(p), ref, alt)] = float(af)
    return t


# ---------------------------------------------------------------- reference bases (GRCh37 / GRCh38) ----
def window_bases(chrom, start, end, fasta, samtools):
    """Uppercased bases [start, end] (clipped to the contig end) by one samtools faidx call; None if absent."""
    c = oe._bare(chrom)
    lens = {}
    with open(f"{fasta}.fai") as fh:
        for ln in fh:
            f = ln.split("\t")
            lens[f[0]] = int(f[1])
    if c not in lens:
        return None
    end = min(int(end), lens[c])
    txt = subprocess.run([samtools, "faidx", fasta, f"{c}:{start}-{end}"], capture_output=True, text=True,
                         check=True).stdout
    return "".join(txt.splitlines()[1:]).upper()


def in_repeat_bases(ref, alt, pos, bases, start):
    """The 15.8f2 in_repeat rule on sliced bases (bases[0] is position ``start``): anchored only (else undetermined);
    the len(S) bases right after the event equal S. insertion: [pos + 1, pos + len(S)]; deletion: [pos + len(REF),
    pos + len(REF) + len(S) - 1]; out of the slice or an N -> undetermined."""
    f = oe.indel_form(ref, alt)
    if f["anchored"] != oe.TRUE or bases is None:
        return oe.UND
    s = f["S"]
    b0 = int(pos) + 1 if f["indel_kind"] == "insertion" else int(pos) + len(ref)
    i = b0 - int(start)
    if i < 0 or i + len(s) > len(bases):
        return oe.UND
    b = bases[i:i + len(s)]
    if "N" in b:
        return oe.UND
    return oe.TRUE if b == s else oe.FALSE


# ---------------------------------------------------------------- inputs ----
def _window_rows(repo, tabix, trait, anc, win, cats):
    out = []
    p = so.source_path(trait, anc)
    for rs, c, s, e in win:
        src = oe._rows(repo, tabix, p, c, s, e)
        ori = oe._rows(repo, tabix, so.oriented_path(trait, anc), c, s, e)
        assert len(src) == len(ori), (trait, anc, rs)
        for fs, fo in zip(src, ori):
            cl = so.row_class(fs, cats[rs])
            inc = cl != "absent"
            out.append({"trait": trait, "ancestry": anc, "region_safe": rs, "CHR": fo[0], "POS": int(fo[1]),
                        "SNP_ID": fo[9], "REF": fs[2], "ALT": fs[3], "REF_oriented": fo[2], "ALT_oriented": fo[3],
                        "EAF": fo[7], "e": oe._num(fo[7]), "in_catalog": inc,
                        "group": ("flipped" if cl == "swapped_only" else "unflipped") if inc else "off_catalog",
                        "class": oe._row_class3(fs[2], fs[3]), "key": norm_key(*fo[:4]) if so._usable(fo[2], fo[3])
                        else (oe._bare(fo[0]), int(fo[1]), fo[2].strip().upper(), fo[3].strip().upper())})
    return out


def input_rows(repo, tabix, trait, anc):
    """Every catalog row (row_class != absent) of the 31 windows of (trait, anc), file order."""
    win = so.windows(repo)
    return [r for r in _window_rows(repo, tabix, trait, anc, win, so.catalog_keys_by_region(win, repo)) if r["in_catalog"]]


def off_catalog_rows(repo, tabix, trait, anc):
    """Every window row with row_class absent (the A1 all-variants table reads them), file order."""
    win = so.windows(repo)
    return [r for r in _window_rows(repo, tabix, trait, anc, win, so.catalog_keys_by_region(win, repo))
            if not r["in_catalog"]]


# ---------------------------------------------------------------- fit-key reconstruction (run_susie_rss.R) ----
def _up(x):
    return str(x).strip().upper()


def _usable(x):
    return _up(x) not in _UNUSABLE


def read_panel_rows(panel_keys_tsv):
    """{panel_path: [(CHR, POS or None, REF, ALT), ...]} in panel order from the extractor's TSV."""
    out = defaultdict(list)
    with open(panel_keys_tsv, newline="") as fh:
        r = csv.reader(fh, delimiter="\t")
        if next(r) != ["panel_path", "key"]:
            raise ValueError(panel_keys_tsv)
        for pp, k in r:
            c, p, ref, alt = k.split(":")
            out[pp].append((c, None if p == "NA" else int(p), ref, alt))
    return dict(out)


def panel_index(prow):
    """The match table run_susie_rss.R builds: usable, non-duplicated 4-keys; positions; duplicated positions."""
    k4 = [(c, p, r, a) if (p is not None and _usable(r) and _usable(a) and c != "NA") else None for c, p, r, a in prow]
    cnt = Counter(k for k in k4 if k is not None)
    keys = {k for k in k4 if k is not None and cnt[k] == 1}
    dup_pos = {(k[0], k[1]) for k in k4 if k is not None and cnt[k] > 1}
    pos = {(c, p) for c, p, _r, _a in prow if p is not None and c != "NA"}
    return {"keys": keys, "dup_pos": dup_pos, "pos": pos}


def catalog_rows(repo, region_safe):
    from ta_r4 import paths

    with open(os.path.join(repo, paths.catalog_path("r4", region_safe)), newline="") as fh:
        r = list(csv.DictReader(fh, delimiter="\t"))
    return [(_up(x["CHR"]), int(x["POS"]), _up(x["REF"]), _up(x["ALT"])) for x in r]


def _ld_join(sub, rows, pidx):
    """Per subset entry (row index): disposition of match_indices_allele_aware."""
    disp = []
    for i in sub:
        r = rows[i]
        ref, alt = _up(r["REF_oriented"]), _up(r["ALT_oriented"])
        c = _up(r["CHR"])
        unus = not (_usable(ref) and _usable(alt))
        pal = len(ref) == 1 and len(alt) == 1 and ref + alt in ("AT", "TA", "CG", "GC")
        posin = (c, r["POS"]) in pidx["pos"]
        if unus:
            disp.append("dropped_unusable" if posin else "non_overlap")
            continue
        ex = (c, r["POS"], ref, alt) in pidx["keys"]
        sw = (c, r["POS"], alt, ref) in pidx["keys"]
        if pal:
            disp.append("dropped_palindromic" if posin else "non_overlap")
        elif ex:
            disp.append("exact")
        elif sw:
            disp.append("flipped")
        elif not posin:
            disp.append("non_overlap")
        elif (c, r["POS"]) in pidx["dup_pos"]:
            disp.append("dropped_ambiguous")
        else:
            disp.append("dropped_mismatch")
    return disp


def fit_key_sets(rows, cat, pidx, allele_aware, ancestry):
    """run_susie_rss.R:809-1075 on window ``rows`` (all window rows of the input, file order): {subset: [row index,
    multiplicity kept], n_pre_ld, ld_subset, disp, keep, regime, fallbacks}."""
    base = list(range(len(rows)))
    regime, fall = "none", []

    def cj_ok_rows(idx):
        return sum(1 for i in idx if _usable(rows[i]["REF_oriented"]) and _usable(rows[i]["ALT_oriented"]))

    cj_cat = sum(1 for _c, _p, r, a in cat if _usable(r) and _usable(a))
    sub = base
    used_cat = False
    if cat:
        if allele_aware and cj_cat >= 10 and cj_ok_rows(base) >= 10:
            by = defaultdict(list)
            for i in base:
                r = rows[i]
                by[(_up(r["CHR"]), r["POS"], _up(r["REF_oriented"]), _up(r["ALT_oriented"]))].append(i)
            sub = [i for k in cat for i in by.get(k, ())]
            used_cat = len(sub) > 0
            regime = "allele_key"
        elif allele_aware:
            regime = "skipped_alleles_unusable"
        if not sub and ancestry == "AFR" and base:
            sub, used_cat = base, False
            fall.append("afr_unfiltered")
    n_pre = len(sub)
    if n_pre == 0:
        return {"subset": [], "n_pre_ld": 0, "ld_subset": [], "disp": [], "keep": [], "regime": regime,
                "fallbacks": fall}
    disp = _ld_join(sub, rows, pidx)
    keep = [i for i, d in zip(sub, disp) if d in ("exact", "flipped")]
    ld_sub = sub
    if not keep and used_cat:
        ld_sub = base
        disp = _ld_join(base, rows, pidx)
        keep = [i for i, d in zip(base, disp) if d in ("exact", "flipped")]
        fall.append("ld_overlap_zero_unfiltered")
    return {"subset": sub, "n_pre_ld": n_pre, "ld_subset": ld_sub, "disp": disp, "keep": keep, "regime": regime,
            "fallbacks": fall}


def bounds(policy, n_subset, n_var):
    """Truth values of every bound: eligible (n_var <= CAP), no_variants, overlap / coverage / min-use (policy)."""
    from ta_r4 import commands

    s = policy["susie"]
    return {"eligible": n_var <= commands.SUSIE_MAX_VARIANTS, "no_variants": n_subset == 0,
            "overlap_ok": n_var >= s["min_ld_overlap"],
            "coverage_ok": n_subset > 0 and n_var / n_subset >= s["min_ld_coverage"],
            "min_use_ok": n_var >= s["min_ld_min_use"]}


# ---------------------------------------------------------------- chain to the GBMI raw records ----
def raw_chain(rows, input_bgz, lifted_bed, raw_gz):
    """{row index: (chain, is_diff_AF_gnomAD, is_strand_flip)} for asthma rows: lifted.bed (name = input line) ->
    harmonized GRCh38 input line (same SNP_ID, alleles by strand) -> raw row (exactly one with the GRCh38 REF/ALT and
    none swapped). The oe.grch38_rows / complement_rows rules, tolerant: anything else is chain_unresolved."""
    want = {(oe._ucsc(r["CHR"]), r["POS"]) for r in rows}
    cand = defaultdict(list)
    with open(lifted_bed) as fh:
        for ln in fh:
            f = ln.rstrip("\n").split("\t")
            k = (f[0], int(f[2]))
            if k in want:
                cand[k].append((int(f[3]), f[5]))
    lines = {n for v in cand.values() for n, _ in v}
    src = {}
    with gzip.open(input_bgz, "rt", newline="") as fh:
        assert fh.readline().rstrip("\n").split("\t") == so.HEADER
        for n, ln in enumerate(fh, start=2):
            if n in lines:
                src[n] = ln.rstrip("\n").split("\t")
    g38 = {}
    for i, r in enumerate(rows):
        hits = []
        for n, strand in cand.get((oe._ucsc(r["CHR"]), r["POS"]), []):
            f = src.get(n)
            if f is None or f[9] != r["SNP_ID"]:
                continue
            ref, alt = (f[2], f[3]) if strand == "+" else (f[2].translate(oe._COMP), f[3].translate(oe._COMP))
            if (ref, alt) == (r["REF"], r["ALT"]):
                hits.append((n, strand, f))
        if len(hits) == 1:
            g38[i] = hits[0]
    raw = oe.raw_fields(raw_gz, {(f[0], int(f[1])) for _n, _s, f in g38.values()})
    out = {}
    for i in range(len(rows)):
        if i not in g38:
            out[i] = ("chain_unresolved", None, None, None)
            continue
        n, strand, f = g38[i]
        hits = raw.get((f[0], int(f[1])), [])
        ex = [h for h in hits if (h[2], h[3]) == (f[2], f[3])]
        sw = [h for h in hits if (h[2], h[3]) == (f[3], f[2])]
        if len(ex) == 1 and not sw:
            out[i] = ("exact", ex[0][16], ex[0][15], (f[0], int(f[1]), f[2], f[3], strand))
        else:
            out[i] = ("chain_unresolved", None, None, (f[0], int(f[1]), f[2], f[3], strand))
    return out


# ---------------------------------------------------------------- GRCh37 addendum ----
def grch37_addendum(repo, fasta37, samtools):
    """Rows of the 15.8f flipped and control manifests whose GRCh37 check was undetermined: grch37_bases from hs37d5,
    ref_match / lift_changed_ref re-decided (k_and(grch38, k_not(grch37))); plus every VCF-decided row whose covered
    bases disagree with hs37d5 (reported). Returns (addendum rows, disagreements, per-manifest counts)."""
    from ta_r4 import paths

    out, dis, cnt = [], [], Counter()
    for name in ("sumstats_r4_orientation_eaf_asthma_eur_flipped.tsv",
                 "sumstats_r4_orientation_eaf_asthma_eur_unflipped_control.tsv"):
        p = os.path.join(repo, paths.MAN, name)
        with open(p, newline="") as fh:
            lines = [ln for ln in fh.read().split("\n")[:-1] if not ln.startswith("#")]
        rows = list(csv.DictReader(lines, delimiter="\t"))
        for r in rows:
            n = len(r["REF"])
            b = window_bases(r["CHR"], int(r["POS"]), int(r["POS"]) + n - 1, fasta37, samtools)
            b = None if b is None or len(b) != n or "N" in b else b
            old = r["grch37_bases"]
            cnt[(name, "rows")] += 1
            if r["grch37_ref_match"] == oe.UND:
                m37 = oe.ref_match(r["REF"], b)
                lc = oe.k_and(r["grch38_ref_match"], oe.k_not(m37))
                cnt[(name, "undetermined")] += 1
                cnt[(name, f"new_{m37}")] += 1
                out.append({"manifest": name, "region_safe": r["region_safe"], "CHR": r["CHR"], "POS": r["POS"],
                            "SNP_ID": r["SNP_ID"], "REF": r["REF"], "ALT": r["ALT"], "class": r["class"],
                            "grch37_bases_old": old, "grch37_bases_new": "NA" if b is None else b,
                            "grch37_ref_match_old": r["grch37_ref_match"], "grch37_ref_match_new": m37,
                            "lift_changed_ref_old": r["lift_changed_ref"], "lift_changed_ref_new": lc})
            else:
                if b is None or any(x != "." and x != y for x, y in zip(old, b)):
                    dis.append((name, r["region_safe"], r["CHR"], r["POS"], r["REF"], old, b))
    return out, dis, cnt


def render_addendum(rows):
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(ADDENDUM_COLUMNS)
    for r in rows:
        w.writerow([r[c] for c in ADDENDUM_COLUMNS])
    return buf.getvalue()


# ---------------------------------------------------------------- 15.8f2 reference sets ----
def _read_tsv(path):
    with open(path, newline="") as fh:
        lines = [ln for ln in fh.read().split("\n")[:-1] if not ln.startswith("#")]
    return list(csv.DictReader(lines, delimiter="\t"))


def f2_sets(per_row_tsv):
    """15.8f2 sets by oriented key (region, CHR, POS, REF_oriented, ALT_oriented): complement_t2d, the outlier and
    outlier-with-1000G rows (asthma / t2d), K rows (the eafc_text_15_8f2.py selection) and their n_prod_variant_sets."""
    pr = _read_tsv(per_row_tsv)

    def k(r):
        return (r["region_safe"],) + norm_key(r["CHR"], r["POS"], r["REF_oriented"], r["ALT_oriented"])

    allc = [r for r in pr]
    base = [r for r in pr if r["class"] in ("SNV", "indel") and r["pattern_t2d"] == "complement"]
    s = {"complement_t2d": {k(r) for r in base}}
    for S in ("asthma", "t2d"):
        s[f"{S}_outlier"] = {k(r) for r in allc if r["verdict"] == f"{S}_outlier"}
        s[f"{S}_outlier_with_1kg"] = {k(r) for r in allc if r["verdict_with_1kg"] == f"{S}_outlier"}
        s[f"{S}_outlier_with_1kg_nonpal"] = {k(r) for r in base if r["verdict_with_1kg"] == f"{S}_outlier"}
        s[f"K_{S}"] = {k(r): int(r[f"n_prod_variant_sets_{S}"]) for r in base
                       if r["verdict_with_1kg"] == f"{S}_outlier" and int(r[f"n_prod_variant_sets_{S}"]) > 0}
    return s


# ---------------------------------------------------------------- the measurement ----
def _fmt(x):
    if x is None:
        return ""
    return repr(x) if isinstance(x, float) else str(x)


def _flag(x):
    return "na" if x is None else ("true" if x else "false")


def measure(repo, tabix, vcf_dir, ref_dir, fasta37, fasta38, samtools, panel_keys_tsv, chains, per_row_tsv,
            eligibility_tsv):
    """Everything the manifests and identities are built from. ``chains`` = {anc: (input_bgz, lifted_bed, raw_gz)}
    for asthma; ``ref_dir`` holds <ref>/<region_safe>.frq.counts + .bim (eur489, afr661, afr504) and
    ukb_neale/<region_safe>.tsv."""
    import yaml

    from ta_r4 import arms as A
    from ta_r4 import commands, measure_fit_eligibility as mfe, paths

    win = so.windows(repo)
    W = {w[0]: w for w in win}
    cats = so.catalog_keys_by_region(win, repo)
    inputs = [(t, a) for t, a, _ in so.CATALOG_SOURCES]
    rows = {ta: _window_rows(repo, tabix, *ta, win, cats) for ta in inputs}
    log = []
    # other inputs' EAF at the same oriented key (last row wins), ancestry-scope VCF AF
    last = {ta: {(r["region_safe"], r["key"]): r["e"] for r in rows[ta]} for ta in inputs}
    byreg = defaultdict(list)
    for ta in inputs:
        for r in rows[ta]:
            byreg[(ta[1], r["region_safe"])].append(r)
    for rs, c, s, e in win:
        for anc in ("EUR", "AFR"):
            recs = vcf_pop_af_window(os.path.join(repo, vcf_dir), tabix, c, s, e, VCF_FIELD[anc])
            for r in byreg[(anc, rs)]:
                m, af = oe.onekg_eaf(r["REF_oriented"], r["ALT_oriented"], recs.get(r["POS"], []))
                r["anc_match"], r["anc_ref"] = m, af
    for ta in inputs:
        others = [o for o in inputs if o[1] == ta[1] and o != ta]
        for r in rows[ta]:
            r["eafs"] = c4_eafs(r["e"], [last[o].get((r["region_safe"], r["key"])) for o in others], r["anc_ref"])
            r["n_sources"] = sum(x is not None for x in r["eafs"].values())
    # arm reference tables (fit-key regions only)
    keys = mfe.fit_keys(repo)
    fit_regions = {anc: sorted({k[3] for k in keys if k[2] == anc}) for anc in ("EUR", "AFR")}
    tables = {}
    for anc, refs in REFS.items():
        for ref in refs:
            for rs in fit_regions[anc]:
                if ref == "ukb_neale":
                    tables[(ref, rs)] = read_neale_region(os.path.join(ref_dir, ref, f"{rs}.tsv"))
                else:
                    tables[(ref, rs)] = plink_freq_table(os.path.join(ref_dir, ref, f"{rs}.frq.counts"),
                                                         os.path.join(ref_dir, ref, f"{rs}.bim"))
    for ta in inputs:
        for r in rows[ta]:
            for ref in REFS[ta[1]]:
                t = tables.get((ref, r["region_safe"]))
                if t is None:
                    r[f"arm_{ref}"] = ("no_reference", None)
                else:
                    k = (oe._bare(r["CHR"]), r["POS"], _up(r["REF_oriented"]), _up(r["ALT_oriented"]))
                    r[f"arm_{ref}"] = ref_eaf(k, t)
    # C3 chain (asthma EUR / AFR)
    c3vals = {}
    for anc, (inp, bed, raw) in chains.items():
        rr = rows[("asthma", anc)]
        ch = raw_chain(rr, os.path.join(repo, inp), os.path.join(repo, bed), os.path.join(repo, raw))
        for i, r in enumerate(rr):
            r["chain"], r["raw_diff"], r["raw_flip"], r["g38"] = ch[i]
        tok = c3_true_tokens(Counter(x[1] for x in ch.values() if x[0] == "exact"))
        for r in rr:
            r["tokens"] = tok
        dv = Counter(r["raw_diff"] for r in rr if r["chain"] == "exact")
        fv = Counter(r["raw_flip"] for r in rr if r["chain"] == "exact")
        log.append(f"C3 asthma {anc}: chained {sum(dv.values())} of {len(rr)}; is_diff_AF_gnomAD values {dict(dv)}; "
                   f"is_strand_flip values {dict(fv)}")
        c3vals[anc] = c3_true_tokens(dv)
        c3_true_tokens(fv)
    # in_repeat_grch37 (every indel, hs37d5, one faidx per window) and in_repeat_grch38 (asthma, via the chain)
    for ta in inputs:
        by = defaultdict(list)
        for r in rows[ta]:
            if r["class"] == "indel":
                by[r["region_safe"]].append(r)
            r["rep37"], r["rep38"] = "", ""
        for rs, rr in by.items():
            _, c, s, e = W[rs]
            pad = max(len(r["REF"]) + len(r["ALT"]) for r in rr) + 2
            b = window_bases(c, s, e + pad, fasta37, samtools)
            for r in rr:
                r["rep37"] = in_repeat_bases(r["REF"], r["ALT"], r["POS"], b, s)
        if ta[0] == "asthma":
            g = defaultdict(list)
            for r in rows[ta]:
                if r["class"] == "indel":
                    if r.get("g38") is None or r["g38"][4] != "+" or (r["g38"][2], r["g38"][3]) != (r["REF"], r["ALT"]):
                        r["rep38"] = oe.UND
                    else:
                        g[(r["region_safe"], r["g38"][0])].append(r)
            for (rs, c38), rr in g.items():
                lo = min(r["g38"][1] for r in rr)
                hi = max(r["g38"][1] for r in rr) + max(len(r["REF"]) + len(r["ALT"]) for r in rr) + 2
                b = window_bases(c38, lo, hi, fasta38, samtools)
                for r in rr:
                    r["rep38"] = in_repeat_bases(r["g38"][2], r["g38"][3], r["g38"][1], b, lo)
    # candidate flags
    for ta in inputs:
        for i, r in enumerate(rows[ta]):
            r["rid"] = (ta, i)
            r.setdefault("tokens", None)
            _flags(r)
    # fit keys
    policies = {}
    prow = read_panel_rows(panel_keys_tsv)
    pidx = {}
    cat_rows = {rs: catalog_rows(repo, rs) for rs in W}
    meas = {(r["arm"], r["trait"], r["ancestry"], r["region_safe"]): r for r in _read_tsv(eligibility_tsv)}
    wrows = {ta: defaultdict(list) for ta in inputs}
    for ta in inputs:
        for r in rows[ta]:
            wrows[ta][r["region_safe"]].append(r)
    fk = {}
    for k in keys:
        arm, t, anc, rs = k
        pp = paths.panel_path(arm, rs, anc)
        if pp not in pidx:
            pidx[pp] = panel_index(prow[pp])
        pol = A.ARMS[arm]["policy"]
        if pol not in policies:
            policies[pol] = yaml.safe_load(open(os.path.join(repo, pol)))
        cfg = mfe.arm_config(arm, repo)
        cmd = commands.fit_command(arm, t, anc, rs, cfg)
        aware = cmd[cmd.index("--ld-allele-aware") + 1] == "true"
        wr = wrows[(t, anc)][rs]
        fs = fit_key_sets(wr, cat_rows[rs], pidx[pp], aware, anc)
        fk[k] = {"rows": wr, "sets": fs, "policy": policies[pol], "panel": pp, "measured": meas.get(k),
                 "aware": aware, "cat": cat_rows[rs]}
    res = {"rows": rows, "inputs": inputs, "windows": win, "keys": keys, "fk": fk, "tables": tables, "pidx": pidx,
           "fit_regions": fit_regions, "log": log, "f2": f2_sets(per_row_tsv), "c3vals": c3vals}
    _after(res)
    return res


def _rule_value(r, cand, scope, ref=None, tol=None):
    """The flag of row r under a candidate at a scope (arm scope: one reference)."""
    pal = r["class"] == "palindromic_SNV"
    if cand in ("C1", "C2"):
        if scope == "ancestry":
            x = r["anc_ref"]
        else:
            x = r[f"arm_{ref}"][1]
        if cand == "C1":
            t = COMPLEMENT_TOL if tol is None else tol
            return c1_remove_palindromic(r["e"], x, t) if pal else c1_remove(r["e"], x, t)
        d = DELTA_MIN if tol is None else tol
        return c2_remove_palindromic(r["e"], x, d) if pal else c2_remove(r["e"], x, d)
    if cand == "C3":
        return None if r.get("tokens") is None else c3_remove(r.get("raw_diff"), r["tokens"])
    if cand == "C4":
        return c4_remove(r["eafs"], COMPLEMENT_TOL if tol is None else tol)
    return False


ALL_REFS = ("eur489", "ukb_neale", "afr661", "afr504")


def _flags(r):
    """Every flag of row r from its own data only: EAF, ancestry-scope reference, the arm references the row carries
    (arm_<ref>), its c4_eafs and its chained raw flag with the column's token set (tokens)."""
    f = {}
    refs = [ref for ref in ALL_REFS if f"arm_{ref}" in r]
    f["C1_anc"] = _rule_value(r, "C1", "ancestry")
    for tol in (0.05, 0.15):
        f[f"C1_anc_tol_{tol:.2f}"] = _rule_value(r, "C1", "ancestry", tol=tol)
    f["C2_anc"] = _rule_value(r, "C2", "ancestry")
    for ref in refs:
        f[f"C1_arm_{ref}"] = _rule_value(r, "C1", "arm", ref)
        f[f"C2_arm_{ref}"] = _rule_value(r, "C2", "arm", ref)
        for tol in (0.05, 0.15):
            f[f"C1_arm_{ref}_tol_{tol:.2f}"] = _rule_value(r, "C1", "arm", ref, tol)
    for d in C2_SENSITIVITY:
        f[f"C2_anc_d_{d:.2f}"] = _rule_value(r, "C2", "ancestry", tol=d)
        for ref in refs:
            f[f"C2_arm_{ref}_d_{d:.2f}"] = _rule_value(r, "C2", "arm", ref, d)
    f["C3"] = _rule_value(r, "C3", "-")
    f["C4"] = _rule_value(r, "C4", "-")
    for tol in (0.05, 0.15):
        f[f"C4_tol_{tol:.2f}"] = _rule_value(r, "C4", "-", tol=tol)
    r["flags"] = f
    r["pal_amb"] = {}
    if r["class"] == "palindromic_SNV":
        r["pal_amb"]["anc"] = palindrome_ambiguous(r["anc_ref"])
        for ref in refs:
            r["pal_amb"][ref] = palindrome_ambiguous(r[f"arm_{ref}"][1])


def removal_sets(rows, trait, ancestry):
    """{flag: frozenset of row indices flagged true} after re-labelling copies of ``rows`` as (trait, ancestry); the
    labels are carried, never read by a rule (the permutation check)."""
    out = defaultdict(set)
    for i, r0 in enumerate(rows):
        r = dict(r0, trait=trait, ancestry=ancestry)
        _flags(r)
        for k, v in r["flags"].items():
            if v is True:
                out[k].add(i)
    return {k: frozenset(v) for k, v in out.items()}


def removed_in_option(r, cand, scope, ref=None):
    """True iff the candidate's option (primary tolerance) removes r from the file the arm with reference ``ref``
    reads: C1 / C2 include the palindrome rule; C3 / C4 never remove a palindromic SNV (15.8f2 treatment)."""
    pal = r["class"] == "palindromic_SNV"
    if cand in ("C3", "C4") and pal:
        return False
    if cand == "C5":
        return False
    if cand in ("C1", "C2"):
        v = r["flags"][f"{cand}_anc"] if scope == "ancestry" else r["flags"].get(f"{cand}_arm_{ref}")
    else:
        v = r["flags"][cand]
    return v is True


def _after(res):
    """Per fit key x candidate-scope: removal, after-sets, bounds."""
    out = {}
    for k, d in res["fk"].items():
        arm, t, anc, rs = k
        wr = d["rows"]
        s0 = d["sets"]
        b0 = bounds(d["policy"], s0["n_pre_ld"], len(s0["keep"]))
        for cand, scope in CS:
            ref = ARM_REFERENCE[arm] if scope == "arm" else None
            rem = {i for i, r in enumerate(wr) if removed_in_option(r, cand, scope, ref)}
            if not rem:
                s1 = s0
            else:
                keep_rows = [r for i, r in enumerate(wr) if i not in rem]
                idx_map = [i for i in range(len(wr)) if i not in rem]
                s1 = fit_key_sets(keep_rows, d["cat"], res["pidx"][d["panel"]], d["aware"], anc)
                s1 = {**s1, "subset": [idx_map[i] for i in s1["subset"]], "keep": [idx_map[i] for i in s1["keep"]]}
            b1 = bounds(d["policy"], s1["n_pre_ld"], len(s1["keep"]))
            pal = {i for i in rem if wr[i]["class"] == "palindromic_SNV"}
            sub0 = Counter(s0["subset"])
            keep0 = set(s0["keep"])
            out[(k, cand, scope)] = {
                "ref": ref, "rem": rem, "s1": s1, "b0": b0, "b1": b1,
                "n_subset_removed": sum(sub0[i] for i in rem - pal),
                "n_var_removed": len((rem - pal) & keep0),
                "n_subset_removed_pal": sum(sub0[i] for i in pal),
                "n_var_removed_pal": len(pal & keep0),
                "crosses": [f"{b}:{'true_to_false' if b0[b] else 'false_to_true'}" for b in BOUNDS if b0[b] != b1[b]]}
    res["after"] = out



# ---------------------------------------------------------------- summaries ----
def _ta_str(ta):
    return f"{ta[0]}.{ta[1]}"


def opt_removed(r, cand, scope):
    """Removed from the files under the option: arm scope = removed from at least one arm's copy."""
    if scope == "arm":
        return any(removed_in_option(r, cand, "arm", ref) for ref in ALL_REFS if f"arm_{ref}" in r)
    return removed_in_option(r, cand, scope)


def opt_flag(r, cand, scope, ref=None):
    """true / false / na of the primary flag (arm scope with ref: that reference; without: any reference)."""
    if cand == "C5":
        return "false"
    if cand in ("C1", "C2"):
        if scope == "ancestry":
            v = r["flags"][f"{cand}_anc"]
        elif ref is not None:
            v = r["flags"].get(f"{cand}_arm_{ref}")
        else:
            vs = [r["flags"].get(f"{cand}_arm_{x}") for x in ALL_REFS if f"arm_{x}" in r]
            v = True if any(x is True for x in vs) else (None if any(x is None for x in vs) else False)
    else:
        v = r["flags"][cand]
    return _flag(v)


def _k_rows(res):
    """K by row: {S: {oriented key: [rows of S's EUR input at that key]}} from res['f2'] (15.8f2 selection)."""
    out = {}
    for S in ("asthma", "t2d"):
        want = res["f2"][f"K_{S}"]
        d = defaultdict(list)
        for r in res["rows"][(S, "EUR")]:
            k = (r["region_safe"],) + r["key"]
            if k in want:
                d[k].append(r)
        out[S] = d
    return out


def k_pairs(res):
    """(S, oriented key, fit key, by_15_8f2_rule, by_real_semantics) for every K row x production fit key of S EUR
    covering its region."""
    out = []
    kr = _k_rows(res)
    cats = {}
    for S in ("asthma", "t2d"):
        for k, rr in sorted(kr[S].items()):
            rs = k[0]
            for fk, d in res["fk"].items():
                if fk[1] != S or fk[2] != "EUR" or fk[3] != rs:
                    continue
                if rs not in cats:
                    cats[rs] = set((_up(c), p, a, b) for c, p, a, b in d["cat"])
                key4 = (k[1], k[2], k[3], k[4])
                pk = res["pidx"][d["panel"]]["keys"]
                rule = (key4 in cats[rs]) and (key4 in pk or (k[1], k[2], k[4], k[3]) in pk)
                keep = set(d["sets"]["keep"])
                real = any(d["rows"].index(r) in keep for r in rr) if rr else False
                out.append((S, k, fk, rule, real, rr))
    return out


def summarise(res):
    """Per candidate-scope headline numbers (non-palindromic rows unless stated) and the R1-R4 conditions."""
    rows, inputs = res["rows"], res["inputs"]
    keys = res["keys"]
    kp = [x for x in k_pairs(res) if x[3]]
    out = {}
    for cand, scope in CS:
        cs = (cand, scope)
        cat_np = [r for ta in inputs for r in rows[ta] if r["in_catalog"] and r["class"] != "palindromic_SNV"]
        cat_p = [r for ta in inputs for r in rows[ta] if r["in_catalog"] and r["class"] == "palindromic_SNV"]
        off = [r for ta in inputs for r in rows[ta] if not r["in_catalog"]]
        rem = [r for r in cat_np if opt_removed(r, cand, scope)]
        flagged_pal = [r for r in cat_p if opt_flag(r, cand, scope) == "true"]
        rem_pal_opt = [r for r in cat_p if opt_removed(r, cand, scope)]
        rem_off = [r for r in off if opt_removed(r, cand, scope)]
        A = res["after"]
        v = sum(A[(k, cand, scope)]["n_var_removed"] for k in keys)
        kk = sum(1 for k in keys if A[(k, cand, scope)]["n_var_removed"] > 0)
        cross = [(k, c) for k in keys for c in A[(k, cand, scope)]["crosses"]]
        k_pal = sum(1 for k in keys if A[(k, cand, scope)]["n_subset_removed_pal"] > 0)
        npal_var = sum(A[(k, cand, scope)]["n_var_removed_pal"] for k in keys)
        # known rows: K pairs removed in the fit key's arm copy
        k1 = 0
        known = []
        for S, kk4, fk, _rule, _real, rr in kp:
            ref = ARM_REFERENCE[fk[0]] if scope == "arm" else None
            rm = bool(rr) and all(removed_in_option(r, cand, scope, ref) for r in rr)
            k1 += rm
            known.append((S, kk4, fk, rm))
        # contradicted removals in production variant sets; unverifiable
        contra = set()
        for k in keys:
            d = res["fk"][k]
            a = A[(k, cand, scope)]
            for i in set(d["sets"]["keep"]) & a["rem"]:
                r = d["rows"][i]
                if r["class"] != "palindromic_SNV" and contradicted(r["eafs"]):
                    contra.add(r["rid"])
        unv = [r for r in rem if r["n_sources"] < 3]
        unv_pal = [r for r in flagged_pal if r["n_sources"] < 3]
        # arm invariance (R3)
        D, diff = 0, []
        for anc in ("EUR", "AFR"):
            arms_ = sorted({k[0] for k in keys if k[2] == anc})
            for t in sorted({k[1] for k in keys if k[2] == anc}):
                for rs in sorted({k[3] for k in keys if k[2] == anc and k[1] == t}):
                    for i, a1 in enumerate(arms_):
                        for a2 in arms_[i + 1:]:
                            k1_, k2_ = (a1, t, anc, rs), (a2, t, anc, rs)
                            if k1_ not in res["fk"] or k2_ not in res["fk"]:
                                continue
                            D += 1
                            inter = set(res["fk"][k1_]["sets"]["keep"]) & set(res["fk"][k2_]["sets"]["keep"])
                            if (A[(k1_, cand, scope)]["rem"] & inter) != (A[(k2_, cand, scope)]["rem"] & inter):
                                diff.append((a1, a2, t, rs))
        # inputs touched, no-reference rows, arms changed
        touched = sorted({r["trait"] + "." + r["ancestry"] for r in rem})
        nref = sum(1 for r in cat_np if opt_flag(r, cand, scope) == "na")
        changed = sorted({k[0] for k in keys if A[(k, cand, scope)]["n_subset_removed"]
                          + A[(k, cand, scope)]["n_subset_removed_pal"] > 0})
        # palindrome split (C1 / C2)
        split = Counter()
        for r in rem_pal_opt:
            refs = [r["anc_ref"]] if scope == "ancestry" else [r[f"arm_{x}"][1] for x in ALL_REFS if f"arm_{x}" in r]
            comp = any(c1_remove(r["e"], x) is True for x in refs)
            amb = any(palindrome_ambiguous(x) is True for x in refs)
            c2o = cand == "C2" and not comp and not amb
            split["complementary" if comp and not amb else "maf" if amb and not comp else "both" if comp and amb
                  else "c2_only" if c2o else "other"] += 1
        pal_noref = sum(1 for r in cat_p if opt_flag(r, cand, scope) == "na")
        by_in = {_ta_str(ta): (sum(1 for r in rem_pal_opt if (r["trait"], r["ancestry"]) == ta),
                               sum(1 for r in cat_p if (r["trait"], r["ancestry"]) == ta)) for ta in inputs}
        by_off = {_ta_str(ta): (sum(1 for r in rem_off if (r["trait"], r["ancestry"]) == ta),
                                sum(1 for r in off if (r["trait"], r["ancestry"]) == ta)) for ta in inputs}
        out[cs] = {"r": len(rem), "R": len(cat_np), "r_in": len(touched), "I": len(inputs),
                   "r_ind": sum(r["class"] == "indel" for r in rem),
                   "r_rep": sum(r["class"] == "indel" and r["rep37"] == oe.TRUE for r in rem),
                   "v": v, "k": kk, "K": len(keys), "b": len({k for k, _ in cross}), "cross": cross,
                   "k1": k1, "k1_n": len(kp), "known": known, "c": len(contra), "u": len(unv), "D": D, "d": len(diff),
                   "diff": diff, "a": len(touched), "no_ref": nref, "m": len(changed),
                   "unchanged": sorted(set(ARM_REFERENCE) - set(changed)),
                   "r_pal_flag": len(flagged_pal), "R_pal": len(cat_p), "u_pal": len(unv_pal),
                   "r_pal": len(rem_pal_opt), "split": split, "k_pal": k_pal, "pal_noref": pal_noref,
                   "pal_by_input": by_in, "npal_var": npal_var,
                   "o": len(rem_off), "O": len(off), "o_pal": sum(r["class"] == "palindromic_SNV" for r in rem_off),
                   "off_by_input": by_off,
                   "R1": len(kp) > 0 and k1 == len(kp), "R3": not diff, "R4": not contra}
        if scope == "ancestry":
            out[cs]["ukb"] = {}
            for arm in ("A3_ukb", "A3_ukb_isect"):
                vs = {}
                for k in keys:
                    if k[0] == arm:
                        d = res["fk"][k]
                        for i in d["sets"]["keep"]:
                            vs[d["rows"][i]["rid"]] = d["rows"][i]
                X = list(vs.values())
                xr = [r for r in X if opt_removed(r, cand, scope)]
                out[cs]["ukb"][arm] = {"x": len(xr), "X": len(X), "y": sum(r["n_sources"] < 3 for r in xr),
                                       "z": sum(r["anc_match"] != "exact" for r in xr),
                                       "z_all": sum(r["anc_match"] != "exact" for r in X)}
    return out


def reference_checks(res):
    """Panel keys present in their arm table (1kg / AFR arms; STOP if not), afr661 vs AFR_AF at every panel SNV
    (STOP beyond 4-decimal rounding), eur489 vs EUR_AF (reported), ukb_neale coverage of the UKB arms' variant sets
    and agreement with EUR_AF on shared SNVs (median > 0.05 = STOP)."""
    from ta_r4 import paths

    out = {"missing": [], "afr661_bad": [], "afr661_d": [], "eur489_d": [], "ukb_d": [], "coverage": Counter()}
    for k, d in res["fk"].items():
        arm, t, anc, rs = k
        if ARM_REFERENCE[arm] == "ukb_neale":
            for i in d["sets"]["keep"]:
                out["coverage"][(arm, rs, d["rows"][i]["arm_ukb_neale"][0])] += 1
    seen = set()
    for k, d in res["fk"].items():
        arm, t, anc, rs = k
        ref = ARM_REFERENCE[arm]
        if ref == "ukb_neale" or (d["panel"], ref) in seen:
            continue
        seen.add((d["panel"], ref))
        tab = res["tables"][(ref, rs)]
        for c, p, a, b in res["prow"][d["panel"]]:
            if p is None:
                continue
            m, _ = ref_eaf((c, p, a, b), tab)
            if m == "none" or m == "ambiguous":
                out["missing"].append((d["panel"], c, p, a, b, m))
    # VCF comparisons
    vcf = res["vcf_af"]
    for (ref, rs), tab in res["tables"].items():
        fld = "AFR_AF" if ref.startswith("afr") else "EUR_AF"
        for key, af in tab.items():
            m, v = oe.onekg_eaf(key[2], key[3], vcf.get((fld, rs, key[1]), []))
            if m != "exact" or v is None:
                continue
            dlt = abs(af - v)
            if ref == "afr661":
                out["afr661_d"].append(dlt)
            elif ref == "eur489":
                out["eur489_d"].append(dlt)
            elif ref == "ukb_neale" and len(key[2]) == 1 and len(key[3]) == 1:
                out["ukb_d"].append(dlt)
    # afr661 at every panel SNV
    for k, d in res["fk"].items():
        if ARM_REFERENCE[k[0]] != "afr661":
            continue
        tab = res["tables"][("afr661", k[3])]
        for c, p, a, b in res["prow"][d["panel"]]:
            if p is None or len(a) != 1 or len(b) != 1:
                continue
            m, af = ref_eaf((c, p, a, b), tab)
            m2, v = oe.onekg_eaf(a, b, vcf.get(("AFR_AF", k[3], p), []))
            if af is None or v is None or m2 != "exact":
                out["afr661_bad"].append((k[3], c, p, a, b, "no_vcf_af" if v is None else m2))
                continue
            if abs(af - v) > 0.00005 + 1e-12:
                out["afr661_bad"].append((k[3], c, p, a, b, af, v))
    return out


def identity_checks(repo, results, eligibility_tsv, per_row_tsv, panel_keys_15_8f2_tsv, rec_15_8f2_txt):
    """{check name: [differences]} for the truth-8 identities; reference files by path (NCs give scratch copies)."""
    import re

    out = {}
    meas = [r for r in _read_tsv(eligibility_tsv) if r["method"] == "measured"]
    bad = []
    for m in meas:
        k = (m["arm"], m["trait"], m["ancestry"], m["region_safe"])
        s = results["fk"][k]["sets"]
        got = (s["n_pre_ld"], len(s["keep"]))
        want = (int(m["n_variants_pre_ld"]), int(m["n_variants"]))
        if got != want:
            bad.append(f"{':'.join(k)} reconstructed {got} measured {want}")
    out["measured_fit_keys"] = bad
    out["measured_fit_keys_n"] = [] if len(meas) == 83 else [f"{len(meas)} measured rows"]
    pr = _read_tsv(per_row_tsv)

    def k(r):
        return (r["region_safe"],) + norm_key(r["CHR"], r["POS"], r["REF_oriented"], r["ALT_oriented"])

    want_a = {k(r) for r in pr if r["verdict_with_1kg"] == "asthma_outlier"}
    got_a = {(r["region_safe"],) + r["key"] for r in results["rows"][("asthma", "EUR")]
             if r["in_catalog"] and r["e"] is not None and r["flags"]["C4"] is True}
    out["c4_asthma"] = [f"C4 only {x}" for x in sorted(got_a - want_a)] + [f"15.8f2 only {x}"
                                                                           for x in sorted(want_a - got_a)]
    join = {(r["region_safe"],) + r["key"] for r in results["rows"][("asthma", "EUR")]
            if r["in_catalog"] and r["e"] is not None}
    want_t = {k(r) for r in pr if r["verdict_with_1kg"] == "t2d_outlier"}
    got_t = {(r["region_safe"],) + r["key"] for r in results["rows"][("t2d", "EUR")]
             if r["flags"]["C4"] is True} & join
    out["c4_t2d"] = [f"C4 only {x}" for x in sorted(got_t - want_t)] + [f"15.8f2 only {x}"
                                                                        for x in sorted(want_t - got_t)]
    old = defaultdict(set)
    with open(panel_keys_15_8f2_tsv, newline="") as fh:
        rd = csv.reader(fh, delimiter="\t")
        next(rd)
        for pp, kk in rd:
            old[pp].add(kk)
    bad = []
    for pp, ks in old.items():
        new = {":".join(str(x) for x in t) for t in results["pidx"][pp]["keys"]}
        if new != ks:
            bad.append(f"{pp}: {len(new ^ ks)} keys differ")
    out["panel_keys_eur"] = bad
    base = [r for r in pr if r["class"] in ("SNV", "indel") and r["pattern_t2d"] == "complement"]
    kp = k_pairs(results)
    bad = []
    nk = {}
    for S in ("asthma", "t2d"):
        sel = [r for r in base if r["verdict_with_1kg"] == f"{S}_outlier" and int(r[f"n_prod_variant_sets_{S}"]) > 0]
        nk[S] = len(sel)
        for r in sel:
            n = sum(1 for x in kp if x[0] == S and x[1] == k(r) and x[3])
            if n != int(r[f"n_prod_variant_sets_{S}"]):
                bad.append(f"{S} {k(r)} reconstructed {n} 15.8f2 {r[f'n_prod_variant_sets_{S}']}")
    out["k_membership"] = bad
    txt = open(rec_15_8f2_txt).read()
    bad = []
    for S, nm in (("asthma", "the asthma file"), ("t2d", "the type 2 diabetes file")):
        m = re.search(re.escape(nm) + r" is the outlier with 1000 Genomes agreeing at [\d,]+ rows, ([\d,]+) of them", txt)
        if m is None or int(m.group(1).replace(",", "")) != nk[S]:
            bad.append(f"|K_{S}| {nk[S]} vs {None if m is None else m.group(1)}")
    out["k_counts"] = bad
    return out


def f2_recheck(res, per_row_tsv):
    """15.8f2 verdicts recomputed from this measurement's EAF maps (source names mapped back) for every per-row
    manifest row, and in_repeat_grch38 of the K rows: (n_rows, n_verdict_changed, n_k, n_k_repeat_changed)."""
    pr = _read_tsv(per_row_tsv)
    eur = [ta for ta in res["inputs"] if ta[1] == "EUR"]
    others = [o[0] for o in eur if o != ("asthma", "EUR")]
    mine = {(r["region_safe"],) + r["key"]: r for r in res["rows"][("asthma", "EUR")] if r["in_catalog"]}
    nv = nchg = nk = nkc = 0
    kset = set(res["f2"]["K_asthma"])
    for x in pr:
        k = (x["region_safe"],) + norm_key(x["CHR"], x["POS"], x["REF_oriented"], x["ALT_oriented"])
        r = mine.get(k)
        nv += 1
        if r is None:
            nchg += 1
            continue
        e = {"asthma": r["eafs"]["target"]}
        for i, o in enumerate(others):
            e[o] = r["eafs"][f"o{i}"]
        e["1kg"] = r["eafs"]["1kg"]
        if oe.verdict(e) != x["verdict"] or oe.verdict_with_1kg(e) != x["verdict_with_1kg"]:
            nchg += 1
        if k in kset:
            nk += 1
            nkc += r["rep38"] != x["in_repeat_grch38"] if x["class"] == "indel" else 0
    return nv, nchg, nk, nkc


# ---------------------------------------------------------------- renderers ----
def _f2_flags(res, r):
    f2 = res["f2"]
    k = (r["region_safe"],) + r["key"]
    if r["ancestry"] != "EUR" or r["trait"] not in ("asthma", "t2d"):
        return "false", "false", "false", "false"
    S = r["trait"]
    comp = k in f2["complement_t2d"]
    out = k in f2[f"{S}_outlier"]
    w1 = k in f2[f"{S}_outlier_with_1kg"]
    ink = k in f2[f"K_{S}"]
    return tuple("true" if x else "false" for x in (comp, out, w1, ink))


def render_removed(res):
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(REMOVED_COLUMNS)
    cover = defaultdict(lambda: [0, 0])
    for k, d in res["fk"].items():
        keep = set(d["sets"]["keep"])
        for i, r in enumerate(d["rows"]):
            cover[r["rid"]][0] += 1
            cover[r["rid"]][1] += i in keep
    for ta in res["inputs"]:
        for r in res["rows"][ta]:
            fl = {c: _flag(r["flags"].get(c)) if c in r["flags"] else "" for c in FLAG_COLUMNS}
            if not any(v == "true" for v in fl.values()):
                continue
            comp, out, w1, ink = _f2_flags(res, r)
            pal = r["class"] == "palindromic_SNV"
            w.writerow([r["trait"], r["ancestry"], r["region_safe"], r["CHR"], r["POS"], r["SNP_ID"], r["REF_oriented"],
                        r["ALT_oriented"], "true" if r["in_catalog"] else "false", r["group"], r["class"], r["rep37"],
                        r["rep38"], r["EAF"], _fmt(r["anc_ref"]), r["anc_match"]]
                       + [_fmt(r[f"arm_{x}"][1]) if f"arm_{x}" in r else "" for x in ALL_REFS]
                       + [r.get("raw_diff") or "", r.get("raw_flip") or "", r.get("chain", ""), r["n_sources"],
                          oe.verdict(r["eafs"]), oe.verdict_with_1kg(r["eafs"]),
                          "true" if contradicted(r["eafs"]) else "false"]
                       + [fl[c] for c in FLAG_COLUMNS]
                       + [comp, out, w1, ink, cover[r["rid"]][0], cover[r["rid"]][1],
                          "true" if r["n_sources"] < 3 else "false"]
                       + ([_flag(r["pal_amb"].get(x)) if (x == "anc" or f"arm_{x}" in r) else "" for x in
                           ("anc",) + ALL_REFS] if pal else [""] * 5))
    return buf.getvalue()


def _block(out, table, cand, scope, inp, rs, cls, stratum, values, items):
    items = list(items)
    cnt = Counter(items)
    for v in list(values) + sorted(set(cnt) - set(values)):
        out.append([table, cand, scope, inp, rs, cls, stratum, v, cnt.get(v, 0), len(items)])


def _hl(key, n, den):
    """A numerator / denominator pair as a block that sums to its denominator: counted + not_counted."""
    return [key + ["counted", n, den], key + ["not_counted", den - n, den]]


def render_crosstab(res, summ, refchk, addendum, trait_agnostic):
    out = []
    TFN = ("true", "false", "na")
    rows, inputs = res["rows"], res["inputs"]
    for cand, scope in CS:
        scopes = [(scope, None)]
        if scope == "arm":
            scopes += [(f"arm_{x}", x) for x in ALL_REFS]
        for sc, ref in scopes:
            for ta in inputs:
                if ref is not None and ref not in REFS[ta[1]]:
                    continue
                by = defaultdict(list)
                byo = defaultdict(list)
                for r in rows[ta]:
                    (by if r["in_catalog"] else byo)[(r["region_safe"], r["class"],
                                                      f"{r['group']}|{r['rep37'] or 'na'}")].append(r)
                for (rs, cls, st), rr in sorted(by.items()):
                    _block(out, "removed", cand, sc, _ta_str(ta), rs, cls, st, TFN,
                           (opt_flag(r, cand, scope if ref is None else "arm", ref) for r in rr))
                for (rs, cls, st), rr in sorted(byo.items()):
                    _block(out, "removed_off_catalog", cand, sc, _ta_str(ta), rs, cls, st, TFN,
                           ("true" if (opt_removed(r, cand, scope) if ref is None else
                                       removed_in_option(r, cand, "arm", ref)) else "false" for r in rr))
    # sensitivity
    for ta in inputs:
        cat = [r for r in rows[ta] if r["in_catalog"]]
        for cls in ("SNV", "indel", "palindromic_SNV"):
            rr = [r for r in cat if r["class"] == cls]
            for name in sorted({n for r in rr for n in r["flags"]
                                if "_tol_" in n or "_d_" in n}):
                cand = name[:2]
                _block(out, "removed_sensitivity", cand, name, _ta_str(ta), "all", cls, "all", TFN,
                       (_flag(r["flags"].get(name)) for r in rr))
    # palindrome rule split (C1 / C2)
    for cand, scope in CS[:4]:
        s = summ[(cand, scope)]
        n = sum(s["split"].values())
        for v in ("complementary", "maf", "c2_only", "both", "other"):
            out.append(["removed_palindromic", cand, scope, "all", "all", "palindromic_SNV", "split", v,
                        s["split"].get(v, 0), n])
        for inp, (a, b) in s["pal_by_input"].items():
            out.append(["removed_palindromic", cand, scope, inp, "all", "palindromic_SNV", "removed", "true", a, b])
            out.append(["removed_palindromic", cand, scope, inp, "all", "palindromic_SNV", "removed", "false", b - a, b])
    # GRCh37 addendum
    add_rows, dis, cnt = addendum
    for name in sorted({k[0] for k in cnt}):
        sub = [r for r in add_rows if r["manifest"] == name]
        for col in ("grch37_ref_match", "lift_changed_ref"):
            _block(out, "grch37_addendum", "-", "-", "asthma.EUR", name, "all", f"{col}|old",
                   (oe.TRUE, oe.FALSE, oe.UND), (r[f"{col}_old"] for r in sub))
            _block(out, "grch37_addendum", "-", "-", "asthma.EUR", name, "all", f"{col}|new",
                   (oe.TRUE, oe.FALSE, oe.UND), (r[f"{col}_new"] for r in sub))
        nd = sum(1 for x in dis if x[0] == name)
        dd = cnt[(name, "rows")] - cnt[(name, "undetermined")]
        out += _hl(["grch37_addendum", "-", "-", "asthma.EUR", name, "all", "vcf_decided_rows_disagreeing_hs37d5"], nd, dd)
    # in_repeat builds (asthma indels)
    for ta in (("asthma", "EUR"), ("asthma", "AFR")):
        ind = [r for r in rows[ta] if r["class"] == "indel"]
        _block(out, "in_repeat_builds", "-", "-", _ta_str(ta), "all", "indel", "grch37|grch38",
               [], (f"{r['rep37']}|{r['rep38']}" for r in ind))
    for ta in inputs:
        ind = [r for r in rows[ta] if r["class"] == "indel"]
        _block(out, "in_repeat_builds", "-", "-", _ta_str(ta), "all", "indel", "grch37", (oe.TRUE, oe.FALSE, oe.UND),
               (r["rep37"] for r in ind))
    # LD join dispositions per fit key
    for k, d in sorted(res["fk"].items()):
        s = d["sets"]
        st = "|".join(k)
        _block(out, "ld_join_disposition", "-", "-", f"{k[1]}.{k[2]}", k[3], "all", k[0],
               ("exact", "flipped", "dropped_palindromic", "dropped_mismatch", "dropped_ambiguous", "dropped_unusable",
                "non_overlap"), s["disp"])
        out.append(["ld_join_disposition", "-", "-", f"{k[1]}.{k[2]}", k[3], "all", f"{k[0]}|regime",
                    f"regime={s['regime']};fallbacks={','.join(s['fallbacks']) or 'none'}", 1, 1])
    # K two ways
    kp = k_pairs(res)
    for S in ("asthma", "t2d"):
        sub = [x for x in kp if x[0] == S]
        _block(out, "k_two_ways", "-", "-", f"{S}.EUR", "all", "all", "rule_15_8f2|real",
               [], (f"{'in' if x[3] else 'out'}|{'in' if x[4] else 'out'}" for x in sub))
        for x in sub:
            if x[3] != x[4]:
                out.append(["k_two_ways", "-", "-", f"{S}.EUR", x[1][0], "all", ":".join(map(str, x[1][1:])) + "|"
                            + x[2][0], f"rule_15_8f2={x[3]};real={x[4]}", 1, 1])
    # reference AF source and coverage
    for ta in inputs:
        cat = [r for r in rows[ta] if r["in_catalog"]]
        _block(out, "reference_af_source", "-", "ancestry", _ta_str(ta), "all", "all", f"vcf_{VCF_FIELD[ta[1]]}",
               ("exact", "swapped", "ambiguous", "none", "no_af"), (r["anc_match"] for r in cat))
        for ref in REFS[ta[1]]:
            arms_ = ",".join(a for a, x in ARM_REFERENCE.items() if x == ref)
            _block(out, "reference_af_source", "-", f"arm:{arms_}", _ta_str(ta), "all", "all", ref,
                   ("exact", "swapped", "swapped_multiallelic", "ambiguous", "none", "no_reference"),
                   (r[f"arm_{ref}"][0] for r in cat))
    for arm in ARM_REFERENCE:
        out.append(["reference_af_source", "-", "arm", arm, "all", "all", "source", ARM_REFERENCE[arm], 1, 1])
    # reference identity
    for name, ds in (("afr661_vs_AFR_AF", refchk["afr661_d"]), ("eur489_vs_EUR_AF", refchk["eur489_d"]),
                     ("ukb_neale_vs_EUR_AF_SNV", refchk["ukb_d"])):
        n = len(ds)
        for v, x in (("median_abs_delta", statistics.median(ds) if ds else None), ("max_abs_delta", max(ds) if ds else None)):
            out.append(["reference_identity", "-", "-", name, "all", "all", v, _fmt(x), n, n])
        for thr in (0.05, 0.1):
            c = sum(d > thr for d in ds)
            out.append(["reference_identity", "-", "-", name, "all", "all", f"abs_delta_gt_{thr}", "true", c, n])
            out.append(["reference_identity", "-", "-", name, "all", "all", f"abs_delta_gt_{thr}", "false", n - c, n])
    out.append(["reference_identity", "-", "-", "afr661_panel_snvs_beyond_rounding", "all", "all", "rows", "count",
                len(refchk["afr661_bad"]), len(refchk["afr661_bad"])])
    # reference coverage of the UKB arms' variant sets
    cov = refchk["coverage"]
    for arm in ("A3_ukb", "A3_ukb_isect"):
        for rs in sorted({k[1] for k in cov if k[0] == arm}):
            tot = sum(v for k, v in cov.items() if k[0] == arm and k[1] == rs)
            for m in ("exact", "swapped", "swapped_multiallelic", "ambiguous", "none"):
                out.append(["reference_coverage", "-", "arm", arm, rs, "all", "ukb_neale",
                            "missing" if m == "none" else m, cov.get((arm, rs, m), 0), tot])
    # applicability
    for ta in inputs:
        cat = [r for r in rows[ta] if r["in_catalog"]]
        _block(out, "applicability", "C3", "-", _ta_str(ta), "all", "all", "flag_present", ("true", "false"),
               ("true" if r.get("chain") == "exact" else "false" for r in cat))
        _block(out, "applicability", "C4", "-", _ta_str(ta), "all", "all", "ge3_sources", ("true", "false"),
               ("true" if r["n_sources"] >= 3 else "false" for r in cat))
    # per candidate summaries
    for cand, scope in CS:
        s = summ[(cand, scope)]
        f2 = res["f2"]
        for name in ("complement_t2d", "asthma_outlier", "t2d_outlier", "asthma_outlier_with_1kg",
                     "t2d_outlier_with_1kg"):
            S = "t2d" if name.startswith("t2d") else "asthma"
            rr = [r for r in rows[(S, "EUR")] if (r["region_safe"],) + r["key"] in f2[name] and r["in_catalog"]]
            _block(out, "overlap_15_8f2", cand, scope, f"{S}.EUR", "all", "all", name, ("true", "false"),
                   ("true" if opt_removed(r, cand, scope) else "false" for r in rr))
        out.append(["contradicted", cand, scope, "all", "all", "non_palindromic", "removed_in_production_variant_sets",
                    "contradicted", s["c"], s["c"]])
        out.append(["unverifiable", cand, scope, "all", "all", "non_palindromic", "removed", "lt3_sources", s["u"], s["r"]])
        out.append(["unverifiable", cand, scope, "all", "all", "non_palindromic", "removed", "ge3_sources",
                    s["r"] - s["u"], s["r"]])
        out.append(["arm_invariance", cand, scope, "all", "all", "all", "arm_pair_trait_region", "differ", s["d"], s["D"]])
        out.append(["arm_invariance", cand, scope, "all", "all", "all", "arm_pair_trait_region", "equal",
                    s["D"] - s["d"], s["D"]])
        for a1, a2, t, rs in s["diff"]:
            out.append(["arm_invariance", cand, scope, t, rs, "all", f"{a1}|{a2}", "differ", 1, 1])
        for S, kk, fk, rm in s["known"]:
            out.append(["known_rows", cand, scope, f"{S}.EUR", kk[0], "all", ":".join(map(str, kk[1:])) + "|" + fk[0],
                        "removed" if rm else "kept", 1, 1])
        for arm in ARM_REFERENCE:
            out.append(["arm_coverage", cand, scope, arm, "all", "all", "variant_input",
                        "unchanged" if arm in s["unchanged"] else "changed", 1, 1])
        if scope == "ancestry":
            for arm, u in s["ukb"].items():
                k0 = ["ukb_arm_ancestry_scope", cand, scope, arm, "all", "all"]
                out += _hl(k0 + ["variant_set_rows_removed"], u["x"], u["X"])
                out += _hl(k0 + ["variant_set_rows_no_exact_1kg_eur"], u["z_all"], u["X"])
                out += _hl(k0 + ["removed_unverifiable"], u["y"], u["x"])
                out += _hl(k0 + ["removed_no_exact_1kg_eur"], u["z"], u["x"])
    for cand, scope in CS:
        s = summ[(cand, scope)]
        pairs = sum(len(d["sets"]["keep"]) for d in res["fk"].values())
        H = [("removes_nonpal", s["r"], s["R"]), ("inputs_touched", s["r_in"], s["I"]), ("removed_indels", s["r_ind"], s["r"]),
             ("removed_indels_in_repeat", s["r_rep"], s["r_ind"]), ("fit_key_variant_pairs_removed", s["v"], pairs),
             ("fit_keys_with_removal", s["k"], s["K"]), ("fit_keys_crossing", s["b"], s["K"]),
             ("known_pairs_removed", s["k1"], s["k1_n"]), ("contradicted_removals", s["c"], max(s["r"], s["c"])),
             ("unverifiable_removals", s["u"], s["r"]), ("arm_pairs_differing", s["d"], s["D"]),
             ("inputs_acted_on", s["a"], s["I"]), ("no_reference_rows", s["no_ref"], s["R"]),
             ("arms_changed", s["m"], len(ARM_REFERENCE)), ("pal_flagged", s["r_pal_flag"], s["R_pal"]),
             ("pal_unverifiable", s["u_pal"], s["r_pal_flag"]), ("pal_removed_option", s["r_pal"], s["R_pal"]),
             ("pal_fit_keys_subset", s["k_pal"], s["K"]), ("pal_no_reference", s["pal_noref"], s["R_pal"]),
             ("offcat_removed", s["o"], s["O"]), ("offcat_removed_pal", s["o_pal"], s["o"])]
        for v in ("complementary", "maf", "c2_only", "both", "other"):
            H.append((f"pal_split_{v}", s["split"].get(v, 0), s["r_pal"]))
        for name, n, dnm in H:
            out += _hl(["headline", cand, scope, "all", "all", "all", name], n, dnm)
        for inp, (a1, b1) in s["pal_by_input"].items():
            out += _hl(["headline", cand, scope, inp, "all", "palindromic_SNV", "pal_removed_option_by_input"], a1, b1)
        for inp, (a1, b1) in s["off_by_input"].items():
            out += _hl(["headline", cand, scope, inp, "all", "all", "offcat_removed_by_input"], a1, b1)
        for arm in s["unchanged"]:
            out += _hl(["headline", cand, scope, arm, "all", "all", "arm_unchanged"], 1, 1)
        if scope == "ancestry":
            for arm, u in s["ukb"].items():
                out += _hl(["headline", cand, scope, arm, "all", "all", "ukb_variant_set_removed"], u["x"], u["X"])
                out += _hl(["headline", cand, scope, arm, "all", "all", "ukb_removed_unverifiable"], u["y"], u["x"])
                out += _hl(["headline", cand, scope, arm, "all", "all", "ukb_removed_no_exact_1kg"], u["z"], u["x"])
                out += _hl(["headline", cand, scope, arm, "all", "all", "ukb_variant_set_no_exact_1kg"], u["z_all"], u["X"])
    nv, nchg, nk, nkc = res["f2_recheck"]
    out += _hl(["f2_recheck", "-", "-", "asthma.EUR", "all", "all", "per_row_verdicts_changed"], nchg, nv)
    out += _hl(["f2_recheck", "-", "-", "asthma.EUR", "all", "all", "k_rows_in_repeat_grch38_changed"], nkc, nk)
    for ta, ok in trait_agnostic.items():
        out.append(["trait_agnostic", "-", "-", ta, "all", "all", "permutation_7_labels", "byte_identical" if ok else
                    "differs", 1, 1])
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(CROSSTAB_COLUMNS)
    for r in out:
        assert int(r[8]) <= int(r[9]), r
        w.writerow(r)
    return buf.getvalue()


def render_fit_keys(res):
    buf = io.StringIO(newline="")
    w = csv.writer(buf, delimiter="\t", lineterminator="\n")
    w.writerow(FIT_KEYS_COLUMNS)
    for k in res["keys"]:
        d = res["fk"][k]
        m = d["measured"]
        s0 = d["sets"]
        mm = m is not None and m["method"] == "measured"
        for cand, scope in CS:
            a = res["after"][(k, cand, scope)]
            ref = {"C1": None, "C2": None, "C3": "gbmi_is_diff_AF_gnomAD", "C4": "c4_sources_with_1kg", "C5": "-"}[cand]
            if cand in ("C1", "C2"):
                ref = a["ref"] if scope == "arm" else f"1kg_{VCF_FIELD[k[2]]}"
            row = [*k, cand, scope, ref, s0["n_pre_ld"], len(s0["keep"]), a["n_subset_removed"], a["n_var_removed"],
                   a["s1"]["n_pre_ld"], len(a["s1"]["keep"]), m["n_variants_pre_ld"] if mm else "",
                   m["n_variants"] if mm else ""]
            for b in ("eligible", "no_variants", "overlap_ok", "coverage_ok", "min_use_ok"):
                row += [str(a["b0"][b]).lower(), str(a["b1"][b]).lower()]
            row += [a["n_subset_removed_pal"], a["n_var_removed_pal"], ";".join(a["crosses"])]
            w.writerow(row)
    return buf.getvalue()


def trait_agnostic_check(res):
    """Each input's rows re-labelled as every other (trait, ancestry): removal sets byte-identical."""
    out = {}
    labels = [(t, a) for t, a, _ in so.CATALOG_SOURCES]
    for ta in res["inputs"]:
        base = removal_sets(res["rows"][ta], *ta)
        out[_ta_str(ta)] = all(removal_sets(res["rows"][ta], *lb) == base for lb in labels if lb != ta)
    return out


def candidate_manifests(repo, tabix, vcf_dir, ref_dir, fasta, samtools, panel_keys_tsv, *, fasta38, chains, per_row_tsv,
                        eligibility_tsv):
    """(removed, crosstab, fit_keys, addendum) manifest texts, plus the results for identity_checks."""
    res = measure(repo, tabix, vcf_dir, ref_dir, fasta, fasta38, samtools, panel_keys_tsv, chains, per_row_tsv,
                  eligibility_tsv)
    res["prow"] = read_panel_rows(panel_keys_tsv)
    vcf_af = {}
    W = {w[0]: w for w in res["windows"]}
    done = set()
    for (ref, rs) in res["tables"]:
        fld = "AFR_AF" if ref.startswith("afr") else "EUR_AF"
        if (fld, rs) in done:
            continue
        done.add((fld, rs))
        _, c, s, e = W[rs]
        for p, recs in vcf_pop_af_window(os.path.join(repo, vcf_dir), tabix, c, s, e, fld).items():
            vcf_af[(fld, rs, p)] = recs
    res["vcf_af"] = vcf_af
    refchk = reference_checks(res)
    summ = summarise(res)
    addendum = grch37_addendum(repo, fasta, samtools)
    ta_chk = trait_agnostic_check(res)
    res["f2_recheck"] = f2_recheck(res, per_row_tsv)
    res.update({"summary": summ, "refchk": refchk, "addendum": addendum, "trait_agnostic": ta_chk})
    return (render_removed(res), render_crosstab(res, summ, refchk, addendum, ta_chk), render_fit_keys(res),
            render_addendum(addendum[0]), res)


def build_reference_tables(repo, out_dir, plink, tabix, bgzip, neale_path, *, bfile_prefix, vcf_dir, samples):
    """Arm reference tables for the fit-key regions into out_dir/<ref>/: eur489 = plink --bfile <prefix>.<chr>
    --chr --from-bp --to-bp --keep-allele-order --freq counts --make-just-bim (the r4_panel_eur_1kg window);
    afr661 / afr504 = tabix -h window VCF -> plink --vcf with the r4_panel_afr_1kg flags minus --maf 0.01 and the
    range extract; ukb_neale = neale_freq_table over the EUR fit-key windows, one table per region. Returns
    [(path, producing command)]; plink .log / .nosex are removed."""
    import tempfile

    from ta_r4 import measure_fit_eligibility as mfe

    W = {w[0]: w for w in so.windows(repo)}
    keys = mfe.fit_keys(repo)
    reg = {a: sorted({k[3] for k in keys if k[2] == a}) for a in ("EUR", "AFR")}
    for d in ("eur489", "afr661", "afr504", "ukb_neale"):
        os.makedirs(os.path.join(out_dir, d), exist_ok=False)
    out = []

    def run(cmd, prefix, shown):
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=repo)
        if r.returncode:
            raise RuntimeError(f"plink rc {r.returncode}: {cmd}\n{r.stdout[-1000:]}")
        for ext in (".log", ".nosex"):
            if os.path.exists(prefix + ext):
                os.remove(prefix + ext)
        out.extend((prefix + ext, shown) for ext in (".frq.counts", ".bim"))

    for rs in reg["EUR"]:
        _, c, s, e = W[rs]
        pre = os.path.join(out_dir, "eur489", rs)
        cmd = [plink, "--bfile", f"{bfile_prefix}.{c}", "--chr", c, "--from-bp", str(s), "--to-bp", str(e),
               "--keep-allele-order", "--freq", "counts", "--make-just-bim", "--out", pre]
        run(cmd, pre, " ".join(["plink"] + cmd[1:-1] + ["<out>"]))
    for ref in ("afr661", "afr504"):
        for rs in reg["AFR"]:
            _, c, s, e = W[rs]
            pre = os.path.join(out_dir, ref, rs)
            with tempfile.TemporaryDirectory() as td:
                tv = os.path.join(td, "w.vcf.gz")
                with open(tv, "wb") as fh:
                    p1 = subprocess.Popen([tabix, "-h", os.path.join(repo, vcf_dir, f"chr{c}.vcf.gz"), f"{c}:{s}-{e}"],
                                          stdout=subprocess.PIPE)
                    p2 = subprocess.run([bgzip, "-c"], stdin=p1.stdout, stdout=fh)
                    p1.wait()
                    if p1.returncode or p2.returncode:
                        raise RuntimeError(f"tabix / bgzip failed for {rs}")
                cmd = [plink, "--vcf", tv, "--keep", samples[ref], "--chr", c, "--from-bp", str(s), "--to-bp", str(e),
                       "--snps-only", "just-acgt", "--biallelic-only", "strict", "--set-missing-var-ids", "@:#:$1:$2",
                       "--keep-allele-order", "--freq", "counts", "--make-just-bim", "--out", pre]
                shown = (f"tabix -h {vcf_dir}/chr{c}.vcf.gz {c}:{s}-{e} | bgzip -c > <tmp>.vcf.gz; "
                         + " ".join(["plink", "--vcf", "<tmp>.vcf.gz"] + cmd[3:-1] + ["<out>"]))
                run(cmd, pre, shown)
    t = neale_freq_table(os.path.join(repo, neale_path), [W[rs] for rs in reg["EUR"]])
    for rs in reg["EUR"]:
        _, c, s, e = W[rs]
        p = os.path.join(out_dir, "ukb_neale", f"{rs}.tsv")
        with open(p, "w") as fh:
            fh.write(render_neale_region(t, c, s, e))
        out.append((p, f"neale_freq_table({neale_path}, EUR fit-key windows) -> render_neale_region({c}:{s}-{e})"))
    return out, dict(t.counts), len(t.dups)
