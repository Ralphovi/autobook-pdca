# Build notes — issue 196 / review-file-spec-base-grammar

Docs only. Base `3e75efa`. `rf` = `src/autobook/pipeline/review_file.py`, `rp` =
`src/autobook/pipeline/review_parser.py`, `v1` = `docs/design/specs/review-file/v1.md`,
`ch5` = `docs/design/architecture/05-building-block-view.md`. Line numbers of code and
tests are on the base; `v1` line numbers are in the patched tree.

## What changed

- `v1`: title, *Motivation*, *Scope*, *Conventions*; R7–R13 (`v1:1326`–`1715`);
  *Versioning*; *Conformance*; E7 (`v1:2135`); C300–C333 (`v1:2373`–`2406`); question 5's
  reason; questions 37–44 under their own lead-in (`v1:2778`); link definitions. R1–R6 and
  every old case are byte-identical to the base (diffed).
- `ch5:1432-1463` and `:1543-1555` replaced with a pointer. `:1412` "(below)" became
  "(R11)". `:1775` names R7. The account-column bullet has a clause for the one exception
  R11 names.
- `docs/design/specs/README.md:20`: link text.

## Carry-forward of iteration 1

| Finding | Where it is now |
|---|---|
| Validator results of criterion 7 missing | Below. All exit 0. No gate runs them, so they are my runs |
| Edited split amounts: accounts are read as text | R11, *Reading an account back*; C324; question 38; ch.5 bullet |
| `(split)` typed over an ordinary row | R11, *Typing over an account*; C318 |
| kNN order | R12: the order given, never sorted (`rf:492-498`); the tier ranks best first (`classifier.py:439`); C328 |
| Refusal precedence | R13's six steps; C332. The Left-open bullet on `decide`'s order gained one sentence, so the two do not contradict |
| Model backend left out | R12, last bullet of the hint, with links to AGENTS.md |
| Length of the hint line | Question 43, no answer chosen |

I built from the brief, not from the earlier patch. The 7 deferred findings are not
addressed.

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

The first gate run failed in `types`, `test` and `licences` because the sandbox blocked
pypi.org. The run in the table had pypi.org and files.pythonhosted.org allowed.
`gitleaks` over the three files found nothing. The hook itself was not run (no commit).

## The three questions

There is no test file: the brief names none, and C4-verify will report UNVERIFIABLE (77).

- **(a) Genuine red?** Yes for criteria 1, 5 and 6: the greps are red on the base, above.
  No command can judge criteria 2 and 3.
- **(b) Production path?** Yes for what was run: a one-off script called
  `write_review_file`, `may_premark` and `parse_review_file` themselves. It checked C300 to
  C328, C330 and C332. It is not a shipped test, and it used facts built by hand, not
  a staging store.
- **(c) Fixture includes the fault?** Yes: each refusal case was made by putting its fault
  into E7 and reading the exit class, line and reason.

Not run by the script: C303's oversized queue, C306's `version_tuple`, C311's and C312's
store side, C331's byte-identity and C333 (all but C331 have tests, below). C329 cannot be
run: the hint line is not built.

## Statement to code

| Requirement | Code |
|---|---|
| R7 UTF-8, BOM, limits, characters, final LF | `rp:228-253`; limits `rf:73-74`; categories `rf:81` |
| R7 cut at 4096, `…` | `rf:75-76`, `:631-642` |
| R7 over a limit: nothing written | `rf:745-749`, `:804-812`; `cli.py:527-533` |
| R7 no normalisation | text comparisons `rp:452-458`, `:477-480`; ID lookup `rp:335` |
| R8 line 1, trailing spaces | `rp:62`, `:256-260`; `rf:613`, `:719-720` |
| R8 not recorded | `cli.py:602-607`; `decide.py:123-125`; `rp:950-951` |
| R8 line 2 | `rf:614-615`; skipped `rp:355-356` |
| R8 `version_tuple` NULL | `staging.py:1113-1116`; #46 is `decide.py:635` |
| R9 row ID, lengthening | `rf:66`, `:702-710`; `row_revisions` `rf:831-834` |
| R9 forms | `rp:65-68`; numbering `rf:599-603` |
| R9 unknown, pasted, proposed again | `rp:333-346` |
| R9 twice, parents | `rp:365-367`, `:386-399` |
| R9 omitted and proposed again | `rp:961-964` |
| R10 layout | `rf:606-628`, `:637`; order `rf:721`, `:564` |
| R10 amounts | `rf:465-471` |
| R10 separators, comments, blanks | `rp:69`, `:355-359`; one-space join `rp:304`, `:328-330` |
| R10 a part of a user's split | `rp:93`, `:528-539` |
| R11 escaping | `rf:451-458`; comments `rf:491`, `:493-496`, `:505`, `:509-512`, `:568`. White space beyond R7 is exactly category Zs: checked over every code point |
| R11 no `a` | `rf:308-317`, `:332-337` |
| R11 staged account | `rp:441-459`, `:492-494`, `:577-604` |
| R11 `.0` | `rp:517-525` |
| R11 user's split read as text | `rp:495`, `:506-514`, `:542-574` |
| R11 `(split)`, fixed columns | `rp:481-499` |
| R12 order | `rf:486-532`; candidate line `rf:565-570` |
| R12 staging holds one kNN account | `rf:759-766` |
| R12 hint | the issue's decision, 0002 §7; today `rf:500-504` |
| R13 codes | `cli.py:510-543`, `:546-594` |
| R13 order | framing and header `rp:228-260`; lines and parents `rp:349-399`; a row `rp:864-916`; all `rp:941-985` |
| R13 messages | `rp:96-116`; `rf:790-812`; notes `decide.py:549-556` |
| R13 a failed standard output leaves the review recorded | `cli.py:539-540`, `:872-880` |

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
| C320 | TD:1450; at `?`, TD:632 with a misspelt account; at `s` and `x`: no test |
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
