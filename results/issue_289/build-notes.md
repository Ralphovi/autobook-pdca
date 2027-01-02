# Build notes: issue 289, private directory before the command

Base: `main` at `7d10819`. "Old" line numbers are on that commit, "new" ones are in the
patched tree.

## Changes

- `src/autobook/cli.py`, `_REVIEW_FILE_HELP` (old :148-165, new :148-167)
  - The 0700-directory paragraph moved from below the command (old :159-161) to above it
    (new :152-154). "Create it in" became "Create FILE in", because "it" has no file to
    point back to in that position.
  - The claim "This command makes it 0600" now carries the caveat in the same sentence,
    ending in the colon that runs into the command (new :156-159).
  - The paragraph below the command that held the caveat (old :163-164) is now only
    "Check the file before you edit it. This records nothing:" (new :165). I didn't keep a
    second copy of the caveat.
- `docs/design/architecture/06-runtime-view.md` §6.1 (old :51-88, new :51-93)
  - New order: privacy requirement (:51-54), 0700 directory with `$XDG_RUNTIME_DIR` and the
    `/dev/shm` fallback (:56-75), qualified 0600 claim (:77-80), command (:82-84), then new
    file, check, decide and delete (:86-93).
  - The `cd "$DIR"` block now comes before the redirection, so the fallback works when the
    chapter is followed top to bottom.
  - Kept: the reason for the closed file-system list, and the reason not to use a bare
    `mktemp -d`. The `chmod 700` explanation stays next to its block (:73-75).
  - No test reads this file, so please read it at review.
- `tests/test_review_loop.py` (new :163-179): a helper for the collapsed help text above
  the command, and one test per criterion point. `COMMAND` and the existing tests are
  unchanged.

## A choice in the tests

My first version asserted the new wording ("Create FILE in ...", the whole qualified
sentence). It was red on `main`, but partly because those strings didn't exist there at all.
Each test now first asserts a phrase that `main` already has below the command, so the red
comes from position. The second test also asserts "This command makes it 0600, unless a
default ACL", which ties the claim to its qualification.

## Wording to weigh

"unless a default ACL of the directory overrides the umask" reads as "0600 isn't promised
there". Strictly, a default ACL always takes the umask's place, and the mode can still come
out 0600 if the ACL grants group and others nothing.

## Evidence

- Red/green through `engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` set to my output
  directory: 12 passed with the fix. With the production hunks reverted, 2 of 12 failed (the
  two new tests, each on its first assertion). Verdict: C4 PASS.
- `nox -s gate` in the worktree: success (fmt, lint, types, 4894 passed and 15 deselected on
  Python 3.14, licences, typos, docs). I rewrapped and reworded ch.6 slightly after that run,
  then reran `nox -s docs typos` (success).
- The target's pre-commit hooks (gitleaks and the machine-local-file guard) were not run.
  The patch adds no secret and no such file.

## Refuting the test

- **(a) Genuine red?** Yes. With the fix reverted both new tests fail, as above.
- **(b) Production path?** Yes. The tests run `autobook review-file --help` in a subprocess,
  through `autobook.cli.main` from the worktree's `src/`.
- **(c) Fixture includes the fault?** Yes. The fault is the order of the real help text,
  which is what gets read. That the caveat is true is covered by the existing
  `test_the_advice_on_the_reason_decide_names_clears_the_refusal`, which sets a real default
  ACL and gets a 0644 file from the `umask 077` command. All 12 tests ran, none skipped.

## Harness friction (for Act, not part of the patch)

- `run-verify.sh` failed at first with exit 77: `lib/sync_deps.py` writes a lock file next to
  the stamp in the instance `.venv`, which is read-only in the builder sandbox. I set the
  script's own `PDCA_DEPS_STAMP` override to `.nox/pdca-deps.json` in the worktree, a copy of
  the real stamp, so nothing was installed.
- I ran `nox -s gate` directly, not through `engine/nox.sh`. That wrapper marks untracked
  files intent-to-add, and `git status` showed sandbox placeholders (`.claude/*`,
  `.mcp.json`) as untracked in this worktree.
