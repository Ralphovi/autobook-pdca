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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (27 of 174 failed), green with it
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

Review `autobook propose` ledger matching, transfer pairing and screening to prevent duplicate booking proposals.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable staging and review outcomes for existing entries, transfer counterparts, protected rows and whole-run refusal (`brief.md:10`). |
| C2 Reproduction (red pre-fix) | PASS | With the fix stashed, the CLI left the hand-booked line unmatched and produced 27 assertion failures across 174 tests (`tests/test_propose_correlate.py:250`, `review-red.log:803`). |
| C3 Change | FAIL | A CLI probe observed full destination classification for a row that was subsequently matched, violating the required search-first order (`src/autobook/pipeline/disposition.py:222`, `AGENTS.md:374`). |
| C4 Verification (red→green) | PASS | Restoring the fix produced 174 of 174 bundle passes, and the frozen logs show the full configured gate and container collection passing (`review-green.log:4`, `gate-logs/C4-ci.log:162`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve search holds when a row has no proposed posting, because pairing masked both an ambiguous match and a duplicated ledger ID as “pending transfer” in CLI probes (`src/autobook/pipeline/disposition.py:383`, `src/autobook/pipeline/disposition.py:239`). |
| T1 Structure | PASS | Admission, ledger matching and staging share a transaction and a single loaded ledger passed through the existing contract boundary (`src/autobook/cli.py:524`, `src/autobook/book/reader.py:256`). |
| T2 Shape | PASS | The threat model covers the new staging and review surface, and the local boundary tests and fixed-text review notice check passed (`.oss-scanner/threat_model.md:628`, `tests/test_propose_correlate.py:259`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The refusal tests exercise both ledger lookups and confirm that an exactness or type failure rolls back staging and emits a fixed message (`tests/test_propose_correlate.py:680`, `src/autobook/cli.py:352`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether the prior-art coverage is sufficient for sign-off, since the affected-path issue searches and merged file lists were available but the rejected PR file history could not be verified (`brief.md:39`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on the per-account claims and one-booking behavior, including whether the interim review warning gives users enough context before match confirmation ships (`brief.md:68`, `src/autobook/pipeline/review_file.py:92`). |

**CLI probes.** A B-side line with no classifier proposal started with “ambiguous match” for two ledger candidates. Adding an A-side transfer reservation changed B's reason to “pending transfer.” The same sequence suppressed the duplicated-ID warning with one matching entry in the window and another entry sharing its ID outside the window. A separate probe recorded a call to destination classification on a hand-booked line and confirmed that the final disposition was `match_existing`. The probes exercised the actual CLI, ledger reader and staging store (`review-probe.log:26`, `review-probe.log:52`, `review-probe.log:84`).

**Prior art and base.** The disposable checkout held a synthetic single-commit folded base. Both prerequisite interfaces were present, the stash was restored, and the reversed-patch check passed. The closed-issue search by affected filename surfaced the completed pairing and screening briefs. Changed-file lists for the merged admission, matching, pairing and screening PRs corroborated the existing implementation surfaces. The rejected PR search returned no candidate and could not establish complete path coverage. [#165](https://github.com/Ralphovi/autobook/pull/165), [#311](https://github.com/Ralphovi/autobook/pull/311), [#312](https://github.com/Ralphovi/autobook/pull/312), [#314](https://github.com/Ralphovi/autobook/pull/314).

**Rerun environment.** The independent bundle used Python 3.13 and cached runtime packages. Docs, spelling, import-boundary tests, licence-checker tests and Ruff checks on the changed Python files passed. Ruff 0.15.0 reported one formatting difference in the untouched `tests/test_admission.py` during the whole-tree check. Local collection found 3,793 tests with Fava unavailable (`review-collect.log:3796`). The local non-live run passed 3,660 tests and hit socket permission errors in 118 Paperless tests (`review-suite.log:4425`, `tests/test_paperless.py:116`). The Docker socket was also denied. The frozen logs show the configured Ruff version passing, 3,781 host tests passing with Fava exercised, and collection succeeding in the built container (`gate-logs/C4-ci.log:14`, `gate-logs/C4-ci.log:55`, `gate-logs/C4-ci.log:131`, `gate-logs/C4-testenv-collect.log:10`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: propose-searches-and-correlates

**Refuted in part.** The red→green evidence holds. The invariant "of one real movement, `propose` proposes at most one booking" does not hold when one side is already `approved`. I reproduced two failing cases through `cli.main`, in a scratch copy of the target.

## Findings

- NEEDS-HUMAN [impl] — **An approved line and a pending create can both book the same movement.** `src/autobook/pipeline/disposition.py:453` (`_two_sides`) requires each row to post into the other's account. The pairing also queues a row that a kept row only *reserves*. If that reserved row is `approved`, its "pending transfer" result is dropped, because nothing is written to an approved row, and `_behind_approved` (`:434`) does not hold the pending row.
  - Failing case, with the module's own `RULES`: `propose` A "GROCER ONE" −100.00 on day 5, which a rule books to `Expenses:Food`, and approve it with `a`. Then `propose` B "FROMCHECK ONE" +100.00 on day 6, which a rule books to A.
  - Result: B's line is `create` to `Assets:Checking` and reserves (A, −10000), the line already approved. `review-file` and `decide` then approve it too, so A's single −100.00 is booked twice.
  - With both rows pending, A's line is correctly queued "pending transfer". Only the approved case leaks.
  - It also happens when a rule named B and the user typed `Expenses:Food` over it, if B's line posts to A. `tests/test_propose_correlate.py:590` covers only a B line that posts to `Expenses:Fees`.
  - `docs/design/architecture/05-building-block-view.md:962` says two sides are caught "if a kept row's postings there add up to the other's amount". That is untrue here.
  - Suggested fix: also hold a pending create whose reservation covers an approved row's line, and add this case as a test.

- NEEDS-HUMAN [impl] — **An approved transfer loses its reservation when an unrelated line arrives, and its real second side becomes `create`.** `src/autobook/pipeline/disposition.py:423` accepts a `queue` result for an approved row, and such a row reserves nothing, although it will still be booked. `_behind_approved` (`:434`) looks only at pending rows the pairing *keeps*, so it misses this.
  - Failing case, extending criterion 10 (`tests/test_propose_correlate.py:552`): approve A "TOSAVE ONE" −100.00 to B, then `propose` B "OTHER ONE" +100.00, which a rule books to `Expenses:Fees`. It is "pending transfer", as required. Then `propose` B "FROMCHECK X" +90.00 on day 7.
  - Result: X and the approved row pair as "transfer amounts disagree", `transfers_pending` is empty, and "OTHER ONE" changes to `create` to `Expenses:Fees` while A's transfer is still approved. B's +100.00 is then proposed for a second booking.
  - From reading the code, "ambiguous transfer" and "counterpart not bookable" on an approved row drop its reservation the same way. I ran only the "amounts disagree" case.
  - Suggested fix: an approved, eligible row's reservations should stand whatever the pairing says of it.

- NEEDS-HUMAN [impl] — **Three inputs wired up by this patch can be broken without any test failing.** I made each change below on its own, and all 174 tests in the two bundle files still passed. A probe test for each showed that the change does alter behaviour. The shipped code is correct in all three.
  - `src/autobook/pipeline/disposition.py:339`: dropping only the claims of the *searched* rows. An ordinary line then cannot take, in the same run, the entry a new trade rule has just released. `tests/test_propose_correlate.py:387` has no second line to show it.
  - `src/autobook/pipeline/disposition.py:492`: passing `[]` for `store.validated_claims()`. A transfer already applied on both sides then queues later creates in B within five days as "transfer amounts disagree".
  - `src/autobook/pipeline/disposition.py:494`: passing `{}` for `origins`. Any entry created from A's own line then queues A's other same-sign creates within five days.

## Attempted and not refuted

- **Red→green evidence.** Reproduced independently: 174 passed with the fix, and 27 failed / 147 passed with the five `src` files reverted, the same counts as `gate-logs/C4-verify.log`. The tests run the production path through `cli.main` and read staging back with SQL. Only the failure tests patch `Reading.existing`, as criterion 14 asks.
- **Other mutations are caught.** Tests fail when the claims are not dropped at all, when `first_unapplied` is emptied, and when any of the three eligibility conditions (`not queued`, `one_currency`, trade line) is removed.
- **Create typed over a matched row.** `decide` clears `matched_entry` on approval (`src/autobook/pipeline/decide.py:398`), so the approved row does enter the pairing.
- **Size.** 3,000 lines with distinct amounts in one statement took about 0.5 s.
- **Unwarranted claim.** The C4 pass is sound for the cases tested, but it does not show that the brief's invariant holds. Every approved-side test uses either reciprocal postings or a B line that does not post to A, and none adds a further B line after the approval.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **OFX lines** (amount, date, currency and memo, which now decide the ledger search, the pairing and the screen), **entries of the loaded ledger** (other writers and plugins), and the **typed-over account of a saved review**, read back from staging.

## Findings

- NEEDS-HUMAN [impl] — **High** (a transfer proposed for booking from both statements), `src/autobook/pipeline/disposition.py:453` (`_two_sides`, used by `_behind_approved` at `:434`; the result is dropped at `:239`).
  - **Input and who controls it:** two ordinary OFX lines of one transfer. No attacker is needed: the first side's rule, or the user, names an expense account. The first side's memo is counterparty text and can steer that rule.
  - **What goes wrong:** the pairing keeps a pending create whose reservation names an *approved* line, and answers "pending transfer" for the approved line (`src/autobook/pipeline/correlator.py:392`, `:402`). That answer cannot be written to an approved row, so it is dropped. The guard for this case only fires when *each* side posts into the other's account. An approved side booked to an expense account does not, so the pending side stays `create`. One movement in A then has two bookings, and A would move by -200.00 for a 100.00 payment.
  - **Shown by** (run against the target with the patch's own `Ledger` fixture and `RULES`):
    ```python
    world.proposed(world.lines(A, ("GROCER ONE", -10000, 5)))
    world.approve_one("GROCER ONE")                 # approved to Expenses:Food
    world.proposed(world.lines(B, ("FROMCHECK ONE", 10000, 6)))
    # actual: FROMCHECK ONE is pending / create / Assets:Checking, and transfers_pending
    # holds (Assets:Checking, -10000) for it, although that line is approved elsewhere
    ```
    Control: without the `approve_one` call, `GROCER ONE` is queued as "pending transfer", so only one side is bookable. Approval alone removes the protection. A split posting into A (`PARTS ONE` +101.00: fee 1.00, rest A) gives the same result as `create_split`.
  - **Mitigation today:** nothing writes to a ledger yet, the pending row is shown as `?`, and apply is designed to screen again (#38). The threat model's new text covers only "the approved side of the same transfer", and this case is not among its limits.
  - **Fix direction:** also queue a pending row that the pairing keeps when one of its reservations is for an approved row the pairing does not keep. This does not conflict with brief case 11, where B's line posts to an expense account and reserves nothing in A.

- NEEDS-HUMAN [impl] — **Test gap for the finding above**, `tests/test_propose_correlate.py:590`. `test_an_account_typed_over_away_from_a_source_holds_nothing` covers an approved expense side only where B's line is also booked to an expense account (`FEES`). No test has B's line posting back into A, which is the case that books twice. Add the reproducer above, and its split variant, asserting that B's line is queued.

## Checked, no finding

- **Match over-typed as a create:** a matched row approved with B typed over it loses its `matched_entry`, reserves its counterpart, and B's line is "pending transfer".
- **Extreme amounts:** a line of -2^63 cents is staged and searched without a crash; the search limit includes it.
- **Resource use:** 4,000 unmatched lines took 0.7 s. 3,000 lines that each match an entry took 3.6 s, against 0.5 s for 1,000, so growth is roughly quadratic. 1,000 transfer pairs took 0.4 s. Not out of proportion at realistic statement sizes.
- **Privacy:** the new refusal is fixed text raised `from None`; the review comment is fixed text and names no entry; the new queue reasons are fixed text. The new test data is synthetic.
- **SQL:** `ids_with_status` interpolates only `?` marks; statuses are bound.
- **Approval binding:** a change of `matched_entry` or `match_source` raises `revision`, so an older review cannot approve the row.
- **Boundary and money:** no `beancount` import outside the ledger package, no ledger write, no network call and no float on an amount in the changed lines.

Not re-raised, because the brief or the threat model settles them: a create typed over a matched row (#299, #38), no search for a typed-over account (#317), `queue` instead of `out_of_scope` (#128), and a first side already *applied* as an expense, which the screen does not find by design.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Preserve search holds when a row has no proposed posting, because pairing masked both an ambiguous match and a duplicated ledger ID as “pending transfer” in CLI probes (`src/autobook/pipeline/disposition.py:383`, `src/autobook/pipeline/disposition.py:239`).
- [ ] T5 Judgment — Decide whether the prior-art coverage is sufficient for sign-off, since the affected-path issue searches and merged file lists were available but the rejected PR file history could not be verified (`brief.md:39`).
- [ ] Validation — fitness-to-purpose — Sign off on the per-account claims and one-booking behavior, including whether the interim review warning gives users enough context before match confirmation ships (`brief.md:68`, `src/autobook/pipeline/review_file.py:92`).
- [ ] **An approved line and a pending create can both book the same movement.** `src/autobook/pipeline/disposition.py:453` (`_two_sides`) requires each row to post into the other's account. The pairing also queues a row that a kept row only *reserves*. If that reserved row is `approved`, its "pending transfer" result is dropped, because nothing is written to an approved row, and `_behind_approved` (`:434`) does not hold the pending row.
- [ ] **An approved transfer loses its reservation when an unrelated line arrives, and its real second side becomes `create`.** `src/autobook/pipeline/disposition.py:423` accepts a `queue` result for an approved row, and such a row reserves nothing, although it will still be booked. `_behind_approved` (`:434`) looks only at pending rows the pairing *keeps*, so it misses this.
- [ ] **Three inputs wired up by this patch can be broken without any test failing.** I made each change below on its own, and all 174 tests in the two bundle files still passed. A probe test for each showed that the change does alter behaviour. The shipped code is correct in all three.
- [ ] **High** (a transfer proposed for booking from both statements), `src/autobook/pipeline/disposition.py:453` (`_two_sides`, used by `_behind_approved` at `:434`; the result is dropped at `:239`).
- [ ] **Test gap for the finding above**, `tests/test_propose_correlate.py:590`. `test_an_account_typed_over_away_from_a_source_holds_nothing` covers an approved expense side only where B's line is also booked to an expense account (`FEES`). No test has B's line posting back into A, which is the case that books twice. Add the reproducer above, and its split variant, asserting that B's line is queued.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve search holds when a row has no proposed posting, because pairing masked both an ambiguous match and a duplicated ledger ID as “pending transfer” in CLI probes (`src/autobook/pipeline/disposition.py:383`, `src/autobook/pipeline/disposition.py:239`).; **An approved line and a pending create can both book the same movement.** `src/autobook/pipeline/disposition.py:453` (`_two_sides`) requires each row to post into the other's account. The pairing also queues a row that a kept row only *reserves*. If that reserved row is `approved`, its "pending transfer" result is dropped, because nothing is written to an approved row, and `_behind_approved` (`:434`) does not hold the pending row.; **An approved transfer loses its reservation when an unrelated line arrives, and its real second side becomes `create`.** `src/autobook/pipeline/disposition.py:423` accepts a `queue` result for an approved row, and such a row reserves nothing, although it will still be booked. `_behind_approved` (`:434`) looks only at pending rows the pairing *keeps*, so it misses this.; **Three inputs wired up by this patch can be broken without any test failing.** I made each change below on its own, and all 174 tests in the two bundle files still passed. A probe test for each showed that the change does alter behaviour. The shipped code is correct in all three.; **High** (a transfer proposed for booking from both statements), `src/autobook/pipeline/disposition.py:453` (`_two_sides`, used by `_behind_approved` at `:434`; the result is dropped at `:239`).; **Test gap for the finding above**, `tests/test_propose_correlate.py:590`. `test_an_account_typed_over_away_from_a_source_holds_nothing` covers an approved expense side only where B's line is also booked to an expense account (`FEES`). No test has B's line posting back into A, which is the case that books twice. Add the reproducer above, and its split variant, asserting that B's line is queued.. Deferred, not addressed here: 1 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
