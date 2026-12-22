# build-notes — #262 reader load hardening (findings 1-5), iteration 3

Target: Ralphovi/autobook @ main 12f1bee. Line numbers are on the patched tree unless marked "base".
Files: `src/autobook/book/reader.py`, `tests/ledger/test_reader.py` (the appended "load hardening" block plus
`import dataclasses`), ch.14 row 101 (`docs/design/architecture/14-threat-model.md:101`), and
`.oss-scanner/threat_model.md` (`:562-566`, `:653-657`).

Iteration 3 starts from the v2 patch, re-applied unchanged, and changes only what the two round-2 findings
ask for. The other v2 work stays as it was: the design for (1)–(5), the inode-reuse retake, the `..` spelling
fix and the T2 scanner threat-model edit. All of it is summarised below.

## Round-2 findings and how each is addressed

### A. The inode-reuse test did not bind first-path revalidation (C5)
The old test changed only the identity `_read_regular` returned for `c`. On disk, the real `c` kept its own
inode. That left `_names(filename, …)` (`reader.py:490-496`) returning False for `c`. A collision check that
dropped the revalidation of `first` and kept only `c`'s would therefore still raise `_SnapshotMoved`, and the
test still passed.

Fix, in the test only (`tests/ledger/test_reader.py:688-734`). The production code at `reader.py:450-456`
already revalidates both names and was correct. During the walk in which the save happens, `c` now carries
the recycled number everywhere it is looked at:
- in its `_Read.identity`, as before;
- in `os.stat(c)`, through a wrapper that returns the real stat result with only `st_ino`/`st_dev` replaced.
  The time and size fields are carried over in the `os.stat_result(seq, extras)` form. A first try that
  dropped them made Beancount's loader crash with `struct.error` on base, which is not a faithful model of a
  real reused inode.

The fake is set when `a` is saved and cleared when the next walk reads the main file (`:707-708`). The retake
therefore sees the real files. This is what ext4/xfs would show: the new `c` really does have number N.
Only `a`, which no longer holds N, can tell a moved tree from an alias.

Mutation evidence, run through the project runner:
- `reader.py:452` mutated to `if not _names(filename, read.identity):` (first-path check dropped):
  **1 failed** (`test_a_file_number_a_save_frees_and_another_save_reuses_is_retaken_not_refused`), 61 passed.
- Fixed `reader.py`: 62 passed.

### B. A main file saved by rename after the load was misdiagnosed (C5)
v2 compared the owned descriptor's identity only with the main file *as loaded*. After a rename-save of
main, `owned_file_problems(reading, main)` said "main.beancount is not included by main.beancount".

Fix: `_is_main` (`reader.py:687-700`, used at `:720`) treats the identity as the main file when it equals
**either** the loaded identity **or** a fresh `os.stat(reading.main)`. That is the finding's proposed fix,
and it restores base's `os.path.samefile` semantics (base `reader.py:611`, which follows links, as
`os.stat` does). An `OSError` from that stat, such as a main file deleted since the load, is "not main".
The later checks then report what they find.

Test: `test_a_main_file_saved_since_the_load_is_still_not_an_owned_file` (`test_reader.py:875-885`). It
reads, saves main by temp file + `os.replace`, and asserts the exact base message. The test is red on the v2
`reader.py` (**1 failed**, 61 passed) and green with the fix.

Rejected: dropping the loaded identity and keeping only a fresh stat, as base did. A main file replaced
since the load would then make the *loaded* main file (if it is still reachable through a hard link that
the owned path names) look like "not main". Keeping both costs 4 lines and covers both.

## (1)–(5), unchanged from v1/v2
1. Alias refusal in `_snapshot`, keyed by the existing `_Read.identity` (`reader.py:450-457`). The by-name
   skip (`:447`) is kept, so the main file matched by its own glob is not an alias. On a collision both names
   are re-`stat`ed (`_names`, `:490-496`). If either no longer holds the number, the tree moved:
   `_SnapshotMoved`, retaken by `_load` (`:379-384`, and `:393` for the verification walk).
2. A main file that sets `insert_pythonpath` while `realpath(dirname(main)) != dirname(realpath(main))` is
   refused (`reader.py:464-477`) in `_snapshot`, before any plugin import.
3. `_read_regular` calls `os.stat` first and refuses a non-regular file with "not a regular file"
   (`reader.py:499-507`). The `fstat` + `S_ISREG` check after the open stays the authoritative one.
4. `_owned_status` (`reader.py:654-684`) takes a first look with lstat, then opens with
   `O_RDONLY|O_NONBLOCK|O_NOFOLLOW` (ELOOP maps to the symlink message), then calls `fstat`. The fstat
   identity must equal the lstat's. `owned_file_problems` (`:703-746`) judges main-ness by identity (see B)
   and loaded-ness by identity plus directory entry. The directory entry is
   `realpath(owned.parent)/owned.name`, which keeps `..` after a symlinked parent (the v1→v2 fix).
5. `_coa`/`_corpus` are `field(repr=False)` (`reader.py:225-226`).

Docs: module docstring (`reader.py:20-61`), ch.14 row 101, and `.oss-scanner/threat_model.md` (T2, added in
v2). Ch.14 §14.4 is untouched; that is #263's.

## Refute-your-own-test (forced answers)
- **(a) Genuine red?** Yes. I put each `reader.py` in place with the other files patched and ran
  `PDCA_WORKTREE=… ./engine/nox.sh test-3.14 -- tests/ledger/test_reader.py`:
  - Base 12f1bee `reader.py` (`git show HEAD:…`): **7 failed**, 55 passed. The 7 are both alias cases,
    symlinked-main `insert_pythonpath`, both device cases, the lstat swap and repr. On base the inode-reuse,
    `..`, main-saved and symlinked-directory tests pass. They are positive controls or regressions against
    earlier attempts, and passing on base is what they should do.
  - v2 `reader.py`: **1 failed**, the new main-saved test (finding B).
  - The mutation for finding A (first-path revalidation dropped): **1 failed**, the reuse test.
  - Fixed `reader.py`: 62 passed. The full `./engine/nox.sh gate` is green: fmt, lint, types, test-3.14
    (2923 passed), licences, typos, docs.
- **(b) Production path?** Yes. Every test calls `reader.read` / `reader.owned_file_problems`. The
  instrumentation only wraps real calls:
  - `os.open` records each call, then calls the real one.
  - `os.lstat` calls the real one, then swaps the path once.
  - `reader._read_regular` and `os.stat` call the real ones, do a real rename-save, and replace only the
    inode number, because tmpfs never reuses one.
  No reader logic is re-implemented.
- **(c) Fixture includes the fault?** Yes. The fixtures use:
  - a real symlink and a real hard link under a glob;
  - a real plugin beside a symlinked main, with its marker asserted absent;
  - the real `/dev/null`;
  - a real unlink + symlink swap;
  - a real rename-save during the walk, with the reused number visible to both the read and the stat;
  - a real rename-save of main between `read` and the check.
  None is timing-based.

## Commit-readiness
The target's `.pre-commit-config.yaml` runs only the secret guards: forbidden machine-local files and
gitleaks. The patch touches no such file and adds no credential. Formatting and lint come from the nox
`fmt`/`lint` sessions, and both are green.

## Rubric self-review
- No money path, no ledger write, no new dependency.
- `beancount` stays inside `book/`.
- The fixtures are synthetic.
- Failure granularity is unchanged: a refusal is at ledger level.
- The retake is bounded by the existing `_ATTEMPTS`.
- The new main-file stat follows the owned path's identity only, and never opens anything.
