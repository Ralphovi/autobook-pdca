# Adversarial review — issue_211 (docs: `unverified` rows: pre-mark, `held_match`, fresh reapproval)

All `path:line` citations are to `$PDCA_TARGET` with the patch applied (`docs/design/specs/review-file/v1.md`, shortened to `v1.md`). For 0005: `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Re-running the evidence

- **(P) red→green reproduced.** The brief's grep on `v1.md` gives `4` on BASE (`git show HEAD:`) and `0` after the patch. This is the only mechanical red→green, and it is genuine.
- **(R) and (T) re-run, both green.** `check-table-ownership.py --diff BASE PATCHED --own Status=unverified` and `--own Status=pending` each report `3360 cells, 560 owned (0 changed), 0 problems`. `check-decision-table.py` reports `76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome`. So no table *Outcome* moved; only the *Cases* column changed (`v1.md:845-857`). I did **not** re-run (K), the nine pins of issue_205. The carry-forward flagged that (K) was missing last round, so the reviewer should confirm `build-notes.md` now contains it.
- **C4-verify `unverifiable`** (`gate-logs/C4-verify.log`, exit 77) is correct for a docs-only patch, and the brief says so up front. It is not a refutation. `nox -s docs` passed (`gate-logs/C4-ci.log:123-136`).

## Refutation attempts that land

- NEEDS-HUMAN [human] — **The multi-currency exclusion contradicts the spec's own reading of §7 (question 12).**
  - `v1.md:1151-1156` says the new clauses are "added to every exclusion that **already stops a pre-mark**". That list includes "every line of a multi-currency source account ([§7])". Question 33 (`v1.md:2378-2383`) then "reads 0005's never-pre-marked rows as covering this `m` too".
  - But BASE question 12 (`v1.md:2112-2119`) reads the same §7 sentence (`0005:1252-1253`, "no line is pre-marked") as barring only a pre-marked `a`. It says re-writing the user's own `m` "is not pre-marking in §7's sense". On that reading BASE pre-marks `m` on the multi-currency row `c9e2d5` (C24, `v1.md:1883`).
  - So that exclusion does **not** already stop an `m` pre-mark, and the R4 sentence is false as written. The spec now reads one 0005 sentence two ways depending on the row's status. The same tension applies to the trade-line `auto: false` and "trade rule conflicts" exclusions.
  - Observable result: `1c3e5a` gets no `m` in U2 (`v1.md:1679-1681`, C187), although it would as an `approved` row.
  - The brief required this exclusion, and Q33 discloses the asymmetry. The human should decide whether the two readings are meant to differ, then fix either the "already stops" wording or Q12.
- NEEDS-HUMAN [human] — **The `u`-abort protects a `chosen`/`rebound` match but not a `search` match, though the stated reason covers both.**
  - The patch justifies aborting `u` on the held line because it "stands for the match the row keeps until `resolve`" (`v1.md:1197-1201`, L4 `v1.md:906-909`).
  - An `unverified` `search` row keeps its match until `resolve` just the same. Yet C194 (`v1.md:2053`) accepts `u` on the shared line of T and its copy under `3b5d7f`. That records T, the row's own `matched_entry`, which it still claims, as **unrelated** to that same row.
  - With the same setup on a `rebound` row, C191 (`v1.md:2050`) exits 5.
  - Concrete case: the C194 variant with `u` on the T line. Because `held_match` is `null`, R1's "proposed match's line" abort for an automatic trade match (`v1.md:361-387`) never fires. The judgement then drops T from the closing-balance deferral count for `Aktiva:Zweitbroker:Verrechnung`, while T is the entry the unresolved row stands for.
  - Resolution 3 of the brief ("a `search` row is decided by R1/R5 as on any row") orders this. But the brief's (S) also says "`u` aborts on the held line", without limiting it to `chosen`/`rebound`. A human should confirm that judging an `unverified` row's own `search` match as unrelated is intended.
- NEEDS-HUMAN [impl] — **L4 is defined on inputs that cannot identify the row's own write.**
  - `v1.md:906-909` says L4 is "judged on the row's status, `matched_entry` and `match_source`". Its third trigger (`v1.md:1202-1203`, C196) is the entry "whose `autobook-id` is the row's proposal ID", on a create. For a create, `matched_entry` is NULL and `match_source` is `none`.
  - So for C196's `9a0b1c`, the inputs L4 names cannot decide the abort. The brief's resolution 4 says the check works "by the row's `applied_entry`/own write". L4 should name the proposal ID (or `applied_entry`) and the loaded ledger as inputs.
  - Nit: L4 sits between L2 and L3 in the bullet list (`v1.md:906` vs `v1.md:910`), while `v1.md:720` now says "L1 to L4". Put it after L3.
- NEEDS-HUMAN [human] — **Prose changed outside the brief's (C) list.**
  - (C) limits changed prose to: R4 *Pre-marking an `unverified` row*, G2's sentence, the R5 sentences, the R2 shared-line paragraph, the deferral removals, E4's U2 block and the Open questions.
  - The patch also edits:
    - R4 *Order of the checks* (`v1.md:720`);
    - adds a new live check to *Live checks* (`v1.md:906-909`);
    - rewrites E4's **U1** paragraph (`v1.md:1649-1659`, beyond the U2 block);
    - changes the *Conformance* case index (`v1.md:1425-1426`).
  - On the other side, the "R2 shared-line paragraph" the brief scopes is not in R2 at all. It is folded into R4 (`v1.md:1179-1191`).
  - The L4 additions respond to last round's carry-forward finding (the stage-2 list read as exhaustive), so they look justified. But they are a deviation from a stated success criterion that the human should accept or reject explicitly.

## Attempted and could not refute

- **Pre-marking a stale (pre-`resolve`) approval.** On the batch-assertion-failure path, 0005 says "every row of the batch becomes `unverified`" (`0005:2226-2229`). That sentence does not itself say those rows get a new revision. If they kept their revision, the revision clause would pre-mark the approval that was never validated.
  - E4 says explicitly that each row "gets a new revision" (`v1.md:1621-1622`), and C13 agrees. U1 correctly pre-marks nothing (C187).
  - Not refuted. The reading still rests on the `resolve` spec (#129), which owns this.
- **Re-proposal then a saved `m`.** C188 is exit 3 on the old U2. K is left unmarked (C188), and only a typed `m` reapproves (C190). This is consistent with `0005:3093-3098`.
- **Settlement evidence appearing on a previously empty set.** The pre-mark is judged on the screen run for this review (`v1.md:1146-1149`), which matches `0005:3229-3230`. Evidence that appears later is caught at apply or `resolve`, as for `approved` rows.
- **The G2 widening (`v1.md:1013-1021`).** It applies only to a `match` decoded from `m`. A held match on an `unverified` row cannot arise without a revision change, which gives exit 3. The orphan-after-U2 path (C210) meets the existing exit-5 cell (`v1.md:855`). No outcome changed, as (R) confirms.
- **The unchanged save on the line recorded without its mark.** It decodes `keep`, and the table answers with a no-op (`v1.md:847`). R5 `v1.md:1324-1330` keeps every `unrelated` as it is, consistent with C191/C192. I found no file that withdraws the match.
<!-- pdca:leaf-complete -->
