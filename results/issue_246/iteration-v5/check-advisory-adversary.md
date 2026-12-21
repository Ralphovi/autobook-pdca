# Adversarial review — issue 246 / rules-accept-writer (iteration v5)

Scope: `patch.diff` against the target at `$PDCA_TARGET` (pre-fix base `769566e`, patch applied),
`brief.md`, `check-gates.json`, and `gate-logs/`. I did not read `build-notes.md`.

## Evidence (red→green)

- I could not re-run the suite here because the sandbox has no `beancount` and no `scikit-learn`. `rule_accept` imports `mining`, which needs scikit-learn. I judged the proof from the frozen log instead, as #403 allows, so the verdict does not rest on the missing toolchain. In `gate-logs/C4-verify.log`, the green leg is "666 passed" (line 21) with no skips. The red leg is "211 failed, 455 passed" (line 9482). The red failures include every A7 signal row, for example `test_a_signal_before_the_commit_takes_the_write_back[SIGINT-write]` at line 6803, plus the A9 `trial mine` store rows and the A8 under-the-lock rows. The signal rows really run in a subprocess. The process sends itself the signal with `os.kill(os.getpid(), …)` (`tests/test_rules_accept.py:2213-2296`), and a `KeyboardInterrupt` is only one of the parameters. So the signal rows exercise the production handler and are not a mocked-away version of it.
- I checked whether the test hooks mirror production, and they do not replace it. The injector wraps `os.write`, `os.lseek`, `os.ftruncate`, `_record`, `_RulesFile.check` and `Store.transaction`, and each wrapper calls through to the real function. The A6(d)/A7 offset assertion (`tests/test_rules_accept.py:1198-1205`) fails if anything other than `lseek(fd, 0, SEEK_CUR)` moves the offset. It also fails on any `read` or `fdopen` call on the descriptor. The single-write assertion is at `:598`.

## Attempts to refute the fix (none of them broke it)

- **Take-back cuts a save made after the write.** The take-back is at `src/autobook/pipeline/rule_accept.py:600-615`. It cuts only when four things hold:
  - the offset gives `0 < written ≤ len(B)`;
  - the write's own count agrees with the offset, or the write never returned a count;
  - `samestat` holds for the path;
  - one `pread` of `len(before + B[:w]) + 1` bytes is exact.

  I tried several saves against this. A same-length save after a short write keeps `B[:w]` but differs earlier, so the `pread` does not match and nothing is cut. A shorter save before the write moves the offset; the offset then disagrees with `_written`, or the content differs. A save by rename fails `_is_named`. I found no input that cuts a save. The only byte pattern that could fool it is one where `S + B[:w] == before + B[:w']`, which needs B to repeat with period `len(before) - len(S)`. That is the "cannot be told apart" case the brief accepts.
- **The take-back runs without the lock, or after another run's record.** If the transaction ended (SQLITE_FULL), the inner handler skips the take-back (`:379-380`). `_settle` then takes the lock again and cuts only if the block's rules are disjoint from the acceptance records (`:434-436`). I interleaved run B between A's ROLLBACK and A's second lock:
  - B records A's rules as present-and-equal. A then leaves the file alone.
  - B appends its own block. A's `pread` of len+1 sees B's first byte, so A does not cut.

  Both states can be replayed. I could not break it.
- **Lines decided before the lock.** `_plan` runs again under `BEGIN IMMEDIATE`, against `store.accepted_rules()` (`:362`), before `target.check(b"")` (`:365`). So when another run has accepted the same file first, this run refuses with exit 5 (already accepted) rather than exit 2 (changed), as A8's two-run row requires. I could not break it.
- **Signals.** I looked at three points:
  - **A signal between the end of the body and COMMIT.** The handler `_handle` (`:492-496`) drops any signal once `settling` is set or the transaction is closed. A real signal handled in `Store.transaction`'s generator after the `yield` block and before `COMMIT` (`src/autobook/staging.py:571-577`) raises without the generator's ROLLBACK. `_settle`'s in-transaction branch (`rule_accept.py:420-428`) then takes the write back and rolls back.
  - **Test coverage of that path.** The test's "before-commit" hook (`tests/test_rules_accept.py:2286`) sends the signal *inside* the real transaction, so it covers the other `_settle` branch: re-lock after ROLLBACK. The in-transaction branch is still covered, by the `commit-left-open` row (`:1697`). Both paths are correct and both are tested.
  - **A second signal arriving before `settling` is set.** At `:375`, `:383` and `:390`, `settling = True` is the first statement of each `except` block. In CPython 3.11+ the instructions before that store do not check for pending signals. I found no reachable failing case.
- **Wrong reason chosen after the take-back.** `_told` (`:439-455`) uses `named_now` (`:619-644`). I tried the case where a short write stops before the first rule id and the file does not load. `ends` uses `_written` or the offset the take-back recorded, so the reason is "does not load" (CHANGED_UNLOADABLE), as A7 requires. I found no path where both `_written` and `_end` are `None` after a write has happened: the take-back always runs in the inner handler, because the transaction is still open after a write failure.
- **Prefix safety.** With the key order in `_rule_text` (`:328-343`), `target` is last and quoted. A prefix that ends partway into a later value, such as `coverage = 3` of `31`, is inside the `{ … }` inline table, so it does not parse. I found no prefix that loads as a rule that differs from the intended one.
- **`open_current` now accepts version 2 or 3** (`staging.py` `open_current`). A store at version 2 is returned as it is and nothing is written. `accepted_rules` and `rule_rejections` return empty below version 3. I found no regression for `decide`.

## Findings

- Not a NEEDS-HUMAN item; advisory nit, take or leave. At `src/autobook/pipeline/rule_accept.py:529-542`, the rules file is opened with `O_RDWR|O_APPEND` whenever there is an `a` line. As a result, two kinds of rules path that are "not a private regular file of the user" (A5) get a different reason depending on whether the file has `a` lines:
  - **A directory** (for example a mistyped `--rules ~/.config/autobook`). `open` fails with EISDIR, so the reason is `cannot read or write the rules file; nothing was changed`. An `x`-only file opens the same directory read-only and gets `the rules file is not a private file of yours …`.
  - **Another user's file.** `open` fails with EACCES and gives UNREADABLE, where the read-only path reports NOT_PRIVATE.

  In every case the exit is 2, nothing is changed, nothing leaks, and `--check` gives the same reason as the real run. The text is still true, so this does not break the contract.

Attempted to refute: the take-back's cut rule (same-length, shorter and rename saves, before and after the write), the lock and replay interleavings, under-the-lock decisions, the signal windows (including a signal between the body and COMMIT, and a second signal), how the reason is chosen, prefix safety, and the open-path change for version 2. Could not refute any of them. Nothing here needs a human decision.

<!-- pdca:leaf-complete -->
