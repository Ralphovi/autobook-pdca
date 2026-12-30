# Adversarial review: issue 231, no-ellipsis-on-posting-lines

**Result: attempted to refute the evidence, the fix and the verdict; could not.** No NEEDS-HUMAN finding.

## The evidence

- **Red→green reproduced independently.** In scratch copies of the target, with only `src/autobook/pipeline/review_file.py` reverted, `tests/test_decide.py` and `tests/test_review_file.py` give 5 failed, 188 passed. With the fix they give 193 passed. The 5 failures are the same ones as in `gate-logs/C4-verify.log`. I did not re-run the full suite; for that I rely on `gate-logs/C4-ci.log`.
- **The tests use the production path.** `tests/test_decide.py:1637` stages a split and goes through the `review-file` and `decide` commands. It checks the five columns, the whole account at the end, the length over 4096 bytes, exit 0 on the unchanged file, and `approved_splits` after `a`. The candidate test (`tests/test_decide.py:1672`) and the candidate half of `tests/test_decide.py:1697` call the renderer directly, as the brief requires.
- **They cannot pass by dropping `…` everywhere.** `tests/test_decide.py:1662` requires `  …` on the row line of the same file, where a description exists but has no room.

## The fix

- **Difference between old and new `_fitted`** (`src/autobook/pipeline/review_file.py:654-667`): 20,000 random inputs, with column lengths around 4096 bytes, multi-byte characters, and descriptions that were empty, blank (space, U+00A0, U+3000) or long. The output changed only where the description was empty or white space and the line was too long. The new line is then the columns without trailing white space. Every line with a real description is byte-identical to before.
- **Size boundaries, through both commands:** a split to a long account, a row without a name and a row with a 10,000-byte name in one review, with accounts of about 4040 to 8200 bytes, in one-byte and two-byte characters. Every file written (longest line 8191 bytes) was accepted by `decide` unchanged, and with `a` on all three rows each became `approved`. Every larger one was refused by `review-file` with exit 2. I found no file that is written and then refused by the five-column check at `src/autobook/pipeline/review_parser.py:322`.
- **Names made of tabs or line feeds** are not a gap: they are shown as U+FFFD before `_fitted` sees them, so they are a visible description and are still marked as cut.

## The verdict and the documents

- **Criterion 5 holds.** Question 37 is withdrawn in the form used for the others (`docs/design/specs/review-file/v1.md:2857`), R7 no longer points to it (`v1.md:1388`), and the introduction and range are updated (`v1.md:2852`, `v1.md:1891`). C347 (`v1.md:2565`) marks only the candidate parts `*(renderer)*`. No reference to question 37 as open is left in `docs`, `src`, `tests` or `.oss-scanner`. `docs/design/architecture/05-building-block-view.md:1830` says "(38 to 43)" and not "50" as the brief quotes, which is right: question 50 is already withdrawn on this base.
- **Wording only, no action needed:** the new threat-model sentence (`.oss-scanner/threat_model.md:722-724`) gives "the parser would read the ellipsis as one more column" as the reason for every line without a description. That is the reason for posting lines only; on a row or candidate line the parser ignores the `…`. The behaviour it states is correct.

<!-- pdca:leaf-complete -->
