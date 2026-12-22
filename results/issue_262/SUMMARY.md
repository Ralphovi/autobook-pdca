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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (10 of 68 failed), green with it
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

Autobook #262 hardens the ledger reader against duplicate includes, unsafe plugin directories, device opens, owned-file races, and contract disclosure in `repr`.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Each of the five defects has an observable refusal or privacy assertion, and the brief pins which symlinked paths must still work (`brief.md:3`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing only the reader source kept the regression tests in place and reproduced all five defects across 10 failures (58 passed) (`gate-logs/C4-verify.log:348`). |
| C3 Change | NEEDS-HUMAN | Decide whether to include the scanner threat-model edit in #262 — it adds a fourth file to the stated scope and resolves a documentation decision carried forward for sign-off (`brief.md:11`, `brief.md:22`, `.oss-scanner/threat_model.md:652`). |
| C4 Verification (red→green) | PASS | After restoring the source, all 68 reader cases passed locally. The frozen gate also passed all eight nox sessions and collected 2,941 tests in the book image (`gate-logs/C4-verify.log:12`, `gate-logs/C4-ci.log:143`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Tie the directory-entry check to the file opened or report that the path changed — switching a parent symlink after open made the reader reject the included file held by its descriptor (`src/autobook/book/reader.py:671`, `src/autobook/book/reader.py:723`, `src/autobook/book/reader.py:741`). |
| T1 Structure | PASS | Beancount parsing and file checks stay inside the reader, and synthetic regressions exercise the normal read and owned-file entry points (`src/autobook/book/reader.py:301`, `src/autobook/book/reader.py:707`, `tests/ledger/test_reader.py:666`). |
| T2 Shape | PASS | Both threat models cover the new refusals and the plugin-directory trust boundary. The local changed-path check confirmed the architecture update recorded by the gate (`.oss-scanner/threat_model.md:652`, `docs/design/architecture/14-threat-model.md:101`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The local reader run exercised Linux file operations, including real symlinks, hard links and a character device, and preserved named-directory include resolution and the hard-link owned-file refusal (`tests/ledger/test_reader.py:131`, `tests/ledger/test_reader.py:619`, `tests/ledger/test_reader.py:795`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage by affected path — the brief records merged PRs and open issues for the reader, while closed or rejected work and the other touched paths lack evidence in the bundle (`brief.md:16`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the stricter load policy fits supported ledgers — users relying on an include alias or a cross-directory symlink with `insert_pythonpath` will now have to change their layout, and pre-open device screening retains the race window the brief accepts (`brief.md:3`, `brief.md:19`, `src/autobook/book/reader.py:451`, `src/autobook/book/reader.py:471`, `src/autobook/book/reader.py:505`). |

The disposable target matched the supplied patch byte for byte after the stash was restored. Local reader tests used Python 3.13 and Beancount 3.2.3. The local ledger suite passed 335 tests and host collection found 2,941, with the optional Fava module skipped in both. Local spelling and docs checks passed. The broader local run passed 2,826 tests. Socket creation was denied in 100 unchanged Paperless cases (one failure and 99 setup errors). The frozen nox gate ran 2,929 tests successfully, including the Paperless cases (`gate-logs/C4-ci.log:86`, `gate-logs/C4-ci.log:113`). The Docker daemon was inaccessible here, so book-image collection comes from the frozen log.

For the owned-file finding, a synthetic ledger included `books/owned.beancount`. Checking it through a stable parent symlink returned `()`. When the parent symlink changed immediately after the candidate was opened, `fstat` confirmed that the descriptor still held the original included file, but the result claimed that `elsewhere/owned.beancount` was absent from the ledger. The directory lookup supplied the path from after the change.

The affected-path Git history check returned only the disposable target’s synthetic base commit. The provided path-search record identifies three merged reader PRs and five open issues (`brief.md:16`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue #262 (reader load hardening), iteration 4

I tried to break the fix and could not. I re-ran the evidence and ran 10 mutations. I also probed the alias check, the `insert_pythonpath` check, the device check, the owned-file check and the `repr` change against concrete inputs. Nothing below is a gate-worthy refutation, and none of it needs a human.

## Evidence re-run

- `tests/ledger/test_reader.py` on the patched target: **68 passed**. Toolchain: a scratch venv in the leaf's cwd, Beancount 3.2.3, Python 3.14.4, `PYTHONPATH=target/src`, nothing written to the target. The frozen red leg (`gate-logs/C4-verify.log`) shows the 7 failures that map one to one onto the brief's findings (1)–(5): alias symlink and hard link, symlinked main with `insert_pythonpath`, device absolute and through a symlink, the `lstat` swap, and `repr`. Each fails on the behaviour the brief describes ("DID NOT RAISE", `/dev/null` in `opened`, verdict `()`, `Girokonto` in the `repr`). All of these tests call the production `reader.read` / `reader.owned_file_problems`. None of them re-implements the code it tests.
- Mutation check (scratch copy of `src/autobook/book/reader.py`). Each guard the patch adds is pinned by at least one test that goes red when the guard is removed:
  - drop `_names(first, …)` at `reader.py:452`: the inode-reuse test fails;
  - drop `_names(filename, …)`: the alias-separated-by-save test fails;
  - move `_snapshot` back outside the `try` at `reader.py:378-380`: both retake tests fail;
  - drop `O_NOFOLLOW` at `reader.py:671`: the swap test fails;
  - drop the `listed`/`fstat` identity compare: the replaced-after-first-look test fails;
  - drop the path-equality, identity or entry arm of `_is_main` (`reader.py:689-704`): one test fails for each;
  - drop the pre-open `stat` refusal at `reader.py:505-509`: both device tests fail;
  - disable the symlinked-main check at `reader.py:473-479`: the `insert_pythonpath` test fails.

  The earlier rounds' complaint that a test still passed with the guard removed does not hold for this round.

## Refutation attempts (none landed)

- `src/autobook/book/reader.py:450-458`: genuine alias versus a save during the walk. I tried a symlink alias `b→a` where `a` is saved by rename between the read of `a` and the read of `b`. The first walk sees two distinct identities and parses old `a` and new `a`. The second walk at `reader.py:390-392` then finds the alias and raises `RefusedLedgerError`, which is caught as `unchanged = False`. The retake's first walk refuses for good, so nothing double-counted escapes. An inode can only collide with a number a save has *freed*, which is exactly the case the `_names(first, …)` revalidation catches. I could not construct a genuine alias that ends in "changed 3 times" without saves that never stop.
- `src/autobook/book/reader.py:473-479` (`insert_pythonpath`). The check compares the same string Beancount uses: `omap["filename"]` is the normalised main path, and `loader.py:557` takes its `dirname`. A link in the same directory is not refused, which is correct because the import directory is the real one. A link into a subdirectory (`ledger/main → books/main`) is refused, as the brief pins. A swap of a symlinked *directory* component between the check and the plugin import needs write access to the directory that holds that link. An attacker with that access can already replace the main path outright, so the race adds no new capability. A hard-linked main in a shared directory is genuinely held by that directory, so it falls outside finding (2).
- `src/autobook/book/reader.py:501-509` (device). `_absolute` (`reader.py:1162-1167`) uses `is_file()`, a `stat` that opens nothing. `glob` opens nothing. The `lexists` and `stat` steps come before the only `os.open`. `root_names_of` (`reader.py:644`) goes through the same `_read_regular`. I found no other path that opens the device.
- `src/autobook/book/reader.py:655-735` (owned file). I tried:
  - a `..` after a symlinked parent (covered by a test);
  - a directory link to the main file's directory;
  - a main file named through a link and then saved by an editor that writes through the link;
  - an editor that breaks the link instead;
  - a parent directory swapped after the open.

  Every case ended in either the correct verdict or a stricter refusal. None gave a false accept that a deterministic test could reach.
- `src/autobook/book/reader.py:225-226` (`repr`). `_coa` and `_corpus` are `repr=False`, and `_loaded` and `_entries` already were. `errors` and `files` remain in the `repr`, but they are the user-facing diagnostics and paths the module docstring says are shown. On an unclean load the contracts are `None` anyway.

## Observations (advisory, not NEEDS-HUMAN)

- The gate's "red without the fix (10 of 68 failed)" (`gate-logs/C4-verify.log`) overstates the base-defect evidence. Only 7 of the 10 reds show a defect in 12f1bee. The other 3 do not:
  - `test_a_main_file_saved_since_the_load_is_still_not_an_owned_file[*-again once it is opened]` fails on base only at the bookkeeping assertion `assert bool(opened) == …` (`tests/ledger/test_reader.py:914`). The base never calls `os.open`, and its verdict matches the expected one.
  - `test_an_owned_file_replaced_after_the_first_look_is_refused` (`tests/ledger/test_reader.py:938-957`) fails on base only on message text. Base refuses too, with "is not included by".

  These 3 are regression tests for the patch's own earlier iterations, which is legitimate. The reviewer should not read "10 reds" as 10 base defects.
- `src/autobook/book/reader.py:704`, `loaded.identity == identity`. This is the iteration-1 inode-reuse pattern, but here it only produces a misleading message, never a false accept. Case: after the load, the main file is saved by rename and frees number N, then the included owned file is saved by rename and gets N on ext4/xfs. `owned_file_problems` then says "is the main file" where "is not included by" fits better. Both are refusals of a file that changed since the load, and the case needs two renames plus number reuse. Per the rubric ("do not iterate review rounds chasing silence"), I am not raising it as a finding.

I tried to refute the evidence, the alias and retake logic, the `insert_pythonpath` guard, the device guard, the owned-file swap handling and the `repr` change, and could not.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs touched: ledger files and include patterns the reader loads (symlinks, hard links, device or FIFO nodes, a main file reached through a symlink), and the owned-file path passed to `owned_file_problems`. The threat model counts these as untrusted or plain wrong. The patch only tightens the reader. It adds no writes, no network use, no new data egress and no money path.

I checked each hardening against the brief's cases.

- **Alias refusal (`reader.py` `_snapshot`, ~444-455).** Two names for one `(st_dev, st_ino)` raise `RefusedLedgerError`. If either name no longer holds that inode, the code raises `_SnapshotMoved` and the load is retaken. That covers inode reuse during a save. `_load` now catches `_SnapshotMoved` from `_snapshot` in the retake loop and in the final re-check, so a changed tree is retaken and not refused for good. No finding.
- **Non-regular file refused before open (`_read_regular`).** `os.stat` runs first and follows the link. A device or FIFO is refused without being opened. The `fstat` after the open stays as the check that decides. The brief accepts the window between them. No finding.
- **`insert_pythonpath` in a main file named through a symlink.** The check is `realpath(dirname(main)) != dirname(realpath(main))`, and it raises before Beancount runs a plugin. A symlinked directory that resolves to the real one is allowed, as the brief requires. No finding.
- **Owned-file check (`_owned_status`, `_is_main`).** `lstat` refuses a symlink or a non-regular path. The code then opens with `O_NOFOLLOW` and takes every later fact from the descriptor's `fstat`. A swap after the `lstat` is refused as ELOOP or as an identity mismatch. No finding.
- **`repr` of a `Reading`.** `_coa` and `_corpus` now use `field(repr=False)`, so the chart of accounts and the memos stay out of logs and tracebacks. No finding.

Findings:

- Low, `reader.py` `owned_file_problems` (`entry = os.path.join(os.path.realpath(owned.parent), owned.name)`). The identity comes from the descriptor, but `entry` is resolved by path after the open. Someone who can rename or swap a parent directory between the open and the `realpath` could make the descriptor's inode and the entry disagree. The check requires a loaded file with both that identity and that `realpath`, so the miss fails closed (it reports "not included"). I see no path where it wrongly accepts a file, and the attacker would need local write access to the ledger tree, which the threat model already treats as out of scope here. I am noting it and not raising it as a defect. No action is needed. A test that wraps `os.path.realpath` could pin this, but I did not run one.
- Nit on tests. I read only the diff header for `tests/ledger/test_reader.py`. I did not audit it case by case. The brief demands tests for each hostile case, and the gate (C4) passed, so I take them as present. I did not confirm that the inode-reuse test and the swap-after-`lstat` test fail when the fix is disabled. The iteration notes say earlier rounds had that problem, so a human may want to spot-check it.

No NEEDS-HUMAN items. I found no attacker-reachable regression, no widening of a trust boundary, and no leak of a contract or credential.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C3 Change — Decide whether to include the scanner threat-model edit in #262 — it adds a fourth file to the stated scope and resolves a documentation decision carried forward for sign-off (`brief.md:11`, `brief.md:22`, `.oss-scanner/threat_model.md:652`).
- [x] C5 Causal adequacy — Tie the directory-entry check to the file opened or report that the path changed — switching a parent symlink after open made the reader reject the included file held by its descriptor (`src/autobook/book/reader.py:671`, `src/autobook/book/reader.py:723`, `src/autobook/book/reader.py:741`).
- [x] T5 Judgment — Confirm prior-art coverage by affected path — the brief records merged PRs and open issues for the reader, while closed or rejected work and the other touched paths lack evidence in the bundle (`brief.md:16`).
- [x] Validation — fitness-to-purpose — Decide whether the stricter load policy fits supported ledgers — users relying on an include alias or a cross-directory symlink with `insert_pythonpath` will now have to change their layout, and pre-open device screening retains the race window the brief accepts (`brief.md:3`, `brief.md:19`, `src/autobook/book/reader.py:451`, `src/autobook/book/reader.py:471`, `src/autobook/book/reader.py:505`).
- [x] Scope: five findings (dedup, plugin path, device open, owned-file race, repr) are bundled as "one logical fix". The brief's own text says (1)–(4) span different code (`_snapshot`, `_read_regular`, `owned_file_problems`), and (5) is an unrelated dataclass `repr` change (`reader.py:189-206`). That makes five independent changes plus docstring and ch.14 edits. Say whether Do may split them, or state why one PR is acceptable.
- [x] Finding (1), "refused (or the alias is never parsed)": the criterion allows both outcomes, but they are not equivalent. If the alias is skipped in `_snapshot` (`reader.py:422-432`), Beancount's loader still receives the alias name from the include expansion. `_from_snapshot` raises `_SnapshotMoved` for any name not in the snapshot (`:505`), and `_load` retries and then fails (`:363`, `:377`). The check `set(options["include"]) == set(snapshot)` (`:371`) also breaks. So "never parsed" is not reachable without changes to the `_from_snapshot` and `_load` consistency logic, and the brief doesn't name those. Pick one outcome (a refusal is the simpler one), or add them to the scope.
- [x] Finding (1) vs the existing tests: `owned_file_problems` matches a loaded file by identity and `realpath` (`:619-626`), and `_loaded` is keyed by path name. Dedup by `(st_dev, st_ino)` risks changing which name is kept, or refusing a case that existing tests accept. One example is a symlinked include that is the only name matching a pattern. The brief requires `test_a_hard_link_to_an_included_file_is_not_the_owned_file` (`:618`) to stay green. It doesn't say whether that test's hard link is also matched by an include pattern. If it is, the new refusal contradicts that test. Do should check this first.
- [x] Finding (2): the brief gives no fix direction, and the obvious one conflicts with its own constraints. Resolving the main path would fix the plugin directory. It would also break the relative-include resolution from the link's directory, which `test_a_symlinked_main_file_finds_includes_beside_the_link` (`:130`) requires. Other options include refusing a symlinked main file when `insert_pythonpath` is set, or giving Beancount a different path. The criterion ("a plugin module placed only beside the link is never imported") is testable. But the risk that the fix silently changes the file hashes or `reading.main` is not covered.
- [x] Finding (3): the fix needs a pre-open check. That means `stat` or `lstat` before `os.open` (`:454`), which is itself a TOCTOU window. The brief says nothing about keeping the post-open `fstat` check (`:458`). The test wraps `os.open` and expects "never opened" for a symlink to `/dev/null`. Say whether the fix may use `O_PATH` or `stat` first. Also say that the `fstat` check stays as the authoritative one.
- [x] Finding (4): the criterion "never yields a problem-free verdict for a file that is not the regular, included owned file" is wide, and the test drives the race by monkeypatching `os.lstat`, `os.stat` or `Path.resolve`. A test that wraps stdlib calls will pass or fail depending on which calls the fix makes. For example, a fix using `O_NOFOLLOW` plus `fstat` would never call the wrapped functions. Name one concrete swap point and the expected verdict.
- [x] Metadata: "Ordering note: Both children may edit ch.14..." and "child-2" in Scope refer to a parent or sibling structure that isn't in the brief. "Conflicts with: 263" is declared with no stated reason. The brief also says to update ch.14 "where it lists the reader's refusals", but no ch.14 anchor is cited. This cannot be verified from the brief alone. Confirm that 263 resolves and whether it edits `reader.py`.
- [x] T5 Judgment — Confirm the affected-path search covered closed or rejected work — the brief records merged reader PRs #133, #239, and #240 and related open issues, while the disposable target has one base commit and no remote to establish whether an earlier decision governs this change (`brief.md:16`).
- [x] `src/autobook/book/reader.py:459-462`: the `realpath(dirname(main)) != dirname(realpath(main))` test closes the symlink route but not the same exposure through a **hard link**. Probe: `shared/main.beancount` hard-linked to `real/main.beancount`, with `insert_pythonpath` and `plugin "evilc"`. It loads without error and runs `shared/evilc.py`, pre- and post-fix. The brief's formula pins this behaviour (a hard link *is* an entry in `shared/`), so this is not a builder error. Whether "the directory that really holds the main file" should also exclude an `st_nlink > 1` main file, or a group/world-writable main directory, under `insert_pythonpath` is a scope decision.
- [x] the T2 gate is `unverifiable` (`gate-logs/T2-threat-model.log`) and nothing settles it. Two other places still list only the old refusal set. `.oss-scanner/threat_model.md:562-563` and `:649-652` say only "insert_pythonpath outside the main file … so an included directory cannot supply a plugin's code". `docs/design/architecture/05-building-block-view.md:2161-2163` lists the same old set. Neither names the alias refusal, the symlinked-main `insert_pythonpath` refusal or the pre-open `stat`. The brief limited docs to the docstring and ch.14 row 101, so whether to update these here or in a follow-up is for sign-off. A scanner reading the stale model may re-report the symlinked-main route as open.
- [x] T5 Judgment — Confirm the affected-path search covered closed or rejected work before sign-off, so a prior rejection is not reopened without review. The brief records the reader's merged PRs and open issues. The target contains one synthetic base commit and no remote refs, so it provides no independent closure history (`brief.md:16`).
- [x] T5 Judgment — Confirm closed or rejected work by affected path — the brief records merged reader PRs and open issues, while the target's single baseline commit leaves prior dispositions unverified (`brief.md:16`).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-21

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (sign-off, issue_262): owned-file check still resolves the directory entry by path after the O_NOFOLLOW open (`realpath(owned.parent)`); a parent-symlink swap then falsely refuses the opened file (fail-closed). Tie it to the descriptor or refuse as "changed since it was opened"; recurred as C5 in rounds 2-4.
