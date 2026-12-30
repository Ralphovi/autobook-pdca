# Build notes: issue 231, no ellipsis on a line without a description

Built on the worktree's HEAD `e403e34` (`pdca-integrate: issue_230`), not the `57a9443`
the brief's line numbers come from. All line numbers below are after the patch.

## The change

- `src/autobook/pipeline/review_file.py:663-664`: `_fitted()` returns the right-stripped
  line when the description is empty or white space only, whatever its length. Otherwise it
  cuts as before.
- `src/autobook/pipeline/review_file.py:658-661`: docstring says so. The comment above
  `MAX_FILE_BYTES` (`:72-76`) is still true ("a description that would take a line over ...
  is cut short"), so it is unchanged.
- `docs/design/specs/review-file/v1.md:1388`: R7 no longer points at question 37.
- `v1.md:1891`: case range is now "C300 to C347".
- `v1.md:2565`: new case C347 (R7). Only the two candidate parts are marked *(renderer)*.
- `v1.md:2852`: introduction is now "Questions 38 to 43".
- `v1.md:2857-2858`: question 37 is closed in the "Withdrawn ...; the number is not reused" form.
- `docs/design/architecture/05-building-block-view.md:1830`: "(38 to 43)".
- `tests/test_decide.py:1628-1716`: one helper and three tests (five cases).

#230 has landed (question 50 was already out of both lists), so per the brief's ordering
note I only took 37 out.

## Why the fix is in `_fitted`

It is the only place that adds the mark, and every non-comment line goes through it, so one
condition restores the invariant for posting, row and candidate lines alike.

Ruled out:
- Skip `_fitted` for posting lines in `_layout` (`:640-652`): it would need a posting flag
  on `_Line` or a test on `status == ">"`, and would still mark row and candidate lines
  that have no description (criterion 3).
- Let the parser ignore a trailing `…` (`review_parser.py:322-323`): the brief keeps the
  parser strict.

A small consequence: a line with no description that fits 8192 bytes only without ` …` is
now written rather than refused. By the brief's note the column header passes the limit
first, so this should not be reachable.

## Refuting the test

- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` reverted the production hunks:
  5 of 112 failed (all five new cases), then 112 of 112 passed with the fix. A separate
  throwaway probe on the unfixed code also gave the user-facing symptom: `decide` exit 5,
  "review file line 6: a posting line has an ID, `>`, amount and account". After the fix the
  same probe gave exit 0.
- **(b) Production path?** Yes. The split test and the row-line halves run the real
  `autobook review-file` and `decide`. The candidate tests run the real
  `write_review_file`, `record_review` and `parse_review_file`, because the command shows no
  candidate line yet (#299).
- **(c) Fixture includes the fault?** Yes. The ledger really opens a 4200-character account,
  the posting line really is over 4096 bytes (asserted), and the blank names are `""`, three
  spaces and U+00A0 U+3000.

Criterion 4: description cutting is covered by the existing
`test_a_long_description_round_trips`. The new split test also asserts that the row line,
with a description and no room for it, still ends in `…` (the C334 behaviour). For the
8192-byte refusal I ran a throwaway probe (9000-character account, and 9000-character rule
ID): exit 2, no output, store unchanged, in both.

## Checks run

- `./engine/nox.sh gate` on the worktree: all sessions pass (fmt, lint, types, 4179 tests,
  licences, typos, docs). The first run failed `fmt` on one wrapped call in the new test;
  I ran ruff format and re-ran the gate and C4-verify.
- The target's pre-commit hooks are a secret guard only. I did not run `pre-commit` itself;
  `gitleaks stdin` over the four changed files found nothing.
- C4-verify needed `PDCA_DEPS_STAMP` pointed at a copy of the stamp in `$TMPDIR`, because
  the instance `.venv` is read-only to Do. Dependencies are unchanged, so the sync was a no-op.

## For sign-off

C347 is the next free case ID on this base. Other planned bundles that edit `v1.md` (see the
brief's `Conflicts with`) could claim the same number; whichever lands second should renumber.
