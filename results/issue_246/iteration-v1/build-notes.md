# Build notes: issue 246, `rules-accept-writer`

Built on the stack base at `769566e8bb82659a53a3db1eab9879355d3001a3`. All `path:line`
below are in the patched worktree. No commit, push or PR was made.

## For sign-off (please read these)

1. **First use** (the brief asks you to confirm). A refusal, `--check`, or a file that
   marks nothing creates no directory or store and leaves an empty, v1 or v2 store
   byte-identical (`pipeline/rule_accept.py:108-111`). An accepting call creates a 0700
   directory, a 0600 file and the v3 schema in the same commit as the record. A save
   caught between read and append (A6b to A6d) can leave a new, empty store file.
2. **Rerunning a successful accept is refused** (exit 5, "already accepted",
   `rule_accept.py:250-255`). Only a rule with no record is repaired by a rerun.
3. **A mined rule the user deletes cannot be accepted again here.** `trial mine` offers it
   (it is no longer in the rules file), but an `a` on it refuses the whole file. Marking it
   `x` or leaving it works. Re-acceptance is #243's.
4. **Two residual windows**, both written into ch.14 §14.4:
   - A save between the take-back's last check and `ftruncate` can be lost (the brief
     names this one).
   - An in-place save that read our appended rule, changed an earlier line *without
     changing the length*, and landed between `os.write` and the check on the next line
     (`rule_accept.py:331-334`) looks like a save made before the write. Our rule is cut
     off and nothing is recorded; the user's own bytes are kept. No lock binds an editor,
     so I know of no way to tell the two apart.
5. **An edited target** gives `auto = false` and no `held_out`, because the numbers
   measured the mined destination (`rule_accept.py:226-246`). The acceptance record still
   stores the line's numbers.
