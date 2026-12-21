# issue 205: build notes, iteration 4 (withheld from the reviewer)

**BASE:** `956a92c09d5bf5385349429f160af652dd01b4a0`. This is `stack-base-tip`, the worktree
HEAD and `pdca-integration/main-r746277a58d04`. The human accepted it as BASE at the
iteration-3 sign-off.

**What changed:** one file, `docs/design/specs/review-file/v1.md`, with 278 insertions and
33 deletions against BASE. `patch.diff` applies cleanly to BASE (`git apply --cached --check`).

**No test file.** The brief names none, because the change is docs only (C4-verify
UNVERIFIABLE). The binding evidence is the four harness checkers plus the (P) grep. Their full
output is in `checker-outputs.txt` in this bundle, regenerated for this iteration, and pasted
below.

**Nothing is committed or pushed, and no PR is open.**

`v1.md:N` means the patched file. "BASE N" means `v1.md` at 956a92c. `0005:N` means
`docs/design/proposals/draft/0005-beancount-ledger.md`, which is unchanged.

## How this iteration was built

- I applied `iteration-v3/patch.diff` to BASE unchanged.
- Then I made the five fixes the human listed at the iteration-3 sign-off, plus two one-word
  edits that fix 2 forces (C47 and C48, below).
- Nothing else in `v1.md` changed. A `diff` of the v3 patch against this patch shows only the
  hunks listed here.

**The human rulings, and how this build keeps them:**
- **(C) exceptions ratified** (G2 accepting `approved` or `unverified`; the widened *Edited*):
  kept as v3 wrote them (`v1.md:958-961`, `v1.md:781-787`).
- **K4, `m` on an `unverified` create stays exit 5:** unchanged (table row `v1.md:853`, C13,
  question 34).
- **G1 cascade without a group note on unmarked rows:** unchanged.
- **BASE = 956a92c, and the 112 `Match=repaired` cells are not a stop condition.**
  - The precondition command still exits 1 with exactly those 112 problems (output below).
    `$PDCA_VERIFY_BASE` is still unset in this leaf (`echo` printed it empty).
  - The ruling settles both, so I did **not** raise the external-dependency marker again. The
    `[[doctor.checks]]` row that v3 proposed for it still stands for Act.

## The five fixes

### 1. Abort `u` on the line `held_match` names for a `chosen`/`rebound` `unverified` row

- **Rule:** a new paragraph in R4, *Pre-marking an `unverified` row*, at `v1.md:1110-1118`.
  It is inside the block v3 inserted after BASE 1044.
  - On an `unverified` row, pre-marked or not, that line stands for the match the row keeps
    until `resolve` (`0005:1668-1670`).
  - So R5's judgement does not apply to it, also where the settlement screen holds its entry
    (`0005:3204-3211`).
  - `u` on it MUST abort, whatever the row line.
