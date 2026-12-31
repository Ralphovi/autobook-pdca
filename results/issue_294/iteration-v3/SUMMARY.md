# Result — issue 294 / review-spec-user-splits

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The review-file specification does not yet cover all that proposal 0005 §12 says about a split the user writes. R10 (`v1.md:1551-1585`) and R11 define the split and most refusals. Two things are missing. (1) Three failures that 0005's graduation criteria name (`0005:4078-4083`) have no conformance case: a changed `.0`, a part of zero, and two or more parts that miss the amount by one cent. (2) `previous_split`, the offer that shows the last such split's accounts and amounts as a starting point (`0005:1431-1439`, `:3065-3074`), is not in `v1.md` at all: `grep -c previous_split` prints 0. So nothing says how it is shown, that it is never pre-marked, or what happens when it is saved unchanged and does not balance.
- Success criterion: All of these hold in `v1.md`:
  1. **Every graduation failure has a case.** `build-notes.md` holds a table with one line for each failure of `0005:4078-4083` and each sentence of the three parse rules (`0005:3045-3056`: the source posting, the sum, the accounts), and the case that shows it. `0005:3057-3064` (what `decide` stores, apply, recovery, the corpus) is not the review file's: one line says so. The three missing ones become cases from C347 on, built on C318's file: `KHPV4Y.0` with another amount (`-42,91 EUR`), another currency, and another account; parts of `0,00 EUR` and `42,90 EUR`, so that only the zero is wrong; parts of `30,00 EUR` and `12,91 EUR`. Each exits 5 with nothing recorded, and names the line the parser reports today (for the sum: the row line). Failures that have a case keep it (another currency: C318; the source account and Equity: C335; a single part: C339; gaps: C336).
  2. **`previous_split` is defined.** R10 or a passage beside it says, each with its 0005 source:
     - it is a proposal shown as a split: `(split)`, this row's own `.0`, and the parts of the earlier entry with its accounts and amounts **unchanged**, never scaled (`0005:3065-3071`);
     - **where it is shown.** 0005 offers it "for a queued line" (`:3065`) but lets a user write a split only on a row that is "not a match, a trade line or an FX-gated row" (`:3033`). So `review-file` shows it only on a `pending` row that has the offer `full` or `no_chosen_match`, is no recognised trade line, has no FX gate result and **shows no candidate line**. Elsewhere the row is shown as it would be without the offer. The reasons stand in the text: under a no-create offer or `fx_confirmation` the corrected split is refused (C342), and beside a candidate the user could not mark `m`, since the row line at `?` aborts;
     - **its accounts.** It is shown only where R11 would allow every part's account in a split the user writes, and that account is open on the row's date and allows its currency. The earlier entry can be old, and one account closed since would refuse the file after the user has corrected the amounts;
     - **on a re-review** an `approved` row is not shown with the offer again, so the file saved unchanged withdraws the approval, as for any approved create, and does not abort;
     - `review-file` MUST write `?` on its row line, whatever gates passed, also where the parts happen to balance;
     - R10's refusals hold for it as for any split, whatever the row's status. So the row saved as written, with parts that do not balance this row's amount, aborts the whole file (exit 5), at `?` too (`0005:3071-3073`);
     - the user's ways out are named: type the right amounts, which makes it a split the user writes; or delete the row line and all its posting lines, which leaves the row undecided (there is no candidate line to delete with them, above). Typing over `(split)` stays refused (C325);
     - **the exception is stated where the opposite stands.** `v1.md:1136-1139` quotes §8.1, "A queued row saved unchanged therefore never blocks the rest of the file". That passage or R10 says that a `previous_split` that does not balance is the one queued row that does;
     - where the parts do balance and the lines are unchanged, it is a proposed split (R10) and `a` records it.
  3. **R12 names the method:** its item 1 (`v1.md:1687`) gains the comment for `previous_split`, in a fixed form. The comment carries no amount and no text of the earlier entry.
  4. **Cases for it**, from C347 on, marked *(renderer)* where nothing stages such a row yet: what `review-file` writes for a row of −1000,00 EUR whose previous split had parts of 212,40 and 787,60 EUR (it balances: `?`, not `a`) and for one whose parts sum to 999,00 EUR; the second saved as written, at `?`, `s` and `x`: exit 5; with its amounts corrected and `a`: accepted, a split the user wrote; with the row and its lines deleted: accepted, the row undecided; the first with `a` and nothing else changed: accepted. And what `review-file` writes, without the offer, for the same row with a candidate line, for one where the account of a part has been closed, and for the corrected row once it is `approved`.
  5. **No sentence still says that a destination amount is never typed.** `build-notes.md` lists the search used and what it found. At Plan, a search of `v1.md` for "never edited", "read-only" and "amounts" found only candidate lines and layout rules, so this may need no edit.
  6. The case ranges in *Conformance* (`v1.md:1861-1882`), its list of renderer-only cases and C331's list of refusals include the new cases. The conditions under which the offer is shown, and the abort at `s` and `x`, are listed under "chosen for v1, to confirm". Open question 50 (a split on a row the FX-leg gate only queued) stays open and unchanged.
  7. `nox -s gate` passes, and every relative link and link reference in the changed text resolves.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The specification's coverage of a split the user writes and of the `previous_split` offer. / out of scope: any code. The parser already refuses every failure of criterion 1 (`tests/test_decide.py:1520-1560`), so no parser change follows. Building the offer is not part of this either: nothing in `src/` finds a previous split, and the renderer refuses a row whose parts do not balance (`ReviewRow.__post_init__`, `src/autobook/pipeline/review_file.py`) and knows only `rule`, `knn` and `llm` as methods. Also out: open question 50; the matching rule for the earlier entry, which 0005 §12 fixes; what a re-review shows for any other split; any edit to 0005, `AGENTS.md` or ch.5, which already say it.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #294 completes the review-file specification for user-written splits and defines how a previous split is offered, corrected, or declined.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 and the brief give independently checkable rules for fixed source details, exact destination totals, and explicit approval of a previous split (`docs/design/proposals/draft/0005-beancount-ledger.md:3058`, `docs/design/proposals/draft/0005-beancount-ledger.md:3078`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the five missing document assertions, including the absent method comment, zero-part refusal, and one-cent refusal (`docs/design/specs/review-file/v1.md:2090`, `docs/design/specs/review-file/v1.md:2969`). |
