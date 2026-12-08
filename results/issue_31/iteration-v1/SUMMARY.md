# Result — issue 31 / staging-dedup-and-overlap

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: This is missing functionality, left fail-closed by #30 (decision D1, taken at Plan with the human on 2026-12-06), now built as its split children #160 and #161. After them, admission **rejects** two things:
  - every statement that shares a covered day with an admitted statement of its source ("overlaps an admitted statement");
  - every line whose bank-supplied ID is already staged ("bank ID already staged").
  The staging store holds only the four tables #30 writes, at schema version 1 (`PRAGMA user_version = 1`, `src/autobook/staging.py`). A re-export of a statement already admitted (a new checksum, the same lines) can never be admitted, and neither can a statement that overlaps the previous one by a few days, as most bank exports do.

  Proposal 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`) specifies what is missing:
  - §5 *Dedup* (`:739-761`): bank-supplied IDs reuse the staged proposal when date, amount and currency agree, a different memo is recorded and is not a conflict, and a differing fact rejects with "conflicting line for a known bank ID". Synthesised IDs take `(checksum, ordinal)`, and the count-aware overlap rule on `(post_date, amount, currency, name, raw_memo)` decides repeats.
  - The both-ways overlap rule on covered days (`:486-503`, `:679-689`) and *Overlap is judged per currency* (`:763-776`): a carried currency is matched both ways, and an observed-only currency fails closed.
  - The memo-format reason of §4.6 rule 7 (`:389-400`).
  - *Membership* (`:795-799`): a reused line belongs to every statement it appears in (`statement_lines`).
  - The balance check counts each overlapped line once, "as the overlap rule matched it" (`:516-520`).
  - The full §11 schema (`:2287-2445`).
  - `out_of_scope` excluded from the queue and the metrics (issue body; 0005 §8).
- Success criterion: A new module `tests/test_staging.py` passes with the patch applied and fails with the production change reverted. It uses the synthetic OFX builder, ledger and `config.toml` fixtures that #30 added under `tests/fixtures/synthetic/` and `tmp_path`, drives admission through `autobook.cli.main(["propose", …])`, and inspects the store with `sqlite3`. It asserts:
  1. **The issue's own two cases.**
     - **Same statement twice.** A second export of an admitted statement has a different checksum (another `DTSERVER`) and the same lines. It is admitted, and staging still holds **one** `proposals` row set: no new `proposals` row, every line of both statements in `statement_lines`, pointing at the one proposal.
     - **One changed line.** An overlapping statement with one line changed in the overlap (amount, date, name or memo) is **rejected** with exactly "overlap with an admitted statement is incomplete" (0005 `:498-503`), stages nothing and exits 7.
  2. **The match is count-aware, both ways, and per currency (synthesised IDs).**
     - Two identical lines on one overlapped day match two staged rows, and three do not. A missing line or an extra line in the overlap rejects.
     - The same number in another currency is a different line.
     - Separate EUR and GBP statements for one month, each carrying its own currency, are both admitted.
     - A line in a currency the incoming statement only **observes** (via a line `CURRENCY` override, not `CURDEF` or a dated balance) must be contained in a covering statement that carries that currency. Where both statements only observe it, any such line rejects the incoming statement. Both arrival orders are tested.
  3. **Bank-supplied IDs.**
     - A later statement repeating a staged bank ID, with the same date, amount and currency, reuses the proposal (no new row; membership recorded), and a different memo is stored but is no conflict.
     - A differing date, amount or currency rejects the whole statement ("conflicting line for a known bank ID").
     - #30's "bank ID already staged" reason is gone.
  4. **Memo format.** Two statements overlap, and their lines match on `(post_date, amount, currency)` but not on `name` and `raw_memo`. Their producer strings carry memo-format versions N ≠ M. The newer statement is rejected with "memo format changed from N to M". Without a producer string the same pair is rejected as an ordinary unresolved overlap ("overlap with an admitted statement is incomplete"). **Original checksum first** (0005 `:396`, `:425-429`): the same pair, where the newer file also comes with the original checksum already recorded for the admitted statement (same source and `CURDEF`), is rejected "already admitted from the same original statement" — #160's reason — and not "memo format changed".
  5. **Balance check with overlap.** A statement overlapping its predecessor by some days, its lines matching both ways, is admitted with `balance_check = passed`. The interval's sum counts each overlapped line once. The same pair with one overlapped line dropped from the newer file is rejected: the overlap rule, not the sum, catches it.
  6. **Schema.**
     - A fresh store is created at schema version 2 at #160's location (D5 of #30: `$XDG_DATA_HOME/autobook/staging.sqlite3`, unchanged here) with every §11 table and column: `statements`, `proposals` (with `proposal_id`, `disposition`, `queue_reason`, `proposed_splits`, `approved_splits`, `matched_entry`, `match_source`, `revision`, `released_entry`, `status` with `skipped` and `unverified`, `applied_entry`, `applied_hash`, `batch`), `correction_holds` (§11's minimal shape), `clearing_accounts`, `transfers_pending`, `statement_lines`, `reviews`, `operations` and `preimages`.
     - `proposals` has the primary key `(source_account, line_key)` (0005 §11, `:2355`), checked with `PRAGMA table_info`/`index_list`: a second insert of the same pair fails at the storage level, so "each line staged once" does not rest on code alone.
     - A version-1 store that #30 wrote, holding admitted statements, is upgraded in place to version 2 with every row kept. An unknown version is refused (exit 2).
     - `autobook.staging.pending_queue(store)` (the pending review queue) never returns a row whose `disposition` is `out_of_scope`, and `autobook.staging.status_counts(store)` (per-status counts of `proposals`) excludes such rows. Nothing in this patch writes `out_of_scope` (classification is out of scope), so the test seeds such a row by a direct SQL `INSERT` into `proposals` beside ordinary pending rows. The coverage and drift metrics 0005 §8 (`:140`) also excludes them from do not exist yet; ch.5 *Staging store* records the exclusion as binding on whichever bundle builds them.
  7. Every test of #30 (`tests/test_ofx.py`, `tests/test_admission.py` from #160, `tests/test_balance_chain.py` from #161) still passes, except tests that asserted D1's two fail-closed reasons — #160's parametrised D1 cases and #161's in-call retry case (criterion 2 there), whose file A is rejected "overlaps an admitted statement" under D1. Those are rewritten to the real rule in this patch, and the PR body lists each one.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: In `src/autobook/pipeline/admission.py`, replace #30's two fail-closed reasons with §5's dedup, both-ways overlap, per-currency, memo-format and membership rules (criteria 1–5). Make the balance chain count each overlapped line once.
  - **Store.** In `src/autobook/staging.py`, bring the schema to all of §11 at version 2. Upgrade a version-1 store in place, additive only, with no row dropped. Expose the pending-queue and count queries that exclude `out_of_scope`. The new tables (`reviews`, `operations`, `preimages`, `clearing_accounts`, `transfers_pending`) are created empty and get no behaviour here.
  - **Producer-string syntax (confirmed by the human at Plan, 2026-12-06).** The memo-format version is the producer string's **last space-separated token**, when that token is a non-negative integer. A producer string of any other shape has an unknown version, and such a statement fails as an ordinary unresolved overlap (0005 `:399-400`). Record the syntax in 0005 §4.1 and ch.5 *Statement source*. 0005 `:222` names the parts the producer string carries without fixing their order; the driver (a separate project, same maintainer) must emit the version last. The PR body states this as a driver-contract requirement for the driver's side to follow, as #158 did for the original checksum.
  - **Docs, same PR:**
    - ch.5 *Admission and dedup* (`docs/design/architecture/05-building-block-view.md:207-291`) and *Staging store* (`:1000-1096`) as built, without D1;
    - 0005 §4.1 (the producer syntax);
    - `.oss-scanner/threat_model.md`'s admission bullet, if its wording changes.
  / out of scope:
  - the PostgreSQL URI. It needs a new runtime dependency through `nox -s licences` (ADR-0007), and the store identity and host check that 0005 §11 ties to `init` (#38). It is recorded in ch.5 as not yet built.
  - The store UUID, the state directory and the writer lock (#38).
  - Behaviour on `reviews`, `operations`, `preimages`, `clearing_accounts` and `transfers_pending` (their steps).
  - Normalisation and classification of staged rows.
  - Correction records and hold clearing (D3).
  - S2 investment-record comparison.
  - Any real data.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (75 of 428 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/admission.py src/autobook/staging.py
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #31, which adds count-aware statement deduplication and overlap admission, preserves balance-chain accuracy, and upgrades staging to SQLite schema v2.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable boundary between re-exports that must reuse proposals and contradictions that must reject whole, including currency ownership, original-checksum precedence, and v1 row preservation (`brief.md:22–47`, `docs/design/proposals/draft/0005-beancount-ledger.md:756–791`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed and the new tests retained, 75 of 428 tests failed without collection errors. The same-lines export hit the old blanket overlap refusal (`tests/test_staging.py:175`, `gate-logs/C4-verify.log:2137`). |
| C3 Change | PASS | Dedup, overlap-aware balances, and the additive schema are in the approved admission-and-staging scope. The patch adds no ledger writer, classifier behavior, or runtime dependency (`src/autobook/pipeline/admission.py:746–761`, `src/autobook/staging.py:119–190`). |
| C4 Verification (red→green) | PASS | Restoring the patch took the asserted suite from 75 failing to 428 passing locally. Frozen evidence also shows the pinned CI checks passing and 1,539 tests collecting in the book image (`gate-logs/C4-verify.log:17–18`, `gate-logs/C4-ci.log:115–123`, `gate-logs/C4-testenv-collect.log:41–42`). The additional acceptance-case failure is recorded in C5. |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the observed-only overlap fail closed when no statement carries the override currency on that day — two synthetic EUR exports covering 1–31 March were both admitted in either order even though only one listed a USD override, and one order staged an unsupported USD proposal (`brief.md:30`, `src/autobook/pipeline/admission.py:1073–1081`, `tests/test_staging.py:340–359`). |
| T1 Structure | PASS | The proposal and statement membership remain separate records under the existing admission transaction, so a supported re-export adds traceability without a second proposal (`src/autobook/pipeline/admission.py:347–364`, `src/autobook/staging.py:560–592`). |
| T2 Shape | PASS | The patch updates the threat model for the admission and persistence surfaces, including reused membership, private permissions, and the memo-format diagnostic boundary. The local path check and frozen touch gate agree (`.oss-scanner/threat_model.md:87–103`, `.oss-scanner/threat_model.md:161–168`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Successful and failed v1 upgrades were exercised in SQLite, and the fixture schema matches the folded base. Tests preserve old rows and the inode, verify DDL rollback, and confirm the overlap is counted once in exact cents (`tests/test_staging.py:557`, `tests/test_staging.py:768–801`). |
| T4 Contribution | N/A | The contribution artifacts are absent by design at Check. The gate recorded a deferral and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed/rejected prior art by affected path — the brief records the staging lookup and design antecedents, but searching each changed path in the supplied target found only the single folded-base commit and no remote or PR history to establish that the check covered the full patch (`brief.md:79`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether admission is ready for the intended handover after the unsupported-currency case is fixed. Confirm the separate driver emits the agreed trailing version token — only synthetic producer strings were exercised, and a nonconforming handover gets a generic overlap rejection rather than the actionable format-change reason (`docs/design/proposals/draft/0005-beancount-ledger.md:222`, `tests/test_staging.py:485–523`). |

**Independent currency probe.** Using the existing synthetic CLI fixture, submit the two statements from the `one-observes` case separately in both orders. With the EUR-only file first, the second file returned exit 0 with no rejection reason and increased the proposal count from one to two. With the USD-observing file first, the second file again returned exit 0 and gained statement membership. The brief calls for a covering statement that carries USD, but both exports have EUR as `CURDEF` and neither has a USD balance. The current positive test and the corresponding architecture wording encode the exception, so both need to agree with the corrected admission rule (`tests/test_staging.py:340–359`, `docs/design/architecture/05-building-block-view.md:459–464`).

**Host evidence.** The focused rerun used Python 3.13 with Beancount and SQLite. Docs and typos passed locally. The offline nox rerun could not install the pinned toolchain and Docker daemon access was denied. The broader local pytest run passed 1,416 tests, with the one failure and 99 errors confined to Paperless tests denied socket access. The exact nox and book-image results above come from their frozen logs, not from those local attempts.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 31 / staging-dedup-and-overlap

Bottom line: **I tried to refute the fix and could not.** The red→green evidence holds, the tests run through the production path, and every rule-level mutation I made to the overlap, dedup, balance-view and `_missing` logic was caught. One item needs a human decision, a spec-reading call on a corner case. The other bullets are notes and need no action.

## What I tried

- **Red→green reproduced, on the production path.**
  - *Green:* `tests/test_staging.py`, `tests/test_admission.py` and `tests/test_balance_chain.py` all pass on the patched tree: 428 passed. I ran them in a scratch venv because the host has no `beancount`.
  - *Red:* the frozen `gate-logs/C4-verify.log` shows 75 of 428 failing with the production hunks reverted, 64 of them in `tests/test_staging.py`, as ordinary assertions. There were no collection errors.
  - *Production path:* the tests call `autobook.cli.main(["propose", …])` through `test_admission.World` and read the store with `sqlite3`. They are not a re-implementation of the logic.
  - *Hand-copied v1 schema:* the test's `VERSION_1` (`tests/test_staging.py:590`) is a copy of the old schema. I built both it and production's `_SCHEMA_1` and their `sqlite_master` entries match, so the upgrade test starts from the real version 1.
- **Mutation testing** (on copies in the sandbox; `$PDCA_TARGET` was not touched). 12 of 14 mutants were killed. Each of these broke at least one test:
  - the per-key balance view → list (`src/autobook/pipeline/admission.py:584`);
  - `==` → one-way `<=` for a currency both statements carry (`:1056-1080`);
  - each carrier/observer containment branch forced to `True`;
  - the rule for a currency neither statement carries forced to `True` (`:1077`);
  - the `_on` date-window filter removed;
  - the conflicting-bank-ID rejection removed;
  - the `all(... _facts ...)` guard of the memo-format reason removed;
  - the version-inequality test removed;
  - the "first day already covered" skip in `_missing` removed (`:1119`);
  - the `LINE_KEY_STAGED` check on new keys removed.
- **Edge-case probes**, run through `propose`. All behaved correctly:
  - A and its re-export A′ in one call: both admitted, 3 proposals.
  - A statement bridging two admitted months (25 Mar–5 Apr over Mar and Apr): admitted with no new rows.
  - Newer statement first, then the older overlapping one: both admitted, 4 proposals.
  - A sub-range statement inside an admitted month: admitted, and with a wrong balance rejected "does not reconcile".
  - Twin identical lines across three overlapping statements: still 2 proposals.
  - The re-export case leaves `balance_check = not_possible/no_predecessor`. That is correct per 0005 `:503-510`: the anchor must be dated before the period starts. It is not a defect.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/admission.py:1077` — **the rule for a currency neither statement carries draws its line between two readings of the spec.**
  - *What the code does:* it rejects when both statements have a line in the currency *anywhere* and at least one line falls on a shared day. The test case `a-line-of-one-on-the-shared-days` (`tests/test_staging.py:330`) pins this: one statement's USD line on 28 Mar, the other's on 5 Apr, outside the shared days, and the incoming one is rejected.
  - *Why that is questionable:* the tuple includes the date, so those two lines can never be the same line. The rejection follows neither reading:
    - the "on the shared days" rationale, which the `nothing-on-the-shared-days` admit case (`:353`) follows;
    - the literal 0005 §5 wording (`docs/design/proposals/draft/0005-beancount-ledger.md:780`ff., "any observed line in it rejects"), under which `nothing-on-the-shared-days` should also be rejected.
  - *Where it is written down:* the refinement is recorded in ch.5 (`docs/design/architecture/05-building-block-view.md:461`) but not in 0005, which this patch does amend in §4.1.
  - *Risk:* it fails closed, so there is no double-booking risk. It is a spec-ownership call: amend 0005 §5 to match ch.5, or narrow the rule to lines on shared days.
