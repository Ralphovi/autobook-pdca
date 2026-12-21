# Adversarial review: issue 199, review-file R4/R6 decide table

The evidence holds up. I re-ran it on the target (`$PDCA_TARGET`, base `2fc4ad5`, with the patch applied):

- **(T)** `check-decision-table.py` exits 1 on the base `v1.md`, with "found 0" tables. On the patched file it exits 0: "57 rows, 3360 cells: 0 uncovered, 0 with more than one outcome".
- **(P)** `grep -c "#199\|i199"` gives 8 on the base and 0 on the patched file. No "next revision" or "later revision" wording is left.
- **(8)** The anchor check exits 0, with "13 fragments, 0 unresolved".
- **C4-ci** `nox -s gate` passed, and the `docs` session ran rather than being skipped (`gate-logs/C4-ci.log:125,134`).
- **C4-verify** reports 77 UNVERIFIABLE. The brief expects this for a docs-only patch, so it is not a refutation.

Note that (T) proves only that the table is a partition. It cannot catch a cell whose outcome is wrong, or prose outside the table that contradicts the table. The findings below are of those two kinds.

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:751`: a cell differs from settled decision (c).
  - Settled decision (c) covers "an `approved` row with a `chosen` or `rebound` match whose claim is orphaned at `decide`", and gives `keep` / `omitted` → `no-op`, because "No withdrawal drops an orphaned claim". In staging, `repaired` is a `match_source = rebound` row (brief, *Domains*).
  - The table gives `approved` / `repaired` / Orphaned **any** / `keep`, `omitted` → "record the end of the repair". Row `:750` gives the opposite outcome for plain `rebound` with Orphaned `yes`.
  - Failing case: after C123, the user edits the entry of `4b7a10.m71d2e05c9a4b`, as C126 does. The next review, decided with `4b7a10` saved `?` or omitted, restores the pre-repair `applied` state. The claim on the edited rebound entry is then simply dropped.
  - That claim is orphaned, and `0005:1421` says such a claim "is **not** dropped". After the old orphan is resolved, the edited entry is free for another row of the account. That is the two-payments-one-entry hazard §8.2 exists to prevent.
  - The brief's point 7 states the withdrawal without any orphan qualifier, so two settled decisions conflict on this cell. A human must say which one wins: an exception for orphaned `repaired` rows (no-op or exit 5), or a recorded exception to (c).
- NEEDS-HUMAN [impl] — `docs/design/specs/review-file/v1.md:659-661` against `:666-667` and `:811-812`: the precedence paragraph contradicts itself.
  - Line 660 says "A later step never changes the outcome of an earlier one". But step 4 (G1) "replaces their own outcome in the table", and step 4 can also turn recorded step-3 outcomes into exit 5.
  - C135 is a direct counterexample: `f8a0b2` is omitted, so its step-3 outcome is `no-op` (`:776`), and step 4 changes it to `rejected`.
  - This also leaves one cell with two outcomes. Take E4 with `x` on `c2d4e6`, and `?` (or `s`) on its group member `f8a0b2`, with `f8a0b2`'s account typed over.
  - Step 3 gives `f8a0b2` exit 5 (`:780` / `:781`, settled decision e). `:673` says nothing is recorded unless every row passes steps 1–4. But G1 (`:811-812`) says the group rejection replaces the member's outcome, which would give exit 0 with `rejected`.
  - Under (O), this is prose outside the table contradicting a cell. Fix: rephrase `:660` so that only step 4's two named overrides may change a step-3 outcome, and say whether G1 replaces a member's step-3 exit 5. No case covers the second point yet.
- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:622-631`: the R3 amendment goes beyond A6, against criterion (C).
  - A6 allows only limiting R3's *A destination typed over* to rows that are not `unverified`. It adds: "For every other status the table agrees with this rule and cites it."
  - The patch also excludes `applied` rows, rows holding a rebind and rows whose claim is orphaned. It does this because the table does not agree with R3 there. For example, `pending` / `search` / Orphaned `yes` / `other` / `create` / Edited `yes` is exit 5 at `:766`, where the unamended R3 says "This rule refuses no file".
  - The table's outcome follows (c) and K3. So the brief contradicts itself: A6 asks the table to agree with R3 for these rows, while (c) and K3 give them a different outcome. The builder resolved this silently by widening a permitted amendment.
  - A human should either accept the wider A6 and have `build-notes` record it as such, or decide otherwise. A minor knock-on: `:755` still applies "R3's *A destination typed over*" to `skipped` / `rejected` rows with Match `rebound`, which the amended R3 (`:623`) now hands to R4.
- Things I tried to refute and could not:
  - (a): `applied` `search` with a `held_match` `null` file gives exit 5 (`:794`).
  - (b): replay after a rebind gives `:761` / `:783`.
  - K3: `reject` on an `applied` row orphaned under offer `other` gives exit 5 (`:795`).
  - K4: an `unverified` create with `m` gives exit 5 (`:784`).
  - (e): the `unverified` rows with Edited `yes` (`:779-781`).
  - The `unreachable` rows `:800-802`, which stage 1's `a` / `s` abort makes sound.
  - The `unverified` + `repaired` → unreachable row (`:798`). By the definition at `:701-707`, a repaired row turned `unverified` by a failed `resolve` (`0005:2226-2228`) is classified as `rebound`, so it is covered.
  - Whether any new case is missing from *Cases*: C13, C14, C24–C34, C44–C48 and C116–C139 are all present.

<!-- pdca:leaf-complete -->
