# Adversarial review: issue 230, written-split-on-possible-fx-leg

Result: I could not refute the change. One gap between the new 0005 definition and the code needs a human decision. The other bullets need no action.

I ran everything in a scratch copy of the target, in a virtualenv with beancount, scikit-learn and pytest. `tests/test_fx_gate.py` gives 276 passed.

## Findings

- NEEDS-HUMAN [human] — `docs/design/proposals/draft/0005-beancount-ledger.md:3045-3057`: a row the new definition calls FX-gated can still get a user-written split approved today.
  - **Failing case (run):** the ledger holds two entries of -10,00 EUR in the source account, each converted to GBP in a second account. A deciding rule proposes `Expenses:Food` for the matching line. The row is queued as "ambiguous match", with `match_held` NULL and no held leg. A split into two expense parts, saved with `a`, exits 0. The row is `approved` with those parts.
  - **Why the definition covers it:** both candidates move more than one currency, so the row's only ground for `m` is a candidate's own (0005 §8.2). With one such entry, `decide` refuses the `a` through `match_held`, as documented.
  - **What the patch does about it:** `docs/design/architecture/05-building-block-view.md:1941-1946` states the gap correctly. R10 (`docs/design/specs/review-file/v1.md:1601-1605`) says only that an "ambiguous match" row's `a` is not refused. No test holds this case: `tests/test_fx_gate.py:2282` uses single-currency entries to expense accounts.
  - **To decide:** whether this may stand until #299 shows candidates, and whether #299 should name it. The code is out of scope here, so rebuilding this patch cannot close it. The design has `apply` search again before a create, but `apply` is not built.
- Observation, not worth a round — `docs/design/architecture/05-building-block-view.md:1829-1830`: the patch edits the sentence saying that code differences are in the specification's *Open questions* "(37 to 43), but for two things". R10 now records another difference outside both places: `decide` refuses `a` on a `match_held` row, although R10's conditions for a split hold (`docs/design/specs/review-file/v1.md:1601-1604`). The count was already loose on the base, where the #219 difference is described only in chapter 5.

## The evidence

- C4-verify is UNVERIFIABLE (exit 77), as the brief expects. The patch has no production hunk, so there is **no behavioural red→green**. The new tests are guards for behaviour #128 already has, and no verdict should call them a reproduced defect.
- The guards run production code: `cli.main` for `propose` and `decide`, the real renderer, `decide.load_facts` and `parse_review_file`. The candidate cases stop at the parser, because `decide` records no file with a candidate line until #299.
- I applied 13 single mutations to `review_parser.py` and `review_file.py`. At least one split test failed for each:

  | Mutation | Split test that fails |
  | --- | --- |
  | `_WRITABLE` emptied | `:2173` and others |
  | `full` removed from `_WRITABLE` | `:2223`, `:2260` |
  | `fx_confirmation` or `no_create` added to `_WRITABLE` | `:2242` |
  | `searches_changed` ignored or forced to false | `:2223` |
  | the gate skipped in the parser | `:2189`, `:2206` |
  | an unshown "currency unknown" approved | `:2206` |
  | every "currency unknown" treated as unshown | none of the new tests; an older test of a proposed split fails |
  | the `match_held` refusal removed | `:2270` |
  | `fx_confirmation` ranked before the row's own grounds | `:2223`, `:2260` |
  | `fx_ground` dropped from `_offer` | `:2223` |
  | a split refused where the review showed "currency unknown" | `:2173`, `:2260` and others |

  The last mutation and the `fx_confirmation` ranking are the two gaps iteration 2 reported. Both are closed.

## Attempted and not refuted

- **The overlap sentence (iteration 3).** 0005 `:3051-3054` now says "only because", which matches the order in `src/autobook/pipeline/review_file.py:366-386`. A row that is no trade line can be queued by the trade screens, so its example is possible.
- **The `match_held` exception (iteration 3).** R10 now limits it to rows marked `match_held`. That matches `src/autobook/pipeline/review_parser.py:959` and `src/autobook/pipeline/disposition.py:526-533`.
- **R3, Edited, L1, G3 and question 27.** Together they match `decide`: an unshown "currency unknown" from an edit gives `typed_over`, which keeps a `search` match on a `pending` row and clears it on a `skipped` or `rejected` one.
- **A part into the account whose unknown currency the review showed.** It is approved (run). That follows §7, which compares per account and currency.
- **Question 50.** No reference to it is left under `docs/`, its number is marked withdrawn, and the frozen gate log shows 0 broken relative links.
- **Scope.** No file under `src/` changed, and the target's diff is identical to `patch.diff`.

<!-- pdca:leaf-complete -->
