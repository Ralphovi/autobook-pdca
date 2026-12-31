# Build notes: issue 300, entry-format specification (attempt 5)

## At a glance

- All five sign-off points are done (section 1).
- **No byte rule and no expected byte changed.** Compared with attempt 4 by
  script: all 48 code blocks (inputs and expected bytes) and all 25 sentences
  with a MUST are identical.
- **The full `nox -s gate` passes** with the new file tracked: 8 sessions, 3196
  tests, 200 links, 0 broken.
- **Check will show the red docs gate again, now with three lines instead of
  one.** It is the same harness fault. The two new lines are the links from the
  two documents you allowed (section 2).
- The repository's own commit hooks pass, with the pinned `gitleaks` 8.30.1.
- No test ships, as the brief says. C4-verify will report UNVERIFIABLE (exit
  77).

**For you to confirm:**

1. The new wording of R9. The last sign-off marked this answer as AI-decided
   (section 1.1).
2. The red docs gate, on the evidence in section 2.

## 1. The sign-off points

`v1.md` is `docs/design/specs/entry-format/v1.md`. Base: `3e067b0`, which is
still `origin/main`.

| # | Point | Where |
|---|---|---|
| 1 | R9: the span is the entry as Autobook wrote it; an edited entry is left to #39 | `v1.md:261-274`, and the places that repeat it: `:49`, `:293-295`, `:732-734`, `:763-765` |
| 2 | E11: the sentence about zero | `v1.md:634-637` |
| 3 | Appendix D of the last notes, applied as it was | `docs/design/README.md:29-31`, `docs/design/architecture/05-building-block-view.md:2275-2276` |
| 4 | Raw control characters stay as they are | R5 is unchanged. Open question 8 now says that this is to be settled with #106, before #38 is built (`v1.md:787-789`) |
| 5 | No workaround for the gate; the README link stays | `docs/design/specs/README.md:21` |

### 1.1 R9: entries the user edited

I measured what stays behind when only the lines Autobook wrote are removed:

| What the user had done | The file afterwards |
|---|---|
| added a metadata line, a comment or two postings under the last posting | load error: `unexpected INDENT` |
| added a metadata line, and removed the blank line above the entry | **loads without an error**: the line now belongs to the entry above |

**The second case matters for #39.** The checks after an undo (0005 §10.5,
`:2425-2434`) would not notice it: the removed ID is gone, every balance is
right, and there is no new load error. R9 names both cases in one sentence. I
suggest a note on #39 as well.

**The other option** was to let the span include the indented lines that follow.
Then the user's typing would decide what the span is, and it would no longer be
a fixed set of bytes. The brief's definition would change too.

### 1.2 E11: a statement line of zero

I ran a `0.00` line through the real `review-file` and `decide` commands:

| The line is | Result |
|---|---|
| split into 1.00 and -1.00 | approved, stored as 100 and -100 cents |
| split into 0.00 and 0.00 | refused: "a part is not a non-zero amount…" |
| booked to one account | approved, so both postings are zero, as in E11 |

A split made by a rule has no zero part either
(`src/autobook/pipeline/rules.py:783-791`). So the new sentence holds for both
kinds of split.

## 2. The gate: green with the file tracked, red in Check

**What you will see in Check:**

```
docs/design/README.md:29: broken link: specs/entry-format/v1.md
docs/design/architecture/05-building-block-view.md:2276: broken link: ../specs/entry-format/v1.md
docs/design/specs/README.md:21: broken link: entry-format/v1.md
```

**Why:** Check applies the patch with a plain `git apply`
(`src/pdca_harness/worktree.py:510`), so the new file is not tracked. The docs
check accepts only links to tracked files (`.github/docs-check/docs_links.py:291`).
This is eduralph/pdca-harness#1119. The harness here has no fix for it yet.

| Tree | Result |
|---|---|
| Patched worktree, new file tracked, full gate through `engine/nox.sh gate` | exit 0 |
| The same tree, new file not tracked, docs links only | 188 links, 3 broken: the lines above, nothing else |
| `patch.diff` applied to a clean index of `3e067b0`, docs links only | 200 links, 0 broken |

