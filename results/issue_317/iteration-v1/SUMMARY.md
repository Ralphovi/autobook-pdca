# Result — issue 317 / propose-again-with-typed-account

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: When the user types another account over a proposed one and `decide` cannot approve that yet, the next `autobook propose` proposes the row with the typed account, after the same checks as any proposal. The next review shows that account, and `a` approves it unchanged. Today every review shows the old proposal again.
- Success criterion: A new test module runs `autobook propose`, `review-file` and `decide` (through `cli.main`) on synthetic statements, a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging with plain SQL. A and B are EUR sources, M is a source with EUR and GBP. Rule R books line X of A to `Expenses:Food`. A **kept edit** is a `pending` row whose `human_correction` holds a `saved` destination. *Falsifiability* says how a test makes one.
  1. **Proposed again.** B is typed over on X and the edit is kept. After the next `propose`, X is `pending` and `create` with `proposed_account` = B and a higher `revision`; `method`, `rule_id` and `human_correction` are unchanged. `review-file` shows B with `?` and no `rule` comment. `a` on it, unedited, gives `approved` with `approved_account` = B.
  2. **An older review.** The review written before that `propose` exits 3 in `decide`, and nothing is recorded.
  3. **The correction is kept, and counted once.** From the first `decide` through the approval in 1, `rule_corrections` holds 1 for R. After the approval `human_correction` still holds `proposed` = `Expenses:Food` and `saved` = B, `Store.rule_corrected(R)` still returns the row, and `decide.corrected_rows` returns it with destination B.
  4. **Stable.** Another `propose` with nothing changed changes no column of any proposal (`ts` aside), no reservation and no count. The same holds for X after R gets another target, and after R is removed.
  5. **Transfers.**
     - B's matching line Y, which a rule books to an expense account, is staged: X is `create` with a reservation in `transfers_pending`, and Y is `queue` with "pending transfer".
     - The ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of B, which moves A and B at another amount than X's: X is `queue` with "transfer amounts disagree", and B is still its `proposed_account`.
     - M is typed over instead of B: X is `queue` with the base's "account has more than one currency" and holds no reservation, and M is still proposed.
  6. **An entry that fits X in A.** The second point was settled by the human (*Open questions*, 3).
     - It also moves B: X is `match_existing` with that entry, as on the base, and `human_correction` stays. After the entry is deleted from the ledger, the next `propose` proposes B again.
     - It moves an expense account and not B: X is `queue` with a fixed reason that says the ledger already holds an entry of this amount, with B proposed and `matched_entry` and `match_source` NULL. This also holds where X was matched to that entry before B was typed over. Another line of A that fits the entry is matched to it in the same run.
     - From there, the expense account of that entry is typed over B. Where that edit is **kept**, the next `propose` matches X to the entry. Where `a` approves it at once (the review holds no `shown`), X is an approved create, as on the base: a guard that pins the known limit.
     - Two entries fit: "ambiguous match", with B proposed.
  7. **How the edit ends or changes,** each starting from X proposed with B:
     - `Expenses:Food` typed back, in a review that holds `shown` for X: X is `pending`, `human_correction` holds no `saved`, and the next `propose` classifies X like any row (after R got another target: the new target) and sets the column to NULL. In a review without `shown`, X is `approved` with `Expenses:Food`, `human_correction` holds no `saved`, and neither `corrected_rows` nor the numbers of a stale R count the row. Neither counts a correction.
     - After that approval of `Expenses:Food`, **the same review is saved again** (one test each):
       - with `?`: X is `pending` with the edit to B kept, and the next `propose` changes nothing;
       - with `a` and B unedited: `approved` with B, `proposed` = `Expenses:Food`, `saved` = B, and `corrected_rows` returns it. The count stays 1;
       - with C typed over and `a`: `proposed` = `Expenses:Food`, not B, and `saved` = C. The count is 2.
     - Another account C typed over: `human_correction` holds `proposed` = `Expenses:Food` and `saved` = C. Where that edit is kept too, the next `propose` proposes C. The count for R is then 2.
     - `a`, and then the same review with `?`: X is `pending` again with the edit to B still kept, the count is unchanged, and the next `propose` changes nothing. With C typed over and approved first, `?` brings back the edit to B, and the count stays 2.
     - `s`: `skipped`, with the edit and the count unchanged.
     - A `kind: trade` rule is added that matches X: X is a trade line as on the base, and `human_correction` is NULL.
  8. **An account that can no longer be booked.** B is closed before X's date: X is `queue` with the engine's `account-not-open`, and B is still shown. After B is open again, X is `create`.
  9. **A split the user wrote,** one part to B: the next `propose` stores those parts in `proposed_splits` with `create_split`. `review-file` shows `(split)` with the posting lines, and `a` on it, unedited, approves the same parts.
  10. **Nothing was proposed before** (`(none)`), and B is typed over: as in 1, with `proposed` = `null` in `human_correction`, and no rule is counted.
  11. **An edit on a matched row.** X is matched as in 6, first point, with the edit to B on record. Each of these leaves B on record, and once the entry is deleted, the next `propose` proposes B:
     - C is typed over the shown `(none)` and approved, and then the same review is saved with `?`.
     - The match is confirmed, and then the review is saved with `?`. No review shows a match before #299, so the test records the confirm through `decide.record`, as `_record` in `tests/test_decide.py:313` does.
     - `s` leaves `saved` = B. (The row stays `skipped`; the test ends there.)
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: That `propose` proposes a row that has a kept edit with that edit; that `decide` keeps the record of what the classifier had proposed; what `review-file` shows of such a row; and the documents below. / out of scope: showing candidate lines and recording `shown` (#299); the FX-leg gate (#128) and the trade screens (#127); returning `skipped` rows to review (#279); `x` (#303); the writer, and what `undo` leaves on a row (#38); any schema change; any change to `correlator.py`, the reader or the rules engine; any edit to 0005 or to the review-file specification.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took 2 seconds
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (31 of 32 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/disposition.py src/autobook/pipeline
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #317 to make `autobook propose` carry a kept account or split edit into the next review so the user can approve it as shown.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the affected-path search in merged and closed/rejected work before sign-off. The brief records searches for all four production paths, while the supplied single-commit target has no remote or history of closed work and the brief does not name the changed test and documentation paths (`brief.md:65`, `docs/design/specs/review-file/v1.md:661`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, 31 of 32 cases failed in their test bodies. The core CLI case returned `Expenses:Food` after the user kept `Assets:Savings` (`tests/test_propose_typed_over.py:235`). |
| C3 Change | PASS | The change stays within the planned propose, review and decide flow. Kept edits use the existing staging transaction and revision checks, with the old review rejected before it can record a decision (`src/autobook/staging.py:1395`, `tests/test_propose_typed_over.py:244`). |
| C4 Verification (red→green) | PASS | The same 32 tests passed after restoring the patch. Local docs, spell and changed-file Ruff checks passed. The frozen logs show the full nox gate passed and the container collected 4,205 tests (`gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:167`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve the case 6 queue warning when an earlier statement line claims the conflicting entry, and cover the case 8 conflict where an earlier valid ledger match takes precedence over a now-closed destination. Both cases change what the user sees before approval (`src/autobook/pipeline/disposition.py:731`, `src/autobook/pipeline/disposition.py:453`). |
| T1 Structure | PASS | The same staging writer and ledger lookup serve kept edits, with exact cents and the existing per-source claim rules. Review metadata stays separate from correction provenance (`src/autobook/pipeline/disposition.py:712`, `src/autobook/pipeline/review_file.py:780`). |
| T2 Shape | PASS | The revised threat model covers typed edits and duplicate-booking exposure. The new warning is fixed text, and it adds no transaction data to diagnostics (`.oss-scanner/threat_model.md:630`, `src/autobook/pipeline/disposition.py:151`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The retry reuses one ledger answer and drops at least one row per retry while restricting the remaining search to affected source, currency and amount groups (`src/autobook/pipeline/disposition.py:723`, `src/autobook/pipeline/disposition.py:745`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Sign off on the hard-rule exception for an otherwise unique match. I confirmed that a queued edit with a conflicting ledger entry can still be approved with `a`. The user relies on the queue warning until #299, and #323 tracks the specification amendment (`brief.md:116`, `brief.md:130`, `.oss-scanner/threat_model.md:633`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether showing the saved destination for explicit approval, while allowing approval beside an existing entry, fits the intended bookkeeping workflow, and settle whether a historical match takes precedence when the destination is closed on the statement date. The CLI rerun confirmed the saved destination, the stale-review refusal and unchanged approval. #299's future review producer is represented by an injected baseline in the cases that need it (`tests/test_propose_typed_over.py:89`, `tests/test_propose_typed_over.py:224`). |

### Independent observations

- Case 6 orders the second fitting line after the edited line in the bundle test. I moved it from January 11 to January 9, with the edited line and ledger entry still on January 10 and all three at EUR −10 in the source account. The earlier line took the expense match and the edited row became `create` to `Assets:Savings` with no warning. The bundle's later-line ordering queues the edit and matches the other line (`tests/test_propose_typed_over.py:363`, `src/autobook/pipeline/disposition.py:739`).
- Case 8 tests closure without a matching entry. I kept `Assets:Savings` for the January 10 line and added a valid January 5 transfer to that account within the search window, then closed it on January 5. The row became `match_existing` and the review showed `(none)`, although the edit stayed in staging. Case 8 calls for `account-not-open` with the destination shown. The brief also allows a matching entry that moves the typed account, so this combination needs an explicit precedence and a test (`tests/test_propose_typed_over.py:541`, `src/autobook/pipeline/disposition.py:453`, `src/autobook/pipeline/disposition.py:621`).
- The declared `pytest` and `nox` tools ran locally for the bundle and the docs and spelling sessions, respectively. The frozen gate also ran the pinned formatter, linter, type checker, licence check and full test suite. The broader local suite passed 4,072 tests. All 118 unsuccessful outcomes were in Paperless tests where the sandbox denied creation of loopback sockets. Docker was also inaccessible. Local host collection reached 4,205 items with Fava absent, and the frozen logs supply the full suite and book-image results (`gate-logs/C4-ci.log:167`, `gate-logs/C4-testenv-collect.log:10`).
- The checked diff matches the supplied target. I found no capability probe or fallback for a capability presumed present in the changed production path (`src/autobook/staging.py:584`, `src/autobook/pipeline/disposition.py:371`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 317

One refutation landed. It is a concrete input, and I reproduced it. The red→green evidence holds.

- NEEDS-HUMAN [impl] — **A kept edit can still become impossible to approve when a ledger entry fits but does not move the typed account.** `src/autobook/pipeline/disposition.py:743` asks `passed_over` only about rows that `held_back` (`:343`) did not refuse. `held_back` also returns true when the *typed account itself* has a gate leg (`gated(proposal_id).legs`). The row then gets `match_held = 1` (`:779`), and `src/autobook/pipeline/review_parser.py:959` refuses every `a` on it.
  - **Failing case, run through the commands.** Configure A and B only. `Assets:Pound` is no source, and its `open` names EUR, GBP and USD. X is proposed `Expenses:Food`. Type `Assets:Pound` over it with `a`; the edit is kept. Book `A -10.00 / Expenses:Fees +10.00` on the same day, then run `propose`.
  - **Result.** X is `queue`, "destination currency unknown", with `match_held = 1`. The review says "a is refused, whatever the account". `a` on the unedited row exits 5 with "the entry in the ledger has to be confirmed first", and nothing can confirm an entry before #299. Without the ledger entry, the same steps end in `approved`.
  - **What it contradicts.** Brief case 6, second point, and settled question 3: an entry that moves an expense account and not the typed one gives the fixed reason, and the user decides. The PR's own ch.5 text (*A kept edit*) also says such a row has "no `match_held`", and that for an unknown currency "the user can accept it as proposed".
  - **Two variants also exit 5, with B typed over and kept.** (a) The one fitting entry moves `Assets:Pound`, of unknown currency, and not B. (b) The one fitting entry moves a second currency and not B (`:782`, reason "the entry moves more than one currency").
  - **Tests.** `tests/test_propose_typed_over.py` never combines a kept edit with an entry that the gate holds, so the suite stays green. `test_a_typed_account_of_unknown_currency_is_accepted_once_shown` has no ledger entry. `test_an_entry_that_does_not_move_the_typed_account_is_not_taken` types only B, whose currency is known.
  - **Fix.** Ask `passed_over` first, at least where only the typed account's own leg is held, and add this test. If the #128 hold is meant to win in variants (a) and (b), ch.5 and the PR's known limits have to say so, because the text now promises the opposite.

## Attempted, could not refute

- **Red→green.** Re-run in a fresh Python 3.14 environment on copies of the target: 32 passed with the fix, and 31 failed with 1 passed on the base `src`. This matches `gate-logs/C4-verify.log`. The failures I read in that log are in test bodies, on behaviour, not on imports. The tests go through `cli.main` and read staging with SQL. The one test that calls `decide.record` directly is the exception the brief allows.
- **The one test that passes on the base** is `test_a_kept_edit_stays_whatever_the_rules_say[nothing changed]` (`tests/test_propose_typed_over.py`). It compares two runs and never asserts that B is proposed, so alone it proves nothing about the fix. The first test of the module covers that.
- **Regressions.** `tests/test_decide.py`, `tests/test_propose_correlate.py` and `tests/test_propose_classify.py` pass with the fix (354 tests).
- **Two kept edits that point at each other** (X in A to B, its other side in B to A): one `create` with one reservation, the other "pending transfer", and stable on the next run.
- **Ending or changing an edit.** Tried `x` and then `a` on the same review; the proposed account typed back and then `?`; and another account typed over after a match was dropped. The record and the counts are as the brief says. In the last case the new correction is not counted against R, because the match had cleared `rule_id`. The brief's known limits cover the cleared `rule_id`, but name only the re-acceptance numbers as its effect.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the review file handed back (accounts and splits typed over, echoed memo text), and OFX line facts (amount, date, memo through the trade rules and the kNN `corrected` rows). It also reads entries saved by the ledger's other writers, through the `match_existing` search.

No Critical, High or Medium finding. One availability finding, confirmed by running it; it fails in the safe direction.

## Findings

- NEEDS-HUMAN [human] — **Low at most (the scale has no entry for it): a kept edit whose account has an unknown currency cannot be approved or changed once one entry fits the line.** `src/autobook/pipeline/disposition.py:739`, with `:343` and `:607`; the refusal is at `src/autobook/pipeline/review_parser.py:959`.
  - **Input and who controls it:** the account the user typed, plus an ordinary entry saved by another ledger writer. No attacker is needed.
  - **What goes wrong:** `held_back` is asked before `passed_over`, and it now judges the user's own typed account. The row is therefore staged `match_held`, and `decide` refuses the whole file for any `a` on it, whatever account is typed. The edit persists by design and `?` is a no-op on a `pending` row, so the user can neither accept it nor replace it. Only `s`, `x` or a change to the ledger gets out. On the base, the next `propose` dropped the edit and matched the row to the entry.
  - **Shown by (synthetic, `tests/test_propose_typed_over.py` world):** `configure(A, B)`; `start()`; save `a` with `Assets:Pound` typed over; book `(A, -1000), (Expenses:Fees, 1000)` on the 10th; `again()`. The row is `queue`, "destination currency unknown", `match_held = 1`. Then `a` unedited, `a` with `Expenses:Fees` and `a` with `Expenses:Food` each exit 5, "the entry in the ledger has to be confirmed first". Another `propose` changes nothing. The same steps on the pre-fix base give `match_existing`.
  - **Also:** ch.5 (`docs/design/architecture/05-building-block-view.md:1632`) says the user can accept such a leg as proposed, which is not so here. `tests/test_propose_typed_over.py:325` covers this account only with no entry in the ledger.
  - **Why a human decides:** refusing the create is what prevents a second booking, so loosening it trades safety for a way out. The options are to accept it until #299 and document it as a known limit, or to let the user replace or withdraw such an edit without approving a create.

## Checked, no finding

- **Booking without approval:** a typed row carries no `method` or `rule_id` into the review (`src/autobook/pipeline/review_file.py:792`, `:816`), so `may_premark` cannot mark it `a`. `propose` never writes `status`, `approved_account` or `approved_splits`.
- **Approved differs from shown:** when the proposal changes to the typed account, the revision goes up. A review written before that, or before an entry appeared, is refused with exit 3 (run). Rewriting `human_correction` does not raise the revision, but no review shows that column.
- **Double booking:** I ran both sides of a typed transfer.
  - Other side arriving after approval: "pending transfer".
  - Row queued because the entry does not move the typed account: the other side is queued, "counterpart not bookable".
  - Two entries that fit: both sides are queued.
  - One entry that moves both accounts: both sides match it.
  - An entry a kept edit passes over is still taken by another line of the same amount, once.
- **Known second-booking limit:** `a` beside an entry that does not move the typed account can still book twice. The brief records this as settled by the human (*Open questions*, 3), the threat model states it, and the queue reason is shown in the review. Not re-raised.
- **Typed destinations:** `_edited` checks again that the account is open, allows the currency and is not the source. It is gated as a guess, so it is never `out_of_scope`. A trade line clears the edit.
- **Record handling in `decide`:** I ran approve, reject, skip, retype and withdraw in sequence on one review. `proposed` stayed the classifier's account, each correction was counted once, and only an approved correction reached the kNN `corrected` rows.
- **Privacy and money:** no new log, message, model or network path. The new queue reason is fixed text, and `human_correction` is kept out of `repr`. Amounts stay integer cents, or `Decimal` for ledger movements.
- **Tests:** the bundle's 32 tests pass here with the patch applied.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the affected-path search in merged and closed/rejected work before sign-off. The brief records searches for all four production paths, while the supplied single-commit target has no remote or history of closed work and the brief does not name the changed test and documentation paths (`brief.md:65`, `docs/design/specs/review-file/v1.md:661`).
- [ ] C5 Causal adequacy — Preserve the case 6 queue warning when an earlier statement line claims the conflicting entry, and cover the case 8 conflict where an earlier valid ledger match takes precedence over a now-closed destination. Both cases change what the user sees before approval (`src/autobook/pipeline/disposition.py:731`, `src/autobook/pipeline/disposition.py:453`).
- [ ] T5 Judgment — Sign off on the hard-rule exception for an otherwise unique match. I confirmed that a queued edit with a conflicting ledger entry can still be approved with `a`. The user relies on the queue warning until #299, and #323 tracks the specification amendment (`brief.md:116`, `brief.md:130`, `.oss-scanner/threat_model.md:633`).
- [ ] Validation — fitness-to-purpose — Decide whether showing the saved destination for explicit approval, while allowing approval beside an existing entry, fits the intended bookkeeping workflow, and settle whether a historical match takes precedence when the destination is closed on the statement date. The CLI rerun confirmed the saved destination, the stale-review refusal and unchanged approval. #299's future review producer is represented by an injected baseline in the cases that need it (`tests/test_propose_typed_over.py:89`, `tests/test_propose_typed_over.py:224`).
- [ ] **A kept edit can still become impossible to approve when a ledger entry fits but does not move the typed account.** `src/autobook/pipeline/disposition.py:743` asks `passed_over` only about rows that `held_back` (`:343`) did not refuse. `held_back` also returns true when the *typed account itself* has a gate leg (`gated(proposal_id).legs`). The row then gets `match_held = 1` (`:779`), and `src/autobook/pipeline/review_parser.py:959` refuses every `a` on it.
- [ ] **Low at most (the scale has no entry for it): a kept edit whose account has an unknown currency cannot be approved or changed once one entry fits the line.** `src/autobook/pipeline/disposition.py:739`, with `:343` and `:607`; the refusal is at `src/autobook/pipeline/review_parser.py:959`.
- [ ] **The design loses the user's edit, and the classifier's proposal, when the same review is decided twice.** Case 7 (first bullet) sets `human_correction` to NULL when `Expenses:Food` is typed back over a row proposed with B. The row's `proposed_account` is still B, and nothing then records that B was the user's or that the classifier proposed Food. A decision does not raise `revision` (only `reject_unverified` does, `src/autobook/pipeline/decide.py:452`), so the same review can be saved again. The brief does not say what happens next:
- [ ] **Two rules for `human_correction` contradict each other where a match is involved.** *In `decide`* says a withdrawal keeps the edit of a row proposed with one, and also "A match the user confirms or chooses still clears the column, as today". Confirm followed by `?` therefore loses the edit, although case 6 keeps it "in case the entry goes away again". There is a second path: *Known limits* says a matched row has its proposal columns cleared. If C is typed over that matched row and then withdrawn, `human_correction` holds only Food and C, and B is stored nowhere. Both end with the classifier replacing a typed account, which the *Invariant* forbids. No criterion covers either path.
- [ ] **The stated way out of case 6, second point, can cause the double booking it is meant to avoid.** The brief says "The way to the match is to type the account that the entry uses." That works only if the new edit is kept for another `propose`. `decide` keeps an edit only where the review holds `shown` and the searches change (`src/autobook/pipeline/review_parser.py:886-892`). The brief itself says `review-file` records no `shown` before #299. Until then, typing the entry's account with `a` is approved at once as a `create`, beside the entry already in the ledger. After #299, an edit between two accounts that are not the user's own still "changes no search, and `a` is recorded as usual" (`docs/design/specs/review-file/v1.md`, R3). Open question 3 warns only about `a` on the typed account, not about this. The brief should correct the claim, test the sequence, and put this risk to the human in question 3.
- [ ] **The criterion depends on a base that does not exist yet.** `dependency-state.json` gives #320 as `PLANNED`. At `57a9443`, `disposition_rows` only raises `NotImplementedError` (`src/autobook/pipeline/disposition.py`). Cases 4 to 6 and 8, the "match again without those rows" loop, and the red reasons given for 1, 2, 5, 6, 8, 9 and 10 describe that unbuilt step, so Plan cannot have seen them fail there. Its two reported runs were on `57a9443`. One quoted text is already unmatched: case 5 expects "account has more than one currency", while the correlator has only "the source account has more than one currency" (`src/autobook/pipeline/correlator.py:52`), which describes the line's own source, not the typed destination M. The "Do first checks" stop is a good guard, but the brief should be checked again against #320's accepted patch before Do starts.
- [ ] **A second behaviour change sits inside the scope: when a unique match is refused.** The issue asks for the typed destination to go "through the same searches as any proposal". Case 6, second point, instead overrides the source-account search and reruns `match_existing` until no match is dropped, which also changes which entry other lines get. Proposal 0005 §8.2 says "**Unambiguous** → nothing is created", with no exception for a typed account. The brief flags this as a hard-rule change and as open question 3, but still makes it a required criterion while also ruling out any edit to 0005. The human should settle it before Do. If the answer is no, case 6 and the rerun loop come out. If yes, 0005 §8.2 needs a follow-up, because the code would then contradict it.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the case 6 queue warning when an earlier statement line claims the conflicting entry, and cover the case 8 conflict where an earlier valid ledger match takes precedence over a now-closed destination. Both cases change what the user sees before approval (`src/autobook/pipeline/disposition.py:731`, `src/autobook/pipeline/disposition.py:453`).; **A kept edit can still become impossible to approve when a ledger entry fits but does not move the typed account.** `src/autobook/pipeline/disposition.py:743` asks `passed_over` only about rows that `held_back` (`:343`) did not refuse. `held_back` also returns true when the *typed account itself* has a gate leg (`gated(proposal_id).legs`). The row then gets `match_held = 1` (`:779`), and `src/autobook/pipeline/review_parser.py:959` refuses every `a` on it.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
