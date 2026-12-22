# Adversarial review — issue #262 (reader load hardening), iteration 4

I tried to break the fix and could not. I re-ran the evidence and ran 10 mutations. I also probed the alias check, the `insert_pythonpath` check, the device check, the owned-file check and the `repr` change against concrete inputs. Nothing below is a gate-worthy refutation, and none of it needs a human.

## Evidence re-run

- `tests/ledger/test_reader.py` on the patched target: **68 passed**. Toolchain: a scratch venv in the leaf's cwd, Beancount 3.2.3, Python 3.14.4, `PYTHONPATH=target/src`, nothing written to the target. The frozen red leg (`gate-logs/C4-verify.log`) shows the 7 failures that map one to one onto the brief's findings (1)–(5): alias symlink and hard link, symlinked main with `insert_pythonpath`, device absolute and through a symlink, the `lstat` swap, and `repr`. Each fails on the behaviour the brief describes ("DID NOT RAISE", `/dev/null` in `opened`, verdict `()`, `Girokonto` in the `repr`). All of these tests call the production `reader.read` / `reader.owned_file_problems`. None of them re-implements the code it tests.
- Mutation check (scratch copy of `src/autobook/book/reader.py`). Each guard the patch adds is pinned by at least one test that goes red when the guard is removed:
  - drop `_names(first, …)` at `reader.py:452`: the inode-reuse test fails;
  - drop `_names(filename, …)`: the alias-separated-by-save test fails;
  - move `_snapshot` back outside the `try` at `reader.py:378-380`: both retake tests fail;
  - drop `O_NOFOLLOW` at `reader.py:671`: the swap test fails;
  - drop the `listed`/`fstat` identity compare: the replaced-after-first-look test fails;
  - drop the path-equality, identity or entry arm of `_is_main` (`reader.py:689-704`): one test fails for each;
  - drop the pre-open `stat` refusal at `reader.py:505-509`: both device tests fail;
  - disable the symlinked-main check at `reader.py:473-479`: the `insert_pythonpath` test fails.

  The earlier rounds' complaint that a test still passed with the guard removed does not hold for this round.

## Refutation attempts (none landed)

- `src/autobook/book/reader.py:450-458`: genuine alias versus a save during the walk. I tried a symlink alias `b→a` where `a` is saved by rename between the read of `a` and the read of `b`. The first walk sees two distinct identities and parses old `a` and new `a`. The second walk at `reader.py:390-392` then finds the alias and raises `RefusedLedgerError`, which is caught as `unchanged = False`. The retake's first walk refuses for good, so nothing double-counted escapes. An inode can only collide with a number a save has *freed*, which is exactly the case the `_names(first, …)` revalidation catches. I could not construct a genuine alias that ends in "changed 3 times" without saves that never stop.
- `src/autobook/book/reader.py:473-479` (`insert_pythonpath`). The check compares the same string Beancount uses: `omap["filename"]` is the normalised main path, and `loader.py:557` takes its `dirname`. A link in the same directory is not refused, which is correct because the import directory is the real one. A link into a subdirectory (`ledger/main → books/main`) is refused, as the brief pins. A swap of a symlinked *directory* component between the check and the plugin import needs write access to the directory that holds that link. An attacker with that access can already replace the main path outright, so the race adds no new capability. A hard-linked main in a shared directory is genuinely held by that directory, so it falls outside finding (2).
- `src/autobook/book/reader.py:501-509` (device). `_absolute` (`reader.py:1162-1167`) uses `is_file()`, a `stat` that opens nothing. `glob` opens nothing. The `lexists` and `stat` steps come before the only `os.open`. `root_names_of` (`reader.py:644`) goes through the same `_read_regular`. I found no other path that opens the device.
- `src/autobook/book/reader.py:655-735` (owned file). I tried:
  - a `..` after a symlinked parent (covered by a test);
  - a directory link to the main file's directory;
  - a main file named through a link and then saved by an editor that writes through the link;
  - an editor that breaks the link instead;
  - a parent directory swapped after the open.

  Every case ended in either the correct verdict or a stricter refusal. None gave a false accept that a deterministic test could reach.
- `src/autobook/book/reader.py:225-226` (`repr`). `_coa` and `_corpus` are `repr=False`, and `_loaded` and `_entries` already were. `errors` and `files` remain in the `repr`, but they are the user-facing diagnostics and paths the module docstring says are shown. On an unclean load the contracts are `None` anyway.

## Observations (advisory, not NEEDS-HUMAN)

- The gate's "red without the fix (10 of 68 failed)" (`gate-logs/C4-verify.log`) overstates the base-defect evidence. Only 7 of the 10 reds show a defect in 12f1bee. The other 3 do not:
  - `test_a_main_file_saved_since_the_load_is_still_not_an_owned_file[*-again once it is opened]` fails on base only at the bookkeeping assertion `assert bool(opened) == …` (`tests/ledger/test_reader.py:914`). The base never calls `os.open`, and its verdict matches the expected one.
  - `test_an_owned_file_replaced_after_the_first_look_is_refused` (`tests/ledger/test_reader.py:938-957`) fails on base only on message text. Base refuses too, with "is not included by".

  These 3 are regression tests for the patch's own earlier iterations, which is legitimate. The reviewer should not read "10 reds" as 10 base defects.
- `src/autobook/book/reader.py:704`, `loaded.identity == identity`. This is the iteration-1 inode-reuse pattern, but here it only produces a misleading message, never a false accept. Case: after the load, the main file is saved by rename and frees number N, then the included owned file is saved by rename and gets N on ext4/xfs. `owned_file_problems` then says "is the main file" where "is not included by" fits better. Both are refusals of a file that changed since the load, and the case needs two renames plus number reuse. Per the rubric ("do not iterate review rounds chasing silence"), I am not raising it as a finding.

I tried to refute the evidence, the alias and retake logic, the `insert_pythonpath` guard, the device guard, the owned-file swap handling and the `repr` change, and could not.

<!-- pdca:leaf-complete -->
