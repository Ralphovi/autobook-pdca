# Build notes — #160 ofx-parser-and-admission-core (iteration 2)

Base: `bc4cc46` (the folded result of #145 on main `80f10c1`). Worktree `autobook.pdca-wt-l0`.
This iteration starts from iteration 1's patch (`iteration-v1/patch.diff`, applied as is) and
fixes the carry-forward's six reproduced defects and two human decisions. Each one has a
red→green regression test. Iteration 1's notes on the base design still hold: the parser is a
pure `read_statements(bytes)`, configuration is `config.py`, the store is `staging.py` with
one `BEGIN IMMEDIATE` per call, admission follows §5's call order, and the D4 seam is
`staging.Store.admit`. See `iteration-v1/build-notes.md`; I do not repeat it here except where
something changed.

**Runner:** `engine/scripts/run-verify.sh` (with `PDCA_BUNDLE` and `PDCA_WORKTREE` set) →
**`C4 PASS — red without the fix (204 of 209 failed), green with it`**. The 5 tests that stay
green are `tests/test_skeleton.py`'s, which are in the patch and do not bind this fix. Through
`engine/nox.sh` (the target's own sessions) `fmt` (ruff format), `lint` (ruff check), `types`
(mypy), `typos` and `docs` all pass, and so does `test` (950 passed, 1 skipped, on 3.12, 3.13
and 3.14). `ruff format` was run with `--fix` on every touched file before the patch was cut.

## The carry-forward, item by item

| # | Defect / decision | Fix (path:line in the worktree) | Regression test(s) |
|---|---|---|---|
| 1 | Whole cents were decided after the 28-digit default context had rounded the value | `_cents`, `src/autobook/pipeline/statement_source.py:480`. `Decimal(text)` is exact. It is scaled with `scaleb(2)` inside a `localcontext` whose precision is the digit count + 2, with `Inexact` and `Rounded` trapped, and the integral test runs in that same context. The digit cap is now 100 per side (was 30). | `tests/test_ofx.py:177-187` (`1.000000000000000000000000000001`, `-1.0…01`, `12345678901234567890123456.785`, a 61-digit fraction); `tests/test_admission.py:383`, `:388` (`sub-cent-*-beyond-28-digits` → "amount not in whole cents") |
| 2 | An amount over 64 bits raised an uncaught `OverflowError`, and the whole call was lost | The parser returns state `"range"` outside `[-2**63, 2**63-1]` (`statement_source.py:95-97`, `:480`). Admission rejects it as "amount out of range" (`src/autobook/pipeline/admission.py:69`, `:453`), after "not whole cents". `Store.staged_sum` now sums in Python, not with SQLite's `sum()` (`src/autobook/staging.py:286`), so in-range lines whose total passes 64 bits cannot overflow either. | `tests/test_ofx.py:183-187` (boundaries: `±` max ok, one cent past → range); `tests/test_admission.py:393`, `:398` (cases); `:972` (one call: a valid peer is admitted, the bad file is rejected with exit 7 and its reason recorded); `:988` (Feb lines of `2**62` + `2**62`; March reconciles exactly to `2**63-1`; this was exit 2 before) |
| 3 | Repeated once-only elements were read first-wins, and records outside `BANKTRANLIST` were dropped | `_ONCE` (`statement_source.py:103`) lists, per aggregate, what the profile allows once. `_Open.add` (`:338`) flags a second one, and any `STMTTRN` whose parent is not `BANKTRANLIST`, as misshapen. `read_statements` refuses that as "does not parse as OFX" (`:687`). This happens after the multiple-statement and investment checks, so their own reasons still come first. | `tests/test_ofx.py:439`, one parametrised case per shape: second `BANKTRANLIST`, `LEDGERBAL`, account aggregate, `CURDEF`; second `TRNAMT`, `DTPOSTED`, `FITID`, `NAME`, `MEMO`, `CURRENCY` in a record; a record directly in `STMTRS`, in another aggregate, or outside the statement. End to end: `tests/test_admission.py:679` (a correction in a second list → rejected, nothing staged, `cash_correction` hold) |
| 4 | The scan was lost when a file was cut inside a character | `_body` (`statement_source.py:428`) now returns the text up to the first bad UTF-8 byte together with a flag. The file is still refused, and the prefix is still built and scanned. `Scanned.closing` became `closings` (a tuple). `_scan_node` (`:652`) scans every intact `LEDGERBAL` and every intact `STMTTRN` anywhere in the statement, so a repeated list or balance cannot hide a marker or a balance. | `tests/test_ofx.py:311` (cut after 1 and after 2 bytes of a 3-byte character: the earlier statement's marker and closing balance survive); `:445` (a misshapen file still yields the second list's marker and both balances); `tests/test_admission.py:698` (end to end: the cut file records its `cash_correction` hold) |
| 5 | The gap check looked only at the incoming `CURDEF` | `_carried` / `_latest_covered` (`admission.py:399-435`). For each currency this statement carries, the latest day covered by admitted statements of the source that carry it gives "earlier than an admitted statement" (`cutoff < latest`) and "previous statement not admitted" (`start - latest > 1 day`); see `admission.py:354-358`. | `tests/test_admission.py:587` (case `month-skipped-in-a-carried-currency`: Jan carries EUR+USD through a dated USD balance, Feb is EUR only, March USD → "previous statement not admitted"); `:907` (the positive: USD carried every month → March admitted, so the rule does not over-reject) |
| 6 | The parser held a list of every tag match (~77× the file in memory) | `_build` (`statement_source.py:365`) reads `_TAG.finditer` lazily with a one-match lookahead. A leaf is kept only where the reader reads it (`name in _ONCE[parent]`, or a `_STRUCTURE` tag). An aggregate the reader does not look for is dropped when it closes with nothing kept in it. Tag names are interned, and leaves share an empty tuple instead of owning a list. | `tests/test_ofx.py:468`: tracemalloc peak < 8× the file for 1 MB of flat closed pairs, flat unclosed leaves, nested unknown pairs, and known leaves out of place. Measured: 2.0× for every junk shape (was 71–79×), and 6.3× for a realistic 5000-line statement. |
| 7 | (human) `uncovered_day` is #161's; fail closed here | `_period` rejects a closing balance dated after the period end with "closing balance after period end not supported yet" (`admission.py:77`, `:523`). That reason is judged again on every handover, because a rejected file is always judged from the start. `_balance_check` no longer returns `uncovered_day`. An uncovered interval now rejects as "previous statement not admitted" (`admission.py:581`, `:624`), which fails closed. | `tests/test_admission.py:513` (case `balance-after-period-end`: a February statement whose balance is dated 1 March. This is the reviewer's reproduction, and it used to be admitted with `uncovered_day`) |
| 8 | (human) "Account open" includes the closing balance's as-of date | `_open` (`admission.py:476`): reject if any line day **or** the closing balance's as-of day is before `open`. Days of the period with neither may precede it. The close rule is unchanged (the last day used, period end included). | `tests/test_admission.py:469` (Jan, no lines, balance dated Jan, account opened 1 Feb → rejected); `:886` (period 15 Jan–15 Feb, a line on 10 Feb, balance on 15 Feb → admitted) |
| 9 | (human) Fitness-to-purpose: the interim rejections are accepted | No change | — |

## A consequence of item 7 that changed one check order

Once item 7 holds, a closing balance always lies inside its own coverage: `start ≤ as-of ≤
end`, so coverage ends on the as-of date. Take two statements with the same as-of date and
different amounts. They always share that day. "Conflicting closing balance" (criterion 2)
could therefore never be given, because the D1 overlap fired first. The conflict test is now
judged **before** the overlap (`admission.py:347-351`). The hold is unaffected: it is
recorded by the scan, whatever rejects the file.

The order of checks inside one file is my own, as in iteration 1; §5 fixes only the order of
files. Iteration 1's conflict case used a balance dated after the period end, which item 7
now rejects. I rebuilt it: January is admitted, then a statement for 20–31 January with
another balance on 31 January (`tests/test_admission.py:599`). The "rejected for another
reason first" hold test now uses a line before `DTSTART` instead of an overlap.

## Decisions taken this iteration, and why

- **What a statement "carries" (item 5).** 0005 §5 says a statement carries its `CURDEF` and
  every currency in which it states a balance **with a usable date**. Staging (§11) records
  `balance_currency` but not whether that balance was dated: a `BALLIST`-only dated balance
  leaves `closing_balance_date` NULL. I count a stated balance's currency on **both** sides,
  dated or not (`_carried` at `admission.py:399`, `_carries` beside it).
  - If the two sides counted differently, a gap could slip through to `_covered` and an
    `uncovered_day`. I sketched that case: an undated USD balance counted on the row side
    but not on the incoming side.
  - Counting more can only reject more. It differs from §5 only for an undated balance in a
    currency other than `CURDEF`, which is exotic.
  - It is recorded as an *Open questions* entry in 0005, and in ch.5.
  - Rejected alternative: a new `carries` column. That is one more column than §11's
    "only the columns this child writes", and #161/#31 would have to reconcile it.
- **The fail-closed branch in `_balance_check` (`admission.py:624`) is unreachable by
  design.** Carriers of a currency stay contiguous by induction: every new carrier starts
  the day after the latest one. I kept it as a reject rather than an `assert`, so that a
  future rule change fails closed instead of crashing the call. No test reaches it. A test
  would need a store planted by hand, which is not a production path.
- **The scan reads the first value of a repeated *leaf*, and every copy of a repeated
  *aggregate*.** Keeping duplicate leaves would bring back the memory cost of item 6
  (repeated `<NAME>x` would build a node each). Aggregates are where markers and balances
  live, and they are all kept. The file is refused either way, so the first value is never
  admitted. It only decides which hold is raised.
- **Repeated `CURRENCY` in `LEDGERBAL`/`AVAILBAL`** is also refused (`statement_source.py:139`),
  because `_currency` reads it there.
- **No size cap.** With the lazy build the cost is a few times the input whatever the
  shape, so a cap would add a refusal reason without closing a hole.
  - Rejected alternative: a cap on element count. It needs a number chosen with no
    evidence, and a real 300 000-line statement could hit it.

## Alternatives rejected this iteration, with their cost

- **Item 1 by string arithmetic** (split on `.` and check that the digits after the second
  are all zero): exact and about the same size, about 6 lines. I did not use it because the
  carry-forward asks for exactness from the `Decimal` itself (exponent, or a `localcontext`
  with `Inexact` trapped). The `localcontext` version is 8 lines.
- **Item 2 by catching `OverflowError` in `cli._propose`:** 2 lines, but it treats the
  symptom. The call would still fail whole (exit 2), the peer file would be lost, and there
  would be no recorded reason. The *Failure granularity* rubric rules it out. The range
  reason removes the cause, and costs one reason constant, one state and 2 lines in
  `_content`.
- **Item 3 by a tree walk after the build** (`_misshapen(root)`, 25 lines, which I wrote
  first): correct, but it needs the duplicates kept in the tree, which defeats item 6. I
  replaced it with the check in `_Open.add`, about the same size, which drops a duplicate
  leaf as it is read.
- **Item 6 by a file-size cap only:** 3 lines, but the ratio for a small file stays at
  ~77×. The lazy build is about 60 lines changed in `_build`.

## Refute-my-own-test (forced answers)

- **(a) Genuine red?** Yes, in two ways.
  - `run-verify.sh`'s red leg reverts every non-`tests/` hunk: **204 of 209 failed**, with 0
    collection or setup errors.
  - I also checked that every *new* regression test binds its *specific* defect, not just
    the missing modules. I built iteration 1's production code alone
    (`build/v1check/`, git-ignored; base `src` plus only the `src/` hunks of
    `iteration-v1/patch.diff`) and ran the current tests against it: **43 failed**.
  - The 43 include every new case of items 1–8:
    - the 28+-digit fractions and range values;
    - every misshapen shape;
    - both mid-character cuts;
    - the junk-memory cases;
    - `account-not-yet-open-on-the-balance-date`, `balance-after-period-end`,
      `month-skipped-in-a-carried-currency`, the conflict case;
    - the repeated-list hold;
    - the cut-file hold;
    - the out-of-range peer call;
    - the >64-bit sum (exit 2 there: "the staging store failed").
  - The two "positive" tests (`:886` admitted-after-open and `:907` carried-chain) pass on
    iteration 1 as well. They guard against over-rejection; they are not regressions.
- **(b) Production path?** Yes.
  - Parser tests call `statement_source.read_statements`.
  - Every admission test calls `autobook.cli.main(["propose", …])` against a real Beancount
    ledger loaded through `book.reader`, and reads the store back with stdlib `sqlite3`.
  - The only monkeypatch is criterion 6's named seam (`Store.admit`), unchanged from
    iteration 1.
  - The memory test measures the production `read_statements` with `tracemalloc`.
- **(c) Fixture includes the fault?** Yes. Each file carries the actual fault:
  - the 30-digit amount;
  - `2**63` cents;
  - the second `BANKTRANLIST` holding a real `CORRECTACTION`;
  - bytes cut inside a real multi-byte character;
  - a store where January really carried USD and February really did not;
  - a balance really dated 1 March;
  - an account really opened on 1 February in the ledger.

  Earlier states are admitted through `propose`, not planted.

## Gaps and things for the human

- **The PR body must list the "settled with milestone 3a" questions** for the human to file
  as issues (as in iteration 1).
  - New this iteration: two more *Open questions* bullets under "Milestone 3a" in 0005.
    One is the after-period-end rejection (lifted by #161). The other is the "carried"
    counting of undated balances.
- **Stale diagrams (#114):** I did not open `docs/design/architecture/diagrams/`.
- **Iteration 1's non-carry-forward point stays open:** `BALLIST`/`BAL` `VALUE` is read as
  money whatever `BALTYPE` says. ofxstatement does not write `BALLIST`. The human did not
  list it for this iteration.
- **The ch.5 *Admission and dedup* "as built" list** now names "amount out of range", the
  account-open rule, the conflict-before-overlap order, the carried-currency gap rule and the
  after-period-end rejection. It also states that no statement is admitted with
  `uncovered_day`.
- **Not run:** `nox -s licences` (no new dependency) and the Docker test environment (the
  brief's External dependencies is none). The Fava test skips itself.
- `build/v1check/` is a git-ignored scratch tree inside the worktree, used for refutation (a).
  It is not in the patch. Nothing was pushed and no PR was opened.
