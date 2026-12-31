# build-notes.md: issue_211 (iteration 3)

This is the builder's rationale for the human at sign-off. It is withheld from the reviewer.

- **BASE:** `3e494e1` (`pdca-integrate: issue_32`, on top of `f0adabc`, `issue_210`). `$PDCA_VERIFY_BASE`
  is unset in the Do environment, so BASE is the bundle's `stack-base-tip`. The worktree
  `autobook.pdca-wt-l0` was clean at that commit. Its `v1.md` is blob `e10b9de`, byte-identical to the
  bundle's `base-v1.md`.
- **Precondition holds on BASE:**
  - (T) exits 0;
  - (K) gives 9 pins, 0 failing;
  - `--diff BASE BASE --own Status=unverified` gives 0 problems;
  - `grep -c '#211'` = 3.

  So Do proceeds.
- **Change:** one file, `docs/design/specs/review-file/v1.md`, +222 / −25. The patched blob is `1a9a858`.
  `patch.diff` is the worktree's `git diff` against `3e494e1` (`git apply -R --check` passes).
- **Test:** none in the target. The patch is docs only, so C4-verify is UNVERIFIABLE, as the brief says.
- **Line references:** "BASE N" is `v1.md` at `3e494e1`. "v1.md:N" is the patched file. `0005:N` is
  the proposal at the same commit.
- **Starting point:** iteration 2's patch (`iteration-v2/patch.diff`) applied cleanly to this
  worktree. Its §0–§3 rationale still holds except where §0 below changes it.

## 0. What this iteration changes, finding by finding

Iteration 2 had four carry-forward findings. This is the fix for each:

| # | Finding | Fix | Where |
|---|---|---|---|
| 1 | C4: the reviewer could not get (K), because the nine-pin checker and its result were "outside the supplied bundle" | Byte-identical copies of the four harness scripts are now in `checkers/`, in their `issue_NNN` layout, so the relative import in `check-pinned-cells.py:29` still resolves. The nine pins are in `checkers/k-pins.md`, copied verbatim from `results/issue_205/brief.md:33-41`. `checker-outputs.txt` has been regenerated on the final blob. It holds every binding check, the sha256 of each script, and a (K) run through the bundled copy, with the one-line command to repeat it | bundle |
| 2 | C5: R5's "records nothing, nor does any file that marks no `u`" also covered a typed `m`, an unchanged pre-marked `m` and `x` alone, so it suppressed the reapproval or rejection the table requires | The sentence is split into three. (i) A file that marks no `u` under a row `decide` finds `unverified` with a `chosen`/`rebound` match makes **no judgement move**: `decide` MUST leave every record's `unrelated` as it is. (ii) That rule is the judgement's only: the row line and an `m` (typed, or pre-marked and saved unchanged) are decoded and decided by the decide table (C190, C195, C197). (iii) Only an unchanged save of a review that writes `-` on the match line (`held_match` naming it without its mark, or `null`) "makes no judgement move and records nothing", which is resolution 2 | v1.md:1334-1345 |
| 2b | The same finding, in the exemption sentence (BASE 1220): it was keyed on `held_match` `null` only. So a U1 held line without its mark (`held_match` `rebound`) fell outside both BASE's pre-mark exemption and the extension, and R5's general "record … `null` in every other" (BASE 1226-1228) would have moved the judgement | The exemption now covers a row `decide` finds `unverified` with a `chosen`/`rebound` match, whether `held_match` names its line, with or without its mark, or is `null` | v1.md:1318-1324 |
| 3 | T5: no case for the illegal `a` on `5e6f70` (C177's `5e6f70` half), and none for C46's no-op rows in U2 with U2's pre-mark still present | **C211**: `a` on `5e6f70` in U1; and U2 with the `m` cleared and `a`. Both exit 5: `a` decodes as `create` (stage-1 table, v1.md:737, `held_match` `rebound`), and a create is not the decision the row holds. **C212**: U2 with `s` on `0b1c2d`, `1c3e5a` deleted, and `5e6f70`'s pre-mark left as written. `0b1c2d` and `1c3e5a` record nothing, while `5e6f70` gets the same rebind seen again. It also pins that `1c3e5a`'s unmarked `held_match` decodes `omitted`, not a held `match` (R3) | v1.md:2085-2086; Cases column; case index v1.md:1444 |
| 4 | Adversary: L4's named inputs (status, `matched_entry`, `match_source`) cannot identify the row's own write, since a create has `matched_entry` NULL. Nit: L4 sat between L2 and L3 | L4 is moved after L3. Its inputs are now the row's status, `matched_entry`, `match_source` **and proposal ID**, plus the review record's `held_match` and the line's `entries`. It states the rule for the own write: an entry Autobook created is identified by its `autobook-id` (`0005:1381`, and `0005:1409` "its proposal ID (the entry's `autobook-id`)"), so a line holds the row's own write where one of its `entries` has the proposal ID as its `identity`. L4 also says it needs the row's live state, not a ledger entry. That qualifies the *Live checks* lead-in "These need the loaded ledger" (BASE 889), which I left unedited | v1.md:927-936 |

