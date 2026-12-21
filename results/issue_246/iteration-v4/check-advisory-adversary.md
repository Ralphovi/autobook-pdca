# Adversarial review: issue 246 / rules-accept-writer (iteration 4)

I tried to refute the evidence, the writer and the verdict. I found one gap, which is small and the builder can fix. The fix holds against everything else I tried.

## Evidence (red→green)

- I could not re-run the suite here: there is no `sklearn` in this sandbox, and `rule_accept` imports `mining`. So I judged C4 from the frozen `gate-logs/C4-verify.log`. That is the sanctioned substitute (#403), so this is not a refutation.
  - The green leg ran 609 tests and all passed.
  - The red leg failed 154 of 609, with no collection errors.
  - I compared the test functions of `tests/test_rules_accept.py` with the red leg's FAILED list. Only four never fail on red: `test_decide_takes_a_version_2_store_as_it_is`, `test_review_file_upgrades_a_version_2_store`, `test_propose_upgrades_a_version_2_store` and `test_trial_mine_reads_an_earlier_store_and_writes_nothing_to_it`. Those are exactly the A9 regression guards the brief says are green on both legs. No other row passes on red by accident.
  - The A6(d) injector wraps the `os` functions the writer itself calls (`tests/test_rules_accept.py:1022-1081`). It arms when `os.write` returns on the rules file's inode, and disarms when the transaction body finishes, just before COMMIT. `_assert_content_read_last` (`:1095-1099`) stops the test from passing with nothing counted.
  - The SQLITE_FULL test produces a real SQLite `SQLITE_FULL` by capping `max_page_count` (`:1586-1605`). It also asserts that SQLite ended the transaction itself. Carry-forward item 1 is tested for real.

## The fix: attempted refutations that failed

- **Last call before COMMIT** (`src/autobook/pipeline/rule_accept.py:322-326`, `:478-494`). After the write come `_record`, then `os.stat` (`_is_named`), then one `os.pread` of `len(expected)+1` bytes, then COMMIT. No `os.*` call follows that read. v2's ordering (read, then identity check) is gone.
- **Take-back without the lock** (`:327-333`, `:363-390`).
  - When SQLite ends the transaction itself (`in_transaction` is false), the code skips the in-transaction cut.
  - `_settle` takes `BEGIN IMMEDIATE` again and cuts only when none of the appended rule IDs has a record.
  - If the lock cannot be taken (`StoreError` is suppressed), it cuts nothing.
  - I tried a second run that appends B2 in the gap. The cut is skipped because `len(found) != end` (`:603-604`).
  - I tried a second run that records a subset of our rules. The `isdisjoint` test at `:389` leaves the block.
  - I found no interleaving that leaves a record without its rule.
- **COMMIT failure that leaves the transaction open** (`:373-381`). The code takes the block back while the lock is still held, then rolls back. `_run` (`staging.py:547-552`) avoids `executescript`'s implicit COMMIT, so `store.upgrade()` inside the transaction does not end it early. I checked this because it would have broken A9(2) outright.
- **Interrupt before the write, with `_written` left None.** No write ran, so the `O_APPEND` offset is still 0. Then `len(found) != end`, and nothing is cut (`:510-513`, `:603-604`).
- **Take-back interrupted after its cut.** `_settle` runs the take-back again. `ftruncate` does not move the offset, so the second pass sees the shorter file and cuts nothing more.
- **Prefixes of B** (`:266-282`).
  - `created-by = "mined"` comes second, which makes `source` and `sign` required (`rules.py:391-393`).
  - `target` comes last, and `_destination` needs exactly one of `target` or `splits` (`rules.py:466-467`).
  - A prefix that cuts inside a string leaves it unterminated, and a cut in the middle of a UTF-8 character is a `RulesError` (`rules.py:331`).
  - So any prefix that loads holds only whole rules, each equal to the one this accept would write.
- **Escaping** (`:238-244`). DEL, U+2028 and U+202E are category Cc/Zl/Cf, and `_toml` writes them as `\UXXXXXXXX`. JSON quoting handles `"`, `\` and newline. I found no way to inject a table or a key.
- **Carry-forward 4.** `_refuse_accepted_as_is` runs before `_additions` (`:152-153`), so a rule that was accepted and then edited is refused as already accepted.
- **`trial mine` suppression** (`trial.py:1246-1254`). It compares a rejection with the same standalone `held_out_coverage`/`held_out_correct` that `render` writes into the file, so the comparison is like for like.

## Finding

- NEEDS-HUMAN [impl] — Window (3) is meant to cover only kills the process cannot handle, but in practice it is wider. `docs/design/architecture/14-threat-model.md:157` and `docs/design/architecture/05-building-block-view.md:1737` scope it to "a kill no handler sees (`SIGKILL`, power loss)". The brief's invariant 3 and A7 likewise exempt only a kill "the process cannot handle". But nothing under `src/` installs a signal handler (grep for `signal.`/`SIGTERM`/`SIGHUP` finds none). So `SIGTERM`, a driver's normal timeout stop, and `SIGHUP`, a closed terminal, also skip the take-back at `rule_accept.py:340-342`. Both can be caught; `SIGINT` already is. Concrete case:
  - An in-place save whose last line is `rule = []` lands between the pre-write `check(b"")` and the `os.write` (the A7(ii) race).
  - `SIGTERM` arrives during `_record` or the `os.fsync`.
  - The result is F = S + B, which does not load, and every later `rules.load` refuses the file.
  - The same race with Ctrl-C ends with F == S (`_cut`, `:613`).

  Fix one of two ways:
  - (a) while `_commit` runs, turn `SIGTERM` and `SIGHUP` into an exception, as `KeyboardInterrupt` already is, so the existing take-back runs; or
  - (b) name `SIGTERM` and `SIGHUP` in window (3) in ch.5, ch.14 and the `rule_accept` docstring (`:40-48`).

  The race is narrow and the damage is what window (3) already admits, so this is low severity. But the documented bound is wrong as built.

## Verdict

I attempted to refute the final-check ordering (A6(c)/(d)), the take-back under the lock including the real SQLITE_FULL and COMMIT-failure paths (A7(iii), T5), the interrupt and lost-count paths (`_cut`/`_shortest_cut`), the prefix property, the escaping, the replay and already-accepted ordering (A8), the store opening paths (A9) and whether the red leg is honest. I could not refute any of them. The only claim I find unwarranted is the `SIGKILL`/power-loss scope of window (3) above. Nothing in `check-gates.json` (C4-ci, C4-verify, C4-testenv-collect all pass; T4 deferred to publish) is contradicted by the frozen logs.

<!-- pdca:leaf-complete -->
