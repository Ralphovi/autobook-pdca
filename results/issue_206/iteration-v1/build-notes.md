# Build notes — issue 206 / fx-confirmation-per-candidate

`0005` = `docs/design/proposals/draft/0005-beancount-ledger.md`. Line numbers are of
the **patched** tree unless marked "base" (`d4cc6a1`: `origin/main` `3e067b0` plus
#208's `5d1e192`).

**The patch needs #208 on `main` first.** It is cut against the integration commit, not
bare `origin/main`.

## Precondition

Met. The §8.2 paragraph of the tree had #208's exception ("a chosen match the review
recorded as **held**") and the *A held match* paragraph. The text went into that version.

## What changed

`git diff --numstat`: `20 7` on 0005 only, two hunks.

1. §8.2, `0005:1553-1555`: the first sentence now names three grounds. The new one is
   "the FX-leg gate would hold back the candidate's own postings".
2. §8.2, `0005:1557-1561`: a candidate offered only on its own ground takes `m` on its
   line alone (criterion 1, first bullet).
3. §8.2, `0005:1561-1565`: the other candidates keep the ordinary rules. A new choice
   aborts (exit 5). The same choice seen again is unchanged, on whichever line
   (second bullet).
4. §8.2, `0005:1565-1569`: a row the gate holds back takes `m` on any candidate line, by
   the verdict on the **proposed** postings (third bullet). The same sentence says
   trade-screen rows and multi-currency source lines keep `m` on every line.
5. §12 *Status*, `0005:3075-3076`: "a §7 FX confirmation (only on the lines §8.2 names)".

## Choices to check

- **The first sentence changed too.** The brief asks for the new sentences after the `m`
  sentence, and they are there. But the text now says "holds the row back" means the
  proposed postings. Read that way, the old list of rows ("moves more than one currency
  or the FX-leg gate holds the row back") would omit a row whose only ground is a
  single-currency candidate that the gate holds back. It is in the same paragraph and
  matches `0005:1313-1325`, so it allows nothing new.
- **"The row's candidates that §7 does not offer this way"**, not "the row's other
  candidates" (the brief's wording). With two multi-currency candidates on one row,
  "other" could be read as closing the second line, which §7 also offers.
- **Trade-screen and multi-currency rows are named explicitly.** "Only because" alone
  would carry it, but a reader could miss it on a trade row with a two-currency
  candidate. The brief puts any change there out of scope, and there is none.
- Ruled out: stating the rule again in §12 (criterion 2 forbids it), and editing §7
  `0005:1317` (outside the two allowed places; see below).

## Criterion 4 — search of 0005

The search allowed any whitespace, `*`, backtick or quote between the words, and a line
break after `FX-`, so wrapped terms are found.

### The two deciding passages

`0005:1313-1325` (§7, unchanged):

> An early `match_existing` result is **provisional** until this gate has run: the gate
> is applied both to the matched entry's postings and to the postings the row's rule or
> classifier proposes — a proposed destination that currency validation discarded
> included, as screening evidence — and if either would hold the row back, the match
> becomes a chosen match that needs `m`. The same holds for **any row the FX-leg gate
> holds back** that resolves against an existing entry, also one that moves a single
> currency (a EUR transfer into a multi-currency account the user booked by hand): it is
> confirmed with `m` as a chosen match, never matched automatically.

Agrees. `0005:1317` uses "would hold the row back" for **either** run of the gate,
the candidate's postings included. §8.2 uses "holds the row back" for the proposed
postings only, which is why `0005:1567-1569` says "Here" and "§7 runs it on both". The
outcome is the same: the candidate-postings case is a chosen match, and §8.2 now says
`m` goes on that candidate's line.

`0005:1564-1566` (base), now `0005:1580-1583`:

> The same choice seen again is a no-op on an applied row, or that row's approval on one
> not yet applied; a different one on an applied row needs `autobook undo`.

Agrees, unchanged. The new text points to it with "(below)".

### Every hit

| Term | Line (patched) | Where | Verdict |
|---|---|---|---|
| FX confirmation | 1790-1791 | §10.3, which chosen matches join the batch | agrees: an accepted `m` approves |
| | 2736 | staging schema, `match_source` | agrees |
| | 3075 | §12 *Status* | **changed** (limit, by reference to §8.2) |
| | 3332-3333 | invariant, `match_existing` | agrees: defers to §8.2 |
| | 3498 | §18.1, re-proposal on a changed memo | agrees |
| chosen match | 1306 | §7, "the user confirms it with `m`" | agrees: speaks of the candidate |
| | 1317, 1322 | §7, quoted above | agrees |
| | 1330 | §7, trade predicate plus two currencies | agrees: says it is a chosen match, not which other lines take `m` |
| | 1341 | §7, multi-currency source | agrees: every line, as `0005:1565-1567` |
| | 1556-1557 | §8.2 | **changed** paragraph |
| | 1575, 1580 | §8.2, identity check and held exception | agrees, unchanged |
| | 1587 | §8.2, *A held match* | agrees: "an `m` on another line decides the row as usual", and "usual" is now per candidate |
| | 1788, 1795 | §10.3 | agrees |
| | 1877 | §10.3 step 3, search run again | agrees |
| | 1995-1996 | §10.3, read-back | agrees |
| | 3332, 3498 | as above | agrees |
| | 3689 | §18.1, "§7 makes it a chosen match" | agrees |
| candidate line | 1556, 1566 | §8.2 | **changed** paragraph |
| | 1583 | §8.2, "`m` on a candidate line of any other row aborts" | agrees: the new text cites the same rule |
| | 3075 | §12 *Status* | **changed** |
| | 3799 | §18.1, what the review-file specification must settle | agrees: syntax, not who takes `m` |
| FX-leg gate | 138, 522, 915, 1155 | scope, admission, rule tiers, pairing | agrees: no `m` rule |
| | 1319 | §7, quoted above | agrees |
| | 1554, 1565 | §8.2 | **changed** paragraph |
| | 1918, 1922 | §10.3, transfer counterparts | agrees: no `m` rule |
| | 2694, 2729, 2791 | staging schema | agrees: no `m` rule |
| | 3380 | §18, held-back lines | agrees: no `m` rule |
| held back | 138, 3379, 3946 | scope of S2 and FX | agrees: no `m` rule |
| holds the row back | 1555, 1567 | §8.2 | **changed** paragraph |
| hold the row back | 1317 | §7 | agrees (above) |

Also read: `0005:1298-1300` (a row a deciding rule put `out_of_scope` with a candidate,
"shown with `m` available"). The gate holds that row back, so `m` on any line agrees.

Chapter 6 §6.1 step 5 (`docs/design/architecture/06-runtime-view.md:44`) already words it
per candidate. Not touched.

## Known and expected

The review-file specification's open question 23
(`docs/design/specs/review-file/v1.md:2519`) will say the per-candidate reading is "not
what 0005 states" until #197 closes it. Not touched, per the brief's scope.

## Test and refutation

Docs only. No test file, as the brief says, and I wrote none.

- **(a) Genuine red?** Only weakly, by the brief's own measure: `grep -c 'only because'`
  prints `0` on base and `1` patched. That proves the wording arrived, not that it is
  right. Criteria 1 to 4 need reading.
- **(b) Production path?** Not applicable: no code changes.
- **(c) Fixture includes the fault?** Not applicable: no fixture.

C4-verify should report UNVERIFIABLE (exit 77), as the brief expects. I did not run it.

## Gate

`engine/nox.sh gate` with `PDCA_WORKTREE` set, on the final text: all sessions succeed
(fmt, lint, types, 3196 tests passed and 15 deselected on 3.14, licences, typos, docs).
`gitleaks` on the changed file: no leaks. I did not run `pre-commit` itself, which would
need the file staged.

No external dependency was missing.
