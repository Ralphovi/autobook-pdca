"""Check that named decide-table cells of review-file/v1.md have the settled outcome kind.

check-decision-table.py (issue_199, unchanged) proves the table is a partition, and
check-table-ownership.py proves a child stayed inside its own cells. Neither says whether
a cell is *right*. This script pins the cells a brief settles: for each pin, every cell
it names must be covered by a row whose Outcome starts with the pinned kind.

A pin is one line of the form

    pin: AXIS=v1,v2; AXIS=v; ... => KIND

where AXIS is one of the table's axes (Status, Match, Orphaned, Offer, Decision, Same,
Edited), an axis left out means every value, and KIND is `record`, `no-op`, `exit 5` or
`unreachable`. Pins are read from a file (normally the child's brief.md): every
backticked `pin: ...` span in it is one pin, so the brief stays the single source.

Usage:
  python3 -I check-pinned-cells.py --pins-from results/issue_203/brief.md <path/to/v1.md>
Exit 0 when every pinned cell has its kind, 1 when one does not (or the table is
missing or not a partition), 2 on a malformed pin or usage error.
"""
import argparse
import importlib.util
import itertools
import os
import re
import sys

_cdt_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "issue_199", "check-decision-table.py")
_spec = importlib.util.spec_from_file_location("cdt", os.path.normpath(_cdt_path))
cdt = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cdt)
HEADER, DOMAINS, AXES, OUTCOMES = cdt.HEADER, cdt.DOMAINS, cdt.AXES, cdt.OUTCOMES

PIN_RE = re.compile(r"`pin:\s*([^`]*?)\s*=>\s*([^`]+?)\s*`")


def parse_pins(text):
    pins = []
    for m in PIN_RE.finditer(text):
        body, kind = m.group(1), m.group(2).strip().lower()
        if kind not in OUTCOMES:
            raise ValueError(f"pin {m.group(0)!r}: kind must be one of {OUTCOMES}")
        sets = {a: set(DOMAINS[a]) for a in AXES}
        for part in filter(None, (p.strip() for p in body.split(";"))):
            if "=" not in part:
                raise ValueError(f"pin {m.group(0)!r}: {part!r} is not AXIS=values")
            axis, vals = (x.strip() for x in part.split("=", 1))
            if axis not in DOMAINS:
                raise ValueError(f"pin {m.group(0)!r}: unknown axis {axis!r}")
            vs = {v.strip().lower() for v in vals.split(",") if v.strip()}
            bad = vs - set(DOMAINS[axis])
            if bad or not vs:
                raise ValueError(f"pin {m.group(0)!r}: {axis} value(s) {sorted(bad) or vals!r} not in {DOMAINS[axis]}")
            sets[axis] = vs
        pins.append((m.group(0), sets, kind))
    return pins


def table_rows(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    starts = [i for i, l in enumerate(lines) if cdt.cells(l) == HEADER]
    if len(starts) != 1:
        return None, f"expected exactly one decide table, found {len(starts)}"
    rows, i = [], starts[0] + 2
    while i < len(lines) and (c := cdt.cells(lines[i])) is not None:
        if len(c) == len(HEADER):
            sets = {}
            for axis, raw in zip(AXES, c):
                v = raw.replace("`", "").strip().lower()
                sets[axis] = set(DOMAINS[axis]) if v == "any" else {x.strip() for x in v.split(",")}
            rows.append((i + 1, sets, c[7].replace("`", "").strip()))
        i += 1
    return rows, None


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pins-from", required=True)
    ap.add_argument("spec")
    a = ap.parse_args(argv)
    try:
        pins = parse_pins(open(a.pins_from, encoding="utf-8").read())
    except ValueError as e:
        print(f"USAGE: {e}")
        return 2
    if not pins:
        print(f"USAGE: no `pin: ... => KIND` spans in {a.pins_from}")
        return 2
    rows, err = table_rows(a.spec)
    if err:
        print(f"FAIL: {err}")
        return 1
    failures = 0
    for text, sets, kind in pins:
        bad = []
        for combo in itertools.product(*(sorted(sets[x]) for x in AXES)):
            hits = [(ln, out) for ln, s, out in rows if all(v in s[x] for x, v in zip(AXES, combo))]
            if len(hits) != 1:
                bad.append((combo, f"{len(hits)} rows (run check-decision-table.py)"))
            elif not hits[0][1].lower().startswith(kind):
                bad.append((combo, f"line {hits[0][0]}: {hits[0][1][:90]!r}"))
        n = 1
        for x in AXES:
            n *= len(sets[x])
        print(f"{'ok  ' if not bad else 'FAIL'} {text}  ({n} cells, {len(bad)} wrong)")
        for combo, why in bad[:5]:
            print("       ", dict(zip(AXES, combo)), "->", why)
        failures += bool(bad)
    print(f"{len(pins)} pins, {failures} failing")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
