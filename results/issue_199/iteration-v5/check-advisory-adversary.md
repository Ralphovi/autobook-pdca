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
