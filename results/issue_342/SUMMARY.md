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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (37 of 257 failed), green with it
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

Review #342 fixes four review-file behaviors: preserving staged accounts on untouched parts of edited splits, rendering placeholder-named accounts, refusing oversized posting lists, and preventing an older approval from creating a duplicate beside an entry that is now a regular match.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | R4 and R9–R11 define when a saved review must be accepted or refused, including the 10,000-line boundary and the older-review cases. `docs/design/specs/review-file/v1.md:1197`, `docs/design/specs/review-file/v1.md:1859`, `docs/design/specs/review-file/v1.md:2185`, `docs/design/specs/review-file/v1.md:2225`. |
| C2 Reproduction (red pre-fix) | PASS | The independent pre-fix run collected all 257 bundle tests and reproduced each defect: escaped account recovery, placeholder round-tripping, 10,001-line refusal, and stale approval. It finished with 37 failures and 220 passes. `tests/test_review_refusals.py:163`, `tests/test_review_refusals.py:328`, `tests/test_review_refusals.py:497`, `tests/test_review_refusals.py:570`, `gate-logs/C4-verify.log:21293`. |
| C3 Change | PASS | The changes address the four specified behaviors and keep the affected conformance cases, architecture, and threat model in agreement. The withdrawn questions stay numbered and question 58 retains the staging behavior it documents. `docs/design/specs/review-file/v1.md:3418`, `docs/design/specs/review-file/v1.md:3567`, `docs/design/architecture/05-building-block-view.md:2179`, `.oss-scanner/threat_model.md:785`. |
| C4 Verification (red→green) | PASS | The independent bundle run went from 37 failures to 257 passes, and 650 adjacent tests passed. The frozen logs show all eight `nox` sessions succeeding and 4,786 tests collecting in the book image. `gate-logs/C4-verify.log:15`, `gate-logs/C4-ci.log:179`, `gate-logs/C4-testenv-collect.log:41`. |
| C5 Causal adequacy | PASS | An untouched split part keeps its intended account and still faces chart, source, and Equity checks. G5 prevents an approved create based on an unchanged entry that now qualifies as a regular match, including when a different entry was attached to the row. `src/autobook/pipeline/review_parser.py:615`, `src/autobook/pipeline/decide.py:371`, `tests/test_review_refusals.py:665`. |
| T1 Structure | PASS | The renderer and parser share the displayed-account rule, and staging decisions are planned before any are recorded. An oversized or refused file therefore cannot partially record the review or its decisions. `src/autobook/pipeline/review_file.py:611`, `src/autobook/pipeline/review_parser.py:470`, `src/autobook/cli.py:639`, `src/autobook/pipeline/decide.py:1079`. |
| T2 Shape | PASS | The threat model covers ambiguous account text, the posting-count boundary, and duplicate prevention. The independent privacy and import-boundary tests passed, including that an oversized review prints only the proposal ID and leaves staging byte-identical. `.oss-scanner/threat_model.md:765`, `.oss-scanner/threat_model.md:822`, `tests/test_review_refusals.py:474`, `gate-logs/T2-threat-model.log:10`. |
| T3 Runtime | PASS | Both proposed splits and ledger candidates round-trip at 10,000 posting lines and refuse 10,001 without output. The CLI tests also exercise a real Beancount ledger with an unanswerable search and show that saves outside G5's create cases still succeed. `tests/test_review_refusals.py:487`, `tests/test_review_refusals.py:512`, `tests/test_review_refusals.py:849`, `tests/test_review_refusals.py:871`. |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the audit and runs it at publish. `gate-logs/T4-contribution.log:10`. |
| T5 Judgment | NEEDS-HUMAN | Confirm the merge order for #341 and its prerequisite PRs before landing #342. The verified integration base contains prerequisite work that GitHub still shows as open, and those PRs touch the same decision and specification paths. `docs/design/specs/review-file/v1.md:1197`. |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that ambiguous split accounts fall back to literal text, an older approval is refused even when an unchanged create would only queue, and each status-specific message gives users the right recovery path. These choices determine when users must correct or regenerate a saved review. `docs/design/specs/review-file/v1.md:1220`, `docs/design/specs/review-file/v1.md:1237`, `docs/design/specs/review-file/v1.md:2193`. |

