# Build notes: issue 246, `rules-accept-writer` (iteration 3, re-plan v3)

Built on `$PDCA_VERIFY_BASE` = `pdca-integration/main-rd25cefd884af` @ `769566e` in the
worktree `$PDCA_WORKTREE`. As the brief's prior-art section directs, I applied
`iteration-v2/patch.diff` unchanged first, kept its accept path, escaping, privacy masking,
staging v3 and `trial mine` suppression, and rewrote the writer and the tests for v3's
contract. All `path:line` refs below are in the patched worktree. I committed, pushed and
opened nothing.

## What changed from v2, and why

### The writer (`src/autobook/pipeline/rule_accept.py`)

- **Order in the transaction** (`_commit`, `rule_accept.py:291-324`): `_refuse_accepted`,
  `store.upgrade()`, pre-write check `target.check(b"")` (`:308`), one write
  (`_RulesFile.append`, `:437-453`), the records (`_record`), final check
  `target.check(added)` (`:312`), then COMMIT. The records are inserted after the write, as
  A7(iii) assumes ("a `sqlite3.Error` on the record insert … after the write").
- **v2 failure (2), the final check** (`_RulesFile.check`, `:455-471`): it asks the path
  first (`os.stat` through `_is_named`, `:503-509`), then reads the content in one
  `os.pread(fd, len(expected) + 1, 0)` (`:467`). That read is the last `os.*` call on the
  file before COMMIT. The descriptor's identity is taken once with `fstat` when the file
  is opened (`_read`, `:511-529`), because an fd's inode never changes, so no `fstat`
  follows the read. The A6(d) dry run counts exactly `[stat, pread]` after the write.
- **v2 failures (1) and (3), the take-back** (`take_back`, `:473-501`, and `_cut`,
  `:532-546`):
  - It reads `lseek(SEEK_CUR)`, then `os.stat`, then one `pread` (`:490`). The cut
    (`ftruncate`, `:493`) is decided only from those bytes.
  - It cuts in two cases:
    - the file is exactly `before + B[:k]` (our own write, whole or short);
    - `B[:written]` sits at the end, exactly where the write left it, and the whole file
      does **not** load (`rules.loads(found)`, `:543`). This is A7(ii): `S + B` with
      `rule = []` ends as F == S.
  - In every other case it leaves the file alone. A7(i)'s `S + B` loads, so it stays
    (F == S + B, exit 2 `CHANGED_LEFT`), and a replay records it.
  - A save that lands before the take-back's read and does not contain B is therefore
    never cut. That holds for every injection point, which the A7 test proves.
- **v2 failure (4), the messages** (`_told`, `:374-383`):
  - `take_back` sets `left` only when the path still names our file and our bytes are
    still at the end (`:499-500`). `wrote` is set before the write syscall (`:442`).
  - Six fixed reasons (`:69-106`), chosen by cause (changed, unwritable, staging) and by
    whether F holds B. They are quoted verbatim from the brief.
