# build-notes: issue_204, Do (re-plan v6)

These notes are for the human at sign-off; the driver withholds them from the reviewer.

Line references:
- `v6 :n` is the patched `docs/design/specs/review-file/v1.md` (2135 lines);
- `v5 :n` is the v5 patched tree;
- `BASE :n` is `v1.md` at `c1788b8` (1732 lines).

## 0. Result

- **One file changed:** `docs/design/specs/review-file/v1.md`, +502/−99 against BASE.
- **`patch.diff`** is 899 lines: `git diff c1788b82e19ea6bd4b3f45387b93b6eb03cf1a4b -- docs/design/specs/review-file/v1.md`.
  - BASE plus `patch.diff` reproduces the patched file byte for byte. I checked this with `patch -p1` on a BASE copy and `cmp`.
  - `git apply --check -R patch.diff` passes on the worktree.
- **No target test.** The brief says "Test file: none in the target (docs only; C4-verify UNVERIFIABLE)". The binding evidence is the four harness checkers (§8).
- **Checks on the patched tree:**
  - (T) exits 0, (R) exits 0, (K) exits 0 (22 pins, 0 failing) and (8) exits 0. (P) prints `0`.
  - `./engine/nox.sh gate` exits 0, with all 8 sessions: gate, fmt, lint, types, test-3.14, licences-3.14, typos, docs.
  - The target's commit hooks are clean (§9).
- **Nothing published:** nothing committed, nothing pushed, no PR.

## 1. Base and precondition

- `$PDCA_VERIFY_BASE` is **unset** in the Do leaf. I resolved it the way the harness's verifier does (`src/pdca_harness/gates.py:570`, `origin/<stack-base>`):
  - `origin/pdca-integration/main-r746277a58d04`
    = `c1788b82e19ea6bd4b3f45387b93b6eb03cf1a4b`
    = worktree `HEAD`
    = bundle `stack-base-tip`.
