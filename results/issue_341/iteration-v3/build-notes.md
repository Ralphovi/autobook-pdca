# Build notes: issue_341, review-file-spec-open-rules (iteration 3)

`patch.diff` changes docs only: `v1`, `rec` and chapter 5. There is no test file, as the
brief says. Base: `359bf05`. The brief's line numbers are for `b78e296`; the quoted text
matched. `v1` has G1 "withdrawn" and `rec` has R6, so the brief's stop condition does not
apply.

`v1` is `docs/design/specs/review-file/v1.md`. Line numbers are those of the base unless
marked "new".

## What this iteration changed

I started from `iteration-v2/patch.diff`, since the carry-forward block cites its lines.
**I also read more than the role's "brief only":** that iteration's `build-notes.md`,
`check-review.md` and `check-advisory-adversary.md`, and `deferred-findings.json`. The
first two reports gave me the full text of the findings the brief quotes. I built nothing
for the deferred findings; they stay with the human.

| Finding | Fix (new `v1` lines) |
|---|---|
| Step 6 promised exit 5 for every parse failure with a stale tuple | R4, *Order of the checks* (`:764`): the exit code is that of step 5, so 5 for a parse error and 3 for a current-review refusal |
| An `out_of_scope` new proposal barred the reapproval | *The stored destination* (`:1288`): the row is a no-create row only where the gate holds the **booked** postings back. Pointers in *Conventions* and R6; new case C252 (`:2954`), both ways |
| Nothing said which postings the destination searches use | Same section: the booked ones. Pointer in R2 (`:475`). C248 (`:2950`) now has an entry V in the other account and checks its line and `shown` |
| Method and queue-reason comments named the new proposal | Same section and R12 (`:2120`): neither is written above an `unverified` create. C248 checks it |

The three findings on the stored destination had one cause: the rule listed single things
that follow the booked postings. It now says so of everything the specification reads from
a row's proposed postings, and the list only spells that out.

## Read these at sign-off (choices the brief did not spell out)

1. **No method and no queue reason above any `unverified` create** (question 66, `:3340`).
   `rec` R5 speaks only of the destination and the gate results. Staging keeps the method
   and reason of the latest proposal only, so the booked one's cannot be shown once the row
   was proposed again. The price: the review does not say how the row was first proposed.
2. **The comment of a fixed trade line** stands above such a row only where it is booked to
   a clearing account. Otherwise it would call an expense account a clearing account.
3. **The gate excluding the booked postings gives a no-create offer**, whether a rule or a
   guess once proposed them. `a` then exits 5 (C252). `rec` R5 says that such a row cannot
   pass and is ended with `--reject`.
4. **Step 6 differs from the brief's sentence** "a file with a parse error and a stale tuple
   exits 5". It still holds for a parse error; the new wording adds the exit 3 refusals.
5. **L4 refuses more than criterion 1 says** (from iteration 2, still open in the deferred
   findings): a line whose identity no longer resolves in the ledger also counts as holding
   a possible entry (C251, question 52). Without it, `u` in an older review could judge the
   row's own entry. The price: a `u` on an unrelated entry edited since also exits 5, and
   the user takes a new review.
6. **"v1 fixes no more about its place"** (criterion 4) follows one more sentence: the
   ledger is read under the writer lock. That restates `0005` §10.6.
7. **R11** (`v1:1996-1998`) called an account left as written "the staged account". On an
   `unverified` create it is now the booked one.
8. **Two example wordings in R12** (`v1:2088`) differed from the code and are corrected. The
   cases C329 and C330 (`v1:2899-2900`) held the example hint line, so both changed.
9. **Left stale on purpose.** Question 57, and the paragraph on it in question 58, still say
   "for a follow-up before #299", which is built. The brief gives both to #342.

New numbers in the whole patch: cases C248 to C252, questions 62 to 66.

## Changes by criterion

