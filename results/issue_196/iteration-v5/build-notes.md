# Build notes — issue 196 / review-file-spec-base-grammar (attempt 5)

Docs only, on base `3e75efa`. Abbreviations:

- `v1` = `docs/design/specs/review-file/v1.md`, `ch5` =
  `docs/design/architecture/05-building-block-view.md`. Line numbers are in the patched
  tree, unless marked (base).
- `rp` = `src/autobook/pipeline/review_parser.py`, `rf` =
  `src/autobook/pipeline/review_file.py`, `TD` = `tests/test_decide.py`, `TR` =
  `tests/test_review_file.py`. The patch does not touch them.

## In short

- **Iteration 4 failed on a full disk, not on the patch.** In
  `iteration-v4/gate-logs/C4-ci.log` the four failed sessions (lint, types, test-3.14 and
  licences-3.14) each stop with `[Errno 28] No space left on device` under `/tmp`. The
  reason the driver quotes, "docs: success", is only the last line of that log. `/tmp` has
  room again, and the gate passes: on iteration 4's text as it was, and on this final tree.
- **Nobody has reviewed iteration 4's text.** The adversary and the security review never
  started, for the same reason. The main reviewer ran but gave no verdict, and its file does
  not say why. So I kept the text and checked it again myself. That found one sentence in R9
  that could be read in two ways, one difference that was not recorded (question 43), and
  some loose wording. The next section lists every change.
- Every criterion that a command can judge is met (*Checks*). Criteria 2 and 3 need a
  reader: *Statement to code* gives the `path:line` for each statement.
- Your decisions are under *Judgement calls*. The first three matter most.

## What changed since iteration 4

| Where | Now | Why |
|---|---|---|
| R9, *What aborts* (`v1:1435`) | a posting line under a candidate line needs its candidate line **and** its row line | The old sentence could be read as asking for the candidate line only. The code asks for both (`rp:386-396`). The exit code is 5 either way, but the message then names another line |
| R10, *Placeholders* (`v1:1481`), and new question 43 (`v1:2926`) | `(none)` where staging holds no account | The old text only linked 0005 §8.1, which also wants `(none)` for a proposed account that is not open. `review-file` reads no chart of accounts (`rf:535-541`, `ch5:1429`), so it shows that account. The difference is now recorded |
| R13, step 1 (`v1:1756`) | each framing check runs over the whole file before the next one | `rp:228-253`. Otherwise a file with two framing faults has no defined message |
| R13, exit codes (`v1:1728`) | two MUST lists instead of a table | The brief: link 0005 §4.3, do not restate its table |
| *Conventions* (`v1:164`) | "digit" and "hex digit" are defined, ASCII only | `rp:65-68`, `:93`. "Digit" alone could include the digits of other scripts |
| *Scope* (`v1:63`, `:67`, `:70`) | three rows of "not defined here" name what R8 to R11 do define | They were too absolute |
| C331 (`v1:2495`) | also names C324 and C332 | They are refusals too |
| R7, R11, R13 | three sentences reworded, same meaning | Plainer |

The questions on the document hint moved up by one: they are 44 to 49 now.

## What the patch does

- `v1`: title; *Motivation* (`:18`); *Scope* (`:32`); *Conventions* (`:162-172`); R7 to R13
  (`:1330-1805`); *Versioning* (`:1807`); *Conformance* (`:1819`); E7 (`:2226`); C300 to C346
  (`:2464-2510`); question 5's reason (`:2528`); questions 37 to 49 under a lead-in of their
  own (`:2882-2949`); one sentence at the end of the open point on the order of `decide`'s
  checks (`:2980`), which R13 now settles in part; link definitions.
- `ch5`: the text at `:1432-1463` (base) is now a pointer to R7 to R13 (`:1432-1438`), and
  *Framing and encoding* at `:1543-1555` (base) is gone. Three places that leaned on it are
  adjusted: "(below)" is now "(R11)" (`:1412`), the bullet on the account column names R11's
  exception (`:1487-1492`), and *Parsing is strict* names R7 (`:1738`). The
  `reviews.gate_results` bullet and the names `MAX_FILE_BYTES` and `MAX_LINE_BYTES` stay.
- `docs/design/specs/README.md:20`: the link text.

