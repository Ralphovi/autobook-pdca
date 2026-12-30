# Build notes — issue 292, iteration 3

Docs only: one file, `docs/design/specs/review-file/v1.md`. No test file (the brief says none).
Line numbers: "base" is `550aecc`, the integration tip the worktree stands on; "now" is after the patch.
The brief's numbers are for `57a9443`, before the merges that this base carries.

## What I read

`brief.md`, and from the previous attempt only `iteration-v2/patch.diff`, which the
carry-forward names and whose line numbers its findings use. I started from that text. I did not
open the archived reviews, SUMMARY, notes or `deferred-findings.json`.

## Why this shape

G4 is a file-level rule beside G1 to G3 (now 1028). While the recorded match resolves to no entry,
any outcome that would record an approval exits 5. An outcome that books nothing stays the table's,
and gives a new revision where it clears the match or releases its claim. It overrides the table,
as G1 does, so the table keeps its columns and each changed cell names G4.

Sources:
- 0005:1516-1523 "Autobook cannot tell which entry the edited one is, and it does not try", "returns
  it to `pending` with a new revision, and the next `propose` searches for its line again".
- `AGENTS.md:356-361`, *A changed matched entry is searched again, never rebound*.

## Changed in this iteration (round 2 findings)

1. **Create** (finding at v2 `:372`, `:2596`). R1's "`decide` MUST then record a create" was
   absolute and contradicted C229. It now excepts a lost match (now 368 on). The same conflict stood
   in two places the finding did not name: R3's "`a` is recorded as usual" (now 693) and the
   *Edited* column (now 803). Both now point to G4.
2. **FX match** (v2 `:3099`). The *Left open* item said `m` is accepted after any FX edit of the matched
   entry. That holds only where the identity still resolves: an entry Autobook created, edited so that
   it "keeps its `autobook-id`" (0005 §7). For a hand-written entry the same edit loses the match, so
   G4 refuses `m` and `a`. The item says so now (now 3105 on), R1 does too, and C225 has a new
   variant: P moved into `Aktiva:Bank:Waehrungskonto`, offer `fx_confirmation`, `m` legal in stage 1,
   exit 5 by G4. What G3 should do there stays open, for #293.
3. **Skip** (v2 `:3058`). "`s` still gives it up" ignored the offer `no_create`, under which `s` and `x`
   abort. G4, R4's *A `search` match not shown as the proposal* and question 56 now say "where the
   row's offer allows it". G4 also says that it allows no mark the offer does not.
4. **Repeated `apply --from`.** Question 56 now says the exit 3 follows once `decide` *or*
   `apply --from` has recorded the file, names the exit 4 stop (0005 §10.3 step 5) and the repeat after
   a successful run, and says that one run that goes through is not affected. C227 has both variants,
   and the way out (leave the row out).

The finding text for 1 to 3 is one sentence with four line numbers. The mapping above is my reading.

C4-verify has nothing to run: exit 77 is expected, as the brief says.

## Changed passages

| Base line | Passage | Source |
|---|---|---|
| 373-390 | R1, *An automatic trade match* | 0005:1518-1523 |
| 691 | R3, *A destination typed over* | same |
| 721-722 | R4 introduction | 0005:1516-1531 |
| 733-738 | *Order of the checks* | G1's form |
| 797 | *Edited* column | C225 |
| 811-823 | decide table, the cells of criterion 9 and `no-op` | G4 |
| after 1021 | G4 | 0005:1516-1531 |
| 1060 | *Not shown as the match* | same |
| 1157 | *A `search` match not shown* | same |
| 1478 | R9, *What is not current* | 0005 §10.3 |
| 1880, 2300 | *Conformance*, E6 | - |
| 2462 (C122), 2470 (C134), 2513 (C221), 2514 (C222), 2517 (C225); after 2518 C227 to C229 | cases | criteria 3, 6, 7, 8 |
| 2632, after 2954 | questions 12 and 56 | - |
| 2983-2997 | *Left open*, FX item | 0005 §7 |

## Criterion 10: does another accepted case approve a row over a lost match?

No. Read with setup and outcome:

| Case | Result |
|---|---|
| C14, C152 | row `applied`; nothing recorded |
| C119, C125, C126, C132, C143, C168, C205, C206 | the recorded entry stands unedited, so nothing is lost |
| C134 | lost `search` match under `?`: kept, no new revision |
| C136 | the identity resolves, to two entries or to the edited one; exit 5 by G2 |
| C180 | `unverified`; the table decides |
| C200 | held match, lost; exit 5 stays |
| C221 | exit 5 by G2, and by G4 where the row holds that match |
| C223, C224 | the entry deleted or replaced is another candidate, not the row's match |
| C225 | lost `search` match: `a` and `m` exit 5, `?` accepted |
| C226 | resolves to two entries; G2 |

I also went through every other case whose text has the user edit, delete or remove an entry: C46, C96,
C172, C179, C190, C195, C196, C199, C204, C212, C220. The rows there are `unverified`, or the
edit is not to a `pending` or `approved` row's matched entry.

## Ruled out

- **New revision for a kept `search` match.** Criterion 3 forbids it: `propose` must still search.
- **`a` accepted with a new revision.** The row would be `approved` under a stale revision, so no file could
  book it.
- **A new table column.** Criterion 5 forbids it, and it would touch every row of the table.

## Refuting the evidence

- **(a) Red without the fix?** By text only. On the base `grep -c C227` prints 0, and C222 holds "With
  that `m`: accepted, a chosen match on Q', with the approval; the match on Q replaced" (1 match). After
  the patch: 9 and 0.
- **(b) Production path?** No. The specification is the deliverable; `decide` refuses such files today and #299
  builds the rule. No executable proof exists, and I did not make one up.
- **(c) Is the fault in the cases?** Yes. C222, C225 and C227 to C229 each edit or delete the matched entry.

## Checks

- `engine/nox.sh gate`: all eight sessions pass, 4179 tests passed, 15 deselected, 232 relative links with
  0 broken. An earlier run failed `types`, `test` and `licences` only because the sandbox blocked
  pypi.org; it passed once that host was allowed.
- Every link reference used in `v1.md` is defined and every 0005 anchor exists; no case ID is doubled.
- `patch.diff` touches one file and has no whitespace errors. The repo's commit hooks are secret and
  machine-local-file guards; I did not run them.

## For the human at sign-off

1. May `decide` do the reset itself, so that no `propose` is needed after a lost `chosen` match is given
   up? (brief, open question 1; `v1.md` question 56)
2. Is refusing `a` over a lost `chosen` match right? C122 accepted it before. (open question 2)
3. The rule itself can only be judged by reading it against 0005:1516-1531.
