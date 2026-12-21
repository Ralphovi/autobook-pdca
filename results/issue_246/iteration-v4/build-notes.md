# Build notes — issue 246 / rules-accept-writer, iteration 4

Withheld from the reviewer; for the human at sign-off.

- **Target / base:** folded base `769566e` (`pdca-integration/main-rd25cefd884af`, #195 and
  #245 folded in), worktree `$PDCA_WORKTREE` = `autobook.pdca-wt`.
- **Starting point:** `iteration-v3/patch.diff` applied unchanged (it applied cleanly, and
  its 135 accept tests passed). Then I changed it for the five carry-forward findings. Almost
  all of the new code is in `src/autobook/pipeline/rule_accept.py`, plus one `except` in
  `cli.py` and the doc passages that state the contract.
- **Line citations:** `rule_accept.py` and `tests/test_rules_accept.py` are new files, so
  their `path:line` refer to the patched tree (base `769566e` + `patch.diff`). Base-only
  citations say "base".
- **Bundle:** `patch.diff` (17 files, +3647/−131, made with `git diff HEAD`; it applies to a
  clean base index with `git apply --cached --check`), `test_rules_accept.py` (identical to
  the patched `tests/test_rules_accept.py`), and this file.

## What changed since v3, by carry-forward finding

### 1. T5: no take-back after the transaction has ended (full disk)

- **What went wrong (v3 `rule_accept.py:313`, `:353`):** v3 always took the append back in
  the inner `except`. But SQLite rolls a transaction back by itself on `SQLITE_FULL` and
  releases the `BEGIN IMMEDIATE` lock. In the gap before v3's take-back, a second run of the
  same candidate file could find the rules in F, which are equal field for field, and record
  them. v3 would then cut them, leaving records whose rules are missing from F.
- **Fix:**
  - `rule_accept.py:327-333`: the inner `except` takes back only while
    `store.in_transaction` is true, so only while we still hold the lock.
  - `_settle` (`:363-390`) handles the rest:
    - If the transaction is still open (a COMMIT failed and left it open), it takes back and
      then rolls back (`:373-381`).
    - Otherwise it takes the lock again with a new `BEGIN IMMEDIATE`, and takes back only if
      `appended.isdisjoint(store.accepted_rules())` (`:382-390`).
    - If the store cannot be taken again (busy, `StoreError`), the rules stay. That is the
      safe direction: a rule with no record, which the same candidate file records when run
      again.
  - An interrupt that lands after a COMMIT that went through takes this same path. The
    records are there, so nothing is cut.
- **Test:** `_full_last_page` (`tests/test_rules_accept.py:1537-1565`) and
  `test_a_full_disk_that_ends_the_transaction_takes_back_only_an_unrecorded_append[alone|another-run-records]`
  (`:1568-1619`).
  - The `SQLITE_FULL` is real. The store's last page is filled, and `PRAGMA max_page_count`
    is capped at the current page count on the run's own connection. The wrapper only sets
    that cap and then calls the real `Store.record_acceptance`.
  - The test asserts `seen == [("SQLITE_FULL", False)]`, i.e. SQLite ended the transaction
    itself. If some future SQLite kept the transaction open instead, the assertion fails
    instead of passing vacuously, and the writer handles that case anyway (`:373-381`).
  - In the `another-run-records` row, the second run really runs inside the gap and really
    records: `runs == [(0, "")]`. The first run must then exit `(2, STAGING_LEFT)`, all three
    rules are in F, and every record has its rule.
  - In the `alone` row, the append is taken back under the lock taken again: F == RULES,
    and a later run succeeds.

### 2. T3/C5: Ctrl-C that loses the write count behind an in-place save

- **What went wrong (v3 `rule_accept.py:484`):** when an interrupt between the `write`
  system call and the assignment lost the count, v3 assumed the whole block was written
  (`written = len(added)`). Behind a save, a short write then never matched, so the partial
  rule stayed, F did not load, and the replay exited 2.
- **Fix:**
  - `append` (`:458-476`) leaves `_written` as None when the count is lost.
  - `_cut` (`:589-613`) and `_shortest_cut` (`:616-627`) work from the file alone.
  - Without a save, F is exactly `before` + a start of B, so the cut goes back to `before`
    (`:606-607`). That covers A7's "KeyboardInterrupt right after the write syscall"
    (brief :51).
  - Behind a save:
    - If F loads, it is left as is.
    - Otherwise the cut removes the **shortest** end of F that is a start of B and leaves a
      file that loads.
    - If no such end exists, F is left.
  - Why shortest: if S loads, the true count k is one of the candidates, so the shortest
    candidate is ≤ k. No byte of a save that loads is ever cut (invariant 2, brief :93).
  - With the count known (`:611-613`):
    - A short write's start is always cut.
    - The whole block is cut only where `S + B` would not load.
- **`take_back` no longer asks the path (`:496-518`):** it reads and cuts only through its
  own descriptor. After a rename save, that descriptor's inode is no longer the file the
  path names, so the cut can never reach a byte of the user's new file. Dropping the lookup
  also removes the window between the lookup and the read. The by-rename row of
  `test_a_save_before_the_take_backs_read_is_never_cut` (`:1642`) now injects the rename
  before **every** counted call, as brief A7 asks ("before every reading or checking
  call").
- **Tests:**
  - `test_a_ctrl_c_that_loses_the_count_behind_a_save_before_the_write[half|all × i-loads|ii-does-not-load]`
    (`:1820-1852`):
    - F == S + B only for all + loads; otherwise F == S.
    - Replay: exit 0 for (i), A5's NO_ROOM for (ii), and F unchanged.
  - `test_a_ctrl_c_that_loses_the_count_of_whole_rules_leaves_rules_that_load`
    (`:1855-1882`): see the sign-off note below.
  - `test_a_short_write_behind_a_save_before_the_write_is_cut_off[in-a-rule|after-the-first-rule]`
    (`:1784-1811`): known count, no interrupt. The row where the first rule got in whole,
    and would load, is still cut. The exit is A5's UNREADABLE and F == S.
- **The window that cannot be closed before #38:** an uncatchable kill after a **full**
  write behind a save that does not load with B (last line `rule = []`).
  - No handler runs, so no code of this command can remove B.
  - The sign-off allowed naming it, and it is now named:
    - module docstring `rule_accept.py:40-48`
    - ch.5 `docs/design/architecture/05-building-block-view.md:1734-1745`
    - ch.14 `docs/design/architecture/14-threat-model.md:81` and §14.4 `:151-165`
    - `.oss-scanner/threat_model.md:378-396`
  - Test: `test_a_kill_after_the_write_behind_a_save_it_does_not_load_with_is_the_users_to_repair`
    (`:1885-1949`). A real subprocess saves in place, writes, then calls `os._exit(77)`.
    - F == S + B, F does not load, and nothing is recorded.
    - Replay is refused with INVALID and nothing changes.
    - After the user deletes the rules at the end of the file, replay is refused with
      NO_ROOM.

### 3. Exit-2 message: decide "may have been left" from F, not from file length

- **What went wrong (v3 `rule_accept.py:495-498`):** `left = cut is None and named and ours`,
  with `end == len(found)`. A save after the write that kept B but changed the length, or a
  rename save that kept B, was told "nothing was changed" while F still ended with B.
- **Fix:**
  - `_RulesFile.left` (`:520-538`) runs after the take-back. It reads the file **the path
    names** (`_read_named`, `:574-586`: `O_NONBLOCK`, regular files only, a symbolic link
    followed).
    - If F loads: left = some appended ID is among F's rules.
    - If F does not load: left = some appended ID is in F's bytes.
    - If F cannot be read, or the take-back could not read F: left = True ("may").
    - If there is no file, or it is not a regular file: left = False.
  - `_told` (`:393-405`) uses `left` for all three pairs: CHANGED_LEFT/CHANGED,
    CHANGED_LEFT/UNREADABLE and STAGING_LEFT/STAGING.
  - The appended IDs are only those the file as read did not hold
    (`_additions`, `:218-221`), so an ID found in F can only have come from this run or the
    user.
- **Why not the reviewer's formula (same file + F ends with `added[:written]`):**
  - A rename save that keeps B puts B in a **new** inode at the path. "Same file" is then
    false, and the message would again say "nothing was changed" while F holds B, which is
    the very defect of this finding.
  - It also needs `written`, which a lost count does not have.
  - Mutation M4 (`left` read through the descriptor instead of the path) turns the
    by-rename row red.
- **Test:** `test_a_save_after_the_write_that_keeps_the_rules_says_they_may_be_left[same-length|shorter|longer|by-rename]`
  (`:1294-1344`).
  - The save is injected before every counted call (for by-rename, before every lookup).
  - Each run must exit `(2, CHANGED_LEFT)` with F == the save and no records.
  - Replay then records all three rules and appends nothing.
  - On the v3 writer, shorter, longer and by-rename are red. same-length was already right
    in v3.

### 4. A8: an edited accepted rule is refused as "already accepted"

- **What went wrong (v3 `rule_accept.py:139-143` vs `:206`):** v3 compared the rules
  (`_additions`) before it looked at the acceptance records. So an edited accepted rule was
  refused as "another rule with this candidate's ID".
- **Fix:** `accept` (`:147-155`) calls `_refuse_accepted_as_is` (`:285-294`, reading the
  store with `open_current`: no transaction, nothing made or upgraded) **before**
  `_additions` (`:197-235`). It does this in both modes, so `--check` and a real run make
  the same refusals in the same order. `_commit` checks the records again under the lock
  (`:318`).
  - Docs: ch.5 "All or nothing" (`05-building-block-view.md:1678-1688`) and "Order"
    (`:1698-1706`), and the ch.14 row (`14-threat-model.md:81`).
- **Test:** `test_a_rule_edited_after_it_was_accepted_is_refused_as_accepted`
  (`:2215-2244`). Three edits: POWER `auto` true→false, POWER target, ZETA `auto`
  false→true.
  - Each run exits 5 with ALREADY at the first accepted line.
  - F and the records are unchanged.
  - All three rows are red on the v3 writer and under mutation M3.

### 5. A9: bad-store tests reach their refusal on the red leg

- **What went wrong (v3 `tests/test_rules_accept.py:1961`):** each bad store was made by
  running `rules accept`. On the base that is not a subcommand, so the test stopped before
  `trial mine` ever ran.
- **Fix:** `_mine_refused` (`:2335-2343`) now also returns whether `--out` was written.
  `test_trial_mine_refuses_a_store_it_cannot_read[not-private|version-9|sqlite-error]`
  (`:2346-2374`) creates the store directly with `world.old_store()`, then applies one
  fault:
  - `chmod 0640`, or
  - `PRAGMA user_version = 9`, or
  - a `rule_rejections` that raises, set with `monkeypatch(..., raising=False)` so that it
    also patches a base `Store` that lacks the method.

  It asserts `(2, message, False)` and that the store's bytes are unchanged.
- **Red leg:** in the C4 run all three rows fail with `assert (0, '', True) == (2, …, False)`.
  Base `trial mine` never opens staging, so it runs, writes `--out` and exits 0. That is the
  intended failure.

### Also: hiding the text of an unexpected error

- `cli.py:593-596` adds `except (TypeError, ValueError, KeyError)` with a fixed message,
  "a record or a rule cannot be read; nothing was recorded". This mirrors `decide`'s
  handler (base `cli.py:496-500`, which the brief cites as the pattern to follow).
  - The exception's text could quote a token, an account or a rule ID, and v3 passed it
    through as a traceback.
- **Test:** `test_an_unforeseen_error_is_told_without_its_words[KeyError|ValueError|TypeError]`
  (`:826-843`). The error raised carries a private rule ID and a memo token.

## Alternatives I ruled out (with costs)

- **Make the replay repair an unloadable F** (finding 2's "or make replay repair it"):
  - Sketch, in `_RulesFile.__init__` on `RulesError`: build this file's B,
    `if before.endswith(B) and _loads(before[:-len(B)])`, then truncate. About 15 lines,
    plus passing the candidate file into the open.
  - It contradicts A5 (brief :26): an INVALID refusal "exits 2, records nothing, and leaves
    the rules file and staging byte-identical".
  - It would also make a refusing call edit the user's file, matching only on bytes.
  - Rejected. For the case it would serve (the kill window), naming the window was the
    sign-off's allowed fallback.
- **Defer SIGINT around the write so that the count is never lost:**
  - Cost: about 20 lines (`signal` and `threading` imports, a main-thread check, a
    `getsignal() is None` check, swap the handler, restore it, re-raise with
    `signal.raise_signal`).
  - It does **not** replace the lost-count handling. Brief A7 (:51) injects the
    `KeyboardInterrupt` from the patched `os.write` itself, which is no signal, so the count
    is lost either way. Any other exception raised in that window would lose it too.
  - So it would be extra code on top of `_shortest_cut` (`:616-627`, 12 lines), not
    instead of it.
  - `pthread_sigmask` does not work: it blocks only the calling thread. The CLI loads
    numpy and scikit-learn (`cli.py:574`), whose BLAS threads can take the SIGINT, and
    CPython's C handler then sets the flag that the main thread raises on.
- **Cut the longest start of B that F ends with** (when the count is lost):
  - It can cut bytes of a save that ends with something that looks like the start of B,
    which breaks invariant 2.
  - Shortest-cut never cuts a byte of a save that loads; at worst it leaves whole rules
    that load and that a replay repairs.
  - Same size as the chosen code (one comparison flipped), but wrong.
- **"Cut the largest candidate when no cut leaves a file that loads":** it can cut a
  non-loading save's own trailing bytes (its last `\n` matches `B[:1]`), which breaks
  invariant 2. Instead, F is left.
- **After `SQLITE_FULL`, never take back; just say STAGING_LEFT:**
  - About 8 lines shorter (no lock re-take in `_settle`).
  - But in the common single-run full disk it leaves rules without a record where they can
    be removed safely.
  - A7(iii) allows either outcome (F == before or before + B). I chose the take-back under
    a lock taken again; the `alone` row pins F == RULES.
- **Keep `_is_named` in `take_back` (v3):** that is one more lookup, with a window of its
  own between the lookup and the read. It protects nothing, because the descriptor's inode
  is never the user's new file after a rename. Removed (−3 lines).

## Self-refutation (forced)

- **(a) Genuine red: yes.**
  - **C4 run on the final patch** (`engine/scripts/run-verify.sh`, with `PDCA_BUNDLE` and
    `PDCA_WORKTREE` set; it reverses the production hunks and restores them afterwards):
    `PDCA-EVIDENCE: C4 PASS — red without the fix (154 of 609 failed), green with it`, with
    0 collection errors.
    - 150 of the 155 accept tests are red on the base.
    - The other 4 red tests are outside the accept file:
      `test_admission::test_a_new_store_has_schema_version_3`, a `test_skeleton` entry
      point, and 2 `test_staging` v3 tests.
    - Green on the base are 5 tests that pin behaviour the base already has: `decide`
      takes a v2 store ×2, `propose` and `review-file` upgrade a v2 store, and
      `trial mine` reads an earlier store.
    - After the run, `git diff HEAD` was byte-identical to `patch.diff`.
  - **Red for this iteration's fixes:** I ran the final tests against the **v3 writer**
    (swapped in, then restored and checked with `cmp`). 11 new rows go red:
    - keeps-the-rules: shorter, longer, by-rename
    - full-disk: another-run-records
    - short-write-behind-a-save: after-the-first-rule
    - lost-count: half-i, half-ii, whole-rules
    - edited-rule: all 3 rows

    The unforeseen-error rows and the A9 rows are red against the base, as shown above.
  - **Mutations** (`.scratch/mutate.py`, run through the project's runner; the source is
    restored in a `finally`):

    | Mutation | Rows that go red |
    |---|---|
    | M1 take-back without the lock | full-disk/another-run-records |
    | M2 F left as is whenever the count is lost | 4 lost-count rows |
    | M3 rules compared before the records | 3 edited-rule rows |
    | M4 `left` read through the descriptor | keeps-the-rules/by-rename |
    | M5 short write left where it loads | short-write/after-the-first-rule |
    | M6 `except` that hides the text removed | 3 unforeseen-error rows |
- **(b) Production path: yes.**
  - The tests run `cli.main([...])` in-process (`world.accept()`) against the real
    `rule_accept`, the real `staging.Store` on a real SQLite file under `tmp_path`, and
    real `os.write`/`pread`/`ftruncate` on a real rules file.
  - The test hooks wrap the `os` functions as the writer's module sees them, as brief :92
    prescribes, and every wrapper calls the real function. They only decide **when** a
    save, an interrupt or a short count lands.
  - The full-disk test uses SQLite's own `SQLITE_FULL`.
  - The kill test runs the real CLI in a child interpreter that ends with `os._exit`, so no
    handler runs.
- **(c) The fixture includes the fault: yes.**
  - The page cap produces a real `SQLITE_FULL`, and the test asserts that SQLite ended the
    transaction itself.
  - The second run really commits in the gap (`runs == [(0, "")]`).
  - The save lands before **every** counted call, not one picked by hand.
  - The interrupted write really puts its bytes in before the interrupt.
  - The killed process really exits with the block in F (`returncode == 77`).
  - The bad stores are real files on disk with the fault applied.
  - The kill-window and `rule = []` rows use a save that does **not** load with B, so the
    hard case is included rather than filtered out.

## Checks run (all through the project's runner `engine/nox.sh … -R`)

- `gate` (all 8 sessions, after the last code change): fmt, lint, types, test-3.14
  (**2768 passed**, 15 deselected), licences, typos, docs are all green. After a later
  re-wrap of one ch.5 paragraph (`05:1702-1706`), I ran docs, typos and fmt again: green.
- The accept file has 155 tests, about 5 s. I also ran accept + staging + rule_candidates
  together: green.
- The target's commit hooks (`.pre-commit-config.yaml`): I ran gitleaks
  (`gitleaks stdin --ignore-gitleaks-allow`, as the hook does) over all 17 touched files
  and it found nothing. No machine-local file is touched.
- Privacy: every fixture is synthetic (ZETA MARKT, POWER, KAPPA, `mined-<hex>` fillers),
  with no real statement or ledger data and no institution names.

## For the human at sign-off

1. **Brief A7 / invariant 3 wording.** The carry-forward asked to name the kill window
   (uncatchable kill after a full write behind a save that does not load with B) "in A7,
   ch.5 and ch.14".
   - It is named in ch.5, ch.14 §14.4 and its table row, the `.oss-scanner` threat model,
     the module docstring, and the test file's A7 section (`:1907`).
   - The **brief's** A7 text and invariant 3 (brief :53, :93) still name only the
     short-write window. The brief is Plan's artifact, not Do's, so if you want it there,
     amend it at sign-off.
2. **When the count is lost, whole rules can be left.** After a short write **and** a Ctrl-C
   that lands in the few bytecodes between the system call and the assignment, behind an
   in-place save, F can end up as S + the first rule(s) of B. That happens when the write
   stopped within about 20 bytes of a rule boundary.
   - Such an F loads, and a replay records everything and appends the rest; the
     whole-rules test pins this.
   - A7's interrupt paragraph allows it ("or a state that a replay (A8) repairs"). Its
     "In general … only by B at the end" sentence (brief :47), read strictly, does not.
   - Cutting more would put the user's save at risk (see the alternatives above).
3. **"At the end of the rules file" is not always literally true.**
   1. After a full disk, another run with a **different** candidate file appends its own
      block after ours.
   2. Our take-back then leaves our block, because F is no longer as the write left it.
   3. The fixed STAGING_LEFT text says our block is "at the end", but it is in the middle.

   The replay still records it. The wording is the brief's, fixed verbatim.
4. **An unexpected `TypeError`/`ValueError`/`KeyError` after the write** says "nothing was
   recorded", which is true. It does not say whether rules may be left; the take-back still
   ran under the lock.
5. Scratch files are in `autobook.pdca-wt/.scratch/` (excluded through
   `.git/info/exclude`, so not in the patch), left for the harness to remove. Nothing was
   pushed and no PR was opened.
6. No external dependency outside the brief was needed. There is no NEEDS-HUMAN item from
   Do.
