"""DRAFT (c)/(e) allele-frequency finding, correction (C4) and kriging post-lock diagnostic: every number of the four
passages Carter approved at Q-158DISC is re-derived from the committed manifests (W3f 15.8g; Carter Q-158QC C4,
Q-158DISC; DEC-2026-11-29-ta-r4-draft-eaf-qc-and-kriging-wording)."""
from __future__ import annotations

import collections
import csv
import re

import yaml

from .conftest import MAN_DIR, REPO_ROOT
from .test_sumstats_orient_draft import INPUTS

from ta_r4 import orientation_eaf as oe, paths  # noqa: E402

DRAFT = REPO_ROOT / ".planning/amendments/osf-amendment-r4-DRAFT.md"
RULE = REPO_ROOT / "config/ta_r4/eaf_qc_rule.yaml"
F2_ROW = MAN_DIR / "sumstats_r4_orientation_eaf_asthma_eur_complement.tsv"
F2_TAB = MAN_DIR / "sumstats_r4_orientation_eaf_asthma_eur_complement_crosstab.tsv"
F3_REM = MAN_DIR / "eaf_qc_candidates_removed.tsv"
F3_TAB = MAN_DIR / "eaf_qc_candidates_crosstab.tsv"
F3_FK = MAN_DIR / "eaf_qc_candidates_fit_keys.tsv"
APPLIED = MAN_DIR / "eaf_qc_applied.tsv"
ELIGQ = MAN_DIR / "w3f_fit_eligibility_eafqc.tsv"
ELIG = MAN_DIR / "w3f_fit_eligibility.tsv"
LDB = MAN_DIR / "eaf_qc_ld_bounds.tsv"
PINS = MAN_DIR / "sumstats_r4_sha256.tsv"

ANCHOR = "so no catalog or panel changed."
OPEN1 = "Allele-frequency check: of the"
NUM = r"(\d[\d,]*)"
FINDING = re.compile(
    r"Allele-frequency check: of the @ asthma EUR rows that share an oriented allele key with a type 2 diabetes EUR "
    r"row, @ have complementary effect-allele frequencies \(the two sum to within (0\.\d+) of 1 and differ by more "
    r"than (0\.\d+)\); at the @ of them with at least three frequency sources \(the other EUR inputs and 1000 Genomes "
    r"Phase 3 EUR, 503 samples\), the asthma value is the outlier at @ and the type 2 diabetes value at @ \(@ and @ "
    r"where 1000 Genomes agrees with the others\), and each of the @ asthma values equals the GBMI release file\."
    .replace("@", NUM))
CORRECTION = re.compile((
    r"Before fitting, one rule is applied to the 8 summary-statistics inputs: a row is removed where, with at least "
    r"three frequency sources at the same allele key \(the other inputs of the same ancestry and 1000 Genomes\), its "
    r"EAF is complementary to every other source and those agree within an allele-frequency difference of " +
    re.escape(str(oe.COMPLEMENT_TOL)) + r", 1000 Genomes among them\. In the @ region windows it removes @ of the @ "
    r"rows present in the variant catalog \(per input, of its rows present in the catalog: " + ", ".join(re.escape(lab) + " @ of @" for _, _, lab in INPUTS) +
    r"; A/T and C/G SNVs are not filtered by this rule; @ of them outside the variant catalog\), changing @ \(fit, "
    r"variant\) pairs in @ of @ production fits; no fit's eligibility under the 16,000-variant cap or its LD-overlap "
    r"bounds changes; variant catalogs and LD panels are unchanged\.").replace("@", NUM))
SCOPE = ("The production fits, colocalizations and QTL_A3 / QTL_A2 read the filtered inputs; QTL_legacy and the "
         "earlier-pipeline (legacy) route read the unfiltered files, so E7 and every comparison of earlier-pipeline "
         "with current results include these removals as an additional source of difference.")
CLOSING = ("Frequency agreement does not show which allele BETA refers to; the check is a frequency check. The pre-lock "
           "pilot fits (Purpose) were run before this check and are not re-run.")
E5 = ("E5: `estimate_s_rss` λ̂ (continuous; no cut-off) and kriging outlier counts (logLR > 2 and |z| > 2) per A3 and "
      "A3-UKB fit.")
