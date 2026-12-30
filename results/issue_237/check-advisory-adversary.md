# Adversarial review — issue 237

**Verdict: could not refute the fix.** I found no concrete failing case. One item needs a human decision; it concerns scope, not a defect.

## For the human

- NEEDS-HUMAN [human] — `.oss-scanner/threat_model.md:599`: the patch edits the threat model, although the brief says "No edit is needed" and expected `T2-threat-model` to report exit 77. The edit came from the round-1 carry-forward, whose finding was itself worded "Decide at sign-off". The new text matches the code (`src/autobook/pipeline/handback.py:203-208`) and changes no guarantee. The T2 row's "pass" shows only that both files were touched, not that the edit was wanted. Keep it or drop it.

## Refutation attempts that failed

- **Red→green evidence** (`tests/test_review_file_privacy.py:387`, `:396`): I re-ran it on a copy of the target, in a fresh venv. With the production hunk reverted, 11 tests fail, all on the missing "save it on one of them"; the output is today's bare message. None fails on an import or setup error. With the fix, the whole file passes, as does `tests/test_review_loop.py`. This matches `gate-logs/C4-verify.log`.
- **Production path**: the tests replace only `handback.filesystem_type`, then run the real `decide` and `rules accept` commands and check exit code, standard error and recorded state. The refusal is not mocked away.
- **Weak assertions**: I changed the production code four ways, and each turned tests red: showing the found type (11 fail), dropping the `$XDG_RUNTIME_DIR` condition (11), writing "review file" in the reason (1), and accepting `zfs` (2).
- **"Exactly the six" (criterion 4)** (`src/autobook/pipeline/handback.py:34`): the set is unchanged, so the criterion holds. It holds by reading, not by test: adding an untested type (`nilfs2`) leaves the file green. That gap predates this patch, so I do not ask for a change.
- **Wrong advice** (`src/autobook/pipeline/handback.py:203-208`): the ACL check still runs first, so a file system without ACLs keeps its own message. The `$XDG_RUNTIME_DIR` example is conditional, so it stays true where that directory is on a refused type. The reason says "it", which reads correctly after the `rules accept` prefix (`src/autobook/cli.py:626-630`).
- **Chapter 6 over-claiming (criterion 6)** (`docs/design/architecture/06-runtime-view.md:66-70`): it makes the claim the brief allows and no stronger one. It names no refused file system as unreliable.

## Not checked

- The refusal on a real unaccepted mount. I tried a private overlayfs mount, but this session's permission rules denied the command, and I did not pursue it. The type lookup (`src/autobook/pipeline/handback.py:90`) is not changed by this patch, and the brief settles on injected types, so this does not weaken the verdict.
- The full `nox` gate. I relied on `gate-logs/C4-ci.log`, which reports all sessions successful.

<!-- pdca:leaf-complete -->
