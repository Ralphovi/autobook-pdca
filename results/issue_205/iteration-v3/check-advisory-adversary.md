# Adversarial review — issue #205 (round 3): `unverified` rows, G1, E4, pre-marking

Scope: `patch.diff` against `$PDCA_TARGET/docs/design/specs/review-file/v1.md`, checked against
0005 §10.3, §10.4, §18.1 and §18.2. The diff changes docs only, so the money, ledger-write,
boundary, privacy and licence classes in the rubric do not apply. The relevant classes are
*Double-booking* (claims) and *Idempotency* (an `unverified` row never booked again).

## Refutations

- NEEDS-HUMAN [impl] — **A typed `u` can mark the row's own `chosen`/`rebound` match "unrelated" while the row keeps that match.** The new rule at `v1.md:1099-1107` has `review-file` record `held_match` for an unmarked `unverified` row with `chosen`/`rebound` and write `-` on that line. Nothing stops the user typing `u` there:
  - R1 bars `u` only on the line `held_match` names with `search` (`v1.md:383-384`).
  - Stage 1 bars `u` only under a held-form match (`v1.md:751`).
  - R5 *Syntax* allows `u` on any settlement-evidence line (`v1.md:1133-1135`). 0005's settlement screen is claim-blind and holds every entry in the window (`0005:3204-3210`), so T is on such a line.

  **Failing case:** C192's own variant (`v1.md:1933`), U1 saved with `u` typed on T's line and the row line left at `?`. This decodes `keep`, the table gives a no-op (`v1.md:840`), and R5 records a judgement covering T. The row is still `unverified` with T as its `matched_entry`. This state could not happen before the patch: an `approved` row with a `chosen` match is either pre-marked, where `u` beside `m` aborts, or withdrawn by the same `?`. It feeds §10.3 step 7. With W and T both judged unrelated, the deferral no longer fires, and the closing-balance assertion of `Aktiva:Zweitbroker:Verrechnung` is evaluated with T in the ledger while its line is not applied. The assertion then fails for the wrong reason.

  **Fix:** abort `u` on the line `held_match` names with `chosen`/`rebound` on an `unverified` row, the way R1 does for the `search` line. Add a case.
- NEEDS-HUMAN [impl] — **E4's U1 block leaves out settlement evidence that 0005 says the review must show.** `v1.md:1541-1542` says "The block shows no candidate line for the entry a row itself wrote", and the new Open question at `v1.md:2299-2304` says §18.1 leaves such an entry out "in the read-back and in recovery, once verified". The settlement screen leaves out only **S1 trade entries** that still have their `applied_hash`, or their rendered fingerprint in the pre-write projection, read-back and recovery (`0005:3215-3222`). Every other entry in the window is evidence, claim-blind.

  `9a0b1c`'s own created fee entry (−4,90 EUR on `Aktiva:Broker:Verrechnung`, to `Ausgaben:Gebuehren`) is an ordinary entry, so it is always in `9a0b1c`'s settlement evidence. `c2d4e6`'s created trade entry has no `applied_hash` while the row is `unverified`, so it is in `c2d4e6`'s. R1 (`v1.md:288-291`) and R3 (`v1.md:582-589`) then require a line for each.

  So C187 (`v1.md:1928`, "U1: as in its block") puts the wrong rendering into a conformance case. The Open question is a fair question only for non-settlement screens, such as `0b1c2d`'s exact search. **Fix:** show those lines in U1, or narrow the question and make C187 not depend on it.
- NEEDS-HUMAN [impl] — **The conformance index leaves out three new cases.** `v1.md:1318-1321` gives the cases as "C44 to C48 and C170 to C191". The patch also adds C192 (R5), C193 (R4) and C194 (R4), and cites them from G1 (`v1.md:933, 939, 946`), R4 (`v1.md:1095, 1107`) and R5 (`v1.md:1193`). An implementer reading the index would skip them. Correct the range.
- NEEDS-HUMAN [human] — **The patch edits R4 prose and G2, which the brief's (C) says must stay unchanged.** (C) freezes "the file-level rules G2/G3" and allows R4/R5 prose changes only for the pre-mark rule, the G1 statement and one R5 sentence. The patch also changes:
  - G2's re-assertion check, from "still `approved`" to "`approved` or `unverified`" (`v1.md:958-961`);
  - the *Edited* column definition (`v1.md:781-787`);
  - *Order of the checks* (`v1.md:717`).

  The G2 and *Edited* changes are needed. Without the first, G2 refuses every reapproval through the held line (C45, C190, C192). Without the second, the expense-to-expense `s` edit in (e) is not `Edited = yes`. So the brief contradicts itself, and the builder resolved it by breaking (C). The human should ratify these three changes as (C) exceptions, or answer `iterate-plan`. The reviewer cannot treat them as covered by the brief.
- NEEDS-HUMAN [human] — **G1 silently rejects rows the user never saw.** On an unmarked review such as U1, nothing says that an `x` will cascade. The group comment exists only above *pre-marked* rows (`v1.md:1093-1095`). In C194 (`v1.md:1935`), an `x` on the fee line `9a0b1c` rejects `f8a0b2`, a units row that U1 does not list. It gets a new revision and its entry is left as the user's. 0005 §10.3 requires the rejection to cover the whole group (`0005:1650-1657`). Whether every `unverified` group row should carry a group comment, so that the saved file shows what it rejects, is a UX and scope decision beyond (S3).

## Evidence attempt (not a refutation)

- The four binding harness checkers are absent from this bundle, and `check-gates.json` has no row for them: (T) `check-decision-table.py`, (R) `check-table-ownership.py`, (K) `check-pinned-cells.py` and (8) `check-0005-anchors.py`. C4-verify is UNVERIFIABLE by design (docs only, `gate-logs/C4-verify.log`). My own stand-in checks, run from my scratch directory on the patched `v1.md`, all pass:
  - every combination of the table's axes for Status `unverified` (448 cells, plus `repaired`): 0 gaps, 0 overlaps;
  - the nine (K) pins in `brief.md`, approximated: 9/9 pass;
  - the (P) grep: prints `0`;
  - the `[s182]` anchor resolves to `0005:3402`;
  - `nox -s gate` is green, including `docs` (`gate-logs/C4-ci.log`).

  This is provisional until the human sees the real checker outputs.
- I tried to break the table cell by cell against C13 and C44–C48, C170–C194, and could not. Each case lands on exactly one row with the stated outcome. That includes C171 (G1 does not lift `exit 5`), C180 (orphaned after the review was written), C181–C186 (rebind, the same rebind seen again, edited again), C188–C190 (re-proposal blocks the pre-mark, and a hand-typed `m` reapproves), and C193 (a pre-marked `m` blocks the group's `x`). The K4 "create with `m` → exit 5" reading (`v1.md:853`, Q34) is the brief's existing open item for sign-off, so I do not raise it again.

<!-- pdca:leaf-complete -->