| # | Base lines | What |
|---|---|---|
| 1 | `v1:894-922`, `:1449-1452`, `:2828-2829`, `:3239` | L4 and its covered-lines paragraph, R5's sentence, C195, C196, question 52 |
| 2 | `v1:818`, after `:1254`, `:1996-1998` | The stored destination; C248, C252, question 66 |
| 3 | `v1:2093-2117`, `:3163`, questions 44 to 49 | The hint's form is free; the length hazard stays in R12 |
| 4 | `v1:758-772`, `:2150`, `:3465` | Seven steps; the *Left open* item is gone; C249 (#38), C250 (#46) |
| 5 | next table | Build status, and questions 62 to 65 |
| 6 | `docs/design/specs/recovery/v1.md:2068-2074` | The note only; no rule changes |
| 7 | `docs/design/architecture/05-building-block-view.md:2017`, `:2180-2198` | Question numbers; *What `decide` does not do yet* |

## Criterion 5: corrected sentences and the code

`decide.py` and `review_file.py` are in `src/autobook/pipeline/`; `staging.py` and `cli.py`
in `src/autobook/`.

| `v1` (base) | Said | Code |
|---|---|---|
| 1084-1085 | `decide` lacks G3's exception | `decide.py:311`, used at `:495`, `:889` |
| 1853 | "no review shows that entry yet" | `review_file.py:1321`, `:742` |
| 2064-2065 | method and queue reason only | `review_file.py:632`, `:843` |
| 2080 | offered match "is not written yet" | `review_file.py:124`, `:632`, `:685` |
| 2251-2254 | no candidate line, no FX gate result | `review_file.py:1321`, `:1141`, `:843`, called at `:1417` |
| question 41 | no comment but two | as above. Still behind: `staging.py:1658` lists `pending` rows that are not `out_of_scope` |
| question 43 | "reads no chart of accounts" | `review_file.py:1293` reads it; `:864`, the account column, does not |
| question 58 | exception, comment and ledger read missing | `decide.py:311`, `review_file.py:632`, `:1321` |

The table is iteration 2's; I checked its code lines again. I listed the grep's remaining
matches in the new text again, but took over iteration 2's reading that they are still true.

The four new notes: question 62, every `u` refused (`decide.py:1011-1013`, #127); 63,
`pending` rows only (`staging.py:1658`) and staging's proposal used for everything
(`decide.py:385-396`), #38; 64, no writer lock and no journal refusal (#38; `cli.py:671`);
65, no version gate, its marker before the parse (`decide.py:1005`, #46).

## Ruled out

- Exempting only an `out_of_scope` row from R6's abort on `a`: one sentence, but the review
  would still record a no-create offer and comment on a row that can be reapproved.
- Dropping the comments only where the row was proposed again: `review-file` would need a
  record of that, which staging does not have.
- Copying R6's table into L4: the brief forbids it.

## Checks run

- `engine/nox.sh gate` on the final text: exit 0, 4676 passed, 15 deselected. All sessions
  passed: fmt, lint, types, test, licences, typos, docs.
- `gitleaks stdin` over the three changed files: no leaks. That is the scanner of the
  target's commit hook, run by hand; the hook itself did not run. The other hook only
  forbids file names that the patch does not touch.
- By search, base to patched: "L4 is revised with" 1 to 0, "must be answered before D3" 1 to
  0, "does not have the exception yet" 1 to 0. No case or question number occurs twice.

## Refuting the evidence

- **(a) Genuine red?** Only by search: the base holds the strings and the patch removes them.
  That shows removal, not that the new rules are right.
- **(b) Production path?** **No.** The patch changes no code, and no test runs the new cases.
  The 4676 passing tests say nothing about this text.
- **(c) Fixture includes the fault?** There is no fixture. In the case text, the failing
  element is present: C195 has the changed file, C248 an entry only the wrong search finds
  and a differing gate result, C251 the review older than the edit, C252 the `out_of_scope`
  proposal.

So C4-verify should report UNVERIFIABLE, as the brief expects. To validate, read the brief's
checks (1) to (7) against the tables above.
