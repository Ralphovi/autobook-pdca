# Result — issue 373 / match-needs-a-usable-source-account

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: `propose` checks on every run that a row's source account is open on the line's date and declares its currency, but not for a row the ledger search matched. `_results` stores `match_existing` and goes on (`src/autobook/pipeline/disposition.py:511-521`) before it asks `_hold` (`:523`, `:1571-1596`). Reproduced on `main`: after the ledger closes the source account the day before the line, or its `open` no longer names the currency, the row is still `match_existing`, holds a claim on the entry, and an `a` in the review approves it. A second line that fits the same entry is queued with the right reason.
- Success criterion: Through `autobook propose` on a second run, after the user changed the source account in the ledger, on synthetic data. The line has exactly one fitting entry in the ledger, a rule proposes an account for it and it has no kept edit, unless a case says otherwise.
  1. The account is closed before the line's date: the row is `queue`, "the source account is not open on the line's date", with no `matched_entry`.
  2. The account's `open` names no currency: `queue`, "the source account does not declare the line's currency", with no `matched_entry`.
  3. Such a row takes the entry from nobody. With two lines that fit one entry, the earlier on a day the account is not open and the later on a day it is (the `open` directive was moved to a later date), the later line is `match_existing` with that entry.
  4. A line on the day the account closes is still matched.
  5. Once the ledger is put back, the next `propose` matches the row of case 1 again.
  6. The row of case 1 with a kept edit (the user typed the account that the entry moves): `queue`, no `matched_entry`, and the reason **begins** with "the source account is not open on the line's date". What such a row is told of the entry follows it after "; ", as ch.5, *Holds*, says.
  7. The row of case 1 with two fitting entries: `queue`, and the reason is the hold's alone, without "; ambiguous match".
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Rows of a source account that is not open on the line's date, or does not declare its currency, no longer match or claim an entry in `propose`. / out of scope: the wording of the reasons and of the review's comments; that the pairing's reason replaces a hold on a row without a proposal; the check at admission; a match the user chose with `m`, or an approved row, which no run changes; what `decide` does with a review written before the ledger changed; the check at apply (#38, #348).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (5 of 159 failed), green with it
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

