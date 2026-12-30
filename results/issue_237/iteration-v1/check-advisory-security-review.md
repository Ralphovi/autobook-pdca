Attacker-reachable inputs this diff touches: the file-system type name of the handed-back review or candidate file (a FUSE subtype is chosen by whoever mounted it) and the refusal path for that file. No parsing, accept/reject decision, exit code or write path changes.

**No security finding.**

What I checked (by reading the code, the diff and the frozen gate logs; I ran no tests myself):

- **Type name not echoed** (`src/autobook/pipeline/handback.py:203-208`): the new reason is a constant string. `found` is never interpolated, and `$XDG_RUNTIME_DIR` is literal text, not expanded. A mounter-chosen subtype cannot reach standard error here. `rules accept` prints only `exc.reason` after a fixed prefix (`src/autobook/cli.py:626-630`).
- **What gets accepted** (`src/autobook/pipeline/handback.py:34`, `:203`): the set of six types, the condition and the check order (owner, mode, ACL, then type) are unchanged. A refused file is still never read or parsed.
- **Tests:** the refused-type test runs through `handed.refused` (exit 5, staging unchanged, parser called zero times) and asserts for every refused type, including `fuse.sshfs`, that the name is absent from standard error. The `rules accept` test injects only `zfs`, which is enough because both commands get the same constant reason. `gate-logs/C4-verify.log` records 11 of 79 failing without the fix and green with it.
- **Advice and documentation** (`docs/design/architecture/06-runtime-view.md:66-71`): the message recommends `$XDG_RUNTIME_DIR` only on condition that it is on an accepted type, and names no shared directory. The chapter keeps its warning against putting the file directly in `/tmp` or `/dev/shm`. The new sentences on the closed list loosen nothing.
- **T2 gate (exit 77):** I see no need to edit `.oss-scanner/threat_model.md`. The patch adds no input, moves no trust boundary and changes no must-hold property, and the existing description of the check (accepted types, exit 5 with a reason) stays accurate.

<!-- pdca:leaf-complete -->
