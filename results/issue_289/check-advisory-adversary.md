# Adversarial review: issue 289

**Verdict: could not refute.** No NEEDS-HUMAN findings. One factual inaccuracy, carried over from the old text, is noted for information.

## Refutation attempts

- **Red→green evidence: holds, reproduced independently.** I ran `tests/test_review_loop.py` in a scratch copy with its own venv (beancount, scikit-learn, pytest, hypothesis). With the fix: 12 passed. With `src/autobook/cli.py` from the pre-fix commit: 2 failed, 10 passed, the same two tests as in `gate-logs/C4-verify.log`. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **"Each test is red on its own": holds.** `tests/test_review_loop.py:170` and `:176`. Moving only the directory paragraph (`src/autobook/cli.py:152-154`) below the command fails only the directory test. Moving only the ACL caveat (`src/autobook/cli.py:157`) below the command fails only the 0600 test. Neither hides the other.
- **Tautology or parallel copy: no.** `tests/test_review_loop.py:163-167` runs the real `autobook review-file --help` in a subprocess and splits the output at the command. It asserts that the command was found, so a missing command cannot pass silently.
- **Broken help hooks: none.** The `umask 077` and `decide --check` lines, the "For a file that exists already", "For its mode" and "For an ACL" advice, and "as described above" (`src/autobook/cli.py:173`) all still resolve. The existing tests that run those commands pass. The changed help lines are at most 79 characters wide.
- **Is the new 0600 caveat true? Yes.** `src/autobook/cli.py:156-157`, `docs/design/architecture/06-runtime-view.md:77-80`. In a `0700` directory that had inherited a default ACL, a redirection under `umask 077` made a `0644` file.
- **Chapter 6 order: matches the criterion.** The directory step and its `cd "$DIR"` (`docs/design/architecture/06-runtime-view.md:56-67`) and the ACL caveat (`:73-75`, `:78-79`) both come before the command (`:83`). The closed file-system list and the warning against a bare `mktemp -d` are kept. No test covers this order, as the brief says.

## For information, no action required for this issue

- `docs/design/architecture/06-runtime-view.md:73-75` says `chmod 700` is needed because a default ACL overrides "the mode `mktemp` asks for". I could not reproduce that. Under permissive default ACLs, with and without a named-user entry, `mktemp -d` still made a `0700` directory (ext file system, umask `022` and `000`). A default ACL replaces the umask, but the mode requested by the program still limits the result. The `chmod 700` is harmless and the instructions remain safe; only the stated reason is wrong. The pre-fix text made the same claim, and this patch moved and reworded it. If the paragraph is edited again, drop "and the mode `mktemp` asks for" and call the `chmod` a precaution.

<!-- pdca:leaf-complete -->