- Note (not NEEDS-HUMAN) — `src/autobook/pipeline/admission.py:989` — the `taken` skip in `_dedup` **survived mutation**: deleting it leaves all 428 tests green.
  - It only matters when one proposal is held under two tuples. That needs `statement_lines.name/raw_memo` overrides, which only bank-ID reuse writes, followed by the source's `ids` turning to `synthesised`.
  - I could not build a reachable case, because the both-ways rule against the statement holding the other memo rejects first. So the branch is defensive and untested, not wrong.
- Note (not NEEDS-HUMAN) — `src/autobook/pipeline/admission.py:1108` — removing `lstrip("0")` also survived. Without it, producer versions `07` vs `7` would read as "memo format changed from 07 to 7" instead of an unresolved overlap. Leading-zero equality is untested. This is trivial and fails closed either way.
- Note (out of scope, not a regression) — `src/autobook/pipeline/admission.py:1035`, `:1056`: if a source's `ids` changes from `synthesised` to `bank` after admissions, every later overlapping statement is rejected "incomplete", because bank IDs never equal `(checksum, ordinal)` keys.
  - #30 already rejected every overlap, so this is no worse than before.
  - 0005 does not design an `ids` change in that direction. A follow-up issue fits better than a fix in this PR.
- **The gate verdict.** `check-gates.json` reports overall `pass`, and I found no claim in it that the evidence fails to support. C4-verify's "red without the fix, green with it" holds. T4 is honestly `deferred` until publish.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review: issue 31, staging-dedup-and-overlap

