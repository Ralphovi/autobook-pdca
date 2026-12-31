# Build notes: issue 300, entry-format specification v1 (iteration 2)

Base: `main` at `3e067b0`.

## The change

| Where | What |
|---|---|
| `docs/design/specs/entry-format/v1.md` (new, 767 lines) | The specification: R1 to R10, versioning, 22 vectors, open questions |
| `docs/design/specs/README.md:21` | The index row, v1, draft |

No code, no edit to 0005 and no test file (the brief names none), so C4-verify should report
UNVERIFIABLE. That is expected.

## What changed since iteration 1

1. **R10, undo sentence** (`v1.md`, R10, fourth paragraph). It said that an entry appended
   after an undo always finds the blank line. That is false when the undone entry was not
   the last thing in the file. The text now separates the two cases. The table and the
   vectors did not change. Checked with the renderer's own `separator` on a plain, a no-LF
   and a CR LF file (output below).
2. **E10 and E11** (vectors). The old E10 had a split part of 0 cents, which neither the
   review parser (`src/autobook/pipeline/review_parser.py:528-539`) nor the rules
   (`src/autobook/pipeline/rules.py:493`, `:783-790`) lets through. E10 is now -5, 4 and 1
   cents. The rule "zero has no sign" still needs a vector, so E11 is a statement line of
   `0.00` booked to one account. I chose bookable inputs over a "renderer-only" label because
   such an input exists: see *Bookable inputs*.
3. **Open question 8** has two more facts for the human who decides it: the review shows
   U+FFFD where the entry gets the character itself
   (`src/autobook/pipeline/review_file.py:78-82`), and a terminal may act on U+001B. The
   choice itself is unchanged. It was deferred to sign-off, not to this build.
4. **The red gate**: next section. The patch cannot fix it.

## The gate: green here, and it will be red again in Check

`engine/nox.sh gate` on the final text, with the new file tracked (`git add -N`): exit 0.

```
================ 3196 passed, 15 deselected in 91.12s (0:01:31) ================
docs_links: 198 relative links in 45 Markdown files, 0 broken
adr_index: 7 ADRs, 0 problems
nox > * gate: success
nox > * fmt: success
nox > * lint: success
nox > * types: success, took 2 seconds
nox > * test-3.14: success, took 2 minutes
nox > * licences-3.14: success, took 9 seconds
nox > * typos: success
nox > * docs: success, took a second
exit 0
```

No edit to the patch followed that run. My first run in this session failed in types, test
and licences, because the sandbox refused pip the package index; the run above is the same
command with `pypi.org` and `files.pythonhosted.org` allowed.

**Check will most likely report `docs: failed` again, for a reason outside the patch.**
`.github/docs-check/docs_links.py:291` accepts a link only when `git ls-files` lists its
target. The driver rebuilds the lane's index from the base commit
(`src/pdca_harness/worktree.py`, `_checkout`) and applies the patch with a plain `git apply`
(`_apply`), so a file the patch adds is untracked. My own `git add -N` does not survive that.
I reproduced both states with the same files on disk and only the index different:

```
index = base:           docs/design/specs/README.md:21: broken link: entry-format/v1.md
                        docs_links: 186 relative links in 44 Markdown files, 1 broken
new file tracked (-N):  docs_links: 198 relative links in 45 Markdown files, 0 broken
```

This is the known harness bug in `process/act-log.md:191-195` (issue_92), filed as
https://github.com/eduralph/pdca-harness/issues/1119. A committed tree (publish, GitHub CI)
is not affected. Another build round cannot turn it green.

Ruled out, since each only hides the problem:

- Not linking the file from the index, or hiding the link from the checker: criterion 5 needs
  the row, and the checker would then test nothing.
- Making `docs_links.py` count untracked files, a one-line change (`"ls-files", "-z"` gets
  `"--cached", "--others", "--exclude-standard"`): criterion 5 allows two files only, and the
  checker would then pass a link to a file someone forgot to commit.

To settle it by hand, in a tree with the patch applied:
`git add -N docs/design/specs/entry-format/v1.md`, then `engine/nox.sh gate`.