- **How it mirrors R1:** R1's rule for the `search` line is at `v1.md:377-389` (BASE
  381-393). It keeps R1's wording, "R5's judgement does not apply to that line", and aborts
  with `?`, `s` or `x`.
  - With `a`, the `u` already aborts by R5 (`a` with `u` outside R1's case, `v1.md:1167-1168`).
  - Beside an `m`, it already aborts by R1 (`v1.md:339-340`).
- **Why it is stage 2, not stage 1, unlike R1's rule:**
  - Stage 1 reads only the file and the review record (`v1.md:146-148`), and the record holds
    no status (R3, `v1.md:544-552`; `0005:1639-1640` records only revisions).
  - A stage-1 rule keyed on `held_match` alone would also catch an `approved` row. There,
    clearing a pre-marked `m` and typing `u` on that line is today a withdrawal plus a
    judgement, which is consistent. Changing it is outside the ruling's "`unverified` row" and
    outside (C).
  - So `decide` judges it under the writer lock, on a row it finds `unverified`, and the text
    names L2 as the precedent (`v1.md:899-902`, which judges `u` on the claim's live state).
- **The harm it closes:** the adversary's case. With W and T both judged unrelated, the
  §18.1 deferral (`0005:3364-3376`) stops firing for a line that is not applied, while T stays
  that row's match.
- **New case C195** (`v1.md:1964`), in C192's variant:
  - `u` on T with `?`, `s` and `x`;
  - the pre-marked variant, where the `m` is cleared and `u` is typed on T;
  - exit 5 each time, at stage 2;
  - the way out: `x` alone, then a later `evidence_only` review takes `u` on T (as R1 and
    question 7 do for the `search` line).
- **Cross-references:** question 33 (`v1.md:2288-2291`) states the choice. The C191 paragraph
  extends it to the shared R2 line (fix 4).
- **Rejected alternatives and their cost:**
  - **A stage-1 rule on `held_match` alone.** Same size, one paragraph. I rejected it on
    scope, because it changes `approved` rows (above), not on cost.
  - **A new live check "L4" in R4's *Live checks*.** About 6 lines for the item, plus editing
    *Order of the checks* (`v1.md:715-718`, "L1, L2 and L3"). That is two more R4 sentences
    changed outside the pre-mark section, for the same rule. Rejected, since the line the rule
    is about is defined in the pre-mark section.
  - **Adding the abort to R5 *Syntax*'s list** (`v1.md:1153-1157`). That is a second changed
    R5 sentence, and (C) allows one. Rejected.

### 2. E4/U1 shows the rows' own created entries as settlement evidence

- **Source:** §18.1's settlement screen holds every entry in the window. It leaves out only
  an S1 trade entry that still has its `applied_hash`, or its rendered fingerprint in the
  pre-write projection, at read-back and in recovery (`0005:3204-3222`). `applied_hash` is
  "the entry's review fingerprint as validated" (`0005:2523-2524`).
  - `c2d4e6`'s trade entry: never validated, so it has no `applied_hash`, so it is in
    `c2d4e6`'s settlement evidence. A review is none of projection, read-back or recovery.
  - `9a0b1c`'s fee entry is not a trade entry, so it is always in `9a0b1c`'s evidence.
  - Neither is in the other's window (09-03 and 09-15, ±5 days), and neither is trade
    evidence for a one-hop.
- **What changed in E4:**
  - E4's prose (`v1.md:1559-1569`) replaces v3's "The block shows no candidate line for the
    entry a row itself wrote".
  - The U1 block gains `c2d4e6.m5d7f9b1e3a46` (`v1.md:1583`) and `9a0b1c.m6e8a0c2f4b57`
    (`v1.md:1585`), both `-`. Their date, amount, other account and narration are as §10.2
    writes a created entry (`0005:1589-1594`; the narration is the memo).
  - Both line IDs were unused in `v1.md` and in 0005 (grep).
- **Kind `m`:** R1 decides the kind by the match predicate (`v1.md:217-220`).
  - §8.2 counts a claim only by **another** row, so an `unverified` create's own reservation
    does not exclude its entry from its own search (`0005:1403-1408`).
  - So `m` on these lines meets the K4 cell, exit 5 (`v1.md:853`), which is C13's "a row is
    never both matched and created".
- **C187** (`v1.md:1956`) no longer says "U1: as in its block".
  - It states the parts it judges: the lines are kind `m`, `-`, and recorded in each row's
    `shown.settlement`.
  - It says that it does not judge `0b1c2d`, so it no longer depends on the open question.
- **The Open question is narrowed** (`v1.md:2333-2346`) to screens other than the settlement
  screen: the exact-match search, a destination search, and §7's transfer screen.
  - It says the settlement screen is not open.
  - It says that no case judges `0b1c2d`'s line, or whether `shown.exact` of `c2d4e6` and
    `9a0b1c` also holds their own entries.
- **Consequential edits.** With a candidate line under `c2d4e6` and `9a0b1c`, deleting only
  a row line would leave a candidate line without its row line, which aborts (R1,
  `v1.md:308-309`).
  - C47 (`v1.md:1816`): "the line of `9a0b1c`" becomes "the lines of `9a0b1c`".
  - C48 (`v1.md:1817`): likewise for `c2d4e6`.
  - Neither outcome changes.
- **Rejected alternatives:**
  - **Kind `e`.** It contradicts R1's kind rule, since the entry passes the predicate.
  - **Recording the entries in `shown.exact` too.** That would decide the open question the
    human asked to narrow, not settle.
  - **Narrowing the question without the lines** (the adversary's second option). The ruling
    asks for the lines.

### 3. C194 gets a reachable S2 setup

- **The constraint:** §18.2 books a trade "only against the cash rows the review showed for
  it, each with a validated entry" (`0005:3424-3427`). So v3's single batch holding the fee
  and the units row was unreachable.
- **The new sequence** (`v1.md:1963`):
  1. `c2d4e6` is validated first, so it is `applied`.
  2. `f8a0b2` (units) is then booked against that validated cash side, the one cash row its
     review showed. Its batch is interrupted, and `resolve` leaves it `unverified`.
  3. The fee `9a0b1c` is billed only after that, so the units' review could not show it.
  4. The fee is booked on the cash side, which §18.2 allows: "every fee, tax and charge is
     booked exactly once, on the cash side or in the trade" (`0005:3427-3428`). It goes in
     E4's batch, which here does not hold `c2d4e6`, and `resolve` leaves it `unverified`.
- **The outcome** is unchanged: `x` on `9a0b1c` rejects both, although U1 does not list
  `f8a0b2`, and `c2d4e6` stays `applied`.
- **Group membership:** §18.2 resolves "a trade and its settlement rows ... together, never
  one alone" (`0005:3476-3479`), and §10.3's group-aware `x` (`0005:1652-1657`).
- **Nothing in 0005 blocks step 4 while `f8a0b2` is `unverified`.**
  - `f8a0b2`'s units entry moves `Aktiva:Depot:…` and `Aktiva:Broker:Clearing`, not
    `Aktiva:Broker:Verrechnung`. So its hard hold enters neither of the fee's screens
    (`0005:1389-1394`).
- **Remaining assumption, for the human:** pairing a fee billed later with the trade is
  S2's to settle (`0005:3484-3486`, "where fees go" `0005:3499`), and the case says pairing
  is §18.2's.
  - It no longer needs the fee to be outside the units' identified cash side, which was v3's
    caveat. The fee did not exist when the units were booked.
- **Rejected alternatives:**
  - **Listing the units row in U1.** Units review rows are §18.2's (`0005:3502`).
  - **An `applied` cash row becoming `unverified` again, through a repair.** §18.2 refuses a
    repair that would leave a trade without its cash side (`0005:3476-3478`), and S2 owns
    those rules.

### 4. C191 keeps question 33's coverage until `resolve`

I chose the first option in the ruling: keep the coverage, rather than state an exception.

- **R4 C191 paragraph** (`v1.md:1120-1129`, inside v3's block after BASE 1044):
  - `review-file` still writes `-` on every line and no `u`, and a `-` there ends no
    judgement.
  - A `u` on the line R2 shares between the match and its copy aborts, as in fix 1.
    `decide` finds that line by the row's `matched_entry`, since `held_match` is `null`.
- **R5's one sentence** (`v1.md:1205-1211`, after BASE 1118) now covers every non-pre-marked
  `unverified` row with a `chosen`/`rebound` match that is not orphaned, the `null` case
  included.
  - `decide` knows that row only by its state under the writer lock.
  - It is still the single R5 sentence (C) allows. It replaces v3's sentence and does not add
    to it.
- **Question 33** (`v1.md:2282-2291`) no longer says "every review ... records its match
  line", which C191 made false. It names the three renderings (marked, unmarked, `null`) and
  the `u` abort.
- **C191** (`v1.md:1960`) adds the C5 reviewer's own scenario: C192's variant with a copy of
  T.
  - U1 writes `-` on the shared line and on W's line, and no `u`.
  - Saved as written, the judgement still covers W.
  - `u` on the shared line gives exit 5.
- **Why keying on live state is safe here:**
  - A review written while `unverified` and decided against another status needs an
    unchanged revision. `resolve` increments the revision of a row it leaves `unverified`
    (`0005:2229`), and a rejection gives a new revision.
  - The one remaining path is a later `resolve` that validates the row, which 0005 does not
    say re-revisions it. The row is then `applied`. Its line no longer defers anything
    (`0005:3367-3368`, "not yet applied"), so ending the judgement there changes no check.
- **Rejected alternative: state the exception.**
  - That means keep base R5's `u` on W for C191-type rows, and let clearing it end coverage.
    It costs about 3 fewer lines (no R5 clause), and Q33 and C191 would still change.
  - But it leaves `u` on the shared line legal under R2 ("`u` judges all", `v1.md:416-417`),
    which is fix 1's defect on these rows. Closing that needs the R4 sentence anyway, so the
    saving is the single R5 clause.
  - It would also break question 33's promise for one rendering.
- **Rejected alternative: the held form for `unverified` rows.** Stage 1 decodes a held
  match's `?` as a `match` (`v1.md:743-750`), so an unchanged file would reapprove. That is
  a pre-filled default, which breaks the brief's invariant.

### 5. The conformance index

`v1.md:1337-1339` now reads "C44 to C48 and C170 to C195", which covers C192–C194 and the new
C195.

## Every R4 and R5 sentence changed (cumulative against BASE)

| BASE line | Patched | Change | Iteration |
|---|---|---|---|
| 721-722 | 717-718 | "file-level rules G1, G2 and G3" | v3 |
| 785-789 | 781-787 | `Edited` definition (ratified) | v3 |
| 793-795 | 791 | the interim-outcome sentence removed | v3 |
| 844-847 | 840-858 | 4 interim rows replaced by 19 rows | v3 |
| after 915 | 927-946 | G1, the one step-4 override, of a `no-op` only | v3 |
| 928-929 | 959 | G2: "`approved` or `unverified`" (ratified) | v3 |
| 998-999 | 1030 | "whether it pre-marks an `unverified` row comes with #205" removed | v3 |
| 1009 | 1040 | pointer to *Pre-marking an `unverified` row* | v3 |
| after 1044 | 1076-1108 | the `?` row line; the revision condition; pre-mark, `#` comment and group sentence; the unmarked held line | v3, unchanged |
| after 1044 | **1110-1118** | **new: `u` on the held line aborts (stage 2)** | **v4, fix 1** |
| after 1044 | **1120-1129** | C191 paragraph: **two sentences added** (`-` only, coverage kept, `u` on the shared line aborts) | **v4, fix 4** |
| after 1118 (R5) | **1205-1211** | the one R5 sentence, **reworded** to include the `null` (C191) case | **v4, fix 4** |

**Outside R4 and R5, this iteration:**
- the Conformance index `v1.md:1339`;
- E4's prose `v1.md:1559-1569` and U1 lines `v1.md:1583`, `v1.md:1585`;
- C47 and C48 `v1.md:1816-1817`;
- C187 `v1.md:1956`, C191 `v1.md:1960`, C194 `v1.md:1963`, and C195 (new) `v1.md:1964`;
- question 33 `v1.md:2282-2291`;
- the narrowed open-question bullet `v1.md:2333-2346`.

All other v3 changes are unchanged: the Scope paragraph removed, R6, E4's rows, C13, C44-C46,
C170-C186, C188-C190, C192, C193, question 34, and the links. `docs/design/specs/README.md`
is unchanged, since the status is still `draft`.

## (A) amendments and the deferrals to #205 on BASE (re-checked, unchanged from v3)

**(A) amendments:**
- **The A6 pointer** is already on BASE (R3, `v1.md:675-677`, "R4 decides those rows"), so
  there is no change.
- **C13** is rewritten into a real case (`v1.md:1782`; BASE 1601).
- **The interim Open question** is removed (BASE 2096-2101).

**Deferrals to #205 on BASE, found by text:**

| BASE line | Deferral |
|---|---|
| 42 | Scope |
| 794 | Table format |
| 844-847 | interim rows |
| 999 | pre-mark |
| 1177 | R6 |
| 1242 | Conformance |
| 1601 | C13 |
| 2096-2101 | the interim Open question |
| 2134 | the `[i205]` link |

There is no other deferral. The (P) grep prints 0 on the patched file.

## Checker outputs (the full text is in `checker-outputs.txt`)

Run from the harness root with `python3 -I`. The scripts were not edited. BASE is
`git show HEAD:…` through process substitution.

```
$ check-table-ownership.py --interim BASE --own Status=unverified   (precondition)
  owned-by-a-later-child cell is not interim (line 860): Status=unverified, Match=repaired, Orphaned=yes, Offer=orphan, Decision=skip, Same=no, Edited=yes
  … and 87 more
interim: 3360 cells, 560 deferred to later children, 112 problems
exit 1          <- the 112 Match=repaired cells the human ruled are not a stop condition

$ check-decision-table.py BASE   (T)
63 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0
$ check-decision-table.py PATCHED   (T)
78 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0

$ check-table-ownership.py --diff BASE BASE --own Status=unverified   (R, red)
  owned cell still interim (line 846): Status=unverified, Match=none, Orphaned=yes, Offer=orphan, Decision=skip, Same=yes, Edited=no
  … and 423 more
exit 1
$ check-table-ownership.py --diff BASE PATCHED --own Status=unverified   (R, green)
diff: 3360 cells, 560 owned (448 changed), 0 problems
exit 0

$ check-pinned-cells.py --pins-from results/issue_205/brief.md BASE   (K, red)
9 pins, 5 failing
exit 1
$ check-pinned-cells.py --pins-from results/issue_205/brief.md PATCHED   (K, green)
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

$ check-0005-anchors.py PATCHED 0005   (8)
14 fragments, 0 unresolved
exit 0

$ grep -ciE '#199|i199|#204|i204|#205|i205|next revision|later revision|interim'   (P)
BASE: 16  PATCHED: 0  table rows with interim, PATCHED: 0
```

**Other checks, all on the patched worktree:**
- **The project runner:** `PDCA_WORKTREE=<worktree> ./engine/nox.sh gate` exits 0, with all 8
  sessions green: gate, fmt, lint, types, test-3.14 (2141 passed, 1 skipped, 15 deselected),
  licences-3.14, typos and docs. Docs reports "179 relative links in 44 Markdown files, 0
  broken".
- **The target's commit hooks** (`.pre-commit-config.yaml`):
  - `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow < v1.md` reports no leaks.
  - The machine-local-files guard does not match `docs/…/v1.md`.
  - Nothing was staged.
- `typos` on the file exits 0, and `git diff --check` is clean.
- **Cross-reference check** (an inline `python3 -I` script, not shipped):
  - 205 cases are defined, and none is cited but undefined.
  - C170–C195 are defined, and the index ends at C195.
  - C192, C193, C194 and C195 are each cited from the rules (5, 2, 2 and 3 places).
  - All four changed case rows have exactly four table cells.

## Refuting the evidence

- **(a) Is it red without the fix?**
  - **For the brief's Success criterion: yes.** On BASE, (R) reports 448 owned cells still
    interim, (K) fails 5 of 9 pins, and (P) prints 16. On the patched file all are green. (T)
    is green on both, so it only guards the partition.
  - **For this iteration's five fixes: no binding checker goes red.** I reverted to v3 by
    applying `iteration-v3/patch.diff` to the index only, then restored the index. On v3,
    (T), (R), (K 9/9) and (8) are all green.
  - The cross-reference check does go red on v3 for three of the fixes:
    - fix 5: the index says 191 and the highest case is C194;
    - fix 2: U1 has no own-entry lines;
    - fix 1: there is no C195.
  - Those are presence checks, not proof that the text is correct. Fixes 3 and 4 have no
    mechanical check at all. I checked all five by reading against 0005: §8.2
    `0005:1383-1408`, §10.3 `0005:1648-1670`, §10.4 `0005:2213-2246`, §11 `0005:2521-2524`,
    §18.1 `0005:3204-3233` and `0005:3364-3385`, and §18.2 `0005:3424-3428`,
    `0005:3476-3479` and `0005:3484-3502`.
- **(b) Is it the production path? Yes.** The checkers read the delivered spec file. I edited
  no pin and no script. There is no runtime code: `pipeline/review_file` is still a stub.
- **(c) Does the fixture include the fault? Yes, for each fix.**
  - C195 types `u` on the exact line that the adversary's failing case used, T under a
    `chosen` `3b5d7f`, both unmarked and pre-marked.
  - U1 now carries the two own-entry lines that C187 got wrong.
  - C194's sequence has the units booked after a validated cash side, with an unresolved
    member that U1 does not list, and an `applied` member that must stay untouched.
  - C191 includes W, covered and beside the shared duplicate line: the C5 reviewer's
    scenario.
  - C4-verify is UNVERIFIABLE (docs only).

## For the human at sign-off (judgement, not gates)

- **Fix 1 is a stage-2 abort, not a stage-1 one** like R1's `search` rule, because the review
  record holds no status. The only stage-1 alternative would also refuse `u` on an `approved`
  row's formerly pre-marked line.
- **Fix 3 still assumes** that S2 pairs a fee billed after the units booking with the trade.
  0005 leaves pairing to S2. The units side is now booked only after its cash side was
  validated.
- **Fix 4 keeps the coverage** rather than stating an exception. As in v3's question 33, a
  judgement on such a row cannot be ended before `resolve`, now also where R2 shows a
  duplicate of the match.

## Housekeeping (the harness reclaims these; I removed nothing)

Two untracked files are in the worktree root. Neither is in `patch.diff`, which comes from
`git diff` on the one tracked file.
- `-.rej`: `patch -o -` refused to read stdin and saved v3's hunks there while I compared v3
  with v4. It holds only spec text from v3's patch.
- `.git-gate-run.log`: the gate output. It is a hidden file, which typos skips.

The index was restored after both index-only v3 checks: `git status` shows only the
working-tree change.
