**Attacker-reachable inputs this diff touches:** staged OFX line values (date, amount, currency; the bank or converter controls them), ledger entries with their `autobook-id` metadata (the user, an editor or a plugin controls them), and proposed or user-saved destination postings. All three reach `screen_creates`. No command calls it yet (#232), and it writes nothing.

## Findings

No finding, and no NEEDS-HUMAN item. This is from reading the source and the frozen gate logs. I did not re-run the tests, because `beancount` is not installed for the Python here. `gate-logs/C4-verify.log` shows the 49 new tests red without the fix and green with it.

## What I checked

The harm that matters here is High on the threat model's scale: a transfer booked from both statements because the screen wrongly reports "nothing found".

- **Forged, copied or stale `autobook-id`** (`src/autobook/pipeline/correlator.py:614`, `:618`). An ID that staging does not hold counts as another account's and queues the row. A copied ID (count above 1) is never hidden by a claim. A copy of an entry from the searched account's own line is still left out by its origin, as the brief specifies. An entry edited since it was claimed has another fingerprint and shows again. Tests cover each case.
- **Claims that must not hide an entry** (`src/autobook/staging.py:868`, `src/autobook/pipeline/correlator.py:617`). Only `applied` rows with both an entry and a hash are read, and the match is on account, currency, ID and current fingerprint together. Passing the output of `claims()` by mistake hides nothing, because a proposal ID never equals a fingerprint.
- **Hard hold** (`src/autobook/pipeline/correlator.py:616`). It is evaluated before the validated claim, so it wins when both exist, and it matches a claim by ID or by content hash. The reader uses the content hash as the review fingerprint (`src/autobook/book/reader.py:1086`, `:1118`), so the comparison is sound.
- **Missing search** (`src/autobook/pipeline/correlator.py:568`). A window the contract does not answer raises an error, so it cannot pass as "nothing found". Tests cover a missing leg and wrong dates, sign or currency.
- **Hostile line values.** The date window is cut to the calendar, so a line dated near either end does not crash it. Amounts stay integer cents; no float is involved. Windows are de-duplicated, so the number of searches follows distinct accounts, signs and dates, not the number of lines.
- **Privacy and boundary.** Queue reasons and the error are fixed text. A result carries account paths, IDs, fingerprints, counts and dates, but no memo, payee or amount. Nothing is logged or sent to a model, `beancount` is not imported, and the new SQL takes no input.
- **Threat model.** The updated text matches the code, including its limits. An edit that takes the entry out of the window, or removes its ID, releases the hold; the code marks this as deferred to #302 and #38, so I do not raise it.

<!-- pdca:leaf-complete -->