- **A7(iii), a failed COMMIT** (`_settle`, `:345-371`):
  - If the transaction is still open, it takes B back under the lock, then calls the new
    `Store.rollback()` (`staging.py:579-583`), so the transaction is ended here and not
    left to the connection close.
  - If SQLite ended the transaction itself, it re-takes the lock and cuts only while none
    of the appended IDs has a record (v2's rule, `:370`).
- **A3, the recomputed ID** (`_check_lines` / `_own_id`, `:146-182`): it builds a
  `mining.Candidate` from the line's tier, source, sign, key and **mined** target, and calls
  #245's `candidate_id` unchanged, so the format is not re-implemented. It runs on every
  line, whatever the status. Reason: `the ID does not match the line's rule`.
- **A1c, symlinks** (`_RulesFile.opened`, `:411-435`):
  - One `os.open(O_RDWR|O_APPEND|O_NONBLOCK)` without `O_NOFOLLOW`, as `rules.load` opens
    it. The privacy check is `rules.check_private(os.fstat(fd))` on the target.
  - `before` is read through that same descriptor with `pread`, so the offset stays 0
    until the write. The take-back reads where the write ended from that offset.
  - A dangling link gives `ENOENT`, which maps to `MISSING`. A link retargeted mid-call
    shows in `os.stat(path)` against the cached `fstat`.
  - An `x`-only file opens `O_RDONLY`.
- **A5, the fixed reasons**:
  - `MISSING`: `FileNotFoundError` at open.
  - `NOT_PRIVATE`: `check_private` refuses (not a regular file, another owner, or mode).
  - `UNREADABLE`: any other `OSError` at open or read, a short write, or `ENOSPC`.
  - `INVALID`: `RulesError` on `before`.
  - `NO_ROOM`: `RulesError` on `before + B`.
  - No `RulesError` text is ever passed on.
- **`--check`** (`accept`, `:122-143`; `_refuse_accepted_as_is`, `:273-280`):
  - It makes the same refusals, in the same order. That includes opening the rules file
    `O_RDWR` when there is an `a` line, so a read-only file gives the same `UNREADABLE`.
  - It then reads the store with `open_current`, takes no transaction and creates nothing.
    It opens the store whenever the real run would (any `a` or `x` line), so a
    group-readable or v9 store gives the same `StoreError`.
- **The short-write window: key order** (`_rule_text`, `:235-270`). The order is `id`,
  `created-by = "mined"`, `auto`, `mined_cutoff`, `held_out`, `match`, `sign`, `source`,
  `target`.
  - `created-by = "mined"` makes `source` and `sign` required (`rules.py:375`), and
    `target` is required and comes last.
  - Every value is a string, a date, a bool or an inline table, so a cut-off value never
    parses.
  - The test enumerates every k for a one-rule B (`auto = false`) and the three-rule B. Any
    prefix that loads holds only whole, equal rules.

### Staging (`src/autobook/staging.py`)

- `rule_acceptances` gains `candidate_id` (`staging.py:211`), as the brief's record lists.
- `rule_id` is **not** `UNIQUE`: "acceptance sequence" and #243's re-acceptance may need a
  second record for a rule. The duplicate refusal stays in `_refuse_accepted`.
- `Store.rollback()` is new (`:579-583`).
- `open_as_is` (`:406`), `_upgrade` (`:531`) and `open_current`'s `version in (2, 3)`
  (`:475`) are v2's, unchanged.

### `trial mine` (`src/autobook/pipeline/trial.py`)

- A `sqlite3.Error` now gives `the staging store failed; nothing was written`
  (`trial.py:1341`). A `StoreError` passes on its fixed text (v2).
- The module docstring (`trial.py:20-21`) now says a store it cannot read refuses the run.

### `rules.py`

- I dropped v2's public `read_content` and restored the private `_read_private`. The
  rules file is now read through `rule_accept`'s own descriptor, so only `loads`
  (`rules.py:283`) and `check_private` (`:289`) are new public names. That gives a smaller
  public surface.

### Docs

- ch.5's *`autobook rules accept`* section was rewritten: what is appended (key order and
  link), all or nothing, `--check`, staging, Order, the take-back, what the user is told,
  Repair, and the windows. The schema block gains `candidate_id`, and the command-table row
  uses 0005's wording.
- ch.14 has two rewritten table rows, and its §14.4 residual names the same three windows
  as ch.5. Both say that a save before the write may have the rule left behind it, only
  where the whole loads, and that a replay records it. Neither claims that a save is
  never cut without naming the windows.
- In `.oss-scanner/threat_model.md`, the `rules accept` bullet now names the windows.
- AGENTS.md and 0005 are v2's text. Both already match the brief's Scope.

## Alternatives ruled out (with cost)

