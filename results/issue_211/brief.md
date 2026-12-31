# Brief — issue 211 / docs(review-file): show and reapprove `unverified` rows, never pre-marked

> Plan artifact, re-briefed on 2026-12-24 after the iteration-6 sign-off: **unmarked path only**.
> `review-file` never writes an `m` on an `unverified` row. Do reads this file, plus the inputs
> it names under *Input material*.
>
> `v1.md:` means `docs/design/specs/review-file/v1.md` and `0005:` means
> `docs/design/proposals/draft/0005-beancount-ledger.md`, both on `origin/main` at `3e067b0`
> (BASE). Where a line number and the rule or quote beside it disagree, follow the rule or quote.

- **Slug:** review-file-unverified-rendering-and-reapproval
- **Kind:** enhancement (design proposal content), documentation only
- **Defect:** The specification does not say what `review-file` writes and records on the lines of an `unverified` row, so a `chosen` match under the offer `no_chosen_match` cannot be reapproved at all. Three places defer it to #211: R4 (`v1.md:1031-1032`), E4's note (`v1.md:2003-2004`) and case C13 (`v1.md:2192`), with the link at `v1.md:2803`.
  - Under the offer `no_chosen_match`, `m` is legal only on the line `held_match` names with `chosen` (R1, `v1.md:335-341`). BASE names no such line for an `unverified` row, so the reapproval that `0005:3465-3470` asks for cannot be typed.
  - Where R5 allows `u` (a row with settlement evidence, or a no-create row; `v1.md:1089-1110`), nothing stops the user from marking `u` ("unrelated") on the very entry the row wrote, or on the one the user chose for it. Under `no_chosen_match`, `u` aborts on BASE already (C102). A `search` match is left out on purpose (resolution 3).
  - **Not fixed, by design:** a `chosen` match whose line R2 shares with an identical entry, or that several lines show, still takes no `m`. The user first removes the copy (resolution 3).
