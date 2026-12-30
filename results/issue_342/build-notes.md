# Build notes: issue 342, attempt 4

Line numbers are those of the patched tree on base `ce2e52a`. "Base" marks a line of the
unpatched file. `v1` is `docs/design/specs/review-file/v1.md`, the code is under
`src/autobook/pipeline/`, and the new tests are in `tests/test_review_refusals.py`
("refusals" below).

The brief's stop condition does not apply: the base has `_only_offered` (base
`decide.py:311`), and questions 38 and 57 were in `v1`.

## What this attempt changes against attempt 3

The four behaviours stay as they were. The four findings of round 3 are answered so:

| Finding | Answer | Held by |
|---|---|---|
| G5's search also ran for `?`, `s` and rows left out, so a failing search could end a save that creates nothing | `_offered_beside` (`decide.py:340`) returns entries only where the decision would create the row. The search (`decide.py:271`) and the refusal (`decide.py:944`) both use it, so they cannot drift apart. Rule: `v1:1230` | C375, refusals `:871`, `:890`, `:909`, `:922` |
| "Same posting number" had no test | test added, the rule is C373 | refusals `:255` |
| "One such entry is enough" had no test | tests added, C233's fifth copy and C376 | refusals `:689`, `:708` |
| `not block.postings` had no test | test added, the rule is C374 | refusals `:387` |

With attempt 3's `decide.py` put back, 8 of today's tests fail. Each of the other three
conditions, removed, makes 3, 2 and 1 tests fail.

Three things became simpler on the way:

- `_posting_lines` (`review_file.py:958`) counts the lines it is about to number. Attempt 3
  counted them beforehand in a function of its own, with an extra condition for orphaned
  rows and a "plus one" for the source posting.
- `_needed` (`review_file.py:706`) no longer has a branch for a split without a part to
  change. `_confirming` never gives one (`change` and `change_parts` come from the same list).
- The trade line's clearing account and the source posting `.0` are compared as at base. They
  come from the configuration, which cannot name an account like a placeholder.

The fixes of rounds 1 and 2 are still in: the comment asks for "an account" where the column
shows `(none)` (C371), and a review written before this change is still accepted (C372).

## The four behaviours

1. **An untouched part keeps its staged account** (`v1:2185`, C324, C340, C358, C359, C373).
   `_untouched_parts` (`review_parser.py:582`) maps posting number and column as shown to the
   staged account. `_written_split` looks there first and reads anything else as text
   (`review_parser.py:620`). All checks after that line are unchanged, so C340 stays exit 5.
   Two parts shown alike with different accounts are left out of the map.
2. **A placeholder's name is shown as `(none)`** (`v1:2225`, C360, C361, C371, C372, C374).
   Renderer and parser share one function, `_account_shown` (`review_file.py:611`), so they
   cannot disagree. `_left_as_shown` (`review_parser.py:474`) also takes the name itself, as
   an older review shows it.
3. **More than 10,000 posting lines** (`v1:1865`, C362, C363). `_posting_lines` raises the
   existing `UnshowableRowError`: exit 2, nothing written, the proposal ID only.
4. **G5** (`v1:1197`, C233, C364 to C370, C375, C376). `_regular_now` (`decide.py:371`) is the
   third condition of G3's exception, moved out of G3 so that it reaches every `a` that would
   create. The refusal is at `decide.py:546`, after the confirm and the kept edit and before
   G3. The message by status is `_GO_ON` (`decide.py:121`).

Questions 38, 39, 40 and 57 are withdrawn (`v1:3418` to `:3420`, `:3567`) and 58 is adjusted
(`v1:3571`). Chapter 5 and the threat model are updated (`05-building-block-view.md:1996`,
`:2021`, `:2078`, `:2168`, `:2183`; `.oss-scanner/threat_model.md:767`, `:786`, `:822`).
Chapter 5's *What `decide` does not do yet* (`:2197`) was checked and needs no change: it says
nothing about the four behaviours.

One existing test changes, `tests/test_review_candidates.py:2120`. It expected G3's message
where G5 now refuses. Exit code and setup are the same.

## Ruled out

- **Ask the ledger for G5 only when the table gets there.** That would save the four lines
  in `_offered_beside` that say where a create follows (`decide.py:347` to `:350`), but
  `_Ledger` would need this, and each such row would walk all entries of the ledger again:

  ```python
  # in __init__:                      self._facts, self._existing, self._late = facts, existing, {}
  # at the top of resolved():         if proposal not in self._lines: return self._asked_late(...)
  def _asked_late(self, proposal, identity):
      if proposal not in self._late:
          row = self._facts.staged[proposal]
          line = correlator.Line(...)            # 7 lines, as in decide.py:278
          self._late[proposal] = line, self._existing(correlator.ledger_request(
              set().union(*self._facts.accounts.sources.values()),
              searches=(correlator.search_of(line),),
          ))
      line, answered = self._late[proposal]
      return correlator.resolved_entries(line, identity, answered)
  ```

  That is about 20 lines more for the same result. Now there is one request per file.
- **Catch a failing search and go on.** One `try`, but the `a` would then be recorded without
  knowing whether the entry is a regular match. That breaks invariant (b), so cost does not
  decide it. Such a file ends with exit 2 (C375).
