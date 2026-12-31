# Build notes: issue 300, entry-format specification (attempt 4)

## At a glance

- The patch adds `docs/design/specs/entry-format/v1.md` and one row in
  `docs/design/specs/README.md:21`. Base: `3e067b0`.
- Criteria 1 to 5 hold on the shipped bytes. The full `nox -s gate` passes when
  the new file is tracked: 8 sessions, 3196 tests (the 15 paperless tests are
  not part of the gate).
- **C4-ci will be red again in Check.** The cause is in the harness, not in the
  patch (section 1).
- No test ships. The brief says "Test file: none (docs only…)". C4-verify will
  report UNVERIFIABLE (exit 77), as the brief expects for a docs-only patch.

**Three things need your decision:**

1. Accept the red C4-ci on the evidence in section 1, or trade the README link
   for a green gate (a one-line change, tested).
2. Whether control characters may go into the ledger as they are (section 2.1).
   They can really arrive there.
3. When to update two documents that this patch makes out of date (section 2.2).
   AGENTS.md and criterion 5 disagree on that.

## 1. The gate: green with the file tracked, red in Check

**What you will see:**
`docs/design/specs/README.md:21: broken link: entry-format/v1.md`.

**Why:** Check applies `patch.diff` with a plain `git apply`
(`src/pdca_harness/worktree.py:510`), so a file the patch adds is not tracked.
The docs check accepts only links to tracked files
(`.github/docs-check/docs_links.py:291`). Every patch that adds a document and
links to it fails this way. It is the bug found in issue_92 and already filed:
https://github.com/eduralph/pdca-harness/issues/1119
(`process/act-log.md:193-197`).

I rebuilt Check's tree to be sure that nothing else is wrong. Only the docs
checks ran in the last three trees, not the full gate.

| Tree | Result |
|---|---|
| Worktree with the new file tracked, full `nox -s gate` | exit 0; 198 links, 0 broken |
| Base + plain `git apply`, as Check does it | 186 links, **1 broken**: the README row, nothing else |
| Base + `git apply --intent-to-add` | 198 links, 0 broken |
| Base + plain `git apply`, README row as code instead of a link | 185 links, 0 broken |

**To confirm it yourself**, in a clean checkout of `3e067b0`:

```sh
git apply <bundle>/patch.diff
git add -N docs/design/specs/entry-format/v1.md
nox -s gate
```

**Why the link is still there after three red rounds.** The sign-off rationale
of each round asks for a full green gate with the specification indexed, and not
for another link. That run is the first row of the table. The index links to
the review file in the same way (`docs/design/specs/README.md:20`), and a
committed tree passes.

What I ruled out:

- **The README row as code** (`entry-format/v1.md` in backticks, one line).
  Check turns green because there is no link left to check. The index then has
  no link until a later PR adds one. If you prefer the green gate, change that
  line; it is tested (last row of the table).
- **`docs_links.py` also accepts untracked files** (one line, `:291`). That is a
  third changed file, which criterion 5 excludes. A document that someone forgot
  to commit would then pass locally and fail in CI.
- **The README row in a later PR.** Criterion 5 asks for it in this one.

NEEDS-HUMAN external dependency: gate-worktree-tracks-added-files — Check's tree does not track a file the patch adds, so C4-ci reports a false broken link at docs/design/specs/README.md:21 (eduralph/pdca-harness#1119). With the file tracked, the full nox -s gate passes; evidence and commands are in build-notes.md section 1.

```toml
[[doctor.checks]]
id    = "gate-worktree-tracks-added-files"
cmd   = "grep -Eq '\"(--index|--intent-to-add|-N)\"' src/pdca_harness/worktree.py"
hint  = "eduralph/pdca-harness#1119: _apply runs a plain `git apply`, so a file a patch adds is untracked when the gate runs. `git apply --intent-to-add` tracks it."
level = "WARN"
```

The command exits 1 today and 0 once the option is there; I tried both. I tested
`--intent-to-add` in a private copy of that step, with an empty object directory
as the harness uses, and not in the harness itself.

## 2. Decisions for you

### 2.1 Control characters go into the ledger as they are

R5 escapes seven characters. Every other control character is written as it is:
U+0000, U+001B (ESC), U+202E (reverses the text after it) and so on. *Open
questions* 8 lists this as "to confirm".

**Why:** criterion 3 asks that the loaded text equals the input, character by
character. Beancount has no escape by number (`\x41` loads as `x41`), so there
is no other way to keep such a character.

