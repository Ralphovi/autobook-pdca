## Summary
**User impact:** Autobook cannot take a bank or card statement in yet. There is no
command to hand it one: the statement reader, the check that decides whether a statement
may be used, and the store where pending bookings wait for review were placeholders.
Nothing downstream (proposals, review, booking) has anything to work on until this step
exists.

This PR adds `autobook propose FILE…`. It reads each OFX statement and checks it against
the configured accounts, the ledger and the statements already taken in. It then either
admits the statement whole, staging its lines as pending proposals, or rejects it whole
with a plain reason and stages nothing. The ledger is only read, never written.

Reported in [#160](https://github.com/Ralphovi/autobook/issues/160).

**Merge order:** this builds on #164 (the threat model rewritten for the Beancount
design), because both edit `.oss-scanner/threat_model.md`. Please merge #164 first. No
other open PR touches these files.

## What to look at
- **What a user sees.** Write a `config.toml` that names one bank account (an
  `[[sources]]` entry: ledger account, bank ID, account ID, currencies) and points
  `[ledger] main` at a Beancount ledger that opens that account. Then:
  - `autobook propose jan.ofx` prints `file 1: admitted` and exits 0;
  - running it again prints `file 1: skipped`: the same file never changes anything twice;
  - a file that cannot be used, for example a statement for an account not in the
    configuration, prints `error: file 1: rejected: <reason>` on standard error and exits
    7. Nothing of that file is staged. Once the configuration names the account, the same
    file is admitted;
  - `--json` prints one report entry per file: position, checksum, status and reason.
- **What is deliberately not done yet.** Some statements are rejected for now instead of
  being handled:
  - one that overlaps, or comes before, a statement already taken in;
  - one from a source whose statements have no printed period;
  - one whose closing balance is dated after the period it covers.

  Each is checked again every time it is handed over, so nothing is lost. #161 (the full
  balance chain) and #31 (the overlap rule) lift these. There is no writer lock yet (#38).
  Until then, one `propose` call holds a single SQLite write transaction from its first
  read to one commit at the end.
- **Where the review time goes.** Most of the diff is tests and docs. The production code
  is:
  - the parser, `src/autobook/pipeline/statement_source.py`, which uses the standard
    library only;
  - admission, `src/autobook/pipeline/admission.py`;
  - the store, `src/autobook/staging.py`;
  - the configuration, `src/autobook/config.py`;
  - the command, `src/autobook/cli.py`.

  The parser is the largest piece. It takes hostile input, so most of its tests are about
  malformed files.

## Root cause
`statement_source.py`, `admission.py` and `staging.py` were skeleton stubs that raised
`NotImplementedError`, and `cli.py` had only `export`. Proposal 0005 (§4.2, §4.6, §5, §11)
specified the command, the OFX profile, the admission rules and the store, and the driver
contract was settled in #158. None of it was built.

## Fix
- **Parser** (`read_statements(bytes)`): a pure function. It reads OFX 1.0.2 SGML bank
  (`STMTRS`) and card (`CCSTMTRS`) statements into identity, `CURDEF`, period, stated
  balances (in integer cents) and lines. Lines carry `FITID`, the `DTPOSTED` day, cents,
  and `NAME`/`MEMO` byte for byte. It refuses:
  - OFX 2.x, another header, or a declared character set other than UTF-8 or ASCII;
  - a syntax error, a repeated singleton element, or an element out of its place;
  - a tag name not in upper case;
  - several statements in one file, or an investment statement.

  A refusal still carries what the hold scan needs: every intact record's correction
  markers and every readable statement's identity and end-of-day closing balance. This
  holds past syntax errors, undecodable bytes, a refused header and the 40-level nesting
  limit, where closing tags are matched exactly.
- **Admission** runs every rejection reason in proposal 0005 §5's fixed call order. Each
  reason rejects the whole statement. A cash correction or reversal records a
  `cash_correction` hold, and a conflicting closing balance records a `balance_conflict`
  hold, even when the file is rejected for another reason first.
- **Store**: SQLite with `user_version = 1`, with `statements`, `statement_lines`,
  `proposals` (`AB-` + ULID) and `correction_holds`. The directory is `0700` and the file
  `0600`, and the store is refused otherwise. A line is keyed by its bank ID, or by
  checksum + ordinal, in separate namespaces.
- **Configuration** at `$XDG_CONFIG_HOME/autobook/config.toml`, or `--config`. Unknown
  keys and duplicate sources are exit 2.
