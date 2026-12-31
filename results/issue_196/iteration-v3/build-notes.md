# Build notes — issue 196 / review-file-spec-base-grammar

Docs only. Base `3e75efa`. `rf` = `src/autobook/pipeline/review_file.py`, `rp` =
`src/autobook/pipeline/review_parser.py`, `v1` = `docs/design/specs/review-file/v1.md`,
`ch5` = `docs/design/architecture/05-building-block-view.md`. Line numbers of code and
tests are on the base; `v1` line numbers are in the patched tree.

## What changed

- `v1`: title, *Motivation*, *Scope*, *Conventions*; R7–R13 (`v1:1326`–`1755`);
  *Versioning*; *Conformance*; E7 (`v1:2175`); C300–C337 (`v1:2413`–`2450`); question 5's
  reason; questions 37–44 under their own lead-in (`v1:2822`); link definitions. R1–R6 and
  every old case are byte-identical to the base (diffed).
- `ch5:1432-1463` and `:1543-1555` replaced with a pointer. `:1412` "(below)" became
  "(R11)". `:1775` names R7. The account-column bullet has a clause for the one exception
  R11 names.
- `docs/design/specs/README.md:20`: link text.

## Carry-forward of iteration 2

This attempt starts from iteration 2's patch. That was sent back for wrong or missing
statements, not for its approach.

| Finding | Fix |
|---|---|
| Criterion 7 results missing at Check | Run again on this tree, below: all exit 0. No gate runs them, so sign-off has my runs only, or repeats them |
| R7: 4096 stated as a bound | R7 *A long description*: a target; the limit is 8192. C334: a 4109-character account gives a 4150-byte line |
| R11: the source account typed over, any status | R11 *Typing over an account* and *A proposed account left alone*; C335 |
| R11, question 38: "aborts", "never books to another account" | Both now say: aborts unless the ledger has an account spelled as shown; then the part books to that one |
| A posting line under a row that is not split | R10 *`(split)` and posting lines go together*; C336 |
| C320: no `o` in the name | Greek capital alpha for the first letter, or Cyrillic а. The account the review suggested has no `o` either |
| R13: part of the file on standard output | R13 *Nothing is recorded* and the exit table; C337 |

Found while I compared every refusal in `rp` with the text:

- **R9 contradicted C309.** It gave exit 3 to any ending of a staged row's proposal ID.
  `8KHPV4Y`, a longer ending of a row the review lists, is exit 5 (`rp:341`; `unlisted`,
  `decide.py:136`). R9 now says "and the review does not list".
- R13: which line a message names for a gap in a split's numbers (`rp:554-557`), a closed
  account (`rp:896`), two matches (`rp:979-983`) and stage 2 (`decide.py:205-206`).
- R10: another date aborts (`rp:479`).
- R11: the Equity bar is on a split the user writes only (`rp:568`). An Equity account
  typed over an ordinary row, or over a part of a proposed split, is accepted. 0005 §12
  words the bar for the user's split only, so I state it and record no difference.

The fixes of iteration 1 (edited amounts, `(split)`, kNN order, refusal order, model
backend, hint length) are kept. The deferred findings are not addressed.

## Checks run

| Check | Base | Patched |
|---|---|---|
| Criterion 1 grep | 0 | 7 |
| Criterion 5 grep | 2 | 0 |
| Criterion 6 grep | 5 | 0 |
| `check-decision-table.py` | – | exit 0 (76 rows, 3360 cells, 0 uncovered) |
| `check-pinned-cells.py` | – | exit 0 (9 pins, 0 failing) |
| `check-table-ownership.py`, `pending` and `unverified` | – | exit 0 each (0 changed cells) |
| `check-0005-anchors.py` | – | exit 0 (14 fragments, 0 unresolved) |
| `./engine/nox.sh gate` | – | all 8 sessions passed |

