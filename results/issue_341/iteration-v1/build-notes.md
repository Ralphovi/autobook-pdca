# Build notes — issue_341, review-file-spec-open-rules

`patch.diff` changes docs only, in three files: `v1`, `rec` and chapter 5. There is no
test file, as the brief says. Built on the worktree's base `359bf05`. The brief's line
numbers are for `b78e296`; the quoted text matched. The preconditions hold: `v1` has G1
"withdrawn" and `rec` has R6.

`v1` below is `docs/design/specs/review-file/v1.md`. Its line numbers are those of the
base unless marked "new".

## Read these at sign-off (choices the brief did not spell out)

1. **A line holds a possible entry "where the loaded ledger holds one".** R6 speaks of
   entries of the ledger, and L4 needs to say what a *line* holds. As a result, a line
   whose shown entry has left the ledger since the review holds no possible entry, so `u`
   on it is accepted. The judgement then binds to a fingerprint that no entry has.
2. **R11 had to move with criterion 2** (`v1:1996-1998`). It said that an account column
   left as written is "the staged account". After `propose` has proposed the row again,
   that is the new proposal, so `a` "as shown" would exit 5. R11 now says that on an
   `unverified` create the staged account is the booked one.
3. **Two example wordings in R12's table differed from the code** (`v1:2088`). The
   paragraph holds "Today's wording", which the grep finds.
   - `this trade line cannot be created as shown` → `this row cannot be created as shown`
     (`src/autobook/pipeline/review_file.py:689`).
   - `to confirm the entry, remove its copy…` → `to confirm the entry of <ID>, remove its
     copy…` (`review_file.py:730`).
4. **C329 and C330 changed** (`v1:2899-2900`). Both held the example hint line, and C329
   required the old form. C330 now uses `#   doc 4711`, which the renderer writes today.
5. **New numbers:** cases C248 to C250, and questions 62 to 65 for the four notes. The
   notes start a new list after a short lead-in: placed directly after item 58, Markdown
   would render them as 59 to 62.
6. **Left stale on purpose.** Question 58's kept paragraph, and question 57, still say
   "for a follow-up before #299", although #299 is built. The brief says that the
   paragraph stays, and #342 owns question 57. #342 should fix the phrase.
7. Plan's two readings of ruling 2 are in R4 as the brief has them: only the version gate
   compares the tuple, and the place of exit 2 is left open.

## Changes by criterion

| # | Where | What |
|---|---|---|
| 1 | `v1:902-922` | L4 refuses only on a line with a possible entry and refers to `rec` R6. The covered-lines paragraph is revised |
| 1 | `v1:1452` | R5's sentence follows |
| 1 | `v1:2869` onward (C195, C196) | Files are named. C195 runs with `hand.bean` unchanged and changed. C196 exits 5 in all three files, in both variants |
| 1 | `v1:3240` onward (q52) | Says what is decided |
| 2 | `v1:818`, new paragraph after `v1:1254` | "The stored destination", and the case C248 |
| 3 | `v1:2093-2117` | The form is free; the length hazard stays; questions 44 to 49 are withdrawn |
| 4 | `v1:758-772` | Seven steps. `v1:2150` (R13) points to them. The *Left open* item (`v1:3465`) is gone. Cases C249 (#38) and C250 (#46) |
| 6 | `docs/design/specs/recovery/v1.md:2069-2074` | The note says L4 and R4 are revised. No rule changes |
| 7 | `05-building-block-view.md:2017`, `:2182-2198` | Names questions 38 to 43, 58 and 62 to 65; *What `decide` does not do yet* agrees |

## Criterion 5: sentences corrected, with the code that makes them false

Paths are under `src/autobook/`.

| `v1` (base) | Was | Code |
|---|---|---|
| 1084-1085 | `decide` lacks G3's exception | `pipeline/decide.py:311` (`_only_offered`), used at `:495`, `:889` |
| 1853 | "no review shows that entry yet" | `pipeline/review_file.py:1321` (`_with_entries`), `:742` (`_may_be`) |
| 2064 | R12: method and queue reason only | `review_file.py:632` (offered match), `:843` (FX gate) |
| 2080 | offered match's wording "is not written yet" | `review_file.py:124`, `:632`, `:685` |
| 2088 (examples) | two wordings, see 3 above | `review_file.py:689`, `:730` |
| 2251-2254 | no candidate line, no FX gate result | `review_file.py:1321`, `:1141`, `:843`, called at `:1417` |
| q41 | only method and queue reason; no offered match | as above. Still behind: `staging.py:1649` lists `pending` only, and `_from_staging` (`review_file.py:1098`) sets no `clearing_destination` |
| q43 | "reads no chart of accounts" | `review_file.py:1293` (`_confirming` reads it); `:864` (`_account_column` does not) |
| q58 | G3 without exception; candidate lines refused; no offered comment; ledger not read | `decide.py:311`, `:1017`, `:1021`; `review_file.py:632`, `:1321` |

These matches are still true and stay: no version gate (R8, `decide.py:1005`); `a` refused
on `match_held` (`pipeline/review_parser.py:969`); no command proposes a previous split; kNN
keeps one candidate; questions 39, 40 and 42; `propose` passes over a `chosen` match
(`staging.py:961`); question 57's "today"; question 58's trade-line paragraph. The other
matches are spec or case prose, not claims about the code.

## The four notes (criteria 1, 2 and 4)

- q62: every `u` is refused, `decide.py:1011-1013` (#127).
- q63: `review-file` lists `pending` only, `staging.py:1649-1661`; `decide` compares with
  staging's destination, `decide.py:385-401` (#38).
- q64: no writer lock and no journal refusal (#38).
- q65: no version gate, and its marker is before the parse, `decide.py:1005` (#46).

## Ruled out

- Copying R6's table into L4: the brief forbids it, and two copies could drift apart.
- Adding the four notes to question 58: the brief says 58 keeps only what is still behind
  from #299.

## Checks run

- `./engine/nox.sh gate` on the final tree: exit 0, 4676 passed, 15 deselected. It covers
  fmt, lint, types, test, licences, typos and docs.
- Red on base, green on the patch, by search in `v1`:

  | String | Base | Patched |
  |---|---|---|
  | "L4 is revised with" | 1 | 0 |
  | "must be answered before D3" | 1 | 0 |
  | "does not have the exception yet" | 1 | 0 |

  In `rec`, "text is to be revised" goes from 1 to 0.

## Refuting the evidence

- **(a) Genuine red?** Only by search: the base holds the strings and the patch removes
  them. That shows removal, not that the new rules are right. There is no test.
- **(b) Production path?** No. The patch changes no code, and the gate's 4676 tests do not
  test the new text. New cases C248 to C250 apply from #38 or #46 on and nothing runs them.
- **(c) Fixture includes the fault?** There is no fixture. In the case text, C195 includes
  the changed-file variant and C248 the row proposed again with another account.

So C4-verify should report UNVERIFIABLE, as the brief expects. To validate, read the
brief's checks 1 to 7 against the table above.
