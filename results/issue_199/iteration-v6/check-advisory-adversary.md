# Adversarial review: issue 199, re-plan v4, iteration 6

## Evidence: re-run, could not refute

- **(T):** I ran the pinned checker on the patched `docs/design/specs/review-file/v1.md`. It printed "59 rows, 3360 cells: 0 uncovered, 0 with more than one outcome" and exited 0. On the folded base (`git show HEAD:…`) it printed "found 0" and exited 1. So the red→green is real, and it runs on the production artifact, not on a copy.
- **(P)** `grep -c "#199\|i199"` gives 8 on the base and 0 after the patch. No "next/later revision" wording is left.
- **(8):** the anchor check reports "13 fragments, 0 unresolved", exit 0.
- **C4-ci:** green (`docs: success`). C4-verify exits 77, which is expected for a docs-only patch and is not a refutation.
- **Sign-off fixes 1–9 that I tried to break and could not:**
  - R5 now says "every line but the one it pre-marks" (`v1.md:943`).
  - C141 really does reach stage 3. Its outcome comes from row `v1.md:795`, and step 4 does not replace it (`:677-678`).
  - Row 773 sends `approved`/`search` + `match` to `chosen` (C26).
  - Step 0 is present (`:667-669`, C148).
  - The A6 scope is in place (`:607-612`, with C142 and C147).
  - Withdrawing an orphaned repair is exit 5 (`:765`, C144, OQ 25).
  - The re-propose exception for pre-marking is in place (`:861-869`, C145), and so is the comment on an `unverified` row (`:873-877`, C146).
  - The unreachable rows `:813-817` hold up. In particular I traced every path into `pending`/`rebound` (undo, resolve, withdrawal, the R3 queue) and none reaches it.

## Refutation attempts that landed

- NEEDS-HUMAN [impl] — **Plain `match_existing` rows can decode `a` as a create and abort.**
  - **Where:** `held_match` `search` is described only as "the proposed automatic trade match". See `docs/design/specs/review-file/v1.md:544`, `:852-853` ("with `search` where the row's match is a `search` match, the automatic trade match of R1") and R1's paragraph at `:356`.
  - **Why it matters:** in 0005, `match_source` `search` is every `match_existing` match, including the ordinary bank line matched to a hand-written entry (0005 §8.2, `:1356-1368`; schema `:2513`). Such a row is shown with a candidate line under `no_chosen_match` (`v1.md:183`) and is pre-marked `a`.
  - **Failing case:** an implementer of #32 follows `:544` and records `held_match` `null` for a non-trade `search` match. Stage 1 then decodes the pre-marked `a` as `create` (`:698`). G3 (`:839-845`) turns the file into exit 5. So every saved review that lists an ordinary matched row aborts.
  - **Fix:** say outright that `held_match` gets `search` for every `search` match, trade or not, and fix the appositive at `:544` and `:853`. Without that, *Open question* 12's "a `search` match is not pre-marked, since `a` confirms it" (`:1538`) has no defined meaning for non-trade rows.

- NEEDS-HUMAN [impl] — **G3 refuses more files than sign-off decision 6 asked for.**
  - **What decision 6 asked:** refuse `a` with `held_match` `null` "on a row with a **live** `search` match", so that the create never clears it.
  - **What G3 does:** G3 (`v1.md:839-845`) fires on any `create` while Match is `search`, which also covers two cases where no live match is cleared.
  - **Case (i), skipped or rejected rows (cells `:767`/`:769`):** a skip or rejection has already released the claim.
    - *Setup:* C143's twin-entry setup, but the row was saved `s` first. Every review written after that records `held_match` `null`, because the twin keeps the line shared (R2).
    - *Result:* `a` is exit 5 forever. `a`+`u` aborts at stage 1 (R5: outside R1's case), and `m` is illegal under `no_chosen_match`. Only `x` is left, so the line can never be created through Autobook.
  - **Case (ii), a typed-over create (`Edited` = `yes`, cell `:768`):** the cell itself keeps the `search` match (the withdrawal at `:743`). It also contradicts R3's "This rule refuses no file" (`:631`).
    - *Setup:* C143's first review saved `a` with the account typed over to `Aktiva:Bank:Tagesgeld`.
    - *Result:* exit 5 instead of R3's queue.
  - **Fix:** limit G3 to `pending`/`approved` rows with `Edited` = `no`, and add a case for each.

- NEEDS-HUMAN [impl] — **A `chosen` match is recorded on an ordinary row whose orphan has gone.**
  - **Where:** `Orphaned` = `no` with `Offer` = `orphan` is reachable: the user reverts the edit, so the claimed hash is back in the ledger. For `pending`/`approved` rows with Match `none`/`search` and Decision `match`, cells `docs/design/specs/review-file/v1.md:772-773` record a `chosen` match.
  - **What 0005 says:** "An `m` under a row that is not orphaned aborts the parse" except on trade, FX or multi-currency rows (0005 §8.2, `:1460-1466`).
  - **Failing case:** C45's setup (`approved`, `search` on P; the user edits P; review F has offer `orphan` and shows candidate X). The user then reverts the edit to P and saves F with `m` on X.
    - The table records X as `chosen` and releases P's claim. P is the hand-written entry of this very line, and it is now free for a later line's search.
    - No case covers this cell, and the table cites C1, which is the orphaned case.
  - **Fix:** either exit 5 ("the review's orphan no longer exists; take a new review"), or record the departure from §8.2 as an *Open question*.

- NEEDS-HUMAN [impl] — **The precedence list misses the checks of the handed-back file.** "`decide` MUST take these steps in this order" starts at the writer lock (`docs/design/specs/review-file/v1.md:667-669`). But 0005 §12 runs `decide`'s `lstat`/`fstat`/`fstatfs` refusal (exit 5) **before** the lock, and its re-check under the lock as well.
  - **Failing case:** a group-readable review file handed back while a batch journal exists. The list implies exit 4; 0005 gives exit 5.
  - **Fix:** one pointer clause in step 0, "after [§12]'s checks of the handed-back file". It restates nothing.

- **Minor, no action needed:** cells `:778`, `:779`, `:781` and `:787` list Match `none` with `Orphaned` = `yes` as reachable outcomes. Under `:718-719` ("A row that claims nothing is not [orphaned]") those cells cannot be reached. This is harmless to (T), but an implementer may read them as live.

## Where the reviewer might have rationalised

- (O) and (S) rest on the table "agreeing" with R1 and R3. I found no cell that contradicts an unamended child-1 sentence, except the R3 `:631` conflict that G3 creates through step 4 (above).
- I attempted to refute: overlaps that the `unreachable` rows could hide, the E4 and C141 reachability, the A6 scope, the repair round-trip, the G1 precedence, and the claims behind cells `:805-812`. Apart from the four `[impl]` items above, I could not.
<!-- pdca:leaf-complete -->
