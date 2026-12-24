Attacker-reachable inputs this diff touches: the `--from` path of `decide` and `rules accept` (chosen by the driver) and the file-system state at that path, in the hand-back check that runs before the review or candidate file is read.

**No security finding.** The change only moves `ENOTDIR` and `ENAMETOOLONG` on the first `lstat` from exit 5 to exit 2. No file that was refused before is now opened, parsed or recorded.

What I checked (by reading the source; test results are from the frozen gate log, I did not re-run them):

- **The exception still stops the run** (`src/autobook/pipeline/handback.py:111-117`): only `ENOENT`, `ENOTDIR` and `ENAMETOOLONG` are re-raised, and every other `lstat` error is still a `RefusedError`. Both callers return at once (`src/autobook/cli.py:508-511`, `:583-589`), before configuration, ledger, staging or rules file is opened.
- **The wider `except OSError`** (`src/autobook/cli.py:510`, `:588`): the errors from open, `fstat`, ACL and file-system-type checks are already turned into `RefusedError` inside `check` (`handback.py:120-132`), as are those of the second step in `read` (`handback.py:142-147`). So none of them can now come out as exit 2. The one other call newly covered is the `os.close` when the `with` block ends in `rules accept` (`cli.py:581-582`). I have no realistic way to make closing a read-only descriptor fail on the accepted file systems, and it would still record nothing, so it is not a finding.
- **Someone who can change a parent directory** can now get exit 2 where they got exit 5 (by making a parent a regular file). They could already get exit 2 by removing the review file, so they gain nothing.
- **Messages** (`cli.py:511`, `:589`): only `strerror` is printed, never the path or file content.
- **Tests**: they use real paths for all three errors on both commands (`tests/test_review_file_privacy.py:565-631`), and add the `ENOTDIR` case for the second step, which must stay a refusal. The existing `EACCES`/`EIO`/`ELOOP` refusal test is kept. `gate-logs/C4-verify.log` shows 6 of 70 tests red without the fix and all green with it.
- **Threat model** (`.oss-scanner/threat_model.md:598-601`) and chapter 5 now name the same three errors as the code.

<!-- pdca:leaf-complete -->