To confirm it yourself, in a clean checkout of `3e067b0`:

```sh
git apply <bundle>/patch.diff
git add -N docs/design/specs/entry-format/v1.md
nox -s gate
```

NEEDS-HUMAN external dependency: gate-worktree-tracks-added-files — Check's tree does not track a file the patch adds (eduralph/pdca-harness#1119), so C4-ci reports three false broken links, all to docs/design/specs/entry-format/v1.md. With the file tracked, the full nox -s gate passes; evidence and commands are in build-notes.md section 2.

The row is the one I proposed last time. It is not in `pdca.toml` yet:

```toml
[[doctor.checks]]
id    = "gate-worktree-tracks-added-files"
cmd   = "grep -Eq '\"(--index|--intent-to-add|-N)\"' src/pdca_harness/worktree.py"
hint  = "eduralph/pdca-harness#1119: _apply runs a plain `git apply`, so a file a patch adds is untracked when the gate runs. `git apply --intent-to-add` tracks it."
level = "WARN"
```

## 3. Evidence

### The three questions

**(a) Does it go red without the change?** Yes.

- On the base, `docs/design/specs/entry-format/v1.md` does not exist.
- I damaged one place of the specification at a time, 15 times. The byte
  comparison (3b) went red all 15 times, the load (3) 7 times. This is why the
  brief asks for both.
  - Red in both: E3 with sorted destinations, E4 with the metadata order
    changed, three wrong escapes in E8, two changed characters in E9.
  - Red only in the byte comparison: one space too few in E10, a signed zero in
    E11, a thousands separator in E2, a UUID in capitals in H1, a wrong line end
    in H4 and A4, and the separator removed with the entry in S1 and S2.

**(b) Is it the production code?** Partly.

- The load uses Autobook's own reader (`src/autobook/book/reader.py`: `read`,
  `load`, `owned_file_problems`) and Beancount 3.2.3. The E11 check uses the
  real commands.
- **There is no writer yet**: `applier.py` and `undo.py` are stubs of 16 lines.
  The renderer for 3b is a stand-in, as the brief asks. It shows that the rules
  and the vectors agree, and not that Autobook writes these bytes. #38 has to
  run the vectors against its writer.
- In round 4 three reviewers each wrote their own renderer and got the same
  bytes, one of them for E1 to E11 only (`iteration-v4/SUMMARY.md`, section 5).
  Those rules and vectors are unchanged.

**(c) Do the inputs hold the hard cases?** Yes.

- Texts with all seven escapes, a last backslash, U+0000, ESC, U+202E, U+2028
  and both forms of `é`. Files with each ending the brief names, and a last line
  of spaces.
- New in this round: entries the user edited (section 1.1) and a `0.00` line
  that is split (section 1.2).
- The gate failure itself, reproduced with the file untracked.

### Beyond the vectors

- **Random files.** The changed sentences of R9 and R10 have no vector of their
  own, so I tested them on 3,200 random files: 9,929 entries appended, 2,540
  undone, and every file loaded and compared field by field. No difference.
  - The same run goes red for each of the seven wrong versions of R5, R9 and R10
    that I tried. It cannot see alignment or the sign of zero; vectors E3 and
    E11 catch those.
  - My first version of this test was wrong: it let the user type an indented
    comment that stands alone, which is a load error without Autobook. I took
    that out and ran eight different seeds.
- **Statements about Beancount.** Measured again. Of 12,929 characters, each but
  the quote and the backslash loads as itself, and only a line feed after a
  backslash is an error. The list of characters that stop `bean-format` (open
  question 8) is right for the 164 I tried, all control characters among them
  but U+000A and U+000D. U+000C stops it too, but R5 never writes that one raw.
- **Links.** The docs check does not look at `#` anchors. I did, for all four
  files: each one exists.

### Commit hooks

`pre-commit run` with the repository's own configuration, on the four files:

- Both `gitleaks` hooks pass. The hook's scanner does find a planted token.
- The rule against machine-local files has nothing to check here.

