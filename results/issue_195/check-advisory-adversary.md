# Adversarial review — #195 review-file hand-back privacy check

**Verdict: I tried to refute the evidence, the fix and the verdict, and could not.** Nothing here needs to go back to Do. I found no NEEDS-HUMAN item about the fix.

## The evidence (red→green), re-run here

- `gate-logs/C4-verify.log:10-15` is *unverifiable* because of a harness fault, not because of the patch. The wrapper passed `-m 'not applier'`, but `pyproject.toml:158-161` registers no `applier` marker and runs with `--strict-markers`, so pytest exited 4 and ran 0 tests. I re-ran the proof myself against `$PDCA_TARGET`, using the gate's own `test-3-14` interpreter with `PYTHONPATH=src`, so the target's `src/autobook` was imported:
  - **Green:** `tests/test_review_file_privacy.py` + `tests/test_decide.py` → **167 passed**. This includes the three real `os.setxattr` mask-0 named-user/group ACL cases, which the iteration-1 note said were blocked here.
  - **Red:** in a sandbox copy with the `src/autobook/cli.py` hunk reversed and `pipeline/handback.py` removed → **49 failed, 11 passed**. The 11 that pass are exactly the *accepted* cases (private file, other xattr, base-only ACL, 6 accepted types, 2 closed-descriptor cases), which should pass before the fix. The CLI refusal cases fail as **assertions**, not import errors: `{'exit': 0, 'times parsed': 1, 'staging unchanged': False} != {'exit': 5, ...}`. That covers owner, FIFO, `ramfs`, NFSv4 ACL, ACL `ENOTSUP` and `lstat` `EIO`. So the iteration-1/2 T5 finding (red stopped by `ModuleNotFoundError` or a parser stub) is fixed. `_inject` (`tests/test_review_file_privacy.py:122`) is a no-op only when the module itself is missing. The watched parser in `refused()` (`tests/test_review_file_privacy.py:82`) lets the old CLI run to exit 0. The FIFO test (`:286`) is fed by a non-blocking writer and does not hang on the red leg.
  - The module-level swap tests (`CHANGES`, `tests/test_review_file_privacy.py:495`) fail on the red leg because the module is missing. The brief says they are module-level by design, and the CLI-level swap test (`test_decide_refuses_a_file_replaced_while_it_loads_the_ledger`) fails on red as an assertion.
- The tests use the **production path**: `cli.main(["decide", ...])` → `handback.check` / `handback.read` (`src/autobook/cli.py:448-458`, `:476`). The only injections are the two brief-sanctioned seams (`owner_of`, `filesystem_type`) and `os.*` error injection. The default accepted case runs the real type lookup. I found no tautology or parallel re-implementation.
- **Not a finding, a note on the verdict:** `check-gates.json` reports `"overall": "pass"` while the gating `C4-verify` row is `unverifiable`. Taken alone, that claim is not justified, because the gate never asserted anything. My re-run above closes the gap for this round. The missing marker registration (`applier`) is a harness issue outside this diff.

## The fix — attempts that did not break it

- **Type lookup by descriptor** (`src/autobook/pipeline/handback.py:80`): checked on this host against `findmnt`. A file in `$HOME` → `ext4`, `/etc/hostname` → `ext4`, the sandbox → `tmpfs`, `/proc` → `proc`, `/sys` → `sysfs`. All matched. Mount-point escapes (`\040`) cannot fake the ` - ` separator. A missing `/proc` raises `OSError`, which is refused as uncheckable (exit 5).
- **TOCTOU between `lstat` and open** (`handback.py:99-125`): FIFO or symlink swapped in → `O_NONBLOCK` and `O_NOFOLLOW`, then `fstat` refuses; the test exercises both. A file that vanishes before the open → exit 5 "cannot be opened", which errs on the safe side.
- **Swap between check and read** (`handback.py:128-146`, `_state` `:211`): a chmod/ACL change and revert, or a same-size rewrite with mtime restored, all change ctime, so they are caught. A same-length edit within ext2/3 1-second timestamp granularity could pass. Proposal 0005 already concedes that explicitly (`docs/design/proposals/draft/0005-beancount-ledger.md:3080-3083`, "a defence in depth, not a proof"), so it is not a refutation.
- **Standard descriptors** (`handback.py:159`): opened at fd 0-2 → moved to ≥3 with `F_DUPFD_CLOEXEC` before `_stdout_kept` `dup2`s onto 1. The tests cover both the `>&-` and `2>&-` cases. `os.open` descriptors are non-inheritable, so ledger plugins' child processes cannot inherit the descriptor.
- **ACL parsing** (`handback.py:184-198`): any tag outside `{USER_OBJ, GROUP_OBJ, OTHER}`, including a lone `MASK`, an unknown header or a ragged length, is treated as an ACL. Only `ENODATA` counts as "no ACL", so `ENOTSUP` and `EIO` are refused.
- **Placement**: the check is the handler's first statement, before `configuration.load` (`cli.py:448-458`). The placement test, with no configuration and with the ledger and store absent, gets exit 5, not 2.
- **Test environment**: the `book` container mounts `/tmp` as tmpfs (`testenv/compose.yaml:40-41`). Child-1's `test_decide.py`, which now goes through the hand-back check (`tests/test_decide.py` `chmod 0600`), therefore does not break on an overlay root.

## Residual, already declared (not raised again)

- `src/autobook/cli.py:476`: step B runs after the ledger load but before `_decided`'s `BEGIN IMMEDIATE`, with no writer lock. The brief, the threat model and ch.5 all state this as the #38 gap, so per the rubric it counts as a settled deferral.
<!-- pdca:leaf-complete -->
