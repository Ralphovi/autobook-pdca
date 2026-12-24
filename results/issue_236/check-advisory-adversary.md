# Adversarial review: issue 236, round 4

**Result: I could not refute the fix.** No implementation defect found. One scope question for the human, and three minor notes.

## For the human

- NEEDS-HUMAN [human] — `docs/design/architecture/06-runtime-view.md:51-84` and `src/autobook/cli.py:119-150`: the text has outgrown the brief's scope. The brief asked for "one short passage" in 6.1. After three rebuilds it is 35 added lines there plus a help description of about 30 lines, much of it on default ACLs, `setfacl -b`, `/dev/shm` and `$TMPDIR`. Those statements held when replayed (below), so this is not a correctness finding. Decide whether an architecture chapter and a `--help` should carry this much rare-case troubleshooting, or whether the ACL and `/dev/shm` parts should be cut or moved. Another rebuild for further rare cases would make it longer.

## Attempted and not refuted

- **Red→green evidence** (`tests/test_review_loop.py`). Replayed on copies of the target with Python 3.11 and 3.14: 10 passed with the fix; 9 failed and 1 passed with only the `src/autobook/cli.py` hunk reverted. This matches `gate-logs/C4-verify.log`. The one green in both legs is `test_a_plain_redirection_is_still_refused_until_chmod_600`, the guard the brief declares as case 4. The reds are assertion failures, not errors.
- **Production path.** The tests take the command line out of the real `review-file --help` and run it with `/bin/sh` through `autobook.cli.main`. Nothing is mocked and no command is copied into the test in its place, so a wrong command in the help would fail.
- **Earlier CI failure (round 1).** With `FORCE_COLOR=1` on 3.14 the module passes. It also passes with `COLUMNS=30` and `COLUMNS=200`.
- **Earlier directory and ACL failures (rounds 1 to 3).** I ran both `sh` blocks of `docs/design/architecture/06-runtime-view.md` as written, with only `/dev/shm` replaced by a scratch tmpfs directory, because `/dev/shm` is read-only in this sandbox. Shells: `sh`, `bash` and BusyBox `sh`. Parent directory: no default ACL, a plain one, one with a named entry, and one with `u::r-x`. The new directory was `0700` every time. Without an ACL the file was `0600` and accepted. With one it was refused, and the help's `chmod 600`, or `setfacl -b FILE && chmod 600 FILE` for the named entry, led to exit 0.
- **Weakened check** (`tests/test_review_loop.py:183`). `src/autobook/pipeline/handback.py` is not in the diff, and a `0644` file still gives exit 5.
- **Consistency.** The command in 6.1 is identical to the one in the help.

## Not verified

- The refusal for a file system `decide` does not accept (`src/autobook/pipeline/handback.py:191`) was not replayed: the sandbox does not allow mounting one. The advice for it, to copy the file elsewhere, is tested only against an ACL refusal (`test_a_copy_elsewhere_clears_what_the_commands_do_not`); for the file system the test checks the wording only. `zsh` is not installed here.

## Minor notes, no action requested

- `docs/design/architecture/06-runtime-view.md:82-84` tells the user to run `decide`, then delete the file. That is right as built, since the CLI has no `apply` yet. Step 5 of the table above it uses `apply --from FILE`, which needs the same file, so the sentence must change when the writer lands (build step 5).
- The same sentence, and `src/autobook/cli.py:148-149`, do not say "once `decide` succeeds". A user who deletes the file after a parse error (exit 5 with a line number) loses the edits.
- `needs_setfacl` skips two of the ten test cases where `setfacl` is missing. They ran in the C4-verify log (10 passed), but a runner without the `acl` package would skip them and stay green.

<!-- pdca:leaf-complete -->
