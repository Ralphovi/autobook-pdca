# Adversarial review — issue 28 / bill-matcher

## The evidence

- **The red→green proof holds.** The verify log (`gate-logs/C4-verify.log`) shows 49 of 54 failed on the red leg. The 5 that passed are the `tests/test_skeleton.py` tests. **All 49** `tests/test_bill_matcher.py` items failed with `AttributeError` raised *inside the test body*, for example `tests/test_bill_matcher.py:78` (`bill_matcher.BankRow`).
  - There are no collection errors and no setup errors. Nothing new is imported at module level or in a fixture: lines 24–32 import only the module, #27's `paperless` and the fakes.
  - The tests drive the production `match_batch`/`match_bills` through #27's `FakePaperless`. They don't use a parallel re-implementation.
  - I re-ran the bundle locally and got 53 passed. The one failure (`test_skeleton.py::test_building_blocks_and_contracts_do_not_import_gnucash`) is my sandbox's missing `numpy` (`classifier.py:30`). That's an environment gap, not a finding.
- **I tried to break the tests and couldn't.**
  - (9) defeats a greedy matcher: the chain at `tests/test_bill_matcher.py:373-374,391-392` is asserted against literal values. It also shuffles both what the fake is built from and what each query returns (`:418-423`). The second shuffle matters because the fake returns bills ordered by id.
  - (11) uses asymmetric `before=3, after=7` (`:516-519`), so swapping `before` and `after` in the range at `src/autobook/pipeline/bill_matcher.py:320-321` would go red.
  - (8) covers both copies, 10 and 11, as the already-linked id (`:327`).
  - A matcher that ignores the bill→rows direction fails at `:179-188`.

## The fix

- NEEDS-HUMAN [impl] — **One retyped document aborts the whole batch.** `src/autobook/pipeline/bill_matcher.py:328-339` runs two separate reader queries. `_deduplicate` (`:217-219`) then raises `BillMatcherError` if one document id comes back with two different records or kinds.
  - **The failing case:** the user retypes document 3 in paperless from `Rechnung` to `Gutschrift` between the bill query and the credit-note query (both a person and a paperless workflow can do this). Document 3 then comes back from both queries with different `document_type_id`s.
  - I reproduced this with a delegating reader (`race_probe.py` in this sandbox). `match_batch` raised `BillMatcherError: bills: one document is given with two different records or kinds`, and the unrelated row `other` (999 cents) got no result.
  - **Why it matters:**
    - Proposal 0002 says "A missing or ambiguous document must never block or degrade a booking" (`docs/design/proposals/draft/0002-document-driven-booking-via-paperless.md:337`).
    - The rubric's *Failure granularity* class forbids "a per-row problem that halts the batch".
    - `BillMatcherError` is a `ValueError`, not a `PaperlessError` (`src/autobook/pipeline/paperless.py:101`). So a caller in #29 that treats `PaperlessError` as "defer the batch" will crash on it instead.
  - Refusing this input in the pure `match_bills` is fine (`tests/test_bill_matcher.py:636-640`), because there it's caller misuse. On the `match_batch` path it's a live race.
  - **Fix options:** in `match_batch`, drop the conflicting document's checksum group as a non-candidate and count it, which fails safe. Or raise a `PaperlessError` subclass so the batch deferral is explicit. Either way, add a test that uses a reader which retypes a document between the two calls.
- I tried to break these and couldn't:
  - **Window arithmetic** (`:251`, `:320-321`): both ends inclusive, asymmetric, verified by hand.
  - **`bool` posing as `int`**, in days, association keys and already-linked ids: refused by the `type(...) is int` checks at `:149`, `:164`, `:234`.
  - **Mutating the caller's associations dict after construction**: the dict is copied at `:145`.
  - **Two configured type names resolving to one paperless type**: `_named` matches by casefold, and config already refuses names that are equal under casefold (`:139-141`).
  - **Output order of `bills`**: deterministic, because groups are built in sorted-id order (`:221-227`).
  - **Leaking a merchant token or correspondent name in errors**: none found. Every `_fail` names only the field.
- Not a defect, just recorded. Deduplication runs before the window check (`:288-291`), as rule 1 says. So if copies of one invoice have different `created` or totals, the lowest id can stand for the group even when only a higher copy would match. That can only turn a link into `none`/`weak`, and it depends on the batch as a set, not on order. It fails safe and matches the brief.

## The verdict

- I found no claim in `check-gates.json` that the evidence doesn't support. C4-verify, C4-ci (fmt, lint, types, tests and licences all ran; the one skip is the GnuCash-era `test_testenv_book.py`) and C4-testenv-collect (751 collected) are backed by their logs.
- The brief's "Invariant to restore" says a duplicate document or a second candidate "can only *fail to link*". The retype race above is the one input where a document problem doesn't just fail to link: it aborts the batch.
- T2-threat-model is UNVERIFIABLE. I see no new trust boundary: the matcher only consumes `Bill` records that #27's reader has already parsed and validated, and opens nothing itself. The harness already lifts this to sign-off, so I'm not adding a separate item.

<!-- pdca:leaf-complete -->
