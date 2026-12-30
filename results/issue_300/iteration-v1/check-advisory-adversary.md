# Adversarial review: issue 300, entry-format v1

**Result: not refuted.** The byte contract held against every attack below. One sentence in R10 is false. The red gate comes from the new file being untracked, not from its content, but it leaves the brief's criterion 5 unproven.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/entry-format/v1.md:284` (low severity). R10 says that after an undo "An entry appended after that finds the blank line and adds none." That holds only if the undone entry was the last thing in the file. Failing case: take the file of vector A7 (E1, then E2) and undo E1 only. The file still ends with E2's last posting line, so R10's own table gives the separator LF, not nothing. The table is right and the vectors are unaffected. Fix: limit the sentence to an undone entry that stood at the end of the file.
- NEEDS-HUMAN [human] — `docs/design/specs/README.md:21`: gate C4-ci is red, and the cause is the harness state, not the document. `docs_links.py` counts a link as good only if `git ls-files` lists its target, and `entry-format/v1.md` is untracked in the gate's worktree. Both attempts in `gate-logs/C4-ci.log:150` and `:303` show this one broken link and nothing else. With the file added to a private copy of the index (`git add`, and also `git add -N`), the same checker reports 197 links, 0 broken. `nox -s gate` has still not passed for this patch, so criterion 5 is unmet on the frozen evidence. The `docs` session also stopped before `adr_index.py`, which that log therefore never covers; I ran it separately and it reports 0 problems. A gate re-run with the file tracked settles this. Another build round on the document would not.
- NEEDS-HUMAN [human] — `docs/design/specs/entry-format/v1.md:182` and open question 8 at `:702`: confirm that raw control and bidi characters may be booked. The review file shows U+FFFD for each of them (`src/autobook/pipeline/review_file.py:81`, `:453`), so the user approves a line that differs from the text R5 then writes to the ledger. Question 8 lists the alternatives and the U+0000 drawback, but does not say that the approved text and the booked text differ. The brief asked for this to be listed as a choice to confirm, so it is a decision for sign-off and not a builder error.

## Attempted and could not refute

- **Vectors against rules (criterion 3b).** I wrote my own renderer from R1 to R10. It gives the exact stated bytes for H1, H2 and E1 to E10, and the exact `appended` bytes for A1 to A7. I checked H3 and H4 by reading only.
- **Vectors against Beancount (criterion 3).** Each of E1 to E10 was put after H1 and loaded through the project's reader (`src/autobook/book/reader.py`) on Beancount 3.2.3: no load errors, and date, flag, payee, narration, accounts, amounts and currencies equal the input. The metadata was printed and read by eye, and matches. The files of A1 to A7 also load without errors.
- **Escaping (R5).** These narrations load back character for character: all C0 and C1 controls, every BMP character except surrogates, a sample of the astral planes, a leading U+FEFF, a trailing backslash, and 200,000 characters. So do texts with 70 and 200 line breaks.
- **File endings (R10).** Files ending in a lone CR, or in a comment followed by a lone CR, still load without errors after an append.
- **Proposal 0005.** I found no contradiction with §10.1, §10.2, §10.5, §11.1 or §11.3. Leaving the separator in place matches the undo read-back, which expects the previous content "with exactly the removed spans taken out". Issues #106 and #107 stay undecided.
- **Red to green.** The patch ships no test, so C4-verify's "unverifiable" is what the brief predicted. The base has no `entry-format/v1.md`. `build-notes.md` was withheld, so I cannot say whether the builder's own criterion 3 and 3b records are complete; the results above are independent of them.

<!-- pdca:leaf-complete -->
