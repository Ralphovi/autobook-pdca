# build-notes.md: issue_211 (iteration 2)

This is the builder's rationale for the human at sign-off. It is withheld from the reviewer.

- **BASE:** `3e494e1` (`pdca-integrate: issue_32`, on top of `f0adabc`, `issue_210`). `$PDCA_VERIFY_BASE`
  is unset in the Do environment, so BASE is the bundle's `stack-base-tip`. A copy of BASE's `v1.md`
  is in the bundle as `base-v1.md` (blob `e10b9de`).
- **Change:** one file, `docs/design/specs/review-file/v1.md`, +205 / −25. `patch.diff` is the
  worktree's `git diff HEAD`.
- **Test:** none in the target (docs only; C4-verify UNVERIFIABLE, as the brief says).
- **Line references:** "BASE N" is `v1.md` at `3e494e1`. "v1.md:N" is the patched file. `0005:N` is
  the proposal at the same commit.
- **New bundle files for (K):** `run-checks.sh` runs every binding check, with a timeout on each
  call. `checker-outputs.txt` holds its output. Iteration 1's C4 finding was that (K)'s script and
  result were not in the bundle. The nine pins are the backticked `pin:` spans of
  `results/issue_205/brief.md:33-41`. The checker is `results/issue_203/check-pinned-cells.py`.

## 0. What this iteration changes, finding by finding

Iteration 1's patch is the starting point. The six carry-forward findings, and the fix for each:

| # | Finding (carry-forward) | Fix | Where |
|---|---|---|---|
| 1 | C4: (K)'s script and result were missing from the bundle | `run-checks.sh` and `checker-outputs.txt` added to the bundle | bundle |
| 2a | C5: R5 said "`-` on every line" even where R4 writes `m` | R5's render sentence now says: `m` on the line R4 pre-marks, where it pre-marks one; `-` on every other line; `-` on every line when the line is recorded without its mark or `held_match` is `null` | v1.md:1283-1286 |
| 2b | C5: U1's unmarked held line conflicts with *Conventions* (BASE 137), R1 (BASE 322-325), R3 (BASE 550) and G2 (BASE 1013-1016), which all read the `held_match` line as one carrying `m` | New paragraph *The line recorded without its mark* states the one explicit exception: for *Conventions*, R1, R3 and G2 that line is the pre-marked line, with `-` in place of its `m`. G2's re-assertion sentence now names it | v1.md:1165-1177, v1.md:1019-1021 |
| 2c | C5: C46's U2 omission was not exercised separately | C199 gains "U2 with `5e6f70` deleted with its lines": accepted, nothing withdrawn | C199 |
| 3 | The evidence clause contradicted R3 *Empty is not none* (BASE 687-693) | The clause is now "it has no settlement evidence: no settlement screen applies to it (no set), or the one run for this review holds no entry for it (an empty set)" | v1.md:1146-1149 |
| 4 | The MUST to record the line could not always be met (an edited Autobook-created match that is no longer of kind `m`) | The pre-mark and the unmarked line both need "a line of kind `m` stands for the recorded entry alone". Otherwise `held_match` is `null`: for a shared line, **and** for an entry that no longer passes the predicate. The second `u`-abort bullet is now keyed on the line's `entries` holding the row's `chosen`/`rebound` `matched_entry`, so it also covers that entry where it shows as `e` | v1.md:1179-1190, v1.md:1199-1201 |
| 5 | R5's replacement rule (BASE 1286-1297) disagreed with the new text when the line is shared (`held_match` `null`): the base exemption is keyed on `held_match` being `chosen`/`rebound` | The exemption is extended: "The same holds where the review record's `held_match` is `null` and `decide` finds the row `unverified` … with a `chosen` or `rebound` match". C191 gains the adversary's input (`u` typed on N's line): the judgement covers Z and N | v1.md:1308-1314, C191 |
| 6 | The stage-2 `u` refusal was missing from R4's list of stage-2 checks (BASE 719-722) and from *Live checks* | Added **L4** to *Live checks* and changed "L1, L2 and L3" to "L1 to L4" in *Order of the checks*. R4's section, R5 *Syntax* and C191/C195/C196 now cite L4 | v1.md:720, v1.md:906-909, v1.md:1205-1207, v1.md:1237 |

Resolution 2's sentence (v1.md:1324-1330) now matches finding 5. It covers an unchanged save, and
**any** file that marks no `u` under such a row. Those make no judgement move, and every record's
`unrelated` stays as it is. Without that wording, R5's general "record the resulting judgement in
this record, `null` in every other" (BASE 1224-1228) would *move* an unchanged judgement to the new
record. A `u` the user types there adds to the judgement in force.

