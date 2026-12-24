# Result — issue 177 / bind-staging-store-to-owned-file

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: There is one staging store per user (`staging.default_path`, `src/autobook/staging.py:420-424`), whatever ledger the configuration names. Two configurations with different owned files therefore share it. (1) `propose` opens it at `src/autobook/cli.py:407`. A statement admitted for ledger A is reported `skipped` for ledger B with exit 0, so B never gets its lines and nothing says so. (2) `decide` (`cli.py:513-567`) has the same fault in the other direction: with B's configuration it records decisions on A's rows, after validating the accounts against B's chart. Both were reproduced at Plan on 272265e: `a 0 'file 1: admitted'`, then `b 0 'file 1: skipped'`; and `decide --config b` on A's review exits 0 and leaves A's row `approved`.
- Success criterion: In `tests/test_store_binding.py`, with two configurations whose `[ledger] owned` differ, one `XDG_DATA_HOME` and the same chart:
  - (1) `propose` of a statement with A is admitted. `propose` of the **same** file with B exits 2, prints no result on standard output (`--json` too), and leaves every row of the store as it was. The same holds for a different file with B.
  - (2) The refusal on standard error says that the staging store belongs to another owned file. It names both ways out: for another ledger, set `XDG_DATA_HOME` to a directory of its own, given as an absolute path (a relative value is ignored, `src/autobook/staging.py:420-424`, and leads back to the same store); for an owned file that was moved or renamed, put it back at its old path, because a new store would leave the pending rows and decisions behind. It contains neither owned path.
  - (3) After the refusal, `propose` with A still works.
  - (4) `decide`, and `decide --check`, with B's configuration on a valid saved review of A's store that holds a decision exit 2, and the store file is byte-identical. The same file with A's configuration is recorded. Bind the store by running `propose` with A first: `World.stage` in `tests/test_decide.py` writes rows directly and leaves the store unbound.
  - (5) With a separate `XDG_DATA_HOME` per ledger, both ledgers admit the statement.
  - (6) One owned file spelled differently is not a mismatch: a relative and an absolute path, a path with `..`, and a path through a symlinked directory. The owned file need not exist. A different `main` with the same `owned` is not a mismatch. An owned path whose directory is not valid UTF-8 (reached by `owned = "link/autobook.beancount"`, where `link` points to a directory with a `\xff` byte in its name) binds and compares like any other, with no traceback.
  - (7) A version 4 store that already holds rows is upgraded with every row kept, is bound by the first `propose`, and then refuses another owned file. `decide` on a store with no binding (version 2 to 4, or a new one) works as today and neither binds nor upgrades it.
  - (8) Every `propose` that commits binds an unbound store, whatever it admitted: exit 0, also when every file is `skipped`, and exit 7, also when every file is rejected, because rejections are rows of that ledger too. Test the all-rejected call: afterwards another owned file is refused with exit 2. A `propose` that ends in exit 2 or 3 commits nothing and leaves an unbound store unbound.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The store records the owned file it belongs to on the first `propose` that commits, inside that call's one transaction, and `propose` and `decide` refuse a configuration naming another one with exit 2. The record is a schema change: version 5, additive, following the module's upgrade pattern. Compare the directory entry: the parent directory resolved, plus the file name as given, never following a link at the name itself. That is the rule `owned_file_problems` already uses (`src/autobook/book/reader.py:723`), and it meets every spelling in (6). `Path.resolve()` on the whole path would follow a final link. Store the path as bytes (`os.fsencode`): SQLite raises `UnicodeEncodeError` for text with lone surrogates, and `_propose` does not catch that (`src/autobook/cli.py:412-421`). The record is a property of the store, like the UUID 0005 §11.1 has `init` write there. It is not data about a statement, so it does not conflict with "the ledger leads; staging is working state" (0005 §11), and removing completed statements later (#274) must not remove it. Docs: the staging module docstring; ch.5 *As built (#160, #31)* and *Upgrade* (`docs/design/architecture/05-building-block-view.md:2101-2130`), the `propose` section and its exit codes (`:2343-2382`) and the `decide` text; `.oss-scanner/threat_model.md:50-69`. Say there that this is interim until `autobook init` (#38) binds by UUID, and record the limits listed under *Limits to document*. Existing tests that pin version 4 must move to 5, and nothing else in them may change: `tests/test_admission.py` (`[0, 5, 99]`, `test_a_new_store_has_schema_version_4`), `tests/test_staging.py` (`COLUMNS`, `assert_version_4`, `[5, 99]`), `tests/test_rule_staleness.py` (`downgrade`, the version assertion), `tests/test_rules_accept.py` (the downgrade helper and the messages naming the version). At Plan a prototype broke exactly ten tests, all in this list; any other failure is a regression. / out of scope: `autobook init`, the store UUID, anything written to the owned file, the state directory and the writer lock (#38); a store per ledger or any other change of the default path; a command that rebinds a store; `review-file`, `rules accept` and `trial mine`, which read no configuration and so name no owned file; whether an owned path that is itself a symbolic link is allowed, which is an open design question (#110; the comparison rule above does not follow such a link, and no test pins that case); editing proposal 0005.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (38 of 708 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/config.py src/autobook/staging.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #177, which binds a staging store to one owned ledger file so `propose` and `decide` refuse cross-ledger use.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The interim scope turns the one-store rule into observable criteria for admission, saved decisions, and existing stores (`docs/design/proposals/draft/0005-beancount-ledger.md:2594`, `brief.md:12`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed, the same statement under the second ledger exited 0 as skipped, and the second ledger's `decide` exited 0 on the first ledger's review (`tests/test_store_binding.py:113`, `tests/test_store_binding.py:378`, `review-red.log:460`, `review-red.log:1192`). |
| C3 Change | PASS | Both configured commands preserve the original ledger's staging when they refuse a different owned file, including JSON admission and the saved review check (`tests/test_store_binding.py:97`, `tests/test_store_binding.py:378`). |
| C4 Verification (red→green) | PASS | The independent Python 3.13 rerun went from 38 failures to 708 passes, matching the frozen verifier (`review-red.log:1369`, `review-green.log:11`, `gate-logs/C4-verify.log:1394`). |
| C5 Causal adequacy | PASS | The ledger identity is checked before either command uses the bound store's business rows, closing the shared-store cause for admission and decision recording (`src/autobook/cli.py:442`, `src/autobook/cli.py:569`). |
| T1 Structure | PASS | The additive migration preserves existing rows, and legacy reviews remain usable with their original schema (`src/autobook/staging.py:613`, `tests/test_store_binding.py:275`, `tests/test_store_binding.py:417`). |
| T2 Shape | PASS | The threat model covers the private path record and its limits, and the refusal gives both recovery paths without disclosing either owned path (`.oss-scanner/threat_model.md:66`, `tests/test_store_binding.py:125`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Two concurrent first proposals against one unbound store produced one admission, one exit-2 mismatch, and one binding, while the exit-2 and exit-3 rollback tests left the store available for a later bind (`src/autobook/staging.py:651`, `tests/test_store_binding.py:311`, `tests/test_store_binding.py:321`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the publish gate reruns their audit (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | Path-based prior art corroborates the interim scope, and the ASCII-locale regressions confirm a path-free exit-2 refusal with staging preserved (`tests/test_store_binding.py:258`, `tests/test_store_binding.py:398`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that first-commit assignment of an existing store and recovery through the old path are acceptable until UUID binding lands — an already-mixed store goes undetected, and moving the owned file can interrupt access to pending work (`docs/design/architecture/05-building-block-view.md:2198`). |

The independent checks also passed documentation lint and link checks, spelling, the import boundary, the licence checker's unit tests, and Ruff lint on the changed Python files. The local Ruff version was 0.15.0 and reported formatting on an untouched hunk at `tests/test_admission.py:2730`. The frozen nox gate passed its pinned formatter, lint, types, licences, docs, spelling, and all 3,026 selected tests (`gate-logs/C4-ci.log:115`, `gate-logs/C4-ci.log:145`).

Local collection and the frozen Docker collector each collected 3,038 tests. Local collection skipped the optional Fava module. In the broader local run, 2,905 tests passed and all 118 failed tests or setup errors came from the sandbox denying loopback sockets in `tests/test_paperless.py`. Docker daemon access was also denied locally, so the Docker build and collection are evidenced by the frozen log (`review-full.log:4414`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).

The prior-art check matched changed file paths against 84 merged PRs and queried closed-unmerged PRs separately, which returned zero. The merged history for `cli.py`, `config.py`, and `staging.py` showed earlier admission, decision, and schema work with the shared-store gap still present. UUID binding remains a separate follow-up. [Admission PR #165](https://github.com/Ralphovi/autobook/pull/165), [decide PR #225](https://github.com/Ralphovi/autobook/pull/225), [schema PR #251](https://github.com/Ralphovi/autobook/pull/251), [writer issue #38](https://github.com/Ralphovi/autobook/issues/38).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 177, bind the staging store to the owned file

**Result: the fix is not refuted.** One finding needs a human decision; the rest is notes.

## Finding

- NEEDS-HUMAN [human] — `src/autobook/cli.py:442`, `src/autobook/staging.py:694`: **a mistyped or stale `[ledger] owned` is bound silently, and correcting it locks the user out of the store.** Reproduced through `autobook.cli.main`: `autobook.beancount` exists, the configuration says `owned = "autobok.beancount"`. The first `propose` exits 0 with nothing on standard error and records `…/a/autobok.beancount`. With the spelling corrected, the next `propose` exits 2. The refusal (`src/autobook/staging.py:299`) covers another ledger and a file that was "moved or renamed"; this user did neither. The only way on is to restore the typo, or abandon the pending rows. It is likelier than it looks: until this patch `src/autobook/config.py` described `owned` as "recorded; nothing uses it yet", so existing values were never exercised. The brief accepts the parts of this (the file need not exist, the first `propose` decides, no rebind command), so it is not a builder error. But the limits at `docs/design/architecture/05-building-block-view.md:2196` list only a *moved* file. Decide whether that is acceptable until #38, or whether to add a note on standard error when binding to a file that does not exist, a line in the refusal and the limits, or a rebind command.

## Notes, no decision needed

- `src/autobook/pipeline/decide.py:587`: the refusal says the store must be "at version 4, which `autobook review-file` upgrades it to". `review-file` now upgrades to version 5. The advice still works; only the number is out of date. The docstring at `src/autobook/staging.py:1141` ("upgraded the store to version 4 first") has the same slip.
- `src/autobook/cli.py:442`: no test pins that the check runs *before* the ledger load and admission. Moving `bind_owned_file` after `admit_statements` left `test_store_binding.py`, `test_staging.py` and `test_decide.py` green (211 passed). The shipped order is right: with a mismatch plus a changed `periodless` setting, or plus a ledger that does not load, the call gives the owned-file refusal with exit 2.
- `src/autobook/staging.py:1249`: replacing the rule with `realpath` of the whole path also leaves those 211 tests green. The brief asks for that case to stay unpinned (#110), so this is not a gap.
- `gate-logs/C4-verify.log`: "38 of 708 failed" overstates the behavioural red. 13 of the 38 are in the four existing test files and fail on the version number or on dropping a table the old code never made. The other 25, in `tests/test_store_binding.py`, carry the proof.

## Attempted and could not refute

- **Red to green.** Re-run in scratch copies on Python 3.13. With `cli.py`, `config.py` and `staging.py` reverted, `tests/test_store_binding.py` gives 25 failed, 7 passed; with the fix, 32 passed. The core cases fail for the stated reason (`propose` and `decide` exit 0 instead of 2), and the tests run the production entry point. The six affected modules pass with the fix (815 passed). I did not re-run the full nox gate; its log shows a pass.
- **The previous round's defect.** An owned path the file-system encoding cannot write now exits 2 without a traceback in `propose`, `decide` and `decide --check`. `decide` on an unbound store in that locale still works.
- **Mutations the tests catch.** `abspath` for `realpath`, `decide` binding the store, plain UTF-8 encoding for `os.fsencode`, and removing the `UnicodeEncodeError` handler each fail tests.
- **Odd owned paths.** A symlink loop, a 300-character component, 3,000 nested directories, a trailing slash, `/`, `.` and `..`, and a NUL in `main` or `owned` gave no traceback.
- **Races, by reading only.** The version and the record are both read inside `BEGIN IMMEDIATE`, so two first calls cannot both bind, and an upgrade between open and check is seen.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none**. No attacker-reachable input touched: the new decision (which owned file a store belongs to) comes only from the user's own `[ledger] owned` setting and the private staging store, both trusted. OFX and review-file parsing are unchanged, and their contents never choose the recorded or compared path.

No security findings.

What I checked (by reading the source and the frozen gate logs; I did not run the code):

- Both configuration-reading commands that use staging check the binding inside their one transaction, before reading rows: `propose` at `src/autobook/cli.py:442` (also before the ledger load) and `decide`, `--check` included, at `src/autobook/cli.py:569`.
- An OFX file can affect only whether a `propose` call commits. An all-rejected call binds (`src/autobook/staging.py:694`), as the brief requires, but to the configured path, not to anything taken from the file.
- The refusal text (`src/autobook/staging.py:299`) and the encoding error raised by `_owned_entry` (`src/autobook/staging.py:1242`) hold no path, memo or account. The stored path stays in the private staging store.
- The known weak spots are documented limits in the patch and the brief, not new exposure: `decide` on an unbound store checks nothing, a symlink at the owned name is not followed (#110), and `review-file` reads no configuration.
- The gate logs show the full gate green (3026 passed) and the bundle's tests red without the fix, green with it. They include refusal cases for `propose` and `decide`.
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Validation — fitness-to-purpose — Confirm that first-commit assignment of an existing store and recovery through the old path are acceptable until UUID binding lands — an already-mixed store goes undetected, and moving the owned file can interrupt access to pending work (`docs/design/architecture/05-building-block-view.md:2198`).
- [x] `src/autobook/cli.py:442`, `src/autobook/staging.py:694`: **a mistyped or stale `[ledger] owned` is bound silently, and correcting it locks the user out of the store.** Reproduced through `autobook.cli.main`: `autobook.beancount` exists, the configuration says `owned = "autobok.beancount"`. The first `propose` exits 0 with nothing on standard error and records `…/a/autobok.beancount`. With the spelling corrected, the next `propose` exits 2. The refusal (`src/autobook/staging.py:299`) covers another ledger and a file that was "moved or renamed"; this user did neither. The only way on is to restore the typo, or abandon the pending rows. It is likelier than it looks: until this patch `src/autobook/config.py` described `owned` as "recorded; nothing uses it yet", so existing values were never exercised. The brief accepts the parts of this (the file need not exist, the first `propose` decides, no rebind command), so it is not a builder error. But the limits at `docs/design/architecture/05-building-block-view.md:2196` list only a *moved* file. Decide whether that is acceptable until #38, or whether to add a note on standard error when binding to a file that does not exist, a line in the refusal and the limits, or a rebind command.
- [x] **"Compare resolved paths" decides the symlink question that the brief puts out of scope.** The Scope line says "Compare resolved paths", and also excludes "what to do when the owned path is itself a symbolic link … (#110)". A plain `Path.resolve()` follows a final symlink, so it does decide: a link and its target count as one ledger, and retargeting the link causes a refusal. `config.load` leaves `owned` as `base / value` (`src/autobook/config.py:144`), and `propose` does not reject a linked owned file, so this case reaches the guard. The reader already has a different convention: resolve the parent and keep the name (`src/autobook/book/reader.py:723`), which still meets every spelling in criterion (6). The brief should name one rule. Parent-resolved plus name is the one that leaves the final link alone.
- [x] **Exit 1 is missing from the binding rule.** Criterion (8) says exit 2 or 3 leaves the store unbound, and Scope says "the first `propose`" binds it. Neither says what happens when `propose` exits 1. That path commits inside the same transaction and records rejected files as `statements` rows (`status IN ('admitted','rejected')`, `staging.py` `_SCHEMA_1`; `cli.py:439-460`). If only admissions bind, ledger A's rejection rows stay in an unbound store that ledger B can then claim. The brief should say that any committed `propose`, including an all-rejected one, binds, and add that case to the test.
- [x] **The required refusal text gives wrong advice for a moved ledger.** Criterion (2) requires "belongs to another owned file and … each ledger needs its own `XDG_DATA_HOME`". Under *Limits to document*, a moved or renamed owned file is refused too. A user who follows the message then starts an empty store and leaves the pending rows and decisions behind, although "pointing the configuration back at the old path works". The message should also cover the moved case, still without printing a path. It should also say the new `XDG_DATA_HOME` must be absolute: a relative value is silently ignored (`staging.py:420-424`), which leads back to the same shared store and the same refusal.
- [x] **A path that is not UTF-8 is not handled.** The record stores a resolved filesystem path, and a parent directory with non-UTF-8 bytes comes back from `resolve()` with lone surrogates. Binding that as SQLite text raises `UnicodeEncodeError`. `_propose` does not catch it (`cli.py:412-421` handles only config, store, refusal, gate and `sqlite3.Error`), so it is not the clean exit 2 the module promises. The module already guards this for producer strings (`_utf8`, `cli.py:310-311`, `327-334`). The brief should say to store the path as bytes (`os.fsencode`), or to refuse such a path without echoing it.
- [x] C3 Change — Decide whether “commits nothing” includes schema changes. An exit 2 or 3 advances an unbound v4 store to v5 and changes the file bytes while preserving statement rows and leaving the binding empty (`brief.md:20`, `src/autobook/cli.py:407`, `src/autobook/staging.py:602`, `review-migration.log:1`).
- [x] T5 Judgment — Confirm the merged and closed/rejected PR search for `staging.py`, `config.py` and `cli.py` covers earlier attempts at store binding. The brief records a path-based search and identifies merged candidates, while the review checkout contains a single synthetic base commit and no remote history (`brief.md:33`).
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FLAKY — first run fail, confirm re-run pass (attempts: fail → pass); recorded pass (both runs in gate-logs/C4-ci.log). Confirm the red sample was environmental, not the patch — nox > * docs: success, took a second

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- issue_177 follow-up: a refused `propose` (exit 2/3) still upgrades an unbound v4 store to v5 on open (file bytes change, no rows, still unbound) — decide whether "commits nothing" should cover the schema upgrade, and defer the upgrade past the binding check if so.
