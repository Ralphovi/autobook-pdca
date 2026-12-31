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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (63 of 1671 failed), green with it
- C4 test environment imports every test module (pytest --collect-only): pass — PASS — the test environment imports every test module
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — security-relevant paths touched and the threat model updated: AGENTS.md src/autobook/pipeline/review_file.py src/autoboo
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #303 removes bank-line rejection from saved reviews and reopens legacy rejected proposals for booking or matching.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the combined documentation and implementation scope and clear prior art before sign-off. The brief proposes a docs-first split and records a path-based search citing PR #216 and #279. The target's single baseline commit and the frozen logs leave merged and closed/rejected history independently unconfirmed (`brief.md:28`, `brief.md:41`, `brief.md:56`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, `decide` accepted a pending row marked `x` with exit 0 and changed staging. The legacy row also stayed rejected on opening the store and on the next `propose` (`tests/test_review_no_reject.py:121`, `tests/test_review_no_reject.py:341`, `tests/test_review_no_reject.py:401`). |
| C3 Change | PASS | A rejected bank-line mark now preserves the whole batch, legacy rows rejoin the queue on the next `propose`, and rule-candidate rejection remains usable (`tests/test_review_no_reject.py:151`, `tests/test_review_no_reject.py:401`, `tests/test_rules_accept.py:729`). |
| C4 Verification (red→green) | PASS | The independent stash run reproduced three behavioral failures and all 65 bundle-specific tests passed after restore. The frozen host ran the wider red→green, full nox suite and container collection successfully (`gate-logs/C4-verify.log:35`, `gate-logs/C4-verify.log:2160`, `gate-logs/C4-ci.log:147`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Removing the terminal review decision and reopening the rows it stranded restores the route to a booked or matched line. The fix adds no capability probe, and grouped rejection of unverified rows has one specified recovery entry point (`src/autobook/pipeline/review_parser.py:348`, `src/autobook/staging.py:312`, `docs/design/specs/recovery/v1.md:505`). |
| T1 Structure | PASS | The parser owns the refusal before decisions are planned or stored, and the renderer excludes rejected proposals at offer selection. Both use the existing review boundary (`src/autobook/pipeline/review_parser.py:342`, `src/autobook/pipeline/decide.py:1006`, `src/autobook/pipeline/review_file.py:488`). |
| T2 Shape | PASS | The threat model covers both affected trust surfaces, including the migration's saved-review window and the line-number-only refusal. The changed paths agree with the scanner record (`.oss-scanner/threat_model.md:66`, `.oss-scanner/threat_model.md:784`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | A rollback restores both proposal rows and schema version, and reopening an upgraded store leaves later rejected rows intact. These checks cover interrupted and repeated opens (`src/autobook/staging.py:783`, `tests/test_review_no_reject.py:341`, `tests/test_review_no_reject.py:370`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate deferred its substantive audit to the required publish rerun (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Correct the undo guidance and exercise an actual held no-create match. The described withdrawal assumes an `m` to clear, but an identical entry can hide that mark and leave the dependent claim blocking undo (`docs/design/proposals/draft/0005-beancount-ledger.md:2494`, `docs/design/specs/review-file/v1.md:1247`, `tests/test_review_no_reject.py:227`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Accept or revise the new review contract and approval rules. Same-amount ambiguity can leave a hand-booked line unresolved, a saved `a` can still approve a migrated row before `propose` refreshes its revision, and #38 must deliver grouped `resolve --reject` when it introduces unverified rows (`brief.md:46`, `brief.md:68`, `docs/design/proposals/draft/0005-beancount-ledger.md:3823`, `.oss-scanner/threat_model.md:72`). |

**Independent checks and runner limits**

- The local nox rerun passed format, lint, types, licences, spelling and docs, including 268 relative links. The test session reported 4,544 passes and 118 Paperless outcomes caused by the sandbox denying socket creation. The frozen host ran all 4,662 eligible tests successfully. Local collection found 4,677 tests with Fava installed. Docker access was denied by the sandbox, and the frozen container log records 4,674 tests collected (`gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:173`, `gate-logs/C4-testenv-collect.log:11`, `gate-logs/C4-testenv-collect.log:41`).
- With a synthetic ledger containing the first-side entry and an identical copy, the renderer produced a held no-create review with `?` and no `m`. `decide` kept the approved claim on `?` and refused `s` and `a` with exit 5. Removing the copy and rendering a fresh review exposed `m`. Clearing it then released the claim. The existing test creates its review before assigning the match, so it only exercises withdrawal on a review without a held match. The same guidance appears in `AGENTS.md:499` and `docs/design/architecture/06-runtime-view.md:709` (`src/autobook/pipeline/review_file.py:535`, `src/autobook/pipeline/review_parser.py:845`, `tests/test_review_no_reject.py:227`).
- The local hand-booking tests reproduced a match with one candidate and an ambiguity with two. A separate CLI exercise confirmed that a saved `a` can approve a migrated row while its revision is still current (`tests/test_propose_again.py:330`, `tests/test_propose_again.py:351`, `.oss-scanner/threat_model.md:72`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 303, drop `x` for bank lines

**Result: I tried to refute the evidence, the fix and the verdict, and could not.** No
finding needs a rebuild or a human decision beyond those the brief already puts to the
human, so there is no NEEDS-HUMAN bullet.

## What I attacked

- **The red→green evidence holds.** In my own virtualenv, the 12 changed or new test files
  give 1671 passed with the fix, as in `gate-logs/C4-verify.log`. The new
  `tests/test_review_no_reject.py` alone, over the unfixed base, gives 52 failed and 13
  passed. The 13 are guards for C4 and similar, not proof of the fix. The refusal and upgrade
  tests run the real commands and `open_store` over a real SQLite file
  (`tests/test_review_no_reject.py:121`, `:341`). I did not re-run `nox -s gate`; for it I
  rely on `gate-logs/C4-ci.log`.
- **A store that a real `x` left behind.** I ran the base code to `decide` an `x`, which left
  a version 6 store with a `rejected` row, then ran the fixed code on that store. `propose`
  upgraded it to version 7, the row came back with a higher revision, and a new review
  approved it. This does not depend on the test's `UPDATE ... SET status = 'rejected'`
  shortcut.
- **Weak assertions.** Six mutations each turned a test red: not clearing `matched_entry` of a
  `chosen` match, running the version 6 step again on a version 6 store, upgrading `approved`
  rows too (`src/autobook/staging.py`, `_SCHEMA_7` and `_upgrade`), allowing `s` under
  `orphan` and under `evidence_only` (`src/autobook/pipeline/review_parser.py:82`), and
  dropping the renderer's refusal of a `rejected` row
  (`src/autobook/pipeline/review_file.py:495`).
- **Side effects of removing the `reject` branches.** By reading `applied()`, `repaired()`,
  `unapplied()`, `_carried()` and `_decoded()` in `decide.py` and `review_parser.py`, I found
  no remaining decision whose outcome changes. The parser's fall-through to `skip` is
  reachable only for `s`, since `_check_status` refuses every other mark first
  (`src/autobook/pipeline/review_parser.py:348`).
- **The findings carried forward from iteration 1.**
  - The blocked-undo text now covers the row that takes no `s`
    (`docs/design/proposals/draft/0005-beancount-ledger.md:2490`), and a test covers its
    `approved` case (`tests/test_review_no_reject.py:215`).
  - The Correlator section now says `propose` leaves a `rejected` row alone
    (`docs/design/architecture/05-building-block-view.md:896`), which matches the code: only
    `skipped` rows are returned (`src/autobook/staging.py:1449`).
  - The threat model describes the row-changing upgrade and the refusal of `x`
    (`.oss-scanner/threat_model.md:66`, `:784`, `:971`).
- **Specification consistency.** Every withdrawn case ID in
  `docs/design/specs/review-file/v1.md` is now named only in the list of withdrawn IDs
  (`:2196-2205`). No reference link in the changed documents is newly undefined or unused.
  Outside that specification, no document still cites G1 or `evidence_only`.

## Observations (no action required for this diff)

- `src/autobook/pipeline/correlator.py:160`: the docstring still says a `rejected` row's match
  "is proposed as the row's next revision". Nothing passes such a row today
  (`src/autobook/staging.py:960` selects `pending` only), and the corrected chapter 5 text
  says so. The patch does not touch this file, and the sentence describes the design that
  comes with #38, so it can be reworded there.
- `docs/design/proposals/draft/0003-windowed-interface-and-command-line.md:171` also offers
  "reject" in the review. The brief puts proposal 0003 out of scope but names only `:218` and
  `:234`, so the follow-up should include `:171`.
- `src/autobook/staging.py:803`: the version 7 step has no version guard, unlike the
  steps before it. That is correct while 7 is the newest version. Whoever adds version 8 must
  guard it, or rows that `resolve --reject` left would become `skipped`. The comment above
  `_SCHEMA_7` says this, but no test can catch it yet.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs touched:** the review file as handed back (threat model input 5: the user's marks, plus echoed memo text). The diff also rewrites decision state in the staging store (upgrade to version 7), where the threat model's "accident" source applies (old review file, crash, re-run).

## Findings

No finding on the threat model's severity scale, and nothing that needs a human decision on security grounds.

## What was checked

- **`x` on a row line** (`src/autobook/pipeline/review_parser.py:342-351`). It is refused in the syntax check, before the row's offer or status is looked up, so no offer or status lets it through. The message is fixed text (`:93`) and quotes nothing from the file. The whole file is refused and nothing is recorded. The new test covers all seven offers against all six statuses, plus one `x` among valid rows (`tests/test_review_no_reject.py`, `test_x_is_refused_and_the_advice_of_the_refusal_holds`, `test_one_x_refuses_the_whole_file`).
- **The parser's final `return "skip"`** (`review_parser.py:849`). It used to tell `s` from `x`. Only `s` can reach it now, because `_check_status` admits only `a`, `?` and `s` on a row line. No unknown mark is silently read as a skip.
- **Wider approvals.** `_STATUSES` (`review_parser.py:82-90`) only loses `x`; no offer gains `a` or `s`. A recorded `evidence_only` review still takes no `a`.
- **A rejected row offered `a` by accident.** With the evidence-only offer gone, `_offer` raises for a `rejected` row (`src/autobook/pipeline/review_file.py:494-495`) instead of falling through to an offer with `a`. `review-file` lists `pending` rows only. Both are tested.
- **The version 7 upgrade** (`src/autobook/staging.py:312-317`, `:783-804`). It runs in the transaction already begun, re-reads the version under the lock, and returns early at version 7. A crash therefore leaves version 6 whole, and a second open changes nothing. It sets no approval and touches only `rejected` rows. Rollback inside a caller's transaction and run-once are tested.
- **An old review replayed after the upgrade.** The upgrade keeps `revision`, so a review written before the `x` can still approve the row until the next `propose`. This is not a regression: the base already lets `a` approve a `rejected` row at the same revision, it takes the user's own `a`, and `return_skipped` (`staging.py:1438`) then raises the revision. The threat model now states it.
- **Claims and double booking.** `skipped` and `rejected` are treated alike in the claim check (`src/autobook/pipeline/decide.py:758`) and in the transfer screen (`src/autobook/pipeline/disposition.py:1061`). The status change therefore neither releases nor takes a claim.
- **Privacy, money and boundaries.** The diff adds no log line, network call, model input, float or import on these paths. The new error and comment texts are fixed.

## Note for #38 (unrated; not a defect in this diff)

- `src/autobook/staging.py:306-317`: the upgrade assumes that every `rejected` row in a store below version 7 came from an `x`. `decide` opens older stores without upgrading them (`open_current`, `:700`). If the future `resolve --reject` did the same, it could write `rejected` into a version 6 store. The later upgrade would make that row `skipped`, and `propose` would offer again a line whose entry is already in the ledger, which risks a double booking. `resolve --reject` must require or perform the upgrade first, and must raise the row's revision as the specification says (`docs/design/specs/review-file/v1.md:850`), because `decide` itself treats a `rejected` row like a `skipped` one. Nothing can reach this today: `resolve` is not built.

## Limits

- I could not run the tests here: the local Python lacks a module they need. Test results are from the frozen gate logs: `gate-logs/C4-ci.log` (gate green) and `gate-logs/C4-verify.log` (red without the fix, 63 of 1671 failed; green with it). The rest is from reading the source.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the combined documentation and implementation scope and clear prior art before sign-off. The brief proposes a docs-first split and records a path-based search citing PR #216 and #279. The target's single baseline commit and the frozen logs leave merged and closed/rejected history independently unconfirmed (`brief.md:28`, `brief.md:41`, `brief.md:56`).
- [ ] T5 Judgment — Correct the undo guidance and exercise an actual held no-create match. The described withdrawal assumes an `m` to clear, but an identical entry can hide that mark and leave the dependent claim blocking undo (`docs/design/proposals/draft/0005-beancount-ledger.md:2494`, `docs/design/specs/review-file/v1.md:1247`, `tests/test_review_no_reject.py:227`).
- [ ] Validation — fitness-to-purpose — Accept or revise the new review contract and approval rules. Same-amount ambiguity can leave a hand-booked line unresolved, a saved `a` can still approve a migrated row before `propose` refreshes its revision, and #38 must deliver grouped `resolve --reject` when it introduces unverified rows (`brief.md:46`, `brief.md:68`, `docs/design/proposals/draft/0005-beancount-ledger.md:3823`, `.oss-scanner/threat_model.md:72`).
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
- [ ] C3 Change — Decide whether to retain the undo wording in #303 and land the docs and code together. The brief excludes §10.5, and its new advice to mark a dependent approved match `s` is refused under `no_create` (`brief.md:33`, `brief.md:54`, `docs/design/proposals/draft/0005-beancount-ledger.md:2491`, `tests/test_review_no_reject.py:141`).
- [ ] `docs/design/proposals/draft/0005-beancount-ledger.md:2860-2868`: §11.2 does not say how a `rejected` row gets its match approved. It now says such a row "is in no review" while it is `rejected`, and also that `propose`, on finding exactly one candidate, "proposes the match as a new revision of the row".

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
- Iteration delta (if iterating): Auto-iterate (round 2): rebuilding for the implementation-level findings — T5 Judgment — Correct the undo guidance and exercise an actual held no-create match. The described withdrawal assumes an `m` to clear, but an identical entry can hide that mark and leave the dependent claim blocking undo (`docs/design/proposals/draft/0005-beancount-ledger.md:2494`, `docs/design/specs/review-file/v1.md:1247`, `tests/test_review_no_reject.py:227`).. Deferred, not addressed here: 12 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-26

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 11 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
