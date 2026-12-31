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
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took 2 seconds
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (610 of 1275 failed), green with it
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

Issue #299 adds ledger candidates to pending review rows so users can confirm a match, choose an eligible candidate, or approve a create against the entries they saw.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Resolve whether #299 should follow the current restrictions on `m` for ambiguous single-currency rows and show claimed entries there. The issue's wording differs from the spec, and create approvals depend on the claim-blind set. `brief.md:99`, `brief.md:102`, `docs/design/specs/review-file/v1.md:232` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the candidate suite had 51 failures and 3 passes. The hand-booked row had no candidate line to confirm. `tests/test_review_candidates.py:285` |
| C3 Change | PASS | Both CLI commands carry the loaded ledger through the review workflow, and the create-over-candidates test confirms that edits to the ledger leave the saved review's evidence intact. `src/autobook/cli.py:630`, `src/autobook/cli.py:688`, `tests/test_review_candidates.py:591` |
| C4 Verification (red→green) | PASS | The focused suite went from 51 failures to 54 passes, and all 1,318 bundle tests passed on the restored patch. The frozen logs show the full nox gate and container collection passing. `gate-logs/C4-verify.log:30`, `gate-logs/C4-ci.log:174`, `gate-logs/C4-testenv-collect.log:41` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Preserve the approval when a saved review omits a held-match row. The focused probe returned exit 0 and kept the chosen row approved, but removed its approval evidence, violating C32. `src/autobook/pipeline/review_parser.py:1002`, `src/autobook/pipeline/decide.py:934`, `docs/design/specs/review-file/v1.md:2675` |
| T1 Structure | PASS | The shared match window, bookmark filter and transfer screen keep review evidence aligned with the searches already used by `propose`. `src/autobook/pipeline/correlator.py:766`, `src/autobook/pipeline/correlator.py:891`, `src/autobook/pipeline/disposition.py:1463` |
| T2 Shape | FAIL | Correct the threat model's descriptions of narration retention and live claim checks so readers can identify the private data and controls. The touch gate passed, but the document overstates retention and lists live checks as unbuilt. `.oss-scanner/threat_model.md:744`, `.oss-scanner/threat_model.md:792`, `src/autobook/pipeline/review_file.py:802`, `src/autobook/pipeline/decide.py:876`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | PASS | CLI tests exercised pending and empty queues, ledger-load refusal, `--check` with unchanged staging, and release and reuse of a claim within one file. `tests/test_review_candidates.py:124`, `tests/test_review_candidates.py:571`, `tests/test_review_candidates.py:917` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN | Confirm merged and closed or rejected work by affected path before accepting overlap risk. The brief records searches for five files and identifies #32 and #194. The target's single synthetic base commit could not corroborate that search or cover the remaining paths. `brief.md:51` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether to ship rendering and decision recording together for the pending queue, with the configuration requirement and the new approval and claim semantics, and track the remaining settlement and trade cases once #127 and #128 land. This determines what drivers and users can rely on from #299. `brief.md:89`, `brief.md:100`, `brief.md:103` |

### Evidence details

- Held-match probe used the existing criterion 12 fixture with two identical entries. Saving the full review recorded a match approval. Saving the same review with just its header and comments kept the approval status and chosen identity, while the SQL approval lookup returned an empty set. C32 requires that review to hold the approval in both cases. `tests/test_review_candidates.py:807`, `tests/test_review_candidates.py:866`, `docs/design/specs/review-file/v1.md:2675`
- The local run used Python 3.13 with pytest and Beancount. The boundary and review privacy suites passed all 98 tests. The docs checks, typos and changed-file Ruff checks passed. The local Ruff 0.15.0 reported differences in two untouched tests when run over the whole tree. The frozen nox gate used pinned Ruff 0.14.2 and passed the full checks, including 4,497 tests on Python 3.14. Local collection skipped the optional Fava tests. The full nox log includes those tests, and the container log records 4,509 collected tests. `gate-logs/C4-ci.log:14`, `gate-logs/C4-ci.log:55`, `gate-logs/C4-ci.log:144`, `gate-logs/C4-testenv-collect.log:41`

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 299 (advisory)

