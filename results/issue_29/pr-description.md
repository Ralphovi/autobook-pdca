## Summary
**User impact:** Today nobody can tell whether attaching paperless bills to bank rows
would actually reduce the rows Autobook leaves for you to book by hand. Proposal 0002,
document-driven booking, is meant to be accepted or reworked on exactly that number,
and Autobook has no way to produce it.

This PR adds the **linkage backtest**, a read-only report you run on a corpus export.
It matches your bank history against your paperless bills month by month and counts
how many of the rows the classifier cannot book would gain a bill. The report holds
counts and rates only, never a memo, amount, date, document or name.

Reported in [#29](https://github.com/Ralphovi/autobook/issues/29).

## What to look at
- **What the report says.** The architecture chapter on the trial tooling (ch.5,
  *Trial tooling*, "The linkage backtest's method") lists every number in the report
  and how it is computed. Read it first.
- **Three rules keep the numbers honest.**
  - Rows are matched one calendar month at a time, in date order, as a monthly run
    would see them. A bill paired in one month is not offered again later.
  - The "would a bill have helped" split only uses what was known before each month.
    The one table that looks at all months is labelled as an upper bound.
  - The residual is the rows the **kNN** abstains on. It stands in for the full
    classification cascade, whose rule tiers do not exist yet. The report and ch.5
    say this in so many words.
- **Safety of the command.** It never writes to paperless. It checks every input,
  including the URL and the report path, before it reads the token. On a failure it
  writes nothing, and its messages never quote a value, the token or the URL.
- **Try it.** `pytest tests/test_linkage.py`, or `nox -s gate`. The tests build a
  small invented history with planted bills in #27's in-memory paperless fake, and
  assert every number in the report as a literal. The real run is
  `python -m autobook.pipeline.trial linkage --corpus … --out … --paperless-url …`
  (full form in ch.6 §6.6).
- **Stacking.** This branch sits on #27 (draft PR #147) and #28 (draft PR #148), so the
  diff shows their changes until they merge. Merge #147, then #148, then this.

## Root cause
Missing functionality, not a regression. `src/autobook/pipeline/trial.py` had only the
kNN backtest, and its docstring listed the linkage backtest as still to come. Ch.9 row 4
(D0 + D2) was `planned`, so proposal 0002 had no D2 report to decide on.

## Fix
- **`src/autobook/pipeline/trial.py`**
  - `linkage()` (`:498-653`) turns each corpus row into a bank row for #28's matcher
    and makes one pass over the months. For each month it matches the rows, passing the
    bills paired in earlier months as already linked (`:561-567`). On every month after
    the first it runs the backtest's gated kNN over the rows dated before that month
    (`:584-596`). It splits each abstained row that gained a bill four ways
    (`_residual_split`, `:474-483`): no correspondent, no earlier pair, agrees,
    disagrees. Only after that do the month's own pairs join the history (`:598-602`).
  - The report (`:605-653`) has these blocks: matching counts and rates, per month,
    the lag histogram, skip and duplicate counts, documents outside the configured
    types, the residual block (`"residual_basis": "knn_abstentions"`), and the
    all-months agreement bands under `upper_bound`.
  - `_by_month` / `_history` (`:192-208`) are lifted out of `backtest` so that both
    reports share one definition of a test month and its history. The backtest's
    output is unchanged.
  - **CLI.** The new `linkage` subcommand is `_parser` `:664-713`. `_run_linkage`
    (`:849-887`) checks every number, the settings, the URL and `--out` before
    `paperless.lookup_token` (`:874`). `_ReportFile` (`:780-818`) writes the report to
    a new file beside `--out` and moves it into place. `main` (`:890-897`) removes that
    file however the run ends.
- **Two named changes to the stacked modules:**
  - `paperless.check_base_url` (`src/autobook/pipeline/paperless.py:361-367`) is a
    public wrapper over the existing URL check. It lets the command refuse a bad URL
    before the token is read, without reaching into a private function.
  - `bill_matcher.MatchConfig` accepts an empty `credit_note_types`
    (`src/autobook/pipeline/bill_matcher.py:107-112`, `:208-209`). In that case
    `read_and_match_bills` skips the credit-note query (`:557-558`). This lets an
    installation with no credit-note type run the report.
- **Docs.** ch.5 (overview `:40-41`, *Trial tooling* `:848-938`, command table `:1181`,
  `:1202-1203`), ch.6 §6.6 (`:450-478`), ch.9 row 4. The threat model gains a
  *Linkage backtest* entry and now names it as the client's and the matcher's one
  caller.

## Verification
- **Claim:** the report holds exactly the planted numbers: matching, per month, lags,
  skips, duplicates, outside-type count, the residual split and the agreement bands.
  - **Checked:** `src/autobook/pipeline/trial.py:498-653`.
  - **Test:** `tests/test_linkage.py:210` compares the whole report to a literal dict.
    `:280` cross-checks `abstained` against `trial.backtest` on the same corpus.
- **Claim:** the residual split uses no future data.
  - **Checked:** the history joins only after the split (`trial.py:584-602`).
  - **Test:** the fixture plants a correspondent whose earlier months disagree with a
    later abstained row while all months agree. A split over all months gives a
    different count and fails `tests/test_linkage.py:210`.
- **Claim:** months are matched in order, and a bill two months could take is paired
  once, in the earlier month.
  - **Checked:** `trial.py:561-567`.
  - **Test:** `tests/test_linkage.py:292`.
- **Claim:** the report contains no personal data.
  - **Test:** `tests/test_linkage.py:336` searches the JSON for every memo, token,
    account part, amount (as cents and as decimal text), ISO date, document id,
    correspondent id and type name in the fixture.
- **Claim:** the command reads nothing secret and touches no network before every input
  is accepted. It writes nothing on failure and never echoes a value, the token or the
  URL.
  - **Checked:** `trial.py:849-887`, `:821-846`, `:900-935`.
  - **Test:** `tests/test_linkage.py:426` (writes the report, exit 0). `:503`:
    unreachable paperless leaves no file, and the planted token, URL path and query
    never reach stderr. `:571`: a missing flag is argparse's own refusal and names
    `--paperless-url`. `:607` and `:622`: bad inputs and a non-corpus file. `:661`:
    six unusable report paths, among them a name over the filesystem limit. `:691`:
    another user's file in a sticky directory. In each refusal test the token lookup
    and the client fail the test if they are called.
- **Claim:** a failed write leaves an earlier report intact.
  - **Test:** `tests/test_linkage.py:446` sets a real 64-byte file-size limit during
    the run and checks that the earlier report is byte-identical.
- **Claim:** the backtest is untouched.
  - **Test:** `tests/test_backtest.py` passes unmodified. Its report's JSON is
    identical before and after on the same corpora.
- **Red → green:** with the production change reverted, all 38 tests in
  `tests/test_linkage.py` fail inside their bodies, with no setup or collection errors.
  With it applied, all pass. The full `nox -s gate` passes (746 passed, 1 skipped:
  `gnucash`), and the Docker test environment collects every test module.

## Worth knowing before review
- **`backtest`'s file writing changes too.** Both subcommands now write through the
  same replace-or-nothing path. The report's keys and values are unchanged. But the file
  is now mode `0600`, a symlinked `--out` is replaced rather than written through, and
  `--out /dev/null` or a writable file in a read-only directory is now refused.
- **Edge cases left open:**
  - Pointing `--out` at the `--corpus` file replaces the corpus with the report.
  - A run killed by a signal (for example SIGTERM) can leave an empty `.report-*.tmp`
    beside `--out`.
  - Memos that normalise to an empty token count as agreeing with each other, which can
    slightly overstate `agrees`.
- **The empty credit-note list** is accepted for every caller of the matcher. Before
  #41 writes links, decide whether link-writing callers may run without a credit-note
  type, because a bill and a credit note that share a checksum would then not be
  flagged as conflicting.
- **Not in this PR:** the run over real data, choosing window defaults, and recording
  the decision in proposal 0002. Those are the maintainer's, and they close the
  milestone.

https://claude.ai/code/session_01Kp2ALcypT91nQqDnR7sXGD

Fixes #29
