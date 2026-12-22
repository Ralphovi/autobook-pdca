# build-notes — #262 reader load hardening (findings 1–5), iteration 4

Target: Ralphovi/autobook @ main 12f1bee. Lines are on the patched tree unless marked "base".
Files: `src/autobook/book/reader.py`, `tests/ledger/test_reader.py`, ch.14 row 101
(`docs/design/architecture/14-threat-model.md:101`) and `.oss-scanner/threat_model.md` (`:560-566`,
`:636-641`, `:645`, `:652-660`).

This round starts from the v3 patch, applied unchanged, and changes only what the round-3 Check found:
- the C5 [impl] carry-forward;
- the T2 Shape FAIL in the same review, an overclaim in my own scanner-model text.

The design for (1)–(5) is v1–v3's. The reviewer and adversary re-verified it in round 3, and it is
summarised at the end.

## 1. The round-3 finding: main-file verdict taken from a post-open lookup (C5)

**Defect, reproduced first.** v3's `_is_main` first compared the descriptor's identity with the main
file's loaded identity. On a miss it ran `os.stat(reading.main)`. That is a second look at a path,
*after* the owned file was opened. With two rename-saves of the main file, it fails:
- save 1 lands between `read` and the check;
- save 2 lands between the open and that `os.stat`.

The verdict was then `real/main.beancount is not included by real/main.beancount`. I wrote the test
before the fix. On the v3 reader it fails with exactly that text, for both spellings: **2 failed, 66
passed**.

**Fix** (`reader.py:689-704`, called at `:724`). `_is_main` no longer looks at the main file at all. It
decides only from facts of the reading and of the open:
1. **(c) The candidate is the main path as named** (`:701`): `owned.absolute() == reading.main`. This
   is a pure comparison. `Path.absolute()` does not collapse `..`, and `reading.main` (from
   `os.path.abspath`, base `reader.py:1050-1055`) never holds one. So a spelling with `..` never
   matches lexically. It falls through to the entry, which resolves it as the kernel does. That
   avoids the round-1 `..` regression class.
2. **(b) The candidate's directory entry is the one the main file was loaded through** (`:704`):
   `loaded.realpath == entry`.
   - `entry` is `realpath(owned.parent)/owned.name` (`:723`), as before.
   - `_Read.realpath` is the existing "directory entry the ledger reaches the file through"
     (base `reader.py:390-392`, `:468`). This reuses the brief's cited notion of "the same file".
   - Saves by rename do not change a directory entry, so any number of saves keep the verdict.
3. **(a) The candidate is the file loaded as the main file, under another name** (`:704`):
   `loaded.identity == identity`. This is the brief's pinned "not the main file (by identity)". It
   keeps `test_the_main_file_is_not_an_owned_file` (base test `:560`), the hard-link alias, green.

I checked that every `Reading` holds the main's `_Read` under `str(reading.main)`. I probed with the
main named plainly, through a directory link, through a file link and with `.`: the key was always
present. `Reading` is built only in `read()`, and `owned_file_problems` has no production caller yet.

This restores the brief's invariant for the main-file verdict: "computed from the file that was
opened, never from what a path names a moment later". After the open, the only filesystem access is
`realpath(owned.parent)`. The brief pins it, and it never follows the owned file's own name.

**Tests** (`tests/ledger/test_reader.py`):
- `:877-914` `test_a_main_file_saved_since_the_load_is_still_not_an_owned_file`, now parametrised:
  - spellings: by its path, or through a directory link;
  - saves: once, or again once it is opened.

  The second save comes from a wrapper on `os.open`. It calls the real `open`, then saves the main
  file by rename and returns the descriptor. `assert bool(opened) == …` proves the save really
  followed the open.
- `:917-935` `test_the_main_files_path_is_the_main_file_whatever_it_names_by_now`. The main file's
  directory link is repointed after the load. Rule (c) is what keeps `owned_file_problems(reading,
  main)` on "is the main file" here.

## 2. T2 Shape FAIL: the scanner model overclaimed where plugin code comes from

My v3 sentence said "A trusted plugin's code comes from the directory that really holds the main
file". The reviewer refuted it: a clean load with `insert_pythonpath` imported Beancount's installed
`auto_accounts`.

I confirmed it on the patched reader. The plugin loaded from
`.nox/test-3-14/…/site-packages/beancount/plugins/auto_accounts.py`. Beancount 3.2.3 only *prepends*
`dirname(options["filename"])` for the plugin run (`beancount/loader.py:553-558`, `:612-620`).

The rewrite at `.oss-scanner/threat_model.md:655-660` claims only what holds. A directory that holds
only a symlink to the main file cannot supply a plugin's code through that prepended entry. A plugin
the import path already reaches, such as one of Beancount's own, is imported from there as before.

Also in that file:
- `:640-641` adds the symlinked-main route to item 4's list of what a load can run.
- `:645`: the citation `reader.py:37-38` moved to `:49-50`, because the docstring grew. It still
  names the "Loading runs the plugins…" bullet. This was stale in v3 and caught by nobody. It is the
  only `reader.py:<line>` citation in the repo (`git grep 'reader\.py:[0-9]'`).

