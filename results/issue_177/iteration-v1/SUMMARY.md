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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (34 of 704 failed), green with it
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

Issue #177 binds each staging store to the owned file of its first committing `propose` so another ledger cannot silently skip statements or record decisions against it.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable cross-ledger refusal for both CLI entry points and states which legacy stores remain unbound under the interim policy (`brief.md:12`, `docs/design/proposals/draft/0005-beancount-ledger.md:2594`). |
| C2 Reproduction (red pre-fix) | PASS | The independent pre-fix run returned exit 0 with `skipped` for ledger B, and ledger B's `decide` and `decide --check` also returned exit 0 on A's review (`tests/test_store_binding.py:100`, `tests/test_store_binding.py:340`, `review-red.log:104`, `review-red.log:276`). |
| C3 Change | NEEDS-HUMAN | Decide whether “commits nothing” includes schema changes. An exit 2 or 3 advances an unbound v4 store to v5 and changes the file bytes while preserving statement rows and leaving the binding empty (`brief.md:20`, `src/autobook/cli.py:407`, `src/autobook/staging.py:602`, `review-migration.log:1`). |
| C4 Verification (red→green) | PASS | Independent bundle rerun went from 34 failures of 704 before the fix to 704 passes with it. Frozen CI passed on retry and the container collected 3,034 tests (`review-red.log:331`, `review-green.log:11`, `gate-logs/C4-ci.log:297`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The store now carries the missing ledger identity, so both commands can refuse cross-ledger access before reading admission or review rows. The legacy schema check covers stores that legitimately lack a binding (`src/autobook/staging.py:680`, `src/autobook/cli.py:442`, `src/autobook/cli.py:569`). |
| T1 Structure | PASS | The singleton binding is additive and independent of statement rows. The v4 migration preserved existing records and `decide` still opens legacy stores as-is (`src/autobook/staging.py:273`, `src/autobook/staging.py:623`, `tests/test_store_binding.py:234`, `tests/test_store_binding.py:350`). |
| T2 Shape | PASS | The binding uses the ledger reader's directory-entry rule and preserves non-UTF-8 path bytes. The refusal gives recovery instructions without exposing paths, and the threat model records the interim limits (`src/autobook/book/reader.py:723`, `src/autobook/staging.py:299`, `src/autobook/staging.py:1243`, `.oss-scanner/threat_model.md:66`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Two simultaneous proposals against one unbound v5 store produced one admitted statement and an exit 2 refusal for the losing ledger. The wrong-ledger `decide` tests confirmed byte-identical refusals in both modes (`src/autobook/staging.py:650`, `tests/test_store_binding.py:343`, `review-concurrent.log:1`). |
| T4 Contribution | N/A | Deferred by design because `pr-description.md` is drafted after Check. `contribcheck` audits the contribution artifacts at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the merged and closed/rejected PR search for `staging.py`, `config.py` and `cli.py` covers earlier attempts at store binding. The brief records a path-based search and identifies merged candidates, while the review checkout contains a single synthetic base commit and no remote history (`brief.md:33`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that first-`propose` binding is acceptable until UUID binding lands in #38. A legacy store may already contain mixed-ledger rows, and moving an owned file leaves its pending work at the old binding (`docs/design/architecture/05-building-block-view.md:2194`). |

- The migration probe used the CLI on a v4 store with admitted rows. Both the invalid-ledger refusal (exit 2) and the periodless version-gate refusal (exit 3) preserved those rows and committed the v5 schema. The architecture explicitly retains migration on open (`review-migration.log:1`, `review-migration.log:2`, `docs/design/architecture/05-building-block-view.md:2162`). The rollback tests cover whether the store remains unbound (`tests/test_store_binding.py:270`, `tests/test_store_binding.py:280`).
- Local Python 3.13 collection found the same 3,034 tests as the frozen container run. Docker access was unavailable locally. The frozen nox gate's first attempt captured unexpected socket-server stderr in a privacy test whose CLI call returned 0. The retry passed all 3,022 selected tests and every nox session (`review-collect.log:3038`, `gate-logs/C4-ci.log:122`, `gate-logs/C4-ci.log:297`, `gate-logs/C4-ci.log:327`).
- Docs, typos and the licence checker's unit tests passed locally. The available Ruff 0.17.7 passed lint on the changed files and flagged formatting on an untouched hunk. The pinned Ruff passed lint and format in the frozen run (`tests/test_admission.py:2730`, `gate-logs/C4-ci.log:194`, `gate-logs/C4-ci.log:200`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 177

**Result: the core fix was not refuted.** One narrow regression was found. The checks below were re-run on copies of the target, on Python 3.14.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/staging.py:1243`, reached from `src/autobook/cli.py:442`: **`propose` ends in a raw traceback (exit 1) when the owned path cannot be encoded in the file-system encoding.** Before the patch the same call succeeded.
  - Failing case: `owned = "Łedger/autobook.beancount"` (or `"Łautobook.beancount"`) with `LC_ALL=C PYTHONUTF8=0 PYTHONCOERCECLOCALE=0`.
  - Pre-fix, both give exit 0 and `file 1: admitted`. Post-fix, both give exit 1 and `UnicodeEncodeError: 'ascii' codec can't encode character '\u0141'`, raised in `os.path.realpath` or `os.fsencode`.
  - Cause: `_propose` catches `StoreError`, `ConfigError`, `_Refused`, `GateRefused` and `sqlite3.Error` (`src/autobook/cli.py:412-421`), but not `UnicodeEncodeError`.
  - By reading only, not run: `decide` would reach its `ValueError` handler (`src/autobook/cli.py:544`) and wrongly say that "staging holds a row or a review that cannot be read".
  - Severity is **low**. Nothing is committed, and it needs a non-UTF-8 file-system encoding; plain `LC_ALL=C` and `POSIX` work, because Python then uses UTF-8 mode. It is the same class as the NUL case the patch already turns into a clean exit 2 (`src/autobook/config.py:140`), and an unencodable `main` already exits 2.
  - Possible fix: raise a `StoreError` or `ConfigError` with fixed text and no path, plus one test.

## Attempted and not refuted

- **Red→green evidence.** Reproduced. `tests/test_store_binding.py` gives 21 failed and 7 passed with `src` reverted. With the fix, it and six related test modules give 871 passed. The tests go through `autobook.cli.main`, so they exercise the production path.
- **The "34 of 704 failed" figure** (`gate-logs/C4-verify.log`) overstates the proof. 13 of the 34 are in the four edited test modules, whose edits only follow the schema number and the new table. The 21 in the new module are the real evidence, and they are enough.
- **Test strength.** Seven of eight mutations of the fix were caught:
  - `abspath` instead of `realpath`, and no parent resolution;
  - no check in `decide`, and `decide` binding the store;
  - no bind in `propose`, binding only when a file is admitted, and committing the bind early.
  - The survivor resolves the whole path, so it follows a final link (`src/autobook/staging.py:1243`). The brief leaves that case unpinned on purpose (#110), so it is not a finding.
- **Odd owned paths** (`src/autobook/staging.py:1238-1243`). A symlink loop, a parent that is a file, a 5000-character component, `..`, `.`, `/`, a trailing slash, a leading `//` and a configuration reached through a symlinked directory gave no traceback.
- **A parent directory that does not exist at bind time.** If it is later created as a symlink to a directory, the store refuses its own ledger with exit 2 (reproduced). This follows from the brief's rule of resolving the parent, and it fails closed with a message, so it is recorded here only.
- **Atomicity** (`src/autobook/cli.py:439-444`, `src/autobook/staging.py:690-697`). The check and the insert run inside the call's `BEGIN IMMEDIATE` transaction, so two first runs cannot both bind.
- **The flaky `C4-ci` row.** Attempt 1 failed in `tests/test_review_file_privacy.py:183`, because a `socketserver` traceback from a local HTTP server landed in the captured standard error. The diff touches no server code; `tests/test_paperless.py` is the only test module that uses one. The failing module passed in my run. This looks like existing cross-test leakage, not an effect of the patch.

## Not checked

- The full `nox -s gate` was not re-run. For lint, types, docs and the rest of the suite I relied on `gate-logs/C4-ci.log`.
- By mistake I created an empty scratch directory, `venv-scratch`, inside the target, and moved it out again. `git status` there then listed only the patch's own files.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **none**. The only new value the guard reads is the user's own `[ledger] owned` setting, which the threat model trusts. OFX contents and the handed-back review file pass the new check without being read by it.

No findings. What I checked, by reading the source (I ran no tests or reproducers):

- **Order of the check.** `propose` checks and binds inside its one transaction, before the ledger load and admission (`src/autobook/cli.py:439-443`). `decide` checks inside `BEGIN IMMEDIATE`, before any row is read (`src/autobook/cli.py:568-570`). A refusal records nothing, not even source holds. The schema upgrade that `propose` commits when it opens an older store is documented.
- **Refusal text** (`src/autobook/staging.py:299-304`). It is fixed text, with no path, memo, account or amount.
- **Stored path** (`src/autobook/staging.py:685-697`, `1238-1243`). It is bound as a parameter and compared as bytes. It is private staging data and is not printed anywhere in this diff. A NUL in the path is now refused as a configuration error (`src/autobook/config.py:140`).
- **Upgrade** (`src/autobook/staging.py:613-626`). The change is additive, and version 4 is no longer re-run on a version 4 store.
- **Accidental misuse.** An all-rejected or all-skipped `propose` binds an unbound store, so a wrong `--config` on the first run decides the ledger. The brief requires this (criterion 8), the human confirmed it at Plan, and the limit is documented. It is not a finding.
- **Gate evidence.** `gate-logs/C4-ci.log` shows attempt 1 failing `test_a_private_file_is_accepted_and_recorded`: a `socketserver` traceback from `127.0.0.1` appeared in the captured stderr. Attempt 2 passed all 3022 tests. The traceback looks like output from another test's local server, not from this patch.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether “commits nothing” includes schema changes. An exit 2 or 3 advances an unbound v4 store to v5 and changes the file bytes while preserving statement rows and leaving the binding empty (`brief.md:20`, `src/autobook/cli.py:407`, `src/autobook/staging.py:602`, `review-migration.log:1`).
- [ ] T5 Judgment — Confirm the merged and closed/rejected PR search for `staging.py`, `config.py` and `cli.py` covers earlier attempts at store binding. The brief records a path-based search and identifies merged candidates, while the review checkout contains a single synthetic base commit and no remote history (`brief.md:33`).
- [ ] Validation — fitness-to-purpose — Confirm that first-`propose` binding is acceptable until UUID binding lands in #38. A legacy store may already contain mixed-ledger rows, and moving an owned file leaves its pending work at the old binding (`docs/design/architecture/05-building-block-view.md:2194`).
- [ ] `src/autobook/staging.py:1243`, reached from `src/autobook/cli.py:442`: **`propose` ends in a raw traceback (exit 1) when the owned path cannot be encoded in the file-system encoding.** Before the patch the same call succeeded.
- [ ] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FLAKY — first run fail, confirm re-run pass (attempts: fail → pass); recorded pass (both runs in gate-logs/C4-ci.log). Confirm the red sample was environmental, not the patch — nox > * docs: success, took a second
- [ ] **"Compare resolved paths" decides the symlink question that the brief puts out of scope.** The Scope line says "Compare resolved paths", and also excludes "what to do when the owned path is itself a symbolic link … (#110)". A plain `Path.resolve()` follows a final symlink, so it does decide: a link and its target count as one ledger, and retargeting the link causes a refusal. `config.load` leaves `owned` as `base / value` (`src/autobook/config.py:144`), and `propose` does not reject a linked owned file, so this case reaches the guard. The reader already has a different convention: resolve the parent and keep the name (`src/autobook/book/reader.py:723`), which still meets every spelling in criterion (6). The brief should name one rule. Parent-resolved plus name is the one that leaves the final link alone.
- [ ] **Exit 1 is missing from the binding rule.** Criterion (8) says exit 2 or 3 leaves the store unbound, and Scope says "the first `propose`" binds it. Neither says what happens when `propose` exits 1. That path commits inside the same transaction and records rejected files as `statements` rows (`status IN ('admitted','rejected')`, `staging.py` `_SCHEMA_1`; `cli.py:439-460`). If only admissions bind, ledger A's rejection rows stay in an unbound store that ledger B can then claim. The brief should say that any committed `propose`, including an all-rejected one, binds, and add that case to the test.
- [ ] **The required refusal text gives wrong advice for a moved ledger.** Criterion (2) requires "belongs to another owned file and … each ledger needs its own `XDG_DATA_HOME`". Under *Limits to document*, a moved or renamed owned file is refused too. A user who follows the message then starts an empty store and leaves the pending rows and decisions behind, although "pointing the configuration back at the old path works". The message should also cover the moved case, still without printing a path. It should also say the new `XDG_DATA_HOME` must be absolute: a relative value is silently ignored (`staging.py:420-424`), which leads back to the same shared store and the same refusal.
- [ ] **A path that is not UTF-8 is not handled.** The record stores a resolved filesystem path, and a parent directory with non-UTF-8 bytes comes back from `resolve()` with lone surrogates. Binding that as SQLite text raises `UnicodeEncodeError`. `_propose` does not catch it (`cli.py:412-421` handles only config, store, refusal, gate and `sqlite3.Error`), so it is not the clean exit 2 the module promises. The module already guards this for producer strings (`_utf8`, `cli.py:310-311`, `327-334`). The brief should say to store the path as bytes (`os.fsencode`), or to refuse such a path without echoing it.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — `src/autobook/staging.py:1243`, reached from `src/autobook/cli.py:442`: **`propose` ends in a raw traceback (exit 1) when the owned path cannot be encoded in the file-system encoding.** Before the patch the same call succeeded.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-22

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 4 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
