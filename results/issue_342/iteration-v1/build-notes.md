# Build notes: issue 342, review-file-refused-unchanged-and-double-booking

Base: `ce2e52a` (pdca-integrate: issue_341). The stop condition does not apply: `_only_offered`
was in `decide.py`, and questions 38 and 57 were in `v1`. Line numbers below are in the
patched tree.

`nox -s gate` passes on the final state (fmt, lint, types, test-3.14 with 4723 passed,
licences-3.14, typos, docs). `gitleaks stdin` (the local 8.21.2, not the hook's pinned
8.30.1; `pre-commit run` itself was not run) finds nothing in any changed file.
Nothing is committed or pushed.

## The four changes

### 1. Untouched part of an edited split (question 38)
- `review_parser.py:571` `_untouched_parts`: maps (posting number, shown column) to the staged
  account. It leaves out a column that stands for two different staged accounts.
- `review_parser.py:604`, `:609`: `_written_split` takes that account, else reads the text as
  before. The chart, Equity and source-account checks after it are unchanged, so C340 keeps
  exit 5.
- "Shown alike" goes over all parts, so two placeholder-named parts (both `(none)`) count too.
- Ruled out: taking the staged account by position in the shown-alike case. After deleting
  one part and renumbering, position names the wrong account and `a` would book to it.
  C359 covers this.

### 2. Placeholder names (question 39)
- `review_file.py:611` `_account_shown`: `(none)` where there is no account or the name is in
  `_PLACEHOLDERS`. Used for the row column (`:883`) and the proposed split's parts (`:901`).
  Candidate lines keep `_column` (`:938`).
- `review_parser.py:470`: `_shown_account` calls the same function, so renderer and parser
  cannot drift.
- A parser-only change does not work: a row whose account is `(split)` was written with
  `(split)` in the column, which the parser reads as "posting lines follow".
- The `a` refusal says "no such account in the ledger" although the column shows `(none)`.
  That is the existing L1 text; I did not add a message.
- Not changed: the offered-match comment logic still looks at the raw staged name on a matched
  row. As far as I know `propose` stores no account on a row it matches (question 58), so a
  placeholder-named matched row should not arise.

### 3. Too many posting lines (question 40)
- `review_file.py:117` `_MAX_POSTING_LINES`, `:1060` `_check_posting_lines`, called at `:1087`.
  It reuses `UnshowableRowError`, so the CLI's exit 2 and ID-only message need no change.
- A split counts its parts plus the source posting `.0`. An orphaned row is written without
  posting lines and is not counted.
- Ruled out: allowing a fifth digit in `n`. That changes R9's grammar, and the brief asks for
  a refusal.

### 4. Offered entry that is a regular match by now (question 57)
- `decide.py:339` `_shown_offered`, `:362` `_regular_now`, `:537` the refusal, `:940` wiring,
  `:116` and `:120` the message and the per-status advice.
- `decide.py:258` `_Ledger` now also loads the rows whose review showed an offered entry, also
  where the row holds no match and the file gives none (C370). This costs extra ledger
  queries for those rows only.
- G3's third condition moved out of `_only_offered` (`decide.py:350`) into G5. Everything G3
  refused before is still refused: where conditions 1 and 2 hold, the matched entry is in
  `_shown_offered`, so the old third condition failing implies G5 fires. Where they do not
  hold, G3 refuses as before.
- **Why not extend G3 in place:** G3 is gated on three things (status `pending`/`approved`,
  match `search`, account not typed over; `decide.py:540-543`). The three gaps each fail one
  of them (typed over, `chosen`, `skipped`). Dropping the gates from G3 would also refuse the
  ordinary matches of C126, C128 and C129, which must stay accepted. So G5 is a separate rule
  keyed on what the review showed.
- Ruled out: refusing where the row was decided after the review was written (question 32).
  It would refuse C234, which must stay accepted, and would miss C370.
- `decide.record` without a ledger judges neither G5 nor the G3 exception, as before for G3.

## One existing test changed
`tests/test_review_candidates.py`,
`test_the_exception_ends_once_section_7_no_longer_only_offers`: the exit code is still 5, but
the message is now G5's, not G3's.

## Docs
- `v1.md`: G5 added (`:1197`); G3's exception reduced to two conditions; R9 (`:1854`), R10, R11
  (`:2173`, `:2180`, `:2212`) and R13; C324 and C340 rewritten; C233, C234, C236 and C238 now
  name G5; C358 to C370 added (`:3134`-`:3146`); questions 38, 39, 40 and 57 withdrawn;
  question 58 cut as the brief says. The "G5 judges the moment of `decide`" note moved from
  question 57 into the rule. Question 57's longer account of the unnoticed double booking
  went with the question.
- `05-building-block-view.md` and `.oss-scanner/threat_model.md` updated to match.

## Refutation of the tests

**(a) Genuine red? Yes.** I reverse-applied only the `src/` hunks and ran
`tests/test_review_refusals.py` and `tests/test_review_candidates.py`: **19 failed, 187
passed**. Restored: **206 passed**. The failures are:
- change 1: C324 (both), C358 added part, C359 "of one account keep it";
- change 2: C360 and C361 with `(split)` and `(orphaned match)`;
- change 3: C362 and C363 at 10,001;
- change 4: C364, C365 (`m` and `a`), C366, C367, C368, C369, C370;
- the one updated existing test (message only).

The new tests that pass on both sides hold unchanged results, as the brief marks them (C340,
C325, C238, C234, C129, C359 "read as text", the 10,000 cases, the `(none)` name).

**(b) Production path? Yes.** Changes 2, 3 and 4 run `review-file` and `decide` through
`autobook.cli.main`. The hidden-name cases of change 1 write the file with the real
`review-file`, then call the real `parse_review_file` and `decide.record`, with the chart
handed to the parser, as the brief directs (no Beancount ledger opens such a name). So those
cases do not cover `decide`'s ledger checks. Nothing is mocked.

**(c) Fixture includes the fault? Yes.**
- change 1: staged parts really hold U+200B and U+200C;
- change 2: accounts are staged literally as `(split)`, `(none)`, `(orphaned match)`;
- change 3: a real 10,000-part split, and a real ledger entry of 10,001 postings;
- change 4: a real hand-written entry H, a real review written while it is only offered, and a
  real edit of the `open` directive afterwards.

## For sign-off (NEEDS-HUMAN: this decides what a saved file books)
Please judge 1-3 and 4 apart, and confirm the three points the plan review added:
1. Two parts shown alike with different accounts abort (read as text).
2. Change 4's refusal does not depend on L1: a row that would only be queued is refused too.
3. The advice differs by row status (`pending`, `skipped`, `approved`).

Two consequences to know about:
- G5 judges the moment of `decide` only. A create recorded while the entry was still offered
  stays approved after the directive changes (C367). Only an apply-time search (#38) closes
  that.
- With amounts changed, an untouched part whose staged account the ledger lacks (a
  placeholder name, for one) is refused at `?` and `s` too, although the unchanged file is
  accepted. This is C340's rule, and the brief keeps the checks.
