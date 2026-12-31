# Adversarial review — issue #211 (review-file: `unverified` rendering, pre-mark, `held_match`)

Inputs: patch.diff, brief.md, check-gates.json, gate-logs/. I read the patched tree at
`$PDCA_TARGET` (working copy) and BASE via `git show HEAD:` into this sandbox. Line
numbers below are in the patched `docs/design/specs/review-file/v1.md`.

## Evidence re-run (all mechanical claims hold)

- I re-ran the (P) grep: it finds 4 on BASE and 0 on PATCHED. This is the only red→green
  the brief promises, and it is real.
- (R) `check-table-ownership.py --diff BASE PATCHED`, run with `--own Status=unverified`
  and with `--own Status=pending`: each reports 3360 cells and 0 problems. Both freezes
  hold.
- (T) `check-decision-table.py`: 3360 cells, 0 uncovered, 0 with more than one outcome.
- (K) `check-pinned-cells.py --pins-from k-pins.md`: 9 pins, 0 failing on both BASE and
  PATCHED. This closes the carry-forward gap that said (K) was never shown.
- (8) `check-0005-anchors.py`: 14 fragments, 0 unresolved.
- C4-verify is `unverifiable` because the patch is docs only. That is expected and is not
  counted against the patch.

## Findings

- NEEDS-HUMAN [impl] — **The new R5 "no judgement move" rule checks the row's live
  state, but the reason it gives assumes the review was written while the row was in
  that state. The two can differ.**
  - Where: `v1.md:1318-1322` and `v1.md:1334-1336`. Under a row that `decide` finds
    `unverified` with a `chosen` or `rebound` match, a file that marks no `u` "makes no
    judgement move", and a `-` "ends no coverage".
  - The reason given at `:1320` is "R4 wrote `-` on every line of such a row but a
    pre-marked one".
  - That reason is false when the review was written while the row's match was still
    `search`. An `unverified` `search` row becomes `chosen` with **no new revision**:
    C179 says so at `v1.md:2053` ("the reapproval gives `3b5d7f` no new revision, so W1
    is still current"). Search rows get the normal rendering, so `review-file` wrote `u`
    on covered lines in such a review.
  - Concrete failing case:
    1. Take C194's variant without the copy of T. A closing balance is pending and
       deferred by `3b5d7f`'s evidence, and a prior judgement covers an evidence entry Z2.
    2. U1 and W1 are both written. W1 shows `u` on Z2's line, because the row is `search`
       and R5 *Keeping and replacing it* applies.
    3. U1 is saved with `m` on T and recorded, so `match_source` becomes `chosen`
       (C179).
    4. The user clears the `u` on Z2 in W1, to say Z2 is related after all, and saves W1
       with the row line `?`.
  - What happens: `decide` finds the row `unverified`/`chosen`, so it makes "no judgement
    move". Z2 stays judged unrelated, the command exits 0, and the user's explicit
    withdrawal is silently dropped.
  - What the base rule would do: it decides what `-` means from the review record
    (`v1.md:1308-1312`, "Where the review record's `held_match` is …"), and under that
    rule the cleared `u` would end Z2's coverage. In the same way, keeping `u` on one line
    and clearing it on another turns into "add" instead of replace.
  - Fix options: decide this from what the review wrote (the review record's
    `held_match` being `chosen`/`rebound`, or a record of the row's `match_source` at
    write time), or refuse the file (exit 5) when the row's `match_source` has changed
    since the review was written. Add a case covering it.

- NEEDS-HUMAN [human] — **C194 lets a `search`-matched `unverified` row record its own
  kept match as "unrelated".**
  - Where: `v1.md:1197-1199` and C194 at `v1.md:2068`. With T and an identical copy on one
    line (`held_match` `null`), `u` on that line is "accepted … T is recorded under
    `unrelated` with a count of 2, and `3b5d7f` stays `unverified`". The row is still
    matched to T until `resolve`.
  - The patch's own reasoning for `chosen`/`rebound` rows says the opposite. L4
    (`v1.md:927`) and question 33 (`v1.md:2409`: "Nor can the user judge unrelated what
    such a row keeps") forbid exactly this.
  - Once the copy is removed and the confirm of T is reapproved, the row holds T as its
    match while a judgement in force says T is unrelated to it. That weakens the
    settlement deferral, which exists because "a fee may be inside a trade booked by
    hand".
  - Why this is for the human: the brief's ratified resolution 3 ("a `search` row is
    decided by R1/R5 as on any row") asks for this, so the builder followed the brief.
    Changing it is an `iterate-plan`, not a rebuild. The human should confirm that this
    asymmetry is intended, or extend L4's second bullet to `search`.

- **(C) scope wording; informational, not a defect.** The prose changes reach beyond the
  brief's (C) list. The patch also:
  - adds a live check, L4 (`v1.md:927-936`);
  - edits R4 *Order of the checks* ("L1 to L4", `v1.md:720`);
  - extends E4's batch with `5e6f70` (`v1.md:1648`) and rewrites U1's paragraph;
  - edits the *Conformance* list of case ranges.

  These follow from what the brief requires: the stage-2 `u`-abort required by (S) and by
  carry-forward 1, and the `5e6f70` setup that cases require. I checked #210's E4 cases
  (C44–C48, C170–C186) and none changes outcome because of the added row. Sign-off should
  just confirm that build-notes lists these as changed sentences.

## Attempted, could not refute

- **Settlement-evidence pre-mark clause (`v1.md:1153-1156`).** I tried "evidence appears
  after U2 is written, then U2 is saved unchanged". It is moot. A `chosen`/`rebound`
  match on a settlement account is itself in the settlement screen, so the set is never
  empty and the row is never pre-marked. A row off a settlement account has no screen.
- **Re-proposal and resolve revision bumps (C188–C190).** The revision-keyed condition
  correctly refuses the pre-mark. The stale U2 exits 3.
- **G2's widening to `unverified` (`v1.md:1020-1027`).** It applies only to an `m`
  re-assertion. A stale U1/U2 after `x` or `resolve` hits exit 3 first.
- **L4's identification of the row's own write.** It uses the line's `entries` `identity`
  equal to the proposal ID (`v1.md:935`), which is consistent with C209's identity
  convention. Ordering is now in R4's stage-2 list, which resolves the iteration-1
  finding.
- **R3 member text left unchanged.** R3's `held_match` text (`v1.md:550`) still says a
  `chosen`/`rebound` line is one `review-file` "pre-marks". R4 covers this explicitly at
  `v1.md:1180-1184`, a deliberate workaround because the brief freezes R3. A decoder
  implementer has to read R4 to learn this, but it is not a contradiction.
- **Fresh-reapproval invariant.** I found no path where a reapproval after a re-proposal,
  or over settlement evidence, comes from a saved default rather than a typed `m`/`a`.

<!-- pdca:leaf-complete -->
