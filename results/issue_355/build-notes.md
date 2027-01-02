# issue 355, iteration 5: build notes

Base: `e5b61f8` (`pdca-integrate: issue_289`, on `main` `7d10819`). The patch also applies to
`7d10819` itself. "Base" line numbers are the target branch before the patch; all others are the
tree with `patch.diff` applied. Test line numbers are in `tests/test_opening_balance.py` unless
another file is named.

**In short.** The opening check now respects what the user decided in review. Your reproduction
comes out right: February closing at 950.00 is admitted and 965.00 is refused. The rest of
iteration 4 is unchanged. I started from its patch and read its build notes, because the brief says
to keep the approach. I did not read its check files.

## What changed since iteration 4

1. **A line booked as an entry of its own takes nothing out.** `_booked_later` leaves out the
   staged rows whose saved decision creates an entry
   (`src/autobook/pipeline/admission.py:1480-1482`). `Store.ids_creating`
   (`src/autobook/staging.py:1081`) finds them by the condition `Store.claims` already used, which
   is now written once (`_CREATES`, `:545`). Tests: `:889` (your reproduction, also on an account
   with several currencies), `:918` (approved before the entry was in the ledger), `:690`
   `approved-create` (an older line).
2. **A pending line with a kept edit takes out only an entry that moves the account typed.** The
   rule is `propose`'s own. It was a function inside `disposition_rows`; it is now
   `disposition.passed_over` (`src/autobook/pipeline/disposition.py:370`), and `propose` and
   admission share the comparison in `_passes_over` (`:832`). Admission gets it through `Books`
   (`admission.py:183`, `src/autobook/cli.py:576-579`), because it must not import that module,
   which loads numpy. `match_existing` applies it (`src/autobook/pipeline/correlator.py:184`), so
   the entry stays free for the next line. Tests: `:945`, `:969`, `:986`.
3. **The guard `line.key not in known` has your test** (`:1001`: 955.00 admitted, 970.00 refused).
   The lookup now runs over all staged lines, also those left out by point 1. Otherwise a statement
   that repeats a decided line would bring it back as a new one. Test: `:1017`.
4. **Documents.** C3: `06-runtime-view.md:239-252` and `10-quality-risks-glossary.md:96` now state
   the covered-day deferral and the adjustment. The text that every line counts is corrected in
   `05-building-block-view.md:693-701`, in the docstring at `admission.py:1463-1482`, and in two
   places you did not name that said the same: proposal 0005 (`:865-878`) and the threat model
   (`.oss-scanner/threat_model.md:300-305`).

The three points you left undecided are untouched (*For sign-off*).

## The whole change

Source files are under `src/autobook/`, documents under `docs/design/`. **Bold** rows hold changes
of this round.

