# Build notes — issue 292, changed-match-needs-reset-first (iteration 2)

One file changed: `docs/design/specs/review-file/v1.md` (`v1.md` below). Line numbers
are the patched file's. The patch starts from iteration 1's, whose core rule the
reviewers did not refute, and fixes the four [impl] findings. It is made against the
worktree base `550aecc`, not bare `origin/main` `57a9443`; `v1.md` differs between them.

## Read first

1. **One brief expectation could not be written as stated (C228, typed-over account).**
   `c9e2d5` is a line of a multi-currency source. An account typed over there that adds
   a search makes a transfer touching such an account, which is `out_of_scope`
   (`0005:1212-1217`), so L1 refuses the file. C228 takes that one variant from C223's
   row `6a7b8c` and says why. The other variants use C222's review, as asked.
2. **An `x` over a lost match can no longer be undone from the same review.** This follows
   from criterion 2. C119 allows it where the match still resolves. Question 56 now
   states it as a cost; whether it is wanted is yours to decide.
3. **0005 does not say whether `apply` clears a `chosen` match when it returns the row to
   `pending`** (`0005:1520-1523`). If it does not, `propose` as built never searches that
   row again: `open_proposals` leaves out `pending` rows with a `chosen` match
   (`src/autobook/staging.py:892-900`), against 0005's "the next `propose` searches for
   its line again". A row under the offer `no_create` (no `s`, `x` or `a`) would then be
   stuck. The writer step or #299 has to settle this; it needs code, so it is out of
   scope here.

## The carry-forward findings

| Finding | What changed |
|---|---|
| After `x`, the text promised a later review could approve | G4 (`v1.md:1025`), R4's *A `search` match not shown* (`:1205`) and question 56 (`:3036`): after `reject` the row stays `rejected` and is shown, if at all, for its evidence alone. C228 adds that later review: `m` exits 5 (R5). G4 names the one way back, a later `propose` (`0005:2855-2858`) |
| No case tested G4 alone on a create over a lost `search` match | C229: C7's file saved after the edit (`held_match` is `search`, so G3 does not apply), and again with the clearing account closed, where L1 alone would only queue. C225: the account typed over to `Ausgaben:Haushalt` (no search changes, G3 exempt): exit 5; to `Aktiva:Bank:Tagesgeld` (searches change): accepted, match kept, no new revision |
| Unsupported way out for a `pending` row with a lost `chosen` match | G4's *A match kept* (`:1062`): no outcome of the decide table brings a row there; if staging holds one, `skip` or a typed-over account is the way out, not `propose`. New C228 variant shows it |
| Question 56 overstated the whole-file exit 3 | G4 and question 56: exit 3 only while the file lists the row. C227 adds the file without `c9e2d5`: accepted, `d3f1a8` decided (R9) |
| C4: no executable reproduction | Not fixable here, see *Refuting the test* |

I also closed iteration 1's own known gap: C228 now has a `confirm` of an entry that
still resolves (P) over a lost `chosen` match on another (S). G2 would accept it, so only
G4 refuses it. And C228's `s` variant now shows that the later review can approve.

## The brief's two sign-off questions

Both are built as the brief specs them and recorded in question 56:
`decide` gives the new revision itself and no `propose` is needed after a lost `chosen`
match is given up (0005 has `apply` reset and `propose` search); and `a` over a lost
`chosen` match is refused.

## Changes, and the source each follows

| `v1.md` | Change | Follows |
|---|---|---|
| 717 | R4 introduction no longer treats a lost match "as for any other row" | `0005:1516-1519` |
| 727 | *Order of the checks*: G1 to G4; G1 and G4 override the table | criterion 5 |
| 814-826 | Decide table: seven outcomes name G4, case lists updated; no new column | criteria 1, 2, 5 |
| 1025 | G4 | `0005:1518` "Autobook cannot tell which entry the edited one is"; `0005:1520-1523`; `AGENTS.md:356-361` |
| 1116, 1205 | *Not shown as the match*; *A `search` match not shown* | `0005:1522-1523`; criterion 3 |
| 1551 | R9, *What is not current* | criterion 9 |
| 1953, 2375 | *Conformance* ranges; E6's "unless a case gives a row a new revision" | criterion 9 |
| 2537, 2589 | C122, C222 corrected | criteria 6, 7 |
| 2545, 2588, 2592 | C134 and C221 name G4, same outcomes; C225 gains two variants | criteria 3, 10 |
| 2594-2596 | C227, C228, C229 | criterion 8 |
| 2710, 3036 | Open question 12; new question 56 | criterion 9 |
| 3114 | Link reference for 0005 §11.2 | used in G4 |

## Criterion 10 — accepted cases checked for an approval over a lost match

| Case | Result |
|---|---|
| C14, C152 | `applied` rows; G4 does not reach them. Unchanged |
| C119, C125, C126, C132 | no matched entry edited or deleted. Unchanged |
| C134 | lost `search` match under `?`: accepted, no approval, match kept |
| C136 | the identity still resolves. Not lost; G2 as before |
| C143, C168 | no edit. Unchanged |
| C180 | `unverified`. Unchanged |
| C200 | held match: exit 5 as before (criterion 4) |
| C205, C206 | entries intact. Unchanged |
| C221 | already exit 5 (G2); G4 refuses too where the row holds the match |
| C223, C224 | the entry deleted or replaced is not the matched one. Unchanged |
| C225 | approves nothing |
| C226 | resolves to two entries. Not lost. Unchanged |

## Ruled out

- **A new column in the decide table.** Criterion 5 forbids it, and it would rewrite all
  32 table rows for a condition that changes 7.
- **Clearing a lost `chosen` match of a `pending` row under `?`.** It would turn that
  no-op into a withdrawal for a state `decide` never creates, and `s` already works.
- **`?` keeps the match until `propose`** (the stricter reading). No bundle has the code.
- **Editing architecture ch. 5.** It describes what is built, and G4 is not built.

## Refuting the test

The brief names no test file (docs only), so none is shipped, and C4-verify should report
UNVERIFIABLE (exit 77), as the brief expects. `decide` refuses every file with a decision
on a candidate line today, so no test could drive G4; #299 builds it. A test that greps
the specification would only look like evidence.

- **(a) Genuine red?** Textual only, **not** behavioural. Base and patched counts: the
  old C222 sentence 1 and 0, the old C122 sentence 1 and 0, lines with `C227` 0 and 9.
- **(b) Production path?** No: there is no production code for this rule yet.
- **(c) Fixture includes the fault?** Nothing executable. C122, C222, C225, C228 and C229
  each state the edit in their setup; C227 starts from C222's.

So (b) and (c) stay unproven, and a human has to judge the rule. To check by hand: read G4
beside `0005:1516-1531`, then walk C222, C227, C228, C229 and C225.

## Gate

`./engine/nox.sh gate` exited 0 on the final text: fmt, lint, types, test-3.14 (4179
passed, 15 `live_paperless` deselected), licences, typos, docs (232 relative links, 0
broken). A first run failed only because the sandbox blocked PyPI; the second had it
allowed. Every link reference used in `v1.md` is defined, and none is unused. No formatter
covers Markdown. `gitleaks`, the target's commit hook, was run on the changed file.
