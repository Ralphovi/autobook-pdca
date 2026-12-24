Attacker-reachable inputs touched: the path of the handed-back review file (`decide --from`) and of the rule candidate file (`rules accept --from`), at the first `lstat` of the hand-back check (threat model, *Where untrusted input enters*, item 5). The parsing of the file's content is unchanged.

**No security finding.**

What I checked, by reading the target source and the frozen gate logs (I did not re-run tests):

- **No file gets past the check** (`src/autobook/pipeline/handback.py:117-122`): `ENOENT`, `ENOTDIR` and `ENAMETOOLONG` now raise `NothingHandedBackError` instead of `RefusedError`. Both still raise before the open, so nothing is read, parsed or recorded. Only the exit code and the message change (5 to 2). Every other `lstat` errno is still a refusal.
- **Later errors are not reclassified** (`src/autobook/cli.py:510`, `:588`): both callers catch only the new class, which only the first `lstat` raises. Errors from the open and the descriptor checks, including a file removed after the `lstat` and the `ENOENT` from `filesystem_type`, still become `RefusedError` (`handback.py:125-137`). Errors in the second step still do too (`handback.py:148-153`). An `OSError` from the close in `rules accept` is not reported as "nothing handed back".
- **Messages** (`cli.py:511`, `:589`): only the system's error text is printed, with no path and no file content.
- **Tests** (`tests/test_review_file_privacy.py`): the three errnos use real paths for `decide`, `decide --check` and `rules accept`, with the store digest unchanged. The `EACCES`, `EIO` and `ELOOP` refusals are still pinned, and the second-step `ENOTDIR` case is added. `gate-logs/C4-verify.log` shows the `ENOTDIR` and `ENAMETOOLONG` cases failing without the fix and all 71 tests passing with it.
- **Threat model text** (`.oss-scanner/threat_model.md:599-601`): it names the three-errno exception as the code implements it.

<!-- pdca:leaf-complete -->