The gate ran on the final tree, with pypi.org and files.pythonhosted.org allowed through
the sandbox.
`gitleaks` over the three files found nothing. The hook itself was not run (no commit).

## The three questions

There is no test file: the brief names none, and C4-verify will report UNVERIFIABLE (77).

- **(a) Genuine red?** Yes for criteria 1, 5 and 6: the greps are red on the base, above.
  No command can judge criteria 2 and 3.
- **(b) Production path?** Yes for what was run: one-off scripts called
  `write_review_file` and `parse_review_file` themselves, with facts built by hand, not
  a staging store. This round: E7 (character by character), C302, C305, C307, C309, C311,
  C318, C320, C324, C330, C334, C335 and C336, C315's single spaces, question 38 with both
  accounts in the ledger, and C337 through `cli._write` with a stream that fails after 40
  bytes. No case is shipped as a test.
- **(c) Fixture includes the fault?** Yes: each refusal was made by putting its fault into
  E7 and reading the exit class, line and reason. That is how I found that a missing `.0`
  is reported at the out-of-range posting line, not at the row line.

Not run this round: the other cases. Iteration 2 ran C300 to C328, C330 and C332, but for
C303's oversized queue, C306's `version_tuple` and the store side of C311 and C312. C329
cannot be run: the hint line is not built.

## Statement to code

| Requirement | Code |
|---|---|
| R7 UTF-8, BOM, limits, characters, final LF | `rp:228-253`; limits `rf:73-74`; categories `rf:81` |
| R7 cut at 4096, `…`; longer where the columns leave no room | `rf:75-76`, `:631-642` (`room` is 0 at the least, `:640`) |
| R7 over a limit: nothing written | `rf:745-749`, `:804-812`; `cli.py:527-533` |
| R7 no normalisation | text comparisons `rp:452-458`, `:477-480`; ID lookup `rp:335` |
| R8 line 1, trailing spaces | `rp:62`, `:256-260`; `rf:613`, `:719-720` |
| R8 not recorded | `cli.py:602-607`; `decide.py:123-125`; `rp:950-951` |
| R8 line 2 | `rf:614-615`; skipped `rp:355-356` |
| R8 `version_tuple` NULL | `staging.py:1113-1116`; #46 is `decide.py:635` |
| R9 row ID, lengthening | `rf:66`, `:702-710`; `row_revisions` `rf:831-834` |
| R9 forms | `rp:65-68`; numbering `rf:599-603` |
| R9 unknown, pasted, proposed again | `rp:333-346` |
| R9 not listed, exit 3 | `rp:340-342`; `decide.py:136` |
| R9 twice, parents | `rp:365-367`, `:386-399` |
| R9 omitted and proposed again | `rp:961-964` |
| R10 layout | `rf:606-628`, `:637`; order `rf:721`, `:564` |
| R10 amounts | `rf:465-471` |
| R10 separators, comments, blanks | `rp:69`, `:355-359`; one-space join `rp:304`, `:328-330` |
| R10 a part of a user's split | `rp:93`, `:528-539` |
| R10 date | `rp:478-479` |
| R10 `(split)` and posting lines | `rp:483-489`, `:554-560` |
| R11 escaping | `rf:451-458`; comments `rf:491`, `:493-496`, `:505`, `:509-512`, `:568`. White space beyond R7 is exactly category Zs: checked over every code point |
| R11 no `a` | `rf:308-317`, `:332-337` |
| R11 staged account | `rp:441-459`, `:492-494`, `:577-604` |
| R11 `.0` | `rp:517-525` |
| R11 user's split read as text | `rp:495`, `:506-514`, `:542-574` |
| R11 `(split)`, fixed columns | `rp:481-499` |
| R11 source account: typed, at any status; proposed, at `a` only | `rp:462-468`, `:500-502`, `:570`, `:598-599` |
| R11 equity, a user's split only | `rp:568-569` |
| R11 open, currency: only where `a` creates | `rp:824-849`, `:895-896` |
| R12 order | `rf:486-532`; candidate line `rf:565-570` |
| R12 staging holds one kNN account | `rf:759-766` |
| R12 hint | the issue's decision, 0002 §7; today `rf:500-504` |
| R13 codes | `cli.py:510-543`, `:546-594` |
| R13 order | framing and header `rp:228-260`; lines and parents `rp:349-399`; a row `rp:864-916`; all `rp:941-985` |
| R13 messages | `rp:96-116`; `rf:790-812`; notes `decide.py:549-556` |
| R13 a failed standard output leaves the review recorded | `cli.py:539-540`, `:854-884`; part of the file already out, `:887-899` |

