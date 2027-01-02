## Summary
**User impact:** if you close a bank account in your ledger, or stop listing a
currency for it, Autobook could still treat a later statement line on that
account as "already booked" and let you approve it. That line also kept the
ledger entry to itself, so another line that fits the entry was left waiting.

With this change such a line waits in the review with the reason shown, and
leaves the entry free for other lines.

Reported in [#373](https://github.com/Ralphovi/autobook/issues/373).

## Motivation
A statement line should not be matched or approved on an account that cannot
take it on that date or in that currency. This can happen to anyone who changes
an account in the ledger while statement lines for it are still open in
Autobook. `propose` already checked for this on unmatched lines, but not on
matched ones.

## What to look at
The change is in which lines `propose` may match with an existing ledger entry
(`src/autobook/pipeline/disposition.py`).

To try it:
1. Add a rule that books GROCER to `Expenses:Food`. Take a statement with lines
   on 1, 2 and 3 January, the last one GROCER for -10.00, and run `propose`.
2. In the ledger, book -10.00 by hand on 1 January and add
   `2026-01-02 close Assets:Checking`.
3. Run `propose` on the same file again.

Before, the GROCER row is matched to your entry. Now it is queued with "the
source account is not open on the line's date".

## Root cause
A matched row was stored before the check of its source account was asked for.
The search itself matched every line of a configured account, so it also gave
such a line a claim on the entry.

## Fix
- Only rows that no source-account hold applies to can be matched and claim an
  entry. The same function decides both "held" and "not matched".
- Held rows are still searched, so the warning about an entry that may be the
  line, and what a row with a typed account is told of it, are kept.
- A held row with several fitting entries now shows the hold's reason alone,
  without "ambiguous match".
- `CLASSIFIER_VERSION` is raised, as what is decided for a row changes.
- The architecture chapter and the threat model describe the new rule.

## Behaviour to be aware of
- **Run `propose` again after correcting the ledger.** If you restore the account
  and mark the queued row `a` without that run, it is approved as a new booking
  beside the existing entry. Before this change the row was a match. The review
  lists the entry and warns of it, nothing writes to the ledger yet, and the
  apply step (#38) has to search again.
- **The opening-balance check at admission changes too**, as it uses the same
  search: an older line held this way no longer claims an entry there. This can
  change whether a newer statement is admitted. No test covers that case.
- **The review's advice is incomplete for these rows.** It says to run `propose`
  again, which cannot match the row until the ledger is corrected.
- A held row without a proposed account can still show a transfer reason, such
  as "pending transfer", instead of the hold's. It stays queued.

## Verification
Line numbers and results are from a tree with this change on top of `main` and
the changes for #289, #355, #361, #364 and #370. They may differ on `main`.

- **Claim:** a row whose source account is closed, or declares no currency, is
  queued with that reason and no match, and `a` does not approve it while the
  account is still like that. After the ledger is put back, `propose` matches it
  again.
  - **Checked:** `src/autobook/pipeline/disposition.py:481-489` and `:975`.
  - **Test:** `tests/test_propose_classify.py:1267`.
- **Claim:** a held line takes the entry from no other line.
  - **Checked:** `disposition.py:975` and `:1005-1011`: held rows are searched
    one by one and claim nothing.
  - **Test:** `tests/test_propose_classify.py:1302`.
- **Claim:** a line on the day the account closes is still matched.
  - **Checked:** `disposition.py:1789` (the shared check).
  - **Test:** `tests/test_propose_classify.py:1290` (passes before and after).
- **Claim:** a row with a typed account is held too and is still told of the
  entry; a row with two fitting entries shows the hold's reason alone.
  - **Test:** `tests/test_propose_classify.py:1315` and `:1334`.
- **Red and green:** without the fix, 5 of the 159 tests in
  `tests/test_propose_classify.py` fail; with it, all pass.
- **Full gate:** `nox -s gate` passed (5083 tests passed, 15 deselected).

Fixes #373
