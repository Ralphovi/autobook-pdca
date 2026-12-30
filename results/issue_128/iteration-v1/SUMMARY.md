# Result — issue 128 / fx-leg-gate-at-proposal-and-decide

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: Autobook never pre-marks a booking that moves money into an account whose currency is another, or may be another. It never accepts one where the currency is another. Where it only **may** be another, it accepts the booking only after a review showed that result. v1 cannot book such a line (an **FX leg**): one bank statement shows only its own side's amount. The **FX-leg gate** looks at the postings a row would get. It marks a row `out_of_scope` where a rule the user trusts leads there, and queues it where only a guess does.
- Success criterion: A new test module runs `autobook propose`, `review-file` and `decide` (through `cli.main`) on synthetic statements, a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging with plain SQL. Accounts: A and B are EUR sources, G is a source with GBP statements, M is a source configured with EUR and GBP.
  1. **A deciding rule into G.** An EUR line of A that a rule books to G is `out_of_scope`: not `create`, no reservation in `transfers_pending`, its postings kept in `proposed_splits`, and its gate result stored for each leg the gate holds (account, currency, result). This holds whether G's `open` allows GBP only or names no currency. The row is not in the review file.
  2. **A guess into G.** The same line, where the rule has `auto = false` or is stale, or a memo-pattern rule decides and an ambiguity flag matches, or the kNN proposed G, is `queue` with "possible FX leg". `review-file` lists it as `?`, with R12's `FX gate:` comment naming the account, the currency and the result. Saved with `a` and the account unchanged, `decide` exits 5 and records nothing. A **creditor-ID** rule with `auto = true` that books a flagged line to G is as in 1: tier 1 stands above the flag.
  3. **An account Autobook has no statements for** (an asset or liability account that is not a source). Its `open` allows only EUR: the row is `create`. It allows only GBP: as in 1 and 2. It names no currency, or several with EUR among them: `queue` with "destination currency unknown", and `a` with the account unchanged is accepted and leaves the row `approved`.
  4. **An account with two currencies.** An EUR line of A that a rule books to M is `out_of_scope`. So is one booked to B, where the configuration lists EUR only but staging holds an admitted GBP statement, balance or line of B.
  5. **Every posting counts, summed per account.** A split rule with one part into G gives the results of 1 and 2 for the whole row. Income, expense and equity accounts are never held by the gate.
  6. **The counterpart.** Where the gate holds A's row, B's matching line in the same currency is queued "counterpart not bookable" (#297's reason), not created. M's matching line is not created either: it is queued already, by the hold for a source with several currencies, and keeps that reason.
  7. **An early match is provisional.** A row with exactly one candidate is not matched automatically where the gate would hold the candidate's postings, or the postings the row's rule or kNN proposes, a destination that currency validation discarded included. It then has no `matched_entry` and holds no claim.
     - **The entry is free in the same run.** Two lines of A have one amount, and one entry fits both. A deciding rule books the earlier line to G, and another rule books the later one to an expense account. The earlier line is `out_of_scope`, and the later one is `match_existing` with that entry.
     - Where the row's own postings pass and only the candidate's are held, the row is `queue` with the fixed reason, and **`a` on it makes `decide` exit 5** with nothing recorded, the account typed over or not. Left at `?` or marked `s`, it is accepted.
     - An `out_of_scope` row whose line the user then books by hand: the next `propose` searches again, finds the entry, and the row stays `out_of_scope` with no `matched_entry`. It is never created and never matched automatically.
  8. **Typed over.** For one account and for a split's part:
     - to an account that makes the row an FX leg or touches two currencies: `decide` exits 5 and records nothing;
     - to an asset or liability account that gives "destination currency unknown": `decide` exits 0, the row stays `pending` with no approval and the edit kept in `human_correction`, a notice on standard error names the row and says that the account's `open` should name the currency, and the rest of the file is recorded. The review is one `autobook review-file` wrote, so it holds no `shown` for the row. After the ledger's `open` names the currency, the same edit in a new review is approved;
     - to an expense account: the row is accepted.
  9. **A result that changed since the review.** The ledger's `open` of an account that is not a source changes after `review-file`, so that the gate now excludes a listed row nobody typed over. `decide` leaves that row as it was, says so on standard error, and records the rest of the file.
  10. **A result that changed since the last run** gives the row a new revision, and an older review that lists it exits 3.
  11. An `out_of_scope` row is gated again on every `propose`: after the rule is removed, or changed to an expense account, it is classified like any pending row and listed again.
  11b. **The user is told.** Every `propose` that leaves `out_of_scope` rows says on standard error how many bank lines Autobook cannot book and the user has to book by hand. It is a number and no more: no account, amount or memo. With none, it says nothing.
  12. Where every source has the same one currency, and the `open` of **every** other asset or liability account names exactly that one, staging (the new column apart) and the review file are the same as before this change. A store of the previous schema version is upgraded in place with no row changed. The first `propose` after the upgrade raises no `revision` in such books, and `decide` still accepts a review written before it. A transfer from one EUR account to another has no `FX gate:` comment.
  13. **Lines of M itself.** Every one is `queue` with the reason the base gives (#36's hold) and is in the review, never `out_of_scope`, also where a deciding rule books it to G, to an account that is not a source and allows only GBP, or to B. For those three the gate's result is stored and shown, and `a` with the account unchanged exits 5. An EUR line of M that a rule books to an expense account is `queue` too, and `a` on it is accepted.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The gate as one reusable, pure decision over postings, the accounts' currencies and who decided the row. Its three uses in this slice: in `propose` after classification, on an early match, and in `decide` on the saved postings. The per-row, per-leg result in staging and in `reviews.gate_results`, and its `FX gate:` comment in the review file. / out of scope, each with its home:
  - The gate at apply on the writer's snapshot, in the read-back and in recovery: the writer (#38). Keep the decision callable with plain values, so #38 can use it.
  - Candidate lines in the review file, the `m` that confirms a hand-written conversion or a held-back row's match, and evidence-only decisions. `decide` still refuses a file with a candidate line, which is #299's (*Open questions*, 1). Until then an `out_of_scope` row is not in the review file, whether or not it has a candidate.
  - For lines **of** a multi-currency source account: claim-blind candidates and claims per currency. The issue defers them. #36's and #232's holds stay: such a line is never matched automatically and always queued. The gate still runs on its postings, only to bar `a` (case 13).
  - Proposing a row again with the account the user typed over (0005 `:1244-1248`). No slice does this yet for any account typed over, and it has no issue (*Open questions*, 3).
  - Holding the opposite-signed lines of the other account in another currency (0005 `:1255-1264`). The issue defers "counterpart screening for a held-back leg". Plan reads that as this part only. The same-currency counterpart (case 6, 0005 `:1251-1255`) stays in, because creating B's side alone would book half a transfer. It needs no new code beyond passing the gate's result to #297 as eligibility.
  - FX bookings themselves (#131), clearing accounts (#127), payment providers (#233), the version gate (#46), and any edit to the review-file specification (#211, #219, #197).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (119 of 1022 failed), green with it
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

Review issue #128’s FX-leg gate for proposals, provisional ledger matches, and saved review decisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art in merged history and closed or rejected work for all affected paths — the brief records searches for five paths, and the local path query returned a single synthetic base commit with no closed-work evidence. `brief.md:56` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, 119 of 1,022 tests failed, including the GBP-only destination queued by the base and the typed-over FX leg accepted by the base. `tests/test_fx_gate.py:238`, `tests/test_fx_gate.py:575` |
| C3 Change | NEEDS-HUMAN | Decide whether #128 can ship with the same-currency counterpart hold now and with apply-time rechecks (#38), manual candidate confirmation (#299), and re-proposal of saved corrections deferred — those choices determine what users can finish from this review. `brief.md:121`, `docs/design/architecture/05-building-block-view.md:1661` |
| C4 Verification (red→green) | PASS | Restoring the patch passed all 1,022 bundle tests locally. The frozen logs show all eight CI sessions passing and 3,929 tests collected in the container. `gate-logs/C4-verify.log:3620`, `gate-logs/C4-ci.log:164`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Bar create approval for an exact FX candidate already queued by the matcher — a synthetic EUR debit with a single GBP conversion into a multi-currency source left `match_held` unset, and `a` exited 0 and approved a new expense against the same bank line. `src/autobook/pipeline/correlator.py:174`, `src/autobook/pipeline/disposition.py:535`, `src/autobook/pipeline/review_parser.py:958` |
| T1 Structure | PASS | Proposal and review use the same currency policy over plain chart and staging facts, so the review path can enforce eligibility without crossing the ledger or classifier dependency boundary. `src/autobook/pipeline/fx_gate.py:83`, `src/autobook/pipeline/disposition.py:243`, `src/autobook/pipeline/decide.py:147` |
| T2 Shape | PASS | The threat model covers the changed approval and disclosure surfaces, including count-only reporting for excluded lines. Its update was confirmed in the diff and the frozen scanner output. `src/autobook/cli.py:509`, `.oss-scanner/threat_model.md:628`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | A held-leg change invalidates an older review, and a single-currency store upgrade preserves approvals from a previously written review. Both CLI cases passed locally. `src/autobook/staging.py:1352`, `tests/test_fx_gate.py:672`, `tests/test_fx_gate.py:784` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution check defers its substantive audit to the mandatory publish rerun. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Honor the net-movement criterion for offsetting legs — equal and opposite EUR postings to one asset with an unrestricted `open` queued an otherwise valid match and left a valid saved split pending. Add coverage for both paths. `docs/design/proposals/draft/0005-beancount-ledger.md:1206`, `src/autobook/pipeline/disposition.py:255`, `src/autobook/pipeline/fx_gate.py:112`, `src/autobook/pipeline/review_parser.py:899` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm whether the workflow is usable for mixed-currency books — users see only a count for excluded lines, and a saved edit to a destination of unknown currency stays pending until the review can show that result or the chart declares the currency. `src/autobook/cli.py:509`, `src/autobook/pipeline/decide.py:585` |

Local verification used Python 3.13 with cached runtime dependencies. I restored the checkout and confirmed it matches the supplied patch. `nox -s docs typos` passed locally, and host collection matched the container’s 3,929 tests. Docker daemon access was denied locally, so the container and pinned CI verdicts use the frozen logs. The cached Ruff version flagged the same lint and formatting differences on both the base and the patched tree. The CI log records a pass for pinned Ruff 0.14.2.

The independent CLI probes are in `review-probe.log`. The exact conversion probe used −10 EUR on the statement’s source and +8 GBP in the destination, valued at 10 EUR in the existing entry. The offsetting-leg probes used +2 EUR and −2 EUR in the same asset account, with the full 10 EUR expense recorded in a separate posting.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 128, FX-leg gate

**Verdict: the core gate stands, but two concrete cases break the behaviour around it.** All probes ran in scratch copies of `$PDCA_TARGET`, through `cli.main`.

- **Red→green reproduced.** `tests/test_fx_gate.py` gives 63 passed with the fix, and 58 failed / 5 passed with `src/` reverted. It goes through the real `propose`, `review-file` and `decide`, not a copy. The "119 of 1022" in `check-gates.json` overstates the evidence: some of those failures only show that schema version 6 or the `fx_gate` column is missing (for example, the four `test_an_account_of_the_lines_currency_only_is_not_held` cases fail with a `KeyError`).

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:535`: **`decide` still accepts a create beside the user's own entry when that entry is a real conversion.** The loop skips every result without a `claim_key`. An entry in two currencies comes back as a queue result (`src/autobook/pipeline/correlator.py:176`), so `match_held` is never set.
  - Failing case: a rule with `auto = false` books an EUR line of A to G (GBP). The ledger already holds `A -10.00 EUR @@ 8.60 GBP / G 8.60 GBP`. The row is `queue`, "the entry moves more than one currency", with a held FX leg and `match_held` NULL. `a` with `Expenses:Food` typed over exits 0 and the row is `approved`, so the line would be booked twice.
  - The same row with a single-currency entry exits 5. Criterion 7 asks for that refusal for a row with exactly one candidate whose own postings are held. The base accepts this `a` too, so the patch leaves the hole open rather than creating it. The tests book only single-currency entries by hand.
- NEEDS-HUMAN [impl] — `src/autobook/cli.py:510`, `src/autobook/staging.py:1525`: **the note tells the user to book lines that are already booked.** `out_of_scope_count` counts every pending `out_of_scope` row.
  - Failing case: a rule puts a line out of scope, the user books it by hand, and `propose` runs again. It still says "1 bank line(s) Autobook cannot book; book them by hand". This happens for a single-currency entry (`match_held` = 1) and for a conversion (`match_held` NULL).
  - The note never clears, and following it double-books the line. Criterion 11b wants the number of lines the user *has to* book. `test_propose_says_how_many_lines_it_cannot_book` (`tests/test_fx_gate.py:745`) never books one. A fix that relies on `match_held` alone would miss conversions.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:257`: **hand-booked transfers to an account whose `open` names no currency are no longer matched, in single-currency books too.** `held_back` drops a match for any held leg, "destination currency unknown" included.
  - Case: no rule applies, and the ledger holds a cash withdrawal from A to an asset account opened without a currency. The base gives `match_existing`. The patch gives `queue`, "an entry already in the ledger needs your confirmation", and `a` exits 5. Until #299 the user can only leave, skip or reject the row.
  - This follows proposal 0005 and criterion 7, but the brief's *Impact* section says other rows in such books "are not affected". That is not true for this case, and it can hit every past cash withdrawal. Adding the currency to the `open` directive should clear it (not run), but neither the reason nor a gate comment says so, because the row's own `fx_gate` is `[]`. Accept this knowingly, or ship #299 with it.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/decide.py:580`: **the "left as it was" notice gives advice that cannot work for an approved row.**
  - Case: approve a row to a EUR account, change that account's `open` to GBP, then run `decide` on the same file again. The base exits 5. The patch exits 0 and says "review it again after `autobook propose`". But `propose` does not touch approved rows and `review-file` does not list them ("nothing to review").
  - The row stays `approved` with a posting the gate now excludes. The notice should say that it is still approved and how to withdraw it.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:312`: **behaviour the brief asks for has no test.** I broke each line below in turn and the tests stayed green. The first ran against the full suite, the others against the 11 most relevant test modules. A control mutant failed 56 tests.
  - `src/autobook/pipeline/review_file.py:312`: removing `bool(row.fx_legs)` from `may_premark`. The brief requires this refusal (#260).
  - `src/autobook/pipeline/disposition.py:419`: treating a **stale** rule as deciding, which would hide its rows as `out_of_scope`. Criterion 2 names stale rules, but the tests cover only `auto = false`, a flag and kNN.
  - `src/autobook/pipeline/rules.py:704`: dropping the destination that validation discarded for **kNN**. The kNN tests open G without a currency, so this path never runs.
  - `src/autobook/pipeline/fx_gate.py:107`: no longer giving "two currencies" when a line of M goes to a EUR account that is not a source.
  - `src/autobook/staging.py:1357`: a change of `match_held` no longer raising the revision.
- `src/autobook/pipeline/disposition.py:458` (minor, no wrong booking found): when source M is removed from the configuration, a row whose discarded destination was held goes from a stored "FX leg" to `fx_gate = []`. `_kept` rebuilds the postings from columns that never held the discarded destination. `[]` is documented as "ran and held none", which is untrue here.

## Tried and could not refute

- An older review whose row has a new revision still exits 3. The new `left_out` outcome does not hide it, because the parser checks the revision first.
- After an approval, saving an older file with an unknown-currency account typed over returns the row to `pending`, as documented.
- Dropping a held match frees the entry for another line in the same run, and the search loop ends because each round removes at least one row.
- The upgrade treats NULL, `[]` and 0 as equal, so rows with nothing held keep their revision.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** OFX memo, amount and currency (item 1), through `classify` to the gate and `out_of_scope`; entries saved by the ledger's other writers and the accounts' `open` directives (item 4), through the early match and the live chart; the saved review file (item 5), through the gate in `decide`.

One finding.

- NEEDS-HUMAN [impl] — **High** (threat model: "a row is booked twice"; latent, because the writer is not built, but the approval is recorded today). `src/autobook/pipeline/disposition.py:535` (with `src/autobook/pipeline/correlator.py:174-176` and `src/autobook/pipeline/review_parser.py:958`): **`a` still creates beside a currency conversion the user booked by hand.**
  - **Input and who controls it:** a hand-written conversion in the ledger (the user, an ordinary action), plus a bank line whose memo a rule or kNN books to an expense (the counterparty or the bank writes the memo). No attacker is needed.
  - **What goes wrong:** `match_existing` returns the queue reason "the entry moves more than one currency" for such a candidate, with no `claim_key`. The new loop skips every result without a `claim_key`, so the gate never sees the candidate's postings, `dropped` stays empty and `match_held` is not set. The row's own postings pass, so nothing in `decide` refuses `a`. This is the most typical candidate the gate should hold. Brief case 7 requires exit 5 where only the candidate's postings are held, and 0005 §7 names any candidate with movements in more than one currency as needing `m`. A single-currency entry into the same account is refused correctly.
  - **Reproduced** in a scratch copy with the `tests/test_fx_gate.py` helpers. The ledger holds `2026-01-02 * "conversion"`, `Assets:Checking -10.00 EUR @@ 8.50 GBP`, `Assets:Pound 8.50 GBP`. A rule books `GROCER` to `Expenses:Food`, and the statement line is `GROCER ONE`, `-10.00` EUR.
    - After `propose`: `queue`, "the entry moves more than one currency", `match_held` NULL, `fx_gate` `[]`. The review shows `Expenses:Food` and the reason, but not the entry.
    - After `a` with the account unchanged: `decide` exits 0 and the row is `approved` to `Expenses:Food`. The expected result is exit 5.
    - The same happens where an `auto = false` rule proposes the GBP account and the user types `Expenses:Food` over it: exit 0, `approved`.
  - **Scope:** the queue reason comes from the base, but the refusal beside a held candidate is what this patch adds, and it misses this case. Setting `match_held` for that search result as well would close it.
  - **Test gap:** `test_a_row_whose_one_candidate_is_held_waits_for_confirmation` books only single-currency EUR entries (`Books.book`), so it cannot catch this. Add the conversion above as a case.

**Checked, no finding:**

- **Typed-over accounts and split parts.** Every saved posting is gated against the live chart, the configured currencies and those staging holds. An excluded leg refuses the file; an unknown currency the review did not show records no approval, with or without `shown`. Results are compared per account, currency and result, so a warning for one account does not cover another.
- **A result that changed since the review.** `left_out` records nothing, and it is decided before the parser's own currency check.
- **Stale reviews and upgrades.** A change of `fx_gate` or `match_held` raises `revision`, and NULL equals `[]` and 0. `decide` reads an older store without the new columns. A malformed `fx_gate` value raises and is never read as "nothing held".
- **Transfers.** Rows the gate holds, `out_of_scope` ones included, are ineligible for pairing, reserve nothing, and still make the same-currency counterpart "counterpart not bookable". They skip the amount screen, as 0005 §7 and the brief decide.
- **Discarded destinations.** They reach staging only as gate evidence, or as `proposed_splits` of an `out_of_scope` row. They are not shown as a proposal.
- **Forged review rows.** The gate's comment holds only account, currency and a fixed result text, and no memo text.
- **Privacy.** The new notices hold a row ID or a count: no memo, amount or account. No network or model path is touched.
- **Money.** Cents stay integers; no float was added.
- **Resource use.** The repeated search ends, since each round drops at least one row. 400 identical lines against one held entry took 0.24 s.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm prior art in merged history and closed or rejected work for all affected paths — the brief records searches for five paths, and the local path query returned a single synthetic base commit with no closed-work evidence. `brief.md:56`
- [ ] C3 Change — Decide whether #128 can ship with the same-currency counterpart hold now and with apply-time rechecks (#38), manual candidate confirmation (#299), and re-proposal of saved corrections deferred — those choices determine what users can finish from this review. `brief.md:121`, `docs/design/architecture/05-building-block-view.md:1661`
- [ ] C5 Causal adequacy — Bar create approval for an exact FX candidate already queued by the matcher — a synthetic EUR debit with a single GBP conversion into a multi-currency source left `match_held` unset, and `a` exited 0 and approved a new expense against the same bank line. `src/autobook/pipeline/correlator.py:174`, `src/autobook/pipeline/disposition.py:535`, `src/autobook/pipeline/review_parser.py:958`
- [ ] T5 Judgment — Honor the net-movement criterion for offsetting legs — equal and opposite EUR postings to one asset with an unrestricted `open` queued an otherwise valid match and left a valid saved split pending. Add coverage for both paths. `docs/design/proposals/draft/0005-beancount-ledger.md:1206`, `src/autobook/pipeline/disposition.py:255`, `src/autobook/pipeline/fx_gate.py:112`, `src/autobook/pipeline/review_parser.py:899`
- [ ] Validation — fitness-to-purpose — Confirm whether the workflow is usable for mixed-currency books — users see only a count for excluded lines, and a saved edit to a destination of unknown currency stays pending until the review can show that result or the chart declares the currency. `src/autobook/cli.py:509`, `src/autobook/pipeline/decide.py:585`
- [ ] `src/autobook/pipeline/disposition.py:535`: **`decide` still accepts a create beside the user's own entry when that entry is a real conversion.** The loop skips every result without a `claim_key`. An entry in two currencies comes back as a queue result (`src/autobook/pipeline/correlator.py:176`), so `match_held` is never set.
- [ ] `src/autobook/cli.py:510`, `src/autobook/staging.py:1525`: **the note tells the user to book lines that are already booked.** `out_of_scope_count` counts every pending `out_of_scope` row.
- [ ] `src/autobook/pipeline/disposition.py:257`: **hand-booked transfers to an account whose `open` names no currency are no longer matched, in single-currency books too.** `held_back` drops a match for any held leg, "destination currency unknown" included.
- [ ] `src/autobook/pipeline/decide.py:580`: **the "left as it was" notice gives advice that cannot work for an approved row.**
- [ ] `src/autobook/pipeline/review_file.py:312`: **behaviour the brief asks for has no test.** I broke each line below in turn and the tests stayed green. The first ran against the full suite, the others against the 11 most relevant test modules. A control mutant failed 56 tests.
- [ ] **High** (threat model: "a row is booked twice"; latent, because the writer is not built, but the approval is recorded today). `src/autobook/pipeline/disposition.py:535` (with `src/autobook/pipeline/correlator.py:174-176` and `src/autobook/pipeline/review_parser.py:958`): **`a` still creates beside a currency conversion the user booked by hand.**
- [ ] **The brief says `decide` already does case 8's second bullet. On the target it does not, for the rows this slice queues.**
- [ ] **Case 8's second bullet may create the dead end that Open question 3 calls pre-existing.**
- [ ] **"No ambiguity flag" is the wrong test for "decided by a rule". It would queue rows that 0005 puts out of scope.**
- [ ] **What happens to a "passed" leg is undefined, and the literal reading breaks case 12.**
- [ ] **An `out_of_scope` row disappears without any message, and no criterion notices.**
- [ ] **Case 7 is a second change, and the brief leaves its hard part open.**
- [ ] **The criteria rest on behaviour of unbuilt prerequisites that the brief does not specify.**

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Bar create approval for an exact FX candidate already queued by the matcher — a synthetic EUR debit with a single GBP conversion into a multi-currency source left `match_held` unset, and `a` exited 0 and approved a new expense against the same bank line. `src/autobook/pipeline/correlator.py:174`, `src/autobook/pipeline/disposition.py:535`, `src/autobook/pipeline/review_parser.py:958`; T5 Judgment — Honor the net-movement criterion for offsetting legs — equal and opposite EUR postings to one asset with an unrestricted `open` queued an otherwise valid match and left a valid saved split pending. Add coverage for both paths. `docs/design/proposals/draft/0005-beancount-ledger.md:1206`, `src/autobook/pipeline/disposition.py:255`, `src/autobook/pipeline/fx_gate.py:112`, `src/autobook/pipeline/review_parser.py:899`; `src/autobook/pipeline/disposition.py:535`: **`decide` still accepts a create beside the user's own entry when that entry is a real conversion.** The loop skips every result without a `claim_key`. An entry in two currencies comes back as a queue result (`src/autobook/pipeline/correlator.py:176`), so `match_held` is never set.; `src/autobook/cli.py:510`, `src/autobook/staging.py:1525`: **the note tells the user to book lines that are already booked.** `out_of_scope_count` counts every pending `out_of_scope` row.; `src/autobook/pipeline/decide.py:580`: **the "left as it was" notice gives advice that cannot work for an approved row.**; `src/autobook/pipeline/review_file.py:312`: **behaviour the brief asks for has no test.** I broke each line below in turn and the tests stayed green. The first ran against the full suite, the others against the 11 most relevant test modules. A control mutant failed 56 tests.; **High** (threat model: "a row is booked twice"; latent, because the writer is not built, but the approval is recorded today). `src/autobook/pipeline/disposition.py:535` (with `src/autobook/pipeline/correlator.py:174-176` and `src/autobook/pipeline/review_parser.py:958`): **`a` still creates beside a currency conversion the user booked by hand.**. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
