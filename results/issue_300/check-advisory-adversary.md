# Adversarial review: entry-format v1 (iteration 5)

**No NEEDS-HUMAN findings.** I tried to refute the evidence, the byte rules and the
iteration-4 corrections, and could not. `v1.md` below is
`docs/design/specs/entry-format/v1.md`.

## Evidence

- **The docs gate red is not a defect of the patch.** `gate-logs/C4-ci.log` shows three
  broken links (`docs/design/README.md:29`,
  `docs/design/architecture/05-building-block-view.md:2276`,
  `docs/design/specs/README.md:21`), all to the new `v1.md`. `docs_links.py` only knows
  tracked files (`.github/docs-check/docs_links.py`, `main`, `git ls-files`), and the
  harness leaves the new file untracked. In a scratch copy with the file added to the
  index: "200 relative links in 45 Markdown files, 0 broken", and `lint_docs` OK. The
  other sessions in the log succeeded. This is the harness fault already ruled on in the
  iteration-4 carry-forward. I did not rerun the full `nox -s gate`.
- **Criterion 3b reproduced independently.** I wrote my own renderer from R1 to R10
  (`v1.md:86-306`). Its bytes equal the expected text for H1, H2, E1 to E11 and A1 to A7.
  My line-1 reader and rewriter agree with H3 and H4, and taking out the span gives S1
  and S2.
- **Criterion 3 reproduced with Beancount 3.2.3.** Through a main file with renamed roots
  and an `include`, E1 to E11 each load without an error, with exactly the stated date,
  flag, payee, narration, metadata, accounts, amounts and currencies. The files of A1 to
  A7, S1, S2 and H4 load without an error, as do the two H3 files built from H. I did
  not load H2 with a main file that uses the default roots.

## Attempts on the fix

- **R5, escapes** (`v1.md:165-195`): tried every C0 and C1 control, U+007F, U+2028,
  U+2029, U+FEFF, U+FFFF and an astral character, a narration of 200,000 characters and
  one of 100 line breaks. The control and special characters round-trip exactly, and the
  two long texts load without an error. A backslash before `x`, `0`, `"` or `\` gives
  that character, and only one before a raw LF is an error, as stated.
- **R9, the corrected span** (`v1.md:259-274`): an indented metadata line below the last
  posting is read as metadata of that posting. Left behind alone or after a blank line it
  is a load error, and directly under another entry it joins that entry. All three
  statements in the text hold.
- **R10** (`v1.md:276-303`): the four file endings, a line of spaces only, a batch of two,
  and an undo in the middle or at the end of the file agree with the table. The sentence
  about appending after an undo is now limited to an entry at the end of the file.
- **E11, the corrected sentence** (`v1.md:632-637`): agrees with 0005 §12
  (`docs/design/proposals/draft/0005-beancount-ledger.md:3007`),
  `src/autobook/pipeline/review_parser.py:528-540` and
  `src/autobook/pipeline/rules.py:778-787`: a part is never zero, while a 0.00 line may be
  split into parts of opposite sign.
- **Open question 8, `bean-format`** (`v1.md:784-798`): measured over the control
  characters, it fails on exactly U+000B, U+001C to U+001E, U+0085, U+2028 and U+2029.
  The list is complete.
- **Contradictions with 0005 §10.1, §10.2, §10.5, §11.1 and §11.3**: found none. #106 and
  #107 are listed as not decided, and no rule decides them.
- **The two extra files**: both edits only replace the statement that the specification
  does not exist yet, as the human allowed.

## The verdict

- `C4-verify` is "unverifiable" because the patch ships no test. The brief expects that
  for a docs-only change, so it is neither support nor a refutation.
- What stays open is recorded and settled for this draft: raw control characters (open
  question 8) and undo of an edited entry (#39). I do not raise them again.

<!-- pdca:leaf-complete -->
