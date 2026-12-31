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

Review issue #294’s review-file specification for user-written splits and the `previous_split` starting point.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | Proposal 0005 gives concrete refusal and approval outcomes, and the spec separates them from the display and skip/reject choices that still need sign-off (`docs/design/proposals/draft/0005-beancount-ledger.md:4091`, `docs/design/specs/review-file/v1.md:3526`). |
| C2 Reproduction (red pre-fix) | PASS | The stashed base had zero `previous_split` mentions, zero C348–C357 cases, and no zero-cent part case. C347 already covered a different grammar rule, so I used C348–C357 for the case probe (`docs/design/specs/review-file/v1.md:2974`). |
| C3 Change | PASS | The one-file specification change covers the missing refusal cases and the earlier-split workflow, and preserves question 50 exactly as it stands on the supplied base (`docs/design/specs/review-file/v1.md:2975`, `docs/design/specs/review-file/v1.md:3339`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Decide whether the reproduced spec delta, direct parser checks, and frozen CI pass suffice for this docs-only round — the bundle verifier exited 77 for lack of a bundle test and the current renderer cannot exercise the offer end to end (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:167`, `src/autobook/pipeline/review_file.py:265`). |
| C5 Causal adequacy | PASS | The cases distinguish a correction that preserves the empty loan-leg search from one that changes it and needs fresh approval, protecting the duplicate-booking check even when both searches find nothing (`docs/design/specs/review-file/v1.md:694`, `docs/design/specs/review-file/v1.md:2981`, `docs/design/specs/review-file/v1.md:2984`). |
| T1 Structure | PASS | R10 gives the behavior, R12 fixes the comment, and Conformance identifies the cases and their fixture scope, giving future implementers a single rule for each outcome (`docs/design/specs/review-file/v1.md:1904`, `docs/design/specs/review-file/v1.md:2094`, `docs/design/specs/review-file/v1.md:2285`). |
| T2 Shape | PASS | The method comment carries a fixed token, the refusal cases retain line-number and no-write assertions, and the threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:2094`, `docs/design/specs/review-file/v1.md:2959`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This bundle changes the specification only. The new renderer cases describe a feature still to be implemented (`docs/design/specs/review-file/v1.md:2288`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The contribution gate deferred the audit to its required publish run (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the narrower display policy and the path-specific prior-art result — the policy suppresses the offer on candidate and FX-held rows, and the brief records the merged and closed-work search but the supplied history cannot corroborate it (`docs/design/specs/review-file/v1.md:3528`, `brief.md:38`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether an unbalanced suggestion should block the entire review at `?`, `s`, and `x` — users must correct the amounts before skipping or rejecting, or delete the row and its posting lines to leave it undecided (`docs/design/specs/review-file/v1.md:1973`, `docs/design/specs/review-file/v1.md:3539`). |

## Evidence

- Stashing the patch reproduced the documentation gap, and popping it restored the same patched blob. The probe then found five `previous_split` mentions, all ten new cases, and the zero-cent part case. The base already used C347 and already marked question 50 withdrawn. The patch preserves both (`docs/design/specs/review-file/v1.md:2974`, `docs/design/specs/review-file/v1.md:3339`).
- The changed-source, zero-part, and one-cent failures in proposal 0005 map to C348–C350. Wrong part currency and amount spelling are covered by C318, source and Equity destinations by C335, numbering and missing `.0` by C336, a single written part by C339, and account availability by C324, C340, and C351. C332 exercises a changed row date and C317 exercises row amount and currency spelling. Applying, recovery, and corpus behavior belong to the proposal’s separate rules (`docs/design/proposals/draft/0005-beancount-ledger.md:3058`, `docs/design/proposals/draft/0005-beancount-ledger.md:3070`, `docs/design/specs/review-file/v1.md:2945`, `docs/design/specs/review-file/v1.md:2960`, `docs/design/specs/review-file/v1.md:2975`).
- I ran the real parser with synthetic review records. C348 failed on `.0` in all three variants, C349 on `.1`, and C350–C351 on the row line. The unbalanced fixture failed on the row line at all four statuses. A corrected interest amount or redistributed loan postings with the same net loan movement could be approved. A changed loan net required a fresh review. Omission and both balanced parser outcomes also matched the spec. The renderer rejected the unbalanced input and omitted the method comment for the balanced input, so these runs establish parser decisions from supplied records only (`src/autobook/pipeline/review_parser.py:536`, `src/autobook/pipeline/review_parser.py:949`, `src/autobook/pipeline/review_file.py:265`, `docs/design/specs/review-file/v1.md:2979`).
- Local `nox -s docs typos` passed, with 232 relative links checked and zero broken. I also resolved the changed reference labels and checked their relative heading anchors. The local full gate stopped during dependency installation. Frozen CI completed all eight sessions and ran 4,179 passing tests, and the collection gate skipped collection because no test, dependency, or testenv file changed (`noxfile.py:123`, `gate-logs/C4-ci.log:137`, `gate-logs/C4-ci.log:167`, `gate-logs/C4-testenv-collect.log:10`).
- The brief records a search by the affected spec path, identifying merged PRs #290 and #291 and reporting no closed-unmerged overlap. The supplied path history contains one synthetic base commit and no remote, so the closed/rejected result remains for sign-off (`brief.md:38`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 294, review-spec-user-splits (round 4)

One finding for the human. It is a real dead end for the user, and the text does not name it. I tried to refute the rest and could not.

## Findings

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1979-1983`: a row shown with a previous split **cannot be booked to a single account**, and the specification does not say so.
  - **Failing case:** an earlier instalment "DARLEHEN 4711" was booked as interest plus principal. A later line has the same source account and narration, but is only a fee or an extra repayment that belongs to one account. On a row that meets the conditions of `:1928-1963`, the offer replaces whatever single account the row would otherwise show.
  - **What I ran**, against the real parser with `a` on the row:
    - an account typed over `(split)`, with the posting lines kept or deleted: exit 5, "this account column cannot be edited" (`src/autobook/pipeline/review_parser.py:508`);
    - one part for the full amount: exit 5, "a split needs two parts or more" (`review_parser.py:578`);
    - two parts to the same account, 999,99 and 0,01 EUR: accepted (exit 0). It is the only way through the file, and it books an artificial split.
  - Deleting the lines leaves the row undecided, and by the display rule the next review shows the same offer again. The "two ways out" therefore cover a wrong amount, not a wrong shape.
  - The patch does what the brief asks ("Typing over `(split)` stays refused (C325)"), so this is not a builder slip. **Decide:** either accept the limit and state it at `:1979` and in question 60 (`:3539`), or let an account be typed over `(split)` for this one method. The second choice needs a parser change.

- Note, no action needed for sign-off: the "As built" sentence at `docs/design/specs/review-file/v1.md:1909-1910` names two blockers, the missing search and the renderer. There is a third. The staging table itself refuses the method: `CHECK (method IN ('rule', 'knn', 'llm'))` (`src/autobook/staging.py:188`). An insert with `previous_split` failed with an `IntegrityError` when I tried it. The follow-up issue for building the offer should include that schema change.

## Attempted to refute, could not

- **Red on the base.** At `HEAD`, `v1.md` has 0 hits for `previous_split` and 0 for `C348`. The new cases start at C348, not C347 as the brief says, because the base already uses C347 (`v1.md:2974`).
- **C348 to C351** (`v1.md:2975-2978`). I ran all seven variants through `autobook decide`. Each exits 5, records nothing and names the line the case states.
- **C353, C354, C355 and C357** (`v1.md:2980-2982`, `:2984`). I ran them against a recorded review with empty `exact` and `transfer` searches in both accounts. All outcomes match:
  - the unbalanced split aborts at the row line at `?`, `a`, `s` and `x`;
  - changing only the interest part is approved at once;
  - changing the sum of the loan parts leaves the row `pending` with the edit kept;
  - moving an amount between two loan parts is approved.
- **Limits of these runs.** The renderer refuses unbalanced parts, so I set the amounts in the file text after rendering. I also stored the method as `rule`. I did not run C354's follow-up review. C352 and C356 say what `review-file` writes for an offer nobody has built, so I could only check them by reading.
- **Earlier rounds' findings.** The conditions now exclude a held match and a one-part split (`v1.md:1942-1957`). The match bullet agrees with C225 and C235 (`:2913`, `:2923`), and the reason about `m` is now limited to offers that allow it (`:1938-1941`).
- **The verdict in `check-gates.json`.** C4-ci passes in the frozen log (4179 tests, docs and typos). I re-ran the docs lint and the link check: both are clean. C4-verify is unverifiable only because the patch ships no test, as the brief expected. C4-ci is no evidence for the new cases, since no test in the patch covers them.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 294, review-spec-user-splits

**Attacker-reachable inputs this diff touches:** none in code (the patch changes only `docs/design/specs/review-file/v1.md`). The text it adds specifies how two untrusted inputs are handled: the review file as handed back (threat model, *Where untrusted input enters*, item 5), and the statement line's narration (item 1, written by the counterparty), which selects the previous split.

## Findings

- NEEDS-HUMAN [human] — **Low** (closest fit; the scale has no entry for a blocked review where nothing wrong is written). `docs/design/specs/review-file/v1.md:1970-1977`: one queued row can refuse the whole review file.
  - **Input and who controls it:** the narration and amount of a statement line, set by the counterparty. No attacker is needed.
  - **What goes wrong:** 0005 §12 selects the earlier entry by source account and narration, not by amount. A new line with the same narration and another amount therefore gets parts that do not balance. If the user leaves that row alone, no decision on any other row is recorded (exit 5). This is in tension with the threat model's "a per-row problem queues that row and the batch proceeds". It is not limited to loans: any queued line that repeats the narration of an entry with three or more postings can trigger it, such as a shop purchase the user once split. Several such rows each need a correction or a deletion before the file is accepted.
  - **Concrete input:** an earlier Autobook entry for `MUSTERMARKT` at −42,90 EUR, split 30,00 / 12,90. A new queued `MUSTERMARKT` line at −18,50 EUR, with no candidate line. Mark `a` on ten other rows and save: exit 5, nothing recorded.
  - **Why a human decides:** 0005 §12 prescribes the abort at `?`, and the patch follows it and says so (question 60). It fails closed, and deleting the row's lines is a documented way out. The abort at `s` and `x` is this specification's own choice. This is the brief's open questions 1 and 2, not a new defect. The builder cannot change the `?` case without a change to 0005.

No other finding.

## What I checked

These checks were by reading. I did not run the parser: `beancount` is not importable here. The frozen `C4-ci` gate passed, but it does not exercise the new C352 to C357, whose renderer path is not built.

- **Booking without approval.** The row line is always `?`, also where the parts balance (`v1.md:1919`, C352). Unbalanced parts abort at every status. That matches `_split_postings`, which checks the sum whatever the status (`src/autobook/pipeline/review_parser.py:622`).
- **What is shown is what is booked.** Amounts are copied, never scaled. `.0` must equal staging in amount, currency and account (`review_parser.py:536`, C348). A zero part and a one-cent miss are refused in integer cents (C349, C350), with no float and no tolerance.
- **Double booking.** A corrected amount that changes the search in one of the user's own accounts leaves the row queued for a new review (C354, C357). The parser compares the net amount per own account in the same way (`_Chart.searches`). Rows with a candidate line, a recorded match, `match_held` or an FX gate result do not get the previous split, so it cannot hide duplicate evidence.
- **Stale or barred accounts.** A closed account, a disallowed currency, the source account and Equity all stop the previous split from being shown (C356), and are refused in a split the user writes (C351, C335).
- **Forged rows and privacy.** The method comment is the fixed word `previous_split`, with no amount and no text of the earlier entry, so no memo text enters the file through it. C331 extends the fixed-reason rule for standard error to the new refusals. The new examples use synthetic data.
- **Hostile-path cases.** The new cases cover the refusals as well as the accepted path (C348 to C351, C353). `tests/test_decide.py:1522-1561` already covers a changed `.0` amount, a zero part and a one-cent miss.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C4 Verification (red→green) — Decide whether the reproduced spec delta, direct parser checks, and frozen CI pass suffice for this docs-only round — the bundle verifier exited 77 for lack of a bundle test and the current renderer cannot exercise the offer end to end (`gate-logs/C4-verify.log:10`, `gate-logs/C4-ci.log:167`, `src/autobook/pipeline/review_file.py:265`).
- [x] T5 Judgment — Confirm the narrower display policy and the path-specific prior-art result — the policy suppresses the offer on candidate and FX-held rows, and the brief records the merged and closed-work search but the supplied history cannot corroborate it (`docs/design/specs/review-file/v1.md:3528`, `brief.md:38`).
- [x] Validation — fitness-to-purpose — Decide whether an unbalanced suggestion should block the entire review at `?`, `s`, and `x` — users must correct the amounts before skipping or rejecting, or delete the row and its posting lines to leave it undecided (`docs/design/specs/review-file/v1.md:1973`, `docs/design/specs/review-file/v1.md:3539`).
- [x] `docs/design/specs/review-file/v1.md:1979-1983`: a row shown with a previous split **cannot be booked to a single account**, and the specification does not say so.
- [x] **Low** (closest fit; the scale has no entry for a blocked review where nothing wrong is written). `docs/design/specs/review-file/v1.md:1970-1977`: one queued row can refuse the whole review file.
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [x] **The brief's ways out do not work on a row that offers `m`.** Criterion 2 names two: type the right amounts, or delete the row and its posting lines. It also says the refusal holds at every status.
- [x] **"Delete the row and its posting lines" is incomplete.** The parser aborts on "a candidate line without its row line" (`v1.md:315-324`). A row that shows candidates needs those lines, and their posting lines, deleted as well. As worded in criterion 2, the normative text would send the user into another exit 5.
- [x] **Criterion 1 cannot be met as written.** It wants, for "each sentence of `0005:3045-3062`", "the case that shows it". That range also says that `method` records `user_split`, that apply books exactly those postings and recovery re-checks them, and that the corpus trains nothing on them.
- [x] **The brief leaves a contradiction in `v1.md` that no criterion catches.** `v1.md:1136-1139` has `review-file` write `?` "so that the file saved unchanged is accepted, as for a queued row ([§8.1]: 'A queued row saved unchanged therefore never blocks the rest of the file')". Criterion 2 makes a queued row that does block the file. The brief raises the §8.1 clash only as a sign-off question about 0005. It never mentions that `v1.md` quotes the sentence itself, and criterion 5 searches only for wording about amounts. Require the exception to be stated there or in R10.
- [x] **"That is what 0005 says" is too strong for `s` and `x`.** `0005:3070-3073` aborts "if the user saves it unchanged", and the row is `?`. A row changed to `s` or `x` is not saved unchanged. The abort there comes from R10's "Whatever the row's status", which was written before this offer was covered. The result is that a user cannot skip or reject the row without first typing amounts that balance. Open question 1 should present this as a choice made by this specification, separate from the `?` case, because `s` and `x` could pass without a stale offer being booked.
- [x] **Accounts in an offer are not covered.** The earlier entry may be old ("a statement completed long ago still supplies it", `0005:3073-3074`), so a part's account may since have been closed or removed. The brief defines only the amounts.
- [x] **What a re-review shows is undefined.** `v1.md` provides for reviews that list an `approved` row (`v1.md:1015`, open question 12). For a `previous_split` row the user has corrected and approved, the brief does not say whether the next review shows the approved amounts or the old offer. The renderer today builds the lines from `proposed_splits` (`review_file.py:777-781`). If that carried over, the old offer would come back at `?`, and saving the file unchanged would exit 5 instead of withdrawing the approval. Add the rule, or record it as an open question.
- [x] **The zero-part case is not fully specified.** Criterion 1 builds it on C318's file and gives only "a part of `0,00 EUR`". If the other part stays as C318 has it, the file also fails to balance, so the case has two faults and does not isolate the zero rule. The existing test pairs it with `42,90 EUR` (`tests/test_decide.py`, `"a zero part"`). Name both parts, as the brief does for the one-cent case.
- [x] C1 Spec — Confirm the affected-path prior-art result before treating this as the remaining split-spec work. The brief records merged PRs #290 and #291 and no closed-unmerged overlap, but the supplied single-commit target cannot corroborate that history (`brief.md:38`, `docs/design/specs/review-file/v1.md:1856`).
- [x] `docs/design/specs/review-file/v1.md:1968` and C354 (`v1.md:2960`): for the loan instalment, the case the feature exists for, correcting the amounts and marking `a` **does not approve the row** once destination searches run. The principal part goes to a liability, which counts as one of the user's own accounts, so a changed amount changes the search (R3). I ran both variants of C354: without `shown` the create is approved; with `shown` for `Passiva:Darlehen:Haus`, `approval` is `None` and the row stays `pending`. The variant that approves needs a review record without that search, although R2 has a split's legs into own accounts searched. In practice each such instalment therefore needs two reviews, while 0005 §8.1 says only "the user corrects the amounts and saves". The patch states this correctly and it follows from the existing R3, so it is not a builder error. But neither question 59 nor 60 (`v1.md:3506`, `v1.md:3515`) lists it as something to confirm. Please decide whether two passes are acceptable.
- [x] **No severity on the threat model's scale** (it falls under the known gap "a user who approves a wrong booking gets it"). `docs/design/specs/review-file/v1.md:1955`, with `:1957` and `:2075`, and case C355: a stale split that happens to balance has no safeguard but the `?`.
- [x] T5 Judgment — Confirm the brief's affected-path prior-art result for merged and closed-unmerged work. The brief records PRs #290 and #291 and no closed-unmerged overlap, while the review target has a single synthetic commit and no remote for independently checking that history (`brief.md:38`, `docs/design/specs/review-file/v1.md:1904`).
- [x] **Counterparty text can put a row in a state where it cannot be booked to one account, and the file is refused until the user deals with it.** `docs/design/specs/review-file/v1.md:1961`, `docs/design/specs/review-file/v1.md:1968`.
- [x] T5 Judgment — Confirm the reported path-based search of merged and closed or rejected work before publishing. The brief records PRs #290 and #291 and reports no closed-unmerged overlap, while the disposable target has only a single base commit (`brief.md:38`, `docs/design/specs/review-file/v1.md:1904`).
- [x] `docs/design/specs/review-file/v1.md:1969`, `:1982`, C354 and C355 (`:2975-2976`): the abort does not protect the case the offer was made for. 0005 motivates it with a loan instalment whose interest and principal change every period (`0005:1432`). Where the instalment itself is constant, last period's parts still sum to this period's amount. Then nothing aborts, and `a` books last period's interest and principal (C355; I ran it and the row is approved). The only warning is `?` and the bare word `previous_split`. If the user does correct both parts, the loan search changes, so `a` only queues the row and a second review is needed (C354, second variant; also run). The patch follows 0005 §12 and R3 here, so this is no builder error. Decide whether v1 accepts it, or whether the fixed comment (R12, `:2090`) should say that the amounts come from an earlier entry. Open questions 59 and 60 (`:3522-3537`) do not mention it.
- [x] **No level on the threat model's scale fits; I would treat it as below Medium (availability only, nothing is booked).** `docs/design/specs/review-file/v1.md:1967`, with the display conditions at `docs/design/specs/review-file/v1.md:1923`: **a payer can cause the whole-file abort.** This adds a trigger to the abort the brief already puts to sign-off (its open questions 1 and 2).

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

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
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (file with the issue that builds `previous_split`), settle before building: (a) a row shown with a previous split cannot be booked to one account, and the offer returns after its lines are deleted (`v1.md:1979`, question 60); (b) old parts that still balance are booked by `a` with only `?` and the word `previous_split` as warning (C355).
