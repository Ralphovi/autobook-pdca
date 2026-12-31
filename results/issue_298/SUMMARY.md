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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (49 of 49 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/correlator.py src/autobook/staging.p
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #298’s proposal-time screen for a possible second booking of a transfer whose first side was booked at a different amount.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 and the brief define which creates, accounts, signs, currencies and claims matter, so the duplicate-booking rule can be checked independently of proposal and apply integration. `docs/design/proposals/draft/0005-beancount-ledger.md:1377`, `brief.md:28` |
| C2 Reproduction (red pre-fix) | PASS | The pre-fix correlator left a +98 EUR line create-eligible with +105 EUR already booked. With the production patch stashed, all 49 new cases failed inside tests on missing screen or claim APIs. `tests/test_transfer_screen.py:257`, `tests/test_transfer_screen.py:294`, `tests/test_transfer_screen.py:546` |
| C3 Change | PASS | When the screen queues the kept side, the kept side retains its reservation and the counterpart retains its pending-transfer reason. The reader-backed test also confirms that screening leaves the ledger and staging bytes intact. `tests/test_transfer_screen.py:654` |
| C4 Verification (red→green) | PASS | The independent stash rerun went from 49 failures to 49 passes. The frozen logs show the same transition, 3,520 CI test passes and 3,532 tests collected in the book image. `gate-logs/C4-verify.log:1732`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | PASS | The amount-independent lookup covers the blind spot in exact matching and staged pairing. A duplicate ID outside the window still prevented a validated claim from hiding the in-window entry in an independent probe. `src/autobook/book/reader.py:270`, `src/autobook/book/reader.py:1100`, `src/autobook/pipeline/correlator.py:610` |
| T1 Structure | PASS | The pipeline stays within the ledger contract and shares the window calculation between request and evaluation, so a caller can request the evidence the screen consumes. `src/autobook/pipeline/correlator.py:507`, `src/autobook/pipeline/correlator.py:557` |
| T2 Shape | PASS | The threat model now distinguishes the callable screen and its hold limits from pending approval and apply enforcement. The changed paths and threat-model update match the scanner output. `.oss-scanner/threat_model.md:405`, `.oss-scanner/threat_model.md:419`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | An unanswered window fails closed, while an answered empty window leaves a create eligible with an empty baseline. Both paths passed with the real reader and SQLite staging. `tests/test_transfer_screen.py:625`, `tests/test_transfer_screen.py:675` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit reruns at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art overlap by affected path before accepting #298 — the brief records a search by source path and reports no open PR, while the supplied single-commit history and logs cannot substantiate the merged and closed or rejected work search. `brief.md:48`, `docs/design/architecture/09-build-order-and-roadmap.md:49` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the duplicate-booking rule warrants manual review of legitimate repeat withdrawals to unimported accounts — a separate withdrawal to the same unimported wallet three days later also queued, and that account supplies no statement claim to clear it. `AGENTS.md:374`, `tests/test_transfer_screen.py:339`, `brief.md:84` |

The focused Python 3.13 regression run passed 639 tests, including the import-boundary check. Docs and spelling checks passed locally, as did Ruff 0.15.0 on the changed Python files. The frozen CI log records the pinned Ruff 0.14.2 checks, type checking and the runtime licence check. `tests/test_import_boundary.py:46`, `gate-logs/C4-ci.log:12`, `gate-logs/C4-ci.log:24`, `gate-logs/C4-ci.log:128`

The broader local suite passed 3,399 tests. The sandbox denied socket creation in 118 Paperless cases, Fava was unavailable, and Docker daemon access was denied. Local collection completed with 3,532 tests, and the frozen logs show the full host suite and book-image collection on the gate host. `tests/test_paperless.py:237`, `tests/test_paperless.py:781`, `gate-logs/C4-ci.log:95`, `gate-logs/C4-testenv-collect.log:10`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: correlator-booked-transfer-screen (#298)

Verdict: I could not refute the fix against its brief. I found two inputs where the screen
follows the brief but not the wider design. Both queue too much; neither lets a transfer be
booked twice.

## Findings

- NEEDS-HUMAN [human] — **The screen ignores the bookmark, which the `apply-in` draft says it must apply.** `src/autobook/pipeline/correlator.py:602-619` never reads `existing.bookmarks`. `docs/design/specs/apply-in/v1.md:703` leaves out an entry on or before the searched account's bookmark "as matched already", unless it is in transit or the reconciled period has changed. The same section adds: "The review MUST build what it shows by the same rules; otherwise apply would queue a row over a set that the next review shows unchanged."
  - Case I ran: an A→B +105 entry of 10 March whose creating row has left staging, a valid B bookmark through 11 March with nothing in transit, and a B create of +98 on 12 March. The row is queued "transfer amounts disagree". By the spec the entry is no finding.
  - The brief does not mention the bookmark, and the spec is still a draft (#301). The patch states the behaviour as a limit in `.oss-scanner/threat_model.md`, but not that it departs from the spec, and names no issue for it.
  - Decide whether this slice applies the bookmark, or a named follow-up does before #232 and #38 call the function.
- NEEDS-HUMAN [human] — **A create is queued over its own written entry.** `src/autobook/pipeline/correlator.py:614` leaves an entry out only by comparing its origin with the searched account. It never compares `found.autobook_id` with the ID of the row being screened, and `_findings` is not given that ID.
  - Case I ran: an `approved` A→B row whose own entry (−105 / +105) is in the ledger. In the leg into B the row finds itself and is queued "transfer amounts disagree".
  - Proposal 0005 §18.1 (`docs/design/proposals/draft/0005-beancount-ledger.md:3720-3726`) leaves a row's own verified entry out of "every screen" for that row and names this one. `docs/design/specs/apply-in/v1.md` (*What the batch wrote*) says the same.
  - It cannot happen at proposal while `propose` refuses to run over a journal. It matters if #38 reuses this function for the read-back (check W35 also runs in step 6): every A→B create would then fail its own check.
  - The brief's list of exceptions omits this rule, so the builder did follow it. Decide whether to add the rule here or record it as a requirement on #38. The exception must not cover a copied or edited entry.

## Evidence

- **Red→green reproduced** in a scratch copy (Python 3.13): 49 passed with the patch, 49 failed on the base sources. The tests call the production functions, the real reader and a real staging store; nothing is mocked.
- **The red leg proves only that the names are missing.** 48 cases stop at `screen_windows` and one at `validated_claims`, all with `AttributeError`, as the brief planned. So "49 of 49 failed" in `check-gates.json` says nothing about the behaviour of each case.
- **I therefore mutated the code**: 13 single changes, 11 caught. The caught ones cover the hold, the copy count, a claim by hash, an unknown origin, legs that net to zero, the sign per leg, the source account, a hold on a later finding, the create-only filter, an unanswered window, and the `applied` filter in SQL. The two survivors are not worth a rebuild: one hard-codes `"EUR"` in the claim comparison, the other changes the existing `_movements` guard, which this patch does not touch.

## Attempted and not refuted

- A line dated on the first calendar day: the window is cut to the calendar, with no error.
- A second A→B transfer whose first entry B has validly claimed: not queued, as the brief requires.
- A claim by content hash: the reader gives the content hash and the review fingerprint the same value, so the hold check at `src/autobook/pipeline/correlator.py:616` compares like with like.
- An entry of B's own line that an `unverified` A row claims: it does not hold a B create. The brief defines it as no finding, and the threat model says so.
- The stale threat model from iteration 1: `.oss-scanner/threat_model.md` now lists the screen as built, with its limits, and keeps only the apply-time check as designed only.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** staged OFX line values (date, amount, currency; the bank or converter controls them), ledger entries with their `autobook-id` metadata (the user, an editor or a plugin controls them), and proposed or user-saved destination postings. All three reach `screen_creates`. No command calls it yet (#232), and it writes nothing.

## Findings

No finding, and no NEEDS-HUMAN item. This is from reading the source and the frozen gate logs. I did not re-run the tests, because `beancount` is not installed for the Python here. `gate-logs/C4-verify.log` shows the 49 new tests red without the fix and green with it.

## What I checked

The harm that matters here is High on the threat model's scale: a transfer booked from both statements because the screen wrongly reports "nothing found".

- **Forged, copied or stale `autobook-id`** (`src/autobook/pipeline/correlator.py:614`, `:618`). An ID that staging does not hold counts as another account's and queues the row. A copied ID (count above 1) is never hidden by a claim. A copy of an entry from the searched account's own line is still left out by its origin, as the brief specifies. An entry edited since it was claimed has another fingerprint and shows again. Tests cover each case.
- **Claims that must not hide an entry** (`src/autobook/staging.py:868`, `src/autobook/pipeline/correlator.py:617`). Only `applied` rows with both an entry and a hash are read, and the match is on account, currency, ID and current fingerprint together. Passing the output of `claims()` by mistake hides nothing, because a proposal ID never equals a fingerprint.
- **Hard hold** (`src/autobook/pipeline/correlator.py:616`). It is evaluated before the validated claim, so it wins when both exist, and it matches a claim by ID or by content hash. The reader uses the content hash as the review fingerprint (`src/autobook/book/reader.py:1086`, `:1118`), so the comparison is sound.
- **Missing search** (`src/autobook/pipeline/correlator.py:568`). A window the contract does not answer raises an error, so it cannot pass as "nothing found". Tests cover a missing leg and wrong dates, sign or currency.
- **Hostile line values.** The date window is cut to the calendar, so a line dated near either end does not crash it. Amounts stay integer cents; no float is involved. Windows are de-duplicated, so the number of searches follows distinct accounts, signs and dates, not the number of lines.
- **Privacy and boundary.** Queue reasons and the error are fixed text. A result carries account paths, IDs, fingerprints, counts and dates, but no memo, payee or amount. Nothing is logged or sent to a model, `beancount` is not imported, and the new SQL takes no input.
- **Threat model.** The updated text matches the code, including its limits. An edit that takes the entry out of the window, or removes its ID, releases the hold; the code marks this as deferred to #302 and #38, so I do not raise it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm prior-art overlap by affected path before accepting #298 — the brief records a search by source path and reports no open PR, while the supplied single-commit history and logs cannot substantiate the merged and closed or rejected work search. `brief.md:48`, `docs/design/architecture/09-build-order-and-roadmap.md:49`
- [x] Validation — fitness-to-purpose — Decide whether the duplicate-booking rule warrants manual review of legitimate repeat withdrawals to unimported accounts — a separate withdrawal to the same unimported wallet three days later also queued, and that account supplies no statement claim to clear it. `AGENTS.md:374`, `tests/test_transfer_screen.py:339`, `brief.md:84`
- [x] **The screen ignores the bookmark, which the `apply-in` draft says it must apply.** `src/autobook/pipeline/correlator.py:602-619` never reads `existing.bookmarks`. `docs/design/specs/apply-in/v1.md:703` leaves out an entry on or before the searched account's bookmark "as matched already", unless it is in transit or the reconciled period has changed. The same section adds: "The review MUST build what it shows by the same rules; otherwise apply would queue a row over a set that the next review shows unchanged."
- [x] **A create is queued over its own written entry.** `src/autobook/pipeline/correlator.py:614` leaves an entry out only by comparing its origin with the searched account. It never compares `found.autobook_id` with the ID of the row being screened, and `_findings` is not given that ID.
- [x] **Success case 2 contradicts case 3 and the Design's own exemption, so no implementation satisfies the brief as written.** Case 2: a create from A posting into B must queue when the ledger holds "an entry created from a **B line** that moves B". The searched account of that leg is B. Case 3 says "an entry created from a line of the **searched account itself**" never queues, and *What counts as a finding* exempts exactly that ("join its `autobook-id` to the creating row's source account"). The same entry must therefore both queue and not queue. The planner must say which account the origin is compared with, the searched account or the create's own source account. The answer changes behaviour: comparing with the create's source account would stop an earlier A→B entry from being found in the B leg, but P5:3700-3701 names "two A→B transfers in each other's transfer screen" as a conflict the screen must see. "Exempt only on the source-account search" is one rule that may fit both; check it against §7 (P5:1377-1408).
- [x] **Case 2 is also defeated by the claim rule, and a test could hide it.** An applied *created* row has `applied_entry` = its own proposal ID (P5:2729-2730) and `applied_hash` = the entry's fingerprint. So the B row that created the entry meets the brief's definition of a validated claim ("an `applied` row there has `applied_entry` = the occurrence's ID and `applied_hash` = its current review fingerprint"), and in B the entry hides itself. The brief says no code writes `applied_hash` yet and tests set it by SQL, so a fixture that leaves it NULL passes case 2 and the screen then goes silent once #38 fills the column. §7 speaks of a validated "**match** of any line of this account" (P5:1387-1388). The brief must say whether a creating row's own claim hides its entry in a leg search. If not, the proposed read `(source_account, currency, applied_entry, applied_hash)` is insufficient, because it cannot tell creator from matcher without the proposal ID. Case 2 should require a fully applied creator, with `applied_entry` and a current `applied_hash` set.
- [x] **The brief cites §8.2 but drops its hard hold for `unverified` claims, without listing it as out of scope.** P5:1477-1481: an entry claimed by an `unverified` row "is a **hard hold**: it queues every create whose screen it enters ... and no approval over shown candidates ... overrides it". Case 5 treats `unverified` like `pending` and `approved`: same reason, and a result holding only ID, fingerprint and count. The Design then says "The user may still approve that create over the entry shown", which is false for this case. Either carry a hold marker in the result, or name the issue that owns the hold in *Out of scope*.
- [x] **The searched legs are narrower than the design, so the stated invariant is not met.** The brief searches only a leg "that is one of the user's **source accounts**". §7 says "one of the user's **own accounts**" (P5:1382-1383), and §4.4 states the screen material covers "every searched destination leg into one of the user's accounts (**an unimported one included**)" (P5:304; also `05-building-block-view.md:243`). A create into an unimported savings account would not be screened there, and by the brief's result contract that leg would not show as unscreened either. Cover those legs, or declare the narrowing with its home.
- [x] **The function's inputs are unspecified, although "Do reads only this file".** The input is "the sibling's per-row result", with no type, field names or statement of how "create-eligible", the net movement per leg, or a kept side's reservation is represented; case 9 asserts on all three. On the target, `correlate_transfers()` is a no-argument stub that raises `NotImplementedError` (`src/autobook/pipeline/correlator.py:16-18`), and `dependency-state.json` lists 297 as only `PLANNED`, so there is nothing yet to read it from. The brief also does not say where the set of the user's accounts comes from, nor name the window-building function that case 8 and the caller depend on. State the interface the sibling's brief promises, or hold this child until 297 is accepted.
- [x] **The #36 prerequisite is asserted, not declared.** *Falsifiability* and *Ordering note* rely on #36 being in the base "through the sibling", but `Depends on` lists only 297, and `dependency-state.json` therefore says nothing about #36. No match search or claim-aware caller exists in `src/autobook/pipeline/` on the target. Declare #36, or confirm that 297's own declaration carries it.
- [x] **The tracker match could not be checked.** This review's inputs held no `notes.json` and no `sources/`, only `brief.md` and `dependency-state.json`. Whether the brief matches the issue thread, missed a maintainer comment, or is right that there is "No open PR" is unverified here. The goal itself does match P5 §7 and AGENTS.md *A transfer is booked once*; the faults above are in how the brief specifies it.
- [x] C1 Spec — Confirm prior art in merged history and closed or rejected work so this slice does not repeat a settled change. The brief records a source-path search, #239, and no open PR. The supplied target has one synthetic base commit, whose reader already supplies screen windows. `brief.md:48`, `src/autobook/book/reader.py:299`
- [x] T5 Judgment — Sign off on how this slice supports the one-booking-per-transfer rule. The screen identifies hard holds for later enforcement by #299 and #38, so the sign-off covers the screen's decisions. `AGENTS.md:374`, `docs/design/architecture/05-building-block-view.md:935`
- [x] `src/autobook/pipeline/correlator.py:614-619` ignores the searched account's bookmark, which the `apply-in` draft says bounds this screen. `docs/design/specs/apply-in/v1.md`, R6 *Searches and screens*, row "Transfer screen (W35, W42)": an entry on or before the searched account's bookmark "is left out as matched already, unless it is in transit or the reconciled period has changed". Line `:740` adds that the review "MUST build what it shows by the same rules; otherwise apply would queue a row over a set that the next review shows unchanged".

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
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Transfer screen vs bookmark: apply-in v1 (R6) skips reconciled entries, #232's brief says it does not; settle before #232 is built, then align #232/#38.
- #38: leave a row's own as-written entry out of its transfer screen (0005 §18.1); copied or edited entries must still count.
