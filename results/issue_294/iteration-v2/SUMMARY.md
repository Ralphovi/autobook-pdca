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

Issue #294 closes the review-file specification gaps for user-written splits and defines how a previous split can be offered for correction.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 and the brief give testable outcomes for exact-cent splits and stale offers, with the candidate and skip policies identified for sign-off (`docs/design/proposals/draft/0005-beancount-ledger.md:3058`, `docs/design/proposals/draft/0005-beancount-ledger.md:3078`, `brief.md:47`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the specification gap with zero `previous_split` mentions, zero new cases C348–C356, and no zero-part refusal case. The delivered base already contains C347 (`docs/design/specs/review-file/v1.md:2957`). |
| C3 Change | PASS | The patch stays within the review-file specification, preserves existing C347 and the base's withdrawn question 50, and makes the editable part amounts explicit (`docs/design/specs/review-file/v1.md:1838`, `docs/design/specs/review-file/v1.md:2957`, `docs/design/specs/review-file/v1.md:3321`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the reproduced document red→green, targeted parser runs, and frozen CI pass suffice for sign-off. The bundle verifier exited 77 because the patch ships no executable test, and the local full gate could not install dependencies because PyPI DNS lookup failed (`docs/design/specs/review-file/v1.md:2958`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:167`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the fresh-approval rule depend on a changed net destination search. As written, it would delay approval after a valid correction that redistributes two postings to the same loan account while preserving the amount the review searched (`docs/design/specs/review-file/v1.md:1972`, `docs/design/specs/review-file/v1.md:694`, `src/autobook/pipeline/review_parser.py:949`). |
| T1 Structure | PASS | R10 gives readers the split behavior, R12 fixes the annotation, and the conformance range and case markings identify the renderer-dependent examples (`docs/design/specs/review-file/v1.md:1904`, `docs/design/specs/review-file/v1.md:2077`, `docs/design/specs/review-file/v1.md:2268`). |
| T2 Shape | PASS | The new annotation exposes only the method token, and the refusal cases retain diagnostics without transaction details. The frozen threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:2079`, `docs/design/specs/review-file/v1.md:2942`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a specification change. The future offer has renderer fixtures, and the frozen collection gate had no dependency, test module, or testenv change to exercise (`docs/design/specs/review-file/v1.md:2271`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the brief's affected-path prior-art result for merged and closed-unmerged work. The brief records PRs #290 and #291 and no closed-unmerged overlap, while the review target has a single synthetic commit and no remote for independently checking that history (`brief.md:38`, `docs/design/specs/review-file/v1.md:1904`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to accept suppressing the offer on rows with candidates or FX gate results and refusing the entire file when stale amounts remain at `?`, `s`, or `x`. These choices preserve matchability and prevent stale bookings, while requiring users to correct or remove an untouched row before other decisions can be recorded (`docs/design/specs/review-file/v1.md:3510`, `docs/design/specs/review-file/v1.md:3519`). |

### Evidence

- After restoring the patch, the document had five `previous_split` mentions and all nine new cases. The reverse apply check matched the supplied patch, and `git diff --check` passed. `nox -s docs typos` passed locally with 232 relative links checked and zero broken. I also resolved the four added proposal references to their headings. Frozen CI completed all eight sessions and ran 4,179 tests. (`docs/design/specs/review-file/v1.md:2958`, `docs/design/specs/review-file/v1.md:3558`, `gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:167`.)
- The existing parser refused the C348–C351 inputs at the specified lines. Using synthetic parser inputs for the future display, it also refused the unbalanced offer at all four statuses, approved the expense-only correction, required fresh approval when the loan search amount changed, and accepted omission. The balanced offer decoded as keep at `?` and create at `a`. The current renderer cannot generate the unbalanced offer. (`docs/design/specs/review-file/v1.md:1909`, `docs/design/specs/review-file/v1.md:2958`, `docs/design/specs/review-file/v1.md:2963`, `src/autobook/pipeline/review_parser.py:1015`.)
- The graduation failures in proposal 0005 map to C348 for source posting edits, C349 for zero, C318 for another currency, C335 for a source-account or Equity part, and C350 for a one-cent error. C336 covers a missing source or gaps, C339 the minimum part count, C317 and C318 monetary spelling, C340 an account absent from the chart, and C351 closed or wrong-currency destinations. The following proposal paragraphs address staging, apply, recovery, and learning, outside this review-file change. (`docs/design/proposals/draft/0005-beancount-ledger.md:3058`, `docs/design/proposals/draft/0005-beancount-ledger.md:3070`, `docs/design/proposals/draft/0005-beancount-ledger.md:4091`, `docs/design/specs/review-file/v1.md:2928`, `docs/design/specs/review-file/v1.md:2946`, `docs/design/specs/review-file/v1.md:2958`.)
- For C5, I ran the parser with a 999,00 EUR offer containing 212,40 EUR of interest and two postings of 300,00 and 486,60 EUR to the same loan account. The corrected parts of 213,40, 301,00 and 485,60 EUR balance the 1000,00 EUR source. The parser approved the edit because the loan search stayed at 786,60 EUR. The new R10 sentence promises a fresh review for that same input. (`docs/design/specs/review-file/v1.md:1972`, `src/autobook/pipeline/review_parser.py:445`, `src/autobook/pipeline/review_parser.py:949`.)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 294, review-spec-user-splits (iteration 2)

**Result:** one refutation stands, a narrow gap in the display conditions. The evidence and the other new cases held up when I ran them.

- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:1928`: the conditions for showing the previous split (`:1928-1952`) do not exclude a `pending` row that still holds a match. On such a row the first way out (`:1968`, "type the right amounts") is refused. This is the same trap as last round's missing "at least two parts".
  - **Failing case:** a `pending` row holds a `search` match, the user deletes the matched entry, and no `propose` has run since. That is the last variant of C225 (`:2896`). The row is shown `?` with no candidate line and the offer `no_chosen_match`. It can meet every listed condition: no FX result, no trade line, no kept edit, and two valid parts.
  - **With the previous split shown,** a file with corrected expense amounts and `a` exits 5 by G4 ("While a row's match is lost, no file approves the row", `:1153`). Saved at `?`, it also exits 5 if the parts do not balance, although R4 (`:1345-1354`) and C225 want that file accepted.
  - **What stands against it:** only the word "queued" (`:1925`) could exclude this row. The specification never defines that word, and `:1351` says such a row is written "as for a queued row".
  - **Basis:** this comes from reading the text. `decide` has no G4 yet, so I could not run it.
  - **Fix:** add the condition "it holds no match (`matched_entry` is `NULL`)", add it to open question 59 (`:3510`), and preferably add a variant to C356.
  - **Related, and run:** a row staged `match_held` with no candidate line refuses the corrected split too (`src/autobook/pipeline/review_parser.py:959`, "the entry in the ledger has to be confirmed first"). R10 already notes that no review shows that entry yet (`v1.md:1898`). The same condition could name this row, so that whoever builds the offer before #299 does not run into it.

