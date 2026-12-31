# Security review (advisory): issue 317, propose again with the typed account

**Attacker-reachable inputs this diff touches:** the amount and date of an OFX line, which decide which ledger entry "fits" it (item 1); ledger entries saved by other writers (item 4); and the account or split the user typed, handed back in the review file (item 5) and now read from `human_correction` by `propose`. Memo text only selects a trade rule here.

## Findings

- NEEDS-HUMAN [impl] — **Medium** (the outcome, a transfer booked from both statements, is High on the scale; rated down because the user must still mark `a`, the row is queued and the writer is not built) — `src/autobook/pipeline/disposition.py:410` and `:603`: **a row with a kept edit is told of an unrelated ledger entry, but not that an approved transfer already books its line.**
  - **Input and who controls it:** any entry in the ledger with the line's amount, within ±5 days. A refund or a recurring payment is enough; no attacker is needed.
  - **What goes wrong:** the row gets `_NOT_THE_TYPED` and goes into `held`, so the pairing never gives it "pending transfer". `_disposed` adds that reason only in its gate branch (`:600`), not in the branch at `:603`. The one reason shown says that an entry does *not* move the typed account. A user who sees that the entry is unrelated has every reason to mark `a`, and nothing mentions the transfer that is really in the way. `decide` accepts it. The patch's own rule for these rows is that no reason may hide the warning that matters, since "`a` is not refused".
  - **Concrete case, run with the patch applied:**
    1. Line Y of B (+10.00, 10 Jan) has a kept edit to A. Line `TOSAVE` of A (-10.00, 10 Jan) is approved to B, so its reservation is for Y.
    2. Without a ledger entry, `propose` gives Y "pending transfer".
    3. Add the entry `B 10.00 / Expenses:Fees -10.00` on 9 Jan and run `propose` again. Y's only reason is now "the ledger already holds an entry of this amount that does not move the typed account". The reservation for Y still stands.
    4. `a` on Y, unedited, exits 0 with no note. Both sides are approved: Y to A, and `TOSAVE` to B.
    5. The result is the same with an expense account typed on Y.
  - **Fix:** keep the row out of the pairing, as the brief asks, but add "pending transfer" after the entry's reason where an approved or pending row reserves the line. The gate branch already does this for approved rows. "ambiguous match" on a kept edit takes the same path. For rows without an edit, the base deliberately leaves the search's reason alone (`tests/test_propose_correlate.py:445`), and that need not change.
  - **Test gap:** `tests/test_propose_typed_over.py:335` covers the pending transfer without an entry, and `:416` covers the entry without a transfer. No test has both.

## Checked, no finding

- **Approval.** A review written before the re-proposal is refused (exit 3), and no kept edit is pre-marked `a`: `review_file.py` drops `method` for such a row.
- **Accounts that cannot be booked.** I ran `a` on three cases, and `decide` refused each with exit 5 and recorded nothing: a typed account closed since, a typed account that now has two currencies, and the source account itself.
- **Both sides edited towards each other.** With no entry in the ledger, one side is `create` with the reservation and the other is "pending transfer".
- **Claims.** A passed-over entry is not claimed, so another line can still match it. An entry that moves the typed account but is held by the gate still sets `match_held`, and `a` is refused.
- **Known limit, not raised again.** A second booking beside an entry that does not move the typed account is accepted in the brief (*Open questions*, 3) and is now stated in the threat model.
- **Money.** Kept splits stay integer cents through `load_splits` and `dump_splits`. The new comparisons use `Decimal`, and there is no float.
- **Privacy.** `human_correction` holds only account paths, amounts and match identities, and is left out of the `repr` of `ProposalColumns`. The new queue reasons are fixed text. The diff adds no log, network or model call.
- **Resource use.** Kept edits of one amount are searched a bounded number of times each, and a test guards that.
- **SQL.** The new column is bound as a parameter.

**How this was checked:** the bundle's 72 tests pass in a scratch copy of the target. The finding and the refusals above were reproduced there with synthetic data, through the CLI commands. For the two-sided edit case, the kept edits were set with SQL.

<!-- pdca:leaf-complete -->
