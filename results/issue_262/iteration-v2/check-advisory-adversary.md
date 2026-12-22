# Adversarial review: issue #262 (reader load hardening, B0 findings)

**Evidence re-run.** I installed Beancount 3.2.3 and pytest in a scratch venv in my cwd, with the target's `src` on `PYTHONPATH`. `tests/ledger/test_reader.py` passes 61/61 on the patched tree. The frozen red leg (`gate-logs/C4-verify.log`) fails 7 tests with `reader.py` reverted. Those 7 cover (1)–(5), each failing for the reason the brief predicts: DID NOT RAISE for the aliases and the symlinked main, `os.open` called on `/dev/null`, a `()` verdict after the swap, and `Girokonto` in the repr. Every new test calls production code (`reader.read`, `reader.owned_file_problems`). None re-implements it.

The swap test is sharp. Without `O_NOFOLLOW`, the open would follow the link to `other.beancount`, and the identity check would return "changed while it was being checked" instead of the pinned symbolic-link message, so the test would go red. The inode-reuse test reaches the production `_names` (`src/autobook/book/reader.py:490-496`) against real files: only `_Read.identity` is faked. If the guard at `reader.py:452-455` were removed, it would raise `RefusedLedgerError`. Neither that test nor the `..` test is red before the fix, which is expected: they are regression guards for the iteration-1 findings.

**Attempted refutations that failed** (no action needed):
- **Alias refusal as a regression** (`reader.py:450-456`). Every case where two snapshot names share one `(st_dev, st_ino)` was parsed twice before the fix, because Beancount de-duplicates by `normpath` only. I tried symlinked include directories, a main file matched through a sibling symlink, and a main file reached by its real path from a link-named main. In each, the refusal replaces a real double count. The main file matched by its own glob is still skipped by name (`:447`).
- **A false alias refusal after iteration 1's fix.** If two live files hold one inode number now, they are the same file now. A reused number implies that `first` no longer holds it, so `_names(first)` fails and the load is retaken. I found no remaining false-refusal path.
- **The `insert_pythonpath` check** (`reader.py:469-477`). I probed four cases on the patched tree:
  - a link in the same directory as its target: loads;
  - a link chained through a directory link back to the real directory: loads;
  - a link in a shared directory: refused before any plugin import;
  - a main file hard-linked into a shared directory: loads, and Beancount then imports from the shared directory.

  The hard-link case is not a refutation. `fs.protected_hardlinks` stops another user from creating that link, so only the user can place it, which is the same as keeping the main file there.
- **The check-to-import window for a symlinked directory** (`reader.py:469-471` against Beancount's `path.dirname(omap["filename"])`). Beancount puts the unresolved directory on `sys.path`, so retargeting a directory symlink between the snapshot and the plugin import would change where the plugin comes from. But anyone who can retarget that symlink could already point the whole main path at a ledger of their own. This adds no new capability, so it is not filed.
- **The device check** (`reader.py:502-507`). FIFOs, sockets, directories and dangling symlinks are all refused from the `stat`, and the messages for `ENOENT` and `EACCES` are unchanged. The `fstat` check after the open is still there (`:515-517`).
- **The owned-file check** (`reader.py:654-684`, `:702-739`). I tried:
  - the owned file named through a symlinked parent;
  - a relative owned path;
  - the main file named through a directory link: "is the main file";
  - a `..` after a symlinked directory.

  All give the right verdict.
- **`repr`** (`reader.py:225-226`). I loaded a ledger with a load error: no memo shows in `repr` either, because `_coa` and `_corpus` are `None` then.

**Findings:**
- NEEDS-HUMAN [impl] — `src/autobook/book/reader.py:687-693` with `:713` and `:730`: the main-file test now compares against the main file's identity *as loaded*, where the base used `os.path.samefile`, which compares against it *as it is now*. Failing case: read a ledger, save the main file by temp file + rename (any editor, or Fava), then call `owned_file_problems(reading, main)`. The patched tree returns `"<dir>/main.beancount is not included by <dir>/main.beancount"`, which contradicts itself. The base returned `"... is the main file; the owned file must be a file it includes"`. It is still a refusal, so nothing is booked wrongly, but the diagnosis is wrong. Reproduced on the patched tree. Fix: count it as the main file when the descriptor's identity equals either the loaded identity or a fresh `os.stat(reading.main)`. Then add a test that saves the main file by rename between `read` and the check.
- Wording, informational only, not NEEDS-HUMAN: `docs/design/architecture/14-threat-model.md:101` says the owned-file check "takes every fact from that descriptor". The directory-entry match is still computed by path, as `realpath(owned.parent)` (`src/autobook/book/reader.py:712`). That is what the brief pinned: nothing follows the *final component* by path. "Every fact" overstates it slightly; "every fact about the file" would be exact.

I tried to refute the red→green evidence, the alias refusal and its inode-reuse retake, the `insert_pythonpath` rule, the device pre-check, the owned-file swap defence and the repr change, and could not break any of them. The only defect found is the misleading message above for a main file saved after the reading.

<!-- pdca:leaf-complete -->
