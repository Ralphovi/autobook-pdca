# Plan review: issue 235 brief (advisory)

The root cause holds in the source: `_has_acl` re-raises every error except `ENODATA` (`src/autobook/pipeline/handback.py:191-195`), and `check` turns it into "it cannot be checked: …" (`:125-126`). The scope is one fix. The findings are below.

- NEEDS-HUMAN — **The mandated advice is wrong for one of the issue's own two cases.** The defect names "a tmpfs built without `CONFIG_TMPFS_POSIX_ACL`". That is a kernel build option, so it affects every tmpfs on that kernel, `$XDG_RUNTIME_DIR` included, and the design says tmpfs is what `$XDG_RUNTIME_DIR` is (`handback.py:32-33`). The driver is also told to put the review file under `$XDG_RUNTIME_DIR` in the first place (proposal 0005 §12). Such a user would be told to "save it under $XDG_RUNTIME_DIR, or on tmpfs …", which is where the file already is and where it fails. Criterion 1 requires naming both, so the tests would lock this in. The "with ACL support" qualifier in the suggested text only partly rescues it. Revise so that the advice does not present `$XDG_RUNTIME_DIR` or tmpfs as a sure remedy. For example, say "on a file system with POSIX ACL support (tmpfs, ext2/3/4, xfs or btrfs)" and mention `$XDG_RUNTIME_DIR` only conditionally ("if it reports ACLs"). Then adjust criterion 1 to match. The issue text proposes `$XDG_RUNTIME_DIR`, so the planner should say why the brief keeps or qualifies it.

- NEEDS-HUMAN — **The build order is stated only in prose.** The brief says "#234 edits the same module and the same test file, and builds first", but it declares only `Conflicts with: 234` and no `Depends on` or `Stacks on`. It also pins all line numbers to `origin/main` at `eaa33ba` with target `main`. If "builds first" does not mean "merged into main first", Do builds on a base without #234, and the stated order has no effect. Either declare the dependency, or drop "builds first" and say that the two merge conflicts are resolved later. No `dependency-state.json` was provided, so #234's state could not be checked.

- NEEDS-HUMAN — **Minor: the scope is narrower than the obvious place to make the change, and no test tells them apart.** Scope says the new words apply "where the ACL read fails with `EOPNOTSUPP`". The natural edit is the shared handler at `handback.py:122-127`, which also catches `OSError` from `os.fstat` and `filesystem_type`. Case 3 guards only `EIO` from the ACL read, so an `EOPNOTSUPP` from the type lookup would get the ACL advice and still pass every test. Either say that the branch belongs at the `_has_acl` call, or accept the wider mapping explicitly.

I also checked these and could not fault them:
- The repro's existing test and parametrisation exist (`tests/test_review_file_privacy.py:357-372`).
- Cases 1, 2 and 4 would go red with the current message.
- The candidate-file path does reuse `exc.reason` (`src/autobook/cli.py:583-587`), so "save it under" is right for both commands.
- A search of `docs/`, `src/` and `tests/` found no quotation of this message.
- The thread has no comments, so none was ignored.

<!-- pdca:leaf-complete -->
