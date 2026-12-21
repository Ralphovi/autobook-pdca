# Build notes — issue 246 / rules-accept-writer, iteration 6

Withheld from the reviewer. All `path:line` citations are on the target tree, which is the
folded base `769566e` with this bundle's `patch.diff` applied, in `$PDCA_WORKTREE`.

## What this iteration is

This build starts from iteration-v5's `patch.diff` (`results/issue_246/iteration-v5/patch.diff`),
applied unchanged to `769566e`. On top of it I fixed only the four carry-forward items. The
sign-off said: "Fix only these implementation errors in src/autobook/pipeline/rule_accept.py,
each with a test, and change nothing else". The delta over v5, measured as a tree diff between
v5's tree and this one:

```
docs/design/architecture/05-building-block-view.md |   8 +-
docs/design/architecture/14-threat-model.md        |   2 +-
src/autobook/pipeline/rule_accept.py               | 113 +++++++++---
tests/test_rules_accept.py                         | 198 ++++++++++++++++++---
4 files changed, 273 insertions(+), 48 deletions(-)
```

The two doc edits are one sentence each. They are there because the brief requires ch.5,
ch.14 and the `rule_accept` docstring to state the same contract, and item 2 moves one
boundary in that contract (see "Behaviour change to confirm at sign-off" below). I changed no
other production file. `cli.py`, `staging.py`, `trial.py` and `rules.py` are as v5 left them.

I opened only the brief, v5's `patch.diff` (the base for the carry-forward's line numbers),
v5's `session-carry-forward` (the same text as the brief's block), and v5's
`check-advisory-security-review.md`. I read the last one because item 2 says "add the
reviewer's settrace + failing-COMMIT reproducer as a test", and the reproducer is described
there.

## Item 1 (P1): reason after a length-changing W4 save and a write that raises

