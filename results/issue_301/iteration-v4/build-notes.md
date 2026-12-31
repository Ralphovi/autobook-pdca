# Build notes: issue 301, apply-in / apply-out specification (v1, draft), iteration 4

All `path:line` are on the worktree (base `a3bbaf3`, `pdca-integrate: issue_300`).
`0005` means `docs/design/proposals/draft/0005-beancount-ledger.md`; `spec` means
`docs/design/specs/apply-in/v1.md`. A line number alone is in the spec.

The precondition holds: `docs/design/specs/entry-format/v1.md` is in the tree.
The brief's carry-forward names round 3's findings, so I read round 3's patch, notes
and check files. I did not open `deferred-findings.json`, which is held for you.

## What changed

- New: `docs/design/specs/apply-in/v1.md` (status draft, `tracking-issue: "#301"`).
- Changed: `docs/design/specs/README.md:22`, one index row.
- Nothing else. No test file: the brief names none (docs only).

This starts from the round 3 text and changes what its findings named, and what I
found myself while testing the result (*Also changed*).

## The gate will be red in Check again, for a known reason

This is the run round 3 asked for: with both files tracked (`git add -N`), the full
`nox -s gate` through `engine/nox.sh gate` exits 0 on the final text. 8 sessions,
3289 tests passed, 230 links, 0 broken.

