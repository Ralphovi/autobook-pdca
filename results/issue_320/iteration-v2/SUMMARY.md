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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (41 of 189 failed), green with it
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

Review of #320, which makes `autobook propose` find existing ledger bookings, pair staged transfers, and screen remaining creates for duplicate transfers.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable staging and review outcomes for the duplicate-booking defect, including the folded prerequisite base, unchanged user decisions, and rollback on a refused read (`brief.md:9`, `brief.md:24`, `brief.md:25`). |
| C2 Reproduction (red pre-fix) | PASS | With the fix stashed and both test files retained, 41 of 189 tests failed on the folded base, including the hand-booked line that remained a create (`tests/test_propose_correlate.py:252`, `gate-logs/C4-verify.log:1288`). |
| C3 Change | PASS | The patch stays within proposal-time disposition, staging and review output, using one ledger load and leaving the ledger reader, writer and review-file specification outside the diff (`src/autobook/cli.py:524`, `src/autobook/pipeline/correlator.py:1`). |
| C4 Verification (red→green) | PASS | The independent Python 3.13 run reproduced 41 failures before the fix and all 189 passing after restoration. The frozen Python 3.14 nox gate and container collection also passed (`gate-logs/C4-verify.log:1290`, `gate-logs/C4-ci.log:162`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Source-account claims let both sides find one ledger entry, and the staged pairing protects a saved approval even when the pending side would otherwise be kept. The patch addresses both duplicate paths directly (`src/autobook/pipeline/correlator.py:196`, `src/autobook/pipeline/disposition.py:447`, `tests/test_propose_correlate.py:675`). |
| T1 Structure | PASS | The CLI owns the stage transaction and hands the pipeline a contract callback across the ledger boundary, so admission and disposition can roll back together (`src/autobook/cli.py:524`, `src/autobook/pipeline/disposition.py:174`). |
| T2 Shape | PASS | The threat model covers the activated duplicate-booking controls and the interim review warning. The warning names no entry, and the path-touch gate recorded the update (`.oss-scanner/threat_model.md:365`, `src/autobook/pipeline/review_file.py:91`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | CLI tests exercised search and screen refusals, verified zero staging changes and redacted stderr, and confirmed that an unexpected error propagates with rollback (`tests/test_propose_correlate.py:853`, `tests/test_propose_correlate.py:870`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Add a CLI regression for a booked entry visible only in an unimported destination account — disabling destination screening left all 189 bundle tests green and let the probe propose a second create (`src/autobook/pipeline/disposition.py:512`, `tests/test_propose_correlate.py:569`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on the per-account match and transfer protections for this release — the review warning is the only protection against a typed-over approval of an existing match until candidate confirmation and apply rechecking land. Confirm prerequisite merge order before landing (`src/autobook/pipeline/correlator.py:196`, `docs/design/architecture/05-building-block-view.md:1680`, `brief.md:28`). |

### Probe evidence

- With synthetic statements, I staged a 105.00 debit from B as applied and booked it into an unimported asset account. I then proposed a 98.00 debit from A whose rule targets that asset account. The patch queued it as `transfer amounts disagree` and retained its destination. With only destination screening disabled in memory, the same probe returned `create` and the 189 shipped tests still passed. The target source was restored and matched the supplied patch.
- A separate two-statement probe matched both sides of a hand-written transfer to the same entry, produced two source-account claims and left no reservation. The shipped match test also exercised `review-file` through the CLI and found the warning immediately above the `?` row. A further CLI probe typed over the warned match and marked it `a`. `decide` recorded the approval and the ledger bytes stayed the same.

### Gate evidence and host limits

- Host collection found 3,808 tests, matching the frozen container collection. The 486 related correlator, review, decision and import-boundary tests passed. The local docs and spelling checks passed, and the cached Ruff version passed on all seven changed Python files. The frozen gate is the evidence for the pinned formatting and lint versions, type and licence checks, and Docker collection.
- The broad local non-live run passed 3,675 tests and skipped Fava, which was absent locally. The sandbox denied loopback sockets to the remaining Paperless cases. The frozen nox gate exercised the full non-live suite and passed all 3,796 selected tests (`gate-logs/C4-ci.log:132`). The sandbox also denied access to the Docker socket. The brief declares no external dependency for the proposal change (`brief.md:33`).

### Prior art and ordering

- I checked changed file paths against merged PRs for the correlator, staging, CLI, review renderer and accompanying docs, then searched for closed unmerged work by path and by proposal behavior. The merged work supplied the primitives. The searches surfaced no abandoned equivalent. The new CLI correlation test is absent from the bundled base. [Review renderer #213](https://github.com/Ralphovi/autobook/pull/213), [existing search #311](https://github.com/Ralphovi/autobook/pull/311), [transfer pairing #312](https://github.com/Ralphovi/autobook/pull/312), [booked-transfer screen #314](https://github.com/Ralphovi/autobook/pull/314)
- The supplied base contains both prerequisite changes. Their upstream PRs were still open drafts at review, so the verified result applies to the folded base. [Bookmark and calendar handling #324](https://github.com/Ralphovi/autobook/pull/324), [proposal classification #325](https://github.com/Ralphovi/autobook/pull/325)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: propose-searches-and-correlates

I ran the bundle's two test modules on a scratch copy of the target: 189 passed. I did not re-run the red leg; `gate-logs/C4-verify.log` shows 41 of 189 failing with the production change reverted, on assertions, with no collection error. The tests go through `cli.main`, the production path. Two findings.

- NEEDS-HUMAN [human] — **B's side is still proposed as a second booking of A's line once A's line is in the ledger.** `src/autobook/pipeline/disposition.py:479` (`_behind_approved`) holds B's line only while A's row is `approved`. Reproduced through the CLI:
  - *Approved, then applied.* A's −100.00 is approved to `Expenses:Food`. B's +100.00, which a rule books to A, is "pending transfer". I then set A's row to `applied` with SQL (no writer exists yet) and put its entry in the ledger. The next `propose` turns B's line into `create` to A, so the hold ends as soon as the first booking is real.
  - *Matched.* A's −100.00 matches a hand-written A/Food entry. B's line is `create` to A.
  - *Ambiguous.* A's line is queued "ambiguous match" on two such entries. B's line is `create` to A.

  Booking B's line moves A by −100.00 a second time for one bank line. The brief's invariant is at most one booking "whether the other evidence is in the ledger or in staging". The screen misses it: B's own account has no entry, and in A the entry comes from A's own line (applied) or has no `autobook-id` (by hand).

  The matched case is disclosed (`.oss-scanner/threat_model.md:647`), and `tests/test_propose_correlate.py:708` asserts the `create` as correct. The applied case is not disclosed. To decide: accept this as a limit, add the applied case to the documents and give it an issue before the writer (#38), or extend the hold to lines of A that the ledger already accounts for.

- NEEDS-HUMAN [impl] — **Three inputs of the pairing and the screen can be broken with no test failing.** I made each change alone. The two bundle modules stayed green, and so did the other test modules that run `propose`. A probe for each passes on the shipped code and fails on the mutant, so the code is right and only the tests are missing.
  - `src/autobook/pipeline/disposition.py:440` and `:457`: `configured` replaced by `sorted(configured)`. The brief requires configuration order. The only test that configures B before A (`tests/test_propose_correlate.py:640`) has an approved side, which decides the result by itself. Add: sources configured B, A, with both sides pending. Expect `FROMCHECK ONE` to be `create` and `TOSAVE ONE` "pending transfer".
  - `src/autobook/pipeline/disposition.py:512`: `"liabilities"` dropped from the screened accounts. The test ledger opens no liability account. Add: an entry created from B's line moves `Liabilities:Card` by +105.00, and a line of A of −98.00 is booked there by a rule. Expect "transfer amounts disagree"; the mutant gives `create`.
  - `src/autobook/pipeline/disposition.py:412`: `== {record.currency}` weakened to "has one currency". Only the several-currencies case is tested for an approved row (`tests/test_propose_correlate.py:772`). Add: a EUR line of A approved to `Assets:Pound` (GBP). Expect no reservation.

Attempted and could not refute:

- **An ambiguous group resolved by the second pairing pass** (`src/autobook/pipeline/disposition.py:457`): by reading, every decidable row of such a group has the same reason, so none is taken out and none becomes `create`.
- **An unrelated approved row of the same amount beside a real transfer**, in both configuration orders: A's transfer side stays `create` and B's is "pending transfer".
- **An approved create over a matched row**: `decide` clears `matched_entry`, so the row takes part in the pairing.
- **A source whose only currency is "X."**, which the `existing` request would refuse: admission rejected the statement in my probe, so no search was built.
- **The other wiring**: mutants of the claims, the unverified set, validated claims, first unapplied line, origins, the approved and matched flags and the revision comparison were all killed.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **OFX line facts** (amount, date, currency; written by the bank, the converter or, for the memo, a counterparty), the **memo** (only through the rule or kNN result it picks), and **ledger entries as loaded** (other writers and plugins; trusted, but may be wrong). The user's approvals in staging are trusted.

**No Critical, High or Medium finding. Nothing here needs a human decision or a rebuild.** Two notes follow, neither blocking.

## Notes

- **Unrated (the threat model's scale has no resource-exhaustion entry), `src/autobook/pipeline/correlator.py:154` and `:232`, reached for the first time through `src/autobook/pipeline/disposition.py:326` (`_search`).** Input: the number of pending lines, set by whoever hands over statements. For every line, the search copies the whole claim list and scans every search result, so its cost grows with the square of the pending lines, while the call holds the store's write transaction.
  - Measured with one synthetic statement of N lines, each matching its own hand-booked entry: 500 lines 0.15 s, 1000 0.46 s, 2000 1.7 s, 4000 6.4 s. The base takes 0.36 s for 4000. Lines that match nothing cost less: 8000 took 2.4 s, against 0.37 s on the base.
  - Matched rows stay `pending` until #299 and are searched again on every run, so importing several years of already-booked history builds this up.
  - It gives no wrong result, and a normal monthly statement is unaffected. `correlator.py` is out of the brief's scope beyond its docstring, so this suits a follow-up issue (index claims by account and currency, and results by search), not a change here.
- **Documentation only, `.oss-scanner/threat_model.md:55-61`.** The staging-store paragraph still says that `propose` writes only the classification columns of a proposal, that `matched_entry` and `match_source` are written by `decide`, and that the section 11 tables it does not list are empty. `propose` now writes both match columns and `transfers_pending`. The later paragraph at `:632` is correct, so the file contradicts itself. Worth fixing when the file is next edited.

## What I checked

I ran the patched target and the pre-fix base in a scratch environment, on synthetic data only.

- **A transfer booked from both statements (High if broken), including the two double-booking findings of round 1.** I ran 150 random sequences through `cli.main`: two accounts in either configuration order, equal and unequal amounts, plain and split rules, and approvals as proposed, typed over to an expense account, or typed over to the other account. No pending create was left that moves another live row's account by that row's amount within the window, or the reverse. The same check finds 25 such pairs on the base, so it does detect the defect. It does not cover sides with different amounts where only one is proposed into the other's account; the threat model already lists that as a limit of the pairing.
- **Approved rows.** `_pair` and `_behind_approved` (`disposition.py:427`, `:479`) keep an approved row's reservations and queue the pending row behind it. Tests cover the attacker-reachable cases, among them a line approved elsewhere, a split, and an unrelated later line.
- **Approval of a matched row.** Marking `a` with the account left as `(none)` is refused (exit 5). An account typed over it is approved and clears the match, so the row does count in the pairing. That is the behaviour the human settled on 2026-12-24.
- **Extreme values.** Amounts of -2^63 and 2^63-1 cents run cleanly (exit 0). Zero amounts, the calendar's last day and a configured currency no ledger can name are covered by the patch's tests.
- **Review-file forgery.** The new comment (`review_file.py:92`, `:516`) is fixed text on its own comment line and holds nothing from a memo or the ledger.
- **Privacy.** The refusal (`cli.py:109`, `:352`) is fixed text and drops the original exception with `from None`; the test checks that memo, name, account and amount do not appear. Staging gains only a content hash or an `autobook-id`. Nothing new reaches a model backend or a log.
- **Money and boundaries.** Amounts stay integer cents, no float is introduced on a monetary path, and `beancount` is not imported outside the ledger package. The diff writes no ledger file.
- **Atomicity.** The match columns and reservations are written in `propose`'s one transaction. The tests compare staging before and after a failed search and a failed screen, and find it unchanged.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T5 Judgment — Add a CLI regression for a booked entry visible only in an unimported destination account — disabling destination screening left all 189 bundle tests green and let the probe propose a second create (`src/autobook/pipeline/disposition.py:512`, `tests/test_propose_correlate.py:569`).
- [ ] Validation — fitness-to-purpose — Sign off on the per-account match and transfer protections for this release — the review warning is the only protection against a typed-over approval of an existing match until candidate confirmation and apply rechecking land. Confirm prerequisite merge order before landing (`src/autobook/pipeline/correlator.py:196`, `docs/design/architecture/05-building-block-view.md:1680`, `brief.md:28`).
- [ ] **B's side is still proposed as a second booking of A's line once A's line is in the ledger.** `src/autobook/pipeline/disposition.py:479` (`_behind_approved`) holds B's line only while A's row is `approved`. Reproduced through the CLI:
- [ ] **Three inputs of the pairing and the screen can be broken with no test failing.** I made each change alone. The two bundle modules stayed green, and so did the other test modules that run `propose`. A probe for each passes on the shipped code and fails on the mutant, so the code is right and only the tests are missing.
- [ ] T5 Judgment — Decide whether the prior-art coverage is sufficient for sign-off, since the affected-path issue searches and merged file lists were available but the rejected PR file history could not be verified (`brief.md:39`).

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Add a CLI regression for a booked entry visible only in an unimported destination account — disabling destination screening left all 189 bundle tests green and let the probe propose a second create (`src/autobook/pipeline/disposition.py:512`, `tests/test_propose_correlate.py:569`).; **Three inputs of the pairing and the screen can be broken with no test failing.** I made each change alone. The two bundle modules stayed green, and so did the other test modules that run `propose`. A probe for each passes on the shipped code and fails on the mutant, so the code is right and only the tests are missing.. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
