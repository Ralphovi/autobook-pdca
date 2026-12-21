# Build notes — issue 246 / rules-accept-writer, attempt 7

These notes are for the human at sign-off; the reviewer does not see them.

## Starting point and scope

This attempt answers the iteration-6 carry-forward: "Change only
`src/autobook/pipeline/rule_accept.py` and its tests … Nothing else changes."

- I applied `iteration-v6/patch.diff` to the worktree at the folded base `769566e`. It
  applied cleanly, and I staged it as the baseline.
- I then changed **only** `src/autobook/pipeline/rule_accept.py` (+49 / −19 lines against
  v6) and `tests/test_rules_accept.py`. `git diff --stat` against the v6 index lists
  exactly those two files.
- `patch.diff` is the whole change against `769566e` (`git diff --binary 769566e`,
  245,985 bytes; v6 was 239,395). It applies with `git apply --cached --check` to a
  `769566e` index.
- `results/issue_246/test_rules_accept.py` is refreshed and is byte-identical to
  `tests/test_rules_accept.py`.

Line numbers below are on the target tree (base `769566e` plus this `patch.diff`).

## Item 1 — `_got_in` with the write count unknown (T5 + adversary P1)

**Defect.** When the write raised instead of returning a count (`_written is None`),
`_got_in` took the longest start of the block B that F ends with. B always begins with
`\n`, so any F that does not load and ends with a newline counted as "holds what was
written". The user was then told to fix or remove the end of their own save.

**Change.** In `rule_accept.py:694-723`, a suffix match now counts only from
`least = B.find(b"[[rule]]") + len(b"[[rule]]")` onwards. That covers the line feed (or
two) that B begins with plus the whole first `[[rule]]` header, as the human decided.

- The bound is the `start` argument of the existing `rfind` loop:
  `added.rfind(found[-1:], least - 1, limit)`. So the loop never even looks at a shorter
  start.
- `_HEADER = b"[[rule]]"` is at `rule_accept.py:115-116`.
- The known-count path is unchanged (`_got_in` returns `_written`; `named_now`,
  `rule_accept.py:689-690`). The carry-forward limits the fix to the unknown count.
- `_got_in` only chooses the message. It never decides a cut: `take_back`,
  `rule_accept.py:634-665`, is untouched.

**Tests.** `test_a_save_holding_nothing_written_is_not_told_to_hold_it_where_the_count_is_unknown`
(`tests/test_rules_accept.py:2142-2206`), 8 rows:

- **Way of saving:** in place (same inode) or by rename (`os.replace` over the path).
- **Saves:** both do not load, end in `\n` and hold nothing written. `version = [\n` is
  the reviewer's exact case. The other is the hand-written rule's `target =` emptied.
- **Where the one write stops:** inside the first header (`\n[[r`, the reviewer's four
  bytes) or in the second rule's id (the adversary's half-block case).
- The write is the real `os.write` of B[:w], then `OSError(ENOSPC)` (`_cut_short`,
  `tests/test_rules_accept.py:2010`). The save lands after that, before the take-back.

Each row asserts:

- exit 2 and `CHANGED`;
- F == S byte-for-byte, the store byte-identical, nothing recorded;
- the offset is never moved except by the write;
- the user's own broken file is then refused with `INVALID` by `--check` and by the run;
- once mended, the same candidate file takes all three rules.

**Accepted trade-off of the prescribed mechanism (verified by running it).** With the
count unknown, a W4 save followed by a write that got fewer bytes in than the header
(e.g. `\n[[r`) is now told `CHANGED` instead of `CHANGED_UNLOADABLE`. Re-running then
gives `INVALID`, the iteration-5 P1 symptom, for w ∈ [1, 8].

- I checked this with a temporary 4-byte row in the W4 matrix, removed afterwards and
  not in the patch. The `enospc` rows got `CHANGED` (3 failed against a
  `CHANGED_UNLOADABLE` expectation). The `returns` rows were right (3 passed).
- Reach: on Linux a regular-file `write` that got bytes in returns the short count, as
  the adversary also noted. An interrupt that loses the count gives `interrupted`, so
  `_got_in` is not consulted. So this band is reached through the brief's
  write-then-raise model, not through anything I know of on a real host.
