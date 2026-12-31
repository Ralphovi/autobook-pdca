# Security review (advisory)

**Attacker-reachable inputs this diff touches:** the date and currency of OFX lines (through staging and `match_existing`), and ledger content from other writers or a load-time plugin (entries, amounts, `autobook-id`s, `autobook-reconciled` directives). No memo, paperless, model or review-file input reaches a changed line.

**No findings.** Nothing in `src/` calls `screen_creates`, `first_unapplied` or `match_existing` yet, so nothing here can reach a ledger today. I judged the code as `propose` and apply will use it.

The harm to look for is a wrongly hidden entry, which books a transfer twice (High on the threat model's scale).

## What I checked

- **Hiding an entry through the bookmark** (`src/autobook/pipeline/correlator.py:641-663` and `_unchanged`). The bookmark is dropped if any of these holds: a balance is missing or different, an in-transit identity is not on exactly one entry, the bank balance does not add up, or staging holds an unapplied line up to its date. The bookmark is looked up by the searched account and currency, so a source's bookmark cannot hide an entry in a destination. The hard hold is evaluated separately and wins over the bookmark.
- **Leaving out the staging fact** (`src/autobook/staging.py:883`). `unapplied` is a required argument. Every status other than `applied` counts, `rejected` and `skipped` included, which errs towards queueing.
- **A forged or wrong occurrence date** (`src/autobook/contracts.py:763`, the item carried forward from round 1). An occurrence must match an entry in `ids` by ID and date, inside the window, with a posting that moves the account that way. Each entry is used once, so one copy cannot borrow another's date. The reader's own output meets the rule, because a non-zero net movement needs a posting of the same sign.
- **Hostile amounts from a plugin** (`src/autobook/book/reader.py:1385-1413`). Sums use `Decimal` with trapped rounding, no float. Huge exponents, parts of a cent and non-finite numbers give `None`, so the entry counts. The size check comes before `int()`, so `1E+999999999` does not exhaust memory.
- **Crash from a statement date** (`src/autobook/pipeline/correlator.py:230`). The search window is now cut to the calendar, so a line dated `9999-12-29` no longer ends the pass. A search that does not cover the cut window still raises, rather than answering "no match".
- **Resource use.** The added work is one pass over the entries per bookmark and one over `ids` per screen window, in line with what the reader already does.
- **Privacy.** The new fields are dates, counts, identities and cents in the local `existing` contract. The diff adds no log and no model or network path. The added fixtures I read are synthetic.
- **Tests.** They cover the hostile direction as well as the friendly one: each way the period can change, missing facts, another account's or currency's bookmark, the hard hold, a wrong date, a borrowed date and extreme exponents.

## Known limit, not raised as a finding

Two changes in the reconciled period whose amounts cancel out leave the balance as it was, so the bookmark still hides the entries. For example, a late statement of A books +105.00 and -105.00 into B before B's bookmark. The merged specification already records this as open (`docs/design/specs/apply-in/v1.md:5474`), and the patch implements that rule as written. The screen's limits in `.oss-scanner/threat_model.md` do not mention it. A sentence there would help whoever wires in the first caller.

## Basis

This is from reading the source, plus the frozen gate logs. `gate-logs/C4-verify.log` shows 389 passed with the fix and 42 failed without it. I ran no reproducer of my own: `beancount` is not installed in this sandbox. No conclusion above depends on an unconfirmed reproducer.

<!-- pdca:leaf-complete -->
