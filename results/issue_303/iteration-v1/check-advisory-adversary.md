# Adversarial review — issue 303 / drop-x-for-bank-lines

**Result:** the code change (C1 to C4) was not refuted. Two statements the patch writes into the documents are wrong or incomplete.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/proposals/draft/0005-beancount-ledger.md:2490-2495`, repeated in `AGENTS.md:499` and `docs/design/architecture/06-runtime-view.md:708-709`: the new way out of a blocked undo is false for a no-create row. The text says the user marks a `pending` or `approved` dependent row `s`, "so this order always works".
  - **Failing case:** an `out_of_scope` row on a single-currency source (offer `no_create`) was matched with `m` to the entry an earlier batch created, so its `matched_entry` is that proposal ID and undo refuses. Marking the row `s` exits 5. I ran this against the patched code: "the review did not offer this status for the row; nothing was recorded".
  - **It also contradicts the spec:** `docs/design/specs/review-file/v1.md`, R6, says that under `no_create` "the parser MUST abort on it", and `_STATUSES` in `src/autobook/pipeline/review_parser.py:88` agrees.
  - For the `approved` row, `?` is the mark that works: `withdraw` clears a `chosen` match (`_changes` in `src/autobook/pipeline/decide.py`). For a `pending` no-create row holding a `search` match, `?` is a no-op and `s` is refused, so neither mark releases the claim.
  - The base said only "undoes or rejects them first"; this patch introduced the specific, wrong instruction. All three places need the no-create case.

- NEEDS-HUMAN [human] — `docs/design/proposals/draft/0005-beancount-ledger.md:2860-2868`: §11.2 does not say how a `rejected` row gets its match approved. It now says such a row "is in no review" while it is `rejected`, and also that `propose`, on finding exactly one candidate, "proposes the match as a new revision of the row".
  - **Failing case:** after `resolve --reject`, `propose` finds the user's entry. If the status stays `rejected`, the row is never listed, the match cannot be confirmed and the statement never completes. If it becomes `pending`, the row is under an ordinary offer again, where `a` is legal, and nothing says what then upholds "Autobook never creates its line again".
  - Neither 0005, `v1.md` (C244 covers only an unrelated entry) nor the recovery specification names the transition. The base had the same sentence about proposing the match; the new "in no review" rule is what makes the gap matter. The brief's decision 2 leaves it open too, so someone has to choose the status. It cannot occur before #38 builds `resolve --reject`.
  - The same rule breaks a sentence this patch edits at `:3526-3529`: in "**every** state" an "unrelated" judgement is "offered for review again". That cannot hold for a `rejected` row.

## Attempted and not refuted

- **Red→green evidence.** Re-run here with beancount, pytest and scikit-learn installed in a scratch environment. `tests/test_review_no_reject.py` plus six touched test modules: 653 passed. With only `src/` reverted, the new module gives 52 failed, 8 passed. The tests go through the real commands, parser and store.
- **What the red count means.** "63 of 1666 failed" (`C4-verify`) overstates the behavioural red. The `no_create` and `applied` cells of the `x` matrix were already refused with exit 5 on the base and are red only on the message text, and several failures in older test files are schema-version numbers. The remaining `x` cells do go from exit 0 to exit 5, so the proof stands.
- **Store upgrade** (`src/autobook/staging.py:306-316`, `:783-803`). Tried a second opening, an abandoned caller transaction, and a `rejected` row holding a `rebound` match with its old record and a typed-over account. After the next `propose` that last row was `pending` with no match and the typed-over account kept.
- **`decide` on a version 6 store.** It refuses `x`, leaves a `rejected` row as it was and does not upgrade the store.
- **Removed branches in `decide.py`** (`applied`, `repaired`, `unverified`, `_carried`). No remaining decision kind reaches a path that relied on `reject`.
- **Case IDs and links.** Every case ID that `v1.md` mentions without defining falls in its lists of withdrawn IDs. No reference-style link is left undefined in the two specifications or 0005.

## Notes for sign-off

- `C4-ci` was not re-run in full; its log shows every session green.
- `T2-threat-model` is `unverifiable` because `.oss-scanner/threat_model.md` was not touched. I searched that file for `x` and "reject" and found no statement that a review file can reject a bank line, so I see nothing there that this patch makes false.

<!-- pdca:leaf-complete -->
