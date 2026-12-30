## Summary
**User impact:** Autobook could offer, or accept, a booking that moves money into an account held in another currency, although one bank statement only shows one side's amount. The result is an invented amount on the other side, or the same transfer booked twice.

This PR holds such lines back: `propose` no longer pre-marks them, `decide` refuses them, and you are told how many you have to book by hand.

Reported in [#128](https://github.com/Ralphovi/autobook/issues/128). This delivers part of that issue (see *Not in this PR*), so it should stay open after the merge.

## Motivation
The currency of an amount has to be read, never assumed, and a transfer has to be booked once. Until now only a coarse hold for accounts with their own statements stood in the way, and nothing stopped such an account being typed into the review.

## What to look at
What happens to a line depends on how sure Autobook is:

| The money would go into… | Trusted rule | Guess |
| --- | --- | --- |
| another currency, or an account with two | left out of the review; book by hand | listed as "possible FX leg"; `a` is refused |
| an account whose currency is not known | listed; can be accepted | listed; can be accepted |

A line from a source account that itself has several currencies always stays in the review, with its existing reason.

To try it: take a EUR source and a second source with GBP statements, add a rule that books a EUR line into the GBP account, and run `autobook propose`. It reports one line to book by hand. With `auto = false` on the rule, the line appears in `autobook review-file` with an `FX gate:` comment, and saving it with `a` makes `autobook decide` exit 5.

**Behaviour changes to know before merging, also for books in one currency:**
- An asset or liability account without statements, opened with no currency, now counts as unknown. A row booked there is queued.
- An entry you booked by hand into such an account is no longer matched automatically.
- Typing such an account over a proposal leaves the row pending until its `open` names the currency.
- Naming the currency in the `open` directive clears all three.

The most intricate part is deciding which held line an approved transfer already books from its other side: one approval books one line.

## Root cause
Nothing looked at the currency of the accounts a row posts into, beyond destinations that are themselves source accounts. Accounts without statements and accounts typed into the review were not checked for this at all.

## Fix
- A pure check over a row's postings and what is known of each account's currencies (`src/autobook/pipeline/fx_gate.py`). It loads neither `beancount` nor numpy or scikit-learn.
- `propose` runs it after classification and on an early ledger match. A dropped match releases its entry to other rows in the same run.
- `decide` runs it again on the saved postings, against the current chart of accounts. A row whose result changed since the review is left as it was and reported. If the file also books it differently from its earlier approval, that approval is withdrawn.
- The staging schema goes from 5 to 6, adding `proposals.fx_gate` and `proposals.match_held`.
- Architecture chapters 5 and 9 and the threat model are updated.

## Verification
Paths and lines are on `main` with this change applied.

| Claim | Where to check | Test in `tests/test_fx_gate.py` |
| --- | --- | --- |
| A trusted rule into another currency leaves the row out of the review | `src/autobook/pipeline/fx_gate.py:142-150`, `src/autobook/pipeline/disposition.py:505-519` | `:281` |
| A guess there is queued and cannot be approved | `src/autobook/pipeline/review_parser.py:918-919` | `:329` |
| Typing over to such an account refuses the file; to an unknown currency, approves nothing | `src/autobook/pipeline/review_parser.py:916-922` | `:1901`, `:1909` |
| Every part of a split counts, also beside an unusable part | `src/autobook/pipeline/disposition.py:474-482` | `:536`, `:584` |
| No create is accepted beside a single entry that may be the line's conversion | `src/autobook/pipeline/review_parser.py:958-960` | `:1743` |
| One approved transfer books one held line | `src/autobook/pipeline/disposition.py:680`, `:838-851` | `:1061`, `:1116`, `:1139` |
| A replaced approval does not stay in force | `src/autobook/pipeline/decide.py:246-262` | `:2098` |
| The user is told how many lines cannot be booked | `src/autobook/cli.py:510-523` | `:2606` |
| Books where every account names the one currency are unchanged | `src/autobook/staging.py:293-296` | `:2645` |

- `tests/test_fx_gate.py` has 263 tests. They pass with the change, and 240 of them fail without it (some only because a new column or module is missing).
- `nox -s gate` passes (4161 tests, 15 deselected).

## Known limits
- A conversion you booked by hand can show as "pending transfer", without the "book by hand" note, when an unrelated transfer of the same amount is approved.
- Where two hand-booked conversions both fit one line, `a` still creates a third booking.
- A row waiting for its ledger entry to be confirmed, once you skip it, stays
  refused for `a` even after that entry is gone.
- A line of 0.00 into an account of another currency is no longer queued where its `open` names no currency.
- Where several approvals and lines of nearly the same amount lie within five days, the number of lines to book by hand can be off by one.
- Until lines can be confirmed in the review, rows left out of it are reported only as a count.

## Not in this PR
- Running the same check when the ledger is written (#38).
- Showing held-back lines in the review and confirming an existing entry (#299).
- Proposing a row again with the account you typed over.
- Screening the opposite-signed line in the other currency.

This also covers one item of #260: a row with a held leg is never pre-marked (Refs #260).

Refs #128
