# Build notes: issue 292, attempt 5

Docs only: `patch.diff` changes `docs/design/specs/review-file/v1.md` and nothing else (215 lines added, 49 removed, against `550aecc`). The brief names no test file, so none ships, and C4-verify will report UNVERIFIABLE (exit 77).

Line numbers are in `v1.md` unless a file is named: "base" is `550aecc`, "now" is with the patch. `0005` is `docs/design/proposals/draft/0005-beancount-ledger.md`. A row's match is **lost** where the row is `pending` or `approved` and the identity it recorded resolves to no entry in the ledger. That is the subject of the new rule, G4.

## What this attempt changed

I kept the v4 patch and fixed the defect the sign-off named. `s` on a `pending` row with a lost `chosen` match left the match on the row. After the next `propose` the row would have come back with it, and every approval would still have been refused.

1. **`skip` cell** (now 835): where the match is lost, `s` clears a `chosen` match on a `pending` row too.
2. **G4** (now 1069-1071 and 1096-1102): says the same. `skip` gives a new revision over every lost match, also where the claim was gone already.
3. **C228, `pending` variant** (now 2626): `s` gives "the match cleared and its claim released". After it, the same review with `m` on Q', before any `propose`, exits 3. The case says both hold where the claim was already gone.
4. **Question 56** (now 3100-3111): brought in line. It also says that clearing the match on a `pending` row is v1's own choice, because `0005:1797-1804` speaks only of `approved` rows.

I went beyond these four points in two places:

- **`x` had the same contradiction as `s`.** The `reject` cell gave a new revision over every lost match, but G4's sentence gave one only where the match was cleared or a claim released. By that sentence, where the claim was gone already, the old review could still approve the rejected row with `m` on Q'. G4 now covers both marks, and C228 tests `x` as well.
- **The first sentence of *A match kept*** (now 1087-1089) now asks only whether the lost match stays on a `pending` row. In v4 it asked for the claim as well, which left out a row whose claim is gone.

What each mark does over a lost match, as the table's cells (now 826-838) and G4 have it. Bold is new in this attempt:

| The row holds | `s` | `x` | `?`, or the row left out | `a`, with an account that changes the searches |
|---|---|---|---|---|
| `approved`, `chosen` | match cleared, new revision | claim released, new revision | match cleared, new revision | match cleared, new revision |
| `pending`, `chosen` | **match cleared**, new revision | claim released, new revision | match kept, no new revision | match cleared, new revision |
| either status, `search` | claim released, new revision | claim released, new revision | match kept, no new revision | match kept, no new revision |

Every other `a`, and `m` on any line, exits 5 in all three rows.

## For you at sign-off

1. **May `decide` do the reset itself?** (Brief, open question 1; question 56 in the spec.) `0005:1520-1523` has `apply` return the row to `pending`, and the next `propose` search again. With this patch a file can give up a lost `chosen` match, and the next review stands in for that search. The price: the old review is then refused whole (exit 3) for as long as it lists that row, also for its other rows (C227).
2. **Should `a` over a lost `chosen` match exit 5?** (Brief, open question 2.) C122 accepted it before. If it stayed accepted without a new revision, the same review could afterwards be saved with `m` on the edited entry.
3. **One dead end remains, and the spec says so.** Under the offer `no_create`, a `pending` row with a lost `chosen` match has no way out through a file, because R6 allows neither `a`, `s` nor `x` there. It waits for the next `propose`, and today's `propose` passes over such rows (`src/autobook/staging.py:890-900`). No outcome of the decide table creates this state. An `apply` that returns the row to `pending` without clearing the match would; 0005 does not say whether it clears it.
4. **For #299, which builds the rule:**
   - `src/autobook/pipeline/decide.py:477` clears a `chosen` match under `s` only where the row is `approved`. G4 needs it on a `pending` row too, where the match is lost.
   - The way out through `s` needs a `propose` that returns a skipped row as `?` (`0005:1285-1287`, `:2740-2741`). That is not built: only `decide` sets a row back to `pending` today.
5. **Seen on the way, out of scope, not changed:** `.oss-scanner/threat_model.md:1058-1059` and `:1212-1214` still say that an edited matched entry leaves an "orphaned claim" that holds up its source account. `AGENTS.md:356-361` has the claim go and the row searched again.

## Every change, and what it follows

| Base | Now | Passage | Criterion; source |
|---|---|---|---|
| 373, 385, 390 | 373-375, 387-388, 393-396 | R1, *An automatic trade match* | 9; `0005:1516-1523` |
| 437, 450-451, 473, 491, 497-499 | 443-444, 457-458, 480-481, 499-500, 506-508 | R2, what `a` creates over | 9; G4 |
| 691 | 700-701 | R3, *A destination typed over* | 1, 9; G4 |
| 714-715, 721-722 | 724-727, 733-737 | R4, introduction | 9; `0005:1516-1531` |
| 733, 736-738 | 748, 751-753 | R4, *Order of the checks* | 5, 9; the form of G1 |
| 797 | 812 | R4, the *Edited* column | 9; C225 |
| 811-813, 815, 817, 819-820, 823 | 826-828, 830, 832, 834-835, 838 | the decide table, eight rows | 1, 2, 5; G4 |
| 1020 | 1035-1036 | G3 | 1; C225 |
| after 1021 | 1038-1114 | **G4**, new | 1 to 5; `0005:1516-1531`, `AGENTS.md:356-361` |
| 1060 | 1153-1157 | R4, *Not shown as the match* | 9; `0005:1518` |
| 1157 | 1254-1260 | R4, *A `search` match not shown* | 3, 9; `0005:1520-1523`, `:1285-1287` |
| 1350-1351, 1598-1599 | 1453-1454, 1702-1703 | R6 and R10, what `a` does | 9; G4 |
| 1478 | 1581-1582 | R9, *What is not current* | 2, 9; `0005:1520-1523` |
| 1880-1881, 2300 | 1984-1986, 2405-2406 | *Conformance* and E6, case lists | 9 |
| 2462, 2470, 2513-2514, 2517 | 2568, 2576, 2619-2620, 2623 | C122, C134, C221, C222, C225 | 3, 6, 7 |
| after 2518 | 2625-2627 | **C227, C228, C229**, new | 8 |
| 2632, after 2954 | 2741-2742, 3065-3112 | questions 12 and 56 | 9; brief, open questions 1 and 2 |
| 2983, 2986, 2997 | 3141-3142, 3145-3146, 3157-3162 | *Left open*, `a` on an FX confirmation | 9; G4 |
| after 3008 | 3174 | link reference for 0005 §11.2 | 11; `0005:2855-2857` |