Formatter, linters, spelling and docs lint pass as part of the gate.

### Target review rubric

I read the diff against each class in `AGENTS.md:691-762` and found nothing. The
classes it touches are *Money* (integer cents, an amount and a currency on every
posting), *Ledger writes* (append only, transactions only) and *Privacy* (all
data is synthetic).

## 4. Seen, not changed

- **The architecture and AGENTS.md do not mention the store line.**
  `docs/design/architecture/05-building-block-view.md:2288` calls the five
  options "the one thing other than transactions that Autobook writes", and
  `AGENTS.md:135-140` describes the header without the store line. 0005 §11.1
  requires that line, and R3 fixes its form. This was so before this patch, and
  it is not one of the edits you allowed. A small follow-up could fix it.
- **The open branch for #238 also changes chapter 5.** The patch applies there
  too, 35 lines further down. The integration branch it is folded into also
  edits proposal 0005, but none of the passages used here.

## 5. Sources

Rules in `v1.md`; sources in
`docs/design/proposals/draft/0005-beancount-ledger.md` unless named.

| Rule | Line | Source |
|---|---|---|
| R1, encoding and lines | `:86` | §10.2 `:1704-1706` leaves the bytes to this document |
| R2, header | `:99` | §10.1 `:1662-1666`, §11.1 `:2594-2595`; option order as in `src/autobook/book/reader.py:133-139` |
| R3, store line | `:122` | §11.1 `:2594-2598`, `:2611-2612` |
| R4, first line | `:146` | §10.2 `:1681-1690` |
| R5, quoted texts | `:165` | §10.2 `:1704`; Beancount measured |
| R6, metadata | `:197` | §10.2 `:1682-1684`, `:1691-1694`, `:1699` |
| R7, postings | `:214` | §10.2 `:1695-1702`, §10.3 `:1711-1713` |
| R8, amounts and alignment | `:228` | §10.2 `:1697-1698`, example `:1674-1678` |
| R9, span | `:259` | §10.1 `:1669`, §10.5 `:2400-2403`; Beancount measured |
| R10, appending | `:276` | §10.1 `:1667-1669` |
| E11, zero | `:632` | §12 `:3006-3008` |

Why each rule is as it is, and what was ruled out at what cost: unchanged, in
`iteration-v4/build-notes.md`, section 5.

## 6. Housekeeping

- `git status` in the worktree lists the four files of the patch. It also lists
  `.mcp.json` and entries under `.claude/`: placeholders of my sandbox, not in
  the patch.
- My scratch files are in `.nox/scratch-300/`, which git ignores.
- The gate downloaded packages from PyPI. The commit hooks downloaded Go and
  built `gitleaks` in the cache folder the harness provides for them.

## Appendix A. The renderer (criterion 3b) and its output

Written from *Requirements* and the terms that *Conventions* defines. It is the
one from attempt 4, but `span` now follows the new R9. The old version also took
indented lines that the user had added.

Run from the worktree with the Python of the gate's test session:
`.nox/test-3-14/bin/python render.py docs/design/specs/entry-format/v1.md`

````python
"""Throwaway (criterion 3b): the bytes of every vector, made from R1 to R10 alone.

usage: python render.py SPEC.md
"""

import json
import re
import sys

# ---- the rules ------------------------------------------------------------------------

ESCAPED = {0x5C: b"\\\\", 0x22: b'\\"', 0x0A: b"\\n", 0x0D: b"\\r", 0x09: b"\\t",
           0x08: b"\\b", 0x0C: b"\\f"}
STORE = re.compile(rb"; autobook-store: ([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})")


def quoted(text):  # R5
    return b'"' + b"".join(ESCAPED.get(ord(c), c.encode("utf-8")) for c in text) + b'"'


def header(store, roots):  # R2, and the form in R3
    out = b"; autobook-store: " + store.encode() + b"\n"
    for kind, root in zip(("assets", "liabilities", "equity", "income", "expenses"), roots):
        out += b'option "name_' + kind.encode() + b'" ' + quoted(root) + b"\n"
    return out


