# Build notes: issue 28 / bill-matcher (iteration 2)

Base: `74d265b`, the folded line with #27 on `7f84b1d`. The start condition held:
`src/autobook/pipeline/paperless.py` and `tests/fakes/paperless.py` are both present.
#27's API matches the brief (`paperless.py:142-195`: `Bill`, `BillQueryResult`,
`PaperlessReader.bills`), so there is no mismatch to report. Neither `paperless.py` nor
the fake changed. Nothing was pushed and no PR was opened.

Line numbers below are in the patched tree.

## Iteration 2: what the carry-forward asked for and what changed

The v1 approach stays (`iteration-v1/patch.diff`). The rejected parts are the three
findings below; each is fixed and has a test that is red on v1's production code.

1. **C5: the query bounds overflow.** v1 computed
   `min(post) - timedelta(after)` and `max(post) + timedelta(before)`. That raised
   `OverflowError` in three cases: a row near `date.min` or `date.max`, and a window over
   999,999,999 days (the `timedelta` limit). The pure matcher still paired in all three.
   - **Fix:** `_shifted` (`bill_matcher.py:320-327`) does the arithmetic on ordinals and
     holds the result to `[date.min, date.max]`. It is used at `:353-354`. No bill can
     have `created` outside that range, so the held range finds exactly the bills the
     ideal range would.
   - **Rejected alternative:** capping `before_days`/`after_days` in `MatcherConfig`.
     That still overflows for a row near `date.min`/`date.max`, so it does not remove
     the cause.
   - **Test:** `test_the_query_range_stays_within_the_dates_there_are`
     (`tests/test_bill_matcher.py:550-571`) covers three cases and asserts literal query
     bounds plus `("linked", 3, 1)`. On v1 all three cases raise `OverflowError` at
     v1's `:320`/`:321`.
2. **One retyped document aborts the whole batch.** v1's `_deduplicate` raised
   `BillMatcherError` when one document id came back with two different records or
   kinds. Through `match_batch`, that happens when a document is retyped between the two
   queries.
   - **Fix:** `_deduplicate` (`bill_matcher.py:208-249`) now collects every distinct
     record per id. An id with more than one record is *conflicting*. Its records'
     checksum groups (`tainted`, `:235`) are dropped whole (`:247`), and the count is
     returned.
   - **Why the whole group is dropped:** dropping only the conflicting id would let a
     copy, say doc 4, stand in for an invoice whose state is uncertain. Dropping the
     group can only fail to link, which is the brief's invariant.
   - **Same behaviour in both functions.** `match_bills` (`:291-317`) also drops instead
     of raising, so the pure and the composed paths cannot disagree, which is the class
     of defect C5 named. A bill with an unknown kind is still refused, because that is
     a caller error.
   - **New field:** `BatchMatch.conflicts_dropped` (`:186-201`) reports the count, so
     #29 can show it rather than lose it silently. This adds a fifth item to the
     "four things" the brief lists. The brief does not cover this case, so please
     check it at sign-off.
   - **Rejected alternative:** raising a `PaperlessError` subclass (the adversary's
     option 2) would still defer the whole batch over one document. That is the
     *Failure granularity* rubric class ("a per-row problem that halts the batch") and
     proposal 0002 §4.3 ("must never block or degrade a booking").
   - **Tests:**
     - `test_a_document_changed_between_the_queries_only_fails_to_link` (`:599-631`). A
       `RetypingReader` (`:574-596`) answers each query from its own fake world, so doc 3
       is a `Rechnung` in one and a `Gutschrift` in the other. It asserts: `paid` and
       `refunded` (the rows doc 3 or its copy doc 4 would link) are `none`; the
       unrelated row `other` is `linked` to 5; `conflicts_dropped == 1`; `bills == [5]`.
       The reader is keyed by the queried type, not by call order, so the test does not
       depend on which query the matcher sends first.
     - `test_input_that_would_make_order_decide_or_link_again_is_not_taken`
       (`:701-736`) does the same check on the pure function, with both input orders.
3. **T2 / threat model** (security review, NEEDS-HUMAN [impl]; reviewer T2). Changes to
   `.oss-scanner/threat_model.md`:
   - `:61-77`: the *Bill matcher* bullet now says "(built; nothing calls it yet)", like
     the client bullet at `:32`. It also states:
     - it reads only through `PaperlessReader`;
     - a weak result still carries `doc_id`, and only `doc_match = linked` is a link. A
       consumer that takes the id alone as rule evidence or as an `autobook-doc` link is
       in scope;
     - a duplicate, a changed document or a second candidate only fails to link.
   - `:247-252`, *Known gaps*: the rule-1 residual. The linked copy can be missing from
     a later batch's query, which lets another copy link again. This is deferred to
     staging (build step 3) and becomes High once #41 writes links.
   - With this edit the T2 gate should see the threat model touched. Whether that
     wording is right is still the human's call.

Docs kept current with the code:
- ch.5 `05-building-block-view.md:436`: the held query range and the conflict count.
- ch.5 `:458-462`: the rule-1 conflict sentence.
- ch.5 `:478-480`: consumers must check `doc_match = linked`.
- ch.6 `06-runtime-view.md:208-211`: step 2 drops a group that the two queries returned
  differently.

## Everything in the patch (unchanged from v1 unless noted above)

