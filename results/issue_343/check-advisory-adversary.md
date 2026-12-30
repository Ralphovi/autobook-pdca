# Adversarial review — review-file-case-audit (round 5)

**Attempted to refute the evidence, the round-4 repairs and the coverage claims; could not.**
There is no NEEDS-HUMAN finding. The two notes at the end are observations, not work items.

## What I ran

The runs used a scratch copy with its own venv (Python 3.14, dependencies from PyPI).

- **Suite.** `pytest tests`: 4886 passed, 15 skipped (the live paperless tests). This matches
  the 4886 selected in `gate-logs/C4-ci.log`. C4-verify exits 77 because the patch changes
  only tests; the brief expects that. `git diff` shows no change under `src/` or `docs/`, so
  no case of `v1` was edited.
- **Red→green of the audit.** Turning C191's "`-` on F's line" from `Defect` into `Untested`
  now fails, though the count stays 377 (`tests/test_review_file_cases.py:384`). A cited test
  that does not exist fails too. This closes round 4's C5 finding.
- **Round 4's three wrong claims.** Two of the repaired tests go red when I break the outcome
  they are cited for; the third I only read:
  - C115 and C107: recording `fx_offered` as always true fails
    `test_m_confirms_the_entry_of_a_row_the_fx_gate_holds`
    (`tests/test_review_candidates.py:2178`).
  - C54: removing the no-create offer, or refusing `m` under it, fails the rule-excluded test
    (`tests/test_review_no_reject.py:388`, `:391`).
  - C87: the kinds are now asserted
    (`tests/test_review_candidates.py:790`).
- **Mutation sweep.** 778 single-condition mutants of `review_parser.py`, `decide.py` and
  `review_file.py`, run against the seven review, decide and FX-gate test modules: 576 died,
  202 survived. I read the survivors against the list and found none that breaks a part
  claimed as covered. They are equivalent mutants; parts already marked `untested` or
  `defect` (for example C102, C336 without `.0`, C342 on a trade line, C345, and C228's
  `pending` skip); or orphan, rebind, kept-edit, correction-count and input-validation code
  that no covered part claims. Limit: this shows that the behaviour is tested somewhere in
  those modules, not that the *cited* test does it.
- **Citations.** I read most of the cited tests against their cases, looking for the two
  faults named at sign-off: another kind of row, or an outcome named but not asserted. I found
  no further instance. This was not a check of all 343 covered parts.
- **Hidden defects among the `untested` parts.** I wrote about 80 throwaway probes, over parts
  of C120 to C136, C174, C175, C198, C206, C225, C228, C232, C235, C301 to C305, C315 to C320,
  C330 to C345 and C351. None showed the code contradicting a case. The C120 probe failed in
  its own setup, so C120 is not checked.

## Notes (no action asked)

- `tests/review_file_cases.py:97`, `tests/test_review_file_cases.py:231`: the record of
  contradictions uses the same `Defect` objects as the list. Rewriting the constant itself, for
  example `PRE_MARK = Defect("Wrong.", "#1")`, therefore changes both sides and gives no
  mismatch. `test_a_defect_keeps_the_sentence_and_the_issue_on_record`
  (`tests/test_review_file_cases.py:635`) covers only a part that departs from the constant.
  Relabelling the constant as `Untested()` or `Unbuilt("#38")` does fail, as does an empty
  sentence or issue, so what sign-off asked for holds. One place to enter the filed issue
  number is also a reasonable design.
- `tests/test_review_file_cases.py:384`: deleting a *covered* part from a case with several
  parts gives no mismatch; I removed C32's "the offer is `full`" and the comparison returned
  `[]`. Parts that are `untested`, `defect` or `unbuilt` cannot vanish this way. Criterion 1
  does not ask for this check, and only a reader can judge whether a case's parts are complete.

<!-- pdca:leaf-complete -->
