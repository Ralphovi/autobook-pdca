# build-notes — #262 reader load hardening (findings 1-5), iteration 2

Target: Ralphovi/autobook @ main 12f1bee. Line numbers are on the patched tree unless marked "base".
Files: `src/autobook/book/reader.py`, `tests/ledger/test_reader.py` (appended block from "load hardening"
onward, plus `import dataclasses`), ch.14 row 101 (`docs/design/architecture/14-threat-model.md:101`), and
`.oss-scanner/threat_model.md` (`:562-566`, `:653-657`; new this iteration, see T2 below).

Iteration 2 starts from the v1 patch (re-applied unchanged) and addresses the three carry-forward findings.
The v1 design for (1)–(5) is kept. It is summarised at the end.

## Carry-forward findings and how each is addressed

### A. Inode reuse taken for an alias (adversary finding, `reader.py:444-446` in v1)
Before: an equal `(st_dev, st_ino)` under a second name was refused straight away. During a save by rename,
ext4/xfs can give the freed number of `a` to a newly saved `c`. The walk then refused permanently, because
`_load` treated a refusal from the first `_snapshot` as final, so the three-attempt retake never ran.

Fix, as the finding proposed:
- `_snapshot` (`reader.py:451-456`): on a collision, both names are checked again with `_names`
  (`reader.py:490-496`, an `os.stat` that opens nothing). The refusal stands only when **both** names still
  hold that identity, so one live inode really has two names. Otherwise it raises `_SnapshotMoved`: the tree moved.
- `_load` (`reader.py:379-384`): the first `_snapshot` call now sits inside the `try … except _SnapshotMoved:
  continue`, so that case is retaken like any save during the load. After `_ATTEMPTS` it ends in the existing
  "changed while it was loading" refusal. The verification walk (`:390-394`) also treats `_SnapshotMoved` as
  "changed". A `RefusedLedgerError` from the first walk is still final, as the comment at `:378` says.
- The `_SnapshotMoved` docstring (`:160-165`) and the module docstring alias bullet (`reader.py:30-35`) say this.
- Test `test_a_file_number_a_save_frees_and_another_save_reuses_is_retaken_not_refused`
  (`tests/ledger/test_reader.py:688`). It wraps `reader._read_regular`. On the read of `c` it saves `a` by temp
  file + `os.replace`, then returns `c`'s real read carrying `a`'s old identity. This is the collision the
  adversary simulated, made deterministic. It asserts the load succeeds with the new `a`, which has 2 rows.
- Rejected: dropping the identity check and comparing `realpath`s only. A hard link has no realpath relation,
  so that would miss the hard-link alias the brief requires refused.

### B. `..` after a symlinked parent in the owned path (C5, `reader.py:692/705` in v1)
v1 built the directory entry as `realpath(dirname(abspath(owned)))`. `abspath` collapses `link/..` lexically
before the link is resolved, so `tmp/link/../owned.beancount`, with `link -> tmp/deep/inner`, became
`tmp/owned.beancount` → "not included". Base `owned.resolve(strict=True)` found `tmp/deep/owned.beancount`.
Fix (`reader.py:709-712`): `os.path.join(os.path.realpath(owned.parent), owned.name)`. `Path.parent` keeps
`..`, and `realpath` resolves each component in order, so `..` applies to the link's target, as the kernel
does. I checked this by hand: realpath of `link/..` gives `deep`. The final component still is not followed.
Test: `test_an_owned_file_named_with_dotdot_after_a_symlinked_directory_is_found` (`test_reader.py:842`).

### C. T2: scanner threat model
I decided to update it. The trust statement for plugins (item 4) named "a plugin the main file names" as
trusted, but did not say which directory may supply its code. The patch draws that line: the directory that
really holds the main file, not one that holds only a symlink to it. That is a changed must-hold property,
which is what T2 asks about. Edits:
- the reader paragraph (`.oss-scanner/threat_model.md:562-566`) lists the new refusals;
- the item-4 guard bullet (`:653-657`) says where a trusted plugin's code may come from.
Ch.14 §14.4 is untouched (#263's). In ch.14 only row 101 changes, as the brief scopes. Updating
`.oss-scanner/` goes beyond the brief's literal Scope list. I made the change because the carry-forward
asked for a decision. A human who prefers to leave it to #263 can drop that one file from the patch, and
nothing else depends on it.

## (1)–(5), unchanged from v1
1. Alias refusal in `_snapshot`, keyed by the existing `_Read.identity` (`reader.py:449-456`). The by-name
   skip (`:447`) is kept, so the main file matched by its own glob is not an alias.
2. `insert_pythonpath` in a main file whose `realpath(dirname(main)) != dirname(realpath(main))` is refused
   (`reader.py:464-477`), in `_snapshot`, before any plugin import.
3. `_read_regular` calls `os.stat` first and refuses a non-regular file with "not a regular file"
   (`reader.py:499-507`). `fstat` + `S_ISREG` after the open stays the authoritative check.
4. `_owned_status` (`reader.py:654-684`): lstat first look → `open(O_RDONLY|O_NONBLOCK|O_NOFOLLOW)`, with
   ELOOP mapped to the symlink message → `fstat`, which must have the lstat's identity. `owned_file_problems`
   (`:696-739`) judges main-ness by identity and loaded-ness by identity + directory entry. It no longer calls
   `resolve`/`os.stat` on `owned`. Message texts are unchanged.
5. `_coa`/`_corpus` are `field(repr=False)` (`reader.py:225-226`).

## Refute-your-own-test (forced answers)
- **(a) Genuine red?** Yes. I swapped `reader.py` with the other files left as patched and ran the tests
  through the project runner (`PDCA_WORKTREE=… ./engine/nox.sh test-3.14 -- tests/ledger/test_reader.py`):
  - Base 12f1bee `reader.py` (`git show HEAD:…`): **7 failed**, 54 passed. Both alias cases, symlinked-main
    `insert_pythonpath`, both device cases, the lstat swap and repr all failed. The tests that pass on base
    are the positive controls (main matched by its own glob; symlinked directory; inode reuse retaken; `..`
    spelling), and they are meant to pass there.
  - v1 `reader.py` (the rejected attempt): **2 failed**, the two new regression tests for A and B. They bind
    the carry-forward findings.
  - Fixed `reader.py`: 331 passed in `tests/ledger`. The full `nox -s gate` is green (fmt, lint, types,
    test-3.14, licences, typos, docs).
- **(b) Production path?** Yes. Every test calls `reader.read` / `reader.owned_file_problems`. The
  instrumentation only wraps: `os.open` (records, then calls the real one), `os.lstat` (calls the real one,
  then swaps the path once), and `reader._read_regular` (calls the real one, saves `a` by a real rename, and
  overrides only the identity, because tmpfs never reuses an inode number). Nothing re-implements reader logic.
- **(c) Fixture includes the fault?** Yes. The fixtures use:
  - a real symlink and a real hard link under a glob;
  - a real plugin module beside a symlinked main, with its marker asserted absent;
  - the real `/dev/null`;
  - a real unlink + symlink swap to an included file with matching roots;
  - a real rename-save of `a` during the walk, with the reused number injected;
  - a real symlinked directory followed by `..`.
  None is timing-based.

## Rubric self-review
There is no money path, no ledger write and no new dependency. `beancount` stays inside `book/`. Fixtures
are synthetic. Failure granularity is unchanged: a refusal is statement/ledger-level, as before. The new
retake is bounded by the existing `_ATTEMPTS`.
