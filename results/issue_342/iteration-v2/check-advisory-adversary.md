# Adversarial review: issue 342

**Result: the red→green evidence holds, and I found no implementation defect.** Two findings need a human decision. Both are behaviour that the patch writes into the specification on purpose, but whose effect goes further than the brief says plainly.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/review_parser.py:609` (with `:581`; rule at `docs/design/specs/review-file/v1.md:2181`): **an untouched part can still be booked to another account, silently.** The brief lists "two parts shown alike abort" for confirmation at sign-off. That is not always true.
  - Case I ran through the real `decide` command: the ledger opens `Expenses:Zero<U+200B>Width` and `Expenses:Zero<U+FFFD>Width`, and a rule proposes a split with one part to each. I changed only the two amounts and saved with `a`.
  - Result: exit 0, and **both** parts are approved to the U+FFFD account. Part `.1` moved off its staged account although its column was never touched.
  - This follows the rule as written ("aborts unless the loaded ledger has an account spelled as shown"). But whenever one of the two alike parts is itself the account spelled as shown, and the ledger has it, the rule books instead of aborting. `test_c359_parts_shown_alike_are_read_as_text` (`tests/test_review_refusals.py:211`) covers only the aborting case.
  - Decision: keep "read as text", or refuse such a part outright. The names needed are unusual, so exposure is small.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/decide.py:537` (message at `:124`; C367 at `docs/design/specs/review-file/v1.md:3146`): **G5 also refuses a file that only repeats a create already recorded, and this blocks the file's other rows.**
  - Case I ran: one review lists ONE (entry only offered) and TWO (ordinary). Save `a` on ONE: accepted. Change the `open` directive back. Mark TWO `a` in the same file, with ONE still `a`: exit 5, nothing recorded. Without the patch the same file is accepted.
  - The refusal protects nothing for ONE: its create stays approved either way. The message then suggests saving ONE with `?`. That lets TWO through, but withdraws ONE's approval. What works is a new review, which lists only TWO; the message for an `approved` row does not say that it is the way to decide the other rows.
  - The brief's "every `a` that would record a create" can be read either way for an identical create. The patch settles it in C367.
  - Decision: accept C367, or let an identical, already approved create pass.

## Minor, not worth a rebuild alone

- `docs/design/specs/review-file/v1.md:1487` and `src/autobook/pipeline/review_file.py:653` still say "the first two conditions of G3's exception". The exception now has only two.
- `docs/design/specs/review-file/v1.md:396`, `:454` and `:470` name G3 and G4 as what decides an `a` that creates, and do not name the new G5.

## What I tried and could not refute

- **Evidence.** I re-ran `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` on copies of the target. With the fix: 327 passed. With only `src/` reverted: 29 failed, the same count as `gate-logs/C4-verify.log`. Each of the four behaviours has red tests, and they fail on assertions, not on imports. Apart from the parser tests that are given a chart, they run the production commands.
- **`(none)` cases.** The `(none)` variants of C360 and C361 also pass without the fix. This is expected, since that name was already shown so. `(split)` and `(orphaned match)` are red.
- **Iteration 1's finding** (the comment above a row that shows `(none)`) is fixed. I also ran a case the tests lack, a proposed split under a match that has a copy: the comment asks for "an account" on `.1`, and following it is accepted.
- **G5 bypasses.** I tried an edit that changes a search followed by the same file again, then another account typed over; and a row matched to an ordinary entry with an offered one beside it. No create was recorded. `a` that confirms the ordinary match is still accepted.
- **G5 dead ends.** Where another row has since claimed the entry, the older review is refused, but a new review takes the `a`.
- **Posting-line limit.** By reading: the count includes the source posting, leaves out orphaned rows, which are written without posting lines, and covers candidate lines.

## Limits of this check

- I did not re-run `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- While setting up, I installed 14 packages into an environment that already existed in the shared temporary directory, `/tmp/claude-1000/venv` (dated 2026-12-28), and used the package cache beside it. Nothing there was replaced or removed. The results above come from a separate environment in this leaf's working directory.

<!-- pdca:leaf-complete -->
