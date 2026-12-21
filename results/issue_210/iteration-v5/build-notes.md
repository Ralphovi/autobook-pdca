# build-notes.md — issue_210, iteration 5 (re-plan after v4)

Builder's rationale for the human at sign-off. This file is withheld from the reviewer.

- **Target:** `Ralphovi/autobook`, built on `stack-base-tip` `956a92c` (`pdca-integrate: issue_204`).
  `$PDCA_VERIFY_BASE` is unset, so BASE is `956a92c`.
- **Worktree:** `/home/eddie/development/autobook/autobook.pdca-wt-l0`, HEAD `956a92c`.
- **One file changed:** `docs/design/specs/review-file/v1.md`, 238 insertions and 31 deletions against BASE.
- **Patch:** `patch.diff` applies to `956a92c` (`git apply --cached --check`).
- **Test:** none ships in the target. This is docs only, and C4-verify is UNVERIFIABLE by
  construction, as the brief says. The binding checks are the harness scripts, and their
  record is `checker-outputs.txt`.
- **Line references:**
  - `v1.md:N` is the patched file (BASE plus `patch.diff`).
  - `BASE v1.md:N` is `956a92c`.
  - `0005:N` is `docs/design/proposals/draft/0005-beancount-ledger.md` at `956a92c`. This
    patch leaves that file unchanged.

## 1. Precondition, checked before any edit

- **The BASE file.** `results/issue_210/base-v1.md` has the same blob as
  `956a92c:docs/design/specs/review-file/v1.md` (`4336756…`, 2135 lines). The first block of
  `checker-outputs.txt` records this.
- **The ownership check.**
  `check-table-ownership.py --interim BASE --own Status=unverified` reports
  `interim: 3360 cells, 560 deferred to later children, 112 problems` and exits 1.
- **All 112 problems are ruled.** The checker prints only 25 of them, so I listed all 112
  with the checker's own `cell_outcomes()`. Every one is `owned, not interim`,
  `Match=repaired`, at BASE `v1.md:860`, which is the 112-cell exception the human ruled
  on (`results/issue_205/iteration-v3/SUMMARY.md:331`). No other problem exists, so this
  is not a stop.
- **No other deferral to #205.** I searched BASE for `#205`/`i205` by text. It has exactly
  the deferrals the brief lists:
  - `:42` (R6 intro);
  - `:794` (*Table format* note);
  - `:847` (inside the interim rows `:844-847`);
  - `:999` (pre-mark);
  - `:1177` (R6);
  - `:1242` (case ranges);
  - `:1601` (C13, twice);
  - `:2101` (inside the interim question `:2096-2101`);
  - `:2134` (`[i205]`).

  There is no other deferral, so no stop. The last block of `checker-outputs.txt` records
  this.

## 2. Starting point and what this iteration changed

- **Starting point.** I applied `iteration-v4/patch.diff` to BASE unchanged. It was clean.
- **Edits.** I then edited only what the re-plan settles.
- **Delta against v4.** The v4 → v5 delta is 67 insertions and 22 deletions in 11 hunks.
  I produced it with `git diff --no-index` against a copy of v4's file, kept under the
  worktree's ignored `.nox/`. All 11 hunks fall within the items below:

