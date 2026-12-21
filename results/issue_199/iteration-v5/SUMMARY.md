# Result — issue 199 / review-file-spec-decisions-over-time

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In the patched tree (paths relative to the target root):
  - **(T) The decide table is complete and unambiguous. This check is binding and deterministic.** `python3 -I /home/eddie/development/autobook/autobook-pdca/results/issue_199/check-decision-table.py docs/design/specs/review-file/v1.md` exits 0.
    - The script finds exactly one table with the pinned header (*Design → Table format*).
    - It expands every row and enumerates all 3 360 cells of the axis domains. It fails on any cell matched by no row or by more than one.
    - It fails on any Outcome that does not start with `record`, `no-op`, `exit 5` or `unreachable` (an `unreachable` row must give its reason).
    - It fails on any non-`unreachable` row that names no case, and on any named case that is missing from the spec's *Cases* table.
    - On the folded base it exits 1 ("found 0" tables).
  - **(P) No deferral to #199 remains.** `grep -c "#199\|i199" docs/design/specs/review-file/v1.md` prints `0`; on the folded base it prints `8`. This includes the unused `[i199]` link definition. A reviewer also confirms that no "next revision" or "later revision" deferral is left in *Scope*, R1, R4, R6, *Conformance* or *Open questions*, whatever its wording.
  - **(O) Precedence and the single home for each outcome.** R4 states the precedence order (*Design → Precedence*) once, normatively.
    - No sentence that **this patch adds or amends** in R1–R6 states an outcome for a (row state, decoded decision) pair that the table covers. Where such prose needs one, it points to the table row.
    - Child-1 sentences that this patch does not amend and that already state an outcome (for example R1 `v1.md:344-347`, R3 `:583-592` and `:614-617`, R5 `:718-719`) stay as they are, under (C). The table must **agree** with each of them, and the row covering such a pair cites the child-1 rule. Where a settled decision contradicts one, that sentence is listed under *Permitted amendments* (A6 does this for `:614-617`).
    - The file-level rules (precedence step 4) are not prose outside the table in this sense. They may change a row's step-3 outcome in exactly the two ways step 4 names: turning the whole file into exit 5, or G1's extension of a group rejection to its members (an omitted member included). No other rule may override a cell.
    - **A review finding against R4/R6 must name a table cell that is missing, has two outcomes, or is contradicted by prose outside the table (other than step 4 as above).** Anything else is not a defect of this criterion.
  - **(S) Settled cells.** Every decision under *Design → Settled decisions* (A1–A7, K1–K4, a–f, 5–8) is in the spec with the outcome stated there:
    - a decide-table row, a file-level rule or a `review-file` rule, each with a case in *Cases*;
    - a missing one, or one with a different outcome, fails this criterion.
  - **(F) Stage 1 and the file-level rules.** Stage 1's decoding (*Design → Stage 1*) is stated in R4 as a mapping from marks and record to one decoded decision. The file-level rules (*Design → File-level rules*) are a separate short numbered list or table after the decide table. Each has a case.
  - **(E) Conformance.** E4 (the `unverified` rows and the S2 group) is inline. New cases extend child-1's *Cases* table: C13, C14, C24–C34 and C44–C48 are free, and new numbers start at C116. Each new case maps to R4 or R6.
  - **(5)** No R4/R6 text restates the row format, split lines, statuses in general, the header or the stale-review refusal. Apply-side consequences get one sentence and a pointer to the writer part (#129).
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** 0005 is cited by section anchor only. #198's anchor check, `python3 -I /home/eddie/development/autobook/autobook-pdca/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md <0005 at the folded base>`, exits 0. It reports "11 fragments, 0 unresolved" on the base, and it must still exit 0 with the fragments this patch adds.
  - **(C) Child-1 is preserved.** R1, R2, R3, R5, R6-FX/no-create, *Conventions* and the existing cases C1–C115 are unchanged, except for the amendments listed under *Design → Permitted amendments*, and only those. `build-notes.md` lists each amendment made, with its `v1.md` line on the folded base.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: 

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Review #199’s draft specification for decoding a saved review and deciding replacements, withdrawals, orphan repairs, and staging-only decisions over time.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines a falsifiable contract for a stable file decode, one outcome per live-state cell, and atomic recording. The patch retains the draft status. `docs/design/specs/review-file/v1.md:4`, `docs/design/specs/review-file/v1.md:650` |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the pinned checker exited 1 because it found zero decide tables, and the deferral scan found eight matching lines. `docs/design/specs/review-file/v1.md:650` |
| C3 Change | NEEDS-HUMAN | Decide whether A6 may exempt a non-orphaned provisional rebind from R3’s row-only destination-edit queue — an otherwise valid `a` with a search-changing edit now aborts the whole file. `brief.md:255`, `docs/design/specs/review-file/v1.md:602`, `docs/design/specs/review-file/v1.md:627`, `docs/design/specs/review-file/v1.md:776` |
| C4 Verification (red→green) | PASS | Restoring the patch changed the pinned checker from exit 1 to 0 across all 3,360 cells and the deferral count from eight to zero. The anchor scanner resolved all 13 fragments, and frozen CI passed. `docs/design/specs/review-file/v1.md:753`, `gate-logs/C4-ci.log:125` |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the regenerated mark unambiguous — R4 requires `m` while the new R5 wording requires `-` on every line under that row, so saving the same untouched review can keep an approval or withdraw it and release its claim. `docs/design/specs/review-file/v1.md:844`, `docs/design/specs/review-file/v1.md:915`, `docs/design/specs/review-file/v1.md:758`, `docs/design/specs/review-file/v1.md:770` |
| T1 Structure | PASS | The numbered precedence, decision table, and cross-row rules give the renderer and parser distinct responsibilities and an explicit file-level commit point. `docs/design/specs/review-file/v1.md:661`, `docs/design/specs/review-file/v1.md:679`, `docs/design/specs/review-file/v1.md:813` |
| T2 Shape | PASS | The checker found one pinned table with 57 rows, complete coverage, and zero overlaps. The threat-model gate found no security-relevant path touched. `docs/design/specs/review-file/v1.md:753`, `gate-logs/T2-threat-model.log:10` |
| T3 Runtime | N/A | This change is a draft contract with inline synthetic examples. The test-environment gate found no test, dependency, or environment file to collect. `docs/design/specs/review-file/v1.md:1220`, `gate-logs/C4-testenv-collect.log:10` |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The gate deferred their audit to publish. `gate-logs/T4-contribution.log:10` |
| T5 Judgment | NEEDS-HUMAN [impl] | Give E4 a reachable recovery setup and make C141 reach stage 3 — the current setup attributes `unverified` to apply read-back, and an earlier parse refusal can make C141 pass without exercising the group-rejection precedence it claims to cover. `docs/design/specs/review-file/v1.md:1222`, `docs/design/specs/review-file/v1.md:1449`, `docs/design/proposals/draft/0005-beancount-ledger.md:2213` |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Approve the rules #32 and #194 will implement, especially refusing a replay after a claim becomes orphaned, omitting applied pre-marks, restoring `applied` when a repair is withdrawn, and retaining an `unverified` match when its pre-mark is cleared. These decisions determine whether saved reviews preserve or change ledger claims. `docs/design/specs/review-file/v1.md:775`, `docs/design/specs/review-file/v1.md:777`, `docs/design/specs/review-file/v1.md:1580` |

### Re-derived findings

- For C28’s untouched `approved / chosen / no / other` row, I looked up both decodes. R4’s `m` reaches the same-match approval cell at `docs/design/specs/review-file/v1.md:770`. R5’s literal `-` reaches the `keep` withdrawal at `docs/design/specs/review-file/v1.md:758`, which clears the match and releases the claim. C28 expects the former. `docs/design/specs/review-file/v1.md:1336`
- For C141, start at the successful parse boundary. Give one unresolved group member `reject` and another `keep` with `Edited = yes`. The latter reaches the stage-3 exit cell, so assert exit 5 and no staging changes before G1 can replace the member’s outcome. Model E4’s fixture after the failed checks in `resolve --keep-current`. `docs/design/specs/review-file/v1.md:673`, `docs/design/specs/review-file/v1.md:789`, `docs/design/specs/review-file/v1.md:1449`, `docs/design/proposals/draft/0005-beancount-ledger.md:2213`

### Gate evidence and prior art

- The target matched the supplied patch, and I restored it after the rerun. The checker reported zero uncovered and zero multiply covered cells. The anchor scan went from 11 resolved fragments on the base to 13 with the patch. All existing cases were preserved.
- Local docs, typos, and diff whitespace checks passed. The local full `nox -s gate` hit unavailable pip distributions during setup. Frozen CI completed all eight sessions and records 2,141 passing tests. The generic verifier’s exit 77 records the absence of a bundled pytest test for this docs-only change. The two independent document scans supply the specified red→green. `gate-logs/C4-ci.log:96`, `gate-logs/C4-ci.log:126`, `gate-logs/C4-verify.log:10`
- I checked changed-file lists for all 62 closed PRs returned for the target repository, including merged work. None listed the affected spec path. The path is absent on remote `main` and present in the open prerequisite PR #201, whose folded base was exercised here. [Autobook closed pull requests](https://github.com/Ralphovi/autobook/pulls?q=is%3Apr+is%3Aclosed), [PR #201 changed files](https://github.com/Ralphovi/autobook/pull/201/files)

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review — issue 199 (review-file R4 / R6-`unverified` decide table)

Every `path:line` below is in `$PDCA_TARGET/docs/design/specs/review-file/v1.md` (the patched tree), unless another file is named.

## The evidence (re-run; I could not refute it)

- **The red→green holds, and it runs on the real file.** I re-ran the pinned checker `results/issue_199/check-decision-table.py`:
  - On the base `v1.md` (`git show HEAD:`) it exits 1 with "found 0".
  - On the patched `v1.md` it exits 0 with "57 rows, 3360 cells: 0 uncovered, 0 with more than one outcome".
  - The table it parses is the normative table in R4 (`v1.md:753-811`). It is not a copy.
- **(P) holds.** `grep -c "#199\|i199"` gives 8 on the base and 0 after the patch. I found no "next revision" or "later revision" wording left.
- **(8) holds.** The 0005 anchor check gives "13 fragments, 0 unresolved" (exit 0).
- **C4-ci is green.** `gate-logs/C4-ci.log` shows `docs` passing with 178 links and 0 broken. C4-verify's UNVERIFIABLE result is expected for a docs-only patch.
- **The checker proves a partition, not that the outcomes are right.** So I spot-checked the cases against their table rows. Each of these agrees with the cell it cites:
  - C24, C25, C26 (except the point below), C31, C33, C45;
  - C121, C122, C127, C128, C129;
  - C130, C132, C134, C135, C138, C140, C141, C142.
- **The precedence paragraph no longer contradicts itself** (round-3 finding, `v1.md:661-677`). Step 4's "a member's own exit 5 is never replaced" matches "an exit at any step ends `decide`", and C141 shows it.
- **The other two round-3 findings are fixed.**
  - `a` plus `u` on an applied row: R1 now defers to the table (`v1.md:358-367`), and row `v1.md:803` gives exit 5 (C129).
  - An expense-to-expense edit with `s` on an `unverified` row: `Edited` is `yes` for every edit on such a row (`v1.md:726`), so it reaches `v1.md:790`, exit 5 (C140).

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **`v1.md:770` and C26 (`v1.md:1334`): the same `m` gives a different `match_source` depending on the row's history.**
  - **Concrete case:** C6's row is approved with an automatic match (`search`). The file then marks `m` on the proposed match's line. Row 770 records "the approval alone; the match and `human_correction` stay", so `match_source` stays `search` (C26 says so outright).
  - **Same file, other history:** decided while the row is `pending`, the identical file hits `v1.md:767` and records `match_source` `chosen`.
  - **Why it matters:** staging now holds an `m` approval (`{"decision": "match"}`, `v1.md:591-595`) on a row whose source is `search`. [§10.3]'s `apply --from FILE` batch is "the rows marked `a`" plus "every other **chosen match** marked `m`" (`0005-beancount-ledger.md:1648-1661`). This row fits neither bucket. Apply also checks a `search` match more strictly than a chosen one (it must be the only candidate), so the result depends on the order in which files were decided.
  - **Wrong citation:** row 770 cites §8.2's "the same choice … seen again", but no choice was ever recorded on a `search` row.
  - **Fix:** either route `approved`/`search` + `match` with `Same = yes` to the `chosen` outcome (as 767/768 do), or define what apply does with it.
- NEEDS-HUMAN [human] — **`v1.md:606-611`: the A6 amendment goes further than A6 allows.**
  - A6 allows one change: limit R3's *A destination typed over* to rows that are not `unverified`.
  - The patch also takes `applied` rows out of the rule, and `pending`/`approved` rows that have a rebind or an orphaned claim.
  - Brief (C) says "only those" amendments. The wider limit is probably needed: on an `applied` row the base rule ("keep the row queued with the edit", base `:627-630`) would contradict the table's exit 5 at `v1.md:803`. But it is a child-1 change the brief does not list, so the human should accept it explicitly at sign-off.
- NEEDS-HUMAN [human] — **`v1.md:694` and `v1.md:838-843`: when `held_match` is `null` on a row that holds a live `search` match, `a` becomes a create that clears that match.**
  - `review-file` records `null` "wherever no line of kind `m` stands for the match's entry alone (R2)".
  - **Concrete case:** a `pending` or `approved` row with an automatic match on entry E. A hand-written twin E′ with the same fingerprint appears before the next review, so R2 shows E and E′ as one count line. `a` on that file decodes as `create` and reaches `v1.md:761`. That clears E's match, releases its claim, and approves a create bound to E and E′ as shown, which is a second booking of a movement E already records.
  - No case covers this. The brief's stage 1 mapping ("`create` where `held_match` is `null`") dictates the outcome, so this is a design question for the human (abort, or keep it as a confirm), not something the builder can iterate on.
- NEEDS-HUMAN [human] — **`v1.md:760` against `v1.md:759`: an orphaned claim is dropped in one case.**
  - Row 759 says "no withdrawal drops an orphaned claim" (§8.2).
  - Row 760, for `approved` with Match `repaired` and Orphaned `any`, restores the claim held before the repair, even when the repaired entry's own claim is orphaned now.
  - **Concrete case:** C126's precondition (the repaired entry is edited again before `apply`), with the next review saved `?`. The current orphaned claim is replaced by the restored one.
  - The account stays paused either way, so the impact is low. But it is a cell where §8.2 and settled point 7 disagree, and the table picks point 7 without a case for Orphaned `yes`.

## Attempted and not refuted

- **Coverage of the settled decisions.** I checked K1–K4, (a)–(f) and points 5–8 cell by cell against `v1.md:755-806`, G1/G2 (`v1.md:816-832`), and the pre-mark and pause rules (`v1.md:838-855`). I found no settled outcome missing or reversed.
- **The `unreachable` rows.** `pending`+`rebound` (`v1.md:808`) holds: an undo or the R3 re-queue clears `matched_entry`, so Match becomes `none` (`0005-beancount-ledger.md:2283-2290`). `repaired` outside `approved` (`v1.md:807`) holds by definition.
- **Prose outside the table that states an outcome.** In the amended R1 (`v1.md:345-367`), R3 (`v1.md:606-611`), R5 (`v1.md:914-935`) and R6 (`v1.md:970-973`) I found only pointers to the table.

<!-- pdca:leaf-complete -->

### Advisory — security-review

# Security review (advisory) — issue 199, review-file spec R4 / R6-`unverified`

**Untrusted inputs this diff touches:** one only, *the review file as handed back*
(threat model, *Where untrusted input enters*, item 5: the user's marks are trusted intent,
but the file also echoes counterparty memo text, so its structure has to come from the parser).
The patch changes documentation only (`docs/design/specs/review-file/v1.md`). It specifies how
the designed-only review-file parser (#194) and `decide` read a file. No code, no fixture and
no dependency changes. OFX, paperless, model, rule-pack and ledger-write surfaces are not touched.

## Findings

- NEEDS-HUMAN [impl] — **Medium (by analogy; the spec only constrains the design, nothing built)**,
  `docs/design/specs/review-file/v1.md:661-678` (*Precedence*). The new list says "`decide` MUST
  take these steps in this order" and "an exit at any step ends `decide` there". It reads as the
  full ordered pipeline, but it leaves out three guards that must run before any decision is
  recorded:
  - taking the writer lock;
  - the live-journal refusal (exit 4; 0005 §10.3 at `0005-beancount-ledger.md:1679`, and the threat
    model's *What must hold*: "a `decide` that would record a decision refuse[s] (exit 4)" while a
    journal exists);
  - the version-gate check on the classifier and normaliser versions of every row (threat model,
    *A refusal leaves every ledger file byte-identical*: "checked … again at `decide` … before any
    decision is recorded").

  Step 1 names only "the stale-review refusal of §10.3". Stage 2 says "under the writer lock"
  (`:703`), but nothing places taking the lock or the journal check in the order. A #194/#32
  implementer who follows this numbered list literally can record decisions while an unvalidated
  batch journal exists. That is the case the journal refusal is there to prevent: rows decided or
  matched against a batch that was written but never validated. **Concrete test (spec-level):**
  leave a batch journal in the state directory, then run `decide` on a current, valid review file
  (for example E4 saved as written). The required outcome is exit 4 with staging unchanged. The
  precedence list, as written, leads to exit 0 at step 4 and a recorded reapproval. **Fix:** add a
  step 0: lock, live-journal refusal (exit 4), version gate (exit 3), as 0005 §10.3 defines them,
  or say that the list orders only the steps after those guards.

## Checked, no finding

- **Structure comes from the record, not from echoed text.** The new `held_match` (`:544`) is
  written by `review-file`, never changes afterwards, and the parser takes it from the review
  record, never from the file (`:570-571`, `:695`). Memo text that imitates an `m` or a candidate
  line cannot make a line "the pre-marked one" or turn `a` into a confirm. The ID and row
  framing rules that would let it forge a line are unchanged and stay with #32/#194/#196, out of
  this diff's scope.
- **The review shows what is recorded.** Earlier v1 listed under *Left open* that a re-read `a`
  could be decoded as a create where the user meant the match. The diff closes that: `confirm`
  binds to the entry of the `held_match` line, never to the live `matched_entry` (`:695`, `:699`).
  This makes it more likely that what is applied is what the user was shown.
- **No booking without approval.** Pre-marking now writes `m` (`:844`) only on `approved` or
  `unverified` rows whose `chosen` or `rebound` match the user already approved. A match writes
  nothing to the ledger. On an `unverified` row, a saved pre-mark is a staging-only reapproval
  that never joins the write batch (`:791`; 0005 §10.3). It does not add a row to what
  `apply --from FILE` writes, and `a` pre-marking is unchanged.
- **Double-booking and claims.** G2 (`:825`) re-runs the match predicate, checks the claim per
  source account and currency, and checks the review fingerprint under the lock. It counts the
  file's own claims as taken and its own releases as free. Together with R1's stage-1 abort on
  two `m` on one identity, no entry is claimed twice (C25, C138). Moving an `m` to another
  candidate under `no_chosen_match` aborts at stage 1 (C31, C131), so this patch adds no
  "guess between candidates" path.
- **Applied rows.** Any decision other than the recorded one, or the repair under `orphan`, is
  exit 5 (C127–C129). Undo stays the only path that changes an applied create. When a `repaired`
  row is withdrawn, it gets its earlier `applied_entry` back without a new read-back (`:760`).
  Nothing is written to the ledger, and the spec flags this itself as Open question 25 (`:1585`)
  for the maintainer. Not raised again here.
- **Failure granularity.** G1 group rejection and exit 5 are file-level, staging-only and
  all-or-nothing (one staging transaction, `:680`). C135, C137 and C141 cover the cases where a
  group row conflicts.
- **Privacy and fixtures.** The new example E4 and cases C13–C142 use only synthetic names
  (`MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`). They contain no IBAN, real memo or
  correspondent.
- **Gates.** C4-ci passes. C4-verify is "unverifiable" because the patch ships no test, which is
  expected for a docs-only spec. Abuse-case tests for the review-file parser are a known gap in the
  threat model (*Open in chapter 14 §14.5*), and the case table already lists adversarial files
  (moved `m`, cleared `m`, typed-over accounts on `unverified` rows). Missing tests are not a
  finding against this diff.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C3 Change — Decide whether A6 may exempt a non-orphaned provisional rebind from R3’s row-only destination-edit queue — an otherwise valid `a` with a search-changing edit now aborts the whole file. `brief.md:255`, `docs/design/specs/review-file/v1.md:602`, `docs/design/specs/review-file/v1.md:627`, `docs/design/specs/review-file/v1.md:776`
- [ ] C5 Causal adequacy — Make the regenerated mark unambiguous — R4 requires `m` while the new R5 wording requires `-` on every line under that row, so saving the same untouched review can keep an approval or withdraw it and release its claim. `docs/design/specs/review-file/v1.md:844`, `docs/design/specs/review-file/v1.md:915`, `docs/design/specs/review-file/v1.md:758`, `docs/design/specs/review-file/v1.md:770`
- [ ] T5 Judgment — Give E4 a reachable recovery setup and make C141 reach stage 3 — the current setup attributes `unverified` to apply read-back, and an earlier parse refusal can make C141 pass without exercising the group-rejection precedence it claims to cover. `docs/design/specs/review-file/v1.md:1222`, `docs/design/specs/review-file/v1.md:1449`, `docs/design/proposals/draft/0005-beancount-ledger.md:2213`
- [ ] Validation — fitness-to-purpose — Approve the rules #32 and #194 will implement, especially refusing a replay after a claim becomes orphaned, omitting applied pre-marks, restoring `applied` when a repair is withdrawn, and retaining an `unverified` match when its pre-mark is cleared. These decisions determine whether saved reviews preserve or change ledger claims. `docs/design/specs/review-file/v1.md:775`, `docs/design/specs/review-file/v1.md:777`, `docs/design/specs/review-file/v1.md:1580`
- [ ] **`v1.md:770` and C26 (`v1.md:1334`): the same `m` gives a different `match_source` depending on the row's history.**
- [ ] **`v1.md:606-611`: the A6 amendment goes further than A6 allows.**
- [ ] **`v1.md:694` and `v1.md:838-843`: when `held_match` is `null` on a row that holds a live `search` match, `a` becomes a create that clears that match.**
- [ ] **`v1.md:760` against `v1.md:759`: an orphaned claim is dropped in one case.**
- [ ] **Medium (by analogy; the spec only constrains the design, nothing built)**, `docs/design/specs/review-file/v1.md:661-678` (*Precedence*). The new list says "`decide` MUST take these steps in this order" and "an exit at any step ends `decide` there". It reads as the full ordered pipeline, but it leaves out three guards that must run before any decision is recorded:
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **Settled decisions 5 and 7 give one table cell two outcomes, and the outcome depends on something that is not an axis.**
- [ ] **K4 contains a condition that is not an axis.**
- [ ] **K3 and (c) overlap and disagree on `applied` rows.**
- [ ] **Precedence step 4 / G1 lets prose override table cells, which criterion (O) forbids.**
- [ ] **Criteria (O) and (C) cannot both be met, because of child-1 prose that (C) freezes.**
- [ ] **K4/point 5 reverse the tracker's settled point 5 for `unverified` rows without an Open question.**
- [ ] **(c) `match` with `Same = yes` → `no-op` conflicts with §8.2's chosen-match condition.**
- [ ] **Pre-marking with `m` contradicts *Scope*'s "Not defined here" table, which no amendment touches.**
- [ ] C1 Spec — Confirm the affected-path prior-art search before treating #199 as the only remaining work. The brief records rejected #126 rounds and predecessor #198, but the path history returns only the synthetic base and there is no remote or frozen merged/closed PR search to corroborate it (`brief.md:61`, `brief.md:63`).
- [ ] C3 Change — Confirm that #199 may extend the immutable review baseline and change when R5 keeps an unrelated judgement, since these affect both #32 and #194 and the brief otherwise preserves child-1’s contracts (`brief.md:21`, `docs/design/specs/review-file/v1.md:539`, `docs/design/specs/review-file/v1.md:866`).
- [ ] **Settled point 5 adds a withdrawal for `unverified` rows that the tracker and v3 rule out, and gives it no outcome.** The brief says to pre-mark `m` on rows that are "`approved` or `unverified`" and that "Changing it to `-` with the row at `?` is an explicit withdrawal" (brief:80-82). #33 says: "An implicit withdrawal (a row the file omits) applies only to `approved` rows" (sources/issue-33.md:32-33). v3's R6 table gives `?` on an `unverified` row as "No decision is recorded" (v1-draft-iteration-v3.md:565). v3's R4 also defines this same pattern ("the row line is `?` and no candidate line is marked `m`") as an *implicit* withdrawal (v3:455-460). So the brief renames an existing term and extends it to a status where #33 forbids it. It also never says what withdrawing a chosen or rebound match does to an `unverified` row (its claim, its revision, `resolve`). The brief's own rule is that "the source wins" (brief:10), so this has to be resolved one way or the other before Do. The planner should either limit the withdrawal to `approved` rows or add an R6 outcome and a conformance case for the `unverified` version. A related gap: point 5 never says what `review-file` writes on the **row line** of a pre-marked row. v3 R4 has `a` on a chosen or rebound applied row abort (v3:450-451), so `?` versus `a` matters there.
- [ ] **Criterion (P) depends on wording in a bundle that has not been built yet.** dependency-state.json gives #198 as `"state": "PLANNED"`. The target `main` has no `docs/design/specs/` at all (Glob over `$PDCA_TARGET/docs/design/specs/**` finds nothing). The "red on the folded base" half of (P) (brief:22, :27) therefore assumes child-1's builder will use the exact phrase "specified in the next revision". If child-1 words its placeholders differently, (P) is green before this patch even starts, and the brief's only deterministic red→green check becomes vacuous. The fix is to pin the placeholder string in #198's brief, or to restate (P) as "R4 and R6-`unverified` contain no placeholder, whatever its wording".
- [ ] **Point 6's first case may contradict 0005 §8.2 and §18.1 as written.** The case is "an orphan rebound with `m`, plus another row of the same account with `m` on its candidate, in one file → exit 0, both recorded" (brief:95). 0005 says "An `m` under a row that is not orphaned aborts the parse — except" trade-screen, §7 FX and multi-currency rows (0005-beancount-ledger.md:1339-1346). It also says that while the account is paused, "no other row of that account can be matched there" (0005:3237-3238). The case never says which of those exceptions the second row falls under. Without that, a conformant parser could correctly exit 5. The case should name the row kind, for example a multi-currency-source line or a trade-screen-queued row. Separately, point 6 requires a `#` comment naming the pause (brief:92), but no conformance case covers it, although the brief says each settled point "needs its conformance case" (brief:76). Criterion (4) as worded will not catch a missing case for it.
- [ ] **The verify citation does not resolve in the target repo.** The Falsifiability and Test-file lines cite `engine/scripts/run-verify.sh:149`, `:156` and `:159` (brief:20, :48). No `run-verify*` exists anywhere under `$PDCA_TARGET` (Ralphovi/autobook). It is presumably in the PDCA harness repo. The brief should name that repo and its commit, or drop the line pins. As written, a reviewer cannot check them against the stated `Repo + branch target`.
- [ ] **The basis for points 5–8 is not in the bundle.** The brief says points 5–8 were settled when "the human rejected v3 to Plan on 2026-12-10" (brief:59), and it closes #199 and refs #126 (brief:61). However, `sources/` contains only #32, #33, 0005, AGENTS.md and the v3 draft. There is no #199 or #126 thread, and no `notes.json` in the inputs. That leaves the binding "Settled points" without a tracker record to check them against. Point 7 does check out against 0005 §8.2 (:1326-1337) and §18.1 (:3235-3236), and point 5's quotes check out against 0005:1338-1339 and :1344-1345. Points 6's "provisional rebind keeps the pause" and 8's F1/F2 vector cannot be traced to a human comment. The human should confirm at sign-off that these are the decisions they made.
- [ ] **The pre-marking is narrower than the §8.2 quote it relies on.** The brief limits pre-marking `m` to `approved`/`unverified` rows (brief:80). The quoted 0005 text says "The candidate line stays in the review file regenerated from it" without naming a status (0005:1338-1339), and §8.2 has the `m` on an already-applied rebound row act as a no-op (0005:1356-1359). If an applied chosen or rebound row is re-reviewed without its `m`, v3 R4 treats it as "change nothing" (v3:449), which is safe. The brief should either say that applied rows are deliberately excluded, or record this as the source-vs-brief open question its own rule calls for (brief:10).
- [ ] C3 Change — Confirm the affected path was checked against merged history and closed or rejected work so prior decisions carry forward. The path history in the supplied target contains only synthetic base `0d14f3f`, and the brief names rejected #126 revisions without a file-path query result (`brief.md:61`, `docs/design/specs/review-file/v1.md:7`).
- [ ] C1 Spec — Confirm merged and rejected work by affected path before sign-off. The exact-path PR search found only draft #201, and the remote path history could not be retrieved. `docs/design/specs/review-file/v1.md:648`
- [ ] C3 Change — Settle the scope of A6. It requires queuing an edited destination for every status except `unverified`, while settled decision (c) requires exit 5 for an orphaned approval. The patch also excludes applied and rebound rows. `docs/design/specs/review-file/v1.md:622`, `docs/design/specs/review-file/v1.md:766`
- [ ] `docs/design/specs/review-file/v1.md:751`: a cell differs from settled decision (c).
- [ ] `docs/design/specs/review-file/v1.md:622-631`: the R3 amendment goes beyond A6, against criterion (C).
- [ ] **Medium (by analogy to the pre-marking-erosion entry; the scale has no exact entry for this)** — `docs/design/specs/review-file/v1.md:833-840` (*Pre-marking*), together with the decide-table row at `:782` and case C130 at `:1427`. **Input:** the review file the user saves, plus a memo change that re-proposes the row. A converter or the counterparty controls the memo. **What goes wrong:** the spec makes `review-file` pre-mark `m` on the match line of every `unverified` row whose match is `chosen` or `rebound`. If that file is saved unchanged, stage 2 records "a reapproval" (`:782`), and C130 confirms this ("E4 saved as written … records the reapproval of `5e6f70`"). After that, `resolve` can validate the entry and mark the row `applied`. Proposal 0005 §18.1 (`docs/design/proposals/draft/0005-beancount-ledger.md:3093-3096`) says that an `unverified` row whose memo changed has its old approval *invalidated*, and that it "needs a **fresh**, staging-only reapproval", because the new memo may point to a different entry. 0005 §12 (`:2637`) and AGENTS.md *Review interface rules* allow a pre-mark only on "rows that passed the gates". An `unverified` row by definition did not pass the read-back. With this pre-mark, the "fresh" reapproval happens by default: a user who saves the file to decide other rows reapproves this match without ever acting on it. The row line also shows `?`, which normally means "not approved". **Concrete case (synthetic):** E4's `5e6f70` (`ZETA MARKT`, rebound to `5e6f70.m8d2f4b6a0c13`) becomes `unverified`. The next statement export changes its memo to `ZETA MARKT IMBISS 2026-09-04`, so the row is re-proposed and its approval invalidated. The next review pre-marks `m` on `.m8d2f4b6a0c13` again (`held_match` `rebound`). The user saves it unchanged after marking an unrelated row `a`. A reapproval is recorded, and `resolve` validates the original match, even though the memo now names the other candidate `.m1e3a5c7b9d24`. Brief point 5 asked for this pre-mark, and the spec cites §8.2's "the candidate line stays in the review file regenerated from it" (Open question 12, `:1477-1483`). So this is a scope decision, not a builder slip. A human should decide whether a pre-filled `m` on an `unverified` row (or at least on one re-proposed after a memo change) counts as the "fresh" reapproval 0005 requires. If it does not, the fix is to pre-mark only `approved` rows, or to skip the pre-mark when the row's revision changed after its last approval. A test for this would be a C130 variant in which the row was re-proposed before the review was written. Today the spec has no case for that.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Keep the v4/v5 decide-table shape. The binding check passes and the shape is converging; do NOT rebuild. Make only the targeted fixes and human decisions below. Fixes (implementation): 1. R5 pre-mark wording: "writes `-` on every line" under an `m`-pre-marked row must say every OTHER line (the pre-marked line carries `m`). Remove the R4/R5 contradiction (v1.md:844 vs :915). 2. E4: give it a reachable setup for `unverified` (not attributed to apply read-back as written; model it on the failed checks in `resolve --keep-current`, 0005:2213). C141: start past a successful parse, so it actually reaches stage 3 and exercises group-rejection precedence (one member `reject`, another `keep` with Edited=yes, so exit 5, no staging change). 3. Row 770: `approved`/`search` + `match` with Same=yes is routed to the `chosen` outcome like rows 767/768, so `match_source` no longer depends on row history. Fix the §8.2 citation and C26 to match. 4. Precedence: add a step 0 before the listed steps: take the writer lock, refuse on a live batch journal (exit 4), run the version gate (exit 3), as 0005 §10.3 defines them. Human decisions (settled at sign-off, 2026-12-12; put each in the spec with a case): 5. A6 scope: ACCEPT the wider exemption (applied rows, plus pending/approved rows with a rebind or orphaned claim). List it as a permitted child-1 R3 amendment in the spec and in build-notes. 6. `held_match` null on a row with a live `search` match (twin entry with the same fingerprint) + `a`: ABORT with exit 5, never decode it as a create that clears the match. Add a case. 7. Row 760 (withdrawing a repaired row): restore the pre-repair claim only when the current claim is NOT orphaned. If it is orphaned, exit 5 (no withdrawal drops an orphaned claim, §8.2). Add a case with Orphaned=yes. 8. Pre-marking an `unverified` row: pre-mark `m` only if the row has not been re-proposed (no memo or revision change) since its last approval. Otherwise leave it unmarked, so the reapproval is fresh (0005 §18.1). Add a C130 variant. 9. Approve as written: refuse a replay after a claim becomes orphaned; do not pre-mark applied rows (OQ 24); restore `applied` on a withdrawn repair (OQ 25, narrowed by 7); an unverified row keeps its match when its pre-mark is cleared (OQ 26). ADDITION: when the review file is written, give each pre-marked `unverified` row a `#` comment saying that clearing the `m` records nothing (the match stays until `resolve`). Add a case for it.
- By / date: Eduard Ralph / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 8 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
