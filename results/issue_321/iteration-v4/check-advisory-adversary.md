# Adversarial review: spec-recovery-kept-state (iteration 4)

`rec` = `docs/design/specs/recovery/v1.md`, `ai` = `docs/design/specs/apply-in/v1.md`,
`rf` = `docs/design/specs/review-file/v1.md`, `0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **R6 drops W23's "as if it still had its `autobook-id`" rule, so for one lost entry its hold is narrower than the W23 it says it widens** (`rec:616-617`, `rec:689-690`).
  - **The rule.** `ai:823-826` ends the bullet on entries that may be the lost one with: "For this check the transfer screen shows an entry that may be the lost one as if it still had its `autobook-id`." R6 cites *A lost entry* for *Booked* and *Counterpart*, but not for *Possible*, and the rule appears nowhere in `rec`. It matters because the amount-independent transfer screen finds only entries that Autobook created (`0005` §7, *A booked side whose amount differs*). Once the ID is gone, a possible entry is in no such screen.
  - **Failing case.** `c1` (batch B, Checking −10.00 to Groceries) and `d1` (batch B2, Savings +9.90 from an income account) are both `unverified`, same day. The user removes the `autobook-id` of `c1`'s entry and changes its postings to Checking −10.00 / Savings +10.00. Then `resolve B2 --keep-current` runs.
  - **By R6's text nothing holds `d1`.** *Booked* is Checking/Groceries. The exact search for +9.90 does not find +10.00. The transfer screen skips an entry without an ID. It is no *counterpart* either: `c1`'s `moved_accounts` lacks Savings, and `d1`'s postings do not move Checking. So `d1` becomes `applied`, beside an entry that may already book the same movement.
  - **W23 would queue it**, since the entry still moves Checking by `c1`'s amount and so counts as possibly the lost one. R6 would also hold `d1` if the ID had stayed on (*Current*).
  - **The tests miss it.** This is the delegated case "into a transfer that neither row shows" (`ai:5443` on, criterion 7). FP10 (`rec:910`) uses +10.00 against +10.00, which the exact search finds. "The footprint below adds to W23" (`rec:604-606`) may be meant to import the rule, but it does not say so for `resolve`.
  - **Fix.** State the rule under *Possible*, and add a variant of FP10 with unequal amounts.

- NEEDS-HUMAN [impl] — **`rec` and `rf` require opposite results for the same `x`, and the text does not say which governs** (`rec:723-726`, `rec:1025-1027`).
  - **What `rec` says.** `decide` follows R6 "from the start", and CS13 (`rec:892`) requires `decide` to reject two rows of different batches.
  - **What `rf` says.** G1 requires exit 5 where rows hold each other "from another batch", or through an edited or lost entry (`rf:902-909`). Its conformance cases require this: C172 (`rf:2463`) and C220, *with a second row* (`rf:2492`).
  - **Failing case (C172).** Two creates of −64,30 on one account in one batch hold each other. The user edits one entry's amount to −64,50 and marks `x` on the other row. `rf` requires exit 5 with nothing recorded. By R4 the edited entry still holds as booked (`rec:517`), so both rows are rejected, exit 0.
  - **Failing case (C220).** The match's entry is lost and holds a create in one direction. `rf` requires exit 5. R4 rejects the match alone (`rec:516`).
  - **Why the current text is not enough.** For W23 the document says which text governs until the change and marks the affected tests **pending**. For G1 it says only "Both are to be revised". G1 calls its own rule provisional (`rf:922`), but C172 and C220 stay required, so no `decide` can pass both suites.
  - **Fix.** Say in R6 or in the gap entry that R4 replaces G1's exit 5 for these links, and name C172 (its edited variants) and C220 (second row) as superseded.

## Evidence

- **C4-ci red: confirmed as the allowed artifact.** The frozen log has one finding, `docs/design/specs/README.md:23: broken link: recovery/v1.md`, and one failed session, `docs`. In a scratch copy with both files staged, `docs_links.py` reports 0 broken links and `lint_docs.py` passes. I did not re-run the full `nox -s gate`; the frozen log shows its other sessions green (3520 tests passed).
- **C4-verify (exit 77) proves nothing about behaviour.** The patch ships prose cases only, as the brief expects. There is no executable red→green to refute.

## Attempted to refute; could not

- **The changes made for iteration 3's findings.** I traced these by hand against the W-checks:
  - CS14: `c3`'s `unverified` claim hides its entry from `m1`'s search (`ai:701`), so `m1` can pass.
  - FP12: H carries `c3`'s `hash` in a changed file, so the hold is the same on both paths.
  - OE4 and OE7: OE7 still detects a missing hold "as booked" once W23 is widened.
  - FP13, JT9 and JT11, and the durable-record rule against `0005` §10.4 and §10.6.
- **The own-entry exemption (criterion 3).** OE1 to OE6 follow from R3, R4 and R6 as written. I found no case where an exempt entry, which must pass its own row's read-back, could be the other row's lost one without the hold as booked still applying.
- **Quotations.** A script compared the quoted passages of `rec` with `0005`, `ai`, `rf` and the entry-format specification. None is misquoted.

<!-- pdca:leaf-complete -->