NEEDS-HUMAN external dependency: gate worktree that tracks the files a patch adds (pdca-harness#1119) — C4-ci cannot go green in Check for this patch: the docs link checker reads `git ls-files`, and the driver leaves the new specification untracked. Confirm with `git add -N docs/design/specs/entry-format/v1.md` and `engine/nox.sh gate` (exit 0 here), or in GitHub CI

```toml
[[doctor.checks]]
id    = "gate-worktree-tracks-added-files"
cmd   = '''grep -Eq '"apply", "--index"|"add", "-N"' src/pdca_harness/worktree.py'''
hint  = "the gate worktree applies patch.diff without --index, so a target check that reads `git ls-files` does not see added files (eduralph/pdca-harness#1119)"
level = "WARN"
```

It exits 1 today. It is a text match on the harness source, so adapt it to the form the fix
takes.

## Decisions kept from iteration 1

Sources (`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` on the base):

- R2: 0005 `:1662-1666`, `:2594-2598`. The option order is the one in
  `src/autobook/book/reader.py:132-139`.
- R3: 0005 `:2594-2598`, `:2611`.
- R4, R6, R7, R8: 0005 `:1671-1706`. The ID pattern is `src/autobook/contracts.py:112-114`.
- R9, R10: 0005 `:1667-1669`, `:2400-2401`.
- E11, "a part of a split is never zero": 0005 `:3006-3008`.
- The wording of R1 and R5 follows `docs/design/specs/review-file/v1.md` R7 and R11.

**Other control characters are written raw.** Look at this one first at sign-off. Beancount
has escapes for `\b \f \n \r \t` only; any other `\X` loads as `X`, and there is no
escape by number. Someone who writes a transfer reference can so put a bidi control or an ESC
into the ledger file. I kept them raw because criterion 3 requires the loaded text to equal
the input character by character. The alternative is U+FFFD, as review-file R11 does: a few
lines in R5 and a changed E9, and criterion 3 would have to allow the difference.

**The store line is strictly line 1.** A comment the user puts above it makes every run
refuse the file. Searching the whole file instead would need a rule for two store lines.

**Alignment is per entry**, with at least three spaces. It reproduces 0005's example byte for
byte (E1). Aligning across the file would make an entry's bytes depend on other entries,
while the writer only appends.

**The preconditions of the entry data** (two or more postings, one currency, zero sum) are in
*Conventions*, as given by 0005. A refusal has no output bytes, so it cannot have a vector.

## Refuting the check

**(a) Genuine red?** Yes. On the base the file is absent
(`git cat-file -e HEAD:docs/design/specs/entry-format/v1.md` exits 128), so the scripts have
nothing to read. Two broken copies of the final text also go red:

- One alignment space removed from E10: the renderer reports `E10[0] DIFFERENT`. The load
  check reports 0 failures, so a load alone cannot see layout.
- `\b` changed to `\q` in E8's expected text: the renderer reports `E8[0] DIFFERENT`, and the
  load check a narration with `fourqfive` where the input has `four\x08five`.

**(b) Production path?** There is no writer yet (#38). The load check uses Autobook's own
`reader.read`, `reader.owned_file_problems` and `reader.load`, on the specification's expected
bytes and not on the renderer's output. The bookable check uses the production rule engine,
review writer and parser, and `autobook propose`. The renderer is a stand-in by design
(criterion 3b): it shows that rules and vectors agree, not that a future writer conforms. I
wrote both it and the rules, so it cannot catch a misreading they share. It is not an
independent implementation.

**(c) Fixture includes the fault?** Yes. The vectors hold the hard inputs: all seven escapes,
raw NUL, ESC, U+2028 and a bidi control, CR LF files, a file without a final LF, and a
non-ASCII account. The bookable check has the old E10 as its control, and it is refused.

## Commit-readiness

`gitleaks stdin` on the new file: no leaks. No trailing white space. The patch applies to
the base. The typos and docs sessions are in the gate run above.

**Criterion 5.** `git status --porcelain --untracked-files=all` lists the two files below. It
also lists `.mcp.json` and entries under `.claude/`: these are the sandbox's placeholders and
not part of the patch.

```
 M docs/design/specs/README.md
 A docs/design/specs/entry-format/v1.md
```

**Left behind.** While I looked at the lane's git directory I created an empty file `xx_test`
in `.git/worktrees/autobook.pdca-wt-l1/`. It has no effect. The throwaway scripts and their
work files are in the Do output directory, and one helper script is in `$TMPDIR`. I deleted none of them.

## Criterion 3b: the throwaway renderer

````python
"""Throwaway: render every vector of the entry-format spec from R1-R10 alone.

usage: python3 throwaway_renderer.py SPEC.md
"""

import json
import re
import sys

ESCAPES = {
    "\\": "\\\\",
    '"': '\\"',
    "\n": "\\n",
    "\r": "\\r",
    "\t": "\\t",
    "\b": "\\b",
    "\f": "\\f",
}
ROOT_OPTIONS = ("assets", "liabilities", "equity", "income", "expenses")


def quoted(text):  # R5
    return '"' + "".join(ESCAPES.get(c, c) for c in text) + '"'


def header(store, roots):  # R2
    lines = [f"; autobook-store: {store}"]
    lines += [f'option "name_{n}" {quoted(v)}' for n, v in zip(ROOT_OPTIONS, roots)]
    return "".join(line + "\n" for line in lines).encode()


STORE_LINE = re.compile(
    rb"; autobook-store: ([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})"
)


def line1_content(data):  # Conventions: line, line end, content
    lf = data.find(b"\n")
    if lf < 0:
        return data, len(data)
    end = lf - 1 if data[:lf].endswith(b"\r") else lf
    return data[:end], end


def read_store(data):  # R3
    match = STORE_LINE.fullmatch(line1_content(data)[0])
    return match.group(1).decode() if match else None


def rewrite_store(data, store):  # R3
    assert read_store(data) is not None
    start = len(b"; autobook-store: ")
    return data[:start] + store.encode() + data[start + 36 :]


def amount(cents):  # R8
    whole, rest = divmod(abs(cents), 100)
    return ("-" if cents < 0 else "") + f"{whole}.{rest:02d}"


def span(e):  # R4, R6, R7, R8
    first = [e["date"], "*"]
    if e["payee"] is not None:
        first.append(quoted(e["payee"]))
    first.append(quoted(e["narration"]))
    lines = [" ".join(first), "  autobook-id: " + quoted(e["id"])]
    if e["value_date"] is not None:
        lines.append("  autobook-value-date: " + e["value_date"])
    if e["doc"] is not None:
        lines.append("  autobook-doc: " + quoted(e["doc"]))
    widest = max(len(a) for a, _, _ in e["postings"])
    longest = max(len(amount(c)) for _, c, _ in e["postings"])
    for account, cents, currency in e["postings"]:
        number = amount(cents)
        gap = (widest - len(account)) + 3 + (longest - len(number))
        lines.append(f"  {account}{' ' * gap}{number} {currency}")
    return "".join(line + "\n" for line in lines).encode("utf-8")


def separator(data):  # R10
    if not data.endswith(b"\n"):
        return b"\n\n"
    body = data[:-2] if data.endswith(b"\r\n") else data[:-1]
    last_blank = body == b"" or body.endswith(b"\n")
    return b"" if last_blank else b"\n"


# ---- reading the vectors out of the spec -------------------------------------------


def unmarked(text):
    return re.sub(r"⟨U\+([0-9A-F]{4})⟩", lambda m: chr(int(m.group(1), 16)), text)


def sections(spec):
    conformance = spec.split("\n## Conformance\n", 1)[1].split("\n## Open questions\n")[0]
    out = {}
    for part in re.split(r"^### ", conformance, flags=re.M)[1:]:
        name = re.match(r"(A1 to A7|[HE]\d+)", part).group(1)
        out[name] = part
    for a in re.split(r"^\*\*(?=A\d\.)", out.pop("A1 to A7"), flags=re.M)[1:]:
        out[a[:2]] = a
    return out


def blocks(section):
    """(language, body) of every fenced block, the body with its last LF."""
    return re.findall(r"^```(\w*)\n(.*?)^```\n", section + "\n", flags=re.M | re.S)


def expand(items, H, spans):
    named = {"H": H, "H-CRLF": H.replace(b"\n", b"\r\n"), **spans}
    return b"".join(named.get(i, i.encode("utf-8")) for i in items)


def vectors(path):
    """name -> dict(input=..., expected=bytes or value, got=bytes or value)."""
    spec = open(path, "rb").read().decode("utf-8")
    secs = sections(spec)
    result, spans = {}, {}
    for name in ("H1", "H2"):
        (_, inp), (_, text) = blocks(secs[name])
        inp = json.loads(inp)
        result[name] = [(header(inp["store"], inp["roots"]), unmarked(text).encode())]
    H = result["H1"][0][1]
    for name in sorted((n for n in secs if n.startswith("E")), key=lambda n: int(n[1:])):
        (_, inp), (_, text) = blocks(secs[name])
        inp = json.loads(inp)
        spans[name] = unmarked(text).encode("utf-8")
        result[name] = [(span(inp), spans[name])]
    ((_, inp),) = blocks(secs["H3"])
    result["H3"] = [
        (read_store(expand(c["file"], H, spans)), c["store"]) for c in json.loads(inp)
    ]
    (_, inp), (_, after) = blocks(secs["H4"])
    inp = json.loads(inp)
    result["H4"] = [
        (
            rewrite_store(expand(inp["file"], H, spans), inp["store"]),
            expand(json.loads(after), H, spans),
        )
    ]
    rendered = {n: result[n][0][0] for n in spans}
    for name in (f"A{i}" for i in range(1, 8)):
        (_, inp), (_, out) = blocks(secs[name])
        inp = json.loads(inp)
        data = expand(inp["file"], H, spans)
        got = data
        for entry in inp["entries"]:
            got += separator(got) + rendered[entry]
        result[name] = [(got, data + expand(json.loads(out)["appended"], H, spans))]
    return result, secs


if __name__ == "__main__":
    result, secs = vectors(sys.argv[1])
    bad = 0
    for name, cases in result.items():
        for index, (got, expected) in enumerate(cases):
            same = got == expected
            bad += not same
            size = f"{len(got)} bytes" if isinstance(got, bytes) else f"value {got}"
            print(f"{name}[{index}] {'same' if same else 'DIFFERENT'} ({size})")
            if not same:
                print("   got     ", repr(got))
                print("   expected", repr(expected))
    print(f"vectors: {len(result)}, sections: {len(secs)}, differences: {bad}")
    sys.exit(1 if bad else 0)
````

Output on the final specification:

```
H1[0] same (234 bytes)
H2[0] same (219 bytes)
E1[0] same (186 bytes)
E2[0] same (172 bytes)
E3[0] same (304 bytes)
E4[0] same (245 bytes)
E5[0] same (159 bytes)
E6[0] same (135 bytes)
E7[0] same (138 bytes)
E8[0] same (275 bytes)
E9[0] same (160 bytes)
E10[0] same (185 bytes)
E11[0] same (146 bytes)
H3[0] same (value 0f8e4a2c-5b1d-4c7a-9e36-2a4b6c8d0e1f)
H3[1] same (value 0f8e4a2c-5b1d-4c7a-9e36-2a4b6c8d0e1f)
H3[2] same (value None)
H3[3] same (value None)
H3[4] same (value None)
H4[0] same (266 bytes)
A1[0] same (448 bytes)
A2[0] same (421 bytes)
A3[0] same (421 bytes)
A4[0] same (427 bytes)
A5[0] same (428 bytes)
A6[0] same (424 bytes)
A7[0] same (594 bytes)
vectors: 22, sections: 22, differences: 0
```

## Criterion 3: loading every vector with the project's reader (Beancount 3.2.3)

````python
"""Throwaway: load every vector of the entry-format spec with Autobook's reader.

usage: python3 throwaway_load_check.py SPEC.md WORKDIR   (needs autobook on PYTHONPATH)

The bytes loaded are the specification's expected texts, not the renderer's output.
"""

import datetime
import json
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

import throwaway_renderer as r
from autobook.book import reader

GERMAN = ["Aktiva", "Verbindlichkeiten", "Eigenkapital", "Einnahmen", "Ausgaben"]
DEFAULT = ["Assets", "Liabilities", "Equity", "Income", "Expenses"]

spec, work = sys.argv[1], Path(sys.argv[2])
result, secs = r.vectors(spec)
H = result["H1"][0][1]
spans = {n: c[0][1] for n, c in result.items() if n.startswith("E")}
inputs = {n: json.loads(r.blocks(secs[n])[0][1]) for n in spans}
failures = 0


def load(owned_bytes, roots, accounts):
    folder = Path(tempfile.mkdtemp(dir=work))
    main = "".join(f'option "name_{n}" "{v}"\n' for n, v in zip(r.ROOT_OPTIONS, roots))
    main += "".join(f"2000-01-01 open {a} EUR\n" for a in sorted(accounts))
    main += 'include "owned.bean"\n'
    (folder / "main.bean").write_bytes(main.encode("utf-8"))
    (folder / "owned.bean").write_bytes(owned_bytes)
    reading = reader.read(folder / "main.bean", [("Aktiva", "Bank", "Girokonto")])
    problems = reader.owned_file_problems(reading, folder / "owned.bean")
    entries, errors, _ = reader.load(folder / "main.bean")
    txns = [e for e in entries if type(e).__name__ == "Transaction"]
    txns.sort(key=lambda e: e.meta["lineno"])
    return list(reading.errors) + [e.message for e in errors], list(problems), txns


def compare(txn, data):
    """Differences between a loaded transaction and the vector's input."""
    meta = {k: v for k, v in txn.meta.items() if k not in ("filename", "lineno", "__tolerances__")}
    wanted = {"autobook-id": data["id"]}
    if data["value_date"] is not None:
        wanted["autobook-value-date"] = datetime.date.fromisoformat(data["value_date"])
    if data["doc"] is not None:
        wanted["autobook-doc"] = data["doc"]
    postings = [(p.account, p.units.number, p.units.currency) for p in txn.postings]
    expected = [(a, Decimal(c).scaleb(-2), cur) for a, c, cur in data["postings"]]
    checks = {
        "date": (txn.date, datetime.date.fromisoformat(data["date"])),
        "flag": (txn.flag, "*"),
        "payee": (txn.payee, data["payee"]),
        "narration": (txn.narration, data["narration"]),
        "metadata": (meta, wanted),
        "postings": (postings, expected),
        "exponents": ([p[1].as_tuple().exponent for p in postings], [-2] * len(postings)),
        "tags/links": ((set(txn.tags), set(txn.links)), (set(), set())),
        "cost/price/flag": (
            [(p.cost, p.price, p.flag) for p in txn.postings],
            [(None, None, None)] * len(postings),
        ),
    }
    return [f"{k}: {a!r} != {b!r}" for k, (a, b) in checks.items() if a != b]


def report(name, owned_bytes, roots, entry_names):
    global failures
    accounts = {p[0] for n in entry_names for p in inputs[n]["postings"]} if entry_names else set()
    errors, problems, txns = load(owned_bytes, roots, accounts)
    diffs = []
    if len(txns) != len(entry_names):
        diffs.append(f"{len(txns)} transactions, wanted {len(entry_names)}")
    for txn, entry in zip(txns, entry_names):
        diffs += compare(txn, inputs[entry])
    failures += bool(errors or problems or diffs)
    print(f"{name}: errors={errors} owned_file_problems={problems} txns={len(txns)} diffs={diffs}")
    for txn in txns if name.startswith("E") else []:
        meta = {k: v for k, v in txn.meta.items() if k not in ("filename", "lineno", "__tolerances__")}
        print(f"    {txn.date} {txn.flag} payee={txn.payee!r} narration={txn.narration!r}")
        print(f"    meta={meta!r}")
        print(f"    postings={[(p.account, str(p.units)) for p in txn.postings]}")


report("H1", result["H1"][0][1], GERMAN, [])
report("H2", result["H2"][0][1], DEFAULT, [])
for name in spans:
    report(name, H + b"\n" + spans[name], GERMAN, [name])
(_, inp), = r.blocks(secs["H3"])
for i, case in enumerate(json.loads(inp)):
    data = r.expand(case["file"], H, spans)
    # H3[0], [3] and [4] are one comment line: no option lines, so default roots.
    roots = GERMAN if b"name_assets" in data else DEFAULT
    report(f"H3[{i}]", data, roots, [])
report("H4 before", r.expand(json.loads(r.blocks(secs["H4"])[0][1])["file"], H, spans), GERMAN, [])
report("H4 after", result["H4"][0][1], GERMAN, [])
for name in (f"A{i}" for i in range(1, 8)):
    entry_names = json.loads(r.blocks(secs[name])[0][1])["entries"]
    report(name, result[name][0][1], GERMAN, entry_names)
print("vectors with a failure:", failures)
sys.exit(1 if failures else 0)
````

Output on the final specification:

```
H1: errors=[] owned_file_problems=[] txns=0 diffs=[]
H2: errors=[] owned_file_problems=[] txns=0 diffs=[]
E1: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-14 * payee=None narration='REWE SAGT DANKE'
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKD', 'autobook-value-date': datetime.date(2026, 7, 12)}
    postings=[('Aktiva:Bank:Girokonto', '-42.90 EUR'), ('Ausgaben:Lebensmittel', '42.90 EUR')]
E2: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-31 * payee=None narration='MUSTER ARBEITGEBER GEHALT'
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKE'}
    postings=[('Aktiva:Bank:Girokonto', '1234567.89 EUR'), ('Einnahmen:Gehalt', '-1234567.89 EUR')]
E3: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-08-03 * payee=None narration='MUSTER MARKT 0815'
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKF', 'autobook-value-date': datetime.date(2026, 8, 1)}
    postings=[('Aktiva:Bank:Girokonto', '-133.45 EUR'), ('Ausgaben:Wohnen:Möbel-Zubehör', '123.40 EUR'), ('Ausgaben:Essen:寿司', '10.00 EUR'), ('Ausgaben:Bank', '0.05 EUR')]
E4: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-14 * payee=None narration='MUSTER VERSAND'
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKG', 'autobook-value-date': datetime.date(2026, 7, 14), 'autobook-doc': 'https://paperless.example/documents/4711/'}
    postings=[('Aktiva:Bank:Girokonto', '-19.99 EUR'), ('Ausgaben:Haushalt', '19.99 EUR')]
E5: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-15 * payee='MUSTER GmbH' narration='Rechnung 1'
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKH'}
    postings=[('Aktiva:Bank:Girokonto', '-5.00 EUR'), ('Ausgaben:Haushalt', '5.00 EUR')]
E6: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-15 * payee=None narration=''
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKJ'}
    postings=[('Aktiva:Bank:Girokonto', '-5.00 EUR'), ('Ausgaben:Haushalt', '5.00 EUR')]
E7: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-15 * payee='' narration=''
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKK'}
    postings=[('Aktiva:Bank:Girokonto', '-5.00 EUR'), ('Ausgaben:Haushalt', '5.00 EUR')]
E8: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-16 * payee='MUSTER "Alpha" \\ Co' narration='one\ntwo\tthree\rfour\x08five\x0csix \\n ; seven'
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKM', 'autobook-doc': 'https://paperless.example/documents/4712/?q="a\\b"'}
    postings=[('Aktiva:Bank:Girokonto', '-5.00 EUR'), ('Ausgaben:Haushalt', '5.00 EUR')]
E9: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-16 * payee=None narration='A\x00B\x1bC\x7fD\x85E\u2028F\u202eG é é'
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKN'}
    postings=[('Aktiva:Bank:Girokonto', '-5.00 EUR'), ('Ausgaben:Haushalt', '5.00 EUR')]
E10: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-17 * payee=None narration='MUSTER ENTGELT'
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKP'}
    postings=[('Aktiva:Bank:Girokonto', '-0.05 EUR'), ('Ausgaben:Haushalt', '0.04 EUR'), ('Ausgaben:Bank', '0.01 EUR')]
E11: errors=[] owned_file_problems=[] txns=1 diffs=[]
    2026-07-31 * payee=None narration='MUSTER ZINSEN'
    meta={'autobook-id': 'AB-01JZ8M3Q6T5W9X2C4V7B1N0PKQ'}
    postings=[('Aktiva:Bank:Girokonto', '0.00 EUR'), ('Einnahmen:Zinsen', '0.00 EUR')]
H3[0]: errors=[] owned_file_problems=[] txns=0 diffs=[]
H3[1]: errors=[] owned_file_problems=[] txns=0 diffs=[]
H3[2]: errors=[] owned_file_problems=[] txns=0 diffs=[]
H3[3]: errors=[] owned_file_problems=[] txns=0 diffs=[]
H3[4]: errors=[] owned_file_problems=[] txns=0 diffs=[]
H4 before: errors=[] owned_file_problems=[] txns=0 diffs=[]
H4 after: errors=[] owned_file_problems=[] txns=0 diffs=[]
A1: errors=[] owned_file_problems=[] txns=1 diffs=[]
A2: errors=[] owned_file_problems=[] txns=1 diffs=[]
A3: errors=[] owned_file_problems=[] txns=1 diffs=[]
A4: errors=[] owned_file_problems=[] txns=1 diffs=[]
A5: errors=[] owned_file_problems=[] txns=1 diffs=[]
A6: errors=[] owned_file_problems=[] txns=1 diffs=[]
A7: errors=[] owned_file_problems=[] txns=2 diffs=[]
vectors with a failure: 0
```

## Bookable inputs

````python
"""Throwaway: can the pipeline produce each entry vector's postings?

usage: python3 throwaway_bookable.py SPEC.md WORKDIR   (PYTHONPATH: src and the repo root)

For each E vector: the rule engine books it from a rule, and the saved-review parser
accepts the same destinations typed by the user. Control: the E10 of iteration 1. Then the
line of E11 goes through `autobook propose` as an OFX file with TRNAMT 0.00.
"""

import datetime
import io
import json
import re
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import throwaway_renderer as r

from autobook import contracts
from autobook.pipeline import review_file as rf
from autobook.pipeline import review_parser as rp
from autobook.pipeline import rules

ROOTS = {"Aktiva": "assets", "Einnahmen": "income", "Ausgaben": "expenses"}
_, secs = r.vectors(sys.argv[1])
cases = {n: json.loads(r.blocks(secs[n])[0][1]) for n in secs if n.startswith("E")}
control = json.loads(json.dumps(cases["E10"]))
for posting, cents in zip(control["postings"], (-5, 5, 0)):
    posting[1] = cents
cases["control: old E10"] = control


def by_rule(e):
    (source, amount, cur), *rest = e["postings"]
    paths = sorted({p[0] for p in e["postings"]})
    coa = contracts.CoaContract(
        tuple(
            contracts.CoaAccount(
                tuple(p.split(":")), ROOTS[p.split(":")[0]], datetime.date(2000, 1, 1), None, ("EUR",)
            )
            for p in paths
        )
    )
    text = "version = 1\nambiguity_flags = []\n[[rule]]\nid = \"x\"\nmatch = { pattern = '^X' }\n"
    if len(rest) == 1:
        text += f'target = "{rest[0][0]}"\n'
    else:
        parts = [f'{{ account = "{a}", type = "fixed", cents = {abs(c)} }}' for a, c, _ in rest]
        text += f"splits = [{', '.join(parts)}]\n"
    row = rules.Row(
        tuple(source.split(":")), "in" if amount > 0 else "out",
        datetime.date.fromisoformat(e["date"]), abs(amount), cur, "X",
    )
    try:
        got = rules.classify(row, rules.loads(text.encode()), coa)
    except rules.RulesError as exc:
        return coa, f"refused: {exc}"
    if got.queued:
        return coa, f"queued: {got.queue_reason.code}"
    if len(rest) == 1:
        return coa, "booked" if got.account == tuple(rest[0][0].split(":")) else "WRONG"
    same = [[":".join(p.account), p.amount_cents] for p in got.postings] == [p[:2] for p in e["postings"]]
    return coa, "booked" if same else "WRONG"


def typed(e, coa):
    (source, amount, cur), *rest = e["postings"]
    date = datetime.date.fromisoformat(e["date"])
    review = rf.write_review_file(
        "01JZ8M3Q6T5W9X2C4V7B1N0PZZ",
        [rf.ReviewRow(proposal_id=e["id"], date=date, amount=amount, currency=cur,
                      source_account=source, description="X")],
    )
    rid = rp.read_review_id(review.text.encode())
    row_id = review.row_ids[e["id"]]
    lines = review.text.splitlines()
    at = next(i for i, x in enumerate(lines) if x.split()[:1] == [row_id])
    shown = lambda c: rf._money(c, cur)  # noqa: E731
    destination = rest[0][0] if len(rest) == 1 else "(split)"
    lines[at] = f"{row_id}  a  {e['date']}  {shown(amount)}  {destination}"
    if len(rest) > 1:
        lines[at + 1 : at + 1] = [
            f"{row_id}.{i}  >  {shown(c)}  {a}" for i, (a, c, _) in enumerate(e["postings"])
        ]
    facts = rp.ReviewFacts(
        rid,
        {e["id"]: rp.ListedRow(row_id, 1, review.baselines.get(e["id"]))},
        {e["id"]: rp.StagedRow(e["id"], date, amount, cur, tuple(source.split(":")), "pending", 1)},
        coa,
    )
    try:
        (got,) = rp.parse_review_file(("\n".join(lines) + "\n").encode(), facts)
    except rp.Refusal as exc:
        return f"refused: {exc}"
    postings = [[":".join(p.account), p.amount] for p in got.splits] or [
        [":".join(got.destination), -amount]
    ]
    return f"accepted ({got.kind})" if postings == [p[:2] for p in rest] else "WRONG"


for name, e in cases.items():
    coa, rule = by_rule(e)
    print(f"{name}: rule {rule}; typed {typed(e, coa)}")

# ---- the 0.00 line through `autobook propose` ----------------------------------------
import pytest  # noqa: E402

from tests import test_admission as ta  # noqa: E402

root = Path(tempfile.mkdtemp(dir=sys.argv[2]))
patch = pytest.MonkeyPatch()
out, err = io.StringIO(), io.StringIO()


def read():
    got = SimpleNamespace(out=out.getvalue(), err=err.getvalue())
    for stream in (out, err):
        stream.seek(0)
        stream.truncate()
    return got


real = sys.stdout
patch.setattr(sys, "stdout", out)
patch.setattr(sys, "stderr", err)
try:
    ta._environment(root, patch)
    world = ta.World(root, patch, SimpleNamespace(readouterr=read))
    data = ta.file_of(
        ta.jan(balance="1000.00", txns=[ta.b.Txn("Z-1", "20260105", "0.00", memo="synthetic zero")])
    )
    result = world.propose(world.put(data))
    rows = world.query("SELECT * FROM proposals")
finally:
    patch.undo()
Path(root / "result.txt").write_text(
    f"propose of a 0.00 line: exit {result.code}, "
    f"rows {[(x.get('amount_cents', x.get('amount')), x.get('status')) for x in rows]}\n{result.err}"
)
print((root / "result.txt").read_text(), file=sys.stderr)
````

Output:

```
E1: rule booked; typed accepted (create)
E2: rule booked; typed accepted (create)
E3: rule booked; typed accepted (create)
E4: rule booked; typed accepted (create)
E5: rule booked; typed accepted (create)
E6: rule booked; typed accepted (create)
E7: rule booked; typed accepted (create)
E8: rule booked; typed accepted (create)
E9: rule booked; typed accepted (create)
E10: rule booked; typed accepted (create)
E11: rule booked; typed accepted (create)
control: old E10: rule refused: rule[1] (id "x"): splits[2].cents: a fixed posting needs a positive whole number of cents, such as 1250; typed refused: review file line 6: a part is not a non-zero amount in whole cents in the row's currency; nothing was recorded
propose of a 0.00 line: exit 0, rows [(0, 'pending')]
```

## R10 after an undo

````python
import json, sys
import throwaway_renderer as r
_, secs = r.vectors(sys.argv[1])
e1, e2 = (r.span(json.loads(r.blocks(secs[n])[0][1])) for n in ("E1", "E2"))
h = json.loads(r.blocks(secs["H1"])[0][1]); H = r.header(h["store"], h["roots"])
def add(f, e): return f + r.separator(f) + e
for name, base in (("H", H), ("no LF", H + b"; c"), ("CRLF", H.replace(b"\n", b"\r\n"))):
    one = add(base, e1); two = add(one, e2)
    print(name, "undo last:", r.separator(two.replace(e2, b"")), "undo first:", r.separator(two.replace(e1, b"")), "before undo:", r.separator(two))
````

Output: the separator the next entry gets:

```
H undo last: b'' undo first: b'\n' before undo: b'\n'
no LF undo last: b'' undo first: b'\n' before undo: b'\n'
CRLF undo last: b'' undo first: b'\n' before undo: b'\n'
```
