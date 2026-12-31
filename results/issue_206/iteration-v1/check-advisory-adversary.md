# Adversarial review: issue 206 / fx-confirmation-per-candidate

**Result: attempted to refute the evidence, the wording and the scope; could not.** No finding needs a human or a rebuild. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md` in the patched target; `v1.md` is `docs/design/specs/review-file/v1.md`.

## Attempts that failed to refute

- **Red to green.** There is no test, so C4-verify exits 77, as the brief expects. I re-ran the brief's measurement: `grep -c 'only because'` on 0005 gives `0` at the base and `1` in the patched tree. That only shows the phrase exists, so I checked criterion 1 by reading `0005:1553-1568`. All three parts are there, in the required place, after the sentence that makes `m` the match decision.
- **The original defect: an ordinary candidate chosen because a two-currency one stands beside it.** `0005:1557-1563` now aborts that `m` (exit 5). This is the result `v1.md:2278` (C104) requires.
- **A single-currency candidate whose own postings the gate would hold back, beside an ordinary sibling.** `0005:1558-1560` opens the first line only, which matches `v1.md:2287` (C113).
- **A model's guess that the gate only queues.** The ground is the row's proposed postings, so `0005:1564-1568` allows `m` on any candidate line, which matches `v1.md:2281` (C107).
- **A match already chosen on a line that is no longer offered.** The "same choice seen again" clause (`0005:1562-1564`) keeps it, which matches `v1.md:2332` (C224).
- **Contradictions elsewhere.** I searched 0005 for the brief's terms, including terms split over two lines, and read the hits. I also read `docs/design/architecture/05-building-block-view.md:1368-1371` and `docs/design/architecture/06-runtime-view.md:44`. None contradicts the new rule. `build-notes.md` is withheld from this leaf, so I could not check that it lists the hits, as criterion 4 asks.
- **Scope.** `git diff --numstat` lists 0005 only (20 added, 7 removed). The hunks are inside §8.2 and §12's *Status* paragraph, and §12 refers to §8.2 without repeating the rule (`0005:3074-3076`).
- **Gates.** `gate-logs/C4-ci.log` shows every session green. I re-ran `typos` on 0005 and `docs/tools/lint_docs.py`, and both pass. I did not re-run the full `nox -s gate`. A green gate says nothing about whether the wording is right.

## Residual wording notes (no action required)

- `0005:1562-1566`: "on whichever line it stands" and "take `m` on any of their candidate lines" do not repeat the exception at `0005:1540-1542`, where `m` on a line shared by identical entries aborts. Concrete case: an identical copy joins the entry of an `approved` chosen match, and the user types `m` on the shared line. Read alone, the new clause calls that the row's approval, but `0005:1540-1542` aborts it, and *A held match* says no line can carry that row's `m`. The specific prohibition governs and stands in the same subsection, so this is not a contradiction in outcome. The brief also asks for the phrase "on whichever line it stands".
- `0005:1567-1568` gives "holds the row back" a narrower meaning than §7 does. `0005:1315-1322` says "if **either** would hold the row back", and its example of a row the gate holds back is a transfer the user booked by hand, which §8.2 now treats as the candidate's ground. The word "Here" and the reference to §7 settle which meaning applies in §8.2. Aligning §7 is outside criterion 3, which limits the hunks to §8.2 and §12.

<!-- pdca:leaf-complete -->