| What | File | Base | Patched |
|---|---|---|---|
| The two reasons | `pipeline/admission.py` | after `:127` | `:145-146` |
| **`Books`: chart of accounts, `existing`, `claims_before`, `passed_over`** | same | after `:148` | `:168-183` |
| Imports; comment on `Outcome.detail`; module docstring | same | `:76`, `:81`; `:157`; `:33`, `:57-64` | `:85`, `:90-98`; `:194-196`; `:33-38`, `:62-73` |
| `Books` passed through | same | `:190-192`, `:224-227`, `:292`, `:304`, `:416` | `:229-232`, `:264-267`, `:332`, `:344`, `:456` |
| The call, after every other rule | same | `:424` | `:464-466` |
| `_View.anchored`, `_View.run_start` | same | after `:677` | `:720-726` |
| `_opening`, **`_booked_later`**, `_money` | same | after `:1328` | `:1382`, `:1454`, `:1521` |
| **`match_existing(..., passed_over)`** | `pipeline/correlator.py` | `:146`, `:163`, `:178` | `:148`, `:166-169`, `:184-186` |
| `ledger_request(..., balances=)` | same | `:30`, `:767`, `:780` | `:31`, `:776`, `:790` |
| `claims_before`, **`passed_over`**; first half of `disposition_rows` split off as `_run_search`, with `_Run` | `pipeline/disposition.py` | `:310-429`, after `:233` | `:329`, `:370`, `:388`, `:468`; `:239-250` |
| **`_trade_lines`, `_kept_edits`, `_passes_over`**, before inside `disposition_rows` | same | `:391-417` | `:807`, `:820`, `:832` |
| `_claims_left`, also used where nothing is searched | same | `:776`, `:795-796` | `:896-898`, `:979` |
| **`_search` hands `passed_over` to the search** instead of filtering its results | same | `:801-808`, `:814` | `:921-924`, `:930` |
| **Module docstring, `__all__`** | same | `:12`, `:156-158` | `:12-15`, `:160`, `:163` |
| **`_CREATES`, `Store.ids_creating`, `Store.claims`** | `staging.py` | after `:540`, `:1072`; `:1081-1091` | `:541-548`, `:1081-1088`; `:1098-1104` |
| Skipped rows return before admission; **`Books` built** | `cli.py` | `:4-7`, `:549-550`, `:563-564`, `:573` | `:4-8`, `:550-551`, `:564-580`, `:589` |
| `BalanceQuery`, `BalanceResult`, `existing` version 5 | `contracts.py` | `:17`, `:61`, `:119-120`, `:331`, `:346`, `:354`, `:626`, `:778`, `:793` | `:17`, `:62-63`, `:121-122`, `:334-350`, `:366`, `:375`, `:648-662`, `:815-816`, `:832` |
| ... parsed and written | same | after `:1272`, `:1307`, `:1328`, `:1495`, `:1587` | `:1312`, `:1348`, `:1370`, `:1538-1555`, `:1648-1658` |
| The balance, summed by `_moved_cents` | `book/reader.py` | after `:93`, `:316`, `:1354` | `:94-95`, `:319`, `:1358-1379` |
| **Threat model** | `.oss-scanner/threat_model.md` | `:216`, `:252`, `:282-286`, `:1422`, `:1426` | `:216-221`, `:257-259`, `:289-308`, `:1444-1446`, `:1450-1451` |
| **Contract, admission, standard error** | `architecture/05-building-block-view.md` | `:121-136`, `:239`, `:280`, `:497`, `:558-559`, `:641`, `:658-662`, `:1554`, `:3177-3179` | `:121-137`, `:241-248`, `:289`, `:506-510`, `:571-573`, `:655-656`, `:673-712`, `:1604`, `:3227-3233` |
| **Admission, step 5** | `architecture/06-runtime-view.md` | `:239` | `:239-252` |
| Order 5 is built | `architecture/09-build-order-and-roadmap.md` | `:47` | `:47` |
| Q4; ***Balance check*** | `architecture/10-quality-risks-glossary.md` | `:29`; `:96` | `:29`; `:96` |
| **The reason, the adjustment** | `proposals/draft/0005-beancount-ledger.md` | `:860-872`, `:3019-3020`, `:4341` | `:860-878`, `:3025-3026`, `:4347-4348` |

**Existing tests.** Ledgers got the opening entries that their statements imply (base:
`tests/test_admission.py:40-55`, `:192`, `:1816-2142`; `tests/test_balance_chain.py:116-723`;
`tests/test_staging.py:257-644`; `tests/test_store_binding.py:480`). Requests got the new argument
(`tests/ledger/test_existing*.py`, `tests/test_match_existing.py:254`, `:1309`,
`tests/test_transfer_screen.py:122`), and one test the new version
(`tests/ledger/test_existing_bookmarks.py:697-702`). No statement lost a balance and no assertion
was loosened. New this round: `tests/test_match_existing.py:1019-1037`, for `Store.ids_creating`,
also in the states that only the writer of #38 will produce.

## Rejected

- **Recognise the decided rows in Python, in admission.** About 5 lines instead of the 17 added to
  `staging.py`:

  ```python
  def _creates(row):
      return (row.status in ("approved", "unverified", "applied") and row.matched_entry is None
              and (row.disposition in ("create", "create_split")
                   or bool(row.approved_account or row.approved_splits)))
  ```

  It would be a second definition of what `Store.claims` asks in SQL. If one changed, a row could
  claim its created entry and still take another one out.
- **Leave `match_existing` alone and search line by line in `_booked_later`.** About 8 lines
  there, as many as `correlator.py` got (half of them documentation):

  ```python
  claims = books.claims_before(name, currency, first)
  for line in sorted(searched, key=lambda line: (line.post_date, line.proposal_id)):
      hit = correlator.match_existing([line], answered, claims, unverified, ())[line.proposal_id]
      if hit.candidate is None or books.passed_over(line.proposal_id, hit.candidate):
          continue
      if hit.claim_key is not None:
          claims.append((name, currency, hit.claim_key, line.proposal_id))
      ...
  ```

  It would keep a second copy of the order and the claims of `match_existing`
  (`correlator.py:175`, `:196-199`), and the brief asks for one search.
- **Move `_booked_later` into `disposition`.** Admission would get one function instead of two, but
  its 65 lines would move, and you asked to keep the approach.
- **Work out the edits once, when `Books` is built.** No fewer lines, and every `propose` would
  classify all open rows by the trade rules, also when no statement is compared with the ledger.
  That is every call once a source has a balance that can anchor.

## Refuting the test

**(a) Genuine red?** Yes.

- *Without the patch:* the harness's `run-verify.sh` on the files handed in reports C4 PASS. 1062
  tests pass with the fix, 539 of them fail without it, and there are no import errors. Look at the
  new file only: 67 of its 79 cases fail. In 65 of them `propose` admits a statement that it must
  refuse, in one it ends with exit 0 instead of 2, and one needs the new contract type. The other
  12 are statements that must stay admitted. The 472 red tests outside the new file fail because a
  request has a new argument or a function is new, which proves nothing about the defect.
