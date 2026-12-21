# Adversarial review: issue 246 / rules-accept-writer (iteration 6)

Scope: the iteration-5 carry-forward fixes P1 to P3 (and the optional C5) in
`src/autobook/pipeline/rule_accept.py`, checked against brief A5 and A7. I ran probes on
the target with the instance venv. Every scratch test is in this leaf's cwd (`probe/`).

- NEEDS-HUMAN [impl] — **P1's `_got_in` heuristic picks the wrong A7 reason when the write count is unknown and the file holds nothing written** (`src/autobook/pipeline/rule_accept.py:680-691`, used at `:665-668`). When the write returned no count (`_written is None`), `_got_in` looks for the longest start of the block that the file ends with. The block always starts with `\n` (`_rule_text` begins with `""`, `:331-332`). So any file that does not load and ends in a newline counts as "holds what was written".
  - **Concrete failing case (reproduced, `probe/test_probe.py::test_rename_save_after_write`).** Three `a` lines. The one write gets half of B in and then raises `OSError(ENOSPC)`, which is the brief's write-then-raise model. Then an editor saves by rename a file `S` that does not load and contains no byte of B. F == S, which is correct. But stderr is `CHANGED_UNLOADABLE` ("…fix or remove the end of the rules file…"). Brief A7 calls for `CHANGED` ("nothing was changed or recorded: run the same command again"), because F does not load, does not end with `B[:w]` and holds no rule ID of B.
  - **Control.** The same case with the short count returned instead of raised gives `CHANGED`, as it should.
  - **Harm.** The user is told to delete the end of their own save, which holds nothing of B.
  - **Weak test.** I installed a mutant through a pytest plugin (`probe/mutant_plugin2.py`) that forces "held = True" whenever the count is unknown and F does not load. The whole of `tests/test_rules_accept.py` stays green under it. No test covers "does not load and holds nothing written" when the count is unknown. So the P1 test (`tests/test_rules_accept.py:1624-1676`, `enospc` rows) cannot tell a correct `_got_in` from this over-broad one.
  - **Severity.** Low in practice. On Linux a regular-file `write` that got bytes in returns a short count; it does not raise. So the `_written is None` path with a non-zero offset is mostly reachable through the injected model the brief requires.
  - **Fix.** Make the suffix match require more than a single leading `\n`. For example, require at least the `\n[[rule]]` header, or bound `w` by `end - len(found)`-style reasoning. Then add the rename-save row (and an in-place variant) as a negative test.
- **P2 (signal during a failed COMMIT): attempted to refute; could not.**
  - `committing` is set as the last statement of the body (`:387`). `_handle` holds the signal rather than raising it once `committing` is set (`:510-513`). `settling` is set before `_settle` on the `Exception` path (`:389`), and the held signal is raised only after the take-back (`:391-392`).
  - Before `:387`, a signal raises outside the inner `try`. `Store.transaction` then rolls back (`staging.py:573-576`), and `_settle` takes the lock again and checks for records before cutting (`:442-444`). That leaves a consistent state.
  - The settrace reproducer (`tests/test_rules_accept.py:2522-2561`) injects a signal before every traced line after the failure.
- **P3 (directory or another user's file as `--rules`): attempted to refute; could not.**
  - `_check_named` stats the path, following a symlink, and runs `check_private` before the `O_RDWR` open (`:553`, `:711-725`).
  - My probe with a `0700` directory as `--rules` gives exactly `NOT_PRIVATE`.
  - `--check` goes through the same `_RulesFile.opened`, so it gives the same reason.
  - A missing path still gives `MISSING`. That covers A2's `x`-only row too, because `_check_named` runs whatever `writable` is.
- **C5 (optional): not done.** `_Signals.catch` still skips installing handlers off the main thread (`:491-492`). The sign-off made this optional, so I am not raising it.
- **Evidence.**
  - C4-verify shows red on the reverted base (232 of 687 failed) and green with the fix (`gate-logs/C4-verify.log`). C4-ci shows 2846 passed.
  - I did not re-run the red leg. I re-ran the whole accept test file under two mutants: the first (`mutant_plugin.py`) was caught, the second (`mutant_plugin2.py`) was not, which is the finding above.
- **Docs.** The diff contains no "until #38" or "closed by #38". W3 is worded as "SIGKILL, power loss, or any signal the command does not catch" in each place I checked.

<!-- pdca:leaf-complete -->
