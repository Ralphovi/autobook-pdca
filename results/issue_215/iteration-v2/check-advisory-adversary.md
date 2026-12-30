# Adversarial review: issue 215 (advisory)

Line numbers are in `docs/design/specs/review-file/v1.md` (patched tree at `$PDCA_TARGET`) unless marked BASE (the same file at `HEAD`).

## Findings

- NEEDS-HUMAN [impl] — **A review saved unchanged can refuse the whole file where a `search` match's entry was edited before the review was written** (`v1.md:945-960`, `:539`, `:931-938`). The new "no line shows the recorded entry" rule covers only an `approved` row with `match_source` `chosen`. Nothing replaces the removed offer for a `search` row.
  - Failing case, from E6: `b8d1c4` is `pending`, `search`-matched to P and pre-marked `a`. The user edits P's account (P'), and `review-file` runs before the next `propose`.
  - `held_match` is now `null` (`v1.md:539`), but no rule says the row line must be `?`. Pre-marking `a` is left to 0005 §12 (`v1.md:48`), which marks every row that "passed the gates" (`0005:3037-3038`).
  - If the renderer writes that `a`, stage 1 decodes it as `create` (`v1.md:715`) and G3 exits 5 (`v1.md:931-938`). Every other decision in the file is lost.
  - BASE fixed this state explicitly: its file F2 showed `b8d1c4` as `?` (BASE `v1.md:1650-1660`), and C118 accepted F2 as written.
  - C221 (`v1.md:1693`) tests only files written before the edit, and C222 (`v1.md:1694`) only the `chosen` row. Fix: state the row line for a `search` row whose `held_match` is `null` for this reason, and add a case for a review written after P is edited or deleted, saved as written.

- NEEDS-HUMAN [impl] — **A live R1 rule lost all its cases, and the citation put in its place does not test it** (`v1.md:313-317`, also `:125-129` and `:133-134`). The spec still says that `m` is legal under `fx_confirmation` and `no_chosen_match` on the line `held_match` names with `chosen`.
  - BASE exercised this through `4b7a10` in C27/C28 (`no_chosen_match`), C31 (`fx_confirmation`, `fx_offered` `false`) and C207 (both offers). C31 and C207 are withdrawn, and `4b7a10` is gone from C27/C28.
  - The patch changes the citation from C207 to C206. C206 (`v1.md:1690`) uses F7's `c9e2d5`, whose offer is `full` (`v1.md:1494-1495`, C24 at `:1570`), where `m` is legal without the exception.
  - Concrete miss: a parser that aborts every `m` under `no_chosen_match` passes all remaining cases, although it breaks the rule. Fix: add a case with a `chosen` match under one of these offers. If no such row is reachable without a rebind, the exception is itself a leftover of the removed state and should go.

- NEEDS-HUMAN [impl] — **C180 was withdrawn although its expected results still hold, so `unverified` rows have no case for `m` on an edited match** (withdrawn list at `v1.md:1190-1192`; BASE `v1.md:1909`). The brief says a case whose result stays the same is reworded, not withdrawn.
  - C180 edits X, then saves U1 with `m` on X's line (exit 5), as written (accepted), with `s` (accepted), and with `a` (exit 5). The patched table and G2 give the same four results (`v1.md:789`, `:791`, `:796`, `:798`, `:886-896`). Only its explanation used a removed term.
  - What remains does not cover it: C221 is limited to `pending` and `approved` rows, C179 covers an `unverified` `confirm`, and C220 covers only `x`. An implementation that skips G2 for a reapproved `chosen` match on an `unverified` row would pass every case. Fix: restate C180 under a new ID, since withdrawn IDs are not reused.

- NEEDS-HUMAN [human] — **No frozen gate log shows the brief's binding checks.** `C4-verify` is `unverifiable` with exit 77 (`gate-logs/C4-verify.log`), and `C4-ci` covers only the general gate, docs lint and typos. The harness scripts for (T), (K), (R) and (A) are not in this bundle, so I could not run them. My own re-implementation agrees with the expected numbers (below), but it is not the named oracle. Confirm the scripts' output at sign-off.

## Attempted to refute, could not

- **Table partition (T).** Both trees expand to 3360 cells, each covered exactly once. Every live row names at least one existing case.
- **Outcome freeze (R).** Exactly 103 live cells changed Outcome text, all from BASE rows 816, 852, 855, 864, 865 and 869, contributing 24, 12, 1, 24, 18 and 24.
- **Removal pins (K).** Every cell with `rebound`, `repaired`, Orphaned `yes` or Offer `orphan` is `unreachable`. The six reworded live rows keep their outcome kind.
- **Leftover terms.** (P) prints 3 and (P2) prints 0. No reference to K1, L2, L3, `human_correction`, `orphaned_claim`, `4b7a10`, F2, F3, F8 or F9 remains.
- **References (A).** 14 fragments into 0005, 0 unresolved; no undefined or unused link labels. Withdrawn case IDs appear only in *Conformance*'s withdrawn lists, and those lists match the 52 cases actually removed.
- **Previous round's findings.** The `unverified` hard hold (`v1.md:805`), the edited or deleted `chosen` match (`:951-959`), G2's "at least one entry" (`:914-917`), the stale-match cases for `pending` and `approved` rows (C221) and the question numbering (`:1842-1858`) are each addressed.

<!-- pdca:leaf-complete -->
