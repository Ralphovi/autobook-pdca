# Result — issue 238 / reader-existing-bookmarks

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: This is a missing function, not a broken one. Under 0005 §8.2 (`0005:1431-1433`), a `match_existing` candidate must be "dated after the source account's **bookmark** in that currency … An entry on or before the bookmark is evidenced already and is never a new candidate." On `main`, version 2 of the `existing` contract has no bookmarks:
  - `ExistingContract` has the sections `root_names, files, errors, ids, candidates, screen, settlement` (`src/autobook/contracts.py:589-600`, `:964-972`);
  - `Reading.existing` builds only those (`src/autobook/book/reader.py:222-275`);
  - no code in `src/` reads a `custom "autobook-reconciled"` directive.

  Today nothing goes wrong, because only the writer (#38, still open) will ever create a bookmark. Once a bookmark exists, #36 built on this contract would offer an entry that is already reconciled as a new candidate. Beancount checks nothing about the account in a `custom` directive: not that it exists, not that it is open, not that it allows the currency. B0 proved this (`tests/ledger/test_custom_bookmark.py:1-17`), so the reader has to validate each directive itself (`0005:2855-2866`).
- Success criterion: A new test module builds synthetic ledgers in `tmp_path`. Through the public API only (`reader.read(main, source_accounts).existing(request)`, then `serialise_existing`/`parse_existing`), it shows each of these:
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
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: One logical change: an additive `bookmarks` section of the `existing` contract, with a version bump from 2 to 3.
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

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took 2 seconds
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (93 of 93 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/book/reader.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #238 adds validated per-account, per-currency reconciliation bookmarks to version 3 of the reader’s `existing` contract.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal §11.3 gives an observable rule for choosing the latest valid reconciliation date and falling back when it is disputed. [docs/design/proposals/draft/0005-beancount-ledger.md:2875](target/docs/design/proposals/draft/0005-beancount-ledger.md#L2875) |
| C2 Reproduction (red pre-fix) | PASS | Stashing the production patch yielded 93 assertion or test-body failures with zero collection errors. The pre-fix reader omitted bookmarks and its parser accepted the hand-built v2 document. `tests/ledger/test_existing_bookmarks.py:145`, `tests/ledger/test_existing_bookmarks.py:593`, `gate-logs/C4-verify.log:5102`. |
| C3 Change | PASS | Consumers get the versioned bookmark data and rejected-directive diagnostics while existing requests retain their search windows. `src/autobook/book/reader.py:253`, `src/autobook/contracts.py:114`, `tests/ledger/test_existing_bookmarks.py:539`. |
| C4 Verification (red→green) | PASS | Restoring the patch passed 260 selected tests, including all 93 new cases. Frozen evidence records the full nox pass on retry and 3,301 tests collected in the test image. `gate-logs/C4-verify.log:13`, `gate-logs/C4-ci.log:295`, `gate-logs/C4-ci.log:325`, `gate-logs/C4-testenv-collect.log:41`. |
| C5 Causal adequacy | PASS | The previously missing validation now keeps malformed directives and every member of an active tie from advancing the reconciliation cutoff, retaining a usable older date where one exists. `src/autobook/book/reader.py:1193`, `src/autobook/book/reader.py:1203`, `tests/ledger/test_existing_bookmarks.py:467`. |
| T1 Structure | PASS | The ledger reader remains responsible for interpreting Beancount directives, and the wire contract independently validates the bookmark records callers receive. The import-boundary test passed locally. `src/autobook/book/reader.py:1228`, `src/autobook/contracts.py:1265`. |
| T2 Shape | PASS | The v3 fields and one-record-per-account-and-currency rule give callers an unambiguous cutoff. The local diff and frozen touch gate both confirm the corresponding threat-model update. `src/autobook/contracts.py:689`, `docs/design/architecture/05-building-block-view.md:171`, `.oss-scanner/threat_model.md:613`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | PASS | Bookmark selection uses the existing clean load. Both balances are validated in the directive currency and converted to signed cents with exact integer arithmetic. `src/autobook/book/reader.py:267`, `src/autobook/book/reader.py:884`, `src/autobook/book/reader.py:1308`. |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs again at publish. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | NEEDS-HUMAN | Confirm closed or rejected work by affected path before accepting the scope — the brief records a source-history search and a keyword PR search, and the one-commit target cannot corroborate the historical disposition. `brief.md:110`, `src/autobook/book/reader.py:1179`, `src/autobook/contracts.py:661`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the v3 reader contract is sufficient for the #36 handoff — the pipeline will use these dates to exclude already reconciled entries, and #38 will supply the bookmarks. `docs/design/proposals/draft/0005-beancount-ledger.md:2875`, `docs/design/architecture/05-building-block-view.md:202`. |

Local nox passed spelling and docs. Its full rerun stopped at unavailable offline dependencies, and the local Docker socket denied access. The frozen nox retry records success for every session after a package download failed on the first attempt. The frozen test-image log records a successful build and collection. `gate-logs/C4-ci.log:44`, `gate-logs/C4-ci.log:325`, `gate-logs/C4-testenv-collect.log:10`.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 238 / reader-existing-bookmarks

**Result: attempted to refute the evidence, the fix and the gate verdicts; could not.** No finding needs a human decision or another Do round. The notes below are optional.

## Evidence

- **Red→green reproduced.** On Python 3.14.4 with Beancount 3.2.3, the three `existing` modules pass at the target (241 tests). `tests/ledger/test_existing_bookmarks.py` alone, on the pre-fix `HEAD` source, fails 93 of 93. The tests go through `reader.read(...).existing(...)` and then parse/serialise (`tests/ledger/test_existing_bookmarks.py:80-104`), so they exercise the production path.
- **The red leg on its own is weak.** In `gate-logs/C4-verify.log` nearly every failure is a missing attribute or key, which the brief accepts for a missing function. It does not show that the tests can tell a wrong implementation from a right one, so I mutated the bookmark block (`src/autobook/book/reader.py:1179-1318`): 15 of 19 mutants were killed. Those include both open/close boundaries, date order, tie fallback, set identity, sign, currency, and smallest `(file, line)`. The four survivors are covered under *Notes*.
- **C4-ci `flaky: true` is not a code flake.** The first attempt failed in the `types` session, on a broken pip download (`IncompleteRead`, `gate-logs/C4-ci.log:44`). The second attempt passed in full (3289 tests). I did not re-run the full gate myself.

## Attempts to break the fix (`src/autobook/book/reader.py:1229-1318`)

- **Handled correctly:** negative zero, arithmetic amounts (`100.00/4 EUR`), thousands separators, trailing zeros (`1.2300`), a tab between identities, a ledger-balance key with no value, a tie with only an invalid earlier directive, and a directive with several faults.
- **Oversized amounts (4,000 to 5,000 digits):** Beancount rejects them as load errors, so they never reach `_whole_cents`.

## Notes (optional, none blocks)

- `docs/design/architecture/05-building-block-view.md:199-200` promises that a directive with several faults gets the **first** listed reason. The code does this, but no test holds it: with the account check and the bank-balance check swapped (`src/autobook/book/reader.py:1242`), all 93 tests still pass. A case such as `2026-07-05 … Aktiva:Bank:Girokonto 1.234 USD` would pin it.
- Two more documented rules have no test. Changing `split(" ")` to `split()` at `src/autobook/book/reader.py:1302`, which would accept tab-separated identities, survives. So does dropping "a directive without a file sorts last" at `src/autobook/book/reader.py:1225`. The fourth survivor, removing the second `isinstance(..., Amount)` guard, only matters for values a plugin mistypes.
- The contract row at `docs/design/architecture/05-building-block-view.md:243` says `existing` carries "every `autobook-reconciled` directive that does not count". Lines 200-201 of the same file say a tie older than the bookmark is not listed. The detailed text matches the code, the brief's criterion 3 and 0005 §11.3 ("latest date"); the row is just looser.
- If one directive repeats `autobook-statement` with two different checksums, Beancount loads it without an error and the reader sees only the last (observed). The bookmark then counts. The reader cannot detect this from the loaded entries, so it is a Beancount limit and not a defect in this patch.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches: none directly.** The new code reads only `custom "autobook-reconciled"` directives from the user's ledger. The threat model trusts the ledger once the load guards have passed. The nearest untrusted surface is item 4, the ledger's other writers and plugins: a hand edit, a bad save, or a directive a plugin adds. No memo, OFX field, FITID, paperless value, model output or rule pack reaches the changed lines.

**No finding.** I reviewed the item 4 case because a wrong bookmark would later remove match candidates and could lead to a double booking (High on the threat model's scale). Nothing in `src/` uses the bookmarks yet.

What I checked (`src/autobook/book/reader.py`, `src/autobook/contracts.py`). "Run" means executed with synthetic ledgers against Beancount 3.2 or later; "read" means by source inspection only.

- **A malformed directive counting as valid** (`reader.py:1285-1319`), run: a newline inside the checksum string or between two in-transit IDs is refused, and so is a balance that is not whole cents after Beancount's arithmetic (`(1/3)*3 EUR`). Each is listed with its reason. The checks use `fullmatch`, so a trailing newline does not pass.
- **Fallback direction** (`reader.py:1179-1209`), read, plus the bundle's tests: an invalid or tied directive falls back to an older bookmark or to none, so more is checked, never less. Every directive that does not count is listed, except a tie older than the bookmark, which chapter 5 documents as superseded.
- **A bookmark that is well formed but wrong**, run: one dated 2206, and one whose two balances differ with no in-transit identity, are both accepted. This is the design, not a defect: proposal 0005 §11.3 says a bookmark moved forward by hand "is believed", and the balance check on every run reports a disagreement. That check is out of this brief's scope and belongs with the code that first uses the bookmarks.
- **Money**, read and run: balances go from `Decimal` to signed integer cents by integer arithmetic, with no float and no context rounding. Both amounts must be in the directive's currency. A 100-digit amount survives the wire round trip.
- **Crash or resource exhaustion**, run: a 5,000-digit amount is a load error, so no contract is built. 3,000 different directives on one date are all listed as ties without trouble. Read only: an extreme exponent could make `_whole_cents` (`reader.py:884`) build a very large integer. That needs a plugin the user's main file names, which is trusted configuration, and the helper is not new in this diff.
- **Privacy**, read: an invalid entry carries only file, line and a fixed reason string, never the directive's own text. Nothing here is logged, sent to a model adapter or emitted by the CLI. Fixtures are synthetic.
- **Writes, imports and programs**, read: the diff adds no ledger write, subprocess or network call, and `beancount` stays inside the ledger package.
- **Test coverage**: `tests/ledger/test_existing_bookmarks.py` covers the hostile path as well as the friendly one: malformed values and metadata, account and date faults, ties, a directive added by a plugin, and refused wire documents. I ran it: 93 passed. C4-verify records 93 of 93 failing without the fix.
- **Flaky C4-ci**: the first attempt failed because a `pip` download was cut off in the `types` session, not because of this patch.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm closed or rejected work by affected path before accepting the scope — the brief records a source-history search and a keyword PR search, and the one-commit target cannot corroborate the historical disposition. `brief.md:110`, `src/autobook/book/reader.py:1179`, `src/autobook/contracts.py:661`.
- [x] Validation — fitness-to-purpose — Decide whether the v3 reader contract is sufficient for the #36 handoff — the pipeline will use these dates to exclude already reconciled entries, and #38 will supply the bookmarks. `docs/design/proposals/draft/0005-beancount-ledger.md:2875`, `docs/design/architecture/05-building-block-view.md:202`.
- [x] C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs) FLAKY — first run fail, confirm re-run pass (attempts: fail → pass); recorded pass (both runs in gate-logs/C4-ci.log). Confirm the red sample was environmental, not the patch — nox > * docs: success, took 2 seconds
- [x] Scope creep against the issue text. The issue's validity list covers "account is a configured statement account, open on that date", currency allowed, whole cents, and metadata present and well formed. The brief adds two checks the issue never asked for: an `autobook-in-transit` identity format check (AB-ID or 64-hex hash) and a bank/ledger balance "different currency from the directive" check. §11.3 (`0005:2848-2866`) says only "present and well formed". The AB-ID or content-hash rule comes from the brief's own reading of `0005:2848-2853`. If the planner's reading is stricter than the writer's output in #38, valid bookmarks will be rejected. A rejected bookmark means more is checked, which is safe but noisy. Ask the planner to confirm that this identity grammar matches §8.2's "canonical identity" and not just the two regexes.
- [x] The close-date rule is asserted without proof. The brief says an account is open "through its `close` date inclusive, because Beancount sorts a same-day `close` after the transactions". The issue says only "open on that date". The criterion tests "after its close", but nothing requires a test for a directive dated exactly on the `close` date, or exactly on the `open` date. These boundary cases are where an off-by-one would hide. Add them to criterion 2, or the inclusive reading is unverified.
- [x] Criterion 3 leaves the tie semantics open. "Two *different* valid directives on the latest date are both reported invalid, and the account falls back to the previous valid date." The brief does not say what "identical" means. Is it identical in all fields, or only in amounts? It also does not say whether the two copies are listed in the invalid list. Do the two identical directives each have their own file and line, and how are they reported? The brief also does not say what happens when the tie is among three directives with mixed duplicates. A tester cannot write an unambiguous assertion from this.
- [x] The scope bundles a doc edit and test edits into a "one logical change". The ch.5 doc update (`05-building-block-view.md:120`, `:208`) and the "version-number edits" in the existing tests are legitimate consequences of the version bump. But "`parse_existing` refuses a version-2 document" and "only the version-number edits the bump forces" are loosely worded. If a hard-coded `2` appears in other places (fixtures, docs under `sources/`, CLI output), the "touches no other caller" claim in the Difficulty line is unverified. Ask the planner to grep for `EXISTING_VERSION` and literal `version: 2` uses before committing to that claim.
- [x] The reader-side "contract built only from a load with no errors" invariant interacts with invalid directives. The brief says an invalid directive is reported in the contract's invalid list, but the contract exists only when the load has no errors (`contracts.py:605-607`). It does not say whether a malformed `custom` directive that Beancount itself rejects, such as a bad amount token, counts as a load error that suppresses the whole contract or as a reportable invalid directive. The criterion's "malformed" cases should name which are Beancount-level errors and which are reader-level. Otherwise the test author may write fixtures that fail the load instead of reaching the validator.
- [x] The falsifiability story is fragile for criterion 5. Parsing a "version-2 document" in the test needs a hand-built v2 payload. The red leg is then "fails on the missing attribute or on the version check", which are different failures. The brief should state that each test must fail on the red leg for the right reason, not by AttributeError at the first line. One shared fixture hitting the missing attribute would make all six criteria "red" without proving any of them.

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
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- File an issue: on Python 3.11, `tests/ledger/test_export.py::test_with_standard_error_closed_what_a_plugin_writes_stays_off_standard_output[exported]` fails, also without this patch (per build-notes.md); passes on 3.14.