**White space** (the brief asks for this remark): `ch5:1460-1461` (base) said "white space in
a column before the description". That was narrower than the code, which escapes accounts and
currencies in comments too (`rf:494`, `:510`, `:568`). R11 states what the code does, and
ch.5's sentence is gone.

## Carry-forward

| Iteration, finding | Where it is answered |
|---|---|
| 1: accounts of a split whose amounts the user changed | R11 (`v1:1615`), question 38, C324, C340 |
| 1: order of the accounts in a `knn:` comment | R12 (`v1:1672`), C328 |
| 1: which refusal comes first | R13 (`v1:1751`), C332 |
| 1: `(split)` may be typed over an account | R11's table (`v1:1603`), C318 |
| 1: names and tags must not reach a model backend | R12 (`v1:1715`) |
| 1: length of the hint line | question 48 |
| 2: the 4096 bytes are an aim, not a limit | R7 (`v1:1349`), C302, C334 |
| 2: the source account typed over at `?`, `s` or `x` | R11's table (`v1:1601`), C335 |
| 2: standard output that fails after the review is recorded | R13 (`v1:1742`), C337 |
| 2: "never books to another account" was false | R11 (`v1:1621`), question 38 |
| 2: posting lines under a row that is no split | R10 (`v1:1535`), C336 |
| 2: C320's homoglyph could not be built | C320 uses letters that the name has |
| 3: a rule may propose a split with one part | R10 (`v1:1544`), C339 |
| 3: an ID that is the ending of an unlisted row's proposal ID is exit 3 | R9 (`v1:1443`), C338 |
| 3: two sentences on `?` contradicted each other | one table in R11 (`v1:1601`), C340, C341 |
| 3: a staged account named `(split)` | question 39, C322 |
| 1 to 3: the results of the criterion 7 validators were missing at Check | below. No Check gate runs them and the reviewer does not see this file, so this finding can come back |
| 4: the gate | *In short* |

The 8 deferred findings are not build work. I did not touch them.

## Checks

All on the final tree. `patch.diff` applies to `3e75efa` and gives this tree byte for byte.

| Check | Base | Patched |
|---|---|---|
| Criterion 1, count of the R7 to R13 headings | 0 | 7 |
| Criterion 5, count of `#196` or `i196` | 2 | 0 |
| Criterion 6, count of ch.5's own copies | 5 | 0 |
| Criterion 4: a case for each number C300 to C346, and E7 equal to the renderer's output | – | yes |
| Criterion 8: front matter | – | identical to the base |
| Criterion 9: `./engine/nox.sh gate` | – | exit 0, all 8 sessions; 3192 tests passed, 15 deselected (they need a live paperless) |
| Each of R7 to R13 ends with an *Observable* paragraph | – | yes |
| R1 to R6, E1 to E6 and the 196 old cases | – | byte-identical |
| Old open questions | – | only question 5 changed |
| Links, and the cases the new text names | – | all exist |
| `gitleaks` with the commit hook's arguments, `typos`, `git diff --check` | – | clean |

I made no commit, so the commit hook itself did not run. The row above is its content.

**Criterion 7**, run from the PDCA root, last line of each output:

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

**The text against the code.** Three iterations came back because a sentence was wrong when
held against the code. So I wrote a second parser and a second renderer from the text of the
specification alone, and compared both with production on random review files, edited at
random. The scripts are not shipped.

| What ran | Result |
|---|---|
| 58,211 random reviews, rendered | byte-identical every time |
| 3,492,660 random files, parsed: exit code, line, and for each row the decision, match, accounts, amounts and whether it is queued | 0 differences. 1,018,752 files accepted with 156,369 creates, 2,130,033 with exit 5, 343,875 with exit 3 |
| The line in the message | always one the text allows. In 2,224,049 of the 2,473,908 refusals it allows only one |
| The same comparison with one false sentence put into the second parser or renderer, 24 of them in turn, those of iterations 1 to 3 included | all 24 found, so the comparison can fail |
| The cases C300 to C346 and questions 37, 39, 40 and 43, against the renderer, the parser and the real commands, with E7 read from `v1` | 62 checks pass. Of C329 only today's `doc 4711` can be shown: the hint line is not built (D3, #41) |

