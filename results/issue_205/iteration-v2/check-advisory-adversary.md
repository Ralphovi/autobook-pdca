# Adversarial review: issue_205 (review-file `unverified` rows, G1, E4, pre-mark)

## Evidence: re-run, not refuted

- Re-ran the binding checkers against `target/docs/design/specs/review-file/v1.md`, using `git show HEAD:` (the pre-fix base) as BASE:
  - **(T)** reports 78 rows, 3360 cells, 0 uncovered and 0 with more than one outcome.
  - **(R)** `--diff BASE PATCHED --own Status=unverified` reports 560 owned cells, 448 changed, 0 problems (exit 0). BASE-vs-BASE lists 425+ "owned cell still interim" lines, which is the expected red.
  - **(K)** passes 9/9 pins, against 5/9 failing on BASE, so the red→green is real.
  - **(8)** reports 14 fragments, 0 unresolved.
  - The (P) grep and `grep -c interim` both print 0.
  - The pins check the production text itself, not a copy, so I found no tautology. C4-verify is UNVERIFIABLE by design (docs only), and `gate-logs/C4-ci.log` shows `docs: success`.
  - Caveat: the pins guard only the nine K4/(e) cells. The remaining ~400 changed owned cells, G1, E4 and the pre-mark rule are judgement calls (see below).

## Refutations

- NEEDS-HUMAN [impl] — **A judged-unrelated `u` blocks the fresh reapproval that C145/C45 make reachable.** `v1.md:1178-1179` adds: "On an `unverified` row whose match line R4 records in `held_match` but leaves unmarked, that line carries `-` too, like every other line of the row." That only forces `-` on the held line. The base R5 rule at `v1.md:1170-1173` still writes `u` on any other candidate line that an unrelated judgement covers, and its `u`-suppression (`v1.md:1173-1177`) covers only rows R4 *pre-marks* or whose match it *holds* (the held form). An unverified row that is not pre-marked is neither.
  - Concrete failing case: an E4 variant with an `unverified` trade line of a settlement account (offer `full`), matched `chosen` to T. A recorded judgement covers a second settlement-window entry W (`u` legal there, `v1.md:1128-1138`).
    - U1, written right after `resolve`, does not pre-mark the row (`v1.md:1071-1078`). So it writes `-` on T's line and `u` on W's line.
    - The user does what C45 (`v1.md:1772`) prescribes and types `m` on T's line. Stage 1 aborts, because `u` beside `m` aborts (R1, restated at `v1.md:1174`).
    - The only way forward is to clear W's `u`. Under `v1.md:1193-1199` the "a `-` ends no coverage" exemption also only reaches rows "`review-file` pre-marked or whose match it holds". So that `-` **ends the judgement on W** and re-defers the closing-balance assertion. A reapproval should not have that side effect.
  - E4 has no settlement-evidence judgement, so no case catches this. Fix: make the new R5 sentence put `-` on *every* line of such a row, and extend the R5 coverage exemption (`v1.md:1193`) to "a row whose match line R4 records in `held_match`". Add a case.
- NEEDS-HUMAN [human] — **The patch edits R4 prose that brief (C) freezes. G2 is named outright.**
  - Brief (C): "the file-level rules G2/G3 are unchanged". The only R4/R5 prose exceptions it allows are the pre-mark extension, the G1-is-step-4 sentence and one R5 sentence.
  - The patch nevertheless:
    - rewrites G2's re-assert clause from "still `approved`" to "still `approved` or `unverified`" (`v1.md:952-954`);
    - redefines the **Edited** column for `unverified` rows: every type-over is `yes`, "whether or not a search changes" (`v1.md:783-787`);
    - adds G1 to the stage-2 failure list (`v1.md:717-718`).
  - Each change is arguably needed. Without the G2 edit, G2 refuses every C45/C190 reapproval by `m`. Without the Edited redefinition, the (e) pin's expense-to-expense `s` cell is `Edited=no`, so the edit would be silently dropped.
  - So the brief's (C) and (S3) contradict each other, and the builder settled that silently. Brief (C) says this is a reviewer check against `build-notes.md`, and I could not see that file. A human should confirm the G2 and Edited-column changes are accepted scope. The reviewer should not wave them through as "R4 prose for the pre-mark".
- NEEDS-HUMAN [impl] — **G1 contradicts itself on a member's `record`.**
  - `v1.md:933-935`: G1 "replaces a `record` or a `no-op`" for every group member.
  - `v1.md:937-939`: "A `create`, `confirm` or `match` on one of them in the same file refuses the file (C170)".
  - On an `unverified` row, every `record` outcome other than `reject` comes from `create`/`confirm`/`match` (rows at `v1.md:846-848, 856`). So "replaces a `record`" either does nothing or clashes with the refusal.
  - Concrete failing case: an S1 group member with a `chosen` match that a later review (U2-style) **pre-marks** (`v1.md:1081-1088`). The user saves that review with `x` on the sibling and leaves the renderer-written `m` alone. One sentence says the member's reapproval `record` is replaced by `rejected` (exit 0). The other says the `match` refuses the file (exit 5).
  - The exit-5 reading also means a pre-marked `m` the user never typed blocks `x` on the sibling. Worse, the comment `review-file` writes says "clearing this m records nothing" (`v1.md:1084-1086`), yet here clearing it is required. Fix: drop "a `record` or" (or say which `record`), and add a case with a pre-marked group member.

## Attempted refutations that did not land

- **Pre-mark condition.** It now keys on "that review recorded the row at the revision the row has now" (`v1.md:1071-1078`). A post-`resolve` revision bump (`0005:2229`), a memo re-proposal (`0005:3094-3095`) and a §7 gate re-proposal each rule the pre-mark out. A reapproval records no new revision, so U2 does pre-mark. This matches the brief's literal (S3), and the iteration-1 finding is closed.
- **E4 setup.** A load error "that the journal's first load did not report" fails the batch assertions (`0005:2224`), and 0005 lets a ledger with existing errors be booked into (`0005:3698`). So `review-file`/`decide` stay reachable. The S2-units row from iteration 1 is gone. The group is a trade with its settlement row, which `resolve` decides together (`0005:2235-2237`).
- **The U1/U2 blocks against C187/C188.** The R5 sentence now names only the candidate-line marks (`v1.md:1178-1179`), which matches C188's "no comment on clearing an `m`".
- **C13's `m` → exit 5.** The brief already flags this as the contested §18.1-vs-§10.3 reading for sign-off, and Open question 34 states it (`v1.md:2236-2244`). I raise nothing new on it.
- **Rubric classes.** The patch is docs only. No cell writes to the ledger: every `unverified` outcome says "nothing is written to the ledger". No `autobook-id` goes onto a matched entry, and there is no money, boundary or licence surface.

<!-- pdca:leaf-complete -->