The independent red leg used the target's pre-fix source exported from its local Git base and kept both current test files. The green leg ran against the patched target. Local `nox -s typos docs` passed. The full `nox` result comes from the frozen gate log. The local host collected 4,786 tests with the optional Fava module skipped. Docker access was unavailable locally, so the book-image result comes from the frozen container log.

The prior-art search covered all eight affected file paths and included closed work and merged PRs. Changed-file lists confirmed overlap with the original renderer and decide work and with the three cited prerequisites. The searches for the four symptoms found #342 and earlier design work, with no competing closed fix surfaced. [Renderer PR #213](https://github.com/Ralphovi/autobook/pull/213), [decide PR #225](https://github.com/Ralphovi/autobook/pull/225), [PR #337](https://github.com/Ralphovi/autobook/pull/337), [PR #338](https://github.com/Ralphovi/autobook/pull/338), [PR #339](https://github.com/Ralphovi/autobook/pull/339), [issue #341](https://github.com/Ralphovi/autobook/issues/341).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 342, iteration 4

**Result:** I could not refute the fix against the brief. One behaviour needs a human decision. One further deviation cannot be reached today and is only noted.

## Findings

- NEEDS-HUMAN [human] — `src/autobook/pipeline/decide.py:371` (`_regular_now`), `docs/design/specs/review-file/v1.md:1212`: G5 also refuses a correct second payment whose offered entry belongs to **another row**.
  - **Case (run):** two bank lines of -10,00 EUR and one hand-written entry H, which the review shows under both rows with `fx_offered` `true`. The user saves one file with `m` on H for the first row and `a` on the second. `decide --check` accepts it. The other account's `open` directive then goes back to EUR alone, and the same file exits 5: "cannot book the line beside it: take a new review".
  - It also exits 5 after the first row's `m` has been recorded on its own, so H is already claimed. The pre-fix code accepts both.
  - Nothing is double-booked here: H is the first row's line. The renderer already reasons this way (`_booked_beside` in `review_file.py`: an entry another row claims "is that row's line, so this one is a second payment"). R4's reason for G5, that such an entry "is now a match like any other" for the row, does not hold in this case.
  - The brief's literal rule ("every `a` … where all of this holds") does ask for the refusal, and it is recoverable: with the first row recorded, a new review lists the second row and its `a` is accepted. The refused file's other decisions have to be saved again.
  - **To decide:** accept this price, or exempt an entry that another row claims, in staging or in the same file. No case in `v1` and no test covers it either way.

- Note, no action needed for this diff — `src/autobook/pipeline/review_parser.py:538`: the fixed clearing account is compared with `_shown_account` only, not with `_left_as_shown`. `v1:2235` says the parser MUST also take a staged placeholder name as an older review spelled it.
  - With a clearing account named `(orphaned match)` put into staging by hand, the older form exits 0 before the patch and 5 after it.
  - It cannot happen today: no clearing account can be configured before #127 (`v1:3582`), so no such older review exists.

## Refutation attempts that failed

- **Red→green evidence.** I re-ran it in my own environment (Python 3.13). With the base `src/`, 37 of 257 tests fail and 220 pass, the same counts as `gate-logs/C4-verify.log`. With the patch, `test_review_refusals.py`, `test_review_candidates.py` and `test_decide.py` all pass (368). The failures are assertion failures, not import errors, and each of the four behaviours has red tests. Behaviours 2, 3 and 4 run through the commands. Behaviour 1 has one test through the commands (C324), and the rest give the chart to the production parser.
- **Weak tests.** I tried 18 single-line mutants of the changed code, and each one fails at least one test. They covered G5's fingerprint, status, kept-edit and gate conditions, G3's exception, parts shown alike, the `not block.postings` condition, the older placeholder form, the limit at one more and one less, and the comment wording.
- **Iteration 3's findings.** The ledger is searched for G5 only where the `a` would create the row (`decide.py:340`), and tests hold this over a ledger that cannot be searched. The posting-number rule (C373), "one such entry is enough" (C233) and the `not block.postings` condition (C374) now have tests; removing the last one fails C374.
- **The advice in the message.** For a `skipped` row that holds no match, which the tests do not follow, `autobook propose` and a new review do list the row again. `Store.return_skipped` returns every skipped row.
- **Withdrawn questions.** No text in `docs`, `src`, `tests` or the threat model still points to question 38, 39, 40 or 57, or to G3's old third condition.