**It can really happen.** I asked the project's own statement reader: it keeps
all twelve characters I tried in a `MEMO`, U+0000, U+001B and U+202E among them
(Appendix C). It even turns the text `&#27;` into a real ESC. For an incoming
transfer the sender writes that text. I do not know what the banks filter.

**What it costs:**

- The review file shows U+FFFD in place of the character
  (`src/autobook/pipeline/review_file.py:453`), so you approve a line that does
  not show what the ledger gets.
- `bean-format` 3.2.3 stops with an error on U+000B, U+001C to U+001E, U+0085,
  U+2028 and U+2029. The ledger still loads.
- Some tools treat a file with U+0000 as binary, and a terminal may act on ESC.

**The other choices:** write U+FFFD, as the review file does, or queue the row.
U+FFFD goes against criterion 3. Which rows are booked at all is not for this
document to say (0005 §10.3). So I chose neither for you.

I would lean towards U+FFFD: the ledger then holds what you saw when you
approved the row. It costs one more row in R5's table, a new E9 and a changed
criterion. The set of characters also has to be fixed: the review file goes by
Unicode category, and those differ a little between Unicode versions.

### 2.2 Two documents are out of date after this patch

- `docs/design/README.md:29`: "That format is specified when the ledger writer
  is built."
- `docs/design/architecture/05-building-block-view.md:2275-2276`: "they get a
  specification under `docs/design/specs/` when the writer is built."

AGENTS.md:680-684 calls such updates "a merge requirement, not a follow-up" and
names "the format of a written entry". Criterion 5 allows two changed files
only. I followed the brief. The diff in Appendix D is ready: on top of the patch
it gives 200 links, 0 broken, and no spelling error. Apply it in the same PR or
in the next one.

### 2.3 Not decided here

#106 (payee and narration) and #107 (one owned file or one per year) are listed
as not decided, and no rule decides them. The 14 other points under *Open
questions* are choices of v1 that you should confirm before v1 becomes stable.

## 3. What changed since round 3

**No byte rule changed.** This round's rules give round 3's stated bytes for all
eleven entries (compared by script). Only the input of E8 is new, and S1 and S2
were added. The two text findings of round 1 (a zero part in E10, and R10's
sentence on undo) stay fixed.

Corrected:

- **R5 said something false about Beancount.** A backslash before a line feed is
  an error and not "that character alone". Measured with 13,392 characters.
- **R1 clashed with R3 and H4.** It said that Autobook must not write CR LF,
  while `init --rebuild` keeps a CR LF that is already there. R1 now speaks of
  the lines Autobook adds.
- **R3 seemed to cover `init --rebuild`**, which by definition finds another
  store's UUID. It now speaks of a run and the store it opened.

Added:

- **S1 and S2**, vectors for the entry's span. R9 had none, and criterion 2 asks
  for one for each rule.
- A table of each rule with its vectors.
- E8 has all the characters that criterion 2 names in one text. Its payee now
  ends with a backslash, the case that breaks a naive escape.
- "Digit" is defined, so that a digit of another script is not one. A document
  URL is not empty.
- *Open questions* name more consequences: two blank lines after an undo in the
  middle, a refusal where line 1 has any other form, CR LF on line 1, no version
  line in the file, and the costs in section 2.1.

## 4. Evidence

### The three questions

**(a) Does it go red without the change?** Yes.

- On the base, `docs/design/specs/entry-format/v1.md` does not exist.
- The checks can fail. I damaged one place in the specification at a time, 15
  times. The byte comparison (3b) went red all 15 times. The load (3) went red
  for 7 and stayed green for 8, which is why the brief asks for both.

| Damage | Bytes (3b) | Load (3) |
|---|---|---|
| nothing | green | green |
| E10: one alignment space fewer | red: E10 | green |
| E8: `\b` stated as `\q` | red: E8 | red: E8 |
| E8: `\\n` stated as `\n` | red: E8 | red: E8 |
| E8: payee's last backslash not escaped | red: E8 | red: E8 |
| E9: NUL left out | red: E9 | red: E9 |
| E9: accent composed | red: E9 | red: E9 |
| E4: document before value date | red: E4 | red: E4 |
| E3: destinations sorted | red: E3 | red: E3 |
| E11: zero with a sign | red: E11 | green |
| E2: thousands separator | red: E2, A7 | green |
| H1: UUID in upper case | red: H1, H3[1], H4 | green |
| H4: CR LF of line 1 turned into LF | red: H4 | green |
| A4: separator written as CR LF | red: A4 | green |
| S1: separator removed with the entry | red: S1 | green |
| S2: separator removed with the entry | red: S2 | green |

