# Adversarial review — issue 342, iteration 4

**Result:** I could not refute the fix against the brief. One behaviour needs a human decision. One further deviation cannot be reached today and is only noted.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/decide.py:371` (`_regular_now`), `docs/design/specs/review-file/v1.md:1212`: G5 also refuses a correct second payment whose offered entry belongs to **another row**.
  - **Case (run):** two bank lines of -10,00 EUR and one hand-written entry H, which the review shows under both rows with `fx_offered` `true`. The user saves one file with `m` on H for the first row and `a` on the second. `decide --check` accepts it. The other account's `open` directive then goes back to EUR alone, and the same file exits 5: "cannot book the line beside it: take a new review".
  - It also exits 5 after the first row's `m` has been recorded on its own, so H is already claimed. The pre-fix code accepts both.
  - Nothing is double-booked here: H is the first row's line. The renderer already reasons this way (`_booked_beside` in `review_file.py`: an entry another row claims "is that row's line, so this one is a second payment"). R4's reason for G5, that such an entry "is now a match like any other" for the row, does not hold in this case.
  - The brief's literal rule ("every `a` … where all of this holds") does ask for the refusal, and it is recoverable: with the first row recorded, a new review lists the second row and its `a` is accepted. The refused file's other decisions have to be saved again.
  - **To decide:** accept this price, or exempt an entry that another row claims, in staging or in the same file. No case in `v1` and no test covers it either way.

- Note, no action needed for this diff — `src/autobook/pipeline/review_parser.py:538`: the fixed clearing account is compared with `_shown_account` only, not with `_left_as_shown`. `v1:2235` says the parser MUST also take a staged placeholder name as an older review spelled it.
  - With a clearing account named `(orphaned match)` put into staging by hand, the older form exits 0 before the patch and 5 after it.
  - It cannot happen today: no clearing account can be configured before #127 (`v1:3582`), so no such older review exists.

## Refutation attempts that failed

- **Red→green evidence.** I re-ran it in my own environment (Python 3.13). With the base `src/`, 37 of 257 tests fail and 220 pass, the same counts as `gate-logs/C4-verify.log`. With the patch, `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` all pass (368). The failures are assertion failures, not import errors, and each of the four behaviours has red tests. Behaviours 2, 3 and 4 run through the commands. Behaviour 1 has one test through the commands (C324), and the rest give the chart to the production parser.
- **Weak tests.** I tried 18 single-line mutants of the changed code, and each one fails at least one test. They covered G5's fingerprint, status, kept-edit and gate conditions, G3's exception, parts shown alike, the `not block.postings` condition, the older placeholder form, the limit at one more and one less, and the comment wording.
- **Iteration 3's findings.** The ledger is searched for G5 only where the `a` would create the row (`decide.py:340`), and tests hold this over a ledger that cannot be searched. The posting-number rule (C373), "one such entry is enough" (C233) and the `not block.postings` condition (C374) now have tests; removing the last one fails C374.
- **The advice in the message.** For a `skipped` row that holds no match, which the tests do not follow, `autobook propose` and a new review do list the row again. `Store.return_skipped` returns every skipped row.
- **Withdrawn questions.** No text in `docs`, `src`, `tests` or the threat model still points to question 38, 39, 40 or 57, or to G3's old third condition.

Not re-run: the full `nox -s gate`. I read only the end of its log, which shows success.

<!-- pdca:leaf-complete -->
