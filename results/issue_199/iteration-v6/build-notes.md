# Build notes: issue 199, iteration 6 (v5's decide table kept; fixes 1–4 and the human's decisions 5–9 made)

These notes are withheld from the reviewer; they are for the human at sign-off.

- **Target:** Ralphovi/autobook @ main, at the folded base `2fc4ad5` (`pdca-integration/main-r55cee063b2cf`).
- **Worktree:** `/home/eddie/development/autobook/autobook.pdca-wt`.
- **Line references:**
  - `v1.md:N` is the base file, `2fc4ad5:docs/design/specs/review-file/v1.md`.
  - `v1.md′:N` is the patched file in the worktree.
  - `0005:N` is `2fc4ad5:docs/design/proposals/draft/0005-beancount-ledger.md`, which this patch leaves unchanged (`git diff --stat 2fc4ad5 -- <0005>` is empty).

## 0. Starting point, scope and the result

- **Starting point.** The carry-forward says: "Keep the v4/v5 decide-table shape … do NOT rebuild. Make only the targeted fixes and human decisions below."
  - `iteration-v5/patch.diff` applied cleanly to `2fc4ad5`, so I started from it.
  - This iteration changes v5 in 35 hunks (+109/−64 lines; v5's 1641 lines become 1686). I computed that in memory: base plus the v5 hunks, diffed against the final file.
  - Every hunk serves fixes 1–4 or decisions 5–9 (§1). The rest of v5 is unchanged.
- **Files.** Only `docs/design/specs/review-file/v1.md` changes. Against the base: 1 file, +419/−66, 1333 → 1686 lines.
- **`patch.diff`.** 697 lines, 28 hunks, from `git diff 2fc4ad5 -- docs/design/specs/review-file/v1.md`.
  - `git apply --cached --check patch.diff` → exit 0. The worktree index holds the base blob (`git diff --cached --quiet 2fc4ad5` → 0), so this checks the forward apply against the base.
  - `git apply --check -R patch.diff` on the patched tree → exit 0.
- **Test.** The brief's *Test file* is "none in the target". The patch is docs-only, so C4-verify is UNVERIFIABLE by design (`engine/scripts/run-verify.sh:149`/`:156`, autobook-pdca @ `6e6e302`).
  - The binding deterministic check is `results/issue_199/check-decision-table.py` (criterion T). I ran it from the bundle on the patched tree; it was never copied into the target or edited. Its output is in §3.
- **Decide table.** 59 rows (v5 had 57).
- **New cases.** C143–C148.

## 1. The carry-forward, item by item

### Fix 1: R5's pre-mark wording (the R4/R5 contradiction)

- **Before.** v5's R5 said "Under a row it pre-marks with `m` (R4) it writes `-` on every line". R4 writes `m` on the match's line, so the two rules contradicted each other.
- **Now.** `v1.md′:941-944` reads: "Under a row whose review record's `held_match` names a line with `chosen` or `rebound` (R4), it writes `-` on every line but the one it pre-marks with `m`, since `u` beside `m` aborts (R1)."
  - It is keyed on the record's `held_match`, not on the pre-mark. So it also covers decision 8's unmarked row: every line `-`, and the user may type `m` there (C145).
  - The A3 sentence at `v1.md′:960-963` ("a `-` on a judgement line ends no coverage", C139) is keyed the same way.
- **Consistency.** R4 *Pre-marking* (`v1.md′:857-861`: "`?` on the row line and no `u` under the row (R5), and write `m` on that line") now agrees with R5.
- **Cases:** C139, C145, C146.

### Fix 2: E4 gets a reachable `unverified` setup; C141 reaches stage 3

- **E4's intro** (`v1.md′:1251-1255`) now follows `resolve BATCH --keep-current` with failed batch assertions:
  - "every row of the batch becomes `unverified`" (`0005:2223-2227`);
  - "its revision is incremented" (`0005:2229`);
  - "It keeps its claim" (`0005:2230-2231`).
  - The read-back attribution is gone.
- **`5e6f70`** (`v1.md′:1259-1265`) is "rebound by the batch's file" and "No statement has re-proposed it since that file, so `review-file` pre-marks its match, with a comment above it". This ties E4 to decisions 8 and 9. The comment line is in the listing at `v1.md′:1278`.
- **Why v5's C141 failed.** It typed over the trade line `f8a0b2`. `0005:3703-3705` says "another account typed over the clearing account aborts the parse", so it could stop at stage 1.
- **The new C141** (`v1.md′:1483`) adds `d3e5f7` to the batch:
  - It is the purchase's fee line on `Aktiva:Broker:Verrechnung`, booked to `Ausgaben:Gebuehren`.
  - It is one of the trade's cash rows. Fees are booked "on the cash side or in the trade" (`0005:3423-3426`), and "a trade and its settlement rows are resolved together, never one alone" (`0005:3476-3477`; `0005:2234-2235` in §10.4). So `resolve`, and therefore G1, takes it along with `c2d4e6`.
  - The file marks `x` on `c2d4e6` and leaves `d3e5f7` at `?` with its account typed over to `Ausgaben:Sonstiges`; a second file uses `s` instead.
  - Stage 1 accepts both files. `d3e5f7` is not a trade line, so it has no fixed clearing destination, and the account typed over is an open EUR expense account.
  - At stage 3, `d3e5f7`'s own cell is exit 5 (`v1.md′:795` for `keep`, `:796` for `skip`). `c2d4e6`'s cell is the group rejection (`:794`). Step 4 never replaces a member's own exit 5 (`v1.md′:675-678`; G1 `:829-830`).
  - Expected outcome: exit 5, no staging change. The cell probes in §3 confirm these three cells.

### Fix 3: an `approved` `search` row with `match` and Same=yes goes to the `chosen` outcome

- **Before.** v5's row `:770`, `approved | any | no | any | match | yes`, gave "record the approval alone … the same choice, or the same rebind, seen again ([§8.2])" for Match `search` too. So `m` on the proposed match kept `match_source` `search` on an `approved` row but gave `chosen` on a `pending` one. The outcome depended on the row's history.
- **Now:**
  - Row `v1.md′:773` is `approved | none, search | no | any | match | any | any` → "record the chosen match (R1) … `match_source` `chosen`" (C26, C119).
  - The same-choice row `v1.md′:776` is narrowed to `chosen, rebound, repaired` (C28, C32, C125).
- **The §8.2 citation** now sits only where §8.2 says it:
  - "the same choice seen again is a no-op or that row's approval, as for a rebind below" (`0005:1462-1465`);
  - "the same rebind seen again" (`0005:1473-1478`).
  - §8.2 says nothing about `m` on a `search` match, so row 773 does not cite it.
- **C26** (`v1.md′:1368`): its second outcome is now "a chosen match on the same entry, `match_source` `chosen`, with the approval".
- **Merged cells.** `none` with Same=yes is merged into row 773. With no `matched_entry`, Same cannot be `yes` there, so that outcome is moot.

### Fix 4: precedence step 0

- **Step 0** (`v1.md′:667-669`): "The writer lock, then the refusal while a batch journal exists (exit 4) and the version gate (exit 3), as [§10.3] and [§10.4] define them (C148)."
- **Follow-on edits.**
  - Step 4 now names "G1 to G3" (`:675`).
  - Step 5 says "steps 0 to 4" (`:681`).
  - `:683` reads "Nothing from the file is recorded unless steps 0 to 4 pass".
- **Sources in 0005.**
  - `decide` "takes the same lock, and refuses while a batch journal exists (§10.4)" (`0005:1679-1680`).
  - Lock failure is exit 4 (`0005:2343-2349`, §10.6).
  - The version gate is exit 3 (`0005:1633-1637`).
  - 0005 does not name an exit code for `decide`'s journal refusal. Exit 4 is the carry-forward's. It fits 0005's exit-4 class (`0005:278`) and the interrupted-batch exit (`0005:2210-2211`).
- **Case C148** (`v1.md′:1490`): E4 decided while another `apply`'s journal exists gives exit 4, nothing recorded, before stage 1.

### Decision 5: the wider A6 exemption (accepted)

- **The rule.** R3 *A destination typed over* (`v1.md′:603-612`) applies only to a row that is `skipped` or `rejected`, or `pending`/`approved` with neither a rebind nor an orphaned claim. On every other row, `unverified` and `applied` included, R4 decides. It now cites C31, C33, C132, C140 and C147.
- **New C147** (`v1.md′:1489`):
  - After C28, `a` with a search-changing edit on the `approved` rebound row gives exit 5 (row `:782`).
  - The same file after C127's `apply` (the row now `applied`) gives exit 5 (row `:809`).
  - Rows `:782` and `:809` cite C147.
- **Where it is listed.**
  - In §2 below, as A6 (widened per decision 5).
  - In the spec, the amended R3 text itself states the scope. The spec has no changelog section, and a draft "may change in place" (`v1.md′:1047`). So "list it in the spec" is met by the rule text naming exactly which rows it covers; I added no history prose. (The brief's own amendment list is Plan's document, not mine to edit.)

### Decision 6: `held_match` `null`, a live `search` match and `a` → exit 5

- **New file-level rule G3** (`v1.md′:839-845`):
  - A `create` on a row whose match is `search` at `decide` turns the file into exit 5, unless the record's `held_match` names a line with `search`. Only then is the create R1's create over that match.
  - Supporting edits: step 4 lists G1–G3 (`:675`); the two create rows point to G3 (`:766`, `:767`: "G3 checks a create on a `search` match"); R1's *automatic trade match* paragraph points to G3 (`:364-366`).
- **C143** (`v1.md′:1485`) has two variants:
  - **(1) The twin.** After C6 the user copies P by hand. The next review shows P and its copy on one line with the number 2 (R2), so `held_match` is `null`. That review saved with `a` gives exit 5.
  - **(2) A review written while the row was a create** (between C7 and C25), saved with `a` after C25, also gives exit 5.
  - Both keep the match on P and its claim.
- **Why a step-4 rule** (J2 in §6).
  - **Stage 1 cannot do it.** The brief's invariant is that the file and its record decode "without reading the row's live state" (brief:55), and a `null` `held_match` does not reveal that the row now holds a `search` match.
  - **A table row cannot do it either.** R1's create over the match (`a` plus `u`, `held_match` `search`) and a `held_match`-`null` `a` land in the same cell (Match `search`, Decision `create`). The checker pins the axis domains, so no axis can split them. Making that cell exit 5 would break child-1's C7 ("a create; `matched_entry` cleared"), which (C) freezes.
  - Step 4 may turn the file into exit 5 (criterion O), so G3 is the one place left.
- **Net effect.** Nothing is recorded, and no create ever clears the match: decision 6 as settled.

### Decision 7: withdrawing a repair restores the row only when its claim is not orphaned

- **Split.** v5's single row `:760` (`approved | repaired | any | any | keep, omitted`) is now two rows:
  - `v1.md′:764`, `Orphaned no`: record the end of the repair; "the claim held before the repair is orphaned again" (C125).
  - `v1.md′:765`, `Orphaned yes`: "exit 5: ending the repair would drop the row's orphaned claim, and no withdrawal drops an orphaned claim ([§8.2])" (C144).
- **C144** (`v1.md′:1486`) starts after C123. The user edits the entry of `4b7a10.m71d2e05c9a4b` (as C126 does), so the claim is orphaned. The next review saved as written, and the same review with `4b7a10`'s lines deleted, both give exit 5.
- **OQ 25** (`v1.md′:1627-1637`) is narrowed: the repair is restored "while the row's claim is not orphaned. While it is, the decide table refuses the file …". See J3 for the `?` consequence.

### Decision 8: pre-mark an `unverified` row only if it has not been re-proposed since its last approval

- **The rule** is in R4 *Pre-marking* (`v1.md′:857-872`):
  - The exception is "an `unverified` row that `propose` re-proposed after its last approval, as it does for a later statement with a changed memo: [§18.1] invalidates that approval, and the row needs a fresh one".
  - "`propose` MUST then set the row's `approved` to `null` in every review record (R3)."
  - "The new revision `resolve` gives a row it leaves `unverified` is not a re-proposal ([0005 §10.4])."
  - "`review-file` pre-marks an `unverified` row only while a review record holds its approval. Otherwise it writes `-` on that line, so the fresh reapproval is an `m` the user types there (C145)."
- **Why this works.**
  - `held_match` still names the line, so a typed `m` stays legal under `no_chosen_match` (R1 `v1.md′:325-327`).
  - A typed `m` is the "fresh, staging-only reapproval" of `0005:3093-3096`: row `:797`, the row staying `unverified`.
- **Sources in 0005.**
  - A changed memo re-proposes the row; an `unverified` row "keeps its entry, but its old approval is invalidated and it gets a new revision" (`0005:3080-3096`).
  - "a re-proposal of a row increments its `revision`" (`0005:1640-1641`).
  - `resolve` gives the row a new revision "so no old review can book it" (`0005:2229`).
- **Where else it appears.**
  - C145 (`v1.md′:1487`) is the requested C130 variant: E4 plus a later statement with memo `ZETA MARKT IMBISS`.
  - Rows `:792` and `:797` cite C145.
  - OQ 12 (`v1.md′:1531-1539`) gained one sentence.
  - R3 already lets `approved` change after the review is written (`v1.md′:588-590` freezes only `offer`, `lines`, `shown` and `held_match`). So `propose` nulling it fits R3 as amended.
- **How I read "revision change":** see J1. It is the one reading I most want confirmed.

### Decision 9: approved as written, plus the comment

- **As written.**
  - Refuse a replay after the claim is orphaned: rows `:780`, `:781`, `:783` (C33, C34, C45).
  - OQ 24 (`v1.md′:1622-1626`): applied rows are not pre-marked.
  - OQ 25 (`:1627-1637`), narrowed by decision 7.
  - OQ 26 (`:1638-1643`): it gained ", and a comment above the row says so".
- **The addition** is R4 bullet *A pre-marked `unverified` row* (`v1.md′:873-877`).
  - Above the row line of each `unverified` row it pre-marks, and above the row's other comment lines, `review-file` MUST write a `#` line. That line tells the user what the decide table gives for the row with that `m` cleared. Its wording is free, and the parser takes nothing from it.
  - I wrote it as a pointer to the table, not as an outcome, to keep (O): an added sentence must not state a cell's outcome.
  - The E4 listing shows the wording the human asked for, "`#   unverified: clearing this m records nothing; the match stays until resolve`" (`v1.md′:1278`). C146 (`v1.md′:1488`) pins it, and C145 pins its absence on a re-proposed row.

## 2. Permitted amendments made (criterion C), with base lines

Child-1's R1, R2, R3, R5, the R6 FX/no-create part and *Conventions* are otherwise unchanged. **The patch removes or rewrites no base case row:** `patch.diff` has no `-| C…` line. Every case row it touches is one it adds, in the numbers the brief left free: C13, C14, C24–C34, C44–C48, then C116–C148. This iteration's case edits are to v5's own additions (C26, C141) plus the new C143–C148.

| | Base line(s) `v1.md:` | Patched `v1.md′:` | What |
|---|---|---|---|
| A1 | inserted after `:525` (JSON) and after `:536` (member table); `:579-581` | `:532`, `:544`, `:588-590` | `"held_match": null`; the `held_match` member row; `held_match` in the write-once sentence. **v6 wording (decision 8):** the member row says `chosen`/`rebound` name "a match an earlier `decide` recorded (R4, *Pre-marking*)", not "the pre-marked line", because a re-proposed `unverified` row keeps the line in `held_match` unmarked. |
| A2 | `:131-136` (*Conventions*, `fx_confirmation`); `:237` (*Fields* status row); `:320-321`; `:325-331` (the two offer bullets); `:338-342` (the two row-state bullets become one pointer); `:350-360` (the *automatic trade match* paragraph); `:559-562` (R3 `fx_offered`) | `:131-139`; `:241`; `:324-327`; `:331-338`; `:346-348`; `:356-366`; `:566-571` | `m` is legal on the line `held_match` names with `chosen`/`rebound` under `no_chosen_match` and `fx_confirmation`; the proposed match is read from `held_match` `search`; the row-state aborts are R4's. **v6:** the same decision-8 wording change, and the paragraph points to G3 (`:364-366`). |
| A3 | `:694-699`, `:712` (R5 *Keeping and replacing it*) | `:939-947`, `:960-963` | No `u` under such a row, and a `-` there ends no coverage. **v6:** fix 1; both sentences are keyed on `held_match`. |
| A4 | after `:147` (*Conventions*, *Abort*) | `:149-151` | One sentence: stage 1 judges by the file and its record; rules that need live state are `decide`'s, under the writer lock (R4); both exit 5. |
| A5 | `:41-43` (*Scope*), `:809-811` (*Conformance*), `:1333` (`[i199]` definition) | removed | The deferrals and the link are removed. The other base `#199` lines are the slots this brief fills: `:360` (A2), `:639` (R4), `:747` (R6), and the closed open questions `:1190-1197` (12) and `:1300-1311` (automatic match). |
| A6 | `:594-598` (R3 *A destination typed over*, end of its first paragraph); `:600-621` are byte-identical to the base | `:603-612` | A scope sentence plus a pointer: on an `unverified` or `applied` row, or on a `pending`/`approved` row with a rebind or an orphaned claim, R4 decides. **Wider than the brief's literal A6. The human accepted it on 2026-12-12 (decision 5).** C147 added. |
| A7 | `:51`; one sentence after `:62` | `:48`; `:60-61` | The row becomes "Pre-marking with `a`"; the re-review `m` on a recorded `chosen`/`rebound` match is R4's. |

## 3. Evidence (outputs pasted verbatim, all on the final tree)

### (T) The binding checker

```
$ python3 -I results/issue_199/check-decision-table.py docs/design/specs/review-file/v1.md
59 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit=0
$ git show 2fc4ad5:docs/design/specs/review-file/v1.md | python3 -I …/check-decision-table.py /dev/stdin
FAIL: expected exactly one table with header Status | Match | Orphaned | Offer | Decision | Same | Edited | Outcome | Cases, found 0
exit=1
```

### Mutants of the final file (in memory, piped to the checker; no file written)

```
[v5 post-image] exit=0 :: 57 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
[v6 (this patch)] exit=0 :: 59 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
[M1 repaired-keep row widened to Orphaned any] exit=1 :: 59 rows, 3360 cells: 0 uncovered, 16 with more than one outcome | overlap (table lines [764, 765] ) …
[M2 same-choice row widened to Match any] exit=1 :: 59 rows, 3360 cells: 0 uncovered, 8 with more than one outcome | overlap (table lines [773, 776] ) …
[M3 case C143 dropped] exit=1 :: … | error: line 766: case(s) ['C143'] not in the Cases table
[M4 orphaned-repaired exit-5 row dropped] exit=1 :: 58 rows, 3360 cells: 16 uncovered, 0 with more than one outcome …
[M5 decision 7 reverted to v5 shape (one row, restore outcome)] exit=0 :: 58 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
```

M5 is there for honesty. The checker binds the partition and the case references, not the outcomes. A table that is complete but wrong, such as v5's on decision 7, still passes (brief, *Falsifiability*: "Left to judgement: whether each cell's outcome is *right*"). For the outcomes this iteration changes, the evidence is the cell probes below.

### Cell probes, v5 against v6

The probes reuse the checker's own `cells`/`DOMAINS`/`AXES` through `runpy`. Each probe matched exactly one row in each version.

| Probe (Status, Match, Orphaned, Offer, Decision, Same, Edited) | v5 | v6 | |
|---|---|---|---|
| fix 3 / C26: approved, search, no, other, match, yes, no | `:770` record the approval alone … same choice seen again | `:773` record the chosen match … `match_source` `chosen` | CHANGED |
| dec 7 / C144: approved, repaired, **yes**, orphan, keep, no, no | `:760` record the end of the repair | `:765` exit 5 | CHANGED |
| dec 7 / C144: the same, `omitted` | `:760` record the end of the repair | `:765` exit 5 | CHANGED |
| dec 7 / C125: approved, repaired, no, other, keep, no, no | `:760` … "its claim is orphaned again" | `:764` … "the claim held before the repair is orphaned again" | wording |
| dec 6 / C143: approved, search, no, other, create, no, no | `:761` record the create | `:766` record the create …; G3 checks a create on a `search` match (then G3: exit 5) | CHANGED |
| fix 2 / C141 `d3e5f7`: unverified, none, no, other, keep, no, **yes** | `:789` exit 5 | `:795` exit 5 | same cell, case added |
| fix 2 / C141 `d3e5f7`: unverified, none, no, other, skip, no, yes | `:790` exit 5 | `:796` exit 5 | same |
| fix 2 / C141 `c2d4e6`: unverified, none, no, other, reject, no, no | `:788` group rejection (G1) | `:794` group rejection (G1) | same |
| dec 8 / C145: unverified, rebound, no, other, keep, no, no | `:786` no-op | `:792` no-op | same |
| dec 8 / C145: unverified, rebound, no, other, match, yes, no | `:791` reapproval | `:797` reapproval | same |
| dec 5 / C147: approved, rebound, no, other, create, no, yes | `:776` exit 5 | `:782` exit 5 | same |
| dec 5 / C147: applied, rebound, no, other, create, no, yes | `:803` exit 5 | `:809` exit 5 | same |

The "same" rows are expected:
- Fix 2 corrects C141's setup so it reaches these cells.
- Decision 8 is a `review-file` rule. It changes what the file shows, not what a decoded decision does.
- Decision 5 accepts what v5's cells already did.

### (P) No deferral remains

```
$ grep -c "#199\|i199" docs/design/specs/review-file/v1.md        → 0   (base: 8)
$ grep -n -i -E 'next revision|later revision|not yet specif|come with the next|comes with the next|specified in the next|deferred to|a later version' v1.md
  → no match (base: 6 matching lines)
```

### (8) Anchors

```
$ python3 -I results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md docs/design/proposals/draft/0005-beancount-ledger.md
13 fragments, 0 unresolved      exit=0     (base: "11 fragments, 0 unresolved", exit 0)
```

This iteration adds no new fragment. `[s104]` (`#104-idempotency`) was already used by v5.

### (6) The gate, run the project's way

`cd autobook-pdca && PDCA_WORKTREE=/home/eddie/development/autobook/autobook.pdca-wt ./engine/nox.sh gate`, on the final tree:

```
nox > Ran 8 sessions in 48 seconds:
nox > * gate: success
nox > * fmt: success
nox > * lint: success
nox > * types: success, took a second
nox > * test-3.14: success, took 39 seconds        (2141 passed, 1 skipped, 15 deselected)
nox > * licences-3.14: success, took 5 seconds     (14 distributions, 3 by reviewed exception, 0 problems)
nox > * typos: success
nox > * docs: success, took a second              (lint_docs OK, 7 ADRs; docs_links: 178 relative links in 44 Markdown files, 0 broken; adr_index: 7 ADRs, 0 problems)
exit=0
```

### Commit-readiness (the target's `.pre-commit-config.yaml`)

- **`forbid-machine-local-files`.** The path `docs/design/specs/review-file/v1.md` does not match its regex (grep exit 1), so the hook passes.
- **`gitleaks`.** I ran the hook's pinned build, v8.30.1 at rev `83d9cd6`, from the pre-commit cache: `~/.cache/pre-commit/repohamnhskc/golangenv-default/bin/gitleaks`. It ran with `--no-banner --redact --ignore-gitleaks-allow`:
  - on the final file with the default policy (the staged-blob hook's form): "no leaks found", exit 0;
  - on the final file and on the diff with the git-dir policy `<git-common-dir>/secret-guard-gitleaks.toml`: "no leaks found", exit 0 both.
  - The system gitleaks 8.21.2 gives the same result.
- **Not staged or committed.** I did not stage the file, so as not to touch the worktree index. When it is committed, a DCO sign-off applies, as for every autobook commit.
- **No formatter applies.** `fmt`/`lint` cover Python, and the Markdown checks (`docs`, `typos`) are green.

## 4. Refuting my own test

### (a) Does it go red without the fix? Yes, for what it binds.

- **On the base** (the fix reverted entirely):
  - the checker exits 1 ("found 0");
  - the `#199` grep gives 8;
  - the wording scan gives 6.
- **Mutants that each revert part of this iteration's structure all exit 1:**
  - M1 merges decision 7's rows back with Orphaned `any`;
  - M2 restores v5's Match `any` same-choice row;
  - M3 drops decision 6's case;
  - M4 drops the orphaned-repair row.
- **What the checker cannot catch.** M5, a full revert of decision 7 to v5's single row, exits 0. Only the cell probes (§3) show that outcome change, and judging an outcome right is the human's (brief:54). I am not claiming the checker proves decisions 5–9. It proves the table is a partition and that every case it cites exists. The probes show the specific cells moved as decided.

### (b) Does it drive the production path? Yes.

- The production artefact of a docs-only patch is `v1.md` itself.
- Every check ran on the real patched file in the worktree:
  - the pinned checker, unmodified, run with `-I`;
  - the anchor checker of #198;
  - the project's gate through `engine/nox.sh`;
  - the hook's own gitleaks build.
- The probes import the checker's parsing functions rather than re-implementing them.

### (c) Does the fixture include the fault? Yes.

- The checker enumerates all 3 360 cells, including the ones the v5 review named, rather than a curated subset.
- The probes target exactly the cells the carry-forward named:
  - row 770's `search` + Same=yes;
  - row 760's Orphaned=yes;
  - the twin entry with `held_match` `null`;
  - C141's edited group member.
- The new cases build each fault into the examples rather than around it:
  - C141 starts past a successful parse;
  - C143 includes the hand copy that forces `held_match` `null`;
  - C144 orphans the repaired claim;
  - C145 includes the memo change.

## 5. Settled decision → table row / rule / case (criterion S), by `v1.md′` line

- **K1:** stage 1's orphan-offer aborts (`:688-691`) and the `unreachable` rows `:815-817`. Case C13.
- **K2:** G2 (`:831-838`) and the `skipped`/`rejected` confirm, match and queue rows (`:769`, `:771`, `:775`). Cases C25, C119, C121, C122, C142.
- **K3:** the nine `applied` rows (`:804-812`). Cases C123, C124, C127–C129, C147.
- **K4:** the `unverified` rows (`:791-803`). Cases C130–C135, C140, C141, C145.
- **(a):** `:809` (create, Same `no` → exit 5) and `:805` (confirm, Same `yes` → no-op). Case C129.
- **(b):** `:776` (the approval alone) and `:798` (`unverified` under the offer `orphan`: no-op). Cases C32, C134.
- **(c):**
  - `:763` (keep/omitted: no-op), `:780-783` (exit 5), `:787-788` (reject).
  - For `repaired` (decision 7): `:765`.
  - Cases C33, C34, C144.
- **(d):** A4 (`:149-151`) and R4 stage 2. Cases C132, C137, C140.
- **(e):** `:795-796` (exit 5) and `:794` (reject). Cases C132, C140, C141.
- **(f):** `:753-755` and step 5 (`:679-681`). Cases C46–C48.
- **5 (pre-marking):** `held_match` (`:851-856`), *Pre-marking* (`:857-872`) and the `unverified` comment (`:873-877`). Cases C27–C30, C125, C131, C139, C145, C146.
- **6 (the pause):** `:878-882`. Cases C46–C48, C116.
- **7 (the repair):**
  - repair `:807`; reject `:808`;
  - withdrawal `:764`/`:765`;
  - the repaired rows `:776`, `:777`, `:782`, `:783`, `:789`.
  - Cases C123–C126, C144.
- **8 (S2 group rejection):** G1 (`:822-830`). Cases C135–C137.
- **G1:** C135, C137, C141. **G2:** C25, C138. **G3:** C143.
- **A1–A7:** §2. Cases:
  - A1: C14, C27, C145;
  - A2: C28, C31, C129, C131;
  - A3: C139, C145;
  - A6: C132, C140, C142, C147;
  - A7: C27.
- **Fixes 1–4 and decisions 5–9:** §1. Cases C26, C141, C143–C148.

## 6. Judgement calls for sign-off

- **J1. Decision 8's "re-proposed (no memo or revision change)": the reading I chose.**
  - **The conflict.** Read literally, "no revision change since its last approval" excludes every `unverified` row. `resolve --keep-current`, the only way a row becomes `unverified`, itself increments the revision (`0005:2229`). Under that reading nothing would ever be pre-marked, and decision 9's comment "on each pre-marked `unverified` row" would never apply.
  - **My reading.** I read "revision change" as the new revision that comes with a re-proposal (`0005:1640-1641`, `:3093-3094`), not `resolve`'s own increment, and the spec says so explicitly (`v1.md′:865-866`).
  - **How it is detected.** `propose` nulls the row's `approved` on re-proposal, which is how 0005's "its old approval is invalidated" shows up in staging. `review-file` pre-marks only while a record holds the approval.
  - **Why not compare revisions.** Comparing against `reviews.row_revisions` (`0005:2564`) cannot tell `resolve`'s increment from a re-proposal. It fails in exactly the same way as the literal reading.
  - **The cost of the literal reading**, if you want it: never pre-mark `unverified` rows.
    - 1 line in *Pre-marking* (`approved or unverified` → `approved`);
    - −10 lines (the exception sentences and the comment bullet);
    - E4's listing loses the comment and `m` (2 lines);
    - C130, C131, C145 and C146 are rewritten (about 4 table lines);
    - OQ 12 and OQ 26 (about 4 lines).
    - In all, about 20 lines. Decision 9's addition would then be empty.
- **J2. Decision 6 is a step-4 rule, G3.**
  - Stage 1 still decodes the `held_match`-`null` `a` as `create`, because it cannot see live state (brief:55). G3 then refuses the file, so the create is never recorded and the match is never cleared.
  - R2's unamended "`a` creates over all" (`v1.md′:412`) stays true as a decoding. G3 only refuses the file in a state R2 does not address: the row's live match is `search` while its review showed no line for that entry alone.
  - If the reviewer reads G3 as a semantic narrowing of R2 under (C), that narrowing is what decision 6 requires. (O) allows exactly this override at step 4.
  - The table-row and stage-1 alternatives are ruled out in §1 (decision 6).
- **J3. Decision 7 is applied to `omitted` as well as `keep`.**
  - v5's row 760 covered both, and the decision is about "withdrawing a repaired row". Both are withdrawals.
  - **Consequence 1.** A file that lists an orphaned repaired row can be saved only with `x` on it. A rebind (`m` under the offer `orphan`) needs a new review. Until then, nothing else in that file is recorded either. This is the "per-row problem halts the file" pattern of the strict parser (0005 §12, exit 5), and C144 states the way out.
  - **Consequence 2.** It is stricter than §8.2's "Leaving the row at `?` keeps the orphan" (`0005:1483`), and than row `:763`, which gives the analogous `approved` `chosen`/`rebound` orphan a no-op. OQ 25 discloses this.
  - **To get §8.2's `?` behaviour instead:** set row `:765`'s outcome to "no-op: no withdrawal drops an orphaned claim ([§8.2][s82])" and update C144's outcome and OQ 25's sentence, about 3 lines. The checker stays green either way (same cells).
- **J4. C141's fee line.** It relies on a fee line on the settlement account being one of the trade's cash rows that `resolve` decides together with the trade (`0005:3423-3426`, `:3476-3477`, `:2234-2235`). S2 defines the exact grouping.
  - If S2 later groups fees differently, the case's first sentence needs another unresolved member. Any non-trade row of the group works, as long as an edit of it passes stage 1.
- **J5. Step 0's exit code** for the journal refusal is the carry-forward's (exit 4). See fix 4 for the 0005 basis.
- **J6. The comment bullet states no outcome.** Its wording is "what the decide table gives for the row with that `m` cleared". The human's sentence appears only as the example in E4 and in C146. This keeps (O): added prose points to the table and never states an outcome.
- **J7. A1's description.** The brief's A1 says "`chosen` and `rebound` name the pre-marked line". With decision 8, they name the line of the recorded match, which is pre-marked except on a re-proposed `unverified` row. I adjusted the wording of A1, A2 and A3 accordingly (§2). No new amendment was needed.

**Rejected alternatives, with cost:**
- **Rebuilding the table** (for example, making `held_match` an axis for decision 6). The carry-forward forbids it, and the checker pins the 7 axes and 3 360 cells, so it is impossible without editing the checker (out of scope).
- **Decision 8 by revision comparison.** See J1: it cannot work.
- **Decision 6 as a stage-1 abort.** It breaks the brief's invariant: stage 1 would have to read the row's live `match_source`.

## 7. Deferred findings (`deferred-findings.json`)

- **Settled by the human's decisions and made here:**
  - items 11 and 13, the A6 scope (decision 5);
  - item 12, the `repaired`/orphaned cell against (c) (decision 7);
  - item 14, pre-marking an `unverified` row after a memo change (decisions 8 and 9).
- **Not touched:** the rest are Plan-level items (prior-art search, dependency state, the citations in the verify harness) or v3/v4 items that the v4–v5 table already resolved or that the human did not reopen.

## 8. Self-review against the target rubric (`rubric-snapshot.md`)

- **Ledger writes / Idempotency.**
  - Step 0 puts the writer lock and the journal refusal before anything else in `decide` (C148).
  - Every new outcome is staging-only or exit 5. No new path writes to the ledger.
  - Fix 3 removes a history-dependent `match_source`.
- **Double-booking.** G3 stops an `a` from clearing a `search` match that the review never showed as the row's proposal. Without G3, the user's hand copy (C143) could end in a create next to the entry the row was already matched to.
- **Abstention erosion.**
  - Decision 8 removes a default reapproval of an `unverified` row whose memo changed: the review shows no `m`, so a fresh `m` is needed.
  - Decision 9's comment tells the user what saving the file does.
  - No `a` pre-marking changed.
- **Failure granularity.** The new exits (G3, decision 7) are whole-file exit 5. That is the strict parser's model (0005 §12, §4.3 exit 5), not a batch halt. Each case names the user's way out. See J3 for the one that bites hardest.
- **Privacy.** All fixtures are synthetic: Mustermarkt, Zeta Markt, Muster ETF, the hex IDs and the ULID. No IBAN, real payee or real ledger data.
- **Not touched:** Money (no amount semantics; no float), Licence (no dependency), Boundary, Documents, Admission and Out-of-scope rows.

## 9. Filesystem and process

- **A stray file I created, and could not remove.** Early this session I wrote `/tmp/claude-base-v1.md` (94 242 bytes) with `git show 2fc4ad5:docs/design/specs/review-file/v1.md > …`. That is outside the roots I may write to; it was my mistake.
  - It is byte-identical to the public base spec (`cmp` checked). No secret and no ledger data.
  - Per the harness rules I did not delete it. **Please remove it.**
  - After that I used only pipes and in-memory Python.
- **v5's leftover is gone.** The untracked `-.rej` that v5 reported in the worktree root no longer exists.
- **Worktree state.** `git status`: only ` M docs/design/specs/review-file/v1.md`. The gate's `.nox/` virtual environments are ignored by git.
- **No PR.** No push and no PR. Nothing was staged or committed.

## 10. NEEDS-HUMAN

No external dependency was missing: python3, nox, typos and gitleaks from the pre-commit cache were enough. So there is no marker line.

For sign-off:
- C4-verify is UNVERIFIABLE by design (docs-only).
- Whether each cell's outcome is right is "left to judgement" (brief:54). Please look first at J1 (the reading of "revision") and J3 (`?` on an orphaned repaired row gives exit 5).
