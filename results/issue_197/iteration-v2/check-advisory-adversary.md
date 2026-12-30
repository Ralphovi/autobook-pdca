# Adversarial review: issue 197 / review-file-spec-stable (round 2)

`patch.diff` is **0 bytes**, so there is no fix to break. I attacked two things instead: whether the green gate rows prove anything, and whether an empty patch is justified. The rows prove nothing about this issue. I tried to show that Do should have delivered, and could not: at least three of the brief's own stop conditions hold on the target. Do not rebuild before the decisions below are made; I tagged nothing `[impl]`, because no iteration on this brief can fix them.

All `path:line` are at `$PDCA_TARGET`, HEAD `b78e296`. `v1.md` is `docs/design/specs/review-file/v1.md`. I read the evidence and the source; I did not re-run the gate.

## The evidence

- NEEDS-HUMAN [human] — **No success criterion is met, and the green rows must not be read as progress.** The file is still red on the brief's own falsifiers: `status: draft` and `stability: unstable` (`docs/design/specs/review-file/v1.md:4`, `:6`), the DRAFT banner (`:14`), and the "to confirm" lists (`:2930`, `:3133`, `:3229`, `:3259`, `:3307`, `:3407`). `C4-ci` passed on the unchanged base. `C4-testenv-collect` and `T2-threat-model` passed with "no patch.diff, nothing to check". `T4-contribution` exits 0 with no output, so it gives no evidence either. Accepting this bundle would close #197 with nothing done.
- NEEDS-HUMAN [human] — **The finding that triggered this round could not be fixed by a builder.** Round 1 was sent back because `C4-verify` exited 77. The brief says that exit is expected for a docs-only change, so a correct, complete patch would get it too. This time the reason is "bundle has no patch.diff" (`gate-logs/C4-verify.log`). Another automatic round would end the same way, because the blockers are in the target text (`docs/design/specs/review-file/v1.md:3246`) and in open rulings.

## Is the empty patch justified? Yes, on these grounds

- NEEDS-HUMAN [human] — **Stop condition of criterion 1 (questions 35, 36, 52) holds: rule L4 has not been revised.** The sentence that must be gone, "and L4 is revised with it", is still there (`docs/design/specs/review-file/v1.md:3246`). L4 still refuses `u` on every line once the own entry cannot be located (`:901-911`), and C195 and C196 still follow that (`:2828-2829`). The recovery specification says that this L4 predates it, refuses `u` on entries its R6 rules out, and "is to be revised" (`docs/design/specs/recovery/v1.md:2068-2070`). #309 (`891f22f`) is not that revision: it changed R5 and says the refusal of `u` stays as before. The issue asked for in *Open questions*, 1 has to be filed and added to `Depends on`. The G1 half of the check is satisfied: that sentence is gone.
- NEEDS-HUMAN [human] — **The same recovery note asks for a second rule change that the brief does not mention.** `v1.md` must also say that an `unverified` create is shown with its booked destination, and that this is R4's "stored destination" (`docs/design/specs/recovery/v1.md:2070-2074`). `v1.md` uses "stored destination" once (`docs/design/specs/review-file/v1.md:818`) and never says so. Concrete case: such a row, reviewed with another account shown, does not pass even though the user changed nothing. Freezing now would fix that gap in v1. It belongs in the L4 follow-up issue.
- NEEDS-HUMAN [human] — **Stop condition of criterion 3 holds: second-class questions have no ruling.** Still "not decided" are 38, 39 and 40 (`docs/design/specs/review-file/v1.md:3168-3188`), the document hint, 44 to 49, which "must be answered before D3" (`:3163`), and the order of `decide`'s checks (`:3461-3477`). By the text's own account, 39 and 40 let `review-file` write a file that the parser refuses unchanged.

## What the brief does not cover, so a rebuild on it would still go wrong

- NEEDS-HUMAN [human] — **Question 61 is new, undecided, and depends on an undeclared prerequisite.** It asks how the review file holds the bar on creating a line that `resolve --reject` rejected. As the rules stand, an `a` creates that line in C247's state, against 0005 §11.2 (`docs/design/specs/review-file/v1.md:3423-3446`). The text says #38 "has to settle this first" (`:3444-3446`), but #38 is not in `Depends on`, and the brief's question table has no row for 61. This is a double-booking path. It strengthens the case for keeping v1 a draft until #38 (*Open questions*, 2).
- NEEDS-HUMAN [human] — **Question 57 leaves double-booking gaps open "for a follow-up before #299", and #299 is already in the base.** Three gaps are listed, and the list is "not complete" (`docs/design/specs/review-file/v1.md:3332-3340`). In the first, C238's older review is saved after the confirm with `a` and a typed-over account, and `apply` can book the line beside the entry (`:3342-3352`). A test records that G3 does not reach a typed-over account (`tests/test_review_candidates.py:1584`). Closing the gaps is a rule change, so this slice may not do it; confirming the choice as it is would freeze them. The brief lists questions only up to 55, so 56 to 60 need the same sorting.

## Unwarranted if anyone claims it

- The target text is not ready to be confirmed "as built" either: #299 landed and `v1.md` was not updated. Question 58 says `decide` has G3 without its exception, refuses every file with a candidate line, and that the renderer does not write the offered-match comment (`docs/design/specs/review-file/v1.md:3377-3383`). The code has the exception (`src/autobook/pipeline/decide.py:311-333`, used at `:495`) and the comment (`src/autobook/pipeline/review_file.py:124`). This is work for the freeze itself under criterion 4, not a reason to rebuild now.

## Attempted and not refuted

- That Do stopped without cause: could not. The L4 check alone requires the stop, and the brief gives no permission for a partial freeze ("In one change").
- That a prerequisite named in `Depends on` is missing from the base: could not. An integration commit for each of the ten is in the history of `b78e296`.

<!-- pdca:leaf-complete -->
