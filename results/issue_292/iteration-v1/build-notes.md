# Build notes — issue 292, changed-match-needs-reset-first

One file changed: `docs/design/specs/review-file/v1.md`, called `v1.md` below.
Line numbers are the patched file's.

## Read first

1. **One brief expectation could not be written as stated (C228, typed-over account).**
   The brief wants "C222's review with `a` and an account typed over that changes the
   searches" accepted. That review's row, `c9e2d5`, is a line of a multi-currency
   source. A search changes only when a posting goes to one of the user's own accounts,
   and a transfer touching a multi-currency account is `out_of_scope` (0005 §7,
   `0005:1212-1217`). L1 refuses that typed-over account with exit 5 (`v1.md` L1;
   architecture ch. 5 table, "an account typed over; an FX leg or two currencies").
   So C228 takes that one variant from C223's row (`6a7b8c`, single-currency, `chosen`
   match, offer `full`) and says why. `x`, `s` and `a` as shown still use C222's review.
2. **The patch is against the worktree base `550aecc` (integration of this wave), not
   bare `origin/main` `57a9443`.** It does not apply to `57a9443` unchanged: a plain
   `git apply` fails at `v1.md:1019` (G3's tail, which an integrated commit reworded),
   and `--3way` reports a conflict.
3. **A corner the rule leaves with no way out through a file.** It applies to a `pending`
   row with a `chosen` match that is lost, shown with the offer `no_create`. That offer
   has no `s`, `x` or `a`; `?` is a no-op; G4 refuses `m`. Only `propose` (or `apply`)
   moves it. The brief says #320 leaves `pending` rows with a `chosen` match unchanged
   (I did not check the code), so as built it could stay stuck. It needs a `chosen`
   match left on a `pending` row (for example through apply queuing it). Worth a note on #299.

## The brief's two sign-off questions

Both are built as the brief specs them and recorded in the new open question 56
(`v1.md:3018`):

- `decide` gives the new revision itself, and no `propose` is needed after a lost
  `chosen` match is given up. 0005 §8.2 (`0005:1520-1523`) has `apply` reset and
  `propose` search. This is the point for the human to confirm.
- `a` over a lost `chosen` match is refused (C122 accepted it before).

## Changes, and the source each follows

| `v1.md` | Change | Follows |
|---|---|---|
| 717 | R4 introduction no longer says a lost match is decided "as for any other row" | `0005:1516-1519` |
| 736 | *Order of the checks*: G1 to G4; G1 and G4 override the table | criterion 5 |
| 815-826 | Table cells: keep/omitted, create, typed over, confirm, match, skip, reject name G4 and cases. No new column | criteria 1, 2 |
| 1025-1069 | The G4 rule | `0005:1518` "Autobook cannot tell which entry the edited one is"; `0005:1520-1523` "returns it to `pending` with a new revision, and the next `propose` searches for its line again … an ordinary candidate for the user to approve"; `AGENTS.md:356-361` |
| 1109 | *Not shown as the match* | `0005:1522-1523` |
| 1210 | *A `search` match not shown as the proposal* | criterion 3 |
| 1534 | R9 *What is not current* names the new revision | criterion 9 |
| 1937 | *Conformance* ranges | criterion 9 |
| 2358 | E6's "unless a case gives a row a new revision" | criterion 9 |
| 2521, 2573 | C122 and C222 corrected | criteria 6, 7 |
| 2529, 2572, 2576 | C134, C221, C225 name G4 (no outcome changes) | criterion 10 |
| 2578-2580 | C227, C228, C229 | criterion 8 |
| 2694, 3018 | Open question 12 and new question 56 | criterion 9 |

Question 56 sits under its own short heading after 55. Appending it to the list that
ends at 32 would make Markdown render it as 33.

## Additions beyond the brief's wording

- C229 has one extra variant, `x` on the row. Without it no case shows the new revision
  for a released `search` match.
- C229 states what the later `propose` proposes (P′ as the automatic trade match), so
  the last outcome is definite rather than "where its offer allows".
- I read C227's "the same file unchanged, once with another row marked `a`" as two
  saves (as written; with `a` on `d3f1a8`), each exit 3.

## Criterion 10 — accepted cases checked for an approval over a lost match

| Case | Result |
|---|---|
| C14, C152 | `applied` rows; G4 does not reach them. Unchanged |
| C119, C125, C126, C132 | no matched entry edited or deleted. Unchanged |
| C134 | lost `search` match under `?`: accepted, no approval, match kept. Now says no new revision |
| C136 | identity still resolves (two copies; `autobook-id` on the edited entry). Not lost; G2 as before |
| C143, C168 | no edit. Unchanged |
| C180 | `unverified`. Unchanged |
| C200 | held match; every outcome is exit 5 as before (criterion 4) |
| C205, C206 | entries intact. Unchanged |
| C221 | already exit 5 (G2); G4 refuses it too where the row holds the match |
| C223, C224 | the entry deleted or replaced is not the matched one. Unchanged |
| C225 | approves nothing: saved as written accepted; `a` exit 5 (now G3, G4); `m` exit 5 (R1) |
| C226 | resolves to two entries. Not lost. Unchanged |

I also searched the case rows for "edit" and "delet". The other hits are `unverified`
rows (C13, C46-C48, C171-C199, C220), edits to the review file (C5, C60, C65, C66,
C91, C96, C129, C144, C175, C342, C345), or C122 and C222, which are corrected.

## Ruled out

- **A new column in the decide table.** Criterion 5 forbids it. It would also rewrite
  all 32 table rows for a condition that changes 7 outcomes.
- **`?` keeps the lost match until `propose`** (the stricter reading). It needs code
  that, per the brief, no bundle has (#320). Recorded in question 56.
- **Accepting `a` over a lost `chosen` match without a new revision.** It leaves
  `a`, then `m` on Q′ from the same review, possible.
- **Editing architecture ch. 5.** Its "What `decide` does not do yet" already says the
  checks that need the ledger's entries are not made. G4 is one, and #299 builds it.

## Known gap

No case shows G4 *alone* refusing a `confirm` of a different entry: in C221 G2 refuses
too. The rule text and the `confirm` cell state it. Such a case needs a row with an old
`search` review and a later `chosen` match on another entry that is then edited. #299
should test that path.

## Refuting the test

The brief names no test file (docs only), so none is shipped and C4-verify should
report UNVERIFIABLE.

- **(a) Genuine red?** Only the textual check from *Falsifiability*. On base and patched
  respectively, the old C222 sentence counts 1 and 0, the old C122 sentence 1 and 0,
  and `C227` 0 and 8. This shows the text changed, not that the rule is right.
- **(b) Production path?** Not applicable: no code changes. `decide` does not implement
  G4; it refuses files with candidate lines, and #299 builds it. Note that a create
  over a lost match on a file *without* candidate lines is not refused by G4 today.
- **(c) Fixture includes the fault?** Not executable. C122, C222, C228 and C229 each
  state the edited entry in their setup.

Whether the rule matches `0005:1516-1531` is for the reviewer and the human. To check
by hand, read the G4 block, then walk C222 → C227 → C228 → C229.

## Gate

`engine/nox.sh gate` on the worktree exited 0: fmt, lint, types, test-3.14 (4179 passed,
15 deselected, `live_paperless`), licences, typos, and docs (docs lint, link check, ADR
index). The gate ran on Python 3.14 only. No formatter covers Markdown; the added prose
is wrapped like the surrounding text.
