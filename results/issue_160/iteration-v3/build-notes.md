# Build notes — #160 ofx-parser-and-admission-core (iteration 3)

Base: `bc4cc46` (the folded result of #145 on main `80f10c1`). Worktree `autobook.pdca-wt-l0`.
This iteration starts from iteration 2's patch (`iteration-v2/patch.diff`, applied as is). It
fixes the five holes in the whole-or-nothing invariant named in the iteration-2 carry-forward.
Each fix has a red→green regression test through `propose`, and most also have a parser-level
test. Iterations 1 and 2's notes on the base design still hold:
- the parser is a pure `read_statements(bytes)`;
- configuration lives in `config.py`;
- the store is `staging.py`, with one `BEGIN IMMEDIATE` per call;
- admission follows §5's call order;
- the **D4 seam is `staging.Store.admit`** (criterion 6, unchanged).

See `iteration-v1/build-notes.md` and `iteration-v2/build-notes.md`. Below I note only what
changed.

**Runner:** `engine/scripts/run-verify.sh` (with `PDCA_BUNDLE` and `PDCA_WORKTREE` set) gave
**`C4 PASS — red without the fix (250 of 255 failed), green with it`**. The 5 tests that stay
green are `tests/test_skeleton.py`'s. Through `engine/nox.sh`, the target's own sessions all
pass:
- `fmt -- --fix` (ruff format plus ruff check --fix, run over every touched file before the
  patch was cut);
- `lint`, `types` (mypy), `typos`, `docs`;
- `test`: 996 passed and 1 skipped on 3.12, 3.13 and 3.14. 3.11 is not installed, so nox
  skips it.

## The carry-forward, item by item

Line numbers are in the worktree with the patch applied.

| # | Hole | Fix | Regression tests |
|---|---|---|---|
| 1 | A structural aggregate nested one level down was neither refused nor read: a record was dropped, a correction was missed, a nested statement went uncounted | **Placement.** `_PLACE` (`src/autobook/pipeline/statement_source.py:168`) gives, for every element the reader reads, the parents it may stand directly in. `_Open.add` (`:391`) marks the file misshapen when an element stands anywhere else, which refuses it as "does not parse as OFX". The rule covers more than the aggregates the carry-forward lists: `BANKTRANLIST`/`LEDGERBAL`/`AVAILBAL`/`BALLIST`/`CURDEF` only in a statement; `BANKACCTFROM` only in `STMTRS` and `CCACCTFROM` only in `CCSTMTRS`; `STMTTRN` only in `BANKTRANLIST`; `DTSTART`/`DTEND` only there; `TRNAMT`/`DTPOSTED`/`FITID`/`MEMO`/the three markers only in `STMTTRN`; `BALAMT`/`DTASOF`/`CURRENCY`/`BAL`/`VALUE`/`CURSYM` in their parents; `FI` only in `SONRS`, which sits in `SIGNONMSGSRSV1`, which sits in `OFX`. **Nested statements.** `_readable` (`:681`) walks into statements, so a statement or `INVSTMTRS` at any depth inside another counts, and the file is refused as "holds more than one statement". **Scan.** Each cash statement collects, as a `_Found` (`:671`), its account aggregates, records and `LEDGERBAL`s at any depth, but not those of a statement nested inside it, which is scanned on its own. `_scan_node` (`:745`) reads those. | `tests/test_ofx.py:521`: 14 shapes, including a list in the list, in a record or in an unknown aggregate; a balance in an aggregate or in the list; an account nested, or a card account in a bank statement; `CURDEF`, `DTEND`, `TRNAMT` or `CURRENCY` nested; a marker nested in a record or outside one; an `FI` in the statement. `:550`: 4 nested-statement shapes → MULTIPLE. `:554`: the nested statement is scanned on its own. `:572`: nested records and balances are still scanned. End to end, `tests/test_admission.py`: the cases `nested-statement` (`:392`), `nested-transaction-list` (`:398`, the reviewer's −500.00 record) and `nested-correction-record` (`:399`); `:780` (nested correction → `cash_correction` hold, nothing staged); `:797` (a `LEDGERBAL` nested in an unknown aggregate still raises `balance_conflict`) |
| 2 | Tag names were matched case-sensitively: `<stmttrn>` was an unknown aggregate and its record was dropped | `_upper` (`statement_source.py:404`) interns the upper-cased name and marks the file misshapen when the written name differs. It is used for the open tag and for the closing tag of a closed leaf. Because every name is matched upper-cased, a `<correctfitid>` or a `<ledgerbal>` is placed, kept and **scanned** as the element it names. The file is still refused, and the hold scan still sees it. | `tests/test_ofx.py:619`: `<stmttrn>`, `<StmtTrn>`, `<correctfitid>`, an unclosed `<reversalfitid>`, `<ledgerbal>`, a lower-case closing leaf tag, and a lower-case closing aggregate tag. `:623`: a lower-case marker, record and balance are still scanned. `tests/test_admission.py:400` (`lower-case-record`: a first statement, so exit 7 where it was exit 0); `:780` (a lower-case marker raises its hold) |
| 3 | An undated balance supplied currency coverage | `balance_currency` is now recorded only from balances **with a usable date**: `_dated_currencies` (`src/autobook/pipeline/admission.py:399`), used at `:372`. The incoming side `_carried` (`:410`) counts `CURDEF` plus the same dated currencies, and the row side `_carries` (`:420`) reads `statement_currency`/`balance_currency`, so both sides count alike, as §5 states ("an undated balance carries nothing"). Comment at `src/autobook/staging.py:455`. | `tests/test_admission.py:669`, case `month-skipped-behind-an-undated-balance`: the reviewer's Jan USD / Feb EUR with an undated USD balance / Mar USD case, where March is now rejected "previous statement not admitted". `:954`: the undated statement's `balance_currency` is NULL and the dated one's is `EUR`. The existing positive `test_a_currency_carried_by_every_month_continues_its_chain` and `month-skipped-in-a-carried-currency` still pass: a dated `BALLIST` balance still carries. |
| 4 | Card issuer taken from any `FI`, the first in document order | `_signon_issuer` (`statement_source.py:619`) reads only `OFX/SIGNONMSGSRSV1/SONRS/FI`. `FI` anywhere else is also refused by placement (item 1). | `tests/test_ofx.py:636`: an `FI` inside `CCSTMTRS` is refused, and the scan names the sign-on's issuer (none). An `FI` placed *before* the sign-on is not read as the issuer, which the old first-in-order read would have done. `tests/test_admission.py:477` (`card-issuer-inside-the-statement`: the reviewer's case, now exit 7 where it was exit 0) |
| 5 | Fractional seconds were dropped, so `000000.001` read as midnight | `_DATE` captures the fraction, and `_moment` (`statement_source.py:532`) keeps it in `Moment.time` (`"000000.001"`). A fraction of zeros only is dropped. Admission's existing rule (`time not in (None, "000000")` for the start, `_END_OF_DAY` for the cutoffs) then rejects it as "intraday cutoff not supported". | `tests/test_ofx.py:222` (five forms, a zone suffix among them). `tests/test_admission.py:543`, `:548`, `:553` (fractional start, end and balance as-of → intraday) |

## Decisions taken this iteration, and why

- **Placement covers every element the reader reads, not only the four aggregates the
  carry-forward names.**
  - The defect class is "an element read only directly in its parent is silently ignored
    one level down". A `TRNAMT` or a `CURRENCY` nested in an unknown aggregate in a record
    belongs to that class too: it would be ignored, and the line would take `CURDEF`.
  - Names the profile **also** uses elsewhere in a well-formed cash statement are left
    out: `NAME`, `BANKID`, `BRANCHID`, `ACCTID`, `ACCTTYPE`.
    - They appear in `BANKACCTTO`/`CCACCTTO` and `PAYEE`, which ofxstatement writes
      inside `STMTTRN`.
    - Placing them would refuse real converter output.
    - Where they are not read they hide no money and no record. The comment above
      `_PLACE` says so.
- **`STMTRS`/`CCSTMTRS` themselves are not placed** (they may stand directly in `OFX`, as
  `test_xml_escapes_are_decoded_once` writes them). A nested one is counted instead, so the
  reason is the one the carry-forward asks for ("multiple statements"), not "does not
  parse".
- **A marker sets a flag on the innermost open record** (`_Node.marked`, set at
  `statement_source.py:460`); it is not kept as a node wherever it stands.
  - This keeps item 6 of iteration 1 (memory) intact. A junk body of markers allocates
    nothing: see the new `markers-out-of-place` and `lower-case-markers-out-of-place` junk
    cases in `tests/test_ofx.py`.
  - The parsed (well-formed) path still reads markers with `present()`. Placement
    guarantees that a well-formed file's markers are direct children of their record.
- **`235959.999` is an intraday cutoff.** This reads 0005 §4.6 rule 9 literally: `235959`
  is the end of the day, and "any other time" rejects. That is fail-closed. It is recorded
  as a new bullet in 0005 *Open questions* ("Milestone 3a").
- **Item 3 via what `balance_currency` holds, not a new column.**
  - §11 describes `balance_currency` as "the stated balances' currency". It is now the
    *dated* stated balances' currency, NULL when none is dated.
  - Its readers in this child are the anchor filter, the conflict scan and `_carries`.
    The first two already require a date, so only `_carries` changes behaviour, which is
    the fix.
  - Recorded in ch.5's schema comment (`05-building-block-view.md:1109`), in the ch.5
    *Admission* list, and in 0005 *Open questions*, which replaces iteration 2's
    "counts whether or not dated" bullet.

## Alternatives rejected, with their cost

- **Item 3 via a new `balance_dated` column.**
  - Cost: +1 column in `_SCHEMA`, +1 field in `StatementRow` and in `AdmittedStatement`, +2
    in the insert/select column lists (about 6 lines).
  - It is also a column §11 does not have, which #161 and #31 would have to reconcile.
  - The chosen change is 0 columns and about 12 lines in `admission.py`, and both sides
    still count alike.
- **Item 1 by refusing every unknown aggregate inside a statement.**
  - About 3 lines, but it refuses ofxstatement's own `BANKACCTTO` (and any `PAYEE`).
  - That over-rejects real converter output, which breaks fitness-to-purpose.
- **Item 2 by refusing a lower-case name without reading it as upper case.** It saves
  about 3 lines (`_upper` instead of a plain check), but the hold scan would then be blind
  to `<correctfitid>`, so a lower-case correction record would raise no `cash_correction`
  hold.
- **Keeping every marker as a node wherever it stands** (for the scan).
  - About 2 lines simpler, but each `<CORRECTFITID>x` in junk would cost a `_Node` (about
    90 bytes) per 15 bytes of input.
  - Measured on a similar shape, that is about 7× the file, right at the memory test's 8×
    bound. The flag costs 0 allocations.

## Refute-my-own-test (forced answers)

- **(a) Genuine red?** Yes, in two ways.
  - `run-verify.sh`'s red leg reverts every non-`tests/` hunk: **250 of 255 failed**, with 0
    collection or setup errors.
  - To show that each *new* test binds its *specific* hole and not just the missing
    modules, I built **iteration 2's production code alone** (`build/v2check/`,
    git-ignored inside the worktree: base `src` plus only the `src/` hunks of
    `iteration-v2/patch.diff`). I ran the current tests against it: **43 failed**. Those 43
    include every new case:
    - the 4 fraction parser cases, all 14 placement shapes, the 4 nested statements, the
      nested-statement scan, the nested-scan test, 5 of the 7 case shapes, the lower-case
      scan and the issuer test;
    - end to end: `nested-statement`, `nested-transaction-list`, `nested-correction-record`,
      `lower-case-record`, `card-issuer-inside-the-statement`, the 3 `*-by-a-fraction`
      cases and `month-skipped-behind-an-undated-balance`. All of these failed on v2 with
      `assert 0 == 7`: the file **was admitted**;
    - the nested correction hold and the nested `LEDGERBAL` conflict hold. Both failed on v2
      on the missing hold. I reordered the second test's assertions so that its red is the
      hold, not the incidental "overlaps" reason;
    - the `balance_currency` NULL assertion.
  - Two parser shapes, `a-closing-tag` and `a-closing-aggregate-tag`, pass on v2 too. A
    mismatched lower-case closing tag already ended v2's parse. I kept them as guards for
    `_upper` on closing tags; they do not claim a regression.
  - **This check found a fault in my first test.** The `lower-case-record` case first
    passed on v2: my `_stmttrn` helper copied `DTSTART`/`DTEND` along with the record, so v2
    refused the file as a repeated element. I narrowed the helper to the record alone
    (`tests/test_admission.py` `_stmttrn`), and the case now fails on v2 with exit 0.