### Two deviations from the brief's (C) prose list, for the human

1. **L4 sits outside the (C) list.** The new bullet goes in *Live checks*, and the one-word list
   change in *Order of the checks* (BASE 719-720) is also outside the list. Iteration 1 kept the
   refusal inside R4's own section, and the reviewer rejected that: the stage-2 list reads as
   exhaustive. Not naming it in the list leaves the defect in place. The change adds no outcome
   and moves no cell; (R) is 0 problems either way.
2. **G2's second sentence (BASE 1013-1016) gains one clause** ("or typed on an `unverified` row's
   line that R4 records without its mark"). I read it as part of "G2's re-assertion sentence",
   because it defines which `match` is a re-assertion.

## 1. For the human: read this first (carried from iteration 1, still true)

1. **#32's writer, already on this stack, does not conform to the new rules.**
   - `src/autobook/pipeline/review_file.py:354-362` (`_held_match`) and `:548-560` (`_row_lines`)
     write `m` on **every** `unverified` `chosen`/`rebound` row whose claim is not orphaned.
   - It does not check for a re-proposal, settlement evidence or a multi-currency source.
   - `tests/test_review_file.py:726-727` asserts that behaviour.
   - So C187 (the `1c3e5a` half), C188 and C193 would fail against that code. It is the saved
     default the brief's invariant forbids. Code is out of scope here, so this needs a #32 fix or
     a new issue before that writer ships.
