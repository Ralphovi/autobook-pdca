# Result — issue 318 / correlator-screen-follows-bookmark

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: Tests call the functions on contracts the reader builds from a synthetic ledger, with a real staging store, both under `tmp_path`. The setting for 1 to 4: the ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of account A, moving B by +105.00, and a create-eligible line of B of +98.00 lies within five days of it.
  1. The entry is dated on or before B's bookmark, the line after it, and the reconciled period is unchanged (*Design*). `screen_creates` gives no finding.
  2. The entry is a finding, with "transfer amounts disagree", in each of these variants of 1:
     - there is no valid bookmark, or the entry is dated after it;
     - the bookmark names the entry as in transit (its balances are valid for that);
     - the ledger's balance at the end of the bookmark's date is not the one the bookmark records, because a hand-written entry was added before it;
     - an identity the bookmark names as in transit is on no entry, or on two;
     - the balance less the entries in transit is not the bank balance the bookmark records;
     - staging holds a line of B, in that currency, dated on or before the bookmark, whose status is not `applied`;
     - the bookmark is of another account or another currency.
  3. The same holds for a destination leg. A create from A that posts into B is judged by **B's** bookmark there, and a bookmark of A changes nothing in B.
  4. An entry an `unverified` row claims stays a finding with the hard hold, whatever its date.
  5. The reader's new facts are right: the date of each occurrence, and per bookmark the ledger's balance at the end of `through_date` and, per identity in transit, how many entries carry it and what they move in the account and currency. An entry the loader makes for a `pad` counts in the balance.
  6. `match_existing` gives a result for a nonzero line dated `0001-01-03` and for one dated `9999-12-29`, where `existing` holds a search over the window cut to the calendar. It finds a matching entry in that window.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (34 of 380 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/book/reader.py src/autobook/pipeline/correlat
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of the transfer screen’s bookmark handling and the exact-match search at both ends of the calendar.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The merged screen rule identifies the searched account’s bookmark and the evidence required to trust it. The brief gives concrete cases for both calendar bounds. `docs/design/specs/apply-in/v1.md:699`, `brief.md:22` |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed and the regression tests retained, a reconciled transfer still queued and both calendar-edge searches raised `OverflowError`. `tests/test_transfer_screen.py:784`, `tests/test_match_existing.py:1291` |
| C3 Change | PASS | The patch stays within the screen, calendar window, and supporting evidence contract. The screen remains a read-only decision over reader and staging facts. `src/autobook/pipeline/correlator.py:230`, `src/autobook/pipeline/correlator.py:551` |
| C4 Verification (red→green) | PASS | I reproduced 34 failures with the production changes stashed and 380 passes after restoring them. The frozen logs show a green full suite and successful container collection. `gate-logs/C4-verify.log:17`, `gate-logs/C4-verify.log:1377`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Reject a screen occurrence whose date conflicts with the entry it identifies. The parser accepts that conflict, and an earlier date can suppress a transfer finding and allow a duplicate booking. `src/autobook/contracts.py:754`, `src/autobook/pipeline/correlator.py:661` |
| T1 Structure | PASS | Ledger facts, staging status, and the decision to trust a bookmark belong to the reader, store, and correlator respectively. `src/autobook/book/reader.py:1328`, `src/autobook/staging.py:883`, `src/autobook/pipeline/correlator.py:271` |
| T2 Shape | PASS | The version bump makes the new date and balance fields explicit, and the threat model records when the bookmark can suppress a finding and what happens when evidence is missing. `src/autobook/contracts.py:117`, `.oss-scanner/threat_model.md:427`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The focused rerun covered a real Beancount load with padding, exact-cent evidence, both date bounds, destination-leg bookmarks, and hard holds. `tests/test_transfer_screen.py:885`, `tests/test_transfer_screen.py:903`, `tests/test_transfer_screen.py:945`, `tests/test_match_existing.py:1291` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate runs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected file path before sign-off. The target has one snapshot and no remote, and the brief records a source inspection and an open-PR check, leaving merged and closed or rejected work unverified. `brief.md:43` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on the evidence required to suppress a transfer finding. A balanced bookmark can still omit an in-transit posting, so trusting it affects the project’s rule that a transfer is booked once. `.oss-scanner/threat_model.md:432`, `brief.md:65` |

I reproduced the contract issue using the synthetic ledger and real staging fixture. The reader gave the occurrence and its matching `ids` entry the date 2026-03-11, one day after the bookmark, and the screen returned `transfer amounts disagree`. Changing only `screen[0].occurrences[0].date` to 2026-03-10 kept it inside the requested window. The v4 parser accepted the document with the two conflicting dates, and the screen returned no queue reason. `src/autobook/contracts.py:1285`, `src/autobook/contracts.py:754`, `src/autobook/pipeline/correlator.py:661`

The independent full `nox -s gate` run passed format, lint, types, licences, spelling, and docs. Its test session passed 3,452 cases and hit 118 socket permission failures in `tests/test_paperless.py`. Local collection found 3,585 tests with Fava installed. The sandbox denied access to Docker, and the frozen logs show 3,570 tests passing in the full gate and 3,582 tests collected in the container. `tests/test_paperless.py:116`, `tests/ledger/test_fava.py:30`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: correlator-screen-follows-bookmark

One attempt broke the rule, through a `pad`. The code does what the brief says there, so the question is for a human. I could not refute the red→green evidence or the rest of the fix.

- NEEDS-HUMAN [human] — **A `pad` can hide a change to the reconciled period, and the screen then leaves out an unmatched first side.** `_with_loaded` sums the loader's padding into `loaded_balance_cents` (`src/autobook/book/reader.py:1344`, `:1355`), and `_unchanged` relies on that balance to notice an added entry (`src/autobook/pipeline/correlator.py:283`).
  - **Failing case, reproduced** with `World` from `tests/test_transfer_screen.py`:
    1. B has a `pad` on day −4, a `balance` of 300.00 on day +1, and a bookmark on day 0 with both balances at 300.00.
    2. A late statement of A then books a transfer that moves B by +105.00 on day 0. The bookmark does not list it.
    3. Beancount shrinks the padding by 105.00. The loaded balance stays at 30000 cents and the load reports no error.
    4. `screen_creates` for B's +98.00 line on day +1 returns `(None, [])`. The entry is not found, and the line stays create-eligible.
  - **Control:** with an ordinary opening entry in place of the `pad`, the same case gives "transfer amounts disagree".
  - **Why it matters:** before this patch the screen queued this line. Once `propose` and apply use the screen, the transfer can be booked twice. The case needs a `pad` whose interval covers the new entry and whose `balance` falls after the bookmark date.
  - **Why it is not the builder's to settle:** brief criterion 5 requires padding to count, and `docs/design/specs/apply-in/v1.md:714-720` compares only balances and does not mention `pad`. Options are to treat the period as changed where such a `pad` spans the bookmark date, or to accept the risk and record it. `.oss-scanner/threat_model.md:433-435` names only a directive that leaves a posting off its list, which is a different case: here the directive was correct when written.

## Attempted and not refuted

- **Red→green.** I re-ran the four changed test modules on the host, with beancount 3.2.3. With the fix, 380 pass. With the four `src/` files put back to the base, 34 fail and 346 pass, the same counts as `gate-logs/C4-verify.log`. The causes are the ones the brief gives: the screen still finds the entry, the contract fields are missing, and `OverflowError` for both calendar ends. Some of the 34 are red only because a new name or field is missing, but cases 1, 3 and 6 fail on behaviour. I did not re-run the full `nox` gate.
- **Tests that pass for the wrong reason.** I made 13 single-line mutations and the tests caught every one. They covered both balance checks, the in-transit count, the date boundaries in the screen, the reader and staging, the hard hold, use of the source's bookmark for a leg, leaving padding out, summing an entry twice, the occurrence date, hash carriers, and `min` against `max` in `first_unapplied`.
- **Bookmark of the wrong account.** `_bookmark` is called with the searched window's account and currency (`src/autobook/pipeline/correlator.py:607`), and the leg test fails if the source's is used.
- **Copied `autobook-id`.** Two copies on or before a bookmark whose balances include both are left out, although `count > 1` still blocks a validated claim. `docs/design/specs/apply-in/v1.md:703` sets the one-entry condition for claims only, so this follows the specification.
- **Cost of the new facts.** `existing` hashes every transaction when a bookmark lists a content hash. On 20,000 synthetic entries that took about 0.10 s, against 0.01 s without one.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Inputs this diff touches: OFX-derived line dates, accounts and currencies held in staging (threat model item 1), and ledger entries, `pad`s and `autobook-reconciled` directives saved by other writers or made by a plugin (item 4). No memo, payee, paperless, model or review-file input is touched.

The diff adds a second way for an entry to be hidden from the transfer screen, so the question is whether an entry that no line has accounted for can be hidden. One reproduced case does it, and a second needs two offsetting edits. Nothing in `src/` calls the screen yet, so neither is live until `propose` or apply does (#38).

## Findings

- NEEDS-HUMAN [human] — **High once wired (a transfer booked from both statements)**, `src/autobook/book/reader.py:1344` and `src/autobook/pipeline/correlator.py:282`: **a `pad` hides a change to the reconciled period.**
  - **Input and who controls it:** the user's own `pad`/`balance` pair on the searched account, plus a late statement of another account. No attacker is needed.
  - **What goes wrong:** the loaded balance includes the loader's padding. An entry added between the `pad` and its `balance` shrinks the padding by the same amount. The balance at `through_date` therefore stays at the recorded value, `_unchanged` returns true, and the new entry is left out for its date although no line of the account has accounted for it. The later line stays create-eligible.
  - **Reproduced** with the `World` fixture of `tests/test_transfer_screen.py`. Add `day(-9) pad B Equity:Opening`, `day(3) balance B 300.00 EUR` and `reconciled(bank=30000, ledger=30000)`. Then add `booked_side(world)` (B +105.00 on `day()`), and screen a +98.00 line of B on `day(1)`. The result is `(None, [])`; it should be `("transfer amounts disagree", [first])`. The same case with an ordinary opening entry instead of the `pad` gives the finding correctly.
  - **Why a human decides:** the brief requires padding to count in the balance (criterion 5), and the `apply-in` rule compares only balances, so the patch follows its instructions. Leaving padding out would break the comparison with the recorded balance. The choices are to treat the period as changed when a `pad` can absorb an entry in it (safe, but an account opened with a `pad` may get little use from its bookmark), to have the bookmark record the padding too (#274), or to accept the gap and name it in the threat model. `.oss-scanner/threat_model.md:427-436` does not mention it now. The only `pad` test (`tests/test_transfer_screen.py:945`) checks the sum, not this case.

- **Same severity class, much less likely; no separate action requested**, `src/autobook/pipeline/correlator.py:292` and `src/autobook/book/reader.py:1328`: **an in-transit entry redated past the bookmark is still subtracted.**
  - **Input and who controls it:** the user moves a listed in-transit entry to a date after `through_date`, and another entry of exactly the same amount enters the period.
  - **What goes wrong:** the redated entry is no longer in the loaded balance, but its movement is still taken off it. Both comparisons pass and the replacement entry is hidden.
  - **Reproduced:** bookmark `ledger=10500, bank=0, in_transit=(w,)`, with `w` (+105.00) now on `day(2)` and a new +105.00 entry of A on `day()`. The screen of B reports only `w`, not the new entry. In this example the row is still queued, because `w` is in the window; it would not be if `w` had moved out of it.
  - The specification's wording ("less what these entries move") allows this. If the rule is reopened for the `pad` case, also requiring each in-transit entry to be dated on or before `through_date` would close it.

## Checked, no finding

- **Fails closed:** a missing or tied bookmark, a null balance or movement, an empty in-transit list, an identity on no entry or on several, and a wrong bank balance all make the entry count. `unapplied` is a required argument.
- **Unapplied lines:** `Store.first_unapplied` (`src/autobook/staging.py:883`) covers every status except `applied`, per account and currency, through the bookmark's own date. The query is fixed text with no input spliced in.
- **Hard hold:** `_findings` tests `held` before either exclusion, so a bookmark never releases an `unverified` claim. This is tested for a match and for the create itself.
- **Right account:** each searched leg uses its own account's bookmark, never the source's. Copies of an entry are judged by their own dates.
- **Hostile numbers and entries:** no float enters the path. `1E+999999999`, a part of a cent and an unhashable plugin entry give a null or no content hash; none fails the request or allocates in proportion to the exponent.
- **Calendar ends (#316):** `_in_window` now uses the clamped `_window`, and still raises when no search covers the window.
- **Privacy:** the new contract fields hold dates, counts, cents and identities only. Nothing new reaches a log, a model backend or a queue reason, and the fixtures are synthetic.
- **Tests:** the four changed test files pass here (380 passed, in a scratch copy with beancount 3.2.3), matching `gate-logs/C4-verify.log`. Apart from the `pad` case above, they cover the unfriendly paths.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Reject a screen occurrence whose date conflicts with the entry it identifies. The parser accepts that conflict, and an earlier date can suppress a transfer finding and allow a duplicate booking. `src/autobook/contracts.py:754`, `src/autobook/pipeline/correlator.py:661`
- [ ] T5 Judgment — Confirm prior art by affected file path before sign-off. The target has one snapshot and no remote, and the brief records a source inspection and an open-PR check, leaving merged and closed or rejected work unverified. `brief.md:43`
- [ ] Validation — fitness-to-purpose — Sign off on the evidence required to suppress a transfer finding. A balanced bookmark can still omit an in-transit posting, so trusting it affects the project’s rule that a transfer is booked once. `.oss-scanner/threat_model.md:432`, `brief.md:65`
- [ ] **A `pad` can hide a change to the reconciled period, and the screen then leaves out an unmatched first side.** `_with_loaded` sums the loader's padding into `loaded_balance_cents` (`src/autobook/book/reader.py:1344`, `:1355`), and `_unchanged` relies on that balance to notice an added entry (`src/autobook/pipeline/correlator.py:283`).
- [ ] **High once wired (a transfer booked from both statements)**, `src/autobook/book/reader.py:1344` and `src/autobook/pipeline/correlator.py:282`: **a `pad` hides a change to the reconciled period.**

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Reject a screen occurrence whose date conflicts with the entry it identifies. The parser accepts that conflict, and an earlier date can suppress a transfer finding and allow a duplicate booking. `src/autobook/contracts.py:754`, `src/autobook/pipeline/correlator.py:661`. Deferred, not addressed here: 3 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- (empty is the common case)