### One further wording fix: an adversary finding the driver deferred (human)

`v1.md:1158` used to say that the three clauses are added to "every exclusion that **already** stops a
pre-mark". For the multi-currency source, that is false against BASE question 12 (BASE 1964-1998,
now v1.md:2127-2161). Question 12 reads §7's "no line is pre-marked" as barring only `a`, so BASE
pre-marks `m` there on an `approved` row (C24).

The sentence now says plainly that v1 reads those 0005 rules as barring this `m` too, although
question 12 reads §7 otherwise for an `approved` row, and it points to question 33. Question 33 now
cites question 12. No outcome or case changes. **Whether the two readings should differ is still
the human's call** (deferred-findings.json). I only removed the false "already".

### Deferred findings I did not act on (human judgement, per carry-forward)

- **A `u` on a `search` `unverified` row's shared line (C194) is accepted.** Resolution 3 orders it,
  and the brief makes the resolutions binding. Changing it is an `iterate-plan`.
- **Prose outside (C)'s list.** The changes concerned are:
  - the L4 bullet and "L1 to L4" (BASE 719-720);
  - E4's U1 paragraph;
  - the case index;
  - the shared-line paragraph, which sits in R4, not R2.

  The L4 change answers iteration 1's finding that stage 2's list reads as exhaustive. Each is
  listed in §3 for you to accept or reject.
- **The C1 prior-art and validation items** are for the human.

## 1. For the human: read this first (carried forward, still true)

1. **#32's writer, already on this stack, does not conform to the new rules.**
   - `src/autobook/pipeline/review_file.py:354-362` (`_held_match`) and `:548-560` (`_row_lines`)
     write `m` on **every** `unverified` `chosen`/`rebound` row whose claim is not orphaned.
   - It does not check for a re-proposal, settlement evidence or a multi-currency source.
   - `tests/test_review_file.py:726-727` asserts that behaviour.
   - So C187 (the `1c3e5a` half), C188 and C193 would fail against that code. It is the saved
     default the brief's invariant forbids. Code is out of scope here, so it needs a #32 fix or a
     new issue before that writer ships.
2. **`1c3e5a` (X) is not pre-marked in U2.** That follows from the multi-currency exclusion the brief
   requires. An `approved` row there **is** pre-marked (question 12, C24). See question 33 and the
   wording fix above.
3. **No matched `unverified` row on a settlement account is ever pre-marked.** Its own match moves
   the settlement account inside the window, so the match is in its own settlement evidence
   (`0005:3229-3230`, taken literally).
4. **The brief's "C145" is #199's numbering.** BASE C145 is a different case. The fresh-reapproval
   case is C197.

## 2. Design choices (new this iteration)

- **(K) evidence made portable, not re-implemented.** The bundle's checkers are copies, and their
  sha256 values match the harness originals (listed in `checker-outputs.txt`). I did not write a
  second checker. That would have been a stand-in.
- **R5 (finding 2): kept as rules, not restated outcomes.** Sentence (ii) points at the decide table
  for what an `m` or `x` does. It does not state "reapproves" or "rejects", which would breach (O).
  Sentence (iii) keeps "records nothing" because resolution 2 requires that sentence. It grounds the
  claim in the decoding (`keep`, R4) rather than restating a table outcome.
- **"MUST leave every review record's `unrelated` as it is"** is a normative override of R5's general
  "record … `null` in every other" (BASE 1226-1228). Iteration 2's "So …" framed it as a
  consequence, which it is not.
- **C211/C212 numbering.** The brief allows "C210 onwards", so these follow C210. No accepted case
  of #210's is edited.

## 3. Changed sentences, with BASE lines (C)