2. **`1c3e5a` (X) is not pre-marked in U2.** The brief's exclusions include a multi-currency source
   account (`0005:1252-1253`), and `1c3e5a` is on one. An `approved` chosen match on such an account
   **is** pre-marked (#204, C24). Open question 33 says so.
3. **No matched `unverified` row on a settlement account is ever pre-marked.** Its own match moves
   the settlement account inside the window, so it is in its own settlement evidence
   (`0005:3229-3230`, taken literally). #204's `approved` pre-mark has no evidence clause. I did not
   touch it (out of scope).
4. **A `u` on a `search` row's shared line is accepted (C194).** Resolution 3 mandates this. The
   adversary raised it as a human question, and it is in `deferred-findings.json`. If you disagree,
   it is an `iterate-plan`.
5. **The brief's "C145" is #199's numbering.** BASE C145 is a different case. The fresh-reapproval
   case is C197.

## 2. Design choices

- **The unmarked held line as a named exception.** *Conventions*, R1 and R3 are frozen by (C), so I
  did not edit them. The exception sits in one sentence of the new R4 paragraph (v1.md:1170-1173, *The line recorded without its mark*),
  which names every rule it reaches. It does not just assert that the rules "read" the line that way.
- **The exemption's live key (finding 5).** The review record does not hold the row's status. So
  the null-`held_match` exemption is keyed on what `decide` finds under the lock: `unverified` with
  a `chosen`/`rebound` match. `unverified` is stable while the file can be decided, because
  `resolve` and `x` both give a new revision (exit 3). Residual: a `search` row reapproved as
  `chosen` by `m` keeps its revision (C179). An older review of that row with `held_match` `null`
  (only a shared `search` line gives that) would then get the exemption, though `review-file` wrote
  R5's usual marks there. It is an edge of an edge, and no case reaches it.
- **G2's wording** "`approved`, or, for one decoded from `m`, `unverified`" is narrower in letter
  than the brief's "`approved` or `unverified`". A held match is never recorded for an
  `unverified` row, so behaviour is the same (unchanged from iteration 1).
- **The row's own entry** is identified by `autobook-id` = the row's proposal ID. `applied_entry` is
  NULL on an `unverified` row (`0005:1368`).
- **No case for finding 4's edited-entry fallback.** Building one in E4 needs a matched entry that
  Autobook created and that carries an `autobook-id`. Every E4 match is hand-written, so the case
  would need a new example. The text cites C136, G2's case of that entry state. Add a case if you
  want the fallback pinned.

## 3. Changed sentences, with BASE lines (C)

| BASE line | Change |
|---|---|
| 719-720 | *Order of the checks*: "L1, L2 and L3" → "L1 to L4" (deviation 1) |
| after 904 | *Live checks*: new L4 bullet (deviation 1) |
| 1009-1010 | G2's re-assertion sentence: adds `unverified` for a `match` decoded from `m` |
| 1015-1016 | G2's second sentence: adds the line R4 records without its mark (deviation 2) |
| 1079-1080 | Removes "whether it pre-marks an `unverified` row comes with [#211]" |
| after 1126 | New R4 *Pre-marking an `unverified` row*: the condition, the exclusion sentence, the comment, *The line recorded without its mark*, the no-line case (shared line or edited entry), the `u` aborts (→ L4) |
| 1152 | R5 *Syntax*: one sentence pointing at those aborts (L4) |
| after 1197 | R5 *Keeping and replacing it*: what `review-file` writes under such a row |
| 1219 | R5: the extension of the `-`-ends-no-coverage exemption to `held_match` `null` (finding 5) |
| after 1228 | R5: resolution 2's sentence |
| 1327-1328 | *Conformance* case index: adds C187 to C199 and C210 |
| after 1531 | E4: the `5e6f70` bullet |
| 1544-1548 | E4: the U1 paragraph. Removes the #211 sentence, states `held_match`, "without its mark" |
| after 1555 | U1 block: the three `5e6f70` lines |
| after 1562 | U2 paragraph and block |
| 1564-1565 | "Each case of E4 starts from…": adds U2 |
| 1740 | C13: removes the #211 parenthetical only |
| after 1913 | C187 to C199 |
| after 1923 | C210 |
| after 2227 | Open question 33 |
| after 2296 | Two *Left open* items: own entry outside the settlement screen; S2 through an `applied` row |
| 2360 | Removes `[i211]` |

**Decide-table *Cases* column only.** BASE and patched line numbers are the same.

| Line | Row (`unverified`) | Added |
|---|---|---|
| 845 | `keep`, `omitted` | C189, C191, C192, C193, C194, C196, C199 |
| 847 | `skip` | C199 |
| 850 | `reject` | C195, C196 |
| 853 | `chosen`/`rebound` `match`, Same `yes` | C190, C192, C193, C197 |
| 855 | `create`/`confirm`, Same `no` | C194 |
| 857 | orphaned after the review | C210 |

## 4. Binding checks

All of them are in `checker-outputs.txt`, produced by `run-checks.sh`. Summary:

- **Precondition on BASE:**
  - (T) 76 rows, 3360 cells, exit 0.
  - (K) 9 pins, 0 failing.
  - `--diff BASE BASE --own Status=unverified`: 560 owned (0 changed), 0 problems.
  - `grep -c '#211'` = 3.
- **Patched:**
  - (T) exit 0.
  - (K) 9 pins, 0 failing.
  - (R) `unverified`: 0 problems. (R) `pending`: 0 problems.
  - (8) 14 fragments, 0 unresolved.
  - (P): 4 on BASE → 0 patched.
- **Case IDs:** a one-off check found 210 case rows, no duplicates, and no cited case that is
  undefined.
- **(6)** `./engine/nox.sh gate` on the worktree after the last edit: see §6 below.
- **Commit hooks:** the target's hooks are secret guards only, and no formatter applies to
  Markdown. `typos` runs inside the gate.
- **(7)** Every new fixture uses synthetic names and amounts (Zeta Markt, Muster, round sums).

## 5. Refuting my own evidence (forced)

- **(a) Genuine red? Only for (P).**
  - On BASE (`base-v1.md`), (P) prints 4. Patched, it prints 0.
  - (T), (K), (R), (8) and the gate are green on BASE as well. They show nothing broke, not that
    the new rules are right.
  - The semantic red ("U1 with `m` on M's line has no decoding on BASE") is a reading. On BASE,
    E4 has no `5e6f70` at all.
- **(b) Production path?** Only the document. The checkers parse the patched `v1.md` itself. No
  `decide` exists yet, and #32's writer does not conform (§1.1).
- **(c) Fixture includes the fault? Yes, on paper.** The cases cover:
  - the re-proposed row (C188);
  - settlement evidence (C193);
  - both shared-line kinds (C191, C194), and a user `u` beside a null `held_match` (C191);
  - the row's own entry (C196);
  - the omitted pre-marked row (C199);
  - the claim orphaned after U2 (C210).

  None of them is executed.

No external dependency was missing: `nox` and `autobook-checkout` were both present. I made no
commit, push or PR.

## 6. Gate

- I ran `./engine/nox.sh gate` with `PDCA_WORKTREE` set to the worktree. Every session succeeded:
  fmt, lint, types, test-3.14, licences-3.14, typos and docs.
  - test-3.14: 2221 passed, 1 skipped, 15 deselected.
  - docs: `docs_links: 179 relative links in 44 Markdown files, 0 broken`.
- A few reflow edits to `v1.md` landed while that run was in progress. So I re-ran
  `./engine/nox.sh typos docs` on the final text, and both succeeded (`adr_index: 7 ADRs, 0
  problems`).
- `patch.diff` is byte-identical to the worktree's `git diff` after the last edit.
- The log is in the worktree at `.nox/pdca-gate-211.log`, which git ignores.