- *On iteration 4's code:* 7 of the 79 fail, each because the wrong balance is admitted: `:889`
  (both), `:918` `approved`, `:945` (`unknown-currency`, `skipped`, `queued`) and `:1017`. Those
  tests hand over the wrong balance first and stop there. So I also ran the right one by itself, in
  a throwaway test: for all three of your cases that code refuses 950.00 and admits 965.00, and the
  new code does the opposite.
- *The other seven new cases pass on iteration 4's code.* They pin the limits: a create that is only
  proposed, an edit that names the entry's own account, a trade line, a second line that fits the
  entry, an older line, and your guard case.

**(b) Production path?** Yes. The tests run `autobook propose`, `review-file` and `decide` through
`cli.main`, on a real ledger file and a real SQLite store. Nothing of Autobook is mocked. Each
decision is made by editing a review file and handing it back, not by writing to the database.

**(c) Fault in the fixture?** Yes. The ledger holds the payment dated 30 December, a staged line of
3 January fits it, and the user has typed another account on that line, or approved it as a new
entry before the payment was in the ledger. Every test of this round hands over both the right and
the wrong closing balance. All data is synthetic.

**Breaking the code on purpose.** I broke 17 mechanisms of this round one at a time, the guard among
them. `tests/test_opening_balance.py` or `tests/test_match_existing.py` catches every one. I did not
repeat the 44 of iteration 4. One of its seven survivors was a repeated line searched twice, your
guard case, which is caught now.

**A random comparison,** a throwaway script that is not in the patch: 1500 random worlds with payments
around the first day, January lines of the same amount, and random decisions made in the review
file. In each I compared the entries the check takes out with those `propose` itself matches to
January's lines.

| | Agree | Differ | Left out |
|---|---|---|---|
| Iteration 4's code | 1436 | 48 | 16 |
| Now | 1481 | 3 | 16 |

The 3 are among the 48; no difference is new. The 3 and the 16 are one situation: the user approved
a match, and the line also fits a second entry. The check sees two candidates and takes nothing out.
That is point 1 under *For sign-off*, which you left undecided. The comparison has a limit: in only
79 of the 1481 worlds is an entry taken out at all.

## Checks run on the final tree

- `engine/nox.sh gate`: all eight sessions pass, 4981 tests on Python 3.14.
- The whole suite on the other versions CI uses. 3.12 and 3.13: all 4981 pass. **3.11: 4979 pass,
  2 fail.** The same two fail in the same way on the untouched base, so the patch does not cause
  them: `tests/ledger/test_export.py::test_with_standard_error_closed_...[exported]` and
  `tests/test_propose_classify.py::test_with_a_standard_descriptor_closed_...[error]`. I did not
  look for the cause. It may be this sandbox: check that CI is green on 3.11 for `main`.
- `run-verify.sh`: C4 PASS. `check-threat-model-touch.sh`: pass.
- The commit hook's two checks by hand, `gitleaks` over the patch and each file, and the forbidden
  file names: nothing found. My `gitleaks` is 8.21.2, the hook pins 8.30.1. I did not run
  `pre-commit` itself.
- **Not run:** `check-testenv-collect.sh`. It needs Docker, which I was not given. The new test file
  imports only the standard library, pytest and test modules that are there already.

## For sign-off

Left as they were, because you have not decided them. The code follows the brief's wording:

1. A line with two candidates adjusts nothing, also where the user chose one of them. Your guard
   case depends on this.
2. The adjustment is also made where the balances already agree without it.
3. A refused statement is admitted without comparison once a later month with a balance has been
   admitted (criterion 4).

To know before you accept:

4. **Contract change:** `existing` goes from version 4 to 5. INTEGRATION §4 leaves that to you.
5. **Proposal 0005 says more than before** (`:865-878`): the adjustment covers a line "of the
   statement or staged from another", and leaves out a line whose saved decision asks for another
   booking. This passage, `:4347-4348` and the edits in ch.10 are not on the brief's list of
   documents.
6. **New exit 7:** a user whose opening balance is not booked is now refused.
7. **Balances on standard error:** whoever keeps that output keeps them. The PR description must say
   that they are there and not in the recorded reason, unlike the issue and the old text of 0005.

## Known limits

- New this round, and only once the writer of #38 exists: if the user moves an entry that Autobook
  created to a day before the period, nothing is taken out for it, because its line counts as
  decided. The statement is then refused.
- New this round: each entry found for a line reads the open rows once more, 14 ms with 5,001 open
  rows. It happens only for lines within five days of the first day, and only until the source has a
  balance that can anchor.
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
