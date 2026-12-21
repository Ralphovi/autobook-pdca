# Build notes: issue 199, v4 re-plan (two-stage model + decide table)

Target: `Ralphovi/autobook` @ `main`, built on the folded base
`pdca-integration/main-r55cee063b2cf` @ `2fc4ad5` in the worktree
`/home/eddie/development/autobook/autobook.pdca-wt`. One file changed:
`docs/design/specs/review-file/v1.md`. Unless a line says otherwise, `v1.md:N`
means the folded base and `v1.md′:N` the patched file. `0005:N` means
`2fc4ad5:docs/design/proposals/draft/0005-beancount-ledger.md`.

No test file in the target, as the brief says. The binding check is the bundle
script `check-decision-table.py`, run on the patched tree and left unedited. I
did not copy it into the target.

## 1. What changed

- **R4** (`v1.md:637-639` → `v1.md′:647-845`), written in this order:
  - the intro;
  - **Precedence**, five steps, stated once (`v1.md′:658-673`);
  - **Stage 1**: K1's `a`/`s` abort under offer `orphan`, then the decoding
    table (`v1.md′:675-693`). Its header is deliberately not the pinned one;
  - **Stage 2**: the column definitions and four defined terms (*the
    approval*, *the withdrawal*, *the rebind*, *the group rejection*), the
    pause sentence, then the pinned 57-row decide table (`v1.md′:743-801`);
  - **File-level rules** G1 and G2 (`v1.md′:803-822`), plus the note that
    R1's two-`m` rule stays in stage 1;
  - **What `review-file` writes for a row decided before**: `held_match`,
    pre-marking and the pause comment (`v1.md′:824-843`);
  - an *Observable* line that points to the Cases column.
- **R6 `unverified`** (`v1.md:747` → `v1.md′:958-961`): one paragraph that
  points to the table's `unverified` rows and to G1.
- **E4** inline between E3 and E5 (`v1.md′:1208-1238`), with synthetic names
  and illustrative S2 lines.
- **42 new cases**: C13, C14, C24–C34, C44–C48 and C116–C139, each marked
  R4 or R6. They sit in numeric order after `v1.md:1064`, `:1073`, `:1082`
  and `:1149`.
- **Open questions**:
  - Q12 is rewritten in place as the pre-marking choice (`v1.md:1190-1197`),
    so its number stays and the references to questions 13, 22 and 23 still
    hold;
  - Q24, Q25 and Q26 are added after `v1.md:1279`: applied rows are not
    pre-marked; the repair withdrawal restores `applied` where §10.3 says
    `pending`; an `unverified` pre-mark removed records nothing. Q26 refers
    to tracker issue 199 only as "the issue that asked for R4", without its
    number;
  - the left-open bullet on the proposed automatic match (`v1.md:1300-1311`)
    is removed.
- **Links**: added `[s104]` (`#104-idempotency`) and `[s182]`
  (`#182-s2-the-units-side`); removed `[i199]`.
- **Unchanged**: `docs/design/specs/README.md`, since the status stays
  `draft`.

## 2. Permitted amendments made (criterion C), with base lines

| Amendment | Where (`v1.md` on `2fc4ad5`) | What |
|---|---|---|
| A1 | `:526` (JSON), `:537` (member table), `:579-581` | Added `"held_match": null` before `"approved"` and a `held_match` member row. The write-once sentence now names `held_match`. |
| A2 | `:134-136` (*Conventions*, `fx_confirmation`), `:237` (Fields status row), `:319-321` (`m` paragraph), `:325-328` and `:329-331` (abort bullets), `:337` (`;` → `.`), `:338-342` (two row-state bullets → one pointer sentence, `v1.md′:346-348`), `:356-360` (deferral sentence replaced, `v1.md′:363-367`), `:560-562` (R3 `fx_offered`) | `m` is legal on the line `held_match` names with `chosen`/`rebound` under `no_chosen_match` and `fx_confirmation`. The proposed automatic match is read from `held_match` `search`. |
| A3 | `:696-699`, `:712` (R5 *Keeping and replacing it*) | `review-file` writes no `u` under a pre-marked row. A `-` there ends no coverage, and only the user's `u` adds to the judgement (C139). |
| A4 | `:146-147` (*Conventions*, Abort) | One sentence: the parse judges by the file and its record only; live-state rules are `decide`'s under the writer lock (R4), and they also refuse with exit 5. |
| A5 | `:41-42` (+ blank line), `:809-811`, `:1333` | Removed the deferrals and the `[i199]` definition. |
| A6 | `:614-618` (R3 *A destination typed over*) | Scope clause plus "On any other row, R4 decides (C132)". The scope is wider than briefed; see deviation D1. |
| A7 | `:51`, plus one sentence after `:61` | "Pre-marking with `a`". The re-review `m` is R4's. |

