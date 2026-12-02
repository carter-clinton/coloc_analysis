"""The frozen expected-fit inventory (R6): every production fit FINAL aggregation must find.

Rows = measure_fit_eligibility.fit_keys (every production arm x trait of every admissible pair-manifest row,
exploratory false) + the A3_ukb HLA_6p21 fits of the traits of the EUR HLA_6p21 pair-manifest rows (exploratory
true, D-24). Sorted; written once with --write and committed (config/ta_r4 is locked at the lock).
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REL = "config/ta_r4/expected_fits.tsv"
COLS = ("arm", "trait", "ancestry", "region_safe", "exploratory")
HLA = ("A3_ukb", "HLA_6p21")  # exploratory A3_ukb fits only, no coloc row (D-24)
HLA_ANCESTRY = "EUR"


def _hla_traits(repo):
    from ta_r4.measure_fit_eligibility import PAIR_MANIFEST

    with open(Path(repo) / PAIR_MANIFEST, newline="") as fh:
        return {t for r in csv.DictReader(fh, delimiter="\t")
                if r["ancestry"] == HLA_ANCESTRY and r["region_safe"] == HLA[1] for t in (r["trait_a"], r["trait_b"])}


def rows(repo="."):
    from ta_r4.measure_fit_eligibility import fit_keys

    keys = fit_keys(repo)
    hla = [(HLA[0], t, HLA_ANCESTRY, HLA[1]) for t in _hla_traits(repo)]
    if set(keys) & set(hla):
        raise ValueError(f"HLA exploratory fits overlap fit_keys: {sorted(set(keys) & set(hla))}")
    return sorted([(*k, "false") for k in keys] + [(*k, "true") for k in hla])


def build(repo=".") -> str:
    return "".join("\t".join(r) + "\n" for r in [COLS, *rows(repo)])


def write(repo="."):
    (Path(repo) / REL).write_text(build(repo))


def load(repo=".") -> list:
    """[(arm, trait, ancestry, region_safe, exploratory)] in file order; FileNotFoundError when absent."""
    with open(Path(repo) / REL, newline="") as fh:
        r = list(csv.reader(fh, delimiter="\t"))
    if not r or tuple(r[0]) != COLS:
        raise ValueError(f"{REL}: header {r[0] if r else None} != {COLS}")
    return [tuple(x) for x in r[1:]]


def check(repo=".") -> list:
    """Problems ([] = the committed inventory equals build(repo) byte for byte)."""
    p = Path(repo) / REL
    if not p.exists():
        return [f"{REL} missing"]
    have, want = p.read_text(), build(repo)
    if have == want:
        return []
    h, w = set(have.splitlines()), set(want.splitlines())
    return [f"{REL} != build: {len(w - h)} row(s) missing, {len(h - w)} extra"] + [
        f"missing {x}" for x in sorted(w - h)[:10]] + [f"extra {x}" for x in sorted(h - w)[:10]]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m ta_r4.expected_fits", description=__doc__)
    ap.add_argument("--repo", default=".")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.write:
        write(a.repo)
        print(f"{REL}: {len(rows(a.repo))} rows")
        return 0
    bad = check(a.repo)
    print("\n".join(bad) if bad else f"{REL}: OK ({len(rows(a.repo))} rows)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
