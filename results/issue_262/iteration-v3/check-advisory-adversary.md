# Adversarial review: issue 262 (reader load hardening, round 3)

**Verdict: I could not refute the fix.** I raise no NEEDS-HUMAN item. The bullets below are what I attacked and what held. The non-blocking observations at the end carry no tag on purpose, and none of them is worth a rebuild.

## Evidence re-run

- I re-ran `tests/ledger/test_reader.py` against the patched tree, copied into my scratch directory with `PYTHONPATH` pinned to the copy. I checked that `autobook.book.reader.__file__` was the copy. Result: 62 passed. The frozen `gate-logs/C4-verify.log` shows the red leg: 7 of 62 fail with the production hunks reverted, one per finding (1)–(5), with (1) and (3) parametrised. Each red is the defect itself, not a side effect:
  - (1) The load is not refused.
  - (2) No refusal, and the plugin from `shared/` runs.
  - (3) `os.open` is called on the device.
  - (4) The verdict is `()`.
  - (5) `Girokonto` appears in the `repr`.
- All the tests drive the production entry points (`reader.read`, `reader.owned_file_problems`). None re-implements the logic. (4) is made deterministic through the pinned `os.lstat` swap point, not through timing.

## Mutation probes of the guards (tests/ledger/test_reader.py)

- The previous rounds' defects are now guarded:
  - **First-name re-check.** Dropping it at `src/autobook/book/reader.py:452`, keeping only `_names(filename, …)`, fails `test_a_file_number_a_save_frees_and_another_save_reuses_is_retaken_not_refused` (`tests/ledger/test_reader.py:688`). The round-2 finding that this test could not go red is resolved.
  - **Main file saved by rename.** Dropping the fresh-`stat` fallback in `_is_main` (`src/autobook/book/reader.py:695-700`) fails `test_a_main_file_saved_since_the_load_is_still_not_an_owned_file` (`:875`).
- Two guards can be removed with all 62 tests still green. Neither changes a verdict I could construct:
  - The `_names(filename, …)` half of the alias re-check (`src/autobook/book/reader.py:452`).
  - The lstat-vs-fstat identity compare in `_owned_status` (`src/autobook/book/reader.py:680-681`). If the path is swapped for another regular file between the two calls, the verdict is still taken from the opened descriptor and matched by identity and directory entry (`:727-735`), so it refuses or accepts the file that was actually opened.

  These are redundant defensive checks. Their missing tests are not a defect class in the rubric.

## Attempts to break the fix (all held)

- **(1) Aliases** (`src/autobook/book/reader.py:441-456`):
  - The main file matched by its own `*.beancount` is still skipped by name (`:447`, test `:737`).
  - A symlinked main file whose target sits in the same globbed directory is refused as an alias. Before the fix it was parsed twice, and Beancount's own loader does the same, so this is the intended tightening.
  - A genuine alias found during a save is retaken, not refused. A file number reused by a later save is retaken because the first name no longer names that file.
  - A refusal from the first snapshot is still final. `_SnapshotMoved` now retakes (`:378-383`). After three attempts the existing "changed while it was loading" refusal is raised (`:397`), so it never loops.
- **(2) `insert_pythonpath`** (`src/autobook/book/reader.py:464-477`): I checked Beancount 3.2.3 in the project venv (`beancount/loader.py:557`). It inserts `path.dirname(omap["filename"])`, and that filename is `normpath(source)`. The reader passes `report_filename=filename` with `filename == normpath(abspath(main))` (`reader.py:1160`, `:447`), so the check compares the same directory Beancount puts on the import path. I tried four layouts:
  - A link to a sibling in the same directory: allowed, and correctly so.
  - A link into a subdirectory: refused.
  - A symlinked directory: allowed, test `:780`.
  - Chained links: `realpath` resolves them fully.
- **(3) Devices** (`src/autobook/book/reader.py:499-506`): `os.stat` follows the link and opens nothing. It does not block on a FIFO either. `lexists`, `glob` and Beancount's `path.exists` open nothing before the refusal. The stat→open window is the accepted narrow window the brief pins.
- **(4) The owned-file check** (`src/autobook/book/reader.py:654-746`):
  - `O_NOFOLLOW` affects only the last component, so a `..` after a symlinked parent still resolves as the kernel resolves it. That is the round-1 case, guarded by test `:858`.
  - `entry = realpath(parent)/name` equals the base's `resolve(strict=True)` once the last component is known not to be a link, so the message texts are unchanged.
  - Opening needs read permission, which the base did not. A loaded file was readable, so no valid case regresses.
- **(5) `repr`**: `_coa` and `_corpus` are `repr=False` (`src/autobook/book/reader.py:225-226`). The fields still shown are `main`, `root_names`, `files` and `errors`, and none carries the contract of a clean load.
- **Docs**: ch.14 changes only row 101 (`docs/design/architecture/14-threat-model.md:101`), so §14.4 is left to #263.
- **Rubric surfaces**: nothing in this diff touches money, ledger writes, the `beancount` boundary (it stays inside `book/`) or privacy. The `repr` change reduces privacy exposure.

## Non-blocking observations (untagged: I do not recommend a rebuild)

- **`_is_main` and a reused file number** (`src/autobook/book/reader.py:693-694`), the same class as the round-1 finding but harmless here. On a *stale* reading, suppose the main file is saved by rename, which frees number N, and the owned file is then saved by rename and gets N. `owned_file_problems` then says "is the main file" where the base said "is not included". Both are refusals and both are cured by reading again. Only the wording is wrong, and it is never a permanent false refusal of a fresh load.
- **A hard-linked main file** in a shared directory with `insert_pythonpath` passes the `realpath` test (`src/autobook/book/reader.py:469-470`). By the brief's own definition the directory does hold the file, and it is the same exposure as keeping the main file in a shared directory at all. That is outside this diff's scope, so I did not file it.
- **A loose test match.** `test_a_symlinked_main_file_may_not_set_insert_pythonpath` (`tests/ledger/test_reader.py:773`) matches only `"insert_pythonpath"`, which the older "only the main file may" message also contains. It still goes red when the new refusal is removed, so the test is sound. It just does not say which refusal fired.

<!-- pdca:leaf-complete -->
