# Result — issue 317 / propose-again-with-typed-account

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: When the user types another account over a proposed one and `decide` cannot approve that yet, the next `autobook propose` proposes the row with the typed account, after the same checks as any proposal. The next review shows that account, and `a` approves it unchanged. Today every review shows the old proposal again.
- Success criterion: A new test module runs `autobook propose`, `review-file` and `decide` (through `cli.main`) on synthetic statements, a synthetic ledger, rules file and configuration under `tmp_path`, and reads staging with plain SQL. A and B are EUR sources, M is a source with EUR and GBP. Rule R books line X of A to `Expenses:Food`. A **kept edit** is a `pending` row whose `human_correction` holds a `saved` destination. *Falsifiability* says how a test makes one.
  1. **Proposed again.** B is typed over on X and the edit is kept. After the next `propose`, X is `pending` and `create` with `proposed_account` = B and a higher `revision`; `method`, `rule_id` and `human_correction` are unchanged. `review-file` shows B with `?` and no `rule` comment. `a` on it, unedited, gives `approved` with `approved_account` = B.
  2. **An older review.** The review written before that `propose` exits 3 in `decide`, and nothing is recorded.
  3. **The correction is kept, and counted once.** From the first `decide` through the approval in 1, `rule_corrections` holds 1 for R. After the approval `human_correction` still holds `proposed` = `Expenses:Food` and `saved` = B, `Store.rule_corrected(R)` still returns the row, and `decide.corrected_rows` returns it with destination B.
  4. **Stable.** Another `propose` with nothing changed changes no column of any proposal (`ts` aside), no reservation and no count. The same holds for X after R gets another target, and after R is removed.
  5. **Transfers.**
     - B's matching line Y, which a rule books to an expense account, is staged: X is `create` with a reservation in `transfers_pending`, and Y is `queue` with "pending transfer".
     - The ledger holds an entry whose `autobook-id` is the proposal ID of an `applied` row of B, which moves A and B at another amount than X's: X is `queue` with "transfer amounts disagree", and B is still its `proposed_account`.
     - M is typed over instead of B: X is `queue` with the base's "account has more than one currency" and holds no reservation, and M is still proposed.
  6. **An entry that fits X in A.** The second point was settled by the human (*Open questions*, 3).
     - It also moves B: X is `match_existing` with that entry, as on the base, and `human_correction` stays. After the entry is deleted from the ledger, the next `propose` proposes B again.
     - It moves an expense account and not B: X is `queue` with a fixed reason that says the ledger already holds an entry of this amount, with B proposed and `matched_entry` and `match_source` NULL. This also holds where X was matched to that entry before B was typed over. Another line of A that fits the entry is matched to it in the same run.
     - From there, the expense account of that entry is typed over B. Where that edit is **kept**, the next `propose` matches X to the entry. Where `a` approves it at once (the review holds no `shown`), X is an approved create, as on the base: a guard that pins the known limit.
     - Two entries fit: "ambiguous match", with B proposed.
  7. **How the edit ends or changes,** each starting from X proposed with B:
     - `Expenses:Food` typed back, in a review that holds `shown` for X: X is `pending`, `human_correction` holds no `saved`, and the next `propose` classifies X like any row (after R got another target: the new target) and sets the column to NULL. In a review without `shown`, X is `approved` with `Expenses:Food`, `human_correction` holds no `saved`, and neither `corrected_rows` nor the numbers of a stale R count the row. Neither counts a correction.
     - After that approval of `Expenses:Food`, **the same review is saved again** (one test each):
       - with `?`: X is `pending` with the edit to B kept, and the next `propose` changes nothing;
       - with `a` and B unedited: `approved` with B, `proposed` = `Expenses:Food`, `saved` = B, and `corrected_rows` returns it. The count stays 1;
       - with C typed over and `a`: `proposed` = `Expenses:Food`, not B, and `saved` = C. The count is 2.
     - Another account C typed over: `human_correction` holds `proposed` = `Expenses:Food` and `saved` = C. Where that edit is kept too, the next `propose` proposes C. The count for R is then 2.
     - `a`, and then the same review with `?`: X is `pending` again with the edit to B still kept, the count is unchanged, and the next `propose` changes nothing. With C typed over and approved first, `?` brings back the edit to B, and the count stays 2.
     - `s`: `skipped`, with the edit and the count unchanged.
     - A `kind: trade` rule is added that matches X: X is a trade line as on the base, and `human_correction` is NULL.
  8. **An account that can no longer be booked.** B is closed before X's date: X is `queue` with the engine's `account-not-open`, and B is still shown. After B is open again, X is `create`.
  9. **A split the user wrote,** one part to B: the next `propose` stores those parts in `proposed_splits` with `create_split`. `review-file` shows `(split)` with the posting lines, and `a` on it, unedited, approves the same parts.
  10. **Nothing was proposed before** (`(none)`), and B is typed over: as in 1, with `proposed` = `null` in `human_correction`, and no rule is counted.
  11. **An edit on a matched row.** X is matched as in 6, first point, with the edit to B on record. Each of these leaves B on record, and once the entry is deleted, the next `propose` proposes B:
     - C is typed over the shown `(none)` and approved, and then the same review is saved with `?`.
     - The match is confirmed, and then the review is saved with `?`. No review shows a match before #299, so the test records the confirm through `decide.record`, as `_record` in `tests/test_decide.py:313` does.
     - `s` leaves `saved` = B. (The row stays `skipped`; the test ends there.)
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: That `propose` proposes a row that has a kept edit with that edit; that `decide` keeps the record of what the classifier had proposed; what `review-file` shows of such a row; and the documents below. / out of scope: showing candidate lines and recording `shown` (#299); the FX-leg gate (#128) and the trade screens (#127); returning `skipped` rows to review (#279); `x` (#303); the writer, and what `undo` leaves on a row (#38); any schema change; any change to `correlator.py`, the reader or the rules engine; any edit to 0005 or to the review-file specification.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took 2 seconds
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (59 of 59 failed), green with it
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

Review of #317, which carries a destination kept by `decide` into the next `autobook propose` so the user can review and approve it without retyping.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the merged and closed prior-art search for the affected production paths — brief.md:65 records the path search and names #225 and #251, but the supplied target has one snapshot commit and no remote with which to corroborate it. The retention and approval requirements are testable (docs/design/specs/review-file/v1.md:679). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed and the new tests retained, 59 tests failed in their bodies. The CLI reproduced the original expense destination replacing the kept savings destination (tests/test_propose_typed_over.py:263). |
| C3 Change | PASS | The existing proposal transaction updates staging and invalidates an older review when the proposal changes. The affected path stays within the CLI pipeline and staging boundary (src/autobook/cli.py:540, src/autobook/staging.py:1423). |
| C4 Verification (red→green) | PASS | Restoring the patch made all 59 focused tests pass locally, including stale-review refusal and unchanged approval. The frozen nox gate and container collection also passed (tests/test_propose_typed_over.py:273, gate-logs/C4-ci.log:138, gate-logs/C4-testenv-collect.log:41). |
| C5 Causal adequacy | PASS | A kept edit survives rule changes, and the next proposal can be approved without charging the rule again. The patch addresses the missing reproposal path directly and exercises withdrawal and restoration (src/autobook/pipeline/disposition.py:377, tests/test_propose_typed_over.py:278, tests/test_propose_typed_over.py:667). |
| T1 Structure | PASS | The kept edit fits the existing correction record and disposition flow. A fresh review asks for approval without attributing the user's destination to a rule or model (src/autobook/staging.py:593, src/autobook/pipeline/review_file.py:780). |
| T2 Shape | PASS | The threat model covers the matching exception and its duplicate-booking consequence. The independent diff check confirmed the model changed with the sensitive paths (.oss-scanner/threat_model.md:630, gate-logs/T2-threat-model.log:10). |
| T3 Runtime | FAIL | Equal-amount kept edits trigger repeated searches even when their date windows are disjoint. With 512 synthetic lines and a real Beancount ledger, the matcher examined 131,328 lines across 512 passes in 5.19 s, compared with 512 lines in one pass in 0.04 s on the ordinary path (src/autobook/pipeline/disposition.py:760, src/autobook/pipeline/disposition.py:842). |
| T4 Contribution | N/A | `pr-description.md` is drafted after Check. The contribution gate deferred its audit of the PR description and commit message to publish (gate-logs/T4-contribution.log:10). |
| T5 Judgment | NEEDS-HUMAN | Sign off on the planned exception to the single-match rule — a same-amount entry that misses the typed destination leaves an approvable queue, so the warning may be all that stands between the user and a second booking until #299 and #38 (tests/test_propose_typed_over.py:408, .oss-scanner/threat_model.md:636). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the next review gives bookkeepers enough context to approve a retained edit and understand a ledger conflict — the CLI run confirmed the destination appears under `?`, approval preserves it, and the conflict displays a warning. The tests seed the search record that #299 will produce and exercise the current CLI (tests/test_propose_typed_over.py:95, tests/test_propose_typed_over.py:268, tests/test_propose_typed_over.py:408). |

The disposable target matched the supplied patch, and the reverse-apply check passed again after restoration. The focused run used Python 3.14 and the real pytest, Beancount and scikit-learn packages. Independent Ruff formatting and lint, mypy, docs checks, typos and the runtime licence scan passed. Host collection found 4,232 tests. The broader local run recorded 4,099 passes, one Fava module skip, and socket permission failures in Paperless tests. The frozen nox run exercised 4,220 tests successfully, including checks whose dependencies or permissions are limited on the review host. The frozen container gate built the book image and collected tests. Local Docker access was denied. (gate-logs/C4-verify.log:10, gate-logs/C4-verify.log:1542, gate-logs/C4-ci.log:138, gate-logs/C4-testenv-collect.log:10)

The runtime probe used one matching ledger entry per line, dated 14 days apart. Each rejected entry moved an expense account instead of the saved destination. At 128, 256 and 512 lines, the edited path searched 8,256, 32,896 and 131,328 lines respectively. The retry groups by source, currency and amount, so the amount alone causes reprocessing within a source and currency even when no later line could take the released entry. (src/autobook/pipeline/disposition.py:768, src/autobook/pipeline/disposition.py:842, src/autobook/pipeline/correlator.py:436)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 317, round 3 (advisory)

**Result:** the core claim holds. I could not refute the red→green evidence. I found two implementation defects at the edges of the fix, and one small comment regression that needs no action by itself.

## Findings

- NEEDS-HUMAN [impl] — **`src/autobook/pipeline/disposition.py:803` (guard at `:804-807`): a kept edit is queued as "ambiguous match" over two entries that both move the typed account and that other lines already match. Its transfer is then not paired.**
  - The second search runs over `decided`, which leaves out every match of this run. The `continue` that lets such a row go on ("it moves the typed account, but another row has it, as for any row") needs `match.candidate`. With two such entries the search returns no candidate, so the guard does not apply.
  - **Failing case, run against the patch:**
    - A has lines of -10.00 on the 3rd and 8th, and X on the 10th with a kept edit to B.
    - The ledger holds A→B entries of 10.00 on the 6th and 9th.
    - B's statement has +10.00 on the 3rd, 8th and 10th. A rule books the last one, Y, to `Expenses:Food`.
    - The four earlier lines are all `match_existing`, so both entries are taken.

    | | X | Y | Reservation |
    |---|---|---|---|
    | Kept edit to B | `queue`, "ambiguous match" | `queue`, "counterpart not bookable" | none |
    | Same data, but a rule proposes B | `create` | `queue`, "pending transfer" | held by X |
    | Kept edit, only one earlier transfer | `create` | `queue`, "pending transfer" | held by X |

  - The reason shown to the user is false, because neither entry is free. It also contradicts the patch's own text at `docs/design/architecture/05-building-block-view.md:1656`. X and Y can both be marked `a` in that one review; `decide` accepted both (exit 0).
  - **Possible fix:** in that second search, keep the claims of this run's matches whose entry moves the typed account, and leave out only the others. I tried this in a scratch copy: the case above then gives `create`, "pending transfer" and the reservation, and `test_propose_typed_over.py` and `test_propose_correlate.py` still pass (167).
  - `tests/test_propose_typed_over.py:448` covers two taken entries only where neither moves B. Add the case where both do.

- NEEDS-HUMAN [impl] — **`src/autobook/pipeline/decide.py:434-435`: withdrawing a repair turns `kept_edit` into `saved` on a row that is `applied`, and the next rebind then loses the edit and `proposed`.**
  - `withdraw_repair` sets the status to `applied`, so the result is not a kept edit. By the brief ("whenever it decides such a row and the result is not itself a kept edit") and the module docstring, the member must stay `kept_edit`. `_edit_history` (`:420-421`) reads `saved` only on a `pending` row, so it finds no history afterwards.
  - **Failing case**, from calling `_changes` and `_carried` in sequence on an `applied` matched row with `{"proposed": Food, "kept_edit": B}`:
    1. `rebind` keeps both members.
    2. `withdraw_repair` gives `{"proposed": Food, "saved": B}` with status `applied`.
    3. A second `rebind` leaves only the three rebind members.
    4. A second `withdraw_repair` gives NULL.
  - No command reaches this today, because `applied` rows and rebinds need #38 and #299. `decide.record` accepts these decisions already, and the patch handles `withdraw_repair` explicitly.
  - **The tests do not see any of the rebind carry-over.** Each of these three mutations passes `test_propose_typed_over.py`, `test_decide.py` and `test_propose_correlate.py` (274 tests):
    - `withdraw_repair` removed from the condition at `:434`;
    - `_rebind(row)` replaced by `{}` for `reject` at `:442`;
    - the branch at `:446-447` limited to matches, so that a rebind drops the record.
  - The brief requires that a rebind keeps `proposed` and `kept_edit`. Only a confirmed match is tested (`tests/test_propose_typed_over.py:933`). A rebind and its withdrawal need a test through `decide.record`.

- **Note, low, not worth a round by itself:** `src/autobook/staging.py:612`. `holds_typed` is true as soon as an edit is kept, also before `propose` has proposed it. If `review-file` runs in between, X still shows `Expenses:Food`, which rule R did propose, but the `rule grocer` comment is gone (`src/autobook/pipeline/review_file.py:792`, `:816`). The base shows it. The reason given at `05-building-block-view.md:1842` ("neither proposed it") is not true in that state. If this is changed, such a row must still never be pre-marked.

## Attempted and not refuted

- **Red→green evidence.** I reran it in a scratch virtualenv with beancount 3.2.3. With the patch, 59 of 59 pass. On an export of the base commit, 59 of 59 fail inside the test bodies, on assertions or on a NULL `human_correction`, with no import or collection error. The tests run the real commands through `cli.main`. The exception is the match confirmation, which goes through `decide.record` as the brief allows.
- **Neighbouring tests.** `test_propose_correlate.py`, `test_decide.py` and `test_propose_classify.py` pass with the patch (354). I did not rerun the full `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **Strength of the new tests.** Seven of 13 mutations were caught: both ordering rules in `_given_up`, counting only typed-over rows, `Store.corrected`, `holds_typed` after an edit is taken back, the every-account rule for splits, and the multi-currency reason. Six survived. Three are the rebind ones above. The others are the `continue` at `disposition.py:805`, the `configured` check at `:813`, and the `rule_id` half of `review_file.py:816`; I found no wrong result behind these three alone.
- **Edit history.** Approving the old account before `propose` runs and then withdrawing brings the edit back, and the count stays 1. Marking `s` after typing the old account back records the account the row shows, as the brief defines `saved`.
- **Single taken entry.** One entry that moves B and is matched by an earlier line leaves X as `create` with its reservation, as for any row.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 317

**Attacker-reachable inputs this diff touches:** the saved review file (item 5: the typed account or split, stored in `human_correction` and now read back by `propose`), and OFX line facts (item 1: amount, date and currency, which decide which ledger entry is searched for and matched). Ledger entries (item 4) feed the same search. No model, paperless or rule-pack input is touched.

## Findings

- NEEDS-HUMAN [impl] — **Medium** (the outcome, a row booked twice, is High on the scale; rated down because the user must still mark `a`, the row is queued, and the writer is not built) — `src/autobook/pipeline/disposition.py:812`: **on a source account that is no longer configured, a kept edit removes the refusal to create beside an entry the gate holds, and nothing replaces it.**
  - **Input and who controls it:** a statement line of A, an account the user typed for it, and an entry already in the ledger that may be the same payment. No attacker is needed: the user removes or renames A in the configuration while the row is pending.
  - **What goes wrong:** the `passed_over` branch is taken before the `held_back` one, so the row never gets `match_held`. The replacement warning, `_NOT_THE_TYPED`, is set only where `line.source_account in configured` (`:813`). Even if it were set, `_disposed` would drop it, because a hold replaces the whole reason (`:590`). The review says only "queued: the source account is not configured", and `a` is accepted.
  - **What it contradicts:** the patch's own threat-model text says "the queue reason is the only warning". The existing text says the search on such a source exists "so that `decide` creates nothing beside one the gate holds".
  - **Reproduced** with the helpers of `tests/test_propose_typed_over.py`: `world.configure(A, B); world.start(); world.keep(B); world.configure(B)`, then book `POUND_ENTRY` (or `ABROAD_ENTRY`) on 2026-01-10, `world.again()`, and mark X `a` in a new review.

    | | `match_held` | Review comment about the entry | `decide` with `a` |
    |---|---|---|---|
    | Without `keep(B)` | 1 | "an entry already in the ledger may be this line, so a is refused …" | exit 5, still `pending` |
    | With `keep(B)` | NULL | none | exit 0, `approved` to B |

  - **Fix:** for a source that is not configured, either keep `match_held` where `held_back` refuses the entry, or show the `_NOT_THE_TYPED` text beside the hold's reason.
  - **Test gap:** the only test of an unconfigured source, `tests/test_propose_typed_over.py:958`, has no entry in the ledger. Add the case above for both entries.

## Checked, no finding

- **Approval without the user:** a kept edit is only proposed. `review_file.py` drops `method` for it, so it is never pre-marked `a`. The new `propose` raises `revision`, and the older review exits 3 (covered by the first test).
- **Silent second booking on a configured source:** an entry that does not move the typed account queues the row with a fixed reason, whichever line comes first. An entry that the gate holds and that does move the typed account still sets `match_held`, and `a` is refused.
- **An entry that moves the typed account but is taken by an earlier line** leaves the row a plain `create` with no warning (I ran this). Rows without an edit behave the same way, and the threat model already lists it under *Limits* ("a new line with an earlier date can take a match nobody has confirmed"), so it is not raised.
- **Money:** split amounts stay integer cents through `load_saved` and `dump_splits`. The new code only compares `Decimal(m.amount)` with zero. No float is added.
- **Privacy:** the new queue reason is fixed text and engine codes, with no account, memo or amount. `human_correction` has `repr=False` in `ProposalColumns`. No new output, log or model path is added. Test data is synthetic.
- **Termination:** each repeat of the search loop needs a refused row, and that row leaves the loop. Extra passes need edits the user typed, so a statement file alone cannot cause them.
- **What was run:** the reproduction and the comparison without an edit, on copies in this sandbox with `beancount` and `scikit-learn` installed. The bundle's own 59 tests were not re-run in full; `gate-logs/C4-verify.log` shows them green with the fix and red without it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the merged and closed prior-art search for the affected production paths — brief.md:65 records the path search and names #225 and #251, but the supplied target has one snapshot commit and no remote with which to corroborate it. The retention and approval requirements are testable (docs/design/specs/review-file/v1.md:679).
- [ ] T5 Judgment — Sign off on the planned exception to the single-match rule — a same-amount entry that misses the typed destination leaves an approvable queue, so the warning may be all that stands between the user and a second booking until #299 and #38 (tests/test_propose_typed_over.py:408, .oss-scanner/threat_model.md:636).
- [ ] Validation — fitness-to-purpose — Decide whether the next review gives bookkeepers enough context to approve a retained edit and understand a ledger conflict — the CLI run confirmed the destination appears under `?`, approval preserves it, and the conflict displays a warning. The tests seed the search record that #299 will produce and exercise the current CLI (tests/test_propose_typed_over.py:95, tests/test_propose_typed_over.py:268, tests/test_propose_typed_over.py:408).
- [ ] **`src/autobook/pipeline/disposition.py:803` (guard at `:804-807`): a kept edit is queued as "ambiguous match" over two entries that both move the typed account and that other lines already match. Its transfer is then not paired.**
- [ ] **`src/autobook/pipeline/decide.py:434-435`: withdrawing a repair turns `kept_edit` into `saved` on a row that is `applied`, and the next rebind then loses the edit and `proposed`.**
- [ ] **Medium** (the outcome, a row booked twice, is High on the scale; rated down because the user must still mark `a`, the row is queued, and the writer is not built) — `src/autobook/pipeline/disposition.py:812`: **on a source account that is no longer configured, a kept edit removes the refusal to create beside an entry the gate holds, and nothing replaces it.**
- [ ] **The design loses the user's edit, and the classifier's proposal, when the same review is decided twice.** Case 7 (first bullet) sets `human_correction` to NULL when `Expenses:Food` is typed back over a row proposed with B. The row's `proposed_account` is still B, and nothing then records that B was the user's or that the classifier proposed Food. A decision does not raise `revision` (only `reject_unverified` does, `src/autobook/pipeline/decide.py:452`), so the same review can be saved again. The brief does not say what happens next:
- [ ] **Two rules for `human_correction` contradict each other where a match is involved.** *In `decide`* says a withdrawal keeps the edit of a row proposed with one, and also "A match the user confirms or chooses still clears the column, as today". Confirm followed by `?` therefore loses the edit, although case 6 keeps it "in case the entry goes away again". There is a second path: *Known limits* says a matched row has its proposal columns cleared. If C is typed over that matched row and then withdrawn, `human_correction` holds only Food and C, and B is stored nowhere. Both end with the classifier replacing a typed account, which the *Invariant* forbids. No criterion covers either path.
- [ ] **The stated way out of case 6, second point, can cause the double booking it is meant to avoid.** The brief says "The way to the match is to type the account that the entry uses." That works only if the new edit is kept for another `propose`. `decide` keeps an edit only where the review holds `shown` and the searches change (`src/autobook/pipeline/review_parser.py:886-892`). The brief itself says `review-file` records no `shown` before #299. Until then, typing the entry's account with `a` is approved at once as a `create`, beside the entry already in the ledger. After #299, an edit between two accounts that are not the user's own still "changes no search, and `a` is recorded as usual" (`docs/design/specs/review-file/v1.md`, R3). Open question 3 warns only about `a` on the typed account, not about this. The brief should correct the claim, test the sequence, and put this risk to the human in question 3.
- [ ] **The criterion depends on a base that does not exist yet.** `dependency-state.json` gives #320 as `PLANNED`. At `57a9443`, `disposition_rows` only raises `NotImplementedError` (`src/autobook/pipeline/disposition.py`). Cases 4 to 6 and 8, the "match again without those rows" loop, and the red reasons given for 1, 2, 5, 6, 8, 9 and 10 describe that unbuilt step, so Plan cannot have seen them fail there. Its two reported runs were on `57a9443`. One quoted text is already unmatched: case 5 expects "account has more than one currency", while the correlator has only "the source account has more than one currency" (`src/autobook/pipeline/correlator.py:52`), which describes the line's own source, not the typed destination M. The "Do first checks" stop is a good guard, but the brief should be checked again against #320's accepted patch before Do starts.
- [ ] **A second behaviour change sits inside the scope: when a unique match is refused.** The issue asks for the typed destination to go "through the same searches as any proposal". Case 6, second point, instead overrides the source-account search and reruns `match_existing` until no match is dropped, which also changes which entry other lines get. Proposal 0005 §8.2 says "**Unambiguous** → nothing is created", with no exception for a typed account. The brief flags this as a hard-rule change and as open question 3, but still makes it a required criterion while also ruling out any edit to 0005. The human should settle it before Do. If the answer is no, case 6 and the rerun loop come out. If yes, 0005 §8.2 needs a follow-up, because the code would then contradict it.
- [ ] C1 Spec — Confirm the affected-path search in merged and closed/rejected work before sign-off. The brief records searches for all four production paths, while the supplied single-commit target has no remote or history of closed work and the brief does not name the changed test and documentation paths (`brief.md:65`, `docs/design/specs/review-file/v1.md:661`).
- [ ] T5 Judgment — Sign off on the hard-rule exception for an otherwise unique match. I confirmed that a queued edit with a conflicting ledger entry can still be approved with `a`. The user relies on the queue warning until #299, and #323 tracks the specification amendment (`brief.md:116`, `brief.md:130`, `.oss-scanner/threat_model.md:633`).
- [ ] **Low at most (the scale has no entry for it): a kept edit whose account has an unknown currency cannot be approved or changed once one entry fits the line.** `src/autobook/pipeline/disposition.py:739`, with `:343` and `:607`; the refusal is at `src/autobook/pipeline/review_parser.py:959`.
- [ ] C3 Change — Confirm the merge order for #329 before landing #317 — the verified stack already contains the FX-leg gate the patch calls, and main is 13 commits behind that stack (`src/autobook/pipeline/disposition.py:645`).
- [ ] T5 Judgment — Confirm that the exception to the unambiguous-match rule also covers an otherwise held FX candidate — the test approves a create beside that entry, so the warning carries the duplicate-booking risk until #299 and #38 (`docs/design/proposals/draft/0005-beancount-ledger.md:1455`, `tests/test_propose_typed_over.py:480`).
- [ ] **A kept edit can be booked twice with no warning, when an earlier line takes the entry that moves the typed account.** `src/autobook/pipeline/disposition.py:802` (`continue`) skips such a row without a word.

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
- Iteration delta (if iterating): Auto-iterate (round 3): rebuilding for the implementation-level findings — **`src/autobook/pipeline/disposition.py:803` (guard at `:804-807`): a kept edit is queued as "ambiguous match" over two entries that both move the typed account and that other lines already match. Its transfer is then not paired.**; **`src/autobook/pipeline/decide.py:434-435`: withdrawing a repair turns `kept_edit` into `saved` on a row that is `applied`, and the next rebind then loses the edit and `proposed`.**; **Medium** (the outcome, a row booked twice, is High on the scale; rated down because the user must still mark `a`, the row is queued, and the writer is not built) — `src/autobook/pipeline/disposition.py:812`: **on a source account that is no longer configured, a kept edit removes the refusal to create beside an entry the gate holds, and nothing replaces it.**. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 5 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
