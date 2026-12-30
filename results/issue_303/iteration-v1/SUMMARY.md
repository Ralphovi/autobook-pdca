# Result — issue 303 / drop-x-for-bank-lines

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The review file offers `x` (reject) for a bank line. A statement completes only when every line of it is in the ledger (`0005:2836-2844`), so a rejected line keeps its statement open for good unless the user books it by hand and Autobook finds that entry. That is what `s` does. 0005 also contradicts itself: §7 says `x` "rejects the line for good" (`0005:1287`), §11.2 has every later `propose` search again for a rejected line. The maintainer decided on 2026-12-14 (PR #216) to drop `x` for bank lines. That was neither recorded nor carried out.
- Success criterion: The documents (D) agree, and the code (C) follows them.
  - **D1.** No sentence of 0005, `v1.md`, `AGENTS.md` or architecture chapters 3, 5 and 6 offers `x` for a bank line. `build-notes.md` lists every hit of the search for `` `x` ``, "reject" and "evidence-only" in those files on the base, with what became of it. The search also takes a bare `x` in a list of marks ("m, s or x"). At Plan: 0005 at `:145`, `:1287`, `:1339`, `:1346`, `:1428`, `:1584`, `:1593`, `:1778-1781`, `:3028`, `:3073`, `:3095`, `:3392`, `:3501`, `:2851-2854`, `:3781-3792`; chapter 3 `:51`; chapter 5 `:1434`, `:1437`, `:1503`, `:1538`, `:1617`, `:1663-1664`; chapter 6 `:267-270`. What stays: `x` in the rule candidate file (`0005:258`, ch.5 `:1827-1859`), statements rejected at admission, and `resolve --reject`.
  - **D2.** 0005 states the four decisions below, each in one place, and §7, §11.2 and §18.1 no longer contradict each other. §11.2 says what happens to a line the user will not book as proposed: `s`, book it by hand, and the next `propose` finds it. **The group rule moves, it does not go:** §10.3 (`:1778-1785`) states it through the `x` that is removed. §10.4 states it for `resolve --reject ID`: it rejects every unresolved row that `resolve` decides together with ID, never one alone, each with a new revision.
  - **D3.** `v1.md`: `x` is a status of no row line. The offers, the decide table, R4 to R6, R10's and R11's tables, R12's wordings, the examples and every case follow. The decision `reject` leaves the table; the offer `evidence_only` and its examples and cases are withdrawn, with IDs that are not reused. The table's cells for the status `rejected` become `unreachable`: only `resolve --reject` gives it, with a new revision, so a review that lists the row exits 3. The cell for an edit on an `unverified` row (`v1.md:826`, "only `x` goes with an edit") becomes: any edit there exits 5. G1 (`v1.md:885`), which only extends an `x`, is withdrawn, and so are open questions 35, 36 and 55 as far as they rest on it. L4 stays. New cases from C240 on: `x` on a row under each remaining offer and on an `unverified` row exits 5; an edit on an `unverified` row exits 5; and a row that `resolve --reject` left `rejected` is not in the review, also where it has an unrelated candidate (decision 2).
  - **D4.** The recovery specification (#321, #322) no longer lets an `x` in a review file reject: its R4 item 2, R8.4 and test CS11 name `resolve --reject` alone, and point to §10.4 for the group rule.
  - **C1.** `decide` refuses (exit 5, every staging table as it was) a file with `x` on a bank line, for each offer and each status of the row. The message has the line number and one fixed text, and nothing of the row. The text has to be true for every offer and status, and `s` is not legal everywhere: `no_create` and an `applied` row refuse it, and on an `unverified` row it changes nothing. So it says, in substance: `x` is no decision on a bank line; leave `?`, or mark `s` where the row takes it. The test follows the advice for each offer and status: `?` is accepted everywhere, `s` where the text's condition holds.
  - **C1b.** The withdrawn offer `orphan` loses its `x` too, in `_STATUSES` (`review_parser.py:81`) and in the message "an orphaned row takes only `x` or `m`" (`decide.py`, `only_orphan_decisions`), with the test that uses it (`tests/test_review_file.py:553`). Nothing else of that code changes.
  - **C2.** `review-file` writes no `x` and names it in no comment (today's held-match comment says "x rejects the row", `v1.md:1723`).
  - **C3.** A store with rows that `decide` set to `rejected` before the change is upgraded: they become `skipped`, and the next `propose` returns them to the review (#279). Every other column stays, but for a `chosen` match, which is cleared as `s` clears it on an `approved` row (no store has one today, since `decide` records no match yet).
    - **When.** The upgrade is a new schema version, the next free one, taken where the others are: `open_store` (`propose`, `review-file`), and `rules accept` in its own transaction. Opening the store a second time changes nothing more. `decide` upgrades nothing (`open_current`). On a store not yet upgraded it treats a `rejected` row as the base does, and refuses `x` all the same.
    - **The exception is written down.** The module says "no row is dropped or changed" (`src/autobook/staging.py:24-25`). That sentence, and ch.5 where it lists the schema versions, name this one step.
  - **C4.** `x` in a rule candidate file works as before. Each remaining offer accepts exactly the row statuses it accepts today without `x` (`_STATUSES`, `review_parser.py:77-85`), and `m` where it is accepted today. On an `unverified` row the message for an edit no longer names `x` (`decide.py:276`).
  - **C5.** `nox -s gate` passes, and every relative link in the changed documents resolves.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: The mark `x` on bank lines in the documents and in `review-file` and `decide`, and the rows it left behind. / out of scope: `x` in the rule candidate file; statements rejected at admission; `propose` finding a skipped line again (#279); building `autobook resolve --reject` (#38); proposal 0003, which shows `x` in its window (`0003-windowed-interface-and-command-line.md:218`, `:234`; a follow-up in `build-notes.md`); undo (0005 §10.5); completing a statement (#274); the withdrawn orphan and rebind code in the same modules, but for its `x` (C1b).

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (63 of 1666 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: unverifiable — security-relevant paths changed without a threat-model update: AGENTS.md src/autobook/pipeline/review_file.py src/autobo
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review of #303, which removes `x` from bank-line reviews and returns legacy rejected rows to the review workflow.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines an observable refusal, a one-time migration, and a recovery path for lines the user books by hand (`brief.md:14`, `brief.md:17`, `brief.md:20`). |
| C2 Reproduction (red pre-fix) | PASS | A synthetic pending row marked `x` returned exit 0 and became `rejected` in the base checkout, changing the store (`tests/test_review_no_reject.py:119`, `gate-logs/C4-verify.log:350`). |
| C3 Change | NEEDS-HUMAN | Decide whether to retain the undo wording in #303 and land the docs and code together. The brief excludes §10.5, and its new advice to mark a dependent approved match `s` is refused under `no_create` (`brief.md:33`, `brief.md:54`, `docs/design/proposals/draft/0005-beancount-ledger.md:2491`, `tests/test_review_no_reject.py:141`). |
| C4 Verification (red→green) | PASS | Independent bundle execution went from 63 failures of 1,666 to 1,666 passes. The host log also records successful format, lint, types, test, licence, spelling, and docs sessions, and the test image collected 4,669 tests (`gate-logs/C4-verify.log:2162`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | The direct cause was a mark that could leave a line outside the retry path. Refusing that mark and returning legacy rejections through the normal skip workflow restores reconsideration on the next proposal (`src/autobook/pipeline/review_parser.py:348`, `src/autobook/staging.py:311`, `tests/test_review_no_reject.py:374`). |
| T1 Structure | PASS | Refusal happens at row parsing before the decision can mutate staging, and the renderer refuses rejected rows before assigning a creation offer (`src/autobook/pipeline/review_parser.py:342`, `tests/test_review_no_reject.py:151`, `src/autobook/pipeline/review_file.py:488`). |
| T2 Shape | NEEDS-HUMAN | Settle the threat-model update at sign-off. The scanner flagged a change to sensitive paths, and the model still trusts review-file rejection and describes store upgrades as additive (`.oss-scanner/threat_model.md:66`, `.oss-scanner/threat_model.md:962`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | The upgrade is versioned and atomic, stays out of `decide`, and preserves a later rejection on reopen. The rollback and repeat-open checks both passed (`src/autobook/staging.py:782`, `tests/test_review_no_reject.py:314`, `tests/test_review_no_reject.py:343`, `tests/test_review_no_reject.py:360`). |
| T4 Contribution | N/A | Contribution artifacts are drafted after Check. The contribution gate owes its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the architecture describe when a rejected row can return. Its Correlator section says `propose` searches and proposes rejected rows again, while its Disposition section and passing status test show those rows are left as they are (`docs/design/architecture/05-building-block-view.md:896`, `docs/design/architecture/05-building-block-view.md:1558`, `tests/test_propose_again.py:483`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the review contract and one-time conversion, confirm that #38 ships with group-aware `resolve --reject`, and accept that removing evidence-only review leaves some same-amount entries ambiguous and closing balances deferred (`brief.md:44`, `docs/design/specs/recovery/v1.md:1425`, `docs/design/proposals/draft/0005-beancount-ledger.md:3809`). |

## Evidence

- Both local pytest legs used the same tests and Python 3.13 environment. The red leg imported production source archived from the supplied checkout's base commit. The green leg imported production source from the patched checkout. In a separate CLI reproduction the patch changed the outcome from exit 0 with a newly rejected row to exit 5 with the row still pending and the database byte-identical.
- The local `nox` rerun passed spelling and docs, including 268 relative links with zero broken. Its isolated environments could not obtain the pinned Ruff and mypy or install the test and build dependencies. The frozen host gate exercised those sessions successfully, including 4,657 tests and runtime licence checking (`gate-logs/C4-ci.log:12`, `gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:157`, `gate-logs/C4-ci.log:173`). Local pytest also collected 4,669 tests and skipped the optional Fava module. Docker access was unavailable locally. The frozen test-image log records the image build and collection (`gate-logs/C4-testenv-collect.log:10`, `gate-logs/C4-testenv-collect.log:41`).
- The patched CLI found the hand-written entry when it was the sole candidate and reported ambiguity when two entries matched. The rule-candidate `x` regression also passed (`tests/test_propose_again.py:330`, `tests/test_propose_again.py:351`, `tests/test_rules_accept.py:668`).
- The brief records the prior-art search by affected path. I cross-checked changed filenames in merged PRs for the renderer, parser, staging, architecture, and review spec. The repository's closed-unmerged search returned no PRs, and an open PR search for dropping the mark on bank lines returned no matches. The supplied base contains the skipped-row return path and the recovery prerequisite. [PR #213](https://github.com/Ralphovi/autobook/pull/213), [PR #216](https://github.com/Ralphovi/autobook/pull/216), [PR #225](https://github.com/Ralphovi/autobook/pull/225), [PR #276](https://github.com/Ralphovi/autobook/pull/276), [PR #290](https://github.com/Ralphovi/autobook/pull/290).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 303 / drop-x-for-bank-lines

**Result:** the code change (C1 to C4) was not refuted. Two statements the patch writes into the documents are wrong or incomplete.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/proposals/draft/0005-beancount-ledger.md:2490-2495`, repeated in `AGENTS.md:499` and `docs/design/architecture/06-runtime-view.md:708-709`: the new way out of a blocked undo is false for a no-create row. The text says the user marks a `pending` or `approved` dependent row `s`, "so this order always works".
  - **Failing case:** an `out_of_scope` row on a single-currency source (offer `no_create`) was matched with `m` to the entry an earlier batch created, so its `matched_entry` is that proposal ID and undo refuses. Marking the row `s` exits 5. I ran this against the patched code: "the review did not offer this status for the row; nothing was recorded".
  - **It also contradicts the spec:** `docs/design/specs/review-file/v1.md`, R6, says that under `no_create` "the parser MUST abort on it", and `_STATUSES` in `src/autobook/pipeline/review_parser.py:88` agrees.
  - For the `approved` row, `?` is the mark that works: `withdraw` clears a `chosen` match (`_changes` in `src/autobook/pipeline/decide.py`). For a `pending` no-create row holding a `search` match, `?` is a no-op and `s` is refused, so neither mark releases the claim.
  - The base said only "undoes or rejects them first"; this patch introduced the specific, wrong instruction. All three places need the no-create case.

- NEEDS-HUMAN [human] — `docs/design/proposals/draft/0005-beancount-ledger.md:2860-2868`: §11.2 does not say how a `rejected` row gets its match approved. It now says such a row "is in no review" while it is `rejected`, and also that `propose`, on finding exactly one candidate, "proposes the match as a new revision of the row".
  - **Failing case:** after `resolve --reject`, `propose` finds the user's entry. If the status stays `rejected`, the row is never listed, the match cannot be confirmed and the statement never completes. If it becomes `pending`, the row is under an ordinary offer again, where `a` is legal, and nothing says what then upholds "Autobook never creates its line again".
  - Neither 0005, `v1.md` (C244 covers only an unrelated entry) nor the recovery specification names the transition. The base had the same sentence about proposing the match; the new "in no review" rule is what makes the gap matter. The brief's decision 2 leaves it open too, so someone has to choose the status. It cannot occur before #38 builds `resolve --reject`.
  - The same rule breaks a sentence this patch edits at `:3526-3529`: in "**every** state" an "unrelated" judgement is "offered for review again". That cannot hold for a `rejected` row.

## Attempted and not refuted

- **Red→green evidence.** Re-run here with beancount, pytest and scikit-learn installed in a scratch environment. `tests/test_review_no_reject.py` plus six touched test modules: 653 passed. With only `src/` reverted, the new module gives 52 failed, 8 passed. The tests go through the real commands, parser and store.
- **What the red count means.** "63 of 1666 failed" (`C4-verify`) overstates the behavioural red. The `no_create` and `applied` cells of the `x` matrix were already refused with exit 5 on the base and are red only on the message text, and several failures in older test files are schema-version numbers. The remaining `x` cells do go from exit 0 to exit 5, so the proof stands.
- **Store upgrade** (`src/autobook/staging.py:306-316`, `:783-803`). Tried a second opening, an abandoned caller transaction, and a `rejected` row holding a `rebound` match with its old record and a typed-over account. After the next `propose` that last row was `pending` with no match and the typed-over account kept.
- **`decide` on a version 6 store.** It refuses `x`, leaves a `rejected` row as it was and does not upgrade the store.
- **Removed branches in `decide.py`** (`applied`, `repaired`, `unverified`, `_carried`). No remaining decision kind reaches a path that relied on `reject`.
- **Case IDs and links.** Every case ID that `v1.md` mentions without defining falls in its lists of withdrawn IDs. No reference-style link is left undefined in the two specifications or 0005.

## Notes for sign-off

- `C4-ci` was not re-run in full; its log shows every session green.
- `T2-threat-model` is `unverifiable` because `.oss-scanner/threat_model.md` was not touched. I searched that file for `x` and "reject" and found no statement that a review file can reject a bank line, so I see nothing there that this patch makes false.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review: issue 303, drop `x` for bank lines

**Attacker-reachable inputs this diff touches:** the review file as handed back (threat model, input 5): its status characters, and the counterparty memo text echoed beside them. The version 7 upgrade also rewrites rows that staging already holds; no outside text steers it.

## Findings

- NEEDS-HUMAN [impl] — **Unrated (documentation; no harm on the severity scale).** `.oss-scanner/threat_model.md:51`, `:66`, `:962`. The threat model says "each change that lands code updates this file to describe the code", and this patch leaves it unchanged (gate T2 flags the same). Three statements are now false:
  - `:51` says the store is "at schema version 6"; `src/autobook/staging.py:122` makes it 7.
  - `:66` says an older store "(version 1 to 5) is upgraded in place, additively". Version 7 is the one step that is not additive: it changes the status, and for a `chosen` match the claim, of every `rejected` row (`src/autobook/staging.py:311-316`).
  - `:962` lists the user's "reject" among the trusted decisions in the review file. `decide` now refuses it (`src/autobook/pipeline/review_parser.py:348-349`).

  Nobody controls this as an input. What goes wrong is that a later review relies on "additively" and misses that an upgrade can release a claim. To see it: open a version 6 store that has a `rejected` row with a `chosen` match, using `staging.open_store()`. The row comes back `skipped` with `matched_entry` NULL, as `test_opening_an_older_store_makes_its_rejected_rows_skipped_once` asserts. Fix: update those three passages.

No Critical, High, Medium or Low finding.

## What was checked

This was done by reading the source and the frozen gate logs. I ran no tests myself.

- **Forged or shifted rows.** `x` is judged only as the parsed status column, by `_check_status` (`review_parser.py:342-351`), so an `x` inside a memo is not read as a status. The rest of the row parsing is unchanged.
- **Leaks in the refusal.** The message is the fixed text `_NO_REJECT` plus a line number, with no memo, account or amount. The whole file is refused, and the tests assert that the store stays byte-identical for all 7 offers in all 6 statuses.
- **Booking without approval.** No offer gained a status: `_STATUSES` only loses `x`. A `rejected` row given to the renderer now raises an error (`review_file.py:494-495`), so it cannot fall through to an offer that takes `a`. `review-file` lists `pending` rows only, so normal use does not reach that error.
- **Double booking after the upgrade.** An upgraded row is `skipped`. The next `propose` returns it to `pending` with a new revision and no match (`staging.py:1433-1460`), so an older review cannot approve it from then on, and it still needs a fresh `a`. Between the upgrade and that `propose`, an older review can still approve the row. The base allowed that for a `rejected` row too, and it takes the user's own `a`.
- **Crash or re-run during the upgrade.** The row change and the version number are written in one transaction (`staging.py:775-776`, `:783-803`), and the version is read again under the lock. A crash leaves either the old state or the new one, and a second open changes nothing. The rollback inside `rules accept`'s transaction is tested.
- **Relinquished entries.** `resolve --reject` is not built, so no store can yet hold a `rejected` row that this step would wrongly revive. `_SCHEMA_7` runs without a version guard (`staging.py:802`), which is correct while 7 is the latest version. Whoever adds version 8 must guard it, or it would revive entries the user had taken over.
- **Unverified rows.** Any edit is refused, and no review file can now give up such a claim. That moves to `resolve --reject`, as the brief's decision 1 records. No code sets `unverified` yet.
- **Money, model adapter, paperless, ledger writes.** The source changes touch none of these.
- **Test coverage.** The tests cover the refusal paths as well as the friendly one. Gate C4-verify was red without the fix (63 of 1666 failed) and green with it. The fixtures I read are synthetic.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether to retain the undo wording in #303 and land the docs and code together. The brief excludes §10.5, and its new advice to mark a dependent approved match `s` is refused under `no_create` (`brief.md:33`, `brief.md:54`, `docs/design/proposals/draft/0005-beancount-ledger.md:2491`, `tests/test_review_no_reject.py:141`).
- [ ] T2 Shape — Settle the threat-model update at sign-off. The scanner flagged a change to sensitive paths, and the model still trusts review-file rejection and describes store upgrades as additive (`.oss-scanner/threat_model.md:66`, `.oss-scanner/threat_model.md:962`, `gate-logs/T2-threat-model.log:10`).
- [ ] T5 Judgment — Make the architecture describe when a rejected row can return. Its Correlator section says `propose` searches and proposes rejected rows again, while its Disposition section and passing status test show those rows are left as they are (`docs/design/architecture/05-building-block-view.md:896`, `docs/design/architecture/05-building-block-view.md:1558`, `tests/test_propose_again.py:483`).
- [ ] Validation — fitness-to-purpose — Approve the review contract and one-time conversion, confirm that #38 ships with group-aware `resolve --reject`, and accept that removing evidence-only review leaves some same-amount entries ambiguous and closing balances deferred (`brief.md:44`, `docs/design/specs/recovery/v1.md:1425`, `docs/design/proposals/draft/0005-beancount-ledger.md:3809`).
- [ ] `docs/design/proposals/draft/0005-beancount-ledger.md:2490-2495`, repeated in `AGENTS.md:499` and `docs/design/architecture/06-runtime-view.md:708-709`: the new way out of a blocked undo is false for a no-create row. The text says the user marks a `pending` or `approved` dependent row `s`, "so this order always works".
- [ ] `docs/design/proposals/draft/0005-beancount-ledger.md:2860-2868`: §11.2 does not say how a `rejected` row gets its match approved. It now says such a row "is in no review" while it is `rejected`, and also that `propose`, on finding exactly one candidate, "proposes the match as a new revision of the row".
- [ ] **Unrated (documentation; no harm on the severity scale).** `.oss-scanner/threat_model.md:51`, `:66`, `:962`. The threat model says "each change that lands code updates this file to describe the code", and this patch leaves it unchanged (gate T2 flags the same). Three statements are now false:
- [ ] T2 security-relevant change also updates the threat model unverifiable — security-relevant paths changed without a threat-model update: AGENTS.md src/autobook/pipeline/review_file.py src/autobo
- [ ] **A row that `resolve --reject` leaves `rejected` has no defined offer once `evidence_only` is withdrawn.** Decision 2 keeps the status `rejected` for these rows, and D3 withdraws the only offer they can have (v1.md, *Offer*, item 1). Decision 3 argues only for `skipped` rows. The code shows the risk: `_offer` (`src/autobook/pipeline/review_file.py:346-349`) returns `evidence_only` for `rejected` first, so with that branch gone such a row falls through to `full` or `no_chosen_match`, which offer `a`. That is a create over an entry that still carries the row's `autobook-id`, against Decision 2's "never creates it again". 0005:3785-3792 also gives the evidence-only review as the reason "one rejected row cannot defer later assertions for good", and that protection goes for these rows too. The brief should say whether the review lists such a row, with which offer and marks, and how its unrelated evidence is cleared. It should add a case for it.
- [ ] **C1's fixed text "names `s`" for every offer and status, but `s` is wrong advice for several of them.** (a) On an `unverified` row `s` is a no-op that keeps the hold (v1.md:825; `decide.py`, `unverified()`), while Decision 1 sends the user to `resolve --reject`. (b) Under the offer `no_create`, `s` is itself refused (`review_parser.py:83`, `"no_create": "?"`; v1.md R6: "the parser MUST abort on both"). (c) On an `applied` row `s` exits 5 and needs `autobook undo` (v1.md:837). A user who follows the message gets a second refusal or a silent no-op. The issue asks for a text that names `s`, but it does not weigh these cases. Either let the text differ by offer and status, or word it so it is true for all, and have C1's test assert that.
- [ ] **C4 is false as written: "so do `s`, `a`, `m` and `?` on every row kind" work as before.** They are not all legal on every kind today (`_STATUSES`, `review_parser.py:77-85`), and D3 removes one kind, `evidence_only`. The edit refusal on `unverified` rows also changes: v1.md:826 and `decide.py:276` say "only `x` goes with an edit on an unverified row". The brief does not say what replaces that rule or its message. Restate C4 as "each remaining offer accepts exactly its present statuses minus `x`", and list this cell in D3.
- [ ] **The orphan offer is caught between C1 and the scope line.** C1 covers "each offer", but Scope puts "the withdrawn orphan and rebind code in the same modules" out of scope. That code offers `x`: `"orphan": "?x"` (`review_parser.py:81`), and the message "an orphaned row takes only `x` or `m`" (`decide.py`, `only_orphan_decisions`). `tests/test_review_file.py:553` still exercises the offer. If Do obeys the scope line, `x` survives under one offer. If Do obeys C1, it edits code declared out of scope. Say which: for example, remove `x` there and leave the rest.
- [ ] **C3 says "is upgraded" and "a second start" without saying which command upgrades.** `decide` opens the store with `open_current`, which "creates and upgrades nothing" (`staging.py:25-30`, `:548`; `cli.py:605`). Only `propose` and `review-file` use `open_store` (`cli.py:450`, `:512`), and `rules accept` upgrades inside its own transaction. So `decide` can run on a store that still holds `rejected` rows, and the brief does not define what it does with them. Name the trigger commands and that interim behaviour. The step also breaks a documented rule that the brief never mentions: "columns and tables are added, and no row is dropped or changed" (`staging.py:24-25`). State the exception and which documents record the new schema version.
- [ ] **C3 and the peer callsite contradict each other on a row with a chosen match.** C3 says "nothing else of them changes". *Citations expected* says an upgraded row "must look like" what `case "skip"` leaves. In `_changes` (`decide.py`), `skip` on an `approved` row with a `chosen` match clears `matched_entry` and `match_source`, and `reject` does not. A status-only upgrade would therefore leave a `skipped` row with a chosen match, which `s` never produces. `decide` cannot yet record matches, so this may not occur in a real store, but a fixture written from either sentence can fail the other. Pick one rule.
- [ ] **Decision 1 takes away the only planned review-file way out for `unverified` rows in favour of a command that does not exist, and calls it harmless.** `autobook resolve` is in 0005 §10.4 but not in `src/autobook/cli.py`. The brief is right that no row can be `unverified` before #38 (`correlator.py:165`), so nothing breaks today. But the group-reach rule G1 and its open questions 35, 36 and 55 are then deleted from `v1.md` while #302, where `resolve --reject` is specified, is unwritten. Nothing here requires the G1 content to be carried over; the *Ordering note* only says "whichever comes second follows the other". Name where the group rule lives after this lands: 0005:1778-1785 states it through the `x` that is being removed.
- [ ] **"No replacement is needed" (Decision 3) overstates what a skipped row can do.** The evidence-only review let the user mark `u` on the exact candidates of any rejected row (R5; 0005:3789-3792). A skipped row that can be created usually gets `no_chosen_match`, and R5 says such a row "carries no `u`: it can be created". So a line the user skipped and booked by hand, where an unrelated entry of the same amount also exists, gets no `u`, and `m` is illegal on it too (v1.md, *Offer*, item 5). The human should confirm this as an accepted loss, or as something #299 covers, and not as an equivalence.
- [ ] **D1's inventory misses hits in its own files, so its check would pass with contradictions left.** Not listed: chapter 6 `:267-270` ("in review for m, s or x … or for an evidence-only decision"), although D1 names chapter 6; chapter 5 `:1437` (evidence-only decision), `:1538` (renderer covers "rejected" rows) and `:1663-1664` (rejecting an `unverified` row, G1); and 0005 `:2851-2854` ("the user rejected it"), the §11.2 text D2 must rewrite. The chapter 6 line writes `x` without backticks, so the prescribed search for `` `x` `` finds it only through "evidence-only". Add these lines and search for a bare `x` in mark lists too.
- [ ] **Another design document still offers `x` for bank lines and is outside D1.** The draft proposal `0003-windowed-interface-and-command-line.md` has "`s` Skip, `x` Reject" at `:218` and the key `x` "set the status of the selected" row at `:234`. After this lands, 0003 and 0005 disagree. Add it to D1, or name it as a follow-up. (0001 `:773` has the old text as well, but is earlier design.)
- [ ] **This is more than one change, and the brief leaves the split open.** The issue says "This is probably two slices: the documents first, then the code". The brief agrees that D1 to D3 need none of #279's code and could land at once, then bundles them behind #279 anyway, at `Difficulty: high`. `dependency-state.json` shows 279 only as `PLANNED`, so the documents would wait on unbuilt code. The bundle also holds three separable decisions: dropping `x`, withdrawing `evidence_only` and G1, and a store migration. Recommend splitting by default instead of "if you want the split, say so".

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — T2 Shape — Settle the threat-model update at sign-off. The scanner flagged a change to sensitive paths, and the model still trusts review-file rejection and describes store upgrades as additive (`.oss-scanner/threat_model.md:66`, `.oss-scanner/threat_model.md:962`, `gate-logs/T2-threat-model.log:10`).; T5 Judgment — Make the architecture describe when a rejected row can return. Its Correlator section says `propose` searches and proposes rejected rows again, while its Disposition section and passing status test show those rows are left as they are (`docs/design/architecture/05-building-block-view.md:896`, `docs/design/architecture/05-building-block-view.md:1558`, `tests/test_propose_again.py:483`).; `docs/design/proposals/draft/0005-beancount-ledger.md:2490-2495`, repeated in `AGENTS.md:499` and `docs/design/architecture/06-runtime-view.md:708-709`: the new way out of a blocked undo is false for a no-create row. The text says the user marks a `pending` or `approved` dependent row `s`, "so this order always works".; **Unrated (documentation; no harm on the severity scale).** `.oss-scanner/threat_model.md:51`, `:66`, `:962`. The threat model says "each change that lands code updates this file to describe the code", and this patch leaves it unchanged (gate T2 flags the same). Three statements are now false:. Deferred, not addressed here: 13 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 11 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
