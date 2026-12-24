# Adversarial review — issue 236 / document-private-review-loop

One refutation landed: the new test fails in the project's own CI on Python 3.14. The production change itself held up.

- NEEDS-HUMAN [impl] — `tests/test_review_loop.py:102`: `test_decide_help_says_the_file_must_be_private` **fails under the repo's CI environment on Python 3.14**. `.github/workflows/ci.yml:29` sets `FORCE_COLOR: "1"` for every job, and the matrix (`ci.yml:72`) runs 3.14. There argparse colours its help even into a pipe, and `Shell` passes `os.environ` on unchanged (`tests/test_review_loop.py:42-46`). The help then holds `\x1b[1;36m--from\x1b[0m \x1b[1;33mFILE\x1b[0m …`, so the literal `--from FILE the saved review file; …` is not found.
  - Reproduced at `$PDCA_TARGET` on 3.14: `FORCE_COLOR=1 pytest tests/test_review_loop.py` gives 1 failed, 3 passed. Without the variable, 4 passed.
  - It is new with this patch: the rest of the suite passes on 3.14 with `FORCE_COLOR=1` (3175 passed, 1 skipped because `fava` is not in my environment). On 3.13 with `FORCE_COLOR=1` the new module passes.
  - Fix: set `NO_COLOR="1"` in `Shell.env`. Checked: with both variables set, all 4 pass.
- **Unwarranted claim in `check-gates.json`:** the C4-ci `pass` does not show that CI will be green. That gate ran on 3.14.4, but its log shows no colour output, so `FORCE_COLOR` was evidently not set. C4-verify has the same blind spot.

Attempted and not refuted:

- **Red→green.** Re-run in a scratch copy with `src/autobook/cli.py` from the base commit: 3 failed, 1 passed, each on an assertion and not an error, the same as `gate-logs/C4-verify.log`. With the fix: 4 passed. The test takes the command from the real `--help` output (`tests/test_review_loop.py:106`) and runs it through `/bin/sh` and `autobook.cli.main`, so it exercises the production path.
- **Help layout.** At `COLUMNS=30` all 4 tests pass; the raw description (`src/autobook/cli.py:190-191`) keeps the command on one line. In coloured 3.14 output the description, command included, carries no escape codes.
- **Weakened check.** `src/autobook/pipeline/handback.py` is untouched, and case 4 still gets exit 5 on a `0644` file.
- **Documents against criterion 5.** `docs/design/architecture/06-runtime-view.md:51-68` has every item asked for (reason, command, new file or `chmod 600`, location and fallback, never directly in `/tmp`, deletion), agrees with proposal 0005 §12, and ch.5 links to it.

Noted, no action asked:

- `src/autobook/cli.py:124` ("This command makes it 0600") does not hold in a directory with a default POSIX ACL, where the kernel ignores the umask. With `setfacl -d -m g::r-x,o::r-x DIR`, a file created under `umask 077` came out `0644`. `decide` still refuses such a file, and the recommended `$XDG_RUNTIME_DIR` or `mktemp -d` directory normally has no default ACL. The brief fixed this wording and command.

<!-- pdca:leaf-complete -->