**Cause.** v5's `_written_count` (v5 `rule_accept.py:646-651`) took w as "offset − len(before)"
when the write returned no count. A W4 save lands in place just before the write. If it
changes the file's length, it moves where the O_APPEND write begins, so "offset − len(before)"
is off by the save's length difference. `named_now` then compared the file's tail against the
wrong prefix of B. For a B[:w] that stops before the first rule ID, the "contains an ID" test
also failed. The user was told `CHANGED` ("nothing was changed or recorded: run the same
command again") when the file did not load because of our bytes. A retry then exited 2 with
`INVALID`.

**Fix.** `_RulesFile._got_in` (`src/autobook/pipeline/rule_accept.py:671-691`) and `_offset`
(`:693-701`), used by `named_now` at `:665`. Where the write returned a count, it is used as
before. Where it returned none, the offset is still the evidence. Only the write moves it, and
the descriptor's offset starts at 0 because every read is a `pread`. So an offset of 0 means
nothing got in, and the result is 0. Otherwise what got in is the longest start of B that the
file ends with, bounded by `min(len(B), offset)`. Only starts that end in the file's last byte
are tried (`rfind`), so the loop is linear in the number of such bytes, not quadratic. The
take-back's cut rule is unchanged (`:611-641`): it still cuts only an exact `before + B[:w]`
with `w = offset − len(before)`, as A7 specifies. Only the diagnostic changed.

**Why not the human's literal suggestion of "the file length at write time".** I tried to find
a race-free source for it and there is none.
- O_APPEND sets the offset to EOF inside the write system call, so only the returned count
  separates "where it began" from "how much it wrote". That count is exactly what is lost here.
- `fstat(fd).st_size` taken right before `os.write` does not help. The brief's W4 injection
  and v5's `_saved_then_written` helper (`tests/test_rules_accept.py:1594`) both put the save
  inside the `os.write` call, before the real system call, so after any measurement production
  code can take. With that `fstat`, the test's case still computes `offset − len(before)`:
  `len(S) + w − len(before)` with `_at == len(before)`. The test stays red. That is +3 lines of
  production for no fix.
- `lseek(fd, 0, SEEK_END)` before the write would move the offset, which A6(d) forbids.

So "the start of B that ends at the offset" is the closest observable reading of "the offset
relative to the file length at write time". I bounded it by the offset and gated it on the
offset having moved, so a write that got nothing in can never match the save's own trailing
"\n" (B always starts with "\n[[rule]]").

**Residual, recorded so the human can judge it.** If the count is lost and a later same-length
save rewrote the tail so that it still ends with a different start of B (in the extreme, just
"\n"), `_got_in` can return a small non-zero w. The reason then becomes `CHANGED_UNLOADABLE`
where the exact rule would say `CHANGED`. This only happens when the file does not load, and
the unloadable message ("fix or remove the end of the rules file") is the correct action then.
It also cannot happen outside tests. CPython's `os.write` loses a count only when a signal
handler raises right after the system call, and that path prints `interrupted` and never
reaches `named_now`. A real `OSError` from `write(2)` means that call wrote nothing, so the
offset stays at 0 and `_got_in` returns 0. The "writes then raises ENOSPC" case exists only
because A7 asks for it to be modelled.

**Test.** `test_a_save_in_place_before_the_write_is_left_with_what_got_in_behind_it`
(`tests/test_rules_accept.py:1624-1676`) is now parametrised over
`way ∈ {returns, enospc}` (`:1624`). `_saved_then_written(..., raises=True)` (`:1594-1621`)
writes B[:w] and then raises `OSError(ENOSPC)`. I added a second length-changing save,
`"longer"` (`:1576`), next to the shorter `"rule-list"`, so both directions are covered. That
gives 3 saves × 4 write sizes × 2 ways = 24 rows. Each asserts one `os.write` call, F == S +
B[:w], nothing recorded, and the reason chosen by whether F loads. For unloadable rows it also
asserts the `INVALID` refusal on re-run and success after the hand repair.

## Item 2 (P2): a signal while handling a failed COMMIT skipped the take-back

**Cause** (v5 `rule_accept.py:382-383`, the security review's Low). `Store.transaction` runs
`COMMIT` outside its `try` (`src/autobook/staging.py:577`). A COMMIT that fails with
`SQLITE_BUSY` leaves the transaction open and enters `except Exception as failure:` with
`settling` still False. A handler run there raised `Interrupted` inside the `except` clause.
The sibling `except BaseException` does not catch that, so `_settle` never ran. The block
stayed without a record, `closing(store)` rolled back, and only `interrupted` was printed.

**Fix, as the sign-off prescribed.** `signals.committing = True` is now the last statement of
the transaction body (`rule_accept.py:385-387`). From then on, `_Signals._handle`
(`:507-516`, the branch at `:510-513`) holds the first signal in `held` and never raises. The
state lives at `:485-486` and is documented in the class docstring at `:466-481`. On a failed COMMIT, the
`except Exception` handler sets `settling`, runs `_settle`, and only then raises
`Interrupted(held)` (`:388-392`). On a successful COMMIT, the held signal is dropped and the
run exits 0, which is A7's "signal at COMMIT" rule. Signals after `settling` are dropped
exactly as before.

**Alternatives ruled out.**
- A `try/finally` inside the `except` clause. It cannot cover the `except` line itself. The
  trace shows a 'line' event on the `except` line before its first statement: v5's first
  traced line is 382 (the `except`), not 383. A handler run there still escapes.
- The reviewer's other route: set `settling` before control leaves `Store.transaction` on a
  failed COMMIT. That means wrapping or changing `staging.py:565-577`, which the carry-forward
  told me not to touch. Sketch: about 6 lines in `staging.py` plus a callback parameter on
  `transaction()`, which every other caller would see.

**Behaviour change to confirm at sign-off.** Holding "once the body has completed" moves one
boundary. A signal handled after the final check but before the `COMMIT` call starts is now
treated as "at COMMIT". It is held, COMMIT commits, and the run exits 0 with every record. v5
took the block back and exited 128+n. That window is a few bytecodes, from the body's last
statement to `execute("COMMIT")`. The sign-off's wording ("record rather than raise once the
`with` body has completed") implies this move, and A7 already accepts that a signal delivered
during `COMMIT` ends with the accept done. To match it I moved v5's `before-commit` row out of
`test_a_signal_before_the_commit_takes_the_write_back`, which now covers write, records and
final-check (`tests/test_rules_accept.py:2433-2456`). The row now sits in
`test_a_signal_once_the_body_is_done_changes_nothing_where_the_commit_returns` (`:2498-2519`),
which asserts exit 0, every record committed, handlers restored, and A8's refusal on re-run,
for SIGTERM, SIGINT and SIGHUP. The brief's three hook points (after the write, after the
records, after the final check) still take back, with all four names, KeyboardInterrupt
included. ch.5 (`docs/design/architecture/05-building-block-view.md:1737-1742`), ch.14
(`docs/design/architecture/14-threat-model.md:81`) and the docstring (`rule_accept.py:38-45`)
each gained one sentence stating this.

**First-cause nuance, accepted as prescribed.** A signal handled after COMMIT failed but
before the `settling = True` line ends the call `interrupted` (143), not with the staging
reason. That is the prescribed "run `_settle`, then raise the recorded signal". The take-back
runs either way. In CPython 3.14 nothing between the failed `execute("COMMIT")` and that line
checks for pending signals, so only a trace function reaches it. From `settling = True`
onwards the signal is dropped and the failure's reason stands.

**Test (the reviewer's reproducer, made line-independent).**
`test_a_signal_in_the_handling_of_a_failed_commit_does_not_skip_its_take_back`
(`tests/test_rules_accept.py:2522-2558`). It runs in the real-signal subprocess
(`_SIGNALLED`). `Busy` (`:2353-2370`) makes the first COMMIT raise
`OperationalError("database is locked")` and leave the transaction open, as SQLITE_BUSY does.
A trace function (`:2379-2396`) traces `rule_accept._commit` only. After the COMMIT fails, and
only while a handler of the call is installed, it sends a real SIGTERM (`os.kill`) on the k-th
'line' event. A dry run with no signal counts the lines. Then k = 1..N each run once and
assert: the file as read, nothing recorded, the store byte-identical, handlers restored, and
the outcome sequence `[(143, interrupted)]*h + [(2, STAGING)]*(N−h)` with h ≥ 1.
- Observed on the fix (3.14): traced lines `[388, 389, 390, 391, 393, 394, 396, 402]` (the
  `except` line through `signals.restore()`). Outcomes: 143, 143, then six of `(2, STAGING)`.
  Every one taken back.
- Observed on v5's `rule_accept.py`: at k = 1 (v5 line 382) the file kept the block, so the
  test fails at `world.rules.read_bytes() == RULES`. That is the review's finding.
- I ran it in a subprocess rather than in-process because SIGTERM's prior disposition is
  `SIG_DFL`. A regression that left the handler uninstalled would kill pytest itself instead
  of failing one test.

## Item 3 (P3): a directory or another user's file as `--rules`

**Cause.** v5's `_RulesFile.opened` opened `O_RDWR|O_APPEND` before any type or ownership
check (v5 `:529-542`). For a directory (EISDIR) or a file the user cannot write (EACCES), the
open failed and gave `UNREADABLE` instead of A5's not-private reason. An `x`-only file opened
`O_RDONLY` and did get `NOT_PRIVATE`, so the reason also depended on the marks.

**Fix.** `_check_named(path)` (`rule_accept.py:711-725`), called first in `opened` (`:553`).
It calls `os.stat` on the path (following a link, as A1c requires) and then
`rules.check_private`. ENOENT gives `MISSING`, any other OSError gives `UNREADABLE`, and a
`RulesError` gives `NOT_PRIVATE`. The `fstat` check on the opened descriptor (`_read`) stays
and is still the authoritative one for the bytes that are read. `--check` goes through the
same `opened`, so it gives the same reason. Re-checked consequences:
- A FIFO is now refused before it is ever opened.
- 0400 and 0200 own files still pass the stat check and fail the open, giving `UNREADABLE`.
- A dangling link gives `MISSING`.
- A group-readable target gives `NOT_PRIVATE`.
- The new `stat` runs before the write, so it is outside A6's counted calls.

**Tests.**
- The A5 expectation the carry-forward named is corrected: `a-directory` → `NOT_PRIVATE`
  (`tests/test_rules_accept.py:1096`).
- New: `test_a_file_of_another_user_is_refused_as_not_private` (`:1126-1165`). It is
  parametrised over `--rules` naming the file versus a link to it, and over an accepting file
  versus an `x`-only file. It checks `--check` and the run, both `(2, NOT_PRIVATE)`.
- A non-root test cannot create another user's file, so `/etc/passwd` stands in (root-owned,
  never writable by the user). The test skips as root or when no such file exists, and it
  never reads the file's content. It compares inode, size and mtime only, so a failure diff
  cannot print local account names.
- On v5 the two accepting rows go red (`UNREADABLE`). The `x`-only rows were already
  `NOT_PRIVATE` on v5 and are kept as the "same reason whatever the marks" guard.

## Item 4 (optional, C5): signal setup at the CLI boundary — not done

Sketch of the smallest honest version: a public `Signals` guard built by `cli._rules_accept`
(main thread) and passed into `accept(..., signals=guard)`, which arms it just before the
write. That is about +12/−8 lines in `rule_accept.py`, +2/−1 in `cli.py`, and `__all__`
changes.

I didn't do it for three reasons:
- **No red→green possible.** The CLI is the only caller and always runs on the main thread, so
  the probe's early return (`rule_accept.py:491-492`, in `_Signals.catch`) is unreachable
  from it.
- **Installation can't move earlier.** Installing the handlers around the whole `accept` call
  in the CLI would change behaviour outside the write section. Example: a SIGTERM during the
  5 s SQLite busy wait would then wait for the interpreter instead of ending the process. A7
  says "Outside that section, behaviour does not change". So the writer must still arm at the
  write, and the move only turns the probe into a parameter.
- **It adds churn.** It is new public API on the writer, in the round meant to only fix
  defects.

Worker-thread callers do not exist. If one appears (GTK, #12), it is the place to decide this.

## Refute-your-own-test (forced)

- **(a) Genuine red? Yes.**
  - I restored v5's `rule_accept.py` (the carry-forward's base) and ran the new and changed
    rows. 10 failed:
    - both `a-directory` rows (`UNREADABLE`);
    - both accepting rows of the another-user test;
    - `longer` and `rule-list` × `short-before-the-first-id` × `enospc` (`CHANGED` instead
      of `CHANGED_UNLOADABLE`);
    - the failed-COMMIT trace test (block left in the file at k = 1);
    - the three `before-commit` held rows (v5 took the block back).
  - With my `rule_accept.py` back, all pass.
  - C4-verify (`engine/scripts/run-verify.sh`), whose red leg reverts every production hunk to
    `769566e`: green 687/687, red 232 of 687 failed (no collection errors), `C4 PASS`.
- **(b) Production path? Yes.**
  - Every row drives `cli.main(["rules", "accept", …])`, in-process or in a
    `sys.executable -c` subprocess importing `autobook.cli`.
  - The injected faults sit at the OS/SQLite seam only: an in-place save inside `os.write`;
    `os.write` raising after writing; a connection whose COMMIT raises; a trace function
    placing a real SIGTERM.
  - None of `_got_in`, `_check_named`, `_Signals` or `_commit` is stubbed.
- **(c) Fixture includes the fault? Yes.**
  - The W4 rows make a real save that changes the length (shorter and longer) and land it
    before the real write system call.
  - The P2 row really fails COMMIT with the transaction left open, verified by the run
    reaching `_settle`'s in-transaction branch and cutting the file.
  - The P2 signal is a real `os.kill(SIGTERM)` handled by the installed handler.
  - The P3 rows use a real directory and a real root-owned file.

## Commands run (project runners only)

- `./engine/nox.sh test-3.14 -r -- tests/test_rules_accept.py tests/test_staging.py
  tests/test_rule_candidates.py tests/test_admission.py tests/test_skeleton.py`: 687 passed.
- `./engine/nox.sh gate` (fmt, lint, types, the whole suite, licences, typos, docs): success,
  2846 passed. I edited the docstring wording (a rewrap) after starting it, so I re-ran
  `fmt lint types typos docs` after: all success.
- `./engine/scripts/run-verify.sh` with `PDCA_BUNDLE`/`PDCA_WORKTREE`: `C4 PASS`. The worktree
  was confirmed equal to base + `patch.diff` afterwards.
- The target's commit hooks (`.pre-commit-config.yaml`) are the secret guard only:
  machine-local files and gitleaks. The patch adds no such file and no credential.
- `patch.diff` was checked to apply with `git apply --cached --check` onto a `769566e` index
  (scratch index under the worktree's ignored `.nox/`).

No external dependency beyond the brief's "none" was needed, and there is no NEEDS-HUMAN
dependency marker.
