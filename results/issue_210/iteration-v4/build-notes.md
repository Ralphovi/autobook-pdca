# Build notes: issue 210, iteration 4 (R4 `unverified` cells, G1, E4)

## Setup

**Target.** `docs/design/specs/review-file/v1.md` is the only file changed. The edits
were made in `$PDCA_WORKTREE` (`autobook.pdca-wt-l0`), against BASE `956a92c`:
- `956a92c` is the stack-base-tip, used because `$PDCA_VERIFY_BASE` was not set;
- the worktree's HEAD is `956a92c09d5bf5385349429f160af652dd01b4a0`.

**Patch.** `patch.diff` is `git diff 956a92c -- docs/design/specs/review-file/v1.md`:
- 193 insertions and 31 deletions; sha256
  `46b10330da705f0a278d5c3b9c9379d104c1f7055206e8ea3aca529bf59ce731`;
- `git apply --check -R` passes on the worktree.

**Line references.**
- `v1.md:N` is the patched file, 2297 lines.
- `BASE:N` is `git show 956a92c:docs/design/specs/review-file/v1.md`. It has 2135 lines
  and is byte-identical to this bundle's `base-v1.md` (`cmp` finds no difference).
- `0005:N` is `docs/design/proposals/draft/0005-beancount-ledger.md` at `956a92c`. This
  patch does not touch it.

**Where this iteration starts.** It starts from iteration-v3's patch, which applied
cleanly with `git apply`, and then makes the carry-forward edits below. The sign-off
said to keep the table, the pins and the anchors:
- No table outcome changed from v3. A row-by-row comparison of v3's 17 `unverified` rows
  with v4's (same axes, same outcome kind) reports `same` for all 17.
- Seven rows changed text or Cases only: `:847`, `:848`, `:850`, `:852`, `:853`, `:854`
  and `:856`.
- (R), (K), (T) and (8) are green (outputs at the end).

## Precondition (checked before any edit)

