# Build notes: issue 29, linkage-backtest-report

Base: the wave-folded tip `c8fc332` (`pdca-integrate: issue_28`), which carries #27 and #28.
Line numbers below are in the patched tree unless marked "base".

**Start condition: met.** Every pinned API is on the base: skip counts, `count_outside_types`,
the fake, `lookup_token`, `PaperlessClient`, `PaperlessUnreachableError`, and
`read_and_match_bills` returning `matches`, `skipped`, `duplicates_dropped` and `bills`, with
`already_linked`.

## One change to #28's module (the brief asks for it to be named)

`src/autobook/pipeline/bill_matcher.py`: `credit_note_types` may now be empty.

- **Why.** The brief's CLI is "`--bill-type` and `--credit-note-type` (each repeatable, at least
  one bill type)". On the base, `MatchConfig` refuses an empty `credit_note_types`
  (`_type_names`, base `:109`, called at base `:205`). So a paperless with no credit-note type
  could not run D2 at all.
- **What.** `_type_names` takes `non_empty=` (`:107-110`, calls `:208-209`).
  `read_and_match_bills` skips the query for an empty list (`:557-558`), because the reader
  refuses an empty type list. Docstrings at `:25`, `:181-185`, `:542-546`, and ch.5 *Bill matcher*.
- `bill_types` is still required. `tests/test_bill_matcher.py` passes unchanged.
- **Please decide at sign-off.** This relaxes something #28 did on purpose (ch.5 listed both
  name lists as inputs; no #28 test pins the empty credit-note case). The alternative needs no
  upstream edit: require at least one `--credit-note-type`, and tell the user to create an empty
  type in paperless. Reverting costs the six code lines above plus
  `test_no_credit_note_type_is_a_valid_setting` and `test_cli_needs_no_credit_note_type`.

The module docstring's "Nothing calls either yet" (base `:25`) is also updated, since the
linkage backtest now calls it.

## What changed in `src/autobook/pipeline/trial.py`

- Docstring `:1-44`, imports `:56-71`, `__all__` and `LINKAGE_REPORT_VERSION` `:73-89`.
- **Month loop refactor.** `_by_month` (`:188`) and `_history` (`:201`) come out of `backtest`
  (base `:300-318`), so both reports use one definition of a test month and of history.
  `backtest`'s JSON was byte-identical before and after on 7 corpora × 2 threshold pairs
  (base module loaded from `git show HEAD:`); `tests/test_backtest.py` passes unmodified.
- `_linkage_config` (`:431`): every parameter check, shared by the function and the CLI, so the
  CLI can refuse before it reads the token.
- `_dominant`, `_residual_split`, `_agreement_bands` (`:462-492`). One dominant-token rule serves
  both the residual split and the association block.
- `linkage` (`:494-650`). One pass over the months. A month is matched, then its kNN
  abstentions are split against the associations as they stand, and only then do its own pairs
  join them (`:594`). That ordering is what keeps the split free of the future.
- CLI: subparser `:679-707`, `_SETTINGS` and `_PAPERLESS_KINDS` `:723-744`, `_number` and
  `_run_linkage` `:765-805`, `main` `:808-835`. `_refused` now takes `Exception`, because
  `PaperlessError` is not a `ValueError`.

## Choices the brief did not settle

- **One extra whole-range read** (`:544`) supplies skip counts and duplicates. Adding up the
  monthly reads would count a document twice, because neighbouring months' ranges overlap. The
  test plants a duplicate pair and skipped totals in two months' ranges.
  - Cost for the human run: the live client fetches `/metadata/` once per bill per read, so
    each bill is fetched about two to three times (the whole-range read, plus each month whose
    range holds it). I did not cache. A cache would be a second `PaperlessReader` that
    re-filters by date and cannot reproduce per-range skip counts.
- **No `type=` on the numeric flags of `linkage`.** The brief says every invalid input other
  than a missing flag is refused by the command's own code; `type=int` would also have quoted
  the value. `backtest`'s parser is unchanged.
