# Build notes: issue 246, `rules-accept-writer` (iteration 2)

Built on the stack base `769566e8bb82659a53a3db1eab9879355d3001a3` (`pdca-integration/main-rd25cefd884af`).
I applied `iteration-v1/patch.diff` unchanged, then made the fixes below. All `path:line`
references are in the patched worktree. I did not commit, push or open a PR.

The v1 notes (`iteration-v1/build-notes.md`) still hold for everything not covered here:
the staging v3 schema, `open_as_is`/`open_current`, `trial mine` suppression, the privacy
of messages, A8's equality check, and points 1–3 and 5–10 of "For sign-off".

## Carry-forward: what each finding became

### 1. `_settle` cut a rule another run had recorded (T3)

- `_additions` now also returns the IDs whose text is actually in `added`
  (`src/autobook/pipeline/rule_accept.py:172-212`).
- After a rollback, `_settle` takes the append back only if
  `appended.isdisjoint(store.accepted_rules())`, read under a fresh `BEGIN IMMEDIATE`
  (`rule_accept.py:281-300`, test at `:299`). If any appended rule has a record, the bytes
  stay.
- I use the appended IDs rather than every `a` ID on purpose. A rule that was already in
  the file and was only being recorded is not part of `added`. If another run records it,
  the take-back must still go ahead.
- Test: `tests/test_rules_accept.py:1159`
  (`test_a_rule_another_run_recorded_after_the_rollback_stays_in_the_file`). Run 1 appends
  POWER and KAPPA and is interrupted before COMMIT. At the start of its clean-up
  transaction, before it takes the lock again, a real nested `rules accept` of a POWER-only
  file runs, records POWER and exits 0. The test then checks:
  - every recorded rule is in the file, and both rules are still there;
  - rerunning run 1's file is refused with exit 5 ("already accepted");
  - a file that marks only KAPPA records it and appends nothing.

### 2. An in-place save right after `os.write` was cut from 369 to 116 bytes (C5, A6d)

- **I removed `_cut_own_write` entirely.** Right after the write, the file can hold
  `X + added` with `X ≠ before`. That state has two causes that look identical byte for
  byte:
  - (i) an editor saved `X` in place between the pre-write check and the write syscall,
    and our append landed behind it;
  - (ii) an editor read `before + added` after the write and saved it with an earlier line
    changed.

  Offset, size and tail are the same in both cases. mtime/ctime ordering cannot be read
  atomically with the write, and no editor takes a lock. The sign-off asks to cut "only
  when it is provably our own unchanged tail". That is only provable when the file holds
  exactly `before + ours`, which is A7's take-back rule. So there is now **one** truncation
  path, `take_back` (`rule_accept.py:361-376`), and nothing else ever truncates.
- `append` (`rule_accept.py:340-359`) no longer checks right after the write. It writes,
  refuses a short write, runs `fsync`, then does the final identity-and-content check
  before COMMIT. On any failure the caller's `take_back` (`:123-127`) applies.
- Test: the A6 matrix gains `after-the-write` cases (`tests/test_rules_accept.py:947-948`,
  hook at `:988`). The save runs inside the `os.write` wrapper, after the real syscall and
  before the wrapper returns, in place and by rename, with `_earlier_line` (the reviewer's
  case) and `_same_length`. The user's bytes survive byte for byte. A rerun records the
  rule the save kept, or appends it once.

### 3. A short write plus `KeyboardInterrupt` left invalid TOML (A7/A8, T5)

- `take_back` no longer needs to know how many bytes `os.write` returned. It reads the
  descriptor's offset: with `O_APPEND`, only a write moves it, and the kernel moves it
  inside the syscall. From that offset it computes `got_in = offset − len(before)`, and it
  truncates only when the path names the descriptor and the file holds exactly
  `before + added[:got_in]` (`rule_accept.py:330-334`, `:371-372`).
- After truncating, it seeks back to 0, so `has_written()` is false and `_settle` does
  nothing more. If an interrupt lands between `ftruncate` and `lseek`, a second
  `take_back` sees `before ≠ before + added[:got_in]` and leaves the file alone.
- Test: `test_a_write_that_stops_part_way_is_cut_off` is now parametrised
  `[returns, interrupted]` (`tests/test_rules_accept.py:1130`). The interrupted case
  writes half the payload through the real `os.write`, then raises `KeyboardInterrupt`
  before returning. Expected result: exit 130, rules file and store byte-identical, and a
  succeeding rerun.

### Docs (T2): `05-building-block-view.md:1693` vs `14-threat-model.md:155`

- ch.5 *Order* and *Repair* (`05-building-block-view.md:1688-1704`) no longer promise to
  cut the appended bytes behind a save made before the write. They now say:
  - an editor's save is never cut, whichever side of the write it landed;
  - such a call exits 2 and records nothing;
  - after a rollback, the append is taken back only while none of its rules has a record.
- ch.14 table rows (`14-threat-model.md:80-81`) and the §14.4 residual (`:151-159`) say
  the same. The residual now names the pre-write in-place window: the save is kept, and the
  rule behind it is left unrecorded. The old "taken for one made before the write: the
  appended rule is cut off" exception is gone, so the two chapters agree.
- The module docstring (`rule_accept.py:14-31`) is updated to match.

