# Adversarial review (advisory)

**Result: could not refute the behaviour of the fix.** No input was found that breaks one of the four behaviours. What was found: three rules the patch states that no test holds (the code obeys them today), and one consequence of G5 that the spec does not mention.

All runs were in a scratch copy with its own venv. `$PDCA_TARGET` was not changed.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_parser.py:620`: no test holds the "same posting number" half of the untouched-part rule (`docs/design/specs/review-file/v1.md:2175-2179`). I changed the lookup to match the shown text at **any** number. All 333 tests in `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` still passed.
  - Failing case under that mutant: a split of `.1` Food 10,00, `.2` `Expenses:Zero<U+200B>Width` 20,00, `.3` Household 59,00. Delete `.1`, renumber the rest, set the new `.1` to 30,00 and save with `a`. The patch exits 5, as the spec says; the mutant books to the hidden account.
  - C359 does not cover this, because its two parts are shown alike and the ambiguity filter removes them first. The missing test is a renumbered part whose shown text is unique.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/decide.py:369`: no test holds "One such entry is enough (C233)" (`docs/design/specs/review-file/v1.md:1216`). I changed G5's `any` to "all of the unchanged offered entries, and at least one". The same 333 tests still passed.
  - Failing case, C233's fifth copy: two `m` lines, both `fx_offered` `true`. One entry still moves two currencies; the other becomes regular when the `open` directive goes back to EUR. The patch exits 5 with G5; the mutant accepts the `a`, which is the double booking G5 exists to stop.
  - C370 has two `m` lines, but only one is offered, so it cannot tell the two readings apart.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_parser.py:523`: no test holds the `not block.postings` condition, which the spec states as a rule (`docs/design/specs/review-file/v1.md:2225-2227`). With the condition removed, the same 333 tests still passed.
  - Failing case: a row whose staged account is `(split)`. The user types `(split)` on the row line and adds `.0`, `.1` and `.2`. The patch accepts the split; the mutant exits 5 with "a posting line on a row that has none". C372 tests only the form without posting lines.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/decide.py:537`: G5 also refuses an `a` on a line that is a real second payment, where the same file gives the offered entry to another row.
  - Reproduced: two −10,00 EUR rows both show entry H with `fx_offered` `true`. The file has `m` on H under the first row and `a` on the second. It is accepted while H is only offered. Once the `open` directive is back to EUR, the whole file exits 5 at the second row, although the first row takes H.
  - This follows the brief's wording ("every `a` … where all of this holds"), nothing is recorded, and `a` on the second row from a new review is accepted. But neither the condition nor its reasoning (`docs/design/specs/review-file/v1.md:1197-1218`) mentions an entry another row claims. Decide whether this extra refusal is an accepted price of ruling 5.

## Attempted, could not refute

- **Red and green evidence.** Reproduced: 222 passed with the fix; 30 failed and 192 passed with the `src/` hunks reverted, the same counts as `gate-logs/C4-verify.log`. The tests for behaviours 2 to 4 run the real commands. Behaviour 1 has one test through the commands (`tests/test_review_refusals.py:175`); its others give the chart to the parser, as the brief allows.
- **Other G5 mutants.** Tests fail when the fingerprint comparison is dropped, when the ledger is not asked for rows without a match, and when G5 skips a row L1 would queue.
- **`fx_offered` against G5.** `review_file.py:1310` and `decide.py:370` both call `fx_gate.only_offered`, so a file saved on an unchanged ledger and configuration does not trip G5.
- **Posting-line limit.** 10,000 is accepted and 10,001 refused, for a split and for a candidate. The message names only the proposal ID.
- **Placeholder names.** Renderer and parser use the same form, and older reviews that spell the name are still read. The comment asks for "an account" where the column shows `(none)`, also on one part of a split.
- **Withdrawn questions.** No text in `docs/`, `src/`, `tests/` or the threat model still points to question 38, 39, 40 or 57.

Not re-run here: the full `nox -s gate`. For that I relied on `gate-logs/C4-ci.log`.

<!-- pdca:leaf-complete -->
