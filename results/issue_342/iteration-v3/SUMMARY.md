# Result — issue 342 / review-file-refused-unchanged-and-double-booking

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: For each of the four, the rule in `v1`, the code and a test agree. For each there is at least one test that fails before the change and passes after it; tests that hold an unchanged result (marked "exit 5", "accepted" or "stay as they are" below) pass on both sides:
  1. **Untouched part (question 38).** Where the user changes the amounts or the number of a proposed split's parts, a part whose posting number the proposal has and whose account column is as shown is booked to the **staged** account, also where escaping changed how it is shown. `_written_split` (`review_parser.py`) today takes `_parsed(posting.account)`. An account the user did type is judged as before.
     - **Only the reading changes, not the checks.** The staged account of such a part goes through the checks every part of a written split has today, at every status: in the chart, not under Equity, not the source account. So C340 keeps its results (exit 5); only its reason, "read as text", changes.
     - **Two parts shown alike.** Where another part of the proposal is shown with the same text but has another staged account, the file does not say which one is meant, for example after the user deleted a part and renumbered the rest. Such a part is read as text, as today, and so normally aborts (exit 5).
     - **This reverses the second half of C324** (`v1:2894`): with two amounts changed and the accounts left alone, the file is accepted and `.1` books to the staged account. C324 is rewritten, and so are R11's paragraph *In a split the user writes*, the third row of its table (`v1:1990`, `:2000`) and chapter 5's "read as text" (`05-building-block-view.md:2072`).
     - Tests: a proposed split with one part whose account name contains a character shown as U+FFFD, saved with another amount on two parts; the same with a part added at the end; and two parts shown alike, the first deleted and the rest renumbered: exit 5. No Beancount ledger opens such an account, so the chart is given to the parser, as `tests/test_decide.py:907` does.
  2. **Placeholder names (question 39).** `review-file` shows a staged account whose own name reads as a placeholder of the account column, `(split)` for example, as `(none)`. Beancount opens no such account, and `0005` §8.1 has an account that is not open shown so. The file saved unchanged is accepted, and `a` on the row aborts until the user types an account. The rule covers a row's account and a part of a proposed split. A candidate's accounts come from the loaded ledger, which opens no such account, so they are not part of it.
     - **Renderer and parser change together.** The parser compares a column with what the renderer shows for the staged account (`_shown_account`, `review_parser.py:469`), so both have to use the same form. Else `(none)` reads as typed over, and a split's part is refused as "a posting needs an account" even at `?`.
     - `(none)` that a user types over the account of a split's part still exits 5 (C325).
     - Tests: `review-file`, then `decide` on its output unchanged, once for a row's account and once for a part of a split; and each with `a`: exit 5.
  3. **Too many posting lines (question 40).** `review-file` refuses to write a review in which a row or candidate line would need more than 10,000 posting lines (R9). It names the staged row by its proposal ID and nothing else (R13), ends as it does for a line over the length limit (R7), and writes no file. Test at 10,000 (accepted by `decide`) and 10,001 lines.
  4. **An offered entry that is a regular match by now (question 57).** `decide` refuses the file (exit 5, nothing recorded) for every `a` that would record a create where all of this holds: the review showed an entry on one of the row's lines of kind `m` with `fx_offered` `true`; the loaded ledger still holds that entry with the identity and the review fingerprint shown; and §7 no longer only offers it. It does not matter whether the account was typed over, whether the row's match is `search`, `chosen` or gone, or whether the row is `pending`, `approved` or `skipped`. The message tells the user how to go on (below).
     - **L1.** With Edited `no`, it makes no difference whether L1 would queue the row: the file is refused, as G3 does it today (`v1:979`). Where the edit changes a search or L1 queues the row for an account typed over (Edited `yes`), the edit is kept and nothing is created, as today.
     - **The message by status**, since `review-file` lists `pending` rows only (`pending_queue`, `src/autobook/staging.py:1649`): on a `pending` row, take a new review; on a `skipped` row, run `autobook propose`, then take a new review; on an `approved` row, the earlier decision stands, and to decide again, save the row with `?` and then take a new review. The text is fixed for each status and quotes nothing (R13). The tests follow each advice until a new review lists the row.
     - One test for each gap that question 57 names, on C238's setup: `a` with the account typed over to one that changes no search; `a` after a confirm with `m`; `a` after `s`. Each records an approved create today.
     - These stay as they are, and tests hold them: the entry changed since the review (C234: accepted); §7 still only offers it (C230, C231, C238's first part: accepted); a match the review showed as an ordinary one (C126, C128, C129: accepted); an account typed over that changes a search (kept as an edit, no create).
  5. In `v1`, the rules (R4 with G3, R9 to R11) say this. Questions 38, 39, 40 and 57 are withdrawn, their numbers not reused. **What the withdrawal of 57 forces in question 58 is part of this change**: its sentences on "the first gap of question 57" (`v1:3396-3400`) go, while the fact that `propose` stores no account on a row it matches stays; and no text points to a withdrawn number. #341 corrects the rest of question 58 before. The list of "known gaps" under G3 goes; C324 and C340 are rewritten as criterion 1 says; the cases the four tests stand for are added with unused numbers; the tests cite them by ID.
  6. `.oss-scanner/threat_model.md` (`:782`) and `docs/design/architecture/05-building-block-view.md` (`:2017`, `:2072` and *What `decide` does not do yet*) agree with the result.
  7. `nox -s gate` passes.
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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (30 of 222 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/review_file.py src/autobook/pipeline
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review Autobook’s fixes for saved-review readback, the posting-line limit, and approvals that would book a second entry when an offered entry becomes a regular match.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | R11 covers what a saved split means, R9 sets the posting-count limit per block, and G5 distinguishes an unchanged entry that became a regular match from one already shown as regular. The target base contains the prerequisite rules and questions. `docs/design/specs/review-file/v1.md:1197`, `docs/design/specs/review-file/v1.md:1854`, `docs/design/specs/review-file/v1.md:2174` |
| C2 Reproduction (red pre-fix) | PASS | With only production changes stashed, 30 of 222 tests failed at assertions, including the escaped split part, placeholder rendering, 10,001 postings, and duplicate-create cases. `tests/test_review_refusals.py:175`, `tests/test_review_refusals.py:282`, `tests/test_review_refusals.py:435`, `tests/test_review_refusals.py:500` |
| C3 Change | PASS | The renderer refuses an oversized review before the review record is saved, and the compatibility cases accept still-current reviews with the older placeholder spellings. `src/autobook/pipeline/review_file.py:1102`, `src/autobook/pipeline/review_file.py:1460`, `tests/test_review_refusals.py:317` |
| C4 Verification (red→green) | PASS | Restoring the production patch took the independently rerun bundle from 30 failures to 222 passes. The frozen CI passed 4,739 tests, and the container collected 4,751. `gate-logs/C4-verify.log:20999`, `gate-logs/C4-ci.log:149`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Restrict G5’s added ledger searches to decisions eligible for that rule — searching for offered entries on keep and skip decisions makes a create-only safeguard able to abort a save that creates nothing. `src/autobook/pipeline/decide.py:284`, `src/autobook/pipeline/decide.py:537`, `src/autobook/pipeline/decide.py:940` |
| T1 Structure | PASS | The display and readback use the same staged-account spelling, and edited splits still validate the chart, Equity, source account, and exact sum before accepting a destination. `src/autobook/pipeline/review_file.py:611`, `src/autobook/pipeline/review_parser.py:470`, `src/autobook/pipeline/review_parser.py:615` |
| T2 Shape | PASS | The threat model covers escaped account readback and the duplicate-approval check, and refusals use fixed text and permitted IDs. `gate-logs/T2-threat-model.log:10`, `.oss-scanner/threat_model.md:785`, `.oss-scanner/threat_model.md:822`, `src/autobook/pipeline/review_file.py:1421`, `src/autobook/pipeline/decide.py:116` |
| T3 Runtime | FAIL | In the CLI probe, saving an unmatched row as `?` or `s` returned exit 0 on the base and exit 2 with the patch after a loadable ledger entry caused the newly requested search to fail on exact-sum precision. `src/autobook/pipeline/decide.py:284`, `src/autobook/book/reader.py:1022`, `src/autobook/cli.py:367` |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate runs the substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage of merged and closed or rejected work for the changed paths — the brief records #294/PR 337, #299/PR 338, and #303/PR 339, and the path query found one synthetic base commit with no remote history to verify that coverage. `brief.md:40` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the readback behavior for look-alike split accounts separately from refusing a duplicate create when L1 would queue it and giving recovery instructions by status — these rules decide when a user must disambiguate a split and when they must take a fresh review. `docs/design/specs/review-file/v1.md:1219`, `docs/design/specs/review-file/v1.md:2181` |

The runtime probe combined the ambiguous match in C370 with the loadable wide-sum entry from the existing CLI search-refusal test. It wrote a review for a pending row with no staged match and two candidates, one of which had `fx_offered` set. After adding the wide-sum entry, it ran `decide` on the saved review with `?` and `s` separately. The base left the row pending for `?` and skipped it for `s`. The patched CLI reported “the ledger cannot be searched.” `tests/test_review_refusals.py:576`, `tests/test_review_candidates.py:2478`

Local `nox -s typos docs`, Ruff 0.17.7 lint and formatting on the touched Python files, and host collection of 4,751 tests passed. The locally assembled Python 3.13 suite had 4,618 passes. All 118 Paperless failures or setup errors were socket permission errors, and Fava was skipped because it was absent. The pinned `nox` rerun hit unavailable package installs, and Docker socket access was denied. The frozen CI and container logs supply the exact gate evidence, including the pinned formatter, lint, types, dependency licences, pytest, and container collection. `gate-logs/C4-ci.log:180`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review (advisory)

**Result: could not refute the behaviour of the fix.** No input was found that breaks one of the four behaviours. What was found: three rules the patch states that no test holds (the code obeys them today), and one consequence of G5 that the spec does not mention.

All runs were in a scratch copy with its own venv. `$PDCA_TARGET` was not changed.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_parser.py:620`: no test holds the "same posting number" half of the untouched-part rule (`docs/design/specs/review-file/v1.md:2175-2179`). I changed the lookup to match the shown text at **any** number. All 333 tests in `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` still passed.
  - Failing case under that mutant: a split of `.1` Food 10,00, `.2` `Expenses:Zero<U+200B>Width` 20,00, `.3` Household 59,00. Delete `.1`, renumber the rest, set the new `.1` to 30,00 and save with `a`. The patch exits 5, as the spec says; the mutant books to the hidden account.
  - C359 does not cover this, because its two parts are shown alike and the ambiguity filter removes them first. The missing test is a renumbered part whose shown text is unique.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/decide.py:369`: no test holds "One such entry is enough (C233)" (`docs/design/specs/review-file/v1.md:1216`). I changed G5's `any` to "all of the unchanged offered entries, and at least one". The same 333 tests still passed.
  - Failing case, C233's fifth copy: two `m` lines, both `fx_offered` `true`. One entry still moves two currencies; the other becomes regular when the `open` directive goes back to EUR. The patch exits 5 with G5; the mutant accepts the `a`, which is the double booking G5 exists to stop.
  - C370 has two `m` lines, but only one is offered, so it cannot tell the two readings apart.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_parser.py:523`: no test holds the `not block.postings` condition, which the spec states as a rule (`docs/design/specs/review-file/v1.md:2225-2227`). With the condition removed, the same 333 tests still passed.
  - Failing case: a row whose staged account is `(split)`. The user types `(split)` on the row line and adds `.0`, `.1` and `.2`. The patch accepts the split; the mutant exits 5 with "a posting line on a row that has none". C372 tests only the form without posting lines.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/decide.py:537`: G5 also refuses an `a` on a line that is a real second payment, where the same file gives the offered entry to another row.
  - Reproduced: two −10,00 EUR rows both show entry H with `fx_offered` `true`. The file has `m` on H under the first row and `a` on the second. It is accepted while H is only offered. Once the `open` directive is back to EUR, the whole file exits 5 at the second row, although the first row takes H.
  - This follows the brief's wording ("every `a` … where all of this holds"), nothing is recorded, and `a` on the second row from a new review is accepted. But neither the condition nor its reasoning (`docs/design/specs/review-file/v1.md:1197-1218`) mentions an entry another row claims. Decide whether this extra refusal is an accepted price of ruling 5.

## Attempted, could not refute

- **Red and green evidence.** Reproduced: 222 passed with the fix; 30 failed and 192 passed with the `src/` hunks reverted, the same counts as `gate-logs/C4-verify.log`. The tests for behaviours 2 to 4 run the real commands. Behaviour 1 has one test through the commands (`tests/test_review_refusals.py:175`); its others give the chart to the parser, as the brief allows.
- **Other G5 mutants.** Tests fail when the fingerprint comparison is dropped, when the ledger is not asked for rows without a match, and when G5 skips a row L1 would queue.
- **`fx_offered` against G5.** `review_file.py:1310` and `decide.py:370` both call `fx_gate.only_offered`, so a file saved on an unchanged ledger and configuration does not trip G5.
- **Posting-line limit.** 10,000 is accepted and 10,001 refused, for a split and for a candidate. The message names only the proposal ID.
- **Placeholder names.** Renderer and parser use the same form, and older reviews that spell the name are still read. The comment asks for "an account" where the column shows `(none)`, also on one part of a split.
- **Withdrawn questions.** No text in `docs/`, `src/`, `tests/` or the threat model still points to question 38, 39, 40 or 57.

Not re-run here: the full `nox -s gate`. For that I relied on `gate-logs/C4-ci.log`.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, *Where untrusted input enters*, item 5: account columns, posting numbers, statuses, and older reviews saved late), and the ledger's other writers (item 4: `open` directives and entries that changed since the review). No memo, OFX, model, pack or paperless input reaches a changed decision.

## Findings

- NEEDS-HUMAN [human] — **Low** (reachable only with two look-alike accounts the user opened) — `src/autobook/pipeline/review_parser.py:582` (`_untouched_parts`), used in `_written_split` — **two parts shown alike do not always abort: one can move to the other's account.**
  - *Input and who controls it:* the user's own amount edit on a proposed split, plus an account name in the ledger that holds a literal U+FFFD. A counterparty cannot cause this.
  - *What goes wrong:* a part shown like another part with a different staged account is read as text. If the ledger has an account spelled as shown, that text is a valid account, so the part changes account without the user touching its column.
  - *Reproduced* through `review-file` and `decide` on a synthetic ledger that opens both accounts. The split is `.1` = `Expenses:Zero<U+200B>Width` at 10,00 and `.2` = `Expenses:Zero<U+FFFD>Width` at 20,00. Saved with `a` only, `.1` is approved to the U+200B account. Saved with `a` and amounts 11,00 and 19,00, the exit code is 0 and **both** parts are approved to the U+FFFD account.
  - *Why a human:* `v1` (R11, C359) and the threat model both allow this, and the file does show the account that is booked, so the code follows its rule. But the brief asks sign-off to confirm that "two parts shown alike abort", which is not true in this case. Either accept the exception, or rule that such a part always aborts. No test covers the case: `test_c359_parts_shown_alike_are_read_as_text` uses a chart without the U+FFFD account.

No other finding.

## What I checked

- **G5 (create beside an entry that is now a regular match), `src/autobook/pipeline/decide.py:362`.** It uses the review record, the loaded ledger and the configuration, never the file's text. It runs after the "edit kept" and `confirm` outcomes and before both `create` and `queued`, so I found no path where `a` on a pending, approved or skipped row records a create without passing it. `_Ledger` now also loads rows that hold no match, so a match that was given up or never held is still judged. Dropping G3's third condition opens no gap, because G5 covers the same entries and more.
- **Placeholder names, `review_parser.py:474` and `:523`.** A staged `(split)`, `(none)` or `(orphaned match)` never becomes bookable. I probed a split with `(none)` and `(split)` parts and edited amounts: exit 5 at `a`, `?` and `s`. A row whose staged account is `(split)`, saved with `a`: exit 5. The same row with a split the user wrote under it books exactly the typed parts.
- **Untouched parts.** The staged account is used only when both the posting number and the shown column match. It still passes the chart, Equity and source-account checks at every status.
- **Posting-line limit, `review_file.py:1075`.** The check runs before the row is rendered and nothing is recorded. An oversized entry or split now stops the whole review with exit 2; before, the file was written and `decide` then refused it. The brief rules this.
- **Privacy.** The new refusals are fixed texts by row status, and the limit error names only the proposal ID. No memo, name, account or amount is quoted. The test data is synthetic.
- **Money.** The changed lines add no float and leave the integer-cent sum check as it was.
- **Tests.** The security-relevant cases are covered (C364 to C370 for G5, C360, C361 and C372 for placeholders). I ran `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` against the target: 333 passed.

Limit of G5, documented and not a finding: it judges the moment `decide` runs. An `open` directive changed after an accepted `a` is caught only by `apply`'s second search, which is not built yet (#38).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Restrict G5’s added ledger searches to decisions eligible for that rule — searching for offered entries on keep and skip decisions makes a create-only safeguard able to abort a save that creates nothing. `src/autobook/pipeline/decide.py:284`, `src/autobook/pipeline/decide.py:537`, `src/autobook/pipeline/decide.py:940`
- [ ] T5 Judgment — Confirm prior-art coverage of merged and closed or rejected work for the changed paths — the brief records #294/PR 337, #299/PR 338, and #303/PR 339, and the path query found one synthetic base commit with no remote history to verify that coverage. `brief.md:40`
- [ ] Validation — fitness-to-purpose — Confirm the readback behavior for look-alike split accounts separately from refusing a duplicate create when L1 would queue it and giving recovery instructions by status — these rules decide when a user must disambiguate a split and when they must take a fresh review. `docs/design/specs/review-file/v1.md:1219`, `docs/design/specs/review-file/v1.md:2181`
- [ ] `src/autobook/pipeline/review_parser.py:620`: no test holds the "same posting number" half of the untouched-part rule (`docs/design/specs/review-file/v1.md:2175-2179`). I changed the lookup to match the shown text at **any** number. All 333 tests in `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` still passed.
- [ ] `src/autobook/pipeline/decide.py:369`: no test holds "One such entry is enough (C233)" (`docs/design/specs/review-file/v1.md:1216`). I changed G5's `any` to "all of the unchanged offered entries, and at least one". The same 333 tests still passed.
- [ ] `src/autobook/pipeline/review_parser.py:523`: no test holds the `not block.postings` condition, which the spec states as a rule (`docs/design/specs/review-file/v1.md:2225-2227`). With the condition removed, the same 333 tests still passed.
- [ ] `src/autobook/pipeline/decide.py:537`: G5 also refuses an `a` on a line that is a real second payment, where the same file gives the offered entry to another row.
- [ ] **Low** (reachable only with two look-alike accounts the user opened) — `src/autobook/pipeline/review_parser.py:582` (`_untouched_parts`), used in `_written_split` — **two parts shown alike do not always abort: one can move to the other's account.**
- [ ] **The base does not hold the code to be changed, and the dependency list does not say so.** The brief targets `Ralphovi/autobook @ main` and declares only `Depends on: 341`. `main` (`57a9443`) has no `_only_offered` in `decide.py`, no question 57 and no C230 to C239 in `v1.md`. All of them are at `b78e296`, which is 116 commits ahead, on an integration branch that carries #294, #299, #303 and #309 among others. The brief lists #299, #294 and #303 only as "Prior-art". `dependency-state.json` shows 341 as merely `PLANNED`. Started from `main`, criterion 4 has nothing to extend. Declare the unmerged prerequisites, or state that 341 brings them in, and name the base commit or branch.
- [ ] **Criterion 4's message sends the user to a review that will not list the row, in two of its three test cases.** The brief says "The message tells the user to take a new review". `review-file` reads `staging.pending_queue`, which selects `WHERE status = 'pending'` (`staging.py:1649` ff., tip). After a confirm with `m` the row is `approved`, and after `s` it is `skipped`, so a new review omits it. A skipped row comes back only when `return_skipped` (`staging.py:1438`, tip) makes it `pending`. The query gives an `approved` row no such way back. The brief should say what the message advises for each status (for example, run `propose` first for `skipped`), and a test should follow that advice through.
- [ ] **Criterion 1 reverses a case the specification already fixes, and the brief does not mention it.** C324 (`v1.md:2894`, tip) is this scenario: a split part whose staged account holds U+200B, two amounts changed, "the accounts left alone". It requires "exit 5, at the line of `.1`: the split is now the user's, its accounts are read as text". R11 also says "In a split the user writes no part means a staged account" (`v1.md:2000`, tip), as does its table row. Criterion 5 only *adds* cases "with unused numbers", so C324 would be left contradicting the new rule. Name C324 and that R11 text as things to rewrite.
- [ ] **Criterion 1 does not say which checks an untouched part still gets.** Today every part of a written split must be in the chart, not under Equity and not the source account, at every status (`_written_split`, `review_parser.py:570` ff., tip; R11). The brief says only that a *typed* account "is judged as before". `_typed`, the pattern it cites, returns the staged account with no chart check. State the outcome for an untouched part whose staged account is an Equity account, the source account, or no longer in the ledger, at both `?` and `a`.
- [ ] **Criterion 1's identity rule can book to a part the user deleted.** It matches on posting number plus shown text, and it covers changes to the *number* of parts. Parts must be numbered without gaps, so deleting part 1 renumbers the rest. Escaping is many-to-one, since every unshowable character becomes U+FFFD (`_shown`/`_column`, `review_file.py:597-604`, tip). If old parts 1 and 2 are shown alike, old part 2 renumbered to 1 books silently to deleted part 1's account, where today the file normally aborts. If they are not shown alike, the renumbered part still aborts. Say whether an ambiguous match aborts, and add a test that changes the number of parts. The one test described changes only amounts.
- [ ] **Criterion 2 needs a parser change, but the brief points only at the renderer.** The citations for 2 are `_shown_as_proposed` and `_PLACEHOLDERS` in `review_file.py`. If the renderer alone writes `(none)` for a staged `(split)`, `_typed` (`review_parser.py:473`, tip) compares it with `_shown_account(proposed)`, still `(split)`, and treats the untouched column as typed over. For a part of a proposed split, `_split_postings` then raises "a posting needs an account" whatever the status, so the unchanged file is still refused. C325 also requires exit 5 when a user types `(none)` over a part, so the parser must tell the two apart. Name the parser side, and test a split part as well as a row's account.
- [ ] **Criterion 2's candidate-posting clause has no reachable failing case.** The rule covers "a candidate's postings", but the brief itself says "Beancount opens no such account", and candidate postings come from the loaded ledger. The stated test, `review-file` then `decide`, cannot produce one. Drop the clause, or say it is checked at renderer level only.
- [ ] **Invariant (b) contradicts criterion 4.** The invariant says "No approval creates a line beside an entry that the review showed and that now counts as its match". Criterion 4 requires C126, C128 and C129 to stay accepted. In those cases the review showed an *ordinary* match and `a` creates beside it. A reviewer holding the patch to the invariant would fail a correct patch. Limit (b) to entries the review showed as a §7 offer (`fx_offered` `true`).
- [ ] **Criterion 4 does not say what happens when L1 queues the row.** It refuses every `a` "that would record a create". G3 today refuses "whether or not L1 queues the row" (`v1.md:979` ff., tip), while a queued `a` ends `pending` with no create recorded (`_Table.unapplied` returns `queued`, not `create`). Read literally, the new rule is narrower than the G3 it extends. State the outcome for a queued `a` on the typed-over, `chosen` and `skipped` paths.
- [ ] **Withdrawing question 57 requires edits to question 58, which the brief puts out of scope.** Question 58 says "The first gap of question 57 is therefore the usual route today … It stays open here, for a follow-up" (`v1.md:3396-3398`, tip). That becomes false and points at a withdrawn number. Question 58 and `v1.md:1085` (tip) also say `decide` lacks G3's exception, although `_only_offered` implements it at the tip. Allow the question 58 edits this change forces, and say whether 341 or this bundle corrects the stale "as built" text.
- [ ] **"One logical fix" is four.** Untouched-part parsing, placeholder rendering, a posting-line limit and G3's reach touch different code and have separate rules, tests and red legs. Behaviours 1 to 3 concern reading or writing the file. Behaviour 4 changes which decisions `decide` accepts, is the riskiest, and is the only one with a stated user-facing price. A dispute over 4 at sign-off would hold back the other three. Consider making 4 its own bundle. If the maintainer has already ruled on this grouping, cite where.
- [ ] **The maintainer's rulings cannot be checked from this bundle.** "The four outcomes are the maintainer's, given when this split was accepted" has no link, quote or date, and no tracker record was supplied. The specification says of 38, 39 and 40 that the answer "is not decided", and of 57 that the gaps are "left open here", so this sentence is the only authority for all four outcomes. Quote or link the ruling.
- [ ] `src/autobook/pipeline/decide.py:362` (raised at `:537`): G5 does not ask whether **another row already has the entry**, so it refuses a legitimate second payment, with a reason that is not true for that row. `_booked_beside` (`src/autobook/pipeline/review_file.py:766`) states the opposite principle: an entry another row claims "is that row's line, so this one is a second payment".
- [ ] **Low** (by outcome it is the Critical class "a split posting's account differs", but only the user's own chart can cause it). `src/autobook/pipeline/review_parser.py:581`, `:609`. **Two parts shown alike do not always abort.**
- [ ] `src/autobook/pipeline/review_parser.py:609` (with `:581`; rule at `docs/design/specs/review-file/v1.md:2181`): **an untouched part can still be booked to another account, silently.** The brief lists "two parts shown alike abort" for confirmation at sign-off. That is not always true.
- [ ] `src/autobook/pipeline/decide.py:537` (message at `:124`; C367 at `docs/design/specs/review-file/v1.md:3146`): **G5 also refuses a file that only repeats a create already recorded, and this blocks the file's other rows.**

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Restrict G5’s added ledger searches to decisions eligible for that rule — searching for offered entries on keep and skip decisions makes a create-only safeguard able to abort a save that creates nothing. `src/autobook/pipeline/decide.py:284`, `src/autobook/pipeline/decide.py:537`, `src/autobook/pipeline/decide.py:940`; `src/autobook/pipeline/review_parser.py:620`: no test holds the "same posting number" half of the untouched-part rule (`docs/design/specs/review-file/v1.md:2175-2179`). I changed the lookup to match the shown text at **any** number. All 333 tests in `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` still passed.; `src/autobook/pipeline/decide.py:369`: no test holds "One such entry is enough (C233)" (`docs/design/specs/review-file/v1.md:1216`). I changed G5's `any` to "all of the unchanged offered entries, and at least one". The same 333 tests still passed.; `src/autobook/pipeline/review_parser.py:523`: no test holds the `not block.postings` condition, which the spec states as a rule (`docs/design/specs/review-file/v1.md:2225-2227`). With the condition removed, the same 333 tests still passed.. Deferred, not addressed here: 15 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 12 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
