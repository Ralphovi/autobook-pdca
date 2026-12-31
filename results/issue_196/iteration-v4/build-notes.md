# Build notes — issue 196 / review-file-spec-base-grammar (attempt 4)

Docs only, on base `3e75efa`. Abbreviations:

- `v1` = `docs/design/specs/review-file/v1.md`, `ch5` =
  `docs/design/architecture/05-building-block-view.md`. Line numbers are in the patched
  tree, unless marked (base).
- `rp` = `src/autobook/pipeline/review_parser.py`, `rf` =
  `src/autobook/pipeline/review_file.py`, `TD` = `tests/test_decide.py`, `TR` =
  `tests/test_review_file.py`. The patch does not touch them.

## In short

- Every criterion that a command can judge is met (*Checks*). Criteria 2 and 3 need a
  reader: *Statement to code* gives the `path:line` for each statement.
- Attempts 1 to 3 came back because a sentence was wrong or missing when held against the
  code. So this time I did not only compare by eye. I wrote a second parser and a second
  renderer **from the text of the specification alone** and compared both with production
  over random files. What that found is fixed (*What else was wrong*).
- Your decisions are under *Judgement calls*. The first three matter most.
- **The volume of `/tmp/claude-1000` is out of inodes**: 2 of 1,048,576 were free, and the
  rest hold the files of many sessions. My first gate run failed there in the test,
  licences and docs sessions. The lines I kept show "No space left on device" for docs; I
  did not keep the reasons of the other two. With `TMPDIR` inside the worktree the whole
  gate passes. I do not know whether Check uses that volume. If C4-ci fails there with
  that message, this is the cause and not the patch. I deleted nothing.

## What changed

- `v1`: title; *Motivation* (`:18`); *Scope* (`:32`); *Conventions* (`:162-170`); R7 to R13
  (`:1328-1800`); *Versioning* (`:1802`); *Conformance* (`:1814`); E7 (`:2221`); C300 to C346
  (`:2459-2505`); question 5's reason (`:2523`); questions 37 to 48 under a lead-in of their
  own (`:2877-2936`); one sentence at the end of the open point on the order of `decide`'s
  checks (`:2968`), which R13 now settles in part; link definitions.
- `ch5`: the base text at `:1432-1463` (base) is now a pointer to R7 to R13 (`:1432-1438`),
  and *Framing and encoding* at `:1543-1555` (base) is gone. Three places that leaned on it
  are adjusted: "(below)" became "(R11)" (`:1412`), the account-column bullet names R11's
  exception (`:1487-1492`), and *Parsing is strict* names R7 (`:1738`). The
  `reviews.gate_results` bullet and the names `MAX_FILE_BYTES` and `MAX_LINE_BYTES` stay.
- `docs/design/specs/README.md:20`: the link text.

The white-space sentence of `ch5:1460-1461` (base) was narrower than the code: it said
"white space in a column before the description", but accounts and currencies are escaped so
in comments too (`rf:494`, `:510`, `:568`). R11 states what the code does.

## Carry-forward of iteration 3

| Finding | What I did |
|---|---|
| C4: the results of the criterion 7 validators were missing at Check | I ran all five on the final tree; the output is under *Checks*. No Check gate runs them and the reviewer does not see this file, so the finding can come back. The command block there repeats them in seconds |
| C5, R10: a split with one part, which a rule may propose, was refused | R10 now says when a split is still the *proposed* one (`v1:1542-1546`) and asks for two parts only of a split the user writes (`:1548-1561`). C339 |
| C5, R9: a longer ending that is also the ending of an unlisted row is exit 3 | R9 *What is not current* (`v1:1438-1453`). C338, and C309 now names its precondition |
| R11: "refuses no file at `?`" contradicted "whatever the row's status" | R11 is now one table, with one row for each kind of account column (`v1:1592-1621`): what it means left as written, and what may be typed over it. The two sentences could overlap because both were general prose. C340, C341 |
| R11: false for a staged account that reads `(split)` | Open question 39. R11 says that v1 leaves it open (`v1:1633-1635`). C322 |

The fixes of iterations 1 and 2 are kept. The 8 deferred findings are not build work, and I
did not touch them.

## What else was wrong or missing

Found by the comparison, or while I read every refusal in the code against the text:

