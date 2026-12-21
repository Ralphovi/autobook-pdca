"""Check the R4/R6 decide table of review-file/v1.md: every cell has exactly one outcome.

Usage: python3 -I check-decision-table.py <path/to/v1.md>

The table is the one markdown table in the file whose header row is exactly HEADER.
Each axis cell holds `any`, one value, or values separated by commas (backticks are
ignored). Every combination of the axis domains below must be matched by exactly one
row. Every Outcome starts with `record`, `no-op`, `exit 5` or `unreachable` (the
latter followed by its reason). Every row that is not `unreachable` names at least one
case `C<n>`, and every case it names is a row of the spec's Cases table.
Exit 0 when all of this holds, 1 otherwise. The brief (issue_199) pins this format.
"""
import itertools
import re
import sys

HEADER = ["Status", "Match", "Orphaned", "Offer", "Decision", "Same", "Edited", "Outcome", "Cases"]
DOMAINS = {
    "Status": ["pending", "approved", "skipped", "rejected", "unverified", "applied"],
    "Match": ["none", "search", "chosen", "rebound", "repaired"],
    "Orphaned": ["yes", "no"],
    "Offer": ["orphan", "other"],
    "Decision": ["keep", "omitted", "create", "confirm", "match", "skip", "reject"],
    "Same": ["yes", "no"],
    "Edited": ["yes", "no"],
}
AXES = list(DOMAINS)
OUTCOMES = ("record", "no-op", "exit 5", "unreachable")


def cells(line):
    s = line.strip()
    if not (s.startswith("|") and s.endswith("|")):
        return None
    return [c.strip() for c in s[1:-1].split("|")]


def main(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    errors = []
    case_ids = {m.group(1) for l in lines if (m := re.match(r"^\|\s*(C\d+)\s*\|", l))}

    starts = [i for i, l in enumerate(lines) if cells(l) == HEADER]
    if len(starts) != 1:
        print(f"FAIL: expected exactly one table with header {' | '.join(HEADER)}, found {len(starts)}")
        return 1
    rows = []
    i = starts[0] + 2  # skip the separator row
    while i < len(lines) and cells(lines[i]) is not None:
        rows.append((i + 1, cells(lines[i])))
        i += 1
    if not rows:
        print("FAIL: the decision table has no rows")
        return 1

    parsed = []
    for lineno, c in rows:
        if len(c) != len(HEADER):
            errors.append(f"line {lineno}: {len(c)} columns, expected {len(HEADER)}")
            continue
        sets = {}
        for axis, raw in zip(AXES, c):
            v = raw.replace("`", "").strip().lower()
            vals = DOMAINS[axis] if v == "any" else [x.strip() for x in v.split(",")]
            bad = [x for x in vals if x not in DOMAINS[axis]]
            if bad or not vals:
                errors.append(f"line {lineno}: {axis} value(s) {bad or [raw]} not in {DOMAINS[axis]} or `any`")
            sets[axis] = set(vals)
        outcome = c[7].replace("`", "").strip().lower()
        kind = next((o for o in OUTCOMES if outcome.startswith(o)), None)
        if kind is None:
            errors.append(f"line {lineno}: Outcome must start with one of {OUTCOMES}: {c[7]!r}")
        elif kind == "unreachable" and len(outcome) < len("unreachable") + 4:
            errors.append(f"line {lineno}: `unreachable` needs its reason")
        named = re.findall(r"C\d+", c[8])
        if kind != "unreachable" and not named:
            errors.append(f"line {lineno}: names no case (C<n>)")
        missing = [n for n in named if n not in case_ids]
        if missing:
            errors.append(f"line {lineno}: case(s) {missing} not in the Cases table")
        parsed.append((lineno, sets))

    uncovered, overlap = [], []
    for combo in itertools.product(*(DOMAINS[a] for a in AXES)):
        hits = [ln for ln, s in parsed if all(v in s[a] for a, v in zip(AXES, combo))]
        if not hits:
            uncovered.append(combo)
        elif len(hits) > 1:
            overlap.append((combo, hits))

    total = 1
    for a in AXES:
        total *= len(DOMAINS[a])
    print(f"{len(parsed)} rows, {total} cells: {len(uncovered)} uncovered, {len(overlap)} with more than one outcome")
    for combo in uncovered[:15]:
        print("  uncovered:", dict(zip(AXES, combo)))
    for combo, hits in overlap[:15]:
        print("  overlap (table lines", hits, "):", dict(zip(AXES, combo)))
    for e in errors:
        print("  error:", e)
    return 1 if (errors or uncovered or overlap) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
