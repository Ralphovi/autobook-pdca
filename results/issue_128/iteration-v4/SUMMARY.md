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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (264 of 1503 failed), green with it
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

Issue #128 adds an FX-leg gate to proposal, provisional matching, and saved review decisions so Autobook can withhold unsupported currency movements before approval.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm that #128 can ship as a partial delivery and that only cross-currency counterpart screening is deferred. This determines when users get candidate confirmation (#299), apply-time protection (#38), and screening of the other currency's side (`brief.md:41`, `brief.md:119`, `docs/design/proposals/draft/0005-beancount-ledger.md:1251`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the deciding GBP-destination rule queued an EUR line that should have been out of scope. The FX module produced 161 failures and 9 passes, including a passing one-currency compatibility control (`tests/test_fx_gate.py:275`, `tests/test_fx_gate.py:1826`, `review-red.log:4714`). |
| C3 Change | PASS | The patch covers both proposal and saved approval, so an account typed into a review is checked against the live chart before an approval can be recorded (`src/autobook/pipeline/disposition.py:437`, `src/autobook/pipeline/review_parser.py:958`). |
| C4 Verification (red→green) | PASS | The identical focused module passed all 170 tests after restoring the stash. The frozen bundle independently records 264 failed before the production change and all 1,503 passed after it (`review-fx.log:11`, `gate-logs/C4-verify.log:32`, `gate-logs/C4-verify.log:8368`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Keep a distinct equal-amount FX debit out of scope when an approved transfer already has its own counterpart — the current repeat run drops the FX debit from the manual-booking count, lists it as pending transfer, and accepts a typed-over create (`src/autobook/pipeline/disposition.py:622`, `src/autobook/pipeline/disposition.py:463`, `src/autobook/pipeline/review_parser.py:958`, `review-probe.log:36`). |
| T1 Structure | PASS | Net movement uses exact amounts, and proposal and approval share the same currency decision across the ledger boundary (`src/autobook/pipeline/fx_gate.py:113`, `src/autobook/pipeline/disposition.py:512`, `src/autobook/pipeline/review_parser.py:904`). |
| T2 Shape | PASS | Staging records per-leg evidence with an additive upgrade, and the threat model documents the approval and double-booking boundary for the affected paths (`src/autobook/staging.py:742`, `.oss-scanner/threat_model.md:631`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The one-currency upgrade preserved staged revisions and accepted the old review, and a fresh `decide` import loaded neither the classifier stack nor the ledger library (`tests/test_fx_gate.py:1826`, `src/autobook/pipeline/decide.py:52`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm prior art by affected path in merged and closed or rejected work, including the pairing paths. The brief records searches for five paths, and the supplied checkout has a single synthetic base commit with no history to corroborate that search (`brief.md:56`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether users can work from count-only FX notices until #299 and whether an unknown-currency edit may require changing the ledger's `open` directive and entering the edit again. These choices determine whether a user can resolve held rows from the review they receive (`src/autobook/cli.py:510`, `src/autobook/pipeline/decide.py:603`, `brief.md:123`, `brief.md:125`). |

### Reproduced approval gap

I staged two EUR 10 debits on A. One had a deciding rule into a GBP account and the other had a reciprocal rule into B. B had one EUR 10 credit that proposed A. Initially the FX debit was out of scope and counted on stderr, while B was create-eligible and its actual counterpart waited. I approved B and reran `propose`. The FX debit now appeared as `?` with `pending transfer`, and stderr was empty. Marking it `a` with an expense destination exited 0 and left both rows approved in staging. `_taken` treats every equal-amount row in the window as covered by the same reservation. Extend the existing two-debit test through the approval and repeat run to cover this transition (`tests/test_fx_gate.py:815`, `src/autobook/pipeline/disposition.py:622`, `src/autobook/pipeline/correlator.py:506`, `review-probe.log:36`).

### Verification details

- The disposable target matched the provided patch. I restored it after the red run and checked the reverse patch and diff whitespace. The local pre-fix and post-fix FX runs used Python 3.13 with cached runtime dependencies. The post-fix CLI tests also exercised the saved-review refusal and recovery after an `open` directive gained a currency (`tests/test_fx_gate.py:1073`, `tests/test_fx_gate.py:1236`).
- Local pytest collection found 4,077 tests, matching the frozen container run. The review sandbox cannot access the Docker socket. The frozen log shows the book image build and collection completing (`review-collect.log:4081`, `gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).
- The local `nox -s gate` rerun passed format, lint, types, licences, spelling, and docs. Pytest passed 3,947 tests. All 118 failures or errors came from Paperless tests whose loopback sockets were denied by this sandbox. The frozen gate ran the full selected suite and recorded 4,065 passes (`review-nox-retry.log:160`, `review-nox-retry.log:4496`, `review-nox-retry.log:4527`, `gate-logs/C4-ci.log:135`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 128, FX-leg gate

**Evidence: could not refute it.** I re-ran the proof in a private copy of `$PDCA_TARGET`. With the
patch the full suite gives 4065 passed and 15 skipped (paperless). With only `src/` reverted,
`tests/test_fx_gate.py` gives 161 failed and 9 passed. The tests drive `cli.main` and read staging
with SQL, so they exercise the production path. The findings below are cases the tests do not cover.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:622` (used at `:463`, `:483`, `:659`): **one approved transfer marks every held line of the same amount as already booked, so a real FX line is reported as a "pending transfer" and the user is never told to book it.** `_taken` returns every pending line that fits an approved row's reservation. It does not check that one approval books only one line, or that another line is the real other side. All of these were reproduced through `propose`, `review-file` and `decide`:
  - **Two lines of A, both -10.00 and both ruled to G; B's +10.00 line approved into A.** Before the approval, `propose` says "2 bank line(s) Autobook cannot book". After it, both rows are `queue` / "pending transfer" and `propose` prints no note. The approval books only one of them.
  - **OVER -10.00 ruled to G, SAVE -10.00 ruled to B, and B's BACK +10.00 approved into A.** SAVE is the evident other side. OVER still moves from `out_of_scope` to "pending transfer", and the note disappears. If SAVE's row is approved instead, OVER correctly stays `out_of_scope`, so the result depends on which side the user approved.
  - **The same, with OVER as a split into G (1.00) and B (9.00), and a B line of +9.00 ruled to an expense.** After BACK is approved, the 9.00 line goes from "counterpart not bookable" to `create`, because `:659` removes OVER from the pairing. That line is OVER's other side, so criterion 6 is broken.
  - This breaks criteria 1 and 11b and the rubric's "Out-of-scope rows: silently queued". It lasts while the row is `approved`, and nothing applies rows before #38. `tests/test_fx_gate.py:867` and `:955` cover only one held line per approval. Suggested fix: do not treat a held line as taken where more lines fit than the approval books, or where another line's own postings lead back to the approved row. Add the three cases above as tests.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/rules.py:806`: **whether a split with a part into G is held depends on G's `open` directive when another part cannot be used.** `discarded` is set only if some part is `currency-not-allowed`. Take a rule that splits between G and an account that is not open (a typo):
  - G's `open` allows GBP only: the row is `out_of_scope`, the FX leg is stored, and B's matching line is "counterpart not bookable".
  - G's `open` names no currency: the row is not held and `fx_gate` is `[]`, which says that the gate ran and held nothing. B's matching line becomes `create`.
  - Criterion 1 says the result holds "whether G's `open` allows GBP only or names no currency", and criterion 5 says one part decides the whole row. In the first case the user is also never told that the rule names an account that is not open, since the row is in no review. Low severity: it needs a broken rule.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_parser.py:916`, `:925`: **behaviour the brief asks for has no test.** Each change below left the whole suite green (`tests/test_skeleton.py` was not run):
  - `found != shown` changed to `not found <= shown`. The brief says a row whose result **differs** from the one shown is left out. The code does this today when a held leg goes away (LOOSE shown as unknown, its `open` then changed to EUR), but only a leg that appears or changes is tested.
  - `not found <= shown` changed to `typed_over and found != shown`. An edit that removes one of two shown legs would then wrongly stay `pending`.
  - `src/autobook/pipeline/rules.py:806`, `"currency-not-allowed" in problems` changed to `problem == "currency-not-allowed"`. A split whose first unusable part fails for another reason would then not be gated.
  - `src/autobook/pipeline/correlator.py:175` and `:180`, returning no candidate with the duplicate-ID or unverified reason. Such a row would then lose `match_held`, and `a` could create beside the entry.
  - `src/autobook/pipeline/decide.py:92`, `left_out` removed from `_RECORDS_NOTHING`.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:286`: **entries the user already booked into an account whose `open` names no currency are no longer matched.** Example: a cash withdrawal booked by hand into such a cash account. On the base the bank line is matched automatically. Now it is queued, `a` exits 5 whatever the account, and only `s` or `?` is accepted until #299. This follows from criterion 7, but the brief's *Impact & compatibility* names only rule-booked and typed-over rows. The way out, adding the currency to the `open`, is told only to a user who types over an account, not here. Decide whether this is acceptable before #299, and whether the PR and the review comment should say it.

- Known limit, not a new finding: with **two** conversions of the user's own that both fit the line, a "possible FX leg; ambiguous match" row typed over to an expense and marked `a` is approved (exit 0) beside them (`src/autobook/pipeline/correlator.py:169`, `src/autobook/pipeline/review_parser.py:959`). The brief bars `a` only for exactly one candidate, and the tests leave this to #299.

**The verdict.** `C4-verify` ("264 of 1503 failed") proves that the new behaviour is missing on the base. It does not prove that criteria 1, 6 and 11b hold once an approved row is present; the first finding is a counterexample.

**Tried and could not refute:**
- the search repeated after a match is dropped, including which rows may take a freed entry;
- offsetting legs, and the worst leg of a mixed row;
- a removed source, also with its `open` gone from the ledger;
- a line of M after M left the configuration (it stays `queue`);
- typing over an approved row again (unknown currency returns it to `pending`, a known one approves it);
- an approval after the ledger's `open` changed, in both directions;
- a rule into a closed account.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable or wrong-by-accident inputs this diff touches:** OFX amounts, currencies and memo text (they choose the rule and so the gate result), the ledger's `open` directives and entries (other writers), the review file as handed back, and older staging stores.

One finding.

- NEEDS-HUMAN [impl] — **Critical by outcome (an entry in an account other than the one last approved), but latent: the writer is not built, and it needs a second edit plus a ledger change.** `src/autobook/pipeline/decide.py:246` (with `src/autobook/pipeline/decide.py:414`, `src/autobook/pipeline/decide.py:555` and `src/autobook/pipeline/review_parser.py:916`): **a replaced approval stays in force when the gate leaves the row out.**
  - Input and who controls it: the saved review file (the user), and the `open` directive of a non-source account (any other writer of the ledger).
  - What goes wrong: "typed over" is judged against the *proposal*, not against the approval staging already holds. If the user approved a typed account and then changes the row back to the proposed one, the row counts as not typed over. If the gate's result has changed meanwhile, the outcome is `left_out`, which records nothing. The old approval stands, although the file now names another account. The row is then `approved` for a destination the user has replaced.
  - The notice does not reveal it. It says "still approved", but not that the approval is for a different account than the file shows. `decide` exits 0.
  - Shown by running it (synthetic, on the `Books` world of `tests/test_fx_gate.py`):
    1. A rule proposes `Assets:Euro` (`open` names EUR) for `OVER ONE`, -10.00 EUR.
    2. Save `a` with `Expenses:Food` typed over. The row is `approved` for `Expenses:Food`.
    3. Change the `open` of `Assets:Euro` to GBP, or to name no currency.
    4. In the same review, save `a` with `Assets:Euro` again. Result: exit 0, `approved_account` is still `Expenses:Food`.
    5. Control, without step 3: the same save records `Assets:Euro`.
  - Suggested fix: where an `approved` row is left out and the saved postings differ from the approved ones, withdraw the approval (`pending`) and say so. Keep today's behaviour where they are the same.
  - The test gap: `tests/test_fx_gate.py:1372` covers only an approval of the proposed account itself, so the replaced approval is not tested.

**Checked, no finding**

- **Approving an excluded leg.** An unchanged "possible FX leg", an account typed over, a typed split part and a split the user writes all reach `_gate` before an approval is recorded (`src/autobook/pipeline/review_parser.py:957`). The results shown are compared per account and currency, so a warning for one account does not cover another.
- **Creating beside an entry already in the ledger.** `match_held` refuses `a` whatever account is typed. A store staged before the upgrade is covered through the search's queue reason (`src/autobook/pipeline/decide.py:110`). Several candidates, and the gate at apply, are recorded limits (#299, #38), so I do not raise them.
- **Stale reviews.** A changed gate result raises the revision. The one exception, the first `match_held` after an upgrade, is safe because `decide` reads it from the row, not from the review.
- **Hidden lines.** `out_of_scope` rows are left out of the queue and of `status_counts`, and are reported as a count on standard error.
- **Memo text in the review file.** The new comments hold accounts, currencies and fixed texts, passed through the existing escaping. A memo with encoded newlines, a fake gate comment and a fake row added no line to the review.
- **Privacy.** The new notices carry only counts, row IDs and fixed text. No memo, account or amount reaches standard error, and nothing new reaches a model backend.
- **Money.** The gate adds up integer cents or `Decimal`; I found no float.
- **Resource use.** The repeated search grows quadratically when many lines of one amount compete for one entry: 800 such lines on one day took 0.85 s. That is not out of proportion.
- **SQL.** The one interpolated query (`Store.proposals` in `src/autobook/staging.py`) inserts one of two constants, never input.

I ran `tests/test_fx_gate.py` against the target: 170 passed.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm that #128 can ship as a partial delivery and that only cross-currency counterpart screening is deferred. This determines when users get candidate confirmation (#299), apply-time protection (#38), and screening of the other currency's side (`brief.md:41`, `brief.md:119`, `docs/design/proposals/draft/0005-beancount-ledger.md:1251`).
- [ ] C5 Causal adequacy — Keep a distinct equal-amount FX debit out of scope when an approved transfer already has its own counterpart — the current repeat run drops the FX debit from the manual-booking count, lists it as pending transfer, and accepts a typed-over create (`src/autobook/pipeline/disposition.py:622`, `src/autobook/pipeline/disposition.py:463`, `src/autobook/pipeline/review_parser.py:958`, `review-probe.log:36`).
- [ ] T5 Judgment — Confirm prior art by affected path in merged and closed or rejected work, including the pairing paths. The brief records searches for five paths, and the supplied checkout has a single synthetic base commit with no history to corroborate that search (`brief.md:56`).
- [ ] Validation — fitness-to-purpose — Decide whether users can work from count-only FX notices until #299 and whether an unknown-currency edit may require changing the ledger's `open` directive and entering the edit again. These choices determine whether a user can resolve held rows from the review they receive (`src/autobook/cli.py:510`, `src/autobook/pipeline/decide.py:603`, `brief.md:123`, `brief.md:125`).
- [ ] `src/autobook/pipeline/disposition.py:622` (used at `:463`, `:483`, `:659`): **one approved transfer marks every held line of the same amount as already booked, so a real FX line is reported as a "pending transfer" and the user is never told to book it.** `_taken` returns every pending line that fits an approved row's reservation. It does not check that one approval books only one line, or that another line is the real other side. All of these were reproduced through `propose`, `review-file` and `decide`:
- [ ] `src/autobook/pipeline/rules.py:806`: **whether a split with a part into G is held depends on G's `open` directive when another part cannot be used.** `discarded` is set only if some part is `currency-not-allowed`. Take a rule that splits between G and an account that is not open (a typo):
- [ ] `src/autobook/pipeline/review_parser.py:916`, `:925`: **behaviour the brief asks for has no test.** Each change below left the whole suite green (`tests/test_skeleton.py` was not run):
- [ ] `src/autobook/pipeline/disposition.py:286`: **entries the user already booked into an account whose `open` names no currency are no longer matched.** Example: a cash withdrawal booked by hand into such a cash account. On the base the bank line is matched automatically. Now it is queued, `a` exits 5 whatever the account, and only `s` or `?` is accepted until #299. This follows from criterion 7, but the brief's *Impact & compatibility* names only rule-booked and typed-over rows. The way out, adding the currency to the `open`, is told only to a user who types over an account, not here. Decide whether this is acceptable before #299, and whether the PR and the review comment should say it.
- [ ] **Critical by outcome (an entry in an account other than the one last approved), but latent: the writer is not built, and it needs a second edit plus a ledger change.** `src/autobook/pipeline/decide.py:246` (with `src/autobook/pipeline/decide.py:414`, `src/autobook/pipeline/decide.py:555` and `src/autobook/pipeline/review_parser.py:916`): **a replaced approval stays in force when the gate leaves the row out.**
- [ ] **The brief says `decide` already does case 8's second bullet. On the target it does not, for the rows this slice queues.**
- [ ] **Case 8's second bullet may create the dead end that Open question 3 calls pre-existing.**
- [ ] **"No ambiguity flag" is the wrong test for "decided by a rule". It would queue rows that 0005 puts out of scope.**
- [ ] **What happens to a "passed" leg is undefined, and the literal reading breaks case 12.**
- [ ] **An `out_of_scope` row disappears without any message, and no criterion notices.**
- [ ] **Case 7 is a second change, and the brief leaves its hard part open.**
- [ ] **The criteria rest on behaviour of unbuilt prerequisites that the brief does not specify.**
- [ ] C1 Spec — Confirm prior art in merged history and closed or rejected work for all affected paths — the brief records searches for five paths, and the local path query returned a single synthetic base commit with no closed-work evidence. `brief.md:56`
- [ ] C3 Change — Decide whether #128 can ship with the same-currency counterpart hold now and with apply-time rechecks (#38), manual candidate confirmation (#299), and re-proposal of saved corrections deferred — those choices determine what users can finish from this review. `brief.md:121`, `docs/design/architecture/05-building-block-view.md:1661`
- [ ] `src/autobook/pipeline/disposition.py:257`: **hand-booked transfers to an account whose `open` names no currency are no longer matched, in single-currency books too.** `held_back` drops a match for any held leg, "destination currency unknown" included.
- [ ] C1 Spec — Confirm whether same-currency counterpart screening belongs in this slice and whether #128 can ship with the apply check, candidate confirmation, and reuse of saved edits still pending. These decisions govern which FX cases users can resolve at release. `brief.md:121`
- [ ] C3 Change — Confirm prior art by affected path before accepting the change. The brief records searches for five paths, and the supplied one-commit checkout cannot substantiate merged or closed/rejected work across all 22 changed paths. `brief.md:56`
- [ ] `src/autobook/pipeline/correlator.py:168`: **two hand-booked conversions still let `a` create a third booking.** The previous round's fix covers exactly one candidate.
- [ ] `src/autobook/pipeline/review_parser.py:959`: **a held row the user skips can never be approved again, even after the entry is gone.** `match_held` is refreshed only by `propose`, which reads `pending` rows only.
- [ ] `src/autobook/pipeline/disposition.py:547`: **the brief's impact statement is too narrow.** It says "Other rows in such books are not affected", meaning books of one currency with an account opened without one.
- [ ] **Low** (closest fit: nothing is booked wrongly). `src/autobook/pipeline/disposition.py:434`, `src/autobook/staging.py:1519`, `src/autobook/cli.py:511`: **counterparty text can now take a bank line out of the review, and nothing says which line.**
- [ ] C1 Spec — Confirm that #128 should block same-currency counterparts now and leave candidate confirmation and apply-time revalidation to #299 and #38. This determines what can ship as partial delivery of #128 (docs/design/proposals/draft/0005-beancount-ledger.md:1249, docs/design/proposals/draft/0005-beancount-ledger.md:1265, docs/design/proposals/draft/0005-beancount-ledger.md:1288).
- [ ] T5 Judgment — Clear the remaining prior-art search coverage for the changed paths. The brief records path searches and I checked affected files against merged PRs, but the one-commit target and GitHub text searches leave an incomplete record of closed or rejected work by file (src/autobook/pipeline/disposition.py:220, src/autobook/pipeline/review_parser.py:886).
- [ ] `src/autobook/pipeline/disposition.py:288`: **the brief's *Impact* section understates what changes in books with one currency.**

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
- Iteration delta (if iterating): Keep the design and build on iteration 4's patch. Fix these local defects; each needs a test that fails on iteration 4's source. 1. One approved transfer marks every held line of the same amount as already booked (`_taken`, src/autobook/pipeline/disposition.py:622, used at :463, :483, :659). One approval books one line only. A distinct FX line must stay `out_of_scope` and in the "book by hand" count, must not become "pending transfer", and must not become approvable that way. The result must not depend on which side the user approved. Cover, through propose / review-file / decide and a repeat propose: - two -10.00 lines of A both ruled to G, with B's +10.00 line approved into A; - OVER -10.00 ruled to G and SAVE -10.00 ruled to B, with B's BACK +10.00 approved into A: SAVE is the other side, OVER stays `out_of_scope`; - the same with OVER as a split into G (1.00) and B (9.00), and a B line of +9.00 ruled to an expense: it stays "counterpart not bookable", never `create`. Keep iteration 4's correct case: a single held line that the approved row really books is not reported as one to book by hand. 2. A replaced approval stays in force when the gate leaves the row out (src/autobook/pipeline/decide.py:246, :414, :555; src/autobook/pipeline/review_parser.py:916). "Typed over" is judged against the proposal, not the approval staging holds. Where an `approved` row is left out and the saved postings differ from the approved ones, withdraw the approval (`pending`) and say so on standard error. Keep today's behaviour where they are the same. Repro: Assets:Euro proposed; approve with Expenses:Food typed over; change the `open` of Assets:Euro to GBP or to no currency; save `a` with Assets:Euro again. Today decide exits 0 and Expenses:Food stays approved. 3. A split with a part into G must be held whatever G's `open` says when another part is unusable, e.g. an account that is not open (src/autobook/pipeline/rules.py:806). Today it escapes the gate when G's `open` names no currency, and `fx_gate` is stored as `[]`. 4. Add tests for the five untested behaviours; each named mutant must fail: - review_parser.py:916, `found != shown` -> `not found <= shown` (a held leg that goes away); - review_parser.py:925, `not found <= shown` -> `typed_over and found != shown` (an edit that removes one of two shown legs); - rules.py:806, `"currency-not-allowed" in problems` -> `problem == "currency-not-allowed"`; - correlator.py:175 and :180, returning no candidate with the duplicate-ID or unverified reason; - decide.py:92, `left_out` removed from `_RECORDS_NOTHING`. Not decided at this sign-off, still open for the human: the lost automatic match for entries booked into an account whose `open` names no currency; the count-only notice until #299; partial delivery across #38, #299 and #317. Do not change behaviour for these in this round.
- By / date: Eduard Ralph / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