## Case to test

`TD` = `tests/test_decide.py`, `TR` = `tests/test_review_file.py`. "Partly" and "no test"
are the follow-up list.

| Case | Test |
|---|---|
| C300 | TD:1450 |
| C301 | no test |
| C302 | TD:1611 |
| C303 | TD:1628; the long comment line: no test |
| C304 | TD:711 (no header, not recorded); the malformed headers and the empty file: no test |
| C305 | no test |
| C306 | TR:190, TR:1016 |
| C307 | TD:391 |
| C308 | TR:201; reading it back: no test |
| C309 | TD:1450, TD:632; a longer ending of a listed ID: no test |
| C310 | TD:632 |
| C311 | TD:711 |
| C312 | TD:729 |
| C313 | TR:190; no description: no test |
| C314 | no test |
| C315 | no test |
| C316 | TD:1450 (no-break space); `#` after a space: no test |
| C317 | TD:632 (another amount or currency); other spellings: no test |
| C318 | TD:1486, TD:1547 (partly) |
| C319 | TD:1593, TR:918, TR:1135 |
| C320 | TD:1450 (Greek omicron); at `?`, TD:632 with a misspelt account; at `s` and `x`: no test |
| C321 | TR:918 (partly); the space, the `knn:` comment and the name's spaces: no test |
| C322 | TR:264 |
| C323 | TD:900 |
| C324 | TD:900 (as proposed); with amounts changed: no test |
| C325 | TD:632 (partly) |
| C326 | TR:638 (partly) |
| C327 | TR:638, TR:840, each one of the two notes |
| C328 | no test |
| C329 | none possible until D3 (#41) |
| C330 | no test |
| C331 | `World.refused`, TD:197, for the refusals tested |
| C332 | no test |
| C333 | TR:1111, TR:1194, TR:1206 |
| C334 | no test |
| C335 | TD:565 (the ordinary row, at `a`), TD:1547 (both parts of a user's split, at `a`); at `?`, `s` and `x`, over a proposed part, and the proposed source account: no test |
| C336 | TD:616 (a posting line without `(split)`), TD:1547 (`.2` as `.3`), TD:612 (a proposed split); the rest: no test |
| C337 | TR:1241 (nothing written); part of the file written: no test |

## Judgement calls for sign-off

- **R13 fixes an order of checks**, as built. Without it, "the first error" does not say
  whether a file with two faults is exit 3 or 5. It is normative text the brief did not
  spell out; the carry-forward asked for it.
- **Question 38** is new. `ch5` and `.oss-scanner/threat_model.md:577-578` said without
  exception that an untouched column is the staged account. The code differs for a user's
  split, and fails closed. I left the threat model alone, as the brief says.
- **White space in echoed text:** `ch5:1460-1461` was narrower than the code (accounts and
  currencies in comments are escaped too). R11 states the code.
- **R12's fixed trade line** has free wording. No source fixes it.
- **C302's name, 9000 characters:** the cut may give 4095 bytes, since no character is
  split; hence "at most".
- `rp:7` says "R1 to R6 name its requirements". That is code, so out of scope; follow-up.
- My edit scripts were in the sandbox's `$TMPDIR`, not in the worktree.

## E7

Made by this script, run from the repository root with `python3 -`; its output was compared
with the block in `v1` character by character.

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
