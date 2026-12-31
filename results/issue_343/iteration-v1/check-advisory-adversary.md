# Adversarial review: issue 343, review-file-case-audit

**Verdict: the comparison test holds; the audit behind it is refuted in part.** Several parts
name a test that does not cover them, which is what criterion 2 forbids ("An ID in a test is no
evidence until the test has been read against the case"). `nox -s gate` cannot see this, so its
green says nothing about it.

Method: I ran the review, decide and FX-gate test modules (1006 pass) on a scratch copy of the
target, then changed `src/` there one place at a time and ran the same modules again. "Survives"
means that all 1006 still pass. I read the text of every case listed with a single part, and the
bodies of about 40 cited tests, not all 315 test-covered parts. More wrong citations are likely.

## Findings

- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:757` (C222, a tenth case, so in the reviewer's sample): "written after the edit: Q' and R `-`, `held_match` null" names `tests/test_review_file.py:958`. That test renders a row with **no candidate lines** and asserts only `?` and `baselines == {}`, so there is no Q' line, no R line and no `held_match` in it. Changing `_held_match` to pre-mark the first `m` line when a `chosen` match is lost survives. Write the test or list the part as `untested`.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:760` and `:761` (C222): "saved as written or without the row" and "`m` on Q': exit 5" name `tests/test_review_candidates.py:1532`. That test saves the review written **before** the edit and marks `m` on the other entry (R). C222 is about the review written **after** the edit, with `m` on the edited entry's own line. What the test covers is C227 and C122. My probes show that the code behaves as C222 says, so only the citations are wrong.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:778` (C225): "written: P' `-`, `?`, `no_chosen_match`, null" names `tests/test_review_candidates.py:1568`, which checks the number of candidate lines and the comment, but not the mark, the row status, the offer or `held_match`. Changing `_held_match` to name the edited entry's line with `search`, so that `a` would read as a confirm of an entry nothing has matched, survives.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:645` and `:654` (C187 and C188, "without the row: nothing recorded") name `tests/test_decide.py:505`. In both cases the row is `unverified` **with a `chosen` match**; the test gives its `unverified` row `matched_entry=None`, and only the rejected and skipped rows a match. Making `decide` withdraw an omitted `unverified` row that holds a match, which drops its match and claim, survives. This is a wrong release, which criterion 6 puts first. My probe passes on the unchanged code.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:1138` (C341): "applied: the create seen again is a no-op" names `tests/test_decide.py:1050`, where the ledger still has the account. C341 is about an `applied` row whose account the ledger **no longer has**. Dropping `row.status != "applied"` at `src/autobook/pipeline/review_parser.py:996` makes that case exit 5, and the cited test stays green; only the unrelated C150 test goes red. My probe passes on the unchanged code.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:699` (C200) and `:753` (C221): both "Q edited" parts name `tests/test_review_candidates.py:2366`, whose only changes are `copied` and `deleted`. No entry is edited there. The case lists edited and deleted as separate outcomes, and the list claims both from the deletion.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:642` (C187, "`held_match` of each row") names `tests/test_review_file.py:721`. Its parameters have no `unverified` row with a `search` match (`3b5d7f` in the case) and no `unverified` create with `held_match` null (`0b1c2d`, `2d4f6a`). The first is touched only indirectly, by the new C179 tests, which the part does not name.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:1096` (C331): one part, "a line number and a fixed reason, nothing quoted", stands for the refusals of about 40 cases and names two tests of `test_decide.py`. The list contradicts it: C331 includes C353, listed `unbuilt`, and C332, C338 and C345, listed `untested`. The refusals of C364 to C370 and C376 run through `Books.refused` (`tests/test_review_candidates.py:216`), which never checks that nothing is quoted. Split it into parts, with the unreachable ones under their own reason.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:1112` (C336): "wrong posting lines of a split" hides five files behind one label and names only `tests/test_decide.py:641`. That test has the added `.0` line and a missing `.2`. It has neither a written split with the account left on the row line nor one without its `.0`, and I found no other test for those two. The `.2` as `.3` file is covered, but by "a gap" in `test_a_split_the_user_writes_that_breaks_a_rule_aborts`, which is not named.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:959` (C242, a tenth case) and `:1060` (C322): one part each for three files. For C242, `tests/test_review_no_reject.py:124` covers only an `unverified` create, not the row with a `chosen` match nor the `x` with an account typed over. For C322, `tests/test_review_file.py:265` has the names `(none)` and `(split)` but not the U+202E destination the case starts with. The code passes my probes for both, so this is a missing split into parts, not a defect.

## Weaker points, no action required

- `tests/test_review_file_cases.py:62`: `Unbuilt` accepts any issue number for any case; `C1` as `Unbuilt("#1")` passes on the real list. Criterion 3 ties each issue to a kind of part, so a wrong reason stays green. Criterion 1 can be read as asking only for an issue to be named.

## Attempted and not refuted

- The comparison: on the real list, a missing case, an extra case, a case without a part and a missing test name each gave exactly the expected failure. All 260 IDs in *Conformance* are unique and listed, and no key occurs twice in `CASES`.
- The new tests: all 60 pass and each is named in the list. They call `decide` or the real renderer, not a copy. `_unverified` (`tests/test_review_file_examples.py:558`) rewrites a pre-marked `m` to `-`, which hides the renderer defect, but its docstring says so and the list records that defect.
- Two of the listed defects are real: `decide` refuses `m` on an `unverified` row's `chosen` match (`src/autobook/pipeline/decide.py:826`), and `s` on a `pending` row with a lost `chosen` match leaves the match on the row. I did not reproduce the one on trade lines.
- The `unbuilt` reason #127 for recording `u`: `decide` refuses every `u` ("`u` cannot be recorded yet"), so it is justified.
- C4-verify is UNVERIFIABLE, as the brief expects for a change without `src/`. It is not counted against the fix.

<!-- pdca:leaf-complete -->
