# Build notes: issue_341, review-file-spec-open-rules (iteration 2)

`patch.diff` changes docs only: `v1`, `rec` and chapter 5. There is no test file, as the
brief says. Base: `359bf05`. The brief's line numbers are for `b78e296`; the quoted text
matched. `v1` has G1 "withdrawn" and `rec` has R6, so the brief's stop condition does not
apply.

`v1` is `docs/design/specs/review-file/v1.md`. Line numbers are those of the base unless
marked "new".

## What this iteration changed

I read `iteration-v1/patch.diff` and its `build-notes.md`, because the carry-forward block
cites line numbers of the patched text. I started from that patch and changed what the block
names. I did not read the check reports or `deferred-findings.json`: those 12 findings stay
with the human.

| Finding | Fix (new `v1` lines) |
|---|---|
| A ledger read must follow the writer lock | R4, *Order of the checks* (`:758`): the ledger is loaded after step 2, from `0005` §10.6 ("before they parse the review file, record any decision or read the ledger"). Step 2 now names its exit code, 4. Question 64 says that the code loads the ledger without a lock |
| The rendered destination governs also where the exchange never ran | *The stored destination* (`:1281`): it is that of the evidence's `postings` (`rec` R2, R5), never read from the ledger. The old text said the entry "has been written", which `rec` R6, *Never in the kept file*, contradicts |
| C248 has to tell the booked gate results from the new proposal's | C248 (`:2924`) now runs both ways: booked to an expense account and proposed to an account the gate queues, and the reverse. In each, the two results differ. It also covers the exchange that never ran |
| L4 accepted `u` on the row's own entry in an older review | L4 (`:908`): a line also counts as holding a possible entry where an identity in its `entries` no longer resolves. New case C251 (`:2927`); question 52 and `rec`'s note say so too |
| The decide table did not list C248 | Added to both rows: `unverified` with an edit, and `unverified` reapproval |

## Read these at sign-off (choices the brief did not spell out)

1. **The unresolved identity in L4 is v1's reading of R6.** R6's table rules out entries of
   the loaded ledger, so it says nothing of one that has left it. I count such an entry as
   possible. The narrower fix, refusing only the row's recorded identity, misses an entry
   edited twice: F becomes F', a review shows F', F' becomes F''. The price of the wide rule
   is that a `u` on an unrelated entry edited since the review also exits 5. The user takes a
   new review.
2. **"v1 fixes no more about its place"** (criterion 4) now follows one more sentence, on the
   ledger and the lock. That is 0005's rule, restated, and not a new choice.
3. **R11 moved with criterion 2** (`v1:1996-1998`). It called an account column left as
   written "the staged account", which is the new proposal after a second `propose`. It is now
   the booked one on an `unverified` create.
4. **Two example wordings in R12 differed from the code** (`v1:2088`) and are corrected
   (`src/autobook/pipeline/review_file.py:689`, `:730`).
5. **C329 and C330** (`v1:2899-2900`) held the example hint line, so both changed.
6. **New numbers:** cases C248 to C251, questions 62 to 65.
7. **Left stale on purpose.** Question 57, and the paragraph on it in question 58, still say
   "for a follow-up before #299", which is built. The brief gives both to #342.
8. Plan's two readings of ruling 2 are in R4 as the brief has them.

## Changes by criterion

| # | Base lines | What |
|---|---|---|
| 1 | `v1:894-922`, `:1449-1452`, `:2828-2829`, `:3239` | L4 and its covered-lines paragraph, R5's sentence, C195, C196, question 52 |
| 2 | `v1:818`, after `:1254`, `:1996-1998` | The stored destination; C248 |
| 3 | `v1:2093-2117`, `:3163`, questions 44 to 49 | The hint's form is free; the length hazard stays in R12 |
| 4 | `v1:758-772`, `:2150`, `:3465` | Seven steps; the *Left open* item is gone; C249 (#38), C250 (#46) |
| 5 | next table | Build status, and questions 62 to 65 |
| 6 | `docs/design/specs/recovery/v1.md:2068-2074` | The note only; no rule changes |
| 7 | `docs/design/architecture/05-building-block-view.md:2017`, `:2180-2198` | Question numbers; *What `decide` does not do yet* |

## Criterion 5: corrected sentences and the code

Paths are under `src/autobook/`.

| `v1` (base) | Said | Code |
|---|---|---|
| 1084-1085 | `decide` lacks G3's exception | `pipeline/decide.py:311`, used at `:495`, `:889` |
| 1853 | "no review shows that entry yet" | `pipeline/review_file.py:1321`, `:742` |
| 2064-2065 | method and queue reason only | `review_file.py:632`, `:843` |
| 2080 | offered match "is not written yet" | `review_file.py:124`, `:632`, `:685` |
| 2251-2254 | no candidate line, no FX gate result | `review_file.py:1321`, `:1141`, `:843`, called at `:1417` |
| question 41 | no comment but two | as above. Still behind: `staging.py:1658` lists `pending` rows that are not `out_of_scope` |
| question 43 | "reads no chart of accounts" | `review_file.py:1293` reads it; `:864`, the account column, does not |
| question 58 | exception, comment and ledger read missing | `decide.py:311`, `review_file.py:632`, `:1321` |

The other matches of the grep are still true, or are prose of a rule or a case.

The four new notes: question 62, every `u` refused (`decide.py:1011-1013`, #127); 63,
`pending` rows only (`staging.py:1658`) and staging's destination compared
(`decide.py:385-396`), #38; 64, no writer lock and no journal refusal (#38; the ledger is
loaded in `cli.py`, `_decide_handed`, before the store's transaction); 65, no version gate,
its marker before the parse (`decide.py:1005`, #46).

## Ruled out

- Copying R6's table into L4: the brief forbids it.
- Refusing `u` on every line again: it closes the older-review gap but undoes criterion 1.

## Checks run

- `engine/nox.sh gate` on the final tree: exit 0, 4676 passed, 15 deselected. All sessions
  passed: fmt, lint, types, test, licences, typos, docs. A first run failed in types, test
  and licences because the sandbox blocked PyPI; the rerun had that access.
- The target's pre-commit hooks (forbidden files, gitleaks) were **not** run. The patch
  touches three Markdown files.
- By search, base to patched: "L4 is revised with" 1 to 0, "must be answered before D3" 1 to
  0, "does not have the exception yet" 1 to 0; in `rec`, "to be revised" 1 to 0. No case
  number occurs twice.

## Refuting the evidence

- **(a) Genuine red?** Only by search: the base holds the strings and the patch removes them.
  That shows removal, not that the new rules are right.
- **(b) Production path?** **No.** The patch changes no code, and no test runs the new cases.
  The 4676 passing tests say nothing about this text.
- **(c) Fixture includes the fault?** There is no fixture. In the case text, the failing
  element is present: C195 has the changed file, C248 a proposal whose gate result differs,
  C251 the review older than the edit.

So C4-verify should report UNVERIFIABLE, as the brief expects. To validate, read the brief's
checks (1) to (7) against the tables above.
