**Attacker-reachable inputs touched:** one, the file handed back (the review file, or the `rules accept --from` candidate file), and only the outcome of reading its ACL. The patch changes the words of a refusal, not what is accepted.

**No security finding.**

What I checked (by reading the source; the test results come from the frozen gate log, I did not re-run them):

- **Still fails closed.** `src/autobook/pipeline/handback.py:189-201`: `EOPNOTSUPP` from `_has_acl` raises `RefusedError`, and every other errno is re-raised to the existing handler. No path now returns `info` where it refused before.
- **No descriptor leak or re-wrapping.** `RefusedError` is not an `OSError`, so `handback.py:133-137` closes the descriptor and re-raises it with the new reason unchanged.
- **Nothing leaks into the message.** The new reason (`handback.py:196-200`) is a fixed string, with no path, file content, ACL value or memo. It names `$XDG_RUNTIME_DIR` literally, without expanding it.
- **The advice does not weaken a check.** It names only the accepted types and makes `$XDG_RUNTIME_DIR` conditional. A file saved there goes through the same owner, mode, ACL and type checks.
- **Tests on the reachable case.** `tests/test_review_file_privacy.py:389-393` covers both ACL calls, with exit 5, the file never parsed and staging unchanged. `:396-415` covers `rules accept`, and `:419-436` checks that other errors keep the plain reason. `gate-logs/C4-verify.log` shows 3 tests failing without the fix, and C4-verify passes with it.
- **Threat model.** Its statement that a failed ACL or type lookup exits 5 with the reason (`.oss-scanner/threat_model.md:598`) still holds, so it needs no update.

<!-- pdca:leaf-complete -->
