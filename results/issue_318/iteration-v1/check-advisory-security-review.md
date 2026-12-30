Inputs this diff touches: OFX-derived line dates, accounts and currencies held in staging (threat model item 1), and ledger entries, `pad`s and `autobook-reconciled` directives saved by other writers or made by a plugin (item 4). No memo, payee, paperless, model or review-file input is touched.

The diff adds a second way for an entry to be hidden from the transfer screen, so the question is whether an entry that no line has accounted for can be hidden. One reproduced case does it, and a second needs two offsetting edits. Nothing in `src/` calls the screen yet, so neither is live until `propose` or apply does (#38).

## Findings

- NEEDS-HUMAN [human] — **High once wired (a transfer booked from both statements)**, `src/autobook/book/reader.py:1344` and `src/autobook/pipeline/correlator.py:282`: **a `pad` hides a change to the reconciled period.**
  - **Input and who controls it:** the user's own `pad`/`balance` pair on the searched account, plus a late statement of another account. No attacker is needed.
  - **What goes wrong:** the loaded balance includes the loader's padding. An entry added between the `pad` and its `balance` shrinks the padding by the same amount. The balance at `through_date` therefore stays at the recorded value, `_unchanged` returns true, and the new entry is left out for its date although no line of the account has accounted for it. The later line stays create-eligible.
  - **Reproduced** with the `World` fixture of `tests/test_transfer_screen.py`. Add `day(-9) pad B Equity:Opening`, `day(3) balance B 300.00 EUR` and `reconciled(bank=30000, ledger=30000)`. Then add `booked_side(world)` (B +105.00 on `day()`), and screen a +98.00 line of B on `day(1)`. The result is `(None, [])`; it should be `("transfer amounts disagree", [first])`. The same case with an ordinary opening entry instead of the `pad` gives the finding correctly.
  - **Why a human decides:** the brief requires padding to count in the balance (criterion 5), and the `apply-in` rule compares only balances, so the patch follows its instructions. Leaving padding out would break the comparison with the recorded balance. The choices are to treat the period as changed when a `pad` can absorb an entry in it (safe, but an account opened with a `pad` may get little use from its bookmark), to have the bookmark record the padding too (#274), or to accept the gap and name it in the threat model. `.oss-scanner/threat_model.md:427-436` does not mention it now. The only `pad` test (`tests/test_transfer_screen.py:945`) checks the sum, not this case.

- **Same severity class, much less likely; no separate action requested**, `src/autobook/pipeline/correlator.py:292` and `src/autobook/book/reader.py:1328`: **an in-transit entry redated past the bookmark is still subtracted.**
  - **Input and who controls it:** the user moves a listed in-transit entry to a date after `through_date`, and another entry of exactly the same amount enters the period.
  - **What goes wrong:** the redated entry is no longer in the loaded balance, but its movement is still taken off it. Both comparisons pass and the replacement entry is hidden.
  - **Reproduced:** bookmark `ledger=10500, bank=0, in_transit=(w,)`, with `w` (+105.00) now on `day(2)` and a new +105.00 entry of A on `day()`. The screen of B reports only `w`, not the new entry. In this example the row is still queued, because `w` is in the window; it would not be if `w` had moved out of it.
  - The specification's wording ("less what these entries move") allows this. If the rule is reopened for the `pad` case, also requiring each in-transit entry to be dated on or before `through_date` would close it.

## Checked, no finding

- **Fails closed:** a missing or tied bookmark, a null balance or movement, an empty in-transit list, an identity on no entry or on several, and a wrong bank balance all make the entry count. `unapplied` is a required argument.
- **Unapplied lines:** `Store.first_unapplied` (`src/autobook/staging.py:883`) covers every status except `applied`, per account and currency, through the bookmark's own date. The query is fixed text with no input spliced in.
- **Hard hold:** `_findings` tests `held` before either exclusion, so a bookmark never releases an `unverified` claim. This is tested for a match and for the create itself.
- **Right account:** each searched leg uses its own account's bookmark, never the source's. Copies of an entry are judged by their own dates.
- **Hostile numbers and entries:** no float enters the path. `1E+999999999`, a part of a cent and an unhashable plugin entry give a null or no content hash; none fails the request or allocates in proportion to the exponent.
- **Calendar ends (#316):** `_in_window` now uses the clamped `_window`, and still raises when no search covers the window.
- **Privacy:** the new contract fields hold dates, counts, cents and identities only. Nothing new reaches a log, a model backend or a queue reason, and the fixtures are synthetic.
- **Tests:** the four changed test files pass here (380 passed, in a scratch copy with beancount 3.2.3), matching `gate-logs/C4-verify.log`. Apart from the `pad` case above, they cover the unfriendly paths.

<!-- pdca:leaf-complete -->
