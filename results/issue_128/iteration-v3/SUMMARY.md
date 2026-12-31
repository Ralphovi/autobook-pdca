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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (161 of 1148 failed), green with it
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

Issue #128 adds an FX-leg gate to Autobook proposals, provisional ledger matches, and saved review decisions.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm that #128 should block same-currency counterparts now and leave candidate confirmation and apply-time revalidation to #299 and #38. This determines what can ship as partial delivery of #128 (docs/design/proposals/draft/0005-beancount-ledger.md:1249, docs/design/proposals/draft/0005-beancount-ledger.md:1265, docs/design/proposals/draft/0005-beancount-ledger.md:1288). |
| C2 Reproduction (red pre-fix) | PASS | With the changed tests on the pre-fix base, an EUR debit routed by a deciding rule to a GBP source produced `queue` where the test expected `out_of_scope`. The assertion failed inside the test (tests/test_fx_gate.py:242, .review-evidence/red.log:2134). |
| C3 Change | PASS | The in-place upgrade preserves ordinary single-currency proposals and review revisions. The compatibility test passed on both legs and the patched CLI accepted its pre-upgrade review (tests/test_fx_gate.py:1294). |
| C4 Verification (red→green) | PASS | The local bundle rerun went from 161 failures out of 1,148 tests to 1,148 passes. The frozen logs show all eight Nox sessions passed and the container collected 3,975 tests (.review-evidence/red.log:4993, .review-evidence/green.log:17, gate-logs/C4-ci.log:165, gate-logs/C4-testenv-collect.log:41). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Block duplicate-create approval for a saved review that already identified a conversion before upgrade. Patched `decide` exited 0 and approved an expense beside that conversion before the first patched `propose`, even after `review-file` upgraded the store (src/autobook/staging.py:955, src/autobook/pipeline/review_parser.py:958). |
| T1 Structure | PASS | The same net-movement rule governs proposal and saved decisions. The gate takes plain currency and posting facts, so the writer can reuse it without loading the classifier (src/autobook/pipeline/fx_gate.py:20, src/autobook/pipeline/fx_gate.py:113, src/autobook/pipeline/disposition.py:501, src/autobook/pipeline/review_parser.py:898). |
| T2 Shape | PASS | The threat model covers the new approval boundary, including refusal of a create beside a held candidate and the apply-time limit. I confirmed the changed threat-model path and reran the docs checks (.oss-scanner/threat_model.md:628, .oss-scanner/threat_model.md:736, gate-logs/T2-threat-model.log:10). |
| T3 Runtime | PASS | On reproposed rows, the CLI tests confirm that refusal is atomic and that skipping the held conversion lets an unrelated approval proceed. A changed live currency result can also leave only the affected row pending (tests/test_fx_gate.py:665, tests/test_fx_gate.py:903). |
| T4 Contribution | N/A | The contribution gate found the publish artifacts absent by design. The substantive audit reruns at publish (gate-logs/T4-contribution.log:10). |
| T5 Judgment | NEEDS-HUMAN | Clear the remaining prior-art search coverage for the changed paths. The brief records path searches and I checked affected files against merged PRs, but the one-commit target and GitHub text searches leave an incomplete record of closed or rejected work by file (src/autobook/pipeline/disposition.py:220, src/autobook/pipeline/review_parser.py:886). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether users can work safely with count-only notices for excluded lines and with edits that remain pending until the destination's `open` names its currency. These are changes to what users can see and approve (src/autobook/cli.py:510, src/autobook/pipeline/decide.py:598). |

### Evidence