**(b) Is it the production code?** Partly.

- Criterion 3 uses Autobook's own reader (`src/autobook/book/reader.py`:
  `read`, `load` and `owned_file_problems`) and Beancount 3.2.3.
- **There is no writer yet**: `applier.py` and `undo.py` are 16-line stubs. The
  renderer for 3b is a stand-in, as the brief asks. It shows that the rules and
  the vectors agree. It does not show that Autobook writes these bytes; #38 has
  to run the vectors against its writer.
- I wrote both the renderer and this round's text, so the comparison is not
  independent.

**(c) Do the inputs hold the hard cases?** Yes.

- Texts: all seven escapes in one text, a payee that ends with a backslash,
  U+0000, ESC, U+202E, U+2028, and both forms of `é`.
- Files: no final line feed, a line feed, a blank line, CR LF with and without a
  blank line, and a last line of spaces.
- The gate failure itself: rebuilt with the file untracked, as Check does it.

### Beyond the vectors

- **Random files:** 3000 files, 22,489 entries appended, 15,989 undone, 18,000
  loads. No difference in any field, and no existing byte changed. The same run
  goes red for each of six rules that I broke on purpose.
- **Inputs:** all eleven could be booked under 0005: ID form, at least two
  postings, sum zero in cents, one currency, no zero part in a split. E1 is the
  example of 0005 §10.2, byte for byte.
- **Quotes:** the eight passages quoted from 0005 are verbatim.

### Commit hooks

- **Spelling, docs lint and links** pass, as part of the gate.
- **Secret scan:** `gitleaks` 8.21.2 finds nothing in either file, and it does
  find a planted key.
- **Not run:** the hook's pinned `gitleaks` 8.30.1. `pre-commit` could not fetch
  it, because the sandbox refuses the connection to GitHub. The hook runs that
  version when you commit, if it is activated in your clone.
- **Machine-local files:** neither path matches the hook's rule.

### Target review rubric

I read the diff against each class in AGENTS.md:691-762 and found nothing. The
classes it touches are Money (integer cents, an explicit amount and currency on
every posting), Ledger writes (append only, transactions only) and Privacy (all
data is synthetic).

## 5. Why the rules are as they are

| Choice | Reason | What I ruled out, and its cost |
|---|---|---|
| Store line on line 1 only | `--rebuild` rewrites exactly that line, so it needs one place | Searching the file: a copied comment further down could decide which store is meant |
| UUID in lower case, compared exactly | One spelling, so comparing bytes is enough | Accepting capitals: every comparison needs a conversion first |
| CR LF accepted at the end of line 1 | An editor that converts line ends would otherwise lock you out of your own ledger | Refusing it: every run stops with exit 2 |
| Line breaks and tabs escaped | Each value stays on one line, so an entry's span is a run of lines | Writing them as they are: Beancount loads that too (measured), but one text then covers several lines |
| Alignment by code points | The same bytes on every machine | Counting screen columns: needs a Unicode width table, and two versions of it give different bytes. Counting bytes: `ö` shifts the column |
| Three spaces after the longest account | It is what the example in 0005 §10.2 has | Another gap: the specification would contradict 0005 |
| Blank line before an entry is not part of it | Undo never removes a byte that you may rely on | Removing it as well: undo has to guess whose blank line it is |

## 6. Sources

Rules in `docs/design/specs/entry-format/v1.md`; sources in
`docs/design/proposals/draft/0005-beancount-ledger.md` unless named.

| Rule | Line | Source |
|---|---|---|
| R1, encoding and lines | `:86` | §10.2 `:1704-1706` leaves the bytes to this document |
| R2, header | `:99` | §10.1 `:1662-1666`, §11.1 `:2594-2595`; option order as in `src/autobook/book/reader.py:134-138` |
| R3, store line | `:122` | §11.1 `:2594-2598`, `:2611-2612` |
| R4, first line | `:146` | §10.2 `:1681-1690` |
| R5, quoted texts | `:165` | §10.2 `:1704`; Beancount measured |
| R6, metadata | `:197` | §10.2 `:1682-1684`, `:1691-1694`, `:1699` |
| R7, postings | `:214` | §10.2 `:1695-1702`, §10.3 `:1711-1713` |
| R8, amounts and alignment | `:228` | §10.2 `:1697-1698`, example `:1674-1678` |
| R9, span | `:259` | §10.1 `:1669`, §10.5 `:2400-2401` |
| R10, appending | `:270` | §10.1 `:1667-1669` |

