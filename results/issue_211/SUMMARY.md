# Result — issue 211 / review-file-unverified-rendering-and-reapproval

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The specification does not say what `review-file` writes and records on the lines of an `unverified` row, so a `chosen` match under the offer `no_chosen_match` cannot be reapproved at all. Three places defer it to #211: R4 (`v1.md:1031-1032`), E4's note (`v1.md:2003-2004`) and case C13 (`v1.md:2192`), with the link at `v1.md:2803`.
  - Under the offer `no_chosen_match`, `m` is legal only on the line `held_match` names with `chosen` (R1, `v1.md:335-341`). BASE names no such line for an `unverified` row, so the reapproval that `0005:3465-3470` asks for cannot be typed.
  - Where R5 allows `u` (a row with settlement evidence, or a no-create row; `v1.md:1089-1110`), nothing stops the user from marking `u` ("unrelated") on the very entry the row wrote, or on the one the user chose for it. Under `no_chosen_match`, `u` aborts on BASE already (C102). A `search` match is left out on purpose (resolution 3).
  - **Not fixed, by design:** a `chosen` match whose line R2 shares with an identical entry, or that several lines show, still takes no `m`. The user first removes the copy (resolution 3).
- Success criterion: In the patched tree (BASE plus this patch), the rules in **(S)** are specified, each with a case, and every mechanical check below gives the stated result. `V` is the patched `v1.md`, `B` is BASE's; run from the harness root.
  - **Precondition.** On BASE, (T), (K), both (R) runs and (8) exit 0, (P) prints 4, 3 and 0, (D) prints 0, (N) prints 0 and 0, and (F) run on `B` against itself prints nothing. All were run on `3e067b0` on 2026-12-24. If one differs, Do stops, reports it and writes no patch.
  - **(T)** `python3 -I results/issue_199/check-decision-table.py V` exits 0.
  - **(K)** `python3 -I results/issue_203/check-pinned-cells.py --pins-from results/issue_211/brief.md V` exits 0 with `11 pins, 0 failing`:
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=reject => record`
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=yes; Decision=create,confirm,match,skip,keep => exit 5`
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=skip,keep,omitted => no-op`
    - `pin: Status=unverified; Match=none,search,chosen; Orphaned=no; Offer=other; Edited=no; Decision=reject => record`
    - `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=no; Edited=no => exit 5`
    - `pin: Status=unverified; Match=search,chosen; Orphaned=no; Offer=other; Decision=confirm,match; Same=yes; Edited=no => record`
    - `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=match; Same=no; Edited=no => exit 5`
    - `pin: Status=unverified; Match=none; Orphaned=no; Offer=other; Decision=create; Same=yes; Edited=no => record`
    - `pin: Match=rebound,repaired => unreachable`
    - `pin: Orphaned=yes => unreachable`
    - `pin: Offer=orphan => unreachable`
  - **(R) No table outcome changes.** `python3 -I results/issue_199/check-table-ownership.py --diff B V --own Status=unverified` and the same with `--own Status=pending` both exit 0. In `--diff` mode the script freezes every cell that is *not* owned, so the two runs together freeze every *Outcome*. Only the *Cases* column may gain IDs.
  - **(P) No deferral is left, and nothing withdrawn returns.** The three commands print `0`, at most `3`, and `0`:

    ```
    grep -ciE '#199|i199|#204|i204|#205|i205|#211|i211|next revision|later revision|interim' V
    grep -iE 'orphan|rebound|rebind|repair|paus' V | grep -vE '^\| Status \| Match \| Orphaned \|' | grep -vE '^\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\|[^|]*\| unreachable' | wc -l
    awk -F'|' '/^\|/ && $9 ~ /^ *unreachable/ && tolower($9) ~ /orphan|rebound|rebind|repair|paus/' V | wc -l
    ```

    No case ID that *Conformance* lists as withdrawn has a table row.
  - **(N) E4's example shows no pre-mark.** The first command prints `0`, the second at least `1`. The rejected iteration-6 file prints 1 and 2. This checks E4's blocks only: whether R4's rule or a case text (C13's included) pre-marks an `unverified` row is for the reviewer to judge. E4's blocks show files as `review-file` writes them; a file the user saved with a typed `m` is described in a case, never shown as a block:

    ```
    awk '/^### E4\. /{e=1;next} /^### /{e=0} e' V | grep -cE '^[0-9a-f]{6}\.m[0-9a-f]{12} +m '
    awk '/^### E4\. /{e=1;next} /^### /{e=0} e' V | grep -cE '^5e6f70 +\? '
    ```
  - **(D) The cases exist.** `grep -cE '^\| C(18[7-9]|19[0-9]|21[0-9]) \|' V` prints at least `13`, one case of its own for each of these. `build-notes.md` maps ID to item. Items 7 to 10 use a row and a line on which R5 allows `u`, and each says that the file would be accepted but for L4. E4's `0b1c2d`, `2d4f6a`, `1c3e5a` and `5e6f70` do not qualify; v6's `9a0b1c` (a settlement-account line, offer `full`) and `7d9f1b` (a create there) do.
    1. What `review-file` writes and records for E4's rows, before and after the user has reapproved them: never an `m`.
    2. A row proposed again: the older review exits 3; the later review, saved unchanged, records nothing.
    3. `m` typed after that re-proposal: recorded as a reapproval; and by `apply --from`, whose write batch holds no `unverified` row.
    4. A `chosen` match that shares its line with an identical entry: `m` aborts; then the user removes the copy, and a new review names the line, on which a typed `m` reapproves (resolution 3).
    5. A judgement on another entry through an unchanged save, a typed `m`, an `s` and an `x`; after the `x`, the next review shows the `u`, and clearing it ends the judgement (resolution 2).
    6. A `search` match that shares its line, carried through `u`, a second review and an unchanged save (resolution 3).
    7. `u` on the line of the row's own `chosen` match, with the row line `?`, `s` and `x`; and `x` alone (resolution 5).
    8. `u` on the entry a create wrote, edited since but with its `autobook-id` kept (resolution 4).
    9. The same with the `autobook-id` removed; and a `u` that `review-file` wrote on a covered line of that row, saved unchanged: accepted while the judgement stands, exit 5 where another file has ended it since (resolution 4).
    10. `u` under a row whose hand-written `chosen` match the user has edited (resolution 4).
    11. The fresh reapproval: `m` typed on `5e6f70`'s named line, decoded `match` with Same `yes`.
    12. `a` on `5e6f70`, exit 5, against its legal typed `m`.
    13. The matched entry edited since: a hand-written one (no line shows it, `held_match` `null`), and one Autobook created (still found by its `autobook-id`).
  - **(S) The rules** (what each must say; the wording is Do's):
    - **What is written.** On an `unverified` row the row line is always `?`, and no line ever carries an `m` that `review-file` wrote, whatever the approval, revision, evidence or account.
    - **What is recorded**, for a `chosen` match, by how many lines of kind `m` show the recorded entry (the same count as R4's three branches, `v1.md:984-1028`):
      - exactly one, for that entry alone: `held_match` names the line with `chosen`, and every candidate line carries `-`;
      - exactly one, shared with an identical entry: `held_match` is `null`; `m` and `u` on that line abort;
      - none, or several: `held_match` is `null`.

      For a shared line and for several lines, the rule names the user's way out: remove the copy, or take the copied `autobook-id` off it, and take a new review.

      The match is never held in the sense of *A match held, not marked*.
    - **How it reads back.** In all three, a file saved unchanged decodes to `keep` and a file without the row to `omitted`. Both are `no-op` on an `unverified` row, which keeps its match, claim and approval. The text says that this differs from an `approved` row, whose match such a file withdraws.
    - **The fresh reapproval.** `m` typed on the line `held_match` names is legal under every offer that allows `m` there, `no_chosen_match` and `fx_confirmation` included, and decodes to `match` with Same `yes`. Render rule (R4), record (R3), legality (R1, *Conventions*) and G2 agree on this.
    - **G2** accepts such a `match` on a row still `approved` **or `unverified`**.
    - **L4 and R5**: as in resolutions 2 to 4.
    - The halves #210 left: C45 and C177 for `5e6f70`. C46 changes only if it still has something to add without a pre-mark.
  - **(O)** No added sentence restates an outcome the decide table gives; rules are cited by ID. No new rule overrides the table.
  - **(C) Unchanged.** Only the text listed under *Scope* changes. `build-notes.md` lists each changed sentence with its BASE line.
  - **(F) The freeze, mechanically.** This prints nothing. It compares L1, G1, G3, R6 to R13 (**R12 included**), E1 to E3, E5 to E7 and every case row that *Scope* does not list, C220 to C226 included; blank lines are ignored. On v6 it prints the R12 edits. Text outside these parts is not covered: Do lists it under (C), and the reviewer checks it. Run it in `bash`:

    ```
    fz() { awk '/^### (R6|E1|E5)\. /{p=1} /^(## Versioning|### E4\. |### Cases)/{p=0} /^- \*\*(L1|G1|G3),/{q=1} /^- \*\*(L4|G2),|^\*\*/{q=0} (p||q)&&NF' "$1"; grep -E '^\| C[0-9]+ \|' "$1" | grep -vE '^\| C(13|45|46|177|18[7-9]|19[0-9]|21[0-9]) \|'; }
    diff <(fz B) <(fz V)
    ```

    So L4's bullet starts `- **L4,`, directly after L1's.
  - **(6)** `nox -s gate` passes, `nox -s docs` included. **(7)** Every fixture is visibly synthetic. **(8)** `python3 -I results/issue_198/check-0005-anchors.py V <0005>` exits 0.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: What a review shows, records and accepts on the lines of an `unverified` row. In `v1.md` only:
  - R4: a new rule for `unverified` rows beside *Pre-marking on a re-review*, replacing the deferral at `:1031-1032`; L4 under *Live check*; its mention in *Order of the checks* (`:729`); G2's re-assertion sentences (`:934-941`); one sentence in *A match held, not marked*;
  - R2, *Indistinguishable candidates*: one sentence for a shared `chosen` line;
  - R3: the `held_match` row (`:564`);
  - R5: the sentences on `-` and `u` that resolutions 2 and 4 need;
  - R1 (`:337-338`, `:345`, `:350`) and *Conventions* (`:147`): terminology only. They call the line `held_match` names "pre-marked", which is false for an `unverified` row. No legality changes;
  - E4: the row `5e6f70`, defined as in v6: a line of `Aktiva:Bank:Girokonto` (single-currency, no settlement account) of −19,99 EUR dated 2026-09-03, matched with `m` to the hand-written M (`chosen`), with N as a second candidate. It was chosen under the offer `full`, while a third entry that moves a clearing account queued the row (as in C223); that entry is gone, so the offer is now `no_chosen_match`. Its account must be none that X or Y posted to, and neither its match nor its candidates may hold, or be held by, another row of E4: C172 and C220 stay as they are and must stay true. Also its lines in U1, a later review after the reapprovals, and variants with settlement evidence; the note at `:2003-2004`;
  - cases: new ones in C187 to C199 and C210 to C219 only; C13 (its deferral only), C45, C46, C177; the *Cases* column; *Conformance*'s ranges;
  - Open questions: 33 (v1 pre-marks no `unverified` row, unlike question 12's `approved` row, and why), then from 51: whether a review lists a create's own entry while it is still as written, L4's refusal for a lost entry, a `search` match that L4 does not reach, the judgement a review cannot show or end (resolution 2), and resolution 6. No renumbering;
  - the `[i211]` link goes.

  / out of scope: any pre-mark on an `unverified` row, its conditions and its `#` comment; a comment that shows which line holds the match (a follow-up); the same candidate-set gap on `approved` rows (a follow-up); every table *Outcome*; G1 and C220; `resolve` and recovery (#302); the S2 rules; R6 to R13; 0005, 0004, the checker scripts; code and tests in the target; tracker edits.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: new-feature
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