| C3 Change | PASS | The specification now distinguishes a reusable proposal from a correction and defines how to withdraw approval or leave the row undecided within the one-file scope (`docs/design/specs/review-file/v1.md:1923`, `docs/design/specs/review-file/v1.md:1962`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the reproduced document red→green, direct parser runs, and frozen CI pass suffice for this specification. The bundle verifier exited 77 and the previous-split renderer remains to be implemented (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:167`, `docs/design/specs/review-file/v1.md:2282`). |
| C5 Causal adequacy | PASS | The cases preserve the duplicate-booking safeguard by requiring fresh approval when the net loan search changes and accepting corrections that preserve the search (`docs/design/specs/review-file/v1.md:694`, `docs/design/specs/review-file/v1.md:2975`, `docs/design/specs/review-file/v1.md:2978`). |
| T1 Structure | PASS | The R10 rule, R12 annotation, conformance range, and refusal index let a future implementer trace the expected behavior and diagnostics (`docs/design/specs/review-file/v1.md:1904`, `docs/design/specs/review-file/v1.md:2088`, `docs/design/specs/review-file/v1.md:2279`, `docs/design/specs/review-file/v1.md:2953`). |
| T2 Shape | PASS | The method label exposes only its fixed name, and the threat-model scan found no security-relevant path change (`docs/design/specs/review-file/v1.md:2090`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This change defines a documentation contract for a future renderer. The patch changes no runtime path or test environment input (`docs/design/specs/review-file/v1.md:1904`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the reported path-based search of merged and closed or rejected work before publishing. The brief records PRs #290 and #291 and reports no closed-unmerged overlap, while the disposable target has only a single base commit (`brief.md:38`, `docs/design/specs/review-file/v1.md:1904`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the narrower display eligibility and whole-file refusal at `?`, `s`, and `x` — an untouched or skipped offer can block unrelated decisions, and eligible manual splits can receive no starting point (`docs/design/specs/review-file/v1.md:3522`, `docs/design/specs/review-file/v1.md:3531`). |

## Review evidence

- The document assertions exited 1 on the stashed base and 0 after restoring the patch. The supplied base already uses C347 for a long-line case and records question 50 as withdrawn, so the new cases use C348–C357 and preserve that question’s base state (`docs/design/specs/review-file/v1.md:2968`, `docs/design/specs/review-file/v1.md:3333`).
- The parser accepted the C318 split. In direct runs it reported C348’s source edits on `.0`, C349’s zero on `.1`, and C350’s one-cent difference and C351’s unusable accounts on the row line. Existing C318, C335, C336, C339, and C340 cover part format and currency, prohibited accounts, missing or misnumbered lines, minimum part count, and a missing live account (`docs/design/specs/review-file/v1.md:2940`, `docs/design/specs/review-file/v1.md:2957`, `docs/design/specs/review-file/v1.md:2961`, `docs/design/specs/review-file/v1.md:2969`).
- With synthetic review facts, the parser refused the unbalanced offer at all four marks, accepted deletion, approved the balanced offer only when marked `a`, and distinguished changes to the loan search from redistributing its parts. Six existing renderer tests passed. The previous-split producer is still absent and the current renderer rejects unbalanced inputs (`docs/design/specs/review-file/v1.md:2973`, `src/autobook/pipeline/review_file.py:265`).
- Local docs and spell-check sessions passed, and the changed relative link references resolved to their heading anchors. The full local gate stopped when it could not install pinned Ruff, and the local CLI tests could not import Beancount. Frozen CI completed all eight sessions with 4,179 tests passed. The collection gate reported that there were no relevant inputs to collect (`noxfile.py:45`, `src/autobook/book/reader.py:82`, `gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:150`, `gate-logs/C4-testenv-collect.log:10`).
- The review-file scope ends at parsing and rendering. Storing `user_split`, applying and recovering those postings, and excluding them from the corpus are specified separately in proposal 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:3070`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 294, review-spec-user-splits (iteration 3)

**Result: I could not refute the core of the change.** Every new case that the parser can run today gives the outcome the specification states. What is left is one small wording defect and one fitness question.

Paths are on the target. `v1.md` is `docs/design/specs/review-file/v1.md`, and `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1937-1945`: two statements in the list of display conditions are inaccurate. Severity is low, and neither changes which rows get the offer.
  1. `:1941-1945` cites C235 as an example of a deleted matched entry whose match is "lost", so that G4 refuses every approval. C235 (`:2917`) moves the entry's **date**. It says "G4 does not reach the row, since G's `autobook-id` still resolves", and G3 is what refuses the `a`. G3 does not reach an `a` whose destination is typed over (`:1047-1052`). So "no file approves the row, whatever amounts the user types (G4)" is not shown by C235. Fix: cite C225 alone for the lost match, and give C235 as a separate example that rests on "0005 bars the split on a match".
  2. `:1937` bars a candidate that "a search for **one of the parts** would find". The patch itself says at `:1981` that a search looks for the **sum** of the parts in an account. Failing case: C357's split (500,00 and 286,60 EUR to one loan account) with a hand-written loan entry of 786,60 EUR. The search for the sum finds it, and no search for a single part does. Fix: "a search in the account of one of the parts".

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1969`, `:1982`, C354 and C355 (`:2975-2976`): the abort does not protect the case the offer was made for. 0005 motivates it with a loan instalment whose interest and principal change every period (`0005:1432`). Where the instalment itself is constant, last period's parts still sum to this period's amount. Then nothing aborts, and `a` books last period's interest and principal (C355; I ran it and the row is approved). The only warning is `?` and the bare word `previous_split`. If the user does correct both parts, the loan search changes, so `a` only queues the row and a second review is needed (C354, second variant; also run). The patch follows 0005 §12 and R3 here, so this is no builder error. Decide whether v1 accepts it, or whether the fixed comment (R12, `:2090`) should say that the amounts come from an earlier entry. Open questions 59 and 60 (`:3522-3537`) do not mention it.

## What I tried and could not break

- **Red on the base.** `previous_split` occurs 0 times in the base `v1.md`. The brief's second check, `grep -c "C347"` printing 0, no longer holds: the base already has a C347. The patch rightly starts at C348.
- **C348 to C351** (`v1.md:2969-2972`), run through `decide` on the target source. All exit 5 with staging unchanged, at the stated line: `.0` for a changed amount, currency or account; `.1` for the zero part; the row line for the one-cent miss, the closed account and the USD-only account.
- **C353** (`:2974`): exit 5 at the row line at `?`, `s`, `x` and `a`.
- **C354, C355 and C357** (`:2975-2976`, `:2978`): each `decide` outcome matches, including the two that stay `pending` because the loan sum changed. I did not run the follow-up review in C354.
- **How the split cases were set up.** The renderer refuses parts that do not balance, so I rendered a balanced split and then changed staging and the file to the stale amounts. This exercises the production parser and `decide`, not the unbuilt rendering.
- **Earlier findings.** The conditions now cover fewer than two parts, a held or lost match, and `match_held` (`:1940-1952`). The fresh approval depends on the net search, not on each amount (`:1978-1986`).
- **Gates.** `C4-verify` is unverifiable only because the patch ships no test, as the brief expects. The frozen `C4-ci` log shows every session passing. I did not re-run the full nox gate.

## Not covered by a run

- **C352 and C356** (`:2973`, `:2977`) describe what `review-file` writes for an offer nothing builds yet, so I checked them by reading only. Most of C356 asserts that the offer is absent, which today's code meets trivially. It proves nothing until the offer exists.

## Minor notes, no action needed

- `v1.md:1974` says the user has "two ways out". A third works: leave both parts alone and add a balancing `.3`. I ran it and the row is approved.
- C352 (`:2973`) lists `shown.exact` only. R3 wants a member for each screen that applies, and C235 lists `shown.transfer` as well. C89 has the same gap, so this follows precedent.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 294, review-spec-user-splits

**Attacker-reachable inputs this diff touches:** two, both only as specification text (the patch changes no code). (1) The payee and memo text of an OFX line: 0005 §12 picks the earlier entry by source account and narration, so this text decides whether a row gets a `previous_split`. (2) The structure of the review file as handed back.

## Findings

- NEEDS-HUMAN [human] — **No level on the threat model's scale fits; I would treat it as below Medium (availability only, nothing is booked).** `docs/design/specs/review-file/v1.md:1967`, with the display conditions at `docs/design/specs/review-file/v1.md:1923`: **a payer can cause the whole-file abort.** This adds a trigger to the abort the brief already puts to sign-off (its open questions 1 and 2).
  - **Input and who controls it:** the name and memo of an incoming payment, written by the payer. 0005 selects the earlier entry on source account and narration alone (`docs/design/proposals/draft/0005-beancount-ledger.md:3078`), not on sign or amount. None of the new display conditions looks at the row's direction either.
  - **What goes wrong:** an incoming cent whose narration equals that of a past loan instalment can be shown with the instalment's parts. They cannot balance the row, so the file exits 5 at `?`, `s` and `x`, and no decision on any other row is recorded. Without the previous split, this row saved at `?` would block nothing (`docs/design/proposals/draft/0005-beancount-ledger.md:1429`).
  - **Concrete input (synthetic):** an earlier Autobook entry with narration `DARLEHEN 4711`, source −1000,00 EUR, parts 212,40 EUR to `Ausgaben:Zinsen` and 787,60 EUR to `Passiva:Darlehen:Haus`. New line: +0,01 EUR on the same account, same narration, queued, no candidate. Every listed condition can hold. The parts and `.0` sum to +1000,01 EUR, and the file saved as written aborts. The parser already refuses such a sum at any status (`src/autobook/pipeline/review_parser.py:622`).
  - **Limits:** the payer must know or guess the exact narration. The abort is loud and names the row's line, and deleting that row's lines clears it. The offer is not built, so I derived this from the text and the parser source and did not run it.
  - **Decision:** accept it, or show the previous split only where the row has the same sign as the earlier entry's source posting. That narrows 0005's selection rule, which the brief puts out of scope. If it is adopted, C356 should gain the opposite-sign row. A same-sign row with a copied narration would still abort, as designed.

## Checked, no finding

- **Booking without approval:** the row is always `?`, also where the parts balance (`v1.md:1919`, C352). Unbalanced parts are refused at every status (C353). Balanced parts are recorded only on the user's `a` (C355).
- **Shown versus booked:** the earlier entry's amounts are shown unchanged, and `.0` is this row's own posting. A corrected split is read as the user's text, and each part must be an account R11 allows (`v1.md:1952`).
- **Double booking:** the previous split is not shown beside a candidate line, on a row holding a match, or on one marked `match_held`. A correction that changes a search in one of the user's own accounts is not approved at once (`v1.md:1979`, C354, C357), so R3's safeguard holds.
- **FX and trade lines:** both are excluded, and the FX gate result is also checked on the parts of the previous split.
- **Forged rows or comments:** the method comment is the fixed word `previous_split`, with no amount or text from the earlier entry (`v1.md:2090`), and the parser ignores comments. R11's escaping still applies to the accounts shown.
- **Money:** parts are whole cents and the sum is exact. C349 (zero part) and C350 (one cent off) cover the hostile cases, matching `_part` and `_written_split` in the parser.
- **Privacy:** C331 now covers C348 to C351 and C353, so those refusals must hold no name, account, amount or description. The new examples are synthetic. Nothing new reaches a model backend, a log or a pack.
- **Gates:** C4-verify is `unverifiable` because the patch ships no test, which the brief expects for a docs-only change. It is not a security finding.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether the reproduced document red→green, direct parser runs, and frozen CI pass suffice for this specification. The bundle verifier exited 77 and the previous-split renderer remains to be implemented (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:167`, `docs/design/specs/review-file/v1.md:2282`).
- [ ] T5 Judgment — Confirm the reported path-based search of merged and closed or rejected work before publishing. The brief records PRs #290 and #291 and reports no closed-unmerged overlap, while the disposable target has only a single base commit (`brief.md:38`, `docs/design/specs/review-file/v1.md:1904`).
- [ ] Validation — fitness-to-purpose — Confirm the narrower display eligibility and whole-file refusal at `?`, `s`, and `x` — an untouched or skipped offer can block unrelated decisions, and eligible manual splits can receive no starting point (`docs/design/specs/review-file/v1.md:3522`, `docs/design/specs/review-file/v1.md:3531`).
- [ ] `docs/design/specs/review-file/v1.md:1937-1945`: two statements in the list of display conditions are inaccurate. Severity is low, and neither changes which rows get the offer.
- [ ] `docs/design/specs/review-file/v1.md:1969`, `:1982`, C354 and C355 (`:2975-2976`): the abort does not protect the case the offer was made for. 0005 motivates it with a loan instalment whose interest and principal change every period (`0005:1432`). Where the instalment itself is constant, last period's parts still sum to this period's amount. Then nothing aborts, and `a` books last period's interest and principal (C355; I ran it and the row is approved). The only warning is `?` and the bare word `previous_split`. If the user does correct both parts, the loan search changes, so `a` only queues the row and a second review is needed (C354, second variant; also run). The patch follows 0005 §12 and R3 here, so this is no builder error. Decide whether v1 accepts it, or whether the fixed comment (R12, `:2090`) should say that the amounts come from an earlier entry. Open questions 59 and 60 (`:3522-3537`) do not mention it.
- [ ] **No level on the threat model's scale fits; I would treat it as below Medium (availability only, nothing is booked).** `docs/design/specs/review-file/v1.md:1967`, with the display conditions at `docs/design/specs/review-file/v1.md:1923`: **a payer can cause the whole-file abort.** This adds a trigger to the abort the brief already puts to sign-off (its open questions 1 and 2).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **The brief's ways out do not work on a row that offers `m`.** Criterion 2 names two: type the right amounts, or delete the row and its posting lines. It also says the refusal holds at every status.
- [ ] **"Delete the row and its posting lines" is incomplete.** The parser aborts on "a candidate line without its row line" (`v1.md:315-324`). A row that shows candidates needs those lines, and their posting lines, deleted as well. As worded in criterion 2, the normative text would send the user into another exit 5.
- [ ] **Criterion 1 cannot be met as written.** It wants, for "each sentence of `0005:3045-3062`", "the case that shows it". That range also says that `method` records `user_split`, that apply books exactly those postings and recovery re-checks them, and that the corpus trains nothing on them.
- [ ] **The brief leaves a contradiction in `v1.md` that no criterion catches.** `v1.md:1136-1139` has `review-file` write `?` "so that the file saved unchanged is accepted, as for a queued row ([§8.1]: 'A queued row saved unchanged therefore never blocks the rest of the file')". Criterion 2 makes a queued row that does block the file. The brief raises the §8.1 clash only as a sign-off question about 0005. It never mentions that `v1.md` quotes the sentence itself, and criterion 5 searches only for wording about amounts. Require the exception to be stated there or in R10.
- [ ] **"That is what 0005 says" is too strong for `s` and `x`.** `0005:3070-3073` aborts "if the user saves it unchanged", and the row is `?`. A row changed to `s` or `x` is not saved unchanged. The abort there comes from R10's "Whatever the row's status", which was written before this offer was covered. The result is that a user cannot skip or reject the row without first typing amounts that balance. Open question 1 should present this as a choice made by this specification, separate from the `?` case, because `s` and `x` could pass without a stale offer being booked.
- [ ] **Accounts in an offer are not covered.** The earlier entry may be old ("a statement completed long ago still supplies it", `0005:3073-3074`), so a part's account may since have been closed or removed. The brief defines only the amounts.
- [ ] **What a re-review shows is undefined.** `v1.md` provides for reviews that list an `approved` row (`v1.md:1015`, open question 12). For a `previous_split` row the user has corrected and approved, the brief does not say whether the next review shows the approved amounts or the old offer. The renderer today builds the lines from `proposed_splits` (`review_file.py:777-781`). If that carried over, the old offer would come back at `?`, and saving the file unchanged would exit 5 instead of withdrawing the approval. Add the rule, or record it as an open question.
- [ ] **The zero-part case is not fully specified.** Criterion 1 builds it on C318's file and gives only "a part of `0,00 EUR`". If the other part stays as C318 has it, the file also fails to balance, so the case has two faults and does not isolate the zero rule. The existing test pairs it with `42,90 EUR` (`tests/test_decide.py`, `"a zero part"`). Name both parts, as the brief does for the one-cent case.
- [ ] C1 Spec — Confirm the affected-path prior-art result before treating this as the remaining split-spec work. The brief records merged PRs #290 and #291 and no closed-unmerged overlap, but the supplied single-commit target cannot corroborate that history (`brief.md:38`, `docs/design/specs/review-file/v1.md:1856`).
- [ ] `docs/design/specs/review-file/v1.md:1968` and C354 (`v1.md:2960`): for the loan instalment, the case the feature exists for, correcting the amounts and marking `a` **does not approve the row** once destination searches run. The principal part goes to a liability, which counts as one of the user's own accounts, so a changed amount changes the search (R3). I ran both variants of C354: without `shown` the create is approved; with `shown` for `Passiva:Darlehen:Haus`, `approval` is `None` and the row stays `pending`. The variant that approves needs a review record without that search, although R2 has a split's legs into own accounts searched. In practice each such instalment therefore needs two reviews, while 0005 §8.1 says only "the user corrects the amounts and saves". The patch states this correctly and it follows from the existing R3, so it is not a builder error. But neither question 59 nor 60 (`v1.md:3506`, `v1.md:3515`) lists it as something to confirm. Please decide whether two passes are acceptable.
- [ ] **No severity on the threat model's scale** (it falls under the known gap "a user who approves a wrong booking gets it"). `docs/design/specs/review-file/v1.md:1955`, with `:1957` and `:2075`, and case C355: a stale split that happens to balance has no safeguard but the `?`.
- [ ] T5 Judgment — Confirm the brief's affected-path prior-art result for merged and closed-unmerged work. The brief records PRs #290 and #291 and no closed-unmerged overlap, while the review target has a single synthetic commit and no remote for independently checking that history (`brief.md:38`, `docs/design/specs/review-file/v1.md:1904`).
- [ ] **Counterparty text can put a row in a state where it cannot be booked to one account, and the file is refused until the user deals with it.** `docs/design/specs/review-file/v1.md:1961`, `docs/design/specs/review-file/v1.md:1968`.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the reproduced document red→green, direct parser runs, and frozen CI pass suffice for this specification. The bundle verifier exited 77 and the previous-split renderer remains to be implemented (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:167`, `docs/design/specs/review-file/v1.md:2282`).; `docs/design/specs/review-file/v1.md:1937-1945`: two statements in the list of display conditions are inaccurate. Severity is low, and neither changes which rows get the offer.. Deferred, not addressed here: 11 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
