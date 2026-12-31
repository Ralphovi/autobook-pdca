# Brief — issue 231 / no-ellipsis-on-posting-lines

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file.
> Line numbers are those of `origin/main` at `57a9443`; the quoted text is the anchor where
> one has moved. `v1.md` means `docs/design/specs/review-file/v1.md`, `ch.5` means
> `docs/design/architecture/05-building-block-view.md`.

- **Slug:** no-ellipsis-on-posting-lines
- **Defect:** `autobook review-file` can write a file that `autobook decide` refuses unchanged. `_fitted()` (`src/autobook/pipeline/review_file.py:631-642`) ends every line over 4096 bytes with `…`, also a line that has no description to cut. A posting line never has one (`:599-603`), so it gets a sixth column where the parser takes exactly five (`src/autobook/pipeline/review_parser.py:299-301`). The review is written and recorded, and then `decide` exits 5 with "a posting line has an ID, `>`, amount and account". Nothing in that review can be decided until the user removes the `…` by hand. The specification already forbids the mark: "Only a description is cut: never a column, never a posting line and never a comment" (`v1.md:1379-1380`), and its open question 37 (`v1.md:2835-2838`) names this issue as the fix.
- **Success criterion:** `…` is added only to a line whose description was cut:
  1. **A proposed split, through the commands.** A staged split has one part to an account of 4200 characters that the ledger opens. In what `review-file` writes, that part's posting line has exactly five columns, ends with the whole account, and is longer than 4096 bytes. `decide` on the file as written exits 0. With `a` on the row, `decide` exits 0 and the row is `approved`, with the proposed parts as its `approved_splits`.
  2. **A candidate's posting lines, through the renderer.** A candidate line shown as `(split)` has a posting to such an account. Its posting line also has five columns and no `…`, and the parser reads the file as written (`_parse`, decision `keep`).
  3. **A row line and a candidate line without a description** (an empty name, an empty narration, or one of white space only), longer than 4096 bytes because of the account: the line ends with the account, with no `…` and no white space after it (`v1.md:1516-1518`).
  4. **What stays as it is.** A description is still cut to 4096 bytes and ends with `…`. Where the columns leave it no room, `…` still stands alone in its place (`v1.md:1376-1380`, C334). A review over the 8192-byte limit is still refused with exit 2 and nothing recorded.
  5. **The documents say what is now true.** In `v1.md`, open question 37 is closed in the form the withdrawn ones have (`v1.md:2707-2709`): it says that #231 brought the renderer to R7 and that the number is not reused. R7 no longer points at it (`:1380`), and the introduction to those questions no longer counts it (`:2830`, "Questions 37 to 43 and 50"). ch.5 no longer lists it (`:1572`, "(37 to 43, 50)"). *Cases* has a new case under R7 for criteria 1 to 3, with the next free ID, and the range at `v1.md:1871` ("C300 to C346") includes it. In that case the parts about a candidate (criterion 2, and the candidate line of criterion 3) are marked `*(renderer)*`, as C342 is (`v1.md:2541`), because the command `review-file` shows no candidate line today (`v1.md:1876-1884`). The split of criterion 1 and the row line of criterion 3 are not marked: the command writes both.
- **Falsifiability:** Red on the base, on the host, with plain pytest and no service. Measured at Plan on `57a9443` with the helpers of `tests/test_decide.py`: a split part to a 4200-character account gives a posting line of 4243 bytes, six columns, ending in `  …`, and `decide` on the unchanged file exits 5 at that line. The candidate posting line fails in the parser in the same way. A row with an empty or blank name and a 4200-character account ends in `  …`; that file is accepted, so criterion 3 must be asserted on the line itself, not on the exit code. In that ledger the longest account that works is 4058 characters (a line of exactly 4096 bytes): with it `decide` exits 0 and `a` is approved, so the green leg is reachable. Criterion 4 is green before and after. Criterion 5 is checked by reading.
- **Invariant to restore:** Shortening long text never changes the number of columns of a line: only a description is cut or marked as cut, on every kind of line (`v1.md:1368-1380`, R7). The other files the parser refuses unchanged (open questions 39 and 40) are not part of this.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 127, 128, 230, 292, 293, 294, 299, 303
- **Ordering note:** No prerequisite. The conflicts are planned bundles, not built yet, that edit `review_file.py`, `tests/test_decide.py` or `v1.md`; #230 edits the same "37 to 43, 50" in ch.5 and closes question 50. #197 freezes `v1.md` and already declares `Depends on` 231. If #230 has landed first, keep its change and take out 37 only.
- **Surfaces:** data
- **Difficulty:** low
- **Scope:** where `review-file` marks a line as cut short, and the passages of the documents that record the gap. / out of scope: the parser (it stays strict: five columns on a posting line); the values 4096 and 8192, and what is refused over them; the length of comment lines; open questions 38 to 50; what `decide` does with a decision on a candidate line (it refuses to record one today, #299); the golden file, which does not change.
- **Repro instruction:** With `World` in `tests/test_decide.py`: add `2020-01-01 open Expenses:LLL…` (4200 characters in all) to the ledger; stage a row with `amount=-8900`, `disposition="create_split"`, `method="rule"`, a `rule_id`, and `proposed_splits` in the form of `SPLITS` (`:369`) with one of its two parts to that account; then `world.decide(world.review())`. It returns 5. `_stage_split` (`:377`) sets `proposed_splits` itself, so call `world.stage` directly.
- **External dependencies:** none
- **Test file:** tests/test_decide.py (append beside `test_a_long_description_round_trips`; C4-verify reverts only the production hunks, so an appended test earns its red)
- **Citations expected:** Do must cite `path:line` on the target branch for every change.
- **Prior-art check (triage cycles):** Searched by path. `_fitted` came with PR #225 (`ad9e808`) and has not changed since. No open pull request exists, and no merged or closed one fixes this. No existing test covers a long line without a description.
- **Disposition hint:** likely-fix

## Notes for Do

- For criteria 2 and 3, `World.record` with `_typed_row` and `_candidate` renders typed rows and records the review; for the split candidate pass `amount=None, currency=None, account=None` and `postings=`. Use `_parse(world, text, _facts(world, text, _coa(long)))` there, not `world.decide`, which refuses every review with candidate lines today.
- Do not test for a posting line of exactly 8192 bytes. The column header in line 2 is padded to the widest account and ends in `description`, so it passes the limit before any posting line does.
- A description of white space only counts as none: R10 drops white space at the end of a line (`v1.md:1516-1518`), and a short line with such a name is already written that way.
- The comment above `MAX_FILE_BYTES` (`review_file.py:68-73`) and the docstring of `_fitted` have to stay true.
- All test data is synthetic. `nox -s gate` (C4-ci) must pass, spelling and docs lint included.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

Plan-review response: the finding is accepted. Criterion 5 now says which parts of the new case carry `*(renderer)*`. Nothing else changed.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide whether to document the restored framing behavior in the threat model — the current model already describes description truncation, dangerous-character substitution and the hard limits that govern this output (`.oss-scanner/threat_model.md:714`, `gate-logs/T2-threat-model.log:10`).. Deferred, not addressed here: 2 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