- **`--currency` must be `[A-Z]{3}`.** It is the one caller string the report repeats, so a
  mistyped value must not land there.
- **`--paperless-url` is not pre-checked in `trial`.** `lookup_token` validates it before it
  runs `secret-tool` (`paperless._base_url`), so no secret is read for a bad URL. Doing it in
  `trial` would mean importing a private function or copying it.
- **`lag_days` keys are strings**, so the returned dict equals its JSON round trip.
- **`skipped` lists all five reasons**, zeros included, for a stable shape.
- **`conflicts` is not reported.** Criterion (1) does not list it. ch.5 said #28's other
  results were "for the linkage report", so I corrected that sentence. Adding it would be one
  line in the report plus one in the test, if you want it for the decision.
- **No "share" field in the residual block.** It is `paired / abstained`; both are there.
- **Failure messages omit the HTTP status** of a refused request ("never echo values"). If 401
  and 403 are hard to tell apart on the real run, that is the first thing to relax.
- `# noqa: PLR0911` on `main`: one return per kind of refusal. The alternative was moving the
  report write into a helper, only to satisfy the count.

## Things to know before reading the real numbers

- **Blank tokens.** A memo the normaliser strips entirely has token `""`. I followed the brief's
  rule literally, so `""` can be a correspondent's dominant token, and a blank abstained row can
  count as `agrees`. A real document-keyed rule could never act on it, because the matcher
  refuses an empty confirmed token. So `agrees` can overstate slightly. ch.5 says blank counts
  like any other token.
- **The residual is kNN abstentions only** (`residual_basis`). With no rule tiers, it is larger
  than 0001's residual would be and has a different mix.
- **D2's "split by whether a document-keyed rule could resolve them"** is only approximated, by
  the four-way split. ch.5 says so under *Not yet*.
- Months are read one after another. An edit in paperless during a run can show in some figures
  and not others.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` on this bundle reverted the non-test
  hunks and reported: `C4 PASS — red without the fix (27 of 27 failed), green with it`, with 0
  setup errors and 0 collection errors. The CLI tests fail there on argparse's "invalid choice".
- **(b) Production path?** Yes. The tests call `trial.linkage`, `trial.main` and, through them,
  the real normaliser, `index_rows`, `KnnIndex` and `read_and_match_bills`. The paperless side
  is #27's `FakePaperless`. Only the two CLI seams are patched (`paperless.lookup_token` and
  `paperless.PaperlessClient`), as the brief says.
- **(c) Fixture includes the fault?** Yes. I planted each wrong implementation into `trial.py`,
  ran the module through `nox -s test-3.14`, and restored it:

  | Planted bug | Result |
  |---|---|
  | residual split from all months' pairs | 1 failed |
  | split includes the row's own month | 1 failed |
  | no `already_linked` between months | 4 failed |
  | duplicates summed over the monthly reads | 1 failed |
  | dominant-token tie broken by first seen | 1 failed |
  | kNN history includes the future | 2 failed |

  The unreachable case is injected at three points (lookup, constructor, first query), with an
  error text that holds the token and the URL.

## Checks run

- `nox -s fmt lint types test-3.14 typos docs licences-3.14`: all successful.
- `gitleaks` over each changed file (the repo's pre-commit secret guard, without staging): no
  leaks. `git diff --check`: clean.
- **Not run by me:** `C4-testenv-collect` (Docker; Check's gate), the other interpreters, and
  anything against a live paperless or a real `secret-tool`.

## Left for the human (outside this slice)

The D0 checks and the real run:

```sh
autobook export …   # the corpus
python -m autobook.pipeline.trial linkage --corpus corpus.json --out linkage.json \
    --max-distance <x> --min-margin <y> --currency EUR \
    --before-days <n> --after-days <n> --paperless-url <url> \
    --bill-type <name> [--credit-note-type <name>] --total-field <name>
```

`--credit-note-type` is optional only because of the #28 change above.
