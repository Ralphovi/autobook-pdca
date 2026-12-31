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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (19 of 206 failed), green with it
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

Review the fixes for preserving untouched split destinations, rendering placeholder-named accounts, enforcing the posting-line limit, and preventing duplicate creates from older reviews.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable outcomes for all four defects, including exact exit codes, unchanged cases, and recovery after a stale approval (`brief.md:9`, `docs/design/specs/review-file/v1.md:3134`). |
| C2 Reproduction (red pre-fix) | PASS | With the source fix stashed and the tests retained, 19 of 206 failed. The failures included an untouched destination read as text, a placeholder review refused unchanged, a 10,001-line review emitted, and older approvals accepted (`review-pre-fix.log`, `gate-logs/C4-verify.log:20707`). |
| C3 Change | PASS | The patch stays within the four review behaviors and their specification, architecture, and threat-model updates. Questions 38–40 and 57 are withdrawn, and question 58 retains the version-gate and matched-row caveats (`docs/design/specs/review-file/v1.md:3390`, `docs/design/specs/review-file/v1.md:3542`). |
| C4 Verification (red→green) | PASS | Restoring the patch took the same 206 tests from 19 failures to 206 passes. Frozen logs independently report 4,723 passing tests and successful spelling, docs, and licence checks, plus 4,735 tests collected in the book image (`gate-logs/C4-verify.log:20727`, `gate-logs/C4-ci.log:149`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Unchanged split columns retain their staged accounts under the same chart, Equity, source, and exact-sum checks. Duplicate creates are refused before staging writes when the offered entry retains both its identity and fingerprint and qualifies as a regular match (`src/autobook/pipeline/review_parser.py:609`, `src/autobook/pipeline/decide.py:362`, `src/autobook/pipeline/decide.py:1069`). |
| T1 Structure | PASS | Renderer and parser share the staged-account display rule. The duplicate-create decision uses the existing ledger identity lookup and FX policy within `decide`’s existing transaction (`src/autobook/pipeline/review_file.py:611`, `src/autobook/pipeline/review_parser.py:470`, `src/autobook/pipeline/decide.py:295`). |
| T2 Shape | PASS | Oversized reviews expose only the proposal ID and abort before output or review recording. The threat model covers staged-account interpretation and the refusal boundary, and the touch check and local import-boundary tests passed (`tests/test_review_refusals.py:309`, `.oss-scanner/threat_model.md:764`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | CLI tests accepted 10,000 postings and refused 10,001 for both staged splits and ledger candidates. The status-specific paths each got the row into a fresh review (`tests/test_review_refusals.py:323`, `tests/test_review_refusals.py:348`, `tests/test_review_refusals.py:398`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate records the deferral and runs the substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | The replay preserves ordinary-match creates, changed or still-offered entries, and search-changing edits. Path history and closed work showed prior split and candidate handling, with no duplicate fix for this slice (`tests/test_review_refusals.py:502`, `tests/test_review_refusals.py:548`, `brief.md:40`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the edited-split rules and the decision to refuse an older approval even when L1 would only queue it, with the recovery instructions for pending, skipped, and approved rows. These choices determine when users must correct a split or obtain a fresh review before booking (`brief.md:51`, `docs/design/specs/review-file/v1.md:1220`, `docs/design/specs/review-file/v1.md:2180`). |

The local replay used Python 3.13 and cached runtime packages. The full local `nox -s gate` could not install its pinned dependencies, and Docker socket access was denied. Local spelling, docs checks, targeted formatting and lint checks with Ruff 0.17.7, and 387 adjacent tests passed. The full gate and book-image verdicts use the frozen logs.

The prior-art check covered all eight affected paths in default-branch history and checked closed issues and unmerged pull requests. The earlier merged split work addressed accepting user-written splits. The three stacked pull requests named in the brief cover the surrounding split, candidate, and reject-mark behavior. [#226](https://github.com/Ralphovi/autobook/issues/226), [PR 337](https://github.com/Ralphovi/autobook/pull/337), [PR 338](https://github.com/Ralphovi/autobook/pull/338), [PR 339](https://github.com/Ralphovi/autobook/pull/339).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — review-file refused unchanged, and double booking

Verdict: the core of the fix was **not refuted**. Two findings, both reproduced against the pre-fix and post-fix source. The first is a comment that breaks a MUST of `v1`; the second is a cost of behaviour 4 that the brief does not mention.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:708`: the renderer changed the account column to `(none)` but not the comment above it. `_creates` still decides between "an account" and "another account" from the raw staged value (`none = not (row.destination or row.splits)`). `v1` R4 (`docs/design/specs/review-file/v1.md:1516-1518`) says `a` "needs another account, or one at all where the row shows `(none)`. The comment MUST say so".
  - **Failing case:** a row with `proposed_account="(split)"`, matched (`search`) to an entry section 7 only offers. `review-file` now writes `(none)` in the column and, above it, "a needs **another account** first". The same row with no staged account gets "a needs **an account** first".
  - Before the patch the column read `(split)`, so the comment was consistent; the patch introduces the mismatch. C360 (`tests/test_review_refusals.py:263`) checks the column only, so no test sees it. Only the text is wrong; no decision changes.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/decide.py:362` (raised at `:537`): G5 does not ask whether **another row already has the entry**, so it refuses a legitimate second payment, with a reason that is not true for that row. `_booked_beside` (`src/autobook/pipeline/review_file.py:766`) states the opposite principle: an entry another row claims "is that row's line, so this one is a second payment".
  - **Failing case:** two bank lines ONE and TWO of -10,00 EUR and one ledger entry H, shown as offered under both. The user saves `m` on ONE and `a` on TWO, `decide` accepts and records both, then the `open` directive goes back to EUR alone. Saving the same file again, for example to decide a further row, now exits 5 for the whole file, saying `a` "cannot book the line beside it". H is ONE's approved match. The pre-fix code accepts this.
  - It also happens where ONE is approved and TWO still pending, and where both marks are in one file recorded for the first time. In the pending cases a new review then accepts the very same `a` on TWO with the ledger unchanged, so the refusal prevented no double booking there.
  - This follows the brief's conditions and `v1` G5 ("nothing else is asked") literally, so it is not a coding slip. The ruling accepted that the user "sometimes has to take a new review", but neither the brief nor C364 to C370 mentions a claimed entry. Decide whether to accept this and add a case for it, or to exempt an entry another row claims.

## Evidence

- **Red→green reproduced** in a scratch copy: 206 passed with the fix. With the three `src/` files reverted, 18 of the 47 tests in `tests/test_review_refusals.py` fail. With `test_the_exception_ends_once_section_7_no_longer_only_offers` in the other module, that is the 19 in `gate-logs/C4-verify.log`. I did not re-run the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **The red is for the stated reasons** for all four behaviours, and the tests run the real CLI or the production parser. One qualification: C365 with `a` (`tests/test_review_refusals.py:411`) is red only because the **message** changed. The pre-fix code already refused that file (exit 5, G3), so it is not evidence of a closed double booking. C364, C365 with `m`, C366, C367, C368 and C370 are: the pre-fix code accepted each.

## Attempted and could not refute

- **G5** (`src/autobook/pipeline/decide.py:362`): four mutations are each caught by tests: dropping the fingerprint comparison, not loading the ledger lines of unmatched rows, `any` to `all`, and one message for every status.
- **The advice in the message**: also followed for a `skipped` row whose entry another row had claimed by then; `propose` and a new review list the row.
- **Untouched parts** (`src/autobook/pipeline/review_parser.py:571`): deleting and renumbering parts, parts shown alike with the same or different accounts, and a chart that also has the account as shown. Ignoring the "shown alike" rule fails C359.
- **Posting-line limit** (`src/autobook/pipeline/review_file.py:1060`): the boundary is right for a split (source posting plus 9999 parts) and for a candidate entry.
- **Withdrawn questions**: no text under `docs`, `src`, `tests` or `.oss-scanner` still points to question 38, 39, 40 or 57.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: the review file as handed back (threat model input 5: the account column and `a` on a row); staged account names shown in it; and the entries and `open` directives of the loaded ledger, which decide G5 and the posting-line limit.

## Findings

- NEEDS-HUMAN [human] — **Low** (by outcome it is the Critical class "a split posting's account differs", but only the user's own chart can cause it). `src/autobook/pipeline/review_parser.py:581`, `:609`. **Two parts shown alike do not always abort.**
  - **Input and who controls it:** account names in the user's ledger, as staged in a proposed split. No bank or memo text reaches this.
  - **What goes wrong:** a part shown like another part with a different account is read as text. If the ledger has an account literally spelled with U+FFFD, that text is a valid account. Both parts are then booked to it, although the user changed only amounts.
  - **Reproduced** through `review-file` and `decide` on a synthetic ledger that opens `Expenses:Zero<U+200B>Width` and `Expenses:Zero<U+FFFD>Width`. The split is 12,50 to the first and 76,50 to the second. Saved with `a` and the amounts changed to 10,00 and 79,00, `decide` exits 0 and approves both parts to `Expenses:Zero<U+FFFD>Width`. The 10,00 has silently left its staged account.
  - **Why a human:** the patch did not introduce this reading, and the new R11 text allows it ("aborts unless the loaded ledger has an account spelled as shown"). But the brief asks sign-off to confirm that "two parts shown alike abort", which is not quite what is built. Either accept the exception, or have the parser refuse an ambiguous untouched column outright. No test covers this case.

- **Low** (test comment, no wrong booking). `tests/test_review_refusals.py:57`. The comment says no Beancount ledger opens names holding U+200B or U+200C, and the brief gives the same reason for passing the chart straight to the parser. I loaded `open` directives for names with U+200B, U+202E, U+00AD and U+FFFD, and Beancount accepted each without an error. The C324 row in the specification also assumes a ledger that has such an account. So escaped accounts are reachable from a real ledger, and C324, C358 and C359 could run end to end. I ran C324's case that way (U+200B part, amounts changed): it is approved to the staged account, as intended.

## Checked, no finding

- **An untouched part redirected to another account** (`review_parser.py:571-609`). The lookup needs both the posting number and the shown column. Deleting and renumbering parts therefore cannot pick up another part's staged account, except in the look-alike case above. The staged account still passes the chart, Equity and source-account checks at every status.
- **Placeholder names** (`review_file.py:611`, `review_parser.py:470`). The renderer and the parser share one function. A row or part staged as `(split)`, `(none)` or `(orphaned match)` shows `(none)`, and `a` on it is refused until an account is typed. Beancount cannot open these names.
- **Posting-line limit** (`review_file.py:1060`). It is checked before anything is recorded, and the error carries the proposal ID only: no memo, account or amount. One ledger entry of more than 10,000 postings stops the whole review, which is the maintainer's recorded ruling.
- **G5, booking beside an offered entry** (`decide.py:339-374`, `:537`).
  - `decide` always builds the ledger view, and it now includes every listed row whose review showed an offered entry. A row with no match, or one that was skipped, is therefore judged too.
  - Lines of kind `m` come only from the exact search in the source account, which is the account G5 searches again.
  - The refusal comes before both the "queued" and the "create" outcomes. The paths that return earlier record no create.
  - Taking the "still only offered" test out of G3's exception opens no gap: G5 makes the same test for every entry shown as offered.
  - The messages are fixed text and quote nothing.
  - A ledger change after `decide` is left to `apply` (#38), as the threat model says.
- **Not touched:** float money, model or paperless traffic, new logging, dependencies, and `beancount` imports. The new fixtures are synthetic.
- **Test coverage:** apart from the look-alike case above, the new tests cover the unfriendly paths: `a` after `m`, after `s`, after a give-up, with the account typed over, and beside an entry the row was not matched to.

How this was checked: I ran the patch's new test module together with my two reproducers from the scratch directory, and all passed. For the full gate I relied on `gate-logs/`.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] Validation — fitness-to-purpose — Confirm the edited-split rules and the decision to refuse an older approval even when L1 would only queue it, with the recovery instructions for pending, skipped, and approved rows. These choices determine when users must correct a split or obtain a fresh review before booking (`brief.md:51`, `docs/design/specs/review-file/v1.md:1220`, `docs/design/specs/review-file/v1.md:2180`).
- [ ] `src/autobook/pipeline/review_file.py:708`: the renderer changed the account column to `(none)` but not the comment above it. `_creates` still decides between "an account" and "another account" from the raw staged value (`none = not (row.destination or row.splits)`). `v1` R4 (`docs/design/specs/review-file/v1.md:1516-1518`) says `a` "needs another account, or one at all where the row shows `(none)`. The comment MUST say so".
- [ ] `src/autobook/pipeline/decide.py:362` (raised at `:537`): G5 does not ask whether **another row already has the entry**, so it refuses a legitimate second payment, with a reason that is not true for that row. `_booked_beside` (`src/autobook/pipeline/review_file.py:766`) states the opposite principle: an entry another row claims "is that row's line, so this one is a second payment".
- [ ] **Low** (by outcome it is the Critical class "a split posting's account differs", but only the user's own chart can cause it). `src/autobook/pipeline/review_parser.py:581`, `:609`. **Two parts shown alike do not always abort.**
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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — `src/autobook/pipeline/review_file.py:708`: the renderer changed the account column to `(none)` but not the comment above it. `_creates` still decides between "an account" and "another account" from the raw staged value (`none = not (row.destination or row.splits)`). `v1` R4 (`docs/design/specs/review-file/v1.md:1516-1518`) says `a` "needs another account, or one at all where the row shows `(none)`. The comment MUST say so".. Deferred, not addressed here: 14 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 12 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
