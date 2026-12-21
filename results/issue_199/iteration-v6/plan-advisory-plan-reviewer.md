Bash was unavailable in this run (every command failed with `apply-seccomp: … Permission denied`); this review was done with Read, Grep and Glob only.

# Plan review — issue 199 / review-file-spec-decisions-over-time (v4 brief)

What I checked and found to hold:
- The repro: `grep "#199|i199"` on the target `v1.md` gives exactly 8 lines (42, 360, 639, 747, 810, 1196, 1308, 1333).
- The line pins `:639`, `:747`, `:357-360`, `:338-342`, `:41-42`, `:809-811`, `:1190-1198`, `:1300-1311` and `:1047`.
- The free case numbers. C115 is the highest case; C13, C14, C24–C34 and C44–C48 are unused.
- The axis product: 6·4·2·2·7·2·2 = 2 688.
- The 0005 line ranges: §8.2 `:1420-1484`, §10.3 `:1640-1676`, §18.1 `:3354-3362`, schema `:2495-2527`.
- `Depends on: 198`: dependency-state.json gives `exists: true, state: COMPLETE`.
- The checker exists at the pinned path.

The findings below are about the design: places where the brief's own settled decisions cannot all hold in a partition that criterion (T) accepts.

- NEEDS-HUMAN — **Settled decisions 5 and 7 give one table cell two outcomes, and the outcome depends on something that is not an axis.**
  - The cell is (Status `approved`, Match `rebound`, Orphaned `no`, Decision `keep`).
  - Point 5's case: "F2 with the `m` removed on an `approved` rebound row → the old `matched_entry` is restored from `human_correction` and the claim is orphaned again". That matches §10.3 (`0005:1663-1673`): the row "returns to `pending`".
  - Point 7: "Withdrawing the repair (`keep` on that `approved` rebound row) restores `applied` with its orphaned claim, never `pending`."
  - Only `human_correction` holding an old `applied_entry` tells the two apart, and no axis carries that. So (T) can pass with one row while (S) fails for 5 or for 7. The other way out is an Outcome that hides an "if" in prose, which breaks "every cell has exactly one outcome".
  - Point 7's "never `pending`" also contradicts §10.3:1665 ("returns to `pending`"). The brief does not ask for an Open question here, although its own rule says "Where a source and this brief conflict, the source wins and the spec records it as an Open question".
  - Fix: add an axis (for example "Repair: yes/no") or settle a single outcome.

- NEEDS-HUMAN — **K4 contains a condition that is not an axis.**
  - K4: "An `unverified` create with `m` → exit 5, unless its write is verifiably gone (§18.1)".
  - "Verifiably gone" (`0005:3097-3098`: "an `m` on an `unverified` create waits until its write is verifiably gone") is not one of the seven axes. So the cell (unverified, `none`, …, `match`) needs two outcomes.
  - The source says "waits", which is not obviously `exit 5`.
  - Do will have to choose one outcome and break the "unless", or write a conditional Outcome that (O) forbids. Settle this before Do starts.

- NEEDS-HUMAN — **K3 and (c) overlap and disagree on `applied` rows.**
  - (c) covers "A `chosen` or `rebound` match whose claim is orphaned at `decide`, under a record whose offer is not `orphan`" with no status restriction, and gives `reject` → "record `rejected`, claim released".
  - K3 gives an `applied` row "Anything else → `exit 5`". The orphan exception there is only for `Offer = orphan`.
  - So (applied, chosen/rebound, Orphaned yes, Offer other, reject) has two settled outcomes, and (S) fails whichever one Do picks.
  - (c) and K4/point 8 also overlap on `unverified`: a plain `rejected` versus the group-aware rejection.
  - Fix: state which settled decision owns each overlap, for example "(c) applies to `approved` only".