- **Search for every `a`, without looking at the edit.** Two lines less (`decide.py:347`,
  `:348`). But an `a` whose edit is only kept would then fail over a ledger that cannot be
  searched, although it creates nothing. That is the finding of round 3 again, in a smaller
  form.
- **Extend G3 instead of adding G5.** G3 asks about the row's own `search` match. The brief
  wants the refusal also where the match is `chosen` or gone, and for a `skipped` row. G3 would
  need a second condition set for that, and its message does not say how to go on.
- **Look a part up under any number.** The brief says the posting number counts. After a part
  is deleted and the rest renumbered, a guess would be needed.
- **Teach only the parser about `(split)`.** The parser cannot tell the name from a split that
  the user writes, so the renderer has to change too.

## Red and green

Run with the project's runner (`engine/nox.sh test-3.14`), refusals and
`tests/test_review_candidates.py`:

- **`src/` at base, tests as in the patch:** 37 failed, 220 passed. Nothing failed to import.
- **With the patch:** 257 passed.

What the base does in the red tests:

| Behaviour | Base |
|---|---|
| 1 | exit 5, "no such account in the ledger" (C324, C358, C359); where the ledger opens an account spelled as shown, the part books to that wrong account (C324) |
| 2 | exit 5 on the file saved unchanged (C360, C361); the comment asks for "another account" over a column to be shown as `(none)` (C371) |
| 3 | exit 0: the file is written (C362, C363) |
| 4 | exit 0: the create is recorded (C364 to C368, C370, C376), or queued (C369); over a ledger that cannot be searched it is recorded without asking (C375, last case) |

C365 after a confirm with `a`, C233 and one test of C376 are red by the message alone: G3
already refused those files at base.

**(a) Genuine red?** Yes. The `src/` hunks were reverted with `git apply -R`, the run above
gave 37 failures, and the patch was put back and checked by SHA-256. Every behaviour has at
least one red test.

**(b) Production path?** Yes. The tests call `autobook.cli.main` (`review-file`, `decide`,
`propose`) over a real Beancount ledger, configuration and staging store in a temporary
directory. C324, C358, C359, C373 and C340 call the production parser with a chart given to it,
as `tests/test_decide.py` does and the brief asks for. One C324 test also goes through the
commands, with the account opened in the ledger. Nothing is mocked, and the tests import
nothing that the patch adds.

**(c) Fixture includes the fault?** Yes. The accounts really hold U+200B and U+200C, or are
named `(split)`, `(none)` and `(orphaned match)`. The splits and entries really have 10,000 and
10,001 posting lines. For G5 the offered entry stays in the ledger while its `open` directive
changes. For C375 the ledger holds an entry that makes the search fail.

## Do the tests notice a changed condition?

59 changes were made to the patched code, one at a time, and four test files (455 tests) were
run on each. 57 were noticed. The other two change nothing that can be observed: asking G5
before the confirm (the predicate is empty for a confirm), and showing a candidate's postings
with `_account_shown` (no ledger opens such a name). The code now does the second, which let
`_posting_lines` become simpler. Six more changes to the rewritten function were all noticed.

Two checks with inputs the tests do not use, not part of the patch:

- 34 odd account names, each on the row and on either or both parts of a split, and 10 pairs of
  names: every file `review-file` wrote was accepted unchanged.
- 10 earlier decisions, 6 states of the ledger and 7 ways to save the row, 420 combinations:
  G5 refused exactly where the entry was as shown and a regular match and the `a` would create.

## For the human at sign-off

1. **Two parts shown alike** are read as text, so the file normally aborts. If the ledger opens
   an account spelled with U+FFFD as shown, the part books to that one. The brief says "as
   today".
2. **G5 refuses the whole file**, like every rule of the decide table, so other rows in it wait
   too.
3. **The same file saved twice.** If an `a` was approved while the entry was still only offered,
   saving that file again after the change is refused (C367). The earlier approval stays.
4. **A real second payment** beside an entry that was offered needs a new review first, also
   where another row already has that entry.
5. **G5 judges the moment of `decide`.** An `open` directive changed after it is `apply`'s to
   notice (#38).
6. **A new exit 2.** An `a` that would create a row without a match, beside an offered entry,
   now fails where the ledger loads but cannot be searched. The base recorded that create.
7. **Where G3 and G5 both refuse, G5 is reported**, since its message says how to go on.

Plan asked for three details to be confirmed: two parts shown alike (point 1); that G5 also
refuses where L1 would only queue the row (C369, `v1:1221`); and the message by status
(`v1:1238`).

## Checks

- `nox -s gate` on the final tree: all sessions passed, 4774 tests passed, 15 deselected (they
  need a running paperless).
- `engine/scripts/run-verify.sh` on these three files: C4 PASS, 37 of 257 tests red without the
  change, all green with it.
- The repository's commit hook is gitleaks. The installed version (8.21.2; the hook pins
  8.30.1) finds nothing in the eight files.
- `patch.diff` applies to `ce2e52a` and gives exactly the tree that the gate ran on.
- No external dependency was missing.