- **Always cutting B when it sits at the end behind a save** would drop the `rules.loads`
  guard in `_cut`, 3 lines fewer (`rule_accept.py:542-545`). I rejected it because the
  file alone cannot tell a save made before the write from a save after it that kept B.
  The latter is the user's bytes, and invariant (2) forbids losing them. Cutting only
  where the whole would not load is the narrowest rule that meets A7(ii) ("F == S + B only
  when it loads").
- **Rolling back a failed COMMIT inside `Store.transaction`** would be 3 lines at
  `staging.py:576`, wrapping the `COMMIT` in `try/except BaseException: ROLLBACK; raise`. I
  did not do it, for two reasons:
  - The brief says "`rules accept` must end the transaction itself".
  - That method is shared with `propose`, `review-file` and `decide`, whose behaviour the
    brief keeps as on the base (A9). It would also run the ROLLBACK **before**
    `rules accept` could cut B while still holding the lock.

  `Store.rollback()` is 5 lines and used only here.
- **Requiring that the path name our file before cutting**: one more condition. Not
  needed: `ftruncate` acts on our descriptor's inode, so cutting a file that a rename moved
  aside never touches F. `named` is used only to say whether F still holds B.
- **Looping on short writes**: as in v2, B is one write. A short return or `ENOSPC` takes
  back what got in and reports `UNREADABLE`.

## Refuting the test

**(a) Genuine red? Yes.**
- C4-verify (`engine/scripts/run-verify.sh`, `PDCA_BUNDLE` = this bundle) printed
  `PDCA-EVIDENCE: C4 PASS — red without the fix (134 of 589 failed), green with it`, with
  0 import or collection errors.
- On the reverted tree exactly five tests of `tests/test_rules_accept.py` stay green, all
  A9 regression guards the brief names: `trial mine` on a v2 store, `decide` and
  `decide --check` on v2, and `review-file` and `propose` upgrading v2.
- **Mutation evidence.** I put each defect back into the writer, one at a time, and ran
  the file through the project's nox runner. Each went red:
  - v2's final-check order (`pread`, then `stat`). Red in all three
    `test_a_save_in_place_before_any_check_after_the_write_is_kept` cases. With the
    "content read last" assertion disabled, the injected run **exited 0 with a missing
    rule**, which is v2's T3 FAIL. The injector alone catches it.
  - Take-back reading before `stat`: red in all three
    `test_a_save_before_the_take_backs_read_is_never_cut` cases.
  - v2's key order (`source, sign, match, target, auto, created-by, …`): red in both
    `test_no_start_of_the_append_loads_as_another_rule` cases. A prefix loads with
    `auto = true`.
  - B never cut behind a save: `test_a_save_in_place_before_the_write[ii-does-not-load]`.
  - No ID recompute: `test_one_bad_line_refuses_the_whole_file[forged-id-*]`.
  - No pre-write check: `test_a_file_changed_between_read_and_write_is_not_written[in-place]`.
  - `_settle` always cutting: the interrupt-after-commit and two-run tests.
  - `--check` without the store refusals: five tests.

**(b) Production path? Yes.**
- Every test drives `cli.main(["rules", "accept", …])` on candidate files written by the
  real `trial mine`, a real rules file (or link) and a real SQLite store.
- The injectors wrap `os.*` as `rule_accept` sees it (`_Calls`,
  `tests/test_rules_accept.py:996`), plus `os.write`, `Store.transaction`,
  `Store.record_acceptance`, and the connection's `COMMIT` (`_CommitFails`). Each calls the
  real function and only adds an event: a save, an error or a disarm.
- The A8 kill is a real subprocess `os._exit(77)` right after the real write.

**(c) Fixture includes the fault? Yes.**
- The editor saves are real writes to the rules file: in place (same inode, at the same
  length as `before + B`, shorter and longer), by `os.replace` over the path, over a
  link's target, and by retargeting the link.
- They are injected before **every** counted call. The test first asserts N ≥ 1 and that
  the last counted call is a `pread` that returned bytes (`_assert_content_read_last`,
  `:1069`).
- The other faults are also real:
  - the second run takes the real SQLite lock;
  - the short write is a real partial `os.write`;
  - the COMMIT failure is raised in place of the real COMMIT, with the transaction left
    open, or after a real ROLLBACK;
  - the store is reopened from disk to check for records.

## Verification

- `./engine/nox.sh gate` passed: fmt, lint, mypy, 2748 tests on 3.14, licences, typos and
  docs. `test-3.13` passed the full suite (2747; the one extra test was added after that
  run, and the gate run includes it).
- `ruff format` / `ruff check --fix` were run through `nox -s fmt -- --fix`. The tree is
  formatted and lint-clean.
- `gitleaks stdin` over `patch.diff` found no leaks. All fixture data is invented.

## For sign-off

1. **The message prefix.** #245's `CandidateFileError` writes `candidate file line N:
   <reason>`, so A3 reads `error: candidate file line 7: the target is not an open
   account`. The brief gives `line 7: target is not an open account` only as an example.
   The format is #245's and out of scope, so I left it alone.
2. **A save after the write that kept B and grew the file** is left alone, which is
   right. The message then says `nothing was changed or recorded: run the same command
   again`, since B is no longer at the end where we wrote it. Running again records the
   rule. No fixture has such a save (the brief says "S never contains the rule").
3. **A triple coincidence stays as v2 had it:** an in-place save before the write, then a
   short write, then Ctrl-C. Without the write's return value the take-back cannot locate
   a partial B behind a changed prefix, so it leaves the file alone and says the rule may
   have been left.
4. **The size backstop.** `patch.diff` is about 175 KB. The production code is about
   56 KB, the tests about 83 KB and the docs about 36 KB. The v2 sign-off said size is not the reason to split.
5. **Housekeeping.** A scratch directory, `.scratch/`, is left untracked in the worktree.
   It holds a peek test, a mutation script and a copy of the good writer. It is excluded
   from `patch.diff`, and the harness reclaims the worktree. Nothing was written outside
   the worktree and the bundle.
