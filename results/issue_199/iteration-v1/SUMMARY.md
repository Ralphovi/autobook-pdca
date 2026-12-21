# Result — issue 199 / review-file-spec-decisions-over-time

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: 
- Success criterion: In the patched tree:
  - **(3)** R4 and R6's `unverified` part are normative subsections. Each states at least one observable input → outcome: accepted and what is recorded, or exit 5 / exit 3 with nothing recorded.
  - **(4)** Conformance adds E4 inline and extends child-1's case table. Every case named under *Design* below maps to R4 or R6. A case named there and missing from the table fails this criterion.
  - **(P)** `grep -n "specified in the next revision" docs/design/specs/review-file/v1.md` finds nothing. #198's criterion (3) pins that exact placeholder string ("specified in the next revision (#199)"), so the grep is red on the folded base. The grep is backed by a reviewer check that does not depend on wording: R4 and R6-`unverified` hold no placeholder or deferral to a later revision, whatever its phrasing. If #198 lands with other wording, the grep alone does not establish red, and the reviewer check is binding.
  - **(5)** No R4/R6 text restates the row format, split lines, statuses in general, the header or the stale-review refusal. Apply-side consequences, such as queueing in a paused account, get one sentence and a pointer to the writer part.
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** 0005 is cited by section anchor only.
  - child-1's R1, R2, R3, R5, R6-FX, Conventions and cases are unchanged, except where a point below explicitly amends them. Any such amendment is listed in `build-notes.md`.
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