Check applies the patch without tracking the new file, and `docs_links.py` accepts
only tracked files (`.github/docs-check/docs_links.py:291`), so C4-ci will report
`docs/design/specs/README.md:22: broken link: apply-in/v1.md`. No build round can
clear that. The sign-off of #300 ruled on the same failure: a harness fault
(eduralph/pdca-harness#1119), not to be worked around, and the README link stays.
The harness still has the fault today. I left the worktree's index as I found it.

To confirm: `git apply patch.diff && git add -N docs/design/specs/apply-in/v1.md && nox -s gate`

NEEDS-HUMAN external dependency: gate-worktree-tracks-added-files — Check's tree does not track a file the patch adds (eduralph/pdca-harness#1119), so C4-ci reports one false broken link, to docs/design/specs/apply-in/v1.md. With the file tracked, the full nox -s gate passes.

```toml
[[doctor.checks]]
id    = "gate-worktree-tracks-added-files"
cmd   = "grep -Eq '\"(--index|--intent-to-add|-N)\"' src/pdca_harness/worktree.py"
hint  = "eduralph/pdca-harness#1119: _apply runs a plain `git apply`, so a file a patch adds is untracked when the gate runs. `git apply --intent-to-add` tracks it."
level = "WARN"
```

## What each finding of round 3 led to

| Finding | Change (spec line) |
|---|---|
| C4: a full gate run with both files indexed | Done, see above |
| C5: a row the FX gate excludes is lost as a counterpart, so the other side books alone | *Which rows a check covers* (`:516`) names the one exception, W37 to W40. *Possible counterparts* (`:691`) says who counts: also the rows a check of step 2 or 3 left out, and the pending rows of `other_rows`, which include what the command left out (`:454`). C12, second and third row (0005:1249-1258, 1905-1912, 1937-1947) |
| Step 7 is not limited to accounts the batch still touches | W62 (`:610`) and *Which balances* (`:731`); W63 to W74 name "result of step 6". Where no row is left, steps 4 to 8 do not run (`:972`). C12 (0005:2023-2028) |
| The date test compares a date with itself | *The expected balance* (`:739`) holds the entry's date to the match window of the **line's** date, and to the bookmark. `:313` says what `entry_date` cannot show. Question 19 rewritten. C13 (`:2917`) |
| `apply-out` cannot carry the distinction R7 needs | An identical copy has a reason of its own, `the entry has an identical copy` (`:954`), the only one after which the row stays `approved` (`:837`). *A match that fails* (`:627`). C4 now shows all three results (`:1419`) |
| The `search` examples contradict R2 on `shown` | A match carries the same members as its review recorded (`:133`), and `null` means only that R3 has no such member (`:250`). C3, C4, C6 and C10 are filled |
| High: the bookmark switches off the duplicate search in a transfer's destination account | *Searches and screens* (`:635`): that search has no bound (W31, W33, W34, W42). Question 15 narrowed. C12, first row, is the reported case |

Also changed, because the fixes led there or I found it on review:

- **The transfer screen and a create's own search are bounded only while the
  reconciled period is unchanged** (`:653`). Otherwise a transfer written into those
  days, by a late statement or by the user, stays hidden, and the account's own line
  is booked a second time (script: "then the line of 1 July" and the line after it).
  The simulation found the second half. The balance that decides it leaves out the
  batch's own entries, so that recovery can compute it too: the journal holds each
  account's balance, but not the one on that day (0005:2239-2240).
- **The open period of an account without a bookmark** starts with its first
  statement (question 21). C1 is now such a first statement.
- **`reconciled_period_changed`** (W69, `:617`), see point 1 below.
- The projection is one pass over the rows (`:522`; 0005:3686-3705).
- W23 lacked inputs in **Reads** (`lines`, `known_currencies`).
- `other_rows.postings` (`:295`) prefers what the user saved. For an `unverified` row
  whose entry is gone, the proposed postings could miss its counterpart (script).
- **In transit** (`:635`) no longer ends when a line matches the entry; only the
  claims column says what a claim hides. Before, a duplicate search that ignores
  claims (0005:1896-1899) missed a transfer whose entry another line of the same
  amount had taken, and the transfer was booked twice. Found by the simulation.
  W24, W31 and W33 therefore read no `claims`.
- **Older transfers** (`:781`, `:797`, W68). A late statement of another account can
  write a transfer into the days before an account's first statement. That balance
  was `failed`, so every batch touching the account went back; 0005 defers it
  (0005:2119-2122). Found by the simulation.
- **W32** (`:580`) leaves out an unchanged S1 trade entry, as 0005:1877-1878 says. Without
  it, an ordinary line of the same amount as an earlier trade was queued. Found on
  a last reading of §10.3 against the table.
- Made precise: which bookmark directives do not count (W09, `:557`; 0005:2912-2913), W21, W42,
  a screen without a set (R2), what an S1 trade entry is (`:664`), and that staging keeps
  no bookmark (`:1007`).
- What a new bookmark holds (`:817`), what an "unrelated" judgement covers (`:443`),
  which fields no check reads (`:535`), `first-call.source_accounts` with W09, and
  `autobook undo` as out of scope.

## Please look at these at sign-off

1. **`reconciled_period_changed` answers a question round 3's review left to you**
   (T5: may an edit on or before a bookmark roll back a later batch?). I chose no,
   as question 22. 0005 has both rules: step 7 fails the balance (0005:2141-2143),
   §11.3 "does not block writing" (0005:2959-2965, 4083-4084). The first would halt
   ordinary batches without any edit: Savings is reconciled through June, and a late
   Checking statement brings a transfer of 30 June. Savings' balance then fails on
   every run, and all other rows of the batch go back with it (script: "a late
   transfer of 30 June"). The price: a batch that goes back also books no transfer a
   second time while the user has an entry spoiled. So with W69 more spoiled months
   end wrongly, and without it far more batches go back (the simulation's table, "no
   W69"). To reverse it: delete W69, one value in `balance.reason`, the paragraph
   *A changed reconciled period* (8 lines) and question 22 (7 lines), and turn C13's
   `apply-out` into a `rolled_back` one.
2. **Such a late transfer can never be matched by the other account's own line**
   (*Not decided*, `:3131`; 0005:2928-2936). The line is queued and not booked twice, but
   only an edit of the bookmark directive or of the entry ends it. 0005 needs a rule.
3. **Two searches go further than 0005 says** (question 15). The one in the destination
   account has no bound, so two equal transfers to the same account within five days
   need a decision on the second, also where the first is reconciled on both sides.
   Round 3's text hid that. A create's search in its own account loses its bound once
   the reconciled period has changed; 0005 gives it the bound of a match without that
   exception (0005:1449-1455, 1866-1867).
4. **Question 21, an account without a bookmark.** By 0005's words every posting of
   it is unevidenced, so no first statement could complete (script, last line of the
   second part), against 0005:2949-2958. And every transfer from before the first
   statement would defer it for good; the spec defers only where the balance needs
   that transfer. One thing is left as 0005 has it: a line of a first statement can
   be matched to an entry the opening balance already holds. The balance then fails
   and takes the whole batch back until the user decides the row differently. A lower
   bound at the start of the first statement, in 0005 §8.2, would avoid that.
5. **An own line is not held to the fingerprint** (question 19). With it, correcting a
   typo in a narration would keep the statement open until `autobook undo`.
6. **Question 13**: one file for an account never configured can stop every apply.
7. **What the first call returns for a ledger that loads with errors** is not decided
   (`:3128`). 0005 books into one (0005:2220-2222); the reader builds neither `coa`
   nor `existing` from it (`src/autobook/book/reader.py:244`, `:267`).
8. 0005 contradicts itself on the pre-image hash (0005:2800 against 2529-2530); the
   spec follows §10.6. `ambiguous transfer` and `needs a match decision` are 0005's
   words, not yet a text in the base.
9. C9's last two rows and C12's second row would normally be kept out by the command.
   They are vectors for the writer's own check, and the examples say so.

**Rejected:** giving the writer the claims of completed statements, so that it could
tell matched entries from others without the bookmark. Staging deletes them on
purpose (0005:2862-2872), and AGENTS.md names reading them later as a defect
("a completed statement's rows read after completion or kept as a log").

## A simulation, and what it found

`sim.py` (at the end) plays random months over the model in `check.py`: two accounts,
statements that overlap and come in any order, transfers with and without a fee, and
a user who knows what each line is. "Spoiled" means that before 30 % of the runs he
copies, deletes, moves or changes an entry, books one early by hand or invents one,
and repairs it later. Every number is out of 50,000 months.

| Rules | Completed wrongly | A statement stays open | A batch rolled back |
|---|---|---|---|
| the text's, nothing spoiled | 0 | 283 | 37 |
| the same, Savings a settlement account with trades | 2 | 205 | 16 |
| the text's, spoiled | 3,471 | 10,356 | 1,052 |
| the same, Savings a settlement account with trades | 3,509 | 11,128 | 513 |
| no W69, spoiled | 1,261 | 8,509 | 24,065 |
| the text's, the user only moves entries to another date | 9,928 | 15,913 | 354 |
| the text's, the user only deletes entries | 5,967 | 25,966 | 1,692 |
| the text's, the user only changes amounts | 1,548 | 7,342 | 1,476 |
| the text's, the user only books early by hand | 25 | 761 | 63 |
| the same, a create's own search always bounded | 123 | 953 | 63 |
| destination search bounded by the bookmark (round 3), nothing spoiled | 878 | 10,098 | 36 |
| older transfers fail the balance, nothing spoiled | 0 | 316 | 109 |
| a claim ends the transit, nothing spoiled | 1 | 283 | 37 |

- **"Wrongly" was always the same thing:** a transfer is in the ledger twice, and the
  second copy waits in transit for a line that never comes. The simulation also looks
  for a line without its entry, two lines on one entry, a missing line and a bookmark
  whose balance is not the bank's. None occurred. 0005 has `autobook status` report
  such a wait (0005:2932-2936). In the spoiled months the user had mostly moved an
  entry out of the match window, or deleted it, and undid that after the other
  account's line had booked the transfer again.
- **With nothing spoiled** I traced about twenty of the months that did not finish.
  A statement stayed open over a transfer that came late into reconciled days (point
  2), two equal transfers the user had booked by hand, or a transfer across the start
  of a first statement; or admission had rejected one. A batch went back over a line
  matched to an entry that the opening balance already held (point 4), or because the
  opening balance had agreed with the bank only by chance.
- **It found three faults** that reading had missed: *older transfers*, *in transit*
  and a create's own search. It did not find W32; that came from rereading. A fourth
  finding was a gap in my model and not in the text: without step 2, an entry that the
  user deleted and restored was written a second time (seed 46486, deletions only).
  With W10 in the model that does not happen.
- **Not covered:** the FX gate, other currencies, holds, "unrelated" judgements, skipped
  and rejected rows, statements without a period, and recovery. It tests my model of the
  rules. A rule I modelled differently from what the text says would not show.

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
- The first call: `main_file`, `owned_file`, `store_id`, `source_accounts`,
  `preimages`.

Also for #37 and the review side:

- `reviews.gate_results` holds free text today; what records a review has to write
  `fx_leg` or `currency_unknown` per leg (question 7).
- `existing` gives candidates without any bookmark bound, "that is the pipeline's
  step" (`src/autobook/book/reader.py:259-260`). So the review has to apply the bound
  per kind of search, as `:670` demands.
- `statements.assertion_reason` has no CHECK (`src/autobook/staging.py:167-170`), so
  the new reason can be stored.
- `docs/design/README.md:23-31` names two specifications as examples. It is not wrong
  without this one, and the brief allows two files only.

## Where each field comes from in 0005

| Object or field | 0005 lines |
|---|---|
| the two contracts, the groups of inputs, `{proposal_id, entry, status}`, assertion results, completed, bookmark | 307 |
| account as a component list | 298 |
| `first-call`: paths, pre-images and their hashes | 1801-1824 (hashes 1822-1823) |
| `first-call.store_id`; `first-call.source_accounts` | 2623-2625; 2904-2914 |
| what step 1 keeps | 1801-1824, 1958-1964, 1972-2001 |
| `rows`: proposal ID, disposition, amount, currency, date, narration, document URL | 307; batch membership 1764-1797 |
| `rows.value_date`; `payee`/`narration` in the entry | 1693-1728 (value date 1704-1707) |
| `postings`, `proposed_postings` | 307, 2713-2718 |
| `match.mode`, `match.identity`, `match.hash` | 307, 2720-2723, 2731, 304-306 |
| `trade_line`, `clearing_account` | 307; §18.1 3462-3463 |
| `bound_to_shown` | 1872-1877, 3788-3789 |
| `shown`, `screen`, `shown_entry` | 307, 2242, 2781-2784, 3679-3685 |
| `gate`, and `proposed_postings` on a create | 307, 1229-1243, 2778-2780 |
| `was_applied`, `applied_entry`, `applied_hash` | 1825-1836, 2729-2732 |
| `other_rows`, its `postings` | 1937-1947; 1942, 2713-2718 |
| `lines` | 2090-2099, 2144-2152, 2766-2773 |
| `statements` | 2176-2183, 2766-2773, 2865-2872 |
| `coverage`, `range` | 2080-2091, 2109-2119, 2663-2669 |
| `closing_balances`; a null currency | 307, 2023-2041, 2670-2676; 4257-4264, ch. 5 `:2069`, `src/autobook/pipeline/admission.py:844`, `:875-882` |
| `bookmarks`; a new bookmark | 307, 2879-2902, 2181-2184; `src/autobook/contracts.py:591` |
| `accounts`, `order`, `statement_currencies` | 1160-1167, 1934-1935 |
| `clearing_accounts` | 307, 2750-2753 |
| `known_currencies` | 329, 1636, 3586 |
| `holds`, and where their account comes from | 307, 2737-2748; 884-885, 1168-1173, 1655-1658 |
| `claims` | 307, §8.2 (1441-1590) |
| `unrelated`, and what it covers | 2044-2049 |
| `apply-out.operation_id` | 2298-2310 |
| `apply-out.preimages`; which hash | 1961-1967, 2210-2213, 2795-2801; 2308-2310, 2529-2530 |
| `balances`, `reason`, `unevidenced`, `completed` | 2126-2143, 2153-2187 |
| `outcome`, exit codes | 281-294, 1958-1971, 2193-2213 |

Rules that R6 makes precise: searches 1449-1455, 1866-1907, 2928-2936; the batch's own
entries 1983-1992, 3686-3705, 3715-3748; possible counterparts 1905-1947, 1249-1258;
the balance 2029-2152, 2948-2965. The line of each check's quote is printed by the
script below.

## Commit readiness

- The patch applies to a clean index of the base and gives byte-identical files.
  No trailing whitespace.
- **The pinned commit hook did not run.** `pre-commit run --files` has to fetch
  gitleaks v8.30.1 from `github.com`, which this sandbox does not reach. The installed
  gitleaks 8.21.2 on both staged files, called as the hook calls it, finds nothing. The
  other hook refuses by file name only, and neither file matches.
- `git status` shows the two files, plus `.claude/*` and `.mcp.json`, which are the
  sandbox's placeholders and not part of the patch.

## Red to green, and the three questions

- Red on the base: `git cat-file -e HEAD:docs/design/specs/apply-in/v1.md` fails.
- **(a) Genuine red?** For the patch, only in that sense. There is no test, and
  C4-verify is expected to report UNVERIFIABLE (exit 77). For the round 3 defects
  there is a red in my model: with round 3's rule the same example gives the wrong
  result. C12's first row is `created` (booked twice), its third row is `created`
  alone, its second account rolls the batch back, and C13 completes the statement.
- **(b) Production path?** Not applicable: no code changes. The script reads the
  specification, 0005 and `staging.py` themselves. Its part 3 is my own model of R5 to
  R7, **not** the writer: it shows that the examples follow the stated rules.
- **(c) Fault in the fixture?** Yes. C12 holds the entry behind the bookmark, the gated
  row and the changed second account; C13 the moved entry; C4 the pasted copies.

What the script does **not** show: that the table of checks is complete. That is by
reading 0005. Each row's **Reads** is compared with a second listing by rule, which I
wrote from the same reading.

## Throwaway check (criterion 6)

`check.py`, run from the target root with `python3 -I`. It is not part of the patch.
The simulation, `sim.py`, follows after its output.

````python
import copy, datetime, json, pathlib, re

spec = pathlib.Path("docs/design/specs/apply-in/v1.md").read_text(encoding="utf-8")
prop = pathlib.Path("docs/design/proposals/draft/0005-beancount-ledger.md").read_text(encoding="utf-8")
schema = pathlib.Path("src/autobook/staging.py").read_text(encoding="utf-8")
problems = []


def need(ok, what):
    if not ok:
        problems.append(what)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def section(title):
    return re.search(r"^### %s\..*?\n(.*?)(?=^##)" % title, spec, re.M | re.S).group(1)


def first_column(title, header):
    return {cells(l)[0].strip("`") for l in section(title).splitlines() if l.startswith("| `")} - {header}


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
            return isinstance(v, list) and all([obj(x, ref.group(2)) for x in v])
        return obj(v, ref.group(2))
    if t == "array of accounts":
        return isinstance(v, list) and all(of_type(x, "array of strings, account") for x in v)
    if t.startswith("array of strings"):
        if not (isinstance(v, list) and all(isinstance(x, str) and x for x in v)):
            return False
        if t.endswith("account"):
            return bool(v) and not any(":" in x for x in v)
        return not t.endswith("SHA-256") or all(re.fullmatch(SHA, x) for x in v)
    if t.startswith("integer"):
        low = {"integer, `1`": 1, "integer, from 0": 0, "integer, at least 1": 1}.get(t)
        return type(v) is int and (low is None or v >= low) and (t != "integer, `1`" or v == 1)
    if t == "boolean":
        return type(v) is bool
    if not isinstance(v, str):
        return False
    if t == "string, date":
        return datetime.date.fromisoformat(v).isoformat() == v
    if t in ("string, R9", "string, R10"):
        return v in (statuses if t.endswith("R9") else reasons)
    if t.startswith("string, `"):
        return v == t.split("`")[1]
    if t.startswith("string:"):
        return v in re.findall(r"`([^`]+)`", t)
    need(t in PATTERNS, f"unknown type {t!r}")
    return bool(re.fullmatch(PATTERNS.get(t, "(?!)"), v))


def obj(o, name):
    table = tables[name]
    if not isinstance(o, dict) or set(o) != set(table):
        keys = set(o) if isinstance(o, dict) else set()
        problems.append(f"{name}: missing {set(table) - keys} extra {keys - set(table)}")
        return False
    ok = True
    for key, (t, null) in table.items():
        good = not null.startswith("never") if o[key] is None else of_type(o[key], t)
        good &= o[key] != [] or "never `[]`" not in null
        if not good:
            problems.append(f"{name}.{key}: bad value {o[key]!r} for {t!r} / {null!r}")
        ok &= good
    return ok


# 1. every example block parses, and its keys and required fields are right
docs, name, count = {}, None, 0
for head, text in re.findall(r"^### ([^\n]+)|^```json\n(.*?)^```$", spec.split("## Conformance", 1)[1], re.M | re.S):
    if head:
        name, count = head.split(".")[0], 0
        continue
    d = json.loads(text)
    kind = d.get("contract", "first-call")
    docs[name, count] = d
    print(f"{name:14} {count} {kind:10} parses; keys and required fields:", "ok" if obj(d, kind) else "BAD")
    count += 1
flat = json.dumps(list(docs.values()))
for unused in sorted(set(tables) - {"first-call", "apply-in", "apply-out"}):
    if unused not in ("hold", "unrelated"):
        need(f'"{next(iter(tables[unused]))}"' in flat, f"no example reaches {unused}")

# 2. each document agrees with itself and with the apply-in before it; every case of criterion 6 is there
seen, pairs = set(), []
for (name, n), d in docs.items():
    at = f"{name} {n}"
    if d.get("contract") == "apply-in":
        given = d
        order = [(r["date"], r["proposal_id"]) for r in d["rows"]]
        need(order == sorted(order), f"{at}: row order")
        lines = {l["proposal_id"]: l for l in d["lines"]}
        staged = {r["proposal_id"] for r in d["rows"] + d["other_rows"]}
        need(staged == {l["proposal_id"] for l in d["lines"] if l["status"] != "applied"}, f"{at}: rows, other rows and lines")
        keys = {(tuple(l["source_account"]), l["line_key"]) for l in d["lines"]}
        for r in d["rows"]:
            l = lines[r["proposal_id"]]
            need(all(l[k] == r[k] for k in ("source_account", "date", "amount_cents", "currency")), f"{at}: row and line differ")
            need((r["match"] is None) == (r["postings"] is not None) == (r["bound_to_shown"] is not None), f"{at}: match or postings")
            if r["postings"] is not None:
                need(sum(p["amount_cents"] for p in r["postings"]) == 0, f"{at}: sum")
                need(r["postings"][0]["account"] == r["source_account"]
                     and r["postings"][0]["amount_cents"] == r["amount_cents"], f"{at}: source posting")
                need(r["proposed_postings"], f"{at}: a create shows no proposed postings")
            else:
                need(l["matched_entry"] == r["match"]["identity"], f"{at}: matched entry")
                need(any(e["identity"] == r["match"]["identity"] for s in r["shown"]["exact"] for e in s["entries"]), f"{at}: match not shown")
            if any(x["result"] == "currency_unknown" for x in r["gate"]):
                seen.add("gate, kept" if r["postings"] == r["proposed_postings"] else "gate, edited")
        for c in d["claims"]:
            need(c["hash"] is not None or c["status"] != "applied", f"{at}: applied claim without a hash")
            need(c["entry"].startswith("AB-") or c["hash"] in (None, c["entry"]), f"{at}: claim hash is not the content hash")
        for c in d["closing_balances"]:
            need(c["currency"] is not None or c["date"] is None, f"{at}: dated balance without a currency")
        for s in d["statements"]:
            need(all((tuple(s["source_account"]), k) in keys for k in s["line_keys"]), f"{at}: line keys")
        settled = {tuple(c["source_account"]) for c in d["clearing_accounts"]}
        for r in d["rows"]:
            need((r["shown"]["settlement"] is not None) == (tuple(r["source_account"]) in settled), f"{at}: settlement set")
        seen |= {r["disposition"] for r in d["rows"]} | {r["match"]["mode"] for r in d["rows"] if r["match"]}
        if all(r["match"] for r in d["rows"]):
            seen.add("matched only")
        if any(r["trade_line"] and r["shown"]["settlement"] == [{"account": r["source_account"], "entries": []}] for r in d["rows"]):
            seen.add("trade create, empty evidence set")
        if any(len(r["shown"]["exact"]) == 2 for r in d["rows"]):
            seen.add("transfer searched in two accounts")
    elif d.get("contract") == "apply-out":
        pairs.append((name, n, given, d))
        need(d["batch"] == given["batch"], f"{at}: batch")
        need([r["proposal_id"] for r in d["rows"]] == [r["proposal_id"] for r in given["rows"]], f"{at}: rows")
        need((d["failed_check"] is None) == (d["outcome"] == "applied"), f"{at}: failed_check")
        for r, g in zip(d["rows"], given["rows"]):
            need((r["queue_reason"] is None) == (r["status"] != "queued"), f"{at}: queue_reason")
            need((r["applied_hash"] is None) == (r["status"] not in ("created", "matched")), f"{at}: hash")
            seen |= {"queued row"} if r["status"] == "queued" else set()
            if r["status"] == "matched":
                need((r["entry"], r["applied_hash"]) == (g["match"]["identity"], g["match"]["hash"]), f"{at}: entry or applied_hash")
        for b in d["balances"]:
            need((b["reason"] is None) == (b["result"] != "deferred"), f"{at}: reason")
            seen |= {b["result"] + " balance"}
        seen |= {"completed statement"} if d["completed"] else set()
        if d["outcome"] == "rolled_back" and any(p["kind"] == "rejected" for p in d["preimages"]):
            seen.add("rolled back with rejected pre-image")
wanted = {"create", "create_split", "search", "chosen", "trade create, empty evidence set", "matched only",
          "transfer searched in two accounts", "queued row", "deferred balance", "failed balance",
          "rolled back with rejected pre-image", "completed statement", "gate, kept", "gate, edited"}
print("cases wanted and not shown:", sorted(wanted - seen))
need(wanted <= seen, "a case of criterion 6 is missing")

# 3. a model of R5 to R7: it sees one apply-in and a small ledger, and gives the rows, balances and completed statements
CK, SV, CASH = ("Assets", "Bank", "Checking"), ("Assets", "Bank", "Savings"), ("Assets", "Broker", "Cash")
OTHER, DAY = ("Expenses", "Other"), datetime.date.fromisoformat
ID = "AB-01JZ8M3Q6T5W9X2C4V7B1N0"


def entry(ident, date, *postings, fp=None):
    full = [x for x in re.findall(r'"(%s|AB-%s)"' % (SHA, ULID), flat) if x.startswith(ident)]
    ident = full[0] if full else ident
    return {"id": ident, "fp": fp or ident, "date": date, "ps": postings + ((OTHER, -sum(c for _, c in postings)),)}


def opening(account, cents):
    return entry("opening " + account[-1], "2020-01-01", (account, cents))


def net(ps, account):
    return sum(c for a, c in ps if a == account)


def postings(ps):
    return [(tuple(p["account"]), p["amount_cents"]) for p in ps or []]


def near(a, b):
    return abs((DAY(a) - DAY(b)).days) <= 5


def side(r, ps):  # one side of a possible pair
    return {"id": r["proposal_id"], "src": tuple(r["source_account"]), "date": r["date"], "cents": r["amount_cents"], "ps": postings(ps)}


def facing(x, y):  # "Possible counterparts"
    return (y["src"] != x["src"] and y["cents"] * x["cents"] < 0 and near(y["date"], x["date"])
            and net(x["ps"][1:], y["src"]) and net(y["ps"][1:], x["src"]))


class Run:
    """`old` names the rules of an earlier round to use instead of the text's."""

    def __init__(self, given, ledger, opens=(), old=()):
        self.d, self.opens, self.old = given, dict(opens), old
        self.ledger1 = ledger
        self.marks = {tuple(b["account"]): b for b in given["bookmarks"]}
        self.sources = {tuple(a["account"]): a for a in given["accounts"]}
        self.clearing = {tuple(c["account"]) for c in given["clearing_accounts"]}
        self.lines = given["lines"]
        self.written = {}  # proposal ID -> the row that writes it

    def copies(self, ledger, ident):
        return [e for e in ledger if e["id"] == ident]

    def balance(self, ledger, a, day):
        return sum(net(e["ps"], a) for e in ledger if e["date"] <= day)

    def validated(self, ledger, a, ident):  # the claim of A on this entry, else None
        for c in self.d["claims"]:
            if tuple(c["account"]) == a and c["entry"] == ident and c["status"] == "applied":
                hits = self.copies(ledger, ident)
                if len(hits) == 1 and hits[0]["fp"] == c["hash"]:
                    return c
        return None

    def origin(self, ledger, e, a):  # R5, "Whose entry it is"
        rows = [tuple(l["source_account"]) for l in self.lines if l["proposal_id"] == e["id"]]
        first = e["ps"][0][0]
        gone = not rows and first in self.marks and self.marks[first]["through_date"] >= e["date"]
        if a in rows or gone and first == a:
            return "own"
        if not e["id"].startswith("AB-") or len(self.copies(ledger, e["id"])) != 1:
            return "nobody"
        claimed = any(c["entry"] == c["proposal_id"] == e["id"] and self.validated(ledger, tuple(c["account"]), e["id"])
                      for c in self.d["claims"])
        return "another" if claimed or e["id"] in self.written or gone else "nobody"

    def in_transit(self, ledger, a, e):
        return a in self.marks and e["id"] in self.marks[a]["in_transit"] and not (
            "a claim ends the transit" in self.old and self.validated(ledger, a, e["id"]))

    def reconciled(self, a, e):  # on or before the bookmark of the searched account
        return a in self.marks and e["date"] <= self.marks[a]["through_date"]

    def changed(self, ledger, a):  # the reconciled period of A is not what its bookmark recorded, whatever this batch writes
        mark = self.marks.get(a)
        return mark and self.balance([e for e in ledger if e["id"] not in self.written], a, mark["through_date"]) != mark["ledger_balance_cents"]

    def exact(self, ledger, a, day, cents, source=True, create=False):  # claim-blind
        bound = source and not (create and self.changed(ledger, a) and "a create always bound" not in self.old) or "destination bound by the bookmark" in self.old
        return [e for e in ledger if net(e["ps"], a) == cents and near(e["date"], day)
                and not (bound and self.reconciled(a, e) and not self.in_transit(ledger, a, e))
                and not (e["id"] in self.written and tuple(self.written[e["id"]]["source_account"]) == a)]

    def transfer(self, ledger, a, day, cents):
        changed = self.changed(ledger, a) and "transfer screen always bound" not in self.old
        return [e for e in ledger if e["id"].startswith("AB-") and near(e["date"], day) and net(e["ps"], a) * cents > 0
                and self.origin(ledger, e, a) != "own"
                and not (self.reconciled(a, e) and e["id"] not in self.written and not changed
                         and not self.in_transit(ledger, a, e))
                and not (len(self.copies(ledger, e["id"])) == 1 and self.validated(ledger, a, e["id"]))]

    def gate(self, ps, currency="EUR"):
        found = set()
        for a in {a for a, _ in ps[1:]}:
            if a in self.clearing or a[0] not in ("Assets", "Liabilities"):
                continue
            if a in self.sources:
                if self.sources[a]["statement_currencies"] != [currency]:
                    found.add((a, "fx_leg"))
            elif self.opens.get(a, []) != [currency]:
                known = self.opens.get(a, [])
                found.add((a, "currency_unknown" if not known or currency in known else "fx_leg"))
        return found

    def trade(self, ledger, e):  # an S1 trade entry as written
        if not any(a in self.clearing for a, _ in e["ps"]) or len(self.copies(ledger, e["id"])) != 1:
            return False
        return e["id"] in self.written or any(c["entry"] == c["proposal_id"] == e["id"] and self.validated(ledger, tuple(c["account"]), e["id"])
                                              for c in self.d["claims"])

    def evidence(self, a, e):  # trade evidence, as far as these ledgers can show it: no costs, prices or securities
        return any(x in self.clearing for x, _ in e["ps"]) or self.settles(a) and len(e["ps"]) > 2

    def settles(self, a):  # a settlement account
        return any(tuple(c["source_account"]) == a for c in self.d["clearing_accounts"])

    def around(self, ledger, a, day, pid):  # the settlement evidence of a line: its own window, and one hop further what is trade evidence
        days = [l["date"] for l in self.lines if tuple(l["source_account"]) == a and l["proposal_id"] != pid and near(l["date"], day)]
        return [e for e in ledger if any(x == a for x, _ in e["ps"]) and not self.trade(ledger, e)
                and (near(e["date"], day) or self.evidence(a, e) and any(near(e["date"], d) for d in days))]

    def legs(self, r):  # the user's own accounts a create moves, but its source
        ps = postings(r["postings"])
        return {a: net(ps, a) for a, _ in ps[1:] if a[0] in ("Assets", "Liabilities") and a not in self.clearing}

    def screens(self, r, ledger):
        src, day, cents = tuple(r["source_account"]), r["date"], r["amount_cents"]
        bag = lambda es: sorted((e["id"], e["fp"]) for e in es if e["id"] != r["proposal_id"])
        out = {("exact", src): bag(self.exact(ledger, src, day, cents, create=not r["match"])), ("transfer", src): bag(self.transfer(ledger, src, day, cents))}
        for a, c in self.legs(r).items():
            out["exact", a] = bag(self.exact(ledger, a, day, c, source=False))
            out["transfer", a] = bag(self.transfer(ledger, a, day, c))
        if r["shown"]["settlement"] is not None:
            out["settlement", src] = bag(self.around(ledger, src, day, r["proposal_id"]))
        return out

    def free(self, r, ledger):  # the candidates of a match: no other row of the account claims them
        src = tuple(r["source_account"])
        return [e for e in self.exact(ledger, src, r["date"], r["amount_cents"])
                if not any(tuple(c["account"]) == src and c["entry"] == e["id"] and c["proposal_id"] != r["proposal_id"] for c in self.d["claims"])]

    def view(self, r, ledger):  # what the projection may not disturb
        now = self.screens(r, ledger)
        if r["match"]:
            now = {k: v for k, v in now.items() if k[0] == "settlement"}
            if r["match"]["mode"] == "search":
                now["match", "only candidate"] = sorted(e["id"] for e in self.free(r, ledger))
        return now

    def there(self, r):  # step 2, W10 to W12
        if self.copies(self.ledger1, r["applied_entry"] if r["match"] else r["proposal_id"]):
            return "already_in_ledger", None
        return ("entry_missing", None) if r["was_applied"] else None

    def row(self, r):  # step 3 but the pairs: None, or (status, reason)
        ledger, src = self.ledger1, tuple(r["source_account"])
        now = self.screens(r, ledger)
        shown = {(k, tuple(s["account"])): sorted((e["identity"], e["fingerprint"]) for e in s["entries"] for _ in range(e["count"]))
                 for k in ("exact", "transfer", "settlement") for s in r["shown"][k] or []}
        if r["match"]:
            m = r["match"]
            hits = self.copies(ledger, m["identity"])
            if not hits or len(hits) == 1 and hits[0]["fp"] != m["hash"]:
                return "match_changed", None
            if len(hits) > 1:
                if any(e["fp"] != m["hash"] for e in hits):
                    return "queued", "the entry's autobook-id is on more than one entry"
                if m["mode"] == "chosen":
                    return "queued", "the entry has an identical copy"
                return "queued", "ambiguous match" if not m["identity"].startswith("AB-") else "the entry's autobook-id is on more than one entry"
            free = self.free(r, ledger)
            if hits[0] not in free:
                return "queued", "match-fails"
            if m["mode"] == "search" and len(free) > 1:
                return "queued", "ambiguous match"
            if m["mode"] == "search" and r["trade_line"]:  # the trade predicate, whatever claims a candidate
                if len(self.exact(ledger, src, r["date"], r["amount_cents"])) > 1:
                    return "queued", "ambiguous match"
                if all(net(hits[0]["ps"], a) != -r["amount_cents"] for a in self.clearing):
                    return "queued", "match-fails"
            elif m["mode"] == "search" and self.evidence(src, hits[0]):
                return "queued", "the entry is trade evidence"
        held = [c for c in self.d["claims"] if c["status"] == "unverified"]
        ids = {r["match"]["identity"]} if r["match"] else {i for v in now.values() for i, _ in v}
        lost = [c["proposal_id"] for c in held if not self.copies(ledger, c["entry"])]
        if ids & {c["entry"] for c in held} or r["postings"] and any(
                facing(side(r, r["postings"]), side(o, o["postings"])) for o in self.d["other_rows"] if o["proposal_id"] in lost):
            return "queued", "the entry is claimed by an unverified row"
        saw = {(tuple(g["account"]), g["result"]) for g in r["gate"]}
        if self.gate(postings(r["proposed_postings"])) != saw:
            return "queued", "fx-gate-changed"
        if r["postings"]:
            new = self.gate(postings(r["postings"])) - saw
            if new:
                return "queued", "fx-gate-changed" if any(x == "fx_leg" for _, x in new) else "destination currency unknown"
            if r["bound_to_shown"]:
                if any(now[k] != shown.get(k, []) for k in now if k[0] == "exact"):
                    return "queued", "needs a match decision"
            else:
                for e in self.exact(ledger, src, r["date"], r["amount_cents"], create=True):
                    several = len(self.copies(ledger, e["id"])) > 1
                    if several and e["id"].startswith("AB-"):
                        return "queued", "the entry's autobook-id is on more than one entry"
                    if several or self.legs(r) or not self.validated(ledger, src, e["id"]):
                        return "queued", "needs a match decision"
                if any(self.evidence(src, e) and (e["id"], e["fp"]) not in shown.get(("exact", src), [])
                       and ("no exemption in W32" in self.old or not self.trade(ledger, e))
                       for e in self.exact(ledger, src, r["date"], r["amount_cents"], create=True)):
                    return "queued", "the entry is trade evidence"
                if any(now["exact", a] for a in self.legs(r)):
                    return "queued", "needs a match decision"
            if any(now[k] != shown.get(k, []) for k in now if k[0] == "transfer"):
                return "queued", "transfer amounts disagree"
        if any(now[k] != shown.get(k, []) for k in now if k[0] == "settlement"):
            return "queued", "evidence-changed"
        return None

    def pairs(self, verdict):  # "Possible counterparts"
        gated = lambda r, ps: side(r, ps) | {
            "out": bool(self.gate(postings(ps)) - {(tuple(g["account"]), g["result"]) for g in r.get("gate", [])})}
        sides, live = [], {}
        for r in self.d["rows"]:
            v = verdict.get(r["proposal_id"])
            if v is None and r["postings"]:
                live[r["proposal_id"]] = gated(r, r["postings"])
            elif v and v[0] != "already_in_ledger" and "survivors only" not in self.old:
                sides += [gated(r, ps) for ps in (r["postings"], r["proposed_postings"]) if ps]
        sides += [gated(r, r["postings"]) for r in self.d["other_rows"] if r["status"] in ("pending", "approved")]
        sides += live.values()

        def mates(x):
            found = {}
            for y in sides:
                if facing(x, y):
                    found.setdefault(y["id"], y)
                    found[y["id"]]["out"] |= y["out"]
            return list(found.values())

        both = lambda x, y: net(x["ps"], y["src"]) == y["cents"]
        place = lambda x: self.sources[x["src"]]["order"]
        out = {}
        for i, x in live.items():
            near_by = mates(x)
            if any(y["out"] or place(y) is None for y in near_by):
                out[i] = "queued", "counterpart not bookable"
            elif len(near_by) > 1 or any(len(mates(y)) > 1 for y in near_by):
                out[i] = "queued", "ambiguous transfer"
            elif near_by:
                [y] = near_by
                if not both(x, y) and not both(y, x):
                    out[i] = "queued", "transfer amounts disagree"
                elif place(x) is None or both(y, x) and not (both(x, y) and place(x) < place(y)):
                    out[i] = "queued", "pending transfer"
        return out

    def rows(self):
        verdict = {r["proposal_id"]: self.there(r) or self.row(r) for r in self.d["rows"]}
        verdict.update(self.pairs(verdict))
        chosen, after = [], self.ledger1  # the projection, in one pass; `after` is the ledger with what is selected
        order = {"match": "ambiguous match", "exact": "needs a match decision", "transfer": "transfer amounts disagree", "settlement": "evidence-changed"}
        for r in self.d["rows"]:
            pid = r["proposal_id"]
            if verdict[pid]:
                continue
            new = [] if r["match"] else [{"id": pid, "fp": "as written", "date": r["date"], "ps": tuple(postings(r["postings"]))}]
            self.written.update({pid: r} if new else {})
            views = [(self.view(r, self.ledger1), self.view(r, after))] + [(self.view(q, after), self.view(q, after + new)) for q in chosen]
            clash = {k[0] for was, now in views for k in was if was[k] != now[k]}
            if clash:
                self.written.pop(pid, None)
                verdict[pid] = "queued", next(order[k] for k in order if k in clash)
            else:
                chosen.append(r)
                after = after + new
        self.new = after[len(self.ledger1):]
        self.verified = [r for r in self.d["rows"] if verdict[r["proposal_id"]] is None]
        return [(r["proposal_id"], *(verdict[r["proposal_id"]] or ("matched" if r["match"] else "created", None))) for r in self.d["rows"]]

    def step7(self):
        ledger = self.ledger1 + self.new
        done = {r["proposal_id"]: (r["match"]["identity"] if r["match"] else r["proposal_id"]) for r in self.verified}
        touched = {tuple(r["source_account"]) for r in self.verified} | {a for r in self.verified for a, _ in postings(r["postings"])}
        if "every balance passed" in self.old:
            touched = {tuple(b["account"]) for b in self.d["closing_balances"]}
        claims = {c["proposal_id"]: c for c in self.d["claims"]}
        got, completed, self.new_marks = [], [], {}
        for b in self.d["closing_balances"]:
            a, to = tuple(b["account"]), b["date"]
            if a not in touched:
                continue
            result = lambda *x: got.append((b["statement_sha256"], *x))
            if to is None:
                result("deferred", "undated_balance", [])
                continue
            mark = self.marks.get(a)
            lines = [l for l in self.lines if tuple(l["source_account"]) == a]
            ranges = [r for c in self.d["coverage"] if tuple(c["account"]) == a for r in c["ranges"]]
            later = lambda day, n: (DAY(day) + datetime.timedelta(n)).isoformat()
            start = later(mark["through_date"], 1) if mark else min([r["from"] for r in ranges] + [l["date"] for l in lines])
            if "no bookmark, no bound" in self.old and not mark:
                start = "0001-01-01"

            def entry_of(l):  # the entry of an applied line, else None
                pid = l["proposal_id"]
                if pid in done:
                    return self.copies(ledger, done[pid])[0]
                if l["status"] != "applied":
                    return None
                hits = self.copies(ledger, claims[pid]["entry"])
                if len(hits) != 1 or net(hits[0]["ps"], a) != l["amount_cents"]:
                    return None
                if "the entry's own date" in self.old:
                    return hits[0] if hits[0]["date"] == l["entry_date"] else None
                fits = near(hits[0]["date"], l["date"]) and (
                    not mark or hits[0]["date"] > mark["through_date"] or hits[0]["id"] in mark["in_transit"])
                return hits[0] if fits else None

            entries = {l["proposal_id"]: entry_of(l) for l in lines}
            used = {e["id"] for e in entries.values() if e}
            covered = lambda lo, hi: all(mark and day <= mark["through_date"] or any(r["from"] <= day <= r["to"] for r in ranges)
                                         for day in (later(lo, n) for n in range((DAY(hi) - DAY(lo)).days + 1)))
            inside = [e for e in ledger if e["date"] <= to and any(x == a for x, _ in e["ps"])]
            if "no bookmark, no bound" not in self.old and not covered(start, to):
                result("deferred", "uncovered_history", [])
                continue
            open_lines = [l for l in lines if entries[l["proposal_id"]] is None or l["date"] <= to < entries[l["proposal_id"]]["date"]]

            def candidate(l):
                for e in self.exact(ledger, a, l["date"], l["amount_cents"]):
                    taken = e["id"] in used or self.validated(ledger, a, e["id"])
                    if e["date"] <= to and (len(self.copies(ledger, e["id"])) > 1 or not taken):
                        return True
                return False

            if any(candidate(l) for l in open_lines):
                result("deferred", "candidate", [])
                continue

            if self.settles(a) and any(e["date"] <= to for l in open_lines for e in self.around(ledger, a, l["date"], l["proposal_id"])):
                result("deferred", "settlement_evidence", [])
                continue

            def counterpart(e):
                if e["id"] in used:
                    return False
                if e["date"] >= start:
                    return self.origin(ledger, e, a) == "another"
                if mark:
                    return e["id"] in mark["in_transit"] and sum(x["date"] <= mark["through_date"] for x in self.copies(ledger, e["id"])) == 1
                return self.origin(ledger, e, a) == "another" and later(e["date"], 5) > to

            others = [e for e in inside if counterpart(e)]
            named = {c["entry"] for c in self.d["claims"] if tuple(c["account"]) == a}
            if "no bookmark check" in self.old:
                named = set()
            loose = [e for e in inside if e not in others and e["id"] not in used and (e["date"] >= start or e["id"] in named)]
            older = [e for e in inside if e not in others + loose and e["id"] not in used and e["date"] < start and self.origin(ledger, e, a) == "another"]
            older = [] if mark or "older transfers fail" in self.old else older
            expected = b["amount_cents"] + sum(net(e["ps"], a) for e in others)
            for l in lines:
                e = entries[l["proposal_id"]]
                if l["date"] <= to and (e is None or e["date"] > to):
                    expected -= l["amount_cents"]
                elif l["date"] > to and e and e["date"] <= to:
                    expected += l["amount_cents"]
            gap = self.balance(ledger, a, to) - expected

            def explained(es):
                each = [net(e["ps"], a) for e in es]
                return sum(x for x in each if x < 0) <= gap <= sum(x for x in each if x > 0)

            if any(not covered(later(e["date"], -5), to) for e in others) or not explained(loose) and explained(loose + older):
                result("deferred", "counterpart_span", [])
                continue
            if mark and "no bookmark check" not in self.old and self.balance(ledger, a, mark["through_date"]) != mark["ledger_balance_cents"]:
                result("deferred", "reconciled_period_changed", [])
                continue
            if not explained(loose):
                result("failed", None, [])
                break
            if loose:
                result("deferred", "unevidenced", [(e["id"], e["date"], f"{net(e['ps'], a) / 100:.2f}") for e in loose])
                continue
            result("asserted", None, [])
            if not [l for l in open_lines if l["date"] <= to] and not any(entries[l["proposal_id"]] is None for l in lines if l["date"] <= to):
                completed.append(b["statement_sha256"])
                early = [e for l in lines if (e := entries[l["proposal_id"]]) and l["date"] > to >= e["date"]]
                self.new_marks[a] = {"account": list(a), "currency": b["currency"], "through_date": to, "bank_balance_cents": b["amount_cents"],
                                     "ledger_balance_cents": self.balance(ledger, a, to), "in_transit": [e["id"] for e in others + early],
                                     "statement_sha256": b["statement_sha256"]}
                need(self.balance(ledger, a, to) - sum(net(e["ps"], a) for e in others + early) == b["amount_cents"], "a new bookmark does not add up")
        return got, completed


base = [opening(CK, 150000), opening(SV, 500000)]
pkh = entry(ID + "PKH", "2026-07-07", (CK, -10000), (SV, 10000), fp=docs["C6", 0]["claims"][0]["hash"])
pkx = entry(ID + "PKX", "2026-07-31", (CK, -6000), (SV, 6000), fp=docs["C10", 0]["claims"][1]["hash"])
pm1 = entry(ID + "PM1", "2026-08-31", (CK, -10000), (SV, 10000), fp=docs["C11", 0]["claims"][0]["hash"])
pm2 = entry(ID + "PM2", "2026-07-02", (CK, -100000), (CASH, 100000), fp=docs["C4", 0]["claims"][0]["hash"])
twin = docs["C4", 1]["balances"][0]["unevidenced"][0]["entry"]
c4 = [opening(CK, 250000), opening(CASH, 100000), pm2, entry(twin, "2026-07-04", (CASH, 100000))]
june = entry(ID + "PM7", "2026-06-29", (SV, -10000))
moved = entry(ID + "PM8", "2026-06-10", (CK, -4290), fp="as moved")
PRE = ("Assets", "Deposits", "Prepaid")
LEDGERS = {  # the ledger of step 1 behind each apply-out, and what `open` names for accounts without statements
    ("C1", 1): (base[:1], ()), ("C1", 2): ([opening(CK, 148800)], ()),
    ("C2", 1): (base[:1] + [entry("6d0e656f", "2026-07-20", (CK, -1500))], ()),
    ("C3", 1): (base[:1] + [entry("b28111b0", "2026-07-05", (CK, -3000)), entry("by hand", "2026-07-15", (CK, -1850))], ()),
    ("C4", 1): (c4, ()), ("C4", 2): (c4 + [pm2], ()),
    ("C4", 3): (c4 + [entry(ID + "PM2", "2026-07-02", (CK, -20000), (CASH, 20000), fp="edited")], ()),
    ("C5", 1): ([opening(CASH, 100000)], ()),
    ("C6", 1): (base + [pkh, entry("4d57c96d", "2026-07-09", (CK, -2500))], ()), ("C7", 1): (base, ()),
    ("C8", 1): (base + [entry(ID + "PKP", "2026-07-03", (CK, -6450), fp="edited")], ()),
    ("C9", 1): (base[:1], {("Assets", "Deposits", "Rental"): [], ("Assets", "Deposits", "Parking"): []}),
    ("C10", 1): ([opening(CK, 147500), opening(SV, 500000), pkh, pkx], ()), ("C11", 1): (base + [pm1, pm1], ()),
    ("C12", 1): ([opening(CK, 150000), opening(SV, 511200), june], {PRE: []}), ("C13", 1): (base[:1] + [moved], ()),
}


def show(run):
    rows = run.rows()
    left = [r for r in rows if r[1] in ("created", "matched")]
    balances, completed = run.step7() if left else ([], [])
    return rows, balances, completed


for name, n, given, d in pairs:
    ledger, opens = LEDGERS[name, n]
    run = Run(given, ledger, opens)
    rows, balances, completed = show(run)
    failed = any(b[1] == "failed" for b in balances)
    need(failed == (d["outcome"] == "rolled_back"), f"{name} {n}: outcome")
    if not failed:
        need(rows == [(r["proposal_id"], r["status"], r["queue_reason"]) for r in d["rows"]], f"{name} {n}: rows {rows}")
        need(completed == d["completed"], f"{name} {n}: completed {completed}")
        need([*getattr(run, "new_marks", {}).values()] == d["bookmarks"], f"{name} {n}: new bookmarks {getattr(run, 'new_marks', {})}")
    told = [(b["statement_sha256"], b["result"], b["reason"], [(u["entry"], u["date"], u["amount"]) for u in b["unevidenced"]]) for b in d["balances"]]
    need(balances == told, f"{name} {n}: balances {balances}")
    print(f"{name} {n}: rows", [r[2] or r[1] for r in rows], "balances", [b[2] or b[1] for b in balances], "completed", len(completed))

print("\nthe same, with one rule of an earlier round:")


def old(name, n, *rules, given=None, ledger=None, opens=None):
    base_given = next(g for a, b, g, _ in pairs if (a, b) == (name, n))
    book, shut = LEDGERS[name, n]
    run = Run(given or base_given, ledger if ledger is not None else book, opens if opens is not None else shut, rules)
    rows, balances, completed = show(run)
    return [r[2] or r[1] for r in rows], [b[2] or b[1] for b in balances], f"completed {len(completed)}"


print("C12, destination search bound by the bookmark:", *old("C12", 1, "destination bound by the bookmark"))
print("C12, pairing among the rows still in the batch:", *old("C12", 1, "survivors only"))
print("C12, every balance passed is evaluated, no bookmark check:", *old("C12", 1, "every balance passed", "no bookmark check"))
print("C13, a line judged by its entry's own date, no bookmark check:", *old("C13", 1, "the entry's own date", "no bookmark check"))
print("C13, judged by the line's date, no bookmark check:", *old("C13", 1, "no bookmark check"))
print("C1, every posting of an account without a bookmark counts:", *old("C1", 1, "no bookmark, no bound"))

print("\ncases no example shows, by the text's rules (and an earlier one):")


def given_of(name):
    return copy.deepcopy(next(g for a, _, g, _ in pairs if a == name))


# step 2: the entry is there already, and it is gone
g = given_of("C1")
r = g["rows"][0]
back = {"id": r["proposal_id"], "fp": "as applied", "date": r["date"], "ps": tuple(postings(r["postings"]))}
was_there = old("C1", 1, given=g, ledger=LEDGERS["C1", 1][0] + [back])[0]
r["was_applied"] = True
print("C1, its entry in the ledger already:", was_there, "; applied before and its entry gone:", old("C1", 1, given=g)[0])
# C12 where the command left the gated row out itself
g = given_of("C12")
[gated] = [r for r in g["rows"] if r["proposal_id"].endswith("PM4")]
g["rows"].remove(gated)
g["other_rows"] = [{k: gated[k] for k in ("proposal_id", "source_account")} | {"status": "pending"} | {k: gated[k] for k in ("date", "amount_cents", "currency", "postings")}]
print("C12, the gated row in other_rows:", *old("C12", 1, given=g))
# two equal debits and one credit
g = given_of("C7")
twice = copy.deepcopy(g["rows"][0])
twice["proposal_id"], twice["date"] = ID + "PMZ", "2026-07-26"
g["rows"].append(twice)
print("C7, a second equal debit:", *old("C7", 1, given=g))
# C13's entry moved by three days only, and C13 for an account without a bookmark
g = given_of("C13")
g["lines"][0]["entry_date"] = "2026-07-11"
print("C13, the entry moved to 11 July:", *old("C13", 1, given=g, ledger=base[:1] + [entry(ID + "PM8", "2026-07-11", (CK, -4290), fp="as moved")]))
g = given_of("C13")
g["bookmarks"] = []
print("C13, no bookmark yet:", *old("C13", 1, given=g), "; without the claimed entry among the unevidenced:", *old("C13", 1, "no bookmark check", given=g))
# a transfer that a late statement writes before the other account's first statement, where that account has no bookmark
g = given_of("C7")
g["rows"][0].update(date="2026-06-20")
g["lines"][0].update(date="2026-06-20")
g["bookmarks"] = g["bookmarks"][:1]
g["bookmarks"][0].update(through_date="2026-05-31")
g["coverage"][0]["ranges"].insert(0, {**g["coverage"][0]["ranges"][0], "from": "2026-06-01", "to": "2026-06-30"})
g["other_rows"], g["lines"] = [], g["lines"][:1]
g["statements"][1]["line_keys"] = []
g["closing_balances"][1]["amount_cents"] = 500000
print("a late transfer of 20 June into Savings, whose first statement starts in July:", *old("C7", 1, given=g),
      "; without the rule for older transfers:", *old("C7", 1, "older transfers fail", given=g))
there = entry(ID + "PKN", "2026-06-20", (CK, -20000), (SV, 20000), fp="there")
g["claims"].append({"account": list(CK), "currency": "EUR", "entry": there["id"], "proposal_id": there["id"], "status": "applied", "hash": "there"})
g["lines"].append({**g["lines"][0], "line_key": "SYN-9996", "proposal_id": there["id"], "status": "applied"})
g["rows"][0].update(date="2026-07-25")
g["lines"][0].update(date="2026-07-25")
g["other_rows"], g["closing_balances"] = [], g["closing_balances"][1:]
g["closing_balances"][0]["amount_cents"] = 520000
print("the next batch, with that transfer in the ledger since admission:", *old("C7", 1, given=g, ledger=base + [there]))
# a transfer that a late statement writes into the other account's reconciled period, and then that account's own line
g = given_of("C7")
g["rows"][0].update(date="2026-06-30")
g["lines"][0].update(date="2026-06-30")
g["lines"][1].update(date="2026-07-01")
g["other_rows"][0].update(date="2026-07-01", postings=[])
g["bookmarks"][0].update(through_date="2026-05-31")
g["coverage"][0]["ranges"].insert(0, {**g["coverage"][0]["ranges"][0], "from": "2026-06-01", "to": "2026-06-30"})
print("a late transfer of 30 June into Savings, reconciled to 30 June:", *old("C7", 1, given=g), "; without the bookmark check:", *old("C7", 1, "no bookmark check", given=g))
late = entry(ID + "PKM", "2026-06-30", (CK, -20000), (SV, 20000), fp="late")
g = given_of("C2")
g["rows"][0].update(source_account=list(SV), date="2026-07-01", amount_cents=20000, disposition="create", postings=[
    {"account": list(SV), "amount_cents": 20000, "currency": "EUR"}, {"account": ["Income", "Other"], "amount_cents": -20000, "currency": "EUR"}])
g["rows"][0]["proposed_postings"] = g["rows"][0]["postings"]
g["rows"][0]["shown"] = {"exact": [{"account": list(SV), "entries": []}], "settlement": None, "transfer": [{"account": list(SV), "entries": []}]}
g["lines"] = [{**g["lines"][0], "source_account": list(SV), "date": "2026-07-01", "amount_cents": 20000}]
g["bookmarks"] = given_of("C7")["bookmarks"]
g["accounts"] = given_of("C7")["accounts"]
g["closing_balances"] = []
print("then the line of 1 July in Savings, booked as income:", *old("C2", 1, given=g, ledger=base + [late])[:1],
      "; by the transfer screen alone:", *old("C2", 1, "a create always bound", given=g, ledger=base + [late])[:1],
      "; with that bound as well:", *old("C2", 1, "a create always bound", "transfer screen always bound", given=g, ledger=base + [late])[:1])
hand = entry("e" * 64, "2026-06-30", (CK, -20500), (SV, 20000), (("Expenses", "Fees"), 500))
g["rows"][0].update(postings=[{"account": list(SV), "amount_cents": 20000, "currency": "EUR"}, {"account": list(CK), "amount_cents": -20000, "currency": "EUR"}])
g["rows"][0]["proposed_postings"] = g["rows"][0]["postings"]
g["rows"][0]["shown"] = {k: v and v + [{"account": list(CK), "entries": []}] for k, v in g["rows"][0]["shown"].items()}
print("the same with a transfer the user wrote by hand, with a fee:", *old("C2", 1, given=g, ledger=base + [hand])[:1],
      "; a create always bound:", *old("C2", 1, "a create always bound", given=g, ledger=base + [hand])[:1])
g["rows"][0].update(postings=[{"account": list(SV), "amount_cents": 20000, "currency": "EUR"}, {"account": ["Income", "Other"], "amount_cents": -20000, "currency": "EUR"}])
# both in one batch: the projection has to see it
both = given_of("C7")
both["rows"] = [copy.deepcopy(both["rows"][0]), copy.deepcopy(g["rows"][0])]
both["rows"][0]["date"] = "2026-06-30"
both["other_rows"] = []
both["closing_balances"] = []
print("both in one batch:", *old("C7", 1, given=both)[:1])
# a transfer in transit, taken by another line of the same amount, when the transfer's own line arrives
g = given_of("C7")
away = entry(ID + "PMV", "2026-06-29", (SV, -20500), (CK, 20000), (("Expenses", "Fees"), 500), fp="away")
g["rows"][0].update(date="2026-07-02", amount_cents=20000)
for ps in ("postings", "proposed_postings"):
    g["rows"][0][ps] = [{"account": list(CK), "amount_cents": 20000, "currency": "EUR"}, {"account": list(SV), "amount_cents": -20000, "currency": "EUR"}]
g["lines"] = [{**g["lines"][0], "date": "2026-07-02", "amount_cents": 20000},
              {**g["lines"][0], "line_key": "SYN-9995", "proposal_id": ID + "PMT", "date": "2026-07-01", "amount_cents": 20000, "status": "applied",
               "matched_entry": away["id"], "entry_date": away["date"]}]
g["claims"].append({"account": list(CK), "currency": "EUR", "entry": away["id"], "proposal_id": ID + "PMT", "status": "applied", "hash": "away"})
g["bookmarks"][0].update(ledger_balance_cents=170000, in_transit=[away["id"]])
g["other_rows"], g["closing_balances"] = [], []
print("the line of a transfer in transit that another line took:", *old("C7", 1, given=g, ledger=base + [away])[:1],
      "; where a claim ends the transit:", *old("C7", 1, "a claim ends the transit", given=g, ledger=base + [away])[:1])
# a create that would give a `search` match a second candidate: whichever of the two is later is queued
for create, line, hand in (("2026-07-06", "2026-07-10", "2026-07-14"), ("2026-07-15", "2026-07-10", "2026-07-06")):
    g = given_of("C7")
    [m] = [copy.deepcopy(r) for r in given_of("C6")["rows"] if tuple(r["source_account"]) == SV]
    m.update(date=line, amount_cents=20000, match={"mode": "search", "identity": "c" * 64, "hash": "c" * 64})
    g["rows"][0]["date"] = create
    g["rows"] = sorted([g["rows"][0], m], key=lambda r: r["date"])
    g["other_rows"], g["closing_balances"] = [], []
    print(f"a create of {create} and a match of {line}, in the order of the batch:", *old("C7", 1, given=g, ledger=base + [entry("c" * 64, hand, (SV, 20000))])[:1])
# the other side is `unverified` and its entry cannot be found: saved as a transfer, proposed as income
for name, ps in (("saved", docs["C7", 0]["rows"][0]["postings"][::-1]), ("proposed", [
        {"account": list(SV), "amount_cents": 20000, "currency": "EUR"}, {"account": ["Income", "Other"], "amount_cents": -20000, "currency": "EUR"}])):
    g = given_of("C7")
    g["other_rows"][0].update(status="unverified", postings=ps)
    pid = g["other_rows"][0]["proposal_id"]
    g["claims"].append({"account": list(SV), "currency": "EUR", "entry": pid, "proposal_id": pid, "status": "unverified", "hash": None})
    print(f"C7, the other side unverified and its entry gone, by its {name} postings:", *old("C7", 1, given=g)[:1])
# two trade lines a day apart, and an S1 trade entry of an earlier batch in the window: claimed, edited, and after its statement completed
CLEAR = tuple(docs["C5", 0]["clearing_accounts"][0]["account"])
g = given_of("C5")
second = copy.deepcopy(g["rows"][0])
second["proposal_id"], second["amount_cents"] = ID + "PMY", 2 * second["amount_cents"]
for p in second["postings"] + second["proposed_postings"]:
    p["amount_cents"] *= 2
g["rows"].append(second)
g["lines"].append({**g["lines"][0], "line_key": "SYN-9998", "proposal_id": ID + "PMY", "amount_cents": second["amount_cents"]})
g["closing_balances"] = []
print("C5, two trade lines in one batch:", *old("C5", 1, given=g)[:1])
for name, fp, gone in (("as applied", "as applied", False), ("edited since", "edited", False), ("its row has left staging", "as applied", True)):
    g = given_of("C5")
    day = g["rows"][0]["date"]
    g["closing_balances"] = []
    if gone:
        g["bookmarks"].append({"account": list(CASH), "currency": "EUR", "through_date": day, "bank_balance_cents": 92300, "ledger_balance_cents": 92300,
                               "in_transit": [], "statement_sha256": "0" * 64})
    else:
        g["claims"].append({"account": list(CASH), "currency": "EUR", "entry": ID + "PMW", "proposal_id": ID + "PMW", "status": "applied", "hash": "as applied"})
        g["lines"].append({**g["lines"][0], "line_key": "SYN-9997", "proposal_id": ID + "PMW", "amount_cents": -7700, "status": "applied"})
    trade = {"id": ID + "PMW", "fp": fp, "date": day, "ps": ((CASH, -7700), (CLEAR, 7700))}
    print(f"C5, an earlier S1 trade entry in the window, {name}:", *old("C5", 1, given=g, ledger=LEDGERS["C5", 1][0] + [trade])[:1])
# an ordinary line of the same amount as that earlier trade: the entry Autobook wrote for it, or a hand-written one its line matched
for name, ident, parts in (("an S1 trade entry", ID + "PMW", ((CASH, -7700), (CLEAR, 7700))), ("a hand-written trade", "d" * 64, ((CASH, -7700), (CLEAR, 7700))),
                           ("a hand-written trade and its fee", "d" * 64, ((CASH, -7700), (("Assets", "Shares"), 7200), (("Expenses", "Fees"), 500)))):
    g = given_of("C5")
    [r] = g["rows"]
    r.update(amount_cents=-7700, trade_line=False, clearing_account=None, bound_to_shown=False)
    for ps in ("postings", "proposed_postings"):
        r[ps] = [{"account": list(CASH), "amount_cents": -7700, "currency": "EUR"}, {"account": ["Expenses", "Tax"], "amount_cents": 7700, "currency": "EUR"}]
    g["closing_balances"], g["other_rows"], g["lines"] = [], [], [{**g["lines"][0], "amount_cents": -7700}]
    g["claims"].append({"account": list(CASH), "currency": "EUR", "entry": ident, "proposal_id": ID + "PMW", "status": "applied", "hash": "as applied"})
    g["lines"].append({**g["lines"][0], "line_key": "SYN-9997", "proposal_id": ID + "PMW", "status": "applied"})
    book = LEDGERS["C5", 1][0] + [{"id": ident, "fp": "as applied", "date": "2026-07-08", "ps": parts}]
    print(f"an ordinary line of the amount of {name}, claimed by the trade's line:", *old("C5", 1, given=g, ledger=book)[:1],
          "; no exemption in W32:", *old("C5", 1, "no exemption in W32", given=g, ledger=book)[:1])
# the round 2 and 3 cases
g = given_of("C10")
g["closing_balances"] = g["closing_balances"][:1]
g["lines"].append({**g["lines"][0], "line_key": "SYN-9999", "proposal_id": ID + "PMX", "amount_cents": 500})
g["claims"].append({**g["claims"][0], "entry": ID + "PMX", "proposal_id": ID + "PMX"})
g["closing_balances"][0]["amount_cents"] += 500
print("C10, two deleted entries that cancel:", *old("C10", 1, given=g))
one = entry(ID + "PM1", "2026-08-31", (CK, -10000), (SV, 15000), fp="edited")
print("C11, one entry, its Savings posting edited to 150.00:", *old("C11", 1, ledger=base + [one]))
g = given_of("C10")
g["rows"] = g["rows"][1:]
g["lines"] = [l for l in g["lines"] if not l["proposal_id"].endswith("PKY")]
g["claims"] = [c for c in g["claims"] if not c["proposal_id"].endswith("PKY")]
g["closing_balances"][1]["amount_cents"] -= 6000
print("C10, no line yet for the posting in transit:", *old("C10", 1, given=g))


# 4. the table of checks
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


used, cites, reads = set(), [], set()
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
                reads.add(("first " if first else "") + p)
                fields += [] if first else [p]
    need(none != bool(fields), f"{ident}: 'no apply-in field' is wrong")
    if "queued:" in c[5]:
        used.update(set(re.findall(r"`([^`]+)`", c[5].split("queued:")[1])) - {"match_changed"})
    if c[1].startswith("7") and "deferred" in c[5] or "closing_balances" in c[4]:
        need("result of step 6" in c[4], f"{ident}: does not name the rows step 6 verified")
need(used == reasons, f"R10 and R6 differ: {used ^ reasons}")
need(set(re.findall(r"\bW\d\d\b", spec)) <= {cells(l)[0] for l in table}, "a cited check is absent")
order = re.findall(r"`(\w+)`", tables["balance"]["reason"][0])
table_order = [x for l in table for x in re.findall(r"deferred: `(\w+)`", l)]
need(order == table_order, f"order of the deferral reasons: {order} / {table_order}")
conflict = {cells(l)[0] for l in table if "conflict" in cells(l)[5]}
row = next(l for l in section("R11").splitlines() if l.startswith("| `conflict`"))
need(conflict == set(re.findall(r"W\d\d", row)), f"R11's conflicts: {conflict ^ set(re.findall(r'W[0-9][0-9]', row))}")

# the Reads column against a second listing, by rule: what each search, screen and judgement of R5 to R7 needs
BLIND = "rows.source_account rows.date rows.amount_cents rows.currency bookmarks "  # in the source account, whatever claims an entry
SEARCH = BLIND + "claims "
OWN = "rows.source_account rows.date rows.postings accounts clearing_accounts "  # the user's own accounts a create moves
ORIGIN = "lines claims bookmarks "  # whose entry it is; which line is applied
TRADE = "clearing_accounts known_currencies "
SETTLE = "rows.source_account rows.date lines claims " + TRADE
GATE = "accounts clearing_accounts "
PAIR = "rows.source_account rows.date rows.amount_cents rows.currency rows.postings "
SHOWN = "rows.bound_to_shown rows.shown.exact "
CLOSE = "closing_balances "
NEEDS = {
    "matched entry passes": SEARCH + "rows.match.identity", "is the only candidate": SEARCH + "rows.match",
    "`unverified` row claims": SEARCH + OWN + ORIGIN + SETTLE + "rows.match.identity other_rows",
    "passes the trade predicate": BLIND + "rows.match rows.trade_line clearing_accounts",
    "line's `search` match is not trade": TRADE + "rows.match rows.trade_line rows.source_account",
    "The full FX-leg gate": GATE + "rows.match rows.proposed_postings rows.source_account",
    "**proposed** for a row": GATE + "rows.gate rows.proposed_postings", "**saved** for a create": GATE + "rows.gate rows.postings",
    "finds no candidate in its source account": SEARCH + "rows.bound_to_shown", "In that search an entry": BLIND + "rows.bound_to_shown",
    "held to a shown set are exactly": BLIND + OWN + SHOWN, "finds no trade evidence": SEARCH + TRADE + SHOWN,
    "claimed or not, in either account": BLIND + OWN + SHOWN, "A split's postings into": OWN + SHOWN,
    "amount-independent transfer screen of": SEARCH + OWN + ORIGIN + "rows.shown.transfer", "settlement evidence is what": SETTLE + "rows.shown.settlement",
    "that the gate excludes, or": PAIR + GATE + "rows.proposed_postings rows.gate other_rows",
    "more than one possible counterpart": PAIR + GATE + "rows.proposed_postings rows.gate other_rows",
    "Of two creates of the batch": PAIR + "accounts.order", "The same comparison with": PAIR + "accounts.order rows.proposed_postings other_rows",
    "adds a second candidate": SEARCH + "rows.match rows.postings rows.proposal_id",
    "exact or transfer baseline": SEARCH + OWN + ORIGIN + "rows.shown.exact rows.shown.transfer rows.proposal_id",
    "enters another selected row's": "rows.source_account rows.date lines rows.trade_line rows.postings rows.shown.settlement rows.proposal_id " + TRADE,
    "Every day of the open period": CLOSE + "coverage bookmarks lines", "No outstanding line, and": CLOSE + ORIGIN + "unrelated",
    "No such line, on a settlement": CLOSE + ORIGIN + TRADE + "unrelated", "For each counterpart posting": CLOSE + ORIGIN + "coverage",
    "is the one the bookmark records": CLOSE + "bookmarks", "is unevidenced": CLOSE + ORIGIN + "coverage",
    "counts by the date of its entry": CLOSE + ORIGIN, "is the **expected balance**": CLOSE + ORIGIN + "coverage",
    "A statement completes:": CLOSE + ORIGIN + "statements", "asserted closing balance of its own": CLOSE + ORIGIN + "statements",
}
for part, needed in NEEDS.items():
    [c] = [cells(l) for l in table if part.replace("matched entry", "That entry") in cells(l)[2]]
    named = set(re.findall(r"`([\w.]+)`", c[4]))
    for want in needed.split():
        need(any(want == n or want.startswith(n + ".") or n.startswith(want + ".") for n in named), f"{c[0]}: does not read {want}")
    if BLIND in needed and "claims" not in needed.split():
        need("claims" not in named, f"{c[0]}: reads claims, which it ignores")
print("checks whose Reads were compared with the second listing:", len(NEEDS))

# 5. every field of apply-in and of the first call that no check reads by name or through its object, against the list in R6
unread = set()
for top in ("apply-in", "first-call"):
    for field, (t, _) in tables[top].items():
        inner = re.fullmatch(r"(?:array of )?`([\w-]+)`", t)
        names = [field] + ([f"{field}.{f}" for f in tables[inner.group(1)]] if inner and inner.group(1) in tables else [])
        whole = ("first " if top == "first-call" else "") + field
        idle = [x for x in names[1:] if whole not in reads and not any(r.startswith(("first " if top == "first-call" else "") + x) for r in reads)]
        unread |= set(idle) or ({whole} if len(names) == 1 and whole not in reads else set())
said = set(re.findall(r"`([\w.]+)`", re.search(r"^No check reads (.*?)\n\n", section("R6"), re.M | re.S).group(1).replace("`apply-out`", "").replace("`hash`", "")))
print("read by no check:", sorted(unread))
need(unread == said, f"R6 names other unread fields: {unread ^ said}")

# 6. every column a Source cell names is in the schema of 0005 §11 or of staging.py
lo, hi = spans["11-staging"]
blocks = prop[lo:hi]
chapter5 = pathlib.Path("docs/design/architecture/05-building-block-view.md").read_text(encoding="utf-8")
for row in re.findall(r"^\| `[^\n]*\|$", spec, re.M):
    source = cells(row)[-1]
    for t, col in re.findall(r"`(proposals|statements|statement_lines|preimages|clearing_accounts|correction_holds|reviews)\.(\w+)`", source):
        in_prop = re.search(r"^%s\((.*?)^\)" % t, blocks, re.M | re.S)
        planned = col.startswith("doc_") and col in chapter5  # proposal 0002's columns, not built
        found = in_prop and re.search(r"\b%s\b" % col, in_prop.group(1)) or re.search(r"\b%s\b" % col, schema) or planned
        need(found, f"no column {t}.{col}")

print("checks:", len(table))
print("0005 line of each check's quote:", " ".join(cites))
print("PROBLEMS:", len(problems))
for p in problems:
    print(" -", p)
````

Output:

````text
The first call 0 first-call parses; keys and required fields: ok
C1             0 apply-in   parses; keys and required fields: ok
C1             1 apply-out  parses; keys and required fields: ok
C1             2 apply-out  parses; keys and required fields: ok
C2             0 apply-in   parses; keys and required fields: ok
C2             1 apply-out  parses; keys and required fields: ok
C3             0 apply-in   parses; keys and required fields: ok
C3             1 apply-out  parses; keys and required fields: ok
C4             0 apply-in   parses; keys and required fields: ok
C4             1 apply-out  parses; keys and required fields: ok
C4             2 apply-out  parses; keys and required fields: ok
C4             3 apply-out  parses; keys and required fields: ok
C5             0 apply-in   parses; keys and required fields: ok
C5             1 apply-out  parses; keys and required fields: ok
C6             0 apply-in   parses; keys and required fields: ok
C6             1 apply-out  parses; keys and required fields: ok
C7             0 apply-in   parses; keys and required fields: ok
C7             1 apply-out  parses; keys and required fields: ok
C8             0 apply-in   parses; keys and required fields: ok
C8             1 apply-out  parses; keys and required fields: ok
C9             0 apply-in   parses; keys and required fields: ok
C9             1 apply-out  parses; keys and required fields: ok
C10            0 apply-in   parses; keys and required fields: ok
C10            1 apply-out  parses; keys and required fields: ok
C11            0 apply-in   parses; keys and required fields: ok
C11            1 apply-out  parses; keys and required fields: ok
C12            0 apply-in   parses; keys and required fields: ok
C12            1 apply-out  parses; keys and required fields: ok
C13            0 apply-in   parses; keys and required fields: ok
C13            1 apply-out  parses; keys and required fields: ok
cases wanted and not shown: []
C1 1: rows ['created'] balances ['asserted'] completed 1
C1 2: rows ['created'] balances ['failed'] completed 0
C2 1: rows ['created'] balances ['unevidenced'] completed 0
C3 1: rows ['matched', 'needs a match decision'] balances ['candidate'] completed 0
C4 1: rows ['matched'] balances ['unevidenced'] completed 0
C4 2: rows ['the entry has an identical copy'] balances [] completed 0
C4 3: rows ["the entry's autobook-id is on more than one entry"] balances [] completed 0
C5 1: rows ['created'] balances ['asserted'] completed 0
C6 1: rows ['matched', 'matched'] balances ['asserted', 'asserted'] completed 2
C7 1: rows ['created'] balances ['asserted', 'candidate'] completed 1
C8 1: rows ['created'] balances ['unevidenced', 'undated_balance'] completed 0
C9 1: rows ['created', 'destination currency unknown', 'created'] balances ['asserted'] completed 0
C10 1: rows ['matched', 'created', 'created'] balances ['asserted', 'asserted'] completed 1
C11 1: rows ['created'] balances ['candidate', 'unevidenced'] completed 0
C12 1: rows ['needs a match decision', 'fx-gate-changed', 'counterpart not bookable', 'created'] balances ['asserted'] completed 0
C13 1: rows ['created'] balances ['reconciled_period_changed'] completed 0

the same, with one rule of an earlier round:
C12, destination search bound by the bookmark: ['created', 'fx-gate-changed', 'counterpart not bookable', 'created'] ['asserted', 'reconciled_period_changed'] completed 0
C12, pairing among the rows still in the batch: ['needs a match decision', 'fx-gate-changed', 'created', 'transfer amounts disagree'] ['asserted', 'reconciled_period_changed'] completed 0
C12, every balance passed is evaluated, no bookmark check: ['needs a match decision', 'fx-gate-changed', 'counterpart not bookable', 'created'] ['asserted', 'failed'] completed 0
C13, a line judged by its entry's own date, no bookmark check: ['created'] ['asserted'] completed 1
C13, judged by the line's date, no bookmark check: ['created'] ['failed'] completed 0
C1, every posting of an account without a bookmark counts: ['created'] ['unevidenced'] completed 0

cases no example shows, by the text's rules (and an earlier one):
C1, its entry in the ledger already: ['already_in_ledger'] ; applied before and its entry gone: ['entry_missing']
C12, the gated row in other_rows: ['needs a match decision', 'counterpart not bookable', 'created'] ['asserted'] completed 0
C7, a second equal debit: ['ambiguous transfer', 'ambiguous transfer'] [] completed 0
C13, the entry moved to 11 July: ['created'] ['asserted'] completed 1
C13, no bookmark yet: ['created'] ['unevidenced'] completed 0 ; without the claimed entry among the unevidenced: ['created'] ['failed'] completed 0
a late transfer of 20 June into Savings, whose first statement starts in July: ['created'] ['asserted', 'counterpart_span'] completed 1 ; without the rule for older transfers: ['created'] ['asserted', 'failed'] completed 1
the next batch, with that transfer in the ledger since admission: ['created'] ['asserted'] completed 1
a late transfer of 30 June into Savings, reconciled to 30 June: ['created'] ['asserted', 'reconciled_period_changed'] completed 1 ; without the bookmark check: ['created'] ['asserted', 'failed'] completed 1
then the line of 1 July in Savings, booked as income: ['needs a match decision'] ; by the transfer screen alone: ['transfer amounts disagree'] ; with that bound as well: ['created']
the same with a transfer the user wrote by hand, with a fee: ['needs a match decision'] ; a create always bound: ['created']
both in one batch: ['created', 'transfer amounts disagree']
the line of a transfer in transit that another line took: ['needs a match decision'] ; where a claim ends the transit: ['created']
a create of 2026-07-06 and a match of 2026-07-10, in the order of the batch: ['created', 'ambiguous match']
a create of 2026-07-15 and a match of 2026-07-10, in the order of the batch: ['matched', 'ambiguous match']
C7, the other side unverified and its entry gone, by its saved postings: ['the entry is claimed by an unverified row']
C7, the other side unverified and its entry gone, by its proposed postings: ['created']
C5, two trade lines in one batch: ['created', 'created']
C5, an earlier S1 trade entry in the window, as applied: ['created']
C5, an earlier S1 trade entry in the window, edited since: ['evidence-changed']
C5, an earlier S1 trade entry in the window, its row has left staging: ['evidence-changed']
an ordinary line of the amount of an S1 trade entry, claimed by the trade's line: ['created'] ; no exemption in W32: ['the entry is trade evidence']
an ordinary line of the amount of a hand-written trade, claimed by the trade's line: ['the entry is trade evidence'] ; no exemption in W32: ['the entry is trade evidence']
an ordinary line of the amount of a hand-written trade and its fee, claimed by the trade's line: ['the entry is trade evidence'] ; no exemption in W32: ['the entry is trade evidence']
C10, two deleted entries that cancel: ['matched', 'created', 'created'] ['asserted'] completed 0
C11, one entry, its Savings posting edited to 150.00: ['created'] ['asserted', 'unevidenced'] completed 1
C10, no line yet for the posting in transit: ['created', 'created'] ['asserted', 'asserted'] completed 1
checks whose Reads were compared with the second listing: 33
read by no check: ['batch', 'contract', 'holds.kind', 'rows.applied_hash', 'rows.document_url', 'rows.narration', 'rows.payee', 'rows.value_date', 'version']
checks: 77
0005 line of each check's quote: W01:1811-1812 W02:1815-1816 W03:1821-1822 W04:1821-1822 W05:1822-1823 W06:2574-2575 W07:2567-2568 W08:2624-2625 W09:2909 W10:1825 W11:1826 W12:1830 W13:1204-1205 W14:1837-1839 W15:1842 W16:1846 W17:1847 W18:1851-1852 W19:3462-3463 W20:1858-1860 W21:1864-1865 W22:1857-1858 W23:1477-1478 W24:3543-3545 W25:3643-3645 W26:1324-1325 W27:1235-1236 W28:1238-1239 W29:1866-1867 W30:1882-1883 W31:1874-1875 W32:1876-1877 W33:1893-1894 W34:1900-1901 W35:1383-1384 W36:3633-3634 W37:1905-1906 W38:1911-1912 W39:1916-1917 W40:1937 W41:3688-3689 W42:3695-3697 W43:3739-3740 W44:1958-1959 W45:1961 W46:1963-1964 W47:2267-2268 W48:2270-2271 W49:2272-2273 W50:2579-2581 W51:1968-1969 W52:2547 W53:1953-1954 W54:1973-1974 W55:1978 W56:1990-1991 W57:1995 W58:2001 W59:2004 W60:2013 W61:2017-2018 W62:2024 W63:2021 W64:2078-2079 W65:2082-2083 W66:2049-2050 W67:2063-2064 W68:2110-2111 W69:2960-2961 W70:2137-2138 W71:2096-2097 W72:2031 W73:2177-2179 W74:2853-2854 W75:2188 W76:2194 W77:2204-2205
PROBLEMS: 0
````

## The simulation

`sim.py`, run with `python3 -I sim.py 50000 MISTAKES RULES` beside `check.py`; the arguments stand in the first line of each result.

````python
"""python3 -I sim.py WORLDS MISTAKES [RULES]: random months over the model of check.py (which has to lie beside it).

Two accounts, about 30 days, statements with random periods in random order, transfers between the accounts, some with a fee, and a user who
knows what each line is. Does a statement ever complete over a wrong ledger, and does honest work get stuck? MISTAKES is the share of runs
before which the user spoils something: he copies, deletes, moves or changes an entry, books a line early or invents one. RULES, separated
by commas, are rules of an earlier round to use instead of the text's, "broker" (Savings is then a settlement account with trades and fees), or
"only hand", "only copy" and so on, for one kind of spoiling alone.
"""
import contextlib, copy, datetime, io, pathlib, random, sys
from collections import Counter

here = pathlib.Path(__file__).resolve().parent
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile((here / "check.py").read_text(encoding="utf-8").split("\nbase = [opening(")[0], "check.py", "exec"), ns)
Run, net = ns["Run"], ns["net"]
A, B = ("Assets", "Bank", "Checking"), ("Assets", "Bank", "Savings")
NAME = {A: "A", B: "B"}
OUT, IN = ("Expenses", "X"), ("Income", "X")
CL = ("Assets", "Broker", "Clearing")  # with "broker" among the rules, B is a settlement account
OLD = tuple(x for x in sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3] else ()


def day(n):
    return (datetime.date(2026, 1, 1) + datetime.timedelta(n)).isoformat()


def number(iso):
    return (datetime.date.fromisoformat(iso) - datetime.date(2026, 1, 1)).days


def content(e):
    return "h:" + repr((e["date"], tuple(e["ps"])))


def make(ident, date, ps, ev):
    e = {"date": date, "ps": tuple(ps), "ev": ev}
    e["fp"] = content(e)
    e["id"] = ident or e["fp"]
    return e


def retouch(e, **new):  # an edit by the user: the content changes, an autobook-id stays
    e.update(new)
    e["fp"] = content(e)
    if not e["id"].startswith("AB-"):
        e["id"] = e["fp"]


class World:
    def __init__(self, seed, errors):
        self.rng, self.errors, self.log, self.bad = random.Random(seed), errors, [], []
        r = self.rng
        self.end, self.n = 30, 0
        self.lines = []  # the bank's truth
        self.kind, self.fee = {}, {}
        for ev in range(r.randint(3, 9)):
            d, x, cents = r.randint(1, self.end), r.choice([A, B]), r.choice([1000, 2000, 2000, 3000])
            kind = r.choices(["out", "in", "transfer"], [3, 1, 5])[0]
            self.kind[ev] = kind
            self.fee[ev] = 50 if kind == "transfer" and r.random() < 0.3 else 0
            self.lines.append(dict(ev=ev, acc=x, day=d, cents=-cents - self.fee[ev] if kind != "in" else cents))
            if kind == "transfer":
                y = B if x == A else A
                self.lines.append(dict(ev=ev, acc=y, day=max(1, d + r.choice([-1, 0, 0, 1, 1, 2, 3, 4])), cents=cents))
        self.broker = "broker" in OLD
        trades = [l for l in self.lines if self.broker and l["acc"] == B and self.kind[l["ev"]] == "out" and r.random() < 0.8]
        for n, l in enumerate(trades):
            self.kind[l["ev"]] = "trade"
            if r.random() < 0.6:  # its fee, a day or two later
                self.kind[50 + n], self.fee[50 + n] = "out", 0
                self.lines.append(dict(ev=50 + n, acc=B, day=min(self.end, l["day"] + r.choice([0, 1, 2])), cents=-r.choice([500, 1000])))
        self.tail = [(a, 31 + 10 * k, 40 + 10 * k) for k in range(4) for a in (A, B)]  # quiet months, one line each, so that every balance is looked at again
        for k, (a, lo, hi) in enumerate(self.tail):
            self.kind[100 + k], self.fee[100 + k] = "out", 0
            self.lines.append(dict(ev=100 + k, acc=a, day=lo + 7, cents=-7001 - k))
        self.start = {A: 100000, B: 50000}
        self.ledger = [make(None, "2025-01-01", [(a, self.start[a]), (IN, -self.start[a])], None) for a in (A, B)]
        self.marks = {}
        for a in (A, B):
            if r.random() < 0.7 or self.broker and a == B:
                self.marks[a] = dict(account=list(a), currency="EUR", through_date=day(0), bank_balance_cents=self.start[a],
                                     ledger_balance_cents=self.start[a], in_transit=[], statement_sha256="s0" + NAME[a])
        self.rows, self.statements, self.repairs = {}, [], []
        self.late = {}  # completed statements' rows, for the checks only
        self.staged, self.since, self.lost, self.done = {}, {}, set(), 0
        for n, l in enumerate(trades):  # booked by hand before Autobook, sometimes with the fee in one entry
            what, fee = r.random(), next((q for q in self.lines if q["ev"] == 50 + n), None)
            if what < 0.2:
                self.ledger.append(make(None, day(l["day"]), [(B, l["cents"]), (CL, -l["cents"])], l["ev"]))
            elif what < 0.4 and fee:
                self.ledger.append(make(None, day(l["day"]), [(B, l["cents"] + fee["cents"]), (CL, -l["cents"]), (OUT, -fee["cents"])], None))
                self.ledger[-1]["parts"] = (l, fee)

    def bank(self, a, d):
        return self.start[a] + sum(l["cents"] for l in self.lines if l["acc"] == a and l["day"] <= d)

    def periods(self, a):
        p, out, lo = self.rng.choice([5, 7, 10, 15]), [], 1
        while lo <= self.end:
            early = self.rng.choice([0, 0, 1, 3]) if out else 0  # days it shares with the statement before
            out.append((a, max(1, lo - early), min(self.end, lo + p - 1)))
            lo += p
        if a not in self.marks and len(out) > 1:
            if self.rng.random() < 0.4:
                out[:2] = out[1::-1]  # a later statement comes first
            elif self.rng.random() < 0.4:  # the first statement never comes: the user booked its days by hand, a transfer sometimes as something else
                hi = out.pop(0)[2]
                out[0] = (a, max(out[0][1], hi + 1), out[0][2])
                for l in self.lines:
                    if l["acc"] == a and l["day"] <= hi:
                        self.lost.add((a, l["ev"]))  # in the opening balance of the first statement: no line of this account may take its entry
                    if l["acc"] == a and l["day"] <= hi and not any(e["ev"] == l["ev"] and net(e["ps"], a) for e in self.ledger):
                        whole = self.kind[l["ev"]] == "transfer" and self.rng.random() < 0.6
                        to = (B if a == A else A) if whole else OUT if l["cents"] < 0 else IN
                        e = make(None, day(l["day"]), self.booked(l["ev"], a, l["cents"], to), l["ev"])
                        self.ledger.append(e)
                        self.log.append(f"user has booked ev{l['ev']} by hand: {e['date'][5:]} {[(k[-1], c) for k, c in e['ps']]}")
                        if self.kind[l["ev"]] == "transfer" and not whole:
                            self.repairs.append(lambda e=e: self.twice(e))
        return out

    def twice(self, e):  # the user finds that this entry and the transfer are the same movement
        whole = [x for x in self.ledger if x is not e and x["ev"] == e["ev"] and net(x["ps"], A) and net(x["ps"], B)]
        if whole and any(x is e for x in self.ledger):
            del self.ledger[next(i for i, x in enumerate(self.ledger) if x is e)]
            true = {l["acc"]: l["cents"] for l in self.lines if l["ev"] == e["ev"]}
            if any(net(whole[0]["ps"], a) != true[a] for a in (A, B)):  # the one that stays lacks the fee
                retouch(whole[0], ps=((B, true[B]), (A, true[A]), (OUT, -true[A] - true[B])))
            self.log.append(f"user removes the second entry of ev{e['ev']}")

    def admit(self, a, lo, hi):
        full = lo
        if a in self.marks:  # what straddles the bookmark is staged from the day after it
            lo = max(lo, number(self.marks[a]["through_date"]) + 1)
            if hi < lo:
                self.log.append(f"{NAME[a]} {full}-{hi} is already reconciled")
                return True
        elif not any(s["acc"] == a for s in self.statements):
            if sum(net(e["ps"], a) for e in self.ledger if e["date"] < day(lo)) != self.bank(a, lo - 1):
                return False
        if a in self.marks or any(s["acc"] == a for s in self.statements):  # a gap before it rejects a statement
            days = {d for s in self.statements if s["acc"] == a for d in range(s["lo"], s["hi"] + 1)}
            done = number(self.marks[a]["through_date"]) if a in self.marks else 0
            if done < lo - 1 not in days and any(d < lo for d in days | {done}) and (days or a in self.marks) and min(days | {done}) < lo:
                return False
        sha = f"s{NAME[a]}{full}-{hi}"
        pids = []
        for l in self.lines:
            if l["acc"] == a and lo <= l["day"] <= hi:
                if id(l) in self.staged:  # an overlapping statement brought it already
                    pids.append(self.staged[id(l)])
                    continue
                self.n += 1
                pid = f"AB-{self.n:03}{NAME[a]}"
                other = B if a == A else A
                right = other if self.kind[l["ev"]] == "transfer" else CL if self.kind[l["ev"]] == "trade" else OUT if l["cents"] < 0 else IN
                guess = right if right not in (A, B) or self.rng.random() < 0.7 else OUT if l["cents"] < 0 else IN
                self.rows[pid] = dict(pid=pid, acc=a, date=day(l["day"]), cents=l["cents"], status="pending", matched=None, source=None,
                                      hash=None, ev=l["ev"], dest=guess, right=right, shown=None, bound=False, reason=None)
                pids.append(pid)
                self.staged[id(l)] = pid
        dated = self.rng.choices(["yes", "undated", "none"], [8, 1, 1])[0]
        self.statements.append(dict(sha=sha, acc=a, lo=lo, hi=hi, pids=pids, closing=self.bank(a, hi), dated=dated))
        self.log.append(f"admit {sha}: " + ", ".join(f"{p} {self.rows[p]['date'][5:]} {self.rows[p]['cents']} ev{self.rows[p]['ev']}->{self.rows[p]['dest'][-1]}" for p in pids))
        return True

    def booked(self, ev, a, cents, dest):  # the postings of a line of account a
        if dest in (A, B) and self.fee[ev] and cents < 0:
            return [(a, cents), (dest, -cents - self.fee[ev]), (OUT, self.fee[ev])]
        return [(a, cents), (dest, -cents)]

    # what the command hands over (R4, R5)
    def doc(self, r):
        ps = [dict(account=list(a), amount_cents=c, currency="EUR") for a, c in self.booked(r["ev"], r["acc"], r["cents"], r["dest"])]
        m = dict(mode=r["source"], identity=r["matched"], hash=r["hash"]) if r["source"] else None
        return dict(proposal_id=r["pid"], source_account=list(r["acc"]), date=r["date"], amount_cents=r["cents"], currency="EUR",
                    postings=None if m else ps, proposed_postings=ps, match=m, bound_to_shown=None if m else r["bound"],
                    shown=r["shown"] or dict(exact=None, settlement=None, transfer=None), gate=[], trade_line=self.kind[r["ev"]] == "trade",
                    was_applied=False, applied_entry=None)  # review() has returned a row whose entry is gone already

    def claims(self):
        out = []
        for r in self.rows.values():
            if r["matched"] and r["status"] in ("pending", "approved", "applied"):
                out.append(dict(account=list(r["acc"]), currency="EUR", entry=r["matched"], proposal_id=r["pid"], status=r["status"], hash=r["hash"]))
            elif r["status"] == "applied":
                out.append(dict(account=list(r["acc"]), currency="EUR", entry=r["pid"], proposal_id=r["pid"], status="applied", hash=r["hash"]))
        return out

    def given(self, batch):
        def entry_date(r):
            ident = r["matched"] or (r["pid"] if r["status"] == "applied" else None)
            hits = [e for e in self.ledger if e["id"] == ident]
            return hits[0]["date"] if len(hits) == 1 else None
        rows = [self.doc(r) for r in sorted(batch, key=lambda r: (r["date"], r["pid"]))]
        touched = {tuple(p["account"]) for r in rows for p in r["postings"] or []} | {tuple(r["source_account"]) for r in rows}
        return dict(
            rows=rows,
            other_rows=[dict(proposal_id=r["pid"], source_account=list(r["acc"]), status=r["status"], date=r["date"], amount_cents=r["cents"], currency="EUR",
                             postings=self.doc(r)["proposed_postings"]) for r in self.rows.values() if r not in batch and r["status"] != "applied"],
            lines=[dict(source_account=list(r["acc"]), line_key=r["pid"], proposal_id=r["pid"], date=r["date"], amount_cents=r["cents"], currency="EUR",
                        status=r["status"], matched_entry=r["matched"], entry_date=entry_date(r)) for r in self.rows.values()],
            statements=[dict(source_account=list(s["acc"]), statement_sha256=s["sha"], line_keys=s["pids"]) for s in self.statements],
            coverage=[dict(account=list(a), currency="EUR", ranges=[{"statement_sha256": s["sha"], "from": day(s["lo"]), "to": day(s["hi"]), "periodless": False}
                                                                   for s in self.statements if s["acc"] == a]) for a in (A, B) if any(s["acc"] == a for s in self.statements)],
            closing_balances=[dict(statement_sha256=s["sha"], account=list(s["acc"]), currency="EUR" if s["dated"] == "yes" else None,
                                   date=day(s["hi"]) if s["dated"] == "yes" else None, amount_cents=s["closing"])
                              for s in sorted(self.statements, key=lambda s: (s["acc"], s["dated"] != "yes", s["hi"])) if s["acc"] in touched and s["dated"] != "none"],
            bookmarks=[copy.deepcopy(m) for m in self.marks.values()],
            accounts=[dict(account=list(A), kind="source", order=0, statement_currencies=["EUR"]), dict(account=list(B), kind="source", order=1, statement_currencies=["EUR"])],
            clearing_accounts=[dict(account=list(CL), source_account=list(B), currency="EUR", state="active")] if self.broker else [],
            claims=self.claims(), unrelated=[])

    def of(self, pid):
        return [e for e in self.ledger if e["id"] == pid]

    # propose, and a user who knows the truth
    def review(self):
        for r in self.rows.values():  # an applied row whose entry is gone, or whose matched entry changed, is pending again
            if r["status"] == "applied" and not self.of(r["matched"] or r["pid"]):
                r.update(status="pending", matched=None, source=None, hash=None, reason="entry gone")
            if r["status"] in ("pending", "approved"):
                r.update(status="pending", matched=None, source=None, hash=None, bound=False)
        for r in [r for r in self.rows.values() if r["status"] == "pending"]:
            for _ in range(3):
                run = Run(self.given([]), self.ledger, (), OLD)
                again = self.decide(run, r)
                if not again:
                    break

    def meant(self, e, r):  # does this entry stand for the row's movement of money?
        if e["ev"] == r["ev"]:
            return True
        if any(q is not r and q["acc"] == r["acc"] and q["status"] == "applied" and (q["matched"] or q["pid"]) == e["id"] for q in {**self.rows, **self.late}.values()):
            return False  # two equal transfers, crossed: that entry has its line in this account already
        return any(q["ev"] == r["ev"] and q["acc"] != r["acc"] and q["status"] == "applied" and (q["matched"] or q["pid"]) == e["id"]
                   for q in {**self.rows, **self.late}.values())

    def decide(self, run, r):
        other = B if r["acc"] == A else A
        d = self.doc({**r, "source": None, "shown": None})
        broker, trade = self.broker and r["acc"] == B, self.kind[r["ev"]] == "trade"
        d["shown"]["settlement"] = [] if broker else None
        bag = lambda k: [dict(account=list(a), entries=[dict(identity=i, fingerprint=f, count=c) for (i, f), c in Counter(map(tuple, v)).items()])
                         for (kind, a), v in now.items() if kind == k]
        free = run.free(d, self.ledger)
        unique = [e for e in free if len(self.of(e["id"])) == 1]
        if broker:  # never pre-marked over evidence, and a match is its own evidence: the user looks at each
            now = run.screens(d, self.ledger)
            seen = {i for v in now.values() for i, _ in v}
            r["shown"] = dict(exact=None, settlement=bag("settlement"), transfer=None)
            for e in [e for e in self.ledger if e["id"] in seen and "parts" in e and any(p["ev"] == r["ev"] for p in e["parts"])]:
                self.ledger = [x for x in self.ledger if x is not e] + [
                    make(None, e["date"], [(B, p["cents"]), (CL if self.kind[p["ev"]] == "trade" else OUT, -p["cents"])], p["ev"]) for p in e["parts"]]
                self.log.append(f"user splits the entry of {e['date'][5:]} into {[p['cents'] for p in e['parts']]}")
                return True
            sole = len(free) == 1 and unique and self.meant(free[0], r) and (
                len(run.exact(self.ledger, B, r["date"], r["cents"])) == 1 and net(free[0]["ps"], CL) == -r["cents"] if trade else not run.evidence(B, free[0]))
            if sole:
                r.update(status="approved", matched=free[0]["id"], source="search", hash=free[0]["fp"])
                return False
        elif len(free) == 1 and unique and (r["acc"], free[0]["ev"]) not in self.lost:
            r.update(status="approved", matched=free[0]["id"], source="search", hash=free[0]["fp"])
            return False
        if r["reason"] == "ambiguous transfer" and self.kind[r["ev"]] == "transfer" and not any(e["ev"] == r["ev"] for e in self.ledger):
            self.ledger.append(make(None, r["date"], self.booked(r["ev"], r["acc"], r["cents"], other), r["ev"]))
            self.log.append(f"user books ev{r['ev']} by hand for {r['pid']}")
            mark, e = self.marks.get(other), self.ledger[-1]
            if mark and e["date"] <= mark["through_date"]:  # into days the other account has reconciled: he notes it in the bookmark
                mark["in_transit"].append(e["id"])
                mark["ledger_balance_cents"] += net(e["ps"], other)
            return True
        for _ in self.late:  # a line of a completed statement was matched to this line's entry: this line is then booked as that one, and so on along the chain
            q = next((q for q in self.late.values() if q["acc"] == r["acc"] and q["ev"] != r["ev"] and q["cents"] == r["cents"]
                      and any(e["ev"] == r["ev"] for e in self.of(q["matched"] or q["pid"]))), None)
            if not q:
                break
            q["ev"], q["right"], r["ev"], r["right"] = r["ev"], r["right"], q["ev"], q["right"]
            if any(e["ev"] == r["ev"] and net(e["ps"], other) for e in self.ledger):  # the other side is booked, through X
                r["right"] = OUT if r["cents"] < 0 else IN
            r["dest"] = r["right"]
            self.log.append(f"user books {r['pid']} as ev{r['ev']}, since {q['pid']} took its entry")
        now = run.screens(d, self.ledger)
        ids = {i for v in now.values() for i, _ in v}
        shown = [e for e in self.ledger if e["id"] in ids]
        true = [e for e in shown if self.meant(e, r)]
        if true and r["right"] in (A, B) or any(e in unique for e in true):
            e = next((e for e in true if e in unique), true[0])
            if e in unique:
                r.update(status="approved", matched=e["id"], source="chosen", hash=e["fp"])
                return False
            if len(self.of(e["id"])) > 1:
                return False  # waits until the copy is gone
            taken = [q for q in self.rows.values() if q is not r and q["acc"] == r["acc"] and q["matched"] == e["id"]]
            if taken:  # another line of the account was matched to this line's entry: undo that match
                for q in taken:
                    q.update(status="pending", matched=None, source=None, hash=None, reason="undone")
                self.log.append(f"user undoes the match of {taken[0]['pid']} to {e['id'][:9]}, which is {r['pid']}'s")
                return True
            mark = self.marks.get(r["acc"])
            ev = r["ev"] if e["ev"] is None else e["ev"]
            whole = next((l["cents"] for l in self.lines if l["ev"] == ev and l["acc"] == other), -r["cents"])
            if e["ev"] == r["ev"] and net(e["ps"], other) and net(e["ps"], r["acc"]) != r["cents"]:
                was = net(e["ps"], r["acc"]) if mark and e["date"] <= mark["through_date"] else None
                retouch(e, ps=((other, whole), (r["acc"], r["cents"])) + (((OUT, -whole - r["cents"]),) if whole + r["cents"] else ()))
                self.log.append(f"user corrects {e['id'][:9]} into the transfer of {r['pid']}: {[(k[-1], c) for k, c in e['ps']]}")
                if was and e["id"] in mark["in_transit"]:  # it was recorded in transit with the other amount
                    mark["ledger_balance_cents"] += r["cents"] - was
                return True
            if mark and e["date"] <= mark["through_date"] and net(e["ps"], r["acc"]) == r["cents"] and e["id"] not in mark["in_transit"]:
                mark["in_transit"].append(e["id"])
                mark["ledger_balance_cents"] += r["cents"]
                self.log.append(f"user adds {e['id'][:9]} to the bookmark of {NAME[r['acc']]}")
                return True
            return False
        if r["dest"] != r["right"] and (shown or r["reason"] or self.fee[r["ev"]] or self.rng.random() < 0.5):
            r["dest"] = r["right"]
            return True
        lines = any(now.values())  # the review shows its candidates claim-blind
        r.update(status="approved", shown=dict(exact=bag("exact"), settlement=bag("settlement") if broker else None, transfer=bag("transfer")), bound=bool(lines) or trade)
        return False

    def mistake(self):
        r = self.rng
        young = [e for e in self.ledger if e["date"] > "2025-06-01"]
        what = r.choice([x[5:] for x in OLD if x.startswith("only ")] or ["copy", "delete", "redate", "amount", "hand", "invent"])
        if what == "hand":
            todo = [l for l in self.lines if not any(e["ev"] == l["ev"] for e in self.ledger) and not any(
                q["ev"] == l["ev"] and q["status"] == "applied" for q in {**self.rows, **self.late}.values())]
            if todo:
                l = r.choice(todo)
                dest = (B if l["acc"] == A else A) if self.kind[l["ev"]] == "transfer" else OUT if l["cents"] < 0 else IN
                self.ledger.append(make(None, day(l["day"] + r.choice([-1, 0, 0, 1])), self.booked(l["ev"], l["acc"], l["cents"], dest), l["ev"]))
                self.log.append(f"user books ev{l['ev']} by hand early")
            return
        if what == "invent":
            a, c = r.choice([A, B]), r.choice([-2000, -1000, 2000])
            e = make(None, day(r.randint(1, self.end)), [(a, c), (OUT, -c)], None)
            self.ledger.append(e)
            self.log.append(f"user invents {e['date'][5:]} {NAME[a]} {c}")

            def undo():
                claimed = any(c["entry"] == e["id"] and c["status"] == "applied" for c in self.claims()) or any(
                    q["matched"] == e["id"] for q in self.late.values())
                if any(x is e for x in self.ledger) and not claimed:
                    del self.ledger[next(i for i, x in enumerate(self.ledger) if x is e)]
            self.repairs.append(undo)
            return
        if not young:
            return
        e = r.choice(young)
        i = next(i for i, x in enumerate(self.ledger) if x is e)
        self.log.append(f"user {what}s {e['id'][:9]} {e['date'][5:]} {[(k[-1], c) for k, c in e['ps']]}")
        if what == "copy":
            twin = dict(e)
            self.ledger.insert(i + 1, twin)
            if r.random() < 0.4:
                retouch(twin, ps=tuple((k, c + (500 if c > 0 else -500)) for k, c in twin["ps"]))

            def undo():
                for n, x in enumerate(self.ledger):
                    if x is twin:
                        if not any(c["entry"] == x["id"] for c in self.claims()) or len(self.of(x["id"])) > 1:
                            del self.ledger[n]
                        return
            self.repairs.append(undo)
        elif what == "delete":
            del self.ledger[i]
            if e["date"] <= max([m["through_date"] for a, m in self.marks.items() if net(e["ps"], a)] or [""]):
                self.repairs.append(lambda: self.ledger.append(e))
            elif not e["id"].startswith("AB-") and e["ev"] is None:
                pass
        else:
            was = dict(e)
            if what == "redate":
                retouch(e, date=day(number(e["date"]) + r.choice([-12, -6, -3, -1, 1, 3, 6, 12])))
            else:
                retouch(e, ps=tuple((k, c + (500 if c > 0 else -500)) for k, c in e["ps"]))

            def undo():
                if any(x is e for x in self.ledger):
                    e.update({k: was[k] for k in ("date", "ps")})
                    retouch(e)
            self.repairs.append(undo)

    def apply(self):
        batch = [r for r in self.rows.values() if r["status"] == "approved"]
        if not batch:
            return False
        run = Run(self.given(batch), self.ledger, (), OLD)
        verdict = run.rows()
        left = [v for v in verdict if v[1] in ("created", "matched")]
        balances, completed = run.step7() if left else ([], [])
        self.log.append("apply " + ", ".join(f"{p}:{q or s}" for p, s, q in verdict) + " | " + ", ".join(f"{b[0]}:{b[2] or b[1]}" for b in balances) + f" | completed {completed}")
        self.last = {b[0]: b[2] or b[1] for b in balances}
        if any(b[1] == "failed" for b in balances):
            self.failed = getattr(self, "failed", 0) + 1
            return False
        for pid, status, reason in verdict:
            r = self.rows[pid]
            r["reason"] = reason
            if status == "created":
                e = make(pid, r["date"], self.booked(r["ev"], r["acc"], r["cents"], r["dest"]), r["ev"])
                self.ledger.append(e)
                r.update(status="applied", hash=e["fp"])
            elif status == "matched":
                r["status"] = "applied"
            elif reason != "the entry has an identical copy":
                r.update(status="pending", matched=None, source=None, hash=None)
        for a, mark in run.new_marks.items() if left else ():
            self.check(a, mark, completed)
            self.marks[a] = mark
            gone = [s for s in self.statements if s["acc"] == a and day(s["hi"]) <= mark["through_date"]]
            self.statements = [s for s in self.statements if s not in gone]
            self.done += len(gone)
            for s in gone:
                for p in s["pids"]:
                    if p in self.rows:
                        self.late[p] = self.rows.pop(p)
            for s in self.statements:  # one that straddles the new bookmark
                if s["acc"] == a:
                    s["pids"] = [p for p in s["pids"] if p in self.rows]
                    s["lo"] = max(s["lo"], number(mark["through_date"]) + 1)
        return bool(left)

    def check(self, a, mark, completed):  # the truth, at the moment a statement completes
        d = number(mark["through_date"])
        if a not in self.since:  # the days Autobook answers for: from the first statement of the account
            self.since[a] = 1 if a in self.marks else min(s["lo"] for s in self.statements if s["acc"] == a)
        rows = [r for r in {**self.rows, **self.late}.values() if r["acc"] == a and r["date"] <= mark["through_date"]]
        true = [l for l in self.lines if l["acc"] == a and self.since[a] <= l["day"] <= d]
        if Counter((r["date"], r["cents"]) for r in rows) != Counter((day(l["day"]), l["cents"]) for l in true):
            self.bad.append(f"{NAME[a]} {mark['through_date']}: lines are missing")
        used = Counter()
        for r in rows:
            if r["pid"] in self.late:
                continue
            hits = self.of(r["matched"] or r["pid"])
            if len(hits) != 1 or net(hits[0]["ps"], a) != r["cents"] or r["status"] != "applied":
                self.bad.append(f"{NAME[a]} {mark['through_date']}: {r['pid']} has no entry of its own")
            used[r["matched"] or r["pid"]] += 1
        if any(c > 1 for c in used.values()):
            self.bad.append(f"{NAME[a]} {mark['through_date']}: two lines share an entry")
        if mark["ledger_balance_cents"] - sum(net(self.of(i)[0]["ps"], a) for i in mark["in_transit"]) != self.bank(a, d):
            self.bad.append(f"{NAME[a]} {mark['through_date']}: the balance is not the bank's")
        near = lambda c: round(c / 1000) * 1000  # whatever the fee
        coming = Counter(near(l["cents"]) for l in self.lines if l["acc"] == a and l["day"] > d and self.kind[l["ev"]] == "transfer")
        moving = Counter(near(net(self.of(i)[0]["ps"], a)) for i in mark["in_transit"])
        early = Counter(near(r["cents"]) for r in self.rows.values() if r["acc"] == a and r["date"] > mark["through_date"] and (r["matched"] in mark["in_transit"]))
        if moving - coming - early:
            self.bad.append(f"{NAME[a]} {mark['through_date']}: in transit without a line to come: {dict(moving - coming)}")

    def play(self):
        r = self.rng
        queues = [self.periods(A), self.periods(B)]
        waiting = []
        while any(queues) or waiting:
            q = r.choice([q for q in queues if q] or [None])
            if q:
                waiting.append(q.pop(0))
            for _ in waiting[:]:  # each account's statements stand by date
                waiting = [w for w in sorted(waiting) if not self.admit(*w)]
            if waiting and not any(queues):
                break
            for _ in range(r.randint(1, 2)):
                self.review()
                if r.random() < self.errors:
                    self.mistake()
                self.apply()
        for _ in range(3):
            for undo in reversed(self.repairs):
                undo()
            self.repairs = []
            waiting = [w for w in waiting if not self.admit(*w)]
            for _ in range(20 if self.broker else 6):  # a settlement account takes one ordinary line per window and run
                self.review()
                self.apply()
                if not self.statements:
                    break
        for k in range(0, len(self.tail), 2):
            waiting = [w for w in waiting + self.tail[k:k + 2] if not self.admit(*w)]
            for _ in range(4):
                self.review()
                self.apply()
        last = {f"s{NAME[a]}{lo}-{hi}" for a, lo, hi in self.tail[-2:]}
        for a in (A, B):  # an undated balance at the end waits for the next statement
            for s in reversed([s for s in self.statements if s["acc"] == a]):
                if s["dated"] == "yes" and s["sha"] not in last:
                    break
                last.add(s["sha"])
        self.statements = [s for s in self.statements if s["sha"] not in last]
        self.stuck = [(s["sha"], self.last.get(s["sha"], "not evaluated") if hasattr(self, "last") else "-") for s in self.statements] + [("rejected", w) for w in waiting]


if __name__ == "__main__":
    runs, errors = int(sys.argv[1]), float(sys.argv[2])
    bad, stuck, fails, done, why, example = 0, 0, 0, 0, Counter(), {}
    for seed in range(runs):
        w = World(seed, errors)
        w.play()
        fails += bool(getattr(w, "failed", 0))
        done += w.done
        for b in w.bad:
            key = b.split(": ", 1)[1].split(":")[0]
            key = "row without entry" if "no entry of its own" in key else key
            why["WRONG " + key] += 1
            example.setdefault("WRONG " + key, seed)
        bad += bool(w.bad)
        stuck += bool(w.stuck)
        if w.stuck:  # the first statement that stays open holds back the others
            reason = w.stuck[0][1] if w.stuck[0][0] != "rejected" else "rejected at admission"
            why[f"stuck: {reason}"] += 1
            example.setdefault(f"stuck: {reason}", seed)
    assert not ns["problems"], ns["problems"][:3]
    print(f"{runs} worlds, mistakes {errors}, rules {list(OLD)}: {done} statements completed; worlds with a wrong completion: {bad}, "
          f"with a statement that stays open: {stuck}, with a batch rolled back: {fails}")
    for k, n in why.most_common(20):
        print(f"  {n:6} {k}   (seed {example[k]})")
````

Output:

````text
50000 worlds, mistakes 0.0, rules []: 761736 statements completed; worlds with a wrong completion: 0, with a statement that stays open: 283, with a batch rolled back: 37
      89 stuck: rejected at admission   (seed 102)
      69 stuck: reconciled_period_changed   (seed 161)
      32 stuck: not evaluated   (seed 1103)
      32 stuck: candidate   (seed 1197)
      19 stuck: undated_balance   (seed 220)
      16 stuck: asserted   (seed 755)
      14 stuck: counterpart_span   (seed 5695)
       9 stuck: unevidenced   (seed 2653)
       3 stuck: failed   (seed 16020)
50000 worlds, mistakes 0.0, rules ['broker']: 767596 statements completed; worlds with a wrong completion: 2, with a statement that stays open: 205, with a batch rolled back: 16
      49 stuck: reconciled_period_changed   (seed 161)
      35 stuck: candidate   (seed 4125)
      34 stuck: not evaluated   (seed 3599)
      26 stuck: undated_balance   (seed 96)
      24 stuck: rejected at admission   (seed 5618)
      13 stuck: counterpart_span   (seed 1647)
      12 stuck: settlement_evidence   (seed 4073)
       9 stuck: unevidenced   (seed 4391)
       8 WRONG in transit without a line to come   (seed 32876)
       3 stuck: asserted   (seed 18903)
50000 worlds, mistakes 0.3, rules []: 682742 statements completed; worlds with a wrong completion: 3471, with a statement that stays open: 10356, with a batch rolled back: 1052
   13948 WRONG in transit without a line to come   (seed 38)
    5164 stuck: reconciled_period_changed   (seed 1)
    1720 stuck: not evaluated   (seed 0)
    1653 stuck: undated_balance   (seed 22)
     568 stuck: unevidenced   (seed 67)
     538 stuck: asserted   (seed 213)
     208 stuck: rejected at admission   (seed 203)
     205 stuck: candidate   (seed 134)
     163 stuck: counterpart_span   (seed 57)
     137 stuck: failed   (seed 158)
50000 worlds, mistakes 0.3, rules ['broker']: 685642 statements completed; worlds with a wrong completion: 3509, with a statement that stays open: 11128, with a batch rolled back: 513
   14817 WRONG in transit without a line to come   (seed 21)
    4531 stuck: reconciled_period_changed   (seed 1)
    1896 stuck: not evaluated   (seed 27)
    1833 stuck: unevidenced   (seed 29)
    1783 stuck: undated_balance   (seed 28)
     410 stuck: settlement_evidence   (seed 61)
     250 stuck: candidate   (seed 242)
     187 stuck: asserted   (seed 250)
      83 stuck: failed   (seed 679)
      79 stuck: rejected at admission   (seed 1236)
      76 stuck: counterpart_span   (seed 731)
50000 worlds, mistakes 0.3, rules ['no bookmark check']: 678799 statements completed; worlds with a wrong completion: 1261, with a statement that stays open: 8509, with a batch rolled back: 24065
    4289 WRONG in transit without a line to come   (seed 161)
    4041 stuck: not evaluated   (seed 0)
    2083 stuck: failed   (seed 1)
     913 stuck: asserted   (seed 94)
     617 stuck: undated_balance   (seed 61)
     357 stuck: unevidenced   (seed 67)
     206 stuck: rejected at admission   (seed 203)
     161 stuck: candidate   (seed 134)
     131 stuck: counterpart_span   (seed 57)
50000 worlds, mistakes 0.3, rules ['only redate']: 653124 statements completed; worlds with a wrong completion: 9928, with a statement that stays open: 15913, with a batch rolled back: 354
   43080 WRONG in transit without a line to come   (seed 0)
    8953 stuck: reconciled_period_changed   (seed 0)
    2526 stuck: undated_balance   (seed 28)
    2421 stuck: not evaluated   (seed 50)
     816 stuck: unevidenced   (seed 77)
     446 stuck: asserted   (seed 282)
     372 stuck: counterpart_span   (seed 57)
     293 stuck: candidate   (seed 134)
      83 stuck: rejected at admission   (seed 253)
       3 stuck: failed   (seed 13576)
50000 worlds, mistakes 0.3, rules ['only delete']: 538237 statements completed; worlds with a wrong completion: 5967, with a statement that stays open: 25966, with a batch rolled back: 1692
   22384 WRONG in transit without a line to come   (seed 6)
   15132 stuck: reconciled_period_changed   (seed 1)
    4308 stuck: not evaluated   (seed 26)
    3957 stuck: undated_balance   (seed 0)
    1112 stuck: candidate   (seed 93)
     621 stuck: rejected at admission   (seed 130)
     496 stuck: failed   (seed 89)
     171 stuck: counterpart_span   (seed 70)
     141 stuck: unevidenced   (seed 177)
      28 stuck: asserted   (seed 1867)
50000 worlds, mistakes 0.3, rules ['only amount']: 713189 statements completed; worlds with a wrong completion: 1548, with a statement that stays open: 7342, with a batch rolled back: 1476
    4432 WRONG in transit without a line to come   (seed 26)
    3428 stuck: reconciled_period_changed   (seed 0)
    1177 stuck: not evaluated   (seed 18)
    1125 stuck: undated_balance   (seed 50)
     738 stuck: asserted   (seed 29)
     510 stuck: unevidenced   (seed 176)
     211 stuck: counterpart_span   (seed 57)
     101 stuck: rejected at admission   (seed 102)
      49 stuck: candidate   (seed 134)
       3 stuck: failed   (seed 5032)
50000 worlds, mistakes 0.3, rules ['only hand']: 758996 statements completed; worlds with a wrong completion: 25, with a statement that stays open: 761, with a batch rolled back: 63
     233 stuck: reconciled_period_changed   (seed 220)
     163 stuck: asserted   (seed 640)
     103 stuck: not evaluated   (seed 582)
      95 stuck: rejected at admission   (seed 102)
      91 stuck: undated_balance   (seed 26)
      89 WRONG in transit without a line to come   (seed 5938)
      42 stuck: candidate   (seed 1197)
      19 stuck: unevidenced   (seed 917)
      10 stuck: counterpart_span   (seed 5695)
       5 stuck: failed   (seed 6089)
50000 worlds, mistakes 0.3, rules ['only hand', 'a create always bound']: 757868 statements completed; worlds with a wrong completion: 123, with a statement that stays open: 953, with a batch rolled back: 63
     458 WRONG in transit without a line to come   (seed 76)
     394 stuck: reconciled_period_changed   (seed 74)
     163 stuck: asserted   (seed 640)
     114 stuck: not evaluated   (seed 582)
     111 stuck: undated_balance   (seed 26)
      95 stuck: rejected at admission   (seed 102)
      42 stuck: candidate   (seed 1197)
      19 stuck: unevidenced   (seed 917)
      10 stuck: counterpart_span   (seed 5695)
       5 stuck: failed   (seed 6089)
50000 worlds, mistakes 0.0, rules ['destination bound by the bookmark']: 712767 statements completed; worlds with a wrong completion: 878, with a statement that stays open: 10098, with a batch rolled back: 36
    7343 stuck: reconciled_period_changed   (seed 0)
    3269 WRONG in transit without a line to come   (seed 75)
    1293 stuck: undated_balance   (seed 17)
    1205 stuck: not evaluated   (seed 65)
     118 stuck: unevidenced   (seed 704)
      89 stuck: rejected at admission   (seed 102)
      27 stuck: candidate   (seed 1197)
      14 stuck: counterpart_span   (seed 5695)
       6 stuck: asserted   (seed 14260)
       3 stuck: failed   (seed 16020)
50000 worlds, mistakes 0.0, rules ['older transfers fail']: 761249 statements completed; worlds with a wrong completion: 0, with a statement that stays open: 316, with a batch rolled back: 109
      89 stuck: rejected at admission   (seed 102)
      69 stuck: reconciled_period_changed   (seed 161)
      39 stuck: not evaluated   (seed 1103)
      32 stuck: candidate   (seed 1197)
      31 stuck: failed   (seed 297)
      19 stuck: undated_balance   (seed 220)
      17 stuck: asserted   (seed 755)
      11 stuck: counterpart_span   (seed 5695)
       9 stuck: unevidenced   (seed 2653)
50000 worlds, mistakes 0.0, rules ['a claim ends the transit']: 761736 statements completed; worlds with a wrong completion: 1, with a statement that stays open: 283, with a batch rolled back: 37
      89 stuck: rejected at admission   (seed 102)
      69 stuck: reconciled_period_changed   (seed 161)
      32 stuck: not evaluated   (seed 1103)
      32 stuck: candidate   (seed 1197)
      19 stuck: undated_balance   (seed 220)
      16 stuck: asserted   (seed 755)
      14 stuck: counterpart_span   (seed 5695)
       9 stuck: unevidenced   (seed 2653)
       4 WRONG in transit without a line to come   (seed 20611)
       3 stuck: failed   (seed 16020)
````
