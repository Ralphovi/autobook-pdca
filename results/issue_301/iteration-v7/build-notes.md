# Build notes: apply-in / apply-out specification (#301), attempt 7

The draft of attempt 6 stands. This attempt makes the five fixes of its sign-off. In one
place it goes further: what holds for a bookmark that the user has moved forward by hand
(point 1 below). Fix 1 needs that. Everything else that is new is listed in point 7.

A line number without a file name is one of `docs/design/specs/apply-in/v1.md`. `0005:`
is `docs/design/proposals/draft/0005-beancount-ledger.md`. Both are lines of the patched
tree (base `a3bbaf3`).

The patch has two files: the new specification (4690 lines) and its row in the index
(`docs/design/specs/README.md:22`). Against the draft of attempt 6, 745 lines are new and
143 are gone; 464 of the new ones are JSON of the examples. There is no test file, since
the brief names none.

**The gate is green here:** `engine/nox.sh gate`, exit 0, 8 sessions, 3289 tests, 230
links, none broken. The new file was known to git for that run (`git add -N`), as it is in
a commit. In Check, C4-ci will report `docs/design/specs/README.md:22` as a broken link
again, because the gate's tree does not track added files (eduralph/pdca-harness#1119).
The sign-off says to leave that alone, so nothing in the patch works around it.

## What each point of the sign-off led to

| Point | Change | Lines | 0005 |
|---|---|---|---|
| 1a. The bookmark confirms a statement in its currency | *Which statements complete*: A's bookmark in K confirms every open statement whose last covered day there it has passed. The third reason to strike out a balance and the closing sentences follow. W73, W74, `completed`, open question 30 | 946-950, 964-971, 644, 645, 1014, 4597-4610 | `0005:453-456`, `0005:2921-2923` |
| 1b. Such a balance is not asserted | New check W78 and paragraph *A balance on or before the bookmark*. W72 is for later dates only. `apply-out.balances` holds it as `already_reconciled`, with the `difference` and the `currency`. R12 clears the old assertion | 633, 824-835, 838, 643, 372-374, 487-489, 1037-1041, 1048-1051, 1173 | `0005:2937-2941` |
| 1c. A bookmark only where it is later | *A new bookmark*, `bookmarks` in R8 | 973-979, 1015 | `0005:2912-2915` |
| 1, the text to correct | "What an earlier batch asserted counts only through the bookmark it set". *Reads* of W72 to W74 had all they need already: `bookmarks`, `closing_balances`, `statements`, `coverage`, `lines`, `claims` | 969-971 | |
| 1, the example | C19: a statement in euros and pounds, the pounds reconciled to 31 July | from 4190 | |
| 2. A currency that is only on a line | Open question 29 says that it does not count for completion, that the statement can complete without a balance in it, and that no bookmark is written in it. The rule did not change | 4592-4596 | `0005:2113-2116` |
| 3. Counterparts in both directions | W23, the third bullet of *A lost entry*, *Possible counterparts*, open question 28 | 593, 785-796, 758-759, 4573-4583 | `0005:1483-1484`, `0005:1916-1917` |
| 4. Settlement evidence of a lost match | New field `other_rows.settlement_accounts` with its source; W23 uses it (first bullet); the #302 item keeps the evidence. Example C20 | 296, 304-311, 768-774, 4614-4622, C20 from 4336 | `0005:3602-3605`; `src/autobook/book/reader.py:1061-1072` |
| 5. C16 | The text under it, and two more cases. In the second only the batch's row shows the transfer; no screen has the entry. The third is the reverse direction, your case with the fee of 1.50 | 3523, 3650, 3752 | |

Kept as drafted, as the sign-off says: open question 13 (4489), open question 22 (4541), and
that a statement completes only when every currency of `statements.currencies` is confirmed
(952-954).

## Please look at these at sign-off

1. **Two rules for a bookmark that the user has moved forward by hand. Your list does not
   have them.** 0005 allows such a move ("one moved forward by hand is believed",
   `0005:2917-2918`). It is the only way for a staged line to be on or before the bookmark:
   Autobook deletes those lines when it sets one (`0005:2858-2862`), and stages none after
   that (`0005:2943-2944`).

   **The first rule: such a line stays applied (853-856).** By your point 1a the bookmark
   confirms the statement, but a statement completes only with every line applied. The draft
   calls a line applied only if its entry is dated after the bookmark. So a booked line
   under a moved bookmark would not be applied, and the statement would stay open for a
   currency that is reconciled.

   **The second rule: what the bookmark says has to hold (676-694, W69 in 640, 919-931).**
   Two conditions are new. Every line up to the bookmark is applied, and the two balances of
   the directive differ by the entries that it names in transit. Otherwise the reconciled
   period counts as changed, the rule you kept with open question 22. By the draft a writer
   would do two things wrong here. I found both by trying the case:
   - The user has booked a pending line by hand and moved the bookmark over both. The writer
     would still subtract the line, although 0005 counts "none before the bookmark"
     (`0005:2146`). The balance would be `failed`, and every batch of the account rolled
     back.
   - The same line, approved as a create, would be written **a second time**, since no search
     looks at entries up to the bookmark. Nothing would roll it back either: the balance of
     the reconciled day has changed by then, so W69 only defers.

   In `moved.py` I tried 7,200 combinations around such a bookmark; in 6,524 of them the
   movement is in the ledger already:

   | Rule | Booked twice (the user had it in one entry) | Of these, rolled back again | Booked rightly, but rolled back | Booked twice (the user had it in two entries) |
   |---|---|---|---|---|
   | the text | 0 | 0 | 0 | 676 |
   | the draft of attempt 6 | 1,462 | 220 | 120 | 676 |
   | only the condition on the lines | 120 | 100 | 24 | 676 |
   | only the condition on the two balances | 560 | 0 | 96 | 676 |

   No search can find a movement that the user booked in two entries, with or without a
   bookmark.

   **What it costs.** If a line up to the bookmark has an entry dated after it, the two
   balances of a true directive differ by that line. Later balances then wait until the user
   corrects the directive. In 7,584 random accounts with a moved bookmark, 269 statements
   wait for that, beside 18,331 that complete. In the other 22,416 accounts none does
   (`waits.py`). The condition on the lines costs nothing there. And 120 of the 676 in the
   last column were rolled back by the draft's failing balance. Now the balance waits, so
   the user notices them later.

   **If you do not want the second rule**, take out:
   - the second half of the second bullet and the third bullet (680-684), and the last reason
     after them (690-691);
   - the last two conditions of W69 (640), with `lines` and `claims` in its *Reads*, and
     `lines` in the *Reads* of W29 to W33 (599-603);
   - the paragraph and its two bullets at 919-931;
   - the end of open question 25, from "The same goes" (4558), and in *Not decided* "or an
     entry that a bookmark moved forward by hand has passed" (4634-4635).

   I tried this on a copy: the six rows and the paragraphs then say what they said in the
   draft of attempt 6, and the two faults are back.
2. **Fix 3 holds more rows than before.** In `lost.py`, 1,080 fewer wrong rows go on (7,372
   instead of 8,452), and 3,320 more rows wait that could go on (8,686 instead of 5,366).
   These are other payments, in the same days, from the account that the lost transfer moved.
   They wait only until the user has decided the `unverified` row. Open question 28 says so.
3. **The order of two statements where only a bookmark confirms** (open question 30, two
   choices of mine). A later **balance** still waits for a statement whose days the bookmark
   has passed: "but only if every earlier open statement" (`0005:2177-2179`). But where only
   the **bookmark** confirms a statement, it does not wait there for an earlier one, since no
   new bookmark is set. In 30,000 random accounts 445 statements completed before an earlier
   one, all of them under a bookmark moved by hand. The other choice would keep these open
   although their currency is reconciled, which is what you objected to.
4. **The difference is taken as it stands.** In C19 it is -20.00, and nothing is wrong: the
   user dated the payment on 14 July and the bank on the 17th. The writer could leave out
   what a later line explains, but the lines of a completed statement are gone. So the
   command can only report the number.
5. **What W23 still lets through.** 7,372 rows of `lost.py` go on and are wrong. None of them
   waited before the user's edit either, so this is 0005's own limit. The two lines are
   eight days apart (4,584); a line of the claiming account matches the entry after its
   amount was changed (1,312); or the user made a transfer of an entry that was none, and
   neither row shows it (1,476). In the last case step 7 defers the balance as
   `unevidenced`. The #302 item names the last two (4616-4618).
6. **W78 stands after W62**, where it runs. In number order it would push W63 to W77 on by
   one: 15 rows and 41 references, and your sign-off names W72 to W74. So R6 says that an ID
   is a name and gives no order (527).
7. **Small things beyond the five points:**
   - `balance.currency`. `difference` is an amount, and an amount needs its currency; the
     `unevidenced` postings have theirs. One table row, one value in each of the 28 balances.
   - C17: "where the user, **before the review**, has changed its narration or its date as
     well" (3972-3973). The adversary of attempt 6 noted that the sentence was wrong for an
     edit after the review: `match.hash` then differs, and the match is left out as
     `match_changed`.
   - The #274 item asks which proposals go with a completed statement in a currency that
     gets no new bookmark (4624-4627). 0005 ties the deletion to the **new** bookmark.
   - C20 as an example. You asked for the field, not for an example. But without it nothing in
     the document shows why the sums are not enough.

## What I checked, and how

**The throwaway script** (criterion 6; text and output below) reads the tables and the
examples from the specification itself. It checks that each block parses, that every key is
in the table of its object and that no field is missing. Beyond that it models R5 to R7 and
compares its result with every `apply-out`. It also fails if a part of a new rule can be
taken out without any case changing. Result: 78 checks, 149 fields in 27 tables, 48
documents, 0 problems.

**What the draft of attempt 6 would have done**, by the same script:

| Case | Attempt 6 | The text |
|---|---|---|
| C16, second case: the lost match was approved as income | queued by one rule only | queued by the same rule, now with an example |
| C16, third case: your transfer of 200.00 and the expense of 201.50 | `created`, so booked twice | queued |
| C19, a balance in pounds before the bookmark in pounds | `failed`, the batch rolled back | `already_reconciled`, -20.00, two statements complete |
| C19 with a balance of 31 July in pounds that agrees | a second bookmark of 31 July: the reader counts neither | no second one |
| C20, a purchase and its cancellation in one lost entry | `created` | queued |
| A bookmark moved forward over booked lines | `unevidenced`, the statement stays open | `asserted`, completes |
| A bookmark moved forward over a line booked by hand | `failed`, or the line `created` a second time | waits, or queued |

**Around a lost entry** (`lost.py`): a transfer with or without a fee, or no transfer, one
side `unverified`, edited by the user in every combination, and one more row in the batch.
New: a second world with a settlement account. 53,198 and 2,070 cases, of which 20,244 and
792 wait before the edit.

| Rule | Rows that the edit releases | Wrong rows that went on before the edit too | Rows that wait only since the edit and could go on |
|---|---|---|---|
| the text | 0 | 7,372 | 8,686 |
| the draft of attempt 6 | 396, all on the settlement account | 8,452 | 5,006 |
| only the batch's row can show the transfer | 0 | 8,452 | 5,366 |
| the same, or the amount booked in the other account | 0 | 8,184 | 5,366 |
| only the claiming row can show it | 0 | 9,132 | 8,686 |
| without the possible counterparts | 0 | 12,916 | 5,366 |
| settlement evidence by the sums | 396 | 7,372 | 8,326 |
| without the entry as it was booked | 6,866 | 8,546 | 4,604 |
| a matched entry only on the day of its line | 1,308 | 8,546 | 5,728 |
| without the entries that may be the lost one | 44 | 9,666 | 8,490 |
| these only in the claiming line's window | 32 | 7,976 | 8,606 |
| these not in the transfer screen | 0 | 7,520 | 8,586 |

Of the 396, half moved the settlement account by half a cent and half by two postings that
cancel out: the two ways in which the sums hide a movement.

**Two currencies, and a bookmark inside the period** (`two.py`, 30,000 random accounts). In
a quarter of them the user has moved the bookmark, over open statements and over lines that
he has booked by hand or not at all.

| Rule | Statements completed | Batches rolled back | New bookmarks not later than the current one | Statements left open although every line is booked and each currency is reconciled |
|---|---|---|---|---|
| the text | 57,300 | 0 | 0 | 0 |
| the draft of attempt 6 | 42,495 | 588 | 1,579 | 4,276 |
| such a balance asserted again | 56,998 | 180 | 2,667 | 0 |
| the bookmark confirms no statement | 45,285 | 0 | 0 | 4,743 |
| without the first rule of point 1: a line under a moved bookmark is not applied | 48,932 | 0 | 0 | 3,020 |
| without the second rule of point 1 | 57,106 | 321 | 0 | 0 |

By the text all 10,926 balances on or before a bookmark were `already_reconciled` with the
ledger's difference (1,436 not zero). No statement completed with a currency that nothing
confirms, and no new bookmark passed a line that is not booked. In every account the result
was that of a second, slower reading of the paragraph, which tries every set of balances.
If one currency were enough, 80,459 would complete, 16,747 of them with a currency that
nothing confirms.

**Random months** (`sim.py`): two accounts in one currency and a user who knows the truth.
No bookmark is moved by hand there. In 10,000 months with mistakes, month by month, the new
rules change nothing (`differ.py`).

| Months | The user | Rules | Statements completed | Months with a wrong completion | Months with a batch rolled back |
|---|---|---|---|---|---|
| 50,000 | no mistakes | the text's | 783,894 | 1 | 44 |
| 10,000 | no mistakes | a statement completes whatever days it covers | 156,586 | 3,881 | 6 |
| 10,000 | a mistake of any kind before 30 % of the runs | the text's | 142,196 | 685 | 176 (none on an account with a bookmark) |
| 10,000 | the same | those of attempt 6 | 142,196 | 685 | 176 |
| 10,000 | narration edits and early bookings by hand, 60 % | the text's | 156,188 | 3 | 8 |
| 10,000 | the same | only the bookmark's balance compared | 156,091 | 9 | 49 |
| 10,000 | no mistakes, one settlement account | the text's | 158,273 | 0 | 4 |
| 10,000 | mistakes 30 %, one settlement account | the text's | 143,260 | 674 | 73 |

The completed statements are a few more than in the notes of attempt 6 (783,841 there). I
corrected the simulation: a line up to a new bookmark goes also where only a longer
statement holds it (`0005:2858-2862`). The wrong completions are the ones described before:
a transfer recorded as in transit for which no line will come. That is 0005's rule for
counterpart postings, and `status` reports such a transfer (`0005:2935-2936`).

The model is my reading of the text and no production code. It finds contradictions between
the rules and the examples; it does not prove a writer right.

**Quotations.** `quotes.py` finds 106 of the 107 quotations of the prose and the tables word
by word in their source. The last one, "More than the unevidenced postings explain" (4507),
starts a sentence and differs by its capital letter.

## What I ruled out

- **New numbers for W63 to W77** (for 1): 15 rows and 41 references change. See point 6.
- **The new check inside W62 or W72** (for 1). Criterion 3 wants one row per check, and
  neither row says what `apply-out` then holds.
- **Leaving such a balance out of `closing_balances`** (for 1). The command cannot read the
  ledger, so it could not report the difference that 0005 asks for (`0005:2939-2941`).
- **`difference` in whole cents** (for 1). An amount that the user wrote need not be whole
  cents (`0005:2939` compares with the ledger as it is). `unevidenced.amount` is decimal
  text for the same reason.
- **Date order also where only the bookmark confirms** (for 1). It leaves the 445 statements
  of point 3 open.
- **For a line under a moved bookmark: subtract nothing** (for 1), as 0005 reads by its
  letter ("none before the bookmark"). Then a line that nobody has booked makes the balance
  fail instead. `moved.py` and the script have both cases. Waiting is right in both, and in
  30,000 accounts it lost no completion.
- **For the same: a new term in the expected balance** for what the directive's two balances
  differ by. It would let the 269 statements of point 1 complete. But it needs a changed
  definition of *outstanding*, one more term for entries after the bookmark, and one more
  reason to strike out a balance: about 10 changed lines in three rules, against two
  conditions in one rule that is there.
- **`other_rows.postings` with decimal amounts instead of a new field** (for 4). It would
  need a second posting object beside the one in whole cents, and two postings that cancel
  out would still be gone from the sums. The field is one table row and one value in each of
  the 8 objects.
- **All accounts that the entry moved, in `other_rows`** (for 4), instead of the settlement
  accounts only. Only W23's settlement evidence reads the field. #302 keeps all of them,
  since another account can become a settlement account later (309-311).
- **The amount booked in the other account as a further condition** (for 3). It lets 8,184
  wrong rows go on instead of 7,372, and your sign-off says that the amounts need not agree.

## For #37: fields the architecture rows do not name

New since attempt 6: `other_rows.settlement_accounts`; per balance of `apply-out` `currency`
and `difference`, and the result `already_reconciled`.

`docs/design/architecture/05-building-block-view.md:244` (`apply-in`) and `:246`
(`apply-out`) stay as they are; #37 updates both when it builds the contracts. They do not
name:

- **The first call** as such, with `main_file`, `owned_file`, `store_id`,
  `source_accounts` and `preimages` (R3).
- **`apply-in`:** `contract`, `version`, `batch`; `other_rows` (with
  `settlement_accounts`); `known_currencies`; `unrelated`; `accounts` with `kind`, `order`
  and `statement_currencies`. The row speaks of "closing-balance inputs"; these are `lines`
  (with `line_key`, `status`, `matched_entry`, `entry_date`), `statements` (with
  `currencies`, `line_keys`), `coverage` (with `from`, `to`, `periodless`),
  `closing_balances` and `bookmarks`.
- **Per row of `apply-in`:** `value_date`, `payee`, `proposed_postings`, `trade_line`,
  `bound_to_shown`, `was_applied`, `applied_entry`, `applied_hash`. The row names one
  "optional match hash"; it is `match.hash`, never `null` inside a `match`.
- **`apply-out`:** `contract`, `version`, `batch`, `operation_id`, `outcome`,
  `failed_check`, `completed`, `bookmarks`, `preimages`; per row `queue_reason` and
  `applied_hash`; per balance `currency`, `reason`, `difference` and `unevidenced`.
- **A word to change:** `:246` says of a row that "`applied` is reported only after the
  read-back". In the specification `applied` is an `outcome` of the batch, and a row is
  `created` or `matched` (R9).

**For #302.** What `autobook resolve` has to keep with an `unverified` row (4618-4622): the
fingerprint of a created entry; the sums of a matched one; and every account in which one of
its postings is not zero, in any currency and at any amount, also where they cancel out.
0005's list of what the journal holds (`0005:2235-2242`) names none of these, but the writer
has all of them before the exchange.

**For #274.** Which proposals go with a completed statement in a currency that gets no new
bookmark (4624-4627).

## Commit readiness

- `git apply --check --whitespace=error` on the clean base passes, and the result is
  identical to the tree I checked. No trailing whitespace.
- `gitleaks` on both files with the arguments of the project's hook: no leaks. `typos` and
  `lint_docs.py`: clean. The pre-commit hooks themselves were not run, because they fetch
  gitleaks from github.com.
- `git status --porcelain --untracked-files=all` shows the two files, and beside them the
  sandbox's own placeholders (`.claude/*`, `.mcp.json`), which are not in the patch.

## Red to green, and the three questions

On the base, `git cat-file -e HEAD:docs/design/specs/apply-in/v1.md` fails; with the patch
the file is there and the gate passes. C4-verify cannot verify a patch that changes `docs/`
only (exit 77), as the brief expects. So the answers below are about the throwaway script,
the only thing here that can go red.

