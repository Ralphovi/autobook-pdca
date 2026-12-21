# Adversarial review: issue #205 (unverified rows, G1, E4, pre-marking)

I re-ran the red→green proof against the patched `v1.md` and against BASE (`git show HEAD:…/v1.md` in the target). I used the harness checkers read-only.

- **(T)** `check-decision-table.py`: green on both. BASE gives 63 rows, the patch gives 78 rows. Both have 3360 cells, 0 uncovered and 0 with more than one outcome.
- **(R)** `--diff BASE PATCHED --own Status=unverified`: exit 0. 560 cells are owned, 448 of them changed, with 0 problems.
- **(K)** BASE: exit 1, 5 of 9 pins fail. Patched: exit 0, 9 of 9 pass. This is a real red→green on the production artefact. The pins only guard the cells they name.
- **(P)** The grep prints 16 on BASE and 0 on the patch.
- **(8)** 0 unresolved anchors.
- **C4-ci** is green (`docs_links` reports 0 broken). C4-verify is UNVERIFIABLE because the patch only changes docs, which is legitimate.

The gates hold. The findings below are about how the judgement-only parts are read and about fixture consistency.

- NEEDS-HUMAN [impl] — **The pre-mark condition contradicts the brief, and the unedited E4 reapproves.** The brief's (S3) says: extend the pre-mark "only to rows **not re-proposed** since their last approval (**no memo or revision change**)". The patch carves revisions out instead, at `target/docs/design/specs/review-file/v1.md:1082-1084`: "The new revision that `resolve` gives a row it leaves `unverified` is no re-proposal". 0005 §10.4 increments the revision of every row it leaves `unverified` "so no old review can book it" (`0005:2229`). So on the brief's literal condition, no row coming straight out of a failed `resolve` is pre-marked. Only a row reapproved since that `resolve` would be.
  - **Concrete failing case:** E4 saved as written, C44 at `v1.md:1745`. `5e6f70` and `1c3e5a` are reapproved although the user marked nothing. Each row's last approval comes before `resolve`'s revision change, so under the brief both lines should be `-` and C44 should record nothing.
  - **Where this goes beyond the brief:** §10.4 also says that "a changed trade recognition, a correction hold or a changed gate result invalidates the approval" (`0005:2222-2223`). Nothing in the patch takes `approved` away in that case. Only a memo re-proposal does (`v1.md:1081-1082`, "`propose` MUST then set the row's `approved` to `null`"). So `review-file` still pre-marks `m` on a row whose approval 0005 has declared invalid, and an unedited save reapproves it. That is the "pre-filled default" the brief's invariant forbids.
  - **Fix:** apply the brief's condition as written. E4, C44, C46 and C187 would change to match. Alternatively, the human explicitly signs off on the carve-out.
- NEEDS-HUMAN [human] — **(C) is breached in two places the brief does not allow, and the patch needs both.**
  - **G2 changed.** (C) says "the file-level rules G2/G3 are unchanged", but the patch amends G2 at `v1.md:952` ("still `approved` or `unverified`"). Without that change, G2 refuses every re-asserted `match` on an `unverified` row, and pin 7 (`Same=yes => record` for `match`), C44 and C190 become exit 5 at file level. So the brief's (C) conflicts with its own K4 pin.
  - **Edited column redefined.** The patch redefines R4's **Edited** column for `unverified` rows at `v1.md:783-784` ("whether or not a search changes"). That definition is R4 prose and is not on (C)'s list of allowed sentences. It is needed for the (e) carry-forward (an expense-to-expense edit with `s` → exit 5).
  - Both changes look necessary. The human should accept them as scope exceptions, not leave them as unlisted drift.
- NEEDS-HUMAN [human] — **The brief's precondition fails as written on BASE.**
  - Running `check-table-ownership.py --interim base-v1.md --own Status=unverified` exits 1 with 112 problems. These are all `unverified × Match=repaired` cells at BASE line 860, which #204 made `unreachable` rather than interim.
  - This is an overlap between the `--own Status=unverified` predicate and #204's `--own Match=repaired`, not a missing fold. BASE does carry #204: C200–C209 and the `repaired` rows are present.
  - Still, the brief says "If either fails, Do stops … and produces no patch". Do went ahead. Confirm the waiver, and fix the predicate (exclude `Match=repaired`) for later children.
- NEEDS-HUMAN [impl] — **E4's group fixture contradicts itself.**
  - E4 is introduced as "As `review-file` writes it" (`v1.md:1520`), yet the block "leaves out" `f8a0b2` (`v1.md:1516-1517`).
  - C47 (`v1.md:1748`) deletes "the lines of `9a0b1c` and `f8a0b2`", but `f8a0b2` has no lines to delete.
  - C187 (`v1.md:1888`) answers "what `review-file` writes and records" with "as in E4's block", which says nothing about `f8a0b2`'s record.
  - Decide whether E4's review lists `f8a0b2`, then make the block and C47/C187 agree. G1 explicitly covers "one its review does not list", so either way works, but the fixture must pick one.
- NEEDS-HUMAN [impl] — **The new R5 sentence conflicts with C188.** `v1.md:1173-1174` says that on an unverified row left unmarked, "the row is otherwise written as a pre-marked one". R4 (`v1.md:1074-1075`) makes the "clearing this m records nothing" comment part of writing a pre-marked `unverified` row. C188 (`v1.md:1889`) expects "no comment on clearing an `m`". Narrow the R5 sentence to the candidate-line marks (no `u`, `-` everywhere) so it cannot be read as requiring that comment.
- **Fixture nit, not tagged:** `3b5d7f` is a trade line on `Aktiva:Zweitbroker:Verrechnung`, the second broker's settlement account. The E4 block shows it with the first broker's clearing account, `Aktiva:Broker:Clearing`. Cosmetic.

**Attempted to refute and could not:**
- G1 against C170/C171/C172. G1 never lifts an `exit 5`, and every outcome change it makes is a rejection.
- K4 `create`+`m` → exit 5. The reading is contested, but it is surfaced honestly in Open question 34, as the brief requires.
- The orphan rebind keeping the row `unverified` (C181–C184) against the approved-row precedents C135/C140.
- The `unreachable` claim for `search`/`chosen` × `Offer=orphan` × `match` × `Same=yes`. Under `unverified`, only a rebind changes the entry, so no line can stand for the orphaned `matched_entry`.
- (R) passing for the wrong reason. Every non-owned cell's outcome is byte-identical after normalisation. The (P) grep is 0, and the `[i205]` definition is gone.
<!-- pdca:leaf-complete -->
