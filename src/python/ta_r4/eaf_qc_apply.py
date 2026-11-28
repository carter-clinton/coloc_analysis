"""Apply the allele-frequency QC rule (config/ta_r4/eaf_qc_rule.yaml) to the 8 r4 oriented sumstats (15.8f4).

A filtered copy is the oriented input with the rule's removed lines deleted and every other line byte-identical.
The removal set is the 15.8f3 removed manifest's rule column (sha256-pinned in the rule file); the rule functions
and the palindrome rule are those of eaf_qc_candidates, never re-implemented here.

  python -m ta_r4.eaf_qc_apply apply  --trait T --anc A [--ref R] --bgzip B --tabix X --tmp DIR --report JSON [--dry-run]
  python -m ta_r4.eaf_qc_apply verify --trait T --anc A [--ref R] --report JSON
  python -m ta_r4.eaf_qc_apply pin    --manifest TSV
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

from . import eaf_qc_candidates as c
from . import orientation_eaf
from . import sumstats_orient as so
from .eaf_qc_candidates import palindrome_ambiguous  # noqa: F401  (the 15.8f3 palindrome rule, re-exported)

RULE_FILE = "config/ta_r4/eaf_qc_rule.yaml"
_COMP = "orientation_eaf.COMPLEMENT_TOL"
_DELTA = "orientation_eaf.DELTA_MIN"
#: The 15.8f3 Q-158QC option labels (ta-r4-W3f-eaf-qc-rule-design-PLAN.md options list; regex form of reply line 1).
RULE_LABELS = {
    "C1 ancestry scope": {"candidate": "C1", "scope": "ancestry", "tol_name": _COMP, "palindromes": "rule"},
    "C1 arm scope": {"candidate": "C1", "scope": "arm", "tol_name": _COMP, "palindromes": "rule"},
    "C2 ancestry scope": {"candidate": "C2", "scope": "ancestry", "tol_name": _DELTA, "palindromes": "rule"},
    "C2 arm scope": {"candidate": "C2", "scope": "arm", "tol_name": _DELTA, "palindromes": "rule"},
    "C3": {"candidate": "C3", "scope": "none", "tol_name": None, "palindromes": "keep"},
    "C4": {"candidate": "C4", "scope": "none", "tol_name": _COMP, "palindromes": "keep"},
    "C5": {"candidate": "C5", "scope": "none", "tol_name": None, "palindromes": "keep"},
}
#: (candidate, scope) -> removed-manifest column; arm scope is per reference ("{ref}").
RULE_COLUMN = {("C1", "ancestry"): "C1_anc", ("C2", "ancestry"): "C2_anc", ("C1", "arm"): "C1_arm_{ref}",
               ("C2", "arm"): "C2_arm_{ref}", ("C3", "-"): "C3", ("C4", "-"): "C4"}
OUT_RE = re.compile(r"^data/r4/sumstats/[^/]+\.r4_eafqc(_[A-Za-z0-9]+(_[A-Za-z0-9]+)*)?\.tsv\.bgz$")
APPLIED_COLUMNS = ["trait", "ancestry", "reference", "src", "out", "n_lines_src", "n_lines_out", "n_removed",
                   "sha256_src", "sha256_out"]
_NEED = ("CHR", "POS", "REF", "ALT")


def _die(msg):
    print(f"eaf_qc_apply: {msg}", file=sys.stderr)
    raise SystemExit(2)


def _sha(path):
    return so._sha256(path)


def load_rule(repo="."):
    """The rule file, checked against the gated replies and the imported constants; SystemExit(2) on any mismatch."""
    repo = Path(repo)
    try:
        r = yaml.safe_load((repo / RULE_FILE).read_text())
    except (OSError, yaml.YAMLError) as e:
        _die(f"cannot read {RULE_FILE}: {e}")
    for k in ("reply", "batch2_reply", "batch3_reply"):
        p = repo / str(r.get(f"{k}_file", ""))
        if not p.is_file() or _sha(p) != r.get(f"{k}_sha256"):
            _die(f"{k}_file sha256 != {k}_sha256")
    lab = r.get("label")
    if lab not in RULE_LABELS or lab == "C5":
        _die(f"label {lab!r} is not an applying rule")
    line2 = (repo / r["reply_file"]).read_text().splitlines()[1]
    if line2.split("selected option):", 1)[-1].strip() != lab:
        _die("label != the Q-158QC reply's selected option")
    spec = RULE_LABELS[lab]
    if {k: r.get(k) for k in spec} != spec:
        _die(f"rule fields != RULE_LABELS[{lab!r}]")
    want = 0.2 if spec["candidate"] == "C2" else 0.1
    if spec["tol_name"] is not None:
        mod, name = spec["tol_name"].split(".")
        const = getattr({"orientation_eaf": orientation_eaf}[mod], name)
        try:
            tv = float(r.get("tol_value"))
        except (TypeError, ValueError):
            _die("tol_value is not a number")
        if tv != const or tv != want:
            _die(f"tol_value {r.get('tol_value')!r} != {spec['tol_name']} ({const}) / {want}")
    if r.get("palindromes") not in ("rule", "keep") or r.get("catalog_absent_rows") not in ("apply", "keep"):
        _die("palindromes / catalog_absent_rows not in the allowed set")
    return r


def eafqc_out_path(trait, anc, ref=None):
    return f"{so.OUT_DIR}/{trait}.{anc}.r4_eafqc{'' if ref is None else '_' + ref}.tsv.bgz"


def qc_outputs(rule):
    """[(trait, anc, ref, out)] over the 8 r4 inputs in CATALOG_SOURCES order; 16 under arm scope."""
    out = []
    for t, a, _ in so.CATALOG_SOURCES:
        for ref in (c.REFS[a] if rule["scope"] == "arm" else (None,)):
            out.append((t, a, ref, eafqc_out_path(t, a, ref)))
    return out


def check_out_path(out, repo="."):
    """sumstats_orient.check_out_path, narrowed to data/r4/sumstats/*.r4_eafqc*.tsv.bgz."""
    rel = so.check_out_path(out, repo)
    if not OUT_RE.match(rel):
        raise so.OrientError(f"output {out!r} is not a data/r4/sumstats/*.r4_eafqc*.tsv.bgz path")
    return rel


def _open(p):
    return gzip.open(p, "rt", newline="") if str(p).endswith((".gz", ".bgz")) else open(p, newline="")


def _cols(header):
    f = header.rstrip("\n").split("\t")
    if any(k not in f for k in _NEED):
        _die(f"header lacks {_NEED}: {f[:6]}")
    return [f.index(k) for k in _NEED]


def apply(src, out, flags):
    """Write src minus every line flagged for removal. flags: {(region_safe, line_1based): (remove, class,
    in_catalog)}; the header is line 1. Returns {"counts": {(region, class | "total"): {...}}, ...}."""
    drop = {ln for (_, ln), v in flags.items() if v[0]}
    counts = {}
    for (rs, _), (rm, cl, inc) in flags.items():
        for k in ((rs, cl), (rs, "total")):
            d = counts.setdefault(k, {"n_rows": 0, "n_removed": 0, "n_removed_off_catalog": 0})
            d["n_rows"] += 1
            d["n_removed"] += int(bool(rm))
            d["n_removed_off_catalog"] += int(bool(rm) and not inc)
    n_in = n_out = 0
    with _open(src) as ih, open(out, "w", newline="") as oh:
        for n_in, line in enumerate(ih, 1):
            if n_in == 1:
                _cols(line)
            elif n_in in drop:
                continue
            oh.write(line)
            n_out += 1
    if n_in == 0:
        _die(f"{src} is empty")
    if drop and max(drop) > n_in:
        _die(f"flagged line {max(drop)} beyond {n_in} lines")
    return {"src": str(src), "out": str(out), "n_lines_src": n_in, "n_lines_out": n_out, "n_removed": n_in - n_out,
            "counts": counts}


def _windows_of(wins, chrom, pos):
    return [rs for rs, wc, s, e in wins if wc == chrom and s <= pos <= e]


def _bare(x):
    return str(x).replace("chr", "").replace("CHR", "")


def build_flags(repo, rule, trait, anc, ref=None):
    """{(region, line): (remove, class, in_catalog)} for every removed-manifest row of (trait, anc), each matched to
    exactly one line of the oriented input. The manifest is opened only after its sha256 equals the rule file's."""
    repo = Path(repo)
    man = repo / rule["removed_manifest"]
    if _sha(man) != rule["removed_manifest_sha256"]:
        _die(f"{man} sha256 != removed_manifest_sha256")
    col = RULE_COLUMN[(rule["candidate"], rule["scope"] if rule["scope"] != "none" else "-")].format(ref=ref)
    want = {}
    with open(man, newline="") as fh:
        for x in csv.DictReader(fh, delimiter="\t"):
            if (x["trait"], x["ancestry"]) != (trait, anc):
                continue
            rm = x[col] == "true"
            if rule["palindromes"] == "keep" and x["class"].endswith("palindromic_SNV"):
                rm = False
            inc = x["in_catalog"] == "true"
            if rule["catalog_absent_rows"] == "keep" and not inc:
                rm = False
            k = (x["region_safe"], _bare(x["CHR"]), int(x["POS"]), x["REF_oriented"], x["ALT_oriented"], x["SNP_ID"])
            if k in want:
                _die(f"duplicate manifest key {k}")
            want[k] = (rm, x["class"], inc)
    wins = so.windows(repo)
    flags, seen = {}, set()
    with _open(repo / so.oriented_path(trait, anc)) as ih:
        ci = None
        for ln, line in enumerate(ih, 1):
            f = line.rstrip("\n").split("\t")
            if ln == 1:
                ci = _cols(line) + [line.rstrip("\n").split("\t").index("SNP_ID")]
                continue
            chrom, pos = _bare(f[ci[0]]), int(f[ci[1]])
            for rs in _windows_of(wins, chrom, pos):
                k = (rs, chrom, pos, f[ci[2]], f[ci[3]], f[ci[4]])
                if k in want:
                    if k in seen:
                        _die(f"manifest key {k} matches two lines")
                    seen.add(k)
                    flags[(rs, ln)] = want[k]
    if seen != set(want):
        _die(f"{len(set(want) - seen)} manifest rows of {trait}.{anc} match no line")
    return flags


def verify_removal(src, out, flags=None, repo=None):
    """out == src minus some lines, every kept line byte-identical. Returns removed_lines and removed_keys
    (trait, ancestry, region_safe, CHR, POS, REF, ALT) per containing window. flags given: removed lines must
    equal its flagged set."""
    repo = Path(repo) if repo else Path(__file__).resolve().parents[3]
    m = re.match(r"^([^.]+)\.([^.]+)\.r4_oriented\.tsv\.bgz$", os.path.basename(str(src)))
    trait, anc = (m.group(1), m.group(2)) if m else ("", "")
    wins = so.windows(repo)
    removed, keys = [], []
    n_in = n_out = 0
    with _open(src) as ih, _open(out) as oh:
        nxt = oh.readline()
        ci = None
        for n_in, line in enumerate(ih, 1):
            if n_in == 1:
                ci = _cols(line)
            if line == nxt:
                n_out += 1
                nxt = oh.readline()
                continue
            if n_in == 1:
                raise AssertionError("header differs")
            removed.append(n_in)
            f = line.rstrip("\n").split("\t")
            chrom = _bare(f[ci[0]])
            rss = _windows_of(wins, chrom, int(f[ci[1]])) or ["-"]
            for rs in rss:
                keys.append((trait, anc, rs, chrom, f[ci[1]], f[ci[2]], f[ci[3]]))
        if nxt != "":
            raise AssertionError(f"{out} has a line not in {src} after {n_out} matched lines")
    if flags is not None:
        want = sorted({ln for (_, ln), v in flags.items() if v[0]})
        if removed != want:
            raise AssertionError(f"removed lines != flagged: {sorted(set(removed) ^ set(want))[:10]}")
    return {"trait": trait, "ancestry": anc, "src": str(src), "out": str(out), "n_lines_src": n_in,
            "n_lines_out": n_out, "n_removed": len(removed), "removed_lines": removed, "removed_keys": keys,
            "sha256_src": _sha(src), "sha256_out": _sha(out)}


def _rel(p, repo):
    p = str(p)
    r = os.path.relpath(os.path.abspath(p), os.path.abspath(str(repo))) if repo else p
    return r if not r.startswith("..") else p


def applied_manifest(reports, repo=None):
    """eaf_qc_applied.tsv text: one row per output."""
    repo = repo or Path(__file__).resolve().parents[3]
    rows = ["\t".join(APPLIED_COLUMNS)]
    for rep in reports:
        ref = rep.get("reference")
        if ref is None:
            mm = re.search(r"\.r4_eafqc_([A-Za-z0-9_]+)\.tsv\.bgz$", rep["out"])
            ref = mm.group(1) if mm else "-"
        rows.append("\t".join(str(x) for x in (rep["trait"], rep["ancestry"], ref, _rel(rep["src"], repo),
                                                 _rel(rep["out"], repo), rep["n_lines_src"], rep["n_lines_out"],
                                                 rep["n_removed"], rep["sha256_src"], rep["sha256_out"])))
    return "\n".join(rows) + "\n"


def _version(tool):
    return so._version(tool)


def cmd_apply(a):
    repo = Path(a.repo)
    src = a.src or str(repo / so.oriented_path(a.trait, a.anc))
    out = a.out or eafqc_out_path(a.trait, a.anc, a.ref)
    try:
        rel = check_out_path(out, repo)
    except so.OrientError as e:
        print(f"eaf_qc_apply: {e}", file=sys.stderr)
        return 2
    if a.dry_run:
        print(rel)
        return 0
    rule = load_rule(repo)
    flags = build_flags(repo, rule, a.trait, a.anc, a.ref)
    if os.path.exists(repo / rel):
        _die(f"{rel} exists; refusing to overwrite")
    os.makedirs(a.tmp, exist_ok=True)
    tsv = Path(a.tmp) / (os.path.basename(rel)[: -len(".bgz")])
    rep = apply(src, str(tsv), flags)
    with open(repo / rel, "wb") as oh:
        subprocess.run([a.bgzip, "-c", str(tsv)], stdout=oh, check=True)
    subprocess.run([a.tabix, "-f", "-s", "1", "-b", "2", "-e", "2", "-S", "1", str(repo / rel)], check=True)
    os.remove(tsv)
    rep.update(trait=a.trait, ancestry=a.anc, reference=a.ref, out=rel, label=rule["label"],
               counts={f"{k[0]}|{k[1]}": v for k, v in rep["counts"].items()},
               sha256_out=_sha(repo / rel), sha256_out_tbi=_sha(repo / (rel + ".tbi")), sha256_src=_sha(src),
               bgzip=a.bgzip, bgzip_version=_version(a.bgzip), tabix=a.tabix, tabix_version=_version(a.tabix))
    Path(a.report).write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n")
    return 0


def cmd_verify(a):
    repo = Path(a.repo)
    rule = load_rule(repo)
    flags = build_flags(repo, rule, a.trait, a.anc, a.ref)
    rep = verify_removal(str(repo / so.oriented_path(a.trait, a.anc)), str(repo / eafqc_out_path(a.trait, a.anc, a.ref)),
                         flags, repo)
    rep.update(reference=a.ref, by_class=dict(Counter(v[1] for v in flags.values() if v[0])),
               off_catalog_removed=sum(1 for v in flags.values() if v[0] and not v[2]))
    Path(a.report).write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n")
    return 0


def cmd_pin(a):
    repo = Path(a.repo)
    rule = load_rule(repo)
    man = repo / a.manifest
    with open(man, newline="") as fh:
        have = {r["path"] for r in csv.DictReader(fh, delimiter="\t")}
    new = []
    for _, _, _, out in qc_outputs(rule):
        for p in (out, out + ".tbi"):
            if p in have:
                _die(f"{p} is already in {a.manifest}")
            new.append((p, _sha(repo / p), os.path.getsize(repo / p), "output"))
    if not open(man, "rb").read().endswith(b"\n"):
        _die(f"{a.manifest} has no final newline")
    with open(man, "a", newline="") as fh:
        csv.writer(fh, delimiter="\t", lineterminator="\n").writerows(new)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ta_r4.eaf_qc_apply")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("apply")
    for k in ("--trait", "--anc", "--ref", "--src", "--out", "--bgzip", "--tabix", "--tmp", "--report"):
        p.add_argument(k)
    p.add_argument("--dry-run", action="store_true")
    v = sub.add_parser("verify")
    for k in ("--trait", "--anc", "--ref", "--report"):
        v.add_argument(k)
    q = sub.add_parser("pin")
    q.add_argument("--manifest", required=True)
    for s in (p, v, q):
        s.add_argument("--repo", default=".")
    a = ap.parse_args(argv)
    return {"apply": cmd_apply, "verify": cmd_verify, "pin": cmd_pin}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
