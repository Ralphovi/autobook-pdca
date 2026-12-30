## Summary
**User impact:** Autobook will write bookings into your own plain-text ledger
and offer to undo them, but nothing yet says exactly what it writes. Without
that, the part that writes and the part that undoes could disagree, and other
tools reading the ledger would have no fixed form to rely on.

This PR adds a draft specification of the exact text Autobook writes: the top
of its own file and each entry it creates. It is documentation only.

Reported in [#300](https://github.com/Ralphovi/autobook/issues/300).

## Motivation
Proposal 0005 calls these bytes a contract with other tools and with
Autobook's own undo, and says they get a specification when the writer is
built. The writer (#38) needs something to produce and undo (#39) something to
remove, so both need one definition first.

## What to look at
The new file is `docs/design/specs/entry-format/v1.md`. The other three
changed files only link to it or drop the statement that it does not exist yet.

The quickest way in is the examples under *Conformance* (start with E1), then
*Open questions*, which lists every choice this draft makes that the proposal
left open. Please check these in particular:

- The first line of the file identifies the store. If you add a line above it,
  Autobook refuses the file until that line is moved.
- Undo leaves the blank line before an entry in place.
- Apart from seven escaped characters, text from a bank statement is written as
  it is, including invisible control characters. The review file shows those as
  a replacement character, so what you approve can differ from what is written.
  This holds for the draft and is to be settled with #106 before #38 is built.
- What undo removes from an entry you have edited is not decided here (#39).
  Removing only the lines Autobook wrote is not safe: an added line left behind
  can break the ledger, or silently join the entry above.

## Root cause
Proposal 0005 §10.2 shows one example entry and defers the exact bytes to a
document under `docs/design/specs/`. That document had not been written.

## Fix
- New `entry-format/v1.md` (`status: draft`): requirements R1 to R10 for
  encoding, header, store line, first line, escaping, metadata, postings,
  amounts and alignment, the entry's span and the separator written before it,
  plus conformance vectors H1–H4, E1–E11, A1–A7, S1 and S2.
- `docs/design/specs/README.md` lists it; `docs/design/README.md` and
  `docs/design/architecture/05-building-block-view.md` link to it.

Not decided: payee and narration (#106), and one owned file or one per year
(#107).

## Verification
- **Claim:** the rules alone give the expected bytes of every vector.
  **Checked:** `docs/design/specs/entry-format/v1.md:84-304` (rules) against
  `:318-756` (vectors), with a throwaway renderer written from the rules:
  28 cases, 0 different.
- **Claim:** the vectors are valid Beancount and load with the stated texts and
  amounts. **Checked:** Autobook's ledger reader with Beancount 3.2.3 on 38
  synthetic files, comparing date, flag, payee, narration, metadata, accounts,
  amounts and currencies: 0 failed.
- **Claim:** the new links resolve. **Checked:**
  `docs/design/specs/README.md:21`, `docs/design/README.md:29` and
  `docs/design/architecture/05-building-block-view.md:2311`; the docs link
  check reports 200 links, 0 broken.
- **Claim:** the repository gate passes. **Checked:** `nox -s gate` with the new
  file tracked, on base `3e067b0`: 8 sessions, 3196 tests, all green. `main`
  has moved since; CI runs the gate on the current base.
- **Test:** none. This changes documentation only, and there is no writer yet,
  so #38 has to run these vectors against its implementation.

Fixes #300