- The upgrade probe created the staging database and saved review with the actual pre-fix CLI. The saved row was pending with the reason “the entry moves more than one currency.” Patched `decide` approved a new expense on schema 5 and did the same on schema 6 after `review-file` alone. After patched `propose`, it exited 5 and left the row pending. The existing upgrade test exercises the latter path (tests/test_fx_gate.py:1343). [Before reproposal](.review-evidence/probe-before.log) · [After review-file upgrade](.review-evidence/probe-review-only.log) · [After reproposal](.review-evidence/probe-after.log)
- The red run used an archive of the disposable target's base with the exact patched test files. The green run used the patched target. Local `nox -s docs typos`, collection, and the diff whitespace check passed. Docker socket access was unavailable locally. The frozen container log records successful collection, and the frozen Nox log records 3,963 tests passing and zero licence problems (gate-logs/C4-testenv-collect.log:41, gate-logs/C4-ci.log:135, gate-logs/C4-ci.log:146).
- I matched the changed disposition and correlation paths to prior PR file lists, and did the same for the review, staging, and rules paths. Closed issue searches returned related parser, rule, and staging work. The closed-unmerged filename searches returned no matches and cover PR text only. [Proposal integration](https://github.com/Ralphovi/autobook/pull/327) · [Match search](https://github.com/Ralphovi/autobook/pull/311) · [Saved review decisions](https://github.com/Ralphovi/autobook/pull/225) · [Rules precedence](https://github.com/Ralphovi/autobook/pull/202)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 128, FX-leg gate

I ran everything on scratch copies of `$PDCA_TARGET`, in my own venv (Python 3.14, beancount 3.2.3). The target was not changed.

**Verdict: the evidence holds, but the fix has one concrete failing case.**

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:607` (with `:680`, `src/autobook/pipeline/correlator.py:385` and `src/autobook/cli.py:514`): **a line that is already the other side of a transfer Autobook will book is hidden, and the user is told to book it by hand.**
  - Input: `Assets:Checking` has a -10.00 EUR line that a deciding rule books to the GBP source. `Assets:Savings` has a +10.00 EUR line that a rule books to `Assets:Checking`. Both are proposed in one run.
  - Result: the Savings row is `create` and reserves Checking's -1000 line. The Checking row is `out_of_scope`, and stderr says `1 bank line(s) Autobook cannot book; book them by hand`.
  - I followed that advice, ran `propose` again and marked the Savings row `a`. `decide` exits 0 and approves it. The -10.00 is then in the ledger once by hand and approved a second time.
  - The same happens where the Savings row was approved in an earlier run.
  - This is a regression. With the production change reverted and the destination's `open` naming GBP only, the Checking row is `queue`, "pending transfer", and is in the review.
  - Cause: a gated row is passed as `eligible=False`, so neither the pairing nor `_behind_approved` looks at whether another row reserves its line. The counterpart is only held when the *held* row's own postings name it.
  - Brief case 6 says B's matching line is queued "counterpart not bookable", not created. The tests cover only held rows whose own postings name B (`tests/test_fx_gate.py:527`, `:548`).
  - Either queue the create that reserves a held row's line, or keep the reserved row out of `out_of_scope` and out of the "book by hand" count. Add a test for the pending and the approved case.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/fx_gate.py:139`: **no test covers the "worst leg" of a row with mixed results.** This is the rule that stops an FX leg from being approved.
  - I changed `any(...)` to "all legs are excluded". The suite stayed green (3941 passed; `tests/test_import_boundary.py` left out, because it does not import in my environment).
  - Under that mutant, a guessed split with one part to the GBP source and the rest to an account whose `open` names no currency is queued as "destination currency unknown", and `a` on it exits 0. The real code correctly exits 5.
  - `test_every_part_has_its_own_result` (`tests/test_fx_gate.py:456`) uses two *unknown* legs, so it cannot tell the two apart. Add a split with one FX leg and one unknown leg, for a deciding rule and for a guess with `a`.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/decide.py:148`: **no test covers `decide` using the currencies staging holds.**
  - I replaced `store.held_currencies()` with an empty mapping. The same suite stayed green (3941 passed).
  - Under that mutant, typing an EUR row over to a source that is configured EUR only, but has an admitted GBP statement, exits 0 and approves it. The real code exits 5.
  - The existing test of that union (`tests/test_fx_gate.py:417`) stops at `propose`. Extend it to a typed-over account in `decide`.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/fx_gate.py:89`: **no test shows that a liability account is ever held.**
  - I removed `"liabilities"` from the root check. The same suite stayed green (3941 passed).
  - The only liability in the tests is `Liabilities:Card`, whose `open` names EUR (`tests/test_fx_gate.py:62`), so it passes the gate either way. Brief case 3 names liabilities explicitly. Add a GBP-only card, and one with no currency.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:288`: **the brief's *Impact* section understates what changes in books with one currency.**
  - It says only rows *a rule books* into an account without a currency are affected, and "Other rows in such books are not affected".
  - In fact, a line the user already booked by hand into such an account (a cash account opened without a currency) also loses its automatic match. Without the change it is `match_existing`. With it, the row is `queue`, "an entry already in the ledger needs your confirmation".
  - `decide` then refuses `a` on it, and nothing can confirm the entry until #299. The user can only mark it `s`, leave it at `?`, or add the currency to the `open` directive.
  - The code follows brief case 7, so this is not a builder defect. Please decide whether to ship it before #299, and correct the impact text in the PR.

## Tried and could not refute

- **Red to green.** `tests/test_fx_gate.py` has 108 passed with the fix. With the production files reverted, 99 fail and 9 pass, all inside test bodies with no collection errors. The tests drive `cli.main` and read staging with SQL, so they exercise the production path.
- **Gate evidence.** `gate-logs/C4-verify.log` and `gate-logs/C4-ci.log` agree with `check-gates.json`.
- **A conversion booked by hand.** `a` is refused when one such entry fits the line, also when two lines wait for the same entry. With two such entries the row is "ambiguous match" and `a` is accepted. The brief limits the refusal to exactly one candidate, so I do not count that against the patch.
- **An older review after the `open` directive changed.** Without a new `propose`, the row is left out and the rest of the file is recorded. After a new `propose`, the file is refused with exit 3.
- **A source removed from the configuration**, with its account also closed in the ledger or missing from it. `propose` exits 0 and the rows keep a sensible state.
- **Other mutants.** I tried 26 plus a control. Those not reported above were caught, make no difference to behaviour, or are minor.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: OFX memo text (it picks the rule or kNN neighbour, so the destination the gate judges), OFX line amounts, dates and currencies, ledger entries and `open` directives saved by other writers, and the review file as handed back.

**No Critical, High or Medium finding. One Low note, and nothing that needs the human.**

## Findings

- **Low** (my judgment: the threat model's scale does not list resource exhaustion) — `src/autobook/pipeline/disposition.py:560`: **many equal-amount lines make `propose` slow.**
  - *Input and who controls it:* the number of lines with one amount. A counterparty can raise it by sending many tiny payments. The user must also have one free entry in the ledger that fits them, and the gate must hold either that entry or the lines' own destination.
  - *What goes wrong:* each round lets one line take the entry, drops it, and searches **every** remaining line again. With `k` such lines there are `k + 1` full searches, inside the store transaction. `out_of_scope` rows stay pending, so the cost returns on every later run while the entry still fits them.
  - *What shows it:* I ran the real `match_existing` in a copy of the loop, with synthetic stand-ins for the contract objects. I did not run it through the CLI.

    | Equal-amount lines | Other lines | One search | The loop |
    |---|---|---|---|
    | 20 | 2000 | 0.16 s | 3.4 s |
    | 200 | 2000 | 0.19 s | 35 s |

  - *Effect:* a delay only. The loop always ends, because every round drops at least one row, and no booking is wrong.
  - *Possible fix:* in later rounds, search again only the lines that share account, currency and amount with a dropped one. I have not tagged this for a rebuild, since ordinary statements stay far below these numbers.

## What I checked, with no finding

- **Approving a held posting.** `_gate` (`src/autobook/pipeline/review_parser.py:886`) runs on every create marked `a` that is not `applied`, over split parts too, summed per account. An excluded leg refuses the whole file. A typed account of unknown currency that the review did not show gets no approval. The refusal compares against the live chart and staging's currencies, not against text in the file.
- **Creating beside an entry that waits for the user.** `match_held` is read from staging, not from the review (`review_parser.py:959`), so an older review cannot get past it. This covers conversions the search itself queues. A row with several candidates can still be created beside them; the patch states that limit (#299) and did not introduce it.
- **Stale reviews.** A changed gate result raises the revision (`src/autobook/staging.py:1359`). The one exception is `match_held` on a row the gate never saw, and `decide` still refuses that row.
- **Memo text steering the gate.** A memo can only select among the user's own rules and accounts. A destination discarded for its currency is used as evidence for the gate and is not staged as `proposed_account` (`src/autobook/pipeline/rules.py:806`). An ambiguity flag still turns a memo-pattern rule into a guess.
- **Forged review rows.** The new comments are fixed text, or account, currency and result passed through the existing escaping. No memo reaches them. `may_premark` refuses any row with a held leg (`src/autobook/pipeline/review_file.py:321`).
- **Out-of-scope rows.** They reserve nothing, are left out of the review and of `status_counts`, and are reported on standard error rather than silently queued.
- **Privacy.** The new `propose` notes hold counts only (`src/autobook/cli.py:514`), and the `decide` notices hold a row ID and fixed text. Nothing new reaches a model backend.
- **Money.** The gate sums integer cents or `Decimal`; no float.
- **Tests.** `tests/test_fx_gate.py` covers the unfriendly paths: typed-over accounts, split parts, a ledger changed after the review, hand-booked conversions, removed sources and flagged memos. Its data is invented.

## Limits of this review

I read the code and ran only the timing above. The full suite was not run here, because `beancount` is not installed in this sandbox. For test results I relied on the frozen logs: `gate-logs/C4-ci.log` (3963 passed) and `gate-logs/C4-verify.log` (1148 passed with the fix, 161 failed without it).

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm that #128 should block same-currency counterparts now and leave candidate confirmation and apply-time revalidation to #299 and #38. This determines what can ship as partial delivery of #128 (docs/design/proposals/draft/0005-beancount-ledger.md:1249, docs/design/proposals/draft/0005-beancount-ledger.md:1265, docs/design/proposals/draft/0005-beancount-ledger.md:1288).
- [ ] C5 Causal adequacy — Block duplicate-create approval for a saved review that already identified a conversion before upgrade. Patched `decide` exited 0 and approved an expense beside that conversion before the first patched `propose`, even after `review-file` upgraded the store (src/autobook/staging.py:955, src/autobook/pipeline/review_parser.py:958).
- [ ] T5 Judgment — Clear the remaining prior-art search coverage for the changed paths. The brief records path searches and I checked affected files against merged PRs, but the one-commit target and GitHub text searches leave an incomplete record of closed or rejected work by file (src/autobook/pipeline/disposition.py:220, src/autobook/pipeline/review_parser.py:886).
- [ ] Validation — fitness-to-purpose — Decide whether users can work safely with count-only notices for excluded lines and with edits that remain pending until the destination's `open` names its currency. These are changes to what users can see and approve (src/autobook/cli.py:510, src/autobook/pipeline/decide.py:598).
- [ ] `src/autobook/pipeline/disposition.py:607` (with `:680`, `src/autobook/pipeline/correlator.py:385` and `src/autobook/cli.py:514`): **a line that is already the other side of a transfer Autobook will book is hidden, and the user is told to book it by hand.**
- [ ] `src/autobook/pipeline/fx_gate.py:139`: **no test covers the "worst leg" of a row with mixed results.** This is the rule that stops an FX leg from being approved.
- [ ] `src/autobook/pipeline/decide.py:148`: **no test covers `decide` using the currencies staging holds.**
- [ ] `src/autobook/pipeline/fx_gate.py:89`: **no test shows that a liability account is ever held.**
- [ ] `src/autobook/pipeline/disposition.py:288`: **the brief's *Impact* section understates what changes in books with one currency.**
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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Block duplicate-create approval for a saved review that already identified a conversion before upgrade. Patched `decide` exited 0 and approved an expense beside that conversion before the first patched `propose`, even after `review-file` upgraded the store (src/autobook/staging.py:955, src/autobook/pipeline/review_parser.py:958).; `src/autobook/pipeline/disposition.py:607` (with `:680`, `src/autobook/pipeline/correlator.py:385` and `src/autobook/cli.py:514`): **a line that is already the other side of a transfer Autobook will book is hidden, and the user is told to book it by hand.**; `src/autobook/pipeline/fx_gate.py:139`: **no test covers the "worst leg" of a row with mixed results.** This is the rule that stops an FX leg from being approved.; `src/autobook/pipeline/decide.py:148`: **no test covers `decide` using the currencies staging holds.**; `src/autobook/pipeline/fx_gate.py:89`: **no test shows that a liability account is ever held.**. Deferred, not addressed here: 10 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