I ran `check-table-ownership.py --interim base-v1.md --own Status=unverified` on BASE
before applying anything:
- It exits 1 with 112 problems.
- A recount with the script's own `cell_outcomes` found:
  - 560 `unverified` cells;
  - 112 of them not interim, all `Match=repaired` (#204's `unreachable` row, `BASE:860`);
  - 0 interim cells outside `unverified`.
- Re-run on the final pass, the one listed problem line without `Match=repaired` is the
  "… and 87 more" summary line.

That is exactly the set the human ruled is not a stop
(`results/issue_205/iteration-v3/SUMMARY.md:331`).

The (P) grep on BASE counts 16. Every hit is on a line the brief lists: `:42`, `:794`,
`:844-847`, `:999`, `:1177-1178`, `:1242`, `:1601`, `:2096-2101` and `:2134`. BASE has
no other deferral to #205, so there was no stop.

## Iteration 3 carry-forward: what changed and why

### 1. The G1 group relation (one-way, transitive, cross-batch) and the one-sided C172

**G1** is at `v1.md:927-965`.

**What 0005 settles:**
- `0005:2234-2237` (§10.4): "Rows that hold each other, and a trade with its settlement
  rows, are resolved together, never one alone".
- `0005:1648-1656` (§10.3): `x` is "group-aware"; for an S2 group "it rejects the
  group's unresolved rows together, never one alone".
- `0005:1389-1398` (§8.2) defines the hard hold: "it queues every create whose screen it
  enters, and every match to it". The same passage says "an edit, a removed
  `autobook-id` or a lost identity never releases it", and leaves "the footprints it
  covers" to the recovery specification.
- `0005:2248-2255` puts in the recovery specification "the commit set of a joint
  resolution" and "the footprints a hard hold covers when a write or a match is edited
  or can no longer be located".

**What G1 now says:**
- **Hold each other** (`v1.md:933-936`): two `unverified` rows of one batch, each of
  which claims an entry that is a hard hold on the other. That is an entry that enters a
  screen of the other's create, or one the other matches. Only an entry unedited since
  its row wrote or matched it counts. This is the plain reading of §10.4's words with
  §8.2's definition of a hard hold.
- **Transitive chains** (`v1.md:936-938`): "G1 follows such pairs from row to row". This
  follows from "never one alone" applied pairwise: if A must go with B and B with C, then
  none of the three can be resolved alone. It is not a guess.
- **The rest is not guessed.** "0005 settles no more than that, and G1 does not guess the
  rest" (`v1.md:943-944`). The file **exits 5** where a row G1 takes is linked to an
  `unverified` row it does not take (`v1.md:944-956`) in any of these ways:
  - by a hard hold in one direction only;
  - through an edited or unlocatable entry. For the link test G1 counts such an entry's
    footprint as the union of what it held when written or matched and what it holds now.
    An unlocatable one holds every `unverified` row, since "every possible counterpart
    waits", `0005:1396`;
  - by holding each other from another batch.
- **Why refuse rather than reject:** exit 5 records nothing.
  - Rejecting the marked row alone could leave unresolved a row that `resolve` decides
    with it, which §10.3 forbids.
  - Rejecting the linked row too could reject a row the user did not mark that `resolve`
    decides alone.
  - Refusing commits to neither, and the user still has `autobook resolve --reject`
    (`0005:1652`: `x` is "the same staging-only rejection as `resolve --reject`").
- **Open question 36** (`v1.md:2212-2230`) records the reading and the gaps for 0005's
  author. It names the recovery specification's commit set as what can widen G1.

**C172** (`v1.md:1861`) now has three parts:
- **Unchanged first two:** `x` + `s`, and `x` + `?`. Both exit 0, with both rows
  `rejected`.
- **New, the one-sided variant the human asked for:**
  - Setup: only `2d4f6a`'s entry is changed, to −64,50 EUR. `0b1c2d`'s entry, unchanged,
    is still a candidate of `2d4f6a`.
  - Run: `x` on `0b1c2d`, and, separately, `x` on `2d4f6a`.
  - Outcome: exit 5 (G1) each time, "with `x` on either row". `0b1c2d`'s entry holds
    `2d4f6a` in one direction only, and `2d4f6a`'s entry was edited since it was
    written. This cites question 36.
- **Changed, both entries edited** (−64,40 / −64,50): now exit 5, with nothing recorded.
  - In v3 this rejected `0b1c2d` alone ("two groups of one").
  - The v3 outcome contradicted `0005:1395-1396`: an edit never releases a hard hold.
    The adversary and the deferred finding flagged it, and the human's "don't guess" rules
    it out.

### 2. The kept claim: which fact tells it apart from `human_correction`

**The fact.** An `unverified` row keeps "the claim it held when `resolve` left it
`unverified`". Staging holds that claim with the row, among the batch journal's check
inputs. The sources:
- `0005:2218-2221` (§10.4): the batch's rows are checked "with the approval evidence and
  check inputs the journal held, which staging keeps with the row until it is applied or
  rejected".
- `0005:296` (§4.4, `apply-in`): those check inputs include "the claims and claim
  fingerprints the screens rely on (§8.2), the holds in force". "All of them are
  journaled."
- `0005:2230-2231`: "It keeps its claim and is a hard hold (§8.2) until a later
  `resolve` validates it, or `--reject ID`".

So the fact is a staging-kept recovery input, not `human_correction`. Its field list is
the recovery specification's (`0005:2248-2249`: "the field list of the journal and of
the evidence kept on `unverified` rows").

**Where the spec now says it:**
- `v1.md:847` (`reject` on `unverified`): every claim of the row is released. That is
  the claim it held when `resolve` left it `unverified` ("which staging keeps with the
  row among the batch journal's check inputs"), plus the claim on its `matched_entry`
  where a rebind recorded since has moved it (C181).
- `v1.md:850` (the same choice or rebind seen again): "its claims and the pause
  untouched; G2 checks the claim on its `matched_entry`". The old wording ("the claim
  its rebind kept") is gone.
- `v1.md:856` (the rebind while `unverified`):
  - The kept claim is named the same way.
  - Then: "`human_correction` holds no claim: an ordinary rebind records there too the
    entry whose claim it released (C178; *Open questions*, question 35)".
  - Then: "G2 checks the claim on the line's entry and counts the one kept".
- E4's intro (`v1.md:1488-1490`): each row "keeps the claim it held; staging keeps that
  claim with the row, among the batch journal's check inputs".
- C181 (`v1.md:1870`): "Its claim on X', the one it held when `resolve` left it
  `unverified` (E4), is kept beside the one on Y".
- **Open question 35** (`v1.md:2200-2211`):
  - the reading: never from `human_correction`;
  - what the recovery specification fixes: the field list, and how a staging-only
    reapproval replaces the evidence;
  - v1's assumption: neither drops the claim before `resolve` validates the row or it is
    `rejected`.
  - It points to the table cells instead of restating their outcomes, which (O)
    requires.

**New C178** (`v1.md:1867`) is the `c9e2d5` case the human asked for: C135, then an
apply like C162's, then a failed `resolve --keep-current`.
- **Setup.** A variant of F3 lists one more row, `e1a3c5`: a line of
  `Aktiva:Bank:Girokonto`, −18,00 EUR, 2026-10-12, with no match candidate.
  - It is saved with `m` on R (C135's rebind) and `a` on `e1a3c5`, and recorded.
  - `apply --from` is interrupted after replacing the owned file.
  - `resolve --keep-current` leaves both rows `unverified`, as in E4.
- **First decide.** A review then lists `c9e2d5` with R's line and is saved with `m` on
  R. Outcome: accepted, the same rebind seen again, R checked again (G2). `c9e2d5` stays
  `unverified` and `rebound`, and `human_correction` still names Q.
  - Its one claim is on R. It regains none on Q, "although `human_correction` names Q".
- **Second decide, the observable.**
  - Setup: the user reverts the edit of Q, and `e4a2b6` (C120's line of the same
    account) is staged.
  - Run: a review lists `e4a2b6` with Q's line, saved with `m` on Q.
  - Outcome: accepted, "since no row claims Q (G2)".
  - Under v3's reading, where `human_correction` named a kept claim, `c9e2d5` would claim
    Q. G2 would then refuse, exactly as C120 (`v1.md:1809`) refuses with "Q is claimed
    by `e4a2b6`".
  - The case therefore tells the two readings apart.
  - The pause from `c9e2d5`'s unvalidated rebind does not change `decide`'s outcome (C146,
    `v1.md:1835`). The case says so.
- **Why `e1a3c5` and not `d3f1a8`.** I found this while building; it was not in the
  carry-forward. My first draft put the create on `d3f1a8`, as C165 (`v1.md:1854`) does
  at `decide`. At apply it would be queued:
  - `0005:1674-1676`: "A rebind that `decide` recorded is provisional: the account stays
    paused for every other row … until `apply` validates it".
  - `0005:3355-3359`: while paused, no other row of that account can be "created over
    shown candidates: a row that would match is queued".
  - `d3f1a8` is in that account and has shown candidates (Q', R).
  - The batch would then be match-only, which "writes nothing … no journal"
    (`0005:1829-1834`). With no journal there is no `resolve`, so the case could never
    happen.
  - A create needs no candidates in an unpaused account to write and journal. `e1a3c5`
    is that create: in Girokonto, with nothing in its screens. Nor is it in `c9e2d5`'s
    screens, so the two rows do not hold each other and G1 plays no part.
  - C167 sets the precedent for "a variant of F3 that also lists …".

**The number C178.** C187 onwards is #211's, and C170–C186 is this child's fixed range,
so the new case needed a free number in it. v3's C178 (`a` on `1c3e5a`, exit 5: another
decision than the match the row holds) is merged into C177 (`v1.md:1866`): "U1 with `m`
on … (Y); and, instead, U1 with `a` on `1c3e5a` | exit 5 each time". Both halves keep
their v3 inputs and outcomes. The cell that cited the old C178 (`v1.md:852`) now cites
C177.

### 3. Numbering

- **Question 34.** The create + `m` question is now **34** (`v1.md:2190`). The cell's
  cross-reference at `v1.md:853` reads "question 34".
- **Rendering.** CommonMark numbers every item after a list's first one in sequence, so
  "34." written straight after "32." in the same list would render as 33. A one-line
  lead-in paragraph, "For `unverified` rows, also chosen for v1, to confirm:"
  (`v1.md:2188`), starts a new list that renders from 34. #211 can put its question 33
  under the same lead-in, before 34.
- **New questions.** 35 is the kept claim and 36 is G1's group.
- **Case range.** The *Conformance* intro (`v1.md:1294-1296`) no longer says "the numbers
  C187 to C199 are not used". It names this child's ranges only: "C13, C44 to C48 and
  C170 to C186, with the example E4 (C13 and C178 use E6)".

### 4. T5: a parser case with a `search` review-record entry as fixture data

C179 (`v1.md:1868`) gains a second half:
- **Fixture.** A review of E4's rows written with U1. Its review record, "this case's
  data", holds for `3b5d7f` the `held_match`
  `{"line": "m4c6e8a0d2f35", "match_source": "search"}`. The format follows C116
  (`v1.md:1805`).
- **Unchanged match.** Saved with `a` on `3b5d7f`, the file is decoded `confirm` of T:
  - decoding follows `v1.md:735`, "`a` on the row line where the row's `held_match` is
    `search`";
  - the result is accepted, a reapproval of the confirm (cell `v1.md:848`, which now
    cites C179): `matched_entry` T and `match_source` `search` unchanged, T checked again
    (G2), the row still `unverified`.
- **Orphaned.** After the user edits T's narration (T'), the same file exits 5. The claim
  was orphaned after the review was written (cell `v1.md:854`, which now cites C179).
- **Scope.** The brief says #210 "records no `held_match` claim for U1's rows". This half
  uses a different review and states the record as the case's fixture. It is not a rule
  about what `review-file` records for an `unverified` row, which is #211's.

## What the whole patch does

- **Table.** It replaces BASE's four interim rows (`BASE:844-847`) with 17 `unverified`
  rows (`v1.md:842-858`). `repaired` stays covered by #204's `unreachable` row.
- **Rules.** It adds G1 (`v1.md:927-965`) and names it in the precedence sentence
  (`v1.md:717-722`).
- **Edited.** It widens the *Edited* definition for `unverified` rows (`v1.md:783-789`)
  and drops the *Table format* interim sentence (`v1.md:790-793`).
- **Deferrals.** It re-points the pre-mark deferral to #211 (`v1.md:1049`) and deletes
  the *Scope* deferral paragraph (`BASE:41-43`).
- **R6.** It writes R6's `unverified` paragraph, one paragraph (`v1.md:1227-1231`).
- **E4 and the cases.** It adds:
  - E4 (`v1.md:1481-1527`);
  - cases C44–C48 (`v1.md:1733-1737`) and C170–C186 (`v1.md:1859-1875`).
  - It rewrites C13 (`v1.md:1702`).
- **Open questions.** It adds the lead-in and questions 34–36 (`v1.md:2188-2230`) and
  deletes the interim Open question (`BASE:2096-2101`).
- **Links.** It adds `[s182]` (`v1.md:2286`) and `[i211]` (`v1.md:2297`) and removes
  `[i205]`.

## (S3) item to case

| Item | Cases |
|---|---|
| Reapproval, Same=yes, not orphaned | C13 (create), C45 (create; chosen match), C179 (`search` via `m`; confirm via a `search` `held_match`), C178 (rebind seen again), C182 (rebind seen again; refused by G2 with a copy of Y) |
| Orphaned, offer `other`, confirm/match | C179 (confirm after T is edited), C180 |
| `reject`, then G1 | C13, C47, C170-C173, C176, C184 |
| `skip` is a `no-op` | C13, C46 |
| `keep`/`omitted` is a `no-op` (the row cites §10.3 only) | C13, C44, C46 |
| Create with `m` exits 5 | C13; question 34 |
| `match`/`confirm`, Same=no | C177, C185 |
| Orphan rebind, row stays `unverified` | C181 (then C182-C186) |
| Kept claim vs `human_correction` | C178, C181, C184 |
| (e) Edited=yes | C171, C174, C175, C176 |
| G1 F1 / F2 | C47 / C48 |
| G1 on a changed group; one-way hold; both entries edited; an unlisted peer | C172 (all three) / C47 (W) |
| C141 analogue | C171 |

## (A) Amendments

1. **A6's pointer.** `v1.md:675-677` (`BASE:679-681`) already reads "This rule does not
   apply to an `unverified` or `applied` row, … R4 decides those rows." No edit was
   needed, and R3 is untouched.
2. **C13** is rewritten as a real case (`BASE:1601`, `v1.md:1702`).
3. **The interim Open question** is removed (`BASE:2096-2101`).
4. **"and an `applied` row is never booked again"** is dropped together with the old
   keep/omitted interim row. I found it by its text at `BASE:844`.

## (C) Every changed sentence, with its BASE line

| BASE line | Change |
|---|---|
| `:41-43` | deferral paragraph in *Scope* deleted |
| `:721-724` | precedence paragraph names G1; one added sentence on G1's override (`v1.md:717-722`) |
| `:785-790` | *Edited* definition widened for `unverified` (`v1.md:783-789`) |
| `:793-795` | "interim" sentence deleted (*Table format* note) |
| `:844-847` | interim table rows replaced (17 rows, `v1.md:842-858`) |
| after `:915` | G1 added before G2 (`v1.md:927-965`); G2 and G3 text unchanged |
| `:999` | deferral re-pointed from #205 to #211 (`v1.md:1049`) |
| `:1177-1178` | R6 `unverified` paragraph written (`v1.md:1227-1231`) |
| `:1241-1243` | *Conformance* case ranges (`v1.md:1293-1296`) |
| after `:1427` | E4 added (`v1.md:1481-1527`) |
| `:1601` | C13 (`v1.md:1702`) |
| after `:1631`, after `:1752` | C44-C48, C170-C186 |
| after `:2063` | lead-in and Open questions 34, 35 and 36 (`v1.md:2188-2230`) |
| `:2096-2101` | interim Open question deleted |
| `:2124`, `:2134` | `[s182]` added, `[i205]` removed, `[i211]` added |

`docs/design/specs/README.md` is byte-identical to BASE (`git diff --quiet 956a92c`).
These are unchanged:
- R1, R2, R3, R5, R6-FX/no-create and *Conventions*;
- G2 and G3;
- every BASE case except C13;
- every table row outside `Status=unverified` ((R) reports 0 problems).

## (P) References to #211 (patched lines)

- `v1.md:1049`: R4's pre-mark deferral (`BASE:999`), re-pointed.
- `v1.md:1512`: E4's note on the block.
- `v1.md:1702`: C13's parenthetical "what else it shows …".
- `v1.md:2297`: the link definition.

## (O) Self-check on added sentences that mention an outcome

- **G1** (`v1.md:927-965`) is the step-4 override (O) exempts. The precedence sentence
  says so (`v1.md:720-722`). Its exit 5 for linked rows is a file-level refusal, like
  G2's, not a table cell.
- **Question 34** keeps "records nothing", which the brief requires: the ruling stated as
  a reading, with the rejected alternative.
- **Question 35** was first drafted with "a rejection releases both". I rewrote it to
  point to the cells ("rest on this reading (C181, C184)") so that it restates no
  outcome.
- **Question 36** states G1's own refusal, not a table outcome.
- **R6's paragraph** (`v1.md:1227-1231`) states 0005's invariant (staging-only, never in
  the write batch) and points to the rows.
- **Issue numbers.** Every unamended #198/#203/#204 rule is cited by rule ID; the only
  issue numbers this patch adds are #211's, in the allowed places.

## Choices beyond what the brief pins (please check these at sign-off)

None of these is proven by a checker. Items 1-10 carry over from v3. Item 11 is
reversed. Items 15-18 are new in v4.

1. **Create with Same=no and no typed edit exits 5.** §10.4 leaves "which destination
   then governs" to the recovery specification.
2. **L1 on a reapproval.** A row that L1 queues or leaves out records nothing (the C46
   variant).
3. **An own orphaned entry re-marked (Same=yes, orphaned) exits 5**, as for the
   `approved` row (`v1.md:857`).
4. **G1 reaches a group member its review does not list** (C47's W).
5. **"Unresolved" means still `unverified`.**
6. **E4's group is two same-amount creates that hold each other**, not a trade with its
   fee line.
7. **E4 states no `held_match` for U1's rows**, as the brief says.
8. **A repeated `m` under the offer `orphan` (Same=yes, not orphaned) is a reapproval
   checked by G2** (`v1.md:849-850`).
9. **The unverified rebind keeps the hard hold on the former entry, and the pause**,
   until `resolve` or a rejection (`v1.md:856`). The kept claim is now named by its
   source (item 2 above).
10. **An identical copy of Y does not orphan `1c3e5a`'s claim** (C182's variant, after
    C136's precedent).
11. **Reversed from v3:** G1 no longer splits a group whose entries were edited apart
    (C172). It refuses the file instead (carry-forward item 1).
12. **F6 shows R under `d3f1a8`** (C13), stated as the fixture.
13. **G1's link test for an edited entry uses the union** of its footprint when written
    or matched and its footprint now. An unlocatable entry is linked to every
    `unverified` row. This only decides when G1 *refuses*, so over-linking costs a
    refusal, never a wrong rejection. "Every possible counterpart waits" (`0005:1396`) is
    not scoped to one account; a transfer's other side is in another source account.
    That is why it is every `unverified` row and not just those of the claimed account,
    as my draft had it.
14. **Questions 35 and 36 are added beyond "the next free Open question".**
    - 36 is the numbered Open question the human asked for if 0005 does not settle G1.
    - 35 records that the kept-claim fact rests on the recovery specification's field
      list. I judged that an assumption should be numbered where it lives, rather than
      left only inside a cell.
    - Each is about 12-19 lines (`v1.md:2200-2230`).
15. **C178 uses a new synthetic row `e1a3c5`** (in Girokonto) as the batch's create,
    because a create in the paused account would be queued (see item 2 of the
    carry-forward section).
16. **C177 absorbs v3's C178** to free the number. Neither half changed.
17. **C179's `held_match` fixture belongs to another review "written with U1".** If #211
    rules that `review-file` never records a `held_match` for an `unverified` row, that
    review becomes hypothetical. The parser behaviour it pins (decode `a` as a confirm
    from the record) would still hold.
18. **Lead-in paragraph** in *Open questions* (`v1.md:2188`), so that the list renders
    from 34.

## Notes for #211

- G2's re-assertion text still names `approved` only. A #211 rule that records
  `held_match` for an unmarked `unverified` row must widen G2 with it.
- **Question 33 is #211's.** It fits under the lead-in at `v1.md:2188`, before 34.
- **C179's second half** assumes a `search` `held_match` can be recorded for an
  `unverified` row. Its pre-mark and rendering rules are #211's.

## Ruled out

- **G1 rejecting a one-way-held or cross-batch row together with the marked one.** 0005
  does not settle it (question 36). It could reject a row the user did not mark that
  `resolve` decides alone. This was not ruled out on cost.
- **G1 rejecting the marked row alone when a link is one-way.** It could leave unresolved
  a row that `resolve` decides with it, against §10.3's "never one alone".
- **A new staging column for the kept claim.** `0005:2495-2527` (§11) lists staging's
  columns, and 0005 is out of scope (brief, *Out of scope*). The journal's check inputs,
  which staging keeps with the row (`0005:2218-2221`), are the fact 0005 already names.
  The recovery specification fixes their field list.
- **`d3f1a8` as C178's create.** It is queued under the pause, so the batch is
  match-only and has no journal (carry-forward item 2).
- **Writing "34." straight after "32."** It renders as 33, which contradicts the
  cross-references at `v1.md:853`.
  - The fix costs two lines: the lead-in and a blank line.
  - An HTML comment would also split the list, but readers cannot see it, so the gap at
    33 would be unexplained.
- **A number above C186 for the new case.** C187 onwards is #211's (brief, *Out of
  scope*).

## Refuting the evidence

There is no test file. The change is prose, C4-verify is UNVERIFIABLE (brief, *Test
file*), and I shipped no stand-in test.

- **(a) Genuine red?** Yes, for what the checkers cover. The comparison is BASE's file
  (`base-v1.md`, which is `956a92c`'s blob) against the patched file:

  | Check | BASE | Patched |
  |---|---|---|
  | (R) | exits 1, 448 problems | exits 0, 0 problems |
  | (K) | exits 1, 5 of 9 pins failing | exits 0, 0 failing |
  | (P) grep | 16 | 0 |

  The iteration-4 edits are G1's text, case text and Open questions, and no checker reads
  them. Their "red" is by construction:
  - **C172.** v3's text rejected `0b1c2d` alone after both edits. A recorder built from
    v3 now fails this case, and one that splits on the one-sided edit fails the new
    variant.
  - **C178.** A recorder that rebuilds a kept claim from `human_correction` gives
    `c9e2d5` a claim on Q. G2 then refuses `e4a2b6`'s `m` on Q (exit 5, as in C120),
    where the case expects acceptance.
  - **C179.** A parser that ignores the record's `search` `held_match` decodes `a` as a
    create and meets the cell for a create with Same=no (exit 5), where the case expects
    acceptance. One that skips the orphan check accepts after T is edited, where the case
    expects exit 5.
- **(b) Production path?** Yes. The checkers parse the real spec file in the worktree,
  not a copy of its table. They prove only:
  - the partition;
  - ownership;
  - the nine pinned cells;
  - that every cited 0005 anchor resolves.
  
  I also checked that every case number the file cites has a case row (none is missing)
  and that no case number from C187 to C199 exists. G1, E4, the other owned cells and
  every case outcome are **checked by review only**.
- **(c) Fixture includes the fault?** Yes:
  - E4 holds the group (`0b1c2d`, `2d4f6a`) that G1 must take together.
  - C172 includes the one-sided edit and the edit of both entries.
  - C178 includes the rebind recorded before `resolve` left the row `unverified`, with
    `human_correction` naming Q and Q reverted so that it resolves again. That is exactly
    the state in which a wrong reading regains Q.
  - C179 includes the `search` `held_match` and the edit of T.
  - C181 includes the edited former entry X'.
  - C182 includes the copy of Y.
  - Nothing executes these cases until #194 implements them. There is no S2 group
    fixture, by scope.

## Rubric self-check (target repo)

- **Ledger writes, Idempotency, Double-booking.** Every `unverified` decision stays
  staging-only (R6, the cells). G1 refuses rather than splitting a group. A kept claim
  is never dropped before `resolve` or a rejection. G2 still refuses a claimed entry
  (C178's second half shows it accepting only because no row claims Q).
- **Privacy, (7) synthetic fixtures.** Every new name, amount, date and ID is invented:
  `e1a3c5`, −18,00 EUR, 2026-10-12, `Aktiva:Bank:Girokonto` from E6, and E4's
  Mustermarkt/Zeta/Muster ETF. Nothing is drawn from a real statement or ledger, and no
  institution or plugin is named.
- **Money, Admission, Boundary, Documents, Out-of-scope rows, Abstention erosion,
  Licence.** The patch touches none of these. No code and no dependency changed.

## Gates

- **`nox -s gate`** passed in the worktree on the final file, and every session passed:
  - fmt: "72 files already formatted";
  - lint: "All checks passed!";
  - types: "no issues found in 71 source files";
  - test-3.14: "2141 passed, 1 skipped, 15 deselected";
  - licences: "0 problems";
  - typos;
  - docs: `lint_docs: OK (7 ADR(s) checked)`, 6 docs-check tests OK,
    `docs_links: 179 relative links in 44 Markdown files, 0 broken` and
    `adr_index: 7 ADRs, 0 problems`.
- **Secret guard** (`.pre-commit-config.yaml`):
  - `gitleaks stdin --redact --ignore-gitleaks-allow` on the final file reports "no leaks
    found";
  - `pre-commit run forbid-machine-local-files --files …v1.md` exits 0 (it is a path
    guard, so it skipped this file);
  - the staged-blob hook needs the file staged, so I ran gitleaks on the content instead.
- **Other checks.**
  - `git diff --check 956a92c` is clean.
  - `docs/design/specs/README.md` is byte-identical to `956a92c`.
  - `git status` shows only `docs/design/specs/review-file/v1.md` modified.
- Nothing was committed or pushed, and no PR was opened.
- **A write outside my roots.** My first gate run wrote its log to
  `/tmp/issue210-gate-v4.log`, which is outside the harness roots. Later runs printed to
  the terminal only. I did not remove the file, because cleanup is the harness's.

## Checker outputs (final file)

```
$ precondition: python3 -I results/issue_199/check-table-ownership.py --interim results/issue_210/base-v1.md --own Status=unverified
interim: 3360 cells, 560 deferred to later children, 112 problems
exit 1
(recount with the script's cell_outcomes: 560 unverified cells, 112 non-interim, all Match=repaired; 0 interim cells outside unverified)

$ (T) python3 -I results/issue_199/check-decision-table.py <wt>/docs/design/specs/review-file/v1.md
76 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0

$ (R) python3 -I results/issue_199/check-table-ownership.py --diff results/issue_210/base-v1.md <wt>/docs/design/specs/review-file/v1.md --own Status=unverified
diff: 3360 cells, 560 owned (448 changed), 0 problems
exit 0
$ grep -E "^\|" v1.md | grep -c interim
0

$ (K) python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_205/brief.md <wt>/docs/design/specs/review-file/v1.md
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=yes; Decision=reject => record`  (32 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`  (80 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`  (48 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none,search,chosen,rebound; Edited=no; Decision=reject => record`  (32 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=yes; Offer=other; Decision=confirm,match; Edited=no => exit 5`  (12 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`  (6 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`  (1 cells, 0 wrong)
9 pins, 0 failing
exit 0

$ (8) python3 -I results/issue_198/check-0005-anchors.py <wt>/docs/design/specs/review-file/v1.md <wt>/docs/design/proposals/draft/0005-beancount-ledger.md
14 fragments, 0 unresolved
exit 0

$ red on BASE: (R) --diff base-v1.md base-v1.md --own Status=unverified
diff: 3360 cells, 560 owned (0 changed), 448 problems
exit 1
$ red on BASE: (K) on base-v1.md
9 pins, 5 failing
exit 1

$ (P) grep -ciE "#199|i199|#204|i204|#205|i205|next revision|later revision|interim"
patched 0, BASE 16
$ grep -noE "#211|\[i211\]" v1.md
1049:#211 1049:[i211] 1512:#211 1512:[i211] 1702:#211 1702:[i211] 2297:[i211]

$ v3 -> v4, the 17 `unverified` rows: axes and outcome kind
same x17 (outcome text changed in :847 :850 :853 :856; Cases column changed in :848 :850 :852 :854)
```
