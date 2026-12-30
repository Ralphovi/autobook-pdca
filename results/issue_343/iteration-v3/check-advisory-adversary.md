# Adversarial review: review-file-case-audit (iteration 3)

I ran the patched tree in a scratch copy: 4860 passed, 1 skipped (Fava not installed). To test a coverage claim I changed the production code so that it breaks the case, ran the whole non-live suite, and then ran a probe of the case against the unchanged code. Every probe below passes on the unchanged code and fails on its mutant. So the code is right and the list is wrong.

## Refuted

- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:585` (C152) and `:200` (C14, "`s` on an applied row: exit 5"): the coverage claimed for `applied` rows that hold a **match** does not exist. C152 is about a confirm and a chosen match, both applied, whose entries were edited (`docs/design/specs/review-file/v1.md:3033`). It has no create. The list relabels three of its parts "a create applied" and cites `tests/test_decide.py:1052`, whose only row is a create with no match. The real outcomes (the file without the two matched rows changes nothing; `s` on the matched row exits 5) are therefore neither tested nor listed as `untested`.
  - Mutant 1, at `src/autobook/pipeline/decide.py:582`: `?` or a missing row *withdraws* an applied row that has a match. The whole suite stays green.
  - Mutant 2, same function: `s` *skips* an applied row that has a match. The whole suite stays green.
  - Both are a wrong release or withdrawal, which criterion 6 puts first. C14's `s` is on the matched row `c9e2d5` too. Name the parts as the case has them, and test them with a matched row.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:1104` (C309, "malformed IDs: exit 5") cites the abuse cases, but two of the case's malformed IDs are in none of them: `KHPV4Y` as `khpv4y` and as `HPV4Y` (`v1.md:3108`). The cited test uses `../etc` (`tests/test_decide.py:1402`). Making `_proposal` (`src/autobook/pipeline/review_parser.py:376`) look up `row_id.upper()`, or accept a five-character ending, leaves the whole suite green. Either change decides a row from an ID the specification refuses. Split the part, then test those two or mark them `untested`.
- NEEDS-HUMAN [impl] — `tests/review_file_cases.py:1309` (C348, "`.0` with another account: exit 5") names a test of another code state. C348 is C318's split, one the *user writes* on a plain row (`v1.md:3146`). The cited abort (`tests/test_decide.py:611`) edits `.0` of a split a *rule proposed*. Limiting the check at `src/autobook/pipeline/review_parser.py:564` to rows with a proposed split makes `decide` accept C348's file, and the whole suite stays green. The amount part (`:1308`) has the same wrong citation, although "a changed source posting" (`tests/test_decide.py:1567`) does cover it.
- NEEDS-HUMAN [impl] — outcomes are still missing from the list, against criterion 2 ("the list itself names every part"). This is the defect class returned for C335 last round. A reader cannot see that these are unclaimed, and `OPEN_PARTS` does not count them:
  - `tests/review_file_cases.py:1242` (C339): the one-part split rewritten as two parts is "accepted: a create of the split the user wrote" (`v1.md:3138`). It is not listed. A mutant that refuses every such rewrite survives the whole suite. This outcome approves a booking.
  - `:858` (C226): what the second review writes and records (A alone, marked `m`, `held_match` `chosen`, `v1.md:3068`) is not listed. Only the saves of that review are.
  - `:1241` (C338): the second file, E7 saved as written and accepted (`v1.md:3137`), is not in the one label.
  - `:1213` (C332): six files with six different outcomes, one of them exit 3, stand behind the single label "which of two faults is reported" (`v1.md:3131`).

## Weaker, for information

- `tests/review_file_cases.py:926` and `:937` (C231, "an expense typed over: queued" and "the part typed over: queued") cite only `tests/test_review_candidates.py:1853`, which runs these files through `decide --check`, so nothing recorded is asserted. A mutant that drops the `search` match on such an edit passes the cited test. `test_c364_an_edit_that_changes_a_search_is_kept_and_creates_nothing` catches it, so the behaviour is guarded and only the citation is short.
- `BUILT_BY` (`tests/test_review_file_cases.py:40`) allows a reason per case, not per part. Relabelling C229's ordinary "`s`: skipped, then `m` exit 3" as `Unbuilt("#127")`, with `OPEN_PARTS` lowered by one, gives no failure. That needs a deliberate edit of the constant, and the brief leaves the truth of a label to the reviewer.

## Attempted, could not refute

- **The comparison and its permanent tests.** The five failures of criterion 1 each go red on their own input, and a cited name that pytest does not collect is rejected.
- **`untested` hiding a contradiction (last round's finding).** I probed parts of about 30 cases now marked `untested`, among them C14, C119, C128, C132, C134, C143, C144, C199, C209, C304, C315 to C318, C325, C332, C335, C336, C338, C339, C341, C344 and C345. The unchanged code does what the case says in every one. I did not probe the rest of the 226.
- **The gates.** `C4-verify` exit 77 is what the brief predicts for a change to tests only, not a fault. `gate-logs/C4-ci.log:152` (4863 passed) fits my run. My first run failed `test_every_case_of_the_specification_is_tested_or_on_record_why_not` only because I had set a relative `PYTHONPATH`; with an absolute one it passes.
- **Scope.** The patch changes nothing under `src/`.

<!-- pdca:leaf-complete -->
