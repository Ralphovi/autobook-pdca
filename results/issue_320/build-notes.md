# Build notes: issue 320, `propose` searches and correlates (attempt 4)

Base: `main` with `pdca-integrate: issue_318` and `issue_319` (`8a1972c`); both siblings are
present. Line numbers are for the patched tree. Nothing was pushed and no PR was opened.

**This attempt changes no production code.** Round 3 found the shipped code right and asked
for two missing tests. I added both, looked for every other gap of that kind, and corrected
two documents that described a known limit too narrowly (item 1 below).

## Decide at sign-off

The brief marks this NEEDS-HUMAN: `match_existing` with claims per account, and "a transfer
is booked once", are hard rules. Most important first.

1. **The second side of a transfer can still be proposed as a new booking when the first
   side is already in the ledger.** The driver deferred this finding to you, so the code is
   unchanged.
   - When: A's line matched an entry that the search for B's line does not find, because it
     is booked to an expense account or dated more than five days from B's line. If a rule
     books B's line to A, it is then a `create`, and A moves twice. The same happens once a
     line of A that was approved to an expense account is `applied`.
   - The date case was not known before. The user booked 100.00 from A to B on 1 January, A's
     line is dated the 4th and B's the 8th: A's line matches, and B's is a `create` to A.
     Attempt 3's documents named only the expense case; ch.5 `:965-971` and
     `.oss-scanner/threat_model.md:648-652` now name both cases.
   - **One line would hold the matched cases:** `or row.matched` instead of
     `and not row.matched` at `disposition.py:493`. In a scratch copy, B's line became
     "pending transfer" in both cases. The only test that failed was the one that pins
     today's behaviour (`tests/test_propose_correlate.py:1016`),
     and 1,000 of the random scenarios below broke neither of their rules.
   - The price: take two equal transfers within five days, the first booked by hand. Both
     sides of the second then wait until the user marks one `a`; today one of them is
     proposed. Attempt 3's notes put this price too low.
   - The `applied` case also needs `applied` rows read into the pairing. I did not size
     that. No writer exists yet (#38), so it cannot happen today.
2. **An approved row counts as booked** (`disposition.py:427-496`). The brief does not ask
   for this; round 1's review does. Both rules apply only to pending rows the pairing may
   decide:
   - An approved row's reservations stand even where the pairing queues it.
   - A pending row is "pending transfer" if an approved row reserves its line, or if it
     would itself reserve an approved row's line, whatever account that one is approved to.
   - Cost: a real transfer can be held because an unrelated approved line of the same amount
     lies within five days. The user can still mark it `a`.
3. **A line the search queued without a proposal keeps the search's reason**
   (`disposition.py:263`). The brief's *Pair* step reads as if only a row queued *with* a
   proposal were ineligible; its *Search* step says the reason is kept. Round 1's review
   asked for the second reading.
4. **Search time grows with the square of the pending lines** (round 2's security note:
   4000 matched lines took 6.4 s). The cause is in `correlator.py`, which is out of scope
   here beyond its docstring. It suits a follow-up issue.

## What round 3 asked, and the test for each

| Finding | Test in `tests/test_propose_correlate.py` |
|---|---|
| A chosen or rebound match keeps its claim against a later line of the same source | `:574`, with approved, applied, unverified, skipped and rejected rows beside them |
| The source-account half of the currency check for an approved row | `:1165` |

I made both of round 3's changes again, one at a time. Each now fails a test.

## What else the tests missed

Each round had found one more untested input, so I looked for the rest instead of waiting
for the next one. I broke the changed code in about 8,000 ways, one at a time: conditions,
arguments, names, constants, and 80 faults written by hand. That, and a second reading of the
brief, gave these gaps, each now tested:

| Test | What no test checked before |
|---|---|
| `:986` | An approved line does not change why another line is held. With the fault, "ambiguous match" became "pending transfer" |
| `:1071` | A row that waits for an approved line holds up no other row, whatever account that line is booked to |
| `:481` | Search and reservation use the line's own currency and window, here USD |
| `:380` | Two equal lines are searched together, and the earlier one gets the only entry |
| `:595` | A create typed over a match is approved and frees the entry |
| `:1122` | A transfer into a source that left the configuration still reserves its line |
| `:1256` | The ledger is not asked when no row needs it, so one that cannot be searched refuses no such run |
| `:341` | The comment on a match comes directly after the `queued:` line, as the brief asks |

Every `propose` call in the module now also checks two rules (`:165`). No row that is
decided changes, which criterion 5 asks "in every case here". And no movement is proposed that
another row is to book.

**Random scenarios.** 4,000 random sets of statements, entries, approvals and configuration
changes ran through the real command. In every one:

- no row was a `create` for a movement that another row is to book, no decided row changed,
  and a second run changed nothing;
- by separate code that reads the ledger's entries, no line was a `create` while an entry
  that fits it was free, and no entry was claimed twice.

The scenarios hold no bookmark and no kNN, and neither check looks for item 1 above.

**48 of the faults in `disposition.py` and `staging.py` still survive, and none changes a
result.** Each gave the shipped code's results in 300 random scenarios. (Four more only made
the run hang until its timeout, which I count as caught.) Most are one of these:

- `queued` at `disposition.py:401` and `:422`: every row queued with a proposal is already
  held, unmapped or of other currencies. I kept it because the brief names the condition.
- `if behind` at `:455` always true: pairing again without a change gives the same result.
- `approved` for `standing` at `:451`, or the reverse: the pairing already queues such a line
  with its own reason, which comes first.
- Rows of another status added to the pairing's input: they are read as matched.
- The number of `CLASSIFIER_VERSION`, a type alias, and conversions such as `list(rows)`.

Seven more survive elsewhere: six in lines this patch only passes through (`cli.py:366`,
`:630`, `review_file.py:778`), and one that changes the wording of the message at
`cli.py:110`. The scripts for all this were scratch files in the ignored `.nox/`; none is in
the patch.

## Documents corrected

- The limit in item 1: ch.5 `:965-971` and `.oss-scanner/threat_model.md:648-652`.

## Places I read the brief one way

The first three are unchanged from attempt 3:

- **Trade lines are not eligible for pairing**, or a reservation could replace their
  "no-clearing-account" reason, against criterion 6.
- **"Counterpart not bookable" (criterion 7)** can reach only an eligible counterpart. A line
  that itself posts into the account with several currencies keeps its own reason.
- **Claims leave out all open rows**, not only the searched ones (`:326`), so an entry a new
  trade rule releases is free in the same run.
- **A line with no match goes on to classification**, as the brief settles. `AGENTS.md:294`
  still says an absent match is queued. The brief does not list that file, so I left it; the
  sentence needs correcting.

## What the patch changes

- `src/autobook/pipeline/disposition.py`: `:174` the four steps; `:326` search; `:367`, `:383`
  rows for the pairing; `:427` pairing; `:499` screen, pending rows only; `:539` the request;
  `:98` `CLASSIFIER_VERSION` 1 to 2. The request leaves out configured spellings such as
  `"X."`, which the configuration accepts and `ExistingRequest` refuses.
- `src/autobook/cli.py`: `:318` `_read_ledger` also returns the reading; `:352` `_existing`
  turns `Inexact`, `Rounded` and `TypeError` into exit 2 with the fixed text at `:109`; `:540`
  binds it.
- `src/autobook/staging.py`: `:404`, `:1270-1300` the two match columns, compared and written;
  `:927` `ids_with_status`; `:386` the queue carries `matched_entry`.
- `src/autobook/pipeline/review_file.py`: `:92`, `:239`, `:516`, `:797` the fixed comment,
  interim until #299.
- `src/autobook/pipeline/correlator.py:11`: docstring only.
- Documents: ch.5 (correlator, Disposition, review, staging, `propose`), ch.9 `:49`, and the
  threat model.
- `tests/test_propose_classify.py:930`: a sibling test expected a `search` match with no
  ledger entry behind it to survive; it is now dropped and searched again.

Private names of `correlator` and `contracts._CURRENCY` are used, because making them public
would mean non-docstring edits to `correlator.py`.

**Ruled out in attempt 2:** a loop that re-pairs until nothing changes. Which rows are behind
an approved one depends on the rows alone, so one more pairing is enough.

## Refuting the test

**(a) Genuine red?** Yes. `run-verify.sh` reverted the production hunks: **83 of 247
failed**, with no import errors, and all 247 pass with the fix. The rest are the sibling
module's tests and cases asserting that something does *not* happen, which the old code also
satisfies. The faults above are the evidence that those bind too.

**(b) Production path?** Yes. Every case runs `cli.main` on synthetic OFX with the real reader
and store, and reads staging back with SQL. `Reading.existing` is patched in three tests: to
raise, for criterion 14, and to record what it was asked before it answers as usual. `applied`,
`unverified`, `skipped`, `rejected`, `chosen`, `rebound` and one approved match are set with
SQL, because no command writes them yet or the case is not about the command that does.

**(c) Fixture includes the fault?** Yes. The hand-booked and second entries, the entry in the
account without statements, the approved expense line, the chosen match and the edited amount
are all really in the ledger or in staging.

## Gates

- `engine/nox.sh gate` on the final tree: fmt, lint, types, test-3.14 (3854 passed,
  15 deselected), licences, typos and docs all succeeded. It needed PyPI.
- `run-verify.sh` ran against a copy of the patch and of the dependency stamp in the
  worktree's ignored `.nox/`, with `PDCA_PIP=false`, because the instance `.venv` is
  read-only to Do.
- The patch applies to `8a1972c`, with no whitespace errors.
- Commit hooks: gitleaks finds nothing in any file the patch touches, and none is
  machine-local. The version here is 8.21.2; the hook pins 8.30.1.
- Not run: `check-testenv-collect.sh` (Docker). No dependency changed.

## Not done, by the brief

FX-leg gate (#128), trade screens (#127), payment providers (#233), candidate lines (#299),
non-pending rows (#279), writer (#38), search of typed-over accounts (#317).
