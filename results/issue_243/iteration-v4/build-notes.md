# Build notes — issue 243 / mined-rule-staleness, iteration 4

Target: Ralphovi/autobook, built on the wave's folded base `40cbe9c`
(`pdca-integration/main-rd25cefd884af`, `$PDCA_VERIFY_BASE`). Line numbers below are of the
patched tree (`$PDCA_WORKTREE` = base + `patch.diff`) unless marked "base".

## Starting point

The worktree was clean at `40cbe9c`. I applied iteration 3's `patch.diff` (it applies
cleanly) and fixed the four carry-forward items on top of it. I did not rebuild the 53 KB
production change. At sign-off the human kept the design and the no-split decision
("iterate-do") and asked for the confirmed defects to be fixed, and the carry-forward cites
iteration 3's own line numbers. Everything iteration 3 did that the carry-forward does not
name is unchanged:

- B1: counting in `decide`.
- B2: the stale set and `classify(not_auto=…)`.
- B3(i)–(vi), except where noted below.
- B4: schema v4.

## Item 1: the CORRECTED_SINCE bypass, with option A

**The defect.** Iteration 3 refused an unflagged `a` on a corrected rule only in the
record-only branch, where the file holds the rule equal. A user could take the block out of
the rules file and replay the same saved line. It then took the append branch, and `_record`
stored `baseline = corrections`. That put the rule in force on numbers that never saw the
correction.

**What changed.**

- `src/autobook/pipeline/rule_accept.py:345-351` (`_plan`). An unflagged line is refused with
  CORRECTED_SINCE when its rule has any counted correction. The check sits in the first loop,
  next to "the rule is already accepted" and before the rules file is looked at, so it holds
  whether the file has the rule or not. The old branch inside the record-only path is gone:
  this check covers it.
- `rule_accept.py:545` (`_record`). An unflagged line now records baseline `0`. `_plan`
  refuses every unflagged line whose rule has a count, so 0 is the count. Writing 0 rather
  than reading the count again also fails closed: if that refusal ever regressed, any
  count above 0 would leave the rule stale rather than absorb it. `_record` is back to 246's
  four-parameter signature (iteration 3 had added `recorded`).
- `rule_accept.py:190-193`. The CORRECTED_SINCE text is reworded. The old one said "since it
  was added", which is wrong for a rule the file does not hold. The new text is fixed and
  names no data.