**Attacker-reachable inputs this diff touches:** OFX file contents (line date, amount, `CURDEF` and line `CURRENCY` overrides, `NAME`, `MEMO`, and `FITID` on bank-supplied and synthesised sources; threat model *Where untrusted input enters* items 1 and 3) and the driver's producer string (item 2). These now decide whether a line reuses a staged proposal, whether an overlap is accepted, the rejection reason, and how the balance chain sums. The staging store's on-disk schema version is not attacker input: the store is a private 0600 file, and code already running as the user is out of scope.

## Findings

No finding at Critical, High or Medium. The patch is advisory-clean against the threat model's *What must hold* list. One Low note follows.

- **Low (informational), `src/autobook/pipeline/admission.py:971-978` together with `:1226-1231`.** The input is a `FITID` written by the converter, and it only matters on a source whose `ids` changed from synthesised to `bank`. Under #30, any staged key on a bank source was rejected with "bank ID already staged". Now a `FITID` that is literally an earlier file's `"<sha256-checksum>:<ordinal>"` key, with the same date, amount and currency, silently reuses that synthesised proposal. The opposite direction (a new synthesised key that is already staged) still rejects with "line key already staged" (`:996-997`). This is not exploitable in practice: the converter would have to emit another file's 64-hex checksum as a FITID, and the reused line must still pass the both-ways key match in `_overlap`. So no line is booked twice. At worst, one line with identical facts is not staged separately. I am recording it, not tagging it. If the builder wants symmetry with the module docstring (`:52-54`, "a `(checksum, ordinal)` key that a source with changed `ids` staged as a bank ID"), they could reject a bank-path hit on a key of the `checksum:ordinal` shape. Synthetic test: admit `20260320,-5.00` on a synthesised source, switch `ids = "bank"`, then hand over a statement whose line on that day has `FITID=<checksum of file 1>:0`.

