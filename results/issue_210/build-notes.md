# build-notes.md: issue_210, iteration 6 (carry-forward of v5)

This is the builder's rationale for the human at sign-off. It is withheld from the reviewer.

- **Target:** `Ralphovi/autobook`, built on `stack-base-tip` `956a92c` (`pdca-integrate: issue_204`).
  `$PDCA_VERIFY_BASE` is unset, so BASE is `956a92c`.
- **Worktree:** `/home/eddie/development/autobook/autobook.pdca-wt-l0`, at HEAD `956a92c`.
- **One file changed:** `docs/design/specs/review-file/v1.md`, with 253 insertions and 31 deletions
  against BASE.
  - `patch.diff` is byte-identical to the worktree's `git diff HEAD`.
  - It applies to `956a92c` (`git apply --cached --check`, run with the index equal to HEAD).
- **Test:** none ships in the target. The change is docs only, so C4-verify is UNVERIFIABLE by
  construction, as the brief says (`brief.md:306`).
  - The binding checks are the harness scripts (T), (R), (K) and (8).
  - Their record is `checker-outputs.txt`, regenerated in this iteration.
- **Line references:**
  - `v1.md:N` is the patched file (BASE plus `patch.diff`).
  - `BASE v1.md:N` is the file at `956a92c`.
  - `0005:N` is `docs/design/proposals/draft/0005-beancount-ledger.md` at `956a92c`. The patch
    does not change it.

## 1. What this iteration changes, and why

- **Starting point.** I started from v5's result, `iteration-v5/patch.diff`, applied unchanged to
  `956a92c`; it applied cleanly. v5 had already made the re-plan's edits on top of v4: (G1-R),
  (D3), (T5) and (G1-P). The carry-forward asks me to address v5's findings, not to rebuild
  v4 → v5.
- **v5 → v6 delta.** It touches 6 places, all inside this child's scope (§2).
- **Carry-forward items:**

| # | v5 finding (carry-forward) | What I did |
|---|---|---|
| 1 | C4: the checker scripts and `checker-outputs.txt` were not in the review bundle | I re-ran every (E) block on the final text and replaced `checker-outputs.txt`. The reviewer's sandbox receives only `patch.diff`, `brief.md`, `check-gates.json` and `gate-logs/` (`brief.md:307-312`). This is the harness limit the brief names, and Do cannot close it. The human re-runs (E) at sign-off. The brief's Act candidate (a bundle-scoped `[[gates.checks]]` row for (T)/(R)/(K)/(8), `brief.md:441-443`) is what would close it for good. |
| 2 | "Nothing the spec names records the posting accounts of Y, so C184's exit 0 lacks a source" (adversary) | G1's reach now says where staging recorded the accounts. For the entry the row held when `resolve` left it `unverified`: the kept approval evidence and check inputs (`0005:2219-2221`). For an entry rebound since then, which no journal held: the review record that holds the rebind's approval. Its `shown` names the searched account, and the line's `account`, or the `postings` of a `(split)` line, names the others (R1, R3). C184, question 35 and question 36 cite this. |
| 3 | "U1 drops candidate lines that both the *Conformance* rule and the C172 chain variant require" (adversary) | U1 now shows, under each of `0b1c2d` and `2d4f6a`, the entry the other row wrote (two `-` lines). The sentence above the block says why. C47 and C48 now say "deleted with its line". |

### 1.1 Finding 2: where Y's accounts are recorded

- **The gap.** v5's reach was "as the approval evidence and check inputs that staging keeps with that
  row record it". In 0005 those are the journal's (`0005:2219-2221`). C181's rebind to Y is
  recorded by `decide` after `resolve` left `1c3e5a` `unverified`, so no journal ever held Y.
- **The source the spec already has.** R3's review record holds what the fix needs, with no
  change to its shape:
  - `lines` holds, per candidate line, the read-only fields as shown: the line's `account` (the
    other account of the entry), or `postings` for a `(split)` line (`v1.md:549`, R1
    `v1.md:234-241`, `:294-298`);
  - `shown` lists each entry under the account that was searched (`v1.md:550`);
  - none of these members changes after the review is recorded (`v1.md:638-639`);
  - the record that holds the row's approval is unique (`v1.md:641-650`).
  - A rebind is recorded "with the approval" (decide-table cell `v1.md:856`), so after C181,
    G's record holds the approval. G2 has just checked that Y still has the fingerprint G
    showed, and the fingerprint covers the postings (`0005:1376-1378`). So G's line for Y records
    the accounts Y posted to at the moment of the rebind.
