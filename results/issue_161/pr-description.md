## Summary
**User impact:** `autobook propose` takes a bank's statements only in calendar order.
If you hand over February before January, January is then refused with "earlier than an
admitted statement", and the only fix is to start over in the right order. Banks whose
exports print no statement period (`periodless = true` sources) cannot be taken in at
all: every one of their statements is refused. A statement whose closing balance is
dated a few days after its period ends is refused too.

This PR lets statements arrive in any order and takes periodless sources in. It also
keeps every balance check consistent whatever the order: when a missing statement turns
up, the checks of the statements already taken in are updated, and a balance that
contradicts another holds the source for review.

Reported in [#161](https://github.com/Ralphovi/autobook/issues/161).

**Merge order:** this builds on #165 (`autobook propose`, #160) and edits the same
admission code. Please merge #165 first.

## What to look at
- **What a user sees now.** With one configured bank account:
  - `autobook propose feb.ofx`, then `autobook propose jan.ofx`: both are admitted.
    February is first recorded as having no predecessor. Once January is in, February's
    balance check is recorded as passed, anchored on January.
  - Hand over March, then January, with February missing: both are admitted. March's
    check is recorded as "not possible, a day is uncovered" until February arrives.
  - Hand over a statement whose closing balance does not match the lines between it and
    another statement's balance: it is rejected (exit 7), standard error names the
    statements it disagrees with, and the source is held.
  - Set `periodless = true` on a source: its statements chain by closing date. A first
    call admits all of the source's files or none.
  - Change `periodless` on a source that already has statements: the run is refused
    with exit 3 and nothing is written.
- **Order does not matter for statements that agree.** The test
  `test_the_order_of_arrival_does_not_change_what_is_admitted_or_recorded` runs every
  arrival order of three months and gets the same records each time. For statements that
  contradict each other, which one is admitted can depend on the order. Proposal 0005
  allows that: either file may be the wrong one, and the source is held until you decide.
- **Where the review time goes.** Almost all of the production change is in
  `src/autobook/pipeline/admission.py`. Start with the balance-chain view (`_View`) and
  the chain check (`_chain`). The rest is small: `staging.py` (reading and rewriting
  records), `cli.py` (exit 3) and a 7-line change in `statement_source.py`. About half
  the diff is the new test module.

## Root cause
#160 built admission in order only and refused, on purpose, everything the full chain
would have to handle: earlier statements, periodless sources, late balance dates. It
also had no in-call retry and compared a rejected file's balance only with admitted
balances on the same date. Proposal 0005 §5 specifies the full chain, and this is that
follow-up.

## Fix
- **One view of a source's balances per currency** (`_Part`, `_View`, `_check`). Admitted
  statements and the newcomer share it. Only statements that carry a currency give it
  covered days or lines, so a gap in the USD chain never changes a EUR record.
- **The chain check** (`_chain`). The newcomer's own check runs first, and its failure
  rejects without a hold. Then every pair of neighbouring end-of-day balances must agree
  over fully covered days. If any pair fails, every admitted statement whose recheck now
  fails is named too, each pair gets its own `balance_conflict` hold, and the newcomer is
  rejected. Otherwise each admitted statement's changed check is rewritten in the
  newcomer's transaction, in date order.
- **Later balance dates.** The covered cutoff is the earlier of the balance date and the
  period end. A balance dated after its period anchors no later check.
- **A rejected file's balances** are compared over the admitted coverage by the pair
  rule (`_scan_covered`), for refused files too. Periodless sources get only the
  same-date comparison.
- **Periodless sources** (`_periodless_shape`, `_periodless_link`): chained in
  closing-date order, `coverage_start` the day after the predecessor's closing date.
  The first call admits all or none (`_all_or_none`), and drops the holds raised only
  against the files it discards. A file that cannot be attributed to exactly one source
  starts no periodless chain. That includes a file holding an investment statement, which
  is why `Refused` in `statement_source.py` now records whether one was present.
- **The in-call retry** (`_retry`): a file rejected only as a missing statement is tried
  again after the others, until a pass admits nothing.
- **A changed `periodless` setting** (`_same_modes`) raises `GateRefused`. The CLI maps
  it to exit 3, and the call's transaction rolls back.
- **Docs, same PR:** chapter 5 *Admission and dedup* (the split-boundary text removed,
  the as-built rules added), proposal 0005 *Open questions* (the items this lifts), and
  the threat model's admission entry.

### Child-1 test cases changed
In `tests/test_admission.py`'s `CASES`, these three cases are changed. No other existing
assertion changes, and none asserted that a call does no retry.
- `balance-after-period-end`: **removed**. The statement is now admitted with
  `uncovered_day` (`tests/test_balance_chain.py:176`).
- `earlier-than-admitted`: **removed**. The statement is now admitted
  (`tests/test_balance_chain.py:112`).
- `periodless`: **renamed** `periodless-with-a-printed-period`. Its reason is now
  "periodless statement dates not as the profile writes them" (`tests/test_admission.py:941-947`).

## Verification
Line numbers are on this PR's branch.

- **Claim: a predecessor that arrives later rewrites the later statement's check in its
  own transaction, and a gap leaves the earlier statement admitted.**
  - **Checked:** `src/autobook/pipeline/admission.py:1019-1025` (rechecks in date order),
    `:543-635` (`_View`, coverage runs per currency).
  - **Test:** `tests/test_balance_chain.py:112`, `:131`, `:146` (a single uncovered day
    leaves the check not possible), `:156` (all six arrival orders, same records).
- **Claim: a balance dated after the period waits for its days to be covered, and anchors
  no later check.**
  - **Checked:** `src/autobook/pipeline/admission.py:878-906` (`_period`), `:551-582`.
  - **Test:** `tests/test_balance_chain.py:176`, `:194`, `:208`.
- **Claim: the pair rule rejects, names every statement whose check fails, and holds.**
  - **Checked:** `src/autobook/pipeline/admission.py:996-1018`.
  - **Test:** `tests/test_balance_chain.py:214`, `:269`, `:281`, `:295` (a failing pair
    that is not a neighbouring one is still named and held).
- **Claim: a rejected file is compared over admitted coverage; a periodless source only
  on the same date.**
  - **Checked:** `src/autobook/pipeline/admission.py:461-504` (`_scan_covered`).
  - **Test:** `tests/test_balance_chain.py:326`, `:353`, `:375`, `:384`.
- **Claim: each currency has its own chain.**
  - **Test:** `tests/test_balance_chain.py:408`, `:439` (a day covered in USD is not
    covered in EUR), `:450` (a USD line is left out of the EUR sum).
- **Claim: a missing statement is retried within the call until a pass admits nothing.**
  - **Checked:** `src/autobook/pipeline/admission.py:255-271` (`_retry`).
  - **Test:** `tests/test_balance_chain.py:233`, `:249`.
- **Claim: periodless sources chain by closing date, a first call admits all or none, and
  an unattributable file starts no chain.**
  - **Checked:** `src/autobook/pipeline/admission.py:274-300` (`_all_or_none`),
    `:303-322` (`_attributed`), `:1028-1080` (`_periodless_shape`, `_periodless_link`).
  - **Test:** `tests/test_balance_chain.py:466-622`, including the out-of-order case
    against the source's first statement (`:541`) and a file with an investment statement
    (`:582-608`).
- **Claim: a changed `periodless` setting is refused with exit 3 and writes nothing.**
  - **Checked:** `src/autobook/pipeline/admission.py:241-252`, `src/autobook/cli.py:310-313`.
  - **Test:** `tests/test_balance_chain.py:624-643`.
- **Red → green.** With the production change reverted to #160's admission, 51 of the
  361 tests in `tests/test_balance_chain.py` and `tests/test_admission.py` fail, all as
  assertion failures on the old refusal reasons. With the change, all pass. Several
  mutants of the coverage and currency rules were each caught by a test. `nox -s gate`
  passes (fmt, lint, mypy strict, 1452 tests, licences, typos, docs). All fixtures are
  synthetic, built with the OFX builder from #160.

## Known limits (not fixed here)
- **Holds on a refused run.** A run refused with exit 3 records nothing, including the
  correction holds 0005 §9.3 says it would still raise. A held correction in that run is
  held once the file is handed over again. This is left to the version gate (#46).
- **A periodless source changing currency** is rejected per file (exit 7), not refused
  with exit 3. A periodless source configured with two currencies is rejected per file
  rather than as a configuration error.
- **A rejected file's hold names one admitted balance**, the nearest one it contradicts,
  where 0005 says "every". The source is held either way.
- **Within one call**, a rejected file is scanned against the coverage admitted at that
  moment. If a later file of the same call completes the coverage, no hold is raised
  until the rejected file is handed over again.
- **A multi-statement file with one malformed statement** is still attributed to its
  source, so it does not stop an unrelated periodless chain from starting.
- **The retry cannot admit a file yet.** Under the current overlap rule, a file that
  supplies the missing days also overlaps the retried file, so the retry only changes the
  recorded reason. #31 changes that.
- A statement that only observes a currency (its lines are in a currency it does not
  carry) is handled as 0005 states, but checked by reading only. #31 adds the end-to-end
  case.

https://claude.ai/code/session_01Kp2ALh5DkamRwGfwNd4Rv3

Fixes #161
