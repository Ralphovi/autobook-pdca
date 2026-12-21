"""Check which decide-table cells a split child of #199 may change.

The pinned checker (check-decision-table.py, unchanged) proves the table is a partition.
This script proves a child stayed inside its own cells. It reads HEADER and DOMAINS from
that checker, so the two can never disagree about the axes.

A cell is OWNED when it matches any --own predicate (AXIS=v1,v2; predicates are OR-ed).

Two modes:

  --interim PATCHED.md --own ...                       (child-1: the interim rows)
      every owned cell's Outcome contains the word "interim", and no other cell's does.

  --diff BASE.md PATCHED.md --own ...                  (child-2, child-3: replacing them)
      every cell that is NOT owned has the same Outcome in BASE and PATCHED;
      no owned cell's Outcome in PATCHED contains "interim".

Outcomes are compared after dropping backticks, collapsing whitespace and lower-casing;
the Cases column is not compared. Run check-decision-table.py first: this script assumes
each cell has exactly one row and reports it if not.

Usage:
  python3 -I check-table-ownership.py --interim PATCHED.md --own Status=unverified,applied --own Match=repaired
  python3 -I check-table-ownership.py --diff BASE.md PATCHED.md --own Status=applied --own Match=repaired
Exit 0 when the check holds, 1 otherwise, 2 on a usage error.
"""
import argparse
import importlib.util
import itertools
import os
import re
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("cdt", os.path.join(_here, "check-decision-table.py"))
cdt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cdt)
HEADER, DOMAINS, AXES = cdt.HEADER, cdt.DOMAINS, cdt.AXES


def norm(s):
    return re.sub(r"\s+", " ", s.replace("`", "")).strip().lower()


def cell_outcomes(path):
    """Map every axis combination to the normalised Outcome of the one row covering it."""
    lines = open(path, encoding="utf-8").read().splitlines()
    starts = [i for i, l in enumerate(lines) if cdt.cells(l) == HEADER]
    if len(starts) != 1:
        sys.exit(f"FAIL: {path}: expected exactly one decide table, found {len(starts)}")
    rows, i = [], starts[0] + 2
    while i < len(lines) and cdt.cells(lines[i]) is not None:
        c = cdt.cells(lines[i])
        if len(c) == len(HEADER):
            sets = {}
            for axis, raw in zip(AXES, c):
                v = raw.replace("`", "").strip().lower()
                sets[axis] = set(DOMAINS[axis] if v == "any" else [x.strip() for x in v.split(",")])
            rows.append((i + 1, sets, norm(c[7])))
        i += 1
    out, bad = {}, []
    for combo in itertools.product(*(DOMAINS[a] for a in AXES)):
        hits = [(ln, o) for ln, s, o in rows if all(v in s[a] for a, v in zip(AXES, combo))]
        if len(hits) != 1:
            bad.append(combo)
        else:
            out[combo] = hits[0]
    if bad:
        sys.exit(f"FAIL: {path}: {len(bad)} cells not covered exactly once; run check-decision-table.py first")
    return out


def parse_own(specs):
    preds = []
    for s in specs:
        axis, _, vals = s.partition("=")
        if axis not in DOMAINS or not vals:
            sys.exit(f"usage: --own AXIS=v1,v2 with AXIS in {AXES}: {s!r}")
        vs = {v.strip().lower() for v in vals.split(",")}
        unknown = vs - set(DOMAINS[axis])
        if unknown:
            sys.exit(f"usage: {sorted(unknown)} not in {DOMAINS[axis]}")
        preds.append((AXES.index(axis), vs))
    return lambda combo: any(combo[k] in vs for k, vs in preds)


def show(combo):
    return ", ".join(f"{a}={v}" for a, v in zip(AXES, combo))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--interim", metavar="PATCHED")
    g.add_argument("--diff", nargs=2, metavar=("BASE", "PATCHED"))
    ap.add_argument("--own", action="append", required=True, metavar="AXIS=v1,v2")
    a = ap.parse_args()
    owned = parse_own(a.own)
    errs = []
    if a.interim:
        cur = cell_outcomes(a.interim)
        n_own = 0
        for combo, (ln, o) in cur.items():
            if owned(combo):
                n_own += 1
                if "interim" not in o:
                    errs.append(f"owned-by-a-later-child cell is not interim (line {ln}): {show(combo)}")
            elif "interim" in o:
                errs.append(f"cell this child must decide is interim (line {ln}): {show(combo)}")
        print(f"interim: {len(cur)} cells, {n_own} deferred to later children, {len(errs)} problems")
    else:
        base, cur = cell_outcomes(a.diff[0]), cell_outcomes(a.diff[1])
        n_own = n_chg = 0
        for combo, (ln, o) in cur.items():
            if owned(combo):
                n_own += 1
                n_chg += base[combo][1] != o
                if "interim" in o:
                    errs.append(f"owned cell still interim (line {ln}): {show(combo)}")
            elif base[combo][1] != o:
                errs.append(f"cell outside this child changed (base line {base[combo][0]} -> line {ln}): "
                            f"{show(combo)}\n      was: {base[combo][1]}\n      now: {o}")
        print(f"diff: {len(cur)} cells, {n_own} owned ({n_chg} changed), {len(errs)} problems")
    for e in errs[:25]:
        print("  " + e)
    if len(errs) > 25:
        print(f"  … and {len(errs) - 25} more")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