- **The edits.**
  - G1, unlocatable bullet (`v1.md:968-985`): the reach sentence is split from its source, and
    the source is given for both cases, citing R1, R3, C181 and question 35.
  - C184 (`v1.md:1908`): X' reaches the accounts X posted to, as the kept evidence records them;
    Y' reaches the accounts Y posted to, as Y's line in G's review record records them. Each
    reach is now stated per entry. Before, it read "each holds … one it posted to: …, and
    `Ausgaben:Freizeit` for X' or `Ausgaben:Lebensmittel` for Y'". The outcome is unchanged.
  - Question 35 (`v1.md:2235-2253`): the second reading is stated, for G1's reach. It is v1's
    assumption that the kept evidence records those accounts, and that neither the field list nor
    a staging-only reapproval drops them (`0005:2248-2253`). If the recovery specification
    decides otherwise, G1's reach and C184's exit 0 are revised with it.
  - Question 36 (`v1.md:2277`): "as staging recorded them then (question 35)" replaces the old
    clause, which named the journal's evidence alone.
- **The adversary's counter-case, re-run by reading.** In the counter-case, Y's other posting at
  the time of the rebind was to `Aktiva:Bank:Haushaltskonto`.
  - G's line for Y would then show that account, so Y' would reach `0b1c2d` and `2d4f6a`, and
    `x` on `1c3e5a` would exit 5: G1 refuses a link through an entry that can no longer be
    located (`v1.md:943-949`, second bullet).
  - In E4 as written, Y's line shows `Ausgaben:Lebensmittel` (U1 `v1.md:1555`; E4
    `v1.md:1532-1534`), and Y is unchanged until C181's G is written.
  - So the two cases now differ by recorded data, and C184's exit 0 has a named source.
- **Ruled out: recording Y's accounts in the rebind cell.**
  - The alternative was to edit the rebind cell (`v1.md:856`) so the rebind records Y's posting
    accounts itself.
  - Cost: 1 owned table cell, plus a new member in R3's `baselines` shape, or a new staging
    field, to hold them. R3 is under (C) "Unchanged" (`brief.md:253`), and the data already
    exists in `lines` and `shown`.
  - Citing the existing record costs 0 shape changes and 0 table cells.

### 1.2 Finding 3: U1's candidate lines

- **The contradiction v5 left.**
  - *Conformance* requires that "within an example, every entry a row's screens find is shown
    under that row" (BASE `v1.md:1239-1240`, now `v1.md:1320-1321`, unchanged).
  - E4 says the entry each of `0b1c2d` and `2d4f6a` wrote is a candidate of the other
    (`v1.md:1525-1528`).
  - The brief's own C172 chain is "as in U1" (`brief.md:186-192`), and it shows such lines.
  - v5's U1 showed none.
- **A second inconsistency it caused.** R3, *Every shown entry is on a line* (`v1.md:582-592`),
  makes `decide` abort `a` on a row whose record holds an entry in `shown` that no line holds
  (C85).
  - Either U1's record for `0b1c2d` left out the entry its own screen found, against
    *Conformance*,
  - or C45's `a` on `0b1c2d` (accepted, a reapproval) contradicted R3.
  - Showing the lines removes both problems.
- **The edit** (`v1.md:1540-1552`): two lines, each marked `-`.
  - Under `0b1c2d`: `0b1c2d.m6e8a0c2e4b57`, 2026-09-02, −64,30 EUR, `Ausgaben:Lebensmittel`, the
    entry `2d4f6a` wrote.
  - Under `2d4f6a`: `2d4f6a.m7f9b1d3f5c68`, 2026-09-01, −64,30 EUR, `Ausgaben:Lebensmittel`, the
    entry `0b1c2d` wrote.
- **Why each field is what it is:**
  - **Kind `m`.** Each entry passes the other row's match predicate in the source account and
    currency, within ±5 days, and claims are checked at parse (R1 `v1.md:217-220`). Under
    `no_chosen_match`, an `m` on such a line still aborts (R1 `v1.md:330-334`), as for E1's
    `6a7b8c` (`v1.md:1366-1370`).
  - **Narration `Mustermarkt`.** The description is not compared (`v1.md:304`). It mirrors E2's
    entry that Autobook created, `Uebertrag`, shown for the memo `UEBERTRAG` (`v1.md:1433`).
  - **The hex digits are new.** Each of `6e8a0c2e4b57` and `7f9b1d3f5c68` had 0 hits in the file
    before the edit.
