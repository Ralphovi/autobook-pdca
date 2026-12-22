# Result — issue 262 / reader-load-hardening-b0-findings

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Five reader findings from the PR #133 review rounds, confirmed on `origin/main` 12f1bee in `src/autobook/book/reader.py`. **(1) Include aliases double-count.** `_snapshot` (`:413-447`) de-duplicates loaded files by normalised path only (`:424-425`, `filename in snapshot`). A symlink or hard link to an included file that an include pattern also matches (`*.beancount`) is read and parsed a second time, so its entries are counted twice, even though `_read_regular` already records each opened file's `(st_dev, st_ino)` (`:458-468`). Beancount's own loader does the same. **(2) Symlinked main file with `insert_pythonpath`.** The main file is loaded by its absolute path, not with symlinks resolved (`:39-41`), and only the main file may set `insert_pythonpath` (`:434-437`). Beancount puts the directory of the main path *as named* first on the plugin import path. A main file opened through a symlink in a shared, writable directory can therefore have a plugin module supplied from that directory. **(3) A device file is opened before it is refused.** `_read_regular` (`:450-469`) calls `os.open(..., O_RDONLY | O_NONBLOCK)` and only then `fstat` + `S_ISREG`. Opening a device node can itself have effects. **(4) An `lstat`-then-resolve race** in `owned_file_problems` (`:593-641`): `lstat` refuses a symlink (`:602-606`), then `owned.resolve(strict=True)` and `os.stat` (`:610`, `:619`) follow whatever the path names by then. **(5) The default `repr` of a `Reading` shows the contracts.** `Reading` is `@dataclass(frozen=True)` (`:188-210`). `_loaded` and `_entries` are `repr=False`, but `_coa` and `_corpus` are not, so any `repr()` (a log line, a traceback local, an assertion message) prints the chart of accounts and every corpus memo.
- Success criterion: New tests in `tests/ledger/test_reader.py` with synthetic ledgers in `tmp_path`, all red on `origin/main` and green with the fix. (1) A ledger whose include pattern matches a file and also a symlink to it, and one where it matches a file and a hard link to it, is **refused**: `reader.read` raises `RefusedLedgerError` naming both paths, so nothing is counted twice. "Never parse the alias" is not an option. Beancount's include expansion would still hand the alias name to `_from_snapshot`, which raises `_SnapshotMoved` (`reader.py:505`), and the `options["include"]` ⇔ snapshot consistency check (`:371`) would break. #137 itself asks "Should the reader refuse two loaded paths with one inode?". The refusal sits in `_snapshot`, when a newly read file's `(st_dev, st_ino)` equals one already in the snapshot under another name. A path already in the snapshot by name (`:424-425`) is still skipped as today, so the main file matched by its own `*.beancount` glob (`tests/ledger/test_reader.py:169-173`) is not an alias. (2) A main file that sets `insert_pythonpath`, named through a symlink whose directory is not the directory that really holds the file, is **refused**. The test is `os.path.realpath(os.path.dirname(main)) != os.path.dirname(os.path.realpath(main))`. The refusal is a `RefusedLedgerError` that names `insert_pythonpath`, raised before Beancount runs a plugin, so a plugin module placed only beside the link is never imported. A symlinked main file that does not set `insert_pythonpath` loads exactly as today, with relative includes resolved beside the link and `reading.main` and the file hashes unchanged (`test_a_symlinked_main_file_finds_includes_beside_the_link`, `:130`). A main file named through a symlinked *directory* that resolves to its real directory is not refused. (3) An include that names a character device (`/dev/null` through a symlink, or an absolute include of it) is refused without the device ever being opened. The test observes this by wrapping `os.open` and asserting it is never called with that path. **Design (pinned):** `_read_regular` first calls `os.stat(filename)`, which follows the link and opens nothing, and refuses a non-regular file with today's message "not a regular file". Only then does it `os.open`. The post-open `os.fstat` + `S_ISREG` check (`:458-460`) stays as the authoritative one: a regular file swapped for something else between the two is still refused there. That narrow window is accepted, and `O_PATH` is not needed. The FIFO test (`:169-173`) stays green, message unchanged. (4) **Swap point (pinned): `os.lstat`.** The test wraps `os.lstat`. On its first call naming `owned`, it returns the real result (a regular file) and then replaces `owned` with a symlink to `other.beancount`, another file the ledger includes whose root names match the main file's. On 12f1bee, `resolve` and `os.stat` then follow the link, and the verdict is `()`, which is the red. With the fix, the verdict is exactly `(f"{owned} is a symbolic link; name the file itself",)`. **Design (pinned), so the swap point stays meaningful:** `owned_file_problems` keeps its `os.lstat` first look (`:601-608`), so a non-regular path such as a device is still refused unopened. It then opens `owned` once with `O_RDONLY | O_NONBLOCK | O_NOFOLLOW`, mapping `ELOOP` to the symbolic-link message above. It takes every later fact from that descriptor's `fstat`: the file must still be the one `lstat` saw (same `(st_dev, st_ino)`, else a problem), it must not be the main file (by identity), and it must be among the loaded files. The last check matches by identity and by the directory entry, `realpath` of the parent directory joined with the name, which is how `test_a_hard_link_to_an_included_file_is_not_the_owned_file` (`:618`) stays green. After the open, nothing follows `owned`'s final component by path. Existing message texts stay as they are. (5) `repr(reading)` of a clean load contains neither an account name of the synthetic chart nor a memo of its corpus. Every existing test in `tests/ledger/` stays green, including `test_a_symlinked_main_file_finds_includes_beside_the_link` (`tests/ledger/test_reader.py:130`) and `test_a_hard_link_to_an_included_file_is_not_the_owned_file` (`:618`).
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: `src/autobook/book/reader.py`: remove findings (1)–(5) at their cause, keeping every refusal the reader makes today and its relative-include resolution from the directory the user named. Update the reader's module docstring (`reader.py:20-41`) and ch.14's row 101 (`14-threat-model.md:101`) to name the new refusals: an aliased file, a symlinked main file that sets `insert_pythonpath`, and a non-regular file refused before it is opened. Edit nothing else in ch.14, because §14.4 is #263's. The five findings ship as one PR, as the split of #137 decided. All five are load-hardening of one module, from one review, tested in one file. Do does not split them further. / out of scope: absolute includes and include patterns that could match the writer's `.autobook-tmp-*` / `.autobook-preimage-*` files (the writer's preflight, `AGENTS.md:394-397`, #38; whether includes outside the ledger directory are refused is #134); load diagnostics' content (#134); the bytecode cache (#136); `coa` v2 validation (#135); the two-walk mixed state, plugins calling `loader.load_file`, glob over symlink cycles and pathological root-name regexes (accepted risks, #263); any writer code.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: FIX
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (7 of 62 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: docs/design/architecture/14-threat-model.md src/autobook/b
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #262, which hardens Autobook's ledger reader against duplicate includes, unsafe plugin search paths, non-regular file opens, owned-file races, and contract data in diagnostic representations.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The five cases have observable outcomes and explicit compatibility requirements for existing symlink and include layouts (`brief.md:3`). |
| C2 Reproduction (red pre-fix) | PASS | Five selected tests independently failed on the baseline for alias acceptance, device opens, and representation disclosure. The frozen run records those plus the plugin and owned-file failures (`review-red-output.log:133`, `gate-logs/C4-verify.log:214`). |
| C3 Change | PASS | The four affected files stay within the reader, its regression tests, the architecture row, and the scanner documentation requested in the carry-forward (`brief.md:11`, `brief.md:22`, `docs/design/architecture/14-threat-model.md:101`). |
| C4 Verification (red→green) | PASS | All 62 reader tests passed independently after restoring the patch. The frozen run confirms all seven baseline failures, 2,923 CI passes, and 2,935 container-collected tests (`gate-logs/C4-verify.log:224`, `gate-logs/C4-ci.log:113`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve the descriptor-based result when the candidate is the main path — after two ordinary saves by rename, the post-open main lookup observed a different file and returned that `main.beancount` “is not included by” itself (`src/autobook/book/reader.py:697`, `src/autobook/book/reader.py:720`, `src/autobook/book/reader.py:737`, `tests/ledger/test_reader.py:875`). |
| T1 Structure | PASS | Ledger parsing stays inside the ledger package and the independent import-boundary scan passed all 19 checks (`src/autobook/book/reader.py:463`, `tests/test_import_boundary.py:46`). |
| T2 Shape | FAIL | Correct the scanner model's claim about where trusted plugin code comes from — a clean load with `insert_pythonpath` enabled successfully imported Beancount's installed `auto_accounts` from outside the ledger directory. The touch gate confirms the model was updated (`.oss-scanner/threat_model.md:654`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Snapshot retakes remain bounded at three attempts. The inode-reuse test failed when I disabled the first-name recheck in memory, confirming that it exercises the recovered save path (`src/autobook/book/reader.py:377`, `tests/ledger/test_reader.py:213`, `tests/ledger/test_reader.py:688`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm closed or rejected work by affected path — the brief records merged reader PRs and open issues, while the target's single baseline commit leaves prior dispositions unverified (`brief.md:16`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Accept the tighter ledger-layout requirements — users whose include globs match aliases or whose main-file symlinks put a different directory on the plugin search path will need to change those layouts (`brief.md:19`, `src/autobook/book/reader.py:450`, `src/autobook/book/reader.py:469`). |

The independent run used Python 3.13 and Beancount 3.2.3. It reproduced five baseline failures directly and used the frozen log for the two remaining baseline cases. The patched ledger suite recorded 329 passes and skipped the Fava module locally. Host collection found 2,935 tests. The broader local run recorded 2,820 passes before accounting for 100 Paperless failures or setup errors caused by the sandbox denying socket creation. The frozen Python 3.14 CI run passed the Fava and Paperless tests (`review-full-output.log:76`, `gate-logs/C4-ci.log:52`, `gate-logs/C4-ci.log:113`).

The documentation validator and the lint and format checks on both changed Python files passed locally. The frozen logs cover the pinned lint, format, typing, licence, spelling, and container checks. The restored target diff matched the supplied patch byte for byte (`gate-logs/C4-ci.log:143`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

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

### Advisory — security-review

# Advisory review — security-review — NOT COMPLETED

<!-- pdca:leaf-status human-empty -->

Failure class: **substantive — needs a human.** The leaf ran but did not yield a usable verdict; do not assume an infra blip.

- NEEDS-HUMAN — advisory leaf 'security-review' did not produce findings (produced no artifact); re-run it or adjudicate by hand.

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Preserve the descriptor-based result when the candidate is the main path — after two ordinary saves by rename, the post-open main lookup observed a different file and returned that `main.beancount` “is not included by” itself (`src/autobook/book/reader.py:697`, `src/autobook/book/reader.py:720`, `src/autobook/book/reader.py:737`, `tests/ledger/test_reader.py:875`).
- [ ] T5 Judgment — Confirm closed or rejected work by affected path — the brief records merged reader PRs and open issues, while the target's single baseline commit leaves prior dispositions unverified (`brief.md:16`).
- [ ] Validation — fitness-to-purpose — Accept the tighter ledger-layout requirements — users whose include globs match aliases or whose main-file symlinks put a different directory on the plugin search path will need to change those layouts (`brief.md:19`, `src/autobook/book/reader.py:450`, `src/autobook/book/reader.py:469`).
- [ ] leaf produced no usable verdict (needs a human) — advisory leaf 'security-review' did not produce findings (produced no artifact); re-run it or adjudicate by hand.
- [ ] Scope: five findings (dedup, plugin path, device open, owned-file race, repr) are bundled as "one logical fix". The brief's own text says (1)–(4) span different code (`_snapshot`, `_read_regular`, `owned_file_problems`), and (5) is an unrelated dataclass `repr` change (`reader.py:189-206`). That makes five independent changes plus docstring and ch.14 edits. Say whether Do may split them, or state why one PR is acceptable.
- [ ] Finding (1), "refused (or the alias is never parsed)": the criterion allows both outcomes, but they are not equivalent. If the alias is skipped in `_snapshot` (`reader.py:422-432`), Beancount's loader still receives the alias name from the include expansion. `_from_snapshot` raises `_SnapshotMoved` for any name not in the snapshot (`:505`), and `_load` retries and then fails (`:363`, `:377`). The check `set(options["include"]) == set(snapshot)` (`:371`) also breaks. So "never parsed" is not reachable without changes to the `_from_snapshot` and `_load` consistency logic, and the brief doesn't name those. Pick one outcome (a refusal is the simpler one), or add them to the scope.
- [ ] Finding (1) vs the existing tests: `owned_file_problems` matches a loaded file by identity and `realpath` (`:619-626`), and `_loaded` is keyed by path name. Dedup by `(st_dev, st_ino)` risks changing which name is kept, or refusing a case that existing tests accept. One example is a symlinked include that is the only name matching a pattern. The brief requires `test_a_hard_link_to_an_included_file_is_not_the_owned_file` (`:618`) to stay green. It doesn't say whether that test's hard link is also matched by an include pattern. If it is, the new refusal contradicts that test. Do should check this first.
- [ ] Finding (2): the brief gives no fix direction, and the obvious one conflicts with its own constraints. Resolving the main path would fix the plugin directory. It would also break the relative-include resolution from the link's directory, which `test_a_symlinked_main_file_finds_includes_beside_the_link` (`:130`) requires. Other options include refusing a symlinked main file when `insert_pythonpath` is set, or giving Beancount a different path. The criterion ("a plugin module placed only beside the link is never imported") is testable. But the risk that the fix silently changes the file hashes or `reading.main` is not covered.
- [ ] Finding (3): the fix needs a pre-open check. That means `stat` or `lstat` before `os.open` (`:454`), which is itself a TOCTOU window. The brief says nothing about keeping the post-open `fstat` check (`:458`). The test wraps `os.open` and expects "never opened" for a symlink to `/dev/null`. Say whether the fix may use `O_PATH` or `stat` first. Also say that the `fstat` check stays as the authoritative one.
- [ ] Finding (4): the criterion "never yields a problem-free verdict for a file that is not the regular, included owned file" is wide, and the test drives the race by monkeypatching `os.lstat`, `os.stat` or `Path.resolve`. A test that wraps stdlib calls will pass or fail depending on which calls the fix makes. For example, a fix using `O_NOFOLLOW` plus `fstat` would never call the wrapped functions. Name one concrete swap point and the expected verdict.
- [ ] Metadata: "Ordering note: Both children may edit ch.14..." and "child-2" in Scope refer to a parent or sibling structure that isn't in the brief. "Conflicts with: 263" is declared with no stated reason. The brief also says to update ch.14 "where it lists the reader's refusals", but no ch.14 anchor is cited. This cannot be verified from the brief alone. Confirm that 263 resolves and whether it edits `reader.py`.
- [ ] T5 Judgment — Confirm the affected-path search covered closed or rejected work — the brief records merged reader PRs #133, #239, and #240 and related open issues, while the disposable target has one base commit and no remote to establish whether an earlier decision governs this change (`brief.md:16`).
- [ ] `src/autobook/book/reader.py:459-462`: the `realpath(dirname(main)) != dirname(realpath(main))` test closes the symlink route but not the same exposure through a **hard link**. Probe: `shared/main.beancount` hard-linked to `real/main.beancount`, with `insert_pythonpath` and `plugin "evilc"`. It loads without error and runs `shared/evilc.py`, pre- and post-fix. The brief's formula pins this behaviour (a hard link *is* an entry in `shared/`), so this is not a builder error. Whether "the directory that really holds the main file" should also exclude an `st_nlink > 1` main file, or a group/world-writable main directory, under `insert_pythonpath` is a scope decision.
- [ ] the T2 gate is `unverifiable` (`gate-logs/T2-threat-model.log`) and nothing settles it. Two other places still list only the old refusal set. `.oss-scanner/threat_model.md:562-563` and `:649-652` say only "insert_pythonpath outside the main file … so an included directory cannot supply a plugin's code". `docs/design/architecture/05-building-block-view.md:2161-2163` lists the same old set. Neither names the alias refusal, the symlinked-main `insert_pythonpath` refusal or the pre-open `stat`. The brief limited docs to the docstring and ch.14 row 101, so whether to update these here or in a follow-up is for sign-off. A scanner reading the stale model may re-report the symlinked-main route as open.
- [ ] T5 Judgment — Confirm the affected-path search covered closed or rejected work before sign-off, so a prior rejection is not reopened without review. The brief records the reader's merged PRs and open issues. The target contains one synthetic base commit and no remote refs, so it provides no independent closure history (`brief.md:16`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the descriptor-based result when the candidate is the main path — after two ordinary saves by rename, the post-open main lookup observed a different file and returned that `main.beancount` “is not included by” itself (`src/autobook/book/reader.py:697`, `src/autobook/book/reader.py:720`, `src/autobook/book/reader.py:737`, `tests/ledger/test_reader.py:875`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
