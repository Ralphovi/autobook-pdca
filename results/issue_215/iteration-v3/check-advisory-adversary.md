# Adversarial review — issue 215, iteration 3

**Result:** I could not refute the removal itself. Two findings remain, both for the builder. One is live behaviour that lost its only test. The other is a sentence that contradicts the new R4 rule.

## Findings

- NEEDS-HUMAN [impl] — **An `applied` row whose matched entry the user has edited no longer has a case, although the decide table still decides it.** (`docs/design/specs/review-file/v1.md:1574`, table rows `:800-803`)
  - BASE C14 ended with "the first file again after the user has edited P": accepted, nothing changes. BASE C152 added `?` and an omitted row (accepted, the row stays `applied`) and `x` (exit 5).
  - The patch cuts that clause from C14 and withdraws C152. None of these results depends on a removed state. Only the words "stays orphaned" did, so the brief asks for rewording, not removal.
  - Every remaining case with an edited matched entry has a `pending`, `approved` or `unverified` row (C122, C136, C179, C180, C200, C220 to C222, C225). C206 and C151 repeat a decision on an `applied` row, but with the entry unchanged.
  - Failing case: F1 with `a` on `b8d1c4` is applied, the user edits P, and F1 goes to `decide` again. The table says no-op. An implementer can instead refuse it through G2, because P's identity no longer resolves (as in C221). They can also reset the row in `decide`, because `:800` says an applied decision changes "when its matched entry changes". Proposal 0005 gives that reset to `apply` (`0005-beancount-ledger.md:1524`, §10.3 step 2). Both wrong implementations pass every remaining case.
  - Fix: put the clause back in C14 without the removed terms. Cover the repeated file, `?` and `x`, and say that `decide` leaves the row `applied` until `apply` returns it to `pending`.

- NEEDS-HUMAN [impl] — **Open question 12 gives a false reason for the new `search`-match rule, and the identical-copy half of that rule has no case.** (`docs/design/specs/review-file/v1.md:1769-1777`, `:999-1012`, C127 at `:1679`)
  - Question 12 says "R2 never makes a file saved unchanged withdraw a recorded match". The next sentence then says "For the same reason `review-file` writes `?`" on a `search` match that no line shows as the proposal. For an `approved` row, that `?` does the opposite: `:1010-1012` decodes it as `keep`, and the row returns to `pending` without its approval.
  - Concrete case, C127's second state: F1 saved as written leaves `b8d1c4` `approved`, the user adds an identical copy of P, and F4 is written. Under the new rule F4 has `?`. Saved unchanged, it withdraws the approval, and only because R2 merged the two lines. The match and its claim stay, but the confirmation is lost. Question 31 (`:1895-1896`) makes the same general claim, "a recorded match is never withdrawn because R2 keeps it from being marked".
  - C127 tests only `a` on F4. It never states that F4's row line is `?`, or what F4 saved as written does in either state. C225 covers only an edited or deleted entry. So a `review-file` that still writes `a` on F4 passes every case, and its unchanged file is refused by G3, which is the defect the new rule was added to prevent.
  - Fix: limit both statements to `chosen` matches and give the real reason for the `?` (the unchanged file is accepted, at the cost of the approval). Add to C127 the row line `?` and the result of F4 saved as written, for both the `pending` and the `approved` row.

## What I tried to refute and could not

- **Evidence.** The harness checker scripts are not in my inputs, so I did not run them. I wrote my own versions and ran them on BASE (the target's `HEAD`) and the patched file:
  - The table still covers 3360 cells, with no gap and no overlap. All 2856 cells with a removed value are `unreachable`.
  - Exactly 103 live cells changed, all in the six pinned rows (24 + 12 + 1 + 24 + 18 + 24), and the outcome kinds are the same.
  - (P) goes from 319 to 3 and (P2) from 5 to 0.
  - Every live table row names an existing case.
  - All 0005 anchors in the file resolve.
- **C4-verify "unverifiable".** This is expected for a docs-only patch (`gate-logs/C4-verify.log`) and does not count against the fix. `gate-logs/C4-ci.log` shows the full gate passing.
- **Dangling references.** No live text cites a withdrawn case; they appear only in the *Conformance* lists (`v1.md:1199-1207`), which match the cases actually removed. No use of L2, L3, K1, F2, F3, F8, F9, `orphaned_claim` or `human_correction` remains.
- **Findings from earlier rounds.** C221 to C225 cover the stale-match refusal, the re-review after an edit, and the pre-marked line under `no_chosen_match` and `fx_confirmation`. C180 is back. G2 now needs at least one entry for a held match. The withdrawn Open questions keep placeholder numbers, so the references to the others are right when rendered.
- **Hard hold.** The `unreachable` reason for `Orphaned` = `yes` now says that an `unverified` row keeps its claim until `resolve` or a rejection, which agrees with 0005 §8.2 and §10.4.

<!-- pdca:leaf-complete -->