Review of #373, which prevents `autobook propose` from matching or claiming a ledger entry when the line’s source account cannot book it.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The spec distinguishes a closed or currency-undeclared source from one that can still book on its closing date, and states who keeps a contested entry and what a kept edit should show (`brief.md:7`). |
| C2 Reproduction (red pre-fix) | PASS | With the production fix stashed, five assertions failed on valid synthetic ledgers. The unusable earlier line took the match, and the ambiguous case added the wrong reason (`tests/test_propose_classify.py:1311`, `gate-logs/C4-verify.log:145`). |
| C3 Change | PASS | The fix applies to automatic proposals against the current chart of accounts. The version bump protects reviews made under the old decision rule, and staging still excludes user-chosen matches and approved rows from the search (`src/autobook/pipeline/disposition.py:173`, `src/autobook/staging.py:1011`). |
| C4 Verification (red→green) | PASS | The same 159 tests went from five assertion failures to all passing locally. The frozen logs show the matching red→green, 5,083 passes in the full nox suite, and 5,095 tests collected in the book image (`gate-logs/C4-verify.log:151`, `gate-logs/C4-ci.log:155`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | A source-held row loses eligibility before claims are assigned, so a later valid line can take the entry. Candidate evidence stays available for warnings and kept edits (`src/autobook/pipeline/disposition.py:482`, `src/autobook/pipeline/disposition.py:975`, `src/autobook/pipeline/disposition.py:1005`). |
| T1 Structure | PASS | Search and disposition rely on the same ledger-backed account rule, keeping the date and currency criteria consistent across both decisions and preserving the ledger-package boundary (`src/autobook/pipeline/disposition.py:637`, `src/autobook/pipeline/disposition.py:1789`). |
| T2 Shape | PASS | The threat model and architecture state which source holds prevent claims, so reviewers can assess ledger integrity against the current behavior (`.oss-scanner/threat_model.md:411`, `docs/design/architecture/05-building-block-view.md:1633`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The existing account snapshot suffices. A CLI probe confirmed that a previous automatic match clears when the source becomes unusable and returns after the ledger is restored and `propose` runs again (`src/autobook/pipeline/disposition.py:1028`, `src/autobook/staging.py:1528`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate defers the substantive audit to its publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | PASS | The CLI cases protect both sides of the decision on loadable ledgers, including a later eligible claimant and a close-day match. Prior art confirms the earlier account-check and matching work by affected path (`tests/test_propose_classify.py:1290`, `tests/test_propose_classify.py:1302`, `brief.md:27`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that users can be expected to rerun `propose` after restoring the source account — a CLI probe confirmed that reusing the queued review with `a` can approve a create beside the existing entry (`.oss-scanner/threat_model.md:754`, `src/autobook/staging.py:543`). |

The independent run used Python 3.13 with cached runtime dependencies. Another 659 tests passed across adjacent CLI paths and the two lifecycle probes. Ruff, production mypy, spelling, docs checks and the import-boundary tests passed locally. The Docker socket was inaccessible in the review sandbox. Local collection found the same 5,095 tests as the frozen book-image run, which supplies the container evidence (`gate-logs/C4-testenv-collect.log:10`).

The earlier account-check commit covers disposition, its test and architecture chapter 5. Merged PR #327 covers every changed path here as well as the correlator. The repository-wide closed-unmerged PR search returned zero results. Four open PRs overlap the affected files, consistent with the brief’s ordering note. [Account-check commit](https://github.com/Ralphovi/autobook/commit/9ab1fe078ed014f98db29b81d45d9990dac32087), [PR #327](https://github.com/Ralphovi/autobook/pull/327), [closed-unmerged search](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed+is%3Aunmerged), [PR #377](https://github.com/Ralphovi/autobook/pull/377), [PR #378](https://github.com/Ralphovi/autobook/pull/378), [PR #379](https://github.com/Ralphovi/autobook/pull/379), [PR #380](https://github.com/Ralphovi/autobook/pull/380).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 373, iteration 2

**Verdict: the fix of `propose` itself stands. I could not refute any of the seven success criteria.** Two side effects need a decision. Both were reproduced by running the target source with and without the patched `disposition.py`, on synthetic data in the scratch directory.

## Findings

- NEEDS-HUMAN [human] — **The patch changes the admission check, which the brief puts out of scope, and can reject a statement that agrees with the ledger.** `claims_before` (`src/autobook/pipeline/disposition.py:356`) runs the same `_run_search`, so the new `matchable` set (`disposition.py:482`) also decides which entries an older line holds in the opening-balance check (`src/autobook/pipeline/admission.py:1508`).
  - Failing case, in the world of `tests/test_opening_balance.py`: a pending line of -15.00 on 29 December is staged. The ledger then opens Assets:Checking on 30 December with 1000.00, and the user dated the -15.00 payment the 30th. January has a line of -4.00, another of -15.00, and closes at 966.00. Ledger and bank both stand at 985.00 on 31 December.
  - Before the patch, January is admitted. After it, January is rejected: "opening balance does not match the ledger … difference -15.00 EUR". The same January closing at 981.00, which disagrees with the ledger by 15.00, is now admitted.
  - Chapter 5 does say that a row `propose` queues "holds nothing here either", so this may be the wanted reading. But neither the brief nor the patch mentions it, and no test covers it: `tests/test_opening_balance.py:688` lists the reasons an older line keeps no entry, without this one. Decide whether admission should follow. If yes, add that case to the list; if no, `claims_before` needs the older rule.

- NEEDS-HUMAN [human] — **A row that used to be approved as a match can now be approved as a second booking.** Case: GROCER -10.00, one fitting entry, the account closed the day before, `propose`. The user then removes the `close` and marks the row `a` without another `propose`.
  - Before the patch: `approved`, `match_existing`, with the entry. After it: `approved` with no `matched_entry` and `approved_account` Expenses:Food, so a create beside the existing entry. `decide` exits 0 and prints nothing.
  - The patch discloses this (`.oss-scanner/threat_model.md:754-759`) and relies on the review's comment and on the search at apply (#38). A row with a typed account has only its queue reason, not the "books it again" comment. No test fixes the behaviour. The brief excludes `decide`, so the question is whether to accept this until #38, or to stage `match_held` for these rows so that `decide` refuses.

## Noted, no action asked

- The review's advice is a dead end while the account stays closed. For such a row `src/autobook/pipeline/review_file.py:814` still says "run `autobook propose`, which searches the ledger for this line again", and that run never matches it. The patch updates the comment at `review_file.py:159-162` but not the advice. The brief puts the wording of the review's comments out of scope.
- A held row without a proposal can lose the hold's reason to "pending transfer" or "counterpart not bookable". The brief accepts this, but says it is already so for a row without a match. That is not true of a row with several fitting entries: it used to read "the source account is not open on the line's date; ambiguous match". It stays queued and claims nothing.

## Attempted and not refuted

- **Red and green evidence.** The bundle's test file passes here (159 passed). `gate-logs/C4-verify.log` shows five failures without the fix, each on the asserted disposition or reason and not on setup or import. The tests drive the real `propose`, `review-file` and `decide` commands. The tests of the closing day and of putting the ledger back are guards, as the brief says.
- **A match from an earlier run.** A row matched while the account was open loses `matched_entry` and `match_source` once it is closed, and its revision rises.
- **Claims.** A held line, with or without a kept edit, left the entry to the later line. A further run changed nothing.
- **Approval while the account is held.** `a` is refused with a note, and the row stays pending.
- **Transfers.** I ran 24 combinations of a held line, the other side's line and one or two entries. None gained a create. In two, the other side went from `create` to "counterpart not bookable", which is safer.
- **Sources with several currencies.** They are now left out by `matchable` too; results were the same as before in the cases I ran.
- **Full suite.** The frozen gate log has 5083 passed. My own run had 5079 passed and one failure, caused by a relative import path in my setup; that test file passes with an absolute path.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 373

**Attacker-reachable inputs this diff touches:** statement lines (post date, amount, currency), and the user's ledger as loaded on this run (the source account's `open`/`close` and the entries that fit). They reach the choice of which rows may match and claim an entry (`src/autobook/pipeline/disposition.py:482`, `:975`). No memo, IBAN, document, model, credential or path handling changes.

## Findings

- NEEDS-HUMAN [human] — **High on the threat model's scale ("a row is booked twice"), latent until the writer exists (#38).** `src/autobook/pipeline/disposition.py:482`, documented at `.oss-scanner/threat_model.md:754`. **The patch opens a new way to approve a second booking.**
  - **Input and who controls it:** the user's own ledger edit; no attacker is needed. The user closes the source account by mistake, or drops its currency, runs `propose`, and then corrects the ledger without running `propose` again.
  - **What goes wrong:** the row is now staged as `queue` with a proposed account, no `matched_entry` and no `match_held`. Once the ledger is corrected, `a` passes `decide` and approves a *create* beside the entry that already books the line. With the fix's `src/` changes reverted, the same steps approve the *match*.
  - **Concrete input (run on a copy of the target):** in the `World` of `tests/test_propose_classify.py`:
    1. Stage `GROCER -10.00` dated 2026-01-03 and run `propose`.
    2. Write a ledger with a hand-booked -10.00 to Expenses:Food on 2026-01-01 and `2026-01-02 close Assets:Checking`, and run `propose`.
    3. Remove the `close`, then mark the row `a`.
    4. Result: exit 0, status `approved`, `approved_account = Expenses:Food`, no matched entry. It is the same whether the review was written before or after the ledger was corrected.
  - **What limits it:** nothing writes to a ledger yet. Both reviews list the entry under the row and say "creating the row books it again: run `autobook propose`". The patch records the limit and relies on apply searching again (#38). The new tests cover `a` only while the account is still closed, and a `propose` after the correction; none covers this sequence.
  - **Decision needed:** accept this as a recorded limit that #38 must close, or have `decide` refuse `a` on such a row. Setting `match_held` where one entry fits would do that. The brief puts `decide` on an older review out of scope, so this is not a rebuild item as it stands.

## Checked, no finding

- **Claims:** a held row is left out before the matching loop, so it claims nothing and frees the entry for later lines (`src/autobook/pipeline/disposition.py:975`). `claims_before` uses the same `_run_search` (`:384`), so it computes claims by the same rule.
- **Same rule in both places:** the search and the stored result both call `_hold` (`:482`, `:637`), so a row cannot be held in one and matched in the other. The opening and closing days both count as open (`:1805`).
- **Sources with several currencies:** these rows now skip the matching loop too. In a probe run all stayed queued with the same reason and no match, before and after the patch. They also stay out of the transfer pairing, by the `one_currency` test in `_transfer_row`.
- **Hidden warnings:** a held row with several fitting entries no longer says "ambiguous match". The brief decided this, and its stated reason is that the review still lists the fitting entries. A row with a typed account is still told of the entry after the hold's reason.
- **Queue reasons:** still fixed text, with nothing from a statement or the ledger. No float is introduced; amounts stay integer cents.
- **Approved rows and matches the user chose:** not touched by this change.
- **Threat model:** it now names both holds, which answers the previous round's finding.
- **Tests:** on the copy, `tests/test_propose_classify.py` gave 159 passed, and the full suite gave 5080 passed and 16 skipped (the skips shown were the live paperless tests; an earlier run also skipped the Fava test, as Fava is not installed). The frozen C4-verify log shows 5 tests red without the fix and green with it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] Validation — fitness-to-purpose — Confirm that users can be expected to rerun `propose` after restoring the source account — a CLI probe confirmed that reusing the queued review with `a` can approve a create beside the existing entry (`.oss-scanner/threat_model.md:754`, `src/autobook/staging.py:543`).
- [x] **The patch changes the admission check, which the brief puts out of scope, and can reject a statement that agrees with the ledger.** `claims_before` (`src/autobook/pipeline/disposition.py:356`) runs the same `_run_search`, so the new `matchable` set (`disposition.py:482`) also decides which entries an older line holds in the opening-balance check (`src/autobook/pipeline/admission.py:1508`).
- [x] **A row that used to be approved as a match can now be approved as a second booking.** Case: GROCER -10.00, one fitting entry, the account closed the day before, `propose`. The user then removes the `close` and marks the row `a` without another `propose`.
- [x] **High on the threat model's scale ("a row is booked twice"), latent until the writer exists (#38).** `src/autobook/pipeline/disposition.py:482`, documented at `.oss-scanner/threat_model.md:754`. **The patch opens a new way to approve a second booking.**
- [x] **The invariant "the row waits in the queue with the reason" fails for a row without a proposal, and no case covers it.** The pairing's reason replaces the hold: `disposition_rows` takes `reasons.get(proposal_id, columns.queue_reason)`. `_transfer_row` counts a row as `queued`, and so ineligible, only if it has a proposed account or split (`queued = staged.disposition == "queue" and (account, splits) != (None, None)`), so a held row with no proposal stays eligible. Run: a Checking line of -10.00 on 3 January that no rule matches; a Savings line of +10.00 on 1 January that a rule books to Assets:Checking; an entry of -10.00 on 1 January; `2026-01-02 close Assets:Checking`. On `main` the Checking row is `match_existing`. With the trial fix it is `queue`, "pending transfer", and nothing says the account is closed. The brief's repro uses GROCER, which has a rule, so its test would not see this. The overwrite already exists for unmatched held rows (same result on `main` without the entry). The brief should either require the hold's reason here, with a case, or put the overwrite out of scope and narrow the invariant.
- [x] **The criterion gives one exact reason, but a row with a kept edit gets two.** `_disposed` joins `[hold, gated.problem, search_reason]`. Run with the trial fix, for case 1 on a row whose saved edit is Expenses:Food: "the source account is not open on the line's date; the ledger already holds an entry of this amount that moves the typed account". On `main` that row is `match_existing`, so it is within this defect. The brief never mentions kept edits, though ch.5 *Holds* says that what such a row is told "stands beside the hold". State the expected result, or limit cases 1 and 2 to rows without a kept edit.
- [x] **The brief does not say what happens to a held row with several fitting entries, and the peer it names changes that text.** Today such a row is queued with "the source account is not open on the line's date; ambiguous match". With the trial fix "; ambiguous match" is gone, because the row is no longer in `searched.matches`. The brief limits the criterion to "exactly one fitting entry" and puts "the reasons' texts" out of scope, so Do cannot tell whether this loss is allowed. None of the 752 tests noticed it. Say whether the second reason stays or goes.
- [x] **"catalogue C5 and C7" does not resolve in the target.** The brief gives it as a source of the invariant, and Do reads only the brief. I found no such catalogue in `AGENTS.md` or `docs/`. The C5 and C7 that exist are unrelated: `specs/review-file/v1.md:2919` and `:2921` (an edited candidate line; `u` on a proposed candidate) and `specs/apply-in/v1.md:1828` and `:2112` (a trade create with no evidence; a transfer searched in two accounts). Name the file, or drop the citation.
- [x] **The main source for the invariant is a rule for apply, not for `propose`.** Proposal 0005 `:1845-1853` is step 3 of "10.3 Apply" (heading at `:1744`), and the brief puts the check at apply out of scope (#38, #348). It supports that a matched row's source account must be usable, but not that the row makes no claim during the search. That part comes from the issue ("such a row takes no claim and is queued with the existing reason"), which the brief does not cite. Cite the issue for it, and say that §10.3 is used by analogy.
- [x] C3 Change — Decide whether the opening-balance consequence belongs in #373 — releasing the older claim changed which new statement was admitted, and the brief puts admission outside scope (`brief.md:22`, `src/autobook/pipeline/admission.py:1508`).
- [x] T5 Judgment — Confirm prior-art coverage for the affected paths — the brief records the `disposition.py` and `correlator.py` searches and a repository-wide closed-PR result, with a one-commit snapshot available for corroboration (`brief.md:27`).
- [x] `src/autobook/pipeline/review_file.py:814`: the review now gives a held row advice that can never work. **Failing case (run):** the brief's own case 1 (Checking closed 2026-01-02, entry of -10.00 on 1 January, GROCER on 3 January). The review says "queued: the source account is not open on the line's date", then "an entry already in the ledger may be this line … run `autobook propose`, which searches the ledger for this line again, and review again". I ran `propose` and `review-file` a second time and got the same row with the same comment. The patch makes `propose` refuse to match such a row (`src/autobook/pipeline/disposition.py:482`), so the advice loops until the ledger's `open`/`close` is corrected, which the comment never says. On the pre-fix source the row was matched and this comment did not appear. `_booked_beside` has other ways out for an unconfigured source and for a trade line, but none for this hold. The patch did edit the code comment at `review_file.py:159-162` to say that `propose` matches no such line, but left the branch as it was. The user-facing description at `docs/design/architecture/05-building-block-view.md:2108` ("Else it is another `propose`, which searches again") has the same gap. The brief puts the wording of the review's comments out of scope, so a human should choose between widening the scope and a follow-up issue. No entry is booked twice: `a` on the row is refused and it stays `pending`.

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
- By / date: Eduard Ralph / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (#38): apply must search the ledger again before it creates an entry for a row that was queued because of its source account.
- Follow-up: opening balance: test and settle the case where an older line is held by its source account (`claims_before`).
- Follow-up: review advice: for a closed source account or a missing currency, say to correct the ledger before running `propose` again.
