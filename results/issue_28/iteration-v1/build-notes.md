# Build notes: issue 28 / bill-matcher

Base: `74d265b` (the folded line: #27 on `7f84b1d`). The start condition held:
`src/autobook/pipeline/paperless.py` and `tests/fakes/paperless.py` were both there.

#27's API is as the brief describes it (`paperless.py:142-195`: `Bill`, `BillQueryResult`,
`PaperlessReader.bills`). There is no mismatch, and neither `paperless.py` nor the fake
changed. Nothing was pushed and no PR was opened.

## What changed (line numbers are in the patched tree)

- `src/autobook/pipeline/bill_matcher.py`: the stub is now the matcher.
  - `BillKind`, `DocMatch`, sign per kind: `:45-51`.
  - `BankRow` and `_check_row` (a module function, mirroring `classifier.py:107-133`).
  - `MatcherConfig` (`:116-145`): no defaults; the two type sets must be disjoint.
  - `_deduplicate` (`:205-228`): rule 1.
  - `_is_candidate` (`:245-254`): rule 2.
  - `_row_match` (`:257-267`): rules 3 to 6.
  - `match_bills` (`:270-296`): the pure function. `match_batch` (`:299-343`): the reader composition.
  - `match_bills` kept its name and is the real pure entry point.
- `tests/test_bill_matcher.py`: new.
- `tests/test_skeleton.py:25`: added to `IMPLEMENTED`.
- `docs/design/architecture/05-building-block-view.md`:
  - `:405-408`: the intro said a confirmed association was required for any match, which
    contradicted the weak rule. Same defect as the one the brief named in ch.6.
  - `:428-485`: new subsection with the API, inputs, six rules and the residual risk.
  - `:488`: removed "the matcher itself is still a stub".
  - `:876`: the schema comment now says `doc_id` can be a weak bill.
- `docs/design/architecture/06-runtime-view.md:208-222`: steps 2 to 6 aligned.

## Choices the brief did not spell out (please check; bill-match conditions are NEEDS-HUMAN, INTEGRATION §4)

1. **`duplicates_dropped`** is documents minus distinct checksums. Copies inside a group
   that is consumed by an earlier link are counted too.
2. **`BatchMatch.bills`** leaves out consumed groups ("the bills it matched against").
3. **An empty token set** for a correspondent counts as no confirmed association (weak).
4. **Bill and credit-note types are compared with `casefold()`**, because paperless
   resolves names ignoring case. `Rechnung` and `RECHNUNG` are an overlap.
5. **Empty type sets are refused** in the config. The reader refuses an empty
   `document_types` anyway. So a user must name at least one credit-note type, even with
   no credit notes. If that is wrong, `match_batch` would have to skip a query, which
   contradicts criterion 11's "exactly twice".
6. **Extra refusals** (`BillMatcherError`), each closing a way to a silent or order-dependent result:
   - two rows with one key (results would collapse);
   - one document id with two different records or kinds (order would pick one). Through
     `match_batch` this can happen if a document changes type between the two queries.
     The batch then fails instead of guessing;
   - a non-int already-linked id (`"11"` matches nothing, so the bill links again).
7. **`bills` for the pure function** are `(Bill, kind)` tuples. No wrapper record, so
   there is no second bill type.
8. `match_batch` runs `_deduplicate` once for the count and the bills, and `match_bills`
   runs it again. The alternative was a result record from `match_bills` (one more
   dataclass of about 6 lines, plus unpacking at each caller). I kept the brief's
   "pure function → per-row results".

## Things to weigh at sign-off

- **`doc_id` is set on `weak`.** #29 and #41 must test `doc_match == "linked"`, not
  `doc_id is not None`, or a weak bill gets written or fed to a rule. ch.5 says so.
- **Residual of rule 1** is a bit wider than the brief's wording. Besides "deleted" and
  "`created` moved out of range", the linked copy also disappears from the query if its
  type changes to an unconfigured one or its total becomes unreadable. ch.5 lists all four.
- **Lowest id wins, with its metadata.** If copies of one file have different totals or
  correspondents, only the lowest id's values count. This is the briefed rule.
- **Threat model not edited.** `.oss-scanner/threat_model.md` ("Bill matcher") already
  states exact cents, window, compatible correspondent, one-to-one, and no change to
  amount, date or account. There is no new input or trust boundary. The advisory
  `T2-threat-model` gate will still flag the path (`*bill*`). Its "nothing calls it yet"
  about the paperless client now means no command does: `match_batch` calls the protocol,
  and nothing calls `match_batch`.

## Tests: two things that would have made them vacuous

- The fake returns bills sorted by id whatever list it was built from
  (`tests/fakes/paperless.py:69`). Permuting only that list, as criterion 9 words it,
  tests nothing about bill order. The test's own wrapper also shuffles each query's answer.
- Through `match_batch`, a one-row batch never fetches a bill outside its window. So the
  `none` cases of criterion 6 would pass with no window filter at all. The test also hands
  the bill straight to `match_bills`.

The AST check for `autobook.book` shares a test with the immutability assertions. On its
own it would be green on the stub. `imported_modules` only returns top-level names, so the
test walks dotted names itself, checks that detector against positive samples, and uses
`imported_modules` to rule out dynamic imports.

## Self-refutation

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` on the final `patch.diff`:
  green leg 54 passed. Red leg (production reverted) 49 failed, 5 passed, with 0 collection
  or setup errors. The 49 are every test in `test_bill_matcher.py`; the 5 are the
  skeleton tests. `C4 PASS`.
- **(b) Production path?** Yes. The tests call `autobook.pipeline.bill_matcher` itself.
  The only stand-in is #27's fake behind the `PaperlessReader` protocol, as the brief asks.
  The live client was not run against the matcher.
- **(c) Fixture includes the fault?** Yes. The fixtures hold the failing elements:
  duplicate checksums (higher id listed first), an already-linked copy, the weak plus
  strong pair, the greedy chain, off-by-one cents and days, the other currency and sign,
  and skipped documents in both queries. I also broke 11 rules one at a time in the
  production file (run with `nox -s test-3.14`, file restored afterwards). Each one failed
  at least one test: bill→rows check, weak counted toward ambiguity, group-wide linked
  drop, lowest id, query range direction, window direction, window present, currency, sign,
  associated-elsewhere, skip summing.

## Checks run

- `nox -s gate`: all sessions passed (fmt, lint, types, test-3.14, licences-3.14, typos, docs).
- `check-testenv-collect.sh`: PASS (Docker was available).
- Commit hooks: ran the hook's `gitleaks stdin` command over each changed file; nothing flagged.