Not re-run: the full `nox -s gate`. I read only the end of its log, which shows success.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: **the review file as handed back** (threat model, *Where untrusted input enters*, item 5), and **the ledger as other writers leave it** (item 4: an entry or an `open` directive changed between review and `decide`). Staged account names reach the renderer too. Memo and payee text, model output, paperless data and network paths are not touched.

## Findings

**No finding.** Nothing here needs `[impl]` or `[human]` action from the security lens.

## What was checked

- **Untouched part of an edited split** (`src/autobook/pipeline/review_parser.py:582`, `:620`). Could a saved column book to an account the user did not mean (would be Critical)?
  - The staged account is used only for the same posting number and the exact shown text.
  - Parts shown alike with different staged accounts are left out, so they are read as typed text. Deleting a part and renumbering therefore does not carry an account to the wrong part.
  - The result still passes the chart, Equity-root and source-account checks, and the exact zero-sum check in integer cents. No float is involved.
  - Tests: C324 (also with an account in the chart named exactly as the column shows), C340, C358, C359 and C373. They include the hostile cases, not only the friendly one.
- **Placeholder names** (`src/autobook/pipeline/review_file.py:611`, `src/autobook/pipeline/review_parser.py:474`, `:523`). Could `(split)` or `(none)` change the row's structure or get approved?
  - The older-review form is accepted only as "left as written". `a` on it still ends in the chart check and aborts.
  - With posting lines under the row, `(split)` is still read as a split the user wrote. Tests: C360, C361, C372, C374.
- **Row comments** (`src/autobook/pipeline/review_file.py:706`). The new wording is built from fixed text, the row ID and part numbers. No account name or memo enters it, so it cannot forge a row.
- **Posting-line limit** (`src/autobook/pipeline/review_file.py:967`). The count is checked before any posting line is built. The error names only a proposal ID that matches the pattern, and `src/autobook/cli.py:619-624` passes on no other exception text. Tests at 10,000 and 10,001, for a split and for a candidate.
- **G5, create beside an offered entry** (`src/autobook/pipeline/decide.py:340`, `:371`, `:546`). Could an `a` still record a create beside an unchanged entry that is now a regular match (would lead to a double booking, High)?
  - The entries come from the recorded review baseline, not from the text of the saved file, so editing the file cannot hide one.
  - The check comes before the only two outcomes left for a create on an unapplied row, `queued` and `create`. It does not depend on the row's current match or on a typed-over account.
  - Moving the "still only offered" test out of G3 (`src/autobook/pipeline/decide.py:359`) opens no gap for an entry that is as shown: G5 judges the same entry by identity and fingerprint.
  - If the ledger cannot be searched, an `a` that would create is refused and nothing is recorded (C375).
  - `record()` (`src/autobook/pipeline/decide.py:1032`) passes no ledger, so G5 does not run there. It has no caller under `src/`; the CLI calls `decide()` (`src/autobook/cli.py:738`).
  - The refusal texts are fixed strings and quote nothing of the row, the entry or the file.
