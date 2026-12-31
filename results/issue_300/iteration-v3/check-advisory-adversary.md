# Adversarial review: entry-format v1 (round 3)

**Result: not refuted.** I found no input that breaks the specification, and no implementation defect to send back to Do. One item needs a human: the gating row is red for a reason the patch cannot fix.

## For the human

- NEEDS-HUMAN [human] — The gating `C4-ci` failure comes from how the gate is run, not from the patch, so another rebuild will not clear it. The only failing step is `docs/design/specs/README.md:21: broken link: entry-format/v1.md` (`gate-logs/C4-ci.log`, both attempts). `.github/docs-check/docs_links.py:291` takes its file list from `git ls-files`, and the gate runs with the new file still untracked. I added the two files to a private index and ran the same script on the same bytes: `198 relative links in 45 Markdown files, 0 broken`, exit 0. `docs/tools/lint_docs.py` is OK too. Every other session in the frozen log passed, with 3196 tests. Rounds 1 and 2 were sent back at least partly for this same red. Decide whether to accept on this evidence, or have the harness stage new files (`git add -N` is enough) and re-run the gate. `check-gates.json` "overall: fail" is therefore not evidence against the document.

## Attempts to refute that failed

- **Criterion 3b, the bytes follow the rules** (`docs/design/specs/entry-format/v1.md:84-295`). I wrote my own renderer from the *Requirements* section, without the builder's notes. It matched every vector byte for byte: H1, H2, H3 (all five cases), H4, E1 to E11 and A1 to A7.
- **Criterion 3, valid Beancount** (`v1.md:313-317`). With Beancount 3.2.3 I loaded every E vector after H1, and every H and A file before and after appending, both alone and through an `include`. There was no load error, apart from the missing `open` directives expected when a file is loaded alone. Date, flag, payee, narration, metadata, accounts, amounts and currencies all equalled the input. The project's own reader also loaded E1 to E11, H1, H2 and a CR LF file with no error, and `owned_file_problems` (`src/autobook/book/reader.py:707`) reported nothing.
- **Escaping** (`v1.md:163-190`). I looked for a character that R5 loses or changes. Each code point below U+3000 was tried alone, between letters, and doubled before a final backslash, in payee, narration and URL. All other scalar values were tried in blocks as narration and URL, along with texts of up to 2 million characters. Every one came back unchanged. The claim that a backslash before any other character gives that character also held for the five I tried.
- **Amounts** (`v1.md:225-236`). Tried 1, 99, 100 and ±2^63 cents, with signs. All loaded exactly.
- **Separator and undo** (`v1.md:267-292`). I checked by reasoning a file ending in a bare CR, bytes after the undone entry, and undoing E1 alone in A7, which was round 1's failing case. The rewritten paragraph now agrees with the table in each.
- **The `bean-format` claim** (`v1.md:731-733`). I ran it over U+0000 to U+00FF plus U+2028, U+2029, U+202E and U+FEFF. It fails on exactly the characters listed.
- **Round 1's zero-part finding** (`v1.md:588-625`). Fixed: E10 now has non-zero parts, and zero appears only in the two-posting E11. That agrees with 0005 §12, where split parts are non-zero.
- **Contradictions with 0005** §10.1, §10.2, §11.1 and §11.3. None found. #106 and #107 are left undecided as the brief asks, and all section anchors resolve. `git status` shows only the two expected files.

## Limits of this check

- This is a new document, so there is no red→green test. Red on the base is only that the file does not exist, and `C4-verify` is UNVERIFIABLE, as the brief expects.
- I did not re-run the full `nox -s gate`. I re-ran its two docs scripts and rely on the frozen log for the rest.
- Open question 8 (`v1.md:725-733`) is a real choice to confirm at sign-off: control characters, U+0000 included, go into the ledger unescaped, while the review file shows U+FFFD in their place. The document says so itself, so I do not count it as a defect.

<!-- pdca:leaf-complete -->
