# Build notes: issue 231, no ellipsis on a line without a description

Built on the worktree's HEAD `e403e34` (`pdca-integrate: issue_230`), not the `57a9443`
the brief's line numbers come from. Line numbers below are after the patch.

## What this iteration changes

The carry-forward asked for the T2 point: is the renderer's framing in the threat model?
It is now, in `.oss-scanner/threat_model.md:722-724`: only a description is cut or marked
as cut, and a line without one, every posting line included, ends with its account. That
file's own rule is that "each change that lands code updates this file to describe the
code". No input, trust boundary or limit moves, so chapter 14 is not touched.

The rest is iteration 1's change. No finding rejected it, so I kept the code, tests and
other documents as they were and ran all the checks again.

## The change

- `src/autobook/pipeline/review_file.py:663`: `_fitted()` returns the right-stripped line
  when the description is empty or white space only, whatever its length. Otherwise it cuts
  as before. The docstring (`:658-660`) says so. The comment above `MAX_FILE_BYTES` is
  still true, so it is unchanged.
- `docs/design/specs/review-file/v1.md`: R7 no longer points at question 37 (`:1388`); the
  case range is "C300 to C347" (`:1891`); new case C347, with only its candidate parts
  marked *(renderer)* (`:2565`); introduction "Questions 38 to 43" (`:2852`); question 37
  closed, its number not reused (`:2857-2858`).
- `docs/design/architecture/05-building-block-view.md:1830`: "(38 to 43)".
- `tests/test_decide.py:1628-1717`: one helper and three tests (five cases).

#230 has landed (question 50 was already out of both lists), so per the brief's ordering
note only 37 is taken out.

## Why the fix is in `_fitted`

It is the only place that adds the mark, and every line with columns goes through it, so
one condition restores the invariant for posting, row and candidate lines.

Ruled out:
- Skipping `_fitted` for posting lines in `_layout`: about the same size (one branch on
  `status == ">"`), but it still marks row and candidate lines that have no description
  (criterion 3).
- Letting the parser ignore a trailing `…`: the brief keeps the parser strict.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`, run on this patch, reverted
  the production hunks: 5 of 112 failed, exactly the five new cases. With the fix all 112
  passed.
- **(b) Production path?** Yes. The split test and the row-line halves run the real
  `autobook review-file` and `decide`. The candidate parts run the real renderer, recorder
  and parser, because the command shows no candidate line yet (#299).
- **(c) Fixture includes the fault?** Yes. The ledger opens a 4200-character account, the
  tests assert that the line is over 4096 bytes, and the blank texts are `""`, three spaces
  and U+00A0 U+3000.

Criterion 4: the existing `test_a_long_description_round_trips` and
`test_a_review_too_large_to_read_back_is_not_written` are green. The new split test also
asserts that the row line, which has a description but no room for it, still ends in `…`.
The refusal over 8192 bytes a line has no test of its own; iteration 1 probed it by hand
(9000-character account: exit 2, no output, store unchanged) and that code is the same.
I did not repeat the probe.

## Checks run on this patch

- `./engine/nox.sh gate`: all sessions pass, 4424 tests passed. My first run failed in
  types, test and licences only because the sandbox blocked PyPI; with PyPI allowed the
  unchanged tree passed.
- `check-threat-model-touch.sh`: now passes (it was unverifiable in iteration 1).
- Commit hooks: the target has only a secret guard. I did not run `pre-commit` itself;
  `gitleaks stdin` over the diff found nothing.
- C4-verify used `PDCA_DEPS_STAMP` pointed at a copy of the stamp in `$TMPDIR`, because
  the instance `.venv` is read-only to Do.

## For sign-off

- C347 is the next free case ID on this base. Another planned bundle that edits `v1.md`
  could claim it too; whichever lands second renumbers.
- The threat model already said that `review-file` "writes no file its own parser refuses".
  Open questions 39 and 40 still name two exceptions. The brief puts them out of scope, so
  I left that sentence as it was.
