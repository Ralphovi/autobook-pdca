# Build notes: issue 301, apply-in / apply-out specification (v1, draft)

All `path:line` below are on the worktree (base `a3bbaf3`, `pdca-integrate: issue_300`).
`0005` means `docs/design/proposals/draft/0005-beancount-ledger.md`.

## What changed

- New: `docs/design/specs/apply-in/v1.md` (status draft, `tracking-issue: "#301"`).
- Changed: `docs/design/specs/README.md`, one index row (`apply-in and apply-out | v1 | draft`).
- Nothing else. No code, no edit to 0005, the review-file spec or architecture ch. 5.
- No test file: the brief names none (docs only).

## Please look at these at sign-off

1. **Two queue texts are not anybody's yet.** `ambiguous transfer` and
   `needs a match decision` are 0005's words (0005:1911; 0005:1869-1870, 1894). No
   branch has #297 built. Its issue body (read over the public GitHub API, without
   credentials, because the brief cites #297's texts and no branch carries them)
   fixes `pending transfer`, `transfer amounts disagree` and
   `counterpart not bookable`, and leaves the several-counterparts text to its
   builder ("choose one fixed text"). **Whoever builds #297 should use
   `ambiguous transfer`, or R10 should be changed to what it picks.**
2. **#36's six texts come from an unmerged branch**
   (`enhancement/36-match-existing-search-and-claims` @ `f7c73c9`,
   `src/autobook/pipeline/correlator.py`), not from the base. If #36 changes a text
   before it merges, R10 has to follow.
3. **The spec's own choices** are listed under *Open questions* (12 items). The one
   to weigh most: 0005 §11's schema comment (0005:2692-2695) says `asserted` is
   never stored, while §4.2 (0005:269) has `status` report `asserted`, and a
   statement can assert without completing. R12 records `asserted` then. The
   column already allows it (`src/autobook/staging.py:167-168`).
4. **Size.** The spec is long because criterion 6 asks for complete documents for
   seven cases and the apply-out of each; the normative part ends at *Conformance*.

## Checks run, and one thing left in the worktree

- `nox -s gate`: all sessions pass (3289 tests, 15 deselected; `docs_links` 228
  links, 0 broken). `typos` passes.
- The first gate run failed only in `docs_links`: it accepts a link target only
  if `git ls-files` lists it. I ran `git add -N docs/design/specs/apply-in/v1.md`
  (intent-to-add, no content staged, nothing committed) and reran the whole gate.
  A check run on a tree where `patch.diff` is applied but the file is untracked
  fails the same way on `docs/design/specs/README.md:22`.
- Commit hooks: `pre-commit` itself was not run (its staged-blob hook reads the
  index). I ran its secret scan, `gitleaks stdin`, on both files: no leaks. Neither
  file has trailing whitespace; both end in a newline.
- `git status --porcelain --untracked-files=all` shows the two files, plus
  `.claude/*` and `.mcp.json` entries that are the sandbox's placeholders. They are
  not part of the patch and were not touched.

## Judgement calls

- **A third input on the first call, `store_id`.** The brief lists the two paths
  and the pre-images. The store-line check (0005:2624-2625) runs every run and the
  writer may not read staging, so it needs the store's UUID (W08).
- **Fields beyond the brief's list**, each because a check or `apply-out` needs it:
  `failed_check`, the unevidenced-posting list, `bound_to_shown`,
  `proposed_postings`, `trade_line`, `lines.entry_date`, `accounts.order`.
