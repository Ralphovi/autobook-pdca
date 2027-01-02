# Brief — issue 289 / private-directory-before-the-command

> The Plan artifact. Do reads ONLY this file. Line numbers are on `main` at `7d10819`.

- **Slug:** private-directory-before-the-command
- **Defect:** `autobook review-file --help` and architecture ch.6 §6.1 give the copyable command `(umask 077 && autobook review-file > FILE)` before they say that FILE belongs in a private directory (mode `0700`). A user who copies the command on first sight runs it wherever they are. Both texts also say without qualification that the command makes the file private (`This command makes it 0600`, "This creates it private"). A default ACL on the directory overrides the umask, so that can be false. The caveat stands two paragraphs further down in the help and four in ch.6.
- **Success criterion:** In the output of `autobook review-file --help`, (1) the step that puts FILE in a directory of the user's own with mode 0700 comes before the line with the `umask 077` command, and (2) the caveat that a default ACL of the directory can override the umask also comes before that line, with the statement that the command makes the file 0600. Two new tests, one for each point, assert the position in the text and not only that the words occur. Every existing test of `tests/test_review_loop.py` stays green. Ch.6 §6.1 has the same order and the same caveat (read at review; no test reads it).
- **Falsifiability:** Red on the host under C4-verify (pytest, no Docker): the help text is a string in `src/autobook/cli.py`, so reverting the production hunk restores today's order, where "mode 0700" (`:159`) and "A default ACL" (`:163`) both follow "umask 077" (`:153`). Each of the two tests is red on its own, so neither hides the other. A test that only looks for "default ACL" somewhere in the help passes on `main` and proves nothing. The docs hunk alone could show no red.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 355, 361, 375
- **Ordering note:** All four edit `src/autobook/cli.py`. This one touches only the help text, so its place in the order does not matter.
- **Surfaces:** data
- **Difficulty:** low
- **Scope:** The order of the steps and the wording of the 0600 claim, in `_REVIEW_FILE_HELP` (`src/autobook/cli.py:137-176`) and in ch.6 §6.1 (`docs/design/architecture/06-runtime-view.md:51-90`). / out of scope: what `decide` accepts or refuses; the advice on each refusal; the `decide --help` text; proposal 0001's old snippet (`0001-gnucash-auto-booking-pipeline.md:713`); any new command or option.
- **Repro instruction:** Run `autobook review-file --help` on `main` and read the paragraphs from "The file holds counterparty names" on.
- **External dependencies:** none
- **Test file:** tests/test_review_loop.py
- **Citations expected:** Do must cite path:line on the target branch for every change. Mirror the existing help-text tests in `tests/test_review_loop.py:150-170`, which compare whitespace-collapsed text (`_collapsed`).
- **Prior-art check (triage cycles):** Searched by path (`cli.py`, `06-runtime-view.md`, `test_review_loop.py`): the text came with #236 / PR #284; this is its follow-up. No open PR and no closed unmerged PR in the repository.
- **Disposition hint:** likely-fix

## Notes for Do

- The tests take their commands out of the help and run them. `Shell.line_with` needs exactly **one** indented line that contains `umask 077` and one with `decide --check`; `Shell.command_after` finds the advice by the words "For a file that exists already", "For its mode" and "For an ACL". Keep those.
- `COMMAND` (`tests/test_review_loop.py:25`) pins the command itself. It does not change.
- The help says "copy the file to another directory as described above". That must still be above it.
- In ch.6 the block that makes a directory under `/dev/shm` ends in `cd "$DIR"`. It is the fallback where `$XDG_RUNTIME_DIR` is unset or refused, and it works only if it runs before the redirection. Keep the reasons the chapter gives (closed list of file systems, no bare `mktemp -d`).
- In both texts the claim ends in a colon and runs into the command (`cli.py:151-153`, `06-runtime-view.md:55-59`), so the caveat goes before that sentence or into it, never after the command.
- The advice to check the file with `decide --check` before editing stays below the command.
- The help is printed as written, so keep its line width.

Plan-review response: both findings accepted. Criterion (2) now asks for the ACL caveat before the command in both texts, and the two points get a test each, red on its own against today's text.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a draft PR
MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be marked ready before
sign-off accepts.