| Re-plan item | Where (patched) | What |
|---|---|---|
| (G1-R) refusal list | `v1.md:943-949` | v4's second bullet named "a matched entry whose claim is orphaned" as edited (v4 `v1.md:947-955`). It now reads "edited since its row wrote or matched it, or that can no longer be located (below)". The first bullet, "by a hard hold in one direction only", is **unchanged**, as the brief requires. `(C172)` becomes `(C172, C184)`. |
| One-way refusal anchors + (G1-P) | `v1.md:951-963` | A new paragraph cites the anchors the brief names where G1 states the refusal: "until its conflict is resolved" and "every possible counterpart waits for an attended resolution" (`0005:1393-1397`), and "Ambiguous or absent → queue. Never guess." (`0005:1370`). It then gives (G1-P)'s sentence verbatim, and leaves the footprint to the recovery specification (`0005:2254-2255`; question 36). |
| (G1-R) edited class | `v1.md:964-967` | An entry is edited only where Autobook wrote it, its `autobook-id` still finds it, and it differs from what staging recorded. It holds what it held then and what it holds now: an edit never releases a hard hold (`0005:1395-1396`). |
| (G1-R) unlocatable class + reach | `v1.md:968-980` | The class covers a hand-written matched entry whose claim is orphaned ("Autobook cannot tell which entry the edited one is", `0005:1420-1422`), an `autobook-id` removed or changed, or a deleted entry. The reach is every `unverified` row whose source account is an account the entry posted to, as staging's kept approval evidence and check inputs record it (`0005:2218-2221`; question 35), and **not** every `unverified` row of the book. The three sources are cited in place: claims per source account (`0005:1400-1416`); a transfer's second side waits on the first side's write in A and B (`0005:1390-1393`, `0005:1413-1416`); an orphan pauses its own source account (`0005:1420-1424`, `0005:1489-1490`). |
| E4: other-posting accounts | `v1.md:1527-1529` | X's other posting is `Ausgaben:Freizeit`, Y's is `Ausgaben:Lebensmittel`, as their U1 lines show (candidate-line account column = "the other account of the entry", `v1.md:241`). Neither is the source account of any E4 row. |
| (T5) C172, chain | `v1.md:1887` | The input and outcome are inside C172's row. Rows `7c9e1a`, `8d0f2b`, `9a1c3e`, dated 09-01, 09-05 and 09-09, at −64,30 EUR each, replace `0b1c2d` and `2d4f6a`. The candidate lines are listed per row, as the brief lists them. Expected: exit 0, all three `rejected` in one staging transaction, and the two unmarked rows reported. It cites the ±5-day search (`0005:1361-1365`) and the evidence claim filter (`0005:1383-1389`, `0005:1764-1769`). |
| (T5) C179, stale confirm | `v1.md:1894` + decide-table Cases `v1.md:852` | W1 is written with U1 and holds the `search` record. U1's `m` on T is recorded, then W1 is saved with `a`. Expected: exit 5, because the confirm is no longer the decision the row holds (Same `no`). C179 is added to the Cases column of the row that decides it (`v1.md:852`, which was `C177` only). |
| (G1-R) C184 note + "C184, with a second row" | `v1.md:1899` | The `x` outcome is unchanged (exit 0, `rejected`, both claims released, matching resumes). The row now says why G1 takes `1c3e5a` alone, and that this exit 0 rests on question 36's reading of the footprint, which the recovery specification owns. In the variant, `5e7a9c` (a create of `Aktiva:Bank:Waehrungskonto`, −12,00 EUR, 2026-09-20, no match) is in the batch. Expected: exit 5 (G1), because the link runs one way only (`0005:2234-2235`) and 0005 does not say whether rejecting `1c3e5a` releases it. |
| (D3) + (G1-R) + (G1-P) in question 36 | `v1.md:2238-2275` | The paragraph states the principle verbatim. It names the both-edited case explicitly beside the one-way case (both exit 5, C172). It records the reach as v1's reading of "every possible counterpart waits" (`0005:1396-1398`), cross-references C184 by number, and says that a wider reach revises C184's exit 0. |

- **Not changed: C172's existing both-edited text** (`v1.md:1887`). It already reads as (D3)
  requires: exit 5 (G1), nothing recorded, "an edit never releases a hard hold". So, per
  the brief's input-material note, (D3) changes question 36's wording only.
- **(G1-P)'s sentence is in both places.** It appears verbatim twice, at `v1.md:958-961`
  and `v1.md:2250-2253`. I checked this with a line-joined grep (count 2).
- **v4's wide clause is gone.**
  - "every `unverified` row, since" counts 1 in v4 and 0 now.
  - "or a matched entry whose claim is orphaned" counts 1 in v4 and 0 now.
  - These greps are proxies. They are not proof of the semantics (§9).

## 3. Amendments (A)