- **Autobook entry origin is derived from claims** (an `autobook-id` no claim of
  the account names as its own is another account's line) rather than carried as a
  separate object. It avoids a second list that could disagree with `claims`.
- **`other_rows` carries every row not applied** (the brief's wording), and W35
  narrows the pairing comparison to `pending`/`approved`, as 0005:1937-1939 does
  ("pending, approved or queued"; a queued row is `pending`).
- **`counterpart not bookable` also covers an unmapped account** (0005:1163-1167).
- **W06, W07, W46, W47, W49** are §10.4/§10.6 checks that steps 1, 5 and 8 repeat.

## For #37: fields the architecture rows do not name

`docs/design/architecture/05-building-block-view.md:244` (apply-in) and `:246`
(apply-out) are "Designed, not implemented" and were left alone, per the brief.
When #37 builds, those rows (and AGENTS.md's contract-field rule) need:

- apply-in: `batch`, `other_rows`, `lines`, `statements`, `coverage`, `bookmarks`,
  `accounts` (with `order` and `statement_currencies`), `known_currencies`,
  `unrelated`; per row `source_account`, `value_date`, `payee`,
  `proposed_postings`, `trade_line`, `bound_to_shown`, `shown`, `gate`,
  `was_applied`, `applied_entry`, `applied_hash`.
- apply-out: `operation_id`, `outcome`, `failed_check`, `bookmarks`, `preimages`,
  `completed`, per row `queue_reason` and `applied_hash`, per balance
  `unevidenced`.
- The first call: `main_file`, `owned_file`, `store_id`, `preimages`.

Also for #37: `reviews.gate_results` holds free text today (the review-file
pipeline echoes `FxLeg.result`); what records a review has to write `fx_leg` or
`currency_unknown` (Open question 7).

## Where each field comes from in 0005

| Object or field | 0005 lines |
|---|---|
| the two contracts, the groups of inputs, `{proposal_id, entry, status}`, assertion results, completed, bookmark | 307 |
| account as a component list | 298 |
| `first-call`: paths, pre-images and their hashes | 1801-1824 (hashes 1822-1823) |
| `first-call.store_id` | 2623-2625 |
| what step 1 keeps | 1801-1824, 1958-1964, 1972-2001 |
| `rows`: proposal ID, disposition, amount, currency, date, narration, document URL | 307; batch membership 1764-1797 |
| `rows.value_date`; `payee`/`narration` in the entry | 1693-1728 (value date 1704-1707) |
| `postings`, `proposed_postings` | 307, 2713-2718 |
| `match.mode`, `match.identity`, `match.hash` | 307, 2720-2723, 2731, 304-306 |
| `trade_line`, `clearing_account` | 307; §18.1 3462-3463 |
| `bound_to_shown` | 1874-1877, 3788-3789 |
| `shown`, `screen`, `shown_entry` | 307, 2242, 2781-2784, 3679-3685 |
| `gate` | 307, 1229-1240, 2778-2780 |
| `was_applied`, `applied_entry`, `applied_hash` | 1825-1836, 2729-2732 |
| `other_rows` | 1937-1947 |
| `lines` | 2090-2099, 2144-2152, 2766-2773 |
| `statements` | 2176-2183, 2766-2773, 2865-2872 |
| `coverage`, `range` | 2080-2091, 2109-2119, 2663-2669 |
| `closing_balances` | 307, 2029-2041, 2670-2676 |
| `bookmarks` | 307, §11.3 from 2879; `src/autobook/contracts.py` (`Bookmark`) |
| `accounts`, `order`, `statement_currencies` | 1160-1167, 1934-1935 |
| `clearing_accounts` | 307, 2750-2753 |
| `known_currencies` | 329, 1636, 3586 |
| `holds` | 307, 2737-2748 |
| `claims` | 307, §8.2 (1441-1590) |
| `unrelated` | 2044-2049 |
| `apply-out.operation_id` | 2298-2310 |
| `apply-out.preimages` | 1961-1967, 2210-2213, 2795-2801 |
| `balances`, `reason`, `unevidenced`, `completed` | 2137-2143, 2153-2187 |
| `outcome`, exit codes | 281-294, 1958-1971, 2193-2213 |

The 0005 line of each check's quote is printed by the script below.

## Red to green, and the three questions

- Red on base: `test -e docs/design/specs/apply-in/v1.md` exited 1 before writing.
- **(a) Genuine red?** Only in the trivial sense that the file is absent on base.
  There is no test; C4-verify is expected to report UNVERIFIABLE (exit 77).
- **(b) Production path?** Not applicable: no code changes. The script below reads
  the spec itself and 0005, not a copy.
- **(c) Fault in the fixture?** Not applicable. The examples include a queued row,
  a deferred balance, a failed balance with a rejected pre-image and a completed
  statement. Nothing runs them: #37 builds the reader.

What the script does **not** show: that the table of checks is complete, or that
each row's **Reads** is enough for its check. Both are by reading 0005.

## Throwaway check (criterion 6)

Run from the target root: `python3 -I -` with this text on stdin.

```python
import datetime, json, pathlib, re

spec = pathlib.Path("docs/design/specs/apply-in/v1.md").read_text(encoding="utf-8")
prop = pathlib.Path("docs/design/proposals/draft/0005-beancount-ledger.md").read_text(encoding="utf-8")
schema = pathlib.Path("src/autobook/staging.py").read_text(encoding="utf-8")
problems = []


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def section(title):
    return re.search(r"^### %s\..*?\n(.*?)(?=^##)" % title, spec, re.M | re.S).group(1)


def first_column(title, header):
    found = {cells(l)[0].strip("`") for l in section(title).splitlines() if l.startswith("| `")}
    return found - {header}


tables = {}
for m in re.finditer(r"^#### The `([\w-]+)` object\n(.*?)(?=^#{2,4} |\Z)", spec, re.M | re.S):
    rows = [cells(l) for l in m.group(2).splitlines() if l.startswith("|")][2:]
    tables[m.group(1)] = {r[0].strip("`"): (r[1], r[2]) for r in rows}
statuses, reasons = first_column("R9", "status"), first_column("R10", "queue_reason")

SHA = r"[0-9a-f]{64}"
ULID = r"[0-9A-HJKMNP-TV-Z]{26}"
PATTERNS = {
    "string, SHA-256": SHA, "string, ULID": ULID, "string, proposal ID": "AB-" + ULID,
    "string, UUID": r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}", "string, currency": r"[A-Z]{3}",
    "string, absolute path": r"/.+", "string, decimal": r"-?\d+(\.\d+)?",
    "string, an ID of R6": r"W\d\d", "string, canonical identity": r".+",
    "string, not empty": r".+", "string": r"(?s).*",
}


