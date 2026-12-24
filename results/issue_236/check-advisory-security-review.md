Attacker-reachable inputs: no runtime code on an untrusted-input path changes (help text, ch.5/ch.6 prose, one new test). The new guidance does govern how the user keeps the review file, which echoes counterparty text (input 1) and carries the approvals (input 5), so I checked it.

**Findings**

- **Low** (needs the user to have put the file where others can write to it) — `src/autobook/cli.py:142-143`: the refusal advice says "For its mode … run `chmod 600 FILE`" without the condition given at `src/autobook/cli.py:130-131` ("if others could write to it, delete it and create it again").
  - **Input and who controls it:** the saved review file, editable by another local user when it is mode `0666` (or `0660`/`0664` with a shared group) in a directory they can reach, against the help's own directory advice.
  - **What goes wrong:** they change a `?` row to `a`, or change its account. `decide` refuses the mode, the user follows the advice, and `decide` then accepts the altered file as the user's approval.
  - **Concrete case:** with synthetic data, `(umask 000; autobook review-file > FILE)` in a shared directory, edit a row as a second user, `chmod 600 FILE`, then `autobook decide --from FILE`.
  - **Possible fix:** repeat "unless others could write to it" in the refusal paragraph. The ch.6 passage (`docs/design/architecture/06-runtime-view.md:63-64`) already states the condition and sends the reader to the help for refusals. I leave this to sign-off and do not think it alone justifies another round.

**Checked, no finding**

- The documented command `(umask 077 && autobook review-file > FILE)` comes with the new-file condition and the private `0700` directory requirement, which covers a symlink or another user's file planted at `FILE` in a shared directory.
- The `/dev/shm` recipe (`docs/design/architecture/06-runtime-view.md:70`) creates the directory with `mktemp -d`, and the `&&` chain does not `cd` if creation or `chmod` fails.
- The patch does not change what `decide` accepts: the owner, mode, ACL and file-system checks in `pipeline/handback.py` are untouched.
- The test uses a synthetic store (`MUSTERMARKT`). Its ACL entry names only the running user. It covers the refused cases (plain redirection, default ACL) as well as the friendly one. I did not re-run it; `gate-logs/C4-verify.log` records 9 of 10 failing without the fix, and green with it.

<!-- pdca:leaf-complete -->
