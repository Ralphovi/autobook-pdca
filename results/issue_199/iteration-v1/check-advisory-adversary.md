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