def of_type(v, t):
    ref = re.fullmatch(r"(array of )?`([\w-]+)`", t)
    if ref and ref.group(2) in tables:
        if ref.group(1):
            return isinstance(v, list) and all(obj(x, ref.group(2)) for x in v)
        return obj(v, ref.group(2))
    if t.startswith("array of strings"):
        if not (isinstance(v, list) and all(isinstance(x, str) and x for x in v)):
            return False
        if t.endswith("account"):
            return bool(v) and not any(":" in x for x in v)
        if t.endswith("SHA-256"):
            return all(re.fullmatch(SHA, x) for x in v)
        return True
    if t.startswith("integer"):
        if type(v) is not int:
            return False
        return v == 1 if "`1`" in t else v >= 0 if "from 0" in t else v >= 1 if "at least 1" in t else True
    if t == "boolean":
        return type(v) is bool
    if not isinstance(v, str):
        return False
    if t == "string, date":
        return datetime.date.fromisoformat(v).isoformat() == v
    if t == "string, R9":
        return v in statuses
    if t == "string, R10":
        return v in reasons
    if t.startswith("string, `"):
        return v == t.split("`")[1]
    if t.startswith("string:"):
        return v in re.findall(r"`([^`]+)`", t)
    if t not in PATTERNS:
        problems.append(f"unknown type {t!r}")
        return False
    return bool(re.fullmatch(PATTERNS[t], v))