- **C356 is weak evidence until the offer is built** (`v1.md:2966`). Its variants "closed account" and "single part" expect that no previous split is shown. Nothing proposes one today, so they pass whether or not the conditions are implemented. The text says that C352 to C356 are not built (`v1.md:2271`), so this is no defect in the patch. It does mean a green C356 proves nothing yet.

## Tried to refute, could not

- **Red before, green after.** The base has no `previous_split` in `v1.md`; the patched file has it. The brief's second red check, `grep -c "C347"` printing 0, no longer holds: the base already has a C347. The patch correctly starts at C348.
- **C348 to C351, through the real `decide`.** Every variant exits 5 at the line the case names: `.0` three times, `.1` for the zero part, and the row line for the one-cent miss, the closed account and the USD-only account.
- **C352 to C355.** I used the real renderer and `decide`, with only the renderer's balance check switched off, equivalent test accounts, and `rule` as the method, since the code does not know `previous_split`.
  - The offer is `no_chosen_match`, the row line is `?`, and `shown.exact` holds both accounts with empty entries.
  - The unbalanced file exits 5 at the row line with `?`, `s`, `x` and `a`.
  - The corrected expense part is approved. The corrected loan part stays `pending` with the edit kept. The deleted row stays undecided.
  - The balanced file with `a` is approved with no correction recorded.
  - Not run: the `previous_split` comment, and C354's follow-up review.
