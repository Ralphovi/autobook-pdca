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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (77 of 430 failed), green with it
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

Review of issue #31, which replaces blanket rejection of overlapping OFX exports with count-aware deduplication, reconciles each staged line once, and upgrades SQLite staging to schema v2.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines which re-exports must share a proposal and which contradictions must reject the entire statement, including observed-only currencies and both arrival orders (`brief.md:22`, `brief.md:47`, `brief.md:93`). |
| C2 Reproduction (red pre-fix) | PASS | With only production changes stashed, the same-lines re-export was refused under the old overlap rule and 77 of 430 tests failed without collection or setup errors (`tests/test_staging.py:175`, `gate-logs/C4-verify.log:2276`). |
| C3 Change | PASS | The change stays within the approved admission and staging bundle, with an additive store upgrade and no new ledger-writing path or behavior in the new tables (`src/autobook/pipeline/admission.py:748`, `src/autobook/staging.py:315`, `docs/design/architecture/05-building-block-view.md:1333`). |
| C4 Verification (red→green) | PASS | Restoring the patch took the independent run from 77 failures to 430 passes. Frozen logs show the full suite passed on the gate host and 1,541 tests collected in the book image (`gate-logs/C4-verify.log:2278`, `gate-logs/C4-ci.log:109`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Prevent a re-export after an ID-mode change from staging the same payment twice — the CLI admitted both copies of one observed USD line and left two pending proposals (`src/autobook/pipeline/admission.py:1035`, `src/autobook/pipeline/admission.py:1076`, `src/autobook/pipeline/admission.py:1227`). |
| T1 Structure | PASS | Whole-statement admission remains atomic, and a failed schema upgrade rolls back rather than leaving users with a half-upgraded store (`src/autobook/staging.py:521`, `tests/test_staging.py:802`). |
| T2 Shape | PASS | The threat model covers the private store and its transaction boundary, and the changed admission and staging modules add no ledger-library or external-process dependency (`.oss-scanner/threat_model.md:50`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The supplied CLI and SQLite checks exercise integer-cent reconciliation across overlapping exports and confirm out-of-scope rows stay out of both review queries (`tests/test_staging.py:568`, `tests/test_staging.py:590`, `tests/test_staging.py:827`). |
| T4 Contribution | N/A | The contribution artifacts are intentionally absent at Check. The substantive PR-body and tracker audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art covers the affected paths — the brief records a staging-path search, but Git history for all eight paths returned only the synthetic base and there is no remote or closed-PR evidence in the bundle (`brief.md:79`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the fail-closed rules fit the intended statement handovers and that the companion driver will emit the agreed final version token before users rely on the memo-format diagnosis. The CLI tests supply that token directly (`brief.md:62`, `tests/test_staging.py:496`). |

**Reproduced C5 case.** Use the synthetic `Assets:Banked` source with EUR as `CURDEF` and one USD `CURRENCY` override on a line with FITID `F-1`. Set that source to `ids = "synthesised"` and admit the March file. Set it back to `ids = "bank"` and admit a copy with only `DTSERVER` changed. The second call returned admitted and the two statement memberships pointed to different pending proposals for the same payment. The bank-ID exception skips the comparison even though the first admission only established a checksum/ordinal key. The existing stable-mode re-export fixture is at `tests/test_staging.py:453`, and the repository already exercises a source ID-mode change at `tests/test_admission.py:1904`. Add a regression that requires one proposal or whole-file refusal with the original proposal unchanged.

**Gate replay.** Pinned Ruff formatting and lint, mypy, licensing, spelling and docs checks passed independently. The review sandbox denied socket creation for the otherwise unrelated Paperless tests and denied access to the Docker daemon. These are replay limitations, not patch failures. The frozen full-suite output records 1,521 passes, one skip and 15 deselections, and the separate container collection log records 1,541 collected (`gate-logs/C4-ci.log:107`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`). The patch was restored and passed a reverse-apply check against the supplied target.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 31 / staging-dedup-and-overlap

**Verdict:** I could not refute the fix on substance. One fitness-to-purpose point needs a human decision, and there is one low-severity wording nit.

## Re-running the evidence

- **Red→green reproduced.** I set up a scratch venv in the leaf cwd and ran `tests/test_admission.py`, `tests/test_balance_chain.py` and `tests/test_staging.py` against `$PDCA_TARGET` with the patch applied: 430 passed. This matches `gate-logs/C4-verify.log`, where the red leg (production hunks reverted) has 77 of 430 failing.
- **Production path, not a copy.** The tests go through `autobook.cli.main(["propose", …])` and read the store with `sqlite3`. Each red failure is an ordinary assertion, with 0 collection errors.
- **Tests that are green in both legs are guards, not tautologies:**
  - `test_the_original_checksum_is_looked_at_before_the_memo_format`: #160 already gives that reason first, at `src/autobook/pipeline/admission.py:723-729`.
  - `test_an_unknown_version_is_refused`.
- **Rewritten #30 tests were not weakened:**
  - `tests/test_balance_chain.py:242-247` now also asserts membership `(0, 1)` and `passed(JAN, 98500)`.
  - `tests/test_balance_chain.py:363` drops a line so that the overlap rule rejects. The balance-conflict hold assertions it exists for are unchanged.

## Refutation attempts that did not land

- **Dedup reaches past the shared days** (`admission.py:968-988`). `held` collects tuple keys from every admitted part, not only those on the shared days. But the tuple includes the date. A staged line's date lies inside its statement's coverage, because `_lines_inside` rejects lines after the cutoff. So a matching tuple is always on a shared day, and `_matched` checks the counts there. I found no case where dedup reuses a key that the overlap check did not verify.
- **Periodless bank-ID reuse** (`admission.py:1221`). Here `_dedup(…, ())` would quietly reuse a staged ID whose facts agree. That cannot happen: `PERIODLESS_EARLY_LINE` (`:1219`) forces every new line after the previous closing date, so a staged ID always differs in date and therefore conflicts. `test_a_periodless_chain_refuses_a_known_bank_id_on_a_new_day` covers this.
- **`withdraw` leaving dangling membership** (`src/autobook/staging.py:604-610`). It deletes `proposals` by `statement_checksum`, which would strand a reusing statement's `statement_lines`. It is only reached from `_all_or_none` (`admission.py:318`) for a periodless source's first call, and those statements cannot share a line (see the previous point).
- **Balance once-counting** (`admission.py:579-590`). `_View` keys on `line.key` across the carrying parts. A USD line observed in an EUR statement and reused by a USD carrier is counted once, through the carrier.
- **Schema v1→v2** (`staging.py:340-350`). The upgrade is additive DDL in one `BEGIN IMMEDIATE`, and SQLite rolls DDL back. The only caller of `open_store` is `propose` (`src/autobook/cli.py:301`), so no read-only command upgrades the store outside `propose`'s transaction.

## Findings

- NEEDS-HUMAN [human] — **One foreign-currency line blocks every overlapping successor and re-export, even when a carrier holds that line.** The cause is the rule at `src/autobook/pipeline/admission.py:673-677`: where neither statement carries a currency, any line of it anywhere in either statement rejects, judged pair by pair against each admitted statement. Two probes, run in this sandbox through `propose` with the suite's own fixtures:
  1. USD statement `carrying(HELD, …)`, then EUR statement `observing(EURO, SEEN)`. Both are admitted, and the USD statement's proposal *is* the observed line. Then `exported_again(` that EUR statement `)` is rejected: "overlap with an admitted statement is incomplete".
  2. The same EUR March, but with its USD line on 5 March, which is outside the shared days. A USD carrier holds that line. Then an EUR statement for 25 March–30 April with **no USD line at all** is rejected with the same reason.

  The sign-off carry-forward (brief:90) does prescribe "ANY line in that currency within the overlapping statements". But 0005's stated reason (`docs/design/proposals/draft/0005-beancount-ledger.md:788-791`, "since neither can show whether two such lines are one") does not hold here: the third statement *does* show it. Also, 0005's wording "two overlapping statements only observe" does not literally cover case 2, where the successor observes nothing.

  In practice, any account whose monthly export overlaps the previous one (the brief's motivating case, brief:12) and has one card payment in another currency can never admit an overlapping export again. Please confirm this is intended, or narrow the rule, for example by letting a covering carrier settle it.
- **Memo-format reason with mixed versions** (`admission.py:645-647`, low, not gating). `MEMO_FORMAT_CHANGED.format(before[0], version)` names only the first failing statement's version. The probe:
  1. MARCH with producer `p 1`;
  2. its re-export with `p 3`;
  3. REWORDED with `p 2`.

  This gives "memo format changed from 3 to 2". One of the admitted statements was at version 1, and the direction "3 to 2" reads as a downgrade. No test covers more than one failing statement. A possible fix is to give the memo-format reason only when every `before` value is equal, and otherwise fall back to `OVERLAP_INCOMPLETE`. That is cheap, but I would not open a review round for it alone.

## Sandbox disclosure

My pytest runs left gitignored `__pycache__/` directories under `$PDCA_TARGET`, in `src/autobook/**` and `tests/**`. Nothing tracked changed: `git status` shows only the patch's files. The harness disposes of the roots.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 31 / staging-dedup-and-overlap

**Untrusted inputs this diff touches:** OFX file contents (lines' date, amount, currency, NAME, MEMO, and the FITID, both bank-supplied and synthesised; threat model *Where untrusted input enters* items 1 and 3) and the driver's producer string (item 2). They reach dedup, the overlap rule, the balance-chain sum, the memo-format reason and the staging store. The staging-schema upgrade and `pending_queue`/`status_counts` are not on an attacker path: the store is trusted local state, and code already running as the user is out of scope.

## Findings

No finding. I found nothing at any severity on the threat model's scale. Below is what I checked, and why each path holds.

- **A forged or changed line in an overlap cannot be admitted or merged.**
  - `src/autobook/pipeline/admission.py:1059-1083` (`_matched`): currencies both statements carry must match exactly (`==`), counting repeats.
  - Carried against observed is a containment check, in the right direction for each arrival order.
  - A currency neither statement carries fails closed whenever the IDs are synthesised.
  - Every path in `_overlap` that does not return raises `_Reject` (`admission.py:1021-1053`). The memo-format branch only changes the reason. It can never admit.
  - Tests: `tests/test_staging.py:207,232,310,347,439,444,550` cover one changed line, a wrong count, a missing observed line, the neither-carries case in both orders, and bank IDs matched both ways.
- **A new line cannot silently attach to a staged proposal outside the compared days, so a line cannot be lost.**
  - In the synthesised path, `_dedup` (`admission.py:955-999`) reuses a proposal only when the whole tuple matches, date included.
  - `_lines_inside` (`admission.py:927-934`) keeps every admitted line inside its statement's coverage. So a reused proposal's date is always a day both statements cover, and `_matched` compares it there.
  - `taken` stops one proposal from serving two lines. Any leftover key that collides with a staged one still rejects (`LINE_KEY_STAGED`, `admission.py:998`).
- **A bank ID with changed facts cannot be reused.**
  - `admission.py:972-978` rejects the whole statement when a staged ID's date, amount or currency differs (`CONFLICTING_LINE`).
  - A differing name or memo goes only into `statement_lines` (`staging.py:584-592`), through bound parameters.
  - The overlap still matches IDs both ways on shared days, so an extra or missing ID rejects.
  - Tests: `test_staging.py:420,428,444`.
  - In a periodless chain, `PERIODLESS_EARLY_LINE` runs before `_dedup` (`admission.py:1219-1221`), so a staged ID can never be reused there. This keeps `withdraw` (`staging.py:604-611`), which deletes by `statement_checksum`, from removing a proposal another statement belongs to. Test: `test_staging.py:474`.
- **No line is staged twice, and the balance sum counts each line once.**
  - `(source_account, line_key)` is the primary key (`staging.py:97`). `admit` inserts a proposal only when none is held (`staging.py:561-587`).
  - `_View` keys lines by proposal (`admission.py:584-590`), so a line two exports hold is summed once. Dropping an overlapped line is caught by the overlap rule first.
  - Tests: `test_staging.py:568,582,590,705`.
- **The producer string reaches only the reason text, and only after a rejection is already decided.**
  - `_memo_format` (`admission.py:1100-1111`) accepts digits only, so no text can enter the recorded reason or standard error.
  - It never converts the digits with `int()`, so a very long token cannot raise. Test: `test_staging.py:535`.
  - An over-long token makes the stored reason about as long as the producer string, which is already stored as it is. Resource use is proportional to the input: not a finding.
- **The schema upgrade is safe.**
  - It runs in one `BEGIN IMMEDIATE` transaction and only adds tables and columns (`staging.py:315-340`).
  - Any other version is refused.
  - The only SQL built with an f-string is the `SCHEMA_VERSION` constant. Every other query binds its parameters.
  - Tests: `test_staging.py:779,802,816`.
- **The two new queries match the threat model's out-of-scope exclusion.** `pending_queue` and `status_counts` (`staging.py:665-688`) are read-only and use `IS NOT 'out_of_scope'`, so rows not yet dispositioned (NULL) still appear. Test: `test_staging.py:827`.
- **No privacy or boundary change.**
  - No new import of `beancount`, `gnucash` or `ofxstatement`.
  - No new dependency.
  - No float on a money path: amounts stay integer cents, and sums are Python `int`.
  - Memo text goes only into staging, which already holds it, and never into a reason, log or model request.
  - The fixtures are built by the synthetic OFX builder.
- **Gate evidence.**
  - `gate-logs/C4-verify.log`: red without the fix (77 of 430 failed), green with it.
  - The threat model's admission bullet and severity bullet are updated to the as-built rule (`T2-threat-model`).
<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Prevent a re-export after an ID-mode change from staging the same payment twice — the CLI admitted both copies of one observed USD line and left two pending proposals (`src/autobook/pipeline/admission.py:1035`, `src/autobook/pipeline/admission.py:1076`, `src/autobook/pipeline/admission.py:1227`).
- [ ] T5 Judgment — Confirm prior art covers the affected paths — the brief records a staging-path search, but Git history for all eight paths returned only the synthetic base and there is no remote or closed-PR evidence in the bundle (`brief.md:79`).
- [ ] Validation — fitness-to-purpose — Confirm that the fail-closed rules fit the intended statement handovers and that the companion driver will emit the agreed final version token before users rely on the memo-format diagnosis. The CLI tests supply that token directly (`brief.md:62`, `tests/test_staging.py:496`).
- [ ] **One foreign-currency line blocks every overlapping successor and re-export, even when a carrier holds that line.** The cause is the rule at `src/autobook/pipeline/admission.py:673-677`: where neither statement carries a currency, any line of it anywhere in either statement rejects, judged pair by pair against each admitted statement. Two probes, run in this sandbox through `propose` with the suite's own fixtures:
- [ ] **Scope is several logical changes, not one fix.** The issue's own test is two cases. The brief's Scope bundles five separate pieces of work:
- [ ] **The prerequisite is not built, and the fixtures the tests rely on don't exist on the target.**
- [ ] **Criterion 6's `out_of_scope` assertion has no named API, and the issue's "metrics" is narrowed.**
- [ ] **Two criteria have assertions that can't be pinned down.**
- [ ] **A design decision is made inside a build bundle.** The producer-string syntax ("last space-separated token … non-negative integer") is a new rule recorded in 0005 §4.1 by this patch. It is confirmed by the human at Plan, but:
- [ ] **The issue scope mentions a store location the brief leaves unaccounted.**
- [ ] size backstop — this slice is behaving oversized: patch is 102 KB (threshold 100 KB). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.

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
- Iteration delta (if iterating): Round 2 sign-off (issue_31): fix two findings and keep everything else as built (dedup, bank IDs, memo format, balance once-counting, schema v2, round-1 observed-only containment). Size backstop and plan-review findings remain waived as in round 1. 1. C5 — ID-mode change double-stages a payment. In bank-ID mode, `_matched`'s neither-carries branch (`agreed = identified`, admission.py ~:674-677) trusts bank IDs even when the admitted statement was staged under synthesised `(checksum, ordinal)` keys; `_dedup` then finds no staged FITID and stages a second proposal. Fix: the bank-ID shortcut applies only when the admitted statement's lines were themselves keyed by bank IDs; otherwise fail closed (OVERLAP_INCOMPLETE). Regression (beside tests/test_staging.py:453, cf. tests/test_admission.py:1904): EUR-CURDEF source, one USD-override line FITID F-1, admit under ids="synthesised", switch to ids="bank", admit a DTSERVER-only re-export -> rejected (or one proposal), original proposal unchanged, exactly one USD proposal staged. 2. Adversary — narrow the round-1 "neither carries" rule (this reverses the round-1 literal reading). A line in a currency neither statement of the pair carries must not reject when a covering admitted statement that CARRIES that currency holds it (contains the line); fail closed only when no carrier covers it. Also: an incoming statement with no line in that currency must not be rejected because of an observed-only line elsewhere in an admitted statement that a carrier already holds. Tests: the adversary's two probes become admissions — (a) USD carrier, EUR observer of the same line, then re-export of the EUR statement -> admitted, one USD proposal; (b) EUR March with a USD line on 5 March held by a USD carrier, then EUR 25 March–30 April with no USD line -> admitted. Keep the both-orders rejection where nothing carries the currency. Update ch.5 (05-building-block-view.md ~:459-464) and 0005 §5 *Overlap is judged per currency* (~:763-791) wording to the narrowed rule, and the threat-model admission bullet if it changes.
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