Nothing else in R1, R2, R3, R5, R6-FX/no-create, *Conventions*, E1–E3, E5 or
C1–C115 changed. The `git diff 2fc4ad5` hunk list shows only the lines above
plus the R4/R6/E4/case/Open-question/link insertions.

## 3. Check outputs (red → green)

**(T) checker**, `python3 -I …/issue_199/check-decision-table.py docs/design/specs/review-file/v1.md`:

- base (`git show 2fc4ad5:… | checker /dev/stdin`):
  `FAIL: expected exactly one table with header Status | Match | Orphaned | Offer | Decision | Same | Edited | Outcome | Cases, found 0`, exit 1;
- patched: `57 rows, 3360 cells: 0 uncovered, 0 with more than one outcome`,
  exit 0.

**(P)**: `grep -c "#199\|i199"` gives 8 on the base and 0 when patched. A scan
for "next revision", "later revision", "not yet specif" and "come with the
next" finds nothing.

**(8) anchors**, `check-0005-anchors.py v1.md 0005.md`: `13 fragments, 0
unresolved`, exit 0. That is 11 fragments on the base plus `#104-idempotency`
and `#182-s2-the-units-side`.

**(6) gate**, `./engine/nox.sh gate` from autobook-pdca with
`PDCA_WORKTREE` set, on the final tree: `gate`, `fmt`, `lint`, `types`,
`test-3.14`, `licences-3.14`, `typos` and `docs` all succeed ("Ran 8 sessions
in 49 seconds"), exit 0. `nox -s docs` alone reports: lint_docs OK,
docs_links "178 relative links in 44 Markdown files, 0 broken", adr_index
0 problems.

**Commit hooks.** The target's `.pre-commit-config.yaml` runs a secret guard
(a machine-local-file block plus gitleaks). Running
`gitleaks stdin --redact --ignore-gitleaks-allow -c <git-dir>/secret-guard-gitleaks.toml < v1.md`
gives "no leaks found". The path is not machine-local. The repo has no
formatter hook for Markdown.

**C4-verify** is UNVERIFIABLE by design: the patch is docs-only
(`engine/scripts/run-verify.sh:149`/`:156`, autobook-pdca @ `6e6e302`).

## 4. Refuting my own test

**(a) Genuine red? Yes.**
- With the fix reverted (base `2fc4ad5` piped to the checker), it exits 1
  with "found 0".
- Four mutants of the patched file, each piped through stdin with no file
  written, also exit 1:
  - dropping the chosen/rebound withdrawal row: 32 cells uncovered;
  - widening the orphaned no-op row to Orphaned `any`: 32 cells with two
    outcomes;
  - deleting `C139` from *Cases*: "case(s) ['C139'] not in the Cases table";
  - "withdraw it" as an Outcome: invalid-prefix error.

**(b) Production path? Yes.** The checker reads the real patched
`docs/design/specs/review-file/v1.md` in the worktree, the exact file the
patch changes. It is not a copy, and the script is the harness's pinned
original. The anchor check and `nox -s docs` also run on that file.

**(c) Fixture includes the fault? Yes.** The checker enumerates every one of
the 3 360 cells of the pinned domains; nothing is curated out. Combinations
staging cannot hold are rows of their own (`unreachable` plus a reason) or
covered by wider rows; none is left out. On top of that I ran a check in
memory, writing no file: an independent model of the settled decisions
(K1–K4, a–f, 5–8, G1, written separately from the rows) against the table
over all 3 360 cells. It found 0 mismatches. Cells the model treats as
impossible by definition were don't-care: `Same` `yes` on `pending`,
Orphaned `yes` on a row with no claim, an edited omitted row. The model is
my own reading of the brief, so this shows the table is internally
consistent with that reading. Whether each outcome is *right* is left to
sign-off (brief, *Falsifiability*).

## 5. Settled decision → table row / rule / case

Table rows are listed by their outcome text.

- **K1**: stage 1 (`v1.md′:677-680`); `unreachable` rows. Case C13.
- **K2**: G2, plus the chosen-match/confirm rows for `skipped`/`rejected`
  and for an `approved` create. Cases C25, C119, C121, C122.
- **K3**: the 9 `applied` rows. Cases C123, C124, C127–C129.
- **K4**: the `unverified` rows. Cases C130–C134.
- **(a)**: applied, `create`, Same `no` → exit 5; `confirm`, Same `yes` →
  no-op. Case C129.
- **(b)**: approved `match`, Same `yes` → the approval alone; unverified,
  Offer `orphan`, Same `yes` → no-op. Cases C32, C134.
- **(c)**: approved chosen/rebound orphaned → keep no-op, reject recorded,
  the rest exit 5. Cases C33, C34.
- **(d)**: A4 and R4 stage 2. G1's conflict and the unverified typed-over
  case are stage-2 aborts. Cases C132, C137.
- **(e)**: unverified, Edited `yes`. Case C132.
- **(f)**: the pause sentence and precedence step 5. Cases C46, C47, C48.
- **5**: R4 *Pre-marking* and `held_match`. Cases C27–C30, C125, C131.
- **6**: R4 *The pause*. Cases C46, C47, C48, C116.
- **7**: applied/orphan/`orphan` rows; the `repaired` rows. Cases C123–C126.
- **8**: G1. Cases C135, C136.
- **G1**, **G2**: the file-level rules. Cases C135, C137 (G1); C25, C138 (G2).
- **A1–A7**: §2 above. Cases: A1 C14, C27; A2 C28, C31; A3 C139; A6 C132;
  A7 C27.

## 6. Deviations and judgement calls (please look at these at sign-off)

- **D1. A6's scope is wider than briefed.**
  - **The conflict.** The brief limits R3 `v1.md:614-617` to rows "that are
    not unverified", and says that for every other status the table agrees
    with R3. But K3 owns every `applied` cell and sends `create`/`confirm`
    to exit 5. (c) sends `create` on an orphaned approved row to exit 5. A
    rebound row's `create` is also exit 5, because withdrawing the rebind
    would restore an orphan, and an orphaned row takes only `m` or `x`
    (`0005:1442-1443`).
  - **Size.** Counting the patched table, 60 reachable cells would have R3
    saying "queue with the edit" while the table says exit 5. All of them
    are `applied`, rebound/repaired or orphaned × `create`/`confirm` ×
    Edited `yes`. The binding settled decisions K3 and (c) sit on one side
    of the conflict, and §18.1 does too (`0005:3354-3355`).
  - **What I did.** I limited R3's sentence to rows that are not
    `unverified` or `applied`, hold no rebind and are not orphaned, and
    pointed every other row to R4. Under that scope the count is 0.
  - **Cost.** One clause inside the A6 sentence (`v1.md′:622-630`).
  - **Rejected alternative.** A6 worded as briefed leaves those 60 cells
    contradicted by unamended prose, which (O) forbids.
- **D2. K4 and (b) overlap.** The cell is `unverified`, not orphaned, `match`
  with Same `yes`. K4 says reapproval; (b) says no-op for the replay of the
  orphan file. I split it by Offer: `orphan` → (b)'s no-op, `other` → K4's
  reapproval.
- **D3. An approved `search` row whose claim is orphaned, saved `?` or
  omitted.** I record the withdrawal: `pending`, with the search match and
  its orphaned claim kept. (c) covers only chosen/rebound. A `search`
  withdrawal drops no claim, so §10.3's "returns to `pending`"
  (`0005:1665`) applies unchanged (C45).
- **D4. `m` on a row that is no longer orphaned, under Offer `orphan`.** This
  happens when the user restored the entry between review and `decide`. A
  `pending` row, or an `approved` row whose match is none/search/chosen,
  gets the chosen match after G2. That follows R1 `v1.md:344-346`
  ("otherwise `chosen`") and K2's "recorded if the claim is free", which
  `skipped`/`rejected` rows must follow under any offer. The more cautious
  alternative is exit 5 ("the orphan the review showed is gone; take a new
  review"). It would cost 3 more rows and a new exit reason. Your call.
- **D5. Orphaned `unverified` row, Offer `orphan`, `match`, Same `yes`.**
  This is a replay after the rebound entry was edited again. I made it
  exit 5, for (c)'s reason: the fingerprint must still match at `decide`
  (`0005:1466-1472`). K3 makes the `applied` analogue a no-op, but K4 does
  not settle this cell.
- **D6. Orphaned `unverified` row, Offer `other`, `create`** → exit 5. K4
  names only `confirm`/`match`; I applied the same orphan rule.
- **D7. `pending` row with an orphaned claim, Offer `other`.** `create`,
  `confirm`, `match` and `skip` → exit 5; `keep` → no-op; `reject` →
  rejected. That is (c)'s rule extended to `pending`, per §8.2's "nothing
  else is accepted for an orphaned row" (`0005:1442-1443`).
- **D8. The rebind's `human_correction`.**
  - On an `approved` or `unverified` row already rebound or repaired, it is
    kept whole. Point 7 says this for a repair rebound again; I applied it
    to C34 and C134 too.
  - On an `applied` row it is overwritten with the pre-repair state, so the
    repair's withdrawal can restore `applied`.
  - The rebind keeps the former `match_source` as well, so the withdrawal
    can restore it. That is my reading of §8.2's "The old value is kept in
    `human_correction`" (`0005:1453`), and it is what makes `pending` with
    `rebound` unreachable.
- **D9. `held_match` with `search`.** It is written for the automatic trade
  match, and only where its line stands for the entry alone (R2). That is
  the same condition point 5 sets for pre-marking. Where that fails, `a`
  decodes as a create, which agrees with R2 `v1.md:405-407` ("`a` creates
  over all").
- **D10. Typed-over destination (R3EDIT) on an `approved` row.** It includes
  the withdrawal: a chosen match is cleared and a search match kept, so no
  `pending` row keeps a chosen claim (§10.3, "decided by this file alone",
  `0005:1666-1667`).
- **D11. G2 also covers the approval-only `match` and the `unverified`
  reapproval of a match.** This follows the base R1 bullet `v1.md:338-340`
  that A2 turns into a pointer: §8.2 checks a chosen match's conditions at
  `decide` (`0005:1466-1472`).
- **D12. C27 fixes how to read E1's `4b7a10` before C1.** It was `pending`
  with an edited `search` match, so C1's rebind is not a repair. Later
  cases read C1 the same way. C44 holds under either reading.
- **D13. *Conventions* item 6 left as is.** It says `no_chosen_match`
  "offers … except `m` (R1)". A2's mirror list names only the
  `fx_confirmation` item and R3's `fx_offered` paragraph. Item 6 defers to
  R1, which now carries the pre-mark exception. A reviewer may want item 6
  to say it too, but the brief does not permit that amendment.
- **D14. The R4 *Observable* line points to the Cases column.** It states
  no outcome, so the text the patch adds to R1–R6 stays within (O).

**Size.** `patch.diff` is 61 228 bytes; v3's was 64 705, so this is 5%
smaller. Of the 41.2 KB added:

| Part | Size |
|---|---|
| Decide table (57 rows) | 12.4 KB |
| 42 new cases | 12.9 KB |
| R4 prose | 8.1 KB |
| E4 | 1.7 KB |
| Amendments and Open questions | ≈6 KB |

The guidance hoped for clearly smaller. What drives the size:
- the table's row count comes from the 3 360-cell partition, unreachable
  cells included;
- the case count comes from (S) and (T): a case per settled decision and per
  non-unreachable row.

## 7. Filesystem note

On the first gate run I redirected nox's stderr to `/tmp/.nox-gate-unused`.
That is outside the harness roots, and it was a mistake. The file holds only
nox session logs; no secrets, no ledger data. Per the harness rules I did
not delete it. Please remove it.

## 8. NEEDS-HUMAN

No external dependency was missing. The base toolchain, python3, nox and
gitleaks, was enough, so there is no marker. The only open item is the
brief's own "left to judgement": whether each cell's outcome is right. §6
lists the cells where I chose between readings.
