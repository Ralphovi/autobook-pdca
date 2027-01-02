# issue 355, iteration 4: build notes

Base: `e5b61f8` (`pdca-integrate: issue_289`, on `main` `7d10819`). The patch also applies to
`7d10819` itself. "Base" line numbers are the target branch before the patch; all others are the
tree with `patch.diff` applied. Test line numbers are in `tests/test_opening_balance.py`.

**In short.** `autobook propose` now refuses an account's first statement that disagrees with the
ledger. Both findings of iteration 3 are fixed and tested. The adjustment works differently from
iteration 3: what older lines hold is no longer recomputed in admission, `propose`'s own search
says it. Three behaviour questions and the contract change are yours (*For sign-off*).

## What changed since iteration 3

1. **An older line that `propose` does not match kept its entry** (C5). Iteration 3 searched the
   older lines with the plain search. `propose` does more: it queues every line of a source with
   several currencies, passes over trade lines, and drops a match that the FX-leg gate holds or
   that does not move the account the user typed. The reported case was the first of these four;
   the other three were wrong in the same way. Admission now gets the claims from `propose`'s
   search itself, `disposition.claims_before` (`src/autobook/pipeline/disposition.py:327`), run
   over the older rows alone and writing nothing. Tests: `:688` (all four), `:721`.
2. **A staged line dated after the balance never took its entry out** (adversary). Every line of
   the source dated from the first day on now counts, also after the balance's date, beyond a gap,
   or in a statement of another currency (`src/autobook/pipeline/admission.py:1470-1481`). The bank
   booked such a payment after the first day, so its balance before that day is without it,
   whatever statement the line is in. Tests: `:440`, `:452`, and `:466` for the limit.
3. **A bookmarked account could stop the call with exit 2** (T3). The bookmark is now looked for in
   a first request that searches nothing (`admission.py:1423-1426`). Test: `:389`.
4. **The glossary's exemption was imprecise** (T2): `10-quality-risks-glossary.md:96`. Scenario Q4
   (`:29`) also said that a first statement is only recorded as "not possible"; it now names the
   comparison.

I did not work on the deferred findings.

## Why this is enough

What a line matches depends only on lines of the same account, currency and amount that sort
before it. So the search over the older rows alone gives them the matches that the search over all
rows gives. Admission changes nothing else that search reads: no currency beyond the configured
ones, no rule, no corpus row. For the lines from the first day on, the plain search is right: an
entry dated before that day which fits a later line also fits every earlier one of the same amount.

## The change

Source files are under `src/autobook/`, documents under `docs/design/`.

| What | File | Base | Patched |
|---|---|---|---|
| The two reasons | `pipeline/admission.py` | after `:127` | `:144-145` |
| `Books`: chart of accounts, `existing`, `claims_before` | same | after `:148` | `:167-179` |
| Comment on `Outcome.detail`; module docstring | same | `:157`; `:33`, `:57-64` | `:190-192`; `:33-38`, `:62-73` |
| `Books` passed through | same | `:190`, `:224-227`, `:292`, `:304`, `:416` | `:225`, `:260-263`, `:328`, `:340`, `:452` |
| The call, after every other rule | same | `:424` | `:460-462` |
| `_View.anchored`, `_View.run_start` | same | after `:677` | `:716-722` |
| `_opening`, `_booked_later`, `_money` | same | after `:1328` | `:1378`, `:1450`, `:1507` |
| `claims_before`; first half of `disposition_rows` split off as `_run_search` | `pipeline/disposition.py` | `:310-429` | `:327`, `:368`, `:473` |
| `_claims_left`, also used where nothing is searched | same | `:776`, `:795-796` | `:862-864`, `:949` |
| Skipped rows return before admission; `Books` built | `cli.py` | `:563-564`, `:573` | `:564-578`, `:587` |
| `BalanceQuery`, `BalanceResult`, `existing` version 5 | `contracts.py` | `:119-120`, after `:331`, `:626` | `:121-122`, `:334`, `:648` |
| ... parsed and written | same | after `:1272`, `:1307`, `:1328`, `:1495`, `:1587` | `:1312`, `:1348`, `:1370`, `:1538`, `:1648` |
| The balance, summed by `_moved_cents` | `book/reader.py` | after `:316`, `:1354` | `:319`, `:1361` |
| `ledger_request(..., balances=)` | `pipeline/correlator.py` | `:767`, `:780` | `:769`, `:783` |
| Threat model | `.oss-scanner/threat_model.md` | `:216`, `:252`, `:282-286`, `:1422-1426` | `:216-221`, `:257-259`, `:289-305`, `:1441-1448` |
| Contract, admission, standard error | `architecture/05-building-block-view.md` | `:121-136`, `:239`, `:280`, `:497`, `:558`, `:641`, `:658-662`, `:1554`, `:3177` | `:121-137`, `:241`, `:289`, `:506`, `:571`, `:655`, `:673-707`, `:1599`, `:3222` |
| Admission, step 5 | `architecture/06-runtime-view.md` | `:239` | `:239-245` |
| Order 5 is built | `architecture/09-build-order-and-roadmap.md` | `:47` | `:47` |
| Q4; *Balance check* | `architecture/10-quality-risks-glossary.md` | `:29`; `:96` | `:29`; `:96` |
| The reason, the adjustment | `proposals/draft/0005-beancount-ledger.md` | `:860-866`, `:3019-3020`, `:4341` | `:860-868`, `:3021-3022`, `:4343-4344` |

