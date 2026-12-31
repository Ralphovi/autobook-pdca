# Build notes: issue 301, apply-in / apply-out specification (v1, draft), iteration 3

All `path:line` are on the worktree (base `a3bbaf3`, `pdca-integrate: issue_300`).
`0005` means `docs/design/proposals/draft/0005-beancount-ledger.md`; `spec` means
`docs/design/specs/apply-in/v1.md`.
The precondition holds: `docs/design/specs/entry-format/v1.md` is in the tree.

## What changed

- New: `docs/design/specs/apply-in/v1.md` (status draft, `tracking-issue: "#301"`).
- Changed: `docs/design/specs/README.md:22`, one index row.
- Nothing else. No test file: the brief names none (docs only).

This starts from the round 2 text and changes what its findings named.

## The gate will be red in Check again, for a known reason

With the new file tracked (`git add -N`), the full `nox -s gate` through
`engine/nox.sh gate` exits 0 on the final text: 8 sessions, 3289 tests, 229 links,
0 broken.

Check applies the patch without tracking the new file, and `docs_links.py` accepts
only tracked files (`.github/docs-check/docs_links.py:291`), so C4-ci will report
`docs/design/specs/README.md:22: broken link: apply-in/v1.md`. No build round can
clear that. The sign-off of #300 ruled on the same failure: a harness fault
(eduralph/pdca-harness#1119), not to be worked around, and the README link stays.
I left the worktree's index as I found it.

To confirm: `git apply patch.diff && git add -N docs/design/specs/apply-in/v1.md && nox -s gate`

NEEDS-HUMAN external dependency: gate-worktree-tracks-added-files — Check's tree does not track a file the patch adds (eduralph/pdca-harness#1119), so C4-ci reports one false broken link, to docs/design/specs/apply-in/v1.md. With the file tracked, the full nox -s gate passes.

```toml
[[doctor.checks]]
id    = "gate-worktree-tracks-added-files"
cmd   = "grep -Eq '\"(--index|--intent-to-add|-N)\"' src/pdca_harness/worktree.py"
hint  = "eduralph/pdca-harness#1119: _apply runs a plain `git apply`, so a file a patch adds is untracked when the gate runs. `git apply --intent-to-add` tracks it."
level = "WARN"
```

## What each finding of round 2 led to

| Finding | Change (spec line) |
|---|---|
| C5: the missing-entry transition keeps a stale claim and fingerprint | R12 (`:831`): `applied_entry`, `applied_hash`, `matched_entry` and `match_source` cleared, claim released, no approval (0005:1524-1526). `match_changed` (`:832`) says the same in the same words |
| C5: W56's comparison on the live path | W56 (`:556`) and *Load errors* (`:605`): both lists mapped from the copy to the live path, messages too (0005:1994-1998) |
| T5: no example has a nonempty `gate` | C9 (`:2588`): one proposed leg `currency_unknown`, then kept, typed over with an account of the same kind, and typed over with an expense account. It separates W26 from W27 |
| A reconciled transfer is counted again | *The expected balance* (`:612`): a counterpart posting is after the bookmark, or one its `in_transit` names (0005:2883, 2933). C10 (`:2879`) |
| `search` examples without a hash | `match.hash` is never null (`:224`); C3 and C6 carry it, and their claims too; W19 (`:519`) checks it |
| R6 and R11 disagree on `conflict` | W01 and W02 added to R11 (`:800`) |
| A copied or edited entry counts as evidenced | *Validated* needs exactly one entry with the recorded fingerprint (`:410`); "another account's" needs a validated claim and no other entry with the ID (`:456`); an applied line needs its entry there once. C11 (`:3224`) |
| An `applied` line whose entry is gone still counts | *Applied* is defined in *The expected balance*; W64, W65, W68, W70 and W71 use it, and W70 and W71 read `claims` and ledger 6. C10, first account |

Also changed while there:

- W70 (`:570`) needs every line applied **and none outstanding**. Otherwise a line
  matched to an entry dated after the closing date would complete its statement and
  leave that entry unevidenced in the next one (0005:2090-2094 counts such a line as
  not yet applied).
- What a new bookmark's `in_transit` names is stated (`:656`; 0005:2182-2184, 2933).

## Please look at these at sign-off

1. **An own line is not held to the fingerprint** (Open question 19, `:3516`). The
   security review proposed the fingerprint everywhere. For the account's own line I
   used "its entry is there exactly once, with its date and its amount in the
   account". A created entry keeps its `autobook-id` when edited, so step 2 does not
   return its row to `pending` (0005:1825-1836). With the fingerprint, correcting a
   typo in a narration would keep the statement open until `autobook undo`. All
   three reported cases, and the deleted entry, are still caught. Another account's
   entry **is** held to the fingerprint. To make it strict everywhere, replace the
   clause "and that entry is dated ... in A and K" by "and its claim is validated":
   two lines.
2. **0005 disagrees with itself about a changed reconciled period** (*Not decided*,
   `:3528`). §11.3 says such a change "does not block writing" (0005:2964); the
   balance rule of step 7 makes W69 fail, which rolls back every batch of that
   account. The specification follows step 7. It needs a decision before #37.
3. **An edit of the far posting after the other statement completed is not seen** in
   step 7 (Open question 20, `:3522`): the recorded fingerprint went with the row.
4. **Open question 13** (`:3497`) now states the consequence both reviews named: one
   file for an account never configured can stop every apply. The rule itself is
   unchanged, since that finding was held for you.
5. **C9's last two rows would not normally reach the writer.** An edit of a gated
   destination changes what is searched, so `decide` keeps the row out (review-file
   R3, *A destination typed over*). The example says so and is a vector for W26/W27.
6. From round 2, still open: 0005 contradicts itself on the pre-image hash
   (0005:2800 against 2529-2530; the spec follows §10.6), and `ambiguous transfer`
   and `needs a match decision` are 0005's words, not yet a text in the base.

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
| `gate`, and `proposed_postings` on a create | 307, 1229-1240, 2778-2780 |
| `was_applied`, `applied_entry`, `applied_hash` | 1825-1836, 2729-2732 |
| `other_rows` | 1937-1947 |
| `lines` | 2090-2099, 2144-2152, 2766-2773 |
| `statements` | 2176-2183, 2766-2773, 2865-2872 |
| `coverage`, `range` | 2080-2091, 2109-2119, 2663-2669 |
| `closing_balances`; a null currency | 307, 2029-2041, 2670-2676; 4257-4264, ch. 5 `:2069`, `src/autobook/pipeline/admission.py:844`, `:875-882` |
| `bookmarks` | 307, §11.3 from 2879; `src/autobook/contracts.py` (`Bookmark`) |
| `accounts`, `order`, `statement_currencies` | 1160-1167, 1934-1935 |
| `clearing_accounts` | 307, 2750-2753 |
| `known_currencies` | 329, 1636, 3586 |
| `holds`, and where their account comes from | 307, 2737-2748; 884-885, 1168-1173, 1655-1658 |
| `claims` | 307, §8.2 (1441-1590) |
| `unrelated` | 2044-2049 |
| `apply-out.operation_id` | 2298-2310 |
| `apply-out.preimages`; which hash | 1961-1967, 2210-2213, 2795-2801; 2308-2310, 2529-2530 |
| `balances`, `reason`, `unevidenced`, `completed` | 2137-2143, 2153-2187 |
| `outcome`, exit codes | 281-294, 1958-1971, 2193-2213 |

The 0005 line of each check's quote is printed by the script below.

## Commit readiness

`gitleaks` (the repository's only content hook) finds nothing in either file, neither
has trailing whitespace, and the diff applies to a clean index of the base.
`pre-commit` itself was not run. `git status` shows the two files, plus `.claude/*`
and `.mcp.json`, which are the sandbox's placeholders and not part of the patch.

## Red to green, and the three questions

- Red on the base: `docs/design/specs/apply-in/v1.md` is not in `HEAD`.
- **(a) Genuine red?** Only in that sense. There is no test, and C4-verify is expected
  to report UNVERIFIABLE (exit 77). For the round 2 defects in step 7 there is a real
  red: the script runs the old rules on the new examples and gets the wrong result
  (C10 `failed`, C11 Savings `asserted`, two deleted entries that cancel complete).
- **(b) Production path?** Not applicable: no code changes. The script reads the
  specification and 0005 themselves. Its steps 2b and 2c are my own model of R5 and R6
  for these examples, **not** the writer; they show the examples follow the stated rules.
- **(c) Fault in the fixture?** Yes: the examples hold the completed transfer, the copied
  entry, the deleted entry and the nonempty gate that the findings named.

What the script does **not** show: that the table of checks is complete, or that each
row's **Reads** is enough. Both are by reading 0005.

## Throwaway check (criterion 6)

Run from the target root with `python3 -I`. It is not part of the patch.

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
                need(r["proposed_postings"], f"block {i}: a create shows no proposed postings")
            if any(x["result"] == "currency_unknown" for x in r["gate"]):
                seen.add("gate, kept" if r["postings"] == r["proposed_postings"] else "gate, edited")
        for c in d["claims"]:
            need(c["hash"] is not None or c["status"] != "applied", f"block {i}: applied claim without a hash")
            need(c["entry"].startswith("AB-") or c["hash"] in (None, c["entry"]), f"block {i}: claim hash is not the content hash")
        for c in d["closing_balances"]:
            need(c["currency"] is not None or c["date"] is None, f"block {i}: dated balance without a currency")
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
        for r, g in zip(d["rows"], given["rows"]):
            if r["status"] == "matched":
                need(r["entry"] == g["match"]["identity"], f"block {i}: entry")
                need(g["match"]["hash"] == r["applied_hash"], f"block {i}: applied_hash is not match.hash")
                need(r["entry"].startswith("AB-") or r["entry"] == r["applied_hash"], f"block {i}: applied_hash is not the content hash")
        for b in d["balances"]:
            need((b["reason"] is None) == (b["result"] != "deferred"), f"block {i}: reason")
            seen |= {b["result"] + " balance"}
        seen |= {"completed statement"} if d["completed"] else set()
        if d["outcome"] == "rolled_back" and any(p["kind"] == "rejected" for p in d["preimages"]):
            seen.add("rolled back with rejected pre-image")
wanted = {"create", "create_split", "search", "chosen", "trade create, empty evidence set", "matched only",
          "transfer searched in two accounts", "queued row", "deferred balance", "failed balance",
          "rolled back with rejected pre-image", "completed statement", "gate, kept", "gate, edited"}
print("cases wanted and not shown:", sorted(wanted - seen))
need(wanted <= seen, "a case of criterion 6 is missing")


# 2b. step 7's balances, by R5 and R6 (*The expected balance*), over a small ledger per example
CK, SV, CASH = ("Assets", "Bank", "Checking"), ("Assets", "Bank", "Savings"), ("Assets", "Broker", "Cash")
AB = "AB-01JZ8M3Q6T5W9X2C4V7B1N0"
REST = {  # entries beside the opening balances: identity prefix, date, postings; and a drift of the opening
    ("C1", 1): ([], -100), ("C2", 0): ([("6d0e", "2026-07-20", {CK: -1500})], 0),
    ("C3", 0): ([("b281", "2026-07-05", {CK: -3000}), ("user", "2026-07-15", {CK: -1850})], 0),
    ("C4", 0): ([("d1be", "2026-07-15", {CK: -1850}), ("c62b", "2026-07-18", {CK: -1850})], 0),
    ("C6", 0): ([(AB + "PKH", "2026-07-07", {CK: -10000, SV: 10000}), ("4d57", "2026-07-09", {CK: -2500})], 0),
    ("C8", 0): ([(AB + "PKP", "2026-07-03", {CK: -6450})], 0),
    ("C10", 0): ([(AB + "PKH", "2026-07-07", {CK: -10000, SV: 10000}), (AB + "PKX", "2026-07-31", {CK: -6000, SV: 6000})], 0),
    ("C11", 0): ([(AB + "PM1", "2026-08-31", {CK: -10000, SV: 10000})] * 2, 0),
}
day = datetime.date.fromisoformat


def step7(given, out, rest, drift, old="", edited=()):
    """`old` runs one rule of an earlier round; `edited` names entries without their recorded fingerprint."""
    ledger = list(rest)
    done = {r["proposal_id"]: r["entry"] for r in out["rows"] if r["status"] in ("created", "matched")}
    for r in given["rows"]:  # a rolled-back batch is judged as if written
        if r["postings"] and (r["proposal_id"] in done or out["outcome"] == "rolled_back"):
            done[r["proposal_id"]] = r["proposal_id"]
            ledger.append((r["proposal_id"], r["date"], {tuple(p["account"]): p["amount_cents"] for p in r["postings"]}))
    written = {r["proposal_id"]: tuple(r["source_account"]) for r in given["rows"] if r["postings"]}
    claims = {c["proposal_id"]: c["entry"] for c in given["claims"] if c["status"] == "applied"}
    marks = {tuple(m["account"]): m for m in given["bookmarks"]}
    every = {l["proposal_id"] for l in given["lines"]}
    find = lambda ident: [e for e in ledger if ident.startswith(e[0])]
    got, completed = [], []
    for b in given["closing_balances"]:
        a, to = tuple(b["account"]), b["date"]
        if to is None:
            got.append(("deferred", "undated_balance", 0))
            continue
        mark = marks[a]
        lines = [l for l in given["lines"] if tuple(l["source_account"]) == a]
        own = {l["proposal_id"] for l in lines}

        def entry_of(l):  # the entry of an applied line, else None
            pid = l["proposal_id"]
            if pid in done:
                return find(done[pid])[0]
            if pid not in claims:
                return None
            hits = find(claims[pid])
            if old == "identity":
                return hits[0] if hits else (claims[pid], l["date"], {a: 0})
            good = len(hits) == 1 and hits[0][1] == l["entry_date"] and hits[0][2].get(a) == l["amount_cents"]
            return hits[0] if good else None

        entry = {l["proposal_id"]: entry_of(l) for l in lines}
        used = {e[0] for e in entry.values() if e}

        def other(i, d, ps):  # another account's entry (R5)
            if not i.startswith("AB-") or (i in own and old != "every ID"):
                return False
            if old == "every ID" or (old == "identity" and i in claims):
                return True
            if len(find(i)) != 1:
                return False
            if claims.get(i) == i and i not in edited or written.get(i, a) != a:
                return True
            first = next(iter(ps))
            return i not in every and first != a and first in marks and marks[first]["through_date"] >= d

        def counterpart(i, d, ps):
            if i in used:
                return False
            if d > mark["through_date"] or old == "no bookmark":
                return other(i, d, ps)
            return i in mark["in_transit"] and sum(e[1] <= mark["through_date"] for e in find(i)) == 1

        inside = [e for e in ledger if a in e[2] and e[1] <= to]
        fresh = [e for e in inside if e[1] > mark["through_date"] or e[0] in mark["in_transit"]]
        if any(entry[l["proposal_id"]] is None and i not in used and ps[a] == l["amount_cents"]
               and abs((day(d) - day(l["date"])).days) <= 5 for l in lines for i, d, ps in fresh):
            got.append(("deferred", "candidate", 0))
            continue
        expected, open_lines = b["amount_cents"], 0
        for l in lines:
            e = entry[l["proposal_id"]]
            if l["date"] <= to and (e is None or e[1] > to):
                expected -= l["amount_cents"]
                open_lines += 1
            elif e is None:
                open_lines += 1
            if l["date"] > to and e and e[1] <= to:
                expected += l["amount_cents"]
        expected += sum(e[2][a] for e in inside if counterpart(*e))
        loose = [e[2][a] for e in inside if e[1] > mark["through_date"] and e[0] not in used and not counterpart(*e)]
        # the opening is what the ledger held through the bookmark; `rest` repeats some of it
        gap = mark["ledger_balance_cents"] + drift + sum(e[2][a] for e in inside if e[1] > mark["through_date"]) - expected
        if not sum(x for x in loose if x < 0) <= gap <= sum(x for x in loose if x > 0):
            got.append(("failed", None, gap))
            break
        got.append(("deferred", "unevidenced", gap) if loose else ("asserted", None, gap))
        if not loose and not open_lines:
            completed.append(b["statement_sha256"])
    return got, completed


def examples():
    given = name = None
    for head, text in re.findall(r"^(### C\d+)|^```json\n(.*?)^```$", spec.split("### The first call", 1)[1], re.M | re.S):
        if head:
            name, count = head[4:], 0
        elif name:
            d = json.loads(text)
            if d["contract"] == "apply-in":
                given = d
            else:
                yield name, count, given, d
                count += 1


kept = {}
for name, count, given, d in examples():
    rest, drift = REST.get((name, count), ([], 0))
    kept[name, count] = given, d, rest, drift
    got, completed = step7(given, d, rest, drift)
    need([g[:2] for g in got] == [(b["result"], b["reason"]) for b in d["balances"]], f"{name}: step 7 gives {got}")
    if d["outcome"] == "applied":
        need(completed == d["completed"], f"{name}: completes {completed}")
    print(f"{name} apply-out {count}: step 7 gives", got, "completes", len(completed) if d["outcome"] == "applied" else "-")
print("C8, every autobook-id a counterpart (round 1):", step7(*kept["C8", 0], old="every ID")[0][0])
print("C10, counterparts without the bookmark (round 2):", step7(*kept["C10", 0], old="no bookmark")[0])
for name in ("C10", "C11"):
    r = step7(*kept[name, 0], old="identity")
    print(f"{name}, evidence by identity alone (round 2):", r[0], "completes", len(r[1]))

given, d, rest, drift = kept["C11", 0]
alone = {**given, "closing_balances": given["closing_balances"][1:]}
print("C11, Savings alone, by identity alone:", step7(alone, d, rest, drift, old="identity")[0])
given, d, rest, drift = kept["C10", 0]
two = json.loads(json.dumps({**given, "closing_balances": given["closing_balances"][:1]}))
two["lines"].append({**two["lines"][0], "line_key": "SYN-9999", "proposal_id": AB + "PM9", "amount_cents": 500})
two["claims"].append({**two["claims"][0], "entry": AB + "PM9", "proposal_id": AB + "PM9"})
two["closing_balances"][0]["amount_cents"] += 500
for old in ("identity", ""):
    r = step7(two, d, rest, drift, old=old)
    print("C10, two deleted entries that cancel,", old or "this text", r[0], "completes", len(r[1]))

# the round 2 cases that no example shows, as changes to C11 and C10
given, d, rest, drift = kept["C11", 0]
one = [(rest[0][0], rest[0][1], {CK: -10000, SV: 15000}), ("user", "2026-08-31", {("Expenses", "X"): -5000})]
print("C11, one entry, its Savings posting edited to 150.00:", step7(given, d, one, 0, edited={rest[0][0]})[0])
given, d, rest, drift = kept["C10", 0]
late = json.loads(json.dumps(given))
late["rows"] = [r for r in late["rows"] if not r["proposal_id"].endswith("PKY")]
late["lines"] = [l for l in late["lines"] if not l["proposal_id"].endswith("PKY")]
late["claims"] = [c for c in late["claims"] if not c["proposal_id"].endswith("PKY")]
late["closing_balances"][1]["amount_cents"] -= 6000
rows = {**d, "rows": d["rows"][1:]}
print("C10, no line yet for the posting in transit:", step7(late, rows, rest, drift)[0])


# 2c. W26 and W27 on C9: Rental and Parking are open without a currency
def gate(postings):
    return {(tuple(p["account"]), p["currency"]) for p in postings[1:] if p["account"][:2] == ["Assets", "Deposits"]}


given, d = kept["C9", 0][:2]
for r, o in zip(given["rows"], d["rows"]):
    shown = {(tuple(g["account"]), g["currency"]) for g in r["gate"]}
    w26, w27 = gate(r["proposed_postings"]) == shown, gate(r["postings"]) <= shown
    need(w26 and w27 == (o["status"] == "created"), "C9: gate")
    print("C9", r["proposal_id"][-3:], "W26", w26, "W27", w27, "-> saved against shown, compared literally:", gate(r["postings"]) == shown)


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
block 16 apply-in   parses; keys and required fields: ok
block 17 apply-out  parses; keys and required fields: ok
block 18 apply-in   parses; keys and required fields: ok
block 19 apply-out  parses; keys and required fields: ok
block 20 apply-in   parses; keys and required fields: ok
block 21 apply-out  parses; keys and required fields: ok
block 22 apply-in   parses; keys and required fields: ok
block 23 apply-out  parses; keys and required fields: ok
cases wanted and not shown: []
C1 apply-out 0: step 7 gives [('asserted', None, 0)] completes 1
C1 apply-out 1: step 7 gives [('failed', None, -100)] completes -
C2 apply-out 0: step 7 gives [('deferred', 'unevidenced', -1500)] completes 0
C3 apply-out 0: step 7 gives [('deferred', 'candidate', 0)] completes 0
C4 apply-out 0: step 7 gives [('deferred', 'unevidenced', -1850)] completes 0
C5 apply-out 0: step 7 gives [('asserted', None, 0)] completes 0
C6 apply-out 0: step 7 gives [('asserted', None, 0), ('asserted', None, 0)] completes 2
C7 apply-out 0: step 7 gives [('asserted', None, 0), ('deferred', 'candidate', 0)] completes 1
C8 apply-out 0: step 7 gives [('deferred', 'unevidenced', -6450), ('deferred', 'undated_balance', 0)] completes 0
C9 apply-out 0: step 7 gives [('asserted', None, 0)] completes 0
C10 apply-out 0: step 7 gives [('asserted', None, 0), ('asserted', None, 0)] completes 1
C11 apply-out 0: step 7 gives [('deferred', 'candidate', 0), ('deferred', 'unevidenced', 20000)] completes 0
C8, every autobook-id a counterpart (round 1): ('asserted', None, 0)
C10, counterparts without the bookmark (round 2): [('asserted', None, 0), ('failed', None, -10000)]
C10, evidence by identity alone (round 2): [('failed', None, 500)] completes 0
C11, evidence by identity alone (round 2): [('failed', None, -10000)] completes 0
C11, Savings alone, by identity alone: [('asserted', None, 0)]
C10, two deleted entries that cancel, identity [('asserted', None, 0)] completes 1
C10, two deleted entries that cancel, this text [('asserted', None, 0)] completes 0
C11, one entry, its Savings posting edited to 150.00: [('asserted', None, 0), ('deferred', 'unevidenced', 15000)]
C10, no line yet for the posting in transit: [('asserted', None, 0), ('asserted', None, 0)]
C9 PKR W26 True W27 True -> saved against shown, compared literally: True
C9 PKS W26 True W27 False -> saved against shown, compared literally: False
C9 PKT W26 True W27 True -> saved against shown, compared literally: False
checks: 74
0005 line of each check's quote: W01:1811-1812 W02:1815-1816 W03:1821-1822 W04:1821-1822 W05:1822-1823 W06:2574-2575 W07:2567-2568 W08:2624-2625 W09:1825 W10:1826 W11:1830 W12:1204-1205 W13:1837-1839 W14:1842 W15:1846 W16:1847 W17:1851-1852 W18:3462-3463 W19:1857-1858 W20:1563-1564 W21:1858-1860 W22:1477-1478 W23:3543-3545 W24:3643-3645 W25:1324-1325 W26:1235-1236 W27:1238-1239 W28:1866-1867 W29:1882-1883 W30:1874-1875 W31:1876-1877 W32:1893-1894 W33:1900-1901 W34:1383-1384 W35:3633-3634 W36:1905-1906 W37:1910 W38:1916-1917 W39:1937 W40:1953-1954 W41:3688-3689 W42:3695-3697 W43:3739-3740 W44:1958-1959 W45:1961 W46:1963-1964 W47:2267-2268 W48:2270-2271 W49:2272-2273 W50:2579-2581 W51:1968-1969 W52:2547 W53:1973-1974 W54:1978 W55:1990-1991 W56:1995 W57:2001 W58:2004 W59:2013 W60:2017-2018 W61:2021 W62:2078-2079 W63:2082-2083 W64:2049-2050 W65:2063-2064 W66:2110-2111 W67:2137-2138 W68:2096-2097 W69:2031 W70:2177-2179 W71:2853-2854 W72:2188 W73:2194 W74:2204-2205
PROBLEMS: 0
```