- **Command**: exit 0 when nothing is rejected; exit 7 on any rejection, while the other
  files of the call still go through; exit 2 for usage, configuration and ledger-load
  errors. `--producer FILE STRING` and `--originals-from -` follow the driver contract
  (#158). Errors name positions and fixed reasons, never a memo, account number, amount or
  path.
- **Docs, same PR:**
  - chapter 5 (package layout, statement source, admission, staging store, §5.5);
  - proposal 0005: the conservative v1 answers and the open questions below;
  - `AGENTS.md`: a dated note that the writer lock is not built yet;
  - the threat model's admission and component entries;
  - `tests/test_skeleton.py`;
  - the exit-code comment in `cli.py`: the numbering of §4.3 is now fixed.

## Verification
Line numbers are on this PR's branch.

- **Claim: an unusable statement is rejected whole, and nothing of it is staged.**
  - **Checked:** `src/autobook/pipeline/admission.py:211-224` (`_judge`: a rejection
    records the reason and returns before `store.admit`) and `:136-181`
    (`admit_statements`: an admitted checksum is skipped).
  - **Test:** `tests/test_admission.py:1030`,
    `test_each_rejection_rejects_the_whole_statement_and_stages_nothing`. It has one row
    per reason (`CASES`, `:511`). Each row asserts exit 7, the position and reason on
    standard error, `status = rejected`, and no proposal or line row.
- **Claim: a call is one transaction.** A failure after one file has been written, or a
  ledger that does not load, leaves the store exactly as it was.
  - **Checked:** `src/autobook/cli.py:310-342` (`_admit`, one `store.transaction()` around
    the ledger load and every admission) and `src/autobook/staging.py:233-245`
    (`BEGIN IMMEDIATE`, rollback on any exception, one commit).
  - **Test:** `tests/test_admission.py:2532` and `:2566`.
- **Claim: holds are recorded even for a file that cannot be used.**
  - **Checked:** `src/autobook/pipeline/admission.py:211-213` and `:277-310` (`_scan`
    runs before any reason).
  - **Test:** `tests/test_admission.py:1068-1622`. It covers a truncated file, several
    statements, a syntax error, a bad byte, a refused header, and nesting past the depth
    limit at 34 and 45 levels (`:1411`, `:1449`).
- **Claim: the chain and idempotency.** Consecutive statements chain their balance check,
  and handing over an admitted file again changes nothing.
  - **Test:** `tests/test_admission.py:1663`, `:1840`, `:1863` and `:1878`.
- **Claim: an intraday cutoff on any stated balance rejects.**
  - **Checked:** `src/autobook/pipeline/admission.py:551-582` (`_period`).
  - **Test:** `tests/test_admission.py:2040` (a noon `AVAILBAL` cannot bridge a gap in
    its currency).
- **Claim: privacy and store permissions.**
  - **Test:** `tests/test_admission.py:2590` (no memo, name, account ID, bank ID, amount
    or path reaches standard error or a stored reason), `:2618-2656` (`0700`/`0600`,
    another schema version is refused).
- **Claim: the parser follows §4.6.**
  - **Test:** `tests/test_ofx.py`, 67 test functions, for example `:53` (bank), `:81`
    (card issuer from the sign-on), `:95` (name and memo byte for byte), `:887`/`:903`
    (scan data from a refused file), and `:1695`/`:1734` (memory and work stay
    proportional to hostile input).
- **Red → green.** With every non-test change reverted, 652 of the 657 new tests fail; the
  5 that pass are `tests/test_skeleton.py`'s structural checks. With the change, all pass.
  `nox -s gate` passes (fmt, lint, mypy strict, 1398 tests, licences, typos, docs). The
  test suite also passes on Python 3.12 and 3.13. All fixtures are synthetic: OFX from a
  standard-library builder (`tests/fixtures/synthetic/ofx_builder.py`), a Beancount ledger
  and config in `tmp_path`.

## Known gaps (not fixed here; proposed as follow-ups)
- **Two card statements in one rejected file.** When the file holds two card bodies with
  the same card ID and different issuers, the second card's holds can land on the
  first's identity, and its balance-conflict hold can be missed. The file is still
  rejected and nothing is staged. Only hold attribution is affected.
- **Refusal cost on Python 3.12/3.13.** One rejected statement with thousands of distinct
  account aggregates and balances takes superlinear time, about 3 s at 8,000 and 1.5 MB,
  while the store's write transaction is held. On 3.14 it is linear.
- **Header spelling.** `ENCODING:utf-8` (lower case), and `ENCODING:UTF-8` with a
  `CHARSET` other than `NONE`, are refused. Should they be accepted?
- **Payee aggregates.** A line whose counterparty is in a `<PAYEE><NAME>` aggregate, not
  a `NAME` leaf, is staged with an empty name. This affects classification input only.
- **Diagram.** `docs/design/architecture/diagrams/booking-run-sequence.mermaid` shows
  `propose` taking the writer lock and checking the journal and pre-images. As built it
  does neither yet (#38). The diagram was left unedited here, per #114.

## Open questions to file as issues
Proposal 0005 *Open questions* → "Milestone 3a: what v1 answers conservatively" records
each of these as settled for v1 but still open:
- a line dated before `DTSTART` rejects the statement;
- an intraday cutoff (a time other than midnight, or end of day for the cutoffs, a
  fraction of a second included) rejects the statement;
- a memo-format change stays rejected; it comes with the overlap rule (#31);
- an admitted statement is never replaced by a corrected conversion;
- no `balance_conflict` or `cash_correction` hold can be cleared;
- a periodless source's chain is never restarted; such sources are rejected for now;
- no ledger seeding: a source's first statement has no predecessor, and a chain cannot
  start before its first admitted statement;
- no gap can be declared;
- a closing balance dated after the period end rejects the statement, until #161;
- which currencies a statement carries for the missing-statement and earlier-statement
  rules: `CURDEF` plus each dated balance with an amount;
- every stated balance (`LEDGERBAL`, `AVAILBAL`, money `BALLIST` entries) is held to the
  amount, intraday and currency rules, and only `LEDGERBAL` anchors the check.

https://claude.ai/code/session_01Kp2ALg29vDCLLGQNh7ebkw

Fixes #160