- **Last round's findings.** C354 now keeps the recorded `shown` and asks for a second approval after the loan amount changes. C356's two entries have different dates, both inside the ±5 day window, and that variant is marked *(renderer)*. The condition for two parts is in the text and in a variant that isolates it.
- **References.** Every link reference in `v1.md` is defined, and the C331 list and the case ranges include the new cases.
- **C4-verify "unverifiable"** (`gate-logs/C4-verify.log`) is what the brief expects of a change to `docs/` only. It does not count against the patch.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **counterparty text** (the payee and memo that become a line's narration, which decides whether a row gets a `previous_split`; threat model, input 1) and **the review file as handed back** (input 5). The patch changes only the specification; no code changes.

- NEEDS-HUMAN [human] — **Counterparty text can put a row in a state where it cannot be booked to one account, and the file is refused until the user deals with it.** `docs/design/specs/review-file/v1.md:1961`, `docs/design/specs/review-file/v1.md:1968`.
  - **Severity:** none on the threat model's scale, which has no level for a blocked review. Nothing is booked without approval.
  - **Input and who controls it:** the narration, written by the counterparty. 0005 §12 picks the earlier entry by source account and narration alone (`docs/design/proposals/draft/0005-beancount-ledger.md:3078`), not by amount. A merchant that always sends the same text triggers this with no ill intent.
  - **What goes wrong:** the previous split replaces whatever else was proposed (`v1.md:1934`), and then:
    - typing one account over `(split)` is refused (`v1.md:1971`, C325; `src/autobook/pipeline/review_parser.py:508`);
    - reducing it to one part is refused (`review_parser.py:578`);
    - `s` and `x` abort too while the parts do not balance.

    So the only ways on are to invent a balancing split of two or more non-zero parts, or to delete the row's lines. Deleting them leaves the row undecided, and nothing in the text stops the next review from showing the same split again.
  - **Concrete input:** the user once booked `-80,00 EUR`, narration `MUSTERMARKT`, as `50,00 EUR` to `Ausgaben:Haushalt` and `30,00 EUR` to `Ausgaben:Freizeit`. A later queued line is `-12,00 EUR`, narration `MUSTERMARKT`, all household. The file shows 50,00 + 30,00. Saved at `?` it exits 5. `Ausgaben:Haushalt` typed over `(split)` exits 5. A single part of `12,00 EUR` exits 5. (Read from the parser code, not run.)
  - **What is already covered:** question 60 (`v1.md:3519`) discloses the whole-file abort at `?`, `s` and `x`. It does not mention that a single-account booking is impossible, or that counterparty text selects the row. Cases C352 to C356 do not cover it either.
  - **Decision needed:** accept this for v1 and add it to question 60, or let an account typed over `(split)` stand on a `previous_split` row. The brief fixes "typing over `(split)` stays refused", so the builder cannot change it alone.

Checked, no finding:

- **Booking without approval.** The row line is always `?`, also where the parts balance (`v1.md:1919`; C352, C355). An unbalanced split aborts at every status (`v1.md:1961`; C353), which matches the exact-sum check in `review_parser.py`.
- **Double booking.** The previous split is not shown beside a candidate line, nor where a search for one of its parts would find one (`v1.md:1937`). Changing the amount of a part in one of the user's own accounts leaves the row queued for a new review instead of approving it over an old search (`v1.md:1971`; C354).
- **Approvals and gates.** An `approved` row is not shown with the split again (`v1.md:1928`; C356). Trade lines, no-create offers, `fx_confirmation` and rows with an FX gate result are excluded (`v1.md:1931` to `1936`).
- **Accounts.** Each part must be open on the row's date, allow the currency and be allowed by R11, judged on the account as the file shows it (`v1.md:1946`). That keeps out an account that escaping changed into a name the ledger does not have.
- **Forged rows and leaks.** The method comment is the fixed word `previous_split`, with no amount and no text of the earlier entry (`v1.md:2079`), so no narration reaches a new place in the file. C331 now holds the new refusals, C348 to C351 and C353, to a fixed reason with no name, account or amount.
- **Money.** The new cases use whole cents. C349 (a zero part) and C350 (one cent off) cover the hostile side as well as the accepted one.
- **Test data.** Names and amounts in the new cases are synthetic.

Limits: `previous_split` is not built, so C352 to C356 could not be exercised. C4-verify is unverifiable because the patch ships no test, as the brief expects.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C4 Verification (red→green) — Decide whether the reproduced document red→green, targeted parser runs, and frozen CI pass suffice for sign-off. The bundle verifier exited 77 because the patch ships no executable test, and the local full gate could not install dependencies because PyPI DNS lookup failed (`docs/design/specs/review-file/v1.md:2958`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:167`).
- [ ] C5 Causal adequacy — Make the fresh-approval rule depend on a changed net destination search. As written, it would delay approval after a valid correction that redistributes two postings to the same loan account while preserving the amount the review searched (`docs/design/specs/review-file/v1.md:1972`, `docs/design/specs/review-file/v1.md:694`, `src/autobook/pipeline/review_parser.py:949`).
- [ ] T5 Judgment — Confirm the brief's affected-path prior-art result for merged and closed-unmerged work. The brief records PRs #290 and #291 and no closed-unmerged overlap, while the review target has a single synthetic commit and no remote for independently checking that history (`brief.md:38`, `docs/design/specs/review-file/v1.md:1904`).
- [ ] Validation — fitness-to-purpose — Decide whether to accept suppressing the offer on rows with candidates or FX gate results and refusing the entire file when stale amounts remain at `?`, `s`, or `x`. These choices preserve matchability and prevent stale bookings, while requiring users to correct or remove an untouched row before other decisions can be recorded (`docs/design/specs/review-file/v1.md:3510`, `docs/design/specs/review-file/v1.md:3519`).
- [ ] `docs/design/specs/review-file/v1.md:1928`: the conditions for showing the previous split (`:1928-1952`) do not exclude a `pending` row that still holds a match. On such a row the first way out (`:1968`, "type the right amounts") is refused. This is the same trap as last round's missing "at least two parts".
- [ ] **Counterparty text can put a row in a state where it cannot be booked to one account, and the file is refused until the user deals with it.** `docs/design/specs/review-file/v1.md:1961`, `docs/design/specs/review-file/v1.md:1968`.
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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C4 Verification (red→green) — Decide whether the reproduced document red→green, targeted parser runs, and frozen CI pass suffice for sign-off. The bundle verifier exited 77 because the patch ships no executable test, and the local full gate could not install dependencies because PyPI DNS lookup failed (`docs/design/specs/review-file/v1.md:2958`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:167`).; C5 Causal adequacy — Make the fresh-approval rule depend on a changed net destination search. As written, it would delay approval after a valid correction that redistributes two postings to the same loan account while preserving the amount the review searched (`docs/design/specs/review-file/v1.md:1972`, `docs/design/specs/review-file/v1.md:694`, `src/autobook/pipeline/review_parser.py:949`).; `docs/design/specs/review-file/v1.md:1928`: the conditions for showing the previous split (`:1928-1952`) do not exclude a `pending` row that still holds a match. On such a row the first way out (`:1968`, "type the right amounts") is refused. This is the same trap as last round's missing "at least two parts".. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
