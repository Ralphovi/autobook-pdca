# Build notes: issue 293 / decline-displayed-fx-confirmation (iteration 3)

## Read first

- **New for sign-off: v1 accepts one double booking.** An older review can replace a later
  confirm with a create that `apply` books beside the entry, where the offer came from an
  `open` directive the user has since changed back (C238). The brief says an older review
  "books nothing twice"; that is not true for this cause. See *Sign-off questions*, 1.
- **The patch needs #292 in the base.** It is written against the worktree base `bf16af6`
  (`origin/main` `57a9443` plus this wave's integrations). `git apply --check` on the `v1.md`
  of `57a9443` **fails** at line 384, and the text cites G4 and C229, which come from #292.
  Publish it after #292 is merged, or rebase it.
- **Docs only, no test.** Nothing runs the new rule. C230 to C238 are specification for #299.
- One file changed: `docs/design/specs/review-file/v1.md`.

## What this iteration changes

I started from `iteration-v2/patch.diff`, since neither the exception nor C230 to C236 were
refuted. Line numbers are in `v1.md` after the patch.

| Finding | Fix |
|---|---|
| No positive case with the recorded identity offered beside another, plain candidate | New C237 (2714): C230's G, offered, beside a hand-written EUR-only K, not offered. `a` is accepted, from `pending` and `approved`. G3 says that a line holding only other identities does not count (1060-1074). |
| "Nothing is booked twice" missed a third cause, the `open` directive of an account that is not an imported source | G3 now goes cause by cause (1082-1107) and claims it for an edit of the entry only. New C238 (2715) and open question 57 (3205). Question 58, on the code that lags, no longer suggests that #46 closes every gap. |
| C4: is specification evidence enough? | Not a build item. Still open for the human. |

I checked the third cause before writing it down:

- `0005:1221-1232` holds such a posting back ("destination currency unknown"), as do
  `src/autobook/pipeline/fx_gate.py:110` and `tests/test_fx_gate.py` (`LOOSE`, id `unknown`).
- `0005:1645-1650` does not list `open` directives in the version tuple, and `0005:1273-1276`
  names a changed `open` as something that happens "under a still-valid tuple".
- The closing balance does not prevent the booking. For a hand-written entry, step 7 reports
  its posting as unevidenced and defers the assertion (`0005:2139-2153`), so the statement
  stays open. An entry Autobook created from another account's line is exempt from that
  report. Question 57 says both.

The brief's plan-review note says such an `open` "only queues", so it does not hold the
postings back. For a match candidate, queueing is holding back; the code agrees.

## All changed passages, and the 0005 sentence they follow

Main sentence: `0005:1309-1312`, "The user may instead decline it: `a` on the line is then a
create bound to exactly the candidates shown".

| `v1.md` | Passage | 0005 |
|---|---|---|
| 387-397 | R1, provisional `search` match | 1309-1312 |
| 446-448 | R2, identical entries: C233 in the case list | |
| 601-618 | R3, *The match §7 offers*: the three things `fx_offered` decides | 1298-1312 |
| 839-841, 847 | decide table: case lists of `keep`/`omitted`, `create`, `match` | |
| 1036-1107 | G3 and its exception | 1309-1312; 1885-1888 (claim-blind set); 1645-1650, 1763-1772 (version tuple); 1221-1232 (`open`) |
| 1305-1341 | R4, `search` match not shown as the proposal: the reason per status | 1309-1312 |
| 2062-2065 | Conformance ranges | |
| 2707-2715 | C230 to C238 | 1212-1232 (C231, C238), 1298-1322 |
| 2803 on | Open question 12 | |
| 3203-3224 | Open questions 57 (older review) and 58 (the code lags; names #299 and #46) | |
| base 3140 on | *Left open* bullet, removed | |

C127, C129, C168 and C225 are byte-identical to the base (checked by script).

## Choices the brief does not spell out

1. "Every line that does" means every line **of kind `m`**. A line of kind `e` always has
   `fx_offered` `false` (R3), so counting it would refuse a decline over a line that cannot
   be the match.
2. C232 cites (G3, G4): an edited hand-written entry's match is also lost. C235 is the case
   where only G3 refuses.
3. In C237, K is in `shown.exact` only: §7's transfer screen finds entries Autobook created
   from another account's line (`0005:1383-1387`), and K is hand-written.
4. C238 keeps the outcome "accepted" instead of adding a refusal. Criterion 2 asks for that,
   and for nothing but the review record and the row's state to decide the exception.

## Sign-off questions

1. **Accept C238's double booking?** This is the brief's question 2 with a cost the brief did
   not have. It takes four steps: a review while the `open` names several currencies or none;
   the `open` changed back; a confirm from a new review; then `a` saved on the old review,
   over a line that shows the entry. C126 already accepts the same kind of replacement. The
   alternative is that G3 refuses where the row was decided after that review was written. It
   closes this for every cause, but C234 would then exit 5, against criterion 2, and `decide`
   would have to compare reviews, which no rule of R4 does today.
2. **Order #299 after #46?** Until the version gate exists, C236 ends as C238 does. Question
   58 in `v1.md` says so.
3. The brief's question 1 (keep refusing until a `propose` has searched) is unchanged. The
   brief decides it; I did not weigh its cost.

## Handover to #299 (line numbers on `bf16af6`)

- `src/autobook/pipeline/decide.py:303-305`: G3 without the exception (brief: 266-268).
- `src/autobook/pipeline/decide.py:711-718`: refuses every file with a decision on a
  candidate line, so nobody meets the gap today (brief: 638-646).
- `src/autobook/pipeline/review_file.py:340-350` and `:406-409` already write `?` and
  `held_match` `null` for such a row, by reading.
- Sketch, untested: from the review record's lines of kind `m`,
  `holding = [line for line in m_lines if any(e["identity"] == row.matched_entry for e in line["entries"])]`,
  then `bool(holding) and all(line["fx_offered"] for line in holding)`. C235 tests the
  `bool(holding)`; C237 tests that only `holding` is judged, not every line.

## Checks run

- `engine/nox.sh gate` on the final tree: exit 0, all 8 sessions, 4179 passed, 15
  `live_paperless` deselected.
- `docs_links`: 232 relative links, 0 broken. Every link reference in `v1.md` is defined and
  every definition is used; no case ID is used twice.
- Commit hooks: no formatter applies to `.md`. `gitleaks stdin` on the file finds no leaks
  and `git diff --check` is clean. I did not run `pre-commit` itself.
- Scratch files went to the sandbox's `$TMPDIR`, not to the worktree.

## Refuting my own test

There is no test (the brief: "Test file: none"), so none of the three can be answered "yes".

- **(a) Genuine red?** By text only. The base has no `C230` and still has the *Left open*
  bullet (line 3140); after the patch the cases are there and the bullet is gone. That shows
  the text changed, not that the rule is right.
- **(b) Production path?** No. No production code changes, and nothing exercises the
  exception.
- **(c) Fixture includes the fault?** No fixture is run. C232, C235, C236 and the third part
  of C233 are written as the cases that must still refuse.

C4-verify is expected to report UNVERIFIABLE (exit 77). Whether the rule is right is for the
reviewer and the human, against `0005:1298-1322`.
