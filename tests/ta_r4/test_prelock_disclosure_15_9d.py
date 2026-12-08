"""W3f 15.9d (Q-159DWORD): the eight DRAFT passages Carter approved as written — disclosures D1, D2, D3, D4, D6 and
the code changes F1, F2, F3 — are in place once, each right after its anchor, and what each states equals code
behaviour (DEC-2026-12-08-ta-r4-draft-15-9d-wording).

Passage and anchor texts are pinned by sha256 (the audited package's word_15_9d.sha256 values). Behaviour is observed
on fixtures, never by source grep: D1 the n handed to susieR's susie_rss (captured by an override around the current
run_susie_rss.R on a toy region); D2 simulate_coloc_r4.R choose_causal / qualifying_pairs on seeded fixtures; D3
estimands.e8_simulation_rates' groups; D4 estimands.e7_frozen_vs_fixed flipped_share_region on a two-fit fixture; D6
estimands.region_signflip; F1 retained_fit_cs_matrix and the sweep / L saturation of a fit that keeps the third ladder
step; F2 run_qtl_group_r4 input_manifests / panel_inputs, commands.coloc_verify_command / sim_verify_command and
verify_inputs; F3 job_guard.done's record. eps, the sweep and L come from config/susie_policy.yaml. The F1 passage prints
no count from manifests/l_saturation_matrix_measurement.tsv (Q-159DF1 = re-run later, no pre-lock F1 sentence).
"""
from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
from pathlib import Path

import pandas as pd
import pytest
import yaml

from .conftest import REPO_ROOT
from .fixtures import cs_matrix as CM
from .test_eaf_qc_disclosure import _joined
from .test_job_guard_done_record import _done, _guard, _outs, locked  # noqa: F401  (fixture)
from .test_simulation_harness import r_json

from ta_r4 import commands, estimands, paths, verify_inputs  # noqa: E402
from ta_r4 import run_qtl_group_r4 as G  # noqa: E402
from ta_r4.commands import A1_FIT_ARMS  # noqa: E402

POLICY = yaml.safe_load((REPO_ROOT / "config/susie_policy.yaml").read_text())["susie"]
SIM = yaml.safe_load((REPO_ROOT / "config/ta_r4/simulation.yaml").read_text())
SUSIE_R = REPO_ROOT / "src/legacy/region_analysis/scripts/run_susie_rss.R"