- **A6's pointer** ("on an `unverified` row, R4 decides"): already on BASE, at R3
  *A destination typed over*, BASE `v1.md:675-677` ("This rule does not apply to an
  `unverified` or `applied` row … R4 decides those rows").
  - #203 folded it in. R3 is unchanged under (C), and now the decide table's `unverified`
    rows (`v1.md:842-858`) and G1 decide those rows.
- **C13 rewritten as a real case.** BASE `v1.md:1601` becomes `v1.md:1728`.
  - The interim outcomes are replaced: the first three no-ops, `a` → reapproval,
    `m` → exit 5, `x` → `rejected`.
  - R's candidate line is added, and the parenthetical is re-pointed to #211.
  - This is v4's text, carried over.
- **The interim Open question is removed.** BASE `v1.md:2096-2101` is gone (v4).
- **The carried-over clause "and an `applied` row is never booked again" is dropped.**
  - It was found by its text at BASE `v1.md:844` only, in the `keep`/`omitted` interim row.
  - Its replacement row is `v1.md:842`, and it cites §10.3 only.
  - It now appears 0 times in the patched file.
- **The R6 intro deferral is removed.** BASE `v1.md:41-44` ("This revision does not yet
  specify R6's part on `unverified` rows …") is gone (v4).

## 4. Changed R4 prose with its BASE lines (C)

Only the five places the brief allows:

1. **The precedence sentence naming G1.** BASE `v1.md:721-724` becomes `v1.md:717-722`.
   - "the file-level rules G1, G2 and G3".
   - "G1 also extends a rejection … and is the one rule here that overrides an outcome of
     the decide table" (v4).
2. **The *Edited* definition.** BASE `v1.md:785-789` becomes `v1.md:783-789`. It is widened
   for `unverified` rows, as ratified at #205's v3 (v4).
3. **The *Table format* interim note.** BASE `v1.md:793-795` becomes `v1.md:793`. The
   "interim … #205" sentence is removed (v4).
4. **The re-pointed pre-mark deferral.** BASE `v1.md:998-999` becomes `v1.md:1072-1073`,
   now "[#211][i211]" (v4).
5. **G1.** It is new at `v1.md:927-989`. v4 wrote it, and this iteration edited
   `v1.md:943-980` (§2).

Unchanged elsewhere:

- No other R4 sentence changed.
- G2 and G3 are unchanged (`v1.md:990-1060`).
- R1, R2, R3, R5, R6-FX/no-create and *Conventions* are unchanged.
- Every BASE case except C13 is unchanged.
- Every table row outside (R) is unchanged. (R) proves this: 0 problems.
- `docs/design/specs/README.md` is not in the diff, so it is byte-identical to BASE.

## 5. #211 references (P), with lines

| Place | Patched line |
|---|---|
| R4's pre-mark deferral ("whether it pre-marks an `unverified` row comes with [#211]") | `v1.md:1073` |
| E4's note on the block ("what else a review shows under an `unverified` row is [#211]'s") | `v1.md:1538` |
| C13's parenthetical ("what else it shows for an `unverified` row is [#211]'s") | `v1.md:1728` |
| link definition `[i211]` | `v1.md:2342` |

There is no other `#211`. The (P) grep prints `0` on the patched file and `16` on BASE.

## 6. Re-check of carried-over content against 0005

The brief asks Do to re-check whatever it carries over from v4. I re-read each item
against 0005:

- every `unverified` table row (`v1.md:842-858`);
- G1's carried-over paragraphs;
- R6's paragraph;
- E4;
- C13, C44–C48 and C170–C186;
- questions 34 and 35.

The anchors I used:

| Topic | 0005 lines |
|---|---|
| §10.3 staging-only decisions; `s` is a no-op; the S2 group; an omitted row keeps its state | `1648-1659`, `1669-1671` |
| §10.4 `--keep-current`; check inputs; rows become `unverified` | `2213`, `2218-2221`, `2226-2229` |
| §10.4 "resolved together, never one alone" | `2234-2237` |
| §10.4 what the recovery specification must settle | `2248-2255` |
| §18.1 staging-only reapproval; an `m` on a create waits | `3092-3098` |
| §8.2 hard hold; claims; orphan; rebind | `1383-1398`, `1400-1418`, `1420-1490` |

**One observation, not changed.** The brief says "Do changes nothing else in v4's result",
and the human kept v4's table as verified. So I record this one for the human and do not
change it:

- **The cell.** `Status=unverified, Match=search, Orphaned=no, Offer=orphan,
  Decision=match, Same=yes, Edited=no` → **record** (v4's row `v1.md:849`, Offer `any`).
- **The `approved` analogue.** The same cell for an `approved` (or `pending`) row is
  **exit 5** (`v1.md:822`): "the offer `orphan` does not record whether an exemption of
  §8.2 lets `m` choose the row's match" (`0005:1458-1466`). I confirmed both outcomes with
  the checker's `cell_outcomes()`.
- **Why it matters.** The same reasoning applies to an `unverified` `search` row. 0005
  allows `m` on an `unverified` row only as a staging-only decision (`0005:1648-1651`),
  and the exemption question is the same.
- **Reachable, but rare.** Example: a `search` match on an entry Autobook created
  (identity = `autobook-id`). The user removes the `autobook-id`, so the claim is
  orphaned and the review shows the offer `orphan` with that entry's line; the
  fingerprint excludes metadata. The user then restores the id. An `m` on that line is
  then Same `yes`.
- **What the checks see.** (R) cannot see this (the cell is owned), and no pin names it.
- **The fix, if the human wants it.** Split `v1.md:849`'s Offer `any` into:
  - `other` → record, as now;
  - `orphan` → exit 5, with 822's reason and a case.

  The sketch, in the table's 9 columns (Status | Match | Orphaned | Offer | Decision | Same | Edited | Outcome | Cases):

  ```
  -| `unverified` | `search` | `no` | any | `match` | `yes` | `no` | record a reapproval of the match as a chosen one (R1): … | C179 |
  +| `unverified` | `search` | `no` | `other` | `match` | `yes` | `no` | record a reapproval of the match as a chosen one (R1): … | C179 |
  +| `unverified` | `search` | `no` | `orphan` | `match` | `yes` | `no` | exit 5: the orphan the review showed has gone, and the offer `orphan` does not record whether an exemption of [§8.2][s82] lets `m` choose the row's match | <a case, e.g. a variant inside C185> |
  ```

  Cost: one row edited, one row added, and one case variant. That is 1 cell of 3360.
  (T) needs the new row to name a case. I did not make this change because it lies
  outside the re-plan's list. It is a candidate for the human's sign-off or a follow-up.

I found nothing else that contradicts 0005 or the rulings the brief treats as settled.
These are unchanged:

- the K4 create-plus-`m` exit 5, stated as the §18.1-over-§10.3 reading, with question 34;
- the widened *Edited*;
- the 112 `repaired` cells.

## 7. Choices, and the alternatives I ruled out

- **E4: I named both accounts, and did not give X and Y one shared account.**
  - The brief says "the account of X's and Y's other posting … an account" (singular).
    But U1's block (v4) already shows X's line as `Ausgaben:Freizeit` and Y's as
    `Ausgaben:Lebensmittel`.
  - The alternative was to change Y's line to `Ausgaben:Freizeit`. That would change a
    fixture line (`v1.md:1546`) whose 12 hex digits stand for Y's review fingerprint. The
    fingerprint covers the postings (`v1.md:210-212`; `0005:1376-1378`), so a consistent
    edit would also change the line ID `1c3e5a.m3b5d7f9c1e24` and its use in C177
    (`v1.md:1892`). That is at least 2 more lines changed in fixture data other cases
    rely on.
  - Naming both accounts changes 3 wrapped prose lines (`v1.md:1527-1529`) and keeps the
    brief's point. Each account is an expense account and the source account of no E4
    row. C184 names both.
- **G1's refusal anchors are in a new paragraph, not in the bullet.** The brief keeps the
  bullet "by a hard hold in one direction only" unchanged, so the bullet stays as v4 wrote
  it. The anchors and (G1-P) follow the list (`v1.md:951-963`).
- **The reach is per source account, as the brief's reach A′ says, not per account and
  currency.** The variant's create is "in X's currency" (EUR), so C184's second row
  gives exit 5 under either reading. Its amount (−12,00 EUR) and date (2026-09-20) are
  outside X's match window. So the case isolates the reach: a G1 that links rows only
  through a candidate relation would wrongly give exit 0.
- **The variant's destination is `Ausgaben:Haushalt`.** C175 (`v1.md:1890`) already calls
  it an open expense account of E4. I used it instead of `Ausgaben:Freizeit` so the
  create's destination is not confused with X's other account.
- **C179, stale confirm, says "the reapproval gives `3b5d7f` no new revision, so W1 is
  still current".**
  - This makes clear why the result is exit 5 and not exit 3.
  - It follows from the table. The reapproval outcomes (`v1.md:848-850`) record no
    revision, unlike `reject` (`v1.md:847`, "a new revision"), and only a rejection or
    `resolve` bumps one (`0005:1652-1653`, `0005:2229`).
- **C172, chain: the candidate lines are prose inside the row, not a code block.** The
  brief puts the variants inside the existing rows, and E4 stays "U1 only". A table cell
  cannot hold a code block. I wrote no kind letter for these lines, only "a candidate
  line", marked `-`. Their kind is R1's (`v1.md:217-223`), and what a review shows under
  an `unverified` row is otherwise #211's.
- **New row IDs.** `7c9e1a`, `8d0f2b`, `9a1c3e` and `5e7a9c`. I grepped each against
  `v1.md` first, and each had 0 hits. All fixtures stay visibly synthetic, (7): known
  `Aktiva:Bank:*` and `Ausgaben:*` names, invented IDs, round amounts.

## 8. Verification (commands run; the evidence is in `checker-outputs.txt`)

| Check | BASE | BASE + patch |
|---|---|---|
| Precondition `--interim` | 112 problems, all `Match=repaired` (exit 1, ruled) | — |
| (T) `check-decision-table.py` | — | 76 rows, 3360 cells, 0 uncovered, 0 double (exit 0) |
| (R) `check-table-ownership.py --diff` | BASE vs BASE: 448 problems "owned cell still interim" (exit 1) | 560 owned, 448 changed, 0 problems (exit 0) |
| (K) `check-pinned-cells.py` (#205's 9 pins) | 5 of 9 failing (exit 1) | 9 of 9 (exit 0) |
| (8) `check-0005-anchors.py` | — | 14 fragments, 0 unresolved (exit 0) |
| (P) grep | 16 | 0 |
| `interim` on the 76 decide-table rows | 4 | 0 |

- **The gate.** I ran it as `./engine/nox.sh gate`, with `PDCA_WORKTREE` set to the
  worktree, which is `nox -s gate` in the worktree. It passed on the final text: all 8
  sessions succeeded, with 2141 passed, 1 skipped and 15 deselected.
  - typos: OK.
  - docs: `lint_docs: OK`, `docs_links: 179 relative links in 44 Markdown files, 0 broken`,
    `adr_index: 0 problems`.
- **Commit hooks.** The target's hooks (`.pre-commit-config.yaml`) are secret guards only.
  - `gitleaks stdin` over the patched `v1.md` gives "no leaks found".
  - The machine-local-files hook matches no path this patch touches.
  - No formatter applies to Markdown.
- **Re-running the evidence.** `checker-outputs.txt` was written by one shell loop from
  the harness root. To reproduce it, re-run the commands shown in each block from the
  harness root.

## 9. Refuting my own evidence (forced)

- **(a) Genuine red?** Yes for the brief's mechanical criteria.
  - With the patch reverted (that is, BASE): (R) exits 1 with 448 "owned cell still
    interim", (K) fails 5 of 9 pins, the (P) grep prints 16, and `interim` appears on 4
    table rows. All of this is recorded.
  - **But these checks do not bind this iteration's own items.** v4's result passes (T),
    (R), (K) and (8) exactly as v5 does. As the brief says, (G1-R), (D3), (T5) and
    (G1-P) are "left to judgement" and falsifiable by reading:
    - C184's `x` must stay `rejected`; it does, at `v1.md:1899`.
    - "C184, with a second row" must be exit 5; it is.
    - A G1 whose reach is v4's "every `unverified` row" fails the first.
    - A G1 without the one-way refusal fails the second.
  - The removal of v4's wide clause shows only in grep counts (1 → 0), and those are
    proxies. I do not claim them as verification.
- **(b) Production path?** Yes.
  - Each checker parses the deliverable itself, the patched
    `docs/design/specs/review-file/v1.md` in the target worktree.
  - (R) diffs it against `base-v1.md`, whose blob equals `956a92c`'s (hash in block 1).
  - The gate ran in the same worktree.
- **(c) Fixture includes the fault?** Yes.
  - The BASE input carries all four interim rows (448 cells), and the pins include the
    five that fail on BASE.
  - For the re-plan's own fault (v4's unbounded reach), C184's second row is built so
    that the reach is the **only** link. The create is in another amount and outside the
    window, so a G1 that drops either the reach or the one-way refusal gives exit 0 and
    is caught by reading.

## 10. Housekeeping

- **One stray file in `/tmp`.**
  - Early on, my first run of the precondition check wrote its stdout to `/tmp/pre.out`.
    That is a scratch file outside the harness roots, and the rules forbid it. Its
    content is the same as block 2 of `checker-outputs.txt`.
  - I did not delete it, because cleanup is the harness's. Please remove it if it is in
    the way.
  - Every other working file is under the worktree's ignored `.nox/` (`pdca-gate-run*.log`,
    `v4-v1.md`), and none is in `patch.diff`.
- **Nothing was pushed, and no PR was opened.**
- **Dependencies.** The brief's External dependencies were `nox` and `autobook-checkout`.
  Both were present, and Do met no dependency the brief did not name. No NEEDS-HUMAN
  external dependency.
- **C4-verify stays UNVERIFIABLE.** It ships no test, by construction, as the brief says
  for a docs-only change. The harness checkers are the binding record, and the human
  re-runs them deterministically at sign-off.
