# issue 355, iteration 2: build notes

Base: `e5b61f8` (`pdca-integrate: issue_289`, on `main` `7d10819`). `path:line` citations are on
that tree with `patch.diff` applied. This is the previous attempt's patch with the
carried-forward findings fixed; the design is the same.

## What changed since iteration 1

1. **An older line outside the run lost its entry to a line inside it** (C5, adversary 1).
   The check dropped the claims of every open row but searched only the lines of the judged
   run. It now searches the source's open rows dated before the run along with them, oldest
   first as `propose` does, and counts only the run's lines: `admission.py:1430-1437` (the
   rows), `:1443-1447` (their searches), `:1479-1505` (`_booked_before`). Rows dated after the
   run's first day need nothing: the run's lines are searched before any later one.
2. **Skipped rows** (found while fixing 1). `propose` returned them to pending *after*
   admission, so an older skipped row was missing from this search but took the entry a moment
   later. `store.return_skipped()` now runs before admission (`src/autobook/cli.py:564-565`),
   in the same transaction. Admission reads no row's status anywhere else.
3. **Untested parts** now have tests: an entry dated inside the period (`:302`), a line of 0.00
   (`:311`), and an approved row whose claim must count (`:427`, `approved`), all in
   `tests/test_opening_balance.py`.
4. ch.5 says so too: `05-building-block-view.md:691-695` and `:1594`.

I did not work on the nine deferred findings. Eight are plan-review points that the current
brief already answers. **The first, from the security review, is still open and is yours to
decide**: see the first known limit below.

## The whole change

- **The check**: `src/autobook/pipeline/admission.py:1391-1511`, called at `:881` (first
  periodless statement) and `:891` (all others, after the chain checks, so a statement that
  fails the chain keeps that reason). `_View` helpers at `:714` and `:718`, reasons `:144-145`.
- **The ledger's balance through the contract**: `BalanceQuery` and `BalanceResult`
  (`src/autobook/contracts.py:335`, `:649`), `existing` version 4 to 5 (`:122`), answered at
  `src/autobook/book/reader.py:1361` with `_moved_cents`. `Store.proposal_ids_by_key`
  (`src/autobook/staging.py:924`).
- **Documents**: ch.5, ch.6, ch.9, ch.10, proposal 0005, `.oss-scanner/threat_model.md`.
- **Existing tests**: ledgers got the opening entries their statements imply, and
  `ExistingRequest` its new argument. No statement lost a balance and no assertion was loosened.

Rejected: values in the recorded reason, and a warning instead of a rejection (both ruled out
by the brief); a `Reading.balance()` outside the contract, which would save most of the 77
changed lines in `contracts.py` but bypass the pipeline's only way to the ledger.

## Checks run

All through nox, on the final tree:

- `nox --no-install -s gate`: fmt, lint, types, test-3.14, typos and docs succeeded. The licence
  session failed there only because it needs PyPI; run again with network access it succeeded.
- `gitleaks stdin` on every changed file: no findings. I did not run `pre-commit run`.
- I did not run `run-verify.sh` this time. I did its red leg by hand, for the new test file only.

## Refuting the test

**(a) Genuine red?** Yes. With every non-test hunk reverted (`git apply -R --exclude=tests/*`),
30 of 40 cases in `tests/test_opening_balance.py` fail; with the fix, all 40 pass. 29 of the 30
fail through `autobook propose`; the contract round trip fails only on the missing
`BalanceQuery`. The other 10 are "must still be admitted" guards, green on `main` by nature.

C4-verify will report many more failures, from old tests that pass the new `balance_queries`
argument. Those show a changed signature, not the defect.

I also broke one mechanism at a time and ran the file. Each break is caught:

| Broken | Fails |
|---|---|
| older rows not searched (iteration 1's defect) | `..._older_line_outside_the_run_...` [pending, skipped, booked-since], `..._same_call_...` |
| "dated before the period" dropped | `..._dated_in_the_period_...` (both days) |
| the same, `<=` for `<` | the same test, `2026-01-01` only |
| zero guard removed | `test_a_line_of_zero_is_not_searched` |
| remaining claims ignored (`claims = []`) | `..._older_line_outside_the_run_...` [approved] |
| no claims left out | `..._pending_match_of_a_line_outside_the_run_...`, `..._same_call_...` |
| staged lines not under their own ID | `..._match_the_user_approved_...` |
| skipped rows returned after admission | `..._older_line_outside_the_run_...` [skipped] |
| bookmark, uncovered days or admitted balances ignored | one test each |

**(b) Production path?** Yes. The tests run `cli.main(["propose", ...])`, and `review-file` and
`decide` where a row is approved or skipped, on a real ledger file and a real SQLite store.
Nothing of Autobook is mocked.

**(c) Fault in the fixture?** Yes. The older-line test holds the older line, the entry and the
line in the run that also fits it, and checks both directions: 981.00 is refused and 966.00
admitted. It then checks that `propose` gave the entry to the same line. All data is synthetic.

## For sign-off

1. **Contract change** (`existing` 4 to 5): INTEGRATION §4 leaves it to you.
2. **Behaviour change**: a user whose opening balance is not booked now gets exit 7.
3. **PR description** must say that the balances are on standard error and not in the recorded
   reason, unlike the wording of the issue and of 0005. That decision is not on the issue yet.
4. **Privacy exception**: a driver or service that keeps standard error keeps the balances.

Known limits:

- **An early entry whose line comes after the balance's day is not taken out** (the open deferred
  finding). Only lines up to the closing balance's date are searched (`admission.py:1428`). If a
  first statement covers 1 to 2 January and the user dated a payment 30 December that the bank
  booked on 3 January, a right ledger is refused, and a ledger wrong by exactly that amount can
  be admitted. It needs a balance within about four days of the first day, so daily or very short
  exports. The code follows 0005 §5 ("a line of the statement") and the brief ("through E").
- **An older pending row that `propose` will not match still keeps its entry here.** `propose`
  passes over a row held by the FX-leg gate, a trade line, or a row whose typed account the entry
  does not move, and may give the entry to a line in the run. The check uses the plain search, so
  it leaves the entry with the older row. That follows the brief's "whether it would match it or
  queue it for confirmation", and is stated in the code and ch.5. For a gate-held row I think it
  is right (the entry may well be its payment); for a typed account it can be wrong. An exact
  answer needs admission to classify and gate every row first, that is steps 1 and 2 of
  `disposition_rows`, which also needs the rules, the profiles and the kNN index. I read this from
  the code; no test covers it.
- A line approved as **create** that has an entry of its amount dated before the period still has
  that entry taken out: the brief has every line searched, whatever its status.
- A balance dated after its own period is compared only when a later statement **with a balance**
  completes the run. Otherwise the completion check (#274) is the first to compare it.
- In a periodless first call, once the first file is rejected a later one is judged as first and
  may report its own mismatch. The whole call is rejected either way.
- Statements already admitted are not judged again.
