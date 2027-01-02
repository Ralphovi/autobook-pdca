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
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/disposition.py src/autobook/pipelin
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of issue #373, which makes `autobook propose` queue lines their source account can no longer book and leave the ledger entry available to eligible lines.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines observable outcomes for closure, currency removal, claim competition, recovery, and both review edge cases through the CLI (`tests/test_propose_classify.py:1267`, `tests/test_propose_classify.py:1302`). |
| C2 Reproduction (red pre-fix) | PASS | Reverting the production changes while keeping the tests reproduced five assertion failures, including the first ineligible line taking the only fitting entry (`tests/test_propose_classify.py:1311`, `gate-logs/C4-verify.log:94`). |
| C3 Change | NEEDS-HUMAN | Decide whether the opening-balance consequence belongs in #373 — releasing the older claim changed which new statement was admitted, and the brief puts admission outside scope (`brief.md:22`, `src/autobook/pipeline/admission.py:1508`). |
| C4 Verification (red→green) | PASS | The local bundle test went from 5 failed of 159 to 159 passed, including the close-day and restoration checks. Frozen CI passed 5,083 tests and container collection imported 5,095 (`gate-logs/C4-verify.log:151`, `gate-logs/C4-ci.log:155`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The fix prevents the claim at allocation time. A separate rerun released a previously stored pending match and gave the same entry to the later eligible line (`src/autobook/pipeline/disposition.py:975`, `src/autobook/pipeline/disposition.py:1028`). |
| T1 Structure | PASS | Search eligibility and staged queue reasons use the same source-account checks, so date and currency rules stay aligned across both decisions (`src/autobook/pipeline/disposition.py:482`, `src/autobook/pipeline/disposition.py:635`). |
| T2 Shape | NEEDS-HUMAN | Decide whether to update the threat model’s correlation and approval sections for the stronger ledger-integrity rule — the gate flagged the changed paths and the model omits the source date and currency requirement for automatic claims (`gate-logs/T2-threat-model.log:10`, `.oss-scanner/threat_model.md:403`, `.oss-scanner/threat_model.md:687`). |
| T3 Runtime | PASS | The hold reads the already loaded chart of accounts and keeps the batched ledger lookup. All 845 adjacent tests passed locally (`src/autobook/pipeline/disposition.py:955`, `src/autobook/pipeline/disposition.py:1789`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior-art coverage for the affected paths — the brief records the `disposition.py` and `correlator.py` searches and a repository-wide closed-PR result, with a one-commit snapshot available for corroboration (`brief.md:27`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that the queue reason and kept-edit warning give users enough information to handle a ledger entry that fits an ineligible line, including where a later line can take it (`tests/test_propose_classify.py:1311`, `tests/test_propose_classify.py:1326`). |

**Admission scope evidence.** I exercised the CLI with an already admitted 29 December line for −15.00 EUR and its matching ledger entry dated 30 December. After moving the account’s opening and 1,000.00 EUR opening booking to 30 December, I submitted a first balance-bearing January statement with lines of −4.00 and −15.00 EUR. In separate runs with the base disposition code, 966.00 EUR was admitted and 981.00 EUR was rejected. With the patch, 966.00 EUR was rejected and 981.00 EUR was admitted, with the January line taking the entry. This follows the documented rule that the opening balance uses the claims `propose` would leave with older rows (`tests/test_opening_balance.py:647`, `src/autobook/pipeline/admission.py:1437`, `docs/design/architecture/05-building-block-view.md:699`).

**Local and frozen evidence.** The independent reruns used Python 3.13 with cached project dependencies. Formatting, lint, types, spelling, docs, dependency licensing and host test collection passed locally. The broader local suite passed 4,965 tests. All 118 unsuccessful cases were in Paperless tests that require sockets the sandbox denied. The sandbox also denied Docker access, so the complete nox and container results come from the frozen logs. The brief declares no external dependencies for the fix (`tests/test_paperless.py:116`, `gate-logs/C4-ci.log:186`, `gate-logs/C4-testenv-collect.log:42`, `brief.md:24`).

**Prior-art evidence.** The recorded path search identifies merged commit `9ab1fe0` and PR #327. The supplied snapshot contains one synthetic base commit and no remote. The brief has no path-specific results for the changed review-file comment, architecture chapter, or test file (`brief.md:27`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 373

**Verdict:** I could not refute the fix against the brief's seven cases. I found one user-facing side effect that the brief did not foresee.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/review_file.py:814`: the review now gives a held row advice that can never work. **Failing case (run):** the brief's own case 1 (Checking closed 2026-01-02, entry of -10.00 on 1 January, GROCER on 3 January). The review says "queued: the source account is not open on the line's date", then "an entry already in the ledger may be this line … run `autobook propose`, which searches the ledger for this line again, and review again". I ran `propose` and `review-file` a second time and got the same row with the same comment. The patch makes `propose` refuse to match such a row (`src/autobook/pipeline/disposition.py:482`), so the advice loops until the ledger's `open`/`close` is corrected, which the comment never says. On the pre-fix source the row was matched and this comment did not appear. `_booked_beside` has other ways out for an unconfigured source and for a trade line, but none for this hold. The patch did edit the code comment at `review_file.py:159-162` to say that `propose` matches no such line, but left the branch as it was. The user-facing description at `docs/design/architecture/05-building-block-view.md:2108` ("Else it is another `propose`, which searches again") has the same gap. The brief puts the wording of the review's comments out of scope, so a human should choose between widening the scope and a follow-up issue. No entry is booked twice: `a` on the row is refused and it stays `pending`.

- Note, no action required by the brief — `src/autobook/pipeline/disposition.py:557`: a held row that has **no proposal** and **several** fitting entries loses the hold's reason if another account's line books it from the other side. **Case (run):** Checking closed, a NOVEL line of -10.00 with two fitting entries, and a Savings line of +10.00 that a rule sends to Assets:Checking. Pre-fix the reason was "the source account is not open on the line's date; ambiguous match"; now it is only "pending transfer". The cause is that the row is no longer in `searched.matches`, so it is no longer in `held` and the pairing may replace its reason. The brief accepts this outcome, but its grounds ("That is so today for such a row without a match") do not hold for this sub-case. The Savings line was `create` both before and after, so the change adds no double booking here.

## Attempted and not refuted

- **Red→green evidence.** I re-ran `tests/test_propose_classify.py` in a scratch copy. With `src/` reverted, the five tests named in `gate-logs/C4-verify.log` fail; with the patch, all pass. They fail on the asserted disposition or reason, not on an import or setup error. They drive `autobook.cli.main` and read staging back through SQL, so they exercise the production path. Cases 4 and 5 are guards, as the brief says; the gate's claim is accurate.
- **Claims** (`disposition.py:975`). Only `matchable` lines enter the claiming loop, and the later search of a held row by itself adds no claim. Case 3 confirms that the later line gets the entry.
- **Sources with several currencies.** They now leave the matching loop too. The result is unchanged: `_hold` gives the same reason text, and `_transfer_row` still makes them ineligible through `one_currency` (`disposition.py:1407`).
- **Pairing and reservations.** I compared old and new over 24 combinations: no entry, one entry, two entries, or an entry in two currencies; with and without a proposal; account closed, without a currency, or open. Each had an opposite line in Savings. That line's disposition and the number of reservations were the same in all 24, and the rows of an open account did not change.
- **Entry in two currencies.** `match_held` stays set on the held row, so the bar on creating beside the entry survives.

Not run: the effect on the opening-balance check at admission, which reads the same claims through `claims_before` (`disposition.py:356`). `nox -s gate` was not re-run; I relied on its frozen log.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 373

**Attacker-reachable inputs touched:** the OFX line's date, currency and amount (bank or converter), and the ledger as it loads now (`open`/`close` directives and hand-written entries; the user or any tool that edits the ledger). The patch feeds both into the decision whether a row may match and claim an entry. It adds no new input, parser, output channel, file write or network path.

## Findings

No Critical, High, Medium or Low finding. One documentation defect:

- NEEDS-HUMAN [impl] — **Unrated (documentation)**, `.oss-scanner/threat_model.md:700` and `:726`: the threat model no longer describes the code. It says `propose` queues, whatever was decided, a row of a source account "that is not configured or has more than one currency", and names only the unconfigured source as never matched. After `src/autobook/pipeline/disposition.py:482`, a row whose source account is not open on the line's date, or does not declare its currency, is also matched with nothing and claims nothing. The file requires each change that lands code to update it. What shows it: the `closed` and `no-currency` cases of `test_a_source_account_that_cannot_book_the_line_takes_no_match`. Fix: name both holds in the two bullets. This also answers the unverifiable T2 gate; no trust boundary or must-hold property moves.

## What was checked

- **Claims (double booking, High if broken).** Only `matchable` rows enter the matching loop and the claims list, so a held row cannot take an entry from a later line. The claims that admission compares against (`claims_before`) go through the same `_run_search`, so admission and `propose` agree on who holds an entry.
- **Same predicate for both steps.** `matchable` and the stored result both use `_hold`, with the same configuration, currencies and chart. A row cannot be matched under one and held under the other.
- **Approving a held row.** With the account still closed, `a` leaves the row `pending`, with the proposed account or with another one typed over it ("its source or clearing account cannot book it").
- **Ledger restored after `propose` but before the review.** Here `a` on the held row is approved as a create beside the existing entry; on `main` the row would have been a match. This is not raised as a finding: the review lists the entry under the row and warns "an entry already in the ledger may be this line, and creating the row books it again", the same treatment as an entry booked after `propose`. The search again at apply is tracked for the writer (#38).
- **Losing "ambiguous match" on a held row.** With two fitting entries, both still appear under the row, with the same warning, so nothing relevant to a second booking is hidden.
- **Stale reviews.** `CLASSIFIER_VERSION` is raised, and the change from match to queue changes `disposition` and `queue_reason`, which raises the row's `revision`. A review written before it cannot approve the row.
- **Privacy and money.** The reasons are existing fixed texts; no memo, account or amount newly reaches a reason or a log. No monetary arithmetic changes. The new test data is synthetic.
- **Test coverage.** The patch's tests cover the harmful paths: both holds, the claim left to a later line, `a` not approving, a kept edit, two entries, and the closing-day boundary. C4-verify is red without the fix (5 of 159 failed) and green with it.

**How it was run:** the approval and review-text cases above were run with synthetic data on a scratch copy of the target (Beancount 3.2.3, Python 3.13), using a virtual environment that already existed in the shared temporary directory, not one built for this review. The stale-review point and the statement about `main` come from reading the code and the brief, not from a run.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether the opening-balance consequence belongs in #373 — releasing the older claim changed which new statement was admitted, and the brief puts admission outside scope (`brief.md:22`, `src/autobook/pipeline/admission.py:1508`).
- [ ] T2 Shape — Decide whether to update the threat model’s correlation and approval sections for the stronger ledger-integrity rule — the gate flagged the changed paths and the model omits the source date and currency requirement for automatic claims (`gate-logs/T2-threat-model.log:10`, `.oss-scanner/threat_model.md:403`, `.oss-scanner/threat_model.md:687`).
- [ ] T5 Judgment — Confirm prior-art coverage for the affected paths — the brief records the `disposition.py` and `correlator.py` searches and a repository-wide closed-PR result, with a one-commit snapshot available for corroboration (`brief.md:27`).
- [ ] Validation — fitness-to-purpose — Confirm that the queue reason and kept-edit warning give users enough information to handle a ledger entry that fits an ineligible line, including where a later line can take it (`tests/test_propose_classify.py:1311`, `tests/test_propose_classify.py:1326`).
- [ ] `src/autobook/pipeline/review_file.py:814`: the review now gives a held row advice that can never work. **Failing case (run):** the brief's own case 1 (Checking closed 2026-01-02, entry of -10.00 on 1 January, GROCER on 3 January). The review says "queued: the source account is not open on the line's date", then "an entry already in the ledger may be this line … run `autobook propose`, which searches the ledger for this line again, and review again". I ran `propose` and `review-file` a second time and got the same row with the same comment. The patch makes `propose` refuse to match such a row (`src/autobook/pipeline/disposition.py:482`), so the advice loops until the ledger's `open`/`close` is corrected, which the comment never says. On the pre-fix source the row was matched and this comment did not appear. `_booked_beside` has other ways out for an unconfigured source and for a trade line, but none for this hold. The patch did edit the code comment at `review_file.py:159-162` to say that `propose` matches no such line, but left the branch as it was. The user-facing description at `docs/design/architecture/05-building-block-view.md:2108` ("Else it is another `propose`, which searches again") has the same gap. The brief puts the wording of the review's comments out of scope, so a human should choose between widening the scope and a follow-up issue. No entry is booked twice: `a` on the row is refused and it stays `pending`.
- [ ] **Unrated (documentation)**, `.oss-scanner/threat_model.md:700` and `:726`: the threat model no longer describes the code. It says `propose` queues, whatever was decided, a row of a source account "that is not configured or has more than one currency", and names only the unconfigured source as never matched. After `src/autobook/pipeline/disposition.py:482`, a row whose source account is not open on the line's date, or does not declare its currency, is also matched with nothing and claims nothing. The file requires each change that lands code to update it. What shows it: the `closed` and `no-currency` cases of `test_a_source_account_that_cannot_book_the_line_takes_no_match`. Fix: name both holds in the two bullets. This also answers the unverifiable T2 gate; no trust boundary or must-hold property moves.
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/disposition.py src/autobook/pipelin
- [ ] **The invariant "the row waits in the queue with the reason" fails for a row without a proposal, and no case covers it.** The pairing's reason replaces the hold: `disposition_rows` takes `reasons.get(proposal_id, columns.queue_reason)`. `_transfer_row` counts a row as `queued`, and so ineligible, only if it has a proposed account or split (`queued = staged.disposition == "queue" and (account, splits) != (None, None)`), so a held row with no proposal stays eligible. Run: a Checking line of -10.00 on 3 January that no rule matches; a Savings line of +10.00 on 1 January that a rule books to Assets:Checking; an entry of -10.00 on 1 January; `2026-01-02 close Assets:Checking`. On `main` the Checking row is `match_existing`. With the trial fix it is `queue`, "pending transfer", and nothing says the account is closed. The brief's repro uses GROCER, which has a rule, so its test would not see this. The overwrite already exists for unmatched held rows (same result on `main` without the entry). The brief should either require the hold's reason here, with a case, or put the overwrite out of scope and narrow the invariant.
- [ ] **The criterion gives one exact reason, but a row with a kept edit gets two.** `_disposed` joins `[hold, gated.problem, search_reason]`. Run with the trial fix, for case 1 on a row whose saved edit is Expenses:Food: "the source account is not open on the line's date; the ledger already holds an entry of this amount that moves the typed account". On `main` that row is `match_existing`, so it is within this defect. The brief never mentions kept edits, though ch.5 *Holds* says that what such a row is told "stands beside the hold". State the expected result, or limit cases 1 and 2 to rows without a kept edit.
- [ ] **The brief does not say what happens to a held row with several fitting entries, and the peer it names changes that text.** Today such a row is queued with "the source account is not open on the line's date; ambiguous match". With the trial fix "; ambiguous match" is gone, because the row is no longer in `searched.matches`. The brief limits the criterion to "exactly one fitting entry" and puts "the reasons' texts" out of scope, so Do cannot tell whether this loss is allowed. None of the 752 tests noticed it. Say whether the second reason stays or goes.
- [ ] **"catalogue C5 and C7" does not resolve in the target.** The brief gives it as a source of the invariant, and Do reads only the brief. I found no such catalogue in `AGENTS.md` or `docs/`. The C5 and C7 that exist are unrelated: `specs/review-file/v1.md:2919` and `:2921` (an edited candidate line; `u` on a proposed candidate) and `specs/apply-in/v1.md:1828` and `:2112` (a trade create with no evidence; a transfer searched in two accounts). Name the file, or drop the citation.
- [ ] **The main source for the invariant is a rule for apply, not for `propose`.** Proposal 0005 `:1845-1853` is step 3 of "10.3 Apply" (heading at `:1744`), and the brief puts the check at apply out of scope (#38, #348). It supports that a matched row's source account must be usable, but not that the row makes no claim during the search. That part comes from the issue ("such a row takes no claim and is queued with the existing reason"), which the brief does not cite. Cite the issue for it, and say that §10.3 is used by analogy.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide whether to update the threat model’s correlation and approval sections for the stronger ledger-integrity rule — the gate flagged the changed paths and the model omits the source date and currency requirement for automatic claims (`gate-logs/T2-threat-model.log:10`, `.oss-scanner/threat_model.md:403`, `.oss-scanner/threat_model.md:687`).; **Unrated (documentation)**, `.oss-scanner/threat_model.md:700` and `:726`: the threat model no longer describes the code. It says `propose` queues, whatever was decided, a row of a source account "that is not configured or has more than one currency", and names only the unconfigured source as never matched. After `src/autobook/pipeline/disposition.py:482`, a row whose source account is not open on the line's date, or does not declare its currency, is also matched with nothing and claims nothing. The file requires each change that lands code to update it. What shows it: the `closed` and `no-currency` cases of `test_a_source_account_that_cannot_book_the_line_takes_no_match`. Fix: name both holds in the two bullets. This also answers the unverifiable T2 gate; no trust boundary or must-hold property moves.. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-31

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
