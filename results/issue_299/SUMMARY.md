# Result — issue 299 / candidate-lines-and-chosen-match

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The review file shows, under each pending row, the ledger entries that match it or hold it back, and the user can decide on them there: confirm the match Autobook found, choose one with `m` where the specification offers it, or create the booking over the entries shown. `decide` records that decision together with exactly what was shown. Today nobody can confirm a match, so a line the user booked by hand stays pending on every run.
- Success criterion: A new test module runs `autobook propose`, `review-file` and `decide` (through `cli.main`) on synthetic statements, a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging with plain SQL. A and B are EUR sources, M is a source with EUR and GBP. "Refused" means exit 5 with every staging table as it was, **and the test checks which refusal it was** by the message's fixed text, since most files here could be refused for more than one reason. Two parts cannot be reached through the commands on this base and are unit-level guards: 12, and the last part of 9.
  1. **A line booked by hand.** After `propose` matched an A line to an entry, `review-file` shows the row with `?` and `(none)`, and below it one line `<row>.m<12 hex digits of its fingerprint>` marked `-`, with the entry's date, amount, account and narration. Saved with `a`: `approved`, `matched_entry` that entry's content hash, `match_source` `search`, no `approved_account`, and the review's `baselines` hold `approved` = `{"decision": "match", "match": {"identity": …, "fingerprint": …}}`. Saved as written: nothing changes.
  2. **An ambiguous line of A.** Both entries are listed, and the offer is `no_chosen_match`. `a`, with the account a rule proposed (#320 still classifies an ambiguous row, its criterion 2): an approved create, `approved.decision` = `create`, `shown.exact` holds both entries, and `shown.transfer` holds an empty list for A. `m` on either is refused (C88; *Open questions*, 1).
  3. **A line of M** with two candidates (offer `full`): `m` on one records it as `chosen`, bound to its fingerprint, and the other line stays `-`. `shown.exact` and `shown.transfer` are both there, `transfer` as an empty list.
     - **Claims do not hide a line** (*Design*, *Which entries are shown*). An entry that another line of M claims is shown, and `m` on it is refused (G2). On A, an entry that another row of A claims is shown too, and a create over it is bound to it. An entry that the account's bookmark accounts for is not shown.
  4. **The entries another screen found.** A row queued "transfer amounts disagree" shows the entry as a line of kind `e` with its own amount (C84), recorded in `shown.transfer`. A row that a rule books to B shows an entry found only in B as kind `e`, with the comment that names B (R2), also where a line of B already claims that entry. `m` on either is refused. `a` creates over them and binds them.
  5. **Two identical entries** under a line of **M** share one line with their number, and `m` on it is refused because they are identical (R2). On A the offer alone would refuse the `m`, which proves nothing.
  6. **A changed file.** A candidate line deleted, repeated, or with another date, amount or account: refused.
  7. **A changed ledger or claim** between `review-file` and `decide`. For an `m`, or an `a` that **confirms** a match: its entry was edited, deleted or copied, or another row of the account has claimed it since: refused (G2). Two `m` on one entry in one file: refused. A claim that the same file releases is free (C125). For an `a` that **creates** over candidates, a candidate edited or deleted since the review changes nothing: accepted, with the set the review showed, "never recomputed from the ledger at `decide` time" (R3). `apply` compares it (#38).
  8. **A lost match** (the rule of #292): while a `pending` or `approved` row holds a recorded match whose identity resolves to no entry, a file that would approve the row, by a match, a confirm or a create, is refused. A file that books nothing (`?`, the row left out, `s`, or an account typed over that changes the searches) is accepted. Where that clears the match or releases its claim, the row gets a higher `revision`, and the old review exits 3. Two tests, both with an `m` that is legal otherwise:
     - a line of M with `m` on one entry recorded; the user edits that entry; the same review with `m` on the other line: refused; with `?`: accepted, a higher `revision`; that review again: exit 3;
     - a line of A matched by `propose` to E1; the user then edits E1 and books an entry E2 of that amount that moves two currencies, and no `propose` runs. The review has the offer `fx_confirmation`, and `m` on E2's line is refused; after the next `propose` a new review takes it.
  9. **A match §7 only offers** (the rule of #293). A match by `autobook-id` whose entry the user edits so that it moves two currencies is shown with `fx_offered` `true`, `held_match` `null` and `?`. `m` chooses it. `a` with an expense account typed over `(none)` creates over it (#320 writes no proposal on a matched row).
     - **G3's exception itself** needs a row that has both a match and a proposed account, which `propose` does not write. So the test sets `proposed_account` with SQL. G3 refuses a create that clears a `search` match the review did not show as the proposal, **except** where at least one line of kind `m` holds the identity of the row's `matched_entry` and every line that does has `fx_offered` `true`. `a` is then accepted; with the exception missing, it is refused.
  10. **`a` over an account typed over** (R3): typed over to B, which the review did not search for the row, the row stays `pending` with the edit in `human_correction` and no approval, the rest of the file is recorded, and standard error says so. Typed over to an expense account: an approved create.
  11. **One approval per row.** A second file that decides the row again leaves `approved` non-null in one review record only. `?`, `s` and `x` set it to `null` in all of them.
  12. **A recorded match seen again** (a guard). The command lists `pending` rows only, so no file it writes can show this. But G2's new ledger half also judges these decisions, and must not break them. With a review the renderer writes for an `approved` row, as `tests/test_decide.py` builds them: the pre-marked `m` and a held match (R4, C25, C32, C205, C206, C209) keep the match where the ledger still fits, and are refused otherwise.
  13. **No candidate, no change.** For a row whose screens found nothing, every line of the file but the header is what the base writes. The test compares with `write_review_file` over the same rows without candidates and screens, under the review ID of the header (the ID is new on every run). Its record may now hold empty screens (R3, *Empty is not none*).
  14. **No ledger, no review.** An empty queue comes first: `review-file` opens the store, and with no pending row it exits 1 ("nothing to review") as today, with or without a configuration (`tests/test_rules_accept.py:3114`). With a pending row, `review-file` with a ledger that does not load, or a configuration that is missing: exit 2, nothing recorded, no message quotes a memo, a name, an account or an amount beyond what `decide` passes on today. `decide --check` validates all of the above and writes nothing.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Candidate lines for the **pending** queue from the source search, the destination searches and §7's transfer screen, their record in `reviews.baselines`, and `decide` recording `a` and `m` on such rows. / out of scope, each with its home:
  - Rows that #127 and #128 bring: settlement evidence, automatic trade matches and the create over one (`a` with `u`), `out_of_scope` rows shown for `m`, and the judgement `u` (R5). The issue says that without them "their cases are left out". No row of this slice offers a `u`, so `decide` keeps refusing one. They need an issue of their own (*Open questions*, 2).
  - Listing `approved` rows again: the queue stays `pending` rows only (`staging.pending_queue`), as today.
  - The checks at apply, in the read-back and in recovery (#38); the version gate (#46); pre-marking `a`, which stays off because no gate is recorded; rows in `unverified` (nothing sets that status before #38; G1 and L4 keep what the base does); `x` as such (#303); any edit to the review-file specification or to 0005.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (725 of 1392 failed), green with it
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

Issue #299 adds ledger candidates to pending review rows and binds saved match and create decisions to the entries the user saw.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm that #299 follows R1 for ordinary single-currency rows — the issue describes a broader choice than R1 permits for those rows. `docs/design/specs/review-file/v1.md:2730` |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, the CLI listed the staged hand-booked row but produced no candidate line for it. The new module had 154 assertion or test-body failures and 8 passes. `tests/test_review_candidates.py:437` |
| C3 Change | NEEDS-HUMAN | Decide whether to ship display and decisions together and keep #299 open for the trade, settlement, and out-of-scope workflows — the pre-fix command refuses candidate-bearing rows, and this slice handles the pending queue. `docs/design/architecture/05-building-block-view.md:1871`, `brief.md:100`, `brief.md:103` |
| C4 Verification (red→green) | PASS | The candidate module went from 154 failures to 162 passes, and the affected modules plus the import-boundary scanner passed all 1,454 tests. The frozen nox and container collection logs corroborate the host checks. `tests/test_review_candidates.py:446`, `gate-logs/C4-ci.log:175`, `gate-logs/C4-testenv-collect.log:42` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Fix the C228 skip case — a pending row whose chosen match is lost retains the obsolete identity and match source in staging even though its revision advances. I reproduced this through `review-file` and `decide`. `src/autobook/pipeline/decide.py:713`, `docs/design/specs/review-file/v1.md:853` |
| T1 Structure | PASS | Review display and decision checks use the ledger reader contract and the same exact-match predicate, preserving the source account, currency, date window, and bookmark rules across both calls. `src/autobook/pipeline/correlator.py:805`, `src/autobook/pipeline/decide.py:276` |
| T2 Shape | NEEDS-HUMAN | Decide whether to authorize a review-record format exception for whole-cent amounts over 640 digits — a reproduced transfer candidate stores `units` where R3 calls for `amount_cents`. `src/autobook/pipeline/review_file.py:1193`, `docs/design/specs/review-file/v1.md:588` |
| T3 Runtime | PASS | CLI tests verified that checking a file leaves staging unchanged, and an entry changed after review triggers a refusal with staging intact. Approval updates run inside the same staging transaction as decisions. `tests/test_review_candidates.py:195`, `tests/test_review_candidates.py:1371`, `src/autobook/cli.py:735` |
| T4 Contribution | N/A | The PR description is drafted after Check. The contribution gate deferred and runs its substantive audit at publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed or rejected work by affected path — the brief records five paths, and the disposable target has one imported base commit and no remote, so the search could not be independently confirmed for the full patch. `brief.md:51` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Sign off on the new approval binding, per-source claims, and pending-queue configuration requirement. Decide whether claimed entries should appear for single-currency sources, where they appear in the baseline for a create and their existing claims constrain matching. `src/autobook/cli.py:639`, `docs/design/proposals/draft/0005-beancount-ledger.md:1540`, `docs/design/proposals/draft/0005-beancount-ledger.md:1887` |

### Evidence

- On the disposable target, I stashed the production changes while keeping the tests in place and restored the patch before the green run. I used Python 3.13 with cached packages, including Beancount 3.2.3. The local bundle red leg reproduced 725 failures, 667 passes, and 43 setup errors. After restoring the patch, the candidate module and import-boundary scanner passed again, with 181 tests. Local collection found 4,626 tests with Fava absent. The frozen verification log has 1,435 passes on its green leg and 725 failures with 43 setup errors on its red leg. `gate-logs/C4-verify.log:31`, `gate-logs/C4-verify.log:40824`
- The local nox documentation and spelling sessions passed, as did the licence checker’s 52 unit tests. Pinned Ruff and mypy were unavailable offline, and Docker socket access was denied. The frozen nox log records successful formatting, lint, types, 4,614 tests, and licence checks. The container log records 4,626 tests collected. I confirmed the threat model update covers the ledger plugins and the candidate data exposed to the saved review. `gate-logs/C4-ci.log:15`, `gate-logs/C4-ci.log:145`, `gate-logs/C4-testenv-collect.log:41`, `gate-logs/T2-threat-model.log:10`, `.oss-scanner/threat_model.md:737`
- For C228, I recorded a choice on a synthetic multi-currency row, staged the case's pending state with no approval, and edited the entry. Saving `s` recorded `skipped` and incremented the revision. Reusing the review exited 3. SQL read-back still showed the old `matched_entry` with `match_source = chosen`. The shipped skip test selects the match from an approved row and checks status, revision, and approvals. `tests/test_review_candidates.py:1629`, `docs/design/specs/review-file/v1.md:2820`
- For R3, I used a balanced synthetic transfer whose displayed amount is exactly 641 digits in cents. The saved candidate's baseline held a decimal string in `units`, with no `amount_cents` key. The amount stayed exact. The question is whether the published review contract should allow that additional representation. `src/autobook/pipeline/review_file.py:1183`, `src/autobook/pipeline/review_file.py:987`
- The brief records path searches for `review_file.py`, `review_parser.py`, `decide.py`, `staging.py`, and `correlator.py`, and cites #32 and #194. It gives no corresponding search evidence for the other changed production paths, including `cli.py`, `disposition.py`, and `fx_gate.py`. The patch addresses the missing candidate and decision path directly. The added `hasattr` is in a synthetic ledger plugin that distinguishes directive types. `brief.md:51`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 299, candidate-lines-and-chosen-match

I could not break the fix itself. Two rules it implements can be removed with the whole suite still green. Both are test gaps, not wrong behaviour in the patch.

I re-ran everything in my own environment (beancount 3.2.3), on copies of `$PDCA_TARGET`.

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:841` (`taken`, called for G2 at `src/autobook/pipeline/decide.py:882`): **no test holds that this new claim check is per source account.** Replace `(source, currency) == (line.source_account, line.currency)` with `currency == line.currency`, and the whole suite stays green (4611 passed, 1 skipped). The change is not equivalent. Concrete case:
  - The user books one transfer by hand, `Assets:Checking -10.00 EUR` / `Assets:Savings 10.00 EUR`. `propose` matches the Checking line and the Savings line to it.
  - `a` on the Checking row, then `a` on the Savings row. The patch accepts both. The mutant refuses each of them with exit 5 ("another row already claims the matched entry"), so neither side can be confirmed.
  - This is the rubric's *Double-booking* class ("a claim that is not per source account (the second side of a transfer unable to match …)") and the brief's hard rule.
  - `tests/test_review_candidates.py:879` covers only the currency half: two currencies of one account. A test of the flow above closes the gap.
- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:933` (`find_shown`, `own`): **no test holds that the user's liability accounts are searched as destinations.** With `("assets", "liabilities")` cut to `("assets",)`, the whole suite stays green (4611 passed, 1 skipped). Concrete case:
  - A rule books a Checking line of -10.00 to `Liabilities:Card`. The ledger already holds `Liabilities:Card 10.00 EUR` / `Assets:Deposit -10.00 EUR`.
  - The patch shows that entry as an `e` line and records the `Liabilities:Card` search in `shown.exact`. The mutant shows no candidate line and no warning, and `a` is accepted as an approved create to `Liabilities:Card`, with the entry neither shown nor bound. That is the invariant the brief sets out to restore.
  - Every destination in `tests/test_review_candidates.py` is an asset account (`B`, `DEPOSIT`). A card case next to `:1053` closes the gap.

## The evidence

- **The red→green proof holds.** `tests/test_review_candidates.py` gives 162 passed with the fix, and 154 failed / 8 passed on the pre-fix source. The failures are inside test bodies, and the tests go through `cli.main`, not a copy of the production code.
- **The gate's "725 of 1392 failed" overstates the proof.** Only 154 of those failures are in the new module (`gate-logs/C4-verify.log`). The other 571 are in existing test files that the patch also edits, for example the shared `World.review` helper, which now passes `--config` (`tests/test_propose_classify.py:310`). Read 154 as the evidence.
- **The 8 tests that pass before the fix** include the guards the brief announces: criterion 13 (`tests/test_review_candidates.py:2384`) and the empty queue of criterion 14 (`:2420`).

## Attempted and not refuted

- **Comments against `decide`.** 4,000 random worlds (hand-booked, copied, edited and deleted entries, duplicate IDs, FX entries, A/B/M sources). No comment promised an `m` or an `a` that `decide --check` then refused, and no unclaimed fitting entry went without a warning.
- **Approvals and claims.** 2,500 random sequences of stale reviews, ledger edits and decisions. No entry was claimed twice for one account and currency, a refused file changed no proposal row, and a non-null `approved` stood in exactly one review for each approved row and in none for any other. One run tripped my own check, not the specification: an identical entry with its own `autobook-id` is a different identity, so G2 rightly accepts the `m`.
- **Hostile ledger text.** Control and bidirectional characters, a 200,000-character narration, a 3,000-character account name and zero amounts with extra decimals all display and can be decided. 200,000 random sums through `_units` were exact.
- **Speed.** 1,600 rows over 1,600 entries: under 2 seconds each for `review-file` and `decide`.
- **Other mutants.** Of 58 applied, 52 were caught by the tests I ran them against. Besides the two above, four survived that subset, and I ask for no work on them: `correlator.py` `find_shown` without the `unverified` set (no row has that status before #38), `decide.py` `_Ledger` with only EUR as a known currency (I found no behaviour it changes), `review_file.py` `_confirming` comparing gate legs without their result, and a constructor check in `Candidate`.
- **A limit, not a defect.** Lines grow as rows times fitting entries. 300 equal lines over 300 equal entries within one window exceed the 4 MiB file limit, and `review-file` exits 2 for the whole queue. 200 rows over 200 unclaimed Autobook entries still fit (3.5 MB). I do not consider this realistic for personal accounts.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** OFX line amounts, dates and memos (threat model item 1), which now decide how many ledger entries `review-file` prints; ledger entry texts, which can carry a counterparty's memo and now reach the review file (items 1 and 4); and the review file as handed back (item 5), where `decide` now accepts `m`, confirming `a` and creates over candidates.

One finding. It costs availability only: nothing is booked wrongly and nothing leaks.

## Findings

- NEEDS-HUMAN [human] — **Unrated: the threat model's scale has no availability class; nearest is Low.** `src/autobook/pipeline/correlator.py:976`, `src/autobook/pipeline/review_file.py:1074`: **many equal small payments can make the whole review queue impossible to write.**
  - **Input and who controls it:** the lines of an OFX statement. Anyone who can send money to the account chooses their number and amount.
  - **What goes wrong:** every pending row lists every entry of its amount within ±5 days, claimed ones included. N pending lines beside N booked entries of that amount therefore give N² candidate lines. Over 4 MiB, `review-file` refuses the whole file (exit 2), unrelated rows included. It has no option to list fewer rows, and pending rows are decided only through a review file. Unless the user still has a current earlier one, the queue stays blocked until they change the ledger. On the base, the file grew only with the number of rows.
  - **Shown by:** a synthetic probe through `find_shown`, `_lines` and `write_review_file`, with an in-memory `existing` and a stub store. It used N rows of 0.01 EUR and N two-posting entries on one day, with narrations of about 13 characters. N = 200 gives 3.2 MB; N = 250 is refused with "the review file would be larger than `decide` reads". Longer narrations lower the number. I did not run it through the commands, because `beancount` is not installed here.
  - **Not covered:** `tests/test_decide.py:1732` reaches the limit by the number of rows only, and no test reaches it through candidate lines. The threat model text in this patch does not name the limit.
  - **Why a human:** R3 requires every entry a screen found to be shown, so candidate lines cannot simply be capped. The choices are to review the queue in parts, to change the specification, or to accept this and record it as a limit.

## Checked, no finding

- **Forged or shifted rows:** narrations go through `_shown`, and account names and currencies through `_column`. Candidate and posting lines are checked against the review record by ID, date, amount, currency and account. The new comments are fixed text plus row and line IDs, so no memo or narration reaches them.
- **Approval bound to what was shown:** `approved` comes from the review record. For `m` and a confirming `a`, `decide` requires the identity to resolve in the loaded ledger to the entry shown, with the same fingerprint, passing the predicate and claimed by no other row. Two `m` on one entry, a copy elsewhere, a lost match, and a claim by hash on an entry that has since gained an ID are handled, and each has a test.
- **Double booking:** `a` can still approve a create beside an entry that may be the same payment. The brief and R3 intend this, the review shows the entry and warns, and the patch's threat model says that nothing refuses it. I do not raise it again. It becomes a High path once `apply` (#38) exists, so #38 must keep the second search.
- **Money:** amounts stay `Decimal` or integer cents. `_units` is exact and bounds huge exponents before writing them out. I found no float.
- **Privacy:** the refusals I read on the new `review-file` and `decide` paths use fixed text or a proposal or row ID, and drop the original exception's words. Ledger load errors pass on the reader's own words, as `decide` already did. The review record keeps dates, amounts and accounts but no narrations, as the updated threat model says. Nothing new reaches a model or the network.
- **Refusals:** the owned-file check runs before anything is recorded, and `decide --check` writes nothing.
- **Test evidence:** I did not re-run the suite. I relied on the frozen logs, where C4-ci and C4-verify pass.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm that #299 follows R1 for ordinary single-currency rows — the issue describes a broader choice than R1 permits for those rows. `docs/design/specs/review-file/v1.md:2730`
- [x] C3 Change — Decide whether to ship display and decisions together and keep #299 open for the trade, settlement, and out-of-scope workflows — the pre-fix command refuses candidate-bearing rows, and this slice handles the pending queue. `docs/design/architecture/05-building-block-view.md:1871`, `brief.md:100`, `brief.md:103`
- [x] C5 Causal adequacy — Fix the C228 skip case — a pending row whose chosen match is lost retains the obsolete identity and match source in staging even though its revision advances. I reproduced this through `review-file` and `decide`. `src/autobook/pipeline/decide.py:713`, `docs/design/specs/review-file/v1.md:853`
- [x] T2 Shape — Decide whether to authorize a review-record format exception for whole-cent amounts over 640 digits — a reproduced transfer candidate stores `units` where R3 calls for `amount_cents`. `src/autobook/pipeline/review_file.py:1193`, `docs/design/specs/review-file/v1.md:588`
- [x] T5 Judgment — Confirm merged and closed or rejected work by affected path — the brief records five paths, and the disposable target has one imported base commit and no remote, so the search could not be independently confirmed for the full patch. `brief.md:51`
- [x] Validation — fitness-to-purpose — Sign off on the new approval binding, per-source claims, and pending-queue configuration requirement. Decide whether claimed entries should appear for single-currency sources, where they appear in the baseline for a create and their existing claims constrain matching. `src/autobook/cli.py:639`, `docs/design/proposals/draft/0005-beancount-ledger.md:1540`, `docs/design/proposals/draft/0005-beancount-ledger.md:1887`
- [x] `src/autobook/pipeline/correlator.py:841` (`taken`, called for G2 at `src/autobook/pipeline/decide.py:882`): **no test holds that this new claim check is per source account.** Replace `(source, currency) == (line.source_account, line.currency)` with `currency == line.currency`, and the whole suite stays green (4611 passed, 1 skipped). The change is not equivalent. Concrete case:
- [x] `src/autobook/pipeline/correlator.py:933` (`find_shown`, `own`): **no test holds that the user's liability accounts are searched as destinations.** With `("assets", "liabilities")` cut to `("assets",)`, the whole suite stays green (4611 passed, 1 skipped). Concrete case:
- [x] **Unrated: the threat model's scale has no availability class; nearest is Low.** `src/autobook/pipeline/correlator.py:976`, `src/autobook/pipeline/review_file.py:1074`: **many equal small payments can make the whole review queue impossible to write.**
- [x] **The claim filter contradicts 0005 for destination searches, and can hide the entry a create needs approval for.** The brief says one function returns "the entries each screen found, after claims and the bookmark (on M: without the claims)", for every screen.
- [x] **"Use the same searches … do not write a second set of rules" may not be able to satisfy criterion 3.** The scope is limited to "the searches and the screen that #320 runs". In the target, `match_existing` says every line of a multi-currency source "is queued, needs no search and claims nothing" (`correlator.py:106`, and the `continue` after `:119`). If #320's request follows that contract, no search exists for M's lines, and M is the only account where the brief tests a successful `m`. The brief should say whether #320 requests searches for M, and if not, make adding them an explicit part of this slice.
- [x] **The transfer screen has the same gap for the rows this slice newly makes approvable.** `screen_creates` screens only rows the pairing left create-eligible ("No other row is screened", `correlator.py:534`; `_creates`, `:580`). `correlate_transfers` does not decide a row without postings that nothing queues (`:333`). Ambiguous rows, M rows and `(none)` rows can therefore reach `a` with no transfer result. 0005 §7 requires every created row to be checked "against its baseline, an empty one included" (`0005:1379-1384`), and `v1.md` R3 distinguishes a screen that found nothing from one with no member. Criterion 2 asserts only `shown.exact`, so the omission would pass. State which members of `shown` each kind of row must have, and assert `transfer` in criteria 2 and 3.
- [x] **Criterion 5 passes without the R2 rule it names.** Two identical entries under a line of A give the offer `no_chosen_match`. `_check_m` then refuses `m` with "`m` is not offered on this line" (`review_parser.py:782`) before it reaches the identical-entries check (`:784`). The criterion names no account. It must require M and check the refusal reason.
- [x] **Criterion 8 has the same problem.** A line of A with an old `search` match and one other ordinary candidate already refuses `m` under `no_chosen_match` (C88, C225), whether or not #292's rule is implemented. A line of M never gets an automatic match (`correlator.py:106`). The scenario must use a row where `m` is otherwise legal, for example an A row whose other candidate has `fx_offered` `true`, and must check the reason. The brief also never states "the rule of #292" or "#293's exception", although it says "Do reads only this file". Both should be written out.
- [x] **Criterion 7 is ambiguous for `a`.** It refuses when "the entry of the `a` or `m`" was edited, deleted or copied, "(G2)". G2 covers only outcomes that record a `match` or a `confirm` (`v1.md:952`). For an `a` that creates over candidates, R3 binds the set "never recomputed from the ledger at `decide` time" and leaves the check to `apply`. As written, Do could refuse valid creates. Say "an `a` that confirms", and add the counter-case: a create over candidates that changed after the review is accepted with the shown set.
- [x] **Criterion 14 leaves the empty queue undecided, and an existing test depends on it.** It says a missing configuration gives exit 2. `tests/test_rules_accept.py:3114` calls `cli.main(["review-file"])` and expects exit 1, "nothing to review". Loading the configuration first, "as `decide` does", would return 2 there unless that test supplies a configuration. Other tests call the command with no `--config` too (`tests/test_decide.py:156`, `tests/test_review_file.py:1007`, `tests/test_store_binding.py:347`). The brief should fix the order of the empty-queue and configuration checks, and say which existing tests may be changed and how. *Impact* mentions only "a driver".
- [x] **Criterion 13 cannot be checked literally.** It says "every line of the file is byte for byte what the base writes", but the header line carries a fresh ULID on each run (`staging.new_ulid`, `staging.py:1359`), and the test module has no base output to compare with. Name the method: a fixed review ID, and either a literal expected file or a comparison with `write_review_file` over the same rows without candidates.
- [x] **Criterion 2's "`a`, with the proposed account" assumes a proposal that the target does not promise.** `MatchResult` says only a line with no match is left to classification (`correlator.py:82`), so an ambiguous row may show `(none)`, as the brief itself expects for the matched row in criterion 1. `a` on `(none)` aborts (0005 §8.1). Either confirm that #320 classifies ambiguous rows, or have the test type an expense account.
- [x] **Criterion 12 tests a state the command cannot produce in this slice.** The brief puts "Listing `approved` rows again" out of scope and keeps `staging.pending_queue`, which selects only `pending` rows. Pre-marked and held chosen matches arise only for `approved` rows, so the criterion needs reviews built by calling the renderer directly. That also contradicts the opening rule that the module works through `propose`, `review-file` and `decide`. Either move it out with the re-listing work, or justify it as needed now and state that it is a unit-level guard.
- [x] **This is close to two changes in one patch.** One is `review-file` gaining a configuration, a ledger load, plugin execution and candidate output. The other is `decide` gaining ledger-side G2/G3 checks and a new write path into `reviews.baselines`. There are 14 criteria, most with several cases, at difficulty "high", on what the brief itself calls a hard rule. The first half can land alone, because `decide` already refuses files with candidate decisions. But it also refuses any listed row that has candidate lines, even one left at `?` (`decision.candidate_lines`, `decide.py:643`), so a split would have to relax that check. The human should choose between splitting and accepting the size.
- [x] **`Depends on: 317` does not resolve.** `dependency-state.json` has `"317": {"exists": false, "state": null}`. The brief admits this and holds the bundle on it, so it cannot start. The justification it quotes, that the tracker says #317 "must land with or before #299", is in neither `notes.json` nor `sources/`; the issue's own line is "**Depends on:** #320, #206, #208". Criterion 10 needs only that the row stays `pending` with the edit kept, which `decide` does itself. Cite where the quote comes from, or make this an ordering note instead of a hard prerequisite.
- [x] **#318 and #319 are assumed but not declared.** The header says "The wave base also holds #318, #319, #320, #317, #292 and #293", while `Depends on` lists only 292, 293, 317 and 320. If the first two are needed, declare them; if they arrive through another bundle, say which. The declared bundles that exist are only `PLANNED`, so nothing the brief says about their behaviour can be checked yet. Do's first check covers `matched_entry`, C227 and C230, but not #320's search request or #317.
- [x] C1 Spec — Resolve whether #299 should follow the current restrictions on `m` for ambiguous single-currency rows and show claimed entries there. The issue's wording differs from the spec, and create approvals depend on the claim-blind set. `brief.md:99`, `brief.md:102`, `docs/design/specs/review-file/v1.md:232`
- [x] T5 Judgment — Confirm merged and closed or rejected work by affected path before accepting overlap risk. The brief records searches for five files and identifies #32 and #194. The target's single synthetic base commit could not corroborate that search or cover the remaining paths. `brief.md:51`
- [x] C1 Spec — Confirm that ordinary single-currency rows reject `m` while still showing claimed entries in the create baseline. This resolves the issue’s broad choice wording and the proposal’s conflicting claim rules, and determines whether a later apply can honor a create the user approved. `docs/design/specs/review-file/v1.md:2730`, `docs/design/proposals/draft/0005-beancount-ledger.md:1537`, `docs/design/proposals/draft/0005-beancount-ledger.md:1887`.
- [x] C3 Change — Decide whether to ship candidate display and decision recording as one slice and which PR should land the empty-description fix. Both this patch and open PR #333 change the same formatter condition, so their order matters. `src/autobook/pipeline/review_file.py:815`, `brief.md:103`. [PR #333](https://github.com/Ralphovi/autobook/pull/333)
- [x] C1 Spec — Settle whether this slice should ship together, keep ordinary single-currency ambiguity ineligible for `m`, and track the remaining trade and settlement cases separately. These decisions define which rows users can resolve in this release. `brief.md:99`, `brief.md:100`, `brief.md:103`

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
- Plan advisory: 13 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up, fix before #38: (a) `s` on a `pending` row whose `chosen` match is lost keeps `matched_entry` and `match_source`; G4 and C228 want them cleared (`decide.py:713`); (b) add a test that the G2 claim check is per source account (`correlator.py:841`); (c) add a test that liability accounts are searched as destinations (`correlator.py:933`).
- Follow-up: many equal lines beside many equal entries (about 250 to 300 each) push the review file over 4 MiB, and `review-file` then refuses the whole queue; review it in parts, or record the limit.
- Follow-up: #299 stays open (`Refs #299`) for `out_of_scope` rows, settlement evidence, trade matches and `u`. Land PR #333 before this one: both change the blank-description condition.
