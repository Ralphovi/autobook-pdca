# Brief — issue 238 / reader-existing-bookmarks

> The Plan artifact (docs 02 §PLAN). Do reads ONLY this file. Design: proposal 0005
> §4.4, §8.2 and §11.3 on `main` (`docs/design/proposals/draft/0005-beancount-ledger.md`).
> All line numbers below are on `origin/main` at `12f1bee`.

- **Slug:** reader-existing-bookmarks
- **Defect:** This is a missing function, not a broken one. Under 0005 §8.2 (`0005:1431-1433`), a `match_existing` candidate must be "dated after the source account's **bookmark** in that currency … An entry on or before the bookmark is evidenced already and is never a new candidate." On `main`, version 2 of the `existing` contract has no bookmarks:
  - `ExistingContract` has the sections `root_names, files, errors, ids, candidates, screen, settlement` (`src/autobook/contracts.py:589-600`, `:964-972`);
  - `Reading.existing` builds only those (`src/autobook/book/reader.py:222-275`);
  - no code in `src/` reads a `custom "autobook-reconciled"` directive.

  Today nothing goes wrong, because only the writer (#38, still open) will ever create a bookmark. Once a bookmark exists, #36 built on this contract would offer an entry that is already reconciled as a new candidate. Beancount checks nothing about the account in a `custom` directive: not that it exists, not that it is open, not that it allows the currency. B0 proved this (`tests/ledger/test_custom_bookmark.py:1-17`), so the reader has to validate each directive itself (`0005:2855-2866`).
- **Success criterion:** A new test module builds synthetic ledgers in `tmp_path`. Through the public API only (`reader.read(main, source_accounts).existing(request)`, then `serialise_existing`/`parse_existing`), it shows each of these:
  1. **Newest valid one wins.** An account and currency with several valid `autobook-reconciled` directives has as its bookmark the one with the latest date. The test spreads the directives over the main file and an included file, and checks that `through_date`, bank balance, ledger balance (signed integer cents), in-transit identities, statement checksum, file and line are all as written.
  2. **An invalid directive is reported and ignored.** The account falls back to its previous valid bookmark, or has none if there is no earlier valid one. The test covers one case each for:
     - an account that is not a configured statement account (not in `read`'s `source_accounts`), including an account that has no `open` at all;
     - an account that is not open on the directive's date: dated the day before its `open`, or the day after its `close`. **Boundary cases, both valid:** a directive dated exactly on the `open` date, and one dated exactly on the `close` date. Beancount's `SORT_ORDER` puts `Open` at -2 and `Close` at +2, and a `Custom` sorts at 0, so on a shared date the custom directive falls between the two. That was checked in the target's `.venv` on 2026-12-21;
     - an account whose `open` lists currencies and leaves out the directive's currency;
     - a bank balance or `autobook-ledger-balance` that is not whole cents, or is in a different currency from the directive;
     - `autobook-ledger-balance` or `autobook-statement` missing, or malformed (wrong type, a checksum that is not 64 lowercase hex digits), and a malformed `autobook-in-transit`;
     - directive values that are not exactly an account and an amount.

     Each such directive appears in the contract's invalid list with its file, its line and a reason.

     **Every one of these is a reader-level fault, and the fixture must load cleanly.** Beancount accepts each of them:
     - a `custom` directive's values may be of any type;
     - `1.234 EUR` is a valid amount;
     - a metadata value of the wrong type (a number for `autobook-statement`, a string for `autobook-ledger-balance`) parses;
     - an account with no `open` is not checked in a `custom` directive (B0, `tests/ledger/test_custom_bookmark.py:13-15`).

     So each test asserts that the load reported no errors, meaning the contract was built (`contracts.py:605-607`), before it asserts the invalid entry. No fixture uses a token Beancount itself rejects, such as `1.2.3 EUR` or an unquoted string. That would be a load error, which suppresses the whole contract and is already covered by the existing `errors` handling.
  3. **A tie on the latest date does not count.** 0005 says "two different ones" (`0005:2863-2864`). These rules apply:
     - **Identity.** Two directives for the same account, currency and date are **identical** when all of these are equal: the bank balance, `autobook-ledger-balance`, the set of `autobook-in-transit` identities and `autobook-statement`. File, line and any other metadata are ignored.
     - **The bookmark.** Among the valid directives on an account's and currency's latest date, take the distinct values under that identity. If there is exactly one, it is the bookmark, and its file and line are those of the copy with the smallest `(file, line)`, where the file is compared as the path string the contract records. This is deliberately not Beancount's order: `data.entry_sortkey` is `(date, type order, lineno)` and ignores the file, so it does not settle copies in two files. The identical copies are **not** listed as invalid.
     - **A tie.** If there are two or more distinct values, every directive on that date is listed in the invalid list, each with its own file, line and the reason "tie". Identical copies inside the tie are listed as well. The account then falls back to the newest earlier date that has a valid bookmark of its own, judged by the same rule, or to none.
     - **Tests.** The test covers:
       - two different directives, both listed and the earlier date used;
       - two identical ones, counted once and none listed;
       - three directives on the latest date, A, A′ (identical to A) and B, where all three are listed and the earlier date is used.
  4. **No directive, no bookmark.** An account with no directive has no bookmark. A ledger with none has an empty bookmarks section and an empty invalid list.
  5. **The section survives the wire.** It round-trips through `serialise_existing` → `parse_existing`. The contract version is now 3, and `parse_existing` refuses a version-2 document.
  6. **The request is unchanged.** Every existing test in `tests/ledger/test_existing.py` and `tests/ledger/test_existing_evidence.py` still passes, with only the version-number edits the bump forces. `ExistingRequest` gains no field.

  C4-verify must show this module red with the production hunks reverted and green with them applied, and `nox -s gate` (C4-ci) must pass.
- **Falsifiability:** The test can go red on the host under C4-verify (`engine/scripts/run-verify.sh`, plain pytest, no Docker). With the production hunks reverted, `existing` has no bookmarks section, so every test fails on the missing attribute or on the version check. That gives a genuine red with tests actually run, but only if the module **imports nothing that the patch adds**. Import modules that already exist (`from autobook.book import reader`, `from autobook import contracts`) and reach the new names inside test bodies. A module-level `from autobook.contracts import <NewClass>` cannot import on the red leg, and C4 then reports UNVERIFIABLE. Every leg builds its own ledger, so no other environment is needed.

**Each test fails for its own reason.** For a missing function, the red leg necessarily shows the function's absence. What tells the criteria apart is that each test asserts its own concrete expected values, and a wrong implementation fails it:
- the fallback `through_date`;
- the exact invalid entries, with file, line and reason;
- the tie members;
- the round-tripped fields.

A test that only checks that the section exists does not count. No shared fixture or helper touches the new attribute outside a test body. The version-2 refusal test hand-builds a v2 document and expects `ContractError`. On the red leg, `parse_existing` accepts it, so that test fails on its assertion, not on an `AttributeError`.
- **Invariant to restore:** For every configured statement account and currency, the `existing` contract states exactly the bookmark that 0005 §11.3 defines: the newest **valid** `autobook-reconciled` directive (`0005:2855-2866`). A directive Beancount accepted but the reader cannot vouch for never counts, which errs toward checking more, never less. No directive is silently dropped: each one that does not count is listed with its file, line and reason. Like every other section, the contract is built only from a load with no errors (`contracts.py:605-607`; 0005 §8.2 "Never guess"). The reader reports bookmarks but filters nothing by them. Narrowing each search window to after the bookmark is the pipeline's job (#36), so the reader's candidate search is unchanged.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** The issue's prerequisite, #239 (the `existing` core), is merged (PR #244), and so is #240 (trade evidence and settlement, PR #247). This slice therefore builds on plain `main` in wave 0. It shares no file with #211 (spec docs only), so the two run in parallel. The issue says it must land before #36 ships and before #38 writes the first bookmark. Both are open and outside this batch. That is a constraint on those two, not on this bundle.
- **Surfaces:** data
- **Difficulty:** medium. It changes two production modules (`contracts.py` for the new section, its parse/serialise and the version bump; `reader.py` for collecting and validating directives), makes version-number edits in the existing `existing` tests, and updates the ch.5 contract text. All of it is additive and touches no other caller. That was checked on `main` on 2026-12-21:
- `serialise_existing`/`parse_existing`/`EXISTING_NAME` are used only in `contracts.py`, `tests/ledger/test_existing.py` and `tests/ledger/test_existing_evidence.py`;
- both tests read the version through `contracts.EXISTING_VERSION` (`test_existing.py:961`, `test_existing_evidence.py:358`, `:374`), not as a literal;
- the literal `"version": 2` in `tests/test_contracts.py:53` and `tests/test_linkage.py:639` is the **`coa`** contract and is untouched;
- `autobook export --contract existing` is a usage error (`tests/ledger/test_export.py:929`), so the CLI emits no `existing` document;
- the literal `2` left to change is the docstring example `contracts.py:17` and ch.5 `:120-121`.
- **Scope:** One logical change: an additive `bookmarks` section of the `existing` contract, with a version bump from 2 to 3.
  - The reader collects every `custom "autobook-reconciled"` directive from the one load (any loaded file).
  - It validates each directive per §11.3, against these rules:
    - The account is one of the configured statement accounts passed to `read(main, source_accounts)`. Cash accounts are configured separately and are never statement accounts (`0005:331-332`).
    - The account is open on the directive's date as Beancount judges a transaction that day: from its `open` date through its `close` date inclusive, because Beancount sorts a same-day `close` after the transactions.
    - The `open` allows the currency. An empty currency list means any currency, as in `coa`.
    - Both amounts are whole cents in the directive's currency.
    - `autobook-statement` is a SHA-256 hex digest.
    - `autobook-in-transit`, when present, is canonical identities separated by spaces. Each identity is an `AB-…` ID (`PROPOSAL_ID`, `contracts.py:114`) or a 64-hex content hash (`identity.content_hash`, `src/autobook/book/identity.py:64-66`). The format is defined at `0005:2848-2853`. Its "canonical identities (§8.2)" are defined at `0005:1442-1449`: a hand-written entry's content hash, or the `autobook-id` of an entry Autobook created. Those are exactly the two forms above.
  - For each account and currency, the bookmark is the newest valid directive. A tie between different directives on the latest date counts for neither.
  - The contract carries:
    - per account and currency: `through_date`, the bank balance and the ledger balance as signed integer cents, the in-transit identities, the statement checksum, file and line;
    - a list of the directives that do not count, each with its file, line and reason.
  - In the same PR, update the `existing` description and the contract row in architecture ch.5 (`docs/design/architecture/05-building-block-view.md:120-…` and `:208`) for version 3, as that section requires (`:86-87`).

  **Out of scope:**
  - writing a bookmark (#38, §11.2);
  - how `status` shows the invalid list;
  - the per-run check that the ledger's balance at `through_date` still equals `autobook-ledger-balance` (the "reconciled period changed" report, `0005:2910-2916`);
  - **the ledger's bookmark** (the earliest over all counting accounts, `0005:2918-2930`);
  - the pre-bookmark statement scan (#221);
  - evidence retention (#218, #220);
  - any filtering of candidates, screens or settlement by the bookmark (#36);
  - any change to `ExistingRequest`;
  - the CLI.
- **Repro instruction:** On `main`, write a synthetic ledger:
  1. Start from `tests/ledger/test_custom_bookmark.py:30-45`, but put the bookmark directive in the main file.
  2. Call `reader.read(main, [("Aktiva","Bank","Girokonto")]).existing(<empty request>)`.

  The result has no bookmark information, and nothing reports the directive. Use synthetic data only: no real statement, memo, IBAN, document or correspondent name in any fixture.
- **External dependencies:** `nox` `pytest`
- **Test file:** `tests/ledger/test_existing_bookmarks.py` (new; imports only already-existing modules at module level; see *Falsifiability*)
- **Citations expected:** Do must cite path:line on `main` for every change. The peer to mirror is commit `7865411` ("flag trade evidence and list settlement entries", #240). It added the `settlement` section and bumped `existing` from 1 to 2, and this change has the same shape:
  - the result dataclass (`SettlementResult`, `contracts.py:546-560`);
  - its key tuple and its place in `_EXISTING_KEYS` (`contracts.py:964-993`);
  - its parser (`_parse_settlement_result`, `contracts.py:1131`);
  - its serialiser in `serialise_existing` (`contracts.py:1149`);
  - the version comment (`contracts.py:108-110`);
  - the ch.5 update.

  Reuse the reader's existing helpers instead of re-deriving them:
  - `_whole_cents` for cents (`reader.py:755-767`). It returns the magnitude, so keep the sign separately;
  - the open/close/currencies collection in `_coa` (`reader.py:644-667`);
  - `entry.meta` `filename`/`lineno` as `_meta_file`/`_meta_line` read them (`reader.py:817-827`);
  - `_SHA256` (`contracts.py:130`) and `PROPOSAL_ID` (`contracts.py:114`) for the well-formedness checks.
- **Prior-art check (triage cycles):**
  - **Merged history:** searched by path (`src/autobook/book/reader.py`, `src/autobook/contracts.py`) with `git -C ../autobook log -S'autobook-reconciled' -- src tests`. The only hit is the B0 spike `tests/ledger/test_custom_bookmark.py` (commit `a283be5`, docs/0005). No reader code exists.
  - **PRs:** `gh pr list --state all --search bookmark` finds #216 (the 0005 doc) and #244 (#239's core). #244 deliberately left bookmarks to this issue.
  - **Closed or rejected work:** none found.
- **Disposition hint:** likely-fix

Plan-review response (one pass, 2026-12-21, findings in `plan-advisory-plan-reviewer.md`):
- **Identity grammar and currency (1):** the brief stands. Neither check is the planner's addition:
  - §11.3 says the in-transit list holds "canonical identities (§8.2)", and §8.2 defines them at `0005:1442-1449` as the content hash of a hand-written entry or the `autobook-id` of one Autobook created. Those are exactly `identity.content_hash` (64 lowercase hex) and `PROPOSAL_ID`. Scope now cites `0005:1442-1449`.
  - The currency check is §11.3's own "both amounts are whole cents **in that currency**" (`0005:2861-2862`).
- **Open/close boundaries (2):** fixed. Criterion 2 now requires the boundary cases on the `open` date and on the `close` date (both valid) and the day either side (both invalid). The inclusive reading is checked against Beancount's `SORT_ORDER`.
- **Tie semantics (3):** fixed. Criterion 3 now defines "identical" (all values and the three metadata keys, ignoring position), how copies are reported, which copy supplies file and line, and the three-directive mixed case.
- **Version-number reach (4):** fixed. The grep was run, and the evidence is in *Difficulty*: no other caller, and no other literal existing-version `2` outside `contracts.py:17` and ch.5.
- **Load errors vs reader faults (5):** fixed. Criterion 2 now says that every listed malformation is one Beancount accepts. Each test asserts that the load had no errors, and no fixture uses a token Beancount rejects.
- **Red for the right reason (6):** fixed. *Falsifiability* now requires each test to assert its own concrete values, keeps shared helpers off the new attribute, and makes the v2-refusal test fail on its assertion.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