#: the approved passages (Q-159DWORD) and their DRAFT anchors, as audited (round 3 APPROVE AS WRITTEN)
PASSAGES = {
    'd1': "Each GWAS fit gives susieR's `susie_rss` the sample size n = the arithmetic mean of the summary statistics' N over the trait's variants after restriction to the panel (missing N ignored); when that mean is not finite, no n is given, and susieR then assumes a large n and small effects.",
    'f1': "For L saturation and the min_abs_corr sweep (0.1/0.5/0.9), purity is computed on the correlation matrix the retained fit used: R, or the identity matrix for a fit refitted with R = I; when the retained fit is the third ladder step's (status `converged_regularized`, or `non_converged` whenever the third step returned a fit, which a non-converged fit then keeps), that matrix plus εI (ε = 1×10⁻⁴), rescaled to unit diagonal as susieR rescales it for that fit's own credible sets. A recount that fails is reported as 0 sets at that threshold, or, for L saturation, as not saturated. The reported credible sets are the retained fit's own sets.",
    'd4': "On the fine-mapping side the exact and flipped counts are each summed over the region's A3 fits of that ancestry (`A3_1kg` for EUR, `AFR661_A3` for AFR; one per trait), a missing count adding 0, before the share is taken, so each fit weighs by its number of exact and flipped variants; a region with no counts has no share.",
    'd2': "In each replicate, after its seed is set, the H4 causal variant is drawn uniformly from the window's variants (the same variant for both traits), and the H3 pair is drawn uniformly from the ordered pairs of distinct window variants (first trait's, second trait's) whose r² under the fitting panel lies in the scenario's interval, bounds included.",
    'd3': 'Each share and its Wilson interval pool regions: they are computed over the replicates with a region statistic S of one arm, method, scenario (each H3 r² interval a separate scenario) and generation panel, taken together across the 10 regions, so each region contributes in proportion to its such replicates in that group.',
    'd6': "The p-value assumes that, without a systematic difference between the arms, the regions' d_r are independent and each symmetric about zero.",
    'f2': "Each job that runs QTL rows verifies the sha256 of its region's LD panel (for QTL_legacy, the earlier-pipeline reproduction's panel) before any row runs, each simulation job that of its fitting and generation panels, and each production colocalization job that reads an LD panel (`coloc.susie` and A1 on matched variants) that of the panel, each against the committed panel manifests; a mismatch or an unlisted panel fails the job. When neither fit exited early, a `coloc.susie` or matched-A1 job also fails unless the panel is the one each fit's output records and its sha256 equals the one in each fit's LD receipt, written by the fit job; a pair with an early-exit fit is recorded as method `none` without that receipt check.",
    'f3': "Every job whose results final aggregation reads ends, only after its command succeeds, by writing a done record: status `success`, the lock commit (`lock_sha`; empty for a reproduction job run without a lock record), the commit (`exec_sha`; for a production job, the commit it ran at, for a reproduction job, the commit when the record is written), and the path, sha256 and size of each output; a production job writes it only if the lock gate still passes and the lock and commit are still those in its job record, whose sha256 it also records. Final aggregation (outside its test-fixture mode, which only lists these problems) writes no table unless every done record can be read and every result file it reads is listed, with its current sha256, in a done record with status `success` from a job of its stage: for a production result, a production job's record naming the current lock commit, run at that commit or a later one, whose job record is unchanged; for QTL_legacy's results, written by reproduction jobs that run without the lock gate, a reproduction job's record, with no condition on the lock, the commit or a job record. Job and done records are named by Slurm job ID and job label (rule and wildcards), and production submits each job as its own Slurm job; where two jobs with one label share a job ID, the later record replaces the earlier, and final aggregation refuses any result of the earlier job that no remaining record lists with its current sha256.",
}
ANCHORS = {
    'd1': 'a three-step ladder (max_iter 100; retry at max_iter 200, which current code honours; then ridge-regularized R with ε = 1×10⁻⁴), fits still non-converged retained and flagged, min_abs_corr 0.5 (sweep 0.1/0.5/0.9 reported); set purity is computed over all pairs of set members, for GWAS and QTL fits and in the simulation (susieR otherwise uses a random 100-member subsample for sets larger than 100), estimate_residual_variance at the susieR 0.14.2 default (FALSE).',
    'f1': "Each GWAS fit gives susieR's `susie_rss` the sample size n = the arithmetic mean of the summary statistics' N over the trait's variants after restriction to the panel (missing N ignored); when that mean is not finite, no n is given, and susieR then assumes a large n and small effects.",
    'd4': 'flipped share = flipped / (exact + flipped) per region on the fine-mapping side and per A3 QTL row output on the QTL side.',
    'd2': 'H0 (no causal variant), H4 (one shared causal variant) and H3 (distinct causal variants with r² in [0.25, 0.35], [0.55, 0.65] or [0.85, 0.95] under the fitting panel).',
    'd3': 'share of replicates with S ≥ 0.8 per arm, method, scenario and generation panel (false-H4 under H0/H3, true-H4 under H4), with Wilson 95% intervals; `coloc_susie` and `fallback_abf` replicates are never pooled, and `none` replicates are counted without a rate.',
    'd6': 'The direction category (named `mcnemar` in the rules) is decided by the exact region-level sign-flip test in the block above, not by the row-level McNemar test: d_r = b_r − c_r per region on the both-have-CS subset, T = Σ d_r, and the two-sided p over all 2^k sign assignments of the k regions with d_r ≠ 0 (exact for k ≤ 20; above that, 10,000 Monte Carlo draws with seed 20261021 and p = (1 + count) / (B + 1)), at alpha = 0.025.',
    'f2': 'every production fit, colocalization and QTL job verifies the sha256 of those copies, the variant catalogs and the harmonized QTL files it reads; a mismatch or an unlisted input fails the job): asthma EUR, GBMI 2021, lifted to GRCh37 (below), `49edfc54ce3416844c855763ce710d1fd0171da2e9da6722a9fa09d0eb0c7e2b`; asthma AFR, GBMI 2021, lifted likewise, `8828df143702bc6128cf7872ba789fe76626dbe63344660bd84eb78a91c0c0c0`; BMI EUR, Yengo 2018, `c914e16b6b4e3264993c39db141090856e7e7fcdd1cad69405b04a2384acd9a0`; hypertension EUR, Evangelou 2018 systolic blood pressure, `a740bb261b58cbb9f284139dd0012cb7fc01df24095e9a14833118fac6eba78f`; stroke EUR, METASTROKE (Traylor 2012), `4dafe6152375b57e9b82033e92a3327df8a39f08fcea5dd3c86fda67394c3cd9`; stroke AFR, GIGASTROKE AFR GCST90104553 (small vessel stroke), `bf08ef2831b03a160857ef420ea448eeb38fac94a68b74359840d28e5d070384`; type 2 diabetes EUR, DIAMANTE 2022, `7cf7723ae0a6e6d05780d76ad53f922ec3a130c47ea38db26b1001911d6e4e8f`; type 2 diabetes AFR, T2DGGI (Suzuki 2024, effective N), `23347618a0cb31bd995aa49155ec933b276544e12f71e76279a66493eeb0470c`.',
    'f3': 'Production-arm fits run only after the lock, through the lock gate described in the status paragraph above.',
}
PASSAGE_SHA256 = {
    'd1': '1081dc4cffd3e7f12913380d14dc5ff121a485d9be950663544ff62ee4a62c19',
    'f1': '029fffcba217fbe1050a4a9a301844ea04a737dd24bb57bec12ebffbefa208f0',
    'd4': '00f7fca11616b484f7f5a47164f43f68ab62a6e9e266981dc91f5a1f5c774c99',
    'd2': '8454b2d85048e954efb43b8a2da0519b8109e055f33b4b683b00dbf01f6ce23f',
    'd3': 'a6cbdf473bafa30511a41f706ec757fcdeecb60275c1b4e5c978530e13f0aff0',
    'd6': 'f7b0e7c5884272bfa32eb22c0c972302890d48cf2a7c07ba87d89e4033fb582c',
    'f2': '662b2495dd7734f0eb4c9f73d7289d4cad53fb98fbbe3bac03dcd6171e0a1f05',
    'f3': 'd6439399488b7fc0f4c9b6d431d5f4d79e5f71acb614f4bd6f17f757baaa2dd4',
}
ANCHOR_SHA256 = {
    'd1': 'e2d1793eacbb1c76c002d827593174badc19cdb9b241ad6a3a078dfa30a71d0a',
    'f1': '1081dc4cffd3e7f12913380d14dc5ff121a485d9be950663544ff62ee4a62c19',
    'd4': 'ef772de1b6d34c02082214af501ef41a806f48a88e253e21b8c50814af02cb2d',
    'd2': '3ace1f9232c3f88ce21da5c5e346f7c5bfe384ae1f5294b8fecc6947dc960653',
    'd3': '21715e0c13f3340eb5b06d7ef3435cea9a6857ce7b789e35352933bbf61c0e97',
    'd6': '45f590d558d9be93aeeaf92da7d711c895e32c527ccfaacfdc63f6fc011a0e8e',
    'f2': '4b94225daa1e5ef957aad677db68c463671c746b988fab63b249a33b467fc31a',
    'f3': 'b82c0121cc68e1d8830a4f35869e0bffdc2e514b5e39237063adfab42ea0ec33',
}