- **The sentence above the block.** It names what the block shows and keeps the brief's #211
  sentence: "What else a review shows under an `unverified` row is [#211][i211]'s."
  - **The deviation from the brief, for the human to confirm.** The brief says the block "shows
    row lines and the candidate lines this child's cases mark" (`brief.md:207`). The two new
    lines are marked in no case.
  - I add them because the carry-forward requires it, *Conformance* requires it, and so does the
    brief's own C172 chain text.
  - They are not #211's material. In #205's split, #211 holds "U2 and the settlement-screen
    self-entry lines" and the "own entry outside the settlement screen" item
    (`results/issue_205/split-proposal.md:63`, `:66`). These two lines are neither: each is the
    *other* row's entry, so whether a row's own entry is shown stays with #211.
- **C47 and C48** (`v1.md:1771-1772`) now read "deleted with its line". R1 aborts on a candidate
  line without its row line (`v1.md:308-309`). So a row deleted without its new line would make
  C47's exit 0 and C48's exit 3 depend on the parse order, which 0005 leaves open (*Open
  questions*, *The order of `decide`'s checks*). C46 already said "deleted with its lines".
- **Ruled out: narrowing *Conformance* for `unverified` rows** (the adversary's other option).
  - Cost: a BASE rule sentence of *Conformance* (BASE `v1.md:1238-1240`) that every example
    relies on, plus a rewrite of the C172 chain's and C13's candidate lines as "case data". That
    is at least 3 sentences, one of them a BASE rule outside the brief's list.
  - It also contradicts the brief's (T5) text ("As BASE `v1.md:1239-1240` requires … as in U1").
  - Adding the lines costs 2 fixture lines, a 4-line sentence and 2 three-word phrases.

## 2. v5 → v6 delta, place by place

| Place (patched) | Change |
|---|---|
| G1, unlocatable bullet `v1.md:968-985` | Reach and source separated. The source is given for the kept evidence, and for a rebind recorded while `unverified` (R1, R3; C181; question 35). The reach and the three anchors are unchanged. |
| E4, U1 sentence + block `v1.md:1540-1552` | The sentence is rewritten as in §1.2, and two candidate lines are added. |
| C47, C48 `v1.md:1771-1772` | "deleted with its line" |
| C184 `v1.md:1908` | The reach is stated per entry, with its source. The outcome and the question-36 note are unchanged. |
| Question 35 `v1.md:2235-2253` | The second reading (the accounts), with its assumption and its revision clause |
| Question 36 `v1.md:2254-2290` | "as staging recorded them then (question 35)" at `v1.md:2277`. The tail `v1.md:2277-2290` is re-wrapped only, and its words are unchanged. |

Everything else is v5's text, byte for byte. `diff .nox/v5-v1.md docs/design/specs/review-file/v1.md`
(v5's file is BASE plus v5's patch) shows 9 hunks, all in these six places: patched `974-985`,
`1542-1552`, `1771-1772`, `1908`, `2242-2253` and `2277-2290`.

## 3. Precondition (checked on BASE)

- **BASE file.** `results/issue_210/base-v1.md` has the blob of
  `956a92c:docs/design/specs/review-file/v1.md` (`4336756…`, 2135 lines). See block 1 of
  `checker-outputs.txt`.
- **`--interim BASE --own Status=unverified`.** It reports
  `interim: 3360 cells, 560 deferred to later children, 112 problems` and exits 1.
  - Listed in full by the checker's own `cell_outcomes()` (block 3), all 112 are
    `owned, not interim`, `Match=repaired`, at BASE `v1.md:860`. That is the ruled exception
    (`results/issue_205/iteration-v3/SUMMARY.md:331`), so it is not a stop.
- **When I ran it.** I ran it in this iteration's evidence loop, after the edits. It reads only
  the BASE file, never the worktree, so its result does not depend on when it runs. It matches
  the brief's Plan re-run and v5's record exactly.
- **No other deferral to #205.** The #205/i205 hits on BASE (block 16) are exactly the brief's
  list:
  - `:42` (R6 intro, `:41-44`);
  - `:794`;
  - `:847` (inside the interim rows `:844-847`);
  - `:999`;
  - `:1177`;
  - `:1242`;
  - `:1601` (×2, C13);
  - `:2101` (inside the interim question `:2096-2101`);
  - `:2134` (`[i205]`).

  So no stop.

## 4. Amendments (A)

- **A6's pointer.** On BASE, R3 *A destination typed over* already says "This rule does not apply
  to an `unverified` or `applied` row … R4 decides those rows" (BASE `v1.md:679-681`, now
  `v1.md:675-677`; v5's notes gave the BASE line as `:675-677`, which is the patched line).
  R3 is unchanged under (C), and the decide table's `unverified` rows (`v1.md:842-858`) and G1
  now decide those rows.
- **C13 rewritten as a real case.** BASE `v1.md:1601` becomes `v1.md:1737`.
  - R's candidate line is shown.
  - Outcomes: `?`, omitted and `s` are no-ops; `a` is a reapproval; `m` exits 5; `x` gives
    `rejected`.
  - The parenthetical is re-pointed to #211.
  - This is v4's and v5's text, unchanged in v6.
- **The interim Open question removed.** It was BASE `v1.md:2096-2101`.
- **The clause "and an `applied` row is never booked again" dropped.** It was at BASE
  `v1.md:844` only, in the `keep`/`omitted` interim row. That row's replacement is `v1.md:842`,
  which cites §10.3 only. The clause now occurs 0 times.
- **The R6 intro deferral removed.** It was BASE `v1.md:41-44`.

## 5. Changed R4 prose, with BASE lines (C)

These are the only R4 sentences that changed:

1. **The precedence sentence naming G1.** BASE `v1.md:721-724` becomes `v1.md:717-722`: "the
   file-level rules G1, G2 and G3 … G1 also extends a rejection … and is the one rule here that
   overrides an outcome of the decide table". G1 itself says so too: "G1 overrides the decide
   table" (`v1.md:987`).
2. **The *Edited* definition.** BASE `v1.md:785-789` becomes `v1.md:783-789`. It is widened for
   `unverified` rows.
3. **The *Table format* interim note.** BASE `v1.md:793-795` becomes `v1.md:790-793`, with the
   "interim … #205" sentence removed.
4. **The re-pointed pre-mark deferral.** BASE `v1.md:998-999` becomes `v1.md:1077-1078`, now
   "[#211][i211]".
5. **G1.** New at `v1.md:927-994`. This iteration edited only `v1.md:973-985` (§1.1).

Also:

- G2 and G3 are unchanged (`v1.md:995-1065`).
- R1, R2, R3, R5, R6-FX/no-create and *Conventions* are unchanged.
- Every BASE case except C13 is unchanged.
- Every table row outside (R) is unchanged; (R) reports 0 problems.
- `docs/design/specs/README.md` has no diff (`git diff --quiet HEAD -- docs/design/specs/README.md`).

## 6. #211 references (P)

| Place | Patched line |
|---|---|
| R4's pre-mark deferral ("whether it pre-marks an `unverified` row comes with [#211]") | `v1.md:1078` |
| E4's note on the block ("What else a review shows under an `unverified` row is [#211]'s") | `v1.md:1545` |
| C13's parenthetical ("what else it shows for an `unverified` row is [#211]'s") | `v1.md:1737` |
| Link definition `[i211]` | `v1.md:2357` |

There is no other `#211` (block 15). The (P) grep prints `0` on the patched file and `16` on BASE.

## 7. Verification (the evidence is in `checker-outputs.txt`)

| Check | BASE | BASE + patch |
|---|---|---|
| Precondition `--interim` | 112 problems, all `Match=repaired` (exit 1, ruled) | — |
| (T) `check-decision-table.py` | — | 76 rows, 3360 cells, 0 uncovered, 0 double (exit 0) |
| (R) `check-table-ownership.py --diff` | BASE vs BASE: 448 problems, "owned cell still interim" (exit 1) | 560 owned, 448 changed, 0 problems (exit 0) |
| (K) `check-pinned-cells.py` (#205's 9 pins) | 5 of 9 failing (exit 1) | 9 of 9 (exit 0) |
| (8) `check-0005-anchors.py` | — | 14 fragments, 0 unresolved (exit 0) |
| (P) grep | 16 | 0 |
| `interim` on the 76 decide-table rows | 4 | 0 |

- **This iteration's own red → green, for U1 (supplementary, not part of the brief's (E)).**
  `.nox/u1-check.py` is an 18-line one-off in the worktree's ignored `.nox/`. It parses U1's block
  and asks whether each of `0b1c2d` and `2d4f6a` shows a line at the other row's date and
  amount.
  - On v5's file (`.nox/v5-v1.md`, BASE plus v5's patch): both are MISSING, exit 1.
  - On this file: both are present, exit 0.
  - It proves the fixture property only. That the property is *required* is the reading in §1.2.
- **Gate.** `./engine/nox.sh gate`, with `PDCA_WORKTREE` set to the worktree, which is
  `nox -s gate` there. I ran it after the last edit to `v1.md`.
  - All 8 sessions succeeded: 2141 passed, 1 skipped, 15 deselected.
  - typos: OK.
  - docs: `lint_docs: OK`, `docs_links: 179 relative links in 44 Markdown files, 0 broken`,
    `adr_index: 7 ADRs, 0 problems`.
  - The log is `.nox/pdca-gate-run-v6-final.log` in the worktree.
- **Commit hooks** (`.pre-commit-config.yaml`).
  - The target's hooks are secret guards only.
  - `gitleaks stdin --redact --ignore-gitleaks-allow` over the patched `v1.md`: "no leaks
    found".
  - The machine-local-files hook matches no path this patch touches.
  - `typos` on the file: clean.
  - No formatter applies to Markdown.

## 8. Refuting my own evidence (forced)

- **(a) Genuine red? Yes, for every mechanical criterion.**
  - With the patch reverted (BASE):
    - (R) exits 1 with 448 "owned cell still interim";
    - (K) fails 5 of 9 pins;
    - the (P) grep prints 16;
    - `interim` is on 4 table rows.
  - These checks do not bind this iteration's two content fixes. v5 passes them just as v6
    does. For those fixes:
    - U1 is red on v5 and green now under the supplementary check above.
    - The C184 source is falsifiable by reading only. In v5 the spec named no record holding
      Y's accounts. Now G1 (`v1.md:978-985`), C184 (`v1.md:1908`) and question 35
      (`v1.md:2243-2253`) name G's review record, whose members R3 defines
      (`v1.md:549-550`).
    - No grep proves the semantics, and I do not claim one does.
- **(b) Production path? Yes.**
  - Each checker parses the deliverable itself, the patched `v1.md` in the target worktree.
  - (R) diffs it against `base-v1.md`, whose blob equals `956a92c`'s (block 1).
  - The gate ran in the same worktree, after the last edit.
- **(c) Fixture includes the fault? Yes.**
  - BASE carries all four interim rows (448 cells), and the pins include the five that fail on
    BASE.
  - For finding 3, the check runs on v5's actual U1 block, the one the adversary flagged.
  - For finding 2, C184's fixture is the one with the fault: Y is rebound while `unverified`
    (C181), so the journal never held it, and the source now named covers exactly that entry.

## 9. Still for the human (not changed, as the brief scopes it)

- **v5's open observation on cell `v1.md:849`.** Its Offer is `any`, so on an `unverified`
  `search` row a `match` with Same `yes` under the offer `orphan` is recorded, where the same cell
  for a `pending`, `approved`, `skipped` or `rejected` row gives exit 5 (`v1.md:822`). See v5's
  notes §6, which include a 1-cell sketch. It is outside the re-plan's list, and I did not touch
  it.
- **The deferred findings.** `deferred-findings.json` holds the 8 items the carry-forward defers
  to the human. They are not build work, and I left them alone.

## 10. Housekeeping

- **Working files** are under the worktree's ignored `.nox/`, and none is in `patch.diff`:
  - `pdca-gate-run-v6.log` (a run on an intermediate text);
  - `pdca-gate-run-v6-final.log`;
  - `v6-patch.diff`;
  - `v5-v1.md`;
  - `u1-check.py`.

  I wrote nothing outside the worktree and the bundle directory.
- **Bundle files written:** `patch.diff`, `build-notes.md`, and `checker-outputs.txt`, which
  replaces v5's.
- **No push, no PR.**
- **Dependencies.** The brief names `nox` and `autobook-checkout`, and both were present. I met
  no dependency the brief does not name, so there is no NEEDS-HUMAN external-dependency item.
- **C4-verify stays UNVERIFIABLE.** This docs-only change ships no test. The harness checkers
  are the binding record, re-run deterministically by the human at sign-off.