def lines_of(data):  # Conventions: a line runs to the next LF, the last may have none
    return re.findall(rb"[^\n]*\n|[^\n]+", data)


def content(line):  # Conventions: without the LF and a CR directly before it
    return re.sub(rb"\r?\n\Z", b"", line)


def store_of(data):  # R3, reading
    found = STORE.fullmatch(content(lines_of(data)[0]))
    return found and found[1].decode()


def rebuilt(data, store):  # R3, rewriting
    found = STORE.fullmatch(content(lines_of(data)[0]))
    return found and data[: found.start(1)] + store.encode() + data[found.end(1) :]


def amount(n):  # R8
    return ("-" if n < 0 else "") + str(abs(n) // 100) + "." + str(abs(n) % 100).zfill(2)


def entry(e):  # R4, R6, R7, R8
    texts = ([] if e["payee"] is None else [e["payee"]]) + [e["narration"]]
    out = b" ".join([e["date"].encode(), b"*", *map(quoted, texts)]) + b"\n"
    out += b"  autobook-id: " + quoted(e["id"]) + b"\n"
    if e["value_date"] is not None:
        out += b"  autobook-value-date: " + e["value_date"].encode() + b"\n"
    if e["doc"] is not None:
        out += b"  autobook-doc: " + quoted(e["doc"]) + b"\n"
    A = max(len(account) for account, _, _ in e["postings"])
    N = max(len(amount(n)) for _, n, _ in e["postings"])
    for account, n, currency in e["postings"]:
        gap = (A - len(account)) + 3 + (N - len(amount(n)))
        out += f"  {account}{' ' * gap}{amount(n)} {currency}\n".encode()
    return out


def span(data, e):  # R9: the lines as Autobook wrote them, date line to last posting line
    written, lines = entry(e), lines_of(data)
    key = b"  autobook-id: " + quoted(e["id"]) + b"\n"
    first = lines.index(key) - 1  # R6: the ID directly follows the date line
    start = len(b"".join(lines[:first]))
    end = start + len(b"".join(lines[first : first + len(lines_of(written))]))
    return (start, end) if data[start:end] == written else None  # None: edited, left to #39


def separator(data):  # R10
    if not data.endswith(b"\n"):
        return b"\n\n"
    return b"" if content(lines_of(data)[-1]) == b"" else b"\n"


# ---- the vectors, read from the Conformance section -------------------------------------


def vectors(path):
    """[(name, input, got, expected)], got made by the rules, expected as the spec states it."""
    text = open(path, encoding="utf-8", newline="").read()
    text = text.split("\n## Conformance\n")[1].split("\n## Open questions\n")[0]
    parts = re.split(r"^(?:### |\*\*)([HEAS]\d+)\. ", text, flags=re.M)[1:]
    blocks = {
        name: re.findall(r"^```(?:json)?\n(.*?)^```$", body, flags=re.M | re.S)
        for name, body in zip(parts[::2], parts[1::2])
    }
    shown = lambda s: re.sub("⟨U\\+(....)⟩", lambda m: chr(int(m[1], 16)), s).encode()
    items = {"H": shown(blocks["H1"][1]), "E1": shown(blocks["E1"][1]), "E2": shown(blocks["E2"][1])}
    items["H-CRLF"] = items["H"].replace(b"\n", b"\r\n")
    joined = lambda names: b"".join(items.get(i, i.encode()) for i in names)
    ids, out = {}, []
    for name, (given, *stated) in blocks.items():
        given = json.loads(given)
        if name in ("H1", "H2"):
            out.append((name, given, header(given["store"], given["roots"]), shown(stated[0])))
        elif name == "H3":
            for i, case in enumerate(given):
                data = joined(case["file"])
                out.append((f"H3[{i}]", {"file": data}, store_of(data), case["store"]))
        elif name == "H4":
            data = joined(given["file"])
            out.append((name, {"file": data}, rebuilt(data, given["store"]), joined(json.loads(stated[0]))))
        elif name[0] == "E":
            ids[name] = given
            out.append((name, given, entry(given), shown(stated[0])))
        elif name[0] == "A":
            data = got = joined(given["file"])
            for e in given["entries"]:
                got += separator(got) + entry(ids[e])
            out.append((name, {"file": data, "entries": given["entries"]}, got,
                        data + joined(json.loads(stated[0])["appended"])))
        else:
            data = joined(given["file"])
            at = span(data, ids[given["entry"]])
            out.append((name, {"file": data, "entry": given["entry"]}, at and data[: at[0]] + data[at[1] :],
                        joined(json.loads(stated[0])["without"])))
    return out


if __name__ == "__main__":
    found, wrong = vectors(sys.argv[1]), 0
    for name, _, got, expected in found:
        size = f"{len(got)} bytes" if isinstance(got, bytes) else got
        print(f"{name:6}{'same' if got == expected else 'DIFFERENT'}  {size}")
        if got != expected:
            wrong += 1
            print("   rules say", repr(got), "\n   spec says", repr(expected))
    print(f"{len(found)} cases, {wrong} different")
    sys.exit(bool(wrong))
````

Output:

````text
H1    same  234 bytes
H2    same  219 bytes
H3[0] same  0f8e4a2c-5b1d-4c7a-9e36-2a4b6c8d0e1f
H3[1] same  0f8e4a2c-5b1d-4c7a-9e36-2a4b6c8d0e1f
H3[2] same  None
H3[3] same  None
H3[4] same  None
H4    same  266 bytes
E1    same  186 bytes
E2    same  172 bytes
E3    same  304 bytes
E4    same  245 bytes
E5    same  159 bytes
E6    same  135 bytes
E7    same  138 bytes
E8    same  282 bytes
E9    same  160 bytes
E10   same  185 bytes
E11   same  146 bytes
A1    same  448 bytes
A2    same  421 bytes
A3    same  421 bytes
A4    same  427 bytes
A5    same  428 bytes
A6    same  424 bytes
A7    same  594 bytes
S1    same  235 bytes
S2    same  408 bytes
28 cases, 0 different
````

## Appendix B. The load with the project's reader (criterion 3) and its output

It loads the bytes the specification states, not the renderer's, and compares
every field. It is unchanged from attempt 4. It needs `render.py` beside it and
`src/` on `PYTHONPATH`: `python load.py SPEC.md WORKDIR`

````python
"""Throwaway (criterion 3): load every vector with Autobook's own reader, compare every field.

usage: python load.py SPEC.md WORKDIR

What is loaded are the bytes the specification states, not the renderer's.
"""

import datetime
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

import render
from autobook import contracts
from autobook.book import reader

GERMAN = ("Aktiva", "Verbindlichkeiten", "Eigenkapital", "Einnahmen", "Ausgaben")
DEFAULT = ("Assets", "Liabilities", "Equity", "Income", "Expenses")
BANK = ("Aktiva", "Bank", "Girokonto")
date = datetime.date.fromisoformat


def ledger(owned, roots, accounts, work):
    """The transactions of an owned file, in file order, and every problem the reader reports."""
    folder = Path(tempfile.mkdtemp(dir=work))
    main = render.header("x", roots).split(b"\n", 1)[1]  # the option lines alone
    main += b"".join(f"2000-01-01 open {a} EUR\n".encode() for a in sorted(accounts))
    (folder / "main.bean").write_bytes(main + b'include "owned.bean"\n')
    (folder / "owned.bean").write_bytes(owned)
    reading = reader.read(folder / "main.bean", [BANK])
    problems = [*reading.errors, *reader.owned_file_problems(reading, folder / "owned.bean")]
    entries, errors, _ = reader.load(folder / "main.bean")
    found = [e for e in entries if type(e).__name__ == "Transaction"]
    others = {type(e).__name__ for e in entries} - {"Transaction", "Open"}
    problems += [e.message for e in errors] + [f"unexpected {o}" for o in others]
    return sorted(found, key=lambda e: e.meta["lineno"]), problems


def fields(txn):
    """Everything a loaded transaction holds, in the shape of a vector's input."""
    meta = {k: v for k, v in txn.meta.items() if k not in ("filename", "lineno", "__tolerances__")}
    return {
        "date": txn.date, "flag": txn.flag, "payee": txn.payee, "narration": txn.narration,
        "metadata": list(meta.items()),
        "postings": [(p.account, str(p.units.number), p.units.currency) for p in txn.postings],
        "rest": (set(txn.tags), set(txn.links), [(p.cost, p.price, p.flag) for p in txn.postings],
                 [k for p in txn.postings for k in (p.meta or {}) if k not in ("filename", "lineno")]),
    }


def wanted(e):
    """What the input of a vector says the loaded entry must hold."""
    meta = [("autobook-id", e["id"])]
    if e["value_date"] is not None:
        meta.append(("autobook-value-date", date(e["value_date"])))
    if e["doc"] is not None:
        meta.append(("autobook-doc", e["doc"]))
    return {
        "date": date(e["date"]), "flag": "*", "payee": e["payee"], "narration": e["narration"],
        "metadata": meta,
        "postings": [(a, format(Decimal(n).scaleb(-2), "f"), c) for a, n, c in e["postings"]],
        "rest": (set(), set(), [(None, None, None)] * len(e["postings"]), []),
    }


def main(spec, work):
    cases = render.vectors(spec)
    H = next(expected for name, _, _, expected in cases if name == "H1")
    inputs = {name: given for name, given, _, _ in cases if name[0] == "E"}
    for name, e in inputs.items():  # the inputs are ones 0005 allows
        assert contracts.PROPOSAL_ID.fullmatch(e["id"]) and len(e["postings"]) >= 2, name
        assert sum(n for _, n, _ in e["postings"]) == 0 and len({c for *_, c in e["postings"]}) == 1
    files = []  # (label, owned file, the entries it must hold)
    for name, given, _, expected in cases:
        if name[0] == "E":
            files.append((name, H + b"\n" + expected, [name]))
        elif name[0] == "A":
            files += [(name + " before", given["file"], []), (name + " after", expected, given["entries"])]
        elif name[0] == "S":
            held = ["E1"] if name == "S1" else ["E1", "E2"]
            left = [e for e in held if e != given["entry"]]
            files += [(name + " before", given["file"], held), (name + " after", expected, left)]
        elif name[:2] == "H3":
            files.append((name, given["file"], []))
        elif name == "H4":
            files += [("H4 before", given["file"], []), ("H4 after", expected, [])]
        else:
            files.append((name, expected, []))
    failed = 0
    for label, owned, held in files:
        roots = GERMAN if b'"Aktiva"' in owned else DEFAULT
        accounts = {a for e in held for a, _, _ in inputs[e]["postings"]}
        txns, problems = ledger(owned, roots, accounts, work)
        if len(txns) != len(held):
            problems.append(f"{len(txns)} entries, not {len(held)}")
        for txn, e in zip(txns, held):
            got, want = fields(txn), wanted(inputs[e])
            problems += [f"{e} {k}: {got[k]!r}, not {want[k]!r}" for k in want if got[k] != want[k]]
        failed += bool(problems)
        print(f"{label:11}{'ok' if not problems else 'FAILED'}  entries: {held or 'none'}", *problems)
        if label in inputs and txns:
            got = fields(txns[0])
            print(f"    {got['date']} {got['flag']} payee {got['payee']!r}, narration {got['narration']!r}")
            print("    " + ", ".join(f"{k} = {v!s}" for k, v in got["metadata"]))
            print("    " + "; ".join(" ".join(p) for p in got["postings"]))
    print(f"{len(files)} files loaded, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(bool(main(sys.argv[1], sys.argv[2])))
````

Output:

````text
H1         ok  entries: none
H2         ok  entries: none
H3[0]      ok  entries: none
H3[1]      ok  entries: none
H3[2]      ok  entries: none
H3[3]      ok  entries: none
H3[4]      ok  entries: none
H4 before  ok  entries: none
H4 after   ok  entries: none
E1         ok  entries: ['E1']
    2026-07-14 * payee None, narration 'REWE SAGT DANKE'
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKD, autobook-value-date = 2026-07-12
    Aktiva:Bank:Girokonto -42.90 EUR; Ausgaben:Lebensmittel 42.90 EUR
E2         ok  entries: ['E2']
    2026-07-31 * payee None, narration 'MUSTER ARBEITGEBER GEHALT'
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKE
    Aktiva:Bank:Girokonto 1234567.89 EUR; Einnahmen:Gehalt -1234567.89 EUR
E3         ok  entries: ['E3']
    2026-08-03 * payee None, narration 'MUSTER MARKT 0815'
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKF, autobook-value-date = 2026-08-01
    Aktiva:Bank:Girokonto -133.45 EUR; Ausgaben:Wohnen:Möbel-Zubehör 123.40 EUR; Ausgaben:Essen:寿司 10.00 EUR; Ausgaben:Bank 0.05 EUR
E4         ok  entries: ['E4']
    2026-07-14 * payee None, narration 'MUSTER VERSAND'
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKG, autobook-value-date = 2026-07-14, autobook-doc = https://paperless.example/documents/4711/
    Aktiva:Bank:Girokonto -19.99 EUR; Ausgaben:Haushalt 19.99 EUR
E5         ok  entries: ['E5']
    2026-07-15 * payee 'MUSTER GmbH', narration 'Rechnung 1'
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKH
    Aktiva:Bank:Girokonto -5.00 EUR; Ausgaben:Haushalt 5.00 EUR
E6         ok  entries: ['E6']
    2026-07-15 * payee None, narration ''
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKJ
    Aktiva:Bank:Girokonto -5.00 EUR; Ausgaben:Haushalt 5.00 EUR
E7         ok  entries: ['E7']
    2026-07-15 * payee '', narration ''
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKK
    Aktiva:Bank:Girokonto -5.00 EUR; Ausgaben:Haushalt 5.00 EUR
E8         ok  entries: ['E8']
    2026-07-16 * payee 'MUSTER "Alpha" \\', narration 'one\ntwo\tthree\rfour\x08five\x0csix \\n "seven" ; eight'
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKM, autobook-doc = https://paperless.example/documents/4712/?q="a\b"
    Aktiva:Bank:Girokonto -5.00 EUR; Ausgaben:Haushalt 5.00 EUR
E9         ok  entries: ['E9']
    2026-07-16 * payee None, narration 'A\x00B\x1bC\x7fD\x85E\u2028F\u202eG é é'
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKN
    Aktiva:Bank:Girokonto -5.00 EUR; Ausgaben:Haushalt 5.00 EUR
E10        ok  entries: ['E10']
    2026-07-17 * payee None, narration 'MUSTER ENTGELT'
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKP
    Aktiva:Bank:Girokonto -0.05 EUR; Ausgaben:Haushalt 0.04 EUR; Ausgaben:Bank 0.01 EUR
E11        ok  entries: ['E11']
    2026-07-31 * payee None, narration 'MUSTER ZINSEN'
    autobook-id = AB-01JZ8M3Q6T5W9X2C4V7B1N0PKQ
    Aktiva:Bank:Girokonto 0.00 EUR; Einnahmen:Zinsen 0.00 EUR
A1 before  ok  entries: none
A1 after   ok  entries: ['E1']
A2 before  ok  entries: none
A2 after   ok  entries: ['E1']
A3 before  ok  entries: none
A3 after   ok  entries: ['E1']
A4 before  ok  entries: none
A4 after   ok  entries: ['E1']
A5 before  ok  entries: none
A5 after   ok  entries: ['E1']
A6 before  ok  entries: none
A6 after   ok  entries: ['E1']
A7 before  ok  entries: none
A7 after   ok  entries: ['E1', 'E2']
S1 before  ok  entries: ['E1']
S1 after   ok  entries: none
S2 before  ok  entries: ['E1', 'E2']
S2 after   ok  entries: ['E2']
38 files loaded, 0 failed
````