6. **The rules file is required even for a file that only rejects** (the brief's "missing
   rules file exits 2" is unqualified).
7. **Targets:** every `a` line's target, edited or not, must be open *today* in `--coa`,
   and may not equal the source account (`rule_accept.py:133-148`).
8. **`--check` does not test that the rules file is writable.** A mode-0400 file passes
   `--check` and then fails the real run with exit 2.
9. **`trial mine` now reads staging**, so a store that is not private, broken or of an
   unknown version makes it exit 2 where it used to ignore the store.
10. **Not updated:** proposal 0003 (line 124) still writes `rules accept RULE`. It is a
    window design outside the brief's doc list.
11. **A boundary slip of mine:** I wrote a one-off doc-editing script to
    `/tmp/autobook_docs_246.py`, outside the builder's two roots. It holds only the doc
    text. I left it there, since cleanup is not mine. Nothing else depends on it.

## What changed

| Where | What | Why |
|---|---|---|
| `pipeline/rule_accept.py` (new) | `accept` `:91`, checks `:133-207`, rule text `:210-247`, settle `:276-288`, `_RulesFile` `:291-390` | The command's logic |
| `cli.py:184`, `:562`, `:858` | `rules accept` parser, `_rules_accept`, dispatch | Hand-back first, as `decide` does; fixed messages; exit 5 and 2 |
| `staging.py:75`, `:207` | `SCHEMA_VERSION = 3`, `rule_acceptances`, `rule_rejections` | A2, A8 |
| `staging.py:405`, `:447`, `:530`, `:578` | `open_as_is`; `open_current` takes v2 and v3; `_upgrade`; `Store.upgrade` | A9: upgrade inside the recording transaction |
| `staging.py:735-750`, `:958-994` | readers, writers, `in_transaction` | |
| `pipeline/trial.py:1193`, `:1218`, `:1247`, `:1335` | read rejections, drop candidates with equal numbers, report store errors | A2 |
| `pipeline/rules.py:283-335` | public `loads`, `check_private`, `read_content` | One definition of a valid, private rules file |
| `pipeline/rule_pattern.py:177-185` | `__eq__`, `__hash__` on `RulePattern` | Without it no two loaded pattern rules compare equal, and A8's repair fails for tier 4 |
| `pipeline/handback.py:53` | `RefusedError.reason` | The candidate-file message carries the reason |
| Docs | `AGENTS.md:206-215`; 0005 `:257-258`, `:290`; ch.5 `:23-30`, `:1550`, `:1610`, `:1657`, `:1895-1968`, `:2143`, `:2155`; ch.14 `:79-81`, `:151`; `.oss-scanner/threat_model.md:51`, `:365-388` | Brief's doc list |

### Existing tests I changed

- `tests/test_admission.py`, `tests/test_staging.py`: schema version 3, two more tables,
  and "unknown version" is now 4, not 3.
- `tests/test_skeleton.py`: lists `rule_accept` as implemented.
- `tests/test_rule_candidates.py` (child-1's): it asserted that `trial mine` never opens
  staging, using a garbage store file. That is no longer true. The store is now an empty
  valid one and the test asserts that only `open_store` (the upgrading path) is never
  called.

## Design choices

**Order inside the call:** refusals that need no store, then `BEGIN IMMEDIATE`, records,
one `O_APPEND` write, checks, `COMMIT`. The record goes in before the write so that only
the commit can fail after it.

**Three checks around the write, each for a different fault** (`rule_accept.py:323-341`):

- Before: a changed file is not touched. It is also the only check on the repair path,
  where nothing is appended.
- Right after `os.write`: what differs now got in before the write, so exactly our bytes
  are cut off (`_cut_own_write`, `:349`). Without this the user's save keeps our table
  behind it, which breaks A6d's "byte-for-byte".
- After `fsync`: a later save is refused and left as it is.

**`has_written` reads the descriptor's offset** (`:318-321`) instead of a flag set after
`os.write` returns, so a Ctrl-C between the syscall and the assignment cannot lose it.
This was one of the three faults that failed #242's first iteration; the other two (a save
after the hash check, and rollback by size) are covered by the checks above.

**After a failed call** (`_settle`, `:276`): if the transaction is still open the lock is
held and the append is taken back. If not, it takes the lock again and takes the append
back only when the rules have no record, so a Ctrl-C after `COMMIT` never removes a
recorded rule.

## Alternatives ruled out

- **Open the store with `open_store` in `accept`.** It would drop `open_as_is` (17 lines,
  `staging.py:405-421`) and `Store.upgrade` (4 lines). Ruled out because it commits the
  upgrade before any refusal, which breaks A9's byte-identical v2.
- **Roll back by size** (`os.ftruncate(fd, len(before))` alone, one line instead of
  `take_back`'s content check). It discards a save made in between. Removing the check
  fails 6 tests.
- **Only the check before commit, none right after the write** (one condition fewer at
  `:333`). Fails 4 tests (`before-*-in-place`).
- **A lock file or `flock` on the rules file** (about 6 lines). No editor takes it, and a
  second `rules accept` is already refused by the staging lock.
- **`UNIQUE` on `rule_acceptances.rule_id`.** Left off so #243 can add a re-acceptance row
  without a table rebuild; the refusal is in code.

## Verification

- `nox -s gate` passed: fmt, lint, mypy, 2722 tests (15 deselected, live Paperless),
  licences, typos, docs. After a last one-row doc edit, `docs` and `typos` passed again.
- `gitleaks` over every changed file: no findings. No real data: all memos, merchants,
  the creditor ID and accounts are invented.
- No external dependency beyond what the brief lists, and no new package.
- Everything is headless; nothing needs a manual step.

## Refuting the test

**(a) Genuine red? Yes.** I reverted every non-`tests/` hunk of `patch.diff` with
`git apply -R --exclude='tests/*'` and ran the changed test files: **109 failed, 454
passed**, no collection or setup errors. Restored byte-identical to the patch: **563
passed**.

Much of that red is only "there is no `rules` command", so I also removed one guard at a
time from the finished code and ran `test_rules_accept.py`:

| Guard removed | Tests that fail |
|---|---|
| Check right after the write | 4 |
| Last check before commit | 4 |
| Path re-stat in `_holds` | 7 |
| Content check in `take_back` | 6 |
| Check before the write | 2 (0 at first; I added the repair-path test, `test_rules_accept.py:1191`) |
| "Already accepted" refusal | 1 |
| Take-back altogether | 4 |
| Differing-rule refusal | 12 |

The `decide --check`, `review-file` and `propose` v2 tests are regression guards, as the
brief says.

**(b) Production path? Yes.** Tests call `cli.main` on files written by the real `trial
mine`, read the result with the real `rules.load` and `rules.classify`, and use a real
SQLite store. Hooks wrap the real call (`os.write`, `os.fsync`, `staging.open_as_is`) to
place a fault at a point in time; they replace none of the logic.

**(c) Fixture includes the fault? Yes.**
- Editor saves are real writes, both in place and by rename, placed before the append,
  between write and check, and after `fsync`.
- The second run is a real nested `rules accept` against the held SQLite lock.
- The commit failure is a real one, from a second connection holding a read lock.
- The kill is a real subprocess ended by `os._exit` between append and commit.
- The ZETA case (`test_rules_accept.py:749`) builds the pattern that looks flawless only
  next to another rule.
- Not real: the partial write and the Ctrl-C are injected, since neither can be produced
  on demand.
