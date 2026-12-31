# Adversarial review: issue 196, review-file-spec-base-grammar

One low-severity refutation held, in text added this round. The four sign-off items are otherwise done, and I could not break the rest of R7 to R13. Paths are in the target tree; `v1.md` is `docs/design/specs/review-file/v1.md`.

## Findings

- NEEDS-HUMAN [impl] — **Low.** `docs/design/specs/review-file/v1.md:2537` (C342) gives an outcome that `decide` as built does not produce, and *Open questions* does not record the difference.
  - **What the spec says:** the last two variants (offer `full`, a candidate line, `a` and `-`, a split the user wrote) are "accepted: a create of the split" and, for the possible FX leg, "as built, accepted too". `v1.md:1857-1858` says `decide` is what reads such a saved file.
  - **Failing case:** I rendered such a row, once with `trade_queued` and once with `fx_ground`, recorded the review, typed the split and ran the real `autobook decide`. Both exit 5 with "decisions on candidate lines cannot be recorded yet" (`src/autobook/pipeline/decide.py:638-646`). Only `parse_review_file` accepts them.
  - **Why it matters:** success criterion 3 wants each statement to be what the code does or an open question. Question 41 covers only what `review-file` cannot write. Question 50 (`v1.md:2981`) says "the parser as built", which is right. Only ch.5 records the `decide` refusal (`docs/design/architecture/05-building-block-view.md:1522`).
  - **Fix (wording only):** in C342 say that the *parser* accepts both, and add one sentence, there or in an open question, that `decide` as built still refuses every file with a candidate line.
- NEEDS-HUMAN [human] — **Criterion 7 is not evidenced for this iteration; verdict provisional.** `check-gates.json` has no row for the four `results/issue_*` validators, and neither the scripts nor the pin input are in my inputs. The sign-off note that they exit 0 is about iteration 5. As a partial substitute, I compared base and patch: the text of R1 to R6, examples E1 to E6 and every case row below C300 are identical (`docs/design/specs/review-file/v1.md:176`, `:1863`, `:2293`). Rerun the four commands on this tree, or accept that comparison.

## Notes, no action required

- `docs/design/specs/review-file/v1.md:1591-1593` (R11) still says without exception that the parser "never reads" the description. R10 (`:1524-1533`) and question 42 now name the exception, where the user deletes the account. R11's sentence is about a file as written, so I do not count it as a contradiction. A pointer to R10 would close the gap if the file is edited anyway.
- The `C4-ci` pass is flaky: attempt 1 failed on `tests/test_review_file.py:1057`. The captured standard error held a traceback from an HTTP server thread on 127.0.0.1. `tests/test_paperless.py:107-119` starts such servers, so a leak from there is the likely cause. The patch changes documentation only and cannot cause it.

## Attempted to refute, could not

- **Red to green.** The greps of criteria 1, 5 and 6 print 7, 0 and 0 on the patched tree. The front matter is still `draft` and `unstable`. `lint_docs` and `docs_links` pass. `C4-verify` exits 77 because the patch ships no test, as the brief expects.
- **E7** (`v1.md:2255`). `write_review_file` reproduces the example character by character from the described rows.
- **The cases, run through the production renderer and parser.** These gave the stated outcome, with the stated line where the case names one:
  - all of C300, C307 to C309, C316 to C318, C332, C334, C336, C338 to C340 and C343 to C346;
  - the main variants of C301, C302, C304 (not the unrecorded review), C305, C312, C313, C315, C321, C323, C326, C335 and C341, and the four refusals of C342.
- **Sign-off item 1** (C345, `v1.md:2540`). The clause that required booking to the description's first word is gone, and R10 points to question 42. The parser still does it, as question 42 says.
- **Sign-off item 2** (applied rows, `v1.md:1644`). With the real `decide` and the booked account removed from the ledger, the retry on an `applied` row exits 0. The same file on a `pending` row exits 5.
- **Sign-off item 3** (renderer fixtures, `v1.md:1853`). E7 and the cases that need gate results, candidates, a pause or a no-create row carry the label. I found no unlabelled case that the command cannot stand in for.
- **Sign-off item 4** (question 50, `v1.md:2981`). The renderer gives a possible FX leg `full` with a candidate and `no_chosen_match` without one, and the parser accepts the split under both, as the question says.

Not run: C303, C306, C310, C311, C314, C319, C320, C322, C324, C325, C327, C328, C330, C331, C333 and C337 as written. C329 applies only from D3 on. Of `tests/test_review_file.py`, `tests/test_decide.py`, `tests/test_review_file_privacy.py` and `tests/test_review_loop.py`, 271 tests pass here and one fails, only because `numpy` is missing from my scratch environment.

<!-- pdca:leaf-complete -->