- BASE is `v1.md` at that commit. `cmp` against `git show origin/pdca-integration/main-r746277a58d04:docs/design/specs/review-file/v1.md` found the two identical.
- **Precondition on BASE** (#203's (I)), run before any edit and again at the end:

  ```
  $ python3 -I results/issue_199/check-table-ownership.py --interim BASE --own Status=unverified,applied --own Match=repaired
  interim: 3360 cells, 1568 deferred to later children, 0 problems
  exit 0
  ```

  So #203 is folded in, and Do proceeds.
- **Starting point:** `iteration-v5/patch.diff`, which applies cleanly with `git apply`. The brief's "Changes from v5" were made on top of it, and nothing else (§3 lists my own judgement calls).

## 2. Changes from v5 (brief items 1–7), with v6 lines

1. **Decision A.**
   - **v5 :864 is split into three rows:**
     - v6 :871: `no` | any | `reject` → record `rejected` (C161);
     - v6 :872: `yes` | `orphan` | `reject` → record `rejected` "where the review showed this orphan (L3)" (C203);
     - v6 :873: `yes` | `other` | `reject` → exit 5 (C203).

     These are the 4 cells of the (K) pin `Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=reject => exit 5`. That pin was the only one failing on v5.
   - **v6 :867 reason restated.** The row is `yes` | `other` | `create`, `confirm`, `match`, `skip`, and its outcome stays exit 5.
     - The old reason was "an orphaned row takes only `x`, or `m` under a review that showed the orphan". Once :873 refuses `x`, that is false for a `repaired` row.
     - It now states decision A: "on a `repaired` row a review decides an orphan only where it showed it (L3)".
   - **L3 restated as decision A's one rule** (v6 :892-913).
     - Every sentence names `applied`, and `approved` with Match `repaired`.
     - It runs the `orphaned_claim` comparison under the offer `orphan` only. Under any other offer, the table already refuses every decision that would record, `x` included.
     - It does not judge no-ops: the applied retry, and :862.
     - It says "L3 is a rule for these two kinds of row, not for the whole decide table". It points to question 32 for the `x` exception and to question 26 for `rebound`.
   - **Question 30**, decision A part (v6 :2016-2026).
   - **New question 32** (v6 :2049-2064). It names two known exceptions, each with its case:
     - BASE :769 (C122): `pending`/`approved`, `search`/`chosen`/`rebound`, orphaned, any offer, `reject` → record;
     - BASE :744 (C149): `approved`, `none`/`search`/`chosen`/`rebound`, not orphaned, `keep`/`omitted` → record the withdrawal.

     It closes: "Extending the rule to these cells is a follow-up." No cell changes.
   - **C203 extended** (v6 :1756). F1 with `x` (written before the repair, offer `full`) and C156's later review with its `m` cleared and `x` (written before the orphan, offer `full`) each exit 5, at the table (:873).
   - **Self-check of the claim in L3 and question 30** ("under the offer `other` the table already refuses every decision that would record, `x` included").
     - I listed the v6 rows that cover orphaned `applied` and `approved`/`repaired` cells under `other` or any offer:
       - :848 and :849 are no-ops (keep/omitted, and the retry);
       - :852, :853, :863, :867 and :873 are exit 5;
       - :860 is unreachable.
     - None of them records. The check used scratch pins in `.pdca-scratch/claim-pins.md`, which is not part of the patch.
2. **Decision 2, reading (a).** No outcome changes: the decision 2 pins (`Orphaned=yes; Offer=orphan; … keep,omitted => no-op` and `Offer=other … => exit 5`) pass.
   - **Cell v6 :862** (`yes` | `orphan` | `keep`, `omitted`, no-op) now reads: "a review with the offer `orphan`, whichever orphan of the row it showed, recorded `held_match` `null` and pre-marked nothing (R4), so its `?`, or leaving the row out, leaves the row as it is and withdraws nothing; … The no-op records nothing, so L3 does not judge it."
   - **Cell v6 :863** (`yes` | `other` | `keep`, `omitted`, exit 5) now covers both kinds of review:
     - one that pre-marked the repair, so that its `?` is a cleared `m`;
     - one written before the repair, which pre-marked nothing.
   - **C159** (v6 :1742):
     - The outcome no longer says "F8 shows the row orphaned". It says that F8 pre-marked nothing, and that the orphan F8 showed was the claim on Q, not the one on Q′.
     - Added: F1 with `?` → exit 5, the review that predates the repair.
   - **C156** (v6 :1739): checked, and left unchanged. Its outcome gives no reason that relies on "F8 showed this orphan".
   - **Question 30** (v6 :2001-2011).
3. **Held form: `count` per identity, plus `fingerprint`.**
   - Member table v6 :551: the held form is spelled out as `{"line": null, "match_source": …, "entry": …, "fingerprint": …, "count": …}`.
   - R3 v6 :598-617:
     - `fingerprint` and `count` are those of the element of the line's `entries` whose `identity` is `entry`;
     - "That `count` is not the line's number, which also counts entries of other identities with the same fingerprint (C18, C209)";
     - stage 1 takes the entry, fingerprint and count from the record alone, and G2 checks them.
   - JSON v6 :627 adds `"fingerprint"`.
     - Its value equals `entry`, because Q is hand-written, so its identity is its content hash.
     - `count` stays 2, with the reason stated at v6 :615-616: Q and its copy share one identity.
   - Stage 1 v6 :747-754: "with the fingerprint and count the record gives".
   - G2 held bound v6 :955-961:
     - the held identity may resolve to at most the held `count` entries;
     - each must still have the held `fingerprint`, which G2 takes from the record;
     - "A further copy of that identity, or an edit, refuses the file as above (C32, C200, C209)."
   - R4 *A match held, not marked* v6 :1029-1035.
   - Question 31 v6 :2028-2048.
   - C32 (v6 :1620) and C201 (v6 :1754) now show the `fingerprint`, and say why `count` is 2.
   - **New C209** (v6 :1762) on E2 `c5d6e7`.
     - The held-match comment names the removal of the copy and `x`, because `no_create_multi` takes `x` (R6, v6 :1194-1196). C204 is the counterpart under `no_create`: its comment names no `x`.
   - Conformance intro v6 :1240-1243: "C200 to C209, with the example E6 (C209 uses E2)".
4. **A11.**
   - **G2 v6 :927-944.**
     - The guard "the row is still `approved` and holds what the review held" now applies to every `match` that the review re-asserts. That is one decoded from a held match, or from `m` on the line that `held_match` names with `chosen`/`rebound`, whether the `m` was left as written or typed again.
     - The prose says the guard:
       - only refuses, and changes no cell;
       - refuses, on purpose, some records of #203's frozen `match` cells (C205, C206, C207);
       - does not judge an `m` on any other line;
       - judges only outcomes that record, so the `applied` retry stays K3's no-op (C206).
   - **Mirrored in three places:**
     - R1's `held_match` exemption, v6 :325-330: "which `decide` accepts only while the row still holds that match (R4, G2; C207)";
     - R4 *Pre-marking on a re-review*, v6 :1001-1005;
     - question 12, v6 :1824-1828.
   - **New cases:** C206 (v6 :1759) and C207 (v6 :1760).
5. **A12.**
   - **G2 v6 :944-954, next to A11.** On an `approved`/`repaired` row that is not orphaned, an outcome that records the withdrawal is accepted only where one of these holds:
     - (i) the review's record holds the row's approval (C158, C160);
     - (ii) its `held_match` names, with `rebound`, the line whose entry is the row's `matched_entry` (C158).

     Otherwise the file exits 5 (C208).
   - **Pointer from cell v6 :861:** "which G2 refuses where the review did not show the repair (C208)". The outcome is unchanged: the pin `Match=repaired; Orphaned=no; Decision=keep,omitted … => record` passes.
   - **Question 30** v6 :1997-1999: "On an `approved` row whose match is `repaired`, G2 refuses the withdrawal of the repair from a review that did not show it (C208)."
   - **New C208** (v6 :1761).
   - **C158 and C160 name the part of A12 that accepts them:**
     - C158 (v6 :1741): C156's later review through (ii), F8 through (i);
     - C160 (v6 :1743): F9 through (i).
6. **#208.**
   - Question 31, v6 :2046-2048: "[#208][i208] is the issue that amends [§8.2][s82] and [§18.1][s181] to add this exception at `decide`, or reverses it."
   - Its statement of the divergence is kept (v6 :2036-2046).
   - Link definition at v6 :2135: `[i208]: https://github.com/Ralphovi/autobook/issues/208`.
7. **Kept.**
   - #205's clause is untouched. The `unverified` row's Outcome cell (v6 :844) is byte-identical to BASE :775's: I extracted both cells (154 characters each) and compared them. As in v5, only its Status loses `applied` and its Cases lose C14, both owned.
   - C200–C205 are kept, except C201 (item 3) and C203 (item 1).

## 3. Deviations and judgement calls (please look at these)

### 3.1 C34 is restructured, not kept "as in v5"

Checklist item 10 says "C34 (coverage), as in v5". v5's C34 cannot stand under A11.

- **Why v5's C34 breaks.** v5's step "then G saved as written" comes after G's own withdrawal (G saved with the `m` cleared and `u`).
  - G's `m` stands on the line its `held_match` names with `chosen`, and by then the row is `pending`. So A11 refuses it with exit 5.
  - v5 said "accepted, the chosen match recorded again", which would contradict G2 at v6 :927-944.
  - Without that step, the row is never `approved` again before H, so H's demonstration loses its premise.
- **What v6 does** (v6 :1622):
  - It adds N, a hand-written entry of −40,00 EUR to `Ausgaben:Haushalt` dated 2026-08-22.
    - N falls inside `6d7e8f`'s ±5-day window: the row is dated 2026-08-20, for −40,00 EUR (v6 :1407).
    - N is booked after the first review. So every later review shows N on a line of its own, and the first review shows no line for N.
  - G "as written" now exits 5 (G2), an explicit A11 demonstration.
  - Next, the first review is saved again with `m` on `6d7e8f.m9c1e3a5b7d28` → accepted, and N is still covered.
    - The first review has no line for N, so it leaves N's coverage as it is (R5).
    - Its `m` is a fresh choice: the first review was written while `6d7e8f` was `pending` and pre-marked nothing, so A11 does not judge it. That is the contrast to G's refused `m`.
  - H and J are as in v5, on N's line.
    - H still shows that clearing the pre-marked `m` keeps the coverage.
    - J still shows that an unmarked review with an eligible line ends it.
- **Alternative I considered.** Introduce a new review K, written after G's withdrawal, saved with `m` on `6d7e8f.m9c1e3a5b7d28` and `u` on `6d7e8f.m6e8a0c2d4f17`.
  - It is the same size: C34 is one table row either way.
  - But it re-records the judgement instead of keeping it, so it no longer shows a review leaving coverage alone.
  - It also loses the contrast between the first review's `m` and G's `m`. I did not choose it.

**Please confirm the restructure is acceptable as "coverage, as in v5".**

### 3.2 C207 uses `rebound` rows (C27, C31's variant) and `x`

- **Why `rebound` rows.** In the existing fixtures, R1's `held_match` exemption (v6 :325-342) is reachable only through two cases, both with `held_match` `rebound`:
  - C27, under `no_chosen_match`;
  - C31's variant, under `fx_confirmation` with `fx_offered` `false`.

  The exemption reads "`chosen` or `rebound`", so these exercise A11's extension. A `chosen` row under `no_chosen_match` would need a new example: an E-paragraph plus a review-file block, for which F7–F10 at v6 :1539-1575 take 37 lines for four files. C207 as written is one table row.
- **Why `x` and not a withdrawal.** The brief allows "withdraws or rejects", but a withdrawal would not test the item.
  - A withdrawn rebind restores the orphaned claim (C29), so the file as written would meet the table's exit 5 for an orphaned `pending` row under `other` (BASE :760). It would never reach G2.
  - `x` releases the claim but keeps the rebind: `rejected`, `rebound`, not orphaned. The file as written then meets BASE :756 (`approved`, `skipped`, `rejected` | `rebound` | `no` | any | `match` | `yes` → "record the approval: the same rebind seen again"), and only A11 refuses it.
- **`x` is legal under both offers.** R5 (v6 :1073-1077) and R6 (v6 :1194-1196) restrict `x` only under `no_create` and `evidence_only`. C15 aborts on its `u`, not on `x`.

### 3.3 Other small calls

- **v6 :867's reason restated** (§2, item 1). The row is owned, so it is inside (R), and its outcome is unchanged.
- **Question 30's A12 sentence scoped explicitly** (v6 :1997-1999). My first draft read "G2 refuses the withdrawal of a repair …", which named its row only implicitly. (O) asks every A12 sentence to name its rows.
- **G2 v6 :931** reads "or one decoded from `m`" (my first draft had "and"): a re-asserted `match` is one kind or the other.
- **Rewrapped** the three over-long prose lines my edits had created (v6 :747-754, :1033-1035, :1240-1243). The remaining long added lines are a single code span (v6 :601), JSON and review-file example blocks, which the existing file has too. The docs lint passes.

## 4. (A) amendments, each with its BASE lines (and v6 lines)

- **A1 widened:**
  - R3 JSON example: `"orphaned_claim": null` added after BASE :498 (v6 :506);
  - member table: the `held_match` row, BASE :543 → v6 :551, with the held form now including `fingerprint` and `count`; the new `orphaned_claim` row at v6 :552;
  - the held and shown-orphan paragraph with its second JSON example, inserted before BASE :588 (v6 :598-638). The per-identity `count` and the `fingerprint` are new in v6: v6 :601-613 and :627;
  - "MUST write `offer`, `held_match`, … None of … changes afterwards", BASE :588-590 → v6 :640-643;
  - two edits kept from v3 that follow from A1:
    - R1's create paragraph "names in `held_match` with `search`" (BASE :359-360 → v6 :365-367);
    - G3 "`held_match` is not `search`" (BASE :836 → v6 :977).
- **A2's pre-mark part** (as in v5):
  - *Conventions*' `fx_confirmation` item (BASE :133-137 → v6 :132-140) and its `no_chosen_match` item (v6 :141-142);
  - R1's "The kind describes the entry" (v6 :229-231);
  - the *Fields* status column (BASE :242 → v6 :242);
  - R1's `m` paragraph and its abort list (BASE :325-336 → v6 :315-350). v6 adds A11's mirror at :328-329;
  - R3's `fx_offered` paragraph (BASE :570-571 → v6 :572-581);
  - E6's reading of §7's "no line is pre-marked" (BASE :1272 → v6 :1494);
  - question 12 (BASE :1500-1506 → v6 :1803-1837). v6 adds A11's sentence at :1824-1828.
- **A3** (as in v5):
  - R5 *Keeping and replacing it* (BASE :902-905 → v6 :1115-1118);
  - R4 says the same from `review-file`'s side (v6 :999, :1016-1017).
- **A7** (as in v5): the *Scope* row "Pre-marking" (BASE :53 → v6 :52).
- **A8** (as in v5):
  - C138's fixture (BASE :1448 → v6 :1721);
  - R5's rule that a `-` under a pre-marked or held review ends no coverage (BASE :917-920 → v6 :1131-1142).
- **A9:**
  - the stage 1 table (BASE :679-683 → v6 :734-738);
  - the held paragraph after K1 (after BASE :690 → v6 :747-757);
  - the stage 2 intro (BASE :692-695 → v6 :759-762);
  - G2's held bound (inserted at BASE :824 → v6 :955-966), now the held identity's count with the recorded fingerprint;
  - question 31 (new, after the last BASE question at :1629 → v6 :2028-2048), citing #208.
- **A10:** L3 (after BASE :807-810 → v6 :892-913), stated as decision A's single rule; the order of the checks at v6 :721.
- **A11:** G2 (BASE :814-832 → v6 :927-944). Mirrored in R1 (v6 :325-330), in R4 *Pre-marking on a re-review* (v6 :1001-1005) and in question 12 (v6 :1824-1828).
- **A12:** G2 (BASE :814-832 → v6 :944-954). The pointer is in cell v6 :861, and question 30 has it at v6 :1997-1999.
- **C14:** rewritten from the interim case (BASE :1340 → v6 :1602).

## 5. Other edits outside the owned rows, kept from v5 (v6 lines)

- **(P):**
  - the *Scope* intro (BASE :41-43 → v6 :41-43);
  - the Outcome note (v6 :794-795);
  - the interim question in *Left open* (BASE :1682-1698 → v6 :2096-2101), now about `unverified` only;
  - the `[i204]` link definition (BASE :1731), deleted.
- **The Match column's `repaired` definition** (BASE :701-704 → v6 :769-772).
- **Point 6, the pause:** the pause note (v6 :803-806); the R4 rule (v6 :1045-1054); E6/F3 (v6 :1524-1525, :1533).
- **R4's intro sentence** (v6 :708-710).
- **The *Conformance* intro** (BASE :1018-1021 → v6 :1238-1243).
- **Question 26:** the accuracy edit (v6 :1933-1953), unchanged from v5. It already scopes L3 to `applied` and `repaired` rows (v6 :1939-1941).
- **E6 fixtures F7–F10** (v6 :1539-1575).

## 6. Checklist (13 items) → cases (v6 lines)

| # | Item | Case(s) | Stated exit |
|---|---|---|---|
| 1 | held row, unchanged / omitted / `x` / `u` | C32 (:1620) | accepted, `approved` with Q, queued at apply; omitted the same; `x` → `rejected`; `u` → exit 5 (stage 1) |
| 2 | held row orphaned after the review | C200 (:1753) | exit 5 twice (unchanged, omitted); first part: a second copy → exit 5 (G2) |
| 3 | `repaired` with a copy of Q′ | C201 (:1754) | accepted, still `repaired`; held `count` 2 of Q′'s own identity, plus its fingerprint |
| 4 | L3: F8 stale, F9 fresh | C202 (:1755), C203 (:1756) | F8 `m` on R → exit 5, `x` → exit 5 (L3); F9 `m` on R → the repair rebound again, `x` → `rejected` |
| 5 | decision A: pre-repair offer-`other` review, `x` | C203 (:1756) extension; cell :873 | F1 with `x` → exit 5; C156's later review with `m` cleared and `x` → exit 5 (at the table) |
| 6 | decision 2 (a) | C159 (:1742); cells :862, :863 | F8 `?` or omitted → accepted, no-op plus report; the reason says F8 pre-marked nothing, and that the orphan it showed was the claim on Q, not the one on Q′. Offer-`other` reason covers both kinds of review; F1 `?` → exit 5 |
| 7 | A11 point 1 | C206 (:1759) | F7 `m` on R recorded, then F7 as written → exit 5 (G2); F7 as written twice → accepted both times; after apply → no-op (K3) |
| 8 | A11 point 3 | C207 (:1760) | C27's file (`no_chosen_match`) and C31's variant (`fx_confirmation`): `x` recorded, then as written → exit 5 (G2) |
| 9 | `count`, point 2 | C209 (:1762) | held `count` 1 → accepted; with a copy of A → exit 5 (G2); the comment names `x` under `no_create_multi` |
| 10 | restore of Q; coverage; A12 parts | C158 (:1741), C34 (:1622), C160 (:1743) | C158 accepted, Q restored (A12 (i) for F8, (ii) for C156's later review); C34 coverage kept by H, ended by J (see §3.1); C160 accepted (A12 (i)) |
| 11 | #208 | question 31 (:2046-2048), `[i208]` (:2135) | link definition present; `docs_links` passes |
| 12 | A12 | C208 (:1761) | G as written or without the row after C153 → exit 5 (G2); F8 `?` → withdrawn; after C156's later review is saved, F8 `?` → exit 5 |
| 13 | scope | L3 (:892-913), G2 A12 (:944-954), question 30 (:1997-1999, :2016-2026), question 32 (:2049-2064), cells :867, :872, :873 | each names `applied` and/or `approved`/`repaired`; question 32 names BASE :769 (C122) and BASE :744 (C149) as the exceptions |

## 7. (O), (C), (P), (7)

- **(O)** I re-read every added or amended sentence that states L3, decision A or A12:
  - L3 at :892-913;
  - question 30 at :1997-1999 and :2016-2026;
  - question 32;
  - cells :861, :862, :867, :872 and :873;
  - C159 and C203.

  The results:
  - Each names `applied` and/or `approved` with Match `repaired`, or sits in a cell or case that does.
  - None is stated for the whole table, and L3 and question 32 say so.
  - L3, A11 and A12 only refuse. A11 and A12 say they change no cell.
  - New prose that mentions a table outcome cites the table ("the decide table's cells …", "the table's `x` …"). The self-check in §2 item 1 backs the one claim the prose makes about a group of cells.
- **(C)** Among BASE's cases, only C14 and C138 changed. I compared every BASE case row with its v6 row. v6's changes against v5 touch no part of R2, R5, R6 or *Conventions*. R1 and R3 change only through (A): A11's R1 mirror, which the brief asks for, and A1. The stage 1 table is as in v5. (R) checks the table rows mechanically.
- **(P)** The grep prints `0`.
  - The interim question lists `unverified` only (v6 :2096-2101).
  - Question 12 is closed, as in v5, plus A11's sentence.
- **(7)** The new fixture data is synthetic, in the spec's existing style:
  - N: −40,00 EUR, `Ausgaben:Haushalt`, 2026-08-22;
  - the `fingerprint` reuses the spec's existing synthetic hash;
  - C209 reuses E2's synthetic entries.

  There are no real names, institutions or values.

## 8. Checker outputs (patched tree, run from the harness root, verbatim)

```
$ python3 -I results/issue_199/check-decision-table.py <target>/docs/design/specs/review-file/v1.md
63 rows, 3360 cells: 0 uncovered, 0 with more than one outcome
exit 0

$ python3 -I results/issue_199/check-table-ownership.py --diff BASE <target>/docs/design/specs/review-file/v1.md --own Status=applied --own Match=repaired
diff: 3360 cells, 1120 owned (1120 changed), 0 problems
exit 0

$ python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_204/brief.md <target>/docs/design/specs/review-file/v1.md
ok   `pin: Status=applied; Match=none; Offer=other; Decision=create; Same=yes; Edited=no => no-op`  (2 cells, 0 wrong)
ok   `pin: Status=applied; Match=search; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`  (2 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=match; Same=yes; Edited=no => no-op`  (6 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Offer=orphan; Decision=match; Same=yes; Edited=no => no-op`  (6 cells, 0 wrong)
ok   `pin: Status=applied; Match=none,search,chosen,rebound; Decision=keep,omitted; Edited=no => no-op`  (64 cells, 0 wrong)
ok   `pin: Status=applied; Match=search; Orphaned=no; Offer=other; Decision=create; Same=no; Edited=no => exit 5`  (1 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=reject; Edited=no => exit 5`  (12 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`  (6 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=match; Same=no; Edited=no => record`  (3 cells, 0 wrong)
ok   `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=reject; Edited=no => record`  (6 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=no; Decision=keep,omitted; Edited=no => record`  (8 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=orphan; Decision=keep,omitted; Edited=no => no-op`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=no; Decision=match; Same=yes; Edited=no => record`  (2 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen; Orphaned=no; Offer=other; Decision=match; Edited=no => record`  (2 cells, 0 wrong)
ok   `pin: Status=approved; Match=rebound; Orphaned=no; Decision=match; Same=yes; Edited=no => record`  (2 cells, 0 wrong)
ok   `pin: Status=approved; Match=chosen,rebound; Orphaned=yes; Offer=other; Decision=match => exit 5`  (8 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=match => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=pending,skipped,rejected,unverified,applied; Match=repaired => unreachable`  (560 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=reject => exit 5`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=orphan; Decision=reject => record`  (4 cells, 0 wrong)
ok   `pin: Status=approved; Match=repaired; Orphaned=no; Decision=reject => record`  (8 cells, 0 wrong)
22 pins, 0 failing
exit 0

$ python3 -I results/issue_198/check-0005-anchors.py <target>/docs/design/specs/review-file/v1.md <target>/docs/design/proposals/draft/0005-beancount-ledger.md
13 fragments, 0 unresolved
exit 0

$ grep -c "#199\|i199\|#204\|i204" docs/design/specs/review-file/v1.md
0
exit 1 (grep exits 1 on no match)
```

Red baselines, with each command's own exit code (no pipe hides it):

```
BASE (c1788b8), (R) with BASE as both arguments:
diff: 3360 cells, 1120 owned (0 changed), 1120 problems
  owned cell still interim (line 790): Status=pending, Match=repaired, Orphaned=yes, Offer=orphan, Decision=keep, Same=yes, Edited=yes
  … (1119 more of the same kind)
exit 1

BASE (c1788b8), (K):
FAIL `pin: Status=applied; Match=none; Offer=other; Decision=create; Same=yes; Edited=no => no-op`  (2 cells, 1 wrong)
FAIL `pin: Status=applied; Match=search; Offer=other; Decision=confirm; Same=yes; Edited=no => no-op`  (2 cells, 1 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Offer=other; Decision=match; Same=yes; Edited=no => no-op`  (6 cells, 3 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Offer=orphan; Decision=match; Same=yes; Edited=no => no-op`  (6 cells, 3 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=match; Same=no; Edited=no => record`  (3 cells, 3 wrong)
FAIL `pin: Status=applied; Match=search,chosen,rebound; Orphaned=yes; Offer=orphan; Decision=reject; Edited=no => record`  (6 cells, 6 wrong)
FAIL `pin: Status=approved; Match=repaired; Orphaned=no; Decision=keep,omitted; Edited=no => record`  (8 cells, 8 wrong)
FAIL `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=keep,omitted; Edited=no => exit 5`  (4 cells, 4 wrong)
FAIL `pin: Status=approved; Match=repaired; Orphaned=no; Decision=match; Same=yes; Edited=no => record`  (2 cells, 2 wrong)
FAIL `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=orphan; Decision=reject => record`  (4 cells, 4 wrong)
FAIL `pin: Status=approved; Match=repaired; Orphaned=no; Decision=reject => record`  (8 cells, 8 wrong)
(11 `ok` lines and the per-cell detail lines omitted)
22 pins, 11 failing
exit 1

v5 tree (BASE + iteration-v5/patch.diff), (K):
FAIL `pin: Status=approved; Match=repaired; Orphaned=yes; Offer=other; Decision=reject => exit 5`  (4 cells, 4 wrong)
        {… 'Offer': 'other', 'Decision': 'reject', 'Same': 'no', 'Edited': 'no'} -> line 864: 'record rejected ([§8.2][s82]): no approval, the claim released; the ledger stays byte-iden'
        (3 more cells, the same row)
22 pins, 1 failing
exit 1

v5 tree: (T) 61 rows, 3360 cells: 0 uncovered, 0 with more than one outcome, exit 0; (R) diff: 3360 cells, 1120 owned (1120 changed), 0 problems, exit 0
```

## 9. Gate and commit hooks

- **`./engine/nox.sh gate`** (the project's wrapper; `PDCA_WORKTREE` set to the worktree) on the final tree: `GATE EXIT 0`.
  - All 8 sessions succeed: gate, fmt, lint, types, test-3.14 ("2141 passed, 1 skipped, 15 deselected"), licences-3.14, typos, docs.
  - docs output: "lint_docs: OK (7 ADR(s) checked)"; the 6 docs-check unittests OK; "docs_links: 178 relative links in 44 Markdown files, 0 broken"; "adr_index: 7 ADRs, 0 problems".
- **Commit hooks** (`.pre-commit-config.yaml`). I ran them directly, without staging, so the worktree index the harness diffs stays clean. The installed hook sets `GITLEAKS_CONFIG` to `<git-common-dir>/secret-guard-gitleaks.toml` (gitleaks' default rules), and I used that same policy.
  - forbid-machine-local-files: the path does not match the hook's pattern, so it passes.
  - gitleaks, staged-blob form (`gitleaks stdin --no-banner --redact --ignore-gitleaks-allow` on the file's bytes; no `.gitattributes` rule applies to `.md`): "no leaks found", exit 0.
  - gitleaks on the patch (`git diff c1788b8 -- …v1.md | gitleaks stdin …`): "no leaks found", exit 0.
- The DCO sign-off belongs to the publish step's commit. Do commits nothing.

## 10. Refuting my own evidence (the three questions)

- **(a) Genuine red? Yes.**
  - With the fix reverted, which is BASE itself, (R) exits 1 (1120 owned cells still interim) and (K) exits 1 (11 of 22 pins failing).
  - With only the previous attempt (v5), (K) exits 1 on exactly decision A's pin (4 cells at v5 :864).
  - I ran all three, and §8 pastes them. With v6 all of them exit 0.
  - The judgement items (A11, A12, `count`/`fingerprint`, decision 2's reasons) have no table axis, so no checker can go red on them. The brief binds them to the checklist, and their red is the v5 text, read as the brief's repro instructs:
    - v5 :908-913 guards only held matches, so C206 and C207 would be accepted;
    - v5 :603-604 with :914-920 bound by the line's number, so C209's copy of A would be accepted;
    - v5 has no A12, so C208's G would withdraw the repair.
- **(b) Production path? Yes.**
  - The "production" artifact is the spec. The checkers read the real patched `v1.md` in the worktree, not a copy.
  - BASE is `git show` of the base commit, compared with `cmp`.
  - The checkers are the harness's own, unedited.
  - The gate ran through `./engine/nox.sh` on the worktree.
- **(c) Fixture includes the fault? Yes.**
  - The pins include the exact cells that carry decision A, the 4 that failed on v5, and decision 2's cells.
  - (R) covers all 1120 owned cells, none curated out.
  - For the judgement items, each case includes the failing scenario, not only the happy path:
    - C206: the stale file after a newer decision;
    - C207: the exemption line after rejection;
    - C208: the pre-repair review;
    - C209: the extra copy of A.

## 11. Ruled out

- **Editing a pin or a checker script:** forbidden, and not needed. Every pin passes, and none looks wrong against 0005.
- **Touching 0005** (#208 amends it), **0004**, `unverified` rows, #205's BASE :775 clause, and the out-of-scope cells BASE :744/:762/:769: none changed. Question 32 names :744 and :769 as follow-ups.
- **Re-submitting v5's single `reject` row:** that was the rejected approach. It is split (§2, item 1).

## 12. Scratch

`.pdca-scratch/` in the worktree is untracked and not in `patch.diff`. It holds:
- the BASE and v5 copies;
- the diffs;
- the gate logs;
- the scratch pins and their output;
- the apply-check copy.

It is left for the harness to reclaim.
