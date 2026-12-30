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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (141 of 1127 failed), green with it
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

Review of #128, which adds an FX-leg gate to proposal, provisional matching, and saved review decisions so Autobook can hold transfers it cannot safely book from one statement.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm whether same-currency counterpart screening belongs in this slice and whether #128 can ship with the apply check, candidate confirmation, and reuse of saved edits still pending. These decisions govern which FX cases users can resolve at release. `brief.md:121` |
| C2 Reproduction (red pre-fix) | PASS | The pre-fix CLI queued a trusted EUR-to-GBP rule and refused the whole saved file after a currency change. The tests expected exclusion and acceptance of the unaffected row, respectively. `tests/test_fx_gate.py:244`, `tests/test_fx_gate.py:794` |
| C3 Change | NEEDS-HUMAN | Confirm prior art by affected path before accepting the change. The brief records searches for five paths, and the supplied one-commit checkout cannot substantiate merged or closed/rejected work across all 22 changed paths. `brief.md:56` |
| C4 Verification (red→green) | PASS | The independent replay had 141 failures in 1,127 tests before the fix and all 1,127 passed with it. Frozen logs also show the full nox gate and container collection passing. `gate-logs/C4-verify.log:4469`, `gate-logs/C4-ci.log:164`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the repeat check safe when a source is removed from configuration. The CLI told me to book an already recorded conversion again, and a corrected rule left an excluded row invisible. `src/autobook/pipeline/disposition.py:277`, `src/autobook/pipeline/disposition.py:475`, `src/autobook/cli.py:514` |
| T1 Structure | PASS | Proposal and saved review share a pure, exact net-movement check. The import-boundary tests passed, and the patch adds no capability probe or runtime guard for an assumed capability. `src/autobook/pipeline/fx_gate.py:113`, `src/autobook/pipeline/review_parser.py:899`, `tests/test_import_boundary.py:46` |
| T2 Shape | PASS | The diff updates the threat model for staged and saved decisions. The new proposal notice reports counts without account or transaction details, and the saved review carries the per-leg evidence. `.oss-scanner/threat_model.md:628`, `.oss-scanner/threat_model.md:732`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | CLI tests confirmed that a prohibited edit leaves staging intact, a changed gate result leaves the affected row alone while recording the rest, and a single-currency store upgrade accepts a review written before the upgrade. `tests/test_fx_gate.py:168`, `tests/test_fx_gate.py:794`, `tests/test_fx_gate.py:1036` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive audit reruns at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Cover a guessed FX destination and an exact conversion candidate on the same row. The CLI recorded the search reason in place of the specified “possible FX leg” reason, so the queue reason no longer explains that the proposed destination itself is unsafe. `src/autobook/pipeline/disposition.py:346`, `src/autobook/pipeline/disposition.py:448`, `tests/test_fx_gate.py:646` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether users can work with count-only visibility for excluded lines and with an unknown-currency edit kept pending until the ledger declares the currency. This changes which bookings can be reviewed and approved, including in otherwise one-currency books. `brief.md:119`, `brief.md:125` |

### CLI checks beyond the bundled tests

- I staged a EUR debit of B excluded by a trusted rule into G, removed B from configuration, entered the exact EUR-to-GBP conversion in Beancount, and reran `propose`. It exited 0 with `match_held` unset and instructed me to “book them by hand.” In a separate run, changing the rule to an expense after removing B left the debit excluded and `review-file` reported “no pending rows.” The bundled tests exercise rule correction, removed sources, and the warning about existing entries separately. `tests/test_fx_gate.py:912`, `tests/test_fx_gate.py:930`, `tests/test_fx_gate.py:969`
- With an `auto = false` rule into G and one exact conversion in the ledger, the row was queued as “the entry moves more than one currency.” The brief calls for the row’s own FX reason when its proposed postings are also held. The existing refusal test for this combination checks the exit and confirmation error. `brief.md:88`, `tests/test_fx_gate.py:646`

### Gate replay

I stashed and restored the patch in the disposable target. The pre-fix run used the stashed base with the same ten test files, and both legs used locally available Python 3.13, Beancount, scikit-learn, and pytest. Local import-boundary, documentation/link, spelling, and licence-checker unit tests passed. Local collection found 3,954 tests and skipped the Fava module because Fava was unavailable. The reviewer environment could not resolve the pinned nox dependencies offline or access the Docker socket. The frozen nox log captures 3,942 passing tests, the pinned lint and type checks, and zero licence problems, and the container log captures 3,954 tests collected. `gate-logs/C4-ci.log:134`, `gate-logs/C4-ci.log:145`, `gate-logs/C4-ci.log:164`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 128, FX-leg gate (iteration 2)

