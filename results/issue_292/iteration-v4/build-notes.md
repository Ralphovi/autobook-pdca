# Build notes: issue 292, attempt 4

Docs only. One file changes: `docs/design/specs/review-file/v1.md`. There is no test file, as the
brief says. "Base" lines are on `550aecc`, the commit the worktree stands on; "now" lines are after
the patch. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

I read the brief and, from `iteration-v3/`, the patch, the build notes and the three reviews. I
started from the v3 patch. I did not open `deferred-findings.json`.

## The rule

G4 (now 1038) sits beside G1 to G3. While a row's recorded match resolves to no entry, every outcome
that would record an approval exits 5. An outcome that books nothing stays as the table has it, and
gives the row a new revision where it clears the match or releases its claim. The table keeps its
nine columns; eight of its rows changed, and each outcome G4 changes names G4.

Sources: `0005:1516-1531` ("Autobook cannot tell which entry the edited one is, and it does not try";
"returns it to `pending` with a new revision, and the next `propose` searches for its line again")
and `AGENTS.md:356-361`.

## What changed since attempt 3

1. **R2 said `a` creates where G4 refuses it** (T5). All four places in R2 now say "and R4 accepts
   it" (now 443, 458, 480, 499), and its *Observable* is limited to a row without a match (506). R6
   (1449) and R10 (1698) had the same kind of wording, which no review named; they are fixed too.
   R4's introduction (725) now says that what other requirements record holds only where R4's checks
   let it stand. C228 has the reviewer's example: a copy of R on one line, `a`, exit 5.
2. **G4 promised exit 3 for every replay** (T5). It now says the file is refused whole, with exit 3
   unless another check ends it first (1073; question 56 at 3075). C227 has the reviewer's example:
   an unknown row ID above `c9e2d5`, exit 5.
3. **R1 and *Left open* called a match lost after any edit** (adversary). Both now ask whether the
   recorded identity still resolves (393, 3148). Question 12 had the same slip (2737). C225 has the
   adversary's example: one of two identical entries edited, `a` and `m` both accepted.
4. **`s` as a way around `propose`** (adversary, marked for a human). I read this as settled by
   0005, not as a new decision: a skipped row "returns as `?` on the next run, whose `match_existing`
   search then offers that entry as its match" (`0005:1285-1287`; also `:2740-2741`). So G4, R4,
   question 56 and C228 no longer let a review written right after `s` approve the row; a `propose`
   comes first. C225 shows it under `no_chosen_match`.
5. **C4 verification.** Nothing to build. Exit 77 is expected, as the brief says.

## Changed passages

| Base | Now | Passage | Follows |
|---|---|---|---|
| 373, 387, 390 | 373-396 | R1, *An automatic trade match* | `0005:1516-1523` |
| 437, 450, 473, 491, 497 | 443-508 | R2, "creates over" | G4 |
| 691 | 700 | R3, *A destination typed over* | G4 |
| 714, 721 | 724-737 | R4, introduction | `0005:1516-1531` |
| 733-738 | 748-753 | *Order of the checks* | form of G1 |
| 797 | 812 | *Edited* column | C225 |
| 811-823 | 826-838 | decide table, eight rows | criterion 5 |
| 1020 | 1035 | G3 | C225 |
| after 1021 | 1038-1110 | G4 | `0005:1516-1531`, `AGENTS.md:356-361` |
| 1060 | 1149-1153 | *Not shown as the match* | `0005:1518` |
| 1157 | 1250-1256 | *A `search` match not shown* | `0005:1520-1523`, `:1285-1287` |
| 1350, 1598 | 1449, 1698 | R6, R10 | G4 |
| 1478 | 1577-1578 | R9, *What is not current* | 0005 §10.3 |
| 1880, 2300 | 1980, 2401 | *Conformance*, E6 | - |
| 2462, 2470, 2513, 2514, 2517 | 2564, 2572, 2615, 2616, 2619 | C122, C134, C221, C222, C225 | criteria 3, 6, 7 |
| after 2518 | 2621-2623 | C227, C228, C229 | criterion 8 |
| 2632, after 2953 | 2737, 3061 on | questions 12 and 56 | criterion 9 |
| 2982-2997 | 3131-3153 | *Left open*, FX confirmation | `0005` §7 |

C228 tests the typed-over account on `6a7b8c`, not on C222's review as the brief has it. On `c9e2d5`,
a line of a multi-currency source, an account that adds a search is `out_of_scope` and aborts the
parse (`0005:1269-1271`).

