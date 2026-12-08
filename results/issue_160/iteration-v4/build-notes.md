# Build notes — #160 ofx-parser-and-admission-core (iteration 4)

Base: `bc4cc46` (stack base `pdca-integration/main-ra9a0e7eafcd7`, the folded result of
#145). Worktree `autobook.pdca-wt-l0`. This iteration starts from iteration 3's patch
(`iteration-v3/patch.diff`, applied as is) and closes the six fail-closed holes named in the
iteration-3 carry-forward. As the human ruled, it **rebuilds** the slice and does not split
it. The patch is 270 KB (v3: 231 KB). Most of the growth is the parser rewrite for item 5
and the new tests.

Everything from iterations 1–3 still holds unless noted here:
- the parser is a pure `read_statements(bytes)`, standard library only;
- `config.py`;
- `staging.py` with one `BEGIN IMMEDIATE` per call;
- the D4 seam is `staging.Store.admit`;
- §5 call order;
- the fail-closed interim rejections the human accepted until #161 and #31.

Line numbers below are in the worktree with the patch applied (= base + `patch.diff`).

**Runner results (all through the project's own runners):**
- `engine/scripts/run-verify.sh` (with `PDCA_BUNDLE` and `PDCA_WORKTREE` set) gave
  **`PDCA-EVIDENCE: C4 PASS — red without the fix (339 of 344 failed), green with it`**.
  Collection errors were 0 on both legs, because Autobook is imported only inside test
  bodies. The 5 tests that stay green are `tests/test_skeleton.py`'s.
- `./engine/nox.sh gate` passes:
  - fmt check, lint (ruff) and types (mypy strict) pass;
  - `test-3.14`: 1085 passed, 1 skipped (GnuCash);
  - licences, typos and docs pass.
- `test-3.12` and `test-3.13`: 1085 passed, 1 skipped.
- Python 3.11 is not installed on this host. CI's matrix runs it, and the gate itself does
  not.
- `./engine/nox.sh fmt -- --fix` was run over every touched file before the patch was cut;
  it leaves 64 files unchanged.

## The carry-forward, item by item

| # | Hole | Fix | Regression tests (red on v3 → green) |
|---|---|---|---|
| 1 | An empty or absent `BALAMT` with a `DTASOF` supplied currency coverage for the gap check and moved its file ahead in the call order | **One definition of "dated".** `Balance.day` (`src/autobook/pipeline/statement_source.py:294`) is `DTASOF`'s day only where the balance states an amount (`amount_state != "missing"`). Every consumer uses it:<br>- `Statement.last_day` (`:361`), the §5 sort key;<br>- `_closing_day` (`src/autobook/pipeline/admission.py:198`), the second sort key;<br>- `_dated_currencies` (`admission.py:401`), the carried currencies and `balance_currency`;<br>- `_balance_day` (`admission.py:510`).<br>The raw `asof` is still kept: `_period` (`admission.py:520-528`) checks a closing balance's `DTASOF` for a time of day even when `BALAMT` is empty, as §4.6 rule 2 says. | Through `propose`:<br>- `tests/test_admission.py:775`, three `CASES` (built at `:344-352`): Jan USD, then a Feb EUR whose USD balance is dated with an empty amount (a `BALLIST` entry, a `LEDGERBAL`, an `AVAILBAL`), then Mar USD → "previous statement not admitted", nothing staged. On v3, March was admitted.<br>- `:1337` (3 params: `<BALAMT />`, empty, absent): the Jan 1–31 file with an empty balance dated Jan 1, handed over first, comes **after** the Jan 1–15 file. The Jan 1–15 file is admitted; the Jan 1–31 file is rejected "overlaps an admitted statement". On v3 the outcome was the reverse.<br>- Guard `:655` (`intraday-balance-without-an-amount`).<br>Parser: `tests/test_ofx.py:178` (3 params) and `:454`. |
| 2 | `AVAILBAL` was never read, so `BALAMT` 10.005 in it was admitted | `_statement` (`statement_source.py:957`, `:968-973`) reads `AVAILBAL` into `other_balances`. It is never `ledger_balance`, and the scan's `_closing` reads only `LEDGERBAL`. So the whole-cents and range rules of `_content` (`admission.py:445`) apply to it, and so do the one-currency and carried-currency rules, like a `BALLIST` entry. `AVAILBAL` is placed (`:216`), allowed once (`_ONCE`, `:146`/`:178`) and kept when empty (`_STRUCTURE`, `:187`). | `tests/test_admission.py:508` (`sub-cent-available-balance`, plus a variant without `LEDGERBAL`) → exit 7 "amount not in whole cents", nothing staged; `:518` → "amount out of range". Guard `:1355`: `AVAILBAL` and no `LEDGERBAL` → admitted `not_possible`/`no_closing_balance`, `closing_balance` NULL, and February's check is not anchored on it. Parser: `tests/test_ofx.py:191`. |
| 3 | A `CURRENCY` with no usable `CURSYM` fell back to `CURDEF` | A kept `CURRENCY` that ends without a non-blank `CURSYM` marks the file misshapen, which refuses it as "does not parse as OFX" (`finish`, `statement_source.py:738`). This covers a line's, a closing balance's, an `AVAILBAL`'s and a `BAL`'s. `_currency` (`:893`) never returns the default for a present `CURRENCY`, and `_closing` (`:1003`) gives the scan no closing balance for one. `<CURRENCY>USD</CURRENCY>` is text in an aggregate (item 4); `<CURRENCY />` is a self-closed aggregate (item 4). | `tests/test_admission.py:432` and `:437`: 5 shapes × (in a record, in `LEDGERBAL`) → exit 7 "does not parse as OFX", nothing staged. The shapes are no `CURSYM`, a leaf with text, self-closed, an empty `CURSYM` and a self-closed `CURSYM`. Parser: `tests/test_ofx.py:597`, 8 shapes × (record, `LEDGERBAL`, `BAL`), plus the scan reading no closing balance. Positive guard `:614`. |
| 4 | An aggregate written as a leaf (`<LEDGERBAL>12.50</LEDGERBAL>`) became "no closing balance" | `_AGGREGATES` (`statement_source.py:110`) lists the 27 aggregates of the profile and its message sets. Such a name is always opened as an aggregate (`start`, `:614`), so text directly in it is stray text, a syntax error. A self-closed one (`<STMTTRN />`, `<LEDGERBAL />`) marks the file misshapen (`:624`), but is still opened and ended so the scan sees it. | `tests/test_admission.py:446-475`, 6 `CASES` → exit 7 "does not parse as OFX", nothing staged:<br>- `LEDGERBAL`, `BANKACCTFROM`, `BANKTRANLIST` and `STMTTRN` written as leaves;<br>- `STMTTRN` and `LEDGERBAL` written as empty elements.<br>On v3 these were admitted or got another reason. Parser: `tests/test_ofx.py:652`, 10 shapes. |
| 5 | Memory: a long header peaked at 32.2×; out-of-place structures at 6–16×; empty statements at 28–54× | See *Memory* below. In short:<br>- the header is checked one row at a time, and nothing of it is kept (`_header`, `:820`);<br>- only the one statement the reader may return is kept as a tree, and only while the file can still be well formed. `_drop` (`:539`) lets go of it on the first error, misshape, second statement, investment statement or second top-level element;<br>- the scan keeps per statement only what it reports (`_Found`, `:422`; `_report`, `:761`), with a run of equal statements sharing one entry;<br>- the body string is released once read (`_end`, `:637`);<br>- a transaction record no longer refers to itself (`_Mark`, `:446`). | `tests/test_ofx.py:926`, now **29** shapes (`JUNK_FILES`, `:871`), each asserting a peak below 8× on a 1 MB file:<br>- 5 header shapes: many rows, one long row, no required row, blank rows, colon rows;<br>- 12 out-of-place structures: records, FI, BAL, CURRENCY, LEDGERBAL, statements, INVSTMTRS;<br>- 3 retained-scan shapes: distinct accounts, statements and closing balances;<br>- 2 comment shapes.<br>On v3, 19 of the 23 new shapes fail. |
| 6 | The hold scan stopped at the first syntax error | The parser is one streaming pass that reads on past every syntax error (`run`, `:566`). A record is **intact** when it is itself well formed: its own start and end tags were read, and nothing of the profile was left open in it. In `finish` (`:740-745`) an intact marked record sets the statement's markers. A closed `LEDGERBAL` in a statement is read by the scan wherever it stands (`:751-754`). **Closing-tag rule** (`close`, `:713`): a closing tag ends the innermost open element of its name, passing only over elements of no profile left open (guessed aggregates, really empty unclosed leaves). Any other closing tag is stray and skipped. An SGML comment is skipped to its `-->` (`_comment`, `:606`; `_TAG`, `:123`). | Through `propose`, `tests/test_admission.py:963`, the adversary's four cases, each → exit 7 "does not parse as OFX", nothing staged, one `cash_correction` hold for the file with its identity:<br>- stray `x` before the record;<br>- stray `</FOO>` before it;<br>- stray `x` inside an earlier record;<br>- `<!-- … -->` before it.<br>`:980`: a `LEDGERBAL` after stray text raises `balance_conflict` against the admitted JAN. Parser: `tests/test_ofx.py:793`, 8 shapes, incl. a stray `</STMTRS>` in the list and a stray `</BANKTRANLIST>` in a record; `:801` (balance after 4 kinds of error). Guards `:810` and `test_admission.py:996`. |

## Other changes this iteration

- **SGML comments are skipped, not read as markup.** `_TAG` (`statement_source.py:123`)
  also matches `<!--`, as a token without a name.
  - `run` (`:576-580`) and `_comment` (`:606`) then mark a syntax error and resume
    after `-->`. A comment that never ends runs to the end of the file.
  - The end is found with one `str.find`, never by the pattern. A lazy `.*?-->`
    alternative would rescan to the end of the file for every unterminated `<!--`, which
    is O(n²). The `comments-that-do-not-end` memory shape (`tests/test_ofx.py:921`) runs
    that case at 1 MB.
  - Why: a hold has no clearing path in v1 (0005 §5). A correction record inside a
    comment is no record, and it must not hold the source forever.
- **`run()` split** into `run`, `_comment`, `start` and `_end` (`:566-641`). Ruff's
  PLR0912/PLR0915 limits (12 branches, 50 statements) required it; behaviour is unchanged.
- **The fixture builder** (`tests/fixtures/synthetic/ofx_builder.py:56-59`, `:135-157`)
  gains two fields. It is still standard library only and invented data only.
  - `balance_currency`: a `CURRENCY` in `LEDGERBAL`.
  - `available`: an `AVAILBAL` with value, `DTASOF` and `CURSYM`.
- **Docs:**
  - ch.5 "As built (#160)", the statement source paragraph
    (`docs/design/architecture/05-building-block-view.md:189-226`). It now covers stated
    balances, empty amounts, aggregates written as leaves, nameless `CURRENCY`, resync,
    comments and memory.
  - ch.5 admission (`:341-343`, `:386-390`) and the `balance_currency` column comment
    (`:1122`).
  - 0005 *Open questions*, milestone 3a list (`0005-beancount-ledger.md:3698-3710`):
    "carries" now excludes a balance without an amount, plus a new bullet: every stated
    balance, `AVAILBAL` included, is read and never the closing one.
  - The threat model's admission bullet (`.oss-scanner/threat_model.md:95-108`).

## Decisions, and the alternatives rejected (with their cost)

- **Closing-tag rule.** I chose: close the innermost open element of the name, passing only
  over elements of no profile (`close`, `statement_source.py:713-730`, 18 lines). I checked
  each alternative on a scratch copy against the final tests.
  - *Pass over any open element*: a 1-line change (drop `and stack[depth].tag not in
    _AGGREGATES` at `:721`), so it is cheaper. I rejected it on correctness. A stray
    `</STMTRS>` inside `BANKTRANLIST` would end the list **and the statement**:
    - the correction record after it would be read with no identity;
    - the `LEDGERBAL` after it would be in no statement, so its `balance_conflict` is lost.

    It would also call a record with an unended `<CURRENCY>` intact. Measured: it fails
    `tests/test_ofx.py:793[closing-tag-of-the-open-statement-in-the-list]` and `:810`
    (2 failures).
  - *Close only the top element*: a 2-line deletion. I rejected it because a record holding
    an empty unclosed element of no profile (`<XEMPTY>` then `</STMTTRN>`) would never end,
    so its marker would never be scanned. Measured: it fails
    `tests/test_ofx.py:793[empty-element-of-no-profile-left-open-in-the-record]` (1
    failure; I added that case to bind the choice).
- **"Intact" means "itself well formed"**, the human's ruling: "a record that is itself
  well-formed after a stray error is intact". A record whose closing tag cannot end it
  because a profile aggregate is still open inside it is **not** intact, so it raises no
  hold.
  - This is the precise reading. A hold has no clearing path in v1, so a false hold costs
    more than a delayed one: the file is refused anyway, and a re-conversion that parses
    is rejected and held at admission.
  - Bound by `tests/test_ofx.py:810` (third assertion).
- **Comments.** I chose to skip their content (+14 lines). The alternative, comment as stray
  text, costs 0 lines: before this change `<!--` was simply not a tag, and its content was
  read as markup.
  - I rejected it because a correction record inside a comment then raised a permanent
    `cash_correction` hold.
  - Measured on a scratch copy with the old `_TAG`: `tests/test_ofx.py:810` and
    `tests/test_admission.py:996` fail (2 failures). The four adversary cases pass either
    way.
- **Item 3: refuse as "does not parse as OFX"** rather than "line without a date, an amount
  or a currency". The brief allowed either.
  - The other reason fits lines only. A `LEDGERBAL`/`AVAILBAL`/`BAL` whose currency
    names none has no reason of its own: `_stated_currencies` (`admission.py:397`)
    ignores a None currency, so it would pass silently unless a new reason were added.
  - One check at `finish` (`statement_source.py:738-739`, 2 lines) covers every place a
    `CURRENCY` stands, and the scan agrees (`_closing`, `:1003`).
- **Item 1: one property, not a cleared `DTASOF`.** Clearing `asof` at parse time when the
  amount is empty is a 1-line change in `_balance` (`:924`). It would drop §4.6 rule 2's
  "its `DTASOF` is still checked for a time of day".
  - Measured: a scratch copy whose `_period` ignores such a `DTASOF` fails
    `tests/test_admission.py:655` (`intraday-balance-without-an-amount`).
  - A copy whose `Balance.day` ignores the amount (the v3 rule) fails 11 tests: every
    item-1 test, the `AVAILBAL` gap case included.
- **Item 2: `AVAILBAL` is never the closing balance.** A scratch copy that falls back to
  `AVAILBAL` when `LEDGERBAL` is absent fails `tests/test_admission.py:1355` and
  `tests/test_ofx.py:191` (2 failures).
- **Item 4: an allowlist of aggregates** (`_AGGREGATES`, 9 lines), not a "text in a
  structural node" check after the fact.
  - The tree does not hold an aggregate's text, and under v3's lookahead
    `<LEDGERBAL>12.50</LEDGERBAL>` simply *was* a leaf.
  - Making the profile's aggregates always aggregates turns that text into the parser's
    ordinary stray-text error, which the scan already reads past.
- **Memory.**
  - *Header*: a lazy row check with O(1) state (`_header`, `:820-843`, 24 lines).
    Rejected: a size cap of about 5 lines. It would add a refusal rule 0005 does not have,
    and it bounds only the header, not the out-of-place body structures (10–54× on v3).
  - *Parse bytes instead of str*: rejected. It would save the 1× body copy on every shape,
    but cost about 60 changed lines: bytes patterns, per-leaf UTF-8 decoding, and
    re-deriving "decoded up to the first bad byte" for the cut-inside-a-character scan.
    No junk shape needs it: all are ≤ 2× (emoji 4–5×).
  - *The record cycle*: `here.record = here` made every record `_Open` garbage that only
    the cyclic collector frees. On 3.14's incremental collector that cost:
    - `selfclosed-records-oop` 3.1×, now 1.0×;
    - `currency-in-record-list` 9.2×, now 7.3×;
    - `list-min-records` 8.7×, now 8.1×.

    `_Mark` (`:446`) is a shared cell instead: 9 lines.
  - *Not done: a slimmer tree node* (a `_Leaf` class with 2 slots, or keeping only the
    leaves the reader reads). It would be about 40 lines and save 16 bytes per kept leaf:
    `list-min-records` would go to about 7.3× on 3.14, but `list-min-records-2` stays above
    8×. A 2-character value alone is a 43-byte `str`, so no tree of Python objects brings
    in-place records under 8×. Those records are the parse result: see the next section.

## Memory: v3 → v4, peak `tracemalloc` / file size (1 MB files unless noted)

Scratch probe `build/memprobe.py` (git-ignored, not in the patch). v3 is iteration 3's
production source, rebuilt from its patch into `build/v3/src`.

| Shape | v3 3.12 | v4 3.12 | v3 3.14 | v4 3.14 |
|---|---|---|---|---|
| flat junk: `<A></A>`, `<A>x`, `<A><B></B></A>`, `<NAME>x`, markers, lower-case markers | 2.0 | 1.0 | 2.0 | 1.0 |
| header: 250 000 `X:Y` rows | 30.1 | 0.0 | 32.1 | 0.0 |
| header: ~100 KB of rows (the reviewer's shape) | 30.3 | 0.0 | 32.3 | 0.0 |
| header: ~10 KB of rows | 18.8 | 0.3 | 19.2 | 0.3 |
| header: rows, no required row | 30.0 | 0.0 | 32.0 | 0.0 |
| header: blank rows / `:` rows | 9.4 / 37.2 | 0.0 / 0.0 | 9.4 / 41.2 | 0.0 / 0.0 |
| header: one 1 MB row | 3.0 | 2.0 | 3.0 | 2.0 |
| out of place: `<STMTTRN></STMTTRN>` / `<STMTTRN/>` / marked records | 6.1 / 10.6 / 8.8 | 1.0 | 6.1 / 10.6 / 8.8 | 1.0 |
| out of place: `<FI></FI>` / `FI` with `ORG` / `<BAL/>` / `<CURRENCY/>` / `LEDGERBAL` | 10.8 / 13.2 / 15.8 / 9.1 / 9.0 | 1.0 | same | 1.0 |
| `<STMTRS></STMTRS>` / `<STMTRS/>` / statements of one account / `<INVSTMTRS/>` | 28.4 / 52.6 / 18.5 / 9.1 | 1.5 / 1.9 / 1.2 / 1.0 | 29.3 / 54.4 / 18.8 / 9.1 | 1.5 / 1.9 / 1.2 / 1.0 |
| scan: 18 000 statements of distinct accounts | 18.2 | 5.8 | 18.5 | 6.0 |
| scan: 25 000 distinct accounts in one statement | 14.1 | 6.3 | 14.3 | 6.4 |
| scan: 20 000 distinct closing balances in one statement | 9.5 | 4.1 | 9.5 | 4.1 |
| emoji after junk (a UCS-4 body) | 6.0 | 5.0 | 5.0 | 4.0 |
| **in place** (the one statement's tree, kept until the end shows the file malformed): `<STMTTRN></STMTTRN>` / `<STMTTRN><FITID>1</STMTTRN>` / `…<FITID>12…` / `CURRENCY` in records / 90 000 `<BAL></BAL>` | 6.1 / 10.8 / 12.0 / 9.8 / 9.1 | 4.8 / 7.8 / 9.0 / 7.1 / 7.6 | 6.1 / 10.8 / 12.0 / 9.8 / 9.1 | 4.8 / 8.1 / 9.3 / 7.3 / 7.6 |
| **valid**, the same records parsed: minimal / `FITID` 2 chars / real-looking / empty `BAL`s | 18.4 / 19.3 / 14.0 / 18.6 | 14.3 / 15.3 / 11.2 / 16.0 | 18.8 / 19.7 / 14.0 / 20.1 | 15.0 / 16.0 / 11.3 / 17.5 |

**The one honest caveat.** Two in-place shapes are over 8× on v4:
- `<STMTTRN><FITID>12</STMTTRN>`: 9.0× on 3.12, 9.3× on 3.14;
- `<STMTTRN><FITID>1</STMTTRN>`: 8.1× on 3.14.

They are not junk. The file is a well-formed statement whose error shows only at its end, so
the tree is the parse result. The **same file without the error** costs 14–16× when admitted:
the tree plus the `Line` objects. A malformed file therefore never costs more than about 60%
of the valid file of its size. The v3 security review already called these shapes "legitimate
shapes whose kept nodes are the parsed result" (at 17–20× then). The suite's 8× junk budget
stays a test of junk, not of valid records. If the human wants valid files bounded too, that
is a separate budget and a streaming record reader, not this slice.

## Forced refutation — answered with evidence

- **(a) Genuine red? Yes.**
  - *Against the base* (`run-verify.sh`, production hunks reverted): 339 of 344 bundle tests
    fail, with 0 collection errors. The base has no `propose`, parser or staging.
  - *Against v3*, the meaningful red for this iteration: the same final test modules were run
    through `./engine/nox.sh test-3.12` with `PYTHONPATH` pointing at v3's production source.
    A one-line import check confirmed that `build/v3/src` takes precedence over the editable
    install. **78 failed, 261 passed.** Every pre-existing test passes on v3, and every
    carry-forward test above fails there.
  - *The new tests that pass on v3 are guards*, each shown binding on a scratch copy that
    makes the rejected choice:
    - the two comment tests (`tests/test_ofx.py:810`, `tests/test_admission.py:996`): fail
      with comments read as markup;
    - `intraday-balance-without-an-amount` (`:655`): fails when the empty balance's
      `DTASOF` is dropped;
    - `month-skipped-behind-an-available-balance-without-an-amount`: fails when
      `Balance.day` ignores the amount. v3 passed it only because it never read `AVAILBAL`;
    - `test_an_available_balance_is_never_the_closing_balance` (`:1355`): fails when
      `AVAILBAL` stands in for `LEDGERBAL`.
  - *Not run against a variant*:
    - the positive `test_a_currency_that_names_one_is_read` (`tests/test_ofx.py:614`), which
      guards against over-refusal;
    - `text-in-the-statement` (v3 refused it too);
    - four memory shapes v3 already kept under 8×: `header-one-long-row` 3×, `empty-records`
      6.1×, and the two comment shapes. These are regression guards.
- **(b) Production path? Yes.**
  - Admission tests call `autobook.cli.main(["propose", …])` (`tests/test_admission.py:183-207`)
    on files written to `tmp_path`, with a real Beancount ledger and `config.toml`, and read
    the SQLite store back with the standard library's `sqlite3`, not through
    `autobook.staging`.
  - Parser tests call `read_statements` and `scan` themselves.
  - The memory test measures `read_statements` under `tracemalloc`.
  - There is no mock or stand-in anywhere.
- **(c) Fixture includes the fault? Yes.**
  - Every fixture is built with the fault in the bytes: the empty or absent `BALAMT` dated
    1 January, the `AVAILBAL` `10.005`, the nameless `CURRENCY`, the leaf-written
    aggregate, the stray `x` / `</FOO>` / comment before a `CORRECTACTION` record, and the
    1 MB of header rows.
  - The hold tests assert on the store's `correction_holds` rows, the scan's real output.
  - The conflict test admits JAN first, so the conflicting closing balance has a real
    anchor.

## Residual gaps (for the human, none blocking)

- **Nesting deeper than 40 levels** (`_MAX_DEPTH`, `statement_source.py:138`) is a syntax
  error, and what lies deeper is not opened. A record nested more than 40 levels down is not
  scanned. Real OFX nests about 10 levels, and the file is refused either way.
- **Investment records**: a marked `STMTTRN` inside `INVSTMTRS` counts as a "loose" marker,
  a hold with no identity. This is unchanged from v3.
- **An empty marker element** (`<CORRECTFITID />`) counts as a marker, both for the reader
  (rejected) and for the scan (held). This is unchanged from v1–v3 and is fail-closed. §4.6
  rule 1's "empty element is absent" could be read the other way; I left it as it was,
  because it is outside this carry-forward.
- **`<!-->`** is not an empty comment: it runs to the next `-->`. Neither is SGML's
  `-- >` with a space. Both are outside the profile, and the file is refused either way.
- **In-place records above 8×**: see the caveat above.

## Self-review against the AGENTS.md rubric

- *Money*:
  - every amount still goes through `Decimal` with Inexact and Rounded trapped, now for
    `AVAILBAL` too, and is bounded to 64 bits;
  - no float anywhere;
  - a currency is read, never assumed: a nameless `CURRENCY` is now refused instead of
    taking `CURDEF`.
- *Admission*:
  - every new path is a whole-file rejection with a fixed reason and nothing staged
    (asserted by the `CASES` harness, `tests/test_admission.py:810-827`);
  - a rejected file is judged again: `test_a_rejected_file_is_judged_again…` is unchanged;
  - there is no repair: a leaf-written aggregate is refused, not read as empty.
- *Idempotency / Ledger writes / Double-booking / Documents / Out-of-scope / Abstention*:
  untouched. `propose` still never writes the ledger.
- *Boundary*: the parser is still standard library only. No `beancount` or `ofxstatement`
  import, and no program is started.
- *Failure granularity*: each new refusal is one file's problem. The other files of a call
  go on, as before (`test_in_one_call_…` tests unchanged).
- *Privacy*:
  - reasons stay value-free;
  - the fixtures are invented, with the ACCT-/CARD- identities, "SYNTHETIC SHOP" and
    synthetic memos;
  - no real memo, IBAN, bank code or institution name appears;
  - there are no bank or plugin names in code, tests or docs.
- *Licence*: no new dependency.

## For publish

The PR body must list the **milestone-3a questions**: the bullets under *Open questions*,
"Milestone 3a: what v1 answers conservatively (D3 of #160)", in
`docs/design/proposals/draft/0005-beancount-ledger.md`. The human files them as issues. Two
of those bullets are new in this iteration: "carries" excludes a balance without an amount,
and every stated balance (`AVAILBAL` included) is read and never the closing one. Nothing was
pushed and no PR was opened.