- NEEDS-HUMAN — **Precedence step 4 / G1 lets prose override table cells, which criterion (O) forbids.**
  - G1: "`reject` on an `unverified` row extends to every unresolved row … the rows the file omits included". That is an outcome (`record rejected`) for pairs such as (unverified, `omitted`). The table gives those pairs `no-op` (K4: "`keep` / `omitted` → `no-op`"), and for an omitted `approved` sibling §10.3 gives implicit withdrawal to `pending`.
  - (O) says: "No sentence in R1–R6 states an outcome for a (row state, decoded decision) pair that the table covers … contradicted by prose outside the table" is a defect.
  - So the brief itself requires the kind of precedence conflict (file-level rule against table cell) that this re-plan exists to remove. Reviewers will raise it every round.
  - Fix: either add a "group-rejected-by-this-file" axis, or exempt step-4 rules in (O) explicitly.

- NEEDS-HUMAN — **Criteria (O) and (C) cannot both be met, because of child-1 prose that (C) freezes.**
  - (O) bans outcome sentences in "R1–R6" for pairs the table covers. Child-1 text that (C) forbids touching, and that *Permitted amendments* does not list, already states such outcomes:
    - `v1.md:344-347` ("An accepted `m` is recorded … status `approved`");
    - `v1.md:583-592` (what `decide` stores);
    - `v1.md:614-617` ("`decide` MUST leave the row's `approved` `null` and keep the row queued … This rule refuses no file"). (e) contradicts this directly by making `unverified` + `Edited = yes` `exit 5` for everything except `reject`;
    - `v1.md:718-719` (R5: "R4's implicit withdrawal does not apply to it").
  - A1–A5 do not cover any of these.
  - Fix: limit (O) to R4/R6-`unverified` text, or add amendments for these sentences.

- NEEDS-HUMAN — **K4/point 5 reverse the tracker's settled point 5 for `unverified` rows without an Open question.**
  - Issue #199, point 5, covers rows that are "`approved` or `unverified`": "Changing it to `-` with the row at `?` is an explicit withdrawal."
  - The brief makes the removed `m` on an `unverified` row a `keep` → `no-op`, and cites #33. But `sources/issue-33.md:32` and `0005:1668-1670` restrict the exception to an `unverified` row *omitted* from the file ("an implicit withdrawal (a row the file omits)"). Neither speaks of a listed row whose `m` was cleared.
  - The brief says the human confirmed K. Even so, this is a conflict between tracker and source on one side and the brief on the other, and the brief's own rule calls for an Open question. None is listed under *Open questions* in scope.

- NEEDS-HUMAN — **(c) `match` with `Same = yes` → `no-op` conflicts with §8.2's chosen-match condition.**
  - `0005:1468-1472`: a chosen match "must resolve to exactly one entry that … still has the review fingerprint the review showed, at `decide`".
  - In case (c) the entry "was edited after the review was written", so it no longer has that fingerprint. Child-1 R1 `v1.md:338-340` already aborts "an `m` whose entry fails the chosen-match conditions … (for example, the entry was edited since the review)". A2 turns that bullet into a pointer, so the table would quietly reverse it.
  - The §8.2 "retry" no-op (`:1475-1478`) covers a rebound row that is already applied, not an orphaned `approved`/`chosen` row.
  - Fix: either settle this as `exit 5`, or record it as an Open question.

- NEEDS-HUMAN — **Pre-marking with `m` contradicts *Scope*'s "Not defined here" table, which no amendment touches.**
  - `v1.md:51` lists "Pre-marking | 0005 §12" as defined elsewhere, and §12 (`0005:2637`) defines pre-marking as "pre-marked `a`; everything else is `?`".
  - Settled decision 5 creates a second, `m`-based pre-marking in this spec, with `?` on the row line.
  - A2 amends R1's *Fields* table but not the *Scope* row. The brief also says the spec "never restates what 0005 §12 … define[s]". A reviewer under (C) or (5) can flag either the new rule or the unchanged *Scope* row.
  - Fix: add the *Scope* row to *Permitted amendments*, or name this something other than "pre-marking".

The repo/branch target, the dependency, the (P) and (T) red→green claims, and the line pins all hold. The success criteria are deterministic where they say so. The problems are in the settled-decision content that (T)/(S) bind.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