def obj(o, name):
    table = tables[name]
    if not isinstance(o, dict) or set(o) != set(table):
        keys = set(o) if isinstance(o, dict) else set()
        problems.append(f"{name}: missing {set(table) - keys} extra {keys - set(table)}")
        return False
    ok = True
    for key, (t, null) in table.items():
        if o[key] is None:
            good = not null.startswith("never")
        else:
            good = of_type(o[key], t)
        if not good:
            problems.append(f"{name}.{key}: bad value {o[key]!r} for {t!r} / {null!r}")
        ok &= good
    return ok


# 1. every example block parses, and its keys and required fields are right
docs = []
for n, text in enumerate(re.findall(r"^```json\n(.*?)^```$", spec.split("## Conformance", 1)[1], re.M | re.S)):
    d = json.loads(text)
    name = d.get("contract", "first-call")
    docs.append((name, d))
    print(f"block {n:2} {name:10} parses; keys and required fields:", "ok" if obj(d, name) else "BAD")
for unused in sorted(set(tables) - {"first-call", "apply-in", "apply-out"}):
    if not any(f'"{next(iter(tables[unused]))}"' in json.dumps(d) for _, d in docs):
        problems.append(f"no example reaches {unused}")


# 2. the documents agree with themselves and with the apply-in before them
def need(ok, what):
    if not ok:
        problems.append(what)


seen = set()
for i, (name, d) in enumerate(docs):
    if name == "apply-in":
        given = d
        order = [(r["date"], r["proposal_id"]) for r in d["rows"]]
        need(order == sorted(order), f"block {i}: row order")
        lines = {l["proposal_id"]: l for l in d["lines"]}
        keys = {(tuple(l["source_account"]), l["line_key"]) for l in d["lines"]}
        for r in d["rows"]:
            line = lines.get(r["proposal_id"])
            need(line is not None and (line["date"], line["amount_cents"], line["currency"])
                 == (r["date"], r["amount_cents"], r["currency"]), f"block {i}: row and line differ")
            if r["postings"] is not None:
                need(sum(p["amount_cents"] for p in r["postings"]) == 0, f"block {i}: sum")
                need(r["postings"][0]["account"] == r["source_account"]
                     and r["postings"][0]["amount_cents"] == r["amount_cents"], f"block {i}: source posting")
        for s in d["statements"]:
            need(all((tuple(s["source_account"]), k) in keys for k in s["line_keys"]), f"block {i}: line keys")
        modes = {r["match"]["mode"] for r in d["rows"] if r["match"]}
        seen |= {r["disposition"] for r in d["rows"]} | modes
        if d["rows"] and all(r["disposition"] == "match_existing" for r in d["rows"]):
            seen.add("matched only")
        if any(r["trade_line"] and any(s["entries"] == [] for s in r["shown"]["settlement"] or []) for r in d["rows"]):
            seen.add("trade create, empty evidence set")
        if any(len(r["shown"]["exact"] or []) == 2 for r in d["rows"]):
            seen.add("transfer searched in two accounts")
    elif name == "apply-out":
        need(d["batch"] == given["batch"], f"block {i}: batch")
        need([r["proposal_id"] for r in d["rows"]] == [r["proposal_id"] for r in given["rows"]], f"block {i}: rows")
        stated = [c["statement_sha256"] for c in given["closing_balances"]]
        got = [b["statement_sha256"] for b in d["balances"]]
        need(got == stated[: len(got)], f"block {i}: balances")
        need((d["failed_check"] is None) == (d["outcome"] == "applied"), f"block {i}: failed_check")
        for r in d["rows"]:
            need((r["queue_reason"] is None) == (r["status"] != "queued"), f"block {i}: queue_reason")
            need((r["applied_hash"] is None) == (r["status"] not in ("created", "matched")), f"block {i}: hash")
            seen |= {"queued row"} if r["status"] == "queued" else set()
        for b in d["balances"]:
            need((b["reason"] is None) == (b["result"] != "deferred"), f"block {i}: reason")
            seen |= {b["result"] + " balance"}
        seen |= {"completed statement"} if d["completed"] else set()
        if d["outcome"] == "rolled_back" and any(p["kind"] == "rejected" for p in d["preimages"]):
            seen.add("rolled back with rejected pre-image")
