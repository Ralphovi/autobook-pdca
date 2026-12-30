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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (47 of 47 failed), green with it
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

Issue #317 preserves a user-typed account or split across `propose`, `review-file` and `decide`, including ledger matching and the original rule’s correction record.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines when a saved edit survives, when an existing booking wins and how the user approves the re-proposed destination. The round-trip assertions exercise that contract (`docs/design/proposals/draft/0005-beancount-ledger.md:1244`, `tests/test_propose_typed_over.py:252`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed and the test module retained, 47 tests failed in their bodies. The first reproduced the original rule destination replacing the saved account (`tests/test_propose_typed_over.py:263`, `gate-logs/C4-verify.log:1217`). |
| C3 Change | NEEDS-HUMAN | Confirm the merge order for #329 before landing #317 — the verified stack already contains the FX-leg gate the patch calls, and main is 13 commits behind that stack (`src/autobook/pipeline/disposition.py:645`). |
| C4 Verification (red→green) | PASS | After restoring the patch, all 47 bundle tests passed locally. The frozen nox run passed 4,208 tests and the container collected 4,220 (`tests/test_propose_typed_over.py:252`, `gate-logs/C4-ci.log:138`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve the saved account when the user marks an unedited row `s` before re-proposal — the CLI moved the edit out of `saved`, then counted the same edit twice on replay (`src/autobook/pipeline/decide.py:435`, `src/autobook/pipeline/decide.py:704`, `src/autobook/pipeline/disposition.py:381`). |
| T1 Structure | PASS | The command still commits staging through the existing proposal writer. The end-to-end tests submit CLI commands and read the resulting staging rows independently (`src/autobook/cli.py:559`, `tests/test_propose_typed_over.py:273`). |
| T2 Shape | PASS | The threat model records the new matching and duplicate-booking exposure. The local import-boundary and review-privacy checks passed all 98 tests (`.oss-scanner/threat_model.md:630`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The CLI tests exercised reservation and screening, repeat-run stability and same-run claim release for either row order (`tests/test_propose_typed_over.py:295`, `tests/test_propose_typed_over.py:311`, `tests/test_propose_typed_over.py:428`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm that the exception to the unambiguous-match rule also covers an otherwise held FX candidate — the test approves a create beside that entry, so the warning carries the duplicate-booking risk until #299 and #38 (`docs/design/proposals/draft/0005-beancount-ledger.md:1455`, `tests/test_propose_typed_over.py:480`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the review gives bookkeepers enough evidence to approve a kept edit when a possible booking already exists — the CLI round trip ran, and the future #299 search record was supplied through SQL (`tests/test_propose_typed_over.py:95`, `tests/test_propose_typed_over.py:278`). |

**Skip reproduction.** Start with the issue’s synthetic rule proposal to `Expenses:Food` and keep an edit to `Assets:Savings` using the test helper that temporarily removes the source currency. Before running `propose` again, submit the unchanged account column with `s`. The row is skipped, but its correction record contains `proposed: Expenses:Food` and `kept_edit: Assets:Savings`, with no `saved`. Submitting the same typed edit again while the source cannot book it increases the rule count from 1 to 2. A future return to pending that preserves this record would also miss the edit because `propose` looks for `saved`. The existing skip test starts after re-proposal (`tests/test_propose_typed_over.py:81`, `tests/test_propose_typed_over.py:632`).

**Base and prior art.** The disposable target matched the patch and was restored after the rerun. The stack already contains #329 and follows its `possible FX leg` reason for a typed multi-currency destination, as the brief allows for base wording (`src/autobook/pipeline/fx_gate.py:149`, `tests/test_propose_typed_over.py:347`). I checked the affected paths in the target’s Git history and in the changed-file lists for the relevant merged work and open FX dependency. The closed-unmerged search returned no PRs. The merged work covers review decisions, rule correction counts, matching and pairing. [Main compared with the verification base](https://github.com/Ralphovi/autobook/compare/57a9443feb308e7a5d73c5fc960ada214d25fade...d9491b5d0ec768d94fa525a40cd131cbb6537cc6), [#225](https://github.com/Ralphovi/autobook/pull/225), [#251](https://github.com/Ralphovi/autobook/pull/251), [#311](https://github.com/Ralphovi/autobook/pull/311), [#312](https://github.com/Ralphovi/autobook/pull/312), [#329](https://github.com/Ralphovi/autobook/pull/329).

**Reviewer environment.** Local documentation, spelling and the runtime-only licence scan passed. Offline installation prevented the full pinned nox rerun, and Docker socket access was denied. Host collection independently found 4,220 tests with the expected Fava skip. The broader local pytest run passed 4,087 tests, with 118 Paperless outcomes failing at loopback socket creation under the sandbox. The captured gate logs show the full nox run and the container collection completed.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review, issue 317 (advisory)

I ran everything in scratch copies of `$PDCA_TARGET`, with beancount and scikit-learn installed. The red→green proof holds, and both carry-forward defects are fixed. I found one gap in the design, one implementation defect and one test gap.

## Findings

- NEEDS-HUMAN [human] — **A kept edit can be booked twice with no warning, when an earlier line takes the entry that moves the typed account.** `src/autobook/pipeline/disposition.py:802` (`continue`) skips such a row without a word.
  - **Case (run):** X is a line of A, -10.00 on 10 Jan, with B typed over and kept. "OTHER LINE" is an unrelated line of A, -10.00 on 9 Jan, that no rule matches. The ledger holds one entry, A -10 / B +10.
  - **Result:** the other line gets `match_existing`. X becomes `create` to B, with no queue reason and no comment. `a` on it, unedited, gives `approved` with B, a second booking of the transfer. With the other line on 11 Jan, X matches the entry, as case 6 (first point) asks.
  - **Why it matters:** an entry that does *not* move B is reported whichever line comes first (`tests/test_propose_typed_over.py:428`). The entry that does move B is more likely to be X's own booking, and it is the one not reported.
  - **What to decide:** ch.5 documents this as "goes to the first line that fits it, as for any row", and the base does the same for ordinary rows. The brief does not settle it, and its known limits name the queue reason as the only warning until #299. Either accept it and list it as a limit, queue X with a reason, or let the row whose typed account the entry moves take it first. No test covers the case: removing the branch leaves the new module, `test_propose_correlate.py` and `test_decide.py` green.

- NEEDS-HUMAN [impl] — **A closed account in a kept split is hidden when another part has a gate reason.** In `_disposed`, the gate branch (`src/autobook/pipeline/disposition.py:593`) leaves out `gated.problem`; only the other branch (`:602`) adds it.
  - **Case (run):** X is kept as a split, 4.00 to B and 6.00 to `Assets:Pound`, which is not a configured source and whose currency is unknown. B is then closed before X's date.
  - **Result:** the row and its review say only "destination currency unknown", which ch.5 says the user can accept as proposed. `a` then exits 5, "the account is not open on the row's date; nothing was recorded", so every other decision in that file is refused too.
  - **Expected:** the brief (*Design*, "In `propose`", point 4) wants the engine's code in the reason. ch.5 documents the omission ("where the gate gives no reason of its own"), so its text needs the same change. Add `gated.problem` to the gate branch's reasons, and a test with this split.

- NEEDS-HUMAN [impl] — **`x` on a row with a kept edit has no test.** The brief says the record rule holds for "`skip` and `reject` included". `tests/test_propose_typed_over.py:632` covers only `s`. Taking `"reject"` out of `_SAVES` (`src/autobook/pipeline/decide.py:107`) drops `saved` from the record, and the new module, `test_propose_correlate.py` and `test_decide.py` still pass (262 tests). The code is right today: `x` keeps `proposed`, `saved` and `kept_edit`, and the count stays 1. A twin of the skip test is enough.

- Minor, no action needed: `src/autobook/pipeline/decide.py:433` treats `withdraw_repair` like `withdraw`. The row returns to `applied` with `saved` = the edit and no `kept_edit`, so a later rebind loses the edit. I ran this on the functions only. `docs/design/specs/review-file/v1.md:778` calls the `rebound` and `repaired` states unreachable.

## Attempted, could not refute

- **Evidence.** 47 passed with the fix, and 47 failed with `src/` reverted. The failures are inside the test bodies, on the wrong proposal, reason or record, not on imports. The tests run the real commands through `cli.main`; only the match confirmation goes through `decide.record`, as the brief allows.
- **Carry-forward.** The queue reason survives an earlier line taking an entry that does not move the typed account. A closed account is named beside the entry that fits. A gate leg on the typed account no longer sets `match_held` for an entry that does not move it.
- **Record and count.** `x`, then `a` with a third account, then `?` on one review brings back the edit to B, with the count at 2.
- **Mutations.** I made 16 small changes to the new code: 10 were caught and 6 survived. Two of the survivors are the test gaps above. The other four are the rebind record on `x`, the `currency-not-allowed` exception at the gate, the check for a configured source, and leaving out `rule_id` in the review. I found no wrong result behind those four.
- **Not re-run.** I did not repeat the full `nox -s gate`; `gate-logs/C4-ci.log` shows all sessions passing.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: OFX line facts (amount, date, order; bank or converter), entries saved by the ledger's other writers, and the review file as handed back (the account or split the user types, now replayed from `human_correction` by `propose`).

## Findings

- NEEDS-HUMAN [impl] — **Medium** (the outcome, a transfer booked twice, is High on the scale; rated down because the user must still mark `a` and the row is queued) — `src/autobook/pipeline/disposition.py:767` and `:776`: a row with a kept edit can be told that the ledger's entry "does not move the typed account" while an unclaimed entry that **does** move it is in the window.
  - **Input and who controls it:** two statement lines of equal amount on one source (bank or converter), and two hand-written ledger entries. No attacker is needed.
  - **What goes wrong:** a row enters `elsewhere` on the claims in force in that pass of the loop. If an earlier line holds the right entry in that pass and is then refused itself, the entry is freed. The row in `elsewhere` is excluded from the re-search (`:773`), and its reason is fixed at `:776`. The final loop (`:793`) searches again only rows with no result. The queue reason is the only warning until #299, and here it steers the user towards the duplicate: "not my transfer, so approve". The base rule for two free entries is "ambiguous match".
  - **Reproduced** on the patched source with the patch's own `Books` helper, synthetic data only:
    ```python
    world.start(("OTHER LINE", -1000, 3))         # X is on the 10th, same amount
    world.keep(B); world.keep(FUN, "OTHER LINE")  # two kept edits
    world.book(6,  (A, -1000), (B, 1000), narration="moved")    # X's transfer, in both windows
    world.book(10, (A, -1000), (FEES, 1000), narration="fees")  # in X's window only
    world.again()
    assert world.proposal_of() == ("queue", "ambiguous match", B)   # fails: ELSEWHERE
    ```
    Nothing claims "moved" after the run, yet X gets the `ELSEWHERE` text. `a` on the unedited row then gives `approved` with B, a second A to B booking. Without "OTHER LINE", the same ledger gives "ambiguous match".
  - **Fix direction:** once the loop settles, search each `elsewhere` row again by itself against the final `claims`, as dropped rows are, and use the fixed text only if the one candidate left still fails `passed_over`.
  - **Test gap:** `test_the_entry_is_told_of_whichever_line_comes_first` and `test_two_entries_that_earlier_lines_take_are_told_of` cover other lines that keep their match. None covers an earlier line that is itself refused and frees its entry.

## Checked, no finding

- **Approval:** `propose` writes no `approved_*` column or `status`. A row proposed with an edit is never pre-marked, because `_from_staging` drops `method` for it. A review older than the new proposal is refused with exit 3 (tested).
- **Typed account no longer usable:** closed and wrong-currency accounts are queued with the engine's code. Typed accounts pass the FX-leg gate as a guess, so they are never `out_of_scope`.
- **`match_held`:** it is not set for an entry that does not move the typed account, as designed. It is still set, and `a` refused, for a gate-held entry that does (tested).
- **Record of the edit:** I read `_carried` for withdraw, skip, reject, confirm and rebind. `proposed` comes from the record, not from the user's own proposal, and counting needs `typed_over`, so replaying an edit does not inflate a rule's corrections.
- **Money:** split parts stay integer cents, and the source movement is compared as `Decimal`. No float was added.
- **Privacy:** the new queue reasons are fixed text. `human_correction` is kept out of the dataclass `repr`. Nothing new reaches a log or a model adapter, and the fixtures are invented.
- **Memo text:** no new memo path into the review file. Whether a row is an edit comes from staging, not from what the text looks like.
- **Accepted limit, not raised:** approving a typed account beside an entry of the same amount can book twice. The human settled this in the brief (*Open questions*, 3), and it is recorded in the threat model against #299 and #38.

Verification: the patch's 47 tests pass in a scratch copy, and the reproducer above was run there.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Confirm the merge order for #329 before landing #317 — the verified stack already contains the FX-leg gate the patch calls, and main is 13 commits behind that stack (`src/autobook/pipeline/disposition.py:645`).
- [ ] C5 Causal adequacy — Preserve the saved account when the user marks an unedited row `s` before re-proposal — the CLI moved the edit out of `saved`, then counted the same edit twice on replay (`src/autobook/pipeline/decide.py:435`, `src/autobook/pipeline/decide.py:704`, `src/autobook/pipeline/disposition.py:381`).
- [ ] T5 Judgment — Confirm that the exception to the unambiguous-match rule also covers an otherwise held FX candidate — the test approves a create beside that entry, so the warning carries the duplicate-booking risk until #299 and #38 (`docs/design/proposals/draft/0005-beancount-ledger.md:1455`, `tests/test_propose_typed_over.py:480`).
- [ ] Validation — fitness-to-purpose — Confirm that the review gives bookkeepers enough evidence to approve a kept edit when a possible booking already exists — the CLI round trip ran, and the future #299 search record was supplied through SQL (`tests/test_propose_typed_over.py:95`, `tests/test_propose_typed_over.py:278`).
- [ ] **A kept edit can be booked twice with no warning, when an earlier line takes the entry that moves the typed account.** `src/autobook/pipeline/disposition.py:802` (`continue`) skips such a row without a word.
- [ ] **A closed account in a kept split is hidden when another part has a gate reason.** In `_disposed`, the gate branch (`src/autobook/pipeline/disposition.py:593`) leaves out `gated.problem`; only the other branch (`:602`) adds it.
- [ ] **`x` on a row with a kept edit has no test.** The brief says the record rule holds for "`skip` and `reject` included". `tests/test_propose_typed_over.py:632` covers only `s`. Taking `"reject"` out of `_SAVES` (`src/autobook/pipeline/decide.py:107`) drops `saved` from the record, and the new module, `test_propose_correlate.py` and `test_decide.py` still pass (262 tests). The code is right today: `x` keeps `proposed`, `saved` and `kept_edit`, and the count stays 1. A twin of the skip test is enough.
- [ ] **Medium** (the outcome, a transfer booked twice, is High on the scale; rated down because the user must still mark `a` and the row is queued) — `src/autobook/pipeline/disposition.py:767` and `:776`: a row with a kept edit can be told that the ledger's entry "does not move the typed account" while an unclaimed entry that **does** move it is in the window.
- [ ] **The design loses the user's edit, and the classifier's proposal, when the same review is decided twice.** Case 7 (first bullet) sets `human_correction` to NULL when `Expenses:Food` is typed back over a row proposed with B. The row's `proposed_account` is still B, and nothing then records that B was the user's or that the classifier proposed Food. A decision does not raise `revision` (only `reject_unverified` does, `src/autobook/pipeline/decide.py:452`), so the same review can be saved again. The brief does not say what happens next:
- [ ] **Two rules for `human_correction` contradict each other where a match is involved.** *In `decide`* says a withdrawal keeps the edit of a row proposed with one, and also "A match the user confirms or chooses still clears the column, as today". Confirm followed by `?` therefore loses the edit, although case 6 keeps it "in case the entry goes away again". There is a second path: *Known limits* says a matched row has its proposal columns cleared. If C is typed over that matched row and then withdrawn, `human_correction` holds only Food and C, and B is stored nowhere. Both end with the classifier replacing a typed account, which the *Invariant* forbids. No criterion covers either path.
- [ ] **The stated way out of case 6, second point, can cause the double booking it is meant to avoid.** The brief says "The way to the match is to type the account that the entry uses." That works only if the new edit is kept for another `propose`. `decide` keeps an edit only where the review holds `shown` and the searches change (`src/autobook/pipeline/review_parser.py:886-892`). The brief itself says `review-file` records no `shown` before #299. Until then, typing the entry's account with `a` is approved at once as a `create`, beside the entry already in the ledger. After #299, an edit between two accounts that are not the user's own still "changes no search, and `a` is recorded as usual" (`docs/design/specs/review-file/v1.md`, R3). Open question 3 warns only about `a` on the typed account, not about this. The brief should correct the claim, test the sequence, and put this risk to the human in question 3.
- [ ] **The criterion depends on a base that does not exist yet.** `dependency-state.json` gives #320 as `PLANNED`. At `57a9443`, `disposition_rows` only raises `NotImplementedError` (`src/autobook/pipeline/disposition.py`). Cases 4 to 6 and 8, the "match again without those rows" loop, and the red reasons given for 1, 2, 5, 6, 8, 9 and 10 describe that unbuilt step, so Plan cannot have seen them fail there. Its two reported runs were on `57a9443`. One quoted text is already unmatched: case 5 expects "account has more than one currency", while the correlator has only "the source account has more than one currency" (`src/autobook/pipeline/correlator.py:52`), which describes the line's own source, not the typed destination M. The "Do first checks" stop is a good guard, but the brief should be checked again against #320's accepted patch before Do starts.
- [ ] **A second behaviour change sits inside the scope: when a unique match is refused.** The issue asks for the typed destination to go "through the same searches as any proposal". Case 6, second point, instead overrides the source-account search and reruns `match_existing` until no match is dropped, which also changes which entry other lines get. Proposal 0005 §8.2 says "**Unambiguous** → nothing is created", with no exception for a typed account. The brief flags this as a hard-rule change and as open question 3, but still makes it a required criterion while also ruling out any edit to 0005. The human should settle it before Do. If the answer is no, case 6 and the rerun loop come out. If yes, 0005 §8.2 needs a follow-up, because the code would then contradict it.
- [ ] C1 Spec — Confirm the affected-path search in merged and closed/rejected work before sign-off. The brief records searches for all four production paths, while the supplied single-commit target has no remote or history of closed work and the brief does not name the changed test and documentation paths (`brief.md:65`, `docs/design/specs/review-file/v1.md:661`).
- [ ] T5 Judgment — Sign off on the hard-rule exception for an otherwise unique match. I confirmed that a queued edit with a conflicting ledger entry can still be approved with `a`. The user relies on the queue warning until #299, and #323 tracks the specification amendment (`brief.md:116`, `brief.md:130`, `.oss-scanner/threat_model.md:633`).
- [ ] **Low at most (the scale has no entry for it): a kept edit whose account has an unknown currency cannot be approved or changed once one entry fits the line.** `src/autobook/pipeline/disposition.py:739`, with `:343` and `:607`; the refusal is at `src/autobook/pipeline/review_parser.py:959`.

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the saved account when the user marks an unedited row `s` before re-proposal — the CLI moved the edit out of `saved`, then counted the same edit twice on replay (`src/autobook/pipeline/decide.py:435`, `src/autobook/pipeline/decide.py:704`, `src/autobook/pipeline/disposition.py:381`).; **A closed account in a kept split is hidden when another part has a gate reason.** In `_disposed`, the gate branch (`src/autobook/pipeline/disposition.py:593`) leaves out `gated.problem`; only the other branch (`:602`) adds it.; **`x` on a row with a kept edit has no test.** The brief says the record rule holds for "`skip` and `reject` included". `tests/test_propose_typed_over.py:632` covers only `s`. Taking `"reject"` out of `_SAVES` (`src/autobook/pipeline/decide.py:107`) drops `saved` from the record, and the new module, `test_propose_correlate.py` and `test_decide.py` still pass (262 tests). The code is right today: `x` keeps `proposed`, `saved` and `kept_edit`, and the count stays 1. A twin of the skip test is enough.; **Medium** (the outcome, a transfer booked twice, is High on the scale; rated down because the user must still mark `a` and the row is queued) — `src/autobook/pipeline/disposition.py:767` and `:776`: a row with a kept edit can be told that the ledger's entry "does not move the typed account" while an unclaimed entry that **does** move it is in the window.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
