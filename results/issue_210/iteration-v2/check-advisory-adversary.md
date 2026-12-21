# Adversarial review — issue #210 (`unverified` cells, G1, E4)

## Evidence re-run (red → green)

I re-ran the harness checkers on BASE (`git show HEAD:` of the target, `f6100df` = `956a92c`) and on the patched `target/docs/design/specs/review-file/v1.md`:

- **Precondition:** `--interim BASE --own Status=unverified` reports 112 problems. Every one is a `Match=repaired` cell, as the brief requires.
- **(R):** BASE→BASE reports 448 "owned cell still interim". BASE→patched reports `3360 cells, 560 owned (448 changed), 0 problems`.
- **(K):** BASE fails 5 of 9 pins. The patched tree passes all 9 (`9 pins, 0 failing`).
- **(T):** `76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome`. **(8):** `14 fragments, 0 unresolved`.
- **(P):** the grep prints `0`. `#211` appears only at `v1.md:1027`, `:1489`, `:1679` and the link definition `:2240`.
- **C4-ci:** `gate-logs/C4-ci.log:112-134`. `nox -s docs` passes and `docs_links` reports 0 broken links.

The red→green is real and runs against the production document, not a copy. As the brief says, it only proves that the table is a partition, that no owned cell is interim and that 9 cells are pinned. Everything else below is judged by reading the text.

## Refutation attempts

- NEEDS-HUMAN [impl] — The new `m` sub-case in C13 (`v1.md:1679`) can pass for the wrong reason. It marks "`m` on a candidate line of kind `m` under" `d3f1a8` in F6. But the same case says that whatever else F6 shows under an `unverified` row "is [#211][i211]'s", and E6 (`v1.md:1557-1590`) only shows `d3f1a8`'s candidate lines (Q, R) in F1, not in F6.
  - **Failing case:** #211 decides that an `unverified` create shows no candidate lines. The marked line then names no candidate in F6's review record, and stage 1 refuses it (exit 5, unknown line). C13 still "passes", but it never reaches the decide-table cell it claims to show (`v1.md:853`, "a row is never both matched and created").
  - This also misses the brief's (S3) rule that each case runs "on an input that decodes without #211".
  - **Fix:** name the line (for example `d3f1a8.m8a1d6c3f5e20`, R) and state that F6 shows it as the fixture, the way E4 does for U1 (`v1.md:1486-1489`).
- NEEDS-HUMAN [human] — C172's third variant (`v1.md:1838`) depends on a reading 0005 does not support. It has the user change the amounts of the two entries `0b1c2d` and `2d4f6a` wrote. It then says the rows "no longer hold each other", so `x` on `0b1c2d` rejects it alone, and G1 (`v1.md:927-935`) builds its group "as it stands then".
  - 0005 `:1389-1398` says an entry claimed by an `unverified` row is a hard hold that "follows the write …: an edit … never releases it". It leaves "the footprints it covers" to the recovery specification (§10.4). §10.3 (`0005:1653-1655`) says the `x` rejects the group "never one alone".
  - **Failing case:** the user edits an Autobook-written `unverified` entry by 0,10 EUR and so separates a row from its group with one `x`. This is exactly the way out that "an edit never releases it" is meant to close.
  - Taking the group from the live ledger (fixing a finding from the last round) is right for rows added or resolved since the review. Whether an *edit* of a held write ends "hold each other" belongs to 0005 or the recovery spec. A human should rule on it before C172 fixes it as "exit 0, one row rejected". The safe alternative is to keep the group as it was when the holds were set.
- Note, not a defect: the new Open question is numbered **33** (`v1.md:2164`), and the table cites it at `v1.md:853`. The brief calls this question "v4's question 34" and lists "question 33" under #211's out-of-scope items. 33 is the next free number in BASE (`:2149` is 32), which is what the in-scope item asks for. #211's brief will need to renumber its own question, or this one moves to 34. That is a stacking detail to settle at #211's plan, not a refutation.

## Attempted and not refuted

- **G1's override boundary.** G1 records `reject` only in place of a `no-op` (`?`, omitted, `s`). It never lifts an exit 5 (C171, row `v1.md:846`). A `create`/`confirm`/`match` on a group member exits 5 (C170). An unlisted peer is reached (C47 variant W). A stale peer revision gives exit 3 (C48). I found no member state where G1 records over an `exit 5` or `unreachable` cell.
- **The edited-row partition.** `omitted`+`Edited=yes` is unreachable (`:843`). `reject` records under any Edited value (`:847`). Every other decision with `Edited=yes` exits 5 (`:846`). This matches the pins, and the checker confirms there are no gaps or overlaps.
- **The orphan rebind on an `unverified` row** (`:856`, C181–C185). The kept claim on X′ and the pause now follow 0005 `:1389-1398`. The rebind seen again (C182, `:850`) is a reapproval with a G2 check, not a no-op, which fixes last round's C5 finding. A different candidate under a rebound row exits 5, as 0005 `:1479` requires.
- **The staging-only invariant.** Every `record` cell for `unverified` says the row stays `unverified` or becomes `rejected`, and that nothing is written to the ledger. I found no path that puts an `unverified` row into the write batch.
- **L1 against C45's create reapproval.** L1 (`v1.md:890-898`) does not include the duplicate screen, so the hard hold between `0b1c2d` and `2d4f6a` does not queue a staging-only `a`. C45's "accepted" stands.
- **Scope (C).** No BASE case other than C13 changed. `docs/design/specs/README.md` is unchanged. R4's prose changes only in the places the brief allows.

<!-- pdca:leaf-complete -->