**Verdict: the core fix was not refuted.** I found one implementation gap in the review file, one set of untested behaviour, and three points for a human.

**Evidence re-run.** I used a scratch copy with a fresh venv (Python 3.13).
- `tests/test_fx_gate.py` gives 87 passed with the patch. On the pre-fix base most of its cases fail, inside the test bodies.
- The tests drive `cli.main`, so they exercise the production path. The C4-verify log (141 of 1127 red, then all green) is consistent with this.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:808`: **the review no longer says that a held row may already be in the ledger.** `in_ledger` is set only from `matched_entry`, which the gate now leaves empty on a dropped match.
  - Failing case: `Assets:Loose` is opened without a currency, the user has booked A → Loose 10.00 EUR by hand, and a rule books the line to Loose.
  - The base shows "already in the ledger: typing an account and marking it a would book it twice". The patch shows only `queued: destination currency unknown` and the gate comment.
  - That is what the review shows for a row where `a` is accepted. Here `match_held` is 1, so `a` exits 5 and refuses the whole file.
  - The cause is `src/autobook/pipeline/disposition.py:449`, where the gate's reason wins over "needs your confirmation". `PendingProposal` does not carry `match_held`, so the renderer cannot add the hint. No test covers this combination.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:264`: **behaviour the brief asks for still has no test.** I broke each line below in turn. `tests/test_fx_gate.py` stayed at 87 passed every time, while a small probe that passes on the real code failed. The code is right today; the tests would not catch a regression.
  - `disposition.py:264`, using `excludes(...)` instead of any held leg: a rule into Loose beside a hand-booked entry into an expense account is matched automatically again (case 7, "or may be").
  - `disposition.py:561`, counting only a claimable match: a dropped row that fits two entries loses `match_held`, so `a` can create beside them.
  - `disposition.py:479`, not turning a single posting back into an account: a row of a removed source stays stored as a split after the gate releases it. The brief says to check that no such row shows as `(split)`.
  - `disposition.py:435`, dropping the `_NOT_CONFIGURED` exemption: a row of a removed source becomes `out_of_scope` and leaves the review.
  - `src/autobook/pipeline/review_parser.py:919`, `key not in shown`: both halves are untested. Replacing it with `not shown` approves an edit to `Assets:Several` because the review had shown a warning for `Assets:Loose`. Removing it leaves a split pending although its unknown leg was shown and only the expense part was edited.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:168`: **two hand-booked conversions still let `a` create a third booking.** The previous round's fix covers exactly one candidate.
  - Failing case: two entries `A -10.00 EUR / G 8.50 GBP @@ 10.00 EUR` on one day, and two bank lines of -10.00 EUR that a rule books to Food. Both rows are "ambiguous match" with `match_held` NULL. `a` on both exits 0 and approves two creates beside the two entries.
  - The base does the same, and ch.5 (`docs/design/architecture/05-building-block-view.md:1679`) and the threat model state the limit. Brief case 7 also says "exactly one candidate".
  - Proposal 0005 §7 asks for confirmation of **any** candidate that moves more than one currency. Decide whether this waits for #299 or is barred now.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/review_parser.py:959`: **a held row the user skips can never be approved again, even after the entry is gone.** `match_held` is refreshed only by `propose`, which reads `pending` rows only.
  - Failing case: mark the held row `s` (the way out until #299), delete the mistaken hand entry, run `propose`. The row stays `skipped` with `match_held` 1.
  - `a` then exits 5 with "the entry in the ledger has to be confirmed first", typed over or not, though no entry exists. `?` changes nothing, and no new review lists the row.
  - On the base, `a` with a typed account is accepted in the same sequence. A fix probably means returning skipped rows to `pending`, which ch.5 (`:2434`) describes but nothing does yet.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/disposition.py:547`: **the brief's impact statement is too narrow.** It says "Other rows in such books are not affected", meaning books of one currency with an account opened without one.
  - Rows the user has **already booked by hand** into such an account are affected too. The base resolves them as `match_existing`. The patch queues them with no match, and until #299 the user can only leave them at `?`, or mark them `s` or `x`.
  - This follows case 7, so it is not a code defect. A cash account opened without a currency is common, so sign-off should accept it knowingly and the PR should say it.

- Minor, no action required: `src/autobook/pipeline/fx_gate.py:129`. A 0.00 EUR line that a rule books to G (opened without a currency) is now `create`; the base queued it as "account has another currency". It moves no money, so the net-movement rule allows it.

## Attempted and not refuted

- A single conversion beside a create, with the account unchanged and typed over: refused.
- A split with one leg of unknown currency that the review showed: accepted when the other part is edited to an expense account, and left pending when it is edited to another account of unknown currency.
- A dropped match whose entry another line then takes, and one that still fits two entries: both behave as the brief asks.
- A removed source whose `out_of_scope` row the gate later releases: queued with its account, not as a split.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** OFX memo text (threat model input 1, written by any payer or biller), which picks the rule or kNN neighbour the gate judges; OFX amounts and currencies; the review file as handed back (input 5); and ledger entries written by others (input 4), through the early-match search.

No Critical, High or Medium finding. I ran the patched code with synthetic data on the host. One item needs a human decision; one Low item is for information.

## Findings

- NEEDS-HUMAN [human] — **Low** (closest fit: nothing is booked wrongly). `src/autobook/pipeline/disposition.py:434`, `src/autobook/staging.py:1519`, `src/autobook/cli.py:511`: **counterparty text can now take a bank line out of the review, and nothing says which line.**
  - *Input and who controls it:* the memo of an incoming payment, written by the payer.
  - *What goes wrong:* if the memo matches a deciding rule whose target is an account in another currency, the row becomes `out_of_scope`. The review omits it, and the user sees only a count on standard error. Before this patch such a row was queued and listed.
  - *Shown by:* a rule with pattern `^TOPOUND(?!\w)`, no `sign`, and target `Assets:Pound` (GBP), and a line of +50.00 EUR on a EUR account with memo `TOPOUND HELLO`. The row is `out_of_scope` and not in `review-file`. The only trace is `note: 1 bank line(s) Autobook cannot book; book them by hand`.
  - *Limits:* it needs a rule of the user's that matches the text and does not restrict `sign`.
  - *Decision:* the brief chose this on purpose (Open question 1, #299), so it is not a builder defect. The threat model says out-of-scope lines are "recorded and shown as skipped". Decide whether a bare count is enough until #299 ships, or whether the two must ship together.

- **Low**, for information, no rebuild asked. `src/autobook/pipeline/disposition.py:541`: **the repeated search can grow about cubically with the statement.**
  - *Input and who controls it:* the number of same-amount lines, which a counterparty can raise with many tiny payments.
  - *What goes wrong:* each round drops one line per contested entry and then searches every remaining line again. Each search also rebuilds the claim list (`src/autobook/pipeline/correlator.py:162`). The staging transaction stays open throughout.
  - *Measured:* n lines of -0.01 EUR that share one matching entry and that a rule leads into a held account, plus n ordinary lines that each match their own entry, all on one day:

    | n | `propose`, lines held by the gate | same lines, rule into an expense account |
    | --- | --- | --- |
    | 200 | 1.28 s | 0.11 s |
    | 400 | 5.1 s | 0.26 s |
    | 800 | 36.2 s | 0.72 s |

  - *Limits:* the loop always ends, and ordinary statements have few lines that share one entry. With no matched lines beside them, 1600 held lines took 2.8 s. The threat model's scale has no entry for resource use, so Low is my nearest reading.

## Checked, no finding

- **Approval of an excluded leg.** `a` is refused (exit 5) for a typed account, a split part and an unchanged guess. Typing a GBP account over a row already matched in the ledger is refused too.
- **Unknown currency typed over.** The row stays `pending` with no approval, also over a matched row. `corrected()` reads only `approved` and `applied` rows, so the kept edit does not enter the kNN index.
- **Result changed since the review.** The comparison with `reviews.gate_results` comes before the refusal, and the row is left as it was. The memo cannot affect that comparison: it uses only account, currency and result.
- **Creating beside a held entry.** `match_held` is read from the staged row, so an older review cannot get round it, including on the first run after the upgrade.
- **Still approvable beside an entry.** I confirmed that `a` is accepted with several candidate conversions, and with an expense account typed over a matched row. Both are documented limits tracked in #299 and #38, so I do not raise them.
- **Money.** The gate adds integer cents, or `Decimal` built from the contract's amounts. No float is involved.
- **Privacy.** The new notices on standard error hold only counts, row IDs and fixed text. The gate comment names an account only inside the private review file, through the existing escaping. No new log or model path.
- **Stored gate result.** `load_fx_gate` raises on a malformed value and never reads it as "nothing held". `may_premark` refuses any row with a held leg.
- **Schema upgrade.** Version 6 only adds two nullable columns. `decide` reads an older store without upgrading it.
- **Boundary.** `fx_gate.py` imports only the standard library and `autobook.contracts`. No new dependency, program or network access.
- **Tests.** `tests/test_fx_gate.py` covers the hostile paths that matter: typed-over accounts, stale reviews, entries that turn up later, and memos under an ambiguity flag. The frozen gate logs show C4-ci and C4-verify passing; I did not re-run the full gate.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm whether same-currency counterpart screening belongs in this slice and whether #128 can ship with the apply check, candidate confirmation, and reuse of saved edits still pending. These decisions govern which FX cases users can resolve at release. `brief.md:121`
- [ ] C3 Change — Confirm prior art by affected path before accepting the change. The brief records searches for five paths, and the supplied one-commit checkout cannot substantiate merged or closed/rejected work across all 22 changed paths. `brief.md:56`
- [ ] C5 Causal adequacy — Make the repeat check safe when a source is removed from configuration. The CLI told me to book an already recorded conversion again, and a corrected rule left an excluded row invisible. `src/autobook/pipeline/disposition.py:277`, `src/autobook/pipeline/disposition.py:475`, `src/autobook/cli.py:514`
- [ ] T5 Judgment — Cover a guessed FX destination and an exact conversion candidate on the same row. The CLI recorded the search reason in place of the specified “possible FX leg” reason, so the queue reason no longer explains that the proposed destination itself is unsafe. `src/autobook/pipeline/disposition.py:346`, `src/autobook/pipeline/disposition.py:448`, `tests/test_fx_gate.py:646`
- [ ] Validation — fitness-to-purpose — Decide whether users can work with count-only visibility for excluded lines and with an unknown-currency edit kept pending until the ledger declares the currency. This changes which bookings can be reviewed and approved, including in otherwise one-currency books. `brief.md:119`, `brief.md:125`
- [ ] `src/autobook/pipeline/review_file.py:808`: **the review no longer says that a held row may already be in the ledger.** `in_ledger` is set only from `matched_entry`, which the gate now leaves empty on a dropped match.
- [ ] `src/autobook/pipeline/disposition.py:264`: **behaviour the brief asks for still has no test.** I broke each line below in turn. `tests/test_fx_gate.py` stayed at 87 passed every time, while a small probe that passes on the real code failed. The code is right today; the tests would not catch a regression.
- [ ] `src/autobook/pipeline/correlator.py:168`: **two hand-booked conversions still let `a` create a third booking.** The previous round's fix covers exactly one candidate.
- [ ] `src/autobook/pipeline/review_parser.py:959`: **a held row the user skips can never be approved again, even after the entry is gone.** `match_held` is refreshed only by `propose`, which reads `pending` rows only.
- [ ] `src/autobook/pipeline/disposition.py:547`: **the brief's impact statement is too narrow.** It says "Other rows in such books are not affected", meaning books of one currency with an account opened without one.
- [ ] **Low** (closest fit: nothing is booked wrongly). `src/autobook/pipeline/disposition.py:434`, `src/autobook/staging.py:1519`, `src/autobook/cli.py:511`: **counterparty text can now take a bank line out of the review, and nothing says which line.**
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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the repeat check safe when a source is removed from configuration. The CLI told me to book an already recorded conversion again, and a corrected rule left an excluded row invisible. `src/autobook/pipeline/disposition.py:277`, `src/autobook/pipeline/disposition.py:475`, `src/autobook/cli.py:514`; T5 Judgment — Cover a guessed FX destination and an exact conversion candidate on the same row. The CLI recorded the search reason in place of the specified “possible FX leg” reason, so the queue reason no longer explains that the proposed destination itself is unsafe. `src/autobook/pipeline/disposition.py:346`, `src/autobook/pipeline/disposition.py:448`, `tests/test_fx_gate.py:646`; `src/autobook/pipeline/review_file.py:808`: **the review no longer says that a held row may already be in the ledger.** `in_ledger` is set only from `matched_entry`, which the gate now leaves empty on a dropped match.; `src/autobook/pipeline/disposition.py:264`: **behaviour the brief asks for still has no test.** I broke each line below in turn. `tests/test_fx_gate.py` stayed at 87 passed every time, while a small probe that passes on the real code failed. The code is right today; the tests would not catch a regression.. Deferred, not addressed here: 13 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