wanted = {"create", "create_split", "search", "chosen", "trade create, empty evidence set", "matched only",
          "transfer searched in two accounts", "queued row", "deferred balance", "failed balance",
          "rolled back with rejected pre-image", "completed statement"}
print("cases wanted and not shown:", sorted(wanted - seen))
need(wanted <= seen, "a case of criterion 6 is missing")


# 3. the table of checks
def squash(t):
    return " ".join(t.replace("**", "").replace("`", "").replace("*", "").split())


def slug(h):
    return re.sub(r"[^\w\- ]", "", h.replace("`", "").lower()).replace(" ", "-")


heads = [(m.start(), len(m.group(1)), slug(m.group(2))) for m in re.finditer(r"^(#+) (.*)$", prop, re.M)]
spans = {s: (pos, next((p for p, l, _ in heads[i + 1:] if l <= level), len(prop)))
         for i, (pos, level, s) in enumerate(heads)}
links = dict(re.findall(r"^\[([\w-]+)\]: (\S+)$", spec, re.M))
table = [l for l in section("R6").splitlines() if re.match(r"\| W\d", l)]


def resolve(path, name):
    for part in path.split("."):
        if name is None or part not in tables[name]:
            return False
        ref = re.fullmatch(r"(array of )?`([\w-]+)`", tables[name][part][0])
        name = ref.group(2) if ref else None
    return True


def line_of(quote, anchor):
    lo, hi = spans[anchor]
    plain = prop[lo:hi].replace("**", "").replace("`", "").replace("*", "")
    m = re.search(r"\s+".join(map(re.escape, squash(quote).split())), plain)
    if not m:
        return None
    first = prop[:lo].count("\n") + 1 + plain[: m.start()].count("\n")
    return f"{first}-{first + m.group(0).count(chr(10))}" if "\n" in m.group(0) else str(first)


used, cites = set(), []
for n, line in enumerate(table, 1):
    c = cells(line)
    ident = c[0]
    if len(c) != 6 or not all(c):
        problems.append(f"{ident}: cells {len(c)}")
        continue
    need(ident == "W%02d" % n, f"{ident}: out of sequence")
    need(not re.search(r"staging|configuration", line, re.I), f"{ident}: says staging or configuration")
    link = re.fullmatch(r'\[§[\d.]+\]\[(\w+)\]: "(.*)"', c[3])
    anchor = links.get(link.group(1), "#").split("#")[1] if link else None
    at = line_of(link.group(2), anchor) if anchor in spans else None
    need(at is not None, f"{ident}: quote not in the linked section: {c[3]}")
    cites.append(f"{ident}:{at}")
    none, fields = False, []
    for seg in c[4].split("; "):
        if seg == "no `apply-in` field":
            none = True
        elif seg in ("ledger 1", "ledger 6", "files now") or re.fullmatch(r"result of step [1-8]", seg):
            pass
        else:
            first = seg.startswith("first call ")
            rest = seg[11:] if first else seg
            if not re.fullmatch(r"`[\w.]+`(, `[\w.]+`)*", rest):
                problems.append(f"{ident}: segment {seg!r} is not in the closed set")
                continue
            for p in re.findall(r"`([\w.]+)`", rest):
                need(resolve(p, "first-call" if first else "apply-in"), f"{ident}: no field {p}")
                fields += [] if first else [p]
    need(none != bool(fields), f"{ident}: 'no apply-in field' is wrong")
    if "queued:" in c[5]:
        used.update(re.findall(r"`([^`]+)`", c[5].split("queued:")[1]))
