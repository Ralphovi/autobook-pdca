# Brief — issue 177 / bind-staging-store-to-owned-file

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file. Field labels are parsed by
> the driver — keep the `- **Label:** value` shape. All line numbers are `origin/main`
> 272265e; re-resolve them by symbol name if the base moved.
>
> The issue allows either `autobook init` or an interim guard. This brief takes the
> **interim guard**: `init` writes the owned file and belongs to the ledger writer (#38).

- **Slug:** bind-staging-store-to-owned-file
- **Defect:** There is one staging store per user (`staging.default_path`, `src/autobook/staging.py:420-424`), whatever ledger the configuration names. Two configurations with different owned files therefore share it. (1) `propose` opens it at `src/autobook/cli.py:407`. A statement admitted for ledger A is reported `skipped` for ledger B with exit 0, so B never gets its lines and nothing says so. (2) `decide` (`cli.py:513-567`) has the same fault in the other direction: with B's configuration it records decisions on A's rows, after validating the accounts against B's chart. Both were reproduced at Plan on 272265e: `a 0 'file 1: admitted'`, then `b 0 'file 1: skipped'`; and `decide --config b` on A's review exits 0 and leaves A's row `approved`.
- **Success criterion:** In `tests/test_store_binding.py`, with two configurations whose `[ledger] owned` differ, one `XDG_DATA_HOME` and the same chart:
  - (1) `propose` of a statement with A is admitted. `propose` of the **same** file with B exits 2, prints no result on standard output (`--json` too), and leaves every row of the store as it was. The same holds for a different file with B.
  - (2) The refusal on standard error says that the staging store belongs to another owned file. It names both ways out: for another ledger, set `XDG_DATA_HOME` to a directory of its own, given as an absolute path (a relative value is ignored, `src/autobook/staging.py:420-424`, and leads back to the same store); for an owned file that was moved or renamed, put it back at its old path, because a new store would leave the pending rows and decisions behind. It contains neither owned path.
  - (3) After the refusal, `propose` with A still works.
  - (4) `decide`, and `decide --check`, with B's configuration on a valid saved review of A's store that holds a decision exit 2, and the store file is byte-identical. The same file with A's configuration is recorded. Bind the store by running `propose` with A first: `World.stage` in `tests/test_decide.py` writes rows directly and leaves the store unbound.
  - (5) With a separate `XDG_DATA_HOME` per ledger, both ledgers admit the statement.
  - (6) One owned file spelled differently is not a mismatch: a relative and an absolute path, a path with `..`, and a path through a symlinked directory. The owned file need not exist. A different `main` with the same `owned` is not a mismatch. An owned path whose directory is not valid UTF-8 (reached by `owned = "link/autobook.beancount"`, where `link` points to a directory with a `\xff` byte in its name) binds and compares like any other, with no traceback.
  - (7) A version 4 store that already holds rows is upgraded with every row kept, is bound by the first `propose`, and then refuses another owned file. `decide` on a store with no binding (version 2 to 4, or a new one) works as today and neither binds nor upgrades it.
  - (8) Every `propose` that commits binds an unbound store, whatever it admitted: exit 0, also when every file is `skipped`, and exit 7, also when every file is rejected, because rejections are rows of that ledger too. Test the all-rejected call: afterwards another owned file is refused with exit 2. A `propose` that ends in exit 2 or 3 commits nothing and leaves an unbound store unbound.
- **Falsifiability:** RED on the host through C4-verify. With the production hunks reverted, (1) gives exit 0 and `skipped`, and (4) gives exit 0 and a recorded decision, as reproduced at Plan. The tests go through `autobook.cli.main` and import no name this change adds, so the module still imports on the red leg. (3) and (5) are guards, green before and after.
- **Invariant to restore:** One staging store serves one owned file: no run reads or records staging for a ledger other than the one the store belongs to, and a mismatch is an error, never a silent skip. Source: proposal 0005 §11.1, "**One store per owned file.** … Every run checks it against the store it opened and refuses (exit 2) a mismatch" (`docs/design/proposals/draft/0005-beancount-ledger.md:2594-2598`). Also ch.7: "The ledger and the staging store belong together" (`docs/design/architecture/07-deployment-view.md:45`). It holds for every command that names a ledger through a configuration, not only for `propose`.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Conflicts with:** 176, 183, 191
- **Ordering note:** The code is disjoint from the other three. All four edit `docs/design/architecture/05-building-block-view.md` in different sections, so they go in different waves. No order is required; this is the batch's only P1, so run it first if an order is chosen. Outside this batch, the planned #36 and #7 also edit `staging.py`, but not the schema.
- **Surfaces:** data
- **Difficulty:** medium
- **Scope:** The store records the owned file it belongs to on the first `propose` that commits, inside that call's one transaction, and `propose` and `decide` refuse a configuration naming another one with exit 2. The record is a schema change: version 5, additive, following the module's upgrade pattern. Compare the directory entry: the parent directory resolved, plus the file name as given, never following a link at the name itself. That is the rule `owned_file_problems` already uses (`src/autobook/book/reader.py:723`), and it meets every spelling in (6). `Path.resolve()` on the whole path would follow a final link. Store the path as bytes (`os.fsencode`): SQLite raises `UnicodeEncodeError` for text with lone surrogates, and `_propose` does not catch that (`src/autobook/cli.py:412-421`). The record is a property of the store, like the UUID 0005 §11.1 has `init` write there. It is not data about a statement, so it does not conflict with "the ledger leads; staging is working state" (0005 §11), and removing completed statements later (#274) must not remove it. Docs: the staging module docstring; ch.5 *As built (#160, #31)* and *Upgrade* (`docs/design/architecture/05-building-block-view.md:2101-2130`), the `propose` section and its exit codes (`:2343-2382`) and the `decide` text; `.oss-scanner/threat_model.md:50-69`. Say there that this is interim until `autobook init` (#38) binds by UUID, and record the limits listed under *Limits to document*. Existing tests that pin version 4 must move to 5, and nothing else in them may change: `tests/test_admission.py` (`[0, 5, 99]`, `test_a_new_store_has_schema_version_4`), `tests/test_staging.py` (`COLUMNS`, `assert_version_4`, `[5, 99]`), `tests/test_rule_staleness.py` (`downgrade`, the version assertion), `tests/test_rules_accept.py` (the downgrade helper and the messages naming the version). At Plan a prototype broke exactly ten tests, all in this list; any other failure is a regression. / out of scope: `autobook init`, the store UUID, anything written to the owned file, the state directory and the writer lock (#38); a store per ledger or any other change of the default path; a command that rebinds a store; `review-file`, `rules accept` and `trial mine`, which read no configuration and so name no owned file; whether an owned path that is itself a symbolic link is allowed, which is an open design question (#110; the comparison rule above does not follow such a link, and no test pins that case); editing proposal 0005.
- **Repro instruction:** Make two directories `a` and `b`, each with the ledger and configuration of `tests/test_admission.py` (`LEDGER`, `SOURCES`, `owned = "autobook.beancount"`). With one `XDG_DATA_HOME`, run `autobook propose --config a/config.toml s.ofx`, then the same with `b/config.toml`. Expected: the second exits 2.
- **External dependencies:** none
- **Test file:** `tests/test_store_binding.py` (new)
- **Citations expected:** Do must cite path:line on the target branch for every change. Peer callsites: the additive schema step, `src/autobook/staging.py:233-245` and `_upgrade` `:568-583` (version 4 now also needs its own condition); a `StoreError` already becomes exit 2 in `propose` (`src/autobook/cli.py:412-419`) and in `decide` (`:537-538`), and its text must hold no path or value (`staging.py:266-267`); the version test a store property uses, `counts_corrections` `:629-633`; the comparison rule, `src/autobook/book/reader.py:723`. Test helpers: `World` and `_environment` in `tests/test_admission.py:176-264`, reused the way `tests/test_staging.py:20-27` does; `World.review`/`decide` in `tests/test_decide.py:153-173`.
- **Prior-art check (triage cycles):** Searched by path (`staging.py`, `config.py`, `cli.py`) over merged and closed PRs: #165, #166, #167, #213, #225, #249 and #251 are merged, and none binds the store. The gap was deferred knowingly at #165. No open PR. #38 (open, milestone 09) plans `init` but its scope does not mention the UUID.
- **Disposition hint:** likely-fix

## Limits to document

- The first `propose` decides which ledger an existing store belongs to. A store that already mixes two ledgers is not detected.
- Moving the owned file changes its path, so the store refuses it until `autobook init` exists. Pointing the configuration back at the old path works.
- Only one direction is checked: one store, two owned files. Two stores used for one owned file, which 0005 §11.1 also wants refused, need the UUID in the owned file (#38).
- An owned path that is itself a symbolic link is known by the link's own path. The link and its target count as two owned files, and pointing the link at another file is not noticed (#110).
- `decide` on a store that no `propose` has bound yet cannot check anything.
- `review-file` lists the rows of whichever store `XDG_DATA_HOME` selects.

## Notes for sign-off (not Do's input)

- **Confirmed by the human at Plan (2026-12-22):** the interim guard, with the first `propose` binding the store and one store per ledger.
- A moved ledger has no supported way to rebind before #38. If that is not acceptable, a rebind command is a separate slice.
- #38 should replace this record with 0005's UUID; its scope does not say so yet.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.

## Iteration 1 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 1): rebuilding for the implementation-level findings — `src/autobook/staging.py:1243`, reached from `src/autobook/cli.py:442`: **`propose` ends in a raw traceback (exit 1) when the owned path cannot be encoded in the file-system encoding.** Before the patch the same call succeeded.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v1/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