## 3. Smaller corrections to v3 text

- The module docstring's alias bullet (`reader.py:30-34`) said "one inode is loaded once". That was a
  leftover of the rejected "never parse the alias" option: the ledger is refused, nothing is loaded.
  It also described only the first-name re-check. It now describes both names, as the code does
  (`:452-457`). The `_SnapshotMoved` docstring (`:160-165`) and the comment at `:453-456` are
  corrected the same way.
- ch.14 row 101 said the owned-file check "takes every fact from that descriptor". That is untrue of
  the directory entry, which comes from resolving the parent. It now says the check judges the
  opened file by its identity and the entry it is reached through. It never follows the name again
  or looks at the main file again. §14.4 is untouched (#263's).
- `_owned_status`'s comment (`:667-669`) now says "every later fact *about the file*", for the same
  reason.
- `test_a_symlinked_main_file_may_not_set_insert_pythonpath` (`:754`) now matches the new refusal's
  own text. The round-3 adversary noted that `match="insert_pythonpath"` also matched the older
  include refusal.

## 4. Two guards made binding

The round-3 adversary showed two guards could be removed with all 62 tests still green. Neither was a
defect, but each is part of a pinned design, so each now has a test:
- `:938-959` `test_an_owned_file_replaced_after_the_first_look_is_refused`. A rename-save lands
  between `lstat` and the open, and the verdict must be the pinned "else a problem". This binds the
  lstat-vs-fstat identity compare (`reader.py:682-683`).
- `:962-990` `test_an_alias_a_save_separates_during_the_walk_is_retaken_not_refused`. `c` is a real
  hard link of `a` when the walk reads it, then is saved by rename. This binds the second-name
  re-check, `_names(filename, …)` at `reader.py:452`.

## Evidence

All runs used the project's runner. Tests ran with `PDCA_WORKTREE=<wt> ./engine/nox.sh test-3.14 --
tests/ledger/test_reader.py`. nox's `pip install -e .` needs `pypi.org` and `files.pythonhosted.org`.

- **v3 reader + new tests**: 2 failed, 66 passed. The failures are both "again once it is opened"
  cases, with the self-contradictory text above.
- **Fixed reader**: 68 passed. The whole `tests/ledger/`: 338 passed, with Fava run, not skipped.
- **Mutation, one guard removed at a time.** I restored the exact bytes after each, checked by
  sha256. Each run failed exactly the test meant to bind it:

  | Guard removed | Fails |
  |---|---|
  | M1: rule (c) | the repointed-link test, 1 failed |
  | M2: rule (b) | both "through a directory link" cases, 2 failed |
  | M3: rule (a) | `test_the_main_file_is_not_an_owned_file`, 1 failed |
  | M4: the lstat/fstat compare | the replaced-after-first-look test, 1 failed |
  | M5: the second-name re-check | the alias-separation test, 1 failed |
  | M6: the first-name re-check | the inode-reuse test, 1 failed |

- **C4-verify** (`engine/scripts/run-verify.sh`, the gate itself, `PDCA_BUNDLE` = my output dir):
  **PASS**. With the production hunks reverted to 12f1bee, 10 of 68 tests fail; with the fix, 68 pass.
  - Its dependency stamp defaults to the read-only harness `.venv`. I pointed `PDCA_DEPS_STAMP` at a
    copy in the worktree's git-ignored `.nox/`. It holds the same list as the worktree's
    `pyproject.toml` (checked), so the sync was a no-op either way.
  - The 10 failures on base:
    - the 7 failures for findings (1)–(5);
    - `test_an_owned_file_replaced_after_the_first_look_is_refused`, a real verdict difference: base
      says "not included by";
    - the two "again once it is opened" cases. **Honest note:** on base these fail on the
      `assert bool(opened)` scenario check, not on the verdict. Base never opens the owned file, so
      the second save cannot follow an open, and base's own verdict there is correct. They are
      regression tests against the v3 post-open lookup, where they fail on the verdict.
  - Without those three, base is still red on the 7.
- **Full gate** (`./engine/nox.sh gate`): green.
  - fmt, lint, types (mypy --strict, 81 files);
  - test-3.14: **2929 passed** (v3 had 2923, so 6 new cases);
  - licences, typos (ran: `/home/eddie/.cargo/bin/typos`), docs.

## Refute-your-own-test (forced answers)

- **(a) Genuine red?** Yes.
  - Reverted to base by the gate script itself, 10 of 68 fail. Each of (1)–(5) fails on its defect.
  - On v3's reader, the round-3 scenario fails with the exact contradiction the reviewer reported.
  - Each guard's test fails when only that guard is removed (M1–M6).
- **(b) Production path?** Yes. Every test calls `reader.read` / `reader.owned_file_problems`. The
  instrumentation only wraps real calls:
  - `os.open`, `os.lstat`, `os.stat` and `reader._read_regular` call the real function;
  - each wrapper then performs a real rename, a real link swap, or (only in the inode-reuse test,
    because tmpfs never reuses numbers) a replaced inode number.

  No reader logic is re-implemented.
- **(c) Fixture includes the fault?** Yes.
  - two real rename-saves of the main file, the second proven to land after the open;
  - a real directory symlink repointed after the load;
  - a real rename-save between `lstat` and the open;
  - a real hard link split by a real rename mid-walk;
  - from v3: real symlink and hard link aliases under a glob, a real plugin beside a symlinked main
    (its marker asserted absent), the real `/dev/null`, a real unlink + symlink swap.

  None is timing-based.

## Alternatives rejected, with their cost

1. **Keep v3's `os.stat(reading.main)` as a fourth rule, after (b).** +6 lines:
   ```diff
   -    return loaded is not None and (loaded.realpath == entry or loaded.identity == identity)
   +    if loaded is not None and (loaded.realpath == entry or loaded.identity == identity):
   +        return True
   +    try:
   +        status = os.stat(reading.main)
   +    except OSError:
   +        return False
   +    return (status.st_dev, status.st_ino) == identity
   ```
   Its only remaining gain: "is the main file" rather than "not included by" for a hard link made to a
   main file *after* that file was rename-saved, on a stale reading. Both are refusals. The cost is
   keeping a post-open look at a path, the defect class of the finding, against the brief's invariant
   by construction. Rejected.
2. **Guard rule (a) against inode reuse:** skip the identity rule at an entry a loaded include was
   read through. +4 lines, plus a test faking both `os.lstat` and `os.fstat` identities (~35 lines).
   - Gain: a stale reading where the main file was rename-saved (freeing number N) and then the owned
     include was rename-saved and given N would read "not included by" (base's text), not "is the main
     file".
   - Cost: a hard link swapped in at an include's entry after the load (`ln -f main.beancount
     owned.beancount`) would read "not included by", where base, v3 and this patch say "is the main
     file".

   That is an equal and opposite mislabel on another exotic stale reading, and the brief pins main-ness
   "by identity". Not taken. The residual case is the round-3 adversary's untagged "`_is_main` and a
   reused file number". It is unchanged from v3, a refusal either way, and cured by reading again.
3. **Run the main rules before the lstat/fstat compare.** Then a main path saved between `lstat` and
   the open would read "is the main file", not "changed while it was being checked". The compare would
   move out of `_owned_status`, which would also return the `lstat` result: about 6 lines moved and a
   signature change. Both messages are true and both are refusals, and the brief pins the compare as
   "else a problem". Not taken.

## Unchanged from v1–v3 (for the human)

1. **Alias refusal in `_snapshot`** (`reader.py:443-458`). It uses the existing `_Read.identity`. The
   skip by name is kept (`:447`), so the main file matched by its own glob is not an alias. On a
   collision, both names are re-`stat`ed by `_names` (`:492-498`). If either no longer holds that
   number, the load is retaken (`:379-384`, `:393`) and never refused.
2. **`insert_pythonpath` in a symlinked main file** is refused when `realpath(dirname(main)) !=
   dirname(realpath(main))` (`:466-481`). This runs in `_snapshot`, before Beancount imports any
   plugin.
3. **Devices:** `_read_regular` calls `os.stat` first and refuses a non-regular file unopened
   (`:502-509`). The `fstat` + `S_ISREG` check after the open stays the authoritative one.
4. **The owned-file check** (`_owned_status`, `:656-686`):
   - an `lstat` first look;
   - then one open with `O_RDONLY|O_NONBLOCK|O_NOFOLLOW`, where `ELOOP` means "symbolic link";
   - then `fstat`, whose identity must equal the `lstat`'s;
   - loaded-ness by identity plus entry (`:735-741`).
5. **`repr`:** `_coa` and `_corpus` are `field(repr=False)` (`:225-226`).

## Commit-readiness

- `.pre-commit-config.yaml` holds the machine-local-file guard and gitleaks.
  - The guard's regex matches none of the 4 files.
  - `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow`, run over each changed file and over
    `patch.diff`, found no leaks.
- Formatting and lint are nox `fmt`/`lint` (ruff 0.14.2), both green.
- The patch was generated with `git diff` against 12f1bee and touches exactly these 4 files. I left
  the sandbox's untracked placeholders (`.claude/*`, `.mcp.json`) alone.

## Rubric self-review

- No money path, no ledger write, no writer code.
- `beancount` stays inside `book/`, and no new dependency (`errno` and `dataclasses` are stdlib).
- The fixtures are synthetic (`BEISPIELMARKT`, `GEHEIMER-HAENDLER`).
- Failure granularity is unchanged: every refusal is at ledger level, and retakes are bounded by
  `_ATTEMPTS`.
- The `repr` change reduces exposure of contract data.

## Not done here (held for the human, per the carry-forward)

The 8 deferred findings are not build work, and I did not act on them. They include:
- the hard-linked main file with `insert_pythonpath`, which the brief's formula allows;
- `docs/design/architecture/05-building-block-view.md:2161-2163` still listing the old refusal set;
- the T5 prior-art confirmation;
- the fitness-to-purpose acceptance of the two new refusals.

No external dependency was missing, so I raise no NEEDS-HUMAN for one.