need(used == reasons, f"R10 and R6 differ: {used ^ reasons}")
need(set(re.findall(r"\bW\d\d\b", spec)) <= {cells(l)[0] for l in table}, "a cited check is absent")

# 4. every staging column a Source cell names is in the schema of 0005 §11 or of staging.py
lo, hi = spans["11-staging"]
blocks = prop[lo:hi]
chapter5 = pathlib.Path("docs/design/architecture/05-building-block-view.md").read_text(encoding="utf-8")
for row in re.findall(r"^\| `[^\n]*\|$", spec, re.M):
    source = cells(row)[-1]
    for t, col in re.findall(r"`(proposals|statements|statement_lines|preimages|clearing_accounts|correction_holds|reviews)\.(\w+)`", source):
        in_prop = re.search(r"^%s\((.*?)^\)" % t, blocks, re.M | re.S)
        planned = col.startswith("doc_") and col in chapter5  # proposal 0002's columns, not built
        if not (in_prop and re.search(r"\b%s\b" % col, in_prop.group(1))) and not re.search(r"\b%s\b" % col, schema) and not planned:
            problems.append(f"no column {t}.{col}")

print("checks:", len(table))
print("0005 line of each check's quote:", " ".join(cites))
print("PROBLEMS:", len(problems))
for p in problems:
    print(" -", p)
```

Output:

```text
block  0 first-call parses; keys and required fields: ok
block  1 apply-in   parses; keys and required fields: ok
block  2 apply-out  parses; keys and required fields: ok
block  3 apply-out  parses; keys and required fields: ok
block  4 apply-in   parses; keys and required fields: ok
block  5 apply-out  parses; keys and required fields: ok
block  6 apply-in   parses; keys and required fields: ok
block  7 apply-out  parses; keys and required fields: ok
block  8 apply-in   parses; keys and required fields: ok
block  9 apply-out  parses; keys and required fields: ok
block 10 apply-in   parses; keys and required fields: ok
block 11 apply-out  parses; keys and required fields: ok
block 12 apply-in   parses; keys and required fields: ok
block 13 apply-out  parses; keys and required fields: ok
block 14 apply-in   parses; keys and required fields: ok
block 15 apply-out  parses; keys and required fields: ok
cases wanted and not shown: []
checks: 71
0005 line of each check's quote: W01:1811-1812 W02:1815-1816 W03:1821-1822 W04:1821-1822 W05:1822-1823 W06:2574-2575 W07:2567-2568 W08:2624-2625 W09:1825 W10:1826 W11:1830 W12:1204-1205 W13:1837-1839 W14:1842 W15:1846 W16:1847 W17:1851-1852 W18:3462-3463 W19:1857-1858 W20:1563-1564 W21:1858-1860 W22:1477-1478 W23:3543-3545 W24:3643-3645 W25:1324-1325 W26:3702-3704 W27:1866-1867 W28:1882-1883 W29:1874-1875 W30:1876-1877 W31:1893-1894 W32:1900-1901 W33:1383-1384 W34:3633-3634 W35:1905-1906 W36:1910 W37:1916-1917 W38:1937 W39:1953-1954 W40:3688-3689 W41:3695-3697 W42:3739-3740 W43:1958-1959 W44:1961 W45:1963-1964 W46:2270-2271 W47:2272-2273 W48:1968-1969 W49:2547 W50:1973-1974 W51:1978 W52:1990-1991 W53:1995 W54:2001 W55:2004 W56:2013 W57:2017-2018 W58:2021 W59:2078-2079 W60:2082-2083 W61:2049-2050 W62:2063-2064 W63:2110-2111 W64:2137-2138 W65:2090-2091 W66:2031 W67:2177-2179 W68:2853-2854 W69:2188 W70:2194 W71:2204-2205
PROBLEMS: 0
```
