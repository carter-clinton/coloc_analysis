"""W3f 15.9b F4 (DEC-2026-12-03-run-susie-rss-kriging-error-unfreeze; Carter Q-159REV Q3).

Under --kriging-outlier-keys true run_susie_rss.R writes d3_ld_quality.kriging_error: null when kriging_rss succeeds,
the error message when it errors, "kriging_rss returned no conditional_dist" when its result has no usable
conditional_dist; without the flag the key is absent. kriging_all_fits shows the message (column kriging_error) and
run_aggregation counts the failures (`# n_kriging_failed=<k> of <n> fits`); a kriging_failed fit without the field
(made by the older producer) is note no_kriging_error, refused at FINAL.

TB_SCRIPT (env, optional): run a perturbed copy of the script instead of the repo one (negative controls only).
"""
from __future__ import annotations

import secrets

import pytest

from .test_kriging_all_fits_and_aggregation_guard import FIT, _read, _set_d3
from .fixtures.final_inputs import write_provenance_records
from .test_run_aggregation import _run, final_repo
from .test_susie_ladder_none_and_kriging_keys import _argv, _case, _fit, _ok, _wrapped, base  # noqa: F401

from ta_r4 import estimands

NO_COND = "kriging_rss returned no conditional_dist"


def _override(body):
    return f'assignInNamespace("kriging_rss", function(...) {body}, "susieR"); '


# ---- T-F4a: producer ------------------------------------------------------------------------------------------------
@pytest.mark.r4_heavy
def test_tf4a_kriging_error_message_is_kept(base, tmp_path):
    msg = f"boom-{secrets.token_hex(6)}"
    root = _case(base, tmp_path)
    p, d = _fit(root, _wrapped(_argv(), _override(f'stop("{msg}")')))
    _ok(p)
    q = d["d3_ld_quality"]
    assert q["outlier_keys"] is None and q["n_tested"] is None, q
    assert q["kriging_error"] == msg, q


@pytest.mark.r4_heavy
def test_tf4a_result_without_conditional_dist_is_named(base, tmp_path):
    root = _case(base, tmp_path)
    p, d = _fit(root, _wrapped(_argv(), _override("list(lambda = 1)")))
    _ok(p)
    q = d["d3_ld_quality"]
    assert q["outlier_keys"] is None and q["n_tested"] is None, q
    assert q["kriging_error"] == NO_COND, q


@pytest.mark.r4_heavy
def test_tf4a_success_writes_a_null_kriging_error(base, tmp_path):
    root = _case(base, tmp_path)
    p, d = _fit(root, _argv())
    _ok(p)
    q = d["d3_ld_quality"]
    assert isinstance(q["outlier_keys"], list), q
    assert "kriging_error" in q and q["kriging_error"] is None, q


@pytest.mark.r4_heavy
def test_tf4a_flag_absent_writes_no_kriging_error(base, tmp_path):
    root = _case(base, tmp_path)
    p, d = _fit(root, _wrapped(_argv(flags=False), _override('stop("boom")')))
    _ok(p)
    assert "kriging_error" not in d["d3_ld_quality"], d["d3_ld_quality"]


# ---- T-F4b: consumer ------------------------------------------------------------------------------------------------
def _ok_doc():
    return {"status": "ok", "credible_sets": {}, "d3_ld_quality": {
        "n_outliers": 1, "max_logLR": 3.0, "outlier_keys": ["1:1:A:G"], "n_tested": 40, "kriging_error": None}}


def _failed(**extra):
    return {"status": "ok", "credible_sets": {}, "d3_ld_quality": {
        "n_outliers": None, "max_logLR": None, "outlier_keys": None, "n_tested": None, **extra}}


def test_tf4b_kriging_error_shown_and_failures_counted():
    msg = f"boom-{secrets.token_hex(6)}"
    docs = [_ok_doc(), _failed(kriging_error=msg), _failed(), {"status": "no_variants"}]
    inv = [("A3_1kg", f"t{i}", "EUR", "R1", "false") for i in range(len(docs))]
    fits = estimands.fit_frame([(*k[:4], d) for k, d in zip(inv, docs)])
    t = estimands.kriging_all_fits(fits, inv)
    assert list(t.columns) == list(estimands.KRIGING_COLS)
    assert list(t.columns)[-2:] == ["kriging_error", "note"]
    assert t.kriging_error.tolist() == ["", msg, "", ""]
    assert t.note.tolist() == ["", "kriging_failed", "no_kriging_error", "no_variants"]
    assert estimands.kriging_failed_count(t) == "n_kriging_failed=1 of 4 fits"
    assert "no_kriging_error" in estimands.KRIGING_REFUSED and "kriging_failed" not in estimands.KRIGING_REFUSED


# ---- T-F4c: FINAL ---------------------------------------------------------------------------------------------------
def test_tf4c_final_shows_the_kriging_error_and_counts_it(tmp_path):
    msg = f"boom-{secrets.token_hex(6)}"
    repo = final_repo(tmp_path)
    _set_d3(repo, FIT, n_outliers=None, outlier_keys=None, n_tested=None, kriging_error=msg)
    write_provenance_records(repo)  # 15.9d F3: the mutated fit gets its record again
    out = tmp_path / "out"
    assert _run(repo, out) == 0
    t = _read(out / "kriging_all_fits.tsv")
    row = t.set_index(["arm", "trait", "region_safe"]).loc[("A3_1kg", "asthma", "CUR0")]
    assert (row.note, row.kriging_error) == ("kriging_failed", msg)
    head = (out / "kriging_all_fits.tsv").read_text().splitlines()
    assert head[0] == "# status=FINAL"
    assert head[3].startswith("# outlier_keys=CHR:POS:REF:ALT")
    assert head[4] == f"# n_kriging_failed=1 of {len(t)} fits"


def test_tf4c_final_refuses_a_kriging_failed_fit_without_the_field(tmp_path, capsys):
    repo = final_repo(tmp_path)
    _set_d3(repo, FIT, n_outliers=None, outlier_keys=None, n_tested=None)
    write_provenance_records(repo)  # 15.9d F3: the mutated fit gets its record again
    out = tmp_path / "out"
    assert _run(repo, out) == 3
    assert not out.exists() or not any(out.iterdir())
    err = capsys.readouterr().err
    assert "no_kriging_error" in err and "asthma.EUR.CUR0" in err
    assert _run(repo, out, draft=True) == 0
    row = _read(out / "kriging_all_fits.tsv").set_index(["arm", "trait", "region_safe"]).loc[
        ("A3_1kg", "asthma", "CUR0")]
    assert (row.note, row.kriging_error) == ("no_kriging_error", "")
