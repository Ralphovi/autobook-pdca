# Plan review: issue 231 / no-ellipsis-on-posting-lines

**Attempted to fault the root cause, criterion and scope; could not.** One small gap in criterion 5 is worth the revision pass. It does not block Do.

## Finding

- NEEDS-HUMAN — **Criterion 5 leaves out the `*(renderer)*` mark that the new case needs.** The brief asks for one new case under R7 "for criteria 1 to 3", but criterion 2 can only be reached by calling the renderer directly. The specification says that "each case from C300 on, or part of one, marked *(renderer)*" is a renderer fixture, and that `review-file` "cannot stand in for the renderer there today", because it shows "no candidate line" (`v1.md:1876-1884`). The candidate-line half of criterion 3 has the same limit. Without the mark, the case claims a result that the command cannot produce. Suggested revision: criterion 5 says that the candidate parts of the new case are marked `*(renderer)*`, as C342 is (`v1.md:2541`). The split and the row line stay unmarked, since the command does write them.

## What was tried, and held

Measured on a temporary copy of the target at `57a9443`, with the helpers of `tests/test_decide.py`. "Trial fix" means dropping the `…` where the description is empty or blank.

- **Root cause.** `_fitted()` (`review_file.py:631-642`) adds `…` without looking at whether `text` is empty, and `_posting_lines` (`:599-603`) never passes a text. The parser requires exactly five tokens (`review_parser.py:299-301`). This is the cause that the issue names. The thread has no comments, so none was ignored.
- **Red leg, criterion 1.** With a 4200-character account, the posting line is 4243 bytes with six columns, and `decide` exits 5 on the unchanged file. At 4058 characters the line is exactly 4096 bytes and `decide` exits 0; at 4059 it exits 5. The brief's numbers are right.
- **Green leg, criterion 1.** With the trial fix, the line has five columns and is 4238 bytes. `decide` exits 0 as written and with `a`, the row is `approved`, and `approved_splits` equals the proposed parts.
- **Criterion 2.** On the base the parser refuses the candidate's posting line. With the trial fix `_parse` gives `keep`. `world.decide` still exits 5 ("decisions on candidate lines cannot be recorded yet"), as the notes for Do say.
- **Criterion 3.** Empty and blank names both end in `  …` on the base, and `decide` accepts both files. The brief is right to assert on the line and not on the exit code. The candidate line without a description was not run separately; it goes through the same function.
- **Scope.** The issue names only posting lines, and the brief adds row and candidate lines without a description. This is not a hidden second change: it is the same branch of the same function, and open question 37 covers any line "that has no description" (`v1.md:2835-2836`).
- **Document passages.** The cited passages of `v1.md` and `05-building-block-view.md:1572` read as quoted. A search of `docs/` found no other pointer to question 37. The last case ID in use is C346, so C347 is free.

## Not checked

- The state of the `Conflicts with` bundles and of #197, and the claims about open pull requests: there is no `dependency-state.json`, and the tracker was not queried. The brief declares no prerequisite.
- `nox -s gate` was not run.

<!-- pdca:leaf-complete -->
