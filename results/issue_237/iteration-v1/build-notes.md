# Build notes — issue 237 / refused-file-system-says-where-to-save

Base: `origin/main` at `3e75efa`. Line numbers below are post-patch unless marked "base".

## What changed

1. `src/autobook/pipeline/handback.py:203-208` (base `:203-204`): the type refusal now
   reads "its file system is not tmpfs, ext2, ext3, ext4, xfs or btrfs; save it on one of
   them, for example under $XDG_RUNTIME_DIR if that is on one of them". It follows the
   ACL refusal next to it (`:194-200`). It says "it", so it also reads correctly after
   `rules accept`'s own prefix (`src/autobook/cli.py:626-630`). The found type is left
   out, and a one-line comment records why, so nobody "helpfully" adds it later.
2. `docs/design/architecture/06-runtime-view.md:66-71` (base `:66-67`): the list is closed
   on purpose, and why, directly after the list. It makes the claim the brief gives and no
   stronger one. Because the new sentences sit between the list and the command, "This
   makes one in `/dev/shm`" became "The command below makes such a directory in
   `/dev/shm`"; "This" would otherwise point at the wrong thing.
3. `tests/test_review_file_privacy.py`:
   - `:39-50`: adds `f2fs`, `bcachefs`, `ecryptfs` (`zfs` and `overlay` were listed).
   - `:386-393` (base `:341-346`): the refused-type test now also checks the advice and
     that the found type is not shown. Renamed to say so.
   - `:396-400`: `rules accept` with a refused type.
   - `:365-383`: helper `_refused_by_rules_accept`, taken from the ACL test (base
     `:396-415`) so the two `rules accept` tests share it. The ACL test (`:447-451`) keeps
     the same assertions.
   - `NO_ACLS` moved up (`:353`) because the new helper uses it too.
   - The `ACCEPTED_TYPES` test is unedited and the list still holds six.

## Ruled out

- **One shared string for the type list** in both messages. It would be one constant plus
  edits to both `raise` blocks (about 6 changed lines), and would touch the ACL refusal,
  which is out of scope. The list is already written out in those places today.
- **Accepting more types**: settled at Plan.
- **Editing proposal 0005 §12, ch.5, `review-file --help` or the threat model**: out of
  scope, and none of them is made wrong by this change.

## T2-threat-model

Expect exit 77: `handback.py` changes without an edit to `.oss-scanner/threat_model.md`.
No edit is needed. What is accepted, and the threat model's text on it (`:590-600`), are
unchanged; only the wording of a refusal differs.

## Evidence

- `engine/scripts/run-verify.sh` (the configured C4-verify), with `PDCA_BUNDLE` set to the
  Do output directory: green with the fix; with the production hunk reverted, 11 of 79
  failed. `C4 PASS`.
- `engine/nox.sh gate` in the worktree: all sessions succeeded (3196 passed, 15
  deselected; fmt, lint, types, licences, typos, docs).

One deviation in how C4-verify was run: its dependency-sync step creates a lock file next
to the stamp in the harness `.venv`, which is read-only to Do, so the first run stopped
with exit 77 before any test. I reran it with the script's own `PDCA_DEPS_STAMP` override,
pointing at a copy of that stamp under the worktree's ignored `.nox/pdca-do/`. The patch
changes no dependency and nothing was installed by that step. The driver's own run is not
affected if it can write to `.venv`.

## Refuting the test

- **(a) Genuine red?** Yes. The verifier reverted the production hunk itself: 11 failures
  (the 10 refused types and the `rules accept` case), each an ordinary assertion on
  `"save it on one of them"` against the old bare message. All pass with the fix.
- **(b) Production path?** Yes. The tests call `autobook.cli.main` for `decide` and
  `rules accept`, which reach the real `handback.check` → `_checked`. Only the type lookup
  (`filesystem_type`) is replaced, as the brief specifies.
- **(c) Fixture includes the fault?** Yes for the defect, which is the wording: a private
  `0600` file that would otherwise be accepted, on a type the check refuses. The type is
  injected. No real ZFS, f2fs, bcachefs, overlayfs or ecryptfs mount was tried, so nothing
  here shows how those behave at the ACL read that comes first.

The checks on the found type, the added type names and the absent ACL advice are guards:
they are not what turns the old code red.
