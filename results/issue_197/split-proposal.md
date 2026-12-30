<!-- pdca:split-proposal v1 -->
# Split proposal — issue 197

<!-- Delimiters are HTML comments; `pdca split --accept` parses them; keep them as written. -->

## Why this slice is oversized

Do stopped twice with an empty patch. Freezing the specification needs rule changes and rulings that a "confirm and freeze" slice may not make, a check of 232 cases, and an implementation of the writer (#38) that has met the contract. The sign-off of 2026-12-26 asked for the rule changes as their own issue, for the case audit as its own slice before the freeze, and for the freeze to wait for #38.

**Seams considered and rejected.** *One slice for all rule changes*: some change only text, others change the code too and have a real red test; together no gate would tell them apart. *The audit inside the freeze*: a wrong case found there can no longer be separated from the act that makes it permanent.

## Wave sketch

- **child-1**, then **child-2**, then **child-3**: all three edit `docs/design/specs/review-file/v1.md`, and the audit has to see the final rules.
- **child-4** comes last, after child-3 **and #38**.

**To do by hand after `--accept`** (ordering fields may name only siblings here):

1. child-1: `Depends on: 230, 231, 292, 293, 294, 299, 303, 309, 321, 322`, so that it is built on their unmerged text.
2. child-4: add `38` to `Depends on`. It is then held until #38 is complete.
3. Tracker: #197 and child-4's issue move to milestone 09, where #38 is.

<!-- pdca:child child-1 -->
# Brief — review-file-spec-open-rules

> Child 1 of the issue-197 split. `v1` means `docs/design/specs/review-file/v1.md`, `rec` means
> `docs/design/specs/recovery/v1.md`, `0005` means
> `docs/design/proposals/draft/0005-beancount-ledger.md`. Line numbers are on the integration
> tip `b78e296`; the quoted text is the anchor.

- **Slug:** review-file-spec-open-rules
- **Defect / goal:** Three rules of the review-file specification are out of date or missing, and a stable specification cannot be edited again. L4 refuses `u` on entries that recovery R6 says cannot be the row's own (`v1:894-921`, `rec:2068-2074`). R4 does not say that the "stored destination" of an `unverified` create is the booked one (`v1:818`, `rec:590-602`). The document hint (questions 44 to 49) and the order of `decide`'s checks (`v1:3465`) are undecided. The text also still says that things are not built which #299 built.
- **Success criterion:** In `v1`, in one change:
  1. **L4 follows recovery R6.** Where an `unverified` row's own entry can no longer be located, `u` aborts only on a line that holds at least one **possible entry** in the sense of `rec` R6, *What rules an entry out*. L4 refers to that table and does not copy it. As that table says, the file rule applies to a create only, and a check that does not hold the evidence's `files` does not apply it. What L4 says of an own entry that is still located, and of lines the judgement in force covers, does not change.
     - C195 (a create) and C196 (a match) are revised to match, each part of them. They may come out differently: the file rule rules entries out for the create and not for the match. Each says on which file its entries stand, since the outcome depends on it.
     - Question 52 says what is decided and no longer that "L4 is revised with it".
  2. **Stored destination.** R4 says that a review shows an `unverified` create with its booked destination and the gate results of the booked postings, also where `propose` has proposed the row again, and that this is the "stored destination" *Same* compares with. A case covers a row proposed again with another account: shown as booked; `a` on it as shown is the reapproval; another account typed over exits 5.
  3. **The document hint's form is free.** R12 keeps where the line stands, that it is reserved until D3 ([#41]), what it MUST NOT show, that names are looked up at writing and not stored, that correspondent and tags are echoed text (R11), and the privacy rules. The form itself, with the example, `weak`, tags, missing parts, the count of candidates, its length and what happens without paperless, is left to a document that comes with D3. R12 says that the parser reads nothing from the line. Questions 44 to 49 are withdrawn, their numbers not reused, and no sentence still says they "must be answered before D3".
  4. **The order of `decide`'s checks** is fixed in R4, *Order of the checks*, as v1's choice, following the order `0005` §10.3 gives `apply`: the hand-back check (exit 5); the writer lock; the refusal while a batch journal exists (exit 4); the second check of the file (exit 5); the parse in R13's order, its header and current-review refusals included (exit 3 or 5); the version gate (exit 3); stage 2. The item under *Left open* goes, and R13 no longer gives its order as "as built" only. A case has a file that fails two of these checks and gets the exit code of the first.
  5. **What #299 built is no longer called missing**: `v1:1084-1085` ("does not have the exception yet"), `v1:2080` ("is not written yet"), and question 58, which keeps only what is still behind on the base. `build-notes.md` cites the code for each: `src/autobook/pipeline/decide.py:311` (`_only_offered`) and the offered match's comment in `src/autobook/pipeline/review_file.py`.
  6. `rec`'s note on this specification (`rec:2068-2074`) is changed to say that L4 and R4 have been revised. No rule of `rec` changes.
  7. Where `docs/design/architecture/05-building-block-view.md` describes one of these points (`:2017`, and *What `decide` does not do yet*), it agrees. New cases take unused numbers, and no number is reused.
  8. `nox -s gate` passes.
- **Falsifiability:** Red on the base by search: `v1` contains "L4 is revised with it", "must be answered before D3" and "does not have the exception yet". C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. That is expected and no reason to rebuild.
- **Invariant to restore:** Two specifications that describe one row say the same of it. Source: `rec` R5 and R6; ADR-0004 (a stable specification is not edited).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** It builds on the unmerged text of #299, #303, #309, #321 and #322. If `v1` in the base has no "withdrawn" G1, or `rec` has no R6, stop and report it.
- **Surfaces:** data
- **Reproduction:** Read the passages cited in the criterion.
- **Scope (one logical fix) / out of scope:** The rules named above, their cases and their open questions. / out of scope: questions 38, 39, 40 and 57 (the sibling, with code); question 61, which #38 settles; any other choice "to confirm"; `status` and `stability`; any edit to 0005, 0002 or `apply-in`; code.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 8 and `nox -s gate`)
- **Difficulty:** medium
- **Citations expected:** `rec` R5 and R6 for L4 and R4; `0005` §10.3 for the order; the code for criterion 5.
- **Prior-art check (triage cycles):** By path: #309 and #303 changed L4's neighbourhood last. Two attempts at #197 stopped on this. No open issue covers it.
- **Disposition hint:** new-feature

## Rulings this brief carries

The hint's form is left free, and `decide` follows `apply`'s order: decided by the maintainer when this split was accepted.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts. This changes a contract, so it is NEEDS-HUMAN at sign-off.
<!-- pdca:end child-1 -->

<!-- pdca:child child-2 -->
# Brief — review-file-refused-unchanged-and-double-booking

> Child 2 of the issue-197 split. `v1` means `docs/design/specs/review-file/v1.md`; code is under
> `src/autobook/pipeline/`. Line numbers are on the integration tip `b78e296`; the quoted text is
> the anchor.

- **Slug:** review-file-refused-unchanged-and-double-booking
- **Defect / goal:** Four behaviours that the specification records as open (questions 38, 39, 40, 57) and that must not be frozen. `review-file` can write a file that `decide` refuses unchanged, twice over: for a staged account named `(split)`, and for a row with more than 10,000 posting lines. The parser reads the account of an untouched part of an edited split as text, against the threat model. And an older review can still book a line beside an entry the ledger already has.
- **Success criterion:** For each of the four, the rule in `v1`, the code and a test agree. Each test fails before the change and passes after it:
  1. **Untouched part (question 38).** Where the user changes the amounts or the number of a proposed split's parts, a part whose posting number the proposal has and whose account column is as shown is booked to the **staged** account, also where escaping changed how it is shown. `_written_split` (`review_parser.py`) today takes `_parsed(posting.account)`. An account the user did type is judged as before. Test: a proposed split with one part whose account name contains a character shown as U+FFFD, saved with another amount on two parts.
  2. **Placeholder names (question 39).** `review-file` shows a staged account whose own name reads as a placeholder of the account column, `(split)` for example, as `(none)`. Beancount opens no such account, and `0005` §8.1 has an account that is not open shown so. The file saved unchanged is accepted, and `a` on the row aborts until the user types an account. The rule covers a row's account, a part of a split and a candidate's postings. Test: `review-file`, then `decide` on its output unchanged.
  3. **Too many posting lines (question 40).** `review-file` refuses to write a review in which a row or candidate line would need more than 10,000 posting lines (R9). It names the staged row by its proposal ID and nothing else (R13), ends as it does for a line over the length limit (R7), and writes no file. Test at 10,000 (accepted by `decide`) and 10,001 lines.
  4. **An offered entry that is a regular match by now (question 57).** `decide` refuses the file (exit 5, nothing recorded) for every `a` that would record a create where all of this holds: the review showed an entry on one of the row's lines of kind `m` with `fx_offered` `true`; the loaded ledger still holds that entry with the identity and the review fingerprint shown; and §7 no longer only offers it. It does not matter whether the account was typed over, whether the row's match is `search`, `chosen` or gone, or whether the row is `pending`, `approved` or `skipped`. The message tells the user to take a new review.
     - One test for each gap that question 57 names, on C238's setup: `a` with the account typed over to one that changes no search; `a` after a confirm with `m`; `a` after `s`. Each records an approved create today.
     - These stay as they are, and tests hold them: the entry changed since the review (C234: accepted); §7 still only offers it (C230, C231, C238's first part: accepted); a match the review showed as an ordinary one (C126, C128, C129: accepted); an account typed over that changes a search (kept as an edit, no create).
  5. In `v1`, the rules (R4 with G3, R9 to R11) say this. Questions 38, 39, 40 and 57 are withdrawn, their numbers not reused; the list of "known gaps" under G3 goes; the cases the four tests stand for are added with unused numbers; the tests cite them by ID.
  6. `.oss-scanner/threat_model.md` (`:782`) and `docs/design/architecture/05-building-block-view.md` (`:2017` and *What `decide` does not do yet*) agree with the result.
  7. `nox -s gate` passes.
- **Falsifiability:** C4-verify: with the hunks under `src/` reverted, each new test runs and fails: 1 aborts or books to another account, 2 exits 5, 3 writes a file that `decide` refuses, 4 records an approved create. All of it runs on synthetic ledgers in temporary directories on the host. A new test must import nothing that this patch adds, or the red leg cannot be measured.
- **Invariant to restore:** (a) A file `review-file` wrote is never refused by `decide` when saved unchanged on an unchanged ledger and staging. (b) No approval creates a line beside an entry that the review showed and that now counts as its match. Source: `0005` §7, §8.2, §12; `v1` R10 (a column left as written is the staged account).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** child-1
- **Ordering note:** Both edit `v1`, and the rules of `decide` that the sibling settles stand beside G3.
- **Surfaces:** data
- **Reproduction:** `v1` questions 38, 39, 40 and 57; C230 to C239 give the setups.
- **Scope (one logical fix) / out of scope:** These four behaviours, in rule, code and test. / out of scope: other differences between code and specification (questions 41, 43, 58); the version gate (#46); `apply` (#38); `u` in `decide` (#127); any edit to 0005.
- **External dependencies:** `nox` `typos`
- **Test file:** `tests/test_review_refusals.py` (new)
- **Difficulty:** high
- **Citations expected:** For 1, the untouched column is decided as `_typed` does it in `review_parser.py`; for 2, `_shown_as_proposed` and `_PLACEHOLDERS` in `review_file.py`; for 4, `_only_offered` and `_Table.unapplied` in `decide.py`, which hold the third condition of G3 for the case it reaches today.
- **Prior-art check (triage cycles):** By path: #299 (PR 338) built G3's exception, #294 (PR 337) the split a user writes, #303 (PR 339) removed `x`. No open issue covers the four.
- **Disposition hint:** likely-fix

## Rulings this brief carries

The four outcomes are the maintainer's, given when this split was accepted. The price of 4: after such a change the user sometimes has to take a new review where the older one would have done no harm.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts. This decides what a saved file books, so it is NEEDS-HUMAN at sign-off.
<!-- pdca:end child-2 -->

<!-- pdca:child child-3 -->
# Brief — review-file-case-audit

> Child 3 of the issue-197 split. `v1` means `docs/design/specs/review-file/v1.md`. The count is on
> the integration tip `b78e296`; the siblings add cases.

- **Slug:** review-file-case-audit
- **Defect / goal:** `v1` says "An implementation conforms when its tests cover every case below", and nothing shows that they do. *Conformance* has 232 cases, and the tests name 24 of them by ID. A wrong case has to be found while `v1` can still be edited.
- **Success criterion:** A test keeps the cases and the tests together, and the audit behind it has been made:
  1. `tests/test_review_file_cases.py` reads the case IDs from *Conformance* in `v1` and compares them with a list kept in `tests/`. The list gives for every case the tests that cover it, by name, or the parts that are not covered with a reason. The test fails for a case that is not in the list, for a listed case that `v1` does not have, for a named test that does not exist, and for a reason that is not one of criterion 3's.
  2. **By part.** Many cases hold several files or outcomes. A test of one part does not cover the case: the list names each part that no test reaches. `build-notes.md` says for every case how it was judged, one line each.
  3. **Allowed reasons**, each with its issue: the writer and `unverified` rows (#38); the judgement `u` (#127); the version gate (#46); the document hint (#41); a rejected row that is back (#38). Any other uncovered part gets a test in this change.
  4. **A case that the code contradicts.** Where `0005` settles it and the case is wrong, the case is corrected here, and `build-notes.md` cites the passage. Where the code is wrong, or 0005 is silent, the change does not decide it: the part is listed as `defect` with one sentence, `build-notes.md` drafts an issue for it, and §6 gets it as NEEDS-HUMAN. No code is changed to make a case pass.
  5. `nox -s gate` passes.
- **Falsifiability:** The new test can go red: removing one entry of the list, adding a case row to a copy of `v1`, or naming a test that does not exist each makes it fail; `build-notes.md` shows the three runs. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes only tests and `docs/`. That is expected and no reason to rebuild.
- **Invariant to restore:** Every case of the contract is tested, or it is on record why not. Source: `v1`, *Conformance*.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** child-1, child-2
- **Ordering note:** The audit needs the final rules. It comes before the freeze, so that a wrong case can still be corrected.
- **Surfaces:** data
- **Reproduction:** `grep -cE '^\| C[0-9]+ ' docs/design/specs/review-file/v1.md` gives 232 on `b78e296`; `git grep -ohE '\bC[0-9]{1,3}\b' -- tests | sort -u` gives 24 IDs.
- **Scope (one logical fix) / out of scope:** The list, its test, the missing tests, and wrong cases. / out of scope: any change under `src/`; new rules; the open questions; `status` and `stability`.
- **External dependencies:** `nox` `typos`
- **Test file:** `tests/test_review_file_cases.py` (new)
- **Difficulty:** high
- **Citations expected:** The test's `path:line` for each case; the 0005 passage for each corrected case.
- **Prior-art check (triage cycles):** By path: `tests/test_decide.py`, `tests/test_review_candidates.py`, `tests/test_review_file.py` and `tests/test_review_no_reject.py` already cite cases. No earlier audit.
- **Disposition hint:** new-feature

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts. All data in new tests is synthetic.
<!-- pdca:end child-3 -->

<!-- pdca:child child-4 -->
# Brief — review-file-spec-freeze

> Child 4 of the issue-197 split. `v1` means `docs/design/specs/review-file/v1.md`, `0005` means
> `docs/design/proposals/draft/0005-beancount-ledger.md`. Counts are on the integration tip
> `b78e296`; the prerequisites will have moved them, and the quoted text is the anchor. **A
> stable specification cannot be edited again** (`.github/workflows/docs-immutability.yml`).

- **Slug:** review-file-spec-freeze
- **Defect / goal:** The review-file specification is `status: draft`, `stability: unstable`, although the renderer, the parser and `decide` are built on it. It lists choices as "chosen for v1, to confirm", and it says in many places what was true only on the day it was written.
- **Success criterion:** In one change:
  1. **Do first checks the base** and stops with a report if one of these fails: `v1` has no "L4 is revised with it"; questions 38, 39, 40, 44 to 49, 57 and 61 are withdrawn or say what was decided; `tests/test_review_file_cases.py` passes and lists no `defect` and no part whose reason is #38; the writer (#38) is in the base.
  2. **Every choice is confirmed or changed.** Nothing stands under "to confirm". `build-notes.md` has one line for each: the `path:line` of the code or test that does it, and the 0005 sentence it agrees with. A choice that only has to follow the code is changed in the text. One that needs more stops the change.
     - At `b78e296` these are questions 1 to 23, 27, 29, 31 to 34, 52 to 54, 56, 59 and 60. Questions 23 and 31 point at `0005` §8.2, which decides both since #206 and #208.
  3. **What is still open is sorted.** Where a rule stands and only the code is behind (at `b78e296`: 41, 43, 58), the question goes, the rule stays, and chapter 5 records the difference. A question that is truly free (42, 51, two fingerprints with one 12-digit prefix) says that v1 requires no answer and that an implementation may do either. Any other open question stops the change. *A conflict between sources* says what v1 does and is no longer under a heading for open points.
  4. **Decided choices stay readable** under a heading that says so. They keep their numbers, withdrawn numbers stay withdrawn, and every "(*Open questions*, question N)" in the text names the heading its question now has.
  5. **Nothing is only true today.** `grep -niE "as built|today|follow-up|until|not yet|D3|reserved"` over `v1` (101 lines at `b78e296`): `build-notes.md` lists each remaining hit with the reason why it is a lasting rule. R8's "No version yet" becomes a rule that holds before and after #46.
  6. **The links outlive the freeze.** Each link to a document that may still move or change (0005, 0002, `AGENTS.md`, the architecture chapters; 22 of the 23 relative definitions at `b78e296`) is a permanent link to the commit this change is based on. The link to ADR-0004 may stay relative. *Versioning and compatibility* says that a definition v1 takes from 0005 is the one at that commit, and that a later change of 0005 changes v1 only through a new version.
     - The gate skips links with a scheme, so this has its own check: for every permanent link `git show <sha>:<path>` succeeds and the anchor is a heading of that version. `build-notes.md` holds the command and its output.
  7. **The marks of stability:** `status: stable` and `stability: stable`; the banner no longer says DRAFT; *Versioning and compatibility* no longer speaks of a draft; `docs/design/specs/README.md` lists the specification as `stable`. Documents that call it a draft are changed: at `b78e296` `docs/design/README.md:23-24` and chapter 9, order 6 (`docs/design/architecture/09-build-order-and-roadmap.md:48`), and chapter 5 (`:2017`), which names open questions by number.
  8. `nox -s gate` passes, and every anchor within `v1` is one of its headings.
- **Falsifiability:** Red on the base by search: `v1` says `status: draft` and "to confirm", and has 16 definitions that point into `proposals/draft/`. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. That is expected and no reason to rebuild.
- **Invariant to restore:** A stable contract is complete, true and readable for as long as it is in force. Source: ADR-0004, *Specifications*.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** child-3
- **Ordering note:** It also waits for #38: the writer is the last part that can show the contract to be wrong, and it settles question 61 (sign-off of #197, 2026-12-26).
- **Surfaces:** data
- **Reproduction:** Read the front matter and *Open questions* of `v1`.
- **Scope (one logical fix) / out of scope:** Confirming choices, removing passing statements, links, and the marks of stability. / out of scope: new review-file semantics ("A change that is more than confirming a choice goes back to the spec as its own issue", #197); code and tests; any edit to 0005.
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are criteria 1 to 8 and `nox -s gate`)
- **Difficulty:** high
- **Citations expected:** `path:line` in `src/autobook/pipeline/` or `tests/` for each confirmed choice; ADR-0004 for the marks of stability.
- **Prior-art check (triage cycles):** No specification of this repository is stable yet. The two attempts at #197 stopped before any edit.
- **Disposition hint:** new-feature

## For the human

#197 also asks that #32 and #33 link the specification. They do not yet; #194 does. That is an edit on the tracker, which Do cannot make.

## STOP discipline

Draft only until Check sign-off. The PR MUST NOT be marked ready before sign-off accepts. Merging freezes the contract, so it is NEEDS-HUMAN.
<!-- pdca:end child-4 -->