- **(a) Genuine red? Yes.** I undid each change in a copy of the text and ran the script on
  the copy (`undo.py`). The first line is the text itself; each of the 30 undone changes
  gives at least one problem. "Round" is the attempt whose fix is undone:

  ~~~~text
  nothing undone: 0 problem(s)
  round 7: C16 books the other side of the transfer, in each of its three cases: 4 problem(s), first: C16 1: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'queued', 'the entry is
  round 7: C16's second case, where the batch's row shows no transfer either: 3 problem(s), first: C16 2: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'created', None)]
  round 7: C16's third case, where the claiming row shows no transfer either: 2 problem(s), first: C16 3: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMF', 'created', None)]
  round 7: C19 asserts the balance in pounds again: 3 problem(s), first: C19 1: a balance on or before the bookmark
  round 7: C19 does not say the difference: 2 problem(s), first: C19 1: difference
  round 7: C19 returns a second bookmark in pounds: 2 problem(s), first: C19 1: a new bookmark that is not later than the current one
  round 7: C19 completes no statement: 2 problem(s), first: a case of criterion 6 is missing
  round 7: C20 books the purchase: 2 problem(s), first: C20 1: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMS', 'queued', 'the entry is claimed by an unverified row')]
  round 7: C20 does not say that the entry moved the settlement account: 3 problem(s), first: a case of criterion 6 is missing
  round 7: no W78: 19 problem(s), first: W63: out of sequence
  round 7: W78 does not read the bookmarks: 1 problem(s), first: W78: does not read bookmarks
  round 7: W69 does not read the lines, on which it depends whether the user has moved the bookmark over one: 1 problem(s), first: W69: does not read lines
  round 7: nor does the search of W29: 1 problem(s), first: W29: does not read lines
  round 7: R8 has no `already_reconciled`: 2 problem(s), first: balance.result: bad value 'already_reconciled' for 'string: `asserted`, `failed` or `deferred`' / 'never'
  round 7: R8 has no `difference`: 48 problem(s), first: balance: missing set() extra {'difference'}
  round 7: R4 has no `settlement_accounts`: 16 problem(s), first: other_row: missing set() extra {'settlement_accounts'}
  round 6: C17 matches the lost entry to another line: 2 problem(s), first: C17 1: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMJ', 'queued', 'the entry is claimed by an unverified
  round 6: C17 creates over the lost entry: 2 problem(s), first: C17 1: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMJ', 'queued', 'the entry is claimed by an unverified row'), ('AB
  round 6: C18 completes both statements on the balance in euros alone: 4 problem(s), first: C18 2: completed without a bookmark in EUR
  round 6: C18 writes no bookmark in pounds: 2 problem(s), first: C18 1: completed without a bookmark in GBP
  round 6: W73 does not read `statements`, which has the currencies: 1 problem(s), first: W73: does not read statements
  round 6: W23 does not read the bookmarks, on which it depends whose entry it is: 2 problem(s), first: W23: does not read bookmarks
  round 5: W74 does not read coverage: 1 problem(s), first: W74: does not read coverage
  round 5: C15 completes the statement to 31 July too: 2 problem(s), first: C15 1: completed without a bookmark in EUR
  round 5: W23 does not read the proposed postings: 1 problem(s), first: W23: does not read rows.proposed_postings
  round 5: W06 only refuses: 1 problem(s), first: R11's conflicts: {'W06'}
  round 5: R11 does not list W06: 1 problem(s), first: R11's conflicts: {'W06'}
  round 5: C14: the first row is booked over the edited entry: 2 problem(s), first: C14 2: rows [('AB-01JZ8M3Q6T5W9X2C4V7B1N0PMA', 'queued', 'needs a match decision'), ('AB
  round 5: C13 with the entry on 10 June, as before: 1 problem(s), first: entry_date is not the ledger's: {'C4 2': None, 'C4 3': None, 'C13 1': '2026-07-01'}
  round 5: R10 without `ambiguous transfer`: 1 problem(s), first: R10 and R6 differ: {'ambiguous transfer'}
  ~~~~

  The script cannot read prose. So a wrong sentence in a paragraph shows only through the
  examples and through the model, which I wrote from that text.
- **(b) Production path? There is none yet.** The product is the document, and the script
  reads the document itself: its tables, its check table and its examples, no copy. The rules
  in the model are my reading of R5 to R7. The writer they describe is built in #37.
- **(c) Fixture includes the fault? Yes.** The ledgers behind the examples hold the faulty
  element: the transfer that was moved after its row became `unverified` (C16), the payment
  that the ledger and the bank date differently, with the bookmark past it (C19), and the
  settlement account without the deleted entry (C20). Every case of `lost.py` has the user's
  edit, and every case of `moved.py` the moved bookmark.

## What I read beside the brief

The sign-off says to keep the draft, and it is only in `iteration-v6/patch.diff`. From the
same directory I read `build-notes.md` (the scripts, the list for #37 and the line tables
come from there), the review, the two advisory reports and `check-gates.json`. In the target
tree: 0005, the review-file and entry-format specifications, `reader.py`, `contracts.py` and
`staging.py`.

Two things about the tools. One of my commands was denied: it printed the hook configuration
and `noxfile.py`, looked up some programs and searched the notes of attempt 6, all in one
line. I then read the files one by one. And the first gate run failed in `types`, `test` and
`licences`, only because the sandbox kept pip from the package index; with `pypi.org` and
`files.pythonhosted.org` allowed for the command it passed.

## Where each field comes from in 0005

149 fields in 27 tables, each found by a verbatim phrase. In the specification itself each
field has its source column and the sections are linked. New in this attempt:
`other_row.settlement_accounts`, `balance.currency` and `balance.difference`.

| Object | Field | 0005 |
|---|---|---|
| `first-call` | `main_file`, `owned_file` | `:313` |
| `first-call` | `store_id` | `:2625` |
| `first-call` | `source_accounts` | `:2909-2910` |
| `first-call` | `preimages` | `:1822-1823` |
| `preimage` | `path`, `sha256` | `:1822-1823`, `:2800` |
| `apply-in` | `contract`, `version` | `src/autobook/contracts.py:15-17`, the form of the existing contracts |
| `apply-in` | `batch` | `:2236`, `:2790` |
| `apply-in` | `rows` | `:1764` |
| `apply-in` | `other_rows` | `:1937` |
| `apply-in` | `lines` | `:2144-2145`, `:2149` |
| `apply-in` | `statements` | `:2177-2179` |
| `apply-in` | `coverage` | `:2082-2083` |
| `apply-in` | `closing_balances` | `:2023-2024` |
| `apply-in` | `bookmarks` | `:307` |
| `apply-in` | `accounts` | `:1934`, `:331` |
| `apply-in` | `clearing_accounts` | `:307` |
| `apply-in` | `known_currencies` | `:306` |
| `apply-in` | `holds` | `:1837-1838` |
| `apply-in` | `claims` | `:307` |
| `apply-in` | `unrelated` | `:2045` |
| `row` | `proposal_id`, `disposition`, `source_account`, `amount_cents`, `currency`, `date`, `narration`, `document_url` | `:307` |
| `row` | `payee` | `:4300` (open, #106) |
| `row` | `value_date` | `:1705` |
| `row` | `postings` | `:2714`, `:2718` |
| `row` | `proposed_postings` | `:1235` |
| `row` | `match` | `:307` |
| `row` | `trade_line` | `:3462-3463` |
| `row` | `clearing_account` | `:307` |
| `row` | `bound_to_shown` | `:1874-1875` |
| `row` | `shown` | `:307` |
| `row` | `gate` | `:307` |
| `row` | `was_applied` | `:1830-1831` |
| `row` | `applied_entry` | `:1826` |
| `row` | `applied_hash` | `:2731` |
| `posting` | `account`, `amount_cents`, `currency` | `:1973-1974`; for the entry of an `unverified` match `:2368-2369` |
| `match` | `mode` | `:307`, `:3657` |
| `match` | `identity` | `:307`, `:1858-1860` |
| `match` | `hash` | `:307`, `:1564` |
| `shown` | `exact`, `settlement`, `transfer` | `:2782-2783` |
| `screen` | `account`, `entries` | `:2781` |
| `shown_entry` | `identity`, `fingerprint`, `count` | `:1398` |
| `gate_leg` | `account`, `currency`, `result` | `:2778-2779` |
| `other_row` | `proposal_id`, `source_account`, `status`, `date`, `amount_cents`, `currency` | `:1938`, `:1941-1942` |
| `other_row` | `postings` | `:1942`; for an `unverified` match `:2368-2369` |
| `other_row` | `settlement_accounts` | `:3602-3605`; `src/autobook/book/reader.py:1061-1072` |
| `line` | `source_account`, `line_key`, `proposal_id` | `:2149` |
| `line` | `date`, `amount_cents`, `currency` | `:2037-2038` |
| `line` | `status` | `:2031-2032` |
| `line` | `matched_entry`, `entry_date` | `:2091-2092`, `:2096-2097` |
| `statement` | `source_account`, `statement_sha256` | `:307` |
| `statement` | `currencies` | `:2113-2114` |
| `statement` | `line_keys` | `:2767` |
| `coverage` | `account`, `currency`, `ranges` | `:2081-2082` |
| `range` | `statement_sha256`, `from` | `:2666-2668` |
| `range` | `to` | `:530-531`, `:2854` |
| `range` | `periodless` | `:2116` |
| `closing_balance` | `statement_sha256`, `account` | `:307` |
| `closing_balance` | `currency`, `amount_cents` | `:2029-2030` |
| `closing_balance` | `date` | `:2078-2079` |
| `bookmark` | `account`, `currency`, `through_date`, `bank_balance_cents` | `:2897-2898` |
| `bookmark` | `ledger_balance_cents` | `:2898-2899` |
| `bookmark` | `in_transit` | `:2900` |
| `bookmark` | `statement_sha256` | `:2863` |
| `source_account` | `account`, `kind` | `:1164-1165`, `:331` |
| `source_account` | `order` | `:1151-1152` |
| `source_account` | `statement_currencies` | `:1159-1160` |
| `clearing_account` | `account`, `source_account`, `currency`, `state` | `:1183-1184` |
| `hold` | `account` | `:1658` |
| `hold` | `kind` | `:2739` |
| `claim` | `account`, `currency` | `:1489-1490` |
| `claim` | `entry`, `proposal_id` | `:1497` |
| `claim` | `status` | `:1492-1493` |
| `claim` | `hash` | `:1476`; for an `unverified` create `:2368-2369`, `:2386-2387` |
| `unrelated` | `proposal_id`, `account`, `entries` | `:2046-2048` |
| `apply-out` | `contract`, `version`, `batch` | as in `apply-in` |
| `apply-out` | `operation_id` | `:2300-2301` |
| `apply-out` | `outcome` | `:2205-2206`, `:2011` |
| `apply-out` | `failed_check` | not in 0005; open question 9 |
| `apply-out` | `rows` | `:307` |
| `apply-out` | `balances` | `:307` |
| `apply-out` | `completed`, `bookmarks` | `:307` |
| `apply-out` | `preimages` | `:2529-2531` |
| `out_row` | `proposal_id`, `entry`, `status` | `:307` |
| `out_row` | `queue_reason` | `:1840-1841` |
| `out_row` | `applied_hash` | `:2731` |
| `balance` | `statement_sha256`, `result` | `:2155-2156`; `already_reconciled` `:2938` |
| `balance` | `currency` | `:2029-2030` |
| `balance` | `reason` | `:734-735` |
| `balance` | `difference` | `:2939-2941` |
| `balance` | `unevidenced` | `:2137-2138` |
| `unevidenced_posting` | `entry`, `date`, `amount`, `currency` | `:2137-2138` |
| `kept_preimage` | `path`, `sha256` | `:2529-2531` |
| `kept_preimage` | `kind` | `:2798-2799` |

## Where each check comes from in 0005

The lines of the quote in each row of R6, in the order of its table:

W01 `:1811-1812`, W02 `:1815-1816`, W03 `:1821-1822`, W04 `:1821-1822`, W05 `:1822-1823`, W06 `:2574-2575`, W07 `:2567-2568`, W08 `:2624-2625`, W09 `:2909`, W10 `:1825`, W11 `:1826`, W12 `:1830`, W13 `:1204-1205`, W14 `:1837-1839`, W15 `:1842`, W16 `:1846`, W17 `:1847`, W18 `:1851-1852`, W19 `:3462-3463`, W20 `:1858-1860`, W21 `:1864-1865`, W22 `:1857-1858`, W23 `:1477-1478`, W24 `:3543-3545`, W25 `:3643-3645`, W26 `:1324-1325`, W27 `:1235-1236`, W28 `:1238-1239`, W29 `:1866-1867`, W30 `:1882-1883`, W31 `:1874-1875`, W32 `:1876-1877`, W33 `:1893-1894`, W34 `:1900-1901`, W35 `:1383-1384`, W36 `:3633-3634`, W37 `:1905-1906`, W38 `:1911-1912`, W39 `:1916-1917`, W40 `:1937`, W41 `:3688-3689`, W42 `:3695-3697`, W43 `:3739-3740`, W44 `:1958-1959`, W45 `:1961`, W46 `:1963-1964`, W47 `:2267-2268`, W48 `:2270-2271`, W49 `:2272-2273`, W50 `:2579-2581`, W51 `:1968-1969`, W52 `:2547`, W53 `:1953-1954`, W54 `:1973-1974`, W55 `:1978`, W56 `:1990-1991`, W57 `:1995`, W58 `:2001`, W59 `:2004`, W60 `:2013`, W61 `:2017-2018`, W62 `:2024`, W78 `:2940-2941`, W63 `:2021`, W64 `:2078-2079`, W65 `:2082-2083`, W66 `:2049-2050`, W67 `:2063-2064`, W68 `:2110-2111`, W69 `:2960-2961`, W70 `:2137-2138`, W71 `:2096-2097`, W72 `:2031`, W73 `:2177-2179`, W74 `:2853-2854`, W75 `:2188`, W76 `:2194`, W77 `:2204-2205`

## The throwaway check (criterion 6)

`python3 -I check.py`, from the root of the target tree. "Round" in these outputs is the
attempt. Its output:

~~~~text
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
C14            0 apply-in   parses; keys and required fields: ok
C14            1 apply-out  parses; keys and required fields: ok
C14            2 apply-out  parses; keys and required fields: ok
C15            0 apply-in   parses; keys and required fields: ok
C15            1 apply-out  parses; keys and required fields: ok
C16            0 apply-in   parses; keys and required fields: ok
C16            1 apply-out  parses; keys and required fields: ok
C16            2 apply-in   parses; keys and required fields: ok
C16            3 apply-in   parses; keys and required fields: ok
C17            0 apply-in   parses; keys and required fields: ok
C17            1 apply-out  parses; keys and required fields: ok
C18            0 apply-in   parses; keys and required fields: ok
C18            1 apply-out  parses; keys and required fields: ok
C18            2 apply-out  parses; keys and required fields: ok
C19            0 apply-in   parses; keys and required fields: ok
C19            1 apply-out  parses; keys and required fields: ok
C20            0 apply-in   parses; keys and required fields: ok
C20            1 apply-out  parses; keys and required fields: ok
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
C13 1: rows ['created'] balances ['unevidenced'] completed 0
C14 1: rows ['created', 'created'] balances ['reconciled_period_changed'] completed 0
C14 2: rows ['needs a match decision', 'created'] balances ['reconciled_period_changed'] completed 0
C15 1: rows ['created'] balances ['asserted'] completed 2
C16 1: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C16 2: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C16 3: rows ['the entry is claimed by an unverified row'] balances [] completed 0
C17 1: rows ['the entry is claimed by an unverified row', 'the entry is claimed by an unverified row'] balances [] completed 0
C18 1: rows ['created'] balances ['asserted', 'asserted'] completed 2
C18 2: rows ['created'] balances ['unevidenced', 'asserted'] completed 0
C19 1: rows ['created'] balances ['already_reconciled -20.00', 'asserted'] completed 2
C20 1: rows ['the entry is claimed by an unverified row'] balances [] completed 0

the same, with one rule of an earlier round:
C12, destination search bound by the bookmark: ['created', 'fx-gate-changed', 'counterpart not bookable', 'created'] ['asserted', 'reconciled_period_changed'] completed 0
C12, pairing among the rows still in the batch: ['needs a match decision', 'fx-gate-changed', 'created', 'transfer amounts disagree'] ['asserted', 'reconciled_period_changed'] completed 0
C12, every balance passed is evaluated, no bookmark check: ['needs a match decision', 'fx-gate-changed', 'counterpart not bookable', 'created'] ['asserted', 'failed'] completed 0
C13, a line judged by its entry's own date: ['created'] ['asserted'] completed 1
C14 2, the bookmark's balance compared only: ['created', 'created'] ['failed'] completed 0
C15, a statement completes whatever days it covers: ['created'] ['asserted'] completed 3
C1, every posting of an account without a bookmark counts: ['created'] ['unevidenced'] completed 0
C16 1, only the batch's row can show the transfer: the entry is claimed by an unverified row ; only the claiming row can: the entry is claimed by an unverified row ; neither: the entry is claimed by an unverified row ; neither, and the entry is in no screen as it was booked: created
C16 2, only the batch's row can show the transfer: the entry is claimed by an unverified row ; only the claiming row can: created ; neither: created ; neither, and the entry is in no screen as it was booked: created
C16 3, only the batch's row can show the transfer: created ; only the claiming row can: the entry is claimed by an unverified row ; neither: created ; neither, and the entry is in no screen as it was booked: created
C20, the settlement evidence of a lost entry goes by its sums: ['created'] [] completed 0
C19, a balance on or before the bookmark is asserted again: ['created'] ['failed'] completed 0
C19, the bookmark confirms no statement: ['created'] ['already_reconciled -20.00', 'asserted'] completed 0
C19, by the rules of round 6: ['created'] ['failed'] completed 0
C16, W23 needs the postings of both sides, and a match shows none: ['created'] [] completed 0
C17, W23 looks for no lost entry: ['matched', 'created'] [] completed 0
C18 1, one currency is enough: ['created'] ['asserted', 'asserted'] completed 2
C18 2, one currency is enough: ['created'] ['unevidenced', 'asserted'] completed 2
every example, by the rules of round 6 where they differ: C16 3 C19 1 C20 1

cases no example shows, by the text's rules (and an earlier one):
C1, its entry in the ledger already: ['already_in_ledger'] ; applied before and its entry gone: ['entry_missing']
C12, the gated row in other_rows: ['needs a match decision', 'counterpart not bookable', 'created'] ['asserted'] completed 0
C7, a second equal debit: ['ambiguous transfer', 'ambiguous transfer'] [] completed 0
C13, the entry moved to 11 July: ['created'] ['asserted'] completed 1
C13, the entry moved to 10 June: ['created'] ['reconciled_period_changed'] completed 0
C13, to 10 June and no bookmark yet: ['created'] ['unevidenced'] completed 0 ; without the claimed entry among the unevidenced: ['created'] ['failed'] completed 0
C14, the line still applied, its entry unchanged: ['created'] ['asserted'] completed 1 ; the balance compared only: ['created'] ['asserted'] completed 1
C14, the line still applied, its entry with another narration: ['created'] ['reconciled_period_changed'] completed 0 ; the balance compared only: ['created'] ['failed'] completed 0
C14, the line still applied, its entry with a copy of 2 August: ['created'] ['candidate'] completed 0 ; the balance compared only: ['created'] ['candidate'] completed 0
C15, the line of 3 July open, held by the longest statement only: ['created'] ['asserted'] completed 0
a late transfer of 20 June into Savings, whose first statement starts in July: ['created'] ['asserted', 'counterpart_span'] completed 1 ; without the rule for older transfers: ['created'] ['asserted', 'failed'] completed 0
the next batch, with that transfer in the ledger since admission: ['created'] ['asserted'] completed 1
a late transfer of 30 June into Savings, reconciled to 30 June: ['created'] ['asserted', 'reconciled_period_changed'] completed 1 ; without the bookmark check: ['created'] ['asserted', 'failed'] completed 0
then the line of 1 July in Savings, booked as income: ['needs a match decision'] ; by the transfer screen alone: ['transfer amounts disagree'] ; with that bound as well: ['created']
the same with a transfer the user wrote by hand, with a fee: ['needs a match decision'] ; a create always bound: ['created']
both in one batch: ['created', 'transfer amounts disagree']
the line of a transfer in transit that another line took: ['needs a match decision'] ; where a claim ends the transit: ['created']
a create of 2026-07-06 and a match of 2026-07-10, in the order of the batch: ['created', 'ambiguous match']
a create of 2026-07-15 and a match of 2026-07-10, in the order of the batch: ['matched', 'ambiguous match']
W23, the entry of an `unverified` row is lost (the text's rule | where another one differs):
  C16: held | round 5: created
  C16, the batch's row of 150.00: held | without the counterparts: created; round 5: created
  C16, the user typed an expense over the proposed transfer: held | round 5: created
  C16, the same over a proposed transfer of 150.00: held | without the counterparts: created; round 5: created
  C16, an expense of 200.00 that nothing in the batch shows as a transfer: held | round 5: created
  C16, the same, the entry changed to 201.00: held | round 5: created
  C16, the same, the entry was the user's income and is a transfer now: created | every rule says so
  C16, the same, the entry was the user's income and still is: created | every rule says so
  C16's second case: held | without the counterparts: created; only the claiming row can show the transfer: created; round 5: created
  C16's third case: held | without the counterparts: created; only the batch's row can show the transfer: created; round 6: created; round 5: created
  C16's second case, the user typed an expense over the proposed transfer: held | without the counterparts: created; without the proposed postings: created; only the claiming row can show the transfer: created; round 5: created
  C16, the expense of 205.00, a fee included: held | round 5: created
  C16, the same, the entry moved to 24 July: held | round 5: created
  C16, the same, the entry changed to 201.00 and 206.00: held | round 5: created
  the same expense of 200.00, the claiming row being a create out of the first account: held | round 5: created
  the one of 205.00, the claiming row being such a create with the fee: held | round 5: created
  the same, its entry has only lost its `autobook-id`, the other bank's line is of 200.00: held | round 5: created
  the same, and the other bank's line is of 208.00: held | round 5: created
  the same line on 18 July, the entry moved to 20 July: held | in the claiming line's window only: created; without the entries that may be it: created; an entry without its `autobook-id` is in no transfer screen: created; round 5: created
  an expense of 50.00 beside it: held | round 5: created
  C16, the batch's row of 1 July, nine days before the claiming line: held | a lost entry is in no screen as it was booked: created; a matched entry counts only on the day of the claiming line: created; round 5: created
  C16, the entry moved to 12 July, in both windows: held | round 5: needs a match decision
  C16, the entry moved to 24 July, in neither: held | round 5: created
  C16, the entry deleted: held | round 5: created
  C16, a match to the entry on 13 July: held | round 5: matched
  C16, a match to it on 4 July, before the claiming line's window: held | round 5: matched
  C17: held held | without the entries that may be it: matched, held; round 5: matched, created
  C17, the entry deleted: match_changed held | a lost entry is in no screen as it was booked: match_changed, needs a match decision; round 5: match_changed, needs a match decision
  C17, no fingerprint recorded: held held | without the entries that may be it: matched, held; round 5: matched, created
  C17, the narration changed too, so the hash finds nothing: held held | without the entries that may be it: matched, held; round 5: matched, created
  C17, the entry moved to 20 July as well, out of the claiming line's window: held held | in the claiming line's window only: matched, held; without the entries that may be it: matched, held; round 5: matched, created
  C17, an entry of the same amount two months later, which the batch saw: held held | in the claiming line's window only: matched, created; without the entries that may be it: matched, created; round 5: matched, created
  C17, the amount of the entry changed to 43.90, and the batch's rows are of 43.90: matched created | every rule says so
  C17, the hash finds the lost entry and the batch saw another one: matched | every rule says so
  C17, two identical `unverified` creates that both lost their `autobook-id`; the user reworded one: held | without the entries that may be it: matched; one entry with the hash is enough: matched; round 5: matched
  C17, two identical `unverified` creates that both lost their `autobook-id`; the ledger has both and a third one by hand: matched | every rule says so
  a line of 11 July in the claiming account, matched to a transfer whose first side's statement has completed: matched | every rule says so
  a line of 11 July in the claiming account, matched to a transfer whose first side's statement is not known: held | without the entries that may be it: matched; round 5: matched
  C17, a create of 22 July that finds no such entry: created | every rule says so
  C17, a create of 50.00 on 17 July: created | every rule says so
  a matched entry of -200.00 EUR and +170.00 GBP, deleted, and the line in pounds as income: held | a lost entry is in no screen as it was booked: created; round 5: created
  C20: held | a lost entry is in no screen as it was booked: created; the settlement evidence of a lost entry goes by its sums: created; round 6: created; round 5: created
  C20, the settlement account's line of 20 July, on the last day that the entry can reach: held | a lost entry is in no screen as it was booked: created; a matched entry counts only on the day of the claiming line: created; the settlement evidence of a lost entry goes by its sums: created; round 6: created; round 5: created
  C20, its line of 21 July: created | every rule says so
  C20, the same beside another line of that account, of 17 July: held | a lost entry is in no screen as it was booked: created; a matched entry counts only on the day of the claiming line: created; on a settlement account a lost entry is no trade evidence: created; the settlement evidence of a lost entry goes by its sums: created; round 6: created; round 5: created
  C5 on 15 July, a line of 11 July, and a hand-written trade that the line of 2 July matched, deleted: held | a lost entry is in no screen as it was booked: created; a matched entry counts only on the day of the claiming line: created; on a settlement account a lost entry is no trade evidence: created; round 5: created
C18, which statements complete (the text's rule | one currency is enough):
  as it is: ['asserted', 'asserted'] completed 2 | ['asserted', 'asserted'] completed 2
  without the second statement: ['asserted'] completed 0 | ['asserted'] completed 1
  the line of 14 July, in euros, not booked: ['asserted', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 0
  a statement of 1 to 7 July before them, in euros: ['asserted', 'asserted', 'asserted'] completed 3 | ['asserted', 'asserted', 'asserted'] completed 3
  the same, with the withdrawal: ['asserted', 'unevidenced', 'asserted'] completed 1 | ['asserted', 'unevidenced', 'asserted'] completed 3
  the second carries pounds too and states none: ['asserted', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 2
C19, a balance on or before the bookmark (the text's rule | it is asserted again | the bookmark confirms no statement | both, as in round 6):
  as it is: ['already_reconciled -20.00', 'asserted'] completed 2 | ['failed'] completed 0 | ['already_reconciled -20.00', 'asserted'] completed 0 | ['failed'] completed 0
  the balance in pounds is of 31 July and agrees: ['already_reconciled 0.00', 'asserted'] completed 2 | ['asserted', 'asserted'] completed 2 a second bookmark of 2026-07-31 in GBP | ['already_reconciled 0.00', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 2 a second bookmark of 2026-07-31 in GBP
  the balance in pounds is of 15 July and agrees: ['already_reconciled 0.00', 'asserted'] completed 2 | ['asserted', 'asserted'] completed 2 a second bookmark of 2026-07-15 in GBP | ['already_reconciled 0.00', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 2 a second bookmark of 2026-07-15 in GBP
  the first statement is in pounds and states its balance in euros: ['asserted', 'asserted'] completed 2 | the same | ['asserted', 'asserted'] completed 0 | ['asserted', 'asserted'] completed 0
  the bookmark in pounds is of 14 July, with the payment in transit: ['asserted', 'asserted'] completed 2 | the same | the same | the same
  the user has changed the pounds of June since: ['already_reconciled -30.00', 'asserted'] completed 2 | ['reconciled_period_changed', 'asserted'] completed 2 | ['already_reconciled -30.00', 'asserted'] completed 0 | ['reconciled_period_changed', 'asserted'] completed 0
  the user has moved the bookmark in euros to 15 July, and the second statement states no balance: ['already_reconciled -20.00'] completed 1 | ['failed'] completed 0 | ['already_reconciled -20.00'] completed 0 | ['failed'] completed 0
  a statement of August in pounds after them: ['already_reconciled -20.00', 'asserted', 'asserted'] completed 3 | ['failed'] completed 0 | the same | ['failed'] completed 0
  the same, and the balance in euros does not agree: ['already_reconciled -20.00', 'failed'] completed 0 | ['failed'] completed 0 | the same | ['failed'] completed 0
  the same, and none is stated in euros: ['already_reconciled -20.00', 'asserted'] completed 0 | ['failed'] completed 0 | the same | ['failed'] completed 0
the user has moved a bookmark forward over a statement whose lines an earlier batch booked (the text's rule | without the words on such a line | as in round 6):
  the statement goes on after it: ['asserted'] completed 1 | ['reconciled_period_changed'] completed 0 | ['unevidenced'] completed 0
  the statement ends on that day: ['already_reconciled 0.00'] completed 1 | ['already_reconciled 0.00'] completed 0 | ['unevidenced'] completed 0
the user has moved a bookmark forward over a line that is not applied, or over an entry in transit that the directive does not name (the text's rule | as in round 6):
  the user has booked it by hand on 2 July, too early for the line: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['failed'] completed 0
  booked by hand in two entries: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['failed'] completed 0
  booked by hand, the line rejected: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['failed'] completed 0
  booked by hand after the bookmark: ['created'] ['candidate'] completed 0 | ['created'] ['candidate'] completed 0
  not booked: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['asserted'] completed 0
  matched, and the entry has another narration since: ['created'] ['reconciled_period_changed'] completed 0 | ['created'] ['failed'] completed 0
  it is the batch's own line, and the user has booked it by hand: ['needs a match decision'] [] completed 0 | ['created'] ['reconciled_period_changed'] completed 0
  it is the batch's own line, and the other account's statement has booked it as a transfer: ['needs a match decision'] [] completed 0 | ['created'] ['reconciled_period_changed'] completed 0
  the batch's own line is of the day after it, and its entry, written by hand, is not named: ['needs a match decision'] [] completed 0 | ['created'] ['failed'] completed 0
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
checks whose Reads were compared with the second listing: 34
read by no check: ['batch', 'contract', 'holds.kind', 'rows.applied_hash', 'rows.document_url', 'rows.narration', 'rows.payee', 'rows.value_date', 'version']
checks: 78
0005 line of each check's quote: W01:1811-1812 W02:1815-1816 W03:1821-1822 W04:1821-1822 W05:1822-1823 W06:2574-2575 W07:2567-2568 W08:2624-2625 W09:2909 W10:1825 W11:1826 W12:1830 W13:1204-1205 W14:1837-1839 W15:1842 W16:1846 W17:1847 W18:1851-1852 W19:3462-3463 W20:1858-1860 W21:1864-1865 W22:1857-1858 W23:1477-1478 W24:3543-3545 W25:3643-3645 W26:1324-1325 W27:1235-1236 W28:1238-1239 W29:1866-1867 W30:1882-1883 W31:1874-1875 W32:1876-1877 W33:1893-1894 W34:1900-1901 W35:1383-1384 W36:3633-3634 W37:1905-1906 W38:1911-1912 W39:1916-1917 W40:1937 W41:3688-3689 W42:3695-3697 W43:3739-3740 W44:1958-1959 W45:1961 W46:1963-1964 W47:2267-2268 W48:2270-2271 W49:2272-2273 W50:2579-2581 W51:1968-1969 W52:2547 W53:1953-1954 W54:1973-1974 W55:1978 W56:1990-1991 W57:1995 W58:2001 W59:2004 W60:2013 W61:2017-2018 W62:2024 W78:2940-2941 W63:2021 W64:2078-2079 W65:2082-2083 W66:2049-2050 W67:2063-2064 W68:2110-2111 W69:2960-2961 W70:2137-2138 W71:2096-2097 W72:2031 W73:2177-2179 W74:2853-2854 W75:2188 W76:2194 W77:2204-2205
PROBLEMS: 0
~~~~

Its text:

~~~~python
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
            [s] = [s for s in d["statements"] if s["statement_sha256"] == c["statement_sha256"]]
            need(c["date"] is None or c["currency"] in s["currencies"], f"{at}: a balance in a currency its statement does not carry")
        need({(tuple(s["source_account"]), x, s["statement_sha256"]) for s in d["statements"] for x in s["currencies"]}
             == {(tuple(c["account"]), c["currency"], r["statement_sha256"]) for c in d["coverage"] for r in c["ranges"]}, f"{at}: currencies and coverage")
        several = {tuple(a["account"]) for a in d["accounts"] if len(a["statement_currencies"]) > 1}
        for r in d["rows"]:
            need(tuple(r["source_account"]) not in several or r["bound_to_shown"] or r["match"] and r["match"]["mode"] == "chosen", f"{at}: not decided by the user")
        for s in d["statements"]:
            need(all((tuple(s["source_account"]), k) in keys for k in s["line_keys"]), f"{at}: line keys")
        days = {(tuple(c["account"]), r["statement_sha256"]): r for c in d["coverage"] for r in c["ranges"]}
        when = {(tuple(l["source_account"]), l["line_key"]): l["date"] for l in d["lines"]}
        for a in {tuple(s["source_account"]) for s in d["statements"]}:
            own = [(days[a, s["statement_sha256"]], s) for s in d["statements"] if tuple(s["source_account"]) == a]
            place = [(r["to"], r["from"], r["statement_sha256"]) for r, _ in own]
            need(place == sorted(place), f"{at}: order of the statements")
            need(all(r["from"] <= when[a, k] <= r["to"] for r, s in own for k in s["line_keys"]), f"{at}: a line outside its statement's days")
        need({k for k in days} == {(tuple(s["source_account"]), s["statement_sha256"]) for s in d["statements"]}, f"{at}: statements and coverage")
        for c in d["closing_balances"]:
            need(c["date"] is None or days[tuple(c["account"]), c["statement_sha256"]]["to"] <= c["date"], f"{at}: a balance inside its statement's days")
        settled = {tuple(c["source_account"]) for c in d["clearing_accounts"]}
        for r in d["rows"]:
            need((r["shown"]["settlement"] is not None) == (tuple(r["source_account"]) in settled), f"{at}: settlement set")
        for o in d["other_rows"]:  # `settlement_accounts`: settlement accounts only, every one that `postings` shows, and none but on an `unverified` row
            named, shown_there = {tuple(a) for a in o["settlement_accounts"]}, {tuple(p["account"]) for p in o["postings"] if p["amount_cents"]}
            need(named <= settled and (shown_there & settled <= named if o["status"] == "unverified" else not named), f"{at}: settlement accounts of a staged row")
            if o["status"] == "unverified" and any(c["entry"] != c["proposal_id"] for c in d["claims"] if c["proposal_id"] == o["proposal_id"]):
                sums = [(tuple(p["account"]), p["currency"]) for p in o["postings"]]
                need(len(sums) == len(set(sums)) and all(p["amount_cents"] for p in o["postings"]), f"{at}: the postings of a match are not its sums")
            seen |= {"settlement account of a lost entry that its postings do not show"} if named - shown_there else set()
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
        now = {(tuple(m["account"]), m["currency"]): m["through_date"] for m in given["bookmarks"]}
        for b in d["balances"]:
            need((b["reason"] is None) == (b["result"] != "deferred"), f"{at}: reason")
            need((b["difference"] is None) == (b["result"] != "already_reconciled"), f"{at}: difference")
            [c] = [c for c in given["closing_balances"] if c["statement_sha256"] == b["statement_sha256"]]
            need(b["currency"] == c["currency"], f"{at}: currency of a balance")
            passed = c["date"] is not None and c["date"] <= now.get((tuple(c["account"]), c["currency"]), "")
            need(passed == (b["result"] == "already_reconciled"), f"{at}: a balance on or before the bookmark")
            seen |= {b["result"] + " balance"}
        for m in d["bookmarks"]:
            need(m["through_date"] > now.get((tuple(m["account"]), m["currency"]), ""), f"{at}: a new bookmark that is not later than the current one")
        seen |= {"completed statement"} if d["completed"] else set()
        for s in given["statements"]:  # a completed statement has a bookmark in each of its currencies, the current or a new one, on or after its last day
            if s["statement_sha256"] in d["completed"]:
                for x in s["currencies"]:
                    [to] = [r["to"] for c in given["coverage"] if c["currency"] == x for r in c["ranges"] if r["statement_sha256"] == s["statement_sha256"]]
                    need(any(m["account"] == s["source_account"] and m["currency"] == x and m["through_date"] >= to for m in d["bookmarks"] + given["bookmarks"]),
                         f"{at}: completed without a bookmark in {x}")
                    seen |= {"completed over the current bookmark"} if to <= now.get((tuple(s["source_account"]), x), "") else set()
                    seen |= {"completed in two currencies"} if len(s["currencies"]) > 1 else set()
        if d["outcome"] == "rolled_back" and any(p["kind"] == "rejected" for p in d["preimages"]):
            seen.add("rolled back with rejected pre-image")
for n in (2, 3):  # two more cases of C16, whose `apply-out` is the one above them
    need(re.search(r"^`apply-out`: the one above\.", section_c16 := spec.split("### C16. ")[1].split("### C17. ")[0], re.M) is not None, "C16: no word on the apply-out")
    pairs.insert(next(i for i, p in enumerate(pairs) if p[0] == "C17"), ("C16", n, docs["C16", n], docs["C16", 1]))
    need([r["proposal_id"] for r in docs["C16", n]["rows"]] == [r["proposal_id"] for r in docs["C16", 1]["rows"]], f"C16 {n}: rows")
wanted = {"already_reconciled balance", "completed over the current bookmark", "settlement account of a lost entry that its postings do not show", "create", "create_split", "search", "chosen", "trade create, empty evidence set", "matched only",
          "transfer searched in two accounts", "queued row", "deferred balance", "failed balance",
          "rolled back with rejected pre-image", "completed statement", "gate, kept", "gate, edited", "completed in two currencies"}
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


def key(account, currency="EUR"):  # an account in one currency; the euro is not written
    return tuple(account) + (() if currency in ("EUR", None) else ("@" + currency,))


def money(a):  # the currency of a key
    return a[-1][1:] if a[-1].startswith("@") else "EUR"


def whole(a):  # the account of a key
    return a[:-1] if a[-1].startswith("@") else a


def home(x):  # the source account of a row or a line, in its currency
    return key(x["source_account"], x["currency"])


def net(ps, account):
    return sum(c for a, c in ps if a == account)


def postings(ps):  # of a row, or of an entry of these ledgers as they are
    return [p if isinstance(p, tuple) else (key(p["account"], p["currency"]), p["amount_cents"]) for p in ps or []]


def near(a, b):
    return abs((DAY(a) - DAY(b)).days) <= 5


def side(r, ps):  # one side of a possible pair
    return {"id": r["proposal_id"], "src": home(r), "date": r["date"], "cents": r["amount_cents"], "ps": postings(ps)}


def facing(x, y):  # "Possible counterparts"
    return (y["src"] != x["src"] and y["cents"] * x["cents"] < 0 and near(y["date"], x["date"])
            and net(x["ps"], y["src"]) and net(y["ps"], x["src"]))


# rules to use instead of the text's on a lost entry (W23)
BARE = "an `unverified` match shows no postings"  # as in round 5: [] in `other_rows`
BOTH = "W23 needs the postings of both sides"
WORDS = "the claiming row's postings are needed unless they are []"
UNBOOKED = "a lost entry is in no screen as it was booked"
NAMELESS = "an entry without its `autobook-id` is in no transfer screen"
AMOUNTS = "the amount booked in the other account decides"
ONEDAY = "a matched entry counts only on the day of the claiming line"
PLAIN = "on a settlement account a lost entry is no trade evidence"
ONESIDED = "only the batch's row can show the transfer"  # as in round 6
CLAIMING = "only the claiming row can show the transfer"
NETS = "the settlement evidence of a lost entry goes by its sums"  # as in round 6
BOOKED = "as it was booked"
# and on a balance dated on or before the bookmark
AGAIN = "a balance on or before the bookmark is asserted again"  # as in round 6
ALONE = "the bookmark confirms no statement"  # as in round 6
PASSED = "a line on or before the bookmark is not applied"  # as in round 6: such a line is there only where the user has moved the bookmark over it
OVER = "a bookmark moved forward over a line that is not applied changes nothing"  # as in round 6
UNNAMED = "a directive whose balances do not differ by the entries it names in transit is like any other"  # as in round 6


def waits(x, y, may, *off):  # "A lost entry": x of the batch is a possible counterpart of the claiming row y, whichever of the two shows the transfer
    there, back = net(x["ps"], y["src"]) != 0, net(y["ps"], x["src"]) != 0
    enough = there and CLAIMING not in off or back and ONESIDED not in off
    if WORDS in off:
        enough = there and (not y["ps"] or back)
    enough |= AMOUNTS in off and any(net(ps, x["src"]) == x["cents"] for ps in [y["ps"]] + [e["ps"] for e in may])
    return whole(y["src"]) != whole(x["src"]) and money(y["src"]) == money(x["src"]) and y["cents"] * x["cents"] < 0 and near(y["date"], x["date"]) and enough


class Run:
    """`old` names the rules of an earlier round to use instead of the text's."""

    def __init__(self, given, ledger, opens=(), old=()):
        if BARE in old:
            matches = {c["proposal_id"] for c in given["claims"] if c["status"] == "unverified" and c["entry"] != c["proposal_id"]}
            given = given | {"other_rows": [o | {"postings": []} if o["proposal_id"] in matches else o for o in given["other_rows"]]}
        self.d, self.opens, self.old = given, dict(opens), old
        self.ledger1 = ledger
        self.marks = {key(b["account"], b["currency"]): b for b in given["bookmarks"]}
        self.sources = {tuple(a["account"]): a for a in given["accounts"]}
        self.clearing = {tuple(c["account"]) for c in given["clearing_accounts"]}
        self.lines = given["lines"]
        self.written = {}  # proposal ID -> the row that writes it
        self.extra = ()  # entries that a screen counts although the ledger does not have them

    def copies(self, ledger, ident):
        return [e for e in ledger if e["id"] == ident]

    def balance(self, ledger, a, day):
        return sum(net(e["ps"], a) for e in ledger if e["date"] <= day)

    def validated(self, ledger, a, ident):  # the claim of A on this entry, else None
        for c in self.d["claims"]:
            if key(c["account"], c["currency"]) == a and c["entry"] == ident and c["status"] == "applied":
                hits = self.copies(ledger, ident)
                if len(hits) == 1 and hits[0]["fp"] == c["hash"]:
                    return c
        return None

    def origin(self, ledger, e, a):  # R5, "Whose entry it is"
        rows = [tuple(l["source_account"]) for l in self.lines if l["proposal_id"] == e["id"]]
        first = e["ps"][0][0]
        gone = not rows and first in self.marks and self.marks[first]["through_date"] >= e["date"]
        if whole(a) in rows or gone and whole(first) == whole(a):
            return "own"
        if not e["id"].startswith("AB-") or len(self.copies(ledger, e["id"])) != 1:
            return "nobody"
        claimed = any(c["entry"] == c["proposal_id"] == e["id"] and self.validated(ledger, key(c["account"], c["currency"]), e["id"])
                      for c in self.d["claims"])
        return "another" if claimed or e["id"] in self.written or gone else "nobody"

    def in_transit(self, ledger, a, e):
        return a in self.marks and e["id"] in self.marks[a]["in_transit"] and not (
            "a claim ends the transit" in self.old and self.validated(ledger, a, e["id"]))

    def reconciled(self, a, e):  # on or before the bookmark of the searched account
        return a in self.marks and e["date"] <= self.marks[a]["through_date"]

    def recorded(self, ledger, a):  # the days up to A's bookmark are as it recorded them
        mark = self.marks[a]
        book = self.balance(ledger, a, mark["through_date"])
        if "identities in transit not looked at" in self.old:
            return book == mark["ledger_balance_cents"]
        transit = [self.copies(ledger, i) for i in mark["in_transit"]]
        adds_up = UNNAMED in self.old or book - sum(net(e["ps"], a) for hits in transit for e in hits) == mark["bank_balance_cents"]
        return book == mark["ledger_balance_cents"] and all(len(hits) == 1 for hits in transit) and adds_up

    def changed(self, ledger, a):  # the same for a search, whatever this batch writes
        if a not in self.marks:
            return False
        waiting = any(home(l) == a and l["date"] <= self.marks[a]["through_date"] and l["status"] != "applied" for l in self.lines)
        return waiting and OVER not in self.old or not self.recorded([e for e in ledger if e["id"] not in self.written], a)

    def exact(self, ledger, a, day, cents, source=True, create=False):  # claim-blind
        bound = source and not (create and self.changed(ledger, a) and "a create always bound" not in self.old) or "destination bound by the bookmark" in self.old
        return [e for e in (*ledger, *self.extra) if net(e["ps"], a) == cents and near(e["date"], day)
                and not (bound and self.reconciled(a, e) and not self.in_transit(ledger, a, e))
                and not (e["id"] in self.written and home(self.written[e["id"]]) == a)]

    def transfer(self, ledger, a, day, cents):
        changed = self.changed(ledger, a) and "transfer screen always bound" not in self.old
        return [e for e in (*ledger, *self.extra) if e["id"].startswith("AB-") and near(e["date"], day) and net(e["ps"], a) * cents > 0
                and self.origin(ledger, e, a) != "own"
                and not (self.reconciled(a, e) and e["id"] not in self.written and not changed
                         and not self.in_transit(ledger, a, e))
                and not (len(self.copies(ledger, e["id"])) == 1 and self.validated(ledger, a, e["id"]))]

    def gate(self, ps):
        found = set()
        for a, currency in {(whole(a), money(a)) for a, _ in ps[1:]}:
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
        return e["id"] in self.written or any(c["entry"] == c["proposal_id"] == e["id"] and self.validated(ledger, key(c["account"], c["currency"]), e["id"])
                                              for c in self.d["claims"])

    def evidence(self, a, e):  # trade evidence, as far as these ledgers can show it: no costs, prices or securities
        return any(x in self.clearing for x, _ in e["ps"]) or self.settles(a) and len(e["ps"]) > 2

    def settles(self, a):  # a settlement account
        return any(tuple(c["source_account"]) == whole(a) for c in self.d["clearing_accounts"])

    def around(self, ledger, a, day, pid):  # the settlement evidence of a line: its own window, and one hop further what is trade evidence
        days = [l["date"] for l in self.lines if tuple(l["source_account"]) == whole(a) and l["proposal_id"] != pid and near(l["date"], day)]
        return [e for e in (*ledger, *self.extra) if self.stirs(e, a) and not self.trade(ledger, e)
                and (near(e["date"], day) or (self.evidence(a, e) or e["fp"] == BOOKED and PLAIN not in self.old) and any(near(e["date"], d) for d in days))]

    def stirs(self, e, a):  # does it move the settlement account by one posting that is not zero, in any currency? Of a lost entry only its row tells
        if e["fp"] == BOOKED and NETS not in self.old:
            return whole(a) in e["settles"]
        return any(whole(x) == whole(a) and c for x, c in e["ps"])

    def legs(self, r):  # the user's own accounts a create moves, but its source
        ps = postings(r["postings"])
        return {a: net(ps, a) for a, _ in ps[1:] if a[0] in ("Assets", "Liabilities") and a not in self.clearing}

    def screens(self, r, ledger):
        src, day, cents = home(r), r["date"], r["amount_cents"]
        bag = lambda es: sorted((e["id"], e["fp"]) for e in es if e["id"] != r["proposal_id"])
        out = {("exact", src): bag(self.exact(ledger, src, day, cents, create=not r["match"])), ("transfer", src): bag(self.transfer(ledger, src, day, cents))}
        for a, c in self.legs(r).items():
            out["exact", a] = bag(self.exact(ledger, a, day, c, source=False))
            out["transfer", a] = bag(self.transfer(ledger, a, day, c))
        if r["shown"]["settlement"] is not None:
            out["settlement", src] = bag(self.around(ledger, src, day, r["proposal_id"]))
        return out

    def free(self, r, ledger):  # the candidates of a match: no other row of the account claims them
        src = home(r)
        return [e for e in self.exact(ledger, src, r["date"], r["amount_cents"])
                if not any(key(c["account"], c["currency"]) == src and c["entry"] == e["id"] and c["proposal_id"] != r["proposal_id"] for c in self.d["claims"])]

    def lost(self, ledger):  # each claim of an `unverified` row whose entry is lost, with the row and the entries that may be it
        gone = [c for c in self.d["claims"] if c["status"] == "unverified" and not self.copies(ledger, c["entry"])]
        for c in gone:
            [o] = [o for o in self.d["other_rows"] if o["proposal_id"] == c["proposal_id"]]
            free = [e for e in ledger if self.origin(ledger, e, home(o)) == "nobody" and not self.validated(ledger, home(o), e["id"])]
            same = [e for e in free if e["fp"] == c["hash"]]
            twins = sum(t["hash"] == c["hash"] and t["account"] == c["account"] for t in gone)
            enough = c["hash"] and len(same) >= (1 if "one entry with the hash is enough" in self.old else twins)
            yield c, o, same if enough else [e for e in free if net(e["ps"], home(o)) == o["amount_cents"]
                                          and ("a lost entry stays in its line's window" not in self.old or near(e["date"], o["date"]))
                                          or "on the claiming line's days whatever its amount" in self.old and net(e["ps"], home(o)) and near(e["date"], o["date"])]

    def booked(self, c, o):  # the entry of a claim as it was booked; that of a match on every day of its line's window
        own = c["entry"] == c["proposal_id"] or ONEDAY in self.old
        days = [0] if own else range(-5, 6)
        return [{"id": c["entry"], "fp": BOOKED, "date": (DAY(o["date"]) + datetime.timedelta(n)).isoformat(), "ps": postings(o["postings"]),
                 "settles": {tuple(a) for a in o["settlement_accounts"]}} for n in days if o["postings"]]

    def shows(self, r, ledger, c, extra):  # does a screen of this create have the entry of the claim, if these stand in the ledger too?
        self.extra = extra
        found = any(i == c["entry"] for v in self.screens(r, ledger).values() for i, _ in v)
        self.extra = ()
        return found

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
        ledger, src = self.ledger1, home(r)
        now = self.screens(r, ledger)
        shown = {(k, key(s["account"], r["currency"])): sorted((e["identity"], e["fingerprint"]) for e in s["entries"] for _ in range(e["count"]))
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
        hard = {c["entry"] for c in held}
        mine = [r["postings"], r["proposed_postings"]] + ([e["ps"] for e in self.copies(ledger, r["match"]["identity"])] if r["match"] else [])
        both = BOTH in self.old
        waiting = False
        for c, o, may in self.lost(ledger):
            if "a lost entry is looked for nowhere" not in self.old:
                hard |= {e["id"] for e in may}
                waiting |= NAMELESS not in self.old and not r["match"] and self.shows(r, ledger, c, [e | {"id": c["entry"]} for e in may])
            waiting |= UNBOOKED not in self.old and not r["match"] and self.shows(r, ledger, c, self.booked(c, o))
            waiting |= "no counterpart of a lost entry waits" not in self.old and any(
                facing(side(r, ps), side(o, o["postings"])) if both else waits(side(r, ps), side(o, o["postings"]), may, *self.old)
                for ps in (mine[:1] if both and not r["match"] or "without the proposed postings" in self.old else mine))
        if ids & hard or waiting:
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
        place = lambda x: self.sources[whole(x["src"])]["order"]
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
        touched = {tuple(r["source_account"]) for r in self.verified} | {whole(a) for r in self.verified for a, _ in postings(r["postings"])}
        if "every balance passed" in self.old:
            touched = {tuple(b["account"]) for b in self.d["closing_balances"]}
        claims = {c["proposal_id"]: c for c in self.d["claims"]}
        got, asserted, self.new_marks = [], [], {}

        def entry_of(l):  # the entry of an applied line, else None
            pid, a = l["proposal_id"], home(l)
            mark = self.marks.get(a)
            if pid in done:
                return self.copies(ledger, done[pid])[0]
            if l["status"] != "applied":
                return None
            hits = self.copies(ledger, claims[pid]["entry"])
            if len(hits) != 1 or net(hits[0]["ps"], a) != l["amount_cents"]:
                return None
            if "the entry's own date" in self.old:
                return hits[0] if hits[0]["date"] == l["entry_date"] else None
            fits = near(hits[0]["date"], l["date"]) and (not mark or l["date"] <= mark["through_date"] and PASSED not in self.old
                                                         or hits[0]["date"] > mark["through_date"] or hits[0]["id"] in mark["in_transit"])
            return hits[0] if fits else None

        for b in self.d["closing_balances"]:
            a, to = key(b["account"], b["currency"]), b["date"]
            if whole(a) not in touched:
                continue
            result = lambda *x, gap=None: got.append((b["statement_sha256"], b["currency"], *x, gap))
            if to is None:
                result("deferred", "undated_balance", [])
                continue
            mark = self.marks.get(a)
            if mark and to <= mark["through_date"] and AGAIN not in self.old:  # "A balance on or before the bookmark"
                result("already_reconciled", None, [], gap=f"{(self.balance(ledger, a, to) - b['amount_cents']) / 100:.2f}")
                continue
            lines = [l for l in self.lines if home(l) == a]
            ranges = [r for c in self.d["coverage"] if key(c["account"], c["currency"]) == a for r in c["ranges"]]
            later = lambda day, n: (DAY(day) + datetime.timedelta(n)).isoformat()
            start = later(mark["through_date"], 1) if mark else min([r["from"] for r in ranges] + [l["date"] for l in lines])
            if "no bookmark, no bound" in self.old and not mark:
                start = "0001-01-01"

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

            if self.settles(a) and any(e["date"] <= to and any(x == a and c for x, c in e["ps"]) for l in open_lines for e in self.around(ledger, a, l["date"], l["proposal_id"])):
                result("deferred", "settlement_evidence", [])
                continue

            def counterpart(e):
                if e["id"] in used:
                    return False
                if e["date"] >= start:
                    return self.origin(ledger, e, a) == "another"
                if mark:
                    return e["id"] in mark["in_transit"]
                return self.origin(ledger, e, a) == "another" and later(e["date"], 5) > to

            others = [e for e in inside if counterpart(e)]
            named = {c["entry"] for c in self.d["claims"] if key(c["account"], c["currency"]) == a}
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
            waiting = mark and OVER not in self.old and any(l["date"] <= mark["through_date"] and entries[l["proposal_id"]] is None for l in lines)
            if mark and "no bookmark check" not in self.old and (waiting or not self.recorded(ledger, a)):
                result("deferred", "reconciled_period_changed", [])
                continue
            if not explained(loose):
                result("failed", None, [])
                return got, []
            if loose:
                result("deferred", "unevidenced", [(e["id"], e["date"], f"{net(e['ps'], a) / 100:.2f}") for e in loose])
                continue
            result("asserted", None, [])
            early = [e for l in lines if (e := entries[l["proposal_id"]]) and l["date"] > to >= e["date"]]
            ends = {r["statement_sha256"]: r["to"] for r in ranges}
            asserted.append({"at": a, "open": any(l["date"] <= to for l in open_lines), "mark": {
                "account": list(whole(a)), "currency": b["currency"], "through_date": to, "bank_balance_cents": b["amount_cents"],
                "ledger_balance_cents": self.balance(ledger, a, to), "in_transit": [e["id"] for e in others + early], "statement_sha256": b["statement_sha256"]},
                "confirms": [s for s in self.d["statements"] if tuple(s["source_account"]) == whole(a) and b["currency"] in s["currencies"]
                             and (ends[s["statement_sha256"]] <= to or "a statement completes whatever days it covers" in self.old)]})
            need(self.balance(ledger, a, to) - sum(net(e["ps"], a) for e in others + early) == b["amount_cents"] or asserted[-1]["open"],
                 "a new bookmark does not add up")
        booked = {(tuple(l["source_account"]), l["line_key"]) for l in self.lines if entry_of(l)}
        all_booked = lambda s: all((tuple(s["source_account"]), k) in booked for k in s["line_keys"])
        ends = {(key(c["account"], c["currency"]), r["statement_sha256"]): r["to"] for c in self.d["coverage"] for r in c["ranges"]}

        def marked(s, c):  # the bookmark in this currency confirms the statement
            a = key(s["source_account"], c)
            return ALONE not in self.old and a in self.marks and ends[a, s["statement_sha256"]] <= self.marks[a]["through_date"]

        left = asserted  # "Which statements complete": strike out until nothing more is struck out
        while True:
            seen = lambda s, c: marked(s, c) or any(y["at"] == key(s["source_account"], c) and s in y["confirms"] for y in left)
            keep = [x for x in left if not x["open"] and all(all_booked(s) for s in x["confirms"])
                    and ("one currency is enough" in self.old or all(seen(s, c) for s in x["confirms"] for c in s["currencies"]))]
            if len(keep) == len(left):
                break
            left = keep
        self.new_marks = {x["at"]: x["mark"] for x in left}  # the latest balance of each account and currency comes last
        self.tied = [a for a, m in self.new_marks.items() if a in self.marks and m["through_date"] <= self.marks[a]["through_date"]]
        need(AGAIN in self.old or not self.tied, "a new bookmark that is not later than the current one")
        if "one currency is enough" in self.old:
            return got, [s["statement_sha256"] for s in self.d["statements"] if any(s in x["confirms"] for x in left)]
        return got, [s["statement_sha256"] for s in self.d["statements"]
                     if tuple(s["source_account"]) in touched and all_booked(s) and all(seen(s, c) for c in s["currencies"])]


base = [opening(CK, 150000), opening(SV, 500000)]
pkh = entry(ID + "PKH", "2026-07-07", (CK, -10000), (SV, 10000), fp=docs["C6", 0]["claims"][0]["hash"])
pkx = entry(ID + "PKX", "2026-07-31", (CK, -6000), (SV, 6000), fp=docs["C10", 0]["claims"][1]["hash"])
pm1 = entry(ID + "PM1", "2026-08-31", (CK, -10000), (SV, 10000), fp=docs["C11", 0]["claims"][0]["hash"])
pm2 = entry(ID + "PM2", "2026-07-02", (CK, -100000), (CASH, 100000), fp=docs["C4", 0]["claims"][0]["hash"])
twin = docs["C4", 1]["balances"][0]["unevidenced"][0]["entry"]
c4 = [opening(CK, 250000), opening(CASH, 100000), pm2, entry(twin, "2026-07-04", (CASH, 100000))]
june = entry(ID + "PM7", "2026-06-29", (SV, -10000))
moved = entry(ID + "PM8", "2026-07-01", (CK, -4290), fp="as moved")
again = entry("put back", "2026-07-31", (CK, -2000))
early = [entry(ID + x, day, (CK, cents), fp=docs["C15", 0]["claims"][n]["hash"])
         for n, (x, day, cents) in enumerate((("PMD", "2026-07-03", -2500), ("PME", "2026-07-14", -4290)))]
lost16 = entry("a" * 64, "2026-07-15", (CK, -20000), (SV, 20000))  # moved from 9 July, so it has another hash than the claim
lost17 = entry(docs["C17", 0]["claims"][0]["hash"], "2026-07-14", (CK, -4290))
UK = key(CK, "GBP")
two = [opening(CK, 150000), entry("pounds", "2020-01-01", (UK, 30000))] + [
    entry(ID + x, day, (CK, cents), fp=docs["C18", 0]["claims"][n]["hash"]) for n, (x, day, cents) in enumerate((("PMM", "2026-07-14", -4290), ("PMN", "2026-07-21", -1200)))]
cash18 = entry("79d1c2ee", "2026-07-12", (UK, -5000))
FEES = ("Expenses", "Fees")
gift16 = entry("a" * 64, "2026-07-15", (CK, -20150), (SV, 20000), (FEES, 150))  # the income of 9 July, a transfer now
two19 = two[:2] + [entry("9" * 64, "2026-07-14", (UK, -2000)), entry(ID + "PMR", "2026-07-21", (CK, -1200), fp=docs["C19", 0]["claims"][0]["hash"])]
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
    ("C14", 1): (base[:1], ()), ("C14", 2): (base[:1] + [again], ()), ("C15", 1): (base[:1] + early, ()),
    ("C16", 1): (base + [lost16], ()), ("C17", 1): (base[:1] + [lost17], ()), ("C18", 1): (two, ()), ("C18", 2): (two + [cash18], ()),
    ("C16", 2): (base + [gift16], ()), ("C16", 3): (base + [lost16], ()), ("C19", 1): (two19, ()), ("C20", 1): ([opening(CK, 150000), opening(CASH, 100000)], ()),
}


def show(run):
    rows = run.rows()
    left = [r for r in rows if r[1] in ("created", "matched")]
    balances, completed = run.step7() if left else ([], [])
    return rows, balances, completed


def told_of(b):
    return (b[3] or b[2]) + (f" {b[5]}" if b[5] else "")


stale = {}  # `entry_date`, against the ledger behind each apply-out
for name, n, given, d in pairs:
    ledger, opens = LEDGERS[name, n]
    run = Run(given, ledger, opens)
    for l in given["lines"]:
        hits = run.copies(ledger, l["matched_entry"] or (l["proposal_id"] if l["status"] in ("applied", "unverified") else None))
        now = hits[0]["date"] if len(hits) == 1 else None
        if now != l["entry_date"]:
            stale[f"{name} {n}"] = now
    rows, balances, completed = show(run)
    failed = any(b[2] == "failed" for b in balances)
    need(failed == (d["outcome"] == "rolled_back"), f"{name} {n}: outcome")
    if not failed:
        need(rows == [(r["proposal_id"], r["status"], r["queue_reason"]) for r in d["rows"]], f"{name} {n}: rows {rows}")
        need(completed == d["completed"], f"{name} {n}: completed {completed}")
        made = sorted(getattr(run, "new_marks", {}).values(), key=lambda m: (m["account"], m["currency"]))
        need(made == d["bookmarks"], f"{name} {n}: new bookmarks {made}")
    told = [(b["statement_sha256"], b["currency"], b["result"], b["reason"], [(u["entry"], u["date"], u["amount"]) for u in b["unevidenced"]], b["difference"]) for b in d["balances"]]
    need(balances == told, f"{name} {n}: balances {balances}")
    print(f"{name} {n}: rows", [r[2] or r[1] for r in rows], "balances", [told_of(b) for b in balances], "completed", len(completed))

need(stale == {"C4 2": None, "C4 3": None}, f"entry_date is not the ledger's: {stale}")  # the two the text names

print("\nthe same, with one rule of an earlier round:")


def old(name, n, *rules, given=None, ledger=None, opens=None):
    base_given = next(g for a, b, g, _ in pairs if (a, b) == (name, n))
    book, shut = LEDGERS[name, n]
    run = Run(given or base_given, ledger if ledger is not None else book, opens if opens is not None else shut, rules)
    rows, balances, completed = show(run)
    tied = [f"a second bookmark of {run.new_marks[a]['through_date']} in {money(a)}" for a in getattr(run, "tied", ())]
    return [r[2] or r[1] for r in rows], [told_of(b) for b in balances], f"completed {len(completed)}", *tied


print("C12, destination search bound by the bookmark:", *old("C12", 1, "destination bound by the bookmark"))
print("C12, pairing among the rows still in the batch:", *old("C12", 1, "survivors only"))
print("C12, every balance passed is evaluated, no bookmark check:", *old("C12", 1, "every balance passed", "no bookmark check"))
print("C13, a line judged by its entry's own date:", *old("C13", 1, "the entry's own date"))
print("C14 2, the bookmark's balance compared only:", *old("C14", 2, "identities in transit not looked at"))
print("C15, a statement completes whatever days it covers:", *old("C15", 1, "a statement completes whatever days it covers"))
print("C1, every posting of an account without a bookmark counts:", *old("C1", 1, "no bookmark, no bound"))
V5 = (BOTH, "a lost entry is looked for nowhere", UNBOOKED, BARE)
V6 = (ONESIDED, NETS, AGAIN, ALONE, PASSED, OVER, UNNAMED)
for n in (1, 2, 3):
    print(f"C16 {n}, only the batch's row can show the transfer:", *old("C16", n, ONESIDED)[0], "; only the claiming row can:", *old("C16", n, CLAIMING)[0],
          "; neither:", *old("C16", n, ONESIDED, CLAIMING)[0], "; neither, and the entry is in no screen as it was booked:", *old("C16", n, ONESIDED, CLAIMING, UNBOOKED, NAMELESS)[0])
print("C20, the settlement evidence of a lost entry goes by its sums:", *old("C20", 1, NETS))
print("C19, a balance on or before the bookmark is asserted again:", *old("C19", 1, AGAIN))
print("C19, the bookmark confirms no statement:", *old("C19", 1, ALONE))
print("C19, by the rules of round 6:", *old("C19", 1, *V6))
print("C16, W23 needs the postings of both sides, and a match shows none:", *old("C16", 1, *V5))
print("C17, W23 looks for no lost entry:", *old("C17", 1, *V5))
print("C18 1, one currency is enough:", *old("C18", 1, "one currency is enough"))
print("C18 2, one currency is enough:", *old("C18", 2, "one currency is enough"))
print("every example, by the rules of round 6 where they differ:", *(f"{a} {b}" for a, b, _, _ in pairs if old(a, b, *V6) != old(a, b)))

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
g["other_rows"] = [{k: gated[k] for k in ("proposal_id", "source_account")} | {"status": "pending", "settlement_accounts": []} | {k: gated[k] for k in ("date", "amount_cents", "currency", "postings")}]
print("C12, the gated row in other_rows:", *old("C12", 1, given=g))
# two equal debits and one credit
g = given_of("C7")
twice = copy.deepcopy(g["rows"][0])
twice["proposal_id"], twice["date"] = ID + "PMZ", "2026-07-26"
g["rows"].append(twice)
print("C7, a second equal debit:", *old("C7", 1, given=g))
# C13's entry moved by three days only and into the reconciled period, and C13 for an account without a bookmark
g = given_of("C13")
g["lines"][0]["entry_date"] = "2026-07-11"
print("C13, the entry moved to 11 July:", *old("C13", 1, given=g, ledger=base[:1] + [entry(ID + "PM8", "2026-07-11", (CK, -4290), fp="as moved")]))
june10 = base[:1] + [entry(ID + "PM8", "2026-06-10", (CK, -4290), fp="as moved")]
g["lines"][0]["entry_date"] = "2026-06-10"
print("C13, the entry moved to 10 June:", *old("C13", 1, given=g, ledger=june10))
g["bookmarks"] = []
print("C13, to 10 June and no bookmark yet:", *old("C13", 1, given=g, ledger=june10), "; without the claimed entry among the unevidenced:",
      *old("C13", 1, "no bookmark check", given=g, ledger=june10))
# C14 where the line is still `applied` in staging: its entry as it was, with another narration, and there twice
g = given_of("C14")
[mark] = g["bookmarks"]
H = mark["in_transit"][0]
g["rows"] = g["rows"][1:]
g["lines"][0].update(status="applied", matched_entry=H, entry_date="2026-07-31")
g["claims"] = [{"account": list(CK), "currency": "EUR", "entry": H, "proposal_id": g["lines"][0]["proposal_id"], "status": "applied", "hash": H}]
kept = entry(H, "2026-07-31", (CK, -2000))
for name, book in (("unchanged", [kept]), ("with another narration", [again]), ("with a copy of 2 August", [kept, {**kept, "date": "2026-08-02"}])):
    print(f"C14, the line still applied, its entry {name}:", *old("C14", 2, given=g, ledger=base[:1] + book),
          "; the balance compared only:", *old("C14", 2, "identities in transit not looked at", given=g, ledger=base[:1] + book))
# C15 with the line of 3 July not applied, though only the longest statement has it
g = given_of("C15")
g["lines"][0].update(status="pending", entry_date=None)
g["other_rows"] = [{"proposal_id": ID + "PMD", "source_account": list(CK), "status": "pending", "date": "2026-07-03", "amount_cents": -2500, "currency": "EUR", "postings": [], "settlement_accounts": []}]
g["claims"], g["statements"][0]["line_keys"] = g["claims"][1:], []
print("C15, the line of 3 July open, held by the longest statement only:", *old("C15", 1, given=g, ledger=base[:1] + early[1:]))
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
# W23: the entry of an `unverified` row is lost, by the text's rule, by each half of it alone, and by the round before
SETS = {"the text": (), "in the claiming line's window only": ("a lost entry stays in its line's window",), "without the entries that may be it": ("a lost entry is looked for nowhere",),
        "without the counterparts": ("no counterpart of a lost entry waits",), "one entry with the hash is enough": ("one entry with the hash is enough",),
        **{s: (s,) for s in (UNBOOKED, ONEDAY, PLAIN, NAMELESS, "without the proposed postings", ONESIDED, CLAIMING, NETS)}, "round 6": V6, "round 5": V5}
HELD, differs = "the entry is claimed by an unverified row", set()


def lost_case(what, name, g, ledger):
    g["closing_balances"] = []
    told = {k: old(name, 1, *v, given=g, ledger=ledger)[0] for k, v in SETS.items()}
    differs.update(k for k, v in told.items() if v != told["the text"])
    print(f"  {what}:", *("held" if x == HELD else x for x in told["the text"]),
          "|", "; ".join(k + ": " + ", ".join("held" if x == HELD else x for x in v) for k, v in told.items() if v != told["the text"]) or "every rule says so")


def booked_to(r, account, cents=None):  # the postings of a two-posting row
    cents = r["amount_cents"] if cents is None else cents
    return [{"account": r["source_account"], "amount_cents": cents, "currency": "EUR"}, {"account": list(account), "amount_cents": -cents, "currency": "EUR"}]


def amount(g, n, cents):
    r = g["rows"][n]
    r["amount_cents"] = cents
    for ps in ("postings", "proposed_postings"):
        r[ps] = r[ps] and booked_to(r, r[ps][1]["account"])
    [l] = [l for l in g["lines"] if l["proposal_id"] == r["proposal_id"]]
    l["amount_cents"] = cents


print("W23, the entry of an `unverified` row is lost (the text's rule | where another one differs):")
book16, INCOME, SPENT = LEDGERS["C16", 1][0], ("Income", "Other"), ("Expenses", "Leisure")
lost_case("C16", "C16", given_of("C16"), book16)
g = given_of("C16")
amount(g, 0, -15000)
lost_case("C16, the batch's row of 150.00", "C16", g, book16)
g = given_of("C16")
g["rows"][0]["postings"] = booked_to(g["rows"][0], SPENT)
lost_case("C16, the user typed an expense over the proposed transfer", "C16", g, book16)
part = copy.deepcopy(g)
amount(part, 0, -15000)
lost_case("C16, the same over a proposed transfer of 150.00", "C16", part, book16)
g["rows"][0]["proposed_postings"] = g["rows"][0]["postings"]
lost_case("C16, an expense of 200.00 that nothing in the batch shows as a transfer", "C16", g, book16)
lost_case("C16, the same, the entry changed to 201.00", "C16", g, base + [entry("a" * 64, "2026-07-15", (CK, -20100), (SV, 20100))])
gift = copy.deepcopy(g)
gift["other_rows"][0]["postings"] = booked_to(g["other_rows"][0], INCOME)
lost_case("C16, the same, the entry was the user's income and is a transfer now", "C16", gift, book16)
lost_case("C16, the same, the entry was the user's income and still is", "C16", gift, base + [entry("a" * 64, "2026-07-15", (SV, 20000))])
FEE = {"account": ["Expenses", "Fees"], "amount_cents": 500, "currency": "EUR"}
paid = lambda day, more=0: base + [entry("a" * 64, day, (CK, -20500 - more), (SV, 20000 + more), (("Expenses", "Fees"), 500))]
for n, what in ((2, "second"), (3, "third")):
    lost_case(f"C16's {what} case", "C16", copy.deepcopy(docs["C16", n]), LEDGERS["C16", n][0])
typed = copy.deepcopy(docs["C16", 2])
typed["rows"][0]["postings"] = booked_to(typed["rows"][0], SPENT)
lost_case("C16's second case, the user typed an expense over the proposed transfer", "C16", typed, base + [gift16])
fee = copy.deepcopy(g)
amount(fee, 0, -20500)
fee["other_rows"][0]["postings"][1]["amount_cents"] = -20500
fee["other_rows"][0]["postings"].append(FEE)
lost_case("C16, the expense of 205.00, a fee included", "C16", fee, paid("2026-07-15"))
lost_case("C16, the same, the entry moved to 24 July", "C16", fee, paid("2026-07-24"))
lost_case("C16, the same, the entry changed to 201.00 and 206.00", "C16", fee, paid("2026-07-15", 100))
for c in (g, fee):  # the claiming row wrote the entry itself
    c["claims"][0]["entry"], c["lines"][1]["matched_entry"] = c["claims"][0]["proposal_id"], None
lost_case("the same expense of 200.00, the claiming row being a create out of the first account", "C16", g, book16)
lost_case("the one of 205.00, the claiming row being such a create with the fee", "C16", fee, paid("2026-07-15"))
lost_case("the same, its entry has only lost its `autobook-id`, the other bank's line is of 200.00", "C16", g, base + [entry("a" * 64, "2026-07-10", (CK, -20500), (SV, 20000), (("Expenses", "Fees"), 500))])
amount(fee, 0, -20800)
lost_case("the same, and the other bank's line is of 208.00", "C16", fee, base + [entry("a" * 64, "2026-07-10", (CK, -20500), (SV, 20000), (("Expenses", "Fees"), 500))])
fee["rows"][0]["date"] = fee["lines"][0]["date"] = "2026-07-18"
lost_case("the same line on 18 July, the entry moved to 20 July", "C16", fee, base + [entry("a" * 64, "2026-07-20", (CK, -20500), (SV, 20000), (("Expenses", "Fees"), 500))])
amount(g, 0, -5000)
lost_case("an expense of 50.00 beside it", "C16", g, book16)
g = given_of("C16")
g["rows"][0].update(date="2026-07-01")
g["lines"][0].update(date="2026-07-01")
lost_case("C16, the batch's row of 1 July, nine days before the claiming line", "C16", g, book16)
for what, day in (("12 July, in both windows", "2026-07-12"), ("24 July, in neither", "2026-07-24")):
    lost_case(f"C16, the entry moved to {what}", "C16", given_of("C16"), base + [entry("a" * 64, day, (CK, -20000), (SV, 20000))])
lost_case("C16, the entry deleted", "C16", given_of("C16"), base)
g = given_of("C16")
g["rows"][0].update(disposition="match_existing", postings=None, proposed_postings=[], bound_to_shown=None, match={"mode": "chosen", "identity": "a" * 64, "hash": "a" * 64})
lost_case("C16, a match to the entry on 13 July", "C16", g, base + [entry("a" * 64, "2026-07-13", (CK, -20000), (SV, 20000))])
lost_case("C16, a match to it on 4 July, before the claiming line's window", "C16", g, base + [entry("a" * 64, "2026-07-04", (CK, -20000), (SV, 20000))])
book17 = LEDGERS["C17", 1][0]
lost_case("C17", "C17", given_of("C17"), book17)
lost_case("C17, the entry deleted", "C17", given_of("C17"), base[:1])
g = given_of("C17")
g["claims"][0]["hash"] = None
lost_case("C17, no fingerprint recorded", "C17", g, book17)


def renamed(g, ident):  # the batch's match and create saw this entry instead
    was = g["rows"][0]["match"]["identity"]
    return json.loads(json.dumps(g).replace(was, ident)) | {"claims": [g["claims"][0], *json.loads(json.dumps(g["claims"][1:]).replace(was, ident))]}


g = renamed(given_of("C17"), "b" * 64)
lost_case("C17, the narration changed too, so the hash finds nothing", "C17", g, base[:1] + [entry("b" * 64, "2026-07-14", (CK, -4290))])
lost_case("C17, the entry moved to 20 July as well, out of the claiming line's window", "C17", g, base[:1] + [entry("b" * 64, "2026-07-20", (CK, -4290))])
lost_case("C17, an entry of the same amount two months later, which the batch saw", "C17", g | {
    "rows": [r | {"date": "2026-09-16"} for r in g["rows"]], "lines": g["lines"][:1] + [l | {"date": "2026-09-16"} for l in g["lines"][1:]]},
    base[:1] + [entry("b" * 64, "2026-09-15", (CK, -4290))])
g = renamed(given_of("C17"), "b" * 64)
amount(g, 0, -4390)
amount(g, 1, -4390)
lost_case("C17, the amount of the entry changed to 43.90, and the batch's rows are of 43.90", "C17", g, base[:1] + [entry("b" * 64, "2026-07-14", (CK, -4390))])
g = renamed(given_of("C17"), "b" * 64)
lost_case("C17, the hash finds the lost entry and the batch saw another one", "C17",
          g | {"rows": g["rows"][:1], "lines": g["lines"][:2], "claims": g["claims"]}, base[:1] + [lost17 | {"date": "2026-07-10"}, entry("b" * 64, "2026-07-19", (CK, -4290))])
for what, found in (("the user reworded one", [lost17]), ("the ledger has both and a third one by hand", [lost17, lost17])):
    g = renamed(given_of("C17"), "b" * 64)  # a second `unverified` create, identical to the claiming one, and a chosen match to the entry of another hash
    twin = {"proposal_id": ID + "PMZ"}
    g["rows"], g["rows"][0]["match"]["mode"] = g["rows"][:1], "chosen"
    g["other_rows"].append(g["other_rows"][0] | twin)
    g["lines"] = g["lines"][:2] + [g["lines"][0] | twin | {"line_key": "SYN-9996"}]
    g["claims"].append(g["claims"][0] | twin | {"entry": twin["proposal_id"]})
    lost_case(f"C17, two identical `unverified` creates that both lost their `autobook-id`; {what}", "C17", g, base[:1] + found + [entry("b" * 64, "2026-07-14", (CK, -4290))])
for what, marks in (("has completed", [{"account": list(CK), "currency": "EUR", "through_date": "2026-07-31", "bank_balance_cents": 130000,
                                        "ledger_balance_cents": 130000, "in_transit": [], "statement_sha256": "0" * 64}]), ("is not known", [])):
    g = given_of("C16")  # the claiming row's own account, one line later
    g["rows"][0].update(source_account=list(SV), date="2026-07-11", amount_cents=20000, disposition="match_existing", postings=None, proposed_postings=[],
                        bound_to_shown=None, match={"mode": "search", "identity": ID + "PMV", "hash": "sent"})
    g["lines"][0].update(source_account=list(SV), date="2026-07-11", amount_cents=20000, matched_entry=ID + "PMV")
    g["bookmarks"] = marks
    g["other_rows"][0]["postings"][1]["account"] = list(INCOME)  # another entry than the transfer that the line matches
    lost_case(f"a line of 11 July in the claiming account, matched to a transfer whose first side's statement {what}", "C16", g,
              base + [entry(ID + "PMV", "2026-07-11", (CK, -20000), (SV, 20000), fp="sent")])
g = given_of("C17")
g["rows"], g["lines"], g["claims"] = g["rows"][1:], g["lines"][:1] + g["lines"][2:], g["claims"][:1]
g["rows"][0].update(date="2026-07-22", bound_to_shown=False)
g["rows"][0]["shown"]["exact"][0]["entries"] = []
g["lines"][1]["date"] = "2026-07-22"
lost_case("C17, a create of 22 July that finds no such entry", "C17", g, book17)
amount(g, 0, -5000)
g["rows"][0]["date"] = g["lines"][1]["date"] = "2026-07-17"
lost_case("C17, a create of 50.00 on 17 July", "C17", g, book17)
# a matched entry in two currencies, deleted, and the line in the other currency, approved as income
g = given_of("C16")
g["rows"][0].update(source_account=list(CK), currency="GBP", amount_cents=17000)
for ps in ("postings", "proposed_postings"):
    g["rows"][0][ps] = [p | {"currency": "GBP"} for p in booked_to(g["rows"][0], INCOME)]
g["lines"][0].update(currency="GBP", amount_cents=17000)
g["other_rows"][0].update(amount_cents=-20000, postings=[{"account": list(SV), "amount_cents": -20000, "currency": "EUR"}, {"account": list(CK), "amount_cents": 17000, "currency": "GBP"}])
lost_case("a matched entry of -200.00 EUR and +170.00 GBP, deleted, and the line in pounds as income", "C16", g, base)
# C20: the entry is there with another narration, its line's own account is the settlement account, and a movement in another currency
g = given_of("C20")
lost_case("C20", "C20", g, LEDGERS["C20", 1][0])
g["rows"][0].update(date="2026-07-20")
g["lines"][0].update(date="2026-07-20")
lost_case("C20, the settlement account's line of 20 July, on the last day that the entry can reach", "C20", g, LEDGERS["C20", 1][0])
g["rows"][0].update(date="2026-07-21")
g["lines"][0].update(date="2026-07-21")
lost_case("C20, its line of 21 July", "C20", g, LEDGERS["C20", 1][0])
g["lines"].append({**g["lines"][0], "line_key": "SYN-9994", "proposal_id": ID + "PMT", "date": "2026-07-17", "amount_cents": -100, "status": "pending"})
g["other_rows"].append({**g["other_rows"][0], "proposal_id": ID + "PMT", "source_account": list(CASH), "status": "pending", "date": "2026-07-17", "amount_cents": -100, "postings": [], "settlement_accounts": []})
lost_case("C20, the same beside another line of that account, of 17 July", "C20", g, LEDGERS["C20", 1][0])
# a hand-written trade that stood five days after its line, deleted; its securities are not in cents, so its row does not show them
g = given_of("C5")
[r], [other], day_of = g["rows"], g["other_rows"], {ID + "PMU": "2026-07-02", ID + "PMV": "2026-07-11"}
r["date"] = g["lines"][0]["date"] = "2026-07-15"
g["lines"] = g["lines"][:1] + [g["lines"][1] | {"line_key": k, "proposal_id": k, "date": d, "amount_cents": c} for (k, d), c in zip(day_of.items(), (-10500, -100))]
g["other_rows"] = [other | {"proposal_id": k, "date": d, "amount_cents": c} for (k, d), c in zip(day_of.items(), (-10500, -100))]
g["other_rows"][0].update(status="unverified", settlement_accounts=[list(CASH)], postings=[{"account": list(CASH), "amount_cents": -10500, "currency": "EUR"}, {"account": ["Expenses", "Fees"], "amount_cents": 500, "currency": "EUR"}])
g["claims"] = [{"account": list(CASH), "currency": "EUR", "entry": "e" * 64, "proposal_id": ID + "PMU", "status": "unverified", "hash": "e" * 64}]
lost_case("C5 on 15 July, a line of 11 July, and a hand-written trade that the line of 2 July matched, deleted", "C5", g, LEDGERS["C5", 1][0])
for k in SETS:
    if k not in differs and k != "the text":
        problems.append(f"no case shows what is different {k!r}")
# completion, with two currencies: what is asserted, stated, booked or outstanding in each
print("C18, which statements complete (the text's rule | one currency is enough):")


def two_case(what, g, ledger=None):
    print(f"  {what}:", *(" ".join(map(str, old("C18", 1, *rules, given=g, ledger=ledger)[1:])) + x for rules, x in (((), " |"), (("one currency is enough",), ""))))


two_case("as it is", given_of("C18"))
g = given_of("C18")
g["statements"], g["closing_balances"], g["coverage"][0]["ranges"] = g["statements"][:1], g["closing_balances"][:1], g["coverage"][0]["ranges"][:1]
g["lines"], g["claims"] = g["lines"][:2], g["claims"][:1]
two_case("without the second statement", g, two[:3])
g = given_of("C18")
g["lines"][1].update(status="pending", entry_date=None)
g["claims"] = g["claims"][1:]
g["other_rows"] = [{"proposal_id": g["lines"][1]["proposal_id"], "source_account": list(CK), "status": "pending", "date": "2026-07-14", "amount_cents": -4290, "currency": "EUR", "postings": [], "settlement_accounts": []}]
two_case("the line of 14 July, in euros, not booked", g, [e for e in two if not e["id"].endswith("PMM")])
g = given_of("C18")
g["statements"].insert(0, {"source_account": list(CK), "statement_sha256": "1" * 64, "currencies": ["EUR"], "line_keys": []})
g["coverage"][0]["ranges"].insert(0, {"statement_sha256": "1" * 64, "from": "2026-07-01", "to": "2026-07-07", "periodless": False})
g["closing_balances"].insert(0, {"statement_sha256": "1" * 64, "account": list(CK), "currency": "EUR", "date": "2026-07-07", "amount_cents": 150000})
two_case("a statement of 1 to 7 July before them, in euros", g)
two_case("the same, with the withdrawal", g, two + [cash18])
g = given_of("C18")
g["statements"][1]["currencies"] = ["EUR", "GBP"]
g["coverage"][1]["ranges"].append({**g["coverage"][0]["ranges"][1]})
two_case("the second carries pounds too and states none", g)
# C19: what the bookmark in pounds has passed
print("C19, a balance on or before the bookmark (the text's rule | it is asserted again | the bookmark confirms no statement | both, as in round 6):")
told19 = set()


def marked_case(what, g, ledger=None):
    each = [old("C19", 1, *rules, given=g, ledger=ledger)[1:] for rules in ((), (AGAIN,), (ALONE,), (AGAIN, ALONE))]
    told19.update(n for n, x in enumerate(each) if x != each[0])
    print(f"  {what}:", " | ".join("the same" if n and x == each[0] else " ".join(map(str, x)) for n, x in enumerate(each)))


marked_case("as it is", given_of("C19"))
g = given_of("C19")
g["closing_balances"][0].update(date="2026-07-31", amount_cents=28000)
marked_case("the balance in pounds is of 31 July and agrees", g)
g = given_of("C19")
g["closing_balances"][0]["amount_cents"] = 28000
marked_case("the balance in pounds is of 15 July and agrees", g)
g = given_of("C19")
g["closing_balances"] = [g["closing_balances"][0] | {"currency": "EUR", "amount_cents": 147500}, g["closing_balances"][1]]
marked_case("the first statement is in pounds and states its balance in euros", g)
g = given_of("C19")
g["bookmarks"][1].update(through_date="2026-07-14", bank_balance_cents=30000, in_transit=["9" * 64])
marked_case("the bookmark in pounds is of 14 July, with the payment in transit", g)
marked_case("the user has changed the pounds of June since", given_of("C19"), [e if e["id"] != "pounds" else entry("pounds", "2020-01-01", (UK, 29000)) for e in two19])
g = given_of("C19")
g["bookmarks"][0].update(through_date="2026-07-15", bank_balance_cents=147500, ledger_balance_cents=147500)
g["closing_balances"] = g["closing_balances"][:1]
marked_case("the user has moved the bookmark in euros to 15 July, and the second statement states no balance", g)
g = given_of("C19")
g["statements"].append({"source_account": list(CK), "statement_sha256": "2" * 64, "currencies": ["GBP"], "line_keys": []})
g["coverage"][1]["ranges"].append({"statement_sha256": "2" * 64, "from": "2026-08-01", "to": "2026-08-31", "periodless": False})
g["closing_balances"].append({"statement_sha256": "2" * 64, "account": list(CK), "currency": "GBP", "date": "2026-08-31", "amount_cents": 28000})
marked_case("a statement of August in pounds after them", g)
g["closing_balances"][1]["amount_cents"] += 100
marked_case("the same, and the balance in euros does not agree", g)
g["closing_balances"].pop(1)
marked_case("the same, and none is stated in euros", g)
need(told19 == {1, 2, 3}, "C19: an earlier rule that no case tells apart")
print("the user has moved a bookmark forward over a statement whose lines an earlier batch booked (the text's rule | without the words on such a line | as in round 6):")
g = given_of("C13")  # the line of the entry is applied and unmoved, and the statement ends where the bookmark is now
[first, second] = [l["date"] for l in g["lines"]]
at_line = [base[0], entry(g["claims"][0]["entry"], first, (CK, g["lines"][0]["amount_cents"]), fp=g["claims"][0]["hash"])]
g["lines"][0]["entry_date"] = first
g["bookmarks"][0].update(through_date=first, bank_balance_cents=150000 + g["lines"][0]["amount_cents"], ledger_balance_cents=150000 + g["lines"][0]["amount_cents"])
for what, day_of in (("the statement goes on after it", None), ("the statement ends on that day", first)):
    if day_of:
        g["coverage"][0]["ranges"][0]["to"] = g["closing_balances"][0]["date"] = day_of
        g["closing_balances"][0]["amount_cents"] = 150000 + g["lines"][0]["amount_cents"]
        g["statements"][0]["line_keys"] = g["statements"][0]["line_keys"][:1]
        g["lines"][1]["proposal_id"] = g["rows"][0]["proposal_id"]
    each = [old("C13", 1, *rules, given=g, ledger=at_line)[1:] for rules in ((), (PASSED,), V6)]
    print(f"  {what}:", " | ".join(" ".join(map(str, x)) for x in each))
    need(each[0] != each[1], f"a bookmark moved forward, {what}: the words on such a line make no difference")
print("the user has moved a bookmark forward over a line that is not applied, or over an entry in transit that the directive does not name (the text's rule | as in round 6):")


def over_case(what, day, held, book, status="pending", hers=None):
    """C13's lines are of 14 July, -42.90, and 21 July, -12.00, the second in the batch. The bookmark is now of `day`, where the ledger held `held` less than 1500.00."""
    g = given_of("C13")
    line = g["lines"][0]
    if hers is None and status != "applied":
        line.update(status=status, entry_date=None)
        g["claims"] = [c for c in g["claims"] if c["proposal_id"] != line["proposal_id"]]
    elif hers:  # a match to an entry of the user's, which has another content hash now
        line.update(matched_entry=hers, entry_date=None)
        g["claims"][0].update(entry=hers, hash=hers)
    bank = sum(l["amount_cents"] for l in g["lines"] if l["date"] <= day)
    g["bookmarks"][0].update(through_date=day, bank_balance_cents=150000 + bank, ledger_balance_cents=150000 - held)
    each = [old("C13", 1, *rules, given=g, ledger=base[:1] + book) for rules in ((), (OVER, UNNAMED), (OVER,), (UNNAMED,))]
    print(f"  {what}:", " | ".join(" ".join(map(str, x)) for x in each[:2]))
    need(not any("failed" in x for x in each[0][1]), f"{what}: a batch rolled back")
    told_over.update(n for n, x in enumerate(each) if x != each[0])
    return each[:2]


told_over = set()
mine = lambda day, *cents: [entry(f"by hand {n}", day, (CK, c), (SPENT, -c)) for n, c in enumerate(cents)]
over = [
    over_case("the user has booked it by hand on 2 July, too early for the line", "2026-07-14", 4290, mine("2026-07-02", -4290)),
    over_case("booked by hand in two entries", "2026-07-14", 4290, mine("2026-07-14", -4000, -290)),
    over_case("booked by hand, the line rejected", "2026-07-14", 4290, mine("2026-07-14", -4290), "rejected"),
    over_case("booked by hand after the bookmark", "2026-07-14", 0, mine("2026-07-16", -4290)),
    over_case("not booked", "2026-07-14", 0, []),
    over_case("matched, and the entry has another narration since", "2026-07-14", 4290, mine("2026-07-14", -4290), hers="b" * 64),
]
first_booked = [entry(given_of("C13")["claims"][0]["entry"], "2026-07-14", (CK, -4290), fp=given_of("C13")["claims"][0]["hash"])]
over += [
    over_case("it is the batch's own line, and the user has booked it by hand", "2026-07-21", 5490, first_booked + mine("2026-07-21", -1200), "applied"),
    over_case("it is the batch's own line, and the other account's statement has booked it as a transfer", "2026-07-21", 5490,
              first_booked + [entry(ID + "PZZ", "2026-07-20", (SV, 1200), (CK, -1200))], "applied"),
    over_case("the batch's own line is of the day after it, and its entry, written by hand, is not named", "2026-07-20", 5490, first_booked + mine("2026-07-20", -1200), "applied"),
]
need([x[0] for x, _ in over[-3:]] == [["needs a match decision"]] * 3, "a line whose entry a moved bookmark has passed is booked twice")
need(all(x[0] == ["created"] and x[1][0] in ("reconciled_period_changed", "candidate") for x, _ in over[:-3]), "a balance over a line under a moved bookmark")
need(all(x[2] == y[2] == "completed 0" for x, y in over), "a statement completes over a line that is not applied")
need(told_over == {1, 2, 3}, "a moved bookmark: one of the two conditions that no case tells apart")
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
g["statements"][1]["line_keys"].remove("SYN-0020")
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
    need(ident == "W%02d" % (n if n < 63 else 78 if n == 63 else n - 1), f"{ident}: out of sequence")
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
    "`unverified` row claims": SEARCH + OWN + ORIGIN + SETTLE + "rows.match.identity rows.proposed_postings other_rows",
    "passes the trade predicate": BLIND + "rows.match rows.trade_line clearing_accounts",
    "line's `search` match is not trade": TRADE + "rows.match rows.trade_line rows.source_account",
    "The full FX-leg gate": GATE + "rows.match rows.proposed_postings rows.source_account",
    "**proposed** for a row": GATE + "rows.gate rows.proposed_postings", "**saved** for a create": GATE + "rows.gate rows.postings",
    "finds no candidate in its source account": SEARCH + "lines rows.bound_to_shown", "In that search an entry": BLIND + "lines rows.bound_to_shown",
    "held to a shown set are exactly": BLIND + OWN + "lines " + SHOWN, "finds no trade evidence": SEARCH + "lines " + TRADE + SHOWN,
    "claimed or not, in either account": BLIND + OWN + "lines " + SHOWN, "A split's postings into": OWN + SHOWN,
    "amount-independent transfer screen of": SEARCH + OWN + ORIGIN + "rows.shown.transfer", "settlement evidence is what": SETTLE + "rows.shown.settlement",
    "that the gate excludes, or": PAIR + GATE + "rows.proposed_postings rows.gate other_rows",
    "more than one possible counterpart": PAIR + GATE + "rows.proposed_postings rows.gate other_rows",
    "Of two creates of the batch": PAIR + "accounts.order", "The same comparison with": PAIR + "accounts.order rows.proposed_postings other_rows",
    "adds a second candidate": SEARCH + "rows.match rows.postings rows.proposal_id",
    "exact or transfer baseline": SEARCH + OWN + ORIGIN + "rows.shown.exact rows.shown.transfer rows.proposal_id",
    "enters another selected row's": "rows.source_account rows.date lines rows.trade_line rows.postings rows.shown.settlement rows.proposal_id " + TRADE,
    "Every day of the open period": CLOSE + "coverage bookmarks lines", "No outstanding line, and": CLOSE + ORIGIN + "unrelated",
    "No such line, on a settlement": CLOSE + ORIGIN + TRADE + "unrelated", "For each counterpart posting": CLOSE + ORIGIN + "coverage",
    "compared with the ledger and not asserted": CLOSE + "bookmarks", "is the one the bookmark records": CLOSE + ORIGIN, "is unevidenced": CLOSE + ORIGIN + "coverage",
    "counts by the date of its entry": CLOSE + ORIGIN, "is the **expected balance**": CLOSE + ORIGIN + "coverage",
    "A statement completes:": CLOSE + ORIGIN + "statements coverage", "asserted closing balance of its own": CLOSE + ORIGIN + "statements coverage",
}
for part, needed in NEEDS.items():
    found = [cells(l) for l in table if part.replace("matched entry", "That entry") in cells(l)[2]]
    need(len(found) == 1, f"{len(found)} checks with the words {part!r}")
    c = found[0] if found else [part] + [""] * 5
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

need(all(len(l) <= 100 for t in re.findall(r"^```json\n(.*?)^```$", spec, re.M | re.S) for l in t.splitlines()), "a line of an example is too long")
print("checks:", len(table))
print("0005 line of each check's quote:", " ".join(cites))
print("PROBLEMS:", len(problems))
for p in problems:
    print(" -", p)
~~~~

## Around a lost entry

`python3 -I lost.py`, beside `check.py`, from the root of the target tree. Its output:

~~~~text
a line of the user's two accounts: cases: 53198, waiting before the edit: 20244, wrong if the row goes on after it: 25982
a line of the settlement account: cases: 2070, waiting before the edit: 792, wrong if the row goes on after it: 0
the text: released by the edit: 0 (0 of them in the settlement account); wrong, but they went on before too: 7372; newly held: 18982 (8686 could go on)
     636 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer
     840 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer
    3960 wrong, went on before too: created, the two lines are 8 days apart
     504 wrong, went on before too: matched, the claiming account; its amount changed
     152 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer
     504 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed
     152 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer
     624 wrong, went on before too: matched, the two lines are 8 days apart
the draft of attempt 6: released by the edit: 396 (396 of them in the settlement account); wrong, but they went on before too: 8452; newly held: 14222 (5006 could go on)
     198 released: the entry moved it by half a cent
     198 released: the entry moved it by two that cancel out
     520 wrong, went on before too: created as an expense, the other account; its amount as it was
     636 wrong, went on before too: created as an expense, the other account; its amount as it was, its other account changed, booked as no transfer
     560 wrong, went on before too: created as an expense, the other account; its amount changed
     840 wrong, went on before too: created as an expense, the other account; its amount changed, its other account changed, booked as no transfer
    3960 wrong, went on before too: created, the two lines are 8 days apart
     504 wrong, went on before too: matched, the claiming account; its amount changed
     152 wrong, went on before too: matched, the claiming account; its amount changed, booked as no transfer
     504 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed
     152 wrong, went on before too: matched, the claiming account; its amount changed, its other account changed, booked as no transfer
     624 wrong, went on before too: matched, the two lines are 8 days apart
only the batch's row can show the transfer, as in that draft: released by the edit: 0 (0 of them in the settlement account); wrong, but they went on before too: 8452; newly held: 14582 (5366 could go on)
the same, or the amount booked in the other account: released by the edit: 0 (0 of them in the settlement account); wrong, but they went on before too: 8184; newly held: 14850 (5366 could go on)
only the claiming row can show it: released by the edit: 0 (0 of them in the settlement account); wrong, but they went on before too: 9132; newly held: 17222 (8686 could go on)
without the possible counterparts: released by the edit: 0 (0 of them in the settlement account); wrong, but they went on before too: 12916; newly held: 10118 (5366 could go on)
settlement evidence by the sums, as in that draft: released by the edit: 396 (396 of them in the settlement account); wrong, but they went on before too: 7372; newly held: 18622 (8326 could go on)
without the entry as it was booked: released by the edit: 6866 (742 of them in the settlement account); wrong, but they went on before too: 8546; newly held: 13726 (4604 could go on)
a matched entry only on the day of the claiming line: released by the edit: 1308 (192 of them in the settlement account); wrong, but they went on before too: 8546; newly held: 14850 (5728 could go on)
a matched entry on its own day, if a field had it: released by the edit: 0 (0 of them in the settlement account); wrong, but they went on before too: 8546; newly held: 13726 (4604 could go on)
without the entries that may be the lost one: released by the edit: 44 (0 of them in the settlement account); wrong, but they went on before too: 9666; newly held: 16492 (8490 could go on)
these only in the claiming line's window: released by the edit: 32 (0 of them in the settlement account); wrong, but they went on before too: 7976; newly held: 18298 (8606 could go on)
these not in the transfer screen: released by the edit: 0 (0 of them in the settlement account); wrong, but they went on before too: 7520; newly held: 18734 (8586 could go on)
~~~~

Its text:

~~~~python
"""python3 -I lost.py: W23 over every combination of two small worlds (the model of check.py has to lie beside it).

The first world. One entry of 200.00, booked for the line of one account, whose row is now `unverified`: a transfer to the user's other account, with or
without a fee of 5.00, or no transfer. The row wrote it on the day of its line, matched it by its hash (a hand-written one), or matched it by its ID (the
other account's row wrote it); a matched one stands on the line's day or four days later. The user has then edited the entry so that no entry has its
identity: the ID removed, moved, reworded, another amount, another other account, in every combination.

The batch has one more row, up to eight days before or after that line, approved over whatever its screens show, so that only a hard hold can stop it:
a line of the other account (the same amount, 5.00 less for the other bank's fee, or an expense of 50.00 that has nothing to do with it), created as a
transfer or as an expense or matched to the entry; or a second line of the claiming account, created or matched.

The second world. The row is that of a fee of 9.90 in one account, and its entry also moved the settlement account or did not: by one amount, by two that
cancel out, by half a cent, or in another currency. The user deletes it, or takes these postings out. The batch has a line of the settlement account.

Each row is tried with the entry as it was and after the edit. A row that waits before and goes on after has been released by the edit, which 0005
forbids. Beside that, in the first world a row is wrong if it goes on where a line matches the entry, or where the other side of the transfer is created
although the entry still moves that account, or creates the claiming account's movement a second time.
"""
import contextlib, datetime, io, itertools, pathlib
from collections import Counter
from fractions import Fraction

here = pathlib.Path(__file__).resolve().parent
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile((here / "check.py").read_text(encoding="utf-8").split("\nbase = [opening(")[0], "check.py", "exec"), ns)
Run, net, CK, SV, CASH = ns["Run"], ns["net"], ns["CK"], ns["SV"], ns["CASH"]
BOTH, BARE, UNBOOKED, NAMELESS, AMOUNTS, ONEDAY, ONESIDED, CLAIMING, NETS, PLAIN = (
    ns[k] for k in ("BOTH", "BARE", "UNBOOKED", "NAMELESS", "AMOUNTS", "ONEDAY", "ONESIDED", "CLAIMING", "NETS", "PLAIN"))
FEES, SPENT, INCOME, CLEAR = ("Expenses", "Fees"), ("Expenses", "Leisure"), ("Income", "Other"), ("Assets", "Broker", "Clearing")
KNOWN = "the day of the matched entry is known"
RULES = {
    "the text": (),
    "the draft of attempt 6": (ONESIDED, NETS),
    "only the batch's row can show the transfer, as in that draft": (ONESIDED,),
    "the same, or the amount booked in the other account": (ONESIDED, AMOUNTS),
    "only the claiming row can show it": (CLAIMING,),
    "without the possible counterparts": ("no counterpart of a lost entry waits",),
    "settlement evidence by the sums, as in that draft": (NETS,),
    "without the entry as it was booked": (UNBOOKED,),
    "a matched entry only on the day of the claiming line": (ONEDAY,),
    "a matched entry on its own day, if a field had it": (KNOWN,),
    "without the entries that may be the lost one": ("a lost entry is looked for nowhere",),
    "these only in the claiming line's window": ("a lost entry stays in its line's window",),
    "these not in the transfer screen": (NAMELESS,),
}
day = lambda n: (datetime.date(2026, 7, 15) + datetime.timedelta(n)).isoformat()


def made(ident, n, ps, text=""):
    return {"id": ident or "h:" + repr((n, ps, text)), "fp": "h:" + repr((n, ps, text)), "date": day(n), "ps": tuple(ps)}


def dress(ps):
    return [dict(account=list(a), amount_cents=c, currency="EUR") for a, c in ps]


def row(pid, src, n, cents, ps, match=None):
    return dict(proposal_id=pid, source_account=list(src), date=day(n), amount_cents=cents, currency="EUR", postings=None if match else dress(ps),
                proposed_postings=[] if match else dress(ps), match=match, bound_to_shown=None if match else True, gate=[], trade_line=False, was_applied=False,
                applied_entry=None, shown=dict(settlement=[] if src == CASH else None))


def line(r, status):
    return {k: r[k] for k in ("source_account", "proposal_id", "date", "amount_cents", "currency")} | dict(
        line_key=r["proposal_id"], status=status, matched_entry=None, entry_date=None)


def cases():
    for was, claim, how, at in itertools.product(("a transfer", "a transfer with a fee", "no transfer"), (SV, CK), ("wrote it", "matched it by hash", "matched it by ID"), (0, 4)):
        if was == "no transfer" and how == "matched it by ID" or how == "wrote it" and at:
            continue
        fee, there, plain = 500 * (was == "a transfer with a fee"), CK if claim == SV else SV, INCOME if claim == SV else SPENT
        sums = {CK: -20000 - fee, SV: 20000}
        booked = [(claim, sums[claim]), (plain if was == "no transfer" else there, sums[there])] + [(FEES, fee)] * bool(fee)
        pid = {"wrote it": "AB-C", "matched it by hash": None, "matched it by ID": "AB-O"}[how]
        for moved, text, more, other in itertools.product((-20, -9, -4, 0, 4, 9, 20), ("", "x"), (0, 100), (False, True)):
            if pid is None and not (moved or text or more or other):
                continue  # nothing changed, so it is not lost
            now = [(a, c + (0 if a == FEES else more if c > 0 else -more)) for a, c in booked]
            now = [({there: plain, plain: there}.get(a, a) if other else a, c) for a, c in now]
            before, after = made(pid, at, booked), made(None, at + moved, now, text)
            edit = ("its amount changed" if more else "its amount as it was") + (", its other account changed" if other else "") + (", booked as no transfer" if was == "no transfer" else "")
            claiming = row("AB-C", claim, 0, sums[claim], booked) | {"settlement_accounts": []}
            claims = [dict(account=list(claim), currency="EUR", entry=before["id"], proposal_id="AB-C", status="unverified", hash=before["fp"])]
            for gap in (-8, -5, -2, 0, 2, 5, 8):
                batch, seen = [(claim, sums[claim], "created")], abs(at + moved - gap) <= 5
                batch += [(claim, net(now, claim), "matched")] * seen + [(there, net(now, there), "matched")] * (seen and net(now, there) != 0)
                if how != "matched it by ID":  # else the other account's row is applied already
                    batch += [(there, sums[there] - less, form) for less in (0, 500) for form in ("created as a transfer", "created as an expense")]
                batch += [(there, 5000 if sums[there] > 0 else -5000, "another payment, created")]
                for src, cents, form in batch:
                    ps = [(src, cents), (claim, -cents)] if form == "created as a transfer" else [(src, cents), (SPENT, -cents)]
                    r = row("AB-R", src, gap, cents, ps, dict(mode="chosen", identity=after["id"], hash=after["fp"]) if form == "matched" else None)
                    wrong = form == "matched" or form.startswith("created as") and (net(now, there) != 0 or net(ps, claim) != 0 and net(now, claim) != 0)
                    what = f"{form.split(' as ')[0]}, the two lines are 8 days apart" if abs(gap) == 8 else f"{form}, {'the other' if src == there else 'the claiming'} account; {edit}"
                    yield "a line of the user's two accounts", wrong, what, r, claiming, claims, before, after


def settled():
    moves = {"one amount": [(CASH, -30000), (SPENT, 30000)], "two that cancel out": [(CASH, -30000), (CASH, 30000)], "half a cent": [(CASH, Fraction(1, 2)), (SPENT, -Fraction(1, 2))],
             "another currency": [(CASH + ("@GBP",), -30000), (SPENT, 30000)], "nothing": []}
    for (what, more), at, gone, gap, cents in itertools.product(moves.items(), (-5, 0, 3), (True, False), range(-11, 12), (-30000, -990, 700)):
        fee = [(CK, -990), (FEES, 990)]
        before = made(None, at, fee + more)
        after = None if gone else made(None, at, fee, "without them")
        sums = Counter()
        for a, c in fee + more:
            sums[a] += c
        booked = [dict(account=list(ns["whole"](a)), amount_cents=int(c), currency=ns["money"](a)) for a, c in sums.items() if c and c == int(c)]
        claiming = row("AB-C", CK, 0, -990, fee) | {"postings": booked, "settlement_accounts": [list(CASH)] if more else []}
        claims = [dict(account=list(CK), currency="EUR", entry=before["id"], proposal_id="AB-C", status="unverified", hash=before["fp"])]
        r = row("AB-R", CASH, gap, cents, [(CASH, cents), (CLEAR, -cents)]) | {"trade_line": True}
        yield "a line of the settlement account", False, f"the entry moved it by {what}", r, claiming, claims, before, after


START = [made(None, -900, [(CK, 900000), (INCOME, -900000)]), made(None, -900, [(SV, 900000), (INCOME, -900000)])]


class Known(Run):
    def booked(self, c, o):
        return [e for e in super().booked(c, o) if e["date"] == self.d["day"]]


def told(r, claiming, claims, entry, rules, booked=None):  # what becomes of the row, approved over whatever its screens show with this entry in the ledger
    r = r | {"match": r["match"] and dict(mode="chosen", identity=entry["id"], hash=entry["fp"])}
    ledger = START + [entry] * bool(entry)
    given = dict(rows=[r], other_rows=[{k: claiming[k] for k in ("proposal_id", "source_account", "date", "amount_cents", "currency", "postings", "settlement_accounts")} | {"status": "unverified"}],
                 lines=[line(claiming, "unverified"), line(r, "approved")], claims=claims, bookmarks=[], statements=[], coverage=[],
                 clearing_accounts=[dict(account=list(CLEAR), source_account=list(CASH), currency="EUR", state="active")], closing_balances=[], unrelated=[],
                 accounts=[dict(account=list(a), kind="source", order=n, statement_currencies=["EUR"]) for n, a in enumerate((CK, SV, CASH))])
    r["shown"] = {"settlement": r["shown"]["settlement"]} | {
        k: [dict(account=list(a), entries=[dict(identity=i, fingerprint=f, count=1) for i, f in v]) for (kind, a), v in Run(given, ledger).screens(r, ledger).items() if kind == k]
        for k in ("exact", "transfer") + ("settlement",) * (r["shown"]["settlement"] is not None)}
    [(_, status, reason)] = (Known if KNOWN in rules else Run)(given | {"day": booked}, ledger, (), rules).rows()
    return status, reason


found, total, HOLD = {name: Counter() for name in RULES}, {}, "the entry is claimed by an unverified row"
for world, wrong, what, r, claiming, claims, before, after in itertools.chain(cases(), settled()):
    waited = told(r, claiming, claims, before, ())[1] == HOLD  # as long as the entry is found, every rule here says the same
    sums = total.setdefault(world, Counter())
    sums["cases"] += 1
    sums["waiting before the edit"] += waited
    sums["wrong if the row goes on after it"] += wrong
    for name, rules in RULES.items():
        status, reason = told(r, claiming, claims, after, rules, before["date"])
        if status in ("created", "matched"):
            found[name]["released" if waited else "went on before too"] += 1
            found[name][f"released there: {world}"] += waited
            if wrong or waited and world.endswith("the settlement account"):
                found[name][("released: " if waited else "wrong, went on before too: ") + what] += 1
        elif reason != HOLD:
            found[name][f"other: {status} {reason}"] += 1
        elif not waited:
            found[name]["newly held, wrong if it went on" if wrong else "newly held, though it could go on"] += 1
for world, sums in total.items():
    print(world + ":", ", ".join(f"{k}: {n}" for k, n in sums.items()))
for name, c in found.items():
    count = lambda start: sum(n for k, n in c.items() if k.startswith(start))
    print(f"{name}: released by the edit: {c['released']} ({c['released there: a line of the settlement account']} of them in the settlement account); "
          f"wrong, but they went on before too: {count('wrong, ')}; newly held: {count('newly')} ({c['newly held, though it could go on']} could go on)")
    for k, n in sorted(c.items()):
        if k.startswith("other") or name in ("the text", "the draft of attempt 6") and k.startswith(("released: ", "wrong, ")):
            print(f"   {n:5} {k}")
assert not ns["problems"], ns["problems"][:3]
~~~~

## Two currencies, and a bookmark inside the period

`python3 -I two.py 30000`, run in the same way. Its output:

~~~~text
the text: 
    30000 worlds 
        0 balances after it that count as already reconciled 
    57300 statements completed 
        0 a new bookmark on or before the current one 
        0 completed with a currency that neither the bookmark nor a balance confirms 
        0 completed without a bookmark in one of its currencies 
      445 completed before an earlier one of the same currency, the bookmark moved by hand 
        0 a new bookmark over a line that is not booked 
        0 left open although a new bookmark covers its days in a currency 
        0 left open although every line is booked and a bookmark, the current or a new one, has passed its days in each currency 
        0 balances deferred over a posting that a line of the account created 
        0 not what the second reading completes 
    13562 completed over a bookmark that was there 
     6321 completed without a new bookmark, the bookmark moved by hand 
        0 completed before an earlier one of the same currency 
        0 completed without a new bookmark 
    10926 balances on or before the bookmark 
        0   of these not `already_reconciled` with the ledger's difference 
     1436   of these with a difference
the draft of attempt 6: 
    30000 worlds 
        0 balances after it that count as already reconciled 
    42495 statements completed 
     1579 a new bookmark on or before the current one 
        0 completed with a currency that neither the bookmark nor a balance confirms 
        0 completed without a bookmark in one of its currencies 
        0 completed before an earlier one of the same currency, the bookmark moved by hand 
        0 a new bookmark over a line that is not booked 
        0 left open although a new bookmark covers its days in a currency 
     4276 left open although every line is booked and a bookmark, the current or a new one, has passed its days in each currency 
     9270 balances deferred over a posting that a line of the account created 
        0 completed before an earlier one of the same currency 
    10119 balances on or before the bookmark 
    10119   of these not `already_reconciled` with the ledger's difference 
     1080   of these with a difference 
      588 a batch rolled back
a line on or before the bookmark is not applied: 
    30000 worlds 
        0 balances after it that count as already reconciled 
    48932 statements completed 
        0 a new bookmark on or before the current one 
        0 completed with a currency that neither the bookmark nor a balance confirms 
        0 completed without a bookmark in one of its currencies 
      910 completed before an earlier one of the same currency, the bookmark moved by hand 
        0 a new bookmark over a line that is not booked 
        0 left open although a new bookmark covers its days in a currency 
     3020 left open although every line is booked and a bookmark, the current or a new one, has passed its days in each currency 
        0 balances deferred over a posting that a line of the account created 
        0 completed before an earlier one of the same currency 
    10926 balances on or before the bookmark 
        0   of these not `already_reconciled` with the ledger's difference 
     1436   of these with a difference
a bookmark moved over a line that is not applied, or over an entry that the directive does not name, changes nothing: 
    30000 worlds 
        0 balances after it that count as already reconciled 
    57106 statements completed 
        0 a new bookmark on or before the current one 
        0 completed with a currency that neither the bookmark nor a balance confirms 
        0 completed without a bookmark in one of its currencies 
      373 completed before an earlier one of the same currency, the bookmark moved by hand 
        0 a new bookmark over a line that is not booked 
        0 left open although a new bookmark covers its days in a currency 
        0 left open although every line is booked and a bookmark, the current or a new one, has passed its days in each currency 
        0 balances deferred over a posting that a line of the account created 
        0 completed before an earlier one of the same currency 
    10522 balances on or before the bookmark 
        0   of these not `already_reconciled` with the ledger's difference 
     1303   of these with a difference 
      321 a batch rolled back
only a line that is not applied counts: 
    30000 worlds 
        0 balances after it that count as already reconciled 
    57569 statements completed 
        0 a new bookmark on or before the current one 
        0 completed with a currency that neither the bookmark nor a balance confirms 
        0 completed without a bookmark in one of its currencies 
      440 completed before an earlier one of the same currency, the bookmark moved by hand 
        0 a new bookmark over a line that is not booked 
        0 left open although a new bookmark covers its days in a currency 
        0 left open although every line is booked and a bookmark, the current or a new one, has passed its days in each currency 
        0 balances deferred over a posting that a line of the account created 
        0 completed before an earlier one of the same currency 
    10926 balances on or before the bookmark 
        0   of these not `already_reconciled` with the ledger's difference 
     1436   of these with a difference
a balance on or before the bookmark asserted again: 
    30000 worlds 
        0 balances after it that count as already reconciled 
    56998 statements completed 
     2667 a new bookmark on or before the current one 
        0 completed with a currency that neither the bookmark nor a balance confirms 
        0 completed without a bookmark in one of its currencies 
      445 completed before an earlier one of the same currency, the bookmark moved by hand 
        0 a new bookmark over a line that is not booked 
        0 left open although a new bookmark covers its days in a currency 
        0 left open although every line is booked and a bookmark, the current or a new one, has passed its days in each currency 
        0 balances deferred over a posting that a line of the account created 
        0 completed before an earlier one of the same currency 
    10702 balances on or before the bookmark 
    10702   of these not `already_reconciled` with the ledger's difference 
     1256   of these with a difference 
      180 a batch rolled back
the bookmark confirms no statement: 
    30000 worlds 
        0 balances after it that count as already reconciled 
    45285 statements completed 
        0 a new bookmark on or before the current one 
        0 completed with a currency that neither the bookmark nor a balance confirms 
        0 completed without a bookmark in one of its currencies 
        0 completed before an earlier one of the same currency, the bookmark moved by hand 
        0 a new bookmark over a line that is not booked 
        0 left open although a new bookmark covers its days in a currency 
     4743 left open although every line is booked and a bookmark, the current or a new one, has passed its days in each currency 
        0 balances deferred over a posting that a line of the account created 
        0 completed before an earlier one of the same currency 
    10926 balances on or before the bookmark 
        0   of these not `already_reconciled` with the ledger's difference 
     1436   of these with a difference
one currency is enough: 
    30000 worlds 
        0 balances after it that count as already reconciled 
    80459 statements completed 
        0 a new bookmark on or before the current one 
    16747 completed with a currency that neither the bookmark nor a balance confirms 
    17624 completed without a bookmark in one of its currencies 
     1542 completed before an earlier one of the same currency, the bookmark moved by hand 
        0 a new bookmark over a line that is not booked 
        0 left open although a new bookmark covers its days in a currency 
     3255 left open although every line is booked and a bookmark, the current or a new one, has passed its days in each currency 
        0 balances deferred over a posting that a line of the account created 
     2332 completed before an earlier one of the same currency 
    10926 balances on or before the bookmark 
        0   of these not `already_reconciled` with the ledger's difference 
     1436   of these with a difference
~~~~

Its text:

~~~~python
"""python3 -I two.py WORLDS: what step 7 does on an account in two currencies (the model of check.py has to lie beside it).

Random statements in one or two currencies over 30 days, a balance stated in one of them or in none, lines not booked yet, and entries without a line.
In some worlds a currency has a bookmark inside these days. Either Autobook set it, by statements that have left staging with their lines, and what is
open here was admitted since; or the user has moved it forward by hand, over statements that are still open. In some the user has added an entry to the
reconciled days since. Step 7 of the model runs on each world, by the text's rule and by that of the draft before.

What it completes is compared with a second reading of "Which statements complete": the largest set of asserted balances in which each one meets the three
conditions, found by trying every set. Then the properties that the text promises are checked.
"""
import contextlib, datetime, io, itertools, pathlib, random, sys
from collections import Counter

here = pathlib.Path(__file__).resolve().parent
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile((here / "check.py").read_text(encoding="utf-8").split("\nbase = [opening(")[0], "check.py", "exec"), ns)
Run, key, CK, net = ns["Run"], ns["key"], ns["CK"], ns["net"]
SPENT, MONEY = ("Expenses", "Leisure"), ("EUR", "GBP")
RULES = {"the text": (), "the draft of attempt 6": (ns["AGAIN"], ns["ALONE"], ns["PASSED"], ns["OVER"], ns["UNNAMED"]), "a line on or before the bookmark is not applied": (ns["PASSED"],),
         "a bookmark moved over a line that is not applied, or over an entry that the directive does not name, changes nothing": (ns["OVER"], ns["UNNAMED"]),
         "only a line that is not applied counts": (ns["UNNAMED"],),
         "a balance on or before the bookmark asserted again": (ns["AGAIN"],),
         "the bookmark confirms no statement": (ns["ALONE"],), "one currency is enough": ("one currency is enough",)}
day = lambda n: (datetime.date(2026, 7, 1) + datetime.timedelta(n - 1)).isoformat()


def world(rng):
    marks, kind = {m: 0 for m in MONEY}, rng.choice(("no bookmark in these days", "set by Autobook", "set by Autobook", "moved by hand"))
    if kind != "no bookmark in these days":
        for m in rng.choice((MONEY[:1], MONEY[1:], MONEY)):
            marks[m] = rng.randint(2, 30)
    gone = lambda m, n: kind == "set by Autobook" and n <= marks[m]  # what completed statements took with them
    lines, ledger = [], [dict(id="start " + m, fp="", date="2020-01-01", ps=((key(CK, m), 100000), (SPENT, -100000))) for m in MONEY]
    for n in range(rng.randint(2, 7)):
        d, m, cents = rng.randint(1, 30), rng.choice(MONEY), -100 * rng.randint(1, 9)
        booked, pid = gone(m, d) or rng.random() < 0.93, f"AB-{n}"
        lines.append(dict(source_account=list(CK), line_key=pid, proposal_id=pid, date=day(d), amount_cents=cents, currency=m, status="applied" if booked else "pending",
                          matched_entry=None, entry_date=None, n=d))
        if booked:
            at = min(marks[m] if gone(m, d) else 30, max(1, d + rng.choice((0, 0, 0, 0, -2, 3))))
            ledger.append(dict(id=pid, fp=pid, date=day(at), ps=((key(CK, m), cents), (SPENT, -cents))))
    if kind == "moved by hand":  # some of the lines that are not booked he has booked by hand, on a day up to the bookmark; the bookmark then has the ledger's balance with them
        for l in lines:
            own = random.Random(repr((marks, l["line_key"], l["n"], l["amount_cents"])))
            if l["status"] == "pending" and l["n"] <= marks[l["currency"]] and own.random() < 0.6:
                ident = f"by hand {l['line_key']}"
                ledger.append(dict(id=ident, fp=ident, date=day(own.randint(max(1, l["n"] - 9), marks[l["currency"]])), ps=((key(CK, l["currency"]), l["amount_cents"]), (SPENT, -l["amount_cents"]))))
    if rng.random() < 0.3:  # an entry without a line
        m = rng.choice(MONEY)
        if marks[m] < 30:
            ledger.append(dict(id="f" * 64, fp="f" * 64, date=day(rng.randint(marks[m] + 1, 30)), ps=((key(CK, m), -5000), (SPENT, 5000))))
    at = lambda m, d: sum(net(e["ps"], key(CK, m)) for e in ledger if e["date"] <= day(d))
    every = tuple(lines)  # the bank's, those of completed statements included
    bank = lambda m, d: 100000 + sum(l["amount_cents"] for l in every if l["currency"] == m and l["n"] <= d)
    ids = {l["proposal_id"]: l for l in lines}
    bookmarks = [dict(account=list(CK), currency=m, through_date=day(marks[m]), bank_balance_cents=bank(m, marks[m]), ledger_balance_cents=at(m, marks[m]), statement_sha256="0",
                      in_transit=[e["id"] for e in ledger if e["id"] in ids and ids[e["id"]]["currency"] == m and e["date"] <= day(marks[m]) and ids[e["id"]]["n"] > marks[m]]) for m in MONEY]
    changed = rng.random() < 0.15
    if changed:  # the user has added an entry to the reconciled days
        m = rng.choice(MONEY)
        ledger.append(dict(id="e" * 64, fp="e" * 64, date=day(rng.randint(0, marks[m])), ps=((key(CK, m), -7000), (SPENT, 7000))))
    statements, lo = [], 1
    while lo <= 30:
        hi = min(30, lo + rng.choice((4, 9, 14)))
        statements.append((max(1, lo - rng.choice((0, 0, 3))), hi, rng.choice((MONEY, MONEY, MONEY[:1], MONEY[1:]))))
        if len(statements[-1][2]) == 1 and rng.random() < 0.8:  # the other currency has a statement of its own
            statements.append((lo, hi, tuple(m for m in MONEY if m not in statements[-1][2])))
        lo = hi + 1
    statements = sorted((hi, lo, f"s{n}", carried) for n, (lo, hi, carried) in enumerate(statements))
    if kind == "set by Autobook":  # one whose days the bookmark of each of its currencies has passed is not admitted
        statements = [s for s in statements if any(s[0] > marks[m] for m in s[3])]
    lines = [l for l in lines if not gone(l["currency"], l["n"])]
    closing = [(sha, m, min(30, hi + rng.choice((0, 0, 0, 0, 2)))) for hi, _, sha, carried in statements for m in [rng.choice(carried)] if rng.random() < 0.85]
    row = dict(proposal_id="AB-row", source_account=list(CK), amount_cents=0, currency="EUR", postings=[dict(account=list(CK), amount_cents=0, currency="EUR")], match=None)
    given = dict(
        rows=[row], other_rows=[], lines=lines, claims=[dict(account=list(CK), currency=l["currency"], entry=l["proposal_id"], proposal_id=l["proposal_id"],
                                                               status="applied", hash=l["proposal_id"]) for l in lines if l["status"] == "applied"],
        statements=[dict(source_account=list(CK), statement_sha256=sha, currencies=list(carried),
                         line_keys=[l["line_key"] for l in lines if lo <= l["n"] <= hi and l["currency"] in carried]) for hi, lo, sha, carried in statements],
        coverage=[dict(account=list(CK), currency=m, ranges=[{"statement_sha256": sha, "from": day(lo), "to": day(hi), "periodless": False}
                                                             for hi, lo, sha, carried in statements if m in carried]) for m in MONEY],
        closing_balances=[dict(statement_sha256=sha, account=list(CK), currency=m, date=day(d), amount_cents=bank(m, d)) for sha, m, d in sorted(closing, key=lambda x: x[2])],
        bookmarks=bookmarks, accounts=[dict(account=list(CK), kind="source", order=0, statement_currencies=list(MONEY))], clearing_accounts=[], unrelated=[])
    return kind + (", its days changed since" if changed else ""), given, ledger


def second_reading(given, ledger, got):
    """The three conditions of the text, each from the document and the ledger, over every set of asserted balances."""
    ends = {r["statement_sha256"]: r["to"] for c in given["coverage"] for r in c["ranges"]}
    asserted = [b for b in given["closing_balances"] if (b["statement_sha256"], "asserted") in {(g[0], g[2]) for g in got}]
    marks = {b["currency"]: b for b in given["bookmarks"]}
    dated = {e["id"]: e["date"] for e in ledger}
    apart = lambda l: abs((datetime.date.fromisoformat(dated[l["line_key"]]) - datetime.date.fromisoformat(l["date"])).days)
    booked = {l["line_key"] for l in given["lines"] if l["status"] == "applied" and apart(l) <= 5
              and (l["date"] <= marks[l["currency"]]["through_date"] or dated[l["line_key"]] > marks[l["currency"]]["through_date"] or l["line_key"] in marks[l["currency"]]["in_transit"])}
    passed = lambda s, m: ends[s["statement_sha256"]] <= marks[m]["through_date"]
    confirmed = lambda b: [s for s in given["statements"] if b["currency"] in s["currencies"] and ends[s["statement_sha256"]] <= b["date"]]
    whole = lambda s, chosen: set(s["line_keys"]) <= booked and all(passed(s, m) or any(c["currency"] == m and s in confirmed(c) for c in chosen) for m in s["currencies"])

    def fits(b, chosen):
        return not any(l["currency"] == b["currency"] and l["date"] <= b["date"] and (l["line_key"] not in booked or dated[l["line_key"]] > b["date"]) for l in given["lines"]) and all(
            whole(s, chosen) for s in confirmed(b))
    best = {s["statement_sha256"] for s in given["statements"] if whole(s, ())}
    for k in range(1, len(asserted) + 1):
        for chosen in itertools.combinations(asserted, k):
            if all(fits(b, chosen) for b in chosen):
                best |= {s["statement_sha256"] for s in given["statements"] if whole(s, chosen)}
    return best


if __name__ == "__main__":
    seen = Counter()
    for seed in range(int(sys.argv[1])):
        kind, given, ledger = world(random.Random(seed))
        ends = {r["statement_sha256"]: r["to"] for c in given["coverage"] for r in c["ranges"]}
        marks = {b["currency"]: b["through_date"] for b in given["bookmarks"]}
        last = lambda s: ends[s["statement_sha256"]]
        for name, rules in RULES.items():
            run = Run(given, ledger, (), rules)
            run.new, run.verified, run.new_marks = [], given["rows"], {}
            run.copies = lambda book, i, was=run.copies: [ledger[0]] if i == "AB-row" else was(book, i)
            got, completed = run.step7()
            say = lambda what, n=1: seen.update({(name, what): n})
            say("worlds")
            if any(g[2] == "failed" for g in got):
                say("a batch rolled back")
                if not rules:
                    say("  of these in " + kind)
                continue
            for b in given["closing_balances"]:
                [(_, _, result, _, _, gap)] = [g for g in got if g[0] == b["statement_sha256"]]
                there = sum(net(e["ps"], key(CK, b["currency"])) for e in ledger if e["date"] <= b["date"]) - b["amount_cents"]
                if b["date"] <= marks[b["currency"]]:
                    say("balances on or before the bookmark")
                    say("  of these not `already_reconciled` with the ledger's difference", (result, gap) != ("already_reconciled", f"{there / 100:.2f}"))
                    say("  of these with a difference", there != 0)
                else:
                    say("balances after it that count as already reconciled", result == "already_reconciled")
            say("statements completed", len(completed))
            asserted = [b for b in given["closing_balances"] if (b["statement_sha256"], "asserted") in {(g[0], g[2]) for g in got}]
            done = [s for s in given["statements"] if s["statement_sha256"] in completed]
            new = {ns["money"](a): m["through_date"] for a, m in run.new_marks.items()}
            say("a new bookmark on or before the current one", sum(new[m] <= marks[m] for m in new))
            say("completed with a currency that neither the bookmark nor a balance confirms", sum(
                any(last(s) > marks[m] and not any(b["currency"] == m and b["date"] >= last(s) for b in asserted) for m in s["currencies"]) for s in done))
            say("completed without a bookmark in one of its currencies", sum(any(max(marks[m], new.get(m, "")) < last(s) for m in s["currencies"]) for s in done))
            say("completed before an earlier one of the same currency" + (", the bookmark moved by hand" if kind.startswith("moved") else ""), sum(
                any(t not in done and set(t["currencies"]) & set(s["currencies"]) and last(t) < last(s) for t in given["statements"]) for s in done))
            say("a new bookmark over a line that is not booked", sum(l["currency"] in new and l["date"] <= new[l["currency"]] and l["status"] != "applied" for l in given["lines"]))
            say("left open although a new bookmark covers its days in a currency", sum(any(new.get(m, "") >= last(t) for m in t["currencies"]) for t in given["statements"] if t not in done))
            say("left open although every line is booked and a bookmark, the current or a new one, has passed its days in each currency", sum(
                all(l["status"] == "applied" for l in given["lines"] if l["line_key"] in t["line_keys"])
                and all(max(marks[m], new.get(m, "")) >= last(t) for m in t["currencies"]) for t in given["statements"] if t not in done))
            mine = {c["entry"] for c in given["claims"]}
            say("balances deferred over a posting that a line of the account created", sum(any(i in mine for i, _, _ in g[4]) for g in got))
            if not rules:
                say("not what the second reading completes", set(completed) != second_reading(given, ledger, got))
                say("completed over a bookmark that was there", sum(any(last(s) <= marks[m] for m in s["currencies"]) for s in done))
                say("completed without a new bookmark" + (", the bookmark moved by hand" if kind.startswith("moved") else ""), sum(
                    all(last(s) <= marks[m] for m in s["currencies"]) for s in done))
    for name in RULES:
        print(name + ":", *(f"\n   {n:6} {k}" for (x, k), n in seen.items() if x == name))
    problems = [p for p in ns["problems"] if "not later than" not in p]
    assert not problems, problems[:3]
~~~~

## A bookmark moved forward by hand

`python3 -I moved.py`, run in the same way. Its output:

~~~~text
cases: 7200, the movement is in the ledger already: 6524
the text:
     676 already there: created
    2924 already there: queued
     676 not there yet: created
    2924 the review shows the entry, and the user does not approve the create
      24   twice: two entries of the user's, the line after it, the entry in transit and forgotten
      24   twice: two entries of the user's, the line after it, the entry in transit and named
     264   twice: two entries of the user's, the line after it, the entry not in transit
      28   twice: two entries of the user's, the line up to the bookmark, the entry in transit and forgotten
      28   twice: two entries of the user's, the line up to the bookmark, the entry in transit and named
     308   twice: two entries of the user's, the line up to the bookmark, the entry not in transit
the draft of attempt 6:
    1798 already there: created
     340 already there: created, and the batch is rolled back
    2193 already there: queued
     556 not there yet: created
     120 not there yet: created, and the batch is rolled back
    2193 the review shows the entry, and the user does not approve the create
      24   rolled back: the other line booked by hand eight days before, after it, in transit and forgotten
      48   rolled back: the other line booked by hand eight days before, up to the bookmark
      48   rolled back: the other line booked by hand on its day, up to the bookmark
     154   twice, rolled back: one entry of the user's, the line after it, the entry in transit and forgotten
      66   twice, rolled back: the transfer from Savings, with a fee, the line after it, the entry in transit and forgotten
      24   twice, rolled back: two entries of the user's, the line after it, the entry in transit and forgotten
      96   twice, rolled back: two entries of the user's, the line after it, the entry not in transit
      14   twice: one entry of the user's, the line after it, the entry in transit and forgotten
      56   twice: one entry of the user's, the line up to the bookmark, the entry in transit and forgotten
      56   twice: one entry of the user's, the line up to the bookmark, the entry in transit and named
     616   twice: one entry of the user's, the line up to the bookmark, the entry not in transit
       6   twice: the transfer from Savings, with a fee, the line after it, the entry in transit and forgotten
      38   twice: the transfer from Savings, with a fee, the line up to the bookmark, the entry in transit and forgotten
      38   twice: the transfer from Savings, with a fee, the line up to the bookmark, the entry in transit and named
     418   twice: the transfer from Savings, with a fee, the line up to the bookmark, the entry not in transit
      24   twice: two entries of the user's, the line after it, the entry in transit and named
     168   twice: two entries of the user's, the line after it, the entry not in transit
      28   twice: two entries of the user's, the line up to the bookmark, the entry in transit and forgotten
      28   twice: two entries of the user's, the line up to the bookmark, the entry in transit and named
     308   twice: two entries of the user's, the line up to the bookmark, the entry not in transit
only with the condition on the lines:
     672 already there: created
     124 already there: created, and the batch is rolled back
    2864 already there: queued
     652 not there yet: created
      24 not there yet: created, and the batch is rolled back
    2864 the review shows the entry, and the user does not approve the create
      24   rolled back: the other line booked by hand eight days before, after it, in transit and forgotten
      70   twice, rolled back: one entry of the user's, the line after it, the entry in transit and forgotten
      30   twice, rolled back: the transfer from Savings, with a fee, the line after it, the entry in transit and forgotten
      24   twice, rolled back: two entries of the user's, the line after it, the entry in transit and forgotten
      14   twice: one entry of the user's, the line after it, the entry in transit and forgotten
       6   twice: the transfer from Savings, with a fee, the line after it, the entry in transit and forgotten
      24   twice: two entries of the user's, the line after it, the entry in transit and named
     264   twice: two entries of the user's, the line after it, the entry not in transit
      28   twice: two entries of the user's, the line up to the bookmark, the entry in transit and forgotten
      28   twice: two entries of the user's, the line up to the bookmark, the entry in transit and named
     308   twice: two entries of the user's, the line up to the bookmark, the entry not in transit
only with the condition on the directive's balances:
    1140 already there: created
      96 already there: created, and the batch is rolled back
    2644 already there: queued
     580 not there yet: created
      96 not there yet: created, and the batch is rolled back
    2644 the review shows the entry, and the user does not approve the create
      48   rolled back: the other line booked by hand eight days before, up to the bookmark
      48   rolled back: the other line booked by hand on its day, up to the bookmark
      96   twice, rolled back: two entries of the user's, the line after it, the entry not in transit
      56   twice: one entry of the user's, the line up to the bookmark, the entry in transit and named
     504   twice: one entry of the user's, the line up to the bookmark, the entry not in transit
      24   twice: two entries of the user's, the line after it, the entry in transit and forgotten
      24   twice: two entries of the user's, the line after it, the entry in transit and named
     168   twice: two entries of the user's, the line after it, the entry not in transit
      28   twice: two entries of the user's, the line up to the bookmark, the entry in transit and forgotten
      28   twice: two entries of the user's, the line up to the bookmark, the entry in transit and named
     308   twice: two entries of the user's, the line up to the bookmark, the entry not in transit
~~~~

Its text:

~~~~python
"""python3 -I moved.py: a bookmark that the user has moved forward by hand, over every combination of a small world (the model of check.py has to lie beside it).

Checking has an open statement of July and a bookmark of 30 June. The user moves the bookmark to 14 July. The directive has the bank's and the ledger's true
balances of that day. The entries in transit, those up to that day for a line after it, are named in it, or the user forgets them.

The batch creates the entry for one line of the statement, of 8 to 20 July, as an expense or as a transfer to Savings. Its movement is in the ledger already or
not: the user wrote it in one entry (up to five days before or after the line) or in two, or the statement of Savings booked the transfer, for the same amount or
with a fee. A second line of the statement is applied, or not booked, or the user booked it by hand on its day, or eight days before it.

The row was approved before all this, so its review showed nothing of it, or after it, when the review shows what the text's rules show; there the user
approves only a row whose movement is not in the ledger.
"""
import contextlib, datetime, io, itertools, pathlib
from collections import Counter

here = pathlib.Path(__file__).resolve().parent
ns = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile((here / "check.py").read_text(encoding="utf-8").split("\nbase = [opening(")[0], "check.py", "exec"), ns)
Run, net, CK, SV, OVER, UNNAMED = (ns[k] for k in ("Run", "net", "CK", "SV", "OVER", "UNNAMED"))
SPENT, INCOME, FEES = ("Expenses", "Leisure"), ("Income", "Other"), ("Expenses", "Fees")
day = lambda n: (datetime.date(2026, 6, 30) + datetime.timedelta(n)).isoformat()
MOVED, CENTS, FEE, SECOND = 14, 4290, 150, 1200


RULES = {
    "the text": (),
    "the draft of attempt 6": (OVER, UNNAMED),
    "only with the condition on the lines": (UNNAMED,),
    "only with the condition on the directive's balances": (OVER,),
}


def made(ident, n, *ps, text=""):
    return {"id": ident or "h:" + repr((n, ps, text)), "fp": "h:" + repr((n, ps, text)), "date": day(n), "ps": tuple(ps)}


def dress(ps):
    return [dict(account=list(a), amount_cents=c, currency="EUR") for a, c in ps]


def staged(pid, src, n, cents, ps, status):
    return dict(proposal_id=pid, source_account=list(src), date=day(n), amount_cents=cents, currency="EUR", postings=dress(ps), status=status, settlement_accounts=[])


START = [made(None, -900, (CK, 150000), (INCOME, -150000)), made(None, -900, (SV, 500000), (INCOME, -500000))]


def worlds():
    there = [("nothing", None)] + [("one entry of the user's", d) for d in (-5, -2, 0, 2, 5)] + [("two entries of the user's", 0)] + [(f"the transfer from Savings{fee}", d) for fee in ("", ", with a fee") for d in (-3, 0, 2)]
    other = [("applied", 0), ("not booked", None), ("booked by hand on its day", 0), ("booked by hand eight days before", -8)]
    for t, transfer, (what, d), u, (state, shift), named, late in itertools.product(range(8, 21), (False, True), there, (9, 14, 17), other, (True, False), (False, True)):
        if what.startswith("the transfer") and not transfer:
            continue
        ps = [(CK, -CENTS), (SV if transfer else SPENT, CENTS)]
        own, saved = [], None
        if what == "one entry of the user's":
            own = [(made(None, t + d, *ps), t)]
        elif what == "two entries of the user's":
            own = [(made(None, t, (CK, c), (ps[1][0], -c), text="part"), t) for c in (-4000, 4000 - CENTS)]
        elif what.startswith("the transfer"):
            less = FEE if "fee" in what else 0  # Savings got less than Checking sent
            saved = made("AB-O", t + d, (SV, CENTS - less), (CK, less - CENTS))
            own = [(saved, t)]
        second = [] if shift is None else [(made("AB-2" if state == "applied" else None, u + shift, (CK, -SECOND), (SPENT, SECOND)), u)]
        ledger = START + [e for e, _ in own + second]
        bank = lambda n: 150000 - CENTS * (t <= n) - SECOND * (u <= n)
        transit = [e["id"] for e, line in own + second if e["date"] <= day(MOVED) and line > MOVED]
        if not named and not transit:
            continue  # the same world twice
        row = staged("AB-R", CK, t, -CENTS, ps, "approved") | dict(proposed_postings=dress(ps), match=None, gate=[], trade_line=False, was_applied=False, applied_entry=None)
        rest = [staged("AB-2", CK, u, -SECOND, [(CK, -SECOND), (SPENT, SECOND)], "applied" if state == "applied" else "pending")]
        rest += [staged("AB-O", SV, t + d, saved["ps"][0][1], saved["ps"], "applied")] if saved else []
        claims = [dict(account=x["source_account"], currency="EUR", entry=x["proposal_id"], proposal_id=x["proposal_id"], status="applied",
                       hash=next(e["fp"] for e in ledger if e["id"] == x["proposal_id"])) for x in rest if x["status"] == "applied"]
        lines = [{k: x[k] for k in ("source_account", "proposal_id", "date", "amount_cents", "currency", "status")} | dict(line_key=x["proposal_id"], matched_entry=None, entry_date=None) for x in (row, *rest)]
        given = dict(
            rows=[row], other_rows=[x for x in rest if x["status"] != "applied"], lines=lines, claims=claims, unrelated=[], clearing_accounts=[],
            statements=[dict(source_account=list(CK), statement_sha256="s", currencies=["EUR"], line_keys=["AB-R", "AB-2"])],
            coverage=[dict(account=list(CK), currency="EUR", ranges=[{"statement_sha256": "s", "from": day(1), "to": day(31), "periodless": False}])],
            closing_balances=[dict(statement_sha256="s", account=list(CK), currency="EUR", date=day(31), amount_cents=bank(31))],
            accounts=[dict(account=list(a), kind="source", order=n, statement_currencies=["EUR"]) for n, a in enumerate((CK, SV))])
        mark = lambda n, book, names: [dict(account=list(CK), currency="EUR", through_date=day(n), bank_balance_cents=bank(n), statement_sha256="0", in_transit=names,
                                            ledger_balance_cents=sum(net(e["ps"], CK) for e in book if e["date"] <= day(n)))]
        yield dict(there=bool(own), what=what, row="up to the bookmark" if t <= MOVED else "after it", second=state + (", up to the bookmark" if u <= MOVED else ", after it"), late=late,
                   transit="" if not transit else "in transit and named" if named else "in transit and forgotten"), given, ledger, mark(MOVED, ledger, transit if named else []), mark(0, START, [])


def view(run, row, ledger):  # what the review shows
    now = run.screens(row | {"shown": {"settlement": None}}, ledger)
    return {k: [dict(account=list(a), entries=[dict(identity=i, fingerprint=f, count=1) for i, f in v]) for (kind, a), v in now.items() if kind == k] for k in ("exact", "transfer")} | {"settlement": None}, any(now.values())


found, total = {name: Counter() for name in RULES}, Counter()
for case, given, ledger, marks, before in worlds():
    total["cases"] += 1
    total["the movement is in the ledger already"] += case["there"]
    for name, rules in RULES.items():
        [row] = given["rows"]
        if case["late"]:  # reviewed after the bookmark was moved
            shown, any_shown = view(Run(given | {"bookmarks": marks}, ledger, (), rules), row, ledger)
            if case["there"] and any_shown:
                found[name]["the review shows the entry, and the user does not approve the create"] += 1
                continue
        else:
            early = START + [e for e in ledger if e["id"] == "AB-2"]
            shown, any_shown = view(Run(given | {"bookmarks": before}, early, (), rules), row, early)
        run = Run(given | {"rows": [row | {"shown": shown, "bound_to_shown": any_shown}], "bookmarks": marks}, ledger, (), rules)
        [(_, status, reason)] = run.rows()
        failed = False
        if status == "created":
            got, completed = run.step7()
            failed = got[0][2] == "failed"
        kept = "created" if status == "created" and not failed else "created, and the batch is rolled back" if failed else "queued"
        found[name][("already there" if case["there"] else "not there yet") + ": " + kept] += 1
        if case["there"] and status == "created":
            whose = "one entry, found by no search" if case["what"].startswith(("one", "the transfer from Savings")) else "two entries"
            found[name][f"  twice{', rolled back' if failed else ''}: {case['what']}, the line {case['row']}, the entry {case['transit'] or 'not in transit'}"] += 1
        if failed and not case["there"]:
            found[name][f"  rolled back: the other line {case['second']}{', ' + case['transit'] if case['transit'] else ''}"] += 1
        if status == "queued" and not case["there"]:
            found[name][f"  queued: {reason}; the other line {case['second']}"] += 1
print(", ".join(f"{k}: {n}" for k, n in total.items()))
for name, c in found.items():
    print(name + ":")
    for k, n in sorted(c.items(), key=lambda x: (x[0].startswith("  "), x[0])):
        print(f"   {n:5} {k}")
assert not ns["problems"], ns["problems"][:3]
~~~~

What the two conditions cost, in the accounts of `two.py`: `python3 -I waits.py 30000`,
beside `two.py`.

~~~~text
moved by hand: lost by the condition on the directive's balances alone: 269
moved by hand: lost by the condition on the lines alone: 0
moved by hand: only with both: 0
moved by hand: only without both: 269
moved by hand: rolled back without the two conditions: 321
moved by hand: statements completed by the text's rule: 18331
moved by hand: worlds: 7584
no bookmark in these days: lost by the condition on the directive's balances alone: 0
no bookmark in these days: lost by the condition on the lines alone: 0
no bookmark in these days: only with both: 0
no bookmark in these days: only without both: 0
no bookmark in these days: rolled back without the two conditions: 0
no bookmark in these days: statements completed by the text's rule: 13792
no bookmark in these days: worlds: 7504
set by Autobook: lost by the condition on the directive's balances alone: 0
set by Autobook: lost by the condition on the lines alone: 0
set by Autobook: only with both: 0
set by Autobook: only without both: 0
set by Autobook: rolled back without the two conditions: 0
set by Autobook: statements completed by the text's rule: 25177
set by Autobook: worlds: 14912
~~~~

~~~~python
"""python3 -I waits.py WORLDS: which statements complete only without one of the two conditions on a bookmark that the user has moved by hand (two.py beside it)."""
import contextlib, io, pathlib, random, sys
from collections import Counter

here = pathlib.Path(__file__).resolve().parent
two = {"__name__": "two", "__file__": str(here / "two.py")}
exec(compile((here / "two.py").read_text(encoding="utf-8"), "two.py", "exec"), two)
Run, OVER, UNNAMED = two["Run"], two["ns"]["OVER"], two["ns"]["UNNAMED"]


def done(given, ledger, rules):
    run = Run(given, ledger, (), rules)
    run.new, run.verified, run.new_marks = [], given["rows"], {}
    run.copies = lambda book, i, was=run.copies: [ledger[0]] if i == "AB-row" else was(book, i)
    got, completed = run.step7()
    return None if any(g[2] == "failed" for g in got) else set(completed)


count = Counter()
for seed in range(int(sys.argv[1])):
    kind, given, ledger = two["world"](random.Random(seed))
    text, none = done(given, ledger, ()), done(given, ledger, (OVER, UNNAMED))
    lines, sums = done(given, ledger, (UNNAMED,)), done(given, ledger, (OVER,))
    kind = kind.split(",")[0]
    count[kind, "worlds"] += 1
    count[kind, "rolled back without the two conditions"] += none is None
    count[kind, "statements completed by the text's rule"] += len(text)
    if none is not None:
        count[kind, "only without both"] += len(none - text)
        count[kind, "only with both"] += len(text - none)
        count[kind, "lost by the condition on the lines alone"] += len(none - lines)
        count[kind, "lost by the condition on the directive's balances alone"] += len(none - (sums or set()))
for (kind, what), n in sorted(count.items()):
    print(f"{kind}: {what}: {n}")
~~~~

## Random months

`python3 -I sim.py WORLDS MISTAKES [RULES]`, run in the same way:

~~~~text
$ sim.py 50000 0
50000 worlds, mistakes 0.0, rules []: 783894 statements completed; worlds with a wrong completion: 1, with a statement that stays open: 316, with a batch rolled back: 44; balances on or before a bookmark: 0
     101 stuck: rejected at admission   (seed 202)
      69 stuck: reconciled_period_changed   (seed 93)
      51 stuck: not evaluated   (seed 2494)
      29 stuck: candidate   (seed 3678)
      23 stuck: undated_balance   (seed 161)
      21 stuck: asserted   (seed 350)
      11 stuck: counterpart_span   (seed 1366)
      11 stuck: unevidenced   (seed 3011)
       6 WRONG in transit without a line to come   (seed 38126)
$ sim.py 20000 0
20000 worlds, mistakes 0.0, rules []: 313201 statements completed; worlds with a wrong completion: 0, with a statement that stays open: 132, with a batch rolled back: 16; balances on or before a bookmark: 0
      40 stuck: rejected at admission   (seed 202)
      33 stuck: reconciled_period_changed   (seed 93)
      15 stuck: not evaluated   (seed 2494)
      11 stuck: asserted   (seed 350)
       9 stuck: counterpart_span   (seed 1366)
       9 stuck: candidate   (seed 3678)
       8 stuck: unevidenced   (seed 3011)
       7 stuck: undated_balance   (seed 161)
$ sim.py 10000 0 "a statement completes whatever days it covers"
10000 worlds, mistakes 0.0, rules ['a statement completes whatever days it covers']: 156586 statements completed; worlds with a wrong completion: 3881, with a statement that stays open: 61, with a batch rolled back: 6; balances on or before a bookmark: 0
    5222 WRONG a statement completes past the balance   (seed 1)
      18 stuck: rejected at admission   (seed 202)
      17 stuck: reconciled_period_changed   (seed 93)
       6 stuck: asserted   (seed 350)
       5 stuck: counterpart_span   (seed 1366)
       5 stuck: not evaluated   (seed 2494)
       4 stuck: candidate   (seed 3678)
       3 stuck: undated_balance   (seed 161)
       3 stuck: unevidenced   (seed 3011)
$ sim.py 10000 0.3
10000 worlds, mistakes 0.3, rules []: 142196 statements completed; worlds with a wrong completion: 685, with a statement that stays open: 1786, with a batch rolled back: 176; balances on or before a bookmark: 0
    2758 WRONG in transit without a line to come   (seed 31)
     783 stuck: reconciled_period_changed   (seed 3)
     493 stuck: not evaluated   (seed 18)
     237 stuck: undated_balance   (seed 138)
      87 stuck: asserted   (seed 34)
      72 stuck: unevidenced   (seed 305)
      35 stuck: rejected at admission   (seed 202)
      32 stuck: counterpart_span   (seed 48)
      32 stuck: candidate   (seed 310)
      15 stuck: failed   (seed 1265)
$ sim.py 10000 0.3, with the five rules of attempt 6
10000 worlds, mistakes 0.3, rules ['a balance on or before the bookmark is asserted again', 'the bookmark confirms no statement', 'a line on or before the bookmark is not applied', 'a bookmark moved forward over a line that is not applied changes nothing', 'a directive whose balances do not differ by the entries it names in transit is like any other']: 142196 statements completed; worlds with a wrong completion: 685, with a statement that stays open: 1786, with a batch rolled back: 176; balances on or before a bookmark: 0
    2758 WRONG in transit without a line to come   (seed 31)
     783 stuck: reconciled_period_changed   (seed 3)
     493 stuck: not evaluated   (seed 18)
     237 stuck: undated_balance   (seed 138)
      87 stuck: asserted   (seed 34)
      72 stuck: unevidenced   (seed 305)
      35 stuck: rejected at admission   (seed 202)
      32 stuck: counterpart_span   (seed 48)
      32 stuck: candidate   (seed 310)
      15 stuck: failed   (seed 1265)
$ sim.py 10000 0.6 "only hand,only narrate"
10000 worlds, mistakes 0.6, rules ['only hand', 'only narrate']: 156188 statements completed; worlds with a wrong completion: 3, with a statement that stays open: 114, with a batch rolled back: 8; balances on or before a bookmark: 0
      26 stuck: reconciled_period_changed   (seed 1369)
      22 stuck: asserted   (seed 841)
      21 stuck: not evaluated   (seed 134)
      17 stuck: rejected at admission   (seed 202)
      15 stuck: undated_balance   (seed 409)
       9 WRONG in transit without a line to come   (seed 2417)
       5 stuck: counterpart_span   (seed 1737)
       4 stuck: unevidenced   (seed 1490)
       3 stuck: candidate   (seed 185)
       1 stuck: failed   (seed 8261)
$ sim.py 10000 0.6 "only hand,only narrate,identities in transit not looked at"
10000 worlds, mistakes 0.6, rules ['only hand', 'only narrate', 'identities in transit not looked at']: 156091 statements completed; worlds with a wrong completion: 9, with a statement that stays open: 124, with a batch rolled back: 49; balances on or before a bookmark: 0
      29 stuck: not evaluated   (seed 134)
      28 WRONG in transit without a line to come   (seed 627)
      27 stuck: reconciled_period_changed   (seed 627)
      22 stuck: asserted   (seed 841)
      17 stuck: rejected at admission   (seed 202)
      15 stuck: undated_balance   (seed 409)
       5 stuck: counterpart_span   (seed 1737)
       4 stuck: unevidenced   (seed 1490)
       3 stuck: candidate   (seed 185)
       2 stuck: failed   (seed 2588)
$ sim.py 10000 0 broker
10000 worlds, mistakes 0.0, rules ['broker']: 158273 statements completed; worlds with a wrong completion: 0, with a statement that stays open: 37, with a batch rolled back: 4; balances on or before a bookmark: 0
       8 stuck: not evaluated   (seed 1438)
       7 stuck: rejected at admission   (seed 2599)
       6 stuck: undated_balance   (seed 96)
       5 stuck: candidate   (seed 413)
       5 stuck: counterpart_span   (seed 529)
       4 stuck: reconciled_period_changed   (seed 988)
       1 stuck: settlement_evidence   (seed 226)
       1 stuck: unevidenced   (seed 7849)
$ sim.py 10000 0.3 broker
10000 worlds, mistakes 0.3, rules ['broker']: 143260 statements completed; worlds with a wrong completion: 674, with a statement that stays open: 1934, with a batch rolled back: 73; balances on or before a bookmark: 0
    2765 WRONG in transit without a line to come   (seed 31)
     674 stuck: reconciled_period_changed   (seed 13)
     555 stuck: not evaluated   (seed 44)
     274 stuck: unevidenced   (seed 29)
     269 stuck: undated_balance   (seed 48)
      61 stuck: settlement_evidence   (seed 9)
      33 stuck: candidate   (seed 214)
      29 stuck: asserted   (seed 508)
      18 stuck: counterpart_span   (seed 529)
      12 stuck: rejected at admission   (seed 449)
       9 stuck: failed   (seed 2039)
~~~~

Its text:

~~~~python
"""python3 -I sim.py WORLDS MISTAKES [RULES]: random months over the model of check.py (which has to lie beside it).

Two accounts, about 30 days, statements with random periods in random order, transfers between the accounts, some with a fee, and a user who
knows what each line is. Does a statement ever complete over a wrong ledger, and does honest work get stuck? MISTAKES is the share of runs
before which the user spoils something: he copies, deletes, moves or changes an entry, also its narration alone, books a line early or
invents one. A statement in ten covers a longer time and states no balance. RULES, separated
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
    return "h:" + repr((e["date"], tuple(e["ps"]))) + e.get("text", "")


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
        for _ in range(self.rng.random() < 0.3 and len(out) > 2):
            first = self.rng.randrange(len(out) - 1)
            out.insert(first + 1, (a, out[first][1], out[-1][2], "long"))
        if a not in self.marks and len(out) > 1:
            if self.rng.random() < 0.4:
                out[:2] = out[1::-1]  # a later statement comes first
            elif self.rng.random() < 0.4:  # the first statement never comes: the user booked its days by hand, a transfer sometimes as something else
                hi = out.pop(0)[2]
                out = [(a, max(x[1], hi + 1), *x[2:]) for x in out]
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

    def admit(self, a, lo, hi, kind=""):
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
        sha = f"s{NAME[a]}{full}-{hi}{kind}"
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
        dated = self.rng.choices(["yes", "undated", "none"], [8, 1, 1])[0] if not kind else "none"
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
                             postings=self.doc(r)["proposed_postings"], settlement_accounts=[]) for r in self.rows.values() if r not in batch and r["status"] != "applied"],
            lines=[dict(source_account=list(r["acc"]), line_key=r["pid"], proposal_id=r["pid"], date=r["date"], amount_cents=r["cents"], currency="EUR",
                        status=r["status"], matched_entry=r["matched"], entry_date=entry_date(r)) for r in self.rows.values()],
            statements=[dict(source_account=list(s["acc"]), statement_sha256=s["sha"], currencies=["EUR"], line_keys=s["pids"]) for s in self.statements],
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
        mark = self.marks.get(r["acc"])
        old = next((e for e in true if mark and e["date"] <= mark["through_date"] and net(e["ps"], r["acc"]) == r["cents"]
                    and len(self.of(e["id"])) == 1 and e["id"] not in mark["in_transit"] and (r["acc"], e["ev"]) not in self.lost), None)
        if old:
            self.direct(r["acc"], old)
            return True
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

    def direct(self, a, e):  # the user edits the bookmark directive of A, so that it names this entry as in transit
        mark = self.marks[a]
        mark["in_transit"] = [i for i in mark["in_transit"] if len(self.of(i)) == 1] + [e["id"]]
        mark["ledger_balance_cents"] = mark["bank_balance_cents"] + sum(net(self.of(i)[0]["ps"], a) for i in mark["in_transit"])
        self.log.append(f"user names {e['id'][:9]} {e['date'][5:]} in the bookmark of {NAME[a]}")

    def mistake(self):
        r = self.rng
        young = [e for e in self.ledger if e["date"] > "2025-06-01"]
        what = r.choice([x[5:] for x in OLD if x.startswith("only ")] or ["copy", "delete", "redate", "amount", "hand", "invent", "narrate"])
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
        waits = [x for x in young if x["id"].startswith("h:") and any(x["id"] in m["in_transit"] for m in self.marks.values())]
        if what == "narrate" and waits and r.random() < 0.7:  # a hand-written entry in transit
            e = r.choice(waits)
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
        elif what == "narrate":  # half of the time the new text stays, and the user corrects a directive that named the entry by its hash
            name, was = e["id"], e.get("text", "")
            retouch(e, text=was + "'")

            def undo(stays=r.random() < 0.5):
                if not any(x is e for x in self.ledger):
                    return
                if not stays:
                    retouch(e, text=was)
                for a, mark in self.marks.items():
                    if name != e["id"] and name in mark["in_transit"] and not self.of(name):
                        mark["in_transit"] = [e["id"] if i == name else i for i in mark["in_transit"]]
                        self.log.append(f"user corrects the bookmark of {NAME[a]}: {name[:9]} reads {e['id'][-9:]} now")
            self.repairs.append(undo)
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
        self.log.append("apply " + ", ".join(f"{p}:{q or s}" for p, s, q in verdict) + " | " + ", ".join(f"{b[0]}:{b[3] or b[2]}" for b in balances) + f" | completed {completed}")
        self.last = {b[0]: b[3] or b[2] for b in balances}
        self.passed = getattr(self, "passed", 0) + sum(b[2] == "already_reconciled" for b in balances)
        if any(b[2] == "failed" for b in balances):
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
            for s in self.statements:
                over = day(s["hi"]) > mark["through_date"]
                if s["acc"] == a and (s["sha"] in completed) == over:
                    self.bad.append(f"{NAME[a]} {mark['through_date']}: " + ("a statement completes past the balance" if over else "a statement stays open that the bookmark covers"))
            gone = [s for s in self.statements if s["acc"] == a and day(s["hi"]) <= mark["through_date"]]
            self.statements = [s for s in self.statements if s not in gone]
            self.done += len(gone)
            for p in [p for p, r in self.rows.items() if r["acc"] == a and r["date"] <= mark["through_date"]]:  # every one, also what only a longer statement holds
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
    bad, stuck, fails, done, passed, why, example = 0, 0, 0, 0, 0, Counter(), {}
    for seed in range(runs):
        w = World(seed, errors)
        w.play()
        fails += bool(getattr(w, "failed", 0))
        done += w.done
        passed += getattr(w, "passed", 0)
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
          f"with a statement that stays open: {stuck}, with a batch rolled back: {fails}; balances on or before a bookmark: {passed}")
    for k, n in why.most_common(20):
        print(f"  {n:6} {k}   (seed {example[k]})")
~~~~

## The small scripts

Which accounts the rolled-back batches belong to (`where.py`, arguments as `sim.py`). For
`10000 0.3`: `'no bookmark yet': 176`, so none has a bookmark.

~~~~python
"""python3 -I where.py WORLDS MISTAKES [RULES]: does the account of a failed balance have a bookmark?"""
import collections, pathlib, sys
here = pathlib.Path(__file__).resolve().parent
runs = int(sys.argv[1])
ns = {"__name__": "sim", "__file__": str(here / "sim.py")}
exec(compile((here / "sim.py").read_text(encoding="utf-8"), "sim.py", "exec"), ns)
found = collections.Counter()
Old = ns["World"].apply


def apply(self):
    before = getattr(self, "failed", 0)
    out = Old(self)
    if getattr(self, "failed", 0) > before:
        [sha] = [s for s, r in self.last.items() if r == "failed"]
        acc = next(s["acc"] for s in self.statements if s["sha"] == sha)
        self.where = getattr(self, "where", set()) | {"with a bookmark" if acc in self.marks else "no bookmark yet"}
    return out


ns["World"].apply = apply
for seed in range(runs):
    w = ns["World"](seed, float(sys.argv[2]))
    w.play()
    for x in getattr(w, "where", ()):
        found[x] += 1
print(sys.argv[3:], "worlds with a rolled-back batch:", dict(found))
~~~~

Whether a random month differs between the rules of attempt 6 and the text's
(`differ.py 10000 0.3`). No month does:

~~~~text
10000 months, mistakes 0.3: those that differ by a rule of round 6: {} {}
~~~~

~~~~python
"""python3 -I differ.py WORLDS MISTAKES: where do the new rules change a month of one currency? Compares world by world, rule by rule."""
import pathlib, sys
from collections import Counter
here = pathlib.Path(__file__).resolve().parent
runs, errors = int(sys.argv[1]), float(sys.argv[2])
sys.argv = sys.argv[:1]
ns = {"__name__": "sim", "__file__": str(here / "sim.py")}
exec(compile((here / "sim.py").read_text(encoding="utf-8"), "sim.py", "exec"), ns)
FORMER = tuple(ns["ns"][x] for x in ("AGAIN", "ALONE", "PASSED", "OVER", "UNNAMED"))


def month(seed, *rules):
    ns["OLD"] = rules
    w = ns["World"](seed, errors)
    w.play()
    return w


found, first = Counter(), {}
for seed in range(runs):
    new = month(seed)
    if new.log != month(seed, *FORMER).log:
        for x in FORMER:
            if new.log != month(seed, x).log:
                found[x] += 1
                first.setdefault(x, []).append(seed)
print(f"{runs} months, mistakes {errors}: those that differ by a rule of round 6:", dict(found), {k: v[:8] for k, v in first.items()})
~~~~

Each change undone in a copy of the text (`undo.py`):

~~~~python
"""Undo one fix at a time in a copy of the text, and run check.py on the copy: does it notice?"""
import contextlib, io, pathlib, re
here = pathlib.Path(__file__).resolve().parent
spec = pathlib.Path("docs/design/specs/apply-in/v1.md").read_text(encoding="utf-8")
check = (here / "check.py").read_text(encoding="utf-8")
W = "docs/design/specs/apply-in/v1.md"
ID, HELD = '"AB-01JZ8M3Q6T5W9X2C4V7B1N0', '"entry": null, "status": "queued",\n     "queue_reason": "the entry is claimed by an unverified row", "applied_hash": null}'
LOST = '"c4dcc5135e333c6a890a9770a59f8258aee5311959e41c970aaa77abe80acce0"'
FIRST, SECOND = (f'"{x}"' for x in ("c34844d52b50ebf8b372e66fc52ac27facd826ba40e28ba5eec4f8bbbddd872f", "7416cb96b13d424af283e0fa3444f7af013492e1cd5b16539b823728c166968f"))
SURE = ',\n     "currency": "EUR", "result": "asserted", "reason": null, "difference": null,\n     "unevidenced": []}'


def mark(day):
    return f'''{{"account": ["Assets", "Bank", "Checking"], "currency": "GBP", "through_date": "{day}",
     "bank_balance_cents": 28000, "ledger_balance_cents": 28000, "in_transit": [],
     "statement_sha256": {FIRST}}}'''


def booked(pid):  # the row created instead of queued
    return [(ID + pid + '", ' + HELD, ID + pid + '", "entry": ' + ID + pid + '", "status": "created",\n     "queue_reason": null, "applied_hash": ' + LOST + "}")]


def posting(account, cents):
    return f'{{"account": [{account}], "amount_cents": {cents}, "currency": "EUR"}}'


CHECKING, INCOME, SAVINGS, SPENT = '"Assets", "Bank", "Checking"', '"Income", "Other"', '"Assets", "Bank", "Savings"', '"Expenses", "Household"'
ROW78 = next(l for l in spec.split("\n") if l.startswith("| W78 |"))
FIELD = {n: next(l for l in spec.split("\n") if l.startswith(f"| `{n}` |")) + "\n" for n in ("settlement_accounts", "difference")}
# (old, new): `old` stands once in the text. (after, old, new): the first `old` after the text `after`
CASES = [
    ("nothing undone", []),
    ("round 7: C16 books the other side of the transfer, in each of its three cases", booked("PMF")),
    ("round 7: C16's second case, where the batch's row shows no transfer either", [("Only the batch's row shows the transfer.", posting(SAVINGS, 20150), posting(SPENT, 20150))] * 2),
    ("round 7: C16's third case, where the claiming row shows no transfer either", [("Only the claiming row shows the transfer.", posting(CHECKING, -20000), posting(INCOME, -20000))]),
    ("round 7: C19 asserts the balance in pounds again", [('"currency": "GBP", "result": "already_reconciled", "reason": null, "difference": "-20.00",', '"currency": "GBP", "result": "failed", "reason": null, "difference": null,')]),
    ("round 7: C19 does not say the difference", [('"result": "already_reconciled", "reason": null, "difference": "-20.00",', '"result": "already_reconciled", "reason": null, "difference": null,')]),
    ("round 7: C19 returns a second bookmark in pounds", [('"bank_balance_cents": 146300, "ledger_balance_cents": 146300, "in_transit": [],\n     "statement_sha256": ' + SECOND + "}\n  ]",
                                                            '"bank_balance_cents": 146300, "ledger_balance_cents": 146300, "in_transit": [],\n     "statement_sha256": ' + SECOND + "},\n    " + mark("2026-07-31") + "\n  ]")]),
    ("round 7: C19 completes no statement", [("### C19.", '"completed": [\n    ' + FIRST + ",\n    " + SECOND + "\n  ]", '"completed": []')]),
    ("round 7: C20 books the purchase", booked("PMS")),
    ("round 7: C20 does not say that the entry moved the settlement account", [('"settlement_accounts": [["Assets", "Broker", "Cash"]]', '"settlement_accounts": []')]),
    ("round 7: no W78", [(ROW78 + "\n", "")]),
    ("round 7: W78 does not read the bookmarks", [(ROW78, ROW78.replace("`closing_balances`, `bookmarks`;", "`closing_balances`;"))]),
    ("round 7: W69 does not read the lines, on which it depends whether the user has moved the bookmark over one", [("| `bookmarks`, `lines`, `claims`, `closing_balances.account`,", "| `bookmarks`, `claims`, `closing_balances.account`,")]),
    ("round 7: nor does the search of W29", [("`rows.bound_to_shown`, `lines`, `claims`, `bookmarks`; ledger 1 | queued: `needs a match decision`", "`rows.bound_to_shown`, `claims`, `bookmarks`; ledger 1 | queued: `needs a match decision`")]),
    ("round 7: R8 has no `already_reconciled`", [("`asserted`, `failed`, `deferred` or `already_reconciled` |", "`asserted`, `failed` or `deferred` |")]),
    ("round 7: R8 has no `difference`", [(FIELD["difference"], "")]),
    ("round 7: R4 has no `settlement_accounts`", [(FIELD["settlement_accounts"], "")]),
    ("round 6: C17 matches the lost entry to another line", [(ID + 'PMJ", ' + HELD, ID + 'PMJ", "entry": ' + LOST + ', "status": "matched",\n     "queue_reason": null, "applied_hash": ' + LOST + "}")]),
    ("round 6: C17 creates over the lost entry", booked("PMK")),
    ("round 6: C18 completes both statements on the balance in euros alone", [('"date": "2026-07-12", "amount": "-50.00", "currency": "GBP"}\n     ]},\n    {"statement_sha256": ' + SECOND + SURE + '\n  ],\n  "completed": []',
                                                                              '"date": "2026-07-12", "amount": "-50.00", "currency": "GBP"}\n     ]},\n    {"statement_sha256": ' + SECOND + SURE + '\n  ],\n  "completed": [\n    ' + FIRST + ',\n    ' + SECOND + '\n  ]')]),
    ("round 6: C18 writes no bookmark in pounds", [(',\n    ' + mark("2026-07-15"), "")]),
    ("round 6: W73 does not read `statements`, which has the currencies", [('applied too" | `statements`, `coverage`, `lines`', 'applied too" | `coverage`, `lines`')]),
    ("round 6: W23 does not read the bookmarks, on which it depends whose entry it is", [("`clearing_accounts`, `known_currencies`, `bookmarks`; ledger 1; ledger 6 | queued: `the entry is claimed", "`clearing_accounts`, `known_currencies`; ledger 1; ledger 6 | queued: `the entry is claimed")]),
    ("round 5: W74 does not read coverage", [("whose closing balance is asserted over its days\" | `statements`, `coverage`,", "whose closing balance is asserted over its days\" | `statements`,")]),
    ("round 5: C15 completes the statement to 31 July too", [('    ' + FIRST + '\n  ],\n  "bookmarks"', '    ' + FIRST + ',\n    ' + SECOND + '\n  ],\n  "bookmarks"')]),
    ("round 5: W23 does not read the proposed postings", [("`rows.postings`, `rows.proposed_postings`, `other_rows`, `lines`, `accounts`, `clearing_accounts`, `known_currencies`, `bookmarks`; ledger 1; ledger 6 | queued: `the entry is claimed", "`rows.postings`, `other_rows`, `lines`, `accounts`, `clearing_accounts`, `known_currencies`, `bookmarks`; ledger 1; ledger 6 | queued: `the entry is claimed")]),
    ("round 5: W06 only refuses", [("| refused; before an exchange back conflict |", "| refused |")]),
    ("round 5: R11 does not list W06", [(", and W06 before an exchange back, in steps 5, 7 and 8)", ")")]),
    ("round 5: C14: the first row is booked over the edited entry", [('"entry": null, "status": "queued",\n     "queue_reason": "needs a match decision", "applied_hash": null},\n    {"proposal_id": "AB-01JZ8M3Q6T5W9X2C4V7B1N0PMB"', '"entry": "AB-01JZ8M3Q6T5W9X2C4V7B1N0PMA", "status": "created",\n     "queue_reason": null, "applied_hash": "c1ec41e05ac9bcf1e479d0ad99282825214ea206056306665191dea8783c2b82"},\n    {"proposal_id": "AB-01JZ8M3Q6T5W9X2C4V7B1N0PMB"')]),
    ("round 5: C13 with the entry on 10 June, as before", [('"entry_date": "2026-07-01"},', '"entry_date": "2026-06-10"},')]),
    ("round 5: R10 without `ambiguous transfer`", [("| `ambiguous transfer` | more than one possible counterpart | [0005 §10.3][s103]; [#297][i297] |\n", "")]),
]
for name, swaps in CASES:
    text = spec
    for after, old, new in [s if len(s) == 3 else ("", *s) for s in swaps]:
        assert after or text.count(old) == 1, (name, text.count(old))
        head, tail = text.split(after, 1) if after else ("", text)
        assert old in tail and old != new, (name, "nothing to undo")
        text = head + after + tail.replace(old, new, 1)
    copy = here / "undone.md"
    copy.write_text(text, encoding="utf-8")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        exec(compile(check.replace(f'"{W}"', repr(str(copy)), 1), "check.py", "exec"), {"__name__": "check"})
    n = int(re.search(r"PROBLEMS: (\d+)", out.getvalue()).group(1))
    first = re.search(r"^ - (.*)$", out.getvalue(), re.M)
    print(f"{name}: {n} problem(s)" + (f", first: {first.group(1)[:150]}" if first else ""))
~~~~

The quotations (`quotes.py`, in a directory two levels below the root). 106 found, 1 not:
the one with the capital letter.

~~~~python
"""python3 -I quotes.py: every quotation in the prose and in the tables of the draft stands in 0005 or in the review-file specification (blanks, line ends and markup apart)."""
import pathlib, re
root = pathlib.Path(__file__).resolve().parents[2]
plain = lambda s: re.sub(r"\s+", " ", re.sub(r"\]\[[a-z0-9-]+\]|[\[\]`*_]", "", s)).strip()
sources = {n: plain(re.sub(r"\n\s*", " ", (root / n).read_text(encoding="utf-8"))) for n in (
    "docs/design/proposals/draft/0005-beancount-ledger.md", "docs/design/specs/review-file/v1.md", "docs/design/architecture/06-runtime-view.md", "docs/design/specs/entry-format/v1.md")}
text = (root / "docs/design/specs/apply-in/v1.md").read_text(encoding="utf-8")
prose = re.sub(r"```json.*?```", "", text, flags=re.S)
prose = prose.split("\n---\n", 1)[1]
found, missing = 0, []
for block in re.split(r"\n\s*\n|\n(?=\|)|\n(?=\s*- )|\n(?=\d+\. )", prose):
    for q in re.findall(r'"([^"]+)"', plain(block)):
        hit = next((n for n, s in sources.items() if q.rstrip(".,") in s), None)
        if hit:
            found += 1
        else:
            missing.append(q)
print(found, "quotations found;", len(missing), "not:")
for q in missing:
    print("  ", q)
~~~~

The exchange back over a link (`link.py DIRECTORY`), from attempt 5, and its output:

~~~~python
"""What an exchange back does where the owned path has become a symbolic link (W06, R6 "The owned path")."""
import ctypes, hashlib, os, pathlib, sys

RENAME_EXCHANGE = 2
libc = ctypes.CDLL(None, use_errno=True)


def exchange(a, b):
    if libc.renameat2(-100, os.fsencode(a), -100, os.fsencode(b), RENAME_EXCHANGE):
        raise OSError(ctypes.get_errno(), os.strerror(ctypes.get_errno()))


def seen(p):  # what W58, W59 and W77 look at when they read through the path
    with open(p, "rb") as f:
        s = os.fstat(f.fileno())
        return hashlib.sha256(f.read()).hexdigest()[:12], oct(s.st_mode & 0o7777), s.st_uid, s.st_gid


here = pathlib.Path(sys.argv[1])
here.mkdir()
owned, pre, moved = here / "autobook.beancount", here / "preimage", here / "moved.beancount"
owned.write_text("before the batch\n")
pre.write_text("before the batch\nthe batch\n")
os.chmod(owned, 0o600), os.chmod(pre, 0o600)
exchange(owned, pre)
print("after step 5:       owned", seen(owned), "| pre-image", seen(pre))
wrote = seen(owned)
owned.rename(moved)  # another program moves the file away and leaves a link
owned.symlink_to(moved.name)
print("content and metadata read through the link are what step 5 left:", seen(owned) == wrote)
print("lstat, as W06 looks:", "symbolic link" if owned.is_symlink() else "regular file")
exchange(owned, pre)  # the exchange back, without W06
print("after it: owned path is", "a link" if owned.is_symlink() else "a file", "with", repr(owned.read_text()),
      "| pre-image path is", "a link" if pre.is_symlink() else "a file", "| the file it points to:", repr(moved.read_text()))
~~~~

~~~~text
after step 5:       owned ('32bc066a9a90', '0o600', 1000, 1000) | pre-image ('f013941e74e7', '0o600', 1000, 1000)
content and metadata read through the link are what step 5 left: True
lstat, as W06 looks: symbolic link
after it: owned path is a file with 'before the batch\n' | pre-image path is a link | the file it points to: 'before the batch\nthe batch\n'
~~~~
