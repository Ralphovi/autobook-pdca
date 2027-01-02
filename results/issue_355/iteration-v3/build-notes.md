# issue 355, iteration 3: build notes

Base: `e5b61f8` (`pdca-integrate: issue_289`, on `main` `7d10819`). `path:line` citations are on
that tree with `patch.diff` applied. This is iteration 2's patch with the carried-forward
findings fixed; the design is the same.

## What changed since iteration 2

1. **An older line lost its entry when the entry had a price in another currency** (C5). The
   check told the reader that only the statement's own currency was known. `propose` passes every
   currency configured or held in staging. So an entry of -15.00 EUR quoted in USD was a trade in
   the check, which no line claims, and an ordinary payment in `propose`. The check now passes
   the same currencies as `propose` (`src/autobook/pipeline/admission.py:1443-1446`; `propose`:
   `src/autobook/pipeline/disposition.py:353-355`, `:793`). ch.5 says so
   (`docs/design/architecture/05-building-block-view.md:694-696`).
2. **Three behaviours that were right but untested** now have tests, in
   `tests/test_opening_balance.py`: each currency judged by itself (`:268`), a chain failure
   keeping its reason and its hold (`:279`), and an older line of another source or another
   currency not keeping the entry (`:569`).
3. **Two more gaps**, found by breaking the rest of the new code: a bank ID that two sources both
   use (`:440`), and a period starting on the first day of the calendar (`:201`).

I did not work on the deferred findings. Two of them are open behaviour questions for you
(*For sign-off*, 1 and 2).

## The whole change

- **The check**: `_opening` (`admission.py:1391`) and `_booked_before` (`:1488`), called at
  `:881` (first periodless statement) and `:891` (all others, after the chain checks). `_View`
  helpers at `:714`, `:718`, `:722`; reasons at `:144-145`.
- **The ledger's balance through the contract**: `BalanceQuery` (`src/autobook/contracts.py:335`)
  and `BalanceResult`, `existing` version 4 to 5 (`:122`), answered by `_balances`
  (`src/autobook/book/reader.py:1361`) with `_moved_cents`. `Store.proposal_ids_by_key`
  (`src/autobook/staging.py:924`).
- **Skipped rows** return to pending before admission (`src/autobook/cli.py:565`), so the check
  sees the rows `propose` will search. Same transaction as before.
- **Documents**: ch.5, ch.6, ch.9, ch.10, proposal 0005, `.oss-scanner/threat_model.md`.
- **Existing tests**: ledgers got the opening entries their statements imply, and requests the
  new argument. No statement lost a balance and no assertion was loosened.

Rejected: a shared helper for the set of known currencies. It would replace two lines here and
three in `disposition.py`, and `decide.py:238-240` and `review_file.py:1375` build the same map in
their own way, so it is a refactoring of four files for a separate change. The brief already rules
out values in the recorded reason, a warning instead of a rejection, and a reader method outside
the contract.

## Checks run

On the final tree, through `engine/nox.sh`:

- `gate --no-install`: fmt, lint, types, test-3.14, typos and docs succeeded. Its licence session
  failed only because it needs PyPI; run again with network access, it succeeded.
- `gitleaks stdin` over the diff: no leaks. I did not run `pre-commit` itself.
- I did not run `run-verify.sh`. I did its red leg by hand, for the new test file only.

## Refuting the test

**(a) Genuine red?** Yes. With every non-test hunk reverted, 36 of 48 cases in
`tests/test_opening_balance.py` fail; with the fix all 48 pass. 35 of the 36 fail through
`autobook propose`; the contract test fails on the missing `BalanceQuery`. The other 12 check
things that already hold on `main`, mostly statements that must still be admitted.
With iteration 2's `admission.py`, exactly the two cases of the priced-entry test (`:515`) fail.

C4-verify will report many more failures, from old tests that pass the new `balance_queries`
argument. Those show a changed signature, not the defect.

I also broke 24 mechanisms one at a time and ran the opening, admission, chain and match tests.
22 are caught, among them every one named in the carry-forward:

| Broken | Failing test |
|---|---|
| known currencies: only the statement's own / not the held ones / not the configured ones | `..._price_in_a_known_currency` (both cases / `held-in-staging` / `configured`) |
| a balance in any currency exempts | `test_each_currency_of_a_source_is_judged_by_itself` |
| older lines not filtered by source / by currency | `..._elsewhere_does_not_keep_the_entry` (one case each) |
| ledger compared before the chain | `..._fails_the_chain_keeps_that_reason_and_its_hold` |
| staged IDs of every source | `test_a_bank_id_that_another_source_uses_too_...` |
| no zero balance before the first calendar day | `test_before_the_first_day_of_the_calendar_...` |

Two are **not** caught:

- `unverified` rows ignored: no row can have that status before #38.
- Entries taken out counted by content hash alone, not by hash and `autobook-id`. It matters only
  for two entries with the same content and different IDs, each the sole candidate of a line.

**(b) Production path?** Yes. The tests run `cli.main(["propose", ...])`, and `review-file` and
`decide` where a row is approved or skipped, on a real ledger file and a real SQLite store.
Nothing of Autobook is mocked.

**(c) Fault in the fixture?** Yes. The priced-entry test holds the older line, the priced entry and
a January line that also fits it. It checks that 981.00 is refused and 966.00 admitted, then that
`propose` gave the entry to the older line. All data is synthetic.

## For sign-off

1. **Decision: a line the user approved as a separate payment** (security review, High) still has
   an earlier entry of its amount taken out. A right statement can then be refused and a wrong one
   admitted. The code follows the brief, which has every line searched.
2. **Decision: a line dated after the balance's day** never adjusts the ledger
   (`admission.py:1433`), even if it is already matched to the early entry. It needs a balance
   within about four days of the first day, so daily or very short exports. The code follows
   0005 §5 ("a line of the statement") and the brief ("through E").
3. **Contract change** (`existing` 4 to 5): INTEGRATION §4 leaves it to you.
4. **Behaviour change**: a user whose opening balance is not booked now gets exit 7.
5. **PR description** must say that the balances are on standard error and not in the recorded
   reason, unlike the wording of the issue and of 0005. That decision is not on the issue yet.
6. **Privacy exception**: a driver or service that keeps standard error keeps the balances.

Known limits:

- **An older pending row that `propose` will not match still keeps its entry here.** `propose`
  passes over a row held by the FX-leg gate, a trade line, or a row whose typed account the entry
  does not move, and may give the entry to a line in the run. The check uses the plain search, as
  the brief says. An exact answer would need admission to classify and gate every row first, which
  also needs the rules, the profiles and the kNN index. I read this from the code; no test covers
  it. It is stated in the docstring and in ch.5.
- A balance dated after its own period is compared only when a later statement **with a balance**
  completes the run. Otherwise the completion check (#274) is the first to compare it.
- In a periodless first call, once the first file is rejected a later one is judged as first and
  may report its own mismatch. The whole call is rejected either way.
- Statements already admitted are not judged again.
