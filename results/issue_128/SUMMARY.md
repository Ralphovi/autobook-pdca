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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (346 of 1599 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/correlator.py src/autobook/pipeline/
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review issue #128’s FX-leg gate for proposals, ledger matches, and saved review decisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm that same-currency counterpart protection belongs in this slice and that cross-currency counterpart screening, apply-time enforcement, and candidate confirmation can ship later — that determines when #128 is complete. `brief.md:40`, `docs/design/proposals/draft/0005-beancount-ledger.md:1251` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, a deciding EUR-to-GBP rule queued the line, and `decide` returned 0 for a typed-over FX leg that should refuse the file. `tests/test_fx_gate.py:281`, `tests/test_fx_gate.py:1901` |
| C3 Change | NEEDS-HUMAN | Decide whether to ship the stricter treatment of accounts whose `open` names no currency — an existing entry can lose its automatic match, and a saved account edit can stay pending while the next review shows the original proposal. `src/autobook/pipeline/disposition.py:311`, `src/autobook/pipeline/decide.py:617`, `brief.md:125` |
| C4 Verification (red→green) | PASS | Re-ran the 1,599 bundle tests with 346 failures on the base and all 1,599 passing after restoration. The frozen logs substantiate the full nox gate and collection of 4,173 tests in the test image. `gate-logs/C4-verify.log:11247`, `gate-logs/C4-ci.log:166`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep a hand-booked FX line out of scope when an unrelated same-amount transfer is approved — the patched CLI labeled the exact conversion `pending transfer` and suppressed its “check before booking” count. `src/autobook/pipeline/disposition.py:828`, `src/autobook/pipeline/disposition.py:508`, `src/autobook/staging.py:1553` |
| T1 Structure | PASS | Proposal and review decisions share an exact net-movement check, and the additive schema preserves saved reviews in the one-currency compatibility test. `src/autobook/pipeline/fx_gate.py:113`, `src/autobook/staging.py:294`, `tests/test_fx_gate.py:2645` |
| T2 Shape | PASS | The threat model covers changed approvals and possible duplicate bookings, and the frozen scanner confirms it was updated alongside the affected pipeline and staging paths. `.oss-scanner/threat_model.md:631`, `.oss-scanner/threat_model.md:742`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | The matching retry drops at least one candidate row per retry. A fresh decision-module import loaded none of Beancount, NumPy, or scikit-learn, and all 19 import-boundary tests passed. `src/autobook/pipeline/disposition.py:623`, `tests/test_import_boundary.py:46` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred the audit to its required publish run. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm the prior-art search covered all affected paths in merged history and closed or rejected work — the brief records five paths, and the available target has one synthetic commit and no remote. `brief.md:56` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether operators can work with an aggregate count until #299 — the review file gives them no row-level way to identify or confirm the excluded lines. `src/autobook/staging.py:1536`, `src/autobook/cli.py:510`, `brief.md:123` |

### Reproduced finding

Stage an A debit of EUR 10 that a deciding rule points at GBP source G and an unrelated B credit of EUR 10, with a rule pointing the credit at A. Approve B’s credit in the review, record A’s exact EUR-to-GBP conversion in the synthetic ledger, and run `propose` again. The CLI leaves B’s approval in place and changes A’s disposition to `queue` with `pending transfer` and `match_held=1`. Standard error is empty. Success criterion 7 calls for A to stay `out_of_scope` after the search finds the hand-booked entry. The existing two-line test supplies a second eligible debit, so it leaves the exact conversion alone without exercising this fallback. `brief.md:23`, `tests/test_fx_gate.py:1528`. The independent CLI reproduction is in `review_probe.py`.

### Verification details

- The independent comparison used pytest on Python 3.13 with cached runtime packages. The patch was restored and passed the reverse-apply and whitespace checks. All six in-memory mutations covering the five carry-forward test requirements failed their targeted tests.
- Re-ran nox docs and spelling, the import-boundary tests, the licence checker’s unit tests, and host collection. The host collected 4,173 tests with the optional Fava module skipped. Docker socket access was unavailable. The frozen test-image log records the image build and collection, and the frozen nox log records all eight successful sessions, including 4,161 passing tests. The available Ruff 0.15.0 reported formatting and lint differences that were also present on the base. The frozen gate used the repository’s pinned Ruff 0.14.2 and passed both checks. `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-ci.log:15`, `gate-logs/C4-ci.log:136`, `gate-logs/C4-ci.log:166`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 128, iteration 5

**Result: I could not refute the fix.** I found one small regression (first bullet). It needs no human decision and does not justify another build round.

How I tested: I ran everything on a copy of `$PDCA_TARGET`, using the PDCA instance's Python environment. For the pre-fix side I used the same tests on the target's `HEAD`.

## Finding

- **Low: a zero-amount line into a sterling source is now `create`; the base queued it.** `src/autobook/pipeline/fx_gate.py:129` skips any leg whose net movement is 0, and the base's "account has another currency" hold for destinations is gone (`src/autobook/pipeline/disposition.py:1106`).
  - Failing case: G has GBP statements and an `open` that names no currency. An EUR line of A for `0.00` is ruled to G. The base gives `queue`, "account has another currency". The patch gives `create` with `fx_gate = []`, and `a` approves it.
  - It moves no money, so it is outside the brief's invariant ("postings move money into..."). If G's `open` names GBP only, the line is still queued. No test covers a zero line.

## What I tried to refute and could not

- **The red→green evidence.** `tests/test_fx_gate.py` passes on the patched source (263 tests). In the frozen pre-fix leg (`gate-logs/C4-verify.log`), 240 of those 263 fail.
  - Most fail inside the test bodies on wrong dispositions, reasons, messages or exit codes, through `cli.main` and SQL on staging, so they exercise the production path.
  - The headline "346 of 1599 failed" overstates the behavioural evidence. Some failures only show that a new name or column is missing (`KeyError: 'fx_gate'`, `TransferRow.__init__() got an unexpected keyword argument 'gate_held'`). The conclusion does not depend on them.
- **The five mutants named at sign-off.** Each makes a test fail: `src/autobook/pipeline/review_parser.py:916` and `:922`, `src/autobook/pipeline/rules.py:811`, `src/autobook/pipeline/correlator.py:175` and `:180`, `src/autobook/pipeline/decide.py:93`. Iteration 4's source is not among my inputs, so I could not confirm directly that each new test fails on it.
- **15 further mutants of the new code.** Thirteen fail a test. The two that survive are not gaps, as far as I can see: `src/autobook/pipeline/disposition.py:708` is only an early return, and I found no reachable path for the `None` case in `src/autobook/pipeline/decide.py:262`.
- **"One approval books one line" (`src/autobook/pipeline/disposition.py:680`).**
  - 1,800 random books with one or two transfers and up to three held lines: approving either side gave the same dispositions and the same "book by hand" count, and no held line was marked "pending transfer".
  - 600 random books with approvals in between: a repeated `propose` changed nothing, revisions included. Held lines marked "pending transfer" never outnumbered the approved rows, and no pending `create` had a held leg.
  - 500 random books: the result did not depend on the order in which the statements were handed over.
- **The withdrawn approval (`src/autobook/pipeline/decide.py:257`).** The sign-off repro now ends `pending` with a notice that the row is no longer approved. An unchanged approved split stays approved, with a notice on how to withdraw it.
- **Removed accounts.** I removed a source from both the configuration and the ledger. `propose` still exits 0, and the excluded row stays `out_of_scope` and counted.
- **Cost of searching dropped matches one by one (`src/autobook/pipeline/disposition.py:577`).** 1,500 dropped matches in one `propose` took about 1.1 s.

## Seen, but not caused by this diff

- A row queued as "ambiguous match" can still be approved with `a` when two conversions in the ledger fit it. The patch documents this limit and leaves it to #299.
- A "pending transfer" row typed over to an expense is accepted while its other side is approved. The brief accepts an edit to an expense account, and the check at apply is #38's.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** OFX line amount, currency, date and memo (a counterparty or the converter controls them; the memo selects the rule or kNN guess), ledger entries and `open` directives as loaded (the ledger's other writers), and the review file as handed back.

**No finding.** Nothing here needs a rebuild or a human decision on security grounds. The items under *Observed, not findings* are existing behaviour or limits the threat model already states.

## What I checked

I ran `tests/test_fx_gate.py` in a scratch environment: 263 passed. I also ran my own synthetic probes through `propose`, `review-file` and `decide`.

- **Approval of a leg in another currency.**
  - `decide` recomputes the gate on the saved postings with the live chart and the union of configured and staged currencies. It does not trust the stored result (`src/autobook/pipeline/review_parser.py:892`).
  - An excluded leg refuses the whole file (`src/autobook/pipeline/review_parser.py:919`), typed over or not. This holds for each part of a split, and when a leg of unknown currency stands beside it.
  - The result is compared with the one the review recorded, so a changed `open` cannot turn an old `a` into an approval.
- **Create beside an entry the user already booked.**
  - `match_held` refuses `a` whatever account is typed (`src/autobook/pipeline/review_parser.py:959`).
  - A row staged before the upgrade is covered through its queue reason (`src/autobook/pipeline/decide.py:111`).
- **An approval that stays in force wrongly.** An approved row that is left out loses its approval when the file saves other postings (`src/autobook/pipeline/decide.py:257`). The user is told by row ID.
- **Double booking through the pairing.** One approved row takes at most one held line (`src/autobook/pipeline/disposition.py:680`). In a probe with 100 approved rows and 200 held lines of one amount, 100 lines became "pending transfer" and 100 stayed `out_of_scope` and counted.
- **Forged review structure.**
  - The `FX gate:` comment is built from the chart's account names, the currency and fixed texts; no memo text goes into it.
  - A memo with a newline, a fake gate comment and a fake row produced no extra row or comment in the review. That probe's statement also had a payee name, which is what the review displayed, so it does not exercise a forged name. The diff does not change how names are rendered.
- **Unreadable stored result.** `load_fx_gate` raises on a malformed value and does not read it as "nothing held" (`src/autobook/staging.py:553`).
- **Resource use.** The repeated search and the line assignment are quadratic in lines of one amount, but small in practice.
  - 1,600 identical lines competing for one entry took 3.0 s.
  - 400 approved rows against 800 held lines took 1.0 s.
- **Privacy.** The new notices carry only counts and row IDs (`src/autobook/cli.py:514`, `src/autobook/cli.py:520`, `src/autobook/pipeline/decide.py:563`). I saw no memo, account, name or amount on standard error. The diff adds nothing to a model request.
- **Money and boundary.** Amounts stay integer cents or `Decimal`. `src/autobook/pipeline/fx_gate.py` does not import `beancount`.
- **Tests on the hostile path.** They cover typed-over accounts, split parts, a changed chart, removed sources, conversions booked by hand and stores from before the upgrade, not only the friendly case.

## Observed, not findings

- **Both sides of a transfer can still be approved by hand.** With B's `BACK +10.00` approved into A, `a` on A's `OVER -10.00`, listed as "pending transfer", is recorded (exit 0). I reproduced the same on the base without this patch, so the diff does not introduce it. With an account of unknown currency the row shows "destination currency unknown; pending transfer", and `a` is accepted too. The reason is shown to the user in both cases.
- **A row with several candidate entries can still be created beside them.** Two hand-written conversions that both fit give "ambiguous match", and `a` is accepted. The patch's threat-model text states this limit and names #299.
- **A ledger change after `decide` is not seen.** The gate at apply belongs to #38, as the threat model says.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm that same-currency counterpart protection belongs in this slice and that cross-currency counterpart screening, apply-time enforcement, and candidate confirmation can ship later — that determines when #128 is complete. `brief.md:40`, `docs/design/proposals/draft/0005-beancount-ledger.md:1251`
- [x] C3 Change — Decide whether to ship the stricter treatment of accounts whose `open` names no currency — an existing entry can lose its automatic match, and a saved account edit can stay pending while the next review shows the original proposal. `src/autobook/pipeline/disposition.py:311`, `src/autobook/pipeline/decide.py:617`, `brief.md:125`
- [x] C5 Causal adequacy — Keep a hand-booked FX line out of scope when an unrelated same-amount transfer is approved — the patched CLI labeled the exact conversion `pending transfer` and suppressed its “check before booking” count. `src/autobook/pipeline/disposition.py:828`, `src/autobook/pipeline/disposition.py:508`, `src/autobook/staging.py:1553`
- [x] T5 Judgment — Confirm the prior-art search covered all affected paths in merged history and closed or rejected work — the brief records five paths, and the available target has one synthetic commit and no remote. `brief.md:56`
- [x] Validation — fitness-to-purpose — Decide whether operators can work with an aggregate count until #299 — the review file gives them no row-level way to identify or confirm the excluded lines. `src/autobook/staging.py:1536`, `src/autobook/cli.py:510`, `brief.md:123`
- [x] **The brief says `decide` already does case 8's second bullet. On the target it does not, for the rows this slice queues.**
- [x] **Case 8's second bullet may create the dead end that Open question 3 calls pre-existing.**
- [x] **"No ambiguity flag" is the wrong test for "decided by a rule". It would queue rows that 0005 puts out of scope.**
- [x] **What happens to a "passed" leg is undefined, and the literal reading breaks case 12.**
- [x] **An `out_of_scope` row disappears without any message, and no criterion notices.**
- [x] **Case 7 is a second change, and the brief leaves its hard part open.**
- [x] **The criteria rest on behaviour of unbuilt prerequisites that the brief does not specify.**
- [x] C1 Spec — Confirm prior art in merged history and closed or rejected work for all affected paths — the brief records searches for five paths, and the local path query returned a single synthetic base commit with no closed-work evidence. `brief.md:56`
- [x] C3 Change — Decide whether #128 can ship with the same-currency counterpart hold now and with apply-time rechecks (#38), manual candidate confirmation (#299), and re-proposal of saved corrections deferred — those choices determine what users can finish from this review. `brief.md:121`, `docs/design/architecture/05-building-block-view.md:1661`
- [x] `src/autobook/pipeline/disposition.py:257`: **hand-booked transfers to an account whose `open` names no currency are no longer matched, in single-currency books too.** `held_back` drops a match for any held leg, "destination currency unknown" included.
- [x] C1 Spec — Confirm whether same-currency counterpart screening belongs in this slice and whether #128 can ship with the apply check, candidate confirmation, and reuse of saved edits still pending. These decisions govern which FX cases users can resolve at release. `brief.md:121`
- [x] C3 Change — Confirm prior art by affected path before accepting the change. The brief records searches for five paths, and the supplied one-commit checkout cannot substantiate merged or closed/rejected work across all 22 changed paths. `brief.md:56`
- [x] `src/autobook/pipeline/correlator.py:168`: **two hand-booked conversions still let `a` create a third booking.** The previous round's fix covers exactly one candidate.
- [x] `src/autobook/pipeline/review_parser.py:959`: **a held row the user skips can never be approved again, even after the entry is gone.** `match_held` is refreshed only by `propose`, which reads `pending` rows only.
- [x] `src/autobook/pipeline/disposition.py:547`: **the brief's impact statement is too narrow.** It says "Other rows in such books are not affected", meaning books of one currency with an account opened without one.
- [x] **Low** (closest fit: nothing is booked wrongly). `src/autobook/pipeline/disposition.py:434`, `src/autobook/staging.py:1519`, `src/autobook/cli.py:511`: **counterparty text can now take a bank line out of the review, and nothing says which line.**
- [x] C1 Spec — Confirm that #128 should block same-currency counterparts now and leave candidate confirmation and apply-time revalidation to #299 and #38. This determines what can ship as partial delivery of #128 (docs/design/proposals/draft/0005-beancount-ledger.md:1249, docs/design/proposals/draft/0005-beancount-ledger.md:1265, docs/design/proposals/draft/0005-beancount-ledger.md:1288).
- [x] T5 Judgment — Clear the remaining prior-art search coverage for the changed paths. The brief records path searches and I checked affected files against merged PRs, but the one-commit target and GitHub text searches leave an incomplete record of closed or rejected work by file (src/autobook/pipeline/disposition.py:220, src/autobook/pipeline/review_parser.py:886).
- [x] `src/autobook/pipeline/disposition.py:288`: **the brief's *Impact* section understates what changes in books with one currency.**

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
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (#299): with two hand-booked conversions that fit one line, `a` still approves another booking ("ambiguous match").
- Follow-up (#279): a held row marked `s` stays refused after its ledger entry is gone; add this case there.
- Follow-up (new issue): "FX gate: queue zero-amount lines into an account in another currency" (`fx_gate.py:129`).
- Follow-up (new issue): a hand-booked FX line shows "pending transfer", not `out_of_scope`, when an unrelated same-amount transfer is approved (`disposition.py:828`); accepted at sign-off.
- Follow-up (issue texts, before #128 closes): #38 must name the apply-time FX gate; #299 and #279 disagree on who offers `out_of_scope` rows for `m`. The PR says `Refs #128`.