Issue #211 specifies how to show and reapprove unverified review-file rows without pre-marking them or letting a user newly judge their own entry unrelated.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm that the lost-entry refusal extends to edited hand-written matches and preserves already-covered judgments. Those choices govern whether users can record new evidence while recovery is pending. The brief expressly reserves them for sign-off (`brief.md:93`, `docs/design/specs/review-file/v1.md:856`, `docs/design/specs/review-file/v1.md:2917`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, BASE had four deferral markers, zero new cases and zero displays of the `5e6f70` row, reproducing the missing specification for a chosen match under `no_chosen_match` (`brief.md:127`, `docs/design/specs/review-file/v1.md:2084`). |
| C3 Change | PASS | The patch touches one draft specification. The freeze comparison found no changes to protected rules or cases, and all 32 decision-table rows retained their inputs and outcomes (`docs/design/specs/review-file/v1.md:823`, `docs/design/specs/review-file/v1.md:1842`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the original decision-table, pin, ownership and anchor checkers ran. Their scripts and output were absent from the bundle. Independent checks confirmed the pins, unchanged table outcomes and proposal anchors, the local docs and spelling sessions passed, and the frozen nox gate passed. The pytest red→green gate recorded the expected absence of a bundled test (`brief.md:19`, `brief.md:87`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | PASS | A uniquely shown choice can now be reapproved with an explicit mark while an unchanged save cannot reapprove it. Live identity and fingerprint checks still protect the reapproval, and the write batch excludes the row (`docs/design/specs/review-file/v1.md:952`, `docs/design/specs/review-file/v1.md:1066`, `docs/design/specs/review-file/v1.md:2473`). |
| T1 Structure | PASS | The draft keeps rendering, decoding and locked validation in their respective rules so L4 can refuse the entire file before staging changes are recorded (`docs/design/specs/review-file/v1.md:723`, `docs/design/specs/review-file/v1.md:842`). |
| T2 Shape | PASS | A named unmarked choice fits the existing review-record shape. The shared-line and missing-line cases still have an explicit null value, and the threat-model gate found no security-relevant path touched (`docs/design/specs/review-file/v1.md:567`, `docs/design/specs/review-file/v1.md:2474`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is draft contract and conformance text. The collection gate found no changes to dependencies, test modules or test-environment files (`docs/design/specs/review-file/v1.md:1852`, `gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The contribution gate runs its substantive audit at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the path-based tracker search before sign-off. The brief reports eight merged PRs and zero closed-unmerged or open PRs, but the supplied target exposes one synthetic base commit and no remote, so the search result could only be attributed to the brief (`brief.md:138`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Confirm that users can find the choice they intend to reapprove when all candidates show `-`, and can work with an earlier unrelated judgment hidden until rejection or recovery. Compare E4’s U1 and U2, trace a typed `m` on M through C197, and trace the hidden judgment through C191 (`docs/design/specs/review-file/v1.md:2102`, `docs/design/specs/review-file/v1.md:2126`, `docs/design/specs/review-file/v1.md:2475`, `docs/design/specs/review-file/v1.md:2481`). |

The independent BASE → patched measurements were P `4,3,0 → 0,3,0`, D `0 → 16`, and N `0,0 → 0,2`. The table outcomes matched byte for byte, the brief’s freeze comparison was empty, all 11 pins matched, and all 14 proposal 0005 heading anchors resolved in both trees. All four E4 renderer blocks were unmarked. The patch was restored and matched the supplied diff.

The local full nox run reached docs and spelling, which passed. Package installation prevented local format, lint, type, test and licence sessions from completing. The frozen run completed all eight sessions and recorded 3,196 passing tests (`gate-logs/C4-ci.log:118`, `gate-logs/C4-ci.log:148`).

<!-- pdca:leaf-complete -->

### Advisory — adversary

# Adversarial review: issue 211

**Result:** the main path was not refuted. I found one underspecified rule that the builder can fix and one gap in L4 that needs a human decision. All `v1.md` lines are on the patched target, `docs/design/specs/review-file/v1.md`.

## Findings

- NEEDS-HUMAN [impl] — `v1.md:1260-1267` (R5), with `v1.md:856-868` (L4): the text does not say whether a `-` on the row's own line ends coverage once the own entry can no longer be located. No case covers it.
  - **Failing case:** continue C212 (`v1.md:2491`). T is now `chosen`, and the judgement still covers T. The user edits T's narration, so T's identity no longer resolves. C192's last file is then saved with its `u` cleared.
  - **Reading A:** the line's recorded `entries` still hold T, so "such a `-` ends no coverage" and nothing is recorded.
  - **Reading B:** "`decide` goes by the own entry the row has under the writer lock, as L4 does". L4 says of a lost entry that Autobook "cannot tell which of them shows it", so the line is an ordinary judgement line and the `-` ends the judgement.
  - **A file saved unchanged is affected too:** take C212's last review (`-` on the shared line, `held_match` `null`) and have the user edit or delete both T and its copy before saving it as written. Under reading B that save silently ends a judgement, which the brief's resolution 2 rules out ("An unchanged save moves no judgement").
  - **Fix:** say that the comparison uses the line's recorded identity against the row's `matched_entry` or proposal ID, whether or not the ledger still holds the entry. Add the case.

- NEEDS-HUMAN [human] — `v1.md:864-868` (L4, second bullet and its exception): L4 can still accept a `u` on the row's own entry, against the brief's invariant that no file records that entry as unrelated while the row is `unverified`. The patch follows resolution 4 as written, so closing this means changing a binding resolution. There are two routes:
  - **Losing the entry relaxes L4.** In C212, C192's file as written exits 5 because its `u` is on T. If the user first edits T, T is lost, the judgement covers the line entirely, and the exception lets the same file through. It then records T as unrelated again. The recorded identity on that line equals `matched_entry`, so the stated reason ("cannot tell which of them shows it") is false for that line. No new coverage arises, but an edit has released the check, which the hard-hold rule quoted at `v1.md:870-873` is cited to prevent.
  - **Restoring the entry relaxes L4.** In C195 (`v1.md:2479`) the user removes D's `autobook-id`, and a review lists D under its content hash. The user puts the ID back, then saves that review with `u` on D's line. D can be located again, so the second bullet does not apply. The line's `entries` hold the hash and not the proposal ID, so the first bullet does not apply either. The file is accepted and records D as unrelated. The same happens in C196 if the F' edit is reverted. The judgement is dormant until the ID or the edit goes again. Then the line counts as covered, `review-file` writes `u` on it, and L4's exception accepts it.
  - **Decision:** either accept both as limits, in question 52 (`v1.md:2917`), or widen L4. It could also refuse `u` on a line whose recorded identity is the row's own, and on a line whose recorded entries no longer resolve in the loaded ledger.

- Note, no action required: question 33 (`v1.md:2754`) supports the unmarked path with "§18.1 never pre-marks a row with settlement evidence anyway", applying "pre-mark" to `m`. Question 12 (`v1.md:2590-2595`) reads §7's "no line is pre-marked" as covering `a` only, and v1 does write `m` on `approved` rows on that basis. The other arguments in question 33 carry the decision without this one.

## Evidence

- **The red→green proof reproduces.** I re-ran the brief's commands on BASE (`3e067b0`) and on the patched file:

  | Check | BASE | Patched |
  |---|---|---|
  | (P) | 4, 3, 0 | 0, 3, 0 |
  | (N) | 0, 0 | 0, 2 |
  | (D) | 0 | 16 |
  | (T) | exit 0 | exit 0 |
  | (K) | 11 pins, 0 failing | 11 pins, 0 failing |
  | (8) | 0 unresolved | 0 unresolved |

  Between the two files, (R) shows 0 problems in both runs and (F) prints nothing.
- **These checks do not test meaning.** (P), (N) and (D) count strings and case IDs, so green says nothing about whether a rule is right. In `check-gates.json`, C4-ci passing shows only that the repository's gate, docs lint and links included, is green. C4-verify is `unverifiable` because the patch ships no test, as the brief expects. It is not a toolchain fault.

## Attempted and not refuted

- **Reapproval under every offer:** `m` on the named line agrees across R1, R3, R4, stage 1 and G2 for `full`, `no_chosen_match` and `fx_confirmation` (C189, C197, C210). `a`, and `m` on another candidate, are refused (C177, C198).
- **Stale reviews:** a changed memo gives exit 3 (C188). A `search` match turned into a `chosen` one without a new revision is handled while T can be located (C179, C212).
- **"But for L4 it would be accepted" (C193 to C196, C212):** this holds. 0005 §18.1 makes settlement evidence claim-blind and keeps a matched entry in its own baselines, so R5 does allow `u` on F, D, F' and Z.
- **`5e6f70` in E4:** its account and entries link it to no other row of E4, so C172, C173 and C220 stay true.
- **Quotations of 0005:** those in L4 and question 33 match the source text.

<!-- pdca:leaf-complete -->

### Advisory — security-review

**Attacker-reachable inputs this diff touches:** two, at design level only. They are the review file as handed back (threat model input 5: marks on an `unverified` row) and entries changed by the ledger's other writers (input 4: an edited, copied or deleted entry, or a removed `autobook-id`). The patch changes one specification, `docs/design/specs/review-file/v1.md`; no code, parser or test changes.

## Findings

**No finding.** Nothing is rated on the threat model's scale, and there is no NEEDS-HUMAN item from this lens.

## What was checked

All paths are `docs/design/specs/review-file/v1.md` in the patched target. This was checked by reading: there is no code to run for these rules.

- **Approval by default (would be Critical).** An `unverified` row always gets `?` and never a written `m` (`:1066`). A file saved unchanged, or without the row, records no reapproval, also after a changed memo has invalidated the old one (C187, C188, `:2471-2472`). An older review of a re-proposed row exits 3. A review that pre-marked the row while it was `approved` cannot reapprove it later either, because `resolve` gives an `unverified` row a new revision (C13).
- **A staging-only decision reaching the write batch (would be Critical).** G2 now also accepts a re-asserted `m` on an `unverified` row (`:965`). The approval stays staging-only, the row stays `unverified`, and the `apply --from` route is covered: its write batch holds no such row (C189, `:2473`). This agrees with 0005 §10.3.
- **`m` landing on the wrong entry (would be High).** The file does not show which line holds the match, so a user, or a look-alike narration, could steer the `m` to another line. That fails closed: another candidate exits 5 (C177; C210, `:2489`), as does an entry edited since (C199, `:2483`) and a shared or duplicated identity (C190; C211, `:2490`). The rewording of R1 (`:346`, `:352`) makes no additional line legal for `m`.
- **The row's own entry recorded as unrelated.** L4 (`:856`) refuses `u` under the writer lock. The cases cover a `chosen` match, a created entry edited since, a removed `autobook-id` and an edited hand-written match (C193 to C196, `:2477-2480`). I also tried a stale review whose `u` was covered when written (exit 5, C195), and an `autobook-id` removed and then restored between review and `decide`. In the second, L4 does not abort on the old line, but the judgement is bound to the content-hash identity shown, so it does not cover the restored entry.
- **Judgements hidden from the user.** While `held_match` names a line, an earlier `u` on another entry is not shown and cannot be ended there (`:1270`). L4 also leaves out `search` matches. Neither writes a booking or changes an amount, account or date. The brief accepts both, and *Open questions* 53 and 54 (`:2926`, `:2931`) record them, so they are not raised again.
- **Refusal as a block on bookkeeping.** A lost own entry makes `u` exit 5 on every uncovered line (`:2917`). Nothing is recorded, the file saved unchanged is still accepted, and the user can clear the `u`. This is a deliberate fail-closed choice with no ledger effect.
- **Row forgery through echoed text.** The patch adds no comment, column or echoed field, and changes neither the framing rules nor matching by ID.
- **Privacy of the examples.** The added rows, names and amounts (E4's U1 to U4, `:2116-2165`) are visibly synthetic. They hold no IBAN, document content, correspondent name or credential.
- **Adverse-path coverage.** The new cases are mostly refusals and stale-file sequences, not only the friendly path. `C4-verify` is unverifiable because the patch ships no test, which is expected for a specification-only change. The rules above need executable tests when `decide` implements them.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm that the lost-entry refusal extends to edited hand-written matches and preserves already-covered judgments. Those choices govern whether users can record new evidence while recovery is pending. The brief expressly reserves them for sign-off (`brief.md:93`, `docs/design/specs/review-file/v1.md:856`, `docs/design/specs/review-file/v1.md:2917`).
- [x] C4 Verification (red→green) — Confirm the original decision-table, pin, ownership and anchor checkers ran. Their scripts and output were absent from the bundle. Independent checks confirmed the pins, unchanged table outcomes and proposal anchors, the local docs and spelling sessions passed, and the frozen nox gate passed. The pytest red→green gate recorded the expected absence of a bundled test (`brief.md:19`, `brief.md:87`, `gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`).
- [x] T5 Judgment — Confirm the path-based tracker search before sign-off. The brief reports eight merged PRs and zero closed-unmerged or open PRs, but the supplied target exposes one synthetic base commit and no remote, so the search result could only be attributed to the brief (`brief.md:138`).
- [x] Validation — fitness-to-purpose — Confirm that users can find the choice they intend to reapprove when all candidates show `-`, and can work with an earlier unrelated judgment hidden until rejection or recovery. Compare E4’s U1 and U2, trace a typed `m` on M through C197, and trace the hidden judgment through C191 (`docs/design/specs/review-file/v1.md:2102`, `docs/design/specs/review-file/v1.md:2126`, `docs/design/specs/review-file/v1.md:2475`, `docs/design/specs/review-file/v1.md:2481`).
- [x] `v1.md:1260-1267` (R5), with `v1.md:856-868` (L4): the text does not say whether a `-` on the row's own line ends coverage once the own entry can no longer be located. No case covers it.
- [x] `v1.md:864-868` (L4, second bullet and its exception): L4 can still accept a `u` on the row's own entry, against the brief's invariant that no file records that entry as unrelated while the row is `unverified`. The patch follows resolution 4 as written, so closing this means changing a binding resolution. There are two routes:
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/specs/review-file/v1.md)
- [x] **The second half of the *Defect* is overstated, so the L4 cases can be written so that they test nothing.** The brief says "Nothing stops the user from marking `u` … on the very entry the row wrote or matched".
- [x] **Resolution 2 leaves a judgement the user can neither see nor withdraw, and the brief does not say so.** Where `held_match` is `chosen`, `review-file` writes `-` on every line and "Such a `-` ends no coverage".
- [x] **Resolution 4's lost-entry exception breaks the brief's own rule that "the file saved unchanged must not abort".** The exception depends on "the judgement in force", which stage 2 reads at decide time. The `u` was written from the judgement in force at review time.
- [x] **Resolutions 2 and 4 disagree about a `-` over a covered entry when `held_match` is `null`.** Resolution 4 has `review-file` always write `-` on the own-entry line, "also where an earlier judgement covers the entry".
- [x] **The fix leaves out confirmed `search` matches, although the *Defect* includes them.** The Defect speaks of the entry the row "wrote or matched". Resolution 3 says L4 "does not reach" a `search` match, and (D) item 6 requires a case where the row's own shared `search` match is carried through `u`.
- [x] **Part of the "binding" text is new policy, and the given record does not show who ratified it.** The brief calls the resolutions "Ratified with the split and at the iteration-3 sign-off, restated for the unmarked path".
- [x] **The brief reverses the tracker's stated goal, and nothing in the tracker says so.** The issue title is "render `unverified` rows: pre-mark, `held_match` and fresh reapproval", and its goal is to "specify *Pre-marking an `unverified` row*". `notes.json` has `"comments":[]`.
- [x] **The freeze in (C) has no command, although it could have one.** (C) requires R6 to R13, G1, G3, L1 and C220 to C226 to be "byte-identical to BASE", and "Only the text listed under *Scope*" to change. The only evidence asked for is Do's own list in `build-notes.md`.
- [x] **(N) claims more than it checks.** It is headed "No `unverified` row is pre-marked", but its first command only finds an `m` line inside E4's section. A pre-mark rule in R4, or a pre-mark described in a case row (C13's row `d3f1a8` belongs to E6, outside E4), would pass. It would also fail wrongly if E4 showed a file the user saved with a typed `m`.
- [x] **`5e6f70` is never defined, although frozen text makes claims about all of E4's rows.** The brief gives no account, amount, date or matched entry for it, and does not say how a row with a `chosen` match comes to have the offer `no_chosen_match`. It only allows reuse of v6.
- [x] **A shared or duplicated `chosen` match still cannot be reapproved, and the brief does not list this as a limit.** The Defect is that a match "cannot be reapproved in every case". Under (S), when the entry shares its line with an identical one, `m` aborts and `held_match` is `null`. When several lines show the entry, G2 refuses `m` on each (`v1.md:984-1028`, C226).
- [x] T5 Judgment — Confirm merged and closed or rejected work by the affected path — local Git returned only the disposable base snapshot, so the bundle cannot establish whether a prior decision on this file was superseded (`docs/design/specs/review-file/v1.md:1071`, `brief.md:187`).
- [x] C194 (v1.md:2033), with v1.md:1176-1177, accepts `u` on the line holding `3b5d7f`'s **own kept `search` match** T and its identical copy. It records T (count 2) as "unrelated" to a row that keeps T as its match until `resolve`.
- [x] **The prerequisite is not met, and the target cannot ground the brief.** `dependency-state.json` lists `"210": {"declared": "Depends on", "exists": true, "state": "PLANNED"}`. #210 has been planned but not accepted. The brief, however, is written against "#210's accepted tree" (brief:56, :124-125, :126), and every rule it names is assumed to exist there. `$PDCA_TARGET` does not contain that structure:
- [x] **The tracker record is missing.** There is no `notes.json` or `sources/` in the bundle, so the problem statement cannot be checked against the #211/#205 thread. The brief's main authority is "proposed by the splitter, *to ratify* by the human before `--accept`" (brief:26-27). Even so, the resolutions are labelled "binding for Do", and resolution 2 leaves its outcome open: "If the human prefers that the move is mandatory, the cases must expect it instead, and the human edits this bullet" (brief:39-41). Until the human ratifies them, the expected results for C191/C192 are undefined, so this part of (S) cannot be falsified. Ratify all six resolutions, especially 2, before Do starts.
- [x] **The only red→green check depends on a definition outside the bundle.** The success criterion relies on "The (P) grep of #210, extended with `#211` and `i211`" (brief:94), but #210's grep is not stated anywhere in this brief. On the actual target, `#211`/`i211` already has 0 hits in `v1.md`, so the red half (brief:112-113) only exists on a tree that is not present. The other red claim, that "`5e6f70`'s reapproval has no specified rendering … has no decoding" (brief:114-116), is not mechanical. Also, the brief's own "Left to judgement" line (brief:118-119) covers the core deliverable (the pre-mark condition, all six resolutions and the `u`-aborts). So apart from the freeze checks (T)/(K)/(R), the goal is checked by judgement only. Write the literal (P) command into this brief.
- [x] **The (R) freeze rests on an unproven claim.** The brief asserts that "The owned sets are disjoint, so together they freeze every cell's *Outcome*" (brief:65-66). For that to hold, `--own Status=unverified` and `--own Status=pending` together must cover every row. Rows whose status is something else (`approved`, `applied`, `rejected`, …) would sit outside both sets. Whether those rows are frozen depends on `results/issue_199/check-table-ownership.py` semantics, which are neither in the target nor in this bundle. The dry-run evidence ("448 changed cells" in the `pending` run) only shows that the `pending` freeze fires. It does not show coverage of the other statuses. State the script's `--own` semantics, or add a run that proves full coverage.
- [x] **The pre-mark condition is presented as complete, but 0005 has more never-pre-mark rules.** (S) lists three clauses (brief:71-75) and cites only §10.3/§18.1/§7/§10.4. 0005 has several other "never pre-marked" rules that can apply to the same row:
- [x] **One cited support does not support the change.** The brief cites §12 `:2637` (brief:25, :158) for its invariant. That line says "Rows that passed the gates are pre-marked `a`; everything else is `?`". It says nothing about pre-marking an `m` on a candidate line. Pre-marking `m` on an `unverified` row is therefore new behaviour, not supported by that citation; within 0005, only §18.1's negative rule at `:3229-3230` touches it. Either cite where 0005 permits an `m` pre-mark, or list the pre-mark itself (not just its conditions) as a judgement item that needs the human's sign-off.
- [x] **"One logical fix" holds about seven changes, and two of them reach into #210's text.** The in-scope list (brief:129-137) covers R4, G2, R5, R2, E4 with its variants, two case ranges, and three Open-question items. Two items go beyond rendering:
- [x] C1 Spec — Confirm prior art by affected path in merged and closed or rejected work. The supplied Git history contains only the synthetic base, so overlap with earlier work on the review-file spec remains unverified (`docs/design/specs/review-file/v1.md:1132`).
- [x] **The multi-currency exclusion contradicts the spec's own reading of §7 (question 12).**
- [x] **The `u`-abort protects a `chosen`/`rebound` match but not a `search` match, though the stated reason covers both.**
- [x] **Prose changed outside the brief's (C) list.**
- [x] C3 Change — Decide whether an inapplicable settlement screen may satisfy the pre-mark condition — R4 permits it for U2's `5e6f70`, while the ratified wording requires a screen that ran and recorded an empty set (`docs/design/specs/review-file/v1.md:1080`, `docs/design/specs/review-file/v1.md:2136`, `brief.md:55`).
- [x] C5 Causal adequacy — Decide whether saving a pre-marked `m` may refresh the candidate set after an edit to a different ordinary candidate — N can change while M's fingerprint and the row's revision stay fixed, and saving U2 then makes the newly shown set the basis for validation (`docs/design/specs/review-file/v1.md:650`, `docs/design/specs/review-file/v1.md:1072`, `docs/design/specs/review-file/v1.md:2471`).
- [x] T5 Judgment — Confirm prior art by affected path — `git log --all -- docs/design/specs/review-file/v1.md` returned only the synthetic base commit, and the brief and frozen logs do not establish a path-based search of merged and closed or rejected work (`docs/design/specs/review-file/v1.md:2074`, `brief.md:190`).
- [x] **Is the `m` pre-mark worth its cost, given how few rows it can reach?** (`v1.md:1055-1091`; question 33, `v1.md:2749`).
- [x] **Medium (closest fit; the scale lists no staging-only reapproval), `docs/design/specs/review-file/v1.md:1069-1091` (*Pre-marked* conditions), `:2749-2752` (question 33).** An unchanged save can renew an approval over candidates the user has not approved.

## 7. Proven / not proven
- Proven by which oracle: gates overall = unverifiable; passed: C4-ci (./engine/nox.sh gate), C4-testenv-collect (./engine/scripts/check-testenv-collect.sh).
- Unproven / needs manual run: C4-verify (unverifiable), T4-contribution (deferred); and anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-24

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 11 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up on `v1.md`, before #197 makes it stable: (a) R5/L4 must say whether a `-` on the own-entry line ends a judgement once that entry is lost (an unchanged save must not), with a case; (b) L4 can still accept `u` on the own entry after it is edited, or after its `autobook-id` or edit is restored: widen L4 or record the limit in question 52.
