# Build notes: issue 342, iteration 2

Base: `ce2e52a` (pdca-integrate: issue_341). The brief's stop condition does not apply:
`_only_offered` is in `decide.py`, and questions 38 and 57 were in `v1`. Line numbers are in
the patched tree. Nothing is committed or pushed.

## What this iteration changes

I kept the previous patch, since only one build finding was raised against it, and fixed that
finding.

**The finding.** The account column showed `(none)` for a staged `(split)`, but the comment
above it asked for "another account". `v1` R4 wants "an account" where the row shows `(none)`.

**The fix** (`src/autobook/pipeline/review_file.py`):
- `:699` `_accounts_shown` gives the account columns as the file shows them, and `:706`
  `_needed` words the comment from those, not from the raw staged value. `_creates` uses it at
  `:728`.
- **Splits had the same fault.** They always said "another account". A split with a `(none)`
  part and a closed part now says "a needs an account on X.1 and another account on X.2
  first". Where all parts to change are of one kind, the text is as before.
- **So did a second branch**, `:685`: a match that is not only offered, but has a copy or is
  claimed. It said "another account" for any staged value. It now does so only where no
  column is `(none)`; else the comment is that of a row with nothing proposed.
- Ruled out: dropping the staged name when the row is loaded (`_from_staging`). It is about
  the same size, but the parser compares the column with the staged account, and `a` must
  still abort because the ledger lacks that name (C360).
- Not changed: the `knn:` comment still prints a placeholder name as the classifier gave it.
  It says what was proposed, not what the user has to do.

**Text and tests:**
- `v1` R4 (`:1516`), R11 (`:2219`), the comment table (`:2279`) and new case C371 (`:3150`);
  chapter 5 says the same.
- Three tests for C371, each for all three placeholder names: a row, a split, and a match with
  a copy.
- **One end-to-end test for C324.** The security review found that Beancount does open an
  account holding U+200B, contrary to the brief and to my earlier test comment. The new test
  opens one in the ledger and runs the real `review-file` and `decide`. The comment is
  corrected. The other escaped-name tests still hand the chart to the parser, as the brief says.
- Some paragraphs in `v1` and chapter 5 were re-wrapped, and a missing comma was added.

## The four behaviours

1. **Untouched part (question 38).** `review_parser.py:571`, `:604`, `:609`. A part whose number
   and column are as shown takes its staged account. The checks after it are unchanged. A
   column that stands for two different staged accounts is read as text. Ruled out: going by
   position there, since after a delete and renumber it would name the wrong account (C359).
2. **Placeholder names (question 39).** `review_file.py:611` `_account_shown`, also used by the
   parser (`review_parser.py:471`), so the two cannot drift.
3. **Too many posting lines (question 40).** `review_file.py:117`, `:1075`, `:1102`. Reuses
   `UnshowableRowError`, so exit 2 and the ID-only message are the existing ones.
4. **Offered entry that is a regular match now (question 57).** New rule G5: `decide.py:339`,
   `:362`, raised at `:537`, message by status at `:116` and `:120`. Extending G3 in place was
   ruled out: each gap fails one of G3's three gates (typed over, `chosen`, `skipped`), and
   dropping those gates would also refuse C126, C128 and C129, which must stay accepted.

One existing test changed: `tests/test_review_candidates.py`,
`test_the_exception_ends_once_section_7_no_longer_only_offers`. Still exit 5, but the message
is now G5's.

## Evidence

`nox -s gate` passes on the final tree: 4733 passed, 15 deselected (live paperless), and fmt,
lint, types, licences, typos and docs. `gitleaks stdin` finds nothing in the diff or the new
test. `pre-commit run` itself was not run. The patch applies cleanly to a fresh export of the
base and gives the same files.

Both test modules, `test_review_refusals.py` and `test_review_candidates.py`:

| Source | Result |
|---|---|
| base `src/` | 29 failed, 187 passed |
| previous attempt's `src/` | 9 failed (all of C371), 207 passed |
| this patch | 216 passed |

**(a) Genuine red? Yes.** See the table; each of the four behaviours has failing tests on the
base. Two reds are weaker evidence: C365 with `a` and the updated existing test fail on the
message only, since the base already refused those files. C364, C365 with `m`, C366, C367, C368
and C370 are files the base accepts.
The tests that pass on both sides hold the unchanged results the brief lists.

**(b) Production path? Yes.** The commands run through `autobook.cli.main`. The escaped-name
tests that hand over a chart still use the real `review-file`, parser and `decide.record`.
Nothing is mocked. C371 sets the staged name with SQL, because `propose` stores no account on a
row it matches (question 58).

**(c) Fixture includes the fault? Yes.** Real U+200B and U+200C names, accounts staged literally
as `(split)`, a real 10,001-posting split and ledger entry, and a real entry whose `open`
directive changes after the review was written.

## For sign-off (NEEDS-HUMAN: this decides what a saved file books)

Please judge 1 to 3 and 4 apart, and confirm the plan's three details: parts shown alike are
read as text, G5 does not depend on L1, and the message depends on the row's status.

Two open points from the last Check, which I left as they were because they are rulings:
- **G5 also refuses a real second payment.** If the entry is already another row's match, `a` on
  this row is still refused, until the user takes a new review. The brief's conditions say so
  literally.
- **"Parts shown alike abort" has one exception.** If the ledger has an account literally spelled
  with U+FFFD as shown, the text is valid and both parts book there. `v1` R11 says so; the brief
  says "normally aborts".

Also: G5 judges the moment of `decide` only. A create recorded while the entry was still only
offered stays approved (C367) until `apply` searches again (#38).
