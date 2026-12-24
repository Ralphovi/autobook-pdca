# Build notes — issue 235, say why "no ACL support" refuses

Base: the worktree HEAD `e1350e2` (`eaa33ba` plus #234 folded in). Line numbers below are
on that base with the patch applied.

## Change

- `src/autobook/pipeline/handback.py:189-202`, in `_checked`: the `_has_acl` call is wrapped.
  `OSError` with `EOPNOTSUPP` becomes a `RefusedError` with the advice. Any other errno is
  re-raised and reaches the shared handler in `check`, as before.
  - Before (base `:189`): `if _has_acl(descriptor):`.
  - `_has_acl` itself is unchanged. The `try` covers both its `listxattr` and its `getxattr`.
- Message: "it cannot be checked: its file system does not report ACLs; save it on one that
  does and is tmpfs, ext2, ext3, ext4, xfs or btrfs, for example under $XDG_RUNTIME_DIR if
  that one does".
  - This differs a little from the brief's suggested text, "one that does (tmpfs, …)". The
    parenthesis can be read as "these types all report ACLs", which is false for ext4
    `noacl`, the case at hand. "does and is …" states both conditions.
  - It says "save it", with no "review file", so it also fits `rules accept`.
- Exit code, the order of the checks and the set of refused files are all unchanged.

## Tests (`tests/test_review_file_privacy.py`)

- `:82`, `:112`: `Handed.refused` now returns standard error, so that several parts of the
  message can be asserted.
- `:360-386`: the two ACL calls, a helper that makes one of them fail, and the advice assertions.
- `:389`: criteria 1 and 2 (`listxattr`, `getxattr`).
- `:396`: criterion 4 (`rules accept --from`).
- `:419`: criterion 3 with `EIO`, from both ACL calls.
- `:427`: criterion 3 with `EOPNOTSUPP` from `filesystem_type`.
- The old `test_a_file_whose_acl_cannot_be_read_is_refused[EOPNOTSUPP|EIO]` is split. The ID
  in the brief's repro line no longer exists. Its `EOPNOTSUPP` case is now
  `…without_acls_is_refused_saying_what_to_change[getxattr]`.

## Ruled out

- **Advice in `check`'s shared `except OSError`:** that handler also catches `fstat` and type
  lookup errors. `:427` fails if the advice is put there for every `EOPNOTSUPP`.
- **Catching inside `_has_acl`:** it needs a second `try` around the existing `ENODATA` one.
  Folding both into one `try` would be shorter, but then an `ENODATA` from `listxattr` would
  return "no ACL", which fails open.
- **Checking the file-system type first:** not needed, because the message names the accepted
  types.
- **Docs and threat model:** no change. `.oss-scanner/threat_model.md` (around `:598`) already
  says a failed ACL lookup exits 5, and that is still so.

## Refuting the test

- **(a) Genuine red?** Yes. With only the `src/` hunk reverted (`git apply -R`), the test file
  gave **3 failed, 72 passed**. The failures were `…without_acls…[listxattr]`, `…[getxattr]`
  and `test_rules_accept_says_what_to_change…`, each showing "it cannot be checked: Operation
  not supported". With the hunk back: **75 passed**. The two `EIO` cases and the type lookup
  case are guards and are green both ways, as the brief expects.
- **(b) Production path?** Yes. The tests call `autobook.cli.main` for `decide` and for
  `rules accept`, which run the real `handback.check` and `_checked`. Only the `os` call
  that fails is replaced.
- **(c) Fixture includes the fault?** Yes, as an injected errno: the OS call raises
  `EOPNOTSUPP` on an otherwise acceptable file. No real `noacl` mount was used, because that
  needs root. The brief accepts this.

## What was run

- `engine/nox.sh gate` passed: fmt, lint, types, 3182 tests passed (15 deselected), licences,
  typos, docs.
  - After that run I only moved one test function within the test file. fmt, lint, types,
    typos and this test file were then run again, and all passed.
- `engine/scripts/run-verify.sh` (C4-verify) **did not run here**. It stopped before any test,
  because it writes a lock file under the instance's `.venv`, which is read-only in the Do
  sandbox. The red and green legs above used the nox `test-3.14` session. Check runs C4-verify
  itself.
- I did not run the repo's pre-commit secret guard (gitleaks and machine-local file names).
  The patch touches two Python files and holds no credential.

## Optional manual check (needs root)

Mount an ext4 image with `-o noacl`, save a `0600` review file on it, and run
`autobook decide --from <file>`. Expect exit 5 and the message above.
