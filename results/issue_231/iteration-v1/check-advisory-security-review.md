**Attacker-reachable inputs this diff touches:** echoed counterparty text (a statement line's `NAME`, a candidate entry's narration), as it reaches `_fitted()` in the renderer of the review file (threat model, *Where untrusted input enters*, items 1 and 5).

**No findings.** There is nothing for a human to adjudicate from the security lens.

What was checked:

- **Forged or shifted rows, `src/autobook/pipeline/review_file.py:654-667`.** The counterparty controls `text` only; `columns` holds staged facts and accounts. The new early return applies when `text` is empty or only white space. It returns the right-stripped columns, so it adds nothing a counterparty wrote. Line feeds, control, bidi and separator characters are still replaced before this point by `_shown()`.
- **Parser agreement, `src/autobook/pipeline/review_parser.py:72` and `:299`.** The parser splits on the ASCII space only, while the renderer strips all Unicode white space. A name of only U+00A0 or U+3000 could have left a stray token through that difference. It does not, because `text.strip()` and the line's `rstrip()` remove the same characters.
- **Comparison with the old code.** I ran 20,000 random synthetic inputs through the patched `_fitted()` and a copy of the old version, varying account width, padding, and ASCII, multi-byte and blank text. With a description present, the output was byte-identical. With none, the parser's tokens were exactly the original columns. In every case the columns before the description were unchanged.
- **Size limits and resource use.** Lines without a description may now pass 4096 bytes without a mark, as they already could with one. `write_review_file` still refuses any line over `MAX_LINE_BYTES` or a file over `MAX_FILE_BYTES`, before anything is recorded (`review_file.py:770-774`).
- **What is approved against what is shown.** No amount, account or status is shortened or changed. The parser stays strict at five columns on a posting line. Before the fix the failure was closed (`decide` exited 5), so the fix unblocks a review and does not relax a check.
- **Privacy.** There is no new log, error text, model request or stored value. The test data is synthetic.
- **Test coverage, `tests/test_decide.py:1637-1715`.** The new tests cover the split and candidate posting lines, and blank names and narrations including non-ASCII white space. The existing tests for a forged memo (`:1593`) and long names (`:1611`) still cover the hostile text path. `gate-logs/C4-verify.log` shows the 5 new test cases red without the fix and green with it. I did not re-run pytest here because `beancount` is not installed; I relied on the frozen gate logs.

**On the unverifiable `T2-threat-model` row:** from this lens, `.oss-scanner/threat_model.md` needs no change. No input, trust boundary or must-hold property moves. Its text (lines 718-722) already says that only a description is cut and that `review-file` writes no file its own parser refuses; the patch brings the code closer to that.

<!-- pdca:leaf-complete -->