- **(b) Production path?** Yes.
  - Parser tests call `statement_source.read_statements`.
  - Every admission test calls `autobook.cli.main(["propose", …])` against a real
    Beancount ledger loaded through `book.reader`, and reads the store back with stdlib
    `sqlite3`.
  - No mock was added. The only monkeypatch is still criterion 6's seam,
    `staging.Store.admit`.
- **(c) Fixture includes the fault?** Yes. Each file carries the actual fault:
  - the reviewer's nested `BANKTRANLIST` with a real −500.00 record;
  - a nested record with a real `CORRECTACTION`;
  - a real lower-case `<stmttrn>` record in a first statement (no predecessor, so no
    balance check could catch it);
  - an `FI` inside `CCSTMTRS` with no sign-on issuer;
  - `DTSTART` of `20260101000000.001`;
  - a February whose USD balance really has no `DTASOF`, between USD statements that
    really were admitted through `propose`;
  - a `LEDGERBAL` really nested in an unknown aggregate, conflicting with a really admitted
    January.

## Gaps and things for the human

- **The PR body must list the "settled with milestone 3a" questions** for the human to file
  as issues, as in iterations 1 and 2. New this iteration: the *Open questions* bullet on
  fractional seconds, and the rewritten carried-currency bullet.
- **Names not placed** (`NAME`, `BANKID`, `ACCTID`, … nested in an unknown aggregate) are
  dropped rather than refused. They carry no money and no record. A `PAYEE/NAME` leaves the
  staged `name` empty. It is named here in case the human wants it stricter.
- **Carried over, not in this carry-forward:** `BALLIST`/`BAL` `VALUE` is read as money
  whatever `BALTYPE` says. `INVSTMTRS` records now count as loose for the marker scan
  (`identity` None). Before, the walk stopped at an investment statement. This is
  fail-closed; the file is refused as an investment statement either way.
- **Stale diagrams (#114):** I did not open `docs/design/architecture/diagrams/`.
- **Not run:** `nox -s licences` (no new dependency) and the Docker test environment (the
  brief lists no external dependencies). The Fava test skips itself.
- `build/v2check/` and a few `build/tmp*` bytecode dirs are git-ignored scratch inside the
  worktree, used for refutation (a). They are not in the patch. Nothing was pushed and no PR
  was opened.
- Copies of the two test modules are in the bundle under `tests/`. The authoritative ones
  are in `patch.diff`.
