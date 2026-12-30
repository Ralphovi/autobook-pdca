# Build notes: issue 300, entry-format specification v1

Base: `main` at `3e067b0`.

## The change

| Where | What |
|---|---|
| `docs/design/specs/entry-format/v1.md:1-742` (new) | The specification: R1 to R10 (`:84-291`), versioning (`:293`), vectors (`:303-679`), open questions (`:681`) |
| `docs/design/specs/README.md:21` | The index row, v1, draft |

No code and no edit to 0005. No test file (the brief names none), so C4-verify should
report UNVERIFIABLE. That is expected.

Sources, on the base (`0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`):

- R2: 0005 `:1662-1666` (header options), `:2594-2598` (store UUID). The option order is
  the one in `src/autobook/book/reader.py:132-139`.
- R3: 0005 `:2594-2598`, `:2611`.
- R4, R6, R7, R8: 0005 `:1671-1706`. The ID pattern is `src/autobook/contracts.py:112-114`.
- R9, R10: 0005 `:1667-1669`, `:2400-2401`.
- Wording of R1 and R5 follows `docs/design/specs/review-file/v1.md` R7 (`:1254`) and
  R11 (`:1496`).

## Decisions, and what I ruled out

**Other control characters are written raw.** This is the one I would look at first at
sign-off. Beancount has escapes for `\b \f \n \r \t` only; any other `\X` loads as `X`,
and there is no `\u` or `\x`. The narration comes from statement text, which 0005 keeps
verbatim (`:353-356`), so someone who writes a transfer reference can put a bidi control
or an ESC into the ledger file, where an editor or a terminal may display it
misleadingly. I kept them raw because criterion 3 requires the loaded text to equal the
input character by character. The alternative is U+FFFD, as review-file R11 does: in the
specification that is a few lines in R5 plus a changed E9, and criterion 3 would have to
allow the difference. It is open question 8.

**The store line is strictly line 1.** A comment the user puts above it makes every run
refuse the file (open question 5). Searching the whole file instead would need a rule for
two store lines, and `--rebuild` would have to choose one.

**Alignment is per entry**, with a three-space minimum. It reproduces 0005's example byte
for byte (vector E1). Aligning across the file would make an entry's bytes depend on
other entries, while the writer only appends (0005 `:1669`).

**The header ends without a blank line.** R10 supplies the blank line before the first
entry, so the header needs no second rule.

**Entry data preconditions** (two or more postings, one currency, zero sum) are stated in
*Conventions* as given by 0005, not as R-rules. A refusal has no output bytes, so it could
not have a vector that is valid Beancount.

## What I measured (Beancount 3.2.3)

- Through the project's reader: one narration and one `autobook-doc` holding every Unicode
  scalar value except the seven escaped ones (1,112,057 characters, U+0000 included)
  loaded with no error and equal to the input.
- `\b \f \n \r \t` load as control characters. Every other `\X` over printable ASCII
  loads as `X`.
- `""` as payee loads as `''`; one string only loads as payee `None`.
- Root-name options must come before the entries that use the renamed roots. The header
  is at the top of the file, so this holds.
- A booked entry carries `__tolerances__` in its metadata. Beancount adds it; it is not
  in the file. The load check leaves it out, with `filename` and `lineno`.

## Refuting the check

**(a) Genuine red?** Yes. On the base the file is absent
(`git cat-file -e HEAD:docs/design/specs/entry-format/v1.md` fails), so both scripts below
have nothing to read. I also broke copies of the final specification:

- One alignment space removed from E3's expected text: the renderer reports
  `E3[0] DIFFERENT`, 1 difference. The load check reports 0 failures, so the load alone
  cannot see layout.
- `\b` changed to `\q` in E8's expected text: the load check reports
  `narration: '...fourqfive...' != '...four\x08five...'`, and the renderer 1 difference.

**(b) Production path?** There is no production code: the writer is not built (#38). The
load check uses Autobook's own `reader.read`, `reader.owned_file_problems` and
`reader.load`, and loads the specification's expected bytes, not the renderer's output.
The renderer is a stand-in by design (criterion 3b). It shows that the rules and the
vectors agree, not that any future writer conforms. I wrote both it and the rules, so it
cannot catch a misreading we share: it is not an independent implementation.

**(c) Fixture includes the fault?** Yes. The vectors hold the hard inputs themselves: all
seven escapes, raw NUL, ESC, U+2028 and a bidi control, CR LF files, a file without a
final LF, and a non-ASCII account wider on screen than its code-point count.

## Gate

`engine/nox.sh gate` against the worktree: exit 0. fmt, lint, types, test-3.14
(3196 passed, 15 deselected), licences, typos and docs succeeded. No edit to the patch followed that
run. `typos` first flagged an escape in E9 (`Caf\u00e9`), which I
shortened to `e\u0301 \u00e9` before the gate run.

**One thing that can turn C4-ci red for no fault of the patch.** `docs_links.py` counts
only tracked files. With the new specification untracked it reports
`docs/design/specs/README.md:21: broken link: entry-format/v1.md`; with `git add -N` it
reports 0 broken. I left the worktree with the file intent-to-add. A tree where the patch
is applied by plain `git apply` needs the same before the docs session. A committed tree
(publish, GitHub CI) is unaffected.

**Criterion 5.** `git status --porcelain --untracked-files=all` here also lists
`.claude/*` and `.mcp.json`. They are the sandbox's placeholders (character devices), not
part of the patch. Without them:

```
 M docs/design/specs/README.md
 A docs/design/specs/entry-format/v1.md
```

**Housekeeping.** My first Beancount probes (`probe_escapes.py`, `probe2.py` to
`probe4.py`, and a temporary ledger) went into `$TMPDIR`, outside the roots I was given. I
left them there. The later scripts and their output are in the Do output directory.

## Criterion 3b: the throwaway renderer

Run as `python3 throwaway_renderer.py docs/design/specs/entry-format/v1.md`.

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
vectors: 21, sections: 21, differences: 0
```

## Criterion 3: loading every vector with the project's reader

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
    postings=[('Aktiva:Bank:Girokonto', '-0.05 EUR'), ('Ausgaben:Haushalt', '0.05 EUR'), ('Ausgaben:Bank', '0.00 EUR')]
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