#: insertion order (f1 follows d1: its anchor is the d1 passage)
ORDER = ("d1", "f1", "d4", "d2", "d3", "d6", "f2", "f3")


def _h(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def _flat(s):
    return " ".join(ln.strip() for ln in s.splitlines())


SUP = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def _eps_text(e):
    m, x = f"{e:.0e}".split("e")
    return f"{m}×10⁻{str(int(x[1:])).translate(SUP)}"


# ---- the passages, once, right after their anchors ------------------------------------------------------------------

def test_w4_pins():
    for k in ORDER:
        assert _h(PASSAGES[k]) == PASSAGE_SHA256[k], k
        assert _h(ANCHORS[k]) == ANCHOR_SHA256[k], k
    assert ANCHORS["f1"] == PASSAGES["d1"]


@pytest.mark.parametrize("k", ORDER)
def test_w4_passage_once_right_after_its_anchor(k):
    j = _joined()
    p, a = PASSAGES[k], _flat(ANCHORS[k])
    assert j.count(p) == 1, (k, j.count(p))
    assert j.count(f"{a} {p}") == 1, k


def test_w4_d1_then_f1_then_the_too_many_variants_sentence():
    j = _joined()
    assert j.count(f"{_flat(ANCHORS['d1'])} {PASSAGES['d1']} {PASSAGES['f1']} A fit is skipped as `too_many_variants`") == 1


# ---- numbers from config ----------------------------------------------------------------------------------------------

def test_w4_eps_sweep_and_region_count_are_the_configs():
    sweep = "/".join(str(x) for x in POLICY["min_abs_corr_sweep"])
    assert f"min_abs_corr sweep ({sweep})" in PASSAGES["f1"]
    assert f"(ε = {_eps_text(POLICY['ld_regularization_eps'])})" in PASSAGES["f1"]
    assert f"ε = {_eps_text(POLICY['ld_regularization_eps'])}" in ANCHORS["d1"]
    assert f"across the {len(SIM['regions'])} regions" in PASSAGES["d3"]


# ---- D1: n given to susie_rss ---------------------------------------------------------------------------------------

def _capture_n(root, n_missing):
    cap = Path(root) / "w4_n.txt"
    pre = (f'.w4_f <- "{cap}"; .w4_o <- susieR::susie_rss; assignInNamespace("susie_rss", function(z, R, ...) {{ '
           'a <- list(...); cat(if (is.null(a[["n"]])) "NULL" else format(a[["n"]], digits = 17), "\\n", file = .w4_f, '
           'append = TRUE); do.call(.w4_o, c(list(z = z, R = R), a)) }, "susieR"); ')
    CM.script_fit(root, "converged_primary", script="current", pre=pre)
    return cap.read_text().split()


@pytest.fixture(scope="module")
def d1_runs(tmp_path_factory):
    toy = CM._TOY_R
    old = "N = if (isTRUE(s$n_missing)) NA_integer_ else 10000L"
    assert toy.count(old) == 1
    out = {}
    try:
        CM._TOY_R = toy.replace(old, "N = if (isTRUE(s$n_missing)) NA_integer_ else 9000L + 100L * seq_len(m)")
        for name, miss in (("varied", False), ("missing", True)):
            root = tmp_path_factory.mktemp(f"w4_d1_{name}")
            CM.toy_region(root, n_missing=miss)
            with gzip.open(Path(root) / paths.sumstats_path(CM.TRAIT, CM.ANC, CM.ARM), "rt") as fh:
                ss = pd.read_csv(fh, sep="\t")
            out[name] = (ss, _capture_n(root, miss))
    finally:
        CM._TOY_R = toy
    return out


def test_w4_d1_n_is_the_mean_of_the_retained_variants_n(d1_runs):
    ss, got = d1_runs["varied"]
    assert ss.N.nunique() > 1
    assert got and all(float(x) == float(ss.N.mean()) for x in got), (got, ss.N.mean())


def test_w4_d1_no_n_when_the_mean_is_not_finite(d1_runs):
    ss, got = d1_runs["missing"]
    assert ss.N.isna().all() and got and set(got) == {"NULL"}


# ---- D2: causal sampling ----------------------------------------------------------------------------------------------

D2_R = r'''
Rf <- diag(4); Rf[1, 2] <- Rf[2, 1] <- 0.5; Rf[3, 4] <- Rf[4, 3] <- 0.75; Rf[1, 3] <- Rf[3, 1] <- 0.9
pairs <- H$qualifying_pairs(Rf, c(0.25, 0.5625))
h3 <- t(sapply(1:400, function(s) { set.seed(s); x <- H$choose_causal("H3", 4, pairs); c(x$a, x$b) }))
h4 <- t(sapply(1:200, function(s) { set.seed(s); x <- H$choose_causal("H4", 5, pairs); c(x$a, x$b) }))
again <- { set.seed(7); a <- H$choose_causal("H3", 4, pairs); set.seed(7); b <- H$choose_causal("H3", 4, pairs); identical(a, b) }
cat(toJSON(list(pairs = unname(pairs), h3 = unname(h3), h4 = unname(h4), again = again), auto_unbox = TRUE, digits = NA))
'''


def test_w4_d2_h4_one_variant_both_traits_h3_ordered_pairs_bounds_included():
    r = r_json(D2_R)
    pairs = {tuple(x) for x in r["pairs"]}
    assert pairs == {(1, 2), (2, 1), (3, 4), (4, 3)}  # r² 0.25 and 0.5625 are the bounds; 0.81 outside; no (i, i)
    h3 = [tuple(x) for x in r["h3"]]
    assert set(h3) == pairs and all(x in pairs for x in h3)
    h4 = [tuple(x) for x in r["h4"]]
    assert all(a == b for a, b in h4) and {a for a, _ in h4} == {1, 2, 3, 4, 5}
    assert r["again"] is True


# ---- D3: E8 pools regions ---------------------------------------------------------------------------------------------

def test_w4_d3_rates_pool_regions_per_arm_method_scenario_and_generation_panel():
    rows = ([("R1", "H4", 0.9)] * 3 + [("R2", "H4", 0.1)] + [("R1", "H3_r2_0.3", 0.9)])
    sim = pd.DataFrame([{"region": reg, "arm": "A3", "method": "coloc_susie", "scenario": sc, "gen_panel": "gen_1kg",
                         "pp_h4_max": v, "pp_h4": v} for reg, sc, v in rows])
    e8 = estimands.e8_simulation_rates(sim, 0.8)
    assert "region" not in e8.columns and "region_safe" not in e8.columns
    h4 = e8[e8.scenario == "H4"]
    assert len(h4) == 1 and int(h4.n.iloc[0]) == 4 and int(h4.k.iloc[0]) == 3 and float(h4.rate.iloc[0]) == 0.75
    assert set(e8.scenario) == {"H4", "H3_r2_0.3"}
    assert len(SIM["regions"]) == 10


# ---- D4: E7 flipped share pooled over the region's A3 fits --------------------------------------------------------------

def _e7(fits):
    return estimands.e7_frozen_vs_fixed(
        pd.DataFrame(columns=["pair", "trait", "ancestry", "region_safe", "status_L", "n_cs_L"]),
        pd.DataFrame(columns=["config_label", "pair_id", "pp_h4_reproduced", "status"]), fits,
        pd.DataFrame(columns=["p12_key", "row_id", "label", "region_stat"]), [],
        a3_arm={anc: arm for arm, anc in A1_FIT_ARMS.items()}, p12_key="p12_primary",
        fit_cs_filtered=pd.DataFrame(columns=["trait", "ancestry", "region_safe", "status", "n_cs_json", "n_cs_rds_sets"]))


def test_w4_d4_flipped_share_sums_counts_over_the_regions_a3_fits():
    assert A1_FIT_ARMS == {"A3_1kg": "EUR", "AFR661_A3": "AFR"}
    nan = float("nan")
    fits = pd.DataFrame([
        {"arm": "A3_1kg", "trait": "asthma", "ancestry": "EUR", "region_safe": "R1", "ld_allele_exact": 90,
         "ld_allele_flipped": 10, "status": "ok", "n_cs": 1},
        {"arm": "A3_1kg", "trait": "bmi", "ancestry": "EUR", "region_safe": "R1", "ld_allele_exact": 1,
         "ld_allele_flipped": 9, "status": "ok", "n_cs": 1},
        {"arm": "A3_1kg", "trait": "t2d", "ancestry": "EUR", "region_safe": "R1", "ld_allele_exact": nan,
         "ld_allele_flipped": nan, "status": "too_many_variants", "n_cs": nan},
        {"arm": "A2_identity", "trait": "asthma", "ancestry": "EUR", "region_safe": "R1", "ld_allele_exact": 0,
         "ld_allele_flipped": 1000, "status": "ok", "n_cs": 1},
    ])
    fr = _e7(fits)
    fr = fr[fr.section == "flipped_share_region"]
    assert len(fr) == 1 and float(fr.n_exact.iloc[0]) == 91 and float(fr.n_flipped.iloc[0]) == 19
    assert abs(float(fr.flipped_share.iloc[0]) - 19 / 110) < 1e-15


# ---- D6: the sign-flip p-value ------------------------------------------------------------------------------------------

def test_w4_d6_p_is_the_share_of_all_sign_assignments():
    r = estimands.region_signflip({"R1": 1, "R2": 1, "R3": 1, "R4": 0}, exact_max_k=20, B=1000, seed=1)
    assert (r["k"], r["T"], r["method"]) == (3, 3, "exact") and r["p"] == 2 / 8


# ---- F1: the retained fit's matrix --------------------------------------------------------------------------------------

F1_R = r'''
ex <- parse(file = "__SCRIPT__", keep.source = FALSE)
want <- c("%||%", "regularize_ld", "retained_fit_cs_matrix")
E <- new.env()
for (e in ex) if (is.call(e) && identical(e[[1]], as.name("<-")) && is.name(e[[2]]) &&
    as.character(e[[2]]) %in% want) eval(e, E)
stopifnot(all(want %in% ls(E, all.names = TRUE)))
pol <- yaml::read_yaml("config/susie_policy.yaml")$susie
eps <- pol$ld_regularization_eps
R <- diag(3); R[1, 2] <- R[2, 1] <- 0.6; R[2, 3] <- R[3, 2] <- -0.3
f <- E$retained_fit_cs_matrix
reg_n <- f(R, TRUE, 5000, eps); reg_na <- f(R, TRUE, NA_real_, eps)
want_reg <- R / (1 + eps); diag(want_reg) <- 1
cat(jsonlite::toJSON(list(
  kept_R = identical(f(R, FALSE, 5000, eps), R),
  kept_I = identical(f(diag(3), FALSE, 5000, eps), diag(3)),
  reg_I_offdiag0 = all(f(diag(3), TRUE, 5000, eps)[upper.tri(diag(3))] == 0),
  diag_n = unique(diag(reg_n)), diag_na = unique(diag(reg_na)),
  dev_n = max(abs(reg_n - want_reg)), dev_na = max(abs(reg_na - want_reg))
), auto_unbox = TRUE, digits = NA))
'''


def test_w4_f1_matrix_is_r_or_r_plus_eps_i_at_unit_diagonal():
    r = r_json(F1_R.replace("__SCRIPT__", str(SUSIE_R)))
    assert r["kept_R"] and r["kept_I"] and r["reg_I_offdiag0"]
    assert r["diag_n"] == 1 and r["diag_na"] == 1  # one unique diagonal value (auto-unboxed)
    assert r["dev_n"] < 1e-15 and r["dev_na"] < 1e-15


def test_w4_f1_sweep_and_l_saturation_follow_the_kept_third_step_fits_own_sets(tmp_path):
    CM.toy_region(tmp_path, pairs=((1, 2, 0.50002),))
    row = CM.script_fit(tmp_path, "converged_regularized", script="current")
    doc = row["json_doc"]
    assert doc["convergence_status"] == "converged_regularized"
    n_sets = r_json(f'cat(length(readRDS("{tmp_path / row["rds"]}")$sets$cs))')
    s05 = [x for x in doc["min_abs_corr_sweep"] if x["min_abs_corr"] == POLICY["min_abs_corr_default"]][0]
    assert s05["n_CS"] == n_sets == 0  # the panel matrix would keep the r = 0.50002 pair's set at 0.5
    assert [x["min_abs_corr"] for x in doc["min_abs_corr_sweep"]] == POLICY["min_abs_corr_sweep"]
    assert doc["L_saturated"] is False


# ---- F2: which files each job verifies ----------------------------------------------------------------------------------

ROW = {"row_id": "FIX_1__EUR__tA_vs_tB", "ancestry": "EUR", "region_id": "FIX_1", "region_safe": "FIX_1",
       "trait_a": "tA", "trait_b": "tB"}


def test_w4_f2_qtl_jobs_verify_the_region_panel_of_the_fit_arm():
    rows = [{"region_safe": "FIX_1"}]
    for qa in G.QTL_ARMS:
        fa = G.fit_arm(qa)
        assert G.input_manifests(qa) == G.INPUT_MANIFESTS + (paths.panel_manifest_path(fa, G.ANCESTRY),)
        assert G.panel_inputs(qa, rows) == [paths.panel_path(fa, "FIX_1", G.ANCESTRY)]
    assert G.fit_arm("QTL_legacy") == "repro_routeL"
    assert G.input_manifests("QTL_legacy")[-1] == f"{paths.MAN}/panels_legacy_repro.tsv"


def test_w4_f2_coloc_and_sim_verify_steps_name_the_panels():
    arm = "A3_1kg"
    panel = paths.panel_path(arm, ROW["region_safe"], "EUR")
    for mode in ("susie", "A1_matched"):
        cmd = commands.coloc_verify_command(arm, ROW, mode)
        assert panel in cmd and paths.panel_manifest_path(arm, "EUR") in cmd
    assert panel not in commands.coloc_verify_command(arm, ROW, "A1_allvars")
    assert commands.coloc_verify_command("repro_routeC", ROW, "susie") == ["true"]
    fit, gen = (f"data/r4/ld/{SIM['fit_panel']}/R1.rds", f"data/r4/ld/{SIM['gen_panels']['gen_ukb']}/R1.rds")
    cmd = commands.sim_verify_command(fit, gen)
    assert [cmd[i + 1] for i, a in enumerate(cmd) if a == "--file"] == [fit, gen]
    assert [cmd[i + 1] for i, a in enumerate(cmd) if a == "--manifest"] == [
        f"{paths.MAN}/panels_{SIM['fit_panel']}.tsv", f"{paths.MAN}/panels_{SIM['gen_panels']['gen_ukb']}.tsv"]


def test_w4_f2_a_changed_or_unlisted_panel_fails_verification(tmp_path):
    (tmp_path / "p").mkdir()
    (tmp_path / "p/a.rds").write_bytes(b"panel\n")
    (tmp_path / "p/b.rds").write_bytes(b"other\n")
    man = tmp_path / "m.tsv"
    man.write_text("path\tsha256\n" f"p/a.rds\t{hashlib.sha256(b'panel' + bytes([10])).hexdigest()}\n")
    verify_inputs.verify(["p/a.rds"], ["m.tsv"], repo=tmp_path)
    with pytest.raises(verify_inputs.InputIntegrityError):
        verify_inputs.verify(["p/b.rds"], ["m.tsv"], repo=tmp_path)
    (tmp_path / "p/a.rds").write_bytes(b"panel!\n")
    with pytest.raises(verify_inputs.InputIntegrityError):
        verify_inputs.verify(["p/a.rds"], ["m.tsv"], repo=tmp_path)


# ---- F3: the done record --------------------------------------------------------------------------------------------------

def test_w4_f3_done_record_fields(locked):  # noqa: F811
    _guard(locked)
    rec = _done(locked, _outs(locked))
    assert set(rec) == {"stage", "label", "slurm_job_id", "lock_sha", "exec_sha", "guard_record_sha256", "status",
                        "outputs"}
    assert rec["status"] == "success" and all(set(o) == {"path", "sha256", "size"} for o in rec["outputs"])


def test_w4_f3_reproduction_record_without_a_lock_has_no_lock_commit(tmp_path):
    res = tmp_path / "data/r4/results/x"
    res.mkdir(parents=True)
    (res / "a.json").write_text("{}\n")
    rec = _done(tmp_path, ["data/r4/results/x/a.json"], stage="repro")
    assert rec["stage"] == "repro" and rec["lock_sha"] is None and "guard_record_sha256" not in rec