- The brief's W4(ii) row "B[:w] stops before the first rule id" uses w = 14 (past the
  header), so it still gets `CHANGED_UNLOADABLE`.
- **Option for the human (not shipped).** It would count a shorter match where the path
  still names the descriptor's file and its length equals the offset the write left (the
  adversary's alternative, "`end - len(found)`-style reasoning"). Sketch, 3 lines in
  `_got_in`:
  ```python
          least = header + len(_HEADER)
  +       if self._is_named() and len(found) == end:  # the file as the write left it
  +           least = 1
  ```
  This would close the trade-off. A rename save is another file, and an in-place save
  after the write almost always changes the length. But it re-admits a match on the
  leading `\n` alone in that sub-case, which the carry-forward says must not count. So I
  followed the decision as worded and left the choice to you.

## Item 2 — another run recorded some of B's rules in the `SQLITE_FULL` gap (T3 FAIL)

**Defect.** SQLite ended the transaction itself on a real `SQLITE_FULL` and gave the lock
up. If another run then recorded one of B's rules, `_settle` correctly left the append.
But the message was `STAGING_LEFT` ("run the same command again to record it"), and
that re-run is refused whole by A8 (exit 5).

**Change.**

- `_settle` (`rule_accept.py:436-462`) now returns whether it left the append because
  `plan.appended` intersects the acceptance records it read under the re-taken lock. The
  value is set inside the `with` and returned after it. So a failing `COMMIT` of that
  read transaction, which `suppress` swallows, cannot drop it. That would happen with a
  `return True` inside the `with`.
- `_commit` passes it on (`rule_accept.py:401-406`).
- `_told` (`rule_accept.py:465-478`) gives the new fixed reason `STAGING_OVERTAKEN`
  (`rule_accept.py:152-159`) for a staging failure when that is set. The reason says to
  mark `a` only the lines whose rules are not accepted yet, then run the command again.
- The interrupted and held-signal paths still say `interrupted`, as the brief requires.
  The store-cannot-be-had branch still says `STAGING_LEFT`, since the run cannot know.
- A8's whole-file refusal (`rule_accept.py:282-284`) is unchanged.
- The module docstring gets one sentence on this (`rule_accept.py:36-38`).

**Tests.** `test_a_full_disk_that_ends_the_transaction_takes_back_only_an_unrecorded_append`
(`tests/test_rules_accept.py:1827-1901`) now has three rows:

- `alone`: unchanged.
- `another-run-records-one`: new. Run 2's file marks only the POWER line `a`.
- `another-run-records-all`: v6's row; it now expects the new reason.

The `SQLITE_FULL` is SQLite's own: a page cap on run 1's connection, asserted
`seen == [("SQLITE_FULL", False)]`. Run 2 is a real nested `rules accept` in the gap.
After run 1 exits 2 with `STAGING_OVERTAKEN`:

- F still holds the whole block and only run 2's rules are recorded;
- the unchanged file is refused with exit 5 `ALREADY` by `--check` and by the run, and
  both files stay byte-identical (A8 unchanged);
- following the message (recorded lines set to `?`) exits 0, appends nothing, records
  the rest, and records OMEGA's rejection.

**Rejected alternatives.**

- Re-reading staging in `_told`: this needs a second lock and races other runs. The
  observation made under the lock in `_settle` is the authoritative one.
- Skipping recorded lines in A8: the brief puts this out of scope, and the carry-forward
  says A8 stays.
- Listing the accepted line numbers in the message: about 10 more lines and a message
  format the brief does not define. `--check`, or the refused re-run, already names such
  a line (exit 5 with its number).

## Docs not changed (by instruction) — follow-up for you

ch.5 "What the user is told" (`docs/design/architecture/05-building-block-view.md:1743-1748`)
still says that where rules may be left, the call "says to run the same command again to
record them". The overtaken case is now the one exception. Possible one-sentence
addition, for you to take or defer:

> Where staging failed and another run has recorded some of the block's rules
> meanwhile, the same file would be refused as accepted, so it says to mark `a` only
> the lines whose rules are not accepted yet.

