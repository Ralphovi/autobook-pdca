Attacker-reachable inputs this diff touches: the loaded ledger (every included file, what plugins add, and the `autobook-reconciled` directives), and the date, amount, account and currency of statement lines as staging holds them. No memo, document, paperless or model input is on a changed path.

**Result: no finding that needs action.** Nothing in `src/` calls the screen or the search yet, so none of this can write a ledger entry today. I judged the code as `propose` and apply will use it. The outcome that matters is **High** on the threat model's scale: a transfer booked from both statements because the bookmark wrongly hides its first side.

## What I checked

- **An entry hidden by a bookmark that no longer holds** (ledger text; the user, a plugin or a bad edit). `src/autobook/pipeline/correlator.py:271` requires the recorded ledger balance, exactly one entry per identity in transit, the bank balance, and no unapplied line up to the bookmark. A missing fact makes the entry count. No finding.
- **A late or backdated line of the searched account** (statement content). A line dated on or before the bookmark is itself unapplied once staged, so it turns the bookmark rule off (`src/autobook/staging.py:883`, `src/autobook/pipeline/correlator.py:280`). My probe queued such a line with "transfer amounts disagree". Tests cover five statuses, before and on the date (`tests/test_transfer_screen.py:877`). No finding.
- **An `unverified` entry released by its date.** The hold is tested before the bookmark result is used (`src/autobook/pipeline/correlator.py:662`). My probe and `tests/test_transfer_screen.py:906` both keep the hard hold. No finding.
- **An occurrence with a wrong date, hash, count or direction**, the subject of the three earlier rounds. The contract now recomputes each window's whole list from `ids` and refuses any other (`src/autobook/contracts.py:585`, `:825`). The tests include an older copy with the same ID and the opposite net movement (`tests/test_transfer_screen.py:994`). No finding.
- **Hostile numbers and entries from a plugin** (`1E+999999999`, a part of a cent, an unbooked cost). `src/autobook/book/reader.py:1322` sums `Decimal`s under the trapping context and reports a missing balance instead of rounding, and `:1301` skips an entry it cannot hash. No float is involved. No finding.
- **Resource use.** The check of identities in transit is a nested scan (`src/autobook/contracts.py:848`). Building a contract with 10,000 entries and 1,000 identities in transit took 0.34 s. No finding.
- **Privacy.** The new fields are dates, hashes, IDs, counts and cents. The new refusals name a position or an identity, never a payee or narration. The fixtures I read are synthetic. No finding.

## Notes, not findings

- **For the change that wires in `propose`:** `screen_creates` trusts `unapplied` to include the rows it is screening (`src/autobook/pipeline/correlator.py:551`). In my probe, a line of the searched account dated on the bookmark's date but absent from `unapplied` got no finding, where the same line queues once it is present. So `first_unapplied` must be read after admission has staged the lines. The docstring names the method but not this order. The tests stage each row first, so they meet it.
- **Accepted limits, already in the threat model** (`.oss-scanner/threat_model.md:436`): the reader's balance cannot be checked from the document, and a directive that omits a counterpart posting is believed (#274). Changes in the period that cancel out are not seen. The patch does make the directive able to hide a screen finding, but that is the rule the brief records as decided by the human.

## Basis

I read the patch and the target source, and ran a synthetic probe against `contracts.py` and `correlator.py`. `beancount` is not installed for the Python I used, so I did not run the reader or the test suite. For those I rely on the source and on the gate row for `C4-verify`: red without the fix (71 of 417 failed), green with it.

<!-- pdca:leaf-complete -->
