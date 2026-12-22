# build-notes — #262 reader load hardening (findings 1-5)

Target: Ralphovi/autobook @ main 12f1bee. All edits in `src/autobook/book/reader.py` (line numbers
below are on the patched file unless marked "base"), the tests in `tests/ledger/test_reader.py`
(appended, from "load hardening" onward), and ch.14 row 101 (`docs/design/architecture/14-threat-model.md:101`).

## Changes
1. **Aliases** – `_snapshot` keeps `names: dict[(st_dev, st_ino) -> name]` (`reader.py:435-446`). A newly
   read file whose identity is already held under another name raises `RefusedLedgerError` naming both
   paths. The by-name skip (base `:424-425`) is untouched, so the main file matched by its own glob is
   still skipped, not refused. Reuses `_Read.identity`, which was already recorded.
2. **Symlinked main + `insert_pythonpath`** – the existing check is split (`reader.py:454-467`): non-main
   keeps its message; for the main file, `realpath(dirname(main)) != dirname(realpath(main))` raises a
   `RefusedLedgerError` naming `insert_pythonpath`. It sits in `_snapshot`, so it runs before any plugin is
   imported. A symlinked main without the option, and one in a symlinked directory, load as before.
3. **Device opened before refusal** – `_read_regular` does `os.stat` first (`:481-488`) and refuses a
   non-regular file with the unchanged "not a regular file" message; `os.open` + `fstat`/`S_ISREG` stay as the
   authoritative check. (A stat failure keeps the "cannot be read: <strerror>" wording the open used.)
4. **lstat→resolve race** – `owned_file_problems` keeps its `lstat` first look (now `_owned_status`,
   `:631-664`), then opens once with `O_RDONLY|O_NONBLOCK|O_NOFOLLOW` (ELOOP -> the symbolic-link message),
   takes `fstat` from the descriptor, and requires the same `(st_dev, st_ino)` as the lstat. The main-file
   check is by identity (`_identity_of_main`, from the loaded snapshot, `os.stat` only for a Reading
   without one), and the loaded-file match is identity + `realpath(parent)/name` (`entry`), which keeps
   the hard-link test green. `owned.resolve(strict=True)` and `os.stat(owned)` are gone. The helper raises a
   private `_NotOwnable` rather than returning many values: ruff PLR0911/PLR0912 flagged the inline version.
   Message texts unchanged (they now print `entry`, which equals the old `resolve()` result).
5. **repr** – `_coa` and `_corpus` get `field(repr=False)` (`:219-220`), as `_loaded`/`_entries` have.
   `root_names`, `files`, `errors` still show; none is a contract.

Module docstring (`:20-55`) and ch.14 row 101 name: aliased file, symlinked main with `insert_pythonpath`,
non-regular file refused before it is opened, and the descriptor-based owned-file check. §14.4 untouched.

## Rejected
- *Parse the alias but skip it* – Beancount's include expansion would still hand the alias to
  `_from_snapshot` (`_SnapshotMoved`, `:505` base) and `options["include"]` ⇔ snapshot would diverge. The
  brief pins refusal.
- *`O_PATH` open for the device check* – the brief accepts the narrow stat→open window; the fstat check
  is authoritative.
- Realpath-compare of the main path for (2) in `read()` instead of `_snapshot`: `_snapshot` is where the
  option is already read, and before the load; no extra parse.

## Behaviour notes for sign-off
(1) and (2) are new refusals (tightening). Beancount itself already reports a main file matched by its own
glob as "Duplicate filename parsed", a load error unrelated to this change; my control test tolerates that.

## Refute-your-own-test (forced answers)
- **(a) Genuine red?** Yes. With `reader.py` reverted to 12f1bee (`git show HEAD:...`), 7 of the 9 new tests fail:
  both alias cases, symlinked-main refusal, both device cases, the lstat swap, and the repr test. The two
  that pass on base are the positive controls (main matched by own glob; symlinked *directory* not refused)
  and are meant to. With the fix: 326 passed, 1 skipped (fava) in `tests/ledger`.
- **(b) Production path?** Yes. Every test calls `reader.read` / `reader.owned_file_problems`. The only
  instrumentation wraps `os.open` (records, then calls the real one) and `os.lstat` (calls the real one,
  then swaps the file once). Nothing re-implements reader logic.
- **(c) Fixture includes the fault?** Yes. A real symlink and hard link under an include glob; a real
  `shared/evilplugin.py` that touches a marker, beside a symlink to a main with `insert_pythonpath` (marker
  asserted absent; it would be created on base); the real `/dev/null` by absolute include and by symlink;
  the swap is a real unlink + symlink to a second included file with matching root names, which on base
  yields `()`. (4) is deterministic (the swap is triggered inside the lstat wrapper, no timing).
  The plugin test restores `sys.path` and `sys.modules["evilplugin"]`.

## Gates run (nox, network allowed for tool install)
`nox -s fmt lint types typos docs` all green; `pytest tests -m "not live_paperless and not applier"`
green on the host venv. I did not run `./engine/scripts/run-verify.sh` (needs the driver's reconstructed
worktree); the red/green above was done by hand with the instance `.venv` python, a 300 s timeout, and
`PYTHONPATH=src`.