Review #199’s draft specification for how saved review decisions are replaced, withdrawn, replayed, and repaired, including decisions on unverified rows and trade groups.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the affected-path prior-art search before treating #199 as the only remaining work. The brief records rejected #126 rounds and predecessor #198, but the path history returns only the synthetic base and there is no remote or frozen merged/closed PR search to corroborate it (`brief.md:61`, `brief.md:63`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing exposed both R4/R6 placeholders at `814b0b4:docs/design/specs/review-file/v1.md:639` and `814b0b4:docs/design/specs/review-file/v1.md:747`. The brief’s exact lowercase grep missed both, but a case-insensitive search found them and the wording-independent read confirmed the gap. |
| C3 Change | NEEDS-HUMAN | Confirm that #199 may extend the immutable review baseline and change when R5 keeps an unrelated judgement, since these affect both #32 and #194 and the brief otherwise preserves child-1’s contracts (`brief.md:21`, `docs/design/specs/review-file/v1.md:539`, `docs/design/specs/review-file/v1.md:866`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Accept or reject docs-level evidence for this draft. The corrected placeholder check went red→green and docs, spelling, and anchors passed locally, but the frozen CI run does not exercise R4/R6 behavior and the verifier reports no test (`gate-logs/C4-ci.log:112`, `gate-logs/C4-ci.log:134`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make replay of an applied rebound deterministic in a regenerated review. C119 shows that a rebound can have `no_chosen_match`. After apply, R4 stops pre-marking and R1 would reject a hand-marked `m` under that offer, although R4 and §8.2 require the recorded decision to be a no-op (`docs/design/specs/review-file/v1.md:326`, `docs/design/specs/review-file/v1.md:698`, `docs/design/specs/review-file/v1.md:1409`, `docs/design/specs/review-file/v1.md:1559`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`). |
| T1 Structure | PASS | The draft now gives R4 and R6 observable staging and refusal outcomes, connects them to synthetic conformance cases, and leaves writer queueing to #129 (`docs/design/specs/review-file/v1.md:783`, `docs/design/specs/review-file/v1.md:798`, `docs/design/specs/review-file/v1.md:931`, `docs/design/specs/review-file/v1.md:1430`). |
| T2 Shape | PASS | The change is confined to the draft spec and adds no executable security surface. The frozen threat-model scanner reports no security-relevant path touched, and all 13 references to 0005 resolve to unique section headings (`gate-logs/T2-threat-model.log:10`, `docs/design/specs/review-file/v1.md:1622`). |
| T3 Runtime | N/A | No executable changes or runtime behavior to measure. E4 describes future conformance tests for #194 (`docs/design/specs/review-file/v1.md:990`, `docs/design/specs/review-file/v1.md:1181`). |
| T4 Contribution | N/A | The PR description is absent by design at Check. The contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Specify and cover the outcome of `a` with a destination edit that changes searches on an `unverified` create. R3 says to clear the approval and queue the edited row, while R6 says to record a reapproval and keep it `unverified` until `resolve`. The ordinary unchanged-destination case does not settle which rule protects the existing write (`docs/design/specs/review-file/v1.md:609`, `docs/design/specs/review-file/v1.md:919`, `docs/design/specs/review-file/v1.md:1334`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that points 5–8 as narrowed reflect the Plan decision and give #32/#194 the intended contract, especially when an unchanged re-review can withdraw an approval and when a narrower offer blocks a staging-only decision (`brief.md:141`, `docs/design/specs/review-file/v1.md:1582`, `docs/design/specs/review-file/v1.md:1613`). |

Independent rerun evidence

- The target is the folded base plus the patch, not a stale checkout. Its file blobs match the diff’s `ea595ed` and `4952bf5`; the before/after-stash working diff had the same hash. The literal grep exited 1 in both trees. With `-i` it found exactly the two placeholders before the fix (exit 0) and none after (exit 1). R4 and R6 also contain no equivalent deferral to a later revision.
- `nox -s docs` passed locally with 6 checker tests, 178 relative links and no broken links, and 7 ADRs with no problems. `typos` and `git diff --check` passed. The #198 anchor checker was not supplied, so I independently resolved the 13 direct 0005 references to headings in the target source. The conformance table contains C1–C143 without ID gaps or duplicates.
- The full local gate could not install packages including Ruff, mypy, pytest, and hatchling. This is a reviewer-host limitation. Frozen CI completed all eight sessions and ran 2,141 passing tests, not the new behavioral conformance cases (`gate-logs/C4-ci.log:94`, `gate-logs/C4-ci.log:126`). The collection gate explicitly did not collect tests because no applicable path changed (`gate-logs/C4-testenv-collect.log:10`).
- `git log --all -- docs/design/specs/review-file/v1.md` returned only `814b0b4`, and `git remote -v` returned nothing. That confirms the local path inspection, not the claimed search of upstream merged and closed/rejected work.

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue #199 (review-file spec, R4 + R6 `unverified`)

Scope: `patch.diff`, which changes `docs/design/specs/review-file/v1.md` only. Every `path:line` below is in the patched tree at `$PDCA_TARGET`; `0005` means `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Evidence: attempted to refute, could not

- **Criterion (P) grep.** `git show HEAD:docs/design/specs/review-file/v1.md` matches "next revision" at :42, :639, :747, :810 and :1196, so it is red on the folded base. The patched file has no match for `next revision`. The wording-independent reviewer check also holds: no `[i199]` reference or definition remains, and R4 (`v1.md:640-802`) and R6 `unverified` (`v1.md:913-934`) defer nothing to a later revision.
- **Criterion (6).** `gate-logs/C4-ci.log` shows `docs_links: 178 relative links ... 0 broken` and `nox > * docs: success`. My own reference-link check found every `[x][label]` defined and none unused; removing `[i199]` left no dangling reference. The new anchors `s104`/`s182` resolve to `0005:2076` (`#### 10.4 Idempotency`) and `0005:3402` (`#### 18.2 S2: the units side`).
- **Criterion (8).** The spec cites 0005 by section anchor only; a grep finds no `0005:`/line-number citation. I could not run #198's `check-0005-anchors.py`, because it lives in autobook-pdca. Instead I checked the two new anchors by hand (above). That is not a refutation.
- **Criteria (3)/(4).** Every case the brief names maps to a row:
  - point 5 → C116–C120, C118, C125, C126;
  - point 6 → C128–C132;
  - point 7 → C133–C135;
  - point 8 → C140;
  - kept from v3 → C13, C14, C137, C30, C31, C32–C34, C44–C48.
- **C4-verify UNVERIFIABLE** is the expected outcome for a docs-only patch, as the brief states. It is not a refutation.

## Refutation attempts on the fix (spec content)

- NEEDS-HUMAN [impl] — **Withdrawing an applied-orphan repair makes an `applied` row `pending` without `autobook undo`, and no case covers it.** Rows involved:
  - `docs/design/specs/review-file/v1.md:774-781`: the repair rebinds an `applied` row and makes it `approved`, with `applied_entry` cleared.
  - `v1.md:711-718`: implicit withdrawal applies to every `approved` row and "returns [it] to `pending`".
  - `v1.md:731-735`: withdrawing a rebind restores only `matched_entry` and `match_source`.

  Failing case: after C133 (`v1.md:1423`), no apply. The next review pre-marks `4b7a10` (the C119 shape), and it is saved with `-` in place of the `m` (or the row is omitted). Under the spec as written, `4b7a10`, which was `applied` and validated before the repair, becomes `pending`, with an orphaned claim and `applied_entry` null. That contradicts `v1.md:692-695` ("An applied row's decision changes only through `autobook undo`, except by the orphan repair") and 0005 §18.1 *One decision per row* (`0005:3354-3355`), unless the withdrawal counts as part of the repair. The spec has to choose:
  - restore `applied` and `applied_entry`;
  - make a repair rebind withdrawable only by `x`; or
  - state that `pending` is intended.

  Then add the case.
- NEEDS-HUMAN [impl] — **An account typed over on `a` of an `unverified` create has no stated outcome, and the existing rules contradict each other.** `v1.md:919` says `a` "records the approval (R3) of what the row holds". E4's `11aa22` (`v1.md:1190`) has no candidates, so its offer is `no_chosen_match`. Under that offer, R3's *A destination typed over* (`v1.md:597-624`) applies:
  - Typed over to another of the user's own accounts (e.g. `Aktiva:Bank:Tagesgeld`), it says "keep the row queued with the edit, and the next review is proposed with that destination". That conflicts with `v1.md:913-915` (staging-only; the row "stays `unverified` until `resolve` passes").
  - Typed over to `Ausgaben:Freizeit` (not an own account), "`a` is recorded as usual". The reapproval then names a destination the written entry does not have.

  0005 §10.4 leaves "which destination then governs" to the recovery specification (`0005:2244-2246`). v1 should either make an account edit on an `unverified` row abort, or record it as an open question that points there. It currently does neither, and R6 `unverified` is meant to be settled (criterion 3).
- NEEDS-HUMAN [impl] — **`held_match` mixes two meanings, so the "proposed automatic match" rules can read it as a chosen match.** `v1.md:682-689` says "The entry that `a` confirms, and the line R1 calls the proposed match's, come from the `held_match`". `v1.md:359-361` says the same. Neither limits this to `match_source` `search`, yet `held_match` also holds pre-marked `chosen`/`rebound` lines (`v1.md:536` table, `v1.md:737-741`). Two failing cases on the literal reading:
  - C122's file (`v1.md:1412`): `-` on the pre-marked line and `a` on the row confirms the held chosen match, but C122 asserts a create.
  - A user `u` on a pre-marked line, with the row `x`, aborts under `v1.md:374-375` instead of being R5's judgement.

  Fix: qualify both passages with "where `held_match.match_source` is `search`".
- NEEDS-HUMAN [impl] — **An applied match whose entry was edited, re-decided from the file it was applied with, can give either outcome.** *Applied rows* (`v1.md:696-701`) makes "`m` on the line of the recorded `matched_entry`" a no-op. R1 (`v1.md:340-342`) unconditionally aborts an `m` whose entry fails the chosen-match conditions under the lock. Failing case: after C32 (`v1.md:1322`), the user edits the hand-written entry `8c01d2` is matched to, and the driver retries `apply --from` with E1's first file, which still carries `m` on `8c01d2.m5e0b77c4a912`. One rule gives exit 0, the other exit 5. Neither rule says which wins, and no case pins it. (The repair path, C133, needs a *new* review with the offer `orphan`, so it does not settle this.)
- NEEDS-HUMAN [impl] — **A row with a pre-marked `m` hides existing "unrelated" judgements, and a later `u` silently drops them (low severity).** The R5 amendment (`v1.md:866-869`) has `review-file` write `-` under a pre-marked row, even on lines that a judgement in force covers. Failing case: a pre-marked row whose settlement evidence F1 and F2 a judgement covers. The user removes the `m` and marks `u` on F1 only. The row now has judgement lines, so `v1.md:872-875` replaces the judgement, and F2's coverage ends although the user never saw it shown as covered. The risk is low: an entry no longer covered defers the assertion again, so this errs toward a deferred assertion, not a wrong one. Add a case, or extend Open question 30 (`v1.md:1578-1581`).

## Where the reviewer may have rationalized

- The claim that R4/R6 are "settled implementably" rests on the case table. The four `[impl]` items above are concrete inputs where two of the spec's own rules give different outcomes, or where none gives one. Each needs one sentence and one case, not a redesign.

## Summary

I attempted to refute the red→green evidence (the (P) grep, docs gate, links, anchors and case coverage) and could not. I attempted to break the spec content and found five implementation-level gaps, all `[impl]`:
- the withdrawn applied repair;
- an account typed over on an `unverified` `a`;
- `held_match`'s two meanings;
- the applied no-op against the R1 chosen-match abort;
- judgements hidden under a pre-marked row.

None of them touches the AGENTS.md *Ledger writes*, *Money* or *Double-booking* classes: every path named stays staging-only or aborts.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs touched:** none in code. The patch only changes `docs/design/specs/review-file/v1.md`, a draft spec, and no code path runs it (T2 gate: "no security-relevant path touched"). The text it adds sets the future rules for threat-model input 5, *the review file as handed back*, which can echo OFX memo text (input 1). So I checked the new R4/R6 rules against the threat model's properties as design, not as reachable code.

What I checked, with no finding:

- **Booking without approval** (`v1.md` R4 *Re-review pre-marking*, patch lines 232-248). `review-file` writes the `m` only for a match the user already chose or rebound (`match_source` `chosen`/`rebound`), and the row line stays `?`, never `a`. It never pre-marks an automatic `search` match or an `applied` row. Saving the file unchanged repeats the user's earlier decision and creates no new approval. Removing the `m` fails safe: an `approved` row goes back to `pending`, and an `unverified` row records nothing (C24, C122, C125). No path turns a tool-written mark into a first approval.
- **Double-booking / claims** (R4 *A claim taken again*, *Orphaned rows*; cases C13, C14, C28, C30, C31, C33). `a` or `s` on an orphaned row aborts (exit 5), so no row is created beside the entry the orphaned claim protects. A claim taken again with `x`→`a` is re-checked under the writer lock, and the attempt aborts if another row has claimed the entry since (C31: `r2` keeps its claim). An `m` moved under a rebound row aborts. The pause does not widen which rows take `m` (patch line ~290). Apply-side queueing points to #129 and is not restated.
- **Ledger writes** (R4 *Repairing an applied row*; R6 `unverified`; C133, C134, C45, C47, C140). The applied-orphan repair and every `unverified` decision are staging-only. Each case asserts "the ledger is byte for byte unchanged". The S2 group rejection bumps the revision, so a stale second review is refused (exit 3, C47/C140). That matches the stale-refusal property and adds no second write path.
- **Review-file structure forgery.** The new pause comment (`#   matching paused in …`, E6) is written by `review-file` on its own line. It does not affect how rows are parsed, so it adds no way for memo text to shift a row. Framing and escaping stay with #32/#194/#196, out of scope as the brief says.
- **Privacy / fixtures** (E4, E6, cases C119-C142). All data is visibly synthetic: `MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`, placeholder ULIDs, made-up hex row IDs. There are no IBANs and no real memos, documents or correspondents. Nothing sends data to a model backend.
- **Test coverage of the hostile case.** This is a docs-only patch, and C4-verify is UNVERIFIABLE by design (gate-logs/C4-verify.log). The added cases do cover the hostile inputs (abort on `a`/`s` for an orphan, a stale second review, a rival claim), not just the normal path, so the code that #32/#194 later write against them inherits those tests.

No security findings. This advisory pass raises no NEEDS-HUMAN item.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the affected-path prior-art search before treating #199 as the only remaining work. The brief records rejected #126 rounds and predecessor #198, but the path history returns only the synthetic base and there is no remote or frozen merged/closed PR search to corroborate it (`brief.md:61`, `brief.md:63`).
- [ ] C3 Change — Confirm that #199 may extend the immutable review baseline and change when R5 keeps an unrelated judgement, since these affect both #32 and #194 and the brief otherwise preserves child-1’s contracts (`brief.md:21`, `docs/design/specs/review-file/v1.md:539`, `docs/design/specs/review-file/v1.md:866`).
- [ ] C4 Verification (red→green) — Accept or reject docs-level evidence for this draft. The corrected placeholder check went red→green and docs, spelling, and anchors passed locally, but the frozen CI run does not exercise R4/R6 behavior and the verifier reports no test (`gate-logs/C4-ci.log:112`, `gate-logs/C4-ci.log:134`, `gate-logs/C4-verify.log:10`).
- [ ] C5 Causal adequacy — Make replay of an applied rebound deterministic in a regenerated review. C119 shows that a rebound can have `no_chosen_match`. After apply, R4 stops pre-marking and R1 would reject a hand-marked `m` under that offer, although R4 and §8.2 require the recorded decision to be a no-op (`docs/design/specs/review-file/v1.md:326`, `docs/design/specs/review-file/v1.md:698`, `docs/design/specs/review-file/v1.md:1409`, `docs/design/specs/review-file/v1.md:1559`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`).
- [ ] T5 Judgment — Specify and cover the outcome of `a` with a destination edit that changes searches on an `unverified` create. R3 says to clear the approval and queue the edited row, while R6 says to record a reapproval and keep it `unverified` until `resolve`. The ordinary unchanged-destination case does not settle which rule protects the existing write (`docs/design/specs/review-file/v1.md:609`, `docs/design/specs/review-file/v1.md:919`, `docs/design/specs/review-file/v1.md:1334`).
- [ ] Validation — fitness-to-purpose — Confirm that points 5–8 as narrowed reflect the Plan decision and give #32/#194 the intended contract, especially when an unchanged re-review can withdraw an approval and when a narrower offer blocks a staging-only decision (`brief.md:141`, `docs/design/specs/review-file/v1.md:1582`, `docs/design/specs/review-file/v1.md:1613`).
- [ ] **Withdrawing an applied-orphan repair makes an `applied` row `pending` without `autobook undo`, and no case covers it.** Rows involved:
- [ ] **An account typed over on `a` of an `unverified` create has no stated outcome, and the existing rules contradict each other.** `v1.md:919` says `a` "records the approval (R3) of what the row holds". E4's `11aa22` (`v1.md:1190`) has no candidates, so its offer is `no_chosen_match`. Under that offer, R3's *A destination typed over* (`v1.md:597-624`) applies:
- [ ] **`held_match` mixes two meanings, so the "proposed automatic match" rules can read it as a chosen match.** `v1.md:682-689` says "The entry that `a` confirms, and the line R1 calls the proposed match's, come from the `held_match`". `v1.md:359-361` says the same. Neither limits this to `match_source` `search`, yet `held_match` also holds pre-marked `chosen`/`rebound` lines (`v1.md:536` table, `v1.md:737-741`). Two failing cases on the literal reading:
- [ ] **An applied match whose entry was edited, re-decided from the file it was applied with, can give either outcome.** *Applied rows* (`v1.md:696-701`) makes "`m` on the line of the recorded `matched_entry`" a no-op. R1 (`v1.md:340-342`) unconditionally aborts an `m` whose entry fails the chosen-match conditions under the lock. Failing case: after C32 (`v1.md:1322`), the user edits the hand-written entry `8c01d2` is matched to, and the driver retries `apply --from` with E1's first file, which still carries `m` on `8c01d2.m5e0b77c4a912`. One rule gives exit 0, the other exit 5. Neither rule says which wins, and no case pins it. (The repair path, C133, needs a *new* review with the offer `orphan`, so it does not settle this.)
- [ ] **A row with a pre-marked `m` hides existing "unrelated" judgements, and a later `u` silently drops them (low severity).** The R5 amendment (`v1.md:866-869`) has `review-file` write `-` under a pre-marked row, even on lines that a judgement in force covers. Failing case: a pre-marked row whose settlement evidence F1 and F2 a judgement covers. The user removes the `m` and marks `u` on F1 only. The row now has judgement lines, so `v1.md:872-875` replaces the judgement, and F2's coverage ends although the user never saw it shown as covered. The risk is low: an entry no longer covered defers the assertion again, so this errs toward a deferred assertion, not a wrong one. Add a case, or extend Open question 30 (`v1.md:1578-1581`).
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [ ] **Settled point 5 adds a withdrawal for `unverified` rows that the tracker and v3 rule out, and gives it no outcome.** The brief says to pre-mark `m` on rows that are "`approved` or `unverified`" and that "Changing it to `-` with the row at `?` is an explicit withdrawal" (brief:80-82). #33 says: "An implicit withdrawal (a row the file omits) applies only to `approved` rows" (sources/issue-33.md:32-33). v3's R6 table gives `?` on an `unverified` row as "No decision is recorded" (v1-draft-iteration-v3.md:565). v3's R4 also defines this same pattern ("the row line is `?` and no candidate line is marked `m`") as an *implicit* withdrawal (v3:455-460). So the brief renames an existing term and extends it to a status where #33 forbids it. It also never says what withdrawing a chosen or rebound match does to an `unverified` row (its claim, its revision, `resolve`). The brief's own rule is that "the source wins" (brief:10), so this has to be resolved one way or the other before Do. The planner should either limit the withdrawal to `approved` rows or add an R6 outcome and a conformance case for the `unverified` version. A related gap: point 5 never says what `review-file` writes on the **row line** of a pre-marked row. v3 R4 has `a` on a chosen or rebound applied row abort (v3:450-451), so `?` versus `a` matters there.
- [ ] **Criterion (P) depends on wording in a bundle that has not been built yet.** dependency-state.json gives #198 as `"state": "PLANNED"`. The target `main` has no `docs/design/specs/` at all (Glob over `$PDCA_TARGET/docs/design/specs/**` finds nothing). The "red on the folded base" half of (P) (brief:22, :27) therefore assumes child-1's builder will use the exact phrase "specified in the next revision". If child-1 words its placeholders differently, (P) is green before this patch even starts, and the brief's only deterministic red→green check becomes vacuous. The fix is to pin the placeholder string in #198's brief, or to restate (P) as "R4 and R6-`unverified` contain no placeholder, whatever its wording".
- [ ] **Point 6's first case may contradict 0005 §8.2 and §18.1 as written.** The case is "an orphan rebound with `m`, plus another row of the same account with `m` on its candidate, in one file → exit 0, both recorded" (brief:95). 0005 says "An `m` under a row that is not orphaned aborts the parse — except" trade-screen, §7 FX and multi-currency rows (0005-beancount-ledger.md:1339-1346). It also says that while the account is paused, "no other row of that account can be matched there" (0005:3237-3238). The case never says which of those exceptions the second row falls under. Without that, a conformant parser could correctly exit 5. The case should name the row kind, for example a multi-currency-source line or a trade-screen-queued row. Separately, point 6 requires a `#` comment naming the pause (brief:92), but no conformance case covers it, although the brief says each settled point "needs its conformance case" (brief:76). Criterion (4) as worded will not catch a missing case for it.
- [ ] **The verify citation does not resolve in the target repo.** The Falsifiability and Test-file lines cite `engine/scripts/run-verify.sh:149`, `:156` and `:159` (brief:20, :48). No `run-verify*` exists anywhere under `$PDCA_TARGET` (Ralphovi/autobook). It is presumably in the PDCA harness repo. The brief should name that repo and its commit, or drop the line pins. As written, a reviewer cannot check them against the stated `Repo + branch target`.
- [ ] **The basis for points 5–8 is not in the bundle.** The brief says points 5–8 were settled when "the human rejected v3 to Plan on 2026-12-10" (brief:59), and it closes #199 and refs #126 (brief:61). However, `sources/` contains only #32, #33, 0005, AGENTS.md and the v3 draft. There is no #199 or #126 thread, and no `notes.json` in the inputs. That leaves the binding "Settled points" without a tracker record to check them against. Point 7 does check out against 0005 §8.2 (:1326-1337) and §18.1 (:3235-3236), and point 5's quotes check out against 0005:1338-1339 and :1344-1345. Points 6's "provisional rebind keeps the pause" and 8's F1/F2 vector cannot be traced to a human comment. The human should confirm at sign-off that these are the decisions they made.
- [ ] **The pre-marking is narrower than the §8.2 quote it relies on.** The brief limits pre-marking `m` to `approved`/`unverified` rows (brief:80). The quoted 0005 text says "The candidate line stays in the review file regenerated from it" without naming a status (0005:1338-1339), and §8.2 has the `m` on an already-applied rebound row act as a no-op (0005:1356-1359). If an applied chosen or rebound row is re-reviewed without its `m`, v3 R4 treats it as "change nothing" (v3:449), which is safe. The brief should either say that applied rows are deliberately excluded, or record this as the source-vs-brief open question its own rule calls for (brief:10).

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
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Accept or reject docs-level evidence for this draft. The corrected placeholder check went red→green and docs, spelling, and anchors passed locally, but the frozen CI run does not exercise R4/R6 behavior and the verifier reports no test (`gate-logs/C4-ci.log:112`, `gate-logs/C4-ci.log:134`, `gate-logs/C4-verify.log:10`).; C5 Causal adequacy — Make replay of an applied rebound deterministic in a regenerated review. C119 shows that a rebound can have `no_chosen_match`. After apply, R4 stops pre-marking and R1 would reject a hand-marked `m` under that offer, although R4 and §8.2 require the recorded decision to be a no-op (`docs/design/specs/review-file/v1.md:326`, `docs/design/specs/review-file/v1.md:698`, `docs/design/specs/review-file/v1.md:1409`, `docs/design/specs/review-file/v1.md:1559`, `docs/design/proposals/draft/0005-beancount-ledger.md:1473`).; T5 Judgment — Specify and cover the outcome of `a` with a destination edit that changes searches on an `unverified` create. R3 says to clear the approval and queue the edited row, while R6 says to record a reapproval and keep it `unverified` until `resolve`. The ordinary unchanged-destination case does not settle which rule protects the existing write (`docs/design/specs/review-file/v1.md:609`, `docs/design/specs/review-file/v1.md:919`, `docs/design/specs/review-file/v1.md:1334`).; **Withdrawing an applied-orphan repair makes an `applied` row `pending` without `autobook undo`, and no case covers it.** Rows involved:; **An account typed over on `a` of an `unverified` create has no stated outcome, and the existing rules contradict each other.** `v1.md:919` says `a` "records the approval (R3) of what the row holds". E4's `11aa22` (`v1.md:1190`) has no candidates, so its offer is `no_chosen_match`. Under that offer, R3's *A destination typed over* (`v1.md:597-624`) applies:; **`held_match` mixes two meanings, so the "proposed automatic match" rules can read it as a chosen match.** `v1.md:682-689` says "The entry that `a` confirms, and the line R1 calls the proposed match's, come from the `held_match`". `v1.md:359-361` says the same. Neither limits this to `match_source` `search`, yet `held_match` also holds pre-marked `chosen`/`rebound` lines (`v1.md:536` table, `v1.md:737-741`). Two failing cases on the literal reading:; **An applied match whose entry was edited, re-decided from the file it was applied with, can give either outcome.** *Applied rows* (`v1.md:696-701`) makes "`m` on the line of the recorded `matched_entry`" a no-op. R1 (`v1.md:340-342`) unconditionally aborts an `m` whose entry fails the chosen-match conditions under the lock. Failing case: after C32 (`v1.md:1322`), the user edits the hand-written entry `8c01d2` is matched to, and the driver retries `apply --from` with E1's first file, which still carries `m` on `8c01d2.m5e0b77c4a912`. One rule gives exit 0, the other exit 5. Neither rule says which wins, and no case pins it. (The repair path, C133, needs a *new* review with the offer `orphan`, so it does not settle this.); **A row with a pre-marked `m` hides existing "unrelated" judgements, and a later `u` silently drops them (low severity).** The R5 amendment (`v1.md:866-869`) has `review-file` write `-` under a pre-marked row, even on lines that a judgement in force covers. Failing case: a pre-marked row whose settlement evidence F1 and F2 a judgement covers. The user removes the `m` and marks `u` on F1 only. The row now has judgement lines, so `v1.md:872-875` replaces the judgement, and F2's coverage ends although the user never saw it shown as covered. The risk is low: an entry no longer covered defers the assertion again, so this errs toward a deferred assertion, not a wrong one. Add a case, or extend Open question 30 (`v1.md:1578-1581`).. Deferred, not addressed here: 8 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-10

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
