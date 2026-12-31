## Summary
**User impact:** Anyone who builds or changes something that writes or reads the
review file has no specification to say what a valid file is. The rules for its
text, its layout and what gets refused are only described, as built, in the
architecture document.

This PR writes those rules into the review-file specification. It changes
documentation only, and the specification stays draft and unstable.

Reported in [#196](https://github.com/Ralphovi/autobook/issues/196).

## Motivation
The program that writes the review file and the one that reads your decisions
back are tested against each other, not against one written contract. The
specification cannot become stable while half of the format is outside it.

## What to look at
- `docs/design/specs/review-file/v1.md`: the new requirements R7 to R13, the
  example E7, and the new open questions 37 to 50. The open questions list where
  today's code differs from the text, and what is not decided yet. They are the
  quickest way to see what a reader of this draft can rely on.
- To try it: compare example E7 with a review file of your own, then check a
  rule. For instance, save the file with a tab or with Windows line endings: it
  is refused (R7).

## Root cause
The specification was started with the review decisions only (R1 to R6) and left
the base grammar to later work. The renderer and the parser then settled that
grammar, and it was recorded only as a description in chapter 5.

## Fix
- **Specification:** adds R7 (framing and encoding), R8 (header), R9 (line
  identity), R10 (columns and layout), R11 (echoed text), R12 (annotation lines)
  and R13 (errors), with conformance cases C300 to C346 and example E7. Title,
  motivation, scope, conventions and versioning now cover the whole file.
- **Chapter 5:** its copy of these rules is replaced by a pointer. What it says
  about how the code is built stays.
- **Specs index:** the link is renamed to "Review file".
- R12 specifies the document hint as decided on the issue. The code does not
  write that form yet (#41), and its open details are questions 44 to 49.

Three gaps in the new text are known and left for a follow-up:

- R13, step 6 (duplicate matches) should also cover held matches that are decoded
  on rows marked `?` or omitted, which the parser includes.
- C344 should be marked as a renderer fixture: through the `review-file` command,
  the edit of the clearing account is accepted at `?`.
- C342 should say that the *parser* accepts a user-written split; `decide` still
  refuses any file with a candidate line.

## Verification
- **Claim:** the specification defines the whole file.
  **Checked:** `docs/design/specs/review-file/v1.md:1330-1824` holds R7 to R13,
  each ending with an observable input and outcome.
- **Claim:** chapter 5 no longer restates the grammar.
  **Checked:** `docs/design/architecture/05-building-block-view.md:1432-1438` is
  the pointer. `docs/design/specs/README.md:20` has the new link text.
- **Claim:** what R1 to R6 decide is unchanged.
  **Checked:** the text of R1 to R6, examples E1 to E6 and every earlier
  conformance case is identical to the base.
- **Claim:** the text matches the code, apart from the open questions and the
  gaps above.
  **Checked:** E7 reproduces character for character from the renderer
  (`v1.md:2255`). Many of the new cases, not all, were run through the real
  renderer and parser. Not every case has an automated test.
- **Test:** no regression test applies to a documentation change. Before it, the
  specification had none of the R7 to R13 headings and chapter 5 held its own
  copy of the rules. `nox -s gate` passed on a second run; the first had one
  failure in `tests/test_review_file.py`, which this PR does not touch.

Fixes #196