- **Success criterion:** In the patched tree (BASE plus this patch), the rules in **(S)** are specified, each with a case, and every mechanical check below gives the stated result. `V` is the patched `v1.md`, `B` is BASE's; run from the harness root.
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
- **Resolutions (binding).** Resolutions 1 to 6 come from the split (#211's body) and were re-affirmed at the iteration-3 sign-off. The human's iteration-6 sign-off (2026-12-24, `iteration-v6/SUMMARY.md` §9) overrides #211's body where they differ:
  - on the pre-mark: "Re-brief as the 'unmarked path only' … `review-file` never pre-marks an `m` on an `unverified` row";
  - on what stays: "row line `?`, `-` on every candidate line, `held_match` naming the `chosen` line, a typed `m` there as the fresh reapproval, G2 accepting `unverified`, the R5 sentences, the shared-line rule and L4";
  - on L4: "the `applied_entry` branch cannot help … State the outcome where the entry can no longer be identified, or refuse `u` there, and add a case."

  **New in this brief, for the human to confirm at sign-off:** the lost-entry refusal also covers an edited hand-written `chosen` match (the sign-off speaks of a create); its exception for covered lines; the `-` rule for a `null` `held_match` (resolution 2); and the terminology edits in R1, R3 and *Conventions*, which #211's body froze but which would otherwise call an unmarked line "pre-marked".
  1. **Settlement evidence.** `0005:3598-3599`: "While there are any, the row is never pre-marked." This now holds for every `unverified` row, with or without evidence, so the specification needs no condition for it, and no rule on whether a screen that does not apply counts as empty.
  2. **An unchanged save moves no judgement.** Where `held_match` names the row's line with `chosen`, `review-file` writes `-` on every line, as the iteration-6 sign-off keeps it. The reason is the reapproval: a written `u` would make the `m` the user types abort until the user also cleared that `u`. (The unchanged file would not abort; do not give that as the reason.) Such a `-` ends no coverage. Nor does a `-` on a line whose recorded `entries` hold the row's own entry in the sense of L4, where `held_match` is `null`: `review-file` writes that `-` whatever the judgement covers (resolution 4). Every other line of a row with a `null` `held_match` follows R5 as it stands. A file that carries no decision on the row and no `u` records nothing for it. With an `m`, `s`, `x` or a `u` the user marks, the judgement is recorded as on any other row, and the table gives the row's outcome.

     **Accepted limit.** While the row stays `unverified` and `held_match` names its line, the user can neither see an earlier judgement on another entry in the file nor end it there: clearing or omitting an `m` is a `no-op`, unlike on an `approved` row (C34). It ends through a review written after `x` has rejected the row (`evidence_only`, item 5), or after `resolve` has decided it. The rule says so, and an Open question records it.
  3. **A shared line** (R2). The rule above for a shared line is for `chosen` matches only. A `search` match is decided by R1 and R5 as on any row, and L4 does not reach it, so `u` can record a confirmed `search` match as unrelated to its own row. That is the ratified scope, not an oversight; an Open question records it.
     For a `chosen` match the way out of a shared line is the copy's removal and a new review, as for a held match (`v1.md:1035-1048`).
  4. **`u` on the row's own entry aborts: the new live check L4.** It is a stage-2 check under the writer lock (exit 5, nothing recorded, whatever the row line says), defined beside L1 and named in *Order of the checks*. L2 and L3 are withdrawn and not reused. It applies while the row is `unverified`:
     - **The entry can be found.** `u` aborts on a line whose `entries` hold the row's own entry: its `matched_entry` where `match_source` is `chosen`, or, for a create, an entry whose `autobook-id` is the row's proposal ID.
       `review-file` always writes `-` on such a line, also where an earlier judgement covers the entry, so that this line never makes the file saved unchanged abort.
     - **The entry can no longer be found**: no entry in the loaded ledger has that identity or that ID. This covers a create whose `autobook-id` the user removed, a hand-written `chosen` match the user edited (its identity is its content hash), and a deleted entry. Autobook then cannot tell whether a line shows the row's own entry, so `u` aborts on **every** line of the row, except a line whose entries the judgement in force already covers entirely. Reason: a hold "follows the write or the matched entry, not just its ID: an edit, a removed `autobook-id` or a lost identity never releases it" (`0005:1482-1486`), and "Never guess" (§8.2). 0005 says this of holds, not of judgements; applying it to `u` is v1's choice, by analogy.
     - The exception keeps R5 true as it stands: `review-file` writes `u` on a covered line, and the file saved unchanged is accepted as long as the judgement still covers that line. The judgement in force is read under the writer lock. Where another file has ended it since the review was written, that `u` would be a new judgement, so the file exits 5 with nothing recorded, and a review written then shows the line `-`. This refusal is intended (item 9).
     - Do **not** identify the entry by `applied_entry`. It is set only after read-back passes and holds the same proposal ID (`0005:2700-2701`), so it never helps.
     - An Open question records that this refusal is v1's choice where 0005 is silent, and is revised with the recovery specification (#302), like question 36.
  5. **`x` alone** on a row whose own match is shown is an input of the case for item 7.
  6. **S2 groups.** Whether G1 reaches through an `applied` row of an S2 group stays open (`0005:3856`): one Open question, no case, G1's text unchanged.
- **Falsifiability:** Red on BASE with the commands above, in the plain checkout: (P) prints 4 and must print 0; (D) prints 0 and must print at least 13; (N)'s second command prints 0 and must print at least 1. (N)'s first command is 0 on BASE and 1 on the rejected iteration-6 file. (T), (K), (R), (F) and (8) are green on both sides and only show that nothing broke. **No command can tell whether a rule says the right thing**: that is for the reviewer and the human, against `0005:1482-1486`, `:1732-1765`, `:3465-3470` and `:3598-3599`. C4-verify reports UNVERIFIABLE, as expected for a docs-only patch.
- **Invariant to restore:** Every reapproval of an `unverified` row is typed by the user and never a default the file carries. While a row is `unverified`, no file records the entry the user chose for it with `m` (`match_source` `chosen`), or the one it wrote, as unrelated to it; a `search` match, confirmed or not, is outside this invariant (resolution 3). No decision on such a row reaches the write batch (`0005:1742-1753`).
- **Repo + branch target:** Ralphovi/autobook @ main
- **Ordering note:** No prerequisite: #210, #215, #216, #290 and #291 are merged. #206, #208, #300, #301 and #302 do not edit `v1.md`. #292, #293, #294 and #303 (dropping `x` for bank lines) will; they are not briefed, and each must declare `Conflicts with: 211` if it joins a batch with this one. #197 (make the specification stable) comes after this. #211's title and description still ask for the pre-mark and "E4's U2"; the comment of 2026-12-24 on #211 (`#issuecomment-8026798922`) records that the iteration-6 decision replaces them. Do does not edit the tracker.
- **Surfaces:** data
- **Difficulty:** high
- **Scope:** What a review shows, records and accepts on the lines of an `unverified` row. In `v1.md` only:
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
- **Repro instruction:** On BASE, `grep -n '#211\|i211' docs/design/specs/review-file/v1.md` prints lines 1032, 2004, 2192 and 2803. E4 (`:1969`) has no row whose offer is `no_chosen_match` and whose match is `chosen`.
- **External dependencies:** `nox` `autobook-checkout` `typos`
- **Test file:** none (docs only). The checks are the commands above; Do pastes each command and its output, for BASE and the patched file, into `build-notes.md`. `results/issue_211/run-checks.sh` is out of date; do not use it.
- **Input material:** `results/issue_211/iteration-v6/patch.diff` applies cleanly to BASE and passed (T), (K), (R), (P) and (8). Its typed path may be reused; its pre-mark may not. `iteration-v6/build-notes.md` (*Decisions to confirm*, item 1) lists what goes. When cutting:
  - C210 goes. C189 keeps its `apply --from` half, now with a typed `m`. C46, C177, C187, C188, C190, C198 and C199 lose their pre-mark parts.
  - The R12 list entry and the wording row go.
  - v6's reviews U3 and U4 can be one review: they were two only to show the pre-mark's evidence condition.
  - v6's L4 has the `applied_entry` branch and no rule for a lost entry. Rewrite it by resolution 4.
  - In the cases for (D) items 9 and 10, do not state what `x` does. G1 and C220 leave that open where an entry can no longer be located.
  - The findings in `iteration-v6/check-review.md` and `check-advisory-adversary.md` must not come back.
- **Citations expected:** `path:line` on BASE for every change. For each rule, its 0005 source: §8.2 `0005:1482-1486` and `:1516-1518`; §10.3 `0005:1742-1765`; §18.1 `0005:3465-3470` and `:3598-3599`; §18.2 `0005:3856`.
- **Prior-art check (triage cycles):** Searched by path on 2026-12-24. The merged pull requests on `v1.md` are #201, #207, #209, #212, #213, #225, #290 and #291. The repository has 96 pull requests, none closed unmerged and none open. So no rejected or competing work exists.
- **Disposition hint:** new-feature

## Plan-review responses (2026-12-24)

Findings of `plan-advisory-plan-reviewer.md`, in its order.

1. Plan-review response: revised. The Defect is narrowed to rows where R5 allows `u`, and items 7 to 10 must use such a row.
2. Plan-review response: the resolution stands, since the iteration-6 sign-off keeps "`-` on every candidate line". The reason is corrected, and the way out and the limit are now stated, with a case part and an Open question.
3. Plan-review response: revised. The counterexample holds; the exit 5 is now an intended refusal, with a case part in item 9.
4. Plan-review response: revised. Resolution 2 now covers the `-` on the row's own entry where `held_match` is `null`.
5. Plan-review response: revised. The exclusion of `search` matches is stated in the Defect and the Invariant and gets an Open question.
6. Plan-review response: partly revised. The refusal for a lost entry stays here and does not move to #302: the iteration-6 sign-off asks for it. What goes beyond the sign-off is listed for the human to confirm.
7. Plan-review response: revised. The sign-off is quoted, and a comment on #211 records the change (2026-12-24).
8. Plan-review response: revised. (F) is the command. It was run on 2026-12-24: nothing for BASE against itself, the R12 edits for v6.
9. Plan-review response: revised. (N) claims E4's example only.
10. Plan-review response: revised. The Scope defines `5e6f70`, how its offer arises, and its constraints.
11. Plan-review response: revised. The Defect names the limit; the rule and item 4 state the way out.
