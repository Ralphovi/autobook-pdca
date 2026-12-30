# Adversarial review: issue 215

All line numbers are in `docs/design/specs/review-file/v1.md` on the patched tree, unless they start with `BASE` or `0005`.

## Findings

- NEEDS-HUMAN [impl] — **Pre-marking no longer covers an `approved` `chosen` row whose matched entry was edited or deleted.** `v1.md:943-949` says `review-file` MUST write `m` on the line "that stands for the recorded entry alone", and names one exception: R2 shows the entry on one line with an identical one.
  - *Failing case:* save F1 with `m` on Q for `c9e2d5` and record it. The user edits Q's narration. Run `review-file` before the next `apply`. No line stands for Q and no identical entry shares one, so the MUST cannot be met and the held form does not apply.
  - *The state is reachable:* 0005 returns such a row to `pending` only at apply (`0005:1520-1522`). Until then staging still holds `approved` / `chosen`.
  - *BASE covered it:* the row was shown orphaned, with no `m` and `held_match` `null`. C200's last step tested the review written then. The patch deleted both with no replacement.
  - *Fix:* say that where the recorded entry no longer resolves, `review-file` writes no `m` and records `held_match` `null`, as R3's "`null` where the row has none of these" (`v1.md:539`) already implies. Add a case numbered C221 or later.

- NEEDS-HUMAN [impl] — **G2's held-match exception, read literally, accepts an entry that no longer exists.** `v1.md:913-919` replaces "resolves to exactly one entry" with "may resolve to **at most** the held `count` entries … and each must still have the held `fingerprint`".
  - *Failing case:* from F10's state, the user deletes both Q and its copy, and F10 is saved as written. Q's identity resolves to 0 entries, which is at most 2, and the fingerprint check is vacuous. The decide table then records the `match` on a missing entry.
  - *BASE covered it:* the `Orphaned=yes`, `Offer=other`, `match` cell gave exit 5 before G2 mattered. That cell is now `unreachable`, so G2 is the only guard.
  - *The text covers only part of it:* the following sentence refuses "a further copy … or an edit", not a deletion. C200 (`v1.md:1677`) tests only a copy and an edit.
  - *Fix:* require at least one and at most `count` entries, and add the deletion to C200.

- NEEDS-HUMAN [impl] — **The basic stale-match refusal lost its test cases, although the behaviour is still live.** No remaining case covers a hand-written matched entry that is edited after the decision, on a `pending` or `approved` row, when the same `a` or `m` file is saved again.
  - *What was withdrawn:* BASE C121 (first step: `m` on Q, Q edited, same file again) and BASE C133 (F1's confirm of P, P edited, F1 again). Their result, exit 5, still follows from G2, because the identity no longer resolves.
  - *What is left:* C136 edits an entry Autobook created, which still resolves by `autobook-id`. C179 is an `unverified` row. C200 is a held match. C124 is a duplicate, not an edit.
  - *Consequence:* a `decide` that skips the resolve check for an ordinary confirm or `m` passes every listed case, and *Conformance* (`v1.md:1169`) defines conformance by those cases. This is the state 0005 describes in *A matched entry that changes*.
  - *Fix:* add a case (C221 or later) for both the confirm and the chosen match, and cite it in G2.

- NEEDS-HUMAN [impl] — **The Open questions now render with numbers that do not match the references to them.** The source numbers of the first list jump from 23 to 27, 29, 31 and 32 (`v1.md:1827`, `:1835`, `:1839`, `:1860`). CommonMark uses only the first number of an ordered list, so these render as **24, 25, 26 and 27**.
  - *Checked:* rendered with `markdown-it`. BASE has no mismatch.
  - *Failing case:* "question 29" (`v1.md:950`, C33 at `:1565`) and "question 31" (`:922`, `:1742`) point to numbers the rendered page does not show. Questions 34 to 36 are a separate list and still render correctly.
  - *Fix:* renumber and update the references, or keep a one-line "withdrawn" item at 24, 25, 26, 28 and 30. The placeholders must not use the terms that check (P) counts.

## Attempted and not refuted

- **Decide table.** I rebuilt the check independently from the patched file and the target's `HEAD`. All 3360 cells are covered exactly once in both trees. Of the 504 live cells, exactly 103 change, all from BASE rows 816, 852, 855, 864, 865 and 869. All 2856 removed cells are `unreachable`. This matches (R) and (K) in substance. The harness checker scripts are not among my inputs, so I did not run them.
- **(P) and (P2).** (P) prints 319 on BASE and 3 on the patched tree, and the 3 are the legend lines the brief allows. (P2) prints 0.
- **Case bookkeeping.** 52 cases are withdrawn and C220 is added. The withdrawn-ID sentences (`v1.md:1175-1182`) list exactly those 52. No other text cites a withdrawn case, and every live table row names an existing case.
- **Dangling references.** None found to K1, L2, L3, F2, F3, F8, F9 or the removed questions. No link definition is unused.
- **0005 quotations.** The reworded quotations in questions 12 and 23 are in the current 0005.

## On the gate evidence

- `C4-ci` passing says nothing about this change's meaning: it runs code tests, typos and link checks, and none of them reads the decide table or the cases. `C4-verify` is UNVERIFIABLE by design for a docs-only patch.
- The brief's checks (T), (K), (R), (P) and (P2) test the table and the vocabulary only. The first three findings are in prose rules and case coverage, which those checks cannot see.

<!-- pdca:leaf-complete -->
