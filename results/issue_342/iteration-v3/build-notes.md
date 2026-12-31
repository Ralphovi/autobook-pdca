# Build notes: issue 342, iteration 3

Base: `ce2e52a` (pdca-integrate: issue_341). The brief's stop condition does not apply:
`_only_offered` is in `decide.py`, and questions 38 and 57 were in `v1`. Line numbers are in
the patched tree. Nothing is committed or pushed.

## What this iteration changes

I kept the previous patch and fixed the one build finding raised against it.

**The finding.** A review written before this patch shows a staged `(split)` as `(split)`, and
`(orphaned match)` with U+FFFD for its space. The patched parser knew only the new form,
`(none)`. Such a file, saved unchanged after an upgrade, went from exit 0 to exit 5.

**The fix** (`src/autobook/pipeline/review_parser.py`):
- `:474` `_left_as_shown`: a column is as shown if it holds what `review-file` writes now, or the
  staged account's own name, escaped. For every other account the two are the same text.
- It replaces the plain comparison in all four places: `:490` (a row's or part's account),
  `:538` (a trade line's clearing account) and `:564` (the source posting), and `:523` below.
- `:523`: on a row line, `(split)` with no posting line counts as the staged name. The old code
  refused that file already, so this is not part of the regression. It is included because
  invariant (a) covers that file too, and without it the rule would need an exception.
- `a` on any of these files still exits 5: the ledger has no account of that name.

**Not changed:** `_untouched_parts` (`:582`) does not know the old form. In a split with changed
amounts, such a part exits 5 either way, on the same line and for the same reason.

**Side effects, both only where the staged name is itself a placeholder.** They book nothing:
- `(split)` typed on such a row without posting lines is accepted at `?` and `s`. The file is
  identical to an old one saved unchanged.
- In an old file, `(none)` typed over such a name counts as unchanged.

**Ruled out:** telling old files from new by a version. Neither the header nor the parser has
one to go by; the version gate is #46, which the brief puts out of scope.

**Text and tests:** `v1` R11 (`:2223`), new case C372 (`:3158`) and C331's list; chapter 5 and the
threat model. The test covers a row and a part, for all three names. I also fixed two small
points from the adversary: `v1` and a docstring spoke of the "first two" conditions of G3's
exception, which now has only two, and three places in `v1` named G3 and G4 but not G5.

## The four behaviours

1. **Untouched part (question 38).** `review_parser.py:582`, `:615`, `:620`. A part whose number
   and column are as shown takes its staged account; the checks after it are unchanged. A column
   that stands for two different staged accounts is read as text. Ruled out: going by position
   there, since after a delete and renumber it would name the wrong account (C359).
2. **Placeholder names (question 39).** `review_file.py:611` `_account_shown`, used by the parser
   too. The comment above the row follows the column shown (`:699`, `:706`; C371).
3. **Too many posting lines (question 40).** `review_file.py:117`, `:1075`. Reuses
   `UnshowableRowError`, so exit 2 and the ID-only message are the existing ones.
4. **Offered entry that is a regular match now (question 57).** New rule G5: `decide.py:362`,
   raised at `:537`, message by status at `:116`. Ruled out: extending G3 in place. Each gap
   fails one of G3's three gates (typed over, `chosen`, `skipped`), and dropping those gates
   would also refuse C126, C128 and C129, which must stay accepted.

One existing test changed: `tests/test_review_candidates.py`,
`test_the_exception_ends_once_section_7_no_longer_only_offers`. Still exit 5, but the message is
now G5's.

## Evidence

`nox -s gate` passed: 4739 tests, 15 deselected (live paperless), plus fmt, lint, types,
licences, typos and docs. After that run I added one sentence to the threat model and re-ran
fmt, lint, typos and docs only. The patch applies to a fresh export of the base. `gitleaks stdin`
finds nothing in it; `pre-commit run` itself was not run.

`tests/test_review_refusals.py` and `tests/test_review_candidates.py`, run through `engine/nox.sh`:

| Source | Result |
|---|---|
| base `src/` | 30 failed, 192 passed |
| previous attempt's `src/` | 4 failed (all C372), 218 passed |
| this patch | 222 passed |

**(a) Genuine red? Yes.** See the table; each of the four behaviours has failing tests on the
base. C372 is mostly a regression guard: on the base only its `(split)` row fails, and the rest
passes, as it should. Two reds are weaker: C365 with `a` and the updated existing test fail on
the message only, since the base already refused those files.

**(b) Production path? Yes.** The commands run through `autobook.cli.main`. Some escaped-name
tests hand the parser a chart, as the brief says; one opens the account in a real ledger. Nothing
is mocked.

**(c) Fixture includes the fault? Yes.** Real U+200B and U+200C names, accounts staged as
`(split)`, a real 10,001-posting split and entry, and an `open` directive that changes after the
review. C372 does not run the old renderer: it types the old name into a new file. On the base
that edit changes nothing for `(orphaned match)` and `(split)`, so the text is what the old
renderer wrote.

## For sign-off (NEEDS-HUMAN: this decides what a saved file books)

Please judge 1 to 3 and 4 apart, and confirm the plan's three details: parts shown alike are read
as text, G5 does not depend on L1, and the message depends on the row's status.

Points from the last Checks that I left alone because they are rulings:
- **"Parts shown alike abort" has one exception.** If the ledger has an account literally spelled
  with U+FFFD as shown, both parts book there. `v1` R11 says so; the brief says "normally aborts".
- **G5 also refuses a file that repeats a create already approved (C367)**, and so blocks that
  file's other rows until the user takes a new review.
- **G5 also refuses a real second payment** if the entry is already another row's match, until
  the user takes a new review. The brief's conditions say so literally.

G5 judges the moment of `decide` only. A create recorded while the entry was still only offered
stays approved until `apply` searches again (#38).