The wording of R5 follows R7 and R11 of the review-file specification
(`docs/design/specs/review-file/v1.md:1254`, `:1496`). I read §10.1, §10.2,
§10.5, §11.1 and §11.3 against the final text and found no contradiction.

**Prior art:** no commit on any local ref touches an entry-format path, and
`docs/design/specs/README.md` was changed by `aa45ca3` and `6f60862` only. I
could not search the GitHub tracker from here: there is no login in the sandbox,
and the anonymous limit was used up.

## 7. Housekeeping

- `git status` in the worktree lists the two files of the patch, and also
  `.mcp.json` and entries under `.claude/`. Those are placeholders of my sandbox
  and are not in the patch.
- I made one empty directory outside my two roots, `/tmp/claude-1000/prev`,
  before I noticed the rule against it. It is still there.

## Appendix A. The renderer (criterion 3b) and its output

Written from *Requirements* and the terms that *Conventions* defines. Run with the
Python of the gate's test session: `.nox/test-3-14/bin/python render.py
docs/design/specs/entry-format/v1.md`.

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


def span(data, proposal_id):  # R9: found in the file by its definition, not by its bytes
    lines, key = lines_of(data), b"  autobook-id: " + quoted(proposal_id) + b"\n"
    first = lines.index(key) - 1  # R6: the ID directly follows the date line
    last = first + 1
    while last + 1 < len(lines) and lines[last + 1].startswith(b"  "):
        last += 1
    start = sum(map(len, lines[:first]))
    return start, start + sum(map(len, lines[first : last + 1]))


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
            start, end = span(data, ids[given["entry"]]["id"])
            assert data[start:end] == entry(ids[given["entry"]])
            out.append((name, {"file": data, "entry": given["entry"]}, data[:start] + data[end:],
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

It loads the bytes the specification states, not the renderer's, and compares every
field. It needs `render.py` beside it: `python load.py SPEC.md WORKDIR`.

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

## Appendix C. What the statement reader keeps

A synthetic OFX file with one of these characters in `MEMO`, read with
`autobook.pipeline.statement_source.read_statements`. The control, a plain text, comes
back unchanged.

````text
U+0000  kept  'A\x00B'
U+0008  kept  'A\x08B'
U+0009  kept  'A\tB'
U+000A  kept  'A\nB'
U+000B  kept  'A\x0bB'
U+000D  kept  'A\rB'
U+001B  kept  'A\x1bB'
U+007F  kept  'A\x7fB'
U+0085  kept  'A\x85B'
U+200B  kept  'A\u200bB'
U+2028  kept  'A\u2028B'
U+202E  kept  'A\u202eB'
&#0; &#27; written as references: 'A&#0;B\x1bC'
````

## Appendix D. Follow-up for the two documents (section 2.2)

Not in the patch. It applies on top of it.

````diff
diff --git a/docs/design/README.md b/docs/design/README.md
index 9e388da..aba0e38 100644
--- a/docs/design/README.md
+++ b/docs/design/README.md
@@ -26,9 +26,9 @@ contract between what writes the review file and what reads it back. The class
 (ADR-0004) is also for formats that must outlive the software that wrote them.
 Under proposal 0005 Autobook writes entries into a plain-text ledger that the
 user, Beancount and Fava also read, and its own undo depends on their exact
-form. That format is specified when the ledger writer is built. The staging
-table stays internal and disposable. A shareable rule-pack format would be a
-later candidate.
+form. The [entry-format specification](specs/entry-format/v1.md), also a draft,
+fixes that form. The staging table stays internal and disposable. A shareable
+rule-pack format would be a later candidate.
 
 ### 1. Decision records (`adr/`)
 
diff --git a/docs/design/architecture/05-building-block-view.md b/docs/design/architecture/05-building-block-view.md
index 3fea8fd..a41f284 100644
--- a/docs/design/architecture/05-building-block-view.md
+++ b/docs/design/architecture/05-building-block-view.md
@@ -2272,8 +2272,8 @@ two decimals; a float never reaches `Decimal`. The currency is read from the
 statement and checked against both accounts' `open` directives; none is
 hard-coded. A linked bill adds `autobook-doc: "<URL>"`. The exact bytes (key
 names, ordering, quoting, the header of the owned file) are a contract with
-other tools and with undo; they get a specification under `docs/design/specs/`
-when the writer is built.
+other tools and with undo; the draft
+[entry-format specification](../specs/entry-format/v1.md) fixes them.
 
 **Why the writer checks the sum itself.** Beancount's own balance check is
 tolerant: it infers a tolerance of half the last printed digit, so two-decimal
````
