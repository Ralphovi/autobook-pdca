# Build notes — #160 ofx-parser-and-admission-core

Base: `bc4cc46` (the folded result of #145 on main `80f10c1`). Worktree `autobook.pdca-wt-l0`.
Run through the project's runner, `engine/scripts/run-verify.sh`: **C4 PASS — red without the
fix (160 of 165 failed), green with it.** The 5 that pass in the red leg are
`tests/test_skeleton.py`'s, which is in the patch; they do not bind this fix. Also green:
the whole suite (903 passed, 1 skipped for a missing Fava), `ruff format --check`, `ruff check`,
`mypy` (strict), `typos`, `lint_docs`, `docs_links` (all through the nox venvs).

## What I built, and where

| Change | Where |
|---|---|
| Parser: pure `read_statements(bytes) -> Statement`, or `Refused(reason, scanned)`; `scan(statement)` for the hold scan | `src/autobook/pipeline/statement_source.py` (whole file; was the stub at `:16-18`) |
| Configuration: `[ledger]`, `[[sources]]`, `Source.matches(identity)` | new `src/autobook/config.py` |
| Store: SQLite, `user_version = 1`, four tables, 0700/0600, one `BEGIN IMMEDIATE` per call, ULID proposal IDs | `src/autobook/staging.py` (whole file; was the stub at `:17-19`) |
| Admission: every reason, the hold scan, the balance check by chaining, the fixed call order | `src/autobook/pipeline/admission.py` (whole file; was the stub at `:16-18`) |
| Command: `propose` parser, `_handover`/`_originals` (§4.2 usage errors), `_propose`/`_admit`, exit 7 | `src/autobook/cli.py` (`_parser`, new `propose` subparser; `_propose` after `_export`; `main` dispatch) |
| `_export`'s ledger read moved into `_read_ledger` so `propose` reads the ledger the same way | `src/autobook/cli.py` `_read_ledger` / `_export` (peer `_export` `:99-135`); behaviour unchanged, `tests/ledger/test_export.py` passes |
| Exit-code comment: 7 is now fixed; ledger-load errors stay 2 until #38 | `src/autobook/cli.py:34-45` |
| `IMPLEMENTED` gains the three modules | `tests/test_skeleton.py:22-32` |
| Docs: ch.5 layout, *Statement source*, *Admission and dedup*, *Staging store*, §5.5 (a new `autobook propose` section and the exit-code note); 0005's nine "settled with milestone 3a" sentences each gain their D3 answer, plus one *Open questions* entry; AGENTS.md D4 note under *One Autobook writer at a time*; the threat model's admission bullet | `docs/design/architecture/05-building-block-view.md`, `docs/design/proposals/draft/0005-beancount-ledger.md`, `AGENTS.md`, `.oss-scanner/threat_model.md` |
| Fixture + tests | `tests/fixtures/synthetic/ofx_builder.py` (+ README row), `tests/test_ofx.py`, `tests/test_admission.py` |
| `typos.toml`: `CURRATE` (an OFX element name) | `typos.toml` |

Docs were written against the line numbers the brief names, but those shifted (the brief's
`:24-30`, `:151-205`, `:207-291`, `:1000-1096`, `:1239-1341` are the old positions in the
ch.5 file); I edited by section, not by line.

## The seam named for criterion 6

`autobook.staging.Store.admit(row, lines)` is the one write of an admitted statement (the
`statements` row and every `proposals`/`statement_lines` row). The test patches it, inside the
test body, so that the first call writes and the second raises `sqlite3.OperationalError`; the
wrapper reads `count(*)` from the same connection after the first call to prove the first file's
admission **had been written** before the failure. The call must return 2 and every table must
be identical to the snapshot taken before. Committing per file fails this: the first file's
rows would survive.

A ledger that does not load after the store is opened: `test_a_ledger_that_does_not_load_...`.
`_admit` opens `store.transaction()` first, then reads the ledger inside it.

## Decisions I took, and why

- **Parser returns a refusal carrying the scan, rather than raising and losing it.** The hold
  scan must see "every readable statement of a multi-statement or truncated file", so the tree
  builder keeps what it built when it fails (`_build` returns `(root, whole)`), and
  `Refused.scanned` is computed from that partial tree. An "intact record" is a `STMTTRN` whose
  closing tag was read.
- **Leaf vs aggregate in unclosed SGML**: a tag whose text is non-blank, or that is on a short
  known-leaf list, or is closed by its own `</TAG>`, is a leaf; otherwise it opens an aggregate.
  The trailing white space of an *unclosed* leaf is the file's layout and is dropped; a closed
  leaf is kept byte for byte.
- **Amounts**: the text is matched against `[+-]?\d{1,30}(\.\d{0,30})?` and scaled with
  `Decimal`, never a float. Three states besides `ok`: `missing` (absent or empty), `invalid`
  (text that is no number), `fraction` (not whole cents). `fraction` → "amount not in whole
  cents"; `invalid` on a line → "line without a date, an amount or a currency"; `invalid` on a
  balance → "does not parse as OFX".
- **"Balances in more than one currency"** needs a trigger in the file: `LEDGERBAL` is in `CURDEF`,
  and an entry of `BALLIST` has its own `CURRENCY`/`CURSYM`. The statement is rejected when the
  set of those currencies has more than one member. This is my reading of §5; flagged below.
- **Ledger account "open"** = the `coa` has it, its `open` date is not after the first line,
  and it is not closed before the last day the statement uses.
- **Hold ids are deterministic** (`kind:checksum:identity:balance_checksums`, `INSERT OR IGNORE`),
  so a rejected file handed over again does not raise a second hold. A hold's `ofx_identity` is
  the identity as carried; NULL where the file ends before it. Attribution to sources happens
  at read time (§5's "every source it could belong to" is #161/#31's reader problem; the
  scan itself resolves the identity against the configuration **and** the identities staged
  with admitted statements, tested by `test_a_conflict_against_a_source_no_longer_configured_still_holds`).
- **Order of checks inside one file** (mine, §5 does not fix it): merge of copies → refusal →
  identity → original-checksum guard → correction → content (currencies, line fields, whole
  cents) → ledger/configuration → period → line placement → bank IDs → periodless → D1 overlap
  and staged bank ID → earlier → conflicting balance → missing statement → balance check. The
  test for each reason isolates it, so none depends on this order except where a case would
  otherwise hit an earlier rule (I built each case to pass everything before its rule).
- **Statements keep rejected rows' facts** (source, identity, currency, period, producer, original)
  so a rejected row is a record of the decision; "one file, two producers/originals" records
  neither conflicting value, as §5 says.
- **`--json`**: `[{position, checksum, status, reason}]`, `status` is `admitted`, `skipped` or
  `rejected`. A second copy of an admitted file in the same call is `skipped`.
- **No new dependency**; ULID from `time` and `secrets`, monotonic within the process.
- **Per-file robustness**: nesting deeper than 40 levels is "does not parse as OFX" (a
  hostile file cannot exhaust the stack and halt the call; `test_a_hostile_nesting_...`).

## Alternatives rejected, with their cost

- **Commit per file** (simplest `with store:` per statement): ~6 fewer lines in `_admit`, but
  criterion 6 and D4 name it as the failure. Not an option.
- **Keep `_export`'s inline ledger read and copy it into `_propose`**: copy is ~30 lines of
  identical interrupt/not-a-file/traceback handling that would then drift; extracting
  `_read_ledger` changed `_export` by moving those 30 lines, with `tests/ledger/test_export.py`
  as the check (green).
- **Persist a coverage_end column**: one more column against §11's "only the columns this child
  writes". Instead `StatementRow.coverage_end` = `min(period_end, closing_balance_date)`, the
  rule of §5, computed at read time. 0 stored values to keep in step.
- **A real parser dependency (`lxml`, `ofxparse`)**: §4.1 says standard library only; also
  `ofxparse` would round amounts through float/Decimal paths and not keep memos verbatim.

## Refute-my-own-test (forced answers)

- **(a) Genuine red?** Yes. `run-verify.sh`'s red leg reverts every non-`tests/` hunk
  (`git apply -R --exclude='tests/*'`) and ran 165 tests: 160 failed (the 5 passing are
  `test_skeleton.py`'s, not this fix's), 0 import/collection errors. I also reverted by hand
  and ran the two new modules: `159 failed` (before the nesting test was added), e.g.
  `TypeError: read_statements() takes 0 positional arguments but 1 was given` and, for the CLI
  tests, `pytest.fail("argparse refused …")` from the helper that turns the
  `SystemExit(2)` for the unknown `propose` into an assertion failure.
- **(b) Production path?** Yes. Parser tests call `statement_source.read_statements`; every
  admission test calls `autobook.cli.main(["propose", …])` and reads the result back with
  stdlib `sqlite3`, independent of `autobook.staging`. The ledger is a real Beancount file
  loaded through `book.reader`; nothing is mocked. The one monkeypatch is the named seam of
  criterion 6, which wraps the production `Store.admit` and calls it for the first file.
- **(c) Fixture includes the fault?** Yes. Each rejection case builds the actual faulty file
  (sub-cent amount, `CORRECTACTION`, overlapping period, a gap, a planted balance mismatch, a
  non-UTF-8 file name, a truncated file) and, where the rule needs an earlier state, admits the
  real earlier statement through `propose` first. The hold tests use a conflicting
  balance against an actually admitted statement, and one whose source is removed from the
  configuration afterwards. Imports of `autobook.*` are inside test bodies; the builder imports
  only the standard library; fixtures only write files and set environment variables.

## Gaps and things for the human

- **Docs: the PR body must list the "settled with milestone 3a" questions** for the human to
  file as issues (brief). They are the nine sentences edited in 0005 (§4.6 rules 3, 7 and 9;
  §5 replacement of an admitted statement, hold clearing, periodless setting change, starting
  a chain from an earlier statement, ledger seeding / declared gaps; §9.3 restart of a chain)
  and the *Open questions* bullet "Milestone 3a: what v1 answers conservatively".
- **Stale diagrams (#114)**: I did not open `docs/design/architecture/diagrams/`; any diagram
  that still shows `admission`/`staging` as stubs should be named in the PR body, not edited.
- **Judgement calls to check at sign-off**: (1) the "balances in more than one currency"
  trigger (`BALLIST` currency) above; (2) the ledger-account-open rule (open date vs first
  line, close date vs last day used); (3) `ofx_identity` is stored on rejected rows too (it holds
  the account ID; the store is 0600, and the privacy criterion covers reasons and stderr, which
  I tested, not the identity column); (4) `COMPRESSION`, `ENCODING` and `CHARSET` in the header
  are not checked, and the body is decoded as UTF-8 only (ofxstatement's output).
- **Not run**: `nox -s licences` (no new dependency), the `testenv`/Docker legs (not needed:
  the brief's External dependencies is none) and the Fava test (module absent in this venv; it
  skips itself).
- No external dependency beyond the brief's. Nothing was pushed or opened as a PR.