- **Accepted limits, not raised.** An entry changed since the review still allows a create (C234), and a ledger change after `decide` is not seen until `apply` searches again (#38). Both are stated in the brief or the threat model, and this patch does not make them worse.

Basis: source reading, plus the frozen gate logs. I ran no tests myself. `gate-logs/C4-verify.log` shows 257 tests passing with the fix and 37 of them failing without it; `gate-logs/C4-ci.log` shows the full gate passing.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] T5 Judgment — Confirm the merge order for #341 and its prerequisite PRs before landing #342. The verified integration base contains prerequisite work that GitHub still shows as open, and those PRs touch the same decision and specification paths. `docs/design/specs/review-file/v1.md:1197`.
- [x] Validation — fitness-to-purpose — Confirm that ambiguous split accounts fall back to literal text, an older approval is refused even when an unchanged create would only queue, and each status-specific message gives users the right recovery path. These choices determine when users must correct or regenerate a saved review. `docs/design/specs/review-file/v1.md:1220`, `docs/design/specs/review-file/v1.md:1237`, `docs/design/specs/review-file/v1.md:2193`.
- [x] `src/autobook/pipeline/decide.py:371` (`_regular_now`), `docs/design/specs/review-file/v1.md:1212`: G5 also refuses a correct second payment whose offered entry belongs to **another row**.
- [x] **The base does not hold the code to be changed, and the dependency list does not say so.** The brief targets `Ralphovi/autobook @ main` and declares only `Depends on: 341`. `main` (`57a9443`) has no `_only_offered` in `decide.py`, no question 57 and no C230 to C239 in `v1.md`. All of them are at `b78e296`, which is 116 commits ahead, on an integration branch that carries #294, #299, #303 and #309 among others. The brief lists #299, #294 and #303 only as "Prior-art". `dependency-state.json` shows 341 as merely `PLANNED`. Started from `main`, criterion 4 has nothing to extend. Declare the unmerged prerequisites, or state that 341 brings them in, and name the base commit or branch.
- [x] **Criterion 4's message sends the user to a review that will not list the row, in two of its three test cases.** The brief says "The message tells the user to take a new review". `review-file` reads `staging.pending_queue`, which selects `WHERE status = 'pending'` (`staging.py:1649` ff., tip). After a confirm with `m` the row is `approved`, and after `s` it is `skipped`, so a new review omits it. A skipped row comes back only when `return_skipped` (`staging.py:1438`, tip) makes it `pending`. The query gives an `approved` row no such way back. The brief should say what the message advises for each status (for example, run `propose` first for `skipped`), and a test should follow that advice through.
- [x] **Criterion 1 reverses a case the specification already fixes, and the brief does not mention it.** C324 (`v1.md:2894`, tip) is this scenario: a split part whose staged account holds U+200B, two amounts changed, "the accounts left alone". It requires "exit 5, at the line of `.1`: the split is now the user's, its accounts are read as text". R11 also says "In a split the user writes no part means a staged account" (`v1.md:2000`, tip), as does its table row. Criterion 5 only *adds* cases "with unused numbers", so C324 would be left contradicting the new rule. Name C324 and that R11 text as things to rewrite.
- [x] **Criterion 1 does not say which checks an untouched part still gets.** Today every part of a written split must be in the chart, not under Equity and not the source account, at every status (`_written_split`, `review_parser.py:570` ff., tip; R11). The brief says only that a *typed* account "is judged as before". `_typed`, the pattern it cites, returns the staged account with no chart check. State the outcome for an untouched part whose staged account is an Equity account, the source account, or no longer in the ledger, at both `?` and `a`.
- [x] **Criterion 1's identity rule can book to a part the user deleted.** It matches on posting number plus shown text, and it covers changes to the *number* of parts. Parts must be numbered without gaps, so deleting part 1 renumbers the rest. Escaping is many-to-one, since every unshowable character becomes U+FFFD (`_shown`/`_column`, `review_file.py:597-604`, tip). If old parts 1 and 2 are shown alike, old part 2 renumbered to 1 books silently to deleted part 1's account, where today the file normally aborts. If they are not shown alike, the renumbered part still aborts. Say whether an ambiguous match aborts, and add a test that changes the number of parts. The one test described changes only amounts.
- [x] **Criterion 2 needs a parser change, but the brief points only at the renderer.** The citations for 2 are `_shown_as_proposed` and `_PLACEHOLDERS` in `review_file.py`. If the renderer alone writes `(none)` for a staged `(split)`, `_typed` (`review_parser.py:473`, tip) compares it with `_shown_account(proposed)`, still `(split)`, and treats the untouched column as typed over. For a part of a proposed split, `_split_postings` then raises "a posting needs an account" whatever the status, so the unchanged file is still refused. C325 also requires exit 5 when a user types `(none)` over a part, so the parser must tell the two apart. Name the parser side, and test a split part as well as a row's account.
- [x] **Criterion 2's candidate-posting clause has no reachable failing case.** The rule covers "a candidate's postings", but the brief itself says "Beancount opens no such account", and candidate postings come from the loaded ledger. The stated test, `review-file` then `decide`, cannot produce one. Drop the clause, or say it is checked at renderer level only.
- [x] **Invariant (b) contradicts criterion 4.** The invariant says "No approval creates a line beside an entry that the review showed and that now counts as its match". Criterion 4 requires C126, C128 and C129 to stay accepted. In those cases the review showed an *ordinary* match and `a` creates beside it. A reviewer holding the patch to the invariant would fail a correct patch. Limit (b) to entries the review showed as a §7 offer (`fx_offered` `true`).
- [x] **Criterion 4 does not say what happens when L1 queues the row.** It refuses every `a` "that would record a create". G3 today refuses "whether or not L1 queues the row" (`v1.md:979` ff., tip), while a queued `a` ends `pending` with no create recorded (`_Table.unapplied` returns `queued`, not `create`). Read literally, the new rule is narrower than the G3 it extends. State the outcome for a queued `a` on the typed-over, `chosen` and `skipped` paths.
- [x] **Withdrawing question 57 requires edits to question 58, which the brief puts out of scope.** Question 58 says "The first gap of question 57 is therefore the usual route today … It stays open here, for a follow-up" (`v1.md:3396-3398`, tip). That becomes false and points at a withdrawn number. Question 58 and `v1.md:1085` (tip) also say `decide` lacks G3's exception, although `_only_offered` implements it at the tip. Allow the question 58 edits this change forces, and say whether 341 or this bundle corrects the stale "as built" text.
- [x] **"One logical fix" is four.** Untouched-part parsing, placeholder rendering, a posting-line limit and G3's reach touch different code and have separate rules, tests and red legs. Behaviours 1 to 3 concern reading or writing the file. Behaviour 4 changes which decisions `decide` accepts, is the riskiest, and is the only one with a stated user-facing price. A dispute over 4 at sign-off would hold back the other three. Consider making 4 its own bundle. If the maintainer has already ruled on this grouping, cite where.
- [x] **The maintainer's rulings cannot be checked from this bundle.** "The four outcomes are the maintainer's, given when this split was accepted" has no link, quote or date, and no tracker record was supplied. The specification says of 38, 39 and 40 that the answer "is not decided", and of 57 that the gaps are "left open here", so this sentence is the only authority for all four outcomes. Quote or link the ruling.
- [x] `src/autobook/pipeline/decide.py:362` (raised at `:537`): G5 does not ask whether **another row already has the entry**, so it refuses a legitimate second payment, with a reason that is not true for that row. `_booked_beside` (`src/autobook/pipeline/review_file.py:766`) states the opposite principle: an entry another row claims "is that row's line, so this one is a second payment".
- [x] **Low** (by outcome it is the Critical class "a split posting's account differs", but only the user's own chart can cause it). `src/autobook/pipeline/review_parser.py:581`, `:609`. **Two parts shown alike do not always abort.**
- [x] `src/autobook/pipeline/review_parser.py:609` (with `:581`; rule at `docs/design/specs/review-file/v1.md:2181`): **an untouched part can still be booked to another account, silently.** The brief lists "two parts shown alike abort" for confirmation at sign-off. That is not always true.
- [x] `src/autobook/pipeline/decide.py:537` (message at `:124`; C367 at `docs/design/specs/review-file/v1.md:3146`): **G5 also refuses a file that only repeats a create already recorded, and this blocks the file's other rows.**
- [x] T5 Judgment — Confirm prior-art coverage of merged and closed or rejected work for the changed paths — the brief records #294/PR 337, #299/PR 338, and #303/PR 339, and the path query found one synthetic base commit with no remote history to verify that coverage. `brief.md:40`
- [x] `src/autobook/pipeline/decide.py:537`: G5 also refuses an `a` on a line that is a real second payment, where the same file gives the offered entry to another row.
- [x] **Low** (reachable only with two look-alike accounts the user opened) — `src/autobook/pipeline/review_parser.py:582` (`_untouched_parts`), used in `_written_split` — **two parts shown alike do not always abort: one can move to the other's account.**

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass; passed: C4-ci (./engine/nox.sh gate), C4-verify (./engine/scripts/run-verify.sh), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: T4-contribution (deferred); and anything flagged in §6.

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
- Plan advisory: 12 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (#342): G5 also refuses a real second payment whose offered entry another row claims (in staging or in the same file); consider exempting it, as `_booked_beside` reasons.
- Follow-up (#342): G5's message for an `approved` row should say that a new review is enough to decide the file's other rows; saving the row with `?` withdraws its approval.
