# Result — issue 279 / propose-searches-again-for-skipped-rows

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: A bank line the user skipped comes back to the review, and if the user booked it by hand in the meantime, the next `autobook propose` finds that entry and proposes it as the line's match. This is one of three steps: the user can confirm that match only after #299, and statements complete only with #274. Without this one, such a line keeps its statement open for good, because a statement completes only when every line of it is matched or created (0005 §11.2, `:2836-2844`).
- Success criterion: A new test module runs `autobook propose`, `review-file` and `decide` (through `cli.main`) on synthetic statements and ledgers under `tmp_path`, and reads staging with plain SQL:
  1. **Skipped comes back.** After `s` on a row, the next `propose` makes it `pending` and gives it the proposal a pending row would get. Its `revision` is higher, `review-file` lists it as `?`, and the review it was skipped in exits 3 in `decide`.
  1b. **An account typed over with the skip comes back with the row** (settled by the human, 2026-12-26). Rule R books the line to `Expenses:Food`, and `s` is saved with the account typed over to B, another of the user's accounts. After the next `propose` the row is `pending` with `proposed_account` = B and a higher `revision`, and `method`, `rule_id`, and `proposed` and `saved` in `human_correction` are unchanged. `review-file` shows B, and `a` on it, unedited, approves B. R's correction count is 1 throughout, and `Store.rule_corrected(R)` still returns the row. One test each:
     - the same after R got another target, after another rule decides the line, and after R is removed;
     - the row was already proposed again with B (#317) when it was skipped with `s`: the same result, and the returned row's record holds no `kept_edit`;
     - `Expenses:Food` was typed back over B and the row then skipped, so the record holds no `saved`: the row is classified like any other, and `human_correction` is NULL;
     - a `kind: trade` rule now matches the line: a trade line as in case 5, and `human_correction` is NULL;
     - an entry that fits the line and moves B: `match_existing` as in case 2, and the edit stays on record;
     - an entry that fits the line and does not move B: `queue` with #317's reason, with B proposed and no `matched_entry`.
  1c. **A skipped possible FX leg.** A line the FX-leg gate queued ("possible FX leg", #128) is skipped, and the user books it by hand. It returns as `queue` with no `matched_entry`, as #128's case 7 has it for a pending row, and never as `match_existing`. The same holds for a line whose only candidate moves two currencies.
  2. **Skipped without an edit, then booked by hand.** The next `propose` records `disposition = match_existing`, `matched_entry` = the entry's content hash, `match_source = search`, `status = pending` and a higher `revision`. `review-file` lists the row as `?` with #232's comment that the line is already in the ledger.
  3. **Skipped, nothing to match.** With two candidates the row is `queue` with "ambiguous match". With none it is classified and paired like a pending row. A second `propose` with nothing changed gives it no new revision.
  4. **Claims hold.** An entry claimed by a row of the same account and currency that this search does not cover (`approved`, `applied`, or pending with a `chosen` match) is not proposed. Between rows it does cover, a returned one and a pending one alike, #232's order decides (post date, then proposal ID). Two skipped lines that fit one entry: exactly one gets it. Until it has a new match, a skipped row claims nothing.
  5. **Trade lines.** No clearing account is configured. A skipped line that a `kind: trade` rule matches returns with `disposition = queue`, `matched_entry` NULL and `match_source` NULL, although one entry of its amount is in the window. This holds on a base with #127 as well: that entry moves no recorded clearing account. The test does not pin the reason's text.
  6. One row each in `rejected`, `approved`, `applied` and `unverified` (seeded with SQL where no command writes the status) has the same value in every column after the `propose` that returns a skipped row as before it. For a `skipped` row the **status** decides, whatever its `disposition`: one seeded with `out_of_scope` returns like any other. Rows that are `pending` already, `out_of_scope` ones included, are #232's and #128's and not tested here.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: That `propose` returns skipped rows to `pending` and runs #232's step on them. / out of scope: `rejected` rows and the mark `x` (*Rejected lines*, below); `pending` rows (#232); `out_of_scope` rows (*Out-of-scope rows*, below); the FX-leg gate (#128); trade screens (#127); completing a statement (#274); candidate lines and confirming a match (#299); rows a changed match returns to `pending` at apply (§8.2, #38); how a row is proposed with the user's typed-over destination (#317), which this slice only applies to returned rows; any schema change; and any edit to proposal 0005 or to the review-file specification.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (27 of 510 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/disposition.py src/autobook/staging
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #279, which returns skipped bank lines to the next `autobook propose`, keeps typed destinations, and searches for bookings made by hand.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines what reappears, what happens to a typed edit or a matching entry, and which row statuses are excluded. The next-review behavior matches proposal 0005 (`brief.md:13`, `docs/design/proposals/draft/0005-beancount-ledger.md:1286`). |
| C2 Reproduction (red pre-fix) | PASS | With the production hunks stashed and all regression tests present, 27 of 510 tests failed in their bodies. The basic case found the row still `skipped` (`tests/test_propose_again.py:57`, `gate-logs/C4-verify.log:1058`). |
| C3 Change | PASS | The change stays within the skipped-row lifecycle. Tests compare every column of rejected, approved, applied and unverified rows, and verify that a skipped row returns even if it was staged as out of scope (`src/autobook/staging.py:1411`, `tests/test_propose_again.py:449`). |
| C4 Verification (red→green) | PASS | The same 510 tests passed after restoring the fix. Frozen logs record the full nox pass and collection of 4,436 tests in the test image (`tests/test_propose_again.py:301`, `gate-logs/C4-verify.log:1060`, `gate-logs/C4-ci.log:172`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The fix addresses why skipped rows were excluded from reconsideration. They rejoin the ordinary pending set before the search, where stale matches cannot take priority and the existing FX and trade rules still apply (`src/autobook/cli.py:550`, `src/autobook/staging.py:934`, `src/autobook/pipeline/disposition.py:408`). |
| T1 Structure | PASS | The staging transition and proposal writes share the admission transaction and ledger load, so a failed run cannot leave a revived row partly processed (`src/autobook/cli.py:542`, `src/autobook/staging.py:808`). |
| T2 Shape | NEEDS-HUMAN | Decide whether to update the threat model’s inventory of decision-column writers — `propose` can now change an existing row’s status and invalidate saved reviews, while the inventory describes those columns under `decide` (`.oss-scanner/threat_model.md:58`, `src/autobook/staging.py:1420`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Two same-day probes confirmed proposal-ID ordering and a single claim whichever row had been skipped. A forced classification-write failure returned exit 2, preserved staging and ledger bytes, and left the row eligible for retry (`src/autobook/pipeline/correlator.py:123`, `src/autobook/cli.py:506`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Sign off on the per-source-account and currency claim rule because a returned row can now compete for a booked posting. Confirm prior art by affected path because the brief records a partial path search and the supplied checkout has only the snapshot commit (`src/autobook/staging.py:1056`, `tests/test_propose_again.py:365`, `brief.md:42`, `brief.md:78`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that a returned `?` with its typed destination or the already-in-ledger comment gives the user enough context to review it again. The later #46 pre-marking decision must account for the risk that an unchanged review could approve a line the user skipped (`tests/test_propose_again.py:137`, `tests/test_propose_again.py:313`, `brief.md:85`). |

## Evidence notes

- The disposable target matched the supplied patch. I reran the four bundle modules with Python 3.13 and cached dependencies, then checked that the restored target still matched the patch. Local collection found the same 4,436 tests as the image, with the optional Fava module skipped locally. Docker socket access was denied. Local nox ran spelling and docs successfully. Offline package installs prevented its formatting, lint, types, test and licence sessions from running. The frozen nox log shows those sessions succeeding, including 4,424 passing tests and a clean licence check (`gate-logs/C4-ci.log:141`, `gate-logs/C4-ci.log:152`, `gate-logs/C4-ci.log:172`).
- The brief records searches for `staging.py`, `decide.py` and `cli.py`, plus a check for open PRs. Local history queried for every changed path plus `decide.py` returned one synthetic base commit, and the checkout has no remotes. The bundle does not establish that merged history and closed or rejected work were checked by affected path (`brief.md:42`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 279

**Verdict: could not refute the fix.** The red→green proof reproduces, and no input I tried breaks a success criterion. One consequence of the design needs a human decision. Two smaller points are for information only.

## For the human

- NEEDS-HUMAN [human] — `src/autobook/cli.py:550`, `src/autobook/staging.py:1420`: **one `s` in a review locks every approval made in the same review as soon as `propose` runs again.** I reproduced this through `cli.main`:
  - Save a review with X = `s` and Y = `a`, run `decide` (exit 0), then `propose` with nothing else changed.
  - Handing the same file back to `decide` now exits 3 ("the row was proposed again since this review"). With the `return_skipped()` call removed it exits 0.
  - Y stays `approved`, but the next `review-file` does not list it, because `pending_queue` selects only `pending` rows. The user then has no review file in which to withdraw or correct Y.
  - The dead end already existed for a review with a row whose proposal changes. This patch makes it certain for every review that contains an `s`.
  - The brief accepts stale reviews "on purpose", but does not mention the approved rows in them. Nothing is misbooked today, because `apply` is not built. Decide whether #38 (or an issue of its own) must cover approved rows whose only review has gone stale, since AGENTS.md has `apply --from FILE` book only the rows marked `a` in FILE.

## For information, no action required

- `tests/test_propose_again.py:365` (all three cases) and `:381` (`later`) pass with the production change reverted: they are not among the 27 failures in `gate-logs/C4-verify.log`. They never assert that the skipped row returned, so they guard the claims but do not show the return. Other tests in the module do show it, and the brief promised red only for "one of two gets it". A call to `assert_returned` in each would close the gap.
- `docs/design/architecture/05-building-block-view.md:1789` and `src/autobook/pipeline/disposition.py:1075` still treat a `skipped` line as one an approved transfer may book. `propose` no longer reaches that step with a `skipped` row, so that half of the condition is dead. It is harmless: the returned row is `pending` and is considered as such.

## What I tried

- **Evidence.** I ran the four bundle test modules in a scratch copy, with a scratch virtual environment (beancount 3.2.3, scikit-learn 1.10.0). With the fix, 510 pass. With only the `return_skipped()` call removed, 27 fail and 483 pass, and the failures are the same tests as in the gate log. The tests run the real `cli.main` path. I did not re-run `nox -s gate`; for that I rely on `gate-logs/C4-ci.log`.
- **Mutations of `return_skipped`** (`src/autobook/staging.py:1401`). Each of these made at least one test fail: no revision increase, old match kept, `kept_edit` kept, `rejected` rows returned too, `out_of_scope` rows left out.
- **Edits.** These behaved as the brief says:
  - An account typed over a match and then skipped returns as `queue` with that account and the reason.
  - Three rounds of skip and `propose` keep the typed account, and the correction count stays at 1.
  - A typed account whose matching entry is later deleted comes back as the proposal. `method` and `rule_id` are lost, which is the loss the brief accepts from #317.
- **Transfers.** With one side skipped and the other approved, the skipped side returns as "pending transfer". With the kept side skipped, the pair is formed again with one reservation. Neither case proposes the transfer twice.
- **Failure path.** A ledger that does not load makes `propose` exit 2 and leaves the skipped row unchanged in every column.
- **T2 threat-model row (`unverifiable`).** I see no new input, trust boundary or stored field in this diff. The decision remains the human's at sign-off.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 279, skipped rows return

**Attacker-reachable inputs this diff touches:** none new. Skipped rows carry counterparty text (OFX memo, `raw_memo`) and the user's typed edit (`human_correction`) back into the existing search, classification, pairing and screen. The ledger's other writers decide which entry such a row then matches.

## Findings

- NEEDS-HUMAN [impl] — **Unrated (documentation; no runtime harm).** `.oss-scanner/threat_model.md:57-64` and `:613-619`: the threat model no longer describes the code.
  - It says `status` and `revision` are decision columns written by `decide`. It says that of the decision columns `propose` writes only `human_correction`, and that it "writes no other row" than pending ones.
  - `Store.return_skipped` (`src/autobook/staging.py:1401`, called at `src/autobook/cli.py:550`) now sets `status`, `revision`, `matched_entry`, `match_source` and `human_correction` on every `skipped` row.
  - The file requires that "each change that lands code updates this file to describe the code" (`:17`), and the T2 gate flags the same omission. A later reviewer relying on this text would misjudge which command can move a row out of a decided status.
  - Fix: state that `propose` returns `skipped` rows to `pending` with a new revision and no match, keeping a typed account, and that it leaves `rejected`, `approved`, `applied` and `unverified` rows alone.

No runtime security finding.

## What was checked

I ran the patch's test module (28 passed) and nine synthetic probe cases on a scratch copy of the target.

- **Approval without consent:** a returned row is `pending` and its revision always rises, so the review it was skipped in cannot approve it. Probe: approve with account B, then skip, then `propose`, then hand back the old review marked `a`. It exits 3. A typed account comes back only as a proposal shown `?`.
- **Decided rows:** the update selects `status = 'skipped'` only. The patch's test compares `rejected`, `approved`, `applied` and `unverified` rows in every column.
- **Double booking, claims:** the old match is cleared before the search, whatever its source. Two lines cannot take one entry, and an entry held by an approved, applied or chosen row is not offered. All are tested in the patch.
- **Double booking, transfers:** probe with a line of A skipped and the other side in B approved, in both orders, with no typed account, with B typed and with an expense typed. Wherever the B side was approved, the returned row was queued as "pending transfer", never a `create`. Where the returned row was itself the transfer to B, the B side was queued instead. The patch's own module does not cover a returned row against an approved other side; this is a note, not a defect, because the general pairing tests cover the pending row.
- **FX-leg gate:** a returned possible FX leg is gated again and never matched automatically (tested in the patch).
- **Crash or failure midway:** the return runs inside the one `propose` transaction. Probe with a ledger that does not load: non-zero exit, and every proposal unchanged.
- **Stale typed account:** probe with the typed account closed before the row returns. It is queued with `account-not-open`.
- **Injection, privacy, money, resources:** the SQL is parameterised; nothing new is logged or sent anywhere; no amount is computed; the work is one update per skipped row. The new fixtures are synthetic.

Not raised, because it is already accepted: `a` on a returned row with an account typed over a match, or queued beside an entry that fits, can approve a second booking until #299 and #38 land (threat model, *Limits*; brief, *Open questions* 3). This patch makes skipped rows reach that known gap but does not widen it.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] T2 Shape — Decide whether to update the threat model’s inventory of decision-column writers — `propose` can now change an existing row’s status and invalidate saved reviews, while the inventory describes those columns under `decide` (`.oss-scanner/threat_model.md:58`, `src/autobook/staging.py:1420`, `gate-logs/T2-threat-model.log:10`).
- [ ] T5 Judgment — Sign off on the per-source-account and currency claim rule because a returned row can now compete for a booked posting. Confirm prior art by affected path because the brief records a partial path search and the supplied checkout has only the snapshot commit (`src/autobook/staging.py:1056`, `tests/test_propose_again.py:365`, `brief.md:42`, `brief.md:78`).
- [ ] Validation — fitness-to-purpose — Confirm that a returned `?` with its typed destination or the already-in-ledger comment gives the user enough context to review it again. The later #46 pre-marking decision must account for the risk that an unchanged review could approve a line the user skipped (`tests/test_propose_again.py:137`, `tests/test_propose_again.py:313`, `brief.md:85`).
- [ ] `src/autobook/cli.py:550`, `src/autobook/staging.py:1420`: **one `s` in a review locks every approval made in the same review as soon as `propose` runs again.** I reproduced this through `cli.main`:
- [ ] **Unrated (documentation; no runtime harm).** `.oss-scanner/threat_model.md:57-64` and `:613-619`: the threat model no longer describes the code.
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: src/autobook/pipeline/disposition.py src/autobook/staging
- [ ] **Clearing `human_correction` destroys rule-staleness evidence, and the brief says only that the count survives.** Criterion 1b and *The user's edit on a skipped row* clear the edit when `method` or `rule_id` changes. That column is more than a note for the review. `Store.rule_corrected` (`src/autobook/staging.py:908-919`) feeds `trial mine` (`src/autobook/pipeline/trial.py`, `_decisions`), and ch.5, *A stale rule is offered again*, defines a stale rule's re-acceptance numbers as including "each row of staging the rule proposed whose `human_correction` still saves another account than the mined target, **whatever the row's status or date**". Once the edit is cleared, the first rule keeps its count but loses the miss and its `disagrees` line, so its re-acceptance numbers improve although nobody withdrew the correction. The brief's reason (do not charge the new rule) is sound, but it does not mention this cost. Action: state the loss and accept it explicitly, or define another outcome. Also list ch.5's stale-rule text among the documents to update, since the PR changes what it describes.
- [ ] **Criterion 1b does not say what happens to the edit in the slice's main case, a match, or when the row is queued.** Its test is "proposed by the same `method` and `rule_id`". A queued classification has neither (`src/autobook/pipeline/rules.py`, `Classification`: "A queued row has none of these, only a `queue_reason`"), and the brief never says what a `match_existing` row stores there. So for "skipped with an account typed over, then booked by hand", Do must guess whether the edit survives next to `matched_entry`. Action: add the expected `human_correction` for the match, the ambiguous queue and the no-proposal queue to case 1b or 2.
- [ ] **"Same `method` and `rule_id`" does not mean "same proposal".** `human_correction` stores `{"proposed": …, "saved": …}` (`src/autobook/pipeline/decide.py`, `_correction`). For a non-rule method such as `knn`, `rule_id` is NULL on both sides, so a different proposed account still counts as "same" and the stale edit is kept. The same happens when a rules-file entry keeps its `id` but changes its destination. The stored `proposed` then no longer matches the row's `proposed_account`, against ch.5's definition of the column. Action: compare the proposed destination too, or say why the mismatch is acceptable, and add a case.
- [ ] **The brief keeps an edit that the user will not see, and does not say so.** `pending_queue` does not select `human_correction` (`src/autobook/staging.py:1215-1229`), and `_from_staging` builds the review row from `proposed_account` only (`src/autobook/pipeline/review_file.py`). On this base the returned row therefore shows the rule's original account, not the one the user typed. If the user marks it `a`, `_correction` returns None and the kept edit is overwritten with NULL. *Scope* excludes "proposing again with the user's typed-over destination", but no line states this consequence. Action: say in *Design* or *Impact* that the edit is kept only as rule evidence and is not displayed.
- [ ] **Part of criterion 6 cannot be tested as written, and it may be false on the base the brief prefers.** "Unchanged in every column **by this slice**" and "gives the same staging **as before**" compare two code versions, while a test through `cli.main` sees only one. For `pending` + `out_of_scope` rows, the *Ordering note* wants this bundle after #128, and the brief says #128 "searches and gates them again on every run". On that base such a row may legitimately change during `propose`, so a literal before/after test could fail for #128's behaviour. Action: give a concrete assertion for each status. For `out_of_scope`, state what holds both with and without #128, or drop it from the criterion.
- [ ] **The order after #128 is wanted but not declared, and the gap touches a §7 rule.** The brief says it "should land after #128", yet #128 is only under `Conflicts with`, which by the brief's own wording only keeps the two out of one wave. The FX-leg gate is out of scope here. 0005 §7 (`:1283-1287`) names a possible FX leg marked `s` and booked by hand as the case for a returning skipped row, and the same section says a row the gate holds back, or a candidate that moves more than one currency, is "**never matched automatically**" but confirmed with `m`. If this lands first, criterion 2 records exactly that line as `match_existing` / `search`. The brief applies the §7 rule to `out_of_scope` rows but not to skipped ones. Action: add #128 to `Depends on`, or state the interim behaviour for a skipped FX leg and a multi-currency candidate, with a case, and put it to the human.
- [ ] **The decision that removes a third of the issue cannot be checked from this bundle.** The issue's scope and "Done when" both require `rejected` rows, and 0005 §11.2 (`:2836-2844`) still says every later `propose` searches again for a line "the user rejected". The brief sets this aside on the strength of a 2026-12-14 decision and of #303. Neither is in `notes.json`, whose only comment is the triage bot's, and I found no mention of #303 in the target's `docs`, `AGENTS.md` or `noxfile.py`. I am not claiming the quote is wrong, only that I could not confirm it. Action: the human should confirm #303 and post the change of scope on #279 before Do starts, not at sign-off, because a "no" would change the design (status, record, possibly schema).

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Decide whether to update the threat model’s inventory of decision-column writers — `propose` can now change an existing row’s status and invalidate saved reviews, while the inventory describes those columns under `decide` (`.oss-scanner/threat_model.md:58`, `src/autobook/staging.py:1420`, `gate-logs/T2-threat-model.log:10`).; **Unrated (documentation; no runtime harm).** `.oss-scanner/threat_model.md:57-64` and `:613-619`: the threat model no longer describes the code.. Deferred, not addressed here: 9 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 7 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