## Criterion 10: does another accepted case approve a row over a lost match?

No.

| Case | Result |
|---|---|
| C14, C152 | the row is `applied`; nothing is recorded |
| C119, C125, C126, C132, C143, C168, C205, C206 | the recorded entry is unedited, so no match is lost |
| C134 | lost `search` match under `?`: kept, no new revision, no approval |
| C136 | the identity resolves, to two entries or to the edited one: exit 5 by G2 |
| C180 | `unverified`: the table refuses or records nothing |
| C200 | lost held match: exit 5, unchanged |
| C221 | exit 5 by G2, and by G4 where the row holds that match |
| C223, C224 | the entry deleted or replaced is another candidate, not the match |
| C225 | lost `search` match: `a` and `m` exit 5. The accepted `a` and `m` follow a new search, or a copy keeps the identity |
| C226 | the identity resolves to two entries: exit 5 by G2 |

I also read every other case in which the user changes the ledger. In C32, C34, C124, C127, C129,
C150, C204 and C209 an entry or a copy is added or removed, and the recorded identity still
resolves. C142 closes an account. C13, C46, C172, C179, C190, C192, C195, C196, C199, C210 to C212
and C220 concern `unverified` rows.

## Ruled out

- **A "lost" column in the table.** 32 rows would change instead of 8, and criterion 5 forbids it.
- **Only the general sentence in R4, with R2 left alone.** It would save 5 edits in R2, but R2 would
  still read as an instruction to create, which is what the review found.
- **A new revision for a kept `search` match.** Criterion 3 forbids it, and it would gain nothing: G4
  goes on refusing while the row holds that match, and the `propose` that searches again gives a new
  revision anyway (C229).
- **Accepting `a` with a new revision.** The row would be `approved` under a stale review, so no file
  could book it.

## Refuting the evidence

- **(a) Red without the fix?** Only as text; there is no executable test. On the base, "accepted, a
  chosen match on Q', with the approval; the match on Q replaced" (C222) and "a chosen match on R,
  with the approval, the match on Q replaced" (C122) each occur once and `C227` never. After the
  patch the two sentences are gone and C227 is there.
- **(b) Production path?** **No.** The specification is what this change delivers. `decide` does not
  implement G4 yet; #299 does that. I did not write a stand-in. This stays open for the human.
- **(c) Is the fault in the cases?** Yes. C122, C222, C225 and C227 to C229 each edit or delete the
  matched entry.

## Checks

- `engine/nox.sh gate` on the final text: all eight sessions pass, with 4179 tests passed and
  15 deselected, spelling clean, and 232 relative links with 0 broken.
- My own script: every table keeps its column count, no case ID is doubled or missing, every link
  reference is defined and used, and all 23 relative ones reach an existing file and heading.
- `patch.diff` applies to the base, touches one file and has no whitespace errors. The commit hooks
  are a secret scan and a file-name guard. I ran the scan (`gitleaks stdin`) on the changed file by
  hand, with no finding. I did not run the hook itself, since nothing is committed.

## For the human at sign-off

1. **May `decide` do the reset itself?** After a lost `chosen` match is given up with `?`, no
   `propose` is needed; the next review stands in for its search (brief, open question 1; question
   56). The price is that every file of the old review that lists the row is refused whole.
2. **Is refusing `a` over a lost `chosen` match right?** C122 accepted it before (brief, open
   question 2).
3. **The rule can only be judged by reading it** against `0005:1516-1531`.
4. **One gap outside this file.** If `apply` left a `pending` row with a lost `chosen` match under
   the offer `no_create`, no file could give the match up, and `propose` as built passes over such a
   row (`src/autobook/staging.py:890-900`). `AGENTS.md:356-361` says the claim goes, so the state
   should not arise, but 0005 does not say it. #299 or an amendment of 0005 should settle it.
5. **`s` relies on a step not built on this base.** 0005 has the next run return a skipped row. Here
   only `decide` sets an existing row back to `pending` (`src/autobook/pipeline/decide.py:425`,
   `:443`, `:446`); `propose` does not.
6. **Stale text elsewhere, not changed (out of scope).** `.oss-scanner/threat_model.md:1058-1059` and
   `:1212-1214` still describe an "orphaned claim" for an edited matched entry, a state 0005 no
   longer has.
