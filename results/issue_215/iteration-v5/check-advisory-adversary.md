# Adversarial review: issue 215, iteration 5

One refutation succeeded. It is an edge case in a paragraph this diff rewrote. The removal itself held up against every mechanical check.

## Findings

- NEEDS-HUMAN [impl] — **R4 now says "Exactly one of these holds", and that a pre-marked file "Saved unchanged … is kept and approved again". Both are false when the user has copied an Autobook-created entry with its `autobook-id` intact and changed the copy** (`docs/design/specs/review-file/v1.md:952-978`, against G2 at `:893-899`). An entry's identity is then its `autobook-id`, so two entries share one identity but have different fingerprints. 0005 treats such copies as real (`docs/design/proposals/draft/0005-beancount-ledger.md:1853`, `:3591`). Start from C136's E2 variant (`v1.md:1710`): `c5d6e7` is `approved`, with a `chosen` match on Autobook's entry A.
  - **The copy has another narration and the same amount.** The review shows two lines of kind `m`, and each stands for the recorded identity alone. *Pre-marked* then applies to both lines, and "that line" names neither. Two `m` abort (R1), and one `m` is refused by G2. The shipped code records `held_match` `null` here (`src/autobook/pipeline/review_file.py:383`, `len(holding) != 1`), which is the *Not shown* result. The spec allows that result only where **no** line stands for the entry.
  - **The copy has another amount, or lies outside the match window.** Only A's line is shown, so the row is *Pre-marked*. Saved unchanged, the file exits 5, because G2 needs the identity to resolve to exactly one entry in the whole ledger. Every other decision in the file is lost with it, although `v1.md:960-962` promises that the match is kept.
  - No case covers either variant: C209 (`v1.md:1734`) adds only a verbatim copy. BASE had the same gap in behaviour, but it claimed neither exhaustiveness nor acceptance; this diff adds both claims. A wording fix is enough: give the two-line situation an outcome (the code's `null` is available), qualify "kept and approved again" with G2's one-entry condition, and add one case. No decide-table cell needs to change.

## Attempted and not refuted

- **Red→green evidence.** `C4-verify` is unverifiable because the patch ships no test (`gate-logs/C4-verify.log:10`), and the harness checkers are not in this bundle. I therefore wrote my own expander for the decide table and ran it on BASE and on the patched file. This replaces the named scripts' output for my purposes; it is not that output.
  - (T): 32 rows cover all 3360 cells with no overlap, and every case the table cites exists.
  - (K): all cells with `rebound`, `repaired`, Orphaned `yes` or Offer `orphan` are `unreachable`. No live cell changed its outcome kind.
  - (R): exactly 103 of the 504 live cells changed, all from BASE lines 816, 852, 855, 864, 865 and 869.
  - (P) went from 319 to 3, and (P2) from 5 to 0. The 3 surviving lines are the allowed legend items (`v1.md:750-752`).
  - (A): 14 fragments, 0 unresolved.
  - `patch.diff` matches the tree at `$PDCA_TARGET`, and `C4-ci` shows the `docs` session passing, which failed in iteration 4.
- **Dangling references.** 49 cases are withdrawn and 6 added (C220 to C225). Withdrawn IDs appear only in *Conformance* (`v1.md:1225-1233`). No reference to K1, L2, L3, F2, F3, F8, F9, `4b7a10` or `human_correction` is left. The withdrawn Open questions keep numbered stubs, so the rendered numbers match the references; the missing 33 is already missing on BASE.
- **The new or rewritten cases.** I traced C14, C122, C127, C134, C136, C152, C180, C200, C205, C206 and C220 to C225 through stage 1, the decide table and G1 to G3. Each stated result follows from the rules.
- **The new `search`-match rule** (`v1.md:1018-1037`). I looked for a conflict with 0005 or with the code and found none: `may_premark` already refuses `a` where no line confirms the match (`src/autobook/pipeline/review_file.py:321-322`). Its cost, that an unchanged file withdraws an `approved` row's approval, is stated in Open question 12 (`v1.md:1812-1815`).

<!-- pdca:leaf-complete -->
