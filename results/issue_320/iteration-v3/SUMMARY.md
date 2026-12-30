# Result — issue 320 / propose-searches-and-correlates

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: A new test module runs `autobook propose` (through `cli.main`) on synthetic OFX statements of two accounts, A and B, against a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging back with plain SQL:
  1. A line the user booked by hand has `disposition = match_existing`, `matched_entry` = that entry's content hash, `match_source = search`, no proposal and `applied_entry` NULL. `autobook review-file` lists it as `?` with a comment that the line is already in the ledger.
  2. A line with two candidates is `queue` with "ambiguous match" and no `matched_entry`. Its proposal is still shown.
  3. After the entry of case 1 is edited so that its amount no longer fits, the next `propose` leaves `matched_entry` and `match_source` NULL, the row has the classifier's result, and its `revision` is higher. If only the narration is edited, `matched_entry` is the new hash and the `revision` is higher too.
  4. A transfer between A and B, both sides in one call: one side is `create`, the other `queue` with "pending transfer", and `transfers_pending` holds one reservation, with the kept side's proposal ID.
  5. A second run with nothing changed changes no proposal (`ts` aside) and no reservation. `approved` rows, and pending rows whose `match_source` is `chosen` or `rebound`, are unchanged in every column in every case here.
  6. **Trade lines take no match.** A line a `kind: trade` rule matches stays queued as "no-clearing-account: …" with no `matched_entry` and no claim, although an entry of its amount is in the window. An ordinary line of that amount can match that entry. A line matched before the trade rule was added loses its match and its claim, and its `revision` is higher.
  7. **Held accounts.** No line of a source with several currencies is ever `match_existing`. A line queued because its destination has several currencies, or another one, holds no reservation. The same-currency counterpart of such a transfer is "counterpart not bookable". So is the counterpart of a line whose source left the configuration, and that line holds no match, claim or reservation.
  8. **A second side booked at another amount.** The ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of A, moving B by +105.00. A B line of +98.00 in the window that a rule would book is `queue` with "transfer amounts disagree" and keeps its `proposed_account`. If the entry is on or before B's bookmark, the line after it and the reconciled period unchanged, the line is `create`; if staging also holds a B line from that period that is not `applied`, it is `queue` again.
  9. **Bookmark in the search.** With a valid `custom "autobook-reconciled"` directive for the source, an entry that fits a line but is dated on or before it is not the match, and one dated after it is.
  10. **An approved first side.** A line of A that a rule books to B is approved through `review-file` and `decide`. Then B's statement is handed over, and a rule books its line elsewhere: it is "pending transfer".
  11. **An account typed over in the review.** A rule books a line of A to an expense account, and the user types B over it and marks `a`. B's matching line is then "pending transfer". Where the rule named B and the user typed an expense account, B's line is not held. Typed over to a source with several currencies, the row holds no reservation.
  12. **A dropped claim frees the entry in the same run.** An entry created from A matches line X of B. Its amount is edited so that it fits line Y of B. The next `propose` matches Y to it, and X has no match.
  13. **The result does not depend on the run before.** X matched E1. The user books an identical amount as E2, and a line Y of that amount is staged, both entries in both windows. The next `propose` queues X and Y "ambiguous match", and another run changes nothing. The same ledger and lines on an empty store give the same dispositions.
  14. `Reading.existing` raises `decimal.Inexact`, `decimal.Rounded` or `TypeError` (the test makes it raise): exit 2, every staging table as it was, and no message quotes a memo, a name, an account or an amount. Any other exception stays a traceback, with the transaction rolled back.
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
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took 2 seconds
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (52 of 203 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/correlator.py src/autobook/pipeline/
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #320, which makes `autobook propose` search the ledger, pair staged transfers and screen remaining creates to avoid proposing duplicate bookings.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by affected path before sign-off. The acceptance cases are falsifiable, but the path-scoped Git query returned only the synthetic base and the brief records only an open-PR check (`brief.md:10`, `brief.md:39`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed and both test modules retained, 52 of 203 tests failed. The hand-booked line still offered a second create (`tests/test_propose_correlate.py:256`, `gate-logs/C4-verify.log:92`). |
| C3 Change | PASS | The diff stays within the proposal-time integration, staging, interim review warning and supporting tests and docs (`brief.md:32`, `src/autobook/cli.py:528`, `src/autobook/pipeline/review_file.py:516`). |
| C4 Verification (red→green) | PASS | All 203 bundle tests passed after restoring the patch. Frozen evidence records 3,810 nox test passes, successful tool checks and 3,822 tests collected in the container (`gate-logs/C4-ci.log:132`, `gate-logs/C4-ci.log:162`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Probes confirmed that one booked transfer can match once in each source, and the CLI regressions hold a staged counterpart behind an approved transfer and catch booked movements visible only in an unimported account (`src/autobook/pipeline/disposition.py:361`, `tests/test_propose_correlate.py:644`, `tests/test_propose_correlate.py:877`). |
| T1 Structure | PASS | Admission and proposal updates share a staging transaction and one loaded ledger, with search data crossing the existing ledger-contract boundary (`src/autobook/cli.py:524`, `src/autobook/book/reader.py:256`). |
| T2 Shape | PASS | The threat model records the new staging and review behavior. The warning names no entry, and the refusal for an unsearchable ledger uses fixed text (`.oss-scanner/threat_model.md:629`, `src/autobook/pipeline/review_file.py:92`, `src/autobook/cli.py:352`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The CLI rerun preserved decided rows and reservations. Injected failures during search and screening rolled back the staging changes with exit 2 and no private data in the error (`tests/test_propose_correlate.py:430`, `tests/test_propose_correlate.py:1002`). |
| T4 Contribution | N/A | The gate ran before the contribution artifacts were drafted. The substantive audit runs again at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a CLI regression that a chosen or rebound match keeps its claim against a later line in the same source. Suppressing those claims left all 203 shipped bundle tests green and let a second line match the same posting in both probe cases (`src/autobook/pipeline/disposition.py:361`, `tests/test_propose_correlate.py:430`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on the per-account claim and single-booking rules in the interim review workflow. A CLI probe confirmed that the warning appears and a typed override still becomes an approved create, with the duplicate check at apply deferred to #38 (`brief.md:68`, `docs/design/architecture/05-building-block-view.md:1684`). |

Local docs, spelling and patch checks passed. Local collection found 3,822 tests and skipped the Fava module because Fava was unavailable. The wider local run passed 3,689 tests. All 118 failures and setup errors came from denied socket creation in the Paperless loopback tests (`review-full.log:88`, `review-full.log:4425`). The sandbox also denied access to the Docker socket, and the offline nox environment lacked the pinned packages. The frozen logs cover the complete nox gate and container collection.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: propose-searches-and-correlates (issue 320)

The red→green proof holds. I found one input that still gets a transfer booked twice, and one line of the eligibility check that no test covers.

## Findings

- NEEDS-HUMAN [human] — **A transfer the user already booked by hand is proposed a second time when the entry is within five days of only one of its two lines.** `src/autobook/pipeline/disposition.py:400` marks the matched side `matched`. It then drops out of the pairing (`src/autobook/pipeline/correlator.py:371`), and its other side is no longer held.
  - **Failing case**, run through `cli.main` with the test module's `RULES`: the ledger holds `2026-01-01 A -100.00 / B +100.00`, written by hand. A's line `TOSAVE` is -100.00 on 01-04 and B's line `FROMCHECK` is +100.00 on 01-08. Result: A is `match_existing`, and B is `create` to A with a reservation for -100.00 in A. `decide` then approves that create without objection.
  - **The mirror case fails too:** entry on 01-10, A's line on 01-04, B's line on 01-09. B matches, and A is `create` to B.
  - **Controls:** with the entry on 01-04, both lines match. With no entry at all, B is correctly "pending transfer". So booking the transfer correctly by hand is what releases the hold.
  - **Why it matters:** this breaks the brief's invariant ("of one real movement, `propose` proposes at most one booking"). Both pieces of evidence are at hand: A's match is made in the same run, and the matched entry itself moves B by +100.00. As specified, apply's repeated search would not catch it either, because it uses the same five-day window around B's line.
  - **The documented limit is narrower than the real one.** `docs/design/architecture/05-building-block-view.md:965` and `.oss-scanner/threat_model.md:648` admit this only for an entry "that does not move the other account". Here it does move it.
  - `tests/test_propose_correlate.py:804` does not settle the question: its entry goes to `Expenses:Food`.
  - **Decision needed:** either hold a create whose reservation is for a matched line when the matched entry also moves the create's own account, or accept the limit and correct both documents. Proposal 0005 §7 does not cover the case, and the brief puts changes to `correlator.py` out of scope.

- NEEDS-HUMAN [impl] — **No test covers the source-account half of the currency check for an approved row** (`src/autobook/pipeline/disposition.py:410`). The shipped code is correct; only the test is missing. I removed `record.source_account` from `touched`, and both bundle modules stayed green (203 passed). The full suite showed no failure tied to the change either.
  - The behaviour does change. Approve a line of `Assets:Multi` (-100.00) that a rule books to A, then hand over A's line of +100.00. Shipped code: A's line is "counterpart not bookable" and there is no reservation. Mutant: A's line is "pending transfer", and the approved row holds a reservation for A of 100.00.
  - Brief step 3 requires this ("a row whose source, or any source account its postings go to"). Pending rows are covered through their hold; `test_an_account_typed_over_to_other_currencies_reserves_nothing` (`tests/test_propose_correlate.py:911`) varies only the destination. Adding the case above closes the gap.

## Tried and not refuted

- **Evidence.** I re-ran both legs in my own environment. With the fix, 203 passed; with `src/` reverted, 52 failed and 151 passed, the same counts as `gate-logs/C4-verify.log`. The tests go through `cli.main`, the real reader and SQLite. Only case 14 patches `Reading.existing`, as the brief asks.
- **Mutations.** I made 24 single changes to the wiring in `disposition.py`, `cli.py` and `staging.py`. 17 were caught. Of the 7 survivors, one is the finding above. Five I judged equivalent or redundant by reading the code, not by a probe each. The last widens the caught exceptions to `ArithmeticError` (`src/autobook/cli.py:357`), which I consider too minor to raise.
- **Second pairing pass** (`src/autobook/pipeline/disposition.py:455`). I looked for a row whose "ambiguous transfer" reason disappears once the rows behind an approved line are removed, leaving it a `create`. By reading, every row in an ambiguous group carries that reason, so none of the group is removed. A probe with such a group beside an approved line agreed.
- **Approved rows.** One approved line with three candidate lines on the other side keeps its reservation, and all three stay queued.
- **Already disclosed, so not raised again:** the hold ends once an approved first side becomes `applied`, and two sides whose rules do not name each other's account can both be created.
- **Scale.** 2,000 pending lines took about 0.3 s per run.

## Limits of this review

- The live paperless tests were skipped, as they need the test environment.
- Each of my two parallel full-suite runs had one failure in `tests/test_rules_accept.py`, a different test each time. The diff does not touch that module, and it passed three times out of three when run alone, with and without the fix. I did not find the cause.
- My first test run was started inside the target and left ignored `__pycache__` directories there. No tracked file changed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches:** OFX line facts (amount, date, currency and memo, from a counterparty or the converter). They now decide the ledger search, the transfer pairing and the screen, and a memo can choose the rule that names the destination. The ledger's other writers (hand-booked entries, plugin output) now feed `Reading.existing` too. No model, paperless, credential or ledger-write path is touched.

## Findings

- NEEDS-HUMAN [human] — **High on the threat model's scale (a transfer booked from both statements); for now only a proposal, as no writer exists.** `src/autobook/pipeline/disposition.py:400` (`matched`, which takes the row out of the pairing at `src/autobook/pipeline/correlator.py:371`).
  - **Input and who controls it:** the posting dates in two honest statements, plus a transfer the user booked by hand. No attacker is needed.
  - **What goes wrong:** when one side matches the hand-booked transfer, it leaves the pairing. The other side is more than five days from that entry, so its own search finds nothing. It becomes a clean `create` for a transfer the ledger already holds. The screen cannot catch it, because a hand-booked entry has no `autobook-id`. The review shows no warning on that row, and `a` approves it.
  - **Reproducer (run, using the helpers of `tests/test_propose_correlate.py`):** `world.book(4, (A, -10000), (B, 10000))`, then propose `("TOSAVE ONE", -10000, 5)` on A and `("FROMCHECK ONE", 10000, 10)` on B. A's line is `match_existing`. B's line is `create` to `Assets:Checking`, and `decide` approved it.
  - **Controls:** with no hand booking, B's line is "pending transfer". With the entry dated the 5th, both sides match. So booking the transfer by hand removes a protection the pairing would have given.
  - **Not covered by the documented limit:** `.oss-scanner/threat_model.md:648` and `docs/design/architecture/05-building-block-view.md:966` accept this only where the matched entry "does not move the other account". Here it does move B. No test covers the case; `tests/test_propose_correlate.py:804` covers only an entry booked to an expense account.
  - **Decision needed:** the correlator's contract says a matched row is never paired, and `correlator.py` is out of scope beyond its docstring. Either queue a pending row that would reserve the line of a matched row whose entry also moves the pending row's account by its amount (possible in `disposition.py`), or accept the case and widen the documented limit, with #38's second check in mind.

## Checked, no finding

- **Double proposals between staged lines.** I ran 400 randomised three-step sequences over two accounts, with splits, random approvals and typed-over accounts. No pending `create` ever moved an account for a line that an approved row or another `create` already books, leaving out matched rows (the finding above). With `_behind_approved` disabled, 8 of 80 sequences failed, so the check can detect the fault.
- **Memo text and the review file.** The new comment (`src/autobook/pipeline/review_file.py:92`) is fixed text. A memo that imitates it changed no row, and the matched entry's narration did not appear in the review.
- **Stale approvals.** A change of `matched_entry` or `match_source` raises `revision` (`src/autobook/staging.py:1270`), so an older review cannot approve the row. `classify_row` is given only rows from `open_proposals`, which leaves out approved, `chosen` and `rebound` rows.
- **Error text.** `_existing` (`src/autobook/cli.py:352`) replaces the exception's words with a fixed message. The bundle's tests cover both calls to it, and that staging is left unchanged.
- **Odd values.** An amount of -2**63 cents and one of 2**63-1 do not stop the run. A statement in the malformed currency `X.` is rejected at admission, before the search.
- **Resource use.** 4,000 lines took about 1.5 s with transfers on both sides, and 6.2 s against a 5,000-entry ledger. 2,000 lines that each match an entry took 1.6 s. Nothing is out of proportion to the input.
- **Money and boundary.** Amounts stay integer cents, and the pipeline still imports no `beancount`.
- **Known limits, not raised again:** `a` typed over a matched row (#299, #38), an account typed over that is not searched (#317), and `queue` instead of `out_of_scope` (#128).

The shipped `tests/test_propose_correlate.py` passed in my own environment, as did every probe above except the one that shows the finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art by affected path before sign-off. The acceptance cases are falsifiable, but the path-scoped Git query returned only the synthetic base and the brief records only an open-PR check (`brief.md:10`, `brief.md:39`).
- [ ] T5 Judgment — Add a CLI regression that a chosen or rebound match keeps its claim against a later line in the same source. Suppressing those claims left all 203 shipped bundle tests green and let a second line match the same posting in both probe cases (`src/autobook/pipeline/disposition.py:361`, `tests/test_propose_correlate.py:430`).
- [ ] Validation — fitness-to-purpose — Sign off on the per-account claim and single-booking rules in the interim review workflow. A CLI probe confirmed that the warning appears and a typed override still becomes an approved create, with the duplicate check at apply deferred to #38 (`brief.md:68`, `docs/design/architecture/05-building-block-view.md:1684`).
- [ ] **A transfer the user already booked by hand is proposed a second time when the entry is within five days of only one of its two lines.** `src/autobook/pipeline/disposition.py:400` marks the matched side `matched`. It then drops out of the pairing (`src/autobook/pipeline/correlator.py:371`), and its other side is no longer held.
- [ ] **No test covers the source-account half of the currency check for an approved row** (`src/autobook/pipeline/disposition.py:410`). The shipped code is correct; only the test is missing. I removed `record.source_account` from `touched`, and both bundle modules stayed green (203 passed). The full suite showed no failure tied to the change either.
- [ ] **High on the threat model's scale (a transfer booked from both statements); for now only a proposal, as no writer exists.** `src/autobook/pipeline/disposition.py:400` (`matched`, which takes the row out of the pairing at `src/autobook/pipeline/correlator.py:371`).
- [ ] T5 Judgment — Decide whether the prior-art coverage is sufficient for sign-off, since the affected-path issue searches and merged file lists were available but the rejected PR file history could not be verified (`brief.md:39`).
- [ ] **B's side is still proposed as a second booking of A's line once A's line is in the ledger.** `src/autobook/pipeline/disposition.py:479` (`_behind_approved`) holds B's line only while A's row is `approved`. Reproduced through the CLI:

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — T5 Judgment — Add a CLI regression that a chosen or rebound match keeps its claim against a later line in the same source. Suppressing those claims left all 203 shipped bundle tests green and let a second line match the same posting in both probe cases (`src/autobook/pipeline/disposition.py:361`, `tests/test_propose_correlate.py:430`).; **No test covers the source-account half of the currency check for an approved row** (`src/autobook/pipeline/disposition.py:410`). The shipped code is correct; only the test is missing. I removed `record.source_account` from `touched`, and both bundle modules stayed green (203 passed). The full suite showed no failure tied to the change either.. Deferred, not addressed here: 3 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
