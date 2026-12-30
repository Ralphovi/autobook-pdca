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
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): pass — C4 PASS — red without the fix (68 of 1685 failed), green with it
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

Issue #303 removes `x` from bank-line reviews and returns rows rejected by older reviews to the booking workflow.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The contract gives a testable exit-5 refusal with no staging changes, a path for legacy rows to return, and one recovery command for rejecting an unresolved group (`docs/design/specs/review-file/v1.md:1725`, `docs/design/specs/recovery/v1.md:505`, `brief.md:20`). |
| C2 Reproduction (red pre-fix) | PASS | With the production patch stashed, `decide` accepted `x` on a pending row, exited 0, and changed staging. Opening the version 6 store also left its rejected rows stranded (`tests/test_review_no_reject.py:124`, `tests/test_review_no_reject.py:511`). |
| C3 Change | NEEDS-HUMAN | Decide whether to ship the contract and implementation together. A docs-first release can follow #322 on its own, while the combined release also needs #279 to return migrated rows to review (`brief.md:56`, `tests/test_review_no_reject.py:571`). |
| C4 Verification (red→green) | PASS | Both targeted failures reproduced locally before restoration, then all 1,685 bundle tests passed. The frozen logs also show the full nox gate and container collection passing (`gate-logs/C4-verify.log:2320`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-testenv-collect.log:41`). |
| C5 Causal adequacy | PASS | Refusing `x` before the file records any approval removes the route that stranded new rows, and the migration plus the next `propose` restores review for existing rows (`src/autobook/pipeline/review_parser.py:348`, `tests/test_review_no_reject.py:154`, `tests/test_review_no_reject.py:571`). |
| T1 Structure | PASS | The refusal follows the common bank-row parser, rejects a mixed file as a unit, and preserves `x` for rule candidates (`src/autobook/pipeline/review_parser.py:342`, `tests/test_review_no_reject.py:154`, `tests/test_rules_accept.py:729`). |
| T2 Shape | PASS | The sensitive-path check is corroborated by the diff. The threat model covers both the fixed diagnostic that keeps row contents out of the error and the saved-review window during the staging upgrade (`.oss-scanner/threat_model.md:69`, `.oss-scanner/threat_model.md:784`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | PASS | Tests confirm the one-time upgrade rolls back with its caller, a second open leaves a subsequent rejection intact, and `decide` can use a version 6 store without upgrading it (`tests/test_review_no_reject.py:511`, `tests/test_review_no_reject.py:540`, `tests/test_review_no_reject.py:557`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The publish gate runs the substantive audit (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path prior-art result for merged and closed or rejected work before sign-off. The brief records that the search ran and names #216 and #279. The target's affected-path history exposes one synthetic base commit and no remotes (`brief.md:41`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Accept that legacy rejections return to review, an older saved approval can still be submitted before reproposal, and ambiguous manual bookings may need ledger edits. Require `resolve --reject` when #38 makes `unverified` rows reachable (`.oss-scanner/threat_model.md:69`, `docs/design/proposals/draft/0005-beancount-ledger.md:3860`, `brief.md:46`). |

The independent pytest rerun used cached Python 3.13 packages and collected all 4,688 tests. Local nox ran spelling and documentation checks, including 269 relative links with zero broken. The isolated nox environments could not install their dependencies, and the reviewer could not access the Docker daemon. The frozen nox run recorded formatting, lint, types, 4,676 tests, licences, spelling and docs passing. The frozen Docker run recorded collection of 4,688 tests (`gate-logs/C4-ci.log:147`, `gate-logs/C4-ci.log:177`, `gate-logs/C4-testenv-collect.log:41`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 303, drop `x` for bank lines

I re-ran the proof in a scratch virtualenv, with the patched tests over the base `src/` and then over the patched `src/`.
Five of the bundle's test modules gave 62 failed / 333 passed on the base and 395 passed with the fix. Eight more modules passed with the fix (1300).
The red→green evidence is real and runs through the production CLI (`cli.main(["decide", …])`, `staging.open_store`). One refutation succeeded.

- NEEDS-HUMAN [impl] — **On an `unverified` row that holds a match, the advice in the new refusal is false, and the new tests avoid that case.** C1 requires "`?` is accepted everywhere", and the refusal says "leave `?`" (`src/autobook/pipeline/review_parser.py:94`).
  - **Failing case:** take a row that is `unverified` with a `chosen` match and an identical copy of the entry in the ledger, which is the state the new comment is for. Save the review **as written**. `decide` exits 5, "the row no longer holds the match the review showed", and records nothing for any row in the file.
  - **How far it goes:** I ran all five offers. With the copy, `?`, `a` and leaving the row out all exit 5, and only `s` passes. Under `no_create`, `s` exits 5 too, so no mark on the row line and no omission lets that review be saved. Without the copy, the file as written also exits 5 until the user clears the pre-marked `m`.
  - **Cause:** `_held_match` treats `unverified` like `approved` (`src/autobook/pipeline/review_file.py:520`), but `_check_reasserted` accepts a held match only on an `approved` row (`src/autobook/pipeline/decide.py:771-784`).
  - **Conflict with the specification:** for this row, R4 in `docs/design/specs/review-file/v1.md` (*An `unverified` row, never pre-marked*) requires `held_match` `null` and no `m`. C190 (`v1.md:2808`), which this patch rewrites, requires "saved as written, and without the row: accepted each time".
  - **Why the tests are green:** `tests/test_review_no_reject.py:140` checks `?` only on `unverified` rows without a match. The test that cites C190 (`:362-365`) tries `a`, `s`, `m` and `u` with the copy but never the unedited file. Without the copy it clears the `m` before saving, and its comment at `:391` admits that the renderer breaks R4.
  - **Scope:** the base refuses the unedited file in the same way, and no command can produce an `unverified` row before #38. The defect is therefore latent. What this patch adds is the advice, the comment and the C190 claim that rest on it.
  - **Fix:** record no held match and write no `m` for an `unverified` row, still write the comment, and assert the unedited and omitted saves. If that is too wide for this narrow rebuild, stop citing C190 as covered and record the gap against #38.

- **Documentation nit, no decision needed.** The rewritten undo paragraph in `docs/design/architecture/06-runtime-view.md:705-713` says how `applied`, `pending` and `approved` rows give up an entry, but leaves out `unverified` rows and `resolve --reject`. `0005` §10.5 and `AGENTS.md:496-502` both include them. The base list lacked `unverified` too, but its general "undone or rejected first" is now gone.

- **"68 of 1685 failed" overstates the behavioural red.** `test_x_is_refused_and_the_advice_of_the_refusal_holds` supplies 42 of the 68 failures. In some of them the base already exited 5 and only the message differs, for example `x` under `no_create` or on an `applied` row. Cases such as `full-pending` are red on the exit code, so the C1 proof stands.

Attempted and could not refute:

- **Version 7 upgrade** (`src/autobook/staging.py:306-317`): it runs once, under the write lock, and rolls back with the caller's transaction. It clears only `chosen` matches, as `s` does on an `approved` row. The module comment warns that a later version must not re-run it.
- **Approval after the upgrade:** an older review can still approve an upgraded row because its revision is kept. The threat model says so, and the base allowed the same on a `rejected` row.
- **`x` on `approved` rows with a match**, under all five offers, with and without a copy: refused each time with the one fixed text.
- **Held-match comment on `approved` rows:** the file saved as written is accepted under all five offers.
- **References:** no undefined link label in the changed specifications, `0005`, `AGENTS.md` or chapter 6. The withdrawn case IDs in `v1.md` are listed there as not reused.
- **Leftover `x`:** I found no text in `0005`, `v1.md`, `AGENTS.md` or chapters 3, 5 and 6 that still offers `x` for a bank line.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory): issue 303, drop `x` for bank lines

**Untrusted or fallible inputs this diff touches:** the saved review file (its status marks and typed-over accounts), as read by `decide`; and the rows of an older staging store, which the version 7 upgrade changes. No statement, memo, model, document or credential path changes.

**Result: no finding on the threat model's scale.** There are no NEEDS-HUMAN bullets.

## What I checked

- **`x` on a row line.** `src/autobook/pipeline/review_parser.py:349` refuses it in the parser's status check, before the row's offer or status is looked at. The message is one fixed text plus the line number, so no memo, account or ID can reach stderr through it. `_STATUSES` (`review_parser.py:82`) allows no `x` under any offer, so removing the reject outcomes in `decide.py` leaves no mark that falls through. In particular, `_decoded`'s final `return "skip"` (`review_parser.py`, end of the function) is reached only by `s`. An `x` on a candidate line is still an unknown mark. One `x` refuses the whole file, including rows marked `a`.
- **Old reviews that recorded `evidence_only`.** The parser still knows that offer, with `?` alone, and still refuses `m` under it. Such a review cannot gain an `a`.
- **Can a rejected row be offered a create?** `_offer` (`src/autobook/pipeline/review_file.py:494`) now raises for a `rejected` row instead of falling through to an offer with `a`. `review-file` lists `pending` rows only, so this is a backstop and not a crash an input can reach.
- **The version 7 upgrade** (`src/autobook/staging.py:312`).
  - It runs in the same transaction as the version bump, under `BEGIN IMMEDIATE`, with the version read again under the lock. A crash leaves the old store or the new one, and a second open changes nothing.
  - It approves nothing. `skipped` and `rejected` both claim no entry (`staging.py:538`), so no claim appears or disappears.
  - It keeps the row's `revision`, so an older review can still approve the row until the next `propose`. The base allowed the same on a `rejected` row, it needs the user's own `a`, and the threat model now says so (`.oss-scanner/threat_model.md:66-74`). It is not a regression.
  - The next `propose` gives the row a new revision and clears its match before searching again (`Store.return_skipped`, `staging.py:1438`). A line the user rejected and then booked by hand returns as `?`, not as an approval.
- **`unverified` rows.** An edit there still exits 5. The new comment for a match whose line an identical entry shares (`review_file.py:850`) no longer promises a withdrawal that would be a no-op. It is fixed text.
- **The designed undo and create bars.** The undo condition moved from "the row is not `rejected`" to "`resolve --reject` has not left the entry to the user", also once the row is `pending` again. This is stricter, and `0005` §10.5 and §11.2, the recovery specification and the threat model agree on it. As the review-file rules stand, an `a` on such a returned row could still create the line a second time. That is not reachable today: nothing writes `rejected` until `resolve --reject` exists. The patch records it as something #38 must settle first (`docs/design/specs/review-file/v1.md`, open question 61), so I do not raise it.

## Tests

The hostile and mistaken cases are covered, not only the friendly path. `tests/test_review_no_reject.py:124` tries `x` under every offer and row status and checks the exact message and an unchanged store. Others cover one `x` beside an `a` (`:154`), an edit on an `unverified` row (`:206`), a `rejected` row with candidates (`:440`), an upgrade that runs once (`:511`), one rolled back with its caller's transaction (`:540`), and `decide` upgrading nothing (`:557`).

I could not re-run the suite: `beancount` is not installed here, so 67 of the 79 tests in the new file fail with that missing module, and the other 12 pass. For test results I rely on the frozen gate evidence: `gate-logs/C4-verify.log` records 68 failures without the fix and a pass with it. The conclusions above come from reading the source, and none of them is a suspected defect waiting for a reproducer.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C3 Change — Decide whether to ship the contract and implementation together. A docs-first release can follow #322 on its own, while the combined release also needs #279 to return migrated rows to review (`brief.md:56`, `tests/test_review_no_reject.py:571`).
- [x] T5 Judgment — Confirm the affected-path prior-art result for merged and closed or rejected work before sign-off. The brief records that the search ran and names #216 and #279. The target's affected-path history exposes one synthetic base commit and no remotes (`brief.md:41`).
- [x] Validation — fitness-to-purpose — Accept that legacy rejections return to review, an older saved approval can still be submitted before reproposal, and ambiguous manual bookings may need ledger edits. Require `resolve --reject` when #38 makes `unverified` rows reachable (`.oss-scanner/threat_model.md:69`, `docs/design/proposals/draft/0005-beancount-ledger.md:3860`, `brief.md:46`).
- [x] **On an `unverified` row that holds a match, the advice in the new refusal is false, and the new tests avoid that case.** C1 requires "`?` is accepted everywhere", and the refusal says "leave `?`" (`src/autobook/pipeline/review_parser.py:94`).
- [x] **A row that `resolve --reject` leaves `rejected` has no defined offer once `evidence_only` is withdrawn.** Decision 2 keeps the status `rejected` for these rows, and D3 withdraws the only offer they can have (v1.md, *Offer*, item 1). Decision 3 argues only for `skipped` rows. The code shows the risk: `_offer` (`src/autobook/pipeline/review_file.py:346-349`) returns `evidence_only` for `rejected` first, so with that branch gone such a row falls through to `full` or `no_chosen_match`, which offer `a`. That is a create over an entry that still carries the row's `autobook-id`, against Decision 2's "never creates it again". 0005:3785-3792 also gives the evidence-only review as the reason "one rejected row cannot defer later assertions for good", and that protection goes for these rows too. The brief should say whether the review lists such a row, with which offer and marks, and how its unrelated evidence is cleared. It should add a case for it.
- [x] **C1's fixed text "names `s`" for every offer and status, but `s` is wrong advice for several of them.** (a) On an `unverified` row `s` is a no-op that keeps the hold (v1.md:825; `decide.py`, `unverified()`), while Decision 1 sends the user to `resolve --reject`. (b) Under the offer `no_create`, `s` is itself refused (`review_parser.py:83`, `"no_create": "?"`; v1.md R6: "the parser MUST abort on both"). (c) On an `applied` row `s` exits 5 and needs `autobook undo` (v1.md:837). A user who follows the message gets a second refusal or a silent no-op. The issue asks for a text that names `s`, but it does not weigh these cases. Either let the text differ by offer and status, or word it so it is true for all, and have C1's test assert that.
- [x] **C4 is false as written: "so do `s`, `a`, `m` and `?` on every row kind" work as before.** They are not all legal on every kind today (`_STATUSES`, `review_parser.py:77-85`), and D3 removes one kind, `evidence_only`. The edit refusal on `unverified` rows also changes: v1.md:826 and `decide.py:276` say "only `x` goes with an edit on an unverified row". The brief does not say what replaces that rule or its message. Restate C4 as "each remaining offer accepts exactly its present statuses minus `x`", and list this cell in D3.
- [x] **The orphan offer is caught between C1 and the scope line.** C1 covers "each offer", but Scope puts "the withdrawn orphan and rebind code in the same modules" out of scope. That code offers `x`: `"orphan": "?x"` (`review_parser.py:81`), and the message "an orphaned row takes only `x` or `m`" (`decide.py`, `only_orphan_decisions`). `tests/test_review_file.py:553` still exercises the offer. If Do obeys the scope line, `x` survives under one offer. If Do obeys C1, it edits code declared out of scope. Say which: for example, remove `x` there and leave the rest.
- [x] **C3 says "is upgraded" and "a second start" without saying which command upgrades.** `decide` opens the store with `open_current`, which "creates and upgrades nothing" (`staging.py:25-30`, `:548`; `cli.py:605`). Only `propose` and `review-file` use `open_store` (`cli.py:450`, `:512`), and `rules accept` upgrades inside its own transaction. So `decide` can run on a store that still holds `rejected` rows, and the brief does not define what it does with them. Name the trigger commands and that interim behaviour. The step also breaks a documented rule that the brief never mentions: "columns and tables are added, and no row is dropped or changed" (`staging.py:24-25`). State the exception and which documents record the new schema version.
- [x] **C3 and the peer callsite contradict each other on a row with a chosen match.** C3 says "nothing else of them changes". *Citations expected* says an upgraded row "must look like" what `case "skip"` leaves. In `_changes` (`decide.py`), `skip` on an `approved` row with a `chosen` match clears `matched_entry` and `match_source`, and `reject` does not. A status-only upgrade would therefore leave a `skipped` row with a chosen match, which `s` never produces. `decide` cannot yet record matches, so this may not occur in a real store, but a fixture written from either sentence can fail the other. Pick one rule.
- [x] **Decision 1 takes away the only planned review-file way out for `unverified` rows in favour of a command that does not exist, and calls it harmless.** `autobook resolve` is in 0005 §10.4 but not in `src/autobook/cli.py`. The brief is right that no row can be `unverified` before #38 (`correlator.py:165`), so nothing breaks today. But the group-reach rule G1 and its open questions 35, 36 and 55 are then deleted from `v1.md` while #302, where `resolve --reject` is specified, is unwritten. Nothing here requires the G1 content to be carried over; the *Ordering note* only says "whichever comes second follows the other". Name where the group rule lives after this lands: 0005:1778-1785 states it through the `x` that is being removed.
- [x] **"No replacement is needed" (Decision 3) overstates what a skipped row can do.** The evidence-only review let the user mark `u` on the exact candidates of any rejected row (R5; 0005:3789-3792). A skipped row that can be created usually gets `no_chosen_match`, and R5 says such a row "carries no `u`: it can be created". So a line the user skipped and booked by hand, where an unrelated entry of the same amount also exists, gets no `u`, and `m` is illegal on it too (v1.md, *Offer*, item 5). The human should confirm this as an accepted loss, or as something #299 covers, and not as an equivalence.
- [x] **D1's inventory misses hits in its own files, so its check would pass with contradictions left.** Not listed: chapter 6 `:267-270` ("in review for m, s or x … or for an evidence-only decision"), although D1 names chapter 6; chapter 5 `:1437` (evidence-only decision), `:1538` (renderer covers "rejected" rows) and `:1663-1664` (rejecting an `unverified` row, G1); and 0005 `:2851-2854` ("the user rejected it"), the §11.2 text D2 must rewrite. The chapter 6 line writes `x` without backticks, so the prescribed search for `` `x` `` finds it only through "evidence-only". Add these lines and search for a bare `x` in mark lists too.
- [x] **Another design document still offers `x` for bank lines and is outside D1.** The draft proposal `0003-windowed-interface-and-command-line.md` has "`s` Skip, `x` Reject" at `:218` and the key `x` "set the status of the selected" row at `:234`. After this lands, 0003 and 0005 disagree. Add it to D1, or name it as a follow-up. (0001 `:773` has the old text as well, but is earlier design.)
- [x] **This is more than one change, and the brief leaves the split open.** The issue says "This is probably two slices: the documents first, then the code". The brief agrees that D1 to D3 need none of #279's code and could land at once, then bundles them behind #279 anyway, at `Difficulty: high`. `dependency-state.json` shows 279 only as `PLANNED`, so the documents would wait on unbuilt code. The bundle also holds three separable decisions: dropping `x`, withdrawing `evidence_only` and G1, and a store migration. Recommend splitting by default instead of "if you want the split, say so".
- [x] C3 Change — Decide whether to retain the undo wording in #303 and land the docs and code together. The brief excludes §10.5, and its new advice to mark a dependent approved match `s` is refused under `no_create` (`brief.md:33`, `brief.md:54`, `docs/design/proposals/draft/0005-beancount-ledger.md:2491`, `tests/test_review_no_reject.py:141`).
- [x] `docs/design/proposals/draft/0005-beancount-ledger.md:2860-2868`: §11.2 does not say how a `rejected` row gets its match approved. It now says such a row "is in no review" while it is `rejected`, and also that `propose`, on finding exactly one candidate, "proposes the match as a new revision of the row".
- [x] C1 Spec — Confirm the combined documentation and implementation scope and clear prior art before sign-off. The brief proposes a docs-first split and records a path-based search citing PR #216 and #279. The target's single baseline commit and the frozen logs leave merged and closed/rejected history independently unconfirmed (`brief.md:28`, `brief.md:41`, `brief.md:56`).
- [x] C1 Spec — Confirm the combined documentation and implementation scope and the merge order for #279 and #322. Both prerequisite PRs are open, and the migration and recovery changes were verified on their stacked base (`brief.md:28`, `brief.md:56`).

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
- Plan advisory: 11 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- #38 must ship `resolve --reject`, fix the `unverified` review that exits 5 when saved as written (C187/C190), and settle review-file open question 61 (what stops `a` from creating a returned rejected line).