KRIGING = ("After the lock, the per-fit `kriging_rss` result is also reported for every production fit (variants with "
           "logLR > 2 and |z| > 2, by allele key, with their count over the fit's variants) as a diagnostic of allele "
           "and LD mismatch in the summary statistics; it is never used to remove variants or to change a fit.")
FILTERED_LEAD = ("Production jobs read, and verify by sha256 in every production job, copies of these files written in "
                 "the variant catalog's allele orientation (below) and then filtered by the allele-frequency rule "
                 "(below): ")
BEFORE_LEAD = "; the oriented copies before the filter: "


def _rows(p):
    with open(p, newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def _joined():
    """The DRAFT with hard wraps joined by single spaces (paragraphs separated by blank lines)."""
    paras = re.split(r"\n\s*\n", DRAFT.read_text())
    return "\n\n".join(" ".join(ln.strip() for ln in p.splitlines()) for p in paras)


def _int(s):
    return int(s.replace(",", ""))


def _derived():
    """Every number of passages 1-3, from the manifests (15.8f2 finding; 15.8f3 / 15.8f4 correction)."""
    nonpal = ("SNV", "indel")
    tab2 = [x for x in _rows(F2_TAB) if x["table"] == "pattern" and x["reference"] == "t2d" and x["stratum"] == "all"
            and x["class"] in nonpal]
    r2 = [x for x in _rows(F2_ROW) if x["pattern_t2d"] == "complement" and x["class"] in nonpal]
    assert len(r2) == sum(int(x["n"]) for x in tab2 if x["value"] == "complement")
    ge3 = [x for x in r2 if int(x["n_sources"]) >= 3]
    v = collections.Counter(x["verdict"] for x in ge3)
    v1 = collections.Counter(x["verdict_with_1kg"] for x in ge3)
    ao = [x for x in ge3 if x["verdict"] == "asthma_outlier"]
    assert ao and all(x["raw_match"] == "exact" for x in ao), "an asthma-outlier value is not in the GBMI release file"
    finding = [sum(int(x["n"]) for x in tab2 if x["value"] != "unavailable"), len(r2), len(ge3), v["asthma_outlier"],
               v["t2d_outlier"], v1["asthma_outlier"], v1["t2d_outlier"], v["asthma_outlier"]]

    rule = yaml.safe_load(RULE.read_text())
    assert rule["candidate"] == "C4" and rule["palindromes"] == "keep"
    app = {(x["trait"], x["ancestry"]): x for x in _rows(APPLIED)}
    tab3 = [x for x in _rows(F3_TAB) if x["table"] == "removed" and x["candidate"] == "C4" and x["value"] == "true"]
    big_r = collections.Counter()
    for x in tab3:
        big_r[tuple(x["input"].split("."))] += int(x["denominator"])
    keys = [(t, a) for t, a, _ in INPUTS]
    small_r = {k: int(app[k]["n_removed"]) for k in keys}
    for k in keys:
        assert small_r[k] == int(app[k]["n_lines_src"]) - int(app[k]["n_lines_out"]), k
    rem = [x for x in _rows(F3_REM) if x["C4"] == "true" and x["class"] != "palindromic_SNV"]
    assert sum(small_r.values()) == len(rem)
    fk = [x for x in _rows(F3_FK) if x["candidate"] == "C4"]
    eq = {(x["arm"], x["trait"], x["ancestry"], x["region_safe"]): x["eligible"] for x in _rows(ELIGQ)}
    eo = {(x["arm"], x["trait"], x["ancestry"], x["region_safe"]): x["eligible"] for x in _rows(ELIG)}
    assert set(eq) == set(eo) and all(eq[k] == eo[k] for k in eq), "eligibility changed: the passage says it does not"
    assert not [x for x in _rows(LDB) if x["side"] == "after"
                and x["observed_crossing"] not in ("false", "listed_not_observed")], "a min-LD crossing exists"
    correction = [len({x["region_safe"] for x in tab3}), len(rem), sum(big_r.values())]
    for k in keys:
        correction += [small_r[k], big_r[k]]
    correction += [sum(x["in_catalog"] != "true" for x in rem), sum(int(x["n_var_removed"]) for x in fk),
                   sum(int(x["n_var_removed"]) > 0 for x in fk), len(fk)]
    return finding, correction


def test_draft_eaf_qc_disclosure_matches_the_manifests():
    d = _joined()
    # passage 1: placed directly after the (c) anchor, exactly once
    assert d.count(OPEN1) == 1, f"{OPEN1!r} count {d.count(OPEN1)}"
    assert d.count(ANCHOR) == 1 and d.count(f"{ANCHOR} {OPEN1}") == 1, "passage 1 is not directly after the anchor"
    p1 = d[d.index(OPEN1):]
    m1 = FINDING.match(p1)
    assert m1, "finding sentence does not match the template"
    assert float(m1.group(3)) == oe.COMPLEMENT_TOL and float(m1.group(4)) == oe.DELTA_MIN
    got_f = [_int(g) for i, g in enumerate(m1.groups()) if i not in (2, 3)]
    rest = p1[m1.end():]
    assert rest.startswith(" ")
    m2 = CORRECTION.match(rest[1:])
    assert m2, "correction sentence does not match the C4 template"
    got_c = [_int(g) for g in m2.groups()]
    want_f, want_c = _derived()
    assert got_f == want_f, (got_f, want_f)
    assert got_c == want_c, (got_c, want_c)
    # every printed numerator <= its denominator
    n_join, n_c, n_3, n_ao, n_to, n_ao1, n_to1, _ = got_f
    assert n_ao1 <= n_ao <= n_3 <= n_c <= n_join and n_to1 <= n_to <= n_3 and n_ao + n_to <= n_3
    _, r, big, *pairs = got_c
    per, (r_abs, _v, k_fits, k_all) = pairs[:16], pairs[16:]
    assert r <= big and r_abs <= r and k_fits <= k_all
    assert all(per[i] <= per[i + 1] for i in range(0, 16, 2))
    assert sum(per[0::2]) == r and sum(per[1::2]) == big
    tail = rest[1 + m2.end():]
    assert tail.startswith(f" {SCOPE} {CLOSING}"), "scope / closing sentences missing after the correction"
    # C4 carries no cited value: no "(cited, not measured)" label in any inserted passage
    whole1 = p1[:m1.end()] + rest[:1 + m2.end()] + f" {SCOPE} {CLOSING}"
    assert "cited, not measured" not in whole1
    assert d.count(whole1) == 1
    # passage 4: after the E5 sentence, exactly once
    assert d.count(KRIGING) == 1 and d.count(f"{E5} {KRIGING}") == 1, "passage 4 is not once, after the E5 sentence"
    assert "cited, not measured" not in KRIGING
    # C1-C4: the filtered copies, each filtered sha256 once in the filtered list, oriented ones once in the before list
    assert d.count("frequency-filtered copies") == 1
    pins = {x["path"]: x["sha256"] for x in _rows(PINS)}
    flt = "; ".join(f"{lab} `{pins[paths.sumstats_path(t, a, 'A3_1kg' if a == 'EUR' else 'AFR661_A3')]}`"
                    for t, a, lab in INPUTS)
    ori = "; ".join(f"{lab} `{pins[paths.oriented_sumstats_path(t, a)]}`" for t, a, lab in INPUTS)
    assert d.count(f"{FILTERED_LEAD}{flt}{BEFORE_LEAD}{ori}.") == 1, "passage 2's input list differs"
    for t, a, _ in INPUTS:
        fs = pins[paths.sumstats_path(t, a, "A3_1kg" if a == "EUR" else "AFR661_A3")]
        os_ = pins[paths.oriented_sumstats_path(t, a)]
        assert ".r4_eafqc." in paths.sumstats_path(t, a, "A3_1kg" if a == "EUR" else "AFR661_A3")
        assert flt.count(fs) == 1 and ori.count(os_) == 1
        # an input the rule leaves unchanged has filtered sha256 == oriented sha256 and is listed in both lists
        assert d.count(fs) == (1 if fs != os_ else 2), (t, a)
        assert (fs == os_) == (small_r_of(t, a) == 0), (t, a)
    assert "No allele-frequency filter is applied" not in d


def small_r_of(t, a):
    return int({(x["trait"], x["ancestry"]): x for x in _rows(APPLIED)}[(t, a)]["n_removed"])
