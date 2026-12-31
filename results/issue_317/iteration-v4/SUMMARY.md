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
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (72 of 72 failed), green with it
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

Review #317 so that `autobook propose` reuses a saved destination edit, rechecks it against the ledger, and lets the user approve it in the next review.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the prior-art search in merged and closed or rejected work for the four affected implementation paths. The brief records that search and names #225 and #251, and the disposable target has one base commit and no remote for independent confirmation (`brief.md:65`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, all 72 cases failed in their test bodies. The main CLI case reproduced the original expense destination returning in place of the typed savings account (`tests/test_propose_typed_over.py:276`, `gate-logs/C4-verify.log:32`). |
| C3 Change | PASS | The scope fits the existing proposal, decision, and review flow. The correction goes through the staging transaction that already binds fresh proposals to their reviews (`src/autobook/cli.py:547`, `src/autobook/staging.py:1423`). |
| C4 Verification (red→green) | PASS | The independent rerun went from 72 failed to 72 passed after restoring the patch. The frozen full gate passed 4,233 tests and the container collected 4,245 tests (`gate-logs/C4-verify.log:1944`, `gate-logs/C4-ci.log:138`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve the matching result for a split with offsetting postings and surface ledger candidates after a source is removed from configuration. Both omissions leave an already-booked movement open to another approval (`src/autobook/pipeline/disposition.py:366`, `src/autobook/pipeline/disposition.py:819`). |
| T1 Structure | PASS | The CLI still binds proposal changes to the existing staging transaction, and the correction history feeds the existing index path (`src/autobook/cli.py:547`, `src/autobook/pipeline/decide.py:788`). |
| T2 Shape | PASS | The threat model covers the changed staging and review behavior, including the duplicate-booking exposure and fixed-text queue reasons. The touch check independently found the tracked threat-model change alongside the affected paths (`.oss-scanner/threat_model.md:623`, `.oss-scanner/threat_model.md:630`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The CLI rerun confirmed stable repeat proposals after rule changes or removal and one reservation for a typed transfer with both statement lines present (`tests/test_propose_typed_over.py:319`, `tests/test_propose_typed_over.py:335`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution audit runs again at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm that the settled exception to the single-match rule is acceptable until candidate display and apply-time rechecks land. An operator can approve a second booking beside an incompatible entry even when warned (`brief.md:114`, `brief.md:130`, `.oss-scanner/threat_model.md:633`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the next-review workflow meets operator needs. The CLI rerun showed the saved account with `?`, refused the old review with exit 3, and approved the new one with the original correction count intact (`tests/test_propose_typed_over.py:276`). |

## Implementation findings

- **An offsetting split can miss the existing booking.** I kept a EUR 10 split with EUR +4 and −4 in Savings and +10 in Fun, then added the existing EUR 10 Checking-to-Fun booking and ran `propose`. The row queued with “does not move the typed account” instead of matching. The candidate side uses net movement, but the typed side includes every posting account, so Savings incorrectly becomes a requirement. Use nonzero net movements for the kept split too (`src/autobook/pipeline/disposition.py:360`, `docs/design/architecture/05-building-block-view.md:1705`).
- **Removing a source can hide an existing booking from the next review.** I kept a Checking-to-Savings edit, removed Checking from configuration while leaving its EUR account open, and ran `propose` with a matching EUR transfer already in the ledger. The review only reported “the source account is not configured,” `match_held` was unset, and marking the unchanged destination `a` stored an approval. Adding a second same-amount expense entry in the window produced the same approval without the “ambiguous match” reason required in case 6. The fallback search sees the entries, but the queue reason reaches staging only for a candidate that misses the typed account. Preserve the existing-booking hold or warning for a compatible candidate and the ambiguity warning for several candidates, while leaving entries available to other rows (`src/autobook/pipeline/disposition.py:783`, `src/autobook/pipeline/disposition.py:814`, `src/autobook/pipeline/disposition.py:593`, `src/autobook/pipeline/review_parser.py:958`, `brief.md:27`).

## Gate evidence

The target contained the applied patch and matched the bundle after the stash was restored. The local host collected 4,248 tests. The container rerun was blocked by Docker socket permissions, so the Docker build and collection are grounded in the frozen log (`gate-logs/C4-testenv-collect.log:10`).

Local `nox -s gate` passed formatting, lint, types, licences, spelling, and docs. Its test session passed 4,115 cases and hit 118 socket permission failures in Paperless tests. The frozen host ran those tests successfully as part of the 4,233 passes (`gate-logs/C4-ci.log:100`, `gate-logs/C4-ci.log:138`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 317, propose-again-with-typed-account

I re-ran the proof in scratch copies of the target, with a venv built from `pyproject.toml`. The two findings below were reproduced through the CLI commands, using the bundle's own `Books` helper. Neither breaks the main path.

## Findings

- NEEDS-HUMAN [impl] — **Low to medium. On a source account that is not configured, a kept edit is still not told of ledger entries that fit, in two cases.** `src/autobook/pipeline/disposition.py:824-832` stores a result for such a row only where there is exactly one candidate and it does not move the typed account.
  - *Two entries that fit:* X is typed over with B, A is taken out of the configuration, and the ledger holds two entries `A -10 / Expenses:Fees 10`. X is queued with only "the source account is not configured", and `match_held` is NULL. `decide` accepts `a` (exit 0, `approved` with B). With one such entry the reason does tell of it. With a configured source, two entries give "ambiguous match".
  - *One entry `A -10 / B 10`:* this is exactly the booking the user typed. X gets the same bare reason and `a` is accepted. So the row is warned about an entry that is probably not its booking, but not about the one that probably is.
  - The base is silent here too, so this is not a regression. But this diff says otherwise: "No other reason hides it, since nothing else tells of the entry and `a` is not refused" (`docs/design/architecture/05-building-block-view.md:1661-1664`; compare `disposition.py:590-593`). The round 3 fix covered only the single entry that is passed over.
  - `tests/test_propose_typed_over.py:1138` books one entry that does not move B, in three variants. It covers neither case.
  - *Fix:* for an edited row of such a source, keep the search's reason where there are several candidates, and give a reason (or `match_held`) where the one entry moves the typed account. Otherwise narrow the sentence in ch.5.

- NEEDS-HUMAN [human] — **Low. `s` or `x` brings back an edit that the user has already taken back.** `src/autobook/pipeline/decide.py:420-421` and `:438-440`.
  - *Sequence:* X is proposed with B. `Expenses:Food` is typed back in a review that holds `shown`, so X is `pending` with `{"proposed": Food, "kept_edit": B}`. Before the next `propose`, X is marked `s` or `x` with nothing typed over, in the same review (its row line as first written) or a new one. The record becomes `{"proposed": Food, "saved": B, "kept_edit": B}`.
  - *Effect today:* `rule_staleness.corrected` for R, with target Food, goes from no rows to one, so R's numbers list a correction the user had withdrawn. The count stays 1.
  - *Effect later:* by the brief's *Open questions* 1, #279 proposes a returned row with its `saved` account. That would be B.
  - The code comment "nobody has taken the edit back" (`decide.py:439`) is false here. ch.5 says a `pending` row without `saved` "has no edit" (`05-building-block-view.md:1668`).
  - *Why a human:* the brief supports both readings. "`saved` is the destination the file gives the row, … shown unedited" gives B, because the review still shows B. "A record without `saved` is no edit … so does an account typed back" gives no `saved`. If the second is meant, the fix is small: use `edit` as `saved` only where the `pending` record still holds `saved`.
  - `tests/test_propose_typed_over.py:830` types Food and marks `s` or `x` in one step, so it does not reach this sequence.

## The evidence: attempted to refute, could not

- **Red to green is real.** With the change: 72 passed. With `src/` put back to the pre-fix commit: the module fails inside the test bodies, on `proposed_account`, `queue_reason`, `disposition` or `human_correction`. There are no import or collection errors, which agrees with `gate-logs/C4-verify.log`. The commands run through `autobook.cli.main`.
- **Stand-ins, both named in the module docstring:** a match confirm and a rebind go through `decide.record`, because no review can show them before #299. The `shown` baseline is added with SQL, as the brief allows. So the `typed_over` results that depend on `shown` are proven against a hand-written baseline, not one that `review-file` wrote.

## The fix: attempted to refute, could not

- **Rows without a kept edit.** In 250 random worlds (1 to 5 lines in A, up to 3 in B, up to 4 entries, gate-held accounts, sometimes an unconfigured source), base and patch gave the same disposition, reason, proposal, match, `match_held`, `fx_gate`, revision and reservations. Splitting the search into batches (`disposition.py:836`) changed nothing for them.
- **Stability.** In 500 random worlds with kept edits, a second `propose` changed no column and no reservation. Every edited row that was not matched kept the typed account proposed.
- **A warning lost on a configured source.** In those worlds, a row without a warning had only entries in its window that move the typed account and that another line had taken. ch.5 states that case (`05-building-block-view.md:1665`).
- **Pairing or the screen replacing the reason that tells of an entry.** Both write only to rows that are eligible, and such a row is not.
- **Other sequences tried without a fault:** the edit approved as shown before it is proposed again, then withdrawn; the typed account missing from the ledger (queued with `account-not-open`, still shown); kept edits on both sides of one transfer (one `create` with its reservation, the other "pending transfer").

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 317, propose again with the typed account

**Attacker-reachable inputs this diff touches:** the amount and date of an OFX line, which decide which ledger entry "fits" it (item 1); ledger entries saved by other writers (item 4); and the account or split the user typed, handed back in the review file (item 5) and now read from `human_correction` by `propose`. Memo text only selects a trade rule here.

## Findings

- NEEDS-HUMAN [impl] — **Medium** (the outcome, a transfer booked from both statements, is High on the scale; rated down because the user must still mark `a`, the row is queued and the writer is not built) — `src/autobook/pipeline/disposition.py:410` and `:603`: **a row with a kept edit is told of an unrelated ledger entry, but not that an approved transfer already books its line.**
  - **Input and who controls it:** any entry in the ledger with the line's amount, within ±5 days. A refund or a recurring payment is enough; no attacker is needed.
  - **What goes wrong:** the row gets `_NOT_THE_TYPED` and goes into `held`, so the pairing never gives it "pending transfer". `_disposed` adds that reason only in its gate branch (`:600`), not in the branch at `:603`. The one reason shown says that an entry does *not* move the typed account. A user who sees that the entry is unrelated has every reason to mark `a`, and nothing mentions the transfer that is really in the way. `decide` accepts it. The patch's own rule for these rows is that no reason may hide the warning that matters, since "`a` is not refused".
  - **Concrete case, run with the patch applied:**
    1. Line Y of B (+10.00, 10 Jan) has a kept edit to A. Line `TOSAVE` of A (-10.00, 10 Jan) is approved to B, so its reservation is for Y.
    2. Without a ledger entry, `propose` gives Y "pending transfer".
    3. Add the entry `B 10.00 / Expenses:Fees -10.00` on 9 Jan and run `propose` again. Y's only reason is now "the ledger already holds an entry of this amount that does not move the typed account". The reservation for Y still stands.
    4. `a` on Y, unedited, exits 0 with no note. Both sides are approved: Y to A, and `TOSAVE` to B.
    5. The result is the same with an expense account typed on Y.
  - **Fix:** keep the row out of the pairing, as the brief asks, but add "pending transfer" after the entry's reason where an approved or pending row reserves the line. The gate branch already does this for approved rows. "ambiguous match" on a kept edit takes the same path. For rows without an edit, the base deliberately leaves the search's reason alone (`tests/test_propose_correlate.py:445`), and that need not change.
  - **Test gap:** `tests/test_propose_typed_over.py:335` covers the pending transfer without an entry, and `:416` covers the entry without a transfer. No test has both.

## Checked, no finding

- **Approval.** A review written before the re-proposal is refused (exit 3), and no kept edit is pre-marked `a`: `review_file.py` drops `method` for such a row.
- **Accounts that cannot be booked.** I ran `a` on three cases, and `decide` refused each with exit 5 and recorded nothing: a typed account closed since, a typed account that now has two currencies, and the source account itself.
- **Both sides edited towards each other.** With no entry in the ledger, one side is `create` with the reservation and the other is "pending transfer".
- **Claims.** A passed-over entry is not claimed, so another line can still match it. An entry that moves the typed account but is held by the gate still sets `match_held`, and `a` is refused.
- **Known limit, not raised again.** A second booking beside an entry that does not move the typed account is accepted in the brief (*Open questions*, 3) and is now stated in the threat model.
- **Money.** Kept splits stay integer cents through `load_splits` and `dump_splits`. The new comparisons use `Decimal`, and there is no float.
- **Privacy.** `human_correction` holds only account paths, amounts and match identities, and is left out of the `repr` of `ProposalColumns`. The new queue reasons are fixed text. The diff adds no log, network or model call.
- **Resource use.** Kept edits of one amount are searched a bounded number of times each, and a test guards that.
- **SQL.** The new column is bound as a parameter.

**How this was checked:** the bundle's 72 tests pass in a scratch copy of the target. The finding and the refusals above were reproduced there with synthetic data, through the CLI commands. For the two-sided edit case, the kept edits were set with SQL.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the prior-art search in merged and closed or rejected work for the four affected implementation paths. The brief records that search and names #225 and #251, and the disposable target has one base commit and no remote for independent confirmation (`brief.md:65`).
- [ ] C5 Causal adequacy — Preserve the matching result for a split with offsetting postings and surface ledger candidates after a source is removed from configuration. Both omissions leave an already-booked movement open to another approval (`src/autobook/pipeline/disposition.py:366`, `src/autobook/pipeline/disposition.py:819`).
- [ ] T5 Judgment — Confirm that the settled exception to the single-match rule is acceptable until candidate display and apply-time rechecks land. An operator can approve a second booking beside an incompatible entry even when warned (`brief.md:114`, `brief.md:130`, `.oss-scanner/threat_model.md:633`).
- [ ] Validation — fitness-to-purpose — Confirm that the next-review workflow meets operator needs. The CLI rerun showed the saved account with `?`, refused the old review with exit 3, and approved the new one with the original correction count intact (`tests/test_propose_typed_over.py:276`).
- [ ] **Low to medium. On a source account that is not configured, a kept edit is still not told of ledger entries that fit, in two cases.** `src/autobook/pipeline/disposition.py:824-832` stores a result for such a row only where there is exactly one candidate and it does not move the typed account.
- [ ] **Low. `s` or `x` brings back an edit that the user has already taken back.** `src/autobook/pipeline/decide.py:420-421` and `:438-440`.
- [ ] **Medium** (the outcome, a transfer booked from both statements, is High on the scale; rated down because the user must still mark `a`, the row is queued and the writer is not built) — `src/autobook/pipeline/disposition.py:410` and `:603`: **a row with a kept edit is told of an unrelated ledger entry, but not that an approved transfer already books its line.**
- [ ] **The design loses the user's edit, and the classifier's proposal, when the same review is decided twice.** Case 7 (first bullet) sets `human_correction` to NULL when `Expenses:Food` is typed back over a row proposed with B. The row's `proposed_account` is still B, and nothing then records that B was the user's or that the classifier proposed Food. A decision does not raise `revision` (only `reject_unverified` does, `src/autobook/pipeline/decide.py:452`), so the same review can be saved again. The brief does not say what happens next:
- [ ] **Two rules for `human_correction` contradict each other where a match is involved.** *In `decide`* says a withdrawal keeps the edit of a row proposed with one, and also "A match the user confirms or chooses still clears the column, as today". Confirm followed by `?` therefore loses the edit, although case 6 keeps it "in case the entry goes away again". There is a second path: *Known limits* says a matched row has its proposal columns cleared. If C is typed over that matched row and then withdrawn, `human_correction` holds only Food and C, and B is stored nowhere. Both end with the classifier replacing a typed account, which the *Invariant* forbids. No criterion covers either path.
- [ ] **The stated way out of case 6, second point, can cause the double booking it is meant to avoid.** The brief says "The way to the match is to type the account that the entry uses." That works only if the new edit is kept for another `propose`. `decide` keeps an edit only where the review holds `shown` and the searches change (`src/autobook/pipeline/review_parser.py:886-892`). The brief itself says `review-file` records no `shown` before #299. Until then, typing the entry's account with `a` is approved at once as a `create`, beside the entry already in the ledger. After #299, an edit between two accounts that are not the user's own still "changes no search, and `a` is recorded as usual" (`docs/design/specs/review-file/v1.md`, R3). Open question 3 warns only about `a` on the typed account, not about this. The brief should correct the claim, test the sequence, and put this risk to the human in question 3.
- [ ] **The criterion depends on a base that does not exist yet.** `dependency-state.json` gives #320 as `PLANNED`. At `57a9443`, `disposition_rows` only raises `NotImplementedError` (`src/autobook/pipeline/disposition.py`). Cases 4 to 6 and 8, the "match again without those rows" loop, and the red reasons given for 1, 2, 5, 6, 8, 9 and 10 describe that unbuilt step, so Plan cannot have seen them fail there. Its two reported runs were on `57a9443`. One quoted text is already unmatched: case 5 expects "account has more than one currency", while the correlator has only "the source account has more than one currency" (`src/autobook/pipeline/correlator.py:52`), which describes the line's own source, not the typed destination M. The "Do first checks" stop is a good guard, but the brief should be checked again against #320's accepted patch before Do starts.
- [ ] **A second behaviour change sits inside the scope: when a unique match is refused.** The issue asks for the typed destination to go "through the same searches as any proposal". Case 6, second point, instead overrides the source-account search and reruns `match_existing` until no match is dropped, which also changes which entry other lines get. Proposal 0005 §8.2 says "**Unambiguous** → nothing is created", with no exception for a typed account. The brief flags this as a hard-rule change and as open question 3, but still makes it a required criterion while also ruling out any edit to 0005. The human should settle it before Do. If the answer is no, case 6 and the rerun loop come out. If yes, 0005 §8.2 needs a follow-up, because the code would then contradict it.
- [ ] C1 Spec — Confirm the affected-path search in merged and closed/rejected work before sign-off. The brief records searches for all four production paths, while the supplied single-commit target has no remote or history of closed work and the brief does not name the changed test and documentation paths (`brief.md:65`, `docs/design/specs/review-file/v1.md:661`).
- [ ] T5 Judgment — Sign off on the hard-rule exception for an otherwise unique match. I confirmed that a queued edit with a conflicting ledger entry can still be approved with `a`. The user relies on the queue warning until #299, and #323 tracks the specification amendment (`brief.md:116`, `brief.md:130`, `.oss-scanner/threat_model.md:633`).
- [ ] **Low at most (the scale has no entry for it): a kept edit whose account has an unknown currency cannot be approved or changed once one entry fits the line.** `src/autobook/pipeline/disposition.py:739`, with `:343` and `:607`; the refusal is at `src/autobook/pipeline/review_parser.py:959`.
- [ ] C3 Change — Confirm the merge order for #329 before landing #317 — the verified stack already contains the FX-leg gate the patch calls, and main is 13 commits behind that stack (`src/autobook/pipeline/disposition.py:645`).
- [ ] T5 Judgment — Confirm that the exception to the unambiguous-match rule also covers an otherwise held FX candidate — the test approves a create beside that entry, so the warning carries the duplicate-booking risk until #299 and #38 (`docs/design/proposals/draft/0005-beancount-ledger.md:1455`, `tests/test_propose_typed_over.py:480`).
- [ ] **A kept edit can be booked twice with no warning, when an earlier line takes the entry that moves the typed account.** `src/autobook/pipeline/disposition.py:802` (`continue`) skips such a row without a word.
- [ ] C1 Spec — Confirm the merged and closed prior-art search for the affected production paths — brief.md:65 records the path search and names #225 and #251, but the supplied target has one snapshot commit and no remote with which to corroborate it. The retention and approval requirements are testable (docs/design/specs/review-file/v1.md:679).
- [ ] T5 Judgment — Sign off on the planned exception to the single-match rule — a same-amount entry that misses the typed destination leaves an approvable queue, so the warning may be all that stands between the user and a second booking until #299 and #38 (tests/test_propose_typed_over.py:408, .oss-scanner/threat_model.md:636).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Plan
- Iteration delta (if iterating): Keep the design and the round 4 code as the starting point: the brief's listed cases pass. Rejected because the brief has no rule for what a row with a kept edit must disclose, so each round fixed single cases and the next review found more. 1. Add the rule: `a` is not refused on such a row, so its queue reason names every known fact that could make `a` a second booking (a fitting entry, several entries, a transfer that reserves the line), whatever hold or gate reason also applies. Test the combinations as a matrix, not as single cases. 2. The rule must cover these, all reproduced at sign-off with `a` accepted: - an unrelated entry of the same amount hides "pending transfer", so both sides of one transfer were approved (`src/autobook/pipeline/disposition.py:603`); - a source account that is no longer configured, with two fitting entries, or with the one entry that is exactly the booking typed: the reason names neither (`src/autobook/pipeline/disposition.py:824-832`). ch.5 says it does. 3. Compare a kept split by its net movement per account: a split whose parts cancel out in one account misses its existing booking (`src/autobook/pipeline/disposition.py:366`). 4. Decide when a kept edit ends. Proposed: an edit typed back is over, and a later `s` or `x` does not restore it (`src/autobook/pipeline/decide.py:438-440`). The present brief supports both readings. 5. Still open for the human at Plan: whether rule 1 also covers a row whose matching entry an earlier line has taken (today a plain `create` with no warning, stated in ch.5).
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
