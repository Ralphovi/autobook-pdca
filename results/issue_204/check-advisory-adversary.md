# Adversarial review — issue #204 v6 (review-file: applied rows, applied-orphan repair, pre-marking)

Scope: `docs/design/specs/review-file/v1.md` only (docs, C4-verify UNVERIFIABLE by design).
Lines cited are in `$PDCA_TARGET/docs/design/specs/review-file/v1.md` (the patched tree).

## The evidence: re-run, reproduces

- Re-ran the binding checks from the harness (read-only), against BASE = `HEAD` (`c1788b8`, the folded tree) and the patched tree:
  - (T): 63 rows, 3360 cells, 0 uncovered, 0 with more than one outcome. Exit 0.
  - (R) `--diff BASE patched`: 1120 owned cells, 0 problems. Exit 0.
  - #203's precondition (I) on BASE: 0 problems. Exit 0.
  - (K) on BASE: 22 pins, 11 failing (the red).
  - (K) on the v5 table, rebuilt in this sandbox from `iteration-v5/patch.diff`: 22 pins, 1 failing. The one failure is decision A's stale `x` pin, at v5 `:864`.
  - (K) on the patched tree: 22 pins, 0 failing (the green).
  - (8): 13 fragments, 0 unresolved.
  - (P): `grep -c` prints `0`.
  - `nox -s docs` is green in `gate-logs/C4-ci.log`, and it ran rather than being skipped.
  - So the red→green is real and runs on the real file. No mirror or copy is involved.
- One caveat on the evidence, which is not a refutation. (K) and (R) only check table cells. A11, A12, the per-identity `count`, the held `fingerprint` and the decision 2 reason text are not on any table axis, so no gate turned red→green for them. The brief says these are left to judgement (checklist items 7–13). My checks of them are below.

## Refutation attempts that landed (design-level, pinned, so not builder-fixable)

- NEEDS-HUMAN [human] — **A review written before the repair can still decide a repaired row that is not orphaned, and can then withdraw that repair.** This goes past the brief's stated goal that a review "never withdraws a repair it did not show". The case, built on C208's G (`v1.md:1761`; G is C33's second review, `v1.md:1621`):
  - G is written while `c9e2d5` is `applied`. It lists Q and R, both `-`, with `held_match` `null`.
  - Q is edited. F8 repairs the row to R (`m` on R; C202 shows a repair to R is reachable).
  - G is then saved with `m` on R. Under G's view of the row this was refused when G was written (`applied`, Same `no`, exit 5, `v1.md:852`). Now the row is `approved`/`repaired` on R, so it decodes `match` with Same `yes`. Cell `v1.md:864` ("the same rebind seen again") records it.
    - A11 does not apply, because G's `held_match` is `null`.
    - So the approval moves into G's review record, bound to G's pre-orphan `shown`.
  - G is then saved with `?`. A12's first branch ("the review's record holds the row's approval", `v1.md:945-950`) now accepts the withdrawal. A review that never showed the repair, nor the orphan it repaired, has withdrawn that repair in two steps.
  - Likewise, G saved with `x` reaches cell `v1.md:871` (`approved`/`repaired`, Orphaned `no`, any offer → record `rejected`). That `x` was refused when G was written (K3, `v1.md:853`). The same bytes are now accepted and reject an applied-then-repaired row without `autobook undo`. This matters if a driver resubmits the file after the earlier exit 5. A decision does not bump the revision, so §10.3's exit 3 does not catch it.
  - The ledger is not put at risk: apply checks G's stale `shown` and queues. But this is the same kind of "stale review decides what it did not show" that decision A and A12 were written to close, and question 32 (`v1.md:2047-2059`) does not name it as an exception.
  - Both cells are pinned with any offer: "the repair seen again" and "decision A, `x` on a repaired row that is not orphaned". Do may not edit pins, so sign-off has to choose one of two things:
    - accept these cells and name them in question 32 beside C122 and C149; or
    - add a file-level guard like A12 for recording decisions on a non-orphaned `repaired` row from a review whose `held_match` is not the repair's `rebound` line.

- NEEDS-HUMAN [human] — **A12's two branches treat a review that a later "seen again" has superseded in different ways.** At `v1.md:945-955`, branch (i) (the record holds the approval) loses as soon as a later file sees the repair again. C208's last step relies on this (`v1.md:1761`: F8 with `?` → exit 5). Branch (ii) (`held_match` names the repair's line with `rebound`) has no such limit. The case:
  - after C153, C156's later review L is written, pre-marking Q′;
  - a second later review M is saved as written, so the approval moves to M;
  - L is then saved with its `m` cleared. Branch (ii) accepts it and the repair is withdrawn.

  The refusal reason G2 gives, "before a later file saw it again" (`v1.md:953-955`), therefore applies to F8 but not to L, although both had seen the very same repair. Branch (ii) also has an ABA case. If the repair to Q′ is withdrawn and then made again to Q′, L's cleared `m` withdraws the second repair, which L never showed. Neither case harms the ledger. But the brief asks sign-off to "confirm A12", and A12 is either too strict for F8 or too loose for L. Sign-off should pick one rule.

## Attempted to refute, could not

- **Decision A** (`v1.md:873`, L3 at `v1.md:892-912`). Every recording cell for an orphaned `repaired` or `applied` row under the offer `other` exits 5: `:852`, `:853`, `:863`, `:867`, `:873`. The no-op at `:849` records nothing. L3 and question 30/32 are scoped to `applied` and `approved`/`repaired` rows, and question 32 names C122 (BASE `:769`) and C149 (BASE `:744`) as the exceptions.
- **Decision 2, reading (a)** (`v1.md:862-863`, C159 at `v1.md:1742`). The text no longer claims that F8 showed this orphan. The offer-`other` reason covers both a review that pre-marked the repair and one that predates it.
- **Held `count`/`fingerprint`** (`v1.md:598-612`, G2 at `v1.md:955-961`, C209 at `v1.md:1762`). C209 tells the two designs apart: after the copy of A, A's identity resolves to 2 entries. v5's line-level `count` 2 would accept that; the per-identity `count` 1 refuses it. Removing B and adding a copy of A is refused too. The JSON example with identity equal to fingerprint follows BASE's convention (`base :510-511`).
- **A11** (`v1.md:927-944`, R1 at `v1.md:326-329`). I tried these cases:
  - F7 after a newer choice of R (C206) → refused;
  - the `no_chosen_match` and `fx_confirmation` exemption after an `x` (C207) → refused;
  - a held review after the row went `rejected`, `pending` (C205) or `applied` (Same `yes` → no-op; Same `no` → `:852` exit 5) → refused;
  - a stale pre-marked `m` on a since-repaired row → Same `no`, `:865` exit 5.

  I could not get a re-choice through. The only remaining hole is ABA (the row returns to the same match and `match_source`), which re-asserts an identical state.
- **#208 routing:** question 31 cites `[#208][i208]` (`v1.md:2046`) and the link is defined at `v1.md:2135`.

<!-- pdca:leaf-complete -->
