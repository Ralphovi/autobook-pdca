# Result — issue 298 / correlator-booked-transfer-screen

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: A new test module proves the following through a new function, `autobook.pipeline.correlator.screen_creates`. The `existing` contract is built by the reader from a synthetic ledger, and the staging store is under `tmp_path`:
  1. The ledger holds an entry Autobook created from an A line (its `autobook-id` is the proposal ID of an `applied` row of A) that moves B by +105 EUR. A create-eligible B line of +98 EUR in the window is queued "transfer amounts disagree".
  2. The same holds in a destination leg: a create from A that posts into B is queued when the ledger holds an entry created from **another** A line, or from a line of a third account, that moves B with the same sign and currency as that leg, in the window. Two legs into one account are summed first. The creating row is `applied`, with `applied_entry` and a current `applied_hash`, as #38 will write it.
     - It also holds where B is an asset or liability account of the user's that is no configured source.
  3. None of these queues the row: an entry of the opposite sign, in another currency or outside the window; an entry created from a line of the searched account itself (in the source account, and in a leg an entry created from a B line, its creating row fully `applied` as in case 2); an entry with no `autobook-id`; one that moves only an income, expense or equity account of the row.
  4. Once an `applied` B row in that currency validly claims the entry (`applied_entry` is its ID, and `applied_hash` is its current fingerprint), the B create is not queued.
  5. The claim does not hide the entry, and the create is queued, in each of these cases: the claiming row is `pending` or `approved`; it claims in another currency; the entry was edited since (another fingerprint) or `applied_hash` is NULL; a copy of the entry with the same `autobook-id` is in the ledger (count 2).
  5b. **Hard hold.** Where an `unverified` row claims an entry found, by a match or as the row that created it, the create is queued with #36's text for that hold ("the entry is claimed by an unverified row"), and the finding is marked as held. That no approval overrides it is up to those who read the mark (#299, #38).
  6. An occurrence whose `autobook-id` names no row in staging queues the create: its origin is unknown.
  7. Every screened row carries its result: per searched account and currency, the ID, the review fingerprint and the count of each entry found, and whether it is held (case 5b). A row with no finding carries an empty result, distinct from "not screened".
  8. A create whose window is missing from the contract is an error, never an empty result.
  9. The screen changes nothing else. Rows the pairing queued keep their reason. For a kept side of a pair that the screen queues, the other side stays "pending transfer" and the reservation set is unchanged. With an empty ledger, every decision of the pairing pass comes through unchanged.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (48 of 48 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/correlator.py src/autobook/staging.
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #298, which queues a proposed create when it may be the second side of a transfer already booked at a different amount.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art in merged history and closed or rejected work so this slice does not repeat a settled change. The brief records a source-path search, #239, and no open PR. The supplied target has one synthetic base commit, whose reader already supplies screen windows. `brief.md:48`, `src/autobook/book/reader.py:299` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, all 48 cases collected and failed in their bodies. The pairing pass alone also left the +98 EUR side of the already booked +105 EUR transfer create-eligible. `tests/test_transfer_screen.py:291`, `gate-logs/C4-verify.log:1686` |
| C3 Change | PASS | The reviewable unit is the proposal-time screen. Command integration and enforcement remain tracked, and the architecture and roadmap identify the delivered scope. `docs/design/architecture/05-building-block-view.md:929`, `docs/design/architecture/09-build-order-and-roadmap.md:49` |
| C4 Verification (red→green) | PASS | All 48 regression cases went red before the fix and green after restoration, with 321 focused tests passing. The frozen full gate and container collection passed. `tests/test_transfer_screen.py:291`, `gate-logs/C4-ci.log:128`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The +98 EUR case queues against the existing +105 EUR booking. Stale claims and copied IDs keep possible first sides visible, and an unverified claim takes precedence over a validated claim for an entry in the screen. `tests/test_transfer_screen.py:291`, `tests/test_transfer_screen.py:505`, `tests/test_transfer_screen.py:553` |
| T1 Structure | PASS | The reader supplies ledger evidence and the correlator reuses the established window and net-movement logic. The staging lookup stays read-only and the import-boundary tests passed. `src/autobook/book/reader.py:299`, `src/autobook/pipeline/correlator.py:587`, `src/autobook/staging.py:868` |
| T2 Shape | NEEDS-HUMAN | Decide whether to refresh the threat-model inventory in #298 so readers can distinguish the available duplicate screen from pending apply-time enforcement. The scanner flagged both changed modules, and the inventory still lists this screen as designed only. `.oss-scanner/threat_model.md:399`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | An unanswered window fails closed, and screening a kept side leaves its counterpart queued, its reservation intact, and the ledger and staging files byte-identical. `tests/test_transfer_screen.py:624`, `tests/test_transfer_screen.py:652` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Sign off on how this slice supports the one-booking-per-transfer rule. The screen identifies hard holds for later enforcement by #299 and #38, so the sign-off covers the screen's decisions. `AGENTS.md:374`, `docs/design/architecture/05-building-block-view.md:935` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether manual review is acceptable for legitimate repeated transfers into unimported own accounts. A synthetic second withdrawal into the same wallet within five days produced one finding and queued as “transfer amounts disagree,” and the wallet has no statement row to clear the first entry. `tests/test_transfer_screen.py:341` |

The local `nox -s gate` rerun passed formatting, lint, types, licences, spelling, and docs. Its suite reported 3,401 passing tests and 118 Paperless cases blocked by the sandbox's loopback bind restriction. The frozen run passed all 3,519 selected tests. Local collection found 3,534 tests, and the frozen Docker run collected 3,531. The reviewer sandbox could not access the Docker daemon. `tests/test_paperless.py:116`, `tests/test_paperless.py:789`, `gate-logs/C4-ci.log:128`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: correlator-booked-transfer-screen (#298)

**Verdict:** the red→green evidence was not refuted, and no input was found where the screen lets through a create that the brief says it must queue. Two findings need action: a stale threat model, and a rule conflict with the `apply-in` draft over the bookmark.

## Findings

- NEEDS-HUMAN [impl] — `.oss-scanner/threat_model.md:399-402` is false after this patch. It still lists "the amount-independent screen of a line against booked entries (§7, #298)" as **Designed only**, and says that until then "a transfer whose first side was booked with another amount is not caught". `:366` ("Built: the search and the transfer pairing") and `:88` (what of `correlator` is built) omit the screen too. The file's own header says "each change that lands code updates this file to describe the code". The T2 gate flagged the missing update as `unverifiable`, and this is the concrete text that is wrong. Fix: move the screen to "Built", with its limits (nothing calls it yet; the hold is found only on entries inside the window; an ID staging does not hold counts as another account's). Leave the apply-time part (#38) as designed only.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:614-619` ignores the searched account's bookmark, which the `apply-in` draft says bounds this screen. `docs/design/specs/apply-in/v1.md`, R6 *Searches and screens*, row "Transfer screen (W35, W42)": an entry on or before the searched account's bookmark "is left out as matched already, unless it is in transit or the reconciled period has changed". Line `:740` adds that the review "MUST build what it shows by the same rules; otherwise apply would queue a row over a set that the next review shows unchanged".
  - **Failing case (run against the patched source):** an A→B entry of +105 EUR is dated 7 March. B has a valid `autobook-reconciled` directive through 9 March with nothing in transit. A B create of +98 EUR on 10 March is queued "transfer amounts disagree", with the entry as a finding. By R6 the set is empty.
  - **Consequence:** this fails closed, so nothing is double-booked. But if #38 follows R6, a create approved over that finding meets an empty set at apply and is queued again, and the next review shows the same finding.
  - **Why a human:** the brief's list of exemptions has no bookmark, and its #217 deferral covers only the lost origin of an entry. The spec is an unstable draft (#301). Decide whether the screen applies the bookmark here (`existing.bookmarks` already carries it), or the difference is deferred to a named issue, or R6 changes.

- `docs/design/architecture/05-building-block-view.md:931-934` says the screen looks for "entries Autobook created from another account's line". The code also counts an entry whose `autobook-id` names no row in staging (`src/autobook/pipeline/correlator.py:612-615`, brief case 6). Once a statement completes and its rows are gone, that includes the account's **own** older entries: a probe with B's own −40 grocery entry, its row removed, queued a later B −12 create. The brief accepts this until #217, but the chapter does not tell the reader. One clause would fix it, in the same edit as the first finding.

- Test gap, not a defect: no test covers an `unverified` row whose entry was created from a line of the **searched** account. The code lets the origin win, so there is no hold, which agrees with brief case 3 and with `apply-in` R5/R6. Swapping the order at `src/autobook/pipeline/correlator.py:614-616`, so that the hold wins, leaves all 48 tests green.

## Attempted and not refuted

- **Red→green.** Re-run here on Python 3.14 with Beancount 3.2: 48 of 48 fail with `src/` reverted, 48 of 48 pass with the patch. Every red is an `AttributeError` in the test body (47 on `screen_windows`, 1 on `validated_claims`), as the brief predicts. That shows only that the names are missing, so the assertions were tested by mutation instead.
- **Tests that pass for the wrong reason.** The tests use the real reader, staging store and pairing pass; only `applied_hash` and the statuses are set by SQL, as the brief allows. Of 12 mutations to the production code, 8 were caught: unknown origin skipped, copy count ignored, hold dropped from the condition, hold by hash, hold by ID, order of source and leg windows, zero movement, and claims of any status. The 4 survivors are the hold/origin order above and three with little bearing on the brief: own-origin entries with a count of 2, a source account outside `own_accounts`, and a claim currency hard-coded to EUR.
- **Hold by hash.** Claims by content hash are compared with `review_fingerprint`. The two cannot differ, because `src/autobook/contracts.py:491` enforces it.
- **Fail-open paths.** A missing window raises. An origin the caller leaves out queues the row. A NULL `applied_hash`, an edited entry and a copied ID all stay visible.
- **Unverified claim beside a validated one.** The hold wins, and a test covers it.
- **Pairing side effects.** The screen takes no store, so it cannot change reservations.

The brief's own open question, a second transfer to an unimported account always being queued, stays with sign-off and is not repeated as a finding.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs touched:** line amount, date and currency (from the OFX file) and the ledger's `autobook-id`s and entries (its other writers), reaching `screen_creates`; proposed destinations (rules or model), reaching it as `TransferRow.postings`. No memo, name, IBAN, document or credential is read. Nothing calls the new functions yet, so no booking can change today; I judged them as the guard they will be against a transfer booked twice (High on the threat model's scale).

## Findings

- NEEDS-HUMAN [impl] — **Threat model left stale (documentation; no severity on the scale, no exploit).** `.oss-scanner/threat_model.md:399` still lists the amount-independent screen as "Designed only" and says that until then "a transfer whose first side was booked with another amount is not caught". Lines 88 and 366 also name only the search and the pairing as built. The file's own introduction requires each change that lands code to update it, and gate T2 flags the same omission. What goes wrong: a later reviewer treats a defect in the screen as a gap in unbuilt design. Fix: move the screen to "Built" and state its limits: nothing calls it yet (#232); an edit that moves the entry out of the window, or a removed `autobook-id`, releases the hold (#302, #38); the entry of an account's own line is not a finding there, by design; the run at apply and the projection of the batch's other rows are still not built (#38). Shown by: `patch.diff` touches `src/autobook/pipeline/correlator.py` and `src/autobook/staging.py`, but not this file.

No security defect found in the code.

## What I checked

- **Hiding a possible first side** (`src/autobook/pipeline/correlator.py:602`). An entry is left out only if its origin is the searched account itself, or an `applied` claim matches on account, currency, ID and current fingerprint with an ID count of 1. Pending, approved, wrong-currency, wrong-account, edited, NULL-hash and copied cases all stay visible, and each has a test (`tests/test_transfer_screen.py:505`).
- **Unknown or forged `autobook-id`.** An ID that staging does not hold is a finding, so it fails closed (`src/autobook/pipeline/correlator.py:614`, tested at `tests/test_transfer_screen.py:385`). The origin check runs before the count check, so a copy of an entry created from the searched account's own line is not reported there. That follows the brief's origin rule, and needs a user to hand-edit a copied entry into a transfer; not raised.
- **Hard hold.** An `unverified` claim, by ID or hash, or as the creating row, wins over a validated claim and is marked (`src/autobook/pipeline/correlator.py:616`, tested at `tests/test_transfer_screen.py:553`). Its release by an edit or a removed ID is already deferred to #302 and #38, so not raised.
- **Missing evidence.** A window the contract does not answer raises an error, never an empty result (`src/autobook/pipeline/correlator.py:568`). Account, currency, sign and dates must all be equal (tested at `tests/test_transfer_screen.py:624`).
- **Hostile amounts and dates.** Cents stay integers, with no float. Dates at either end of the calendar are cut by the existing `_window`. Zero net movements ask for no window.
- **Disclosure.** Queue reasons and the new error are fixed text. The findings hold an ID, a fingerprint, a count and the hold mark.
- **Writes and SQL.** The new staging read is a constant `SELECT` with no interpolated input (`src/autobook/staging.py:868`). The screen writes nothing, and the pairing's reservations stay as they were.
- **Resource use.** Windows are deduplicated before the reader is asked, and claim lookups use sets, so the cost added here grows with the rows and occurrences.
- **Test coverage.** The tests cover the adverse cases, not only the friendly path, and use synthetic data.

I did not run the tests myself: `beancount` is not installed in this sandbox. I relied on the frozen logs, where C4-verify is red without the fix (48 of 48 failed) and green with it, and C4-ci passes (3519 passed).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art in merged history and closed or rejected work so this slice does not repeat a settled change. The brief records a source-path search, #239, and no open PR. The supplied target has one synthetic base commit, whose reader already supplies screen windows. `brief.md:48`, `src/autobook/book/reader.py:299`
- [ ] T2 Shape — Decide whether to refresh the threat-model inventory in #298 so readers can distinguish the available duplicate screen from pending apply-time enforcement. The scanner flagged both changed modules, and the inventory still lists this screen as designed only. `.oss-scanner/threat_model.md:399`, `gate-logs/T2-threat-model.log:10`
- [ ] T5 Judgment — Sign off on how this slice supports the one-booking-per-transfer rule. The screen identifies hard holds for later enforcement by #299 and #38, so the sign-off covers the screen's decisions. `AGENTS.md:374`, `docs/design/architecture/05-building-block-view.md:935`
- [ ] Validation — fitness-to-purpose — Decide whether manual review is acceptable for legitimate repeated transfers into unimported own accounts. A synthetic second withdrawal into the same wallet within five days produced one finding and queued as “transfer amounts disagree,” and the wallet has no statement row to clear the first entry. `tests/test_transfer_screen.py:341`
- [ ] `.oss-scanner/threat_model.md:399-402` is false after this patch. It still lists "the amount-independent screen of a line against booked entries (§7, #298)" as **Designed only**, and says that until then "a transfer whose first side was booked with another amount is not caught". `:366` ("Built: the search and the transfer pairing") and `:88` (what of `correlator` is built) omit the screen too. The file's own header says "each change that lands code updates this file to describe the code". The T2 gate flagged the missing update as `unverifiable`, and this is the concrete text that is wrong. Fix: move the screen to "Built", with its limits (nothing calls it yet; the hold is found only on entries inside the window; an ID staging does not hold counts as another account's). Leave the apply-time part (#38) as designed only.
- [ ] `src/autobook/pipeline/correlator.py:614-619` ignores the searched account's bookmark, which the `apply-in` draft says bounds this screen. `docs/design/specs/apply-in/v1.md`, R6 *Searches and screens*, row "Transfer screen (W35, W42)": an entry on or before the searched account's bookmark "is left out as matched already, unless it is in transit or the reconciled period has changed". Line `:740` adds that the review "MUST build what it shows by the same rules; otherwise apply would queue a row over a set that the next review shows unchanged".
- [ ] **Threat model left stale (documentation; no severity on the scale, no exploit).** `.oss-scanner/threat_model.md:399` still lists the amount-independent screen as "Designed only" and says that until then "a transfer whose first side was booked with another amount is not caught". Lines 88 and 366 also name only the search and the pairing as built. The file's own introduction requires each change that lands code to update it, and gate T2 flags the same omission. What goes wrong: a later reviewer treats a defect in the screen as a gap in unbuilt design. Fix: move the screen to "Built" and state its limits: nothing calls it yet (#232); an edit that moves the entry out of the window, or a removed `autobook-id`, releases the hold (#302, #38); the entry of an account's own line is not a finding there, by design; the run at apply and the projection of the batch's other rows are still not built (#38). Shown by: `patch.diff` touches `src/autobook/pipeline/correlator.py` and `src/autobook/staging.py`, but not this file.
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/correlator.py src/autobook/staging.
- [ ] **Success case 2 contradicts case 3 and the Design's own exemption, so no implementation satisfies the brief as written.** Case 2: a create from A posting into B must queue when the ledger holds "an entry created from a **B line** that moves B". The searched account of that leg is B. Case 3 says "an entry created from a line of the **searched account itself**" never queues, and *What counts as a finding* exempts exactly that ("join its `autobook-id` to the creating row's source account"). The same entry must therefore both queue and not queue. The planner must say which account the origin is compared with, the searched account or the create's own source account. The answer changes behaviour: comparing with the create's source account would stop an earlier A→B entry from being found in the B leg, but P5:3700-3701 names "two A→B transfers in each other's transfer screen" as a conflict the screen must see. "Exempt only on the source-account search" is one rule that may fit both; check it against §7 (P5:1377-1408).
- [ ] **Case 2 is also defeated by the claim rule, and a test could hide it.** An applied *created* row has `applied_entry` = its own proposal ID (P5:2729-2730) and `applied_hash` = the entry's fingerprint. So the B row that created the entry meets the brief's definition of a validated claim ("an `applied` row there has `applied_entry` = the occurrence's ID and `applied_hash` = its current review fingerprint"), and in B the entry hides itself. The brief says no code writes `applied_hash` yet and tests set it by SQL, so a fixture that leaves it NULL passes case 2 and the screen then goes silent once #38 fills the column. §7 speaks of a validated "**match** of any line of this account" (P5:1387-1388). The brief must say whether a creating row's own claim hides its entry in a leg search. If not, the proposed read `(source_account, currency, applied_entry, applied_hash)` is insufficient, because it cannot tell creator from matcher without the proposal ID. Case 2 should require a fully applied creator, with `applied_entry` and a current `applied_hash` set.
- [ ] **The brief cites §8.2 but drops its hard hold for `unverified` claims, without listing it as out of scope.** P5:1477-1481: an entry claimed by an `unverified` row "is a **hard hold**: it queues every create whose screen it enters ... and no approval over shown candidates ... overrides it". Case 5 treats `unverified` like `pending` and `approved`: same reason, and a result holding only ID, fingerprint and count. The Design then says "The user may still approve that create over the entry shown", which is false for this case. Either carry a hold marker in the result, or name the issue that owns the hold in *Out of scope*.
- [ ] **The searched legs are narrower than the design, so the stated invariant is not met.** The brief searches only a leg "that is one of the user's **source accounts**". §7 says "one of the user's **own accounts**" (P5:1382-1383), and §4.4 states the screen material covers "every searched destination leg into one of the user's accounts (**an unimported one included**)" (P5:304; also `05-building-block-view.md:243`). A create into an unimported savings account would not be screened there, and by the brief's result contract that leg would not show as unscreened either. Cover those legs, or declare the narrowing with its home.
- [ ] **The function's inputs are unspecified, although "Do reads only this file".** The input is "the sibling's per-row result", with no type, field names or statement of how "create-eligible", the net movement per leg, or a kept side's reservation is represented; case 9 asserts on all three. On the target, `correlate_transfers()` is a no-argument stub that raises `NotImplementedError` (`src/autobook/pipeline/correlator.py:16-18`), and `dependency-state.json` lists 297 as only `PLANNED`, so there is nothing yet to read it from. The brief also does not say where the set of the user's accounts comes from, nor name the window-building function that case 8 and the caller depend on. State the interface the sibling's brief promises, or hold this child until 297 is accepted.
- [ ] **The #36 prerequisite is asserted, not declared.** *Falsifiability* and *Ordering note* rely on #36 being in the base "through the sibling", but `Depends on` lists only 297, and `dependency-state.json` therefore says nothing about #36. No match search or claim-aware caller exists in `src/autobook/pipeline/` on the target. Declare #36, or confirm that 297's own declaration carries it.
- [ ] **The tracker match could not be checked.** This review's inputs held no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. Whether the brief matches the issue thread, missed a maintainer comment, or is right that there is "No open PR" is unverified here. The goal itself does match P5 §7 and AGENTS.md *A transfer is booked once*; the faults above are in how the brief specifies it.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide whether to refresh the threat-model inventory in #298 so readers can distinguish the available duplicate screen from pending apply-time enforcement. The scanner flagged both changed modules, and the inventory still lists this screen as designed only. `.oss-scanner/threat_model.md:399`, `gate-logs/T2-threat-model.log:10`; `.oss-scanner/threat_model.md:399-402` is false after this patch. It still lists "the amount-independent screen of a line against booked entries (§7, #298)" as **Designed only**, and says that until then "a transfer whose first side was booked with another amount is not caught". `:366` ("Built: the search and the transfer pairing") and `:88` (what of `correlator` is built) omit the screen too. The file's own header says "each change that lands code updates this file to describe the code". The T2 gate flagged the missing update as `unverifiable`, and this is the concrete text that is wrong. Fix: move the screen to "Built", with its limits (nothing calls it yet; the hold is found only on entries inside the window; an ID staging does not hold counts as another account's). Leave the apply-time part (#38) as designed only.; **Threat model left stale (documentation; no severity on the scale, no exploit).** `.oss-scanner/threat_model.md:399` still lists the amount-independent screen as "Designed only" and says that until then "a transfer whose first side was booked with another amount is not caught". Lines 88 and 366 also name only the search and the pairing as built. The file's own introduction requires each change that lands code to update it, and gate T2 flags the same omission. What goes wrong: a later reviewer treats a defect in the screen as a gap in unbuilt design. Fix: move the screen to "Built" and state its limits: nothing calls it yet (#232); an edit that moves the entry out of the window, or a removed `autobook-id`, releases the hold (#302, #38); the entry of an account's own line is not a finding there, by design; the run at apply and the projection of the batch's other rows are still not built (#38). Shown by: `patch.diff` touches `src/autobook/pipeline/correlator.py` and `src/autobook/staging.py`, but not this file.. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
