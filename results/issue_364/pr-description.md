## Summary
**User impact:** If you move money between two of your own accounts in different currencies, Autobook asks you to book the outgoing line by hand, but could still offer the line arriving on the other account as a new entry, for example as income. Approving it booked the same money twice.

This change sends that other line to review instead of proposing it as a new entry.

Reported in [#364](https://github.com/Ralphovi/autobook/issues/364).

## Motivation
A transfer must be booked once. The entry you write by hand already covers both accounts, so any further entry for the arriving line overstates a balance and possibly your income. The two amounts differ by an exchange rate that Autobook must not guess, so it cannot pair them. It can only refuse to treat the other line as an ordinary new entry.

## What to look at
The main thing to judge is how wide the net is. Within five days of a held transfer, every line on the receiving account that moves money in the matching direction is queued, whatever its currency or amount. An unrelated salary in that window is queued too. It keeps its proposed account, and you can still approve it.

To try it, take a euro account and a pound account, a rule that books a -100.00 EUR line into the pound account, and a rule that books an 85.00 GBP line to income. Run `autobook propose` on one statement of each. Before this change the pound line is a new entry. After it, the line is queued as "counterpart not bookable".

## Root cause
The pairing of the two sides of a transfer only looks for a line in the same currency with exactly the same amount. When the held line moves money into an account in another currency, nothing connected it to the line there, which stayed an ordinary `create`.

## Fix
- For each held line with an *FX leg* or *two currencies* posting into another imported account, collect that account's lines within ±5 days that move it the same way as the held line's net amount there. This also covers a split that takes money out of the account on a payment.
- Where such a line would still be booked and nothing else has queued it, queue it as "counterpart not bookable" and give it no reservation. This runs after pairing, so a same-currency line it would have reserved stays "pending transfer".
- A line with a result of its own keeps it, as do matched and approved lines. A held line that an approved row already books holds nothing. A line with a kept edit is told of the hold beside any other reason.
- `CLASSIFIER_VERSION` goes from 4 to 5. The architecture chapters and the scanner threat model describe the rule.

Known limits:
- A line approved before the held line was staged stays approved. The same holds for the other side of a held line that was itself approved: it is still proposed as a new entry.
- The hold does not end once you have booked the transfer by hand, so lines in the window keep being queued.
- Where a source that is no longer configured left a held leg without its postings, the direction is taken as opposite to the held line. For a mixed-sign split this can pick the wrong lines.

## Verification
Line numbers are as of this branch with the change applied.

- **Claim:** the possible other side is found by account, direction and date, never by amount or currency.
  **Checked:** `src/autobook/pipeline/disposition.py:1399-1427`, called at `:572`.
- **Claim:** queueing it releases no other line's reservation into a new entry.
  **Checked:** `src/autobook/pipeline/disposition.py:1531-1535`; tests at `tests/test_fx_gate.py:3346-3410`.
- **Claim:** rule, guess and discarded destinations all hold the other side, across the whole window, and nothing is paired.
  **Checked:** `tests/test_fx_gate.py:3161-3207`.
- **Claim:** mixed-sign splits go by the net direction into the account.
  **Checked:** `tests/test_fx_gate.py:3231-3264`.
- **Claim:** a line staged earlier is queued under a new revision, and released once the rule no longer leads there.
  **Checked:** `tests/test_fx_gate.py:3283-3296`.
- **Test:** `tests/test_fx_gate.py`: with the source change reverted, 17 of 302 tests fail; with it, all pass. The full suite passes (5019 tests, live Paperless tests deselected), as do format, lint, type, spelling and docs checks.

Fixes #364