## What I checked, with no finding

- **Statement admitted whole or not at all, and no line staged from a rejected statement.** `_dedup`, `_overlap` and `_missing` all raise `_Reject` before `store.admit` (`admission.py:355-361`). `Store.admit` inserts `statement_lines` for reused keys and leaves the held proposal untouched (`staging.py:560-592`), inside the single `BEGIN IMMEDIATE` transaction. The `(source_account, line_key)` primary key, already in schema 1 (`staging.py:97`), backs "staged once" at the storage level.
- **Double-booking and lost lines from synthesised-ID collisions.** `_dedup` (`admission.py:979-997`) assigns staged keys greedily per tuple. The counts are then checked per admitted statement, per currency, by `_matched` (`:1046-1072`): equality where both statements carry the currency, containment toward the carrier where only one does, and fail-closed where neither carries it and both have lines in it. A staged line's date always lies inside its statement's coverage (lines before the period or after the cutoff reject), so a reused tuple always falls on a day that `_overlap` judges. I tried by hand two vs. three identical lines, an observed currency carried elsewhere in both arrival orders, and three-statement chains where two exports hold one proposal. Each rejects or stages exactly once. `tests/test_staging.py:217-360` covers these, including the hostile counts, not only the friendly path.
- **Bank IDs.** A known ID with a different date, amount or currency rejects the whole statement (`:971-978`, test `:424`, `:432`). An extra or missing ID on a shared day rejects (`:443`, `:448`). In the periodless chain a staged ID can only fall on an earlier day, so it conflicts (`:1220`, test `:463`). Accepting a bank-ID line in a currency neither statement carries (`:1065-1068`) follows 0005's *Overlap is judged per currency*, which fails closed only for synthesised IDs.
- **Balance check.** `_View` now deduplicates by proposal key (`admission.py:582-590`), and `_chain` runs only after `_overlap` passes. So a line the new export omits on a shared day cannot be supplied by the older export: in the balance currency the new statement carries, the overlap rule forces it to contain the old lines (test `:571`).
- **`_missing` change (`:1112-1124`).** Skipping the check when a carrying admitted statement covers the first day cannot hide a missing predecessor. The new statement's coverage is contiguous from that covered day, so it has no uncovered day before its first newly covered day.
- **Producer string reaching the reason, staging and stderr.** `_memo_format` (`:1095-1104`) keeps only an ASCII `[0-9]+` last token, never converts it to `int` (no digit-limit crash), and puts no memo, name, ID or path in the reason. "Memo format changed" is only a rejection reason and never admits anything. The original-checksum reason is judged first (test `:546`).
- **Schema v1→v2 upgrade (`staging.py:315-340`).** The upgrade is additive and runs in one `BEGIN IMMEDIATE` transaction with a re-read under the lock. A failure rolls back (test `:791`). Unknown versions, and version 0 with existing tables, are refused. Privacy checks (0700/0600, owner) are unchanged.
- **`out_of_scope`.** `pending_queue` and `status_counts` use `disposition IS NOT 'out_of_scope'` (`staging.py:665-688`), which keeps NULL-disposition rows. Test `:816` seeds the row by SQL as the brief requires.
- **Resource use.** The per-line `line_facts` queries and per-statement `_matched` scans are linear in lines × admitted statements of the source, the same order as #30's `staged_lines` load. The neither-carries scan is bounded by the currencies the ledger account's `open` directive declares (trusted config).
- **Privacy.** Raw memos and names now also land in `statement_lines.name/raw_memo` when they differ. That is staging, which is private and holds raw memos by design (0005 §11). Nothing new reaches a log, a model or a fixture, and the fixtures are synthetic (`F-1`, `-5.00`).
- **Gates.** C4-ci passes. C4-verify passes: red without the fix (75 of 428 failed), green with it (`gate-logs/C4-verify.log`). T2 confirms that the threat model's admission and staging bullets were updated in step with the code.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Make the observed-only overlap fail closed when no statement carries the override currency on that day — two synthetic EUR exports covering 1–31 March were both admitted in either order even though only one listed a USD override, and one order staged an unsupported USD proposal (`brief.md:30`, `src/autobook/pipeline/admission.py:1073–1081`, `tests/test_staging.py:340–359`).
- [x] T5 Judgment — Confirm merged and closed/rejected prior art by affected path — the brief records the staging lookup and design antecedents, but searching each changed path in the supplied target found only the single folded-base commit and no remote or PR history to establish that the check covered the full patch (`brief.md:79`).
- [ ] Validation — fitness-to-purpose — Decide whether admission is ready for the intended handover after the unsupported-currency case is fixed. Confirm the separate driver emits the agreed trailing version token — only synthetic producer strings were exercised, and a nonconforming handover gets a generic overlap rejection rather than the actionable format-change reason (`docs/design/proposals/draft/0005-beancount-ledger.md:222`, `tests/test_staging.py:485–523`).
- [ ] `src/autobook/pipeline/admission.py:1077` — **the rule for a currency neither statement carries draws its line between two readings of the spec.**
- [x] **Scope is several logical changes, not one fix.** The issue's own test is two cases. The brief's Scope bundles five separate pieces of work:
- [x] **The prerequisite is not built, and the fixtures the tests rely on don't exist on the target.**
- [x] **Criterion 6's `out_of_scope` assertion has no named API, and the issue's "metrics" is narrowed.**
- [x] **Two criteria have assertions that can't be pinned down.**
- [x] **A design decision is made inside a build bundle.** The producer-string syntax ("last space-separated token … non-negative integer") is a new rule recorded in 0005 §4.1 by this patch. It is confirmed by the human at Plan, but:
- [x] **The issue scope mentions a store location the brief leaves unaccounted.**
- [x] size backstop — this slice is behaving oversized: patch is 101 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Production logic is ~40 KB (admission.py + staging.py), well under the 150 KB threshold — the size backstop and the "split the scope" finding are waived; no re-plan. Fix C5: an observed-only currency line (line CURRENCY override) in an overlap must be contained in a covering statement that CARRIES that currency (CURDEF or dated balance); if no overlapping statement carries it, fail closed. Fix admission.py:1073-1081; turn the `one-observes` case in tests/test_staging.py:340-359 into a rejection in both arrival orders (and assert no USD proposal is staged); correct ch.5 wording at 05-building-block-view.md:459-464 to match. Adversary #4 (admission.py:1077), decided: follow the literal 0005 §5 rule — where neither statement carries the currency (synthesised IDs), ANY line in that currency within the overlapping statements rejects the incoming one; `nothing-on-the-shared-days` becomes a rejection too. Do not amend 0005 §5; align ch.5 (:461) to it. Keep everything else (dedup, bank IDs, memo format, balance once-counting, schema v2) as built — reviewers found no other defect.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