**Not covered** by the comparison: what `decide` records after the parse (R4) and the review
record itself (R3), both unchanged here; `applied` rows; the document hint; and the cases of
questions 37, 39 and 40, which the case checks cover instead.

## The three questions

There is no test file: the brief names none, so C4-verify will report UNVERIFIABLE (77).

- **(a) Genuine red?** Yes for criteria 1, 5 and 6: without the patch the counts are 0, 2
  and 5, and all three fail. The comparison goes red for each of 24 false sentences. No
  command can judge criteria 2 and 3.
- **(b) Production path?** Yes. The scripts call `write_review_file`, `parse_review_file`
  and the two commands themselves. The parser and renderer I wrote are only the *expected*
  side; nothing passes on them alone.
- **(c) Fixture includes the fault?** Yes. Each refusal was made by putting its fault into
  the file. For C341 and C346 the ledger had really lost, closed or changed the account. For
  C337 standard output really failed part-way, at a file-size limit.

## Judgement calls for sign-off

1. **R13 fixes an order of checks**, as built (`v1:1751-1781`). The brief says only that the
   parse stops at the first error. Without an order, a file with two faults has no defined
   exit code (C332). Two faults within one check of one row stay unordered.
2. **R11's sentence on the source account** (`v1:1630-1633`): a create whose source account
   the ledger closed since is queued, and the file is not refused (`rp:841`,
   `ch5:1501-1503`). L1 in R4 (`v1:917`) names two results that refuse no file; this is a
   third. I put it in R11 because R1 to R6 must keep their meaning. You may prefer it in L1,
   as a separate change.
3. **Questions 38 to 43 record what the code does and choose no answer.** Question 42 is the
   one to look at: with `a` on a row whose account was deleted, a word of the payee's own
   text can name the account that is booked.
4. **The threat model is left alone**, as the brief says. It has two sentences that the code
   does not keep: "A column left as written is the staged account"
   (`.oss-scanner/threat_model.md:577-578`; not in a user's split, question 38), and
   `review-file` "writes no file its own parser refuses" (`:564-565`; questions 37, 39 and
   40). R7 and R11 follow the code.
5. **The fixed trade line's wording is free** (R12). No source fixes it.
6. **C302 says "at most 4096 bytes"**, not exactly: no character is split, so a line can end
   a few bytes short.

## Follow-ups, not done here

- **A bug in the code.** Under the offer `full`, the renderer writes `u` again on the line of
  a `search` match unless the row is an automatic trade match (`rf:404-421`), but the parser
  refuses `u` on every such line (`rp:733-747`). So a multi-currency, trade-queued or
  settlement-evidence row with a judged `search` match gives a file that exits 5 unchanged.
  It is R5, so out of scope here, and the command cannot reach it today, because it writes
  no candidate line yet. I did not look for an issue of it in the tracker.
- `rp:5-6` and `TD:3-4` still say "R1 to R6".
- `TD:901-903` says that no Beancount ledger opens an account with a hidden character.
  Beancount 3.2.3 does: with U+200B, U+202E, U+FFFD and U+00A0, for example. It refuses
  `(none)`, `(split)`, `(orphaned` and a plain space.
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
| R8 a review that is not recorded | `cli.py:605-607`; `src/autobook/pipeline/decide.py:123-125` |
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
| R10 placeholders; no posting lines of its own under an orphaned row | `rf:535-541`, `:557`, `:588-591`, `:775-777` |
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
| R12 `knn:` accounts and scores; ranked best first; one account today | `rf:492-497`; `src/autobook/pipeline/classifier.py:437-439`; `rf:760-766` |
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
| C300 | TD:1450. NUL and U+202E there stand in the account column, and any line number passes |
| C301 | no test |
| C302 | TD:1611 |
| C303 | TD:1628; the long comment line: no test |
| C304 | TD:711 (no header, review not recorded); the malformed headers and the empty file: no test |
| C305 | no test |
| C306 | TR:190, TR:1016 |
| C307 | TD:391 |
| C308 | TR:201; reading it back: no test |
| C309 | TD:1450, TD:632; lower case, a shorter and a longer ending: no test |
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
| C338 | no test |
| C339 | TD:1547, a user's own split with one part only; a proposed one: no test |
| C340 to C342 | no test |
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