- **A create whose source account the ledger closed since staging is queued, not refused**
  (`rp:841`, `src/autobook/pipeline/decide.py:269`, `ch5:1501-1503`). R11 did not say so,
  and an implementer would have approved it. My comparison first missed this too, because it
  did not compare that flag. It does now. C346.
- **A deleted account column.** Where the user deletes the account and leaves the
  description, the first word of the description is read as the account (`rp:317-330`).
  Question 42, C345.
- R9: a changed revision is not always a new proposal; rejecting an `unverified` row
  changes it too (`decide.py:450-452`).
- R10: a user's split is refused under `fx_confirmation`, under the no-create offers, on a
  trade line and beside a match (`rp:549-552`, `:878-879`). C342. An orphaned row shows no
  posting lines even where a split is proposed (`rf:557`). C343.
- R11: a recognised trade line's account is fixed at every status (`rp:497-499`). C344.
- R13: the order of the checks within one row, and which line the message names for a
  destination that is not open (`rp:896`), for two matches on one entry (`rp:978-982`) and
  for a refusal of stage 2 (`decide.py:205-206`).
- Questions 40 (more than 10,000 posting lines) and 41 (which comments the command writes
  today) are new too.
- C323 used an account that Beancount cannot open. It now uses one that it can.

## Checks

All on the final tree. `patch.diff` is byte-identical to the tree the gate ran on.

| Check | Base | Patched |
|---|---|---|
| Criterion 1, count of the R7 to R13 headings | 0 | 7 |
| Criterion 5, count of `#196` or `i196` | 2 | 0 |
| Criterion 6, count of ch.5's own copies | 5 | 0 |
| Criterion 4: a case for each number C300 to C346, and E7 equal to the renderer's output | – | yes |
| Criterion 8: front matter | – | identical to the base |
| Each of R7 to R13 ends with an *Observable* paragraph | – | yes |
| R1 to R6, E1 to E6 and the 196 old cases | – | byte-identical, in the same order |
| Old open questions | – | only question 5 changed |
| Criterion 9: `./engine/nox.sh gate`, `TMPDIR` inside the worktree | – | exit 0, all 8 sessions, 3192 tests passed |
| Links, `typos`, `gitleaks`, `git diff --check` | – | clean |

The commit hook itself did not run, since I made no commit. Its secret scan (`gitleaks`) is
the part that applies here, and it finds nothing in the three files or in the patch.

**Criterion 7**, run from the PDCA root, output as printed (of the pins, the last line):

```
$ python3 -I results/issue_199/check-decision-table.py PATCHED
76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0
$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md PATCHED
9 pins, 0 failing
exit 0
$ python3 -I results/issue_199/check-table-ownership.py --diff BASE PATCHED --own Status=pending
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0
$ python3 -I results/issue_199/check-table-ownership.py --diff BASE PATCHED --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 0 problems
exit 0
$ python3 -I results/issue_198/check-0005-anchors.py PATCHED 0005
14 fragments, 0 unresolved
exit 0
```

To repeat them, from the PDCA root, with `W` a checkout that has the patch:

```bash
V=docs/design/specs/review-file/v1.md; NEW=$W/$V; BASE=$(mktemp)
git -C "$W" show 3e75efa:$V > "$BASE"
python3 -I results/issue_199/check-decision-table.py "$NEW"
python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md "$NEW"
python3 -I results/issue_199/check-table-ownership.py --diff "$BASE" "$NEW" --own Status=pending
python3 -I results/issue_199/check-table-ownership.py --diff "$BASE" "$NEW" --own Status=unverified
python3 -I results/issue_198/check-0005-anchors.py "$NEW" "$W/docs/design/proposals/draft/0005-beancount-ledger.md"
```

**The text against the code**, with one-off scripts that are not shipped:

| What ran | Result |
|---|---|
| A parser written from the text alone, against `rp`, on random files edited at random: outcome, exit code, line and decision | 1,973,598 files, 0 differences |
| Of those, the last 512,970 also compare the queued flag | 2,023 accepted files with a queued create, 0 differences |
| The same, with an oracle that ignores the source-account rule | 12 differences in 3,272 files, so the comparison can fail |
| A renderer written from the text alone, against `rf` | 538,547 files, 0 differences |
| The cases, against `write_review_file` and `parse_review_file` | all pass, but those named next |
| 68 runs through the real `autobook decide` and `review-file`, with a real store and a real Beancount ledger, C306, C333, C337 and C346 among them | all pass. No refusal quoted the file, and each left the store and the ledger byte-identical (C331) |
| C329 | cannot run: the hint line is not built (D3, #41) |

What the second parser does **not** cover: what `decide` records after the parse (R4's
table; R1 to R6 are unchanged) and the review record itself (R3).

## The three questions

There is no test file: the brief names none, so C4-verify will report UNVERIFIABLE (77).

- **(a) Genuine red?** Yes for criteria 1, 5 and 6: without the patch the counts are 0, 2
  and 5, which fails all three. The comparison also goes red when one rule is taken out of
  the oracle (above). No command can judge criteria 2 and 3.
- **(b) Production path?** Yes. The scripts call `write_review_file`, `parse_review_file`
  and the two commands themselves. The parser and renderer I wrote are only the *expected*
  side of the comparison; nothing passes on them alone.
- **(c) Fixture includes the fault?** Yes. Each refusal was made by putting its fault into
  E7 and reading the exit code, line and reason. C337 used a real pipe that took one page
  and then failed. C341 and C346 used a ledger that had really lost, closed or changed the
  account.

## Judgement calls for sign-off

1. **R13 fixes an order of checks**, as built (`v1:1747-1776`). The brief says only that the
   parse stops at the first error. Without an order, a file with two faults has no defined
   exit code (C332). Two faults within one check of one row stay unordered.
2. **R11's sentence on the source account** (`v1:1628-1631`) adds a third result that
   refuses no file; L1 in R4 (`v1:915`) names two. I put it in R11 because R1 to R6 must keep
   their meaning. You may prefer it in L1, as a separate change.
3. **Questions 38 to 42 record what the code does and choose no answer.** Question 42 is the
   one to look at: with `a` on a row whose account was deleted, a word of the payee's own
   text can name the account that is booked.
4. **The threat model is left alone**, as the brief says. It has two sentences that the code
   does not keep: "A column left as written is the staged account"
   (`.oss-scanner/threat_model.md:577-578`; not in a user's split, question 38), and
   `review-file` "writes no file its own parser refuses" (`:564-565`; #231, questions 39 and
   40). R7 and R11 follow the code.
5. **The fixed trade line's wording is free** (R12). No source fixes it.
6. **C302 says "at most 4096 bytes"**, not exactly: no character is split, so a line can end
   a few bytes short.

## Follow-ups, not done here

- **A bug in the code.** Under the offer `full`, the renderer writes `u` again on the line of
  a `search` match unless the row is an automatic trade match (`rf:404-421`), but the parser
  refuses `u` on every such line (`rp:733-747`). So a multi-currency, trade-queued or
  settlement-evidence row with a judged `search` match gives a file that exits 5 unchanged
  ("`u` is not offered on this line"). It is R5, so out of scope here, and the command
  cannot reach it today, because it writes no candidate line yet.
- `rp:5-6` and `TD:3-4` still say "R1 to R6".
- `TD:901-903` says that no Beancount ledger opens an account with a hidden character.
  Beancount 3.2.3 does: with U+200B, U+202E, U+FFFD and U+00A0, for example. It refuses
  `(none)`, `(split)` and `(orphaned`.
- The cases marked "no test" or "partly" below.
- A Check gate for the five validators, so that their output reaches the reviewer.

## Statement to code

| Requirement | Code |
|---|---|
| R7 UTF-8, byte order mark, limits, characters, final LF | `rp:228-253`; limits `rf:73-74`; categories `rf:81` |
| R7 cut at 4096 with `…`, `…` alone where there is no room | `rf:75-76`, `:631-642` |
| R7 over a limit: nothing written or recorded, exit 2 | `rf:744-749`, `:801-810`; `src/autobook/cli.py:527-533` |
| R7 no normalisation | `rp:335`, `:452-458`, `:478-480`, `:522-524`, `:631-638` |
| R8 line 1, spaces after it, exit 3 | `rp:62`, `:256-260`; written `rf:613`, `:719-720` |
| R8 a review that is not recorded | `cli.py:605-607`; `decide.py:123-125` |
| R8 line 2 | `rf:614-615`; skipped `rp:355-356` |
| R8 `version_tuple` is `NULL` | `src/autobook/staging.py:1112-1117`; #46 marked at `decide.py:635` |
| R9 row ID and its lengthening; `row_revisions` | `rf:66`, `:702-710`; `rf:831-835` |
| R9 forms; numbering from 0; at most 10,000 | `rp:65-68`; `rf:599-603` |
| R9 malformed, unlisted (exit 3), unknown | `rp:333-342`, `:360-362`; `decide.py:136` |
| R9 changed revision, or gone from staging (exit 3) | `rp:343-345`; `decide.py:450-452` |
| R9 an ID twice; no parent line | `rp:365-367`; `rp:386-396` |
| R9 a row of the review that the file omits | `rp:961-964` |
| R10 columns, known by place alone | `rp:295-330` |
| R10 date | `rf:551`, `:587`; `rp:478-479`, `:631-632` |
| R10 amounts and exact units | `rf:465-471`; `rp:480-481`, `:633-636`, `:654-657` |
| R10 placeholders; none of its own under an orphaned row | `rf:535-541`, `:557`, `:588-591` |
| R10 what is written: widths, alignment, trailing space | `rf:606-628`, `:637` |
| R10 what is written: order of rows and candidate lines | `rf:721`; `rf:564` |
| R10 what is accepted: spaces, comments, blank lines, any order | `rp:69`, `:354-359`; joined with one space `rp:304`, `:328-330` |
| R10 status; nothing after a posting's account | `rp:307-314`; `rp:299-303` |
| R10 posting lines only under `(split)` | `rp:483-489` |
| R10 the source posting `.0`; gaps; the sum | `rp:517-525`; `rp:553-556`; `rp:572-573`, `:602-603` |
| R10 still the proposed split; one part allowed | `rp:492-494`, `:506-514`; `src/autobook/pipeline/rules.py:479-485` |
| R10 a user's split: parts, offers, trade line, no match | `rp:558-559`; `rp:90`, `:549-552`; `rp:878-879` |
| R10 the amount of a part | `rp:93`, `:528-539` |
| R11 escaping, in columns and in comments | `rf:451-458`; `rf:491`, `:494`, `:506`, `:510`, `:554`, `:568`, `:592`. White space that R7 allows is exactly category Zs: checked over every code point |
| R11 no `a` on what is not shown as it is | `rf:308-317`, `:332-337` |
| R11 table, an ordinary row | `rp:445-459`, `:497-503` |
| R11 table, a part of the proposed split | `rp:589-601` |
| R11 table, a part of a user's split; not Equity | `rp:560-571` |
| R11 table, fixed columns: split, orphaned, trade line, `.0` | `rp:487-489`, `:498-499`, `:524-525` |
| R11 the source account: typed at any status, staged at `a` | `rp:462-468`, `:501-502`, `:598-599` |
| R11 only a create: account needed, in the ledger, open, currency | `rp:812-816`, `:824-849`, `:895-896` |
| R11 only a create: the source account queues the row | `rp:841`; `decide.py:269`, `:296`, `:398-406` |
| R12 order above a row; no `FX gate:` line under a no-create offer | `rf:486-532` |
| R12 `knn:` accounts and scores; one account today | `rf:492-497`; `rf:760-766` |
| R12 above a candidate line | `rf:565-570` |
| R12 what the command writes today | `rf:756-787` |
| R12 document hint | the decision on the issue, 0002 §7; today `rf:500-504` |
| R13 exit codes | `cli.py:62-78`; `review-file` `:510-540`, `decide` `:546-594` |
| R13 nothing recorded on a refusal | `cli.py:611-613`; `decide.py:636-650` |
| R13 a standard output that fails after the review is recorded | `cli.py:539-540`, `:854-895` |
| R13 the order of the checks | `rp:228-260`, `:349-396`, `:864-916`, `:941-966`; `cli.py:602-613`; `decide.py:636-647` |
| R13 the line, or the row ID | `rp:96-107`, `:231`, `:969-983`; `decide.py:205-206`, `:501-506`, `:520-523` |
| R13 nothing of the file quoted; notes on an accepted file | `rf:790-810`; `cli.py:587-593`; `decide.py:550-555` |

## Case to test

"No test" and "partly" together are the follow-up list. I ran every one of these cases for
this patch except C329.

| Case | Test |
|---|---|
| C300 | TD:1450 |
| C301 | no test |
| C302 | TD:1611 |
| C303 | TD:1628; the long comment line: no test |
| C304 | TD:711 (no header, review not recorded); the malformed headers and the empty file: no test |
| C305 | no test |
| C306 | TR:190, TR:1016 |
| C307 | TD:391 |
| C308 | TR:201; reading it back: no test |
| C309 | TD:1450, TD:632; a longer ending: no test |
| C310 | TD:632 |
| C311 | TD:711 |
| C312 | TD:729 |
| C313 | TR:190; no description: no test |
| C314 | TR:638, by date; a tie broken by ID: no test |
| C315 | no test (TD:1486 writes posting lines without padding) |
| C316 | TD:1450 (no-break space); `#` after a space: no test |
| C317 | TD:632 (another amount or currency); the other spellings: no test |
| C318 | TD:1486, TD:1547, partly |
| C319 | TD:1593, TR:918, TR:1135 |
| C320 | TD:1450 (a homoglyph at `a`), TD:632 (a misspelt account at `?`); `s` and `x`: no test |
| C321 | TR:918, partly |
| C322 | TR:264 |
| C323 | TD:900 |
| C324 | TD:900 (as proposed); changed amounts: no test |
| C325 | TD:632, partly |
| C326 | TR:638, partly |
| C327 | TR:638 and TR:840, one of the two notes each |
| C328 | no test |
| C329 | none possible until D3 (#41) |
| C330 | no test |
| C331 | `World.refused`, TD:197, for each refusal that has a test |
| C332 | no test |
| C333 | TR:1111, TR:1194, TR:1206 |
| C334 | no test |
| C335 | TD:632 (an ordinary row at `a`), TD:1547 (a user's split at `a`); the rest: no test |
| C336 | TD:632, TD:1547, partly |
| C337 | TR:1241 (nothing written); part of the file written: no test |
| C338 to C342 | no test |
| C343 | TR:638, the account column only |
| C344 | TD:632, another account at `a` and `?`; the rest: no test |
| C345 | no test |
| C346 | TD:1563 |

## E7

Made by this script, run from the repository root with `python3 -`. Its output equals the
block in `v1`, character by character.

```python
import dataclasses, datetime, sys
sys.path.insert(0, "src")
from autobook.pipeline import review_file as rf

ok = rf.Gates(batch=True, fx_leg=True, auto=True, unambiguous=True, unqueued=True)

def row(tail, day, amount, name, destination, **more):
    more.setdefault("gates", ok)
    return rf.ReviewRow(
        proposal_id="AB-01K9B7Q4M2" + tail, date=datetime.date(2026, 9, day),
        amount=amount, currency="EUR", source_account="Aktiva:Bank:Girokonto",
        description=name, destination=destination, multi_currency=False, **more)

rows = [
    row("1DVM5K9H68KHPV4Y", 1, -4290, "MUSTERMARKT SAGT DANKE", "Ausgaben:Lebensmittel",
        method="rule", rule_id="muster-lebensmittel"),
    row("F8FQX31JZPNQBYZB", 2, -1850, "KLETTERHALLE MUSTERSTADT", "Ausgaben:Freizeit",
        method="knn", knn=(("Ausgaben:Freizeit", 0.81), ("Ausgaben:Haushalt", 0.07))),
    row("HA3TR7RBHG8CX8NP", 2, -118900, "MUSTER VERSICHERUNG", None,
        method="rule", rule_id="muster-versicherung",
        splits=(rf.Posting("Ausgaben:Versicherung:Haftpflicht", 11250, "EUR"),
                rf.Posting("Ausgaben:Versicherung:Hausrat", 107650, "EUR"))),
    row("YW4VQSM25ZVE3BS1", 3, -705, "ZETA BEISPIEL", None,
        queue_reason="confidence under threshold",
        gates=dataclasses.replace(ok, unqueued=False)),
    row("9F3ZFTTDXSQRF15Z", 4, 250000, "BEISPIEL GMBH GEHALT", "Einnahmen:Gehalt",
        method="rule", rule_id="muster-gehalt"),
]
print(rf.write_review_file("01K9B7Q4M3078555MZXRDQC3HX", rows).text, end="")
```