## Criterion 10: no other accepted case approves a row over a lost match

| Cases | Result |
|---|---|
| C14, C152 | the rows are `applied`: nothing is recorded, or exit 5 |
| C119, C125, C126, C132, C143, C168, C205, C206 | no matched entry is edited or deleted, so no match is lost |
| C134 | the lost `search` match is kept under `?`: no approval, no new revision |
| C136 | the identity still resolves, to two entries or to the edited one: exit 5 by G2 |
| C180 | the row is `unverified`: refused, or nothing is recorded |
| C200 | a lost held match: exit 5, unchanged |
| C221 | exit 5 by G2, and by G4 as well where the row holds that match |
| C223, C224 | the entry the user deletes or replaces is another candidate, not the match |
| C225 | `a` and `m` over the lost match exit 5. The three it accepts are a confirm after a new search, and a confirm and an `m` where a copy keeps the identity, so that match is not lost |
| C226 | the identity resolves to two entries: exit 5 by G2 |

I also read every other case in which the ledger changes. In none is a match of a `pending` or `approved` row lost:

- An entry or a copy is added or removed and the identity still resolves: C32, C34, C124, C127, C129, C150, C204, C209.
- Only an account is closed: C142.
- The rows are `unverified`, which G4 does not reach: C13, C46, C172, C179, C190, C192, C195, C196, C199, C210, C211, C212, C220.

## Considered and not done

- **Clear a `chosen` match under every `s` on a `pending` row, lost or not.** The sign-off and the brief limit the change to a lost match. One that still resolves needs no reset.
- **Clear the match under `x` too.** Not needed: a rejected row comes back only when a later `propose` finds a new match for it (`0005:2855-2857`).
- **A "lost" column in the decide table.** Criterion 5 rules it out. It would also change all 32 rows, where the patch changes 8.
- **A new revision for a lost `search` match kept under `?`.** Criterion 3 rules it out: the next `propose` still has to search for the line.
- **Accept `a` over a lost match and give the row a new revision.** The row would be `approved` under a review whose revision no longer fits, so no file could book it (brief, *Notes for Do*).

## How far the evidence goes

- **(a) Does it fail without the change? Only as text.** On the base, the two sentences the brief quotes from C222 and C122 are there once each and C227 to C229 are missing. Now the sentences are gone and the cases are there. For this attempt's defect I compared the table's cells with G4's sentence by script: 54 decisions over a lost match, each followed by the same review again with `m` on the edited entry. v4's text gives 6 contradictions: twice the dead end after `s`, and four times a cell that disagrees with G4 on the new revision. The new text gives none. The script does not model G2, G3 or the offers, and it is not shipped.
- **(b) Does it run production code? No.** The specification is the deliverable, and #299 builds the rule. I wrote no stand-in. Whether the rule is right can only be judged by reading it against `0005:1516-1531` and `AGENTS.md:356-361`.
- **(c) Do the cases contain the fault? Yes, with one limit.** Each has the matched entry edited or deleted, so that its identity no longer resolves. But today's staging cannot hold a `pending` row whose match has lost its claim, because it derives the claim from the row's status and match (`src/autobook/staging.py:1012-1033`). So the part of C228 where the claim is gone already cannot be tested against staging as built. It is there because 0005 does not say whether `apply` clears the match when the claim goes.

## Checks on the final text

| Check | Result |
|---|---|
| `engine/nox.sh gate`, the project's runner for `nox -s gate` | exit 0, all 8 sessions; 4179 tests passed, 15 deselected |
| its `typos` and `docs` sessions | no typo; 232 relative links in 46 files, none broken |
| link references in `v1.md` | none undefined, none unused |
| decide table | 32 rows and 9 columns, as on the base; the selector columns are unchanged, and each of the 3360 possible states still matches exactly one row |
| case IDs | 220 case rows (217 on the base), none twice; every ID the text cites has a row, except those *Conformance* lists as withdrawn |
| quotations from 0005 in the new text | word for word |
| commit hooks | the repo's hooks are a secret guard, no formatter. gitleaks, in the hook's pinned build (v8.30.1), finds nothing in the file or the patch |
| `patch.diff` | one file; applies to `550aecc`; base plus patch is the tested file, byte for byte |

An earlier start of the gate failed in `licences-3.14`, because the sandbox blocked PyPI for that command. With PyPI allowed, the whole gate passed.

I re-read the diff against the review rubric in `AGENTS.md` and found nothing to fix. A reviewer may ask about two points:

- **Failure granularity:** one row with a lost match refuses the whole file. Criterion 1 asks for that, and G1 to G3 already work the same way.
- **Docs currency:** the architecture chapter stays as it is. It describes the code as built, which this patch does not change, and `docs/design/architecture/05-building-block-view.md:1947-1948` already says that a match's entry is not looked up yet.