ch.14 (`14-threat-model.md:81`, "where another run recorded one of the rules meanwhile,
the append stays") and `.oss-scanner/threat_model.md` stay accurate. The module
docstring states it.

## Refuting my own tests

- **(a) Genuine red? Yes.**
  - *Reverted base (C4-verify):* `engine/scripts/run-verify.sh`, run with `PDCA_BUNDLE`
    and `PDCA_WORKTREE`, reverts the production hunks. Result: "C4 PASS — red without
    the fix (241 of 696 failed), green with it". All 11 rows of the two tests are among
    the failures.
  - *v6's writer:* I reversed only my `rule_accept.py` delta in place and re-applied it
    afterwards. The selection gave 10 failed and 1 passed:
    - the 8 new rows got `CHANGED_UNLOADABLE` instead of `CHANGED`;
    - the 2 overtaken rows got `STAGING_LEFT` instead of `STAGING_OVERTAKEN`;
    - `alone` passed, as expected, since that behaviour is unchanged.
  - *Adversary's mutant2:* I applied "held = True whenever the count is unknown and F
    does not load" to `named_now` (`rule_accept.py:690`) and then reverted it. The whole
    accept file gave 8 failed and 234 passed: exactly the 8 new rows. Under v6's suite
    the whole file stayed green against that mutant.
- **(b) Production path? Yes.**
  - Every row goes through `cli.main(["rules", "accept", …])` (`World.accept`,
    `tests/test_rules_accept.py:335-356`), then `rule_accept.accept`, `_commit`, and the
    real `_RulesFile.append`/`take_back`/`named_now`/`_got_in`, `_settle`, `_told`, and
    the real `staging.Store` on a real SQLite file.
  - Faults are injected only at the OS/SQLite boundary:
    - `os.write` does a real partial write, then raises;
    - the saves are real `write_bytes`/`os.replace`;
    - the `SQLITE_FULL` comes from SQLite under a page cap.
  - The writer is never stubbed or copied.
- **(c) Fixture includes the fault? Yes.**
  - The kernel really moves the offset by w, and `assert_offset_left_to_the_write`
    passes.
  - The ENOSPC is really raised from the write.
  - The save really replaces the bytes (same inode) or the path (rename) before the
    take-back's reads. Asserting F == S proves it landed and was kept.
  - The overtaken rows assert that SQLite really ended run 1's transaction and that run 2
    really committed records in the gap: `runs == [(0, "")]`, and the records are read
    back after reopening.

## Gates and commit readiness

All runs used the project's wrappers.

- `./engine/nox.sh test-3.14 -R`:
  - bundle test files: 696 passed;
  - full suite: 2855 passed, 15 deselected (`live_paperless`), 62.6 s.
- `./engine/nox.sh fmt -R -- --fix` (pinned ruff 0.14.2) reformatted only
  `tests/test_rules_accept.py`.
- After that, `fmt`, `lint`, `types` (mypy, 79 files), `typos` and `docs` all succeeded.
- The target's commit hook is a secret guard: `gitleaks stdin --redact
  --ignore-gitleaks-allow < patch.diff` found no leaks. The patch holds none of the
  machine-local files the other hook forbids.

## Housekeeping and items left open

- **Leftover file.** My `git apply --cached --check` against a pristine `769566e` index
  used `GIT_INDEX_FILE=<worktree git dir>/pdca-check.index`. That file is now at
  `/home/eddie/development/autobook/autobook/.git/worktrees/autobook.pdca-wt/pdca-check.index`,
  next to an older `patchcheck.index`. It is the worktree's git admin directory, which
  sits inside the primary checkout's `.git`, so strictly it is outside the two roots I
  was given. It is harmless and referenced by nothing. I did not delete it, since cleanup
  is the harness's.
- **Not changed (out of this carry-forward).**
  - C5 is still optional: signal setup at the CLI boundary is not done (`_Signals.catch`
    still skips installing handlers off the main thread).
  - Still open for you from v6's §6: C3 (the affected-path search for `handback.py` and
    `rule_pattern.py`), and the fitness-to-purpose check of W1–W4.
- No `NEEDS-HUMAN external dependency`: nothing beyond the brief's (none) was needed.
