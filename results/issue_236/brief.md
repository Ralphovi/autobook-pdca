# Brief — issue 236 / document-private-review-loop

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file.
> All line numbers are on `origin/main` at `eaa33ba`.

- **Slug:** document-private-review-loop
- **Defect:** Run by hand, `autobook review-file > review.txt` under the usual umask `022` makes a `0644` file, and `autobook decide --from review.txt` refuses it: "group or others have access to it (mode 0644, not 0600)", exit 5 (reproduced on 2026-12-22). Nothing tells the user beforehand. `autobook review-file --help` prints only its usage line, `decide --help` says only "the saved review file" (`src/autobook/cli.py:171-188`), and the architecture says a user can run the commands by hand (`docs/design/architecture/06-runtime-view.md`, end of 6.1's step table) without saying that the file must be private. Until the refusal, the file with its counterparty names is readable by every user of the machine.
- **Success criterion:** A new test module shows:
  1. `autobook review-file --help` exits 0 and its text, with white space collapsed, says that the file must be private (`0600`), gives on one line of its own the command that creates it so, `(umask 077 && autobook review-file > FILE)`, says that `FILE` must be a new file because a redirection keeps the mode of an existing one, gives `chmod 600` for a file that exists already, and names `decide --from`.
  2. `autobook decide --help` says that `--from FILE` must be private to the user (`0600`).
  3. The documented command works. The test takes the line that contains `umask 077` out of the output of `review-file --help` and runs it unchanged with `/bin/sh -c`, under umask `022`, against a synthetic store, in an empty working directory (so the file is really called `FILE`). `autobook` is found through `PATH`: a small script the test writes, which runs `autobook.cli.main` with the test's interpreter. The new file has mode `0600`, and `decide --from` on it exits 0.
  4. With the same store and umask `022`, a plain redirection gives a `0644` file and `decide` exits 5. The check itself is not weakened.
  5. Read by the reviewer, not tested: the passage in ch.6 6.1 says that the file must be private (`0600`) and why, gives the same command as the help, says to use a new file or `chmod 600`, says where to keep it (`$XDG_RUNTIME_DIR`; where that is unset or on a file system `decide` refuses, a fresh `0700` directory of the user's on tmpfs, ext2/3/4, xfs or btrfs; never directly in `/tmp`, nor in a shared or synced folder), and says to delete it afterwards. Ch.5 points to it.
- **Falsifiability:** Cases 1, 2 and 3 go red on the host under C4-verify (plain pytest): with the production hunks reverted, the help texts hold none of these words and there is no command line to take from them (assert that one is found, so the test fails and does not error). Case 4 is a guard, green in both legs. Case 5 has no red: no gate reads prose, so it is for the reviewer and the sign-off. The commands of cases 3 and 4 were tried at Plan on `eaa33ba` with such a script on `PATH`: `0600` and exit 0, `0644` and exit 5. The change is in `src/autobook/cli.py`, so C4-verify has a production hunk to revert; a patch that changed only documents would be unverifiable there.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 234
- **Ordering note:** Shares `cli.py` and ch.5 with #234. A conflict, not a dependency: the driver builds #234 in an earlier wave and folds its accepted change into this bundle's base, so line numbers can shift. No file in common with #235.
- **Surfaces:** cli
- **Difficulty:** low
- **Scope:** The help texts of `review-file` and `decide --from`, and one short passage on the hand-run loop in `docs/design/architecture/06-runtime-view.md` 6.1, with ch.5's *Review file* section or its command table (`05-building-block-view.md:2424`) pointing to it. The repository has no user documentation: `README.md` has no usage section and `docs/` holds only design documents. So `--help` is the user's text, and ch.6, which already says that a user can run the commands by hand, holds the longer one. / out of scope: a new user guide or README section, a new `--output FILE` option (see *Settled at Plan*), any change to what `decide` accepts, the refusal messages (#234, #235), the driver contract (0005 §12), and `trial mine --out`, which already writes its file `0600`.
- **Repro instruction:** In a shell with umask `022` and a store with a pending row: `autobook review-file > review.txt; autobook decide --from review.txt; echo $?` prints the refusal and 5.
- **External dependencies:** none
- **Test file:** tests/test_review_loop.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Build the store as `tests/test_decide.py:81-216` does (`World`, `stage`), and pass the interpreter and `PYTHONPATH` to the subprocess as `tests/test_review_file.py:1153-1167` does (`autobook` itself is not installed under C4-verify, hence the script on `PATH`).
- **Prior-art check (triage cycles):** Searched by path (`cli.py`, ch.5, ch.6): `review-file` came with #32 and the privacy check with #195 (`dc9409b`). The superseded proposal 0001 already used `(umask 077 && … autobook review-file > "$review")` in its launcher example (`0001-gnucash-auto-booking-pipeline.md:713`). The repository has no open and no closed-unmerged PR.
- **Disposition hint:** likely-fix

## Notes for Do

- `umask` only decides the mode of a **new** file. `>` onto an existing `0644` file keeps `0644`, so the help and the passage must both say to use a new file or to `chmod 600` it. A user who was just refused has exactly such a file.
- Write the command as a subshell, so that the user's shell keeps its umask.
- The help uses a plain `FILE`, not a path: a copied `"$XDG_RUNTIME_DIR/review.txt"` would mean `/review.txt` where the variable is unset. Where to keep the file is said in the ch.6 passage, after 0005 §12 (`0005-beancount-ledger.md:3061-3068`), which asks the same of the driver.
- `argparse` wraps help text to the terminal's width, so a command must be kept on one line (a raw description or epilog), and the test compares with white space collapsed.

## Settled at Plan (human, 2026-12-22): documentation, no new option

The issue offers two remedies: document the loop, or add `review-file --output FILE`, which creates the file `O_CREAT|O_EXCL|O_NOFOLLOW` with mode `0600`. The maintainer chose the first. It needs no new public option and leaves proposal 0005 §4.2 and §12 ("`review-file` writes it to standard output") as they are. The second protects a user who reads no help, but it changes the command's contract, and it must settle what happens to a recorded review whose file cannot be created.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Plan-review response

Plan-review response: all six findings accepted. (1) Case 3 is now a red-to-green case that takes the command from the help. (2) The line runs unchanged; a script on `PATH` stands in for the installed command. (3) New file or `chmod 600` is part of criterion 1. (4) Criterion 5 covers the documents, for the reviewer. (5) Scope says why `--help` and ch.6 stand in for the user docs the issue names; the maintainer decided documentation over an option, but not this place, so he can object at sign-off. (6) The help uses `FILE`; the passage carries the fallback directory and the file-system limit.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Qualify the recipe for inherited default ACLs — in a fresh `0700` tmpfs directory with a default ACL, the exact help command produced `0644` and `decide` exited 5. With a named ACL entry, `chmod 600` still left a file that `decide` refused (`src/autobook/cli.py:124`, `docs/design/architecture/06-runtime-view.md:62`, `src/autobook/pipeline/handback.py:186`).; `tests/test_review_loop.py:102`: `test_decide_help_says_the_file_must_be_private` **fails under the repo's CI environment on Python 3.14**. `.github/workflows/ci.yml:29` sets `FORCE_COLOR: "1"` for every job, and the matrix (`ci.yml:72`) runs 3.14. There argparse colours its help even into a pipe, and `Shell` passes `os.environ` on unchanged (`tests/test_review_loop.py:42-46`). The help then holds `\x1b[1;36m--from\x1b[0m \x1b[1;33mFILE\x1b[0m …`, so the literal `--from FILE the saved review file; …` is not found.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 2 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the directory guidance reliably establish the prerequisites for private creation — BusyBox `ls -ld` omitted the ACL marker and the copied recipe yielded `0644` and exit 5. An inherited ACL also made the documented `mktemp -d` fallback create an unwritable `0500` directory (`src/autobook/cli.py:132`, `docs/design/architecture/06-runtime-view.md:65`, `docs/design/architecture/06-runtime-view.md:73`).. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v2/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 3 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the fallback command select an accepted filesystem and limit the ACL repair advice to permission and ACL refusals — bare `mktemp -d` followed `$TMPDIR` in the replay, so the fallback can create another file on a refused mount and `setfacl` plus `chmod` cannot resolve that refusal (`docs/design/architecture/06-runtime-view.md:64`, `src/autobook/cli.py:139`, `src/autobook/pipeline/handback.py:191`).. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v3/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
