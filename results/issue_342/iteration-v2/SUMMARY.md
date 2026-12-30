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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (29 of 216 failed), green with it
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

Review issue #342’s four fixes for edited splits, placeholder accounts, oversized reviews, and duplicate creates from older reviews.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines what an unchanged review must preserve, which stale approvals must be refused, and which creates and edits must still be accepted (`brief.md:9`, `brief.md:20`, `brief.md:29`). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed, 29 of 216 tests failed, including cases for all four defects, and the unchanged-result controls passed (`tests/test_review_refusals.py:156`, `:282`, `:409`, `:474`, `:624`, `gate-logs/C4-verify.log:20938`). |
| C3 Change | PASS | The four changes stay within review rendering, parsing and staging decisions, with the withdrawn questions and corresponding rule updates in v1 (`docs/design/specs/review-file/v1.md:1197`, `:2174`, `:3394`, `:3546`). |
| C4 Verification (red→green) | PASS | The independent run reproduced 29 assertion failures before the fix and 216 passes after it. Frozen logs also show the full nox gate and container collection passing (`gate-logs/C4-verify.log:20967`, `gate-logs/C4-ci.log:179`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve still-current reviews across an upgrade. Two pre-fix reviews with untouched placeholder-named split parts went from exit 0 to exit 5 against the same staged data and ledger (`src/autobook/pipeline/review_parser.py:481`, `:640`). |
| T1 Structure | PASS | A shared display rule keeps newly rendered and parsed account columns aligned. The duplicate-create check uses the loaded ledger and the same FX predicate as the renderer (`src/autobook/pipeline/review_file.py:611`, `:1309`, `src/autobook/pipeline/review_parser.py:470`, `src/autobook/pipeline/decide.py:362`). |
| T2 Shape | PASS | Refusals disclose only the proposal ID or fixed recovery text. The threat-model update covers the changed input and approval boundaries (`src/autobook/pipeline/review_file.py:1421`, `src/autobook/pipeline/decide.py:537`, `.oss-scanner/threat_model.md:763`, `:784`, `:820`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Both 10,000-posting cases ran through rendering and `decide` with the ledger reader. The 10,001-posting cases returned exit 2 with empty output and byte-identical staging (`tests/test_review_refusals.py:385`, `:399`, `:424`, `src/autobook/pipeline/review_file.py:1075`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs again at publish for the substantive audit (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | Affected-file checks found the merged renderer, parser and spec work and the open prerequisites. Closed-issue and closed-unmerged PR searches surfaced related work without a prior disposition of these four fixes (`brief.md:32`, `:40`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm the literal-account fallback when distinct staged accounts display identically, the G5 refusal when L1 would only queue the create, and the recovery steps for pending, approved and skipped rows. These choices determine which saved edits can be approved and when the user has to review the row again (`brief.md:51`, `docs/design/specs/review-file/v1.md:1220`, `:2181`). |

### Reproduced compatibility regression

On the pre-fix code, I staged two synthetic splits with one part respectively named `(split)` and `(orphaned match)`, generated each file with `review-file`, and ran `decide --from FILE --check` with every mark and amount unchanged. Both returned 0. With the patch restored, the same files and review records returned exit 5 and `no such account in the ledger` at the first split part. The former renderer wrote `(split)` and `(orphaned�match)` for those columns. The parser now recognizes only the new `(none)` spelling as unchanged. The new-file test creates its review with the same renderer version it uses to decide it, so it misses this upgrade case (`src/autobook/pipeline/review_parser.py:470`, `:481`, `:640`, `tests/test_review_refusals.py:298`).

### Evidence and sign-off

- The disposable base contains `_only_offered` and open questions 38 and 57. Reverse-apply verification and `git diff --check` passed after the patch was restored. The local spelling and docs sessions passed, and the changed-file check confirmed that both flagged review modules and the threat model were updated (`brief.md:32`, `gate-logs/T2-threat-model.log:10`).
- The full local `nox -s gate` could not install several dependencies in the sandbox, and the Docker socket was inaccessible. The frozen nox run exercised the declared `nox` and `typos` dependencies and reports 4,733 passes. The frozen container run collected 4,745 tests. Local Python 3.13 collection with cached packages also collected 4,745 tests, with the optional Fava module skipped (`gate-logs/C4-ci.log:149`, `:162`, `:179`, `gate-logs/C4-testenv-collect.log:41`).
- Compared the affected filenames against merged render, decide and spec PRs and against the three open prerequisite PRs listed in the brief. The closed-issue search found the earlier work on user-authored splits. The closed-unmerged PR search returned no matches. [Render #213](https://github.com/Ralphovi/autobook/pull/213), [Decide #225](https://github.com/Ralphovi/autobook/pull/225), [Spec #290](https://github.com/Ralphovi/autobook/pull/290), [Splits #226](https://github.com/Ralphovi/autobook/issues/226), [PR #337](https://github.com/Ralphovi/autobook/pull/337), [PR #338](https://github.com/Ralphovi/autobook/pull/338), [PR #339](https://github.com/Ralphovi/autobook/pull/339).
- With a synthetic chart that also contained the literal displayed spelling, I changed both amounts on a split whose distinct staged account names display alike. The parser accepted it and chose the literal account for both parts. The bundled cases verified refusal when the chart lacks that spelling, refusal when L1 would queue the duplicate create, and recovery to a fresh review for each of the three statuses (`src/autobook/pipeline/review_parser.py:571`, `:609`, `tests/test_review_refusals.py:211`, `:474`, `:487`, `:505`, `:541`).
- The broader local pytest run passed 4,612 tests. One failure and 117 setup errors were in `tests/test_paperless.py`, where the sandbox denied creation of IPv4 sockets. The frozen nox run passed the Paperless cases (`tests/test_paperless.py:116`, `gate-logs/C4-ci.log:101`, `gate-logs/C4-ci.log:149`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 342

**Result: the red→green evidence holds, and I found no implementation defect.** Two findings need a human decision. Both are behaviour that the patch writes into the specification on purpose, but whose effect goes further than the brief says plainly.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/review_parser.py:609` (with `:581`; rule at `docs/design/specs/review-file/v1.md:2181`): **an untouched part can still be booked to another account, silently.** The brief lists "two parts shown alike abort" for confirmation at sign-off. That is not always true.
  - Case I ran through the real `decide` command: the ledger opens `Expenses:Zero<U+200B>Width` and `Expenses:Zero<U+FFFD>Width`, and a rule proposes a split with one part to each. I changed only the two amounts and saved with `a`.
  - Result: exit 0, and **both** parts are approved to the U+FFFD account. Part `.1` moved off its staged account although its column was never touched.
  - This follows the rule as written ("aborts unless the loaded ledger has an account spelled as shown"). But whenever one of the two alike parts is itself the account spelled as shown, and the ledger has it, the rule books instead of aborting. `test_c359_parts_shown_alike_are_read_as_text` (`tests/test_review_refusals.py:211`) covers only the aborting case.
  - Decision: keep "read as text", or refuse such a part outright. The names needed are unusual, so exposure is small.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/decide.py:537` (message at `:124`; C367 at `docs/design/specs/review-file/v1.md:3146`): **G5 also refuses a file that only repeats a create already recorded, and this blocks the file's other rows.**
  - Case I ran: one review lists ONE (entry only offered) and TWO (ordinary). Save `a` on ONE: accepted. Change the `open` directive back. Mark TWO `a` in the same file, with ONE still `a`: exit 5, nothing recorded. Without the patch the same file is accepted.
  - The refusal protects nothing for ONE: its create stays approved either way. The message then suggests saving ONE with `?`. That lets TWO through, but withdraws ONE's approval. What works is a new review, which lists only TWO; the message for an `approved` row does not say that it is the way to decide the other rows.
  - The brief's "every `a` that would record a create" can be read either way for an identical create. The patch settles it in C367.
  - Decision: accept C367, or let an identical, already approved create pass.

## Minor, not worth a rebuild alone

- `docs/design/specs/review-file/v1.md:1487` and `src/autobook/pipeline/review_file.py:653` still say "the first two conditions of G3's exception". The exception now has only two.
- `docs/design/specs/review-file/v1.md:396`, `:454` and `:470` name G3 and G4 as what decides an `a` that creates, and do not name the new G5.

## What I tried and could not refute

- **Evidence.** I re-ran `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` on copies of the target. With the fix: 327 passed. With only `src/` reverted: 29 failed, the same count as `gate-logs/C4-verify.log`. Each of the four behaviours has red tests, and they fail on assertions, not on imports. Apart from the parser tests that are given a chart, they run the production commands.
- **`(none)` cases.** The `(none)` variants of C360 and C361 also pass without the fix. This is expected, since that name was already shown so. `(split)` and `(orphaned match)` are red.
- **Iteration 1's finding** (the comment above a row that shows `(none)`) is fixed. I also ran a case the tests lack, a proposed split under a match that has a copy: the comment asks for "an account" on `.1`, and following it is accepted.
- **G5 bypasses.** I tried an edit that changes a search followed by the same file again, then another account typed over; and a row matched to an ordinary entry with an offered one beside it. No create was recorded. `a` that confirms the ordinary match is still accepted.
- **G5 dead ends.** Where another row has since claimed the entry, the older review is refused, but a new review takes the `a`.
- **Posting-line limit.** By reading: the count includes the source posting, leaves out orphaned rows, which are written without posting lines, and covers candidate lines.

## Limits of this check

- I did not re-run `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- While setting up, I installed 14 packages into an environment that already existed in the shared temporary directory, `/tmp/claude-1000/venv` (dated 2026-12-28), and used the package cache beside it. Nothing there was replaced or removed. The results above come from a separate environment in this leaf's working directory.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs touched:** the review file as handed back (threat model, input 5), staged account names shown in it, and the user's ledger (`open` directives, entries under a row). No memo, paperless, model, log or network path changes.

**Result: no finding.** Nothing here needs a human decision from the security side.

What I checked, by reading the source and the frozen gate logs. I ran no tests myself: the dependencies could not be installed in this sandbox. The `C4-verify` log shows 29 of 216 tests red without the fix and all 216 green with it.

- **Untouched split part (`src/autobook/pipeline/review_parser.py:571`, `_untouched_parts`, `_written_split`): no finding.** The staged account is used only when both the posting number and the shown column match the proposal. It then goes through the same checks as before at every status: in the chart, not Equity, not the source account. Amounts stay integer cents and the sum must be exactly zero. A column that parts with different accounts share is not resolved to either of them. The tests cover hidden characters (U+200B, U+200C), renumbering and typed accounts.
- **Placeholder names (`src/autobook/pipeline/review_file.py:611`, `_account_shown`): no finding.** Renderer and parser use the same function, so a staged `(split)` can no longer change how the parser reads the row's structure. `a` on such a row still fails the chart check, and the tests cover this for the row and for a split part.
- **Posting-line limit (`src/autobook/pipeline/review_file.py:1075`, `_check_posting_lines`): no finding.** The 10,000 bound matches the parser's one-to-four-digit posting number. The check runs before the row is rendered. The error holds the proposal ID and no memo, name, account or amount. One entry over the limit stops the whole review, which is loud, writes nothing, and is what the brief asks for.
- **Booking beside an offered entry (`src/autobook/pipeline/decide.py:362`, `_regular_now`, `_Table.unapplied` at `:537`): no finding.** Identity and fingerprint come from the review record, never from the file. The ledger lookup now includes every listed row whose review showed an offered entry, so a row with no match is judged too. The refusal comes before both the `create` and the `queued` outcome, whatever the row's match. Removing the third condition from `_only_offered` opens no gap: an unchanged entry that is a regular match by now is refused by the new check, which also covers accounts typed over, `chosen` matches and `skipped` rows. The messages are fixed text.

Notes, not findings:

- Parts shown alike do not always abort (`src/autobook/pipeline/review_parser.py:571`, `_untouched_parts`). By reading, a split staged to `Expenses:Zero<U+200B>Width` and to an account literally spelled `Expenses:Zero<U+FFFD>Width`, with both amounts edited, books both parts to the second account if the ledger opens it. The patch does not introduce this, and `docs/design/specs/review-file/v1.md:2181` (R11, *Two parts shown alike*) states the exception. It matters only because the brief's summary for sign-off says such parts "abort".
- An `a` recorded while the entry is still only offered stays approved if the `open` directive changes before `apply`. The threat model and the specification (C367) both say so, and it is left to `apply`'s second search (#38, not built).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C5 Causal adequacy — Preserve still-current reviews across an upgrade. Two pre-fix reviews with untouched placeholder-named split parts went from exit 0 to exit 5 against the same staged data and ledger (`src/autobook/pipeline/review_parser.py:481`, `:640`).
- [ ] Validation — fitness-to-purpose — Confirm the literal-account fallback when distinct staged accounts display identically, the G5 refusal when L1 would only queue the create, and the recovery steps for pending, approved and skipped rows. These choices determine which saved edits can be approved and when the user has to review the row again (`brief.md:51`, `docs/design/specs/review-file/v1.md:1220`, `:2181`).
- [ ] `src/autobook/pipeline/review_parser.py:609` (with `:581`; rule at `docs/design/specs/review-file/v1.md:2181`): **an untouched part can still be booked to another account, silently.** The brief lists "two parts shown alike abort" for confirmation at sign-off. That is not always true.
- [ ] `src/autobook/pipeline/decide.py:537` (message at `:124`; C367 at `docs/design/specs/review-file/v1.md:3146`): **G5 also refuses a file that only repeats a create already recorded, and this blocks the file's other rows.**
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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve still-current reviews across an upgrade. Two pre-fix reviews with untouched placeholder-named split parts went from exit 0 to exit 5 against the same staged data and ledger (`src/autobook/pipeline/review_parser.py:481`, `:640`).. Deferred, not addressed here: 14 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 12 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
