# Adversarial review: issue 230

I ran the six new guard tests and the brief's mutations in a scratch copy of the target, then drove the new spec text against the real code. The tests hold. Two sentences the patch adds to `v1.md` do not match what `decide` does.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1583`: the new "the parser MUST accept such a split there where the row's offer is `full` or `no_chosen_match`" is false for a row that has `match_held`.
  - **Failing case**, run through `propose`, `review-file` and `decide`: a rule with `auto = false` proposes `Assets:Multi` (statements in EUR and GBP), and the ledger holds a hand-written entry `Assets:Checking -10.00 EUR` / `Assets:Multi 8.00 GBP @@ 10.00 EUR`. Staging queues the row as "possible FX leg", with `match_held` = 1, and the parser takes the offer as `no_chosen_match` (the review records none, `review_parser.py:932`).
  - Writing the split 4,00 `Expenses:Food` + 6,00 `Expenses:Fees` with `a` gives **exit 5**: "the entry in the ledger has to be confirmed first" (`src/autobook/pipeline/review_parser.py:960`).
  - The refusal itself is intended and documented (`docs/design/architecture/05-building-block-view.md:1910`). The new MUST has no room for it. `05-building-block-view.md:1830`, which this patch edits, still says the code differs from the specification only in questions 37 to 43 and "two things".
  - Fix in the documents: except such a row in R10 until #299, or list it in chapter 5 as a further interim difference. The sentence in 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:3052`) says only "may write", so check whether it needs the same clause.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:851-858`: L1's new third result ("destination currency unknown" from an edit) is sent to the wrong recording rule.
  - L1 still ends "The table's `create` rows say what such a row records". For a row L1 queues, those rows (`v1.md:812`) and question 27 (`v1.md:2719`) say that the match the row holds is **cleared and released**.
  - **Failing case**, run through the commands: a row matched to an existing entry (`match_source` `search`), its review without a `shown`, the account typed over to `Assets:Loose` (no currency in its `open`), and `a`. `decide` exits 0 and leaves the row `pending` with the edit, but `matched_entry` and `match_source = search` are **kept**. The code gives this result the outcome `typed_over`, not `queued` (`src/autobook/pipeline/decide.py:299`, `:450`).
  - The R4 table's Edited `yes` row does not cover it: without a `shown` there is no search that could change (R3).
  - Before the patch L1 did not list this result, so the contradiction is new. Fix: have L1 say that this result records what R3's *A destination typed over* records (the edit kept, a `search` match and its claim kept), and leave the `create` rows to the other two.

- Coverage note, no action required by the brief: C342 also requires exit 5 under `no_create_multi`, and 0005's first bullet covers such rows. The test at `tests/test_fx_gate.py:2975` checks only `no_create` and `fx_confirmation`. With `no_create_multi` added to `_WRITABLE`, all of `test_fx_gate.py`, `test_decide.py` and `test_review_file.py` still pass (457). Criterion 5e does not ask for this case.

## Attempted to refute, could not

- **The tests can fail, and on the production path.** All six pass unmodified.
  - `_WRITABLE` emptied: a, b, c and d fail.
  - `no_create` and `fx_confirmation` added to `_WRITABLE`: both cases of e fail.
  - The gate call skipped: b and c fail. b then exits 0, so its exit 5 is the gate's own.
  - `searches_changed` forced to false: d fails.
  - The `shown` condition removed: a fails.
- **C4-verify "unverifiable"** is warranted: the patch has no hunk under `src/`, and the brief expects this result.
- **The other queued ground.** A row queued only for "destination currency unknown", with a split into two expense accounts, is approved with exit 0, as the 0005 text says. No new test covers it.
- **Question 50.** It is withdrawn in the usual form, nothing under `docs/` refers to it any more, and chapter 5 no longer lists it.

Not checked: whether the ruling is recorded on #230 (the brief's open question 1). I had no tracker access here.

<!-- pdca:leaf-complete -->