- `src/autobook/pipeline/bill_matcher.py`: the stub becomes the matcher.
  - `BillKind`/`DocMatch`: `:45-46`.
  - `BankRow` with `_check_row` as a module function (`:65-112`), mirroring
    `classifier.py:107-133`.
  - `MatcherConfig` (`:115-170`): no defaults; the two type sets must be disjoint
    (compared casefolded).
  - `RowMatch` (`:172-183`), `BatchMatch` (`:186-201`).
  - The rules: rule 1 `_deduplicate` (`:217-249`), rule 2 `_is_candidate` (`:266-275`),
    rules 3-6 `_row_match` (`:278-288`).
  - The functions: `match_bills` (`:291-317`), pure; `match_batch` (`:330-377`),
    reader composition.
- `tests/test_bill_matcher.py`: new.
- `tests/test_skeleton.py:25`: added to `IMPLEMENTED`.
- `docs/design/architecture/05-building-block-view.md`:
  - `:404-408`: the intro had required a confirmed association; now weak is consistent;
  - `:428-489`: the API, the inputs, the six rules and the residual;
  - `:493`: no longer says "the matcher itself is still a stub";
  - the schema comment on `doc_id`.
- `docs/design/architecture/06-runtime-view.md:208-226`: steps 2-6 aligned.
- `.oss-scanner/threat_model.md`: new in iteration 2 (above).

## Choices the brief did not spell out (bill-match conditions are NEEDS-HUMAN, INTEGRATION §4)

1. **`duplicates_dropped`:** consistent documents minus their distinct checksums.
   Conflicting documents are counted in `conflicts_dropped`, not here.
2. **`BatchMatch.bills`:** leaves out consumed groups and conflict-tainted groups.
3. **An empty token set** for a correspondent counts as no confirmed association (weak).
4. **Type names are compared with `casefold()`**, as paperless resolves them.
5. **Empty type sets are refused.** The reader refuses an empty `document_types` anyway,
   and criterion 11 says "exactly twice".
6. **Remaining refusals** (`BillMatcherError`):
   - two rows with one key;
   - a non-int already-linked id;
   - a bill with an unknown kind.

   All three are caller errors, not paperless state. The "one document, two records"
   refusal is gone (item 2 above).
7. **Bills for the pure function** are `(Bill, kind)` tuples, so the patch adds no
   second bill type.
8. **`match_batch` runs `_deduplicate` twice:** once directly, for the counts and the
   bills, and once inside `match_bills`. The alternative was returning the dedup result
   from `match_bills`, which changes the brief's "pure function → per-row results"
   shape. The cost of the double run is about rows × bills work twice.

## Things to weigh at sign-off

- **`doc_id` is set on `weak`.** #29 and #41 must test `doc_match == "linked"`. ch.5 and
  the threat model now both say so.
- **Rule-1 residual.** Documented in ch.5 `:485-489` and in threat-model *Known gaps*.
- **The lowest id wins, with its metadata.** That is the briefed rule.
- **`conflicts_dropped`** is a field the brief did not list (item 2 above).

## Self-refutation

- **(a) Genuine red? Yes.**
  - `engine/scripts/run-verify.sh` on the final `patch.diff`: C4 PASS. The red leg had
    53 of 58 failed, 0 setup errors and 0 collection errors. The 53 failures are every
    item in `test_bill_matcher.py`; the 5 passes are the skeleton tests.
  - Separately, against **v1's** production file (the rejected approach), restored in
    the worktree afterwards: the three overflow cases fail with `OverflowError`. The
    retype test and the pure conflict test fail with `BillMatcherError`. The (11) and
    empty-batch tests fail on the missing `conflicts_dropped`.
  - Mutation: keeping the conflicting doc's checksum group (`:247` without
    `checksum not in tainted`) fails the retype test only. So the group drop is bound.
- **(b) Production path? Yes.** Every test calls `autobook.pipeline.bill_matcher`. The
  only stand-in is #27's `FakePaperless` behind `PaperlessReader`, as the brief asks.
  `RecordingReader` and `RetypingReader` delegate to it and do not re-implement it.
- **(c) Fixture includes the fault? Yes.**
  - The overflow fixtures put the row and the bill at `date.min` and `date.max`, and use
    a 10⁹-day window.
  - The retype fixture has doc 3 returned by both queries with different
    `document_type_id`, plus a same-checksum copy (doc 4) that would otherwise link.
  - The v1 fixtures still cover the other faults: duplicates, the already-linked copy,
    weak plus strong, the greedy chain, off-by-one in cents and days, the other
    currency and sign, and skipped documents in both queries.

## Checks run

- `nox -s fmt -- --fix`, then `nox -s gate`: every session passed (fmt, lint, types,
  test-3.14 with 735 passed, licences-3.14, typos, docs).
- The commit hook's `gitleaks stdin` over every staged blob: nothing flagged.
- `check-testenv-collect.sh` was not re-run this iteration. It passed in v1 with Docker;
  this iteration adds tests only to an already-collected module.

## Housekeeping

During the v1-vs-v2 red check, a stray `cp` left a copy of the v2 `bill_matcher.py` at
`/tmp/x`, outside the harness roots. It is synthetic code with no data in it, and I did
not remove it (cleanup belongs to the harness). Scratch files `.nox/bm_v2.py.keep` and
`.nox/v1_matcher.diff` sit in the worktree's git-ignored `.nox/`. They are not in the
patch.
