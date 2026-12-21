# Adversarial review: issue 246 / rules-accept-writer

**Evidence re-run.** I ran `tests/test_rules_accept.py`, `tests/test_staging.py` and `tests/test_rule_candidates.py` against `$PDCA_TARGET/src` with the PDCA instance venv. All 280 passed. The red leg comes from `gate-logs/C4-verify.log`: 134 of 589 tests fail on the reverted tree. They fail on exit codes, reasons and records, not on collection errors. The tests drive the production path through `cli.main([...])`, not a copy of it. The A6(d) injector wraps `os` as `rule_accept` sees it, and `_assert_content_read_last` blocks a vacuous pass (`tests/test_rules_accept.py:1069-1073`).

**Two findings.** I ran a probe test for each one in my sandbox (`probe/test_probe.py`), using the repo's own `World` harness.

- NEEDS-HUMAN [impl] — In one case the exit-2 message says "nothing was changed" while the rule is still live in the rules file. The cause is `src/autobook/pipeline/rule_accept.py:495-498`: `left` is true only when `end == len(found)`. Any change in the file's length after the write therefore makes `_told` (`:377-378`) choose `CHANGED`, even when F still ends with B.
  - **Failing case:** after `os.write`, an editor that has reloaded the file saves it in place, with B still at the end and an earlier hand-written line made shorter. The final check correctly raises `_ChangedError`. `_cut` correctly leaves the file alone (`:535-536`).
  - **Result:** exit 2 with `the rules file changed while the rule was being added; nothing was changed or recorded: run the same command again`. In the probe, `F.endswith(B)` is True and `recorded == []`.
  - **Why it matters:** the brief (A7, "What the user is told") requires `CHANGED_LEFT` whenever "F holds B at exit". The new ch.14 row also claims "the exit-2 message says when the rule may have been left". Meanwhile the rule is loaded by `rules.load` and classifies rows, but it has no acceptance record. A user who believes the message may never re-run, so the record and provenance stay missing.
  - **Suggested fix:** decide `left` from whether the path is still the same file and F ends with `added[:written]`, whatever the file's length. Add this "save after the write that keeps B" row to the A6(d)/A7 tests. Their current fixtures all assert `b"mined-" not in saved` (`tests/test_rules_accept.py:1199`), so they never cover a save that keeps B.
- NEEDS-HUMAN [impl] — A re-run after a successful accept gives the wrong reason when the user has since edited the accepted rule.
  - **Cause:** `_additions` (`src/autobook/pipeline/rule_accept.py:206-213`) runs before `_refuse_accepted` (`:304`, and `:141` for `--check`). So the "differs" refusal wins over the "already accepted" one.
  - **Failing case:** accept ZETA, change its `auto = false` to `auto = true` by hand in `rules.toml`, then run the same candidate file again. The result is exit 5 with `candidate file line 9: the rules file holds another rule with this candidate's ID`, not `the rule is already accepted`.
  - **Why it matters:** brief A8 says "A re-run after a successful accept refuses the whole file with exit 5, the line number, and a reason saying the rule is already accepted", and puts the acceptance-record case first in its four-case list. #243 is meant to build on that refusal. Hand edits to accepted rules are expected (A4: "Nothing in Autobook ever raises a written `auto = false`" implies the user may). Exit code and parity with `--check` are right; only the reason is wrong.
  - **Suggested fix:** check the acceptance records for the accepted lines before deciding "differs". The existing test (`tests/test_rules_accept.py:1844-1854`) only covers the rule being unchanged or removed, never edited.

**Attempts that did not refute the fix:**
- **Final-check order.** `_is_named` → `os.stat`, then a single `os.pread(len+1)`, last before COMMIT (`rule_accept.py:463-471`). v2's content-then-identity gap is closed.
- **Take-back after a save before the write** (`_cut`, `:540-545`). Where S+B does not load, the cut lands at `end - written`, so F == S. Where it loads, B is left and the message is `CHANGED_LEFT`.
- **A save that shortens or lengthens the file around the write.** `len(found) != end` leaves the file alone, so no save is cut.
- **Saves by rename and a retargeted symlink between check, write and final check.** The write goes to the orphaned inode, `samestat` fails, F == S, and the message is `CHANGED`. This is correct.
- **COMMIT failure that leaves the transaction open.** `_settle` takes B back, then calls `rollback` (`:355-363`).
- **COMMIT failure where SQLite auto-rolls back, or a store that is busy on re-lock.** The error is suppressed, B stays, and the message is `STAGING_LEFT`. A re-run repairs it.
- **Interrupt before `os.write`, or before `_written` is assigned.** `lseek(SEEK_CUR)`/`_cut` correctly finds nothing of ours, or a short prefix.
- **Short-write prefix property.** B always starts with `\n`. The key order is id → created-by → … → target, and every prefix with an open quote or inline table fails to load. The test enumerates every k (`tests/test_rules_accept.py:1594`).
- **`auto` bar arithmetic.** `Fraction(str)` is exact, so there is no float issue at a bar that is met exactly.
- **TOML escaping.** JSON escapes are a subset of TOML's, and DEL, U+2028 and U+202E become `\U` escapes.
- **Store parity between `--check` and the real run** (not private, unknown version, x-only file): both raise the same `StoreError`.
- **Rejections.** `INSERT OR REPLACE` means an old `x` file run again does not hit an IntegrityError.
- **Changed existing tests.** Weakening `tests/test_rule_candidates.py:831-839` (dropping the `open_current`/`sqlite3.connect` guards) is justified by the scope change (A9). The new A9 rows cover the "writes nothing" property instead.

**Verdict:** the core ordering and the "no record without its rule" invariant held under every interleaving I tried. Both findings are about what the user is told, not about data, and the builder can fix both by iterating.

<!-- pdca:leaf-complete -->