Verdict: the red→green evidence holds. The fix is refuted on one narrow point, a false refusal that contradicts G2. Several criteria the brief names are implemented but have no test.

I re-ran the proof in a scratch environment (Python 3.14, beancount 3.2+). `tests/test_review_candidates.py` gives 54 passed with the patch, and 51 failed / 3 passed with the same tests on the base source. Mutants and probes ran on scratch copies, not on the target. Each mutant named below survived alone against the six most related test modules (866 tests), and all seven together survived the rest of the suite too: 4475 passed, the same as the unmodified copy (`tests/test_import_boundary.py` left out, since my copy lacked files it needs).

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/decide.py:893`, `src/autobook/pipeline/correlator.py:774-783` (cause: `:249-250`): **`decide` refuses a legal `m` or confirming `a`, and gives a false reason.** `free_entries` returns `[]` as soon as *any other* content in the window is "unclear", so a clean entry is refused because of an unrelated duplicate. Both cases below were reproduced through the commands.
  - **On M:** entries `first` and `second`, lines SHOP ONE and SHOP TWO. `m` for SHOP ONE on `second` is recorded, then the user books an identical copy of `second`. A **new** review shows `first` on its own line. `m` for SHOP TWO on `first` exits 5 with "another row already claims the matched entry".
  - **On A:** the same happens with `a` confirming a match that `propose` had recorded. The other row's entry gained a copy, not this one's.
  - **Why it is wrong:** `first` resolves to one entry, has the fingerprint shown, passes the predicate, and no row claims it. That is all G2 asks (`docs/design/specs/review-file/v1.md`, G2). G2 also says it does *not* check that a match is the row's only candidate, since `apply` does. The "unclear → none" rule suits the automatic search, not an entry the user picked.
  - **Fix:** judge "unclear" only for the content of the entry being taken, and add this case as a test.

- NEEDS-HUMAN [impl] — `tests/test_review_candidates.py:611`, `:628`: **criterion 8 is only partly tested.** It requires that a *create* over a lost match is refused, and that giving the match up with `s` raises the `revision`. The module tests only `m`, `a` as a confirm, and `?`. Two mutants survive:
  - `_check_lost` (`src/autobook/pipeline/decide.py:839`) no longer refusing creates;
  - no new revision for `skip`/`reject` (`decide.py:929`).

  The shipped code does both correctly in my probes: `a` with `Expenses:Fun` typed over a lost match is refused, and `s` and `x` raise the revision. Add those as tests.

- NEEDS-HUMAN [impl] — `tests/test_review_candidates.py:516`, `:555`: **two parts of G2's new ledger check have no test.** Making `_Ledger.fits` always true (`decide.py:281`), or removing the `ledger.free` check (`decide.py:893`), leaves every test green. No test contains the message "the matched entry no longer fits the line". Neither mutant is equivalent:
  - **`fits`:** a bookmark written after the review now accounts for the entry; the confirm must be refused.
  - **`free`:** another row claims the entry by content hash, and the entry has since gained an `autobook-id`; `m` on it must be refused.

  `test_an_entry_another_row_claimed_since_is_refused` passes through the staging check `_check_claims` alone, so it is no evidence for the ledger half.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:967`, `:1192`, `src/autobook/pipeline/correlator.py:898`: **three rules of what `review-file` shows have no test.** Each of these mutants also survives:
  - ignoring a proposed split's postings, so its own-account legs are never searched (R3: "summed per account and currency"). With a 4.00 leg to B, the entry found in B disappears from the review;
  - passing no validated claims to the transfer screen (the brief: "only a validated claim hides an entry");
  - `copies=False`, so the offered-match comment could recommend an `m` that G2 refuses (the spec's *A copy of the entry*).

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:1184`: **the review says "already in the ledger" of an entry that is not there.** `in_ledger` is true whenever no `m` line holds the match, which includes a *lost* match. Reproduced: `propose` matches a line, the user deletes the entry, and `review-file` prints "already in the ledger: typing an account and marking it a would book it twice" with no candidate line. Nothing would be booked twice, and `decide` refuses that `a` by G4 with a different reason. The brief also says this interim comment "goes". The command now has the ledger loaded, so it can tell a lost match from one the bookmark hides. For a lost match it should say to run `autobook propose`.

## For the sign-off, no action asked

- `check-gates.json`, row C4-verify: "610 of 1275 failed" overstates the evidence. `gate-logs/C4-verify.log` has 556 `SystemExit: 2` lines, and the base rejects the new `--config` option that the edited older tests now pass. The meaningful red is the 51 of 54 in the new module, which fail inside the test bodies. The 3 that pass on the base are the guards for criterion 13 and for criterion 14's empty queue.
- `tests/test_propose_classify.py:260` (`before_searches`) sets a review's `baselines` to `{}` with SQL. Ten call sites in `tests/test_fx_gate.py` and `tests/test_propose_typed_over.py` use it, for example `test_fx_gate.py:2392` and `:2447`, on withdrawn and replaced approvals. Those tests now cover reviews written before the upgrade, not the ones the command writes today.

## Attempted and not refuted

- A source account the ledger no longer opens; a rule that books into the source account itself.
- Narrations that are empty, 70,000 characters long, or hold control or bidirectional characters.
- Entries with a price, a second currency or sub-cent amounts; entries that share one `autobook-id`, identical or not.
- G3's exception over an own account and over an account the FX-leg gate holds: the comment and `decide` agreed.
- Creating over candidates whose entries were edited or deleted since the review.
- The store lock held while the ledger loads: `propose` already does the same.

<!-- pdca:leaf-complete -->

### Advisory — security-review

Attacker-reachable inputs this diff touches: ledger entries as loaded (narrations, account names, amounts, `autobook-id`; written by the user, other tools or plugins), now copied into the review file and `reviews.baselines`; the saved review file (`a` and `m` on rows with candidate lines are now recorded); and OFX lines (a counterparty chooses their number and amount), which now multiply with the matching ledger entries.

Method: I read the patch against the target source and ran synthetic probes through `cli.main`, using the patch's own test world. `tests/test_review_candidates.py` passes here (54 passed).

## Findings

- NEEDS-HUMAN [impl] — **High once `apply` (#38) exists; staging only today** ("a row is booked twice"). `src/autobook/pipeline/review_file.py:622` (`_comments`), `src/autobook/cli.py:141`. **A row whose entry was booked after `propose` gets no warning, and `a` approves a second booking.**
  - **Input and who controls it:** the ledger. No attacker is needed: the user books the line by hand between `propose` and `review-file`.
  - **What goes wrong:** staging still holds the classifier's proposal and no match. The row therefore looks like a normal proposal with one exact candidate under it. On a matched row `a` confirms the entry; here `a` creates beside it. The only difference is `(none)` against an account name in the account column. The `--help` text says entries stand there "to confirm with `a` or to choose with `m`, or that `a` would book beside", without saying how to tell which applies. The existing warnings (`_may_be`, `_IN_LEDGER`, the offered-match comment) all depend on a staged match or `match_held`, so none is written.
  - **Why the later check does not catch it:** proposal 0005 §10.3 has `apply` queue an ordinary create when the user booked the entry after the proposal. A create over *shown* candidates is instead compared with the shown set. This patch records the entry in `shown.exact`, so that comparison would find no difference.
  - **Shown by:** in the test world, `world.spent("GROCER ONE")`, then `world.paid("by hand")` with no second `propose`, then `review-file`. Output:
    ```
    #   rule grocer
    JKXXBS                ?   2026-01-05  -10,00 EUR  Expenses:Food  SYNTHETIC SHOP
    JKXXBS.m4bfdec9296b7  -   2026-01-06  -10,00 EUR  Expenses:Food  by hand
    ```
    Saved with `a`, `decide` exits 0 with no notice. The row is `approved` with `approved_account` `Expenses:Food`, and `approved` is `{"decision": "create", "match": null}`.
  - **Suggested fix:** where a kind `m` line stands under a row that `a` would create, and no queue reason or other comment already says so, write a fixed comment that `a` books the line again, and how to match instead (run `propose` again, or `m` where it is offered). Make the help text say when `a` confirms. No test in `tests/test_review_candidates.py` covers an entry added after `propose`, so add one.

- **Low** (the severity scale has no exact entry; it breaks *Each failure stops at its own level*). `src/autobook/pipeline/review_file.py:1197`. **One ledger entry the file cannot show blocks the review of every row.**
  - **Input and who controls it:** a ledger entry, from the user, an importer or a plugin.
  - **What goes wrong:** the refusal of an unshowable *staged* row is older than this patch, but the patch lets a ledger entry trigger it. The message blames "the staged row", so the user is not told to look in the ledger.
  - **Shown by:** an entry that moves `A -10.00 EUR` and also has a pair of USD postings of 1 followed by 110 zeros, with two pending lines, only one of which matches it. `review-file` exits 2 with "the staged row AB-… cannot be shown", and the unrelated row cannot be reviewed either. The input is contrived; naming the entry as the cause would be enough.

- **Low** (no exact entry in the scale; resource use out of proportion to the input). `src/autobook/pipeline/review_file.py:892`, `src/autobook/pipeline/correlator.py:766`. **The file grows with lines × matching entries, and over 4 MiB the whole review is refused.**
  - **Input and who controls it:** the number of equal-amount lines (a counterparty can send many tiny payments) times the equal-amount entries already in the ledger within ±5 days. Claims do not reduce the number, by design.
  - **Shown by:** N lines of -0.01 EUR beside N such entries gives 0.17 MB at N=50, 0.69 MB at 100 and 1.55 MB at 150. At N=250 `review-file` exits 2 ("would be larger than `decide` reads"), and no pending row can be reviewed.
  - **Limits:** it fails closed and books nothing. It also needs the matching entries to be in the ledger already, so I do not ask for a change in this patch. A per-row cap would conflict with "an approval binds only to entries the file shows".

## Checked, no finding

- **Forged rows through a narration:** line breaks, bidi controls, ESC and U+2028 are replaced with U+FFFD; a 9,000-character narration was accepted by `review-file` and `decide`. No probe narration produced an extra row or shifted a column.
- **Entry swapped, edited, copied or claimed between review and `decide`:** `_check_entry` needs the identity to resolve in the whole ledger with the fingerprint shown, then the match predicate, then the claims as they stand after the whole file. Copies with the same `autobook-id` are counted one by one, so they do not pass as a single entry.
- **Lost match and G3's exception:** `_only_offered` accepts when the shown entry has changed or gone. That looks like a bypass, but specification R4 (C234) requires it, and the lost-match check still runs first.
- **What an approval is bound to:** it comes from the review record, not the file or a new search. `record_approvals` clears it in every other review.
- **Money:** `_units` uses `Decimal` and integers only; an amount with 23 decimal places was shown exactly.
- **Privacy:** the new refusals quote no memo, narration, account or amount. Ledger texts reach only the review file and the private staging store, and the threat model now says so. No model or network path is touched.
- **Store binding:** `review-file` checks the owned file before it loads the ledger or records a review.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Resolve whether #299 should follow the current restrictions on `m` for ambiguous single-currency rows and show claimed entries there. The issue's wording differs from the spec, and create approvals depend on the claim-blind set. `brief.md:99`, `brief.md:102`, `docs/design/specs/review-file/v1.md:232`
- [ ] C5 Causal adequacy — Preserve the approval when a saved review omits a held-match row. The focused probe returned exit 0 and kept the chosen row approved, but removed its approval evidence, violating C32. `src/autobook/pipeline/review_parser.py:1002`, `src/autobook/pipeline/decide.py:934`, `docs/design/specs/review-file/v1.md:2675`
- [ ] T5 Judgment — Confirm merged and closed or rejected work by affected path before accepting overlap risk. The brief records searches for five files and identifies #32 and #194. The target's single synthetic base commit could not corroborate that search or cover the remaining paths. `brief.md:51`
- [ ] Validation — fitness-to-purpose — Decide whether to ship rendering and decision recording together for the pending queue, with the configuration requirement and the new approval and claim semantics, and track the remaining settlement and trade cases once #127 and #128 land. This determines what drivers and users can rely on from #299. `brief.md:89`, `brief.md:100`, `brief.md:103`
- [ ] `src/autobook/pipeline/decide.py:893`, `src/autobook/pipeline/correlator.py:774-783` (cause: `:249-250`): **`decide` refuses a legal `m` or confirming `a`, and gives a false reason.** `free_entries` returns `[]` as soon as *any other* content in the window is "unclear", so a clean entry is refused because of an unrelated duplicate. Both cases below were reproduced through the commands.
- [ ] `tests/test_review_candidates.py:611`, `:628`: **criterion 8 is only partly tested.** It requires that a *create* over a lost match is refused, and that giving the match up with `s` raises the `revision`. The module tests only `m`, `a` as a confirm, and `?`. Two mutants survive:
- [ ] `tests/test_review_candidates.py:516`, `:555`: **two parts of G2's new ledger check have no test.** Making `_Ledger.fits` always true (`decide.py:281`), or removing the `ledger.free` check (`decide.py:893`), leaves every test green. No test contains the message "the matched entry no longer fits the line". Neither mutant is equivalent:
- [ ] `src/autobook/pipeline/review_file.py:967`, `:1192`, `src/autobook/pipeline/correlator.py:898`: **three rules of what `review-file` shows have no test.** Each of these mutants also survives:
- [ ] `src/autobook/pipeline/review_file.py:1184`: **the review says "already in the ledger" of an entry that is not there.** `in_ledger` is true whenever no `m` line holds the match, which includes a *lost* match. Reproduced: `propose` matches a line, the user deletes the entry, and `review-file` prints "already in the ledger: typing an account and marking it a would book it twice" with no candidate line. Nothing would be booked twice, and `decide` refuses that `a` by G4 with a different reason. The brief also says this interim comment "goes". The command now has the ledger loaded, so it can tell a lost match from one the bookmark hides. For a lost match it should say to run `autobook propose`.
- [ ] **High once `apply` (#38) exists; staging only today** ("a row is booked twice"). `src/autobook/pipeline/review_file.py:622` (`_comments`), `src/autobook/cli.py:141`. **A row whose entry was booked after `propose` gets no warning, and `a` approves a second booking.**
- [ ] **The claim filter contradicts 0005 for destination searches, and can hide the entry a create needs approval for.** The brief says one function returns "the entries each screen found, after claims and the bookmark (on M: without the claims)", for every screen.
- [ ] **"Use the same searches … do not write a second set of rules" may not be able to satisfy criterion 3.** The scope is limited to "the searches and the screen that #320 runs". In the target, `match_existing` says every line of a multi-currency source "is queued, needs no search and claims nothing" (`correlator.py:106`, and the `continue` after `:119`). If #320's request follows that contract, no search exists for M's lines, and M is the only account where the brief tests a successful `m`. The brief should say whether #320 requests searches for M, and if not, make adding them an explicit part of this slice.
- [ ] **The transfer screen has the same gap for the rows this slice newly makes approvable.** `screen_creates` screens only rows the pairing left create-eligible ("No other row is screened", `correlator.py:534`; `_creates`, `:580`). `correlate_transfers` does not decide a row without postings that nothing queues (`:333`). Ambiguous rows, M rows and `(none)` rows can therefore reach `a` with no transfer result. 0005 §7 requires every created row to be checked "against its baseline, an empty one included" (`0005:1379-1384`), and `v1.md` R3 distinguishes a screen that found nothing from one with no member. Criterion 2 asserts only `shown.exact`, so the omission would pass. State which members of `shown` each kind of row must have, and assert `transfer` in criteria 2 and 3.
- [ ] **Criterion 5 passes without the R2 rule it names.** Two identical entries under a line of A give the offer `no_chosen_match`. `_check_m` then refuses `m` with "`m` is not offered on this line" (`review_parser.py:782`) before it reaches the identical-entries check (`:784`). The criterion names no account. It must require M and check the refusal reason.
- [ ] **Criterion 8 has the same problem.** A line of A with an old `search` match and one other ordinary candidate already refuses `m` under `no_chosen_match` (C88, C225), whether or not #292's rule is implemented. A line of M never gets an automatic match (`correlator.py:106`). The scenario must use a row where `m` is otherwise legal, for example an A row whose other candidate has `fx_offered` `true`, and must check the reason. The brief also never states "the rule of #292" or "#293's exception", although it says "Do reads only this file". Both should be written out.
- [ ] **Criterion 7 is ambiguous for `a`.** It refuses when "the entry of the `a` or `m`" was edited, deleted or copied, "(G2)". G2 covers only outcomes that record a `match` or a `confirm` (`v1.md:952`). For an `a` that creates over candidates, R3 binds the set "never recomputed from the ledger at `decide` time" and leaves the check to `apply`. As written, Do could refuse valid creates. Say "an `a` that confirms", and add the counter-case: a create over candidates that changed after the review is accepted with the shown set.
- [ ] **Criterion 14 leaves the empty queue undecided, and an existing test depends on it.** It says a missing configuration gives exit 2. `tests/test_rules_accept.py:3114` calls `cli.main(["review-file"])` and expects exit 1, "nothing to review". Loading the configuration first, "as `decide` does", would return 2 there unless that test supplies a configuration. Other tests call the command with no `--config` too (`tests/test_decide.py:156`, `tests/test_review_file.py:1007`, `tests/test_store_binding.py:347`). The brief should fix the order of the empty-queue and configuration checks, and say which existing tests may be changed and how. *Impact* mentions only "a driver".
- [ ] **Criterion 13 cannot be checked literally.** It says "every line of the file is byte for byte what the base writes", but the header line carries a fresh ULID on each run (`staging.new_ulid`, `staging.py:1359`), and the test module has no base output to compare with. Name the method: a fixed review ID, and either a literal expected file or a comparison with `write_review_file` over the same rows without candidates.
- [ ] **Criterion 2's "`a`, with the proposed account" assumes a proposal that the target does not promise.** `MatchResult` says only a line with no match is left to classification (`correlator.py:82`), so an ambiguous row may show `(none)`, as the brief itself expects for the matched row in criterion 1. `a` on `(none)` aborts (0005 §8.1). Either confirm that #320 classifies ambiguous rows, or have the test type an expense account.
- [ ] **Criterion 12 tests a state the command cannot produce in this slice.** The brief puts "Listing `approved` rows again" out of scope and keeps `staging.pending_queue`, which selects only `pending` rows. Pre-marked and held chosen matches arise only for `approved` rows, so the criterion needs reviews built by calling the renderer directly. That also contradicts the opening rule that the module works through `propose`, `review-file` and `decide`. Either move it out with the re-listing work, or justify it as needed now and state that it is a unit-level guard.
- [ ] **This is close to two changes in one patch.** One is `review-file` gaining a configuration, a ledger load, plugin execution and candidate output. The other is `decide` gaining ledger-side G2/G3 checks and a new write path into `reviews.baselines`. There are 14 criteria, most with several cases, at difficulty "high", on what the brief itself calls a hard rule. The first half can land alone, because `decide` already refuses files with candidate decisions. But it also refuses any listed row that has candidate lines, even one left at `?` (`decision.candidate_lines`, `decide.py:643`), so a split would have to relax that check. The human should choose between splitting and accepting the size.
- [ ] **`Depends on: 317` does not resolve.** `dependency-state.json` has `"317": {"exists": false, "state": null}`. The brief admits this and holds the bundle on it, so it cannot start. The justification it quotes, that the tracker says #317 "must land with or before #299", is in neither `notes.json` nor `sources/`; the issue's own line is "**Depends on:** #320, #206, #208". Criterion 10 needs only that the row stays `pending` with the edit kept, which `decide` does itself. Cite where the quote comes from, or make this an ordering note instead of a hard prerequisite.
- [ ] **#318 and #319 are assumed but not declared.** The header says "The wave base also holds #318, #319, #320, #317, #292 and #293", while `Depends on` lists only 292, 293, 317 and 320. If the first two are needed, declare them; if they arrive through another bundle, say which. The declared bundles that exist are only `PLANNED`, so nothing the brief says about their behaviour can be checked yet. Do's first check covers `matched_entry`, C227 and C230, but not #320's search request or #317.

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C5 Causal adequacy — Preserve the approval when a saved review omits a held-match row. The focused probe returned exit 0 and kept the chosen row approved, but removed its approval evidence, violating C32. `src/autobook/pipeline/review_parser.py:1002`, `src/autobook/pipeline/decide.py:934`, `docs/design/specs/review-file/v1.md:2675`; `src/autobook/pipeline/decide.py:893`, `src/autobook/pipeline/correlator.py:774-783` (cause: `:249-250`): **`decide` refuses a legal `m` or confirming `a`, and gives a false reason.** `free_entries` returns `[]` as soon as *any other* content in the window is "unclear", so a clean entry is refused because of an unrelated duplicate. Both cases below were reproduced through the commands.; `tests/test_review_candidates.py:611`, `:628`: **criterion 8 is only partly tested.** It requires that a *create* over a lost match is refused, and that giving the match up with `s` raises the `revision`. The module tests only `m`, `a` as a confirm, and `?`. Two mutants survive:; `tests/test_review_candidates.py:516`, `:555`: **two parts of G2's new ledger check have no test.** Making `_Ledger.fits` always true (`decide.py:281`), or removing the `ledger.free` check (`decide.py:893`), leaves every test green. No test contains the message "the matched entry no longer fits the line". Neither mutant is equivalent:; `src/autobook/pipeline/review_file.py:967`, `:1192`, `src/autobook/pipeline/correlator.py:898`: **three rules of what `review-file` shows have no test.** Each of these mutants also survives:; `src/autobook/pipeline/review_file.py:1184`: **the review says "already in the ledger" of an entry that is not there.** `in_ledger` is true whenever no `m` line holds the match, which includes a *lost* match. Reproduced: `propose` matches a line, the user deletes the entry, and `review-file` prints "already in the ledger: typing an account and marking it a would book it twice" with no candidate line. Nothing would be booked twice, and `decide` refuses that `a` by G4 with a different reason. The brief also says this interim comment "goes". The command now has the ledger loaded, so it can tell a lost match from one the bookmark hides. For a lost match it should say to run `autobook propose`.; **High once `apply` (#38) exists; staging only today** ("a row is booked twice"). `src/autobook/pipeline/review_file.py:622` (`_comments`), `src/autobook/cli.py:141`. **A row whose entry was booked after `propose` gets no warning, and `a` approves a second booking.**. Deferred, not addressed here: 15 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 13 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
