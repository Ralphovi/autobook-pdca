**Attacker-reachable inputs this diff touches:** the saved review file (a typed account or split, stored in `human_correction` and now read back by `propose`); OFX lines (their amount, date and memo decide which entry or transfer a row is compared with); and entries saved by the ledger's other writers.

**Result: no security finding, and nothing for a human to adjudicate.** The main harm here needs no attacker: a payment booked twice because a reason was hidden (High on the threat model's scale). I tried to produce that and could not, beyond the limits the brief already accepts.

## What was checked

Citations are to `$PDCA_TARGET`. The probes ran on a copy of the target with synthetic data, in an environment built in this sandbox. The bundle's own 235 tests pass there too.

- **Booking without approval, or something other than what was approved: no finding.** `src/autobook/pipeline/decide.py:439` (`_carried`) replaces only `human_correction`. It never touches `status`, `approved_account` or `approved_splits`. A kept edit is re-proposed as `pending`, and `src/autobook/pipeline/review_file.py:791` drops `method` for it, so `may_premark` (`:297`) cannot write it `a`. A changed proposal raises `revision` (`src/autobook/staging.py:1399`), so an older review cannot approve it.
- **Second booking through a hidden reason: no finding.** The paths are `src/autobook/pipeline/disposition.py:890` (`_entries_told`) and `_transfer_reasons`. I ran 300 random worlds with X typed over to B. They varied the configuration order, 0 to 2 entries moving B or an expense account, 0 to 3 lines of B (some approved), and competing lines of A.
  - X was never a create without a reason while a fitting entry lay within five days.
  - Where no other transfer line of A competed, an approved or pending row of B leading to A was always named.
  - A second `propose` never changed anything.
  - With both sides typed over to each other, one is a create with a reservation and the other is "pending transfer".
  - Limit: the random worlds had one currency and no splits, held legs or unconfigured source. For those I rely on the bundle's matrix (`tests/test_propose_typed_over.py:1602`).
- **Memo text or accounts reaching a reason, a log or a model: no finding.** The new reasons are fixed texts or engine codes. With a marked memo and a closed typed account, `propose` printed neither. `ProposalColumns.human_correction` is kept out of `repr` (`src/autobook/staging.py:430`). Nothing new crosses the model adapter.
- **Malformed `human_correction`: no finding.** Six malformed or unusual records (such as `saved` as null, a number, an empty list, or a split part without an amount) all left `propose` at exit 0. None without a usable `saved` account was treated as an edit (`src/autobook/staging.py:593`, `load_saved`).
- **Money: no finding.** Typed amounts stay integer cents, and entry amounts are compared as `Decimal`. No float was added.
- **Resource use: no finding.** `src/autobook/pipeline/disposition.py:1395` (`_if_let_in`) runs the pairing again for each queued edit. With 5,000 pending rows, 20 such edits took 0.77 s against 0.45 s with none. The worst case tried, 400 edits on an unconfigured source with all lines on one day, took 13 s. Only the user can create edits, one row at a time, so a statement file cannot trigger this.
- **Tests of the harmful case: adequate.** The bundle covers the double-booking cases, not only the friendly path, and asserts that `a` leaves the row `approved`, not just exit 0. C4-verify shows 235 of 235 red without the fix.

## Not raised

These are accepted in the brief and stated in the patch's threat-model text: the queue reason is the only warning before `a` until #299 and #38; a typed account refuses a single fitting entry that does not move it; and a row without a kept edit is told less.

<!-- pdca:leaf-complete -->