Of the 121 lines added to `disposition.py`, 22 are old lines that moved. Skipped rows return to
pending before admission and no longer after it, in the same transaction, so that the check sees
the rows `propose` will search. Nothing else in admission depends on whether a row is skipped.

**Existing tests.** Ledgers got the opening entries their statements imply (base:
`tests/test_admission.py:40-55`, `:192`, `:1816-2142`; `tests/test_balance_chain.py:116-723`;
`tests/test_staging.py:257-644`; `tests/test_store_binding.py:480`). Requests got the new argument
(`tests/ledger/test_existing*.py`, `tests/test_match_existing.py:254`, `:1309`,
`tests/test_transfer_screen.py:122`), and one test the new version
(`tests/ledger/test_existing_bookmarks.py:697-702`). No statement lost a balance and no assertion was
loosened.

## Rejected

- **Keep iteration 3's search and leave out the older lines of a source with several currencies.**
  One more condition where it collected them, `... and row.post_date < first and len(held) < 2`,
  instead of +121/-27 lines in `disposition.py`. It repairs the reported case only. The cases
  `trade`, `fx-leg` and `typed-over` of `:688` would still fail, as they do on iteration 3's code.
- **Call `disposition_rows` for the older rows.** About 6 lines instead of the split:

  ```python
  found = disposition_rows(older, store, config=config, coa=coa, corpus=corpus,
                           inputs=inputs, existing=existing)
  claims = left + [(account, currency, c.matched_entry, pid) for pid, c in found.items()
                   if c.disposition == "match_existing"]
  ```

  It rewrites `transfers_pending` (`pipeline/disposition.py:485-486`), so admission would write
  reservations, also for rows that a rejected first call withdraws again. It would also count the
  old claims of the open rows it is not given.
- **Read the match stored with each older row.** The second statement above, over the stored rows:
  about 4 lines. A row staged in the same call has none yet (`:849`), and an entry booked since is
  missing (`:654`, `booked-since`).
- **Leave the check inside `_statement`,** as in iteration 3. The same number of lines, but
  `_scan_rejected` (`pipeline/admission.py:373`) runs `_statement` again for every rejected file and
  would ask the ledger again each time.

The brief itself rules out amounts in the recorded reason, a warning instead of a rejection, and a
reader method outside the contract.

## Refuting the test

**(a) Genuine red?** Yes. I ran the harness's `run-verify.sh` on the files handed in: 1042 pass with
the fix, 519 of 1042 fail without it, no import errors. Look at the new file only: 53 of its 65 cases
fail without the fix. In 52 of them `propose` ends with exit 0, or admits a file of the call, where
it must refuse; one needs the new contract type. The other 12 are statements that must stay
admitted. The 466 red tests outside the new file fail only because the request has a new argument,
which proves nothing about the defect.

On iteration 3's code 11 of the 65 fail: 10 for its behaviour, among them both findings, and one
only because the message is worded differently.

**(b) Production path?** Yes. The tests run `autobook propose` through `cli.main`, and `review-file`
and `decide` where a row is approved, skipped or typed over, on a real ledger file and a real SQLite
store. Nothing of Autobook is mocked. One test asks the reader directly, for the contract.

**(c) Fault in the fixture?** Yes. For finding 1 the ledger holds the early payment, staging an older
line it fits, and January another: 966.00 must be refused and 981.00 admitted. For finding 2 the line
that books the early payment is staged and dated after the balance: 981.00 must be refused and
996.00 admitted. Nearly every refusal has such a neighbour that must be admitted. All data is
synthetic.

