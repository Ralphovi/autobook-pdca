# Adversarial review: issue 215, iteration 6

I tried to refute the evidence, the three sign-off edits and the removal itself. I found no defect the builder needs to iterate on. Two points need a human decision. All `v1.md` lines are `docs/design/specs/review-file/v1.md` in the patched target.

## Needs a decision

- NEEDS-HUMAN [human] — **The spec still fixes a minimum hard-hold footprint, although it says it does not.** `v1.md:868-870` says the footprint belongs to the recovery specification, "so this specification does not fix it". `v1.md:880-882` then has G1 count an entry that can no longer be located as holding "at least every `unverified` row" of the accounts it posted to. C220's second-row case (`v1.md:1763`) makes that a required exit 5. Proposal 0005 leaves these footprints to the recovery specification (`docs/design/proposals/draft/0005-beancount-ledger.md:2367-2375`). Concrete case: X is edited, `5e7a9c` is in the batch, and `x` is saved on `1c3e5a`. A recovery specification with a narrower footprint would allow the rejection, but v1 requires the file to be refused. The sign-off edit is met as worded: rejecting the lone row is no longer required. The two-row exit 5 is carried over from BASE's C184. Decide whether that fail-closed minimum may stay, or whether the second-row case should be non-normative too.
- NEEDS-HUMAN [human] — **Follow-ups that the spec text or the brief relies on have no issue number in the spec.** The new FX open question ends "Settling it is a follow-up" (`v1.md:2084`) and cites no issue, while the repo rubric settles a deferral with "tracked in #N". Until that issue exists, v1 knowingly refuses a whole file on an `a` that 0005 allows (`0005:1309-1312`). Before publish, file it, and file the issue for #215's second comment or use `Refs #215`. The code follow-up should also cover `docs/design/architecture/05-building-block-view.md:1445`, which cites "the specification's `(orphaned match)`", and the citations of withdrawn C207 at `src/autobook/pipeline/decide.py:514` and `tests/test_decide.py:1281`. All three are outside this patch's one-file scope.

## Observation, no action asked

- **The out-of-window copy trap that edit 1 documents for `chosen` matches also exists for `search` matches, and the spec does not say so** (`v1.md:355-359`, `v1.md:900-904`; compare `v1.md:974-979`). Example: the second side of a transfer holds a `search` match on an entry Autobook created. The user copies that entry with its `autobook-id` and moves the copy's date outside the match window. One line still shows the identity, so `held_match` is `search`, and a pre-marked `a` decodes as `confirm`. G2 then finds two entries and the unchanged file exits 5. BASE behaves the same way, and refusing is the safe result, so this is a documentation gap and not a regression.

## Attempted and could not refute

- **Red to green.** The four named harness checkers are not in this bundle, so I did not run them. I wrote an independent parser for the decide table and ran it on BASE and on the patched file:
  - (P) gives 319 on BASE and 3 patched. (P2) gives 5 and 0.
  - Both tables cover all 3360 cells with no overlap. Every live row names at least one existing case.
  - Every cell with `rebound`, `repaired`, Orphaned `yes` or Offer `orphan` is `unreachable`.
  - Exactly 103 of the 504 live cells changed Outcome text: 24, 12, 1, 24, 18 and 24, from BASE lines 816, 852, 855, 864, 865 and 869. None changed its outcome kind.
  - All 14 fragments linked into 0005 resolve, and no link label is undefined or unused.
- **`C4-verify` is unverifiable** because the patch ships no test (`gate-logs/C4-verify.log`). That is expected for a docs-only change and is not evidence against it. `C4-ci` passed, but it only checks links, spelling and formatting here, so it says nothing about whether the rules are right.
- **Sign-off edit 1 (R4).** I looked for a state outside *Pre-marked*, *Held* and *Not shown*, or in two of them (`v1.md:962-1006`), and found none: an identical copy, a changed copy in or out of the window, both kinds of copy together, an entry of another identity sharing the line, and an entry edited out of the predicate. The rule matches `_held_match` (`src/autobook/pipeline/review_file.py:365`), and C226 (`v1.md:1769`) follows from G2 in both variants.
- **Sign-off edit 3 (FX and G3).** The open question (`v1.md:2069-2084`) describes what the rules do today, for a hand-written entry as well as one Autobook created. No live cell changed.
- **Lost coverage.** For the 49 withdrawn cases I looked for live behaviour left without a case. The live parts are covered by C221 to C226, C180 and C220. The withdrawn IDs listed in *Conformance* (`v1.md:1253` onwards) match the IDs actually removed.

<!-- pdca:leaf-complete -->
