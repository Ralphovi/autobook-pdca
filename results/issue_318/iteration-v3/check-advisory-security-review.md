**Attacker-reachable inputs this diff touches:** ledger entries and `autobook-reconciled` directives as loaded, which the ledger's other writers and plugins can change (threat model, *Where untrusted input enters*, item 4); and the dates, currencies and amounts of staged lines from the OFX file (item 1). No memo, payee, document, model or network input reaches a changed decision. Nothing in `src/` calls the screen or the search yet, and the writer is not built.

## Findings

**No finding.** Nothing here needs a NEEDS-HUMAN bullet.

## What I checked

The harm that matters is an entry wrongly left out of the screen, so that a transfer is booked from both statements (**High** on the threat model's scale).

- **An edited ledger used to hide an entry.** `src/autobook/pipeline/correlator.py:271` (`_unchanged`) drops the bookmark if a balance or an in-transit count is missing or wrong, or if a line up to its date is not `applied`. I ran these probes, and each kept the finding:
  - an in-transit entry named by its content hash, then given a new narration;
  - an entry named in transit by both its ID and its hash;
  - a copy of the entry dated after the bookmark.
- **A late line.** A new line dated on the bookmark's own day is itself not `applied` in staging, so the entry still queues it. An `out_of_scope` line in the period also stops the bookmark from counting. Both were probed. `src/autobook/staging.py:883` filters on status only, which is the safe direction.
- **A wrong date or fingerprint in the contract** (the carry-forward of rounds 1 and 2). `_occurrences_in_ids` in `src/autobook/contracts.py` ties ID, fingerprint and date to one listed entry, and uses each entry once. The tests cover an older copy with the same ID. I found no reader output it would wrongly refuse: a non-zero net movement needs a posting of that sign.
- **The hard hold.** `src/autobook/pipeline/correlator.py:641` (`_findings`) yields a held entry before the claim or the bookmark can leave it out. Tested both for a match and for the create itself.
- **The wrong account's bookmark.** The lookup uses the searched window's account and currency, so a source's bookmark does not act on a destination leg. Tested.
- **Crash or hang from input.** Lines near either end of the calendar no longer raise in `_in_window`. In `_moved_cents` (`src/autobook/book/reader.py`), `1E+999999999`, `1E-999999999` and part-cent amounts give a missing balance, which fails closed. 3,000 IDs with 300 screen windows took about 0.3 s to read and 0.2 s to parse.
- **Money.** Sums go through the exact decimal context to integer cents. No float is used, and nothing is rounded.
- **Privacy.** The new fields hold identities, counts, dates and cents. The new refusal texts are fixed, apart from an identity that is not canonical, and carry no memo or name. The fixtures are synthetic.
- **Tests cover the hostile cases**, not only the friendly path: there is a variant for each way the reconciled period can change, and for each missing fact.

**Known limits, not raised.** A bookmark whose balances agree but which leaves a counterpart posting off its list hides that entry. So do later changes to the period that cancel out. The patch states both in the threat model. The first is tracked in #274. The second follows from the balance test that the brief and the `apply-in` specification prescribe.

**What was run.** The four changed test modules pass here (395 passed, beancount 3.2.3), and so do the seven probes behind the statements above. I did not re-run the full `nox -s gate`; for that I rely on `check-gates.json`, which records it as passed.

<!-- pdca:leaf-complete -->