**Breaking the code on purpose.** I broke 44 mechanisms one at a time; the new tests catch 37. The
other seven:

- three filters in `claims_before` and one day limit in `_opening` that cannot change the result
  (claims are kept per account and currency; days after the balance do not move the first day);
- ignoring `unverified` rows: no row can have that status before #38;
- searching an already staged line a second time as if it were new: it matters only for an approved
  line with two candidates (question 2 below);
- giving a file that is tried again within the call no older claims: no test combines the two. The
  retry is the same function call (`admission.py:340`).

**Two random comparisons,** throwaway scripts that are not in the patch:

- `claims_before` against the full search of `propose`: 250 random worlds, 68 comparisons each, no
  difference. Iteration 3's search would have been wrong for 12,311 of 98,892 rows.
- the whole check against a second implementation I wrote from the brief: 490 judged statements, no
  difference (288 refused, 202 admitted, 97 with an entry taken out). Every payment there has its own
  amount, so it says nothing about lines with two candidates.

## Checks run on the final tree

- `engine/nox.sh gate`: all eight sessions pass, 4961 tests on Python 3.14.
- The whole suite on Python 3.11, the oldest version CI uses: 4959 pass, 2 fail. The same two fail
  in the same way with `src/` at the base, so the patch does not cause them:
  `tests/ledger/test_export.py::test_with_standard_error_closed_...[exported]` and
  `tests/test_propose_classify.py::test_with_a_standard_descriptor_closed_...[error]`. I did not look
  for the cause. It may be this sandbox: check that CI is green on 3.11 for `main`. I did not run
  3.12 and 3.13.
- `run-verify.sh`: C4 PASS. `check-threat-model-touch.sh`: pass.
- The commit hook's two checks by hand, `gitleaks` over the patch and each file, and the forbidden
  file names: nothing found. My `gitleaks` is 8.21.2, the hook pins 8.30.1. I did not run
  `pre-commit` itself.
- One early run of a throwaway script picked up a `tests` folder of another session in the shared
  temporary directory and left four `.pyc` files in it (`/tmp/claude-1000/tests`). They do no harm,
  and I left them there.
- **Not run:** `check-testenv-collect.sh`. It needs Docker, which my sandbox cannot reach. The new
  test file imports only the standard library, pytest and test modules that are there already.

## For sign-off

Three questions the brief does not settle. The code follows its wording in each.

1. **A line the user approved as a separate payment** still has an earlier entry of its amount taken
   out, because every line is searched. A right statement can then be refused, or a wrong one
   admitted.
2. **A line with two candidates adjusts nothing, also where the user chose one of them.** A right
   statement can be refused until the ledger's date is changed.
3. **A refused statement is admitted without comparison** once a later month with a balance has been
   admitted (criterion 4).

To know before you accept:

4. **Contract change:** `existing` goes from version 4 to 5. INTEGRATION §4 leaves that to you.
5. **Proposal 0005 says more than before.** "A line of the statement" became "a line dated from
   `coverage_start` on, of the statement or staged from another" (base `:864-866`). Finding 2 cannot
   be fixed under the old wording. This sentence, base `:4341` and the two edits in ch.10 are not on
   the brief's list of documents.
6. **New exit 7:** a user whose opening balance is not booked is now refused.
7. **Balances on standard error:** whoever keeps that output keeps them. The PR description must say
   that they are there and not in the recorded reason, unlike the issue and the old text of 0005.

## Known limits

- The other direction is not adjusted: a payment the bank booked before the first day and the user
  dated on it or later. The statement is refused, although the books are complete. 0005 makes one
  adjustment only.
- An early entry whose bank line has not been handed over yet cannot be taken out. Handing over the
  statement with that line first solves it.
- On an account with several currencies and no bookmark, an entry near the first day that the
  contract cannot carry now stops the call with exit 2 if it fits a line. Accounts with one currency
  already do that.
- A balance dated after its own period is compared only when a later statement with a balance
  completes the run. Otherwise the check at completion (#274) is the first.
- In a periodless first call, a later file may report a mismatch of its own once the first one is
  refused. The call is refused whole either way.
- Statements already admitted are not judged again.
- A judged statement with older open lines costs one more search and, where kNN is configured, one
  more build of its index. That happens only until the source has a balance that can anchor.