| BASE line | Change |
|---|---|
| 719-720 | *Order of the checks*: "L1, L2 and L3" → "L1 to L4" (outside (C); see above) |
| after 926 (end of L3) | *Live checks*: new L4 bullet, after L3, naming its inputs (outside (C)) |
| 1009-1010 | G2's re-assertion sentence: adds `unverified` for a `match` decoded from `m` |
| 1015-1016 | G2's second sentence: adds the line R4 records without its mark |
| 1079-1080 | Removes "whether it pre-marks an `unverified` row comes with [#211]" |
| after 1126 | New R4 *Pre-marking an `unverified` row*. It holds the condition, the exclusion sentence (reworded, see above), the comment, *The line recorded without its mark*, the no-line case and the `u` aborts (→ L4) |
| 1152-1153 | R5 *Syntax*: one sentence pointing at those aborts (L4) |
| after 1197 | R5 *Keeping and replacing it*: what `review-file` writes under such a row |
| 1220 | R5: the exemption, widened to every `held_match` form on an `unverified` `chosen`/`rebound` row (finding 2b) |
| after 1229 | R5: resolution 2's sentence, split as finding 2 says |
| 1327-1328 | *Conformance* case index: C170 to C199 and C210 to C212 (outside (C)) |
| after 1531 | E4: the `5e6f70` bullet |
| 1544-1548 | E4: the U1 paragraph (outside (C), carried from iteration 2) |
| after 1555 | U1 block: the three `5e6f70` lines |
| after 1562 | U2 paragraph and block |
| 1564-1565 | "Each case of E4 starts from…": adds U2 |
| 1740 | C13: removes the #211 parenthetical only |
| after 1913 | C187 to C199 |
| after 1923 | C210, C211, C212 |
| after 2227 | Open question 33 (now also cites question 12) |
| after 2296 | Two *Left open* items: the own entry outside the settlement screen; S2 through an `applied` row |
| 2360 | Removes `[i211]` |

**Decide-table *Cases* column only.** BASE and patched line numbers are the same. No *Outcome*
changes; (R) confirms it.

| Line | Row (`unverified`) | Added |
|---|---|---|
| 845 | `keep`, `omitted` | C189, C191, C192, C193, C194, C196, C199, C212 |
| 847 | `skip` | C199, C212 |
| 850 | `reject` | C195, C196 |
| 853 | `chosen`/`rebound` `match`, Same `yes` | C190, C192, C193, C197, C212 |
| 855 | `create`/`confirm`, Same `no` | C194, C211 |
| 857 | orphaned after the review | C210 |

## 4. Binding checks

The full output is in `checker-outputs.txt`, from `run-checks.sh`, on the final blob `1a9a858`.

- **Precondition on BASE:**
  - (T) 76 rows, 3360 cells, exit 0.
  - (K) 9 pins, 0 failing.
  - `--diff BASE BASE --own Status=unverified`: 0 problems.
  - `grep -c '#211'` = 3.
- **Patched:**
  - (T) 0 uncovered, 0 with more than one outcome, exit 0.
  - (K) 9 pins, 0 failing, also through the bundled copy.
  - (R) `--own Status=unverified`: 3360 cells, 0 problems. (R) `--own Status=pending`: 0 problems.
  - (8) 14 fragments, 0 unresolved.
  - (P) 4 on BASE → 0 patched.
- **Case IDs:** a one-off scan found 212 case rows, no duplicates, and no cited case left
  undefined.
- **(7)** Every new fixture uses synthetic names and amounts (Zeta Markt, Muster, round sums).

## 5. Refuting my own evidence (forced)

- **(a) Genuine red? Only for (P).**
  - With the patch reverted (`git show HEAD:…v1.md`), (P) prints 4. Patched, it prints 0.
  - BASE has no `5e6f70` at all (`grep -c` = 0). So the semantic red holds on BASE: U1 with `m` on
    M's line has no row to decode.
  - (T), (K), (R), (8) and the gate are also green on BASE. They show that nothing broke, not that
    the new rules are right.
- **(b) Production path?** Only the document. The checkers parse the patched `v1.md` itself. No
  `decide` exists, and #32's writer does not conform (§1.1).
- **(c) Fixture includes the fault? Yes, on paper.** The cases cover:
  - the re-proposed row (C188);
  - settlement evidence (C193);
  - both shared-line kinds (C191, C194);
  - the row's own entry (C196);
  - the illegal `a` beside the legal typed `m` on `5e6f70` (C211, C197);
  - C46's no-op rows with U2's pre-mark present (C212);
  - the omitted pre-marked row (C199);
  - the orphan after U2 (C210).

  None of them is executed.

No external dependency was missing: `nox` and `autobook-checkout` were both present. I made no
commit, push or PR. One stray scratch file from a mid-run check, `/tmp/claude-1000/co.txt`, lies
outside the roots. The harness can reclaim it.

## 6. Gate and commit hooks

- I ran `./engine/nox.sh gate` with `PDCA_WORKTREE` set to the worktree, on the final blob `1a9a858`.
  No edit landed during the run. Every session succeeded: fmt, lint, types, test-3.14, licences-3.14,
  typos and docs.
  - test-3.14: 2221 passed, 1 skipped, 15 deselected.
  - docs: `docs_links: 179 relative links in 44 Markdown files, 0 broken`; `adr_index: 7 ADRs, 0
    problems`.
  - The log is in the worktree at `.nox/pdca-gate-211.log`, which git ignores.
- **Commit hooks:** the target's hooks are secret guards only, and no formatter applies to Markdown.
  `typos` ran inside the gate. Added prose lines are wrapped at 80 columns or fewer. The only
  exceptions are the fixed-width review-file blocks and table rows, as on BASE.
