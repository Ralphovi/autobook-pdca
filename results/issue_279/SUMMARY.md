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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (32 of 511 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: src/autobook/pipeline/disposition.py src/autobook/staging.
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #279, which returns skipped bank lines to the next `autobook propose`, keeps the user's destination edits, and searches for entries booked by hand.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm prior art by affected path in merged history and closed or rejected work before closing #279 — the brief settles skipped-only scope and records a path search, but names only the open-PR result. The disposable target has one snapshot and no remote (brief.md:34, brief.md:42, brief.md:84). |
| C2 Reproduction (red pre-fix) | PASS | With the production changes stashed and the tests retained, 32 of 511 tests failed in their bodies. The basic case reached `propose` and still found the line `skipped` (tests/test_propose_again.py:57, gate-logs/C4-verify.log:56). |
| C3 Change | PASS | The skipped-only scope holds across the status boundary. The CLI regression compares every column of rejected, approved, applied and unverified rows while a skipped row returns regardless of its prior disposition (src/autobook/staging.py:1412, tests/test_propose_again.py:482). |
| C4 Verification (red→green) | PASS | The same 511 tests all passed after the patch was restored. The frozen nox gate reports 4,425 tests passed and the container log reports 4,437 collected (gate-logs/C4-verify.log:19, gate-logs/C4-ci.log:141, gate-logs/C4-testenv-collect.log:41). |
| C5 Causal adequacy | PASS | Skipped rows used to fall outside the pending-only search. Returning them before that query gives them the existing trade, FX and saved-edit decisions and invalidates outdated reviews (src/autobook/cli.py:548, src/autobook/staging.py:943, src/autobook/pipeline/disposition.py:413, tests/test_propose_again.py:101). |
| T1 Structure | PASS | Returned and already-pending lines compete in the same disposition pass, so post date and proposal ID decide who gets first claim on an entry (src/autobook/cli.py:547, src/autobook/pipeline/disposition.py:803, tests/test_propose_again.py:411). |
| T2 Shape | PASS | The threat model now identifies `propose` as a decision-column writer and explains when returning a row invalidates the saved review. The CLI test confirms the other approval can still be withdrawn once that row is omitted (.oss-scanner/threat_model.md:63, .oss-scanner/threat_model.md:615, tests/test_propose_again.py:120, gate-logs/T2-threat-model.log:10). |
| T3 Runtime | PASS | An injected failure after admission and reopening rolled back both changes, and retry succeeded. A normal repeat with unchanged inputs kept the proposal revision and transfer reservations (src/autobook/cli.py:540, src/autobook/staging.py:808, tests/test_propose_again.py:377). |
| T4 Contribution | N/A | The contribution audit ran before its artifacts were drafted. The mandatory publish gate reruns the substantive audit of the PR description and commit message (gate-logs/T4-contribution.log:10). |
| T5 Judgment | NEEDS-HUMAN | Sign off on how the per-source-account and currency claim rule applies when skipped rows return — only one line per source account and currency may claim an entry, and both statement sides of a transfer must be able to claim it (brief.md:78, src/autobook/staging.py:1056, tests/test_propose_again.py:427). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the interim hand-booking workflow is acceptable — the returned line appears as `?` with the already-in-ledger comment, a review retaining the old line exits 3, and #299 supplies match confirmation (tests/test_propose_again.py:85, tests/test_propose_again.py:330, brief.md:86). |

The local rerun used Python 3.13 with cached runtime dependencies. Host collection found 4,437 tests, with the Fava test module skipped. Docker socket access was denied, so the container import result comes from the frozen gate. Local docs, spelling, licence-checker unit tests and Ruff checks on the seven changed Python files passed. The frozen nox log supplies the pinned Ruff run, type check and installed-dependency licence audit. The original patch was restored and passed the reverse-apply and whitespace checks.

Supplemental synthetic CLI probes passed. The lower proposal ID won a same-day contest between a returned row and a pending row, each account could claim its side of one transfer, and a staging failure rolled back both admission and reopening before a successful retry. The pre-marking decision belongs to #46, as recorded in the brief (brief.md:85).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 279, propose-searches-again-for-skipped-rows

**Result: I tried to refute the evidence, the fix and the verdict, and could not. No NEEDS-HUMAN finding.**

I ran everything on a scratch copy of the target, in a fresh virtual environment. The target itself is unchanged.

## The evidence: holds

- **Red to green is real.** With the fix, `tests/test_propose_again.py` passes (29 of 29). Together with eight related test modules that makes 1124 tests, all passing. With only the call at `src/autobook/cli.py:548` replaced by `pass`, 32 tests fail inside test bodies. They are the same 32 that `gate-logs/C4-verify.log` lists: all 29 new tests and the 3 edited ones.
- **It exercises the production path.** The tests go through `cli.main` and read staging with SQL. The states set by SQL (`applied`, `unverified`, a chosen or rebound match, a skipped `out_of_scope` row) are ones the brief allows to be seeded.
- **Each part of `return_skipped` (`src/autobook/staging.py:1401`) is pinned.** I changed one part at a time, and `tests/test_propose_again.py` went red each time:

  | Change | Tests that fail |
  |---|---|
  | no `revision` increase | 10 |
  | `rejected` rows returned too | 1 |
  | skipped `out_of_scope` rows left out | 1 |
  | `kept_edit` not removed | 1 |
  | old match not cleared | 2 (`chosen`, `rebound`) |

- **The three edited older tests are not weakened to hide a defect.** Each had a skipped row that the brief now requires to return: `tests/test_propose_classify.py:945`, `tests/test_propose_correlate.py:584`, `tests/test_propose_typed_over.py:731`. `Ledger.decided()` (`tests/test_propose_correlate.py:177`) now leaves out only `skipped` rows; the new case 6 test covers the other statuses.

## The fix: inputs tried, none broke it

All of these went through `return_skipped` and the disposition step that follows it (`src/autobook/cli.py:548-560`):

- **Repeated cycles.** Skip and propose four times with a typed account: the account stays, the rule is counted once, and a further run changes nothing. Typing a second account over it counts once more. Typing the rule's own account back clears the record.
- **Approved, then skipped in the same review.** The row returns with the typed account, with `approved_account` empty and the count still 1.
- **A match that comes and goes.** The typed account matches an entry, the row is skipped again and the entry is deleted: the row is a create to the typed account again. `rule_id` is lost, which the brief accepts as #317's behaviour.
- **An account typed over a proposed match, then skipped.** The row is queued, with the reason that the entry does not move the typed account. It takes no match.
- **Source account no longer configured,** with and without an earlier match: queued, with no match and no claim.
- **Both sides of a transfer skipped,** and one side approved while the other is skipped: one side is kept and the other is "pending transfer", so there is no double booking.
- **Malformed or unusual `human_correction`** (cut-off JSON, a list, `saved: null`, an unknown account, a rebind's record): no crash, and `review-file` still ran.
- **A call whose only file is rejected (exit 7).** Skipped rows still return, because the disposition step runs on every call that commits.

## The verdict: nothing unwarranted found

- **Round 1's carry-forward is addressed.** `.oss-scanner/threat_model.md:57-66` and `:615-627` now say that `propose` changes `status`, raises `revision` and makes earlier reviews stale. The stated limit (the old review is accepted only without the returned row's line) is true and is tested in `tests/test_propose_again.py`.
- **The T2 gate proves less than its row suggests.** It checks only that the threat model was touched. I compared the text with the code by hand, and it matches.

## Note, no action needed for this issue

- `src/autobook/pipeline/disposition.py:1075` still tests for `"skipped"`. `propose` can no longer reach that half, since every skipped row is `pending` by then. With it removed, `tests/test_fx_gate.py` and all `tests/test_propose_*.py` still pass (774 tests). `docs/design/architecture/05-building-block-view.md:1789` ("or skipped or rejected") describes the same case. It is harmless and does not justify another round.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** the staged OFX line of a skipped row (amount, date, memo; counterparty or converter), the ledger entries it is searched against (the ledger's other writers), and older review files handed back. All are reached indirectly: the patch adds no parser and no new use of memo text. It sends more rows (`skipped` ones) into the existing disposition step.

## Findings

No finding. Nothing in this diff needs a human security decision.

## What was checked

Paths are in `$PDCA_TARGET`.

- **Approval without the user's consent (would be Critical): not reachable.** `src/autobook/staging.py:1419-1424` always raises `revision`, even where the new proposal equals the old one. The parser refuses a line whose staged revision differs from the listed one (`src/autobook/pipeline/review_parser.py:366`), so an old review with its `s` changed to `a` exits 3. `tests/test_propose_again.py` covers this hostile case with an otherwise unchanged proposal, and checks that staging does not change. The typed-over account goes back only as a proposal; `approved_account` is not written.
- **Decided rows changed or claims released (would be High): not reachable.** The `SELECT` at `src/autobook/staging.py:1411-1413` takes `status = 'skipped'` only. In my probe, `pending`, `approved`, `rejected`, `applied` and `unverified` rows kept every column compared (status, revision, match, source, correction). A skipped row held no claim before (`_CLAIMING`, `src/autobook/staging.py:523`), so clearing its match releases none.
- **Stale match surviving the skip (would be High): not reachable.** `matched_entry` and `match_source` are cleared whatever the source. A leftover `chosen` or `rebound` would otherwise keep the row out of `open_proposals` (`src/autobook/staging.py:934`). The tests cover `search`, `chosen` and `rebound`.
- **Double booking (would be High): no new route.** Rows return before `open_proposals` is read (`src/autobook/cli.py:548-551`), so they go through the same search, FX gate, pairing and screen as other pending rows. Tests cover two lines fitting one entry, an entry another row holds, two candidates, a possible FX leg, a two-currency entry and a trade line. Approving a typed account beside an entry already in the ledger is still possible. That is the documented limit of #317/#299, accepted in the brief (*Open questions*, 3), and is not raised here.
- **Crash or failed run: safe.** The return runs inside the one `propose` transaction (`src/autobook/cli.py:540`). In my probe, an exception raised after `return_skipped` left the rows as they were.
- **Malformed `human_correction`: no crash.** Invalid JSON, a JSON list, a null `saved` and a `kept_edit` without `saved` all return the row with the record unchanged. `kept_edit` is dropped only beside a valid `saved`.
- **Privacy, injection and cost: no change.** The SQL is parameterised. The diff adds no log line, error text, network call or backend input, and no float. The added work is one update by primary key per skipped row. The new tests use invented data.
- **Threat model: matches the code.** `.oss-scanner/threat_model.md` now names `propose` as a writer of these columns, and states two limits: an old review is refused while it holds a returned row's line, and nothing records that a row was skipped, which matters once #46 pre-marks rows.

**How it was verified:** by reading the source, by a synthetic SQLite probe of `Store.return_skipped`, and from the frozen gate logs (C4-verify: 32 of 511 tests fail without the fix, all pass with it). I did not re-run the test suite: `beancount` is not installed for this sandbox's Python.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm prior art by affected path in merged history and closed or rejected work before closing #279 — the brief settles skipped-only scope and records a path search, but names only the open-PR result. The disposable target has one snapshot and no remote (brief.md:34, brief.md:42, brief.md:84).
- [x] T5 Judgment — Sign off on how the per-source-account and currency claim rule applies when skipped rows return — only one line per source account and currency may claim an entry, and both statement sides of a transfer must be able to claim it (brief.md:78, src/autobook/staging.py:1056, tests/test_propose_again.py:427).
- [x] Validation — fitness-to-purpose — Decide whether the interim hand-booking workflow is acceptable — the returned line appears as `?` with the already-in-ledger comment, a review retaining the old line exits 3, and #299 supplies match confirmation (tests/test_propose_again.py:85, tests/test_propose_again.py:330, brief.md:86).
- [x] **Clearing `human_correction` destroys rule-staleness evidence, and the brief says only that the count survives.** Criterion 1b and *The user's edit on a skipped row* clear the edit when `method` or `rule_id` changes. That column is more than a note for the review. `Store.rule_corrected` (`src/autobook/staging.py:908-919`) feeds `trial mine` (`src/autobook/pipeline/trial.py`, `_decisions`), and ch.5, *A stale rule is offered again*, defines a stale rule's re-acceptance numbers as including "each row of staging the rule proposed whose `human_correction` still saves another account than the mined target, **whatever the row's status or date**". Once the edit is cleared, the first rule keeps its count but loses the miss and its `disagrees` line, so its re-acceptance numbers improve although nobody withdrew the correction. The brief's reason (do not charge the new rule) is sound, but it does not mention this cost. Action: state the loss and accept it explicitly, or define another outcome. Also list ch.5's stale-rule text among the documents to update, since the PR changes what it describes.
- [x] **Criterion 1b does not say what happens to the edit in the slice's main case, a match, or when the row is queued.** Its test is "proposed by the same `method` and `rule_id`". A queued classification has neither (`src/autobook/pipeline/rules.py`, `Classification`: "A queued row has none of these, only a `queue_reason`"), and the brief never says what a `match_existing` row stores there. So for "skipped with an account typed over, then booked by hand", Do must guess whether the edit survives next to `matched_entry`. Action: add the expected `human_correction` for the match, the ambiguous queue and the no-proposal queue to case 1b or 2.
- [x] **"Same `method` and `rule_id`" does not mean "same proposal".** `human_correction` stores `{"proposed": …, "saved": …}` (`src/autobook/pipeline/decide.py`, `_correction`). For a non-rule method such as `knn`, `rule_id` is NULL on both sides, so a different proposed account still counts as "same" and the stale edit is kept. The same happens when a rules-file entry keeps its `id` but changes its destination. The stored `proposed` then no longer matches the row's `proposed_account`, against ch.5's definition of the column. Action: compare the proposed destination too, or say why the mismatch is acceptable, and add a case.
- [x] **The brief keeps an edit that the user will not see, and does not say so.** `pending_queue` does not select `human_correction` (`src/autobook/staging.py:1215-1229`), and `_from_staging` builds the review row from `proposed_account` only (`src/autobook/pipeline/review_file.py`). On this base the returned row therefore shows the rule's original account, not the one the user typed. If the user marks it `a`, `_correction` returns None and the kept edit is overwritten with NULL. *Scope* excludes "proposing again with the user's typed-over destination", but no line states this consequence. Action: say in *Design* or *Impact* that the edit is kept only as rule evidence and is not displayed.
- [x] **Part of criterion 6 cannot be tested as written, and it may be false on the base the brief prefers.** "Unchanged in every column **by this slice**" and "gives the same staging **as before**" compare two code versions, while a test through `cli.main` sees only one. For `pending` + `out_of_scope` rows, the *Ordering note* wants this bundle after #128, and the brief says #128 "searches and gates them again on every run". On that base such a row may legitimately change during `propose`, so a literal before/after test could fail for #128's behaviour. Action: give a concrete assertion for each status. For `out_of_scope`, state what holds both with and without #128, or drop it from the criterion.
- [x] **The order after #128 is wanted but not declared, and the gap touches a §7 rule.** The brief says it "should land after #128", yet #128 is only under `Conflicts with`, which by the brief's own wording only keeps the two out of one wave. The FX-leg gate is out of scope here. 0005 §7 (`:1283-1287`) names a possible FX leg marked `s` and booked by hand as the case for a returning skipped row, and the same section says a row the gate holds back, or a candidate that moves more than one currency, is "**never matched automatically**" but confirmed with `m`. If this lands first, criterion 2 records exactly that line as `match_existing` / `search`. The brief applies the §7 rule to `out_of_scope` rows but not to skipped ones. Action: add #128 to `Depends on`, or state the interim behaviour for a skipped FX leg and a multi-currency candidate, with a case, and put it to the human.
- [x] **The decision that removes a third of the issue cannot be checked from this bundle.** The issue's scope and "Done when" both require `rejected` rows, and 0005 §11.2 (`:2836-2844`) still says every later `propose` searches again for a line "the user rejected". The brief sets this aside on the strength of a 2026-12-14 decision and of #303. Neither is in `notes.json`, whose only comment is the triage bot's, and I found no mention of #303 in the target's `docs`, `AGENTS.md` or `noxfile.py`. I am not claiming the quote is wrong, only that I could not confirm it. Action: the human should confirm #303 and post the change of scope on #279 before Do starts, not at sign-off, because a "no" would change the design (status, record, possibly schema).
- [x] T5 Judgment — Sign off on the per-source-account and currency claim rule because a returned row can now compete for a booked posting. Confirm prior art by affected path because the brief records a partial path search and the supplied checkout has only the snapshot commit (`src/autobook/staging.py:1056`, `tests/test_propose_again.py:365`, `brief.md:42`, `brief.md:78`).
- [x] `src/autobook/cli.py:550`, `src/autobook/staging.py:1420`: **one `s` in a review locks every approval made in the same review as soon as `propose` runs again.** I reproduced this through `cli.main`:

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
- #38 or its own issue: give the user a clear way to withdraw or correct an approved row whose only review went stale because another row in it was skipped.
