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
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (83 of 247 failed), green with it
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

Review whether `autobook propose` recognizes existing ledger entries and holds the second side of a transfer before offering a duplicate booking.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The fourteen CLI cases specify the observable staging, review-file and rollback outcomes on the folded prerequisite base (`brief.md:10`, `brief.md:25`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, the hand-booked line still staged as `create` with no match. The independent run produced 83 assertion failures and 164 passes (`tests/test_propose_correlate.py:317`, `gate-logs/C4-verify.log:94`). |
| C3 Change | PASS | The change stays within the proposal transaction, staging results and the interim review notice. The disposition step consumes the loaded ledger through its existing typed interface (`src/autobook/cli.py:524`, `src/autobook/pipeline/disposition.py:174`, `src/autobook/pipeline/review_file.py:515`). |
| C4 Verification (red→green) | PASS | Restoring the patch took the same 247 tests from 83 failures to 247 passes locally. The frozen logs also record a clean nox gate and 3,866 imports collected in the test image (`gate-logs/C4-verify.log:2892`, `gate-logs/C4-ci.log:164`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Searching the source before classification handles existing bookings, and recalculating account-scoped claims and reservations lets edited entries and approved transfers affect the same run (`src/autobook/pipeline/disposition.py:230`, `src/autobook/pipeline/disposition.py:357`, `src/autobook/pipeline/disposition.py:449`). |
| T1 Structure | PASS | The typed reader boundary and single staging transaction keep ledger reads, proposal decisions and persisted results under their existing owners (`src/autobook/cli.py:524`, `src/autobook/pipeline/disposition.py:184`, `src/autobook/staging.py:1270`). |
| T2 Shape | PASS | The threat model covers changed match and approval behavior, and the CLI tests confirm that search and screen refusals roll back the store and suppress private exception text (`.oss-scanner/threat_model.md:629`, `tests/test_propose_correlate.py:1288`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Both request phases use one ledger load. The local run passed 1,160 related tests, including the import boundary, amount and currency checks, reservations, bookmarks, and review privacy (`src/autobook/cli.py:528`, `src/autobook/book/reader.py:256`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm that #318 and #319 land before this slice merges — both prerequisite PRs are open drafts, and the verified base already includes both (`brief.md:25`, `brief.md:28`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether provisional account-scoped matches and transfer holds suffice for the interim review workflow — a typed-over `a` can still approve a duplicate before #299 and the #38 apply-time safeguards (`brief.md:68`, `tests/test_propose_correlate.py:595`, `.oss-scanner/threat_model.md:642`). |

### Evidence

- The target accepted the reverse-patch check before and after the stash cycle. The independent runs used Python 3.13 with cached Beancount and scikit-learn. The documentation, spelling, and licence-checker tests passed locally, as did Ruff 0.15.0 on the changed Python files. The frozen nox log supplies the pinned Ruff, type-checking, full suite and installed-dependency licence results (`gate-logs/C4-ci.log:14`, `gate-logs/C4-ci.log:145`, `gate-logs/C4-ci.log:164`).
- Local collection reached 3,866 tests with the Fava module excluded because Fava was unavailable. The Docker daemon was inaccessible locally. The frozen image build and collection are the evidence for the test-environment gate (`gate-logs/C4-testenv-collect.log:10`). The brief declares no external service dependency for the fix (`brief.md:33`).
- I cross-checked the ten affected paths against the changed-file lists of 65 recent merged PRs and all three open PRs. Two searches for closed, unmerged PRs returned zero. Merged history includes the correlator, staging and architecture work in #311, #312 and #314. The open overlaps are the declared prerequisites, including the classification tests in #325. The new correlation test file had no hit in the reviewed history. [#311](https://github.com/Ralphovi/autobook/pull/311) [#312](https://github.com/Ralphovi/autobook/pull/312) [#314](https://github.com/Ralphovi/autobook/pull/314) [#324](https://github.com/Ralphovi/autobook/pull/324) [#325](https://github.com/Ralphovi/autobook/pull/325)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: propose-searches-and-correlates (iteration 4)

**Result: the red→green evidence holds, and I found no case where the patch breaks its success criterion.** One finding needs a human scope decision. Paths are relative to `$PDCA_TARGET`; everything ran in a scratch copy, on Python 3.13.

## Finding

- NEEDS-HUMAN [human] — **A transfer side is still proposed as `create` when its counterpart line is queued "ambiguous match", because the ledger may already hold the transfer.** `src/autobook/pipeline/disposition.py:263` and `:422` make the ambiguous line ineligible, but the pairing then queues the other side only if the ambiguous line's own proposal points at it.
  - Reproduced through `cli.main`:
    - The ledger holds a hand-booked transfer A→B of 100.00 on 11 January, and a separate +100.00 into B on 9 January.
    - A's line is `TOSAVE` −100.00 on 5 January. The transfer is six days away, outside the search window.
    - B's line is +100.00 on 10 January.
  - Result: B's line is `queue` "ambiguous match". A's line is an ordinary `create` into B, with a reservation and no comment. Approving it would book the transfer a second time.
  - The outcome depends on what classifies B's line. If a rule books it to A, A's line is "counterpart not bookable". If nothing matches, or a rule books it to an income account, A's line is `create`.
  - The brief asks for the pairing as built, so this is not a slip by the builder. It does strain the brief's invariant ("at most one booking, whether the other evidence is in the ledger or in staging").
  - It is the same kind of gap as the documented one for a *matched* first side, which may be among the findings already deferred. The documented limits (`.oss-scanner/threat_model.md:648`, `docs/design/architecture/05-building-block-view.md:965`) say only "matched an entry", so they do not cover this case. `tests/test_propose_correlate.py:448` asserts the reservations of such creates, so the suite fixes the behaviour.
  - To decide: accept it and widen the two limits, or queue a create whose reservation is for a line the search queued.

## Attempted to refute; could not

- **The red→green proof.** With `src/` reverted, 83 of 247 tests fail; with the fix, all 247 pass. Both match `gate-logs/C4-verify.log`. The red failures are assertions on staged rows, reservations or calls to the ledger, plus one `IndexError`, not import or collection errors. The tests call `cli.main` and read SQLite; only case 14 patches `Reading.existing`, as the brief asks.
- **Weak tests, the reason for rounds 1 to 3.** I made 56 single-change mutants of `disposition.py`, `cli.py`, `staging.py` and `review_file.py`; 54 were killed. From reading the code, the two survivors do not change behaviour:
  - Dropping `not queued` at `disposition.py:422`: the other two conditions, or the removed-source check, already cover each such row.
  - Treating a `chosen` or `rebound` row as unmatched: it has no postings in either case, and nothing is written to it.
- **Double booking, repeat runs and order.** 8,000 random worlds passed, half of them with frequent approvals. They mixed hand-booked entries, splits, trade rules, a source with two currencies, and approved or applied rows.
  - No pending create shared an exact-amount movement with another create or an unmatched approved row.
  - No entry was claimed twice for one account, and a second run changed nothing.
  - Where nothing had been decided, a fresh store given the same files in another order gave the same dispositions.
  - The same check does fail on mutants that remove the approved-row protection. It does not cover rows matched to the ledger, which is where the finding above lies.
- **The second pairing pass** (`disposition.py:427`). I looked for a row that keeps an "ambiguous transfer" reason in the first pass and becomes `create` in the second. There is none: every row of such a group is ambiguous, so none of them is taken out.
- **Cost on a large ledger.** 1,000 pending lines against 13,000 entries took about one second.

The other gate results I read (`C4-ci`, `T2-threat-model`) are consistent with their logs. I did not re-run the full `nox` gate.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory)

**Attacker-reachable inputs this diff touches:** OFX line dates, amounts, currencies and memos (counterparty, converter); ledger entries, `autobook-id` values and bookmarks (the ledger's other writers); the approved account or split of an earlier review file, now read by the pairing.

**No finding.** No NEEDS-HUMAN item from this lens.

## What I checked

Paths are under `$PDCA_TARGET`. "Probe" means I ran it through `cli.main` on synthetic data, with the shipped code.

- **A stale review approving a changed row.** `src/autobook/staging.py:1270` now raises the revision on a change of `matched_entry` or `match_source`. Probes: a review saved before the line was found in the ledger, and one saved before its other side made it "pending transfer", are both refused by `decide` with exit 3. Nothing was recorded.
- **Booking one movement twice.** I read the search, the pairing and the hold behind approved rows (`src/autobook/pipeline/disposition.py:326`, `:427`, `:479`) and the screen (`:499`).
  - The search leaves out only the claims of the open rows it decides again. Claims of approved, applied, chosen and rebound rows stay (`:357-361`).
  - A search or window the ledger does not answer raises an error; it does not count as "no match".
  - The cases I found where a second side is still a `create` are the ones the threat model hunk already lists as limits.
- **Marking `a` on a matched or paired row.** Probe: `a` on a matched row with no account typed is refused (exit 5). `a` on both sides of a pair is accepted by `decide`, but the review shows the second as queued, "pending transfer". Holding it back at apply is the writer's job (#38), as is a create typed over a match (settled in the brief, #299).
- **Memo text forging a review row or comment.** The new comment is a constant (`src/autobook/pipeline/review_file.py:92`), and the queue reasons this diff adds are fixed text. Probe: a memo with a line break and a fake row ID added no row.
- **Personal data in messages.** The new refusal is a fixed text raised `from None` (`src/autobook/cli.py:352`), so the exception's amount, file and line are not passed on. No log or model call is added.
- **Odd ledger content.** Probes: a non-Autobook or integer `autobook-id`, a duplicated ID, an elided amount, an empty transaction, a sub-cent amount, a `pad`, a cost posting, control characters in a payee or narration, and malformed bookmarks. None raised a traceback or produced a wrong match. The duplicated ID and the cost posting were queued. One file with a value-less `custom` directive next to a malformed bookmark was refused at load (exit 2), before the new code runs.
- **Resource use.** Probes: 4,000 distinct lines took 0.8 s (0.3 s before the patch); 2,000 lines against 20,000 entries took 2.2 s; 3,000 lines that all match took 3.7 s. Growth with the number of matched rows is worse than linear, but not out of proportion at these sizes.
- **Money, boundary, dependencies.** Amounts stay integer cents. The diff adds no `beancount` import outside the ledger package, no new program or connection, and no dependency.
- **Test coverage of the hostile cases.** `tests/test_propose_correlate.py` covers ambiguous and duplicated entries, approved first sides (split and typed over), removed and multi-currency sources, bookmarks and the refusal text. Its `propose` helper also asserts after each call that decided rows are unchanged and that no reserved line is itself to be booked. Its tests passed when I ran them. I did not run `tests/test_propose_classify.py`; the frozen `C4-verify` log shows both modules green (247 passed).

## Limits of this review

The writer is not built, so nothing here could be exercised as far as a ledger write. I judged proposals and staged approvals only.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm that #318 and #319 land before this slice merges — both prerequisite PRs are open drafts, and the verified base already includes both (`brief.md:25`, `brief.md:28`).
- [x] Validation — fitness-to-purpose — Decide whether provisional account-scoped matches and transfer holds suffice for the interim review workflow — a typed-over `a` can still approve a duplicate before #299 and the #38 apply-time safeguards (`brief.md:68`, `tests/test_propose_correlate.py:595`, `.oss-scanner/threat_model.md:642`).
- [x] **A transfer side is still proposed as `create` when its counterpart line is queued "ambiguous match", because the ledger may already hold the transfer.** `src/autobook/pipeline/disposition.py:263` and `:422` make the ambiguous line ineligible, but the pairing then queues the other side only if the ambiguous line's own proposal points at it.
- [x] T5 Judgment — Decide whether the prior-art coverage is sufficient for sign-off, since the affected-path issue searches and merged file lists were available but the rejected PR file history could not be verified (`brief.md:39`).
- [x] **B's side is still proposed as a second booking of A's line once A's line is in the ledger.** `src/autobook/pipeline/disposition.py:479` (`_behind_approved`) holds B's line only while A's row is `approved`. Reproduced through the CLI:
- [x] C1 Spec — Confirm prior art by affected path before sign-off. The acceptance cases are falsifiable, but the path-scoped Git query returned only the synthetic base and the brief records only an open-PR check (`brief.md:10`, `brief.md:39`).
- [x] **A transfer the user already booked by hand is proposed a second time when the entry is within five days of only one of its two lines.** `src/autobook/pipeline/disposition.py:400` marks the matched side `matched`. It then drops out of the pairing (`src/autobook/pipeline/correlator.py:371`), and its other side is no longer held.
- [x] **High on the threat model's scale (a transfer booked from both statements); for now only a proposal, as no writer exists.** `src/autobook/pipeline/disposition.py:400` (`matched`, which takes the row out of the pairing at `src/autobook/pipeline/correlator.py:371`).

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
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
- Transfer's second side is still `create` when its first side is matched, ambiguous or applied; fix or decide before the writer (#38), and document the ambiguous case.