- `src/autobook/pipeline/rule_staleness.py:73-92` (new `flagged`), used by
  `src/autobook/pipeline/trial.py:1224` and `:1287`. `trial mine` now flags `stale:0:C` a
  mined rule that the rules file does not hold, that review has corrected, and that has no
  acceptance record. Before, such a rule was offered unflagged, and with the fix above its
  `a` would be refused every time: a dead end, behind a message saying "mine again".
  - Only IDs of the mined form are added (`:90`). No other ID can match a mined candidate.
  - A rule the file does not hold that *has* an acceptance record is still never offered
    (246's rule, unchanged).

### Decision for the human: where the rule is no longer in the file

The carry-forward wants two things here. "The user's recovery is to re-run trial mine, which
must offer such a rule flagged (`stale:0:C`) … so it can come back only through the existing
flagged path." But iteration 3's flagged path refused *every* rule missing from the file with
DELETED (B3(iv)). Kept literally, the flagged `stale:0:C` line for a rule taken out of the
file could never be accepted. The recovery would end in a second refusal in the very scenario
the security review raised (W3 kill, then the user takes the block out).

What I built, at `rule_accept.py:391-416` (`_check_offer`) and `:376` (`_plan`):

- DELETED stays for a missing rule that **was accepted**, whether the line's N or the store
  says so (`:409`). That covers the T5 replay (`stale:1` after deletion), which is still
  refused.
- A flagged line for a missing rule that was **never accepted** (N = 0, no record) appends
  the rule, the way an unflagged line would.
  - It uses the line's combined numbers, so `auto` is set only where numbers that count each
    remaining correction meet both bars. The baseline is C, and the rule stays suspended where
    the numbers miss.
  - N and C are still bound. ACCEPTED_SINCE and CORRECTED_AGAIN refuse any replay after a
    later acceptance or correction.
  - Once accepted, a rule taken out again is refused DELETED. The test at
    `tests/test_rule_staleness.py:831-832` covers this.

Why:

- It keeps the invariant: no `auto` is in force on numbers that did not count every correction.
- It mirrors 246, which appends any rule the file lacks that was never accepted.
- It is the only reading under which the stated recovery actually recovers.

Alternative rejected: DELETED for every missing rule. That is zero changed lines in
`_check_offer` (`if found is None: raise DELETED`, as iteration 3 had it). But the flagged
re-offer the carry-forward requires would then always be refused for a missing rule.

**If you want that stricter reading instead:**

- Change `rule_accept.py:409` to `if found is None:`.
- Turn the accept steps of `test_a_correction_before_acceptance_is_taken_in_only_by_the_flagged_line`
  (`tests/test_rule_staleness.py:453`) and the `taken out` case of `:791` into DELETED
  refusals.

This choice also narrows B3(iv)'s "a rule the user has deleted from the file" to rules that
were accepted. The docs say so: ch.5's "A stale rule accepted again" and "A corrected rule is
accepted only from its flagged line" bullets, and the `rule_accept` module docstring.

### Tests for item 1

- `tests/test_rule_staleness.py:764`, `test_a_rule_a_kill_left_is_not_recorded_once_review_corrected_it`.
  This is the security review's reproducer, extended.
  - After `world.correct`, the block is removed (`:777`) and the saved line replayed.
    `world.refuses` checks exit 5, the exact text and both files byte-identical, under
    `--check` and the real run.
  - Without corrections, 246's record-only recovery still records, with both files unchanged.
- `:453`, `test_a_correction_before_acceptance_is_taken_in_only_by_the_flagged_line`
  (parametrized 3-of-4 and 9-of-10). This is the rewrite of
  `test_a_correction_before_acceptance_does_not_make_the_rule_stale`. I renamed it because the
  old name states the clause option A drops.
  - The unflagged `a` is refused CORRECTED_SINCE.
  - The re-mine offers `stale:0:1` at coverage 4 / correct 3 (or 10 / 9), with one
    `disagrees` row.
  - Accepting it appends the rule: `auto = false` and suspended at 3/4; `auto = true` and
    not stale at 9/10. The baseline is 1.
  - A later correction, on a row staged before the acceptance, makes the rule stale.
- `:791`, `test_a_rule_a_kill_left_and_review_corrected_comes_back_only_from_its_flagged_line`
  (block kept, or taken out). The recovery itself:
  - `stale:0:1` at 4/3.
  - Accepting it records with nothing appended (kept), or appends (taken out).
  - Baseline 1, suspended.
  - Replayed after the rule is taken out again: refused DELETED.

## Item 2: the stderr note names only mined IDs

- `src/autobook/pipeline/rule_candidates.py:235-239`, `is_rule_id`: `mined-` plus 16
  lowercase hex digits (`_HEX`, `:101`), the form `rule_id(candidate_id(…))` gives.
- `trial.py:1307-1330`, `_not_offered`: it names the stale rules whose IDs have that form and
  counts the others, with no IDs (singular and plural). `trial.py:1456` prints the finished
  notes.
- Test at `tests/test_rule_staleness.py:871`. Two parametrizations: one user label, and two
  where the second is `mined-0007` (mined prefix, but not a hash, so it is counted). It
  asserts the exact stderr, that no label appears, and that store and rules file are
  byte-identical.

## Item 3: an edited flag prefix is refused as EDITED

- `rule_candidates.py:111-113`, `_LINE`. The optional column before `check` is now `(\S+)`
  instead of `(stale:\S*)`, so the check value judges any in-place edit of the flag, its
  prefix included.
- `rule_candidates.py:445` and `:499-507`, `_aligned`. On a 13-column line, the sign column
  must hold `out`/`in` and the check column 16 hex digits; otherwise the line keeps 245's
  "its columns do not parse". Two edits that were COLUMNS in 245 now also give 13 columns:
  - a target with a space;
  - a word added at the end of a line.

  Without `_aligned` they would become EDITED. That changes two of 245's expectations
  (`tests/test_rule_candidates.py:553` and `:593`), and EDITED would mislead: it says "only
  the status and the target may be edited" to someone who edited the target. `_aligned` costs
  10 lines and keeps both expectations unchanged.
- Limit: a flag edited to contain a space has 14 columns and gives "columns do not parse",
  the same as any column split in two. ch.5 says "edited in any way" of an in-place edit.
- Test at `tests/test_rule_staleness.py:671`, parametrized over `Stale:1:1`, `stal:1:1`,
  `xstale:1:1`, `1:1` and `stale`:
  - each is refused EDITED;
  - so is a flag added to an unflagged line;
  - a word added at the end still does not parse.

## Item 4: threat model docs

- `.oss-scanner/threat_model.md`:
  - `:51`: schema v4 and `rule_corrections`, which `decide` writes.
  - The staging paragraph: which versions are upgraded and by whom, and `decide`'s exit-2
    refusal on a store older than v4.
  - `:373`: the stderr note and its ID rule.
  - `:386`: stale rules offered again flagged, including `stale:0:C`.
  - The check value now covers the flag.
  - `:398`: refusals name no rule ID; the one note does, by a mined ID.
  - `:408`: a new bullet on flagged acceptance and the unflagged refusal.
  - `:517`: `decide` counts corrections in its transaction.
- `docs/design/architecture/14-threat-model.md` rows 77 and 79 now match the ID-printing fix
  and option A.
- `docs/design/architecture/05-building-block-view.md`:
  - Option A at `:1636`, `:1645` and `:1755`.
  - The note's ID rule at `:1660`.
  - The flag column at `:1695`.
  - Three statements iteration 3 left false: "`trial mine` … prints nothing" (`:1613`),
    "`rules accept` … prints nothing on success", and "No message quotes … a rule ID"
    (`:1738`). Each command now prints one note.

## Refuting my own test

- **(a) Genuine red? Yes.**
  - `engine/scripts/run-verify.sh` (C4-verify) on the final `patch.diff` reports "C4 PASS —
    red without the fix (55 of 666 failed), green with it". 42 of
    `tests/test_rule_staleness.py`'s 43 items fail on the red leg. The one that stays green,
    `test_an_unflagged_line_of_an_accepted_rule_is_still_refused` (`:652`), pins 246's
    existing ALREADY refusal and holds on the base by design.
  - Against the rejected iteration-3 production code, with my tests kept, 11 of 43 fail.
  - To show the bypass test binds the behaviour and not just the message, I put back
    iteration 3's CORRECTED_SINCE text. The kill-left reproducer still failed: iteration 3's
    code accepted the replay after the block was removed (`(0, '')` under `--check`).
- **(b) Production path? Yes.** The tests drive `autobook.cli.main` for `trial mine`,
  `rules accept`, `review-file` and `decide --from` on real files in `tmp_path`, plus the
  library `rule_staleness.stale_rules` and the real `rules.classify(..., not_auto=…)`. There
  are no mocks or stand-ins.
- **(c) Fixture includes the fault? Yes.**
  - The corrected row is a real `method = 'rule'` row (seeded pending with `sqlite3`, the
    brief's stated seam, since nothing writes such rows before #232). Its correction is
    recorded by the real `decide`.
  - The kill-left state is the acceptance record deleted, as 246's own tests make it.
  - The removed block is a real edit of the rules file.
  - The user-labelled rules are real `[[rule]]` tables that `rules.load` accepts.

## Commit-ready

Each of these was run through `./engine/nox.sh` with `PDCA_WORKTREE` set to the worktree:

- `nox -s fmt -- --fix` (ruff 0.14.2 format plus check `--fix`): "82 files left unchanged",
  "All checks passed".
- `nox -s gate`: success, covering fmt, lint, mypy `--strict`, tests (2898 passed, 15
  deselected), licences, typos and docs lint.
- `engine/scripts/check-threat-model-touch.sh` (T2): passes.

C4-testenv-collect (Docker image build plus `pytest --collect-only`) I did not run. The test
file's imports are identical to iteration 3's, which passed that gate.

## Housekeeping

- I wrote one scratch file outside the harness roots by mistake: `/tmp/iter4-src.diff`, a copy
  of the src diff. I did not delete it (cleanup is not mine).
- Scratch files in the bundle directory: `iter4-src.tmp.diff`,
  `test_rule_staleness.iter4.tmp.py`, `gate.tmp.log`, `verify.tmp.log`, `all.tmp.txt`,
  `red-failed.tmp.txt`, `.patch-recheck.diff`. The last is a fresh `git diff HEAD --binary`
  of the final worktree, and it is byte-identical to `patch.diff`.
- I ran `git add -N` in the worktree for the two new files, so `git diff HEAD` includes them
  in `patch.diff`.
