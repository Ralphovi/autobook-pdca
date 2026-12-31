# Build notes: issue 293 / decline-displayed-fx-confirmation

## Read first

- **The patch needs #292 in the base.** It is written against the worktree base `bf16af6`
  (`origin/main` `57a9443` plus this wave's integrations, among them `450f0fb`, #292's
  "refuse approvals over a lost match"). `git apply --check` on a bare `57a9443` copy of
  `v1.md` **fails** at line 384. The new text also cites G4 and C229, which come from
  #292. The brief says "no prerequisite"; that does not hold for the patch as built.
  Publish it after #292 is merged, or rebase it.
- **Docs only, no test.** Nothing here runs the new rule. C230 to C234 are
  specification; #299 implements and tests them.
- One file changed: `docs/design/specs/review-file/v1.md`.

## What changed, and the 0005 sentence it follows

Line numbers are in `v1.md` after the patch. `0005` is
`docs/design/proposals/draft/0005-beancount-ledger.md` on the same base.

Main sentence followed, `0005:1309-1312`: "The user may instead decline it: `a` on the line
is then a create bound to exactly the candidates shown".

| `v1.md` | Passage | Change | 0005 |
|---|---|---|---|
| 385-402 | R1, provisional `search` match | drops "whether it should is open"; states when G3 lets the create through | 1309-1312 |
| 445-447 | R2, identical entries | adds C233 to the case list | |
| 605-617 | R3, *The match §7 offers* | replaces "Only under the offer `fx_confirmation` does it decide anything" with the three things `fx_offered` decides | 1298-1312 |
| 838-846 | decide table | C230 to C234 in the `keep`/`omitted`, `create` and `match` cells | |
| 1041-1085 | G3 | the one exception, what it does not lift, the older review | 1309-1312; 1887 (a create is checked against the claim-blind set its review showed); 1850 (step 3) |
| 1286-1314 | R4, `search` match not shown as the proposal | reason for `?` per status | 1309-1312 |
| 2040-2043 | Conformance | range `C221 to C229` becomes `C221 to C234` | |
| 2685-2689 | Cases | C230 to C234 | 1212-1220 (C231), 1313-1322 |
| 2814-2820 | Open question 12 | no longer says every such `a` refuses the file | |
| 3177-3182 | Open question 57 (new) | the code lags; names #299 | |
| base 3140-3162 | *Left open* bullet | removed | |

## Choices I made that the brief does not spell out

1. **"Every line that does" means every line of kind `m`.** A line of kind `e` holding the
   identity (say a copy whose amount changed) has `fx_offered` `false` by definition
   (R3: "`false` on every other line"). Counting it would refuse the decline because of a
   line that cannot be the match. This also matches how R4 counts lines for
   `held_match`. The text says "of kind `m`" explicitly (G3, and R1). No case covers the
   `e`-line variant.
2. **C232 cites (G3, G4)**, not only G3. The edited hand-written entry's match is also
   lost, so both refuse, as C225 records. G3's text adds "where no identical copy is
   left": with a copy, `held_match` names the copy and `a` confirms it (C225).
3. **"Books nothing twice"** (G3, C234) is the brief's wording with its own condition:
   `apply` queues the row *where the ledger no longer has* those fingerprints. If the user
   redoes the edit before `apply`, the create is booked. That is the create the older
   review approved over the entry as it showed it.
4. **Question 57 sits in its own short group after 56**, not beside 38 to 43. A `57.`
   placed straight after `50.` in one Markdown list renders as 51.
5. **C230's second row is dated 2026-10-26**, outside G's window. Inside it, §7's
   amount-independent transfer screen would also show G under that row.
6. I did not add an open-questions entry for accepting the older review. The brief asks
   for G3 to say it, and it does. It is open question 2 of the brief for sign-off.

## Not chosen

The brief's two alternatives (keep refusing until `propose` has searched; refuse the older
review as C168 does) are decided by the brief. I did not weigh them on cost. They remain
the sign-off questions 1 and 2.

## Handover to #299 (code lags the spec)

Line numbers on the worktree base (the brief's numbers are on `57a9443`).

- `src/autobook/pipeline/decide.py:303-305`: G3 without the exception (brief: 266-268).
- `src/autobook/pipeline/decide.py:711-718`: refuses every file that holds a candidate
  line, so nobody meets G3's gap today (brief: 638-646).
- Sketch of the exception: `Decision` needs one new flag, set in
  `pipeline/review_parser.py` from the review record and the row's `matched_entry`:

  ```python
  holding = [
      line for line in baseline.get("lines", [])
      if line["id"].startswith("m")
      and any(e["identity"] == row.matched_entry for e in line["entries"])
  ]
  match_offered = bool(holding) and all(line["fx_offered"] for line in holding)
  ```

  and in `decide.py`:
  `unshown = decision.held_source != "search" and not decision.typed_over and not decision.match_offered`.
  This is untested.
- `review-file` already does what the spec says on its side, by reading:
  `pipeline/review_file.py:406-409` names no line for a provisional `search` match, and
  `:340-353` then writes `?`.

## Checks run

- `engine/nox.sh gate` on the final tree: exit 0, all 8 sessions (4179 tests passed, 15
  `live_paperless` deselected; typos and docs included).
- `docs_links`: 232 relative links, 0 broken. Every `[..][ref]` in `v1.md` has a
  definition and every definition is used. The patch adds no new link target.
- Commit hooks: the patch touches one `.md` file, so no formatter applies. I ran the
  `gitleaks stdin` scan the hook uses on that file (no leaks) and checked the added lines
  for trailing space (none). I did not run `pre-commit` itself.

## Refuting my own test

There is no test (the brief: "Test file: none"), so none of the three can be answered
"yes".

- **(a) Genuine red?** By reading only. On the base, `grep -c C230 v1.md` prints 0 and the
  *Left open* bullet ends "is open. Settling it is a follow-up". After the patch the count
  is 19 and the bullet is gone. That shows the text changed, not that the rule is right.
- **(b) Production path?** No. No production code changes, and nothing exercises G3's
  exception.
- **(c) Fixture includes the fault?** No fixture is run. C232 and the third variant of
  C233 are written as the cases that must still refuse, for #299 to implement.

C4-verify is expected to report UNVERIFIABLE (exit 77). Whether the rule is right is for
the reviewer and the human, against `0005:1298-1322`.
