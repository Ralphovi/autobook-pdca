## Summary
**User impact:** someone who copies the command for writing the review file
from the help, as soon as they see it, has not yet been told to put the file in
a private folder. They are also told the command makes the file private, which
is not always true. The file holds counterparty names and ledger entries.

This change moves the private-folder step, and the exception to the "private
file" promise, above the command in both the help and the architecture chapter.
Only wording and order change; no command or check behaves differently.

Reported in [#289](https://github.com/Ralphovi/autobook/issues/289).

## Motivation
The review file is written by hand-running a command that readers are likely to
copy from the text. Whatever it depends on has to be read before it, because a
warning further down arrives after the file already exists.

## What to look at
Run `autobook review-file --help` and read from "The file holds counterparty
names" on. In order, you should see: the directory to use (mode `0700`), then
the statement that the command makes the file `0600` unless the directory's
default access control list says otherwise, then the command.

Architecture chapter 6, section 6.1, follows the same order. No test reads the
chapter, so it is worth reading through.

## Root cause
The help text and §6.1 put the directory requirement after the command. They
stated the `0600` result without qualification next to it, and mentioned the
default ACL only further down.

## Fix
- `src/autobook/cli.py` (help text): the `0700` directory paragraph moves above
  the command. The default ACL caveat joins the sentence that claims `0600`.
  The paragraph after the command now only says to check the file before
  editing it.
- `docs/design/architecture/06-runtime-view.md` §6.1: the same order. The
  fallback that creates a directory under `/dev/shm` and enters it now comes
  before the redirection, so following the section top to bottom works.
- `tests/test_review_loop.py`: two tests for the order in the help.

One sentence in §6.1 is carried over, reworded, from the old text and is
imprecise: it says a default ACL also overrides the mode `mktemp` asks for. A
default ACL replaces the umask, but the requested mode still limits the result,
so the `chmod 700` there is only a precaution. The instructions are safe to
follow; the stated reason could be corrected separately.

## Verification
Line numbers are those of the files with this change applied.

- **Claim:** the help names the `0700` directory before the command.
  - **Checked:** `src/autobook/cli.py:152-160`.
  - **Test:** `tests/test_review_loop.py:170-173`
    (`test_review_file_help_names_the_private_directory_before_the_command`)
    fails without the change and passes with it.
- **Claim:** the help qualifies the `0600` statement before the command.
  - **Checked:** `src/autobook/cli.py:156-160`.
  - **Test:** `tests/test_review_loop.py:176-179`
    (`test_review_file_help_qualifies_the_0600_before_the_command`) fails
    without the change and passes with it.
- **Claim:** §6.1 has the same order and caveat.
  - **Checked:** `docs/design/architecture/06-runtime-view.md:56-84`, by
    reading; there is no test for it.
- **Claim:** nothing else regresses.
  - **Checked:** `nox -s gate` passes, and the existing tests that run the
    commands taken from the help stay green.

Fixes #289