## For sign-off (please read these)

1. **A6(d) as literally worded, versus the sign-off.** A6(d) says the user's saved bytes
   are what the file holds afterwards, byte for byte, for any in-place save between the
   content check and COMMIT. The sign-off says never cut a save that landed after the
   write. These conflict only for an in-place save landing in the microsecond gap between
   the pre-write `pread` check and the `os.write` syscall. I followed the sign-off and A7.
   - In that gap, the file afterwards holds every byte the user saved, followed by our
     rule, which has no record.
   - The command exits 2 (`MOVED`) and records nothing.
   - The same candidate file, run again, records the rule (A8). Alternatively, the user
     deletes it.
   - Tests `before-*-in-place` assert this (`tests/test_rules_accept.py:996-1003`).

   A rename save in that gap is unaffected: the path holds the user's file exactly.
   Telling the two cases apart would need a lock that editors take. The only
   kernel-backed option I found is a Linux write lease (`F_SETLEASE`). I ruled it out
   because:
   - it needs a SIGIO handler;
   - every opener of the file blocks for up to `lease-break-time` (45 s);
   - the test hooks, which open the file from the same process, would deadlock;
   - the brief says no lock closes these windows before #38.
2. **After the two-run race (finding 1), the first file is refused when run again.** Run 1
   exits 130. Its file is then refused with exit 5 ("already accepted"), because POWER now
   has a record. KAPPA is in the rules file without a record. A file that marks only KAPPA
   records it. `trial mine` will not offer KAPPA again (B3: its rule is in the file), so
   the user re-marks lines in the saved file. The other option is to truncate back to the
   recorded prefix of the append. That only works when the recorded rules come first in
   the append, and I judged the bookkeeping not worth it. If you want it, say so.
3. The first-use choices (create the store on accept; refuse a missing rules file) and the
   refusal of a rerun after a successful accept are unchanged from v1, as the brief asks
   you to confirm.
4. **Housekeeping, my slip:** a scratch copy of the new `rule_accept.py`,
   `.rule_accept.v2.scratch`, is left untracked in the worktree root. I made it while
   swapping in v1's writer to prove the new tests red. It is excluded from `patch.diff`,
   and the harness reclaims the worktree. The `/tmp/autobook_docs_246.py` from v1
   (v1 note 11) still exists. This round wrote nothing outside the worktree and the bundle.

## Alternatives ruled out (with cost)

- **Keep `_cut_own_write` but also require the prefix to equal `before`.** That makes it
  identical to `take_back`, so it is redundant. Removing it deleted 15 lines and the extra
  check after the write (one `_holds` call).
- **Loop on short writes until the whole append is written** (about 4 lines). On a regular
  file a short write means `ENOSPC`, `EFBIG` or a signal, and the next write would fail or
  repeat the problem. The brief wants one write. Taking back a partial append gives the
  same end state with less code.
- **Trim the append to the recorded prefix in `_settle`** (sign-off note 2): about 15
  lines of offset bookkeeping for each appended rule, and it only helps when the recorded
  rules come first. Not done.

## Verification

- `./engine/nox.sh gate` (`nox -s gate`) passed: fmt, lint, mypy --strict, 2728 tests
  (15 deselected, live Paperless), licences, typos and docs. I made one comment-only edit
  to the docstring after that run; `fmt`, `lint`, `types`, `docs`, `typos` and the test
  file were re-run and are green.
- `gitleaks stdin` over the touched source, test and doc files found nothing. All fixture
  data is invented.
- `engine/scripts/run-verify.sh` (C4-verify) with this bundle reported:
  `C4 PASS — red without the fix (115 of 569 failed), green with it`.

## Refuting the test

**(a) Genuine red? Yes, at two levels.**
- *Whole patch:* C4-verify reverted every production hunk and re-ran the bundle's tests:
  115 of 569 failed, with no import or collection errors. With the hunks re-applied, all
  passed.
- *This iteration's fixes:* I swapped v1's `rule_accept.py` back in, with everything else
  equal, and ran `tests/test_rules_accept.py`. 7 tests failed:
  - `right-after-edit-in-place` (finding 2: v1 cut the save);
  - `part-way[interrupted]` (finding 3: v1 left half a table);
  - `test_a_rule_another_run_recorded_after_the_rollback_stays_in_the_file` (finding 1:
    v1 left POWER recorded but missing from the file);
  - the four `before-*-in-place` cases (the contract change in sign-off note 1).

  With the new writer restored, all 115 tests pass.

**(b) Production path? Yes.** Every test drives `cli.main(["rules", "accept", …])`
against candidate files written by the real `trial mine`, a real rules file and a real
SQLite store. The hooks wrap the real `os.write`, `os.fsync` and `Store.transaction` to
place an event at a named point. They call the real function and replace no logic.

**(c) Fixture includes the fault? Yes.**
- The editor save is a real write to the rules file, in place (`write_bytes`) or by
  rename, issued inside the `os.write` wrapper after the real syscall.
- The second run is a real nested `rules accept` that takes the real SQLite lock and
  commits.
- The short write is a real partial `os.write` to the rules file.
- The Ctrl-C is a real `KeyboardInterrupt`, raised where it would arrive. The interrupt
  is the only injected element, as in v1, because it cannot be produced on demand.
