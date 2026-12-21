Bash was unavailable in this run (sandbox start failed: `apply-seccomp: … Permission denied`); this review used Read, Grep and Glob only.

# Plan review — issue #204, re-plan v6

What I checked and could not fault: the target worktree HEAD is `c1788b82…`, which is the folded base `c1788b8` the brief names. `dependency-state.json` shows 203 as `exists: true, state: COMPLETE`, so `Depends on: 203` resolves. The BASE citations match the target: `held_match` at `v1.md:543`, the stage 1 decode table at `:677-684`, the decide table at `:740-792`, L2 at `:807-810`, G2 at `:814-832`, the `approved` twin at `:763`, the stale-rebound cell at `:762` and the `unverified` clause at `:775`. The 0005 ranges are also correct (§8.2 `:1420-1427`, `:1441-1484`, "exactly one entry" at `:1466-1472`). The defect statement matches the thread (notes.json: "`exit 5 — interim` refuses even §8.2's retry … Saved unchanged, that review withdraws the match") and the interim rows at BASE `:779-792`. The human made the split and design choices (A, a, i), so they are not findings. The findings below are what remains.

- NEEDS-HUMAN — **A review written before the repair, saved unchanged, still withdraws the repair. This breaks the brief's own invariant, and the brief's reason for the offer-`other` cell is false in the same way as the C159 reason it fixes.**
  - The invariant (brief l.286-288) says: "A re-review of a decided row, saved unchanged, never withdraws or changes what was decided."
  - Point 5 (l.139-140) rules out pre-marking `applied` rows. So a review written while the row was still `applied`, before its orphan and repair, shows the row as plain `?` with offer `other`.
  - Suppose that row is later repaired from a newer review (`approved`/`repaired`) and the new claim is not orphaned. If the older file is then saved unchanged, it decodes to `keep`. The pin "v5 decision 7, not orphaned" (`Status=approved; Match=repaired; Orphaned=no; Decision=keep,omitted => record`, no Offer, so any offer; brief l.68 and l.132-133) then **records the withdrawal**. That restores the pre-repair `applied` state and its edited entry's claim, which would be orphaned again.
  - This is the stale-review-replaces-newer-decision hole that A11 closes for `m` (F7). Here it comes through `?`/omitted, which A11 cannot reach because A11 only judges outcomes that record a `match` (l.178).
  - Separately, decision 2's reason for the orphaned offer-`other` exit 5 is "Under the offer `other` the review pre-marked the repair's `m`, so a `?` there is a cleared `m`" (l.126-127). That is false for this older review, which pre-marked nothing. The outcome (exit 5) is safe, but the reason is wrong in the same way as C159's, which the brief rewrites because it "gives a reason that is false for an earlier orphan" (l.31).
  - `held_match` can tell the two apart: a post-repair review records `chosen`/`rebound`, while a pre-repair review records `search` or `null` (R3, BASE `:543`).
  - Either split the `keep`/`omitted` cells on whether the review pre-marked the repair (for example, a G-rule keyed on `held_match`), or scope the invariant and point 2's wording to reviews that pre-marked, and add a case for the older review.

- NEEDS-HUMAN — **The invariant "A review decides an orphan only if it showed that orphan" (l.291) is unscoped, and a frozen cell contradicts it.**
  - BASE `v1.md:769` (`pending`, `approved` | `search`, `chosen`, `rebound` | `yes` | **any** | `reject` → "record `rejected` … the orphaned claim released") lets an offer-`other` review, which never showed the orphan, decide it.
  - The brief keeps that cell frozen on purpose (l.116-120, l.321-322) and defers it to a new Open question. But *Invariant to restore* and decision A ("one stale-review rule for every offer", l.100) are worded as if they hold for the whole table.
  - A reviewer who checks the patched spec against the stated invariant will find it false at `:769`. Scope the invariant (and L3's prose under (O)) to `applied` rows and to `approved`/`repaired` rows, and name `:769` as the known exception.

- NEEDS-HUMAN — **The C209 / C200-variant fixture mixes two examples.**
  - Changes item 3 (l.235-239) uses "an R2 line with one fingerprint and two identities, A and B (… as in C18)" and puts it under "Row `c9e2d5`".
  - On BASE, C18's line belongs to row `c5d6e7` in example E2 (`v1.md:1344`, "one candidate line, with the number 2; … two different identities"). `c9e2d5` is a row of E6 (`v1.md:1265`, `:1273`, `:1433`), where no such R2 line exists.
  - As written, Do must either invent an E6 state where `c9e2d5`'s chosen match shares an R2 line with a second identity, or quietly move the case to E2. The brief names the case's exit status but not its fixture, and checklist item 9 depends on it.
  - State which example and which row, and how that row came to hold a `chosen`/`rebound` match on an R2 line. Otherwise (7) and checklist item 9 cannot be ticked against a consistent fixture.

- NEEDS-HUMAN — **The binding gate (K) reads its pins from this brief, so the planner's revision pass edits the gate.**
  - (K) runs `check-pinned-cells.py --pins-from results/issue_204/brief.md` (l.54). Every backticked `pin:` span in the brief is binding.
  - The dry-run claim ("on the v5 table, (K) exits 1 on exactly one pin, decision A's stale `x`", l.80-82 and l.258-260) holds only for the brief as it stands now.
  - Any revision that adds, drops or rewords a pin span, for example to act on the first finding above, changes the red→green baseline. The pin "v5 decision 7, not orphaned" is the likely one.
  - The revised brief should re-run and restate that dry-run. Otherwise the falsifiability claim may describe a gate that no longer exists.

> **pdca:** Bash was unavailable to this reviewer. The vendor sandbox could not start on this host, so every Bash call it made failed before running (`apply-seccomp: write /proc/self/setgroups (nested userns is capability-restricted; caller must provide CAP_SYS_ADMIN): Permission denied`) and it ran no commands; this review was delivered without Bash.

<!-- pdca:leaf-complete -->
