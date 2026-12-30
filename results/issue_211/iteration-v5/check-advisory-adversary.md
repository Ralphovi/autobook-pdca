# Adversarial review: issue #211 (advisory)

**Result:** the mechanical evidence holds. I refute parts of the new text on three points, each with a concrete failing case. One question is left for the human.

`v1.md` is `docs/design/specs/review-file/v1.md` in the patched tree; `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

- NEEDS-HUMAN [impl] — **A saved default can approve a candidate set the user never approved** (`v1.md:1055-1091`, the pre-mark conditions).
  - The conditions check the row's revision, the matched entry's fingerprint and the settlement evidence. They do not check that this review's `shown` sets equal the approved ones.
  - Failing case: U1 is saved with `m` on M, so `5e6f70` is approved over {M, N}. The user then books P by hand: −19,99 EUR, in the window, a different narration. No `resolve` or `propose` runs, so the revision is unchanged. The next review shows {M, N, P} and every condition holds, so it writes `m` on M. Saved unchanged, that moves the approval to {M, N, P}.
  - 0005 binds the approval to those sets and compares them in every `resolve`, where a difference leaves the row `unverified` (`0005:3648-3674`). If `resolve` runs before the review, the row gets a new revision and needs a typed `m`. If the review runs first, an untouched default hides the difference.
  - Question 33 says the `m` is written only where the approval on record "still covers the row" (`v1.md:2749-2752`). It also rejects a held match because that would reapprove "over a candidate set with the copy in it" (`v1.md:2762-2766`). The same objection applies here.
  - Fix: add the condition that the review's baselines equal the approved ones, and a case with P.

- NEEDS-HUMAN [impl] — **C196 requires a row's own write to be its own settlement evidence, which 0005 rules out** (`v1.md:2478`; also question 51, `v1.md:2909-2917`).
  - C196 puts `9a0b1c.m9d1f3b5e7a68`, the unedited entry that `9a0b1c` wrote, in that row's `shown.settlement`. Question 51 states as fact that the settlement screen holds it.
  - 0005 says a row's own uniquely verified created entry is left out of "every screen" searched for that row, the settlement screen included (`0005:3690-3694`), and that "a row's own verified write is never evidence for that row" (`0005:3700-3701`).
  - Consequence: `a` on `9a0b1c` in U1 would approve the evidence set {own entry, fee}. `resolve` checks rows "as the read-back would", so it computes {fee}. The sets differ and the row stays `unverified`, however often it is reapproved this way.
  - If the author reads "verified" as excluding an `unverified` row's write, the spec must say so and leave it open. It must not pin the answer in a required case.
  - Fix: keep L4 conditional ("where a review lists it"), and set C196 up with an own entry that 0005 does count, for example one edited since. Extend question 51 to the settlement screen.

- NEEDS-HUMAN [impl] — **The settlement-evidence case does not test the rule, and its setup suggests the wrong reading** (`v1.md:2150-2154`, U3; C193, `v1.md:2475`).
  - The settlement screen holds every entry in the window, whatever its claim (`0005:3573-3580`), and a matched entry stays in its own row's baselines (`0005:3695-3696`). So T alone already bars the pre-mark on `3b5d7f`.
  - U3 is introduced as the "variant with settlement evidence" and adds Z, which reads as if Z creates the evidence. No case covers `3b5d7f` with a `chosen` match on T and no Z.
  - A renderer that wrongly leaves the row's own match out of its evidence passes C187 to C199, yet pre-marks T once Z is absent. That breaks the "over settlement evidence" half of the brief's invariant.
  - Fix: say in the condition that the matched entry itself counts, and add the case with T alone.

- NEEDS-HUMAN [human] — **Is the `m` pre-mark worth its cost, given how few rows it can reach?** (`v1.md:1055-1091`; question 33, `v1.md:2749`).
  - It is barred on every multi-currency source row (C187). It is also barred on settlement-account rows whenever the match is in the evidence, as above. That leaves `chosen` matches on single-currency accounts that are not settlement accounts.
  - The spec's one worked example, `5e6f70`, needs a third entry that queued the row and was later removed.
  - Question 33 itself says that pre-marking no `unverified` row "would lose nothing", and that no 0005 rule grants this `m`.
  - The brief's "unmarked path only" fallback would remove the first finding, the R12 comment and several cases. This is a design choice, not a builder defect.

## Minor, no action required

- `v1.md:1273-1278`: the new R5 sentence covers a row with no decision, and names `m` and `x` as keeping their outcomes. It does not mention `s`. With a judgement on Z in force and `s` on `3b5d7f`, the general R5 rule moves the judgement to the new record, while the decide table calls `skip` a no-op. Coverage is the same either way; only the record that holds it differs. No case shows it.

## Attempted and not refuted

- **Mechanical checks, re-run on the patched tree:** (T), (K) with 11 pins, both (R) runs and (8) exit 0. The deferral grep goes from 4 on BASE to 0, and the new-case count from 0 to 13. `5e6f70` is absent on BASE. The orphan/repair greps print 3 and 0, and the withdrawn IDs I searched for (C145 to C148, C178, C181 to C186) have no table row.
- **Limit of that evidence:** these checks show that text and case IDs exist and that no table outcome changed. They do not show that a rule is right, so they cannot catch the findings above. C4-verify is unverifiable because the patch is docs only.
- **`nox -s gate`:** not re-run. I relied on `gate-logs/C4-ci.log`, which reports success.
- **Decoding on the held line:** `m`, `a`, `a` with `m`, `?` and an omitted row each decode one way across R1, R3, R4 and G2 (C188, C197, C198).
- **Edited or copied matched entry:** C191 and C199 agree with G2 and L4, including the variant where Autobook created M.
- **L4 against a review written before the match became `chosen`:** L4 reads the live row under the lock, so the stale `u` is refused.

<!-- pdca:leaf-complete -->
