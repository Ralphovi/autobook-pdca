# Brief — issue 199 / review-file-spec-decisions-over-time (re-plan v5: SPLIT)

> Re-planned 2026-12-12 after v6 was iterated back to Plan with the instruction "the slice is
> too big — split it in Plan" (`iteration-v6/SUMMARY.md` §9). The v4 shape (two-stage model,
> pinned decide-table format, `check-decision-table.py`, precedence order) is sound and is
> KEPT as the base of every child; what failed each round was cell semantics vs 0005 across
> too many statuses at once. This parent is split; its children carry the work.
>
> Facts changed since v4 (re-verified 2026-12-12): #198 merged to `main` as PR #201
> (`aa45ca3`, merge `e7c3085`, 2026-12-11), so children target Ralphovi/autobook @ `main`
> with no `Depends on: 198`. `docs/design/specs/review-file/v1.md` and
> `docs/design/proposals/draft/0005-beancount-ledger.md` are byte-identical between
> `origin/main` (`d67b8f3`) and the old folded base `2fc4ad5`, so every `v1.md:` / `0005:`
> line pin below still holds. On `main`: `grep -c "#199\|i199"` = 8; the checker exits 1
> ("found 0").

> Re-planned 2026-12-11 after v3 was iterated back to Plan: three rounds did not converge,
> with 18 → 18 → 14 open items and the patch growing 45 → 56 → 65 KB. Nearly every finding
> was a **precedence conflict**: two or three prose rules (R1, R4 subsections, R6,
> *Conventions*) applied to one case and nothing said which wins. This brief changes the
> **shape** of the work, not only its content. It asks for a two-stage decision model and one
> normative decide table, and a bundle script checks that table for completeness.
> v1–v3 are archived in `iteration-v1/` … `iteration-v3/`. Do **not** rebuild v3's prose
> with more exceptions added. Its rules are input material, to be **re-expressed** as table
> rows.

> **Outcome (2026-12-12): split, accepted by the human.** Children: #203 (decide table +
> pending/approved/skipped/rejected cells; interim rows for the rest) → #204 (`applied` +
> `repaired` cells, pre-marking `approved` rows, the pause comment) → #205 (`unverified`
> cells, S2/G1, E4, fresh reapproval). Strictly serial. Ownership is enforced by the new
> bundle script `check-table-ownership.py` beside the unchanged `check-decision-table.py`.
> See `split-proposal.md`. This parent's sections below are the children's binding input.

- **Slug:** review-file-spec-decisions-over-time
- **Kind:** enhancement (design proposal content), documentation only
- **Defect / goal:** On the folded base (#198 applied), `docs/design/specs/review-file/v1.md` leaves R4 (*Replacement and withdrawal*) and R6's `unverified` part as placeholders ("Specified in the next revision (#199)", `v1.md:639`, `:747`). It also defers two more points to #199:
  - pre-marking on a re-review (Open question 12, `:1190-1198`);
  - which line was the proposed automatic match (`:357-360`, `:1300-1311`).

  Without these, #32 (renderer) and #194 (parser) do not know what a later `decide` does to an earlier decision. **Goal:** specify R4 and R6-`unverified` as a **two-stage decision model** (*Design* below):
  - **Stage 1 (parse):** the file and its review record decode each listed row into one decision.
  - **Stage 2 (`decide`):** one **decide table** over the row's state and that decoded decision, where every cell has exactly one outcome.
  - One **precedence order**. Prose outside the table defines terms and points to the table. It never states an outcome of its own.

  The spec stays `status: draft`. It references, and never restates, what 0005 §12/§10.3 and AGENTS.md define. Where a source and this brief conflict, the source wins and the spec records it as an Open question.
- **Success criterion:** In the patched tree (paths relative to the target root):
  - **(T) The decide table is complete and unambiguous. This check is binding and deterministic.** `python3 -I /home/eddie/development/autobook/autobook-pdca/results/issue_199/check-decision-table.py docs/design/specs/review-file/v1.md` exits 0.
    - The script finds exactly one table with the pinned header (*Design → Table format*).
    - It expands every row and enumerates all 3 360 cells of the axis domains. It fails on any cell matched by no row or by more than one.
    - It fails on any Outcome that does not start with `record`, `no-op`, `exit 5` or `unreachable` (an `unreachable` row must give its reason).
    - It fails on any non-`unreachable` row that names no case, and on any named case that is missing from the spec's *Cases* table.
    - On the folded base it exits 1 ("found 0" tables).
  - **(P) No deferral to #199 remains.** `grep -c "#199\|i199" docs/design/specs/review-file/v1.md` prints `0`; on the folded base it prints `8`. This includes the unused `[i199]` link definition. A reviewer also confirms that no "next revision" or "later revision" deferral is left in *Scope*, R1, R4, R6, *Conformance* or *Open questions*, whatever its wording.
  - **(O) Precedence and the single home for each outcome.** R4 states the precedence order (*Design → Precedence*) once, normatively.
    - No sentence that **this patch adds or amends** in R1–R6 states an outcome for a (row state, decoded decision) pair that the table covers. Where such prose needs one, it points to the table row.
    - Child-1 sentences that this patch does not amend and that already state an outcome (for example R1 `v1.md:344-347`, R3 `:583-592` and `:614-617`, R5 `:718-719`) stay as they are, under (C). The table must **agree** with each of them, and the row covering such a pair cites the child-1 rule. Where a settled decision contradicts one, that sentence is listed under *Permitted amendments* (A6 does this for `:614-617`).
    - The file-level rules (precedence step 4) are not prose outside the table in this sense. They may change a row's step-3 outcome in exactly the two ways step 4 names: turning the whole file into exit 5, or G1's extension of a group rejection to its members (an omitted member included). No other rule may override a cell.
    - **A review finding against R4/R6 must name a table cell that is missing, has two outcomes, or is contradicted by prose outside the table (other than step 4 as above).** Anything else is not a defect of this criterion.
  - **(S) Settled cells.** Every decision under *Design → Settled decisions* (A1–A7, K1–K4, a–f, 5–8) is in the spec with the outcome stated there:
    - a decide-table row, a file-level rule or a `review-file` rule, each with a case in *Cases*;
    - a missing one, or one with a different outcome, fails this criterion.
  - **(F) Stage 1 and the file-level rules.** Stage 1's decoding (*Design → Stage 1*) is stated in R4 as a mapping from marks and record to one decoded decision. The file-level rules (*Design → File-level rules*) are a separate short numbered list or table after the decide table. Each has a case.
  - **(E) Conformance.** E4 (the `unverified` rows and the S2 group) is inline. New cases extend child-1's *Cases* table: C13, C14, C24–C34 and C44–C48 are free, and new numbers start at C116. Each new case maps to R4 or R6.
  - **(5)** No R4/R6 text restates the row format, split lines, statuses in general, the header or the stale-review refusal. Apply-side consequences get one sentence and a pointer to the writer part (#129).
  - **(6)** `nox -s gate` passes, including `nox -s docs`. Links stay links.
  - **(7)** Every fixture is visibly synthetic.
  - **(8)** 0005 is cited by section anchor only. #198's anchor check, `python3 -I /home/eddie/development/autobook/autobook-pdca/results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md <0005 at the folded base>`, exits 0. It reports "11 fragments, 0 unresolved" on the base, and it must still exit 0 with the fragments this patch adds.
  - **(C) Child-1 is preserved.** R1, R2, R3, R5, R6-FX/no-create, *Conventions* and the existing cases C1–C115 are unchanged, except for the amendments listed under *Design → Permitted amendments*, and only those. `build-notes.md` lists each amendment made, with its `v1.md` line on the folded base.
- **Falsifiability:**
  - **C4-verify cannot give red→green.** The patch is `docs/*` only. The harness classifies `docs/*` as non-behavioural (`engine/scripts/run-verify.sh:149`, repo autobook-pdca @ `6e6e302`, not the target), so it exits 77 UNVERIFIABLE into §6 (`:156`).
  - **Deterministic red → green:**
    - **(T):** re-checked at this Plan's revision pass, after `repaired` was added to the Match domain (3 360 cells). It exits 1 on the folded base's `v1.md` ("expected exactly one table … found 0"). On synthetic tables it exits 0 for a full partition. It exits 1 for an overlapping row (112 cells with two outcomes), for a missing row (560 uncovered), and for a case id not in *Cases*.
    - **(P):** 8 matching lines on the base, 0 required after the patch.
    - **(8)** and C4-ci's `nox -s docs` are green-only checks.
  - **Left to judgement:** whether each cell's outcome is *right*. The human judges this at sign-off, with the reviewers' help, against the settled decisions and 0005.
- **Invariant to restore:** For every listed row, the review file and its review record decode to exactly one decision without reading the row's live state. Every pair of (row state under the writer lock, decoded decision) has exactly one outcome. One stated precedence order decides between the checks that could both apply. Source: 0005 §12 (the strict parser), §8.2 (claims, orphans, the same choice seen again) and §10.3 (`decide` semantics and implicit withdrawal). This cannot be met by editing a single subsection: it is a property of R1, R3, R4, R5 and R6 taken together.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** none (198 merged as PR #201)
- **Ordering note:**
  - Builds on #198 (child-1, draft PR #201). This bundle fills the placeholders in the `v1.md` that #198 creates.
  - The folded base is `pdca-integration/main-r55cee063b2cf` @ `2fc4ad5`.
  - #32's brief depends on this bundle, and #197 (stabilisation) names it.
  - Closing: `Closes #199`, `Refs #126`.
  - **Split: considered, declined by the human on 2026-12-11.** Replacement/pre-mark, applied/orphan/pause and `unverified`/S2 all share the decide table's row-state axes. Splitting them would recreate the cross-document precedence conflicts this re-plan removes.
- **Surfaces:** data
- **Difficulty:** high. It is one file, but the change reaches R1, R3, R4, R5, R6, *Conventions*, *Conformance* and *Open questions*. The reviewer must hold the whole spec in view.
- **Scope (one logical fix) / out of scope:**
  - **In scope:** `docs/design/specs/review-file/v1.md` only:
    - R4: the two-stage model, the precedence order, the decide table, the file-level rules, and the `review-file` side of re-review (pre-marking, `held_match`, the pause comment);
    - R6's `unverified` part, as table rows plus at most one introductory paragraph;
    - E4;
    - new cases;
    - the *Permitted amendments*;
    - *Open questions*: close 12 and the bullet on the proposed automatic match, and add three:
      - applied rows are not pre-marked (point 5);
      - withdrawing an applied-orphan repair restores `applied`, where §10.3's implicit withdrawal says "returns to `pending`" (point 7);
      - a pre-marked `m` removed on an `unverified` row records nothing, where tracker #199 point 5 called it "an explicit withdrawal"; the spec follows §10.3 (K4);
    - a `docs/design/specs/README.md` row edit, only if the status text changes.
  - **Out of scope:**
    - any child-1 change not listed under *Permitted amendments*;
    - the writer part (`apply-in`, the batch journal, how apply queues; #129);
    - framing, encoding, row-ID form and escaping (#32, #194, #196);
    - anything 0005 §12, §10.3 and AGENTS.md define;
    - any code or test in the target;
    - any edit to 0005 or 0004;
    - `stable` (#197);
    - editing tracker issues;
    - editing the checker script (it is the harness's, pinned by this brief).
- **Repro instruction:** On the folded base (`git -C <target> show 2fc4ad5:docs/design/specs/review-file/v1.md`):
  - `grep -c "#199\|i199"` prints 8;
  - `check-decision-table.py` exits 1 ("found 0").
- **External dependencies:** none (the base toolchain, python3 and nox, suffices; the checker is stdlib-only)
- **Test file:** none in the target. This is a docs-only patch, and C4-verify reports UNVERIFIABLE (`run-verify.sh:149`/`:156`, harness repo). The binding deterministic check is the bundle script `results/issue_199/check-decision-table.py` (criterion T). It lives in autobook-pdca and is never copied into the target. Do runs it on the patched tree and pastes its output into `build-notes.md`.
- **Citations expected:**
  - **In the spec:** section anchors only.
  - **In `build-notes.md`:** `path:line`, with `v1.md` lines on the folded base `2fc4ad5` and 0005 lines at `2fc4ad5:docs/design/proposals/draft/0005-beancount-ledger.md`:
    - §8.2 orphaned claim and pause: `:1420-1427`;
    - rebind: `:1441-1458`;
    - "the candidate line stays in the review file regenerated from it" / an `m` under a non-orphaned row aborts / "the same choice seen again": `:1457-1465`;
    - the same rebind seen again, and "A different candidate under a rebound row aborts": `:1473-1479`;
    - `x` on an orphan, and `?` keeps it: `:1480-1484`;
    - §10.3 `decide` semantics, the `unverified` group-aware `x`, implicit withdrawal, a provisional rebind keeps the pause: `:1640-1676`;
    - §18.1 *One decision per row*: `:3354-3362`;
    - the staging schema (`status`, `match_source`): `:2495-2524`.
  - **Peer pattern to mirror:** child-1's R1 *Offer* list (`v1.md:101-145`, an ordered "first that applies" list) and its *Cases* table (`:1047` ff.).
  - **Input material:** v3's rules (`iteration-v3/patch.diff`, R4 and R6 text at patch lines 190-520). Re-express them as table rows; never paste them as prose.
- **Prior-art check (triage cycles):**
  - Checked on 2026-12-11 with `gh pr list --state all --search review-file` on Ralphovi/autobook. The only PR touching `docs/design/specs/review-file/v1.md` is #201 (#198's draft, open).
  - No merged or closed PR touches that path.
  - #199 has no tracker comments, and #126 has only the triage comment.
  - #126 v1–v3 and #199 v1–v3 each drafted R4 and R6-`unverified` as prose, and none converged. #199 v3 was iterated to Plan on 2026-12-10 with the instruction this brief implements (`iteration-v3/SUMMARY.md` §9).
- **Disposition hint:** new-feature

## Design

### Two stages

**Stage 1: parse (#194).** This stage reads the file and the review record its header names, and nothing else. *Conventions*' rule that "the parser judges a file against the offer the review record holds" stays true. For each listed row it gives exactly one **decoded decision**, or exit 5. Child-1's R1, R2, R3 (read-only compare), R5 (syntax) and R6 (offers) are stage 1 and stay as they are. #199 adds only the decoding:

| Decoded decision | From |
|---|---|
| `keep` | Row line `?`, and no `m` on any candidate line. R5 `u` judgements may ride along; they are R5's. |
| `omitted` | The file does not list the row. |
| `create` | `a`, where the record's `held_match` is `null` or not `search`; or `a` plus the one `u` on the line `held_match` names with `search` (R1's create over the automatic match). |
| `confirm` | `a` on a row whose record holds `held_match` with `match_source` `search`, without that `u`. The entry is the one `held_match` names, never the row's live `matched_entry`. |
| `match` | `m` on one candidate line, the pre-marked line included. The entry is the line's. |
| `skip` / `reject` | `s` / `x`. |

So a saved file means the same every time it is read. Whether `a` is a create or a confirm is fixed by the record, never by the row's live state.

**Stage 2: `decide` under the writer lock (#33/#194's `decide`).** Every rule that needs the row's live state is stage 2: its status, whether its claim is orphaned now, whether it is `applied`, its S2 group, and whether its stored destination differs. **Stage 2 owns every R4 and R6-`unverified` abort** (settled decision d). Both stages abort with exit 5 and record nothing.

### Precedence (normative; stated once in R4)

1. §10.3's refusal: exit 3, nothing recorded. A pointer only; it is not restated.
2. Stage 1: exit 5 on any illegal mark, judged by the record.
3. Stage 2, per row: the decide table.
4. File-level rules, across rows. They can only turn the file into exit 5, or extend a group rejection to its members.
5. Apply-side consequences (the pause queues; the writer part, #129). They never change a stage 1–4 outcome.

Nothing from the file is recorded unless every row passes steps 1–4. One staging transaction then records the whole file.

### Table format (pinned; the checker parses exactly this)

- **Location and header.** One markdown table in R4 whose header row is exactly:
  `| Status | Match | Orphaned | Offer | Decision | Same | Edited | Outcome | Cases |`
- **Axis cells.** Each axis cell holds `any`, one value, or values separated by commas. Backticks are allowed.
- **Domains:**
  - **Status** (the row's `status` at `decide`): `pending`, `approved`, `skipped`, `rejected`, `unverified`, `applied`.
  - **Match** (`match_source`; `none` where `matched_entry` is `NULL`): `none`, `search`, `chosen`, `rebound`, `repaired`.
    - `repaired` is a `rebound` row whose rebind was an applied-orphan repair (point 7) that `apply` has not validated yet. Staging tells it apart without a new column: `applied_entry` is `NULL` and `human_correction` holds the row's former `applied_entry`. `rebound` means every other `match_source = rebound` row.
    - On any status other than `approved`, `repaired` is `unreachable`: the repair makes the row `approved`, and apply's validation sets `applied_entry` again, which ends `repaired`.
  - **Orphaned** (the row's claim is orphaned when `decide` checks it under the writer lock, §8.2): `yes`, `no`.
  - **Offer** (the file's review record for the row): `orphan`, `other`. Stage 1 has already applied every other offer's limits.
  - **Decision** (stage 1's decoded decision): `keep`, `omitted`, `create`, `confirm`, `match`, `skip`, `reject`.
  - **Same** (the decoded decision equals the row's recorded decision): `yes`, `no`.
    - `yes` means: a `create` with the stored destination (`approved_account` / `approved_splits`) on a row recorded as a create; a `confirm` of the row's `search` match; a `match` on the row's `matched_entry`; `skip` on a `skipped` row; `reject` on a `rejected` row.
    - A `pending` row has no recorded decision, so it is always `no` there.
    - For `keep` and `omitted`, write `any`.
  - **Edited** (the file types over the row's account or a destination posting of its split, R3 *A destination typed over*): `yes`, `no`.
- **Outcome.** It starts with exactly one of the following, and then says what changes:
  - `record …` names what changes in staging: status, `matched_entry`, `match_source`, `human_correction`, `applied_entry`, the record's `approved`, the claim and the revision;
  - `no-op`;
  - `exit 5`;
  - `unreachable — <reason>`.
  - Exit 3 never appears (precedence step 1).
- **Cases.** One or more case ids `C<n>`, each a row of *Cases*. They are optional only for `unreachable`.
- **The pause.** It is **not** an axis: it never changes a stage 2 outcome (settled decision f). R4 says this in one sentence.
- **Row order.** Rows may be in any order: the checker requires a partition, not a first match. Prefer fewer, wider rows. `unreachable` rows are expected for combinations staging cannot hold, for example `pending` with `rebound`. Each one names its reason.

### Settled decisions (binding; each needs its table row or rule and a case)

**Confirmed by the human in this Plan session on 2026-12-11 (a–f, A1–A4, and carrying K and 5–8 forward).** The plan-review revision pass of 2026-12-11 sharpened K3, K4, (c), point 5, point 7 and G1, added the Match value `repaired`, and added A6–A7. It changed no outcome the human confirmed, except (c)'s `match` with `Same = yes`, which becomes exit 5 to follow §8.2 and child-1 R1. The sign-off should confirm that change.

- **K1. Kept from v3.** On a record with offer `orphan`, stage 1 aborts `a`, `s` and `u`. On a row orphaned at `decide`, see (c).
- **K2.** A `match` or `confirm` on a row whose claim was released (`rejected`, `skipped`, or a recorded create over the automatic match) **re-checks the claim** under the lock, together with the file's other choices. It is recorded if the claim is free and the entry still passes, else exit 5.
- **K3. Applied rows.** On an `applied` row:
  - `Same = yes` → `no-op`. This is §8.2's retry, which also holds while the row is orphaned; the orphan stays.
  - `keep` / `omitted` → `no-op`.
  - The orphan repair (point 7) applies where `Orphaned = yes` and `Offer = orphan`.
  - Anything else → `exit 5` ("a different one on an applied row needs `autobook undo`"). This includes `reject` on an applied row orphaned under `Offer = other`: only the orphan repair, under offer `orphan`, may reject an applied row (§18.1, "except §8.2's orphan repair"). K3, not (c), owns every `applied` cell.
- **K4. `unverified` rows.** Every decision is staging-only:
  - `create` / `confirm` / `match` with `Same = yes`, on a row that is not orphaned → record a reapproval; the row stays `unverified`;
  - on a row orphaned under `Offer = other`: `confirm` or `match` → exit 5, because the entry no longer has the fingerprint the review showed (the same reason as (c), §8.2);
  - `reject` → the group-aware rejection (point 8);
  - `skip` → `no-op`;
  - `keep` / `omitted` → `no-op`, including a pre-marked `m` that was removed. §10.3 (`0005:1663-1670`) covers "a match an earlier `decide` recorded from an `m` that this file no longer carries" and then says "This implicit withdrawal applies only to provisional approvals (`approved` rows)". This differs from tracker #199 point 5 ("an explicit withdrawal" on an `approved` or `unverified` row). The spec follows §10.3 and records the difference as an Open question.
  - An `unverified` create with `m` → **exit 5**, with no exception. §18.1's "waits until its write is verifiably gone" (`0005:3097-3098`) is not an axis, because it cannot hold while the row is `unverified`. The check that verifies a write is gone is the undo of a created row, and a row that passes it "returns to `pending`" (§10.4, `0005:2237-2240`). The user waits for that, and the `m` is then decided on a `pending` row.
  - `match` or `confirm` with `Same = no` on a row that holds a match and is not orphaned → exit 5.
  - The orphan rebind on an `unverified` row (`Orphaned = yes`, `Offer = orphan`, `match`) is recorded as in point 7's rebind, except that the row **stays `unverified`**.
- **(a) Old-file create vs replay of an automatic match (v3 C156/C139).** On an `applied` row matched by `search`, a file whose `held_match` is `null` decodes `a` to `create`, so `Same = no` → **exit 5**. Only a decoded `confirm` of the applied entry is the replay `no-op`.
- **(b) Replay of the original orphan file after an `unverified` (or `approved`) rebind.** The row is now `rebound` and not orphaned, and the file's `match` is on the rebound entry (`Same = yes`) → **`no-op`** (or the row's approval when it is `approved` and not yet applied, per §8.2's "same rebind seen again"). `matched_entry`, `match_source` `rebound`, `human_correction` and the pause all stay as they are. The correction is never overwritten.
- **(c) An `approved` row with a `chosen` or `rebound` match whose claim is orphaned at `decide`, under a record whose offer is not `orphan`** (the entry was edited after the review was written). (c) owns `approved` rows only. K3 owns the `applied` cells, where `reject` is exit 5. K4 owns the `unverified` cells, where `reject` is point 8's group-aware rejection and `skip` is a no-op (§10.3).
  - `match` with `Same = yes` → **exit 5**. The entry no longer has "the review fingerprint the review showed, at `decide`", which §8.2 requires of a chosen match (`0005:1468-1472`). Child-1 R1 already aborts it (`v1.md:338-340`, "the entry was edited since the review"). The table row agrees with that bullet: A2 turns it into a pointer and does not reverse it. §8.2's "same rebind seen again" no-op (`:1473-1479`) is for a row that is not orphaned;
  - `reject` → record `rejected`, claim released (§8.2's `x`);
  - `keep` / `omitted` → `no-op`. **No withdrawal drops an orphaned claim** (§8.2: "The claim is **not** dropped").
  - a `match` on another candidate, `create`, `confirm` or `skip` → **exit 5**. A rebind needs a review that showed the orphan (offer `orphan`); the user takes a new review.
- **(d) Ownership.** Every abort that needs row state is stage 2's (`decide`), including R6's "x and a on one S2 group in one file" and an `unverified` row's typed-over destination. *Conventions* gets one sentence saying so (amendment A4). Both stages give exit 5.
- **(e) An `unverified` row with `Edited = yes`:**
  - `reject` → record the rejection; the edit is moot, and the entry stays the user's;
  - `create`, `confirm`, `match`, `skip` or `keep` → exit 5. No decision on it can carry the edit; the user rejects it to rebook.
- **(f) A paused account.** The pause changes no stage 1 legality and no stage 2 outcome. The pre-mark exception (A2) applies there unchanged. Every orphaned row of the account is decided by its own cells, so one file can rebind two orphans of one account. Apply queues what the pause bars (one sentence, pointer to #129).
- **5. Re-review pre-marking (closes Open question 12).** This is a `review-file` rule:
  - Where a review lists an `approved` or `unverified` row whose `match_source` is `chosen` or `rebound`, `review-file` writes `m` on that match's candidate line and `?` on the row line, and records the line in `held_match` (A1).
  - It writes nothing where no line of kind `m` stands for that entry alone (R2).
  - It does not pre-mark `search` matches or `applied` rows. Add an Open question for the applied rows: §8.2's "stays in the review file regenerated from it" names no status.
  - Saved unchanged, this is `match` with `Same = yes` (an `approved` row keeps its approval; see b, K4).
  - With the `m` removed it is `keep`: an `approved` row with Match `chosen` or `rebound` is withdrawn implicitly (§10.3), an `approved` row with Match `repaired` goes back to its pre-repair state (point 7), and an `unverified` row records nothing (K4).
  - **Cases:**
    - decide F1 with `m`, regenerate F2, decide F2 unchanged → the match is kept and the row stays `approved`;
    - the same for a rebound orphan → no orphaned claim is restored, and the pause is unchanged;
    - F2 with the `m` removed on an `approved` chosen row → `pending`, the match cleared and the claim released;
    - F2 with the `m` removed on an `approved` row with Match `rebound` (an orphan rebind, never applied) → `pending` (§10.3), the old `matched_entry` is restored from `human_correction` and the claim is orphaned again;
    - for Match `repaired`, point 7's withdrawal applies instead;
    - F2 with the `m` removed on an `unverified` row → `no-op`;
    - the pre-marked row line is `?`, and `held_match` holds the line.
- **6. A paused account (see f).** `review-file` writes a `#` comment naming the pause above each listed row of the account, except rows whose own claim causes it.
  - **Cases:**
    - on a multi-currency source account (`Aktiva:Bank:Waehrungskonto`), an orphan rebound with `m` plus another line of that account with `m`, in one file → exit 0, both recorded;
    - an orphan rebound plus another row of the account decided `a` → exit 0, both recorded;
    - two orphans of one account, both rebound → exit 0;
    - the pause comment (a `review-file` case).
- **7. Applied-orphan repair.** Status `applied`, `Orphaned = yes`, `Offer = orphan`:
  - `match` → record the rebind:
    - `matched_entry` becomes the chosen entry's identity;
    - `human_correction` keeps the old `matched_entry`, the old `match_source` and `applied_entry`;
    - `match_source` becomes `rebound`;
    - `applied_entry` is cleared;
    - the status becomes `approved`;
    - nothing is written to the ledger.
  - `reject` → `rejected`, claim released, ledger byte-identical.
  - **Withdrawing the repair** (`keep` or `omitted` on that `approved` row, Match `repaired`) records the pre-repair state: `applied`, with `matched_entry`, `match_source` and `applied_entry` restored from `human_correction` and the claim orphaned again. It is never `pending`, because §18.1 changes an applied row's decision only through `autobook undo` or the repair. This differs from §10.3's "returns to `pending`" (`0005:1665`), which the spec reads as covering provisional approvals of rows never applied. The spec records the difference as an Open question.
  - A repair rebound again before apply stays one repair: `human_correction` is kept whole.
- **8. S2 group rejection.** F1 marks `x` on one `unverified` leg and omits its unresolved units sibling; F2, another current review, marks the sibling `a`:
  - F1 → exit 0, and every group member is `rejected` with a new revision and its claim released;
  - F2 → exit 3 (§10.3's revision check);
  - the ledger is byte-identical throughout.

### File-level rules (after the table; precedence step 4)

- **G1.** `reject` on an `unverified` row extends to every unresolved row `resolve` would decide with it (§10.3, §10.4, §18.2), the rows the file omits included. For those members it **replaces** their own step-3 outcome (an omitted member's `no-op` included), and R4 says so where it states G1. This is one of the two overrides precedence step 4 allows; (O) exempts it. A `create`, `confirm` or `match` on one of those rows in the same file → exit 5.
- **G2.** K2's claim re-check runs over the file's choices together: the claims this file releases and replaces count.
- Child-1's two-`m`-on-one-entry rule (R1) stays where it is, in stage 1.

### Permitted amendments to child-1 (exhaustive; each one listed in build-notes)

- **A1. R3.** The review record gains `held_match`: `null` or `{"line": <line id>, "match_source": "search" | "chosen" | "rebound"}`. `review-file` writes it with the review, and it never changes afterwards. Add it to the JSON example and the member table, and to "None of `offer`, `lines`, `shown` … changes afterwards". Only `search` names a proposed match; `chosen` and `rebound` name the pre-marked line.
- **A2. R1.**
  - `m` is legal on the line `held_match` names under `no_chosen_match` and `fx_confirmation`, which are the records of the pre-marked line. Mirror this in *Conventions*' `fx_confirmation` item and R3's `fx_offered` paragraph.
  - The *automatic trade match* paragraph reads the proposed match from `held_match` `search`, and its deferral sentence (`:357-360`) is replaced.
  - The two abort bullets that need row state (`:338-342`) become one pointer to stage 2.
  - The status-column row of the *Fields* table gains "`m` for a match `review-file` pre-marked".
- **A3. R5.** Under a pre-marked row, `review-file` writes no `u`, because `m` beside `u` aborts. A `-` there ends no coverage, and only `u` the user marks adds to the judgement.
- **A4. *Conventions*.** One sentence: stage 1 judges by the file and its record only; rules that need the row's live state are `decide`'s, under the writer lock (R4); both exit 5.
- **A5.** Remove the deferral sentences in *Scope* (`:41-42`) and *Conformance* (`:809-811`), and the `[i199]` link definition.
- **A6. R3, *A destination typed over*** (`:614-617`, "`decide` MUST leave the row's `approved` `null` and keep the row queued … This rule refuses no file"). Limit it to rows that are not `unverified`, and add a pointer: on an `unverified` row, R4 decides (settled decision e). For every other status the table agrees with this rule and cites it.
- **A7. *Scope*, "Not defined here"** (`:51`, "Pre-marking | 0005 §12"). The row becomes pre-marking with `a` (§12). Add one sentence or row saying that the re-review `m` on a recorded chosen or rebound match is R4's (point 5).

### Non-binding guidance

v3 was 65 KB. A table plus the stage 1 mapping should be **smaller**, not larger. If a rule cannot be put in a cell, it is a definition (put it in *Conventions* or the stage 1 mapping) or a file-level rule. Never write it as a prose exception.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be marked ready before sign-off accepts.

Plan-review response (2026-12-11, revision pass on `plan-advisory-plan-reviewer.md`): all eight findings are addressed in the brief.
- (1) Points 5 and 7: the Match value `repaired` tells them apart. The checker's domain was extended to match (3 360 cells, re-verified). The §10.3 difference is an Open question.
- (2) K4: settled as exit 5 with no exception (`0005:2237-2240`).
- (3) Overlaps: (c) is limited to `approved` rows; K3 and K4 own the other statuses.
- (4) G1: named as a step-4 override that (O) exempts.
- (5) (O): limited to text the patch adds or amends; the table must agree with child-1's unamended rules; A6 amends R3 `:614-617`.
- (6) Tracker point 5 vs §10.3: an Open question; the spec follows §10.3.
- (7) (c) `match` with `Same = yes`: now exit 5, per §8.2 `:1468-1472` and R1 `:338-340`.
- (8) Pre-marking: A7 amends the *Scope* row at `:51`.

## Iteration 4 — carry-forward (from the previous attempt)
- Sign-off rationale: Auto-iterate (round 3): rebuilding for the implementation-level findings — C5 Causal adequacy — Make the applied-row refusal authoritative for `a` plus the proposed match's `u`. R1 still mandates a create and claim release for marks that the applied-row cell refuses. `docs/design/specs/review-file/v1.md:360`, `docs/design/specs/review-file/v1.md:794`; T5 Judgment — Cover destination edits that leave searches unchanged. An expense-to-expense edit with `s` on an `unverified` create reaches no-op today, where settled decision (e) requires exit 5. `docs/design/specs/review-file/v1.md:718`, `docs/design/specs/review-file/v1.md:778`, `docs/design/specs/review-file/v1.md:1429`; `docs/design/specs/review-file/v1.md:659-661` against `:666-667` and `:811-812`: the precedence paragraph contradicts itself.. Deferred, not addressed here: 13 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- Full previous attempt preserved in `iteration-v4/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 5 — carry-forward (from the previous attempt)
- Sign-off rationale: Keep the v4/v5 decide-table shape. The binding check passes and the shape is converging; do NOT rebuild. Make only the targeted fixes and human decisions below. Fixes (implementation): 1. R5 pre-mark wording: "writes `-` on every line" under an `m`-pre-marked row must say every OTHER line (the pre-marked line carries `m`). Remove the R4/R5 contradiction (v1.md:844 vs :915). 2. E4: give it a reachable setup for `unverified` (not attributed to apply read-back as written; model it on the failed checks in `resolve --keep-current`, 0005:2213). C141: start past a successful parse, so it actually reaches stage 3 and exercises group-rejection precedence (one member `reject`, another `keep` with Edited=yes, so exit 5, no staging change). 3. Row 770: `approved`/`search` + `match` with Same=yes is routed to the `chosen` outcome like rows 767/768, so `match_source` no longer depends on row history. Fix the §8.2 citation and C26 to match. 4. Precedence: add a step 0 before the listed steps: take the writer lock, refuse on a live batch journal (exit 4), run the version gate (exit 3), as 0005 §10.3 defines them. Human decisions (settled at sign-off, 2026-12-12; put each in the spec with a case): 5. A6 scope: ACCEPT the wider exemption (applied rows, plus pending/approved rows with a rebind or orphaned claim). List it as a permitted child-1 R3 amendment in the spec and in build-notes. 6. `held_match` null on a row with a live `search` match (twin entry with the same fingerprint) + `a`: ABORT with exit 5, never decode it as a create that clears the match. Add a case. 7. Row 760 (withdrawing a repaired row): restore the pre-repair claim only when the current claim is NOT orphaned. If it is orphaned, exit 5 (no withdrawal drops an orphaned claim, §8.2). Add a case with Orphaned=yes. 8. Pre-marking an `unverified` row: pre-mark `m` only if the row has not been re-proposed (no memo or revision change) since its last approval. Otherwise leave it unmarked, so the reapproval is fresh (0005 §18.1). Add a C130 variant. 9. Approve as written: refuse a replay after a claim becomes orphaned; do not pre-mark applied rows (OQ 24); restore `applied` on a withdrawn repair (OQ 25, narrowed by 7); an unverified row keeps its match when its pre-mark is cleared (OQ 26). ADDITION: when the review file is written, give each pre-marked `unverified` row a `#` comment saying that clearing the `m` records nothing (the match stays until `resolve`). Add a case for it.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Keep the v4/v5 decide-table shape. The binding check passes and the shape is converging; do NOT rebuild. Make only the targeted fixes and human decisions below.

  Fixes (implementation):
  1. R5 pre-mark wording: "writes `-` on every line" under an `m`-pre-marked row must say every OTHER line (the pre-marked line carries `m`). Remove the R4/R5 contradiction (v1.md:844 vs :915).
  2. E4: give it a reachable setup for `unverified` (not attributed to apply read-back as written; model it on the failed checks in `resolve --keep-current`, 0005:2213). C141: start past a successful parse, so it actually reaches stage 3 and exercises group-rejection precedence (one member `reject`, another `keep` with Edited=yes, so exit 5, no staging change).
  3. Row 770: `approved`/`search` + `match` with Same=yes is routed to the `chosen` outcome like rows 767/768, so `match_source` no longer depends on row history. Fix the §8.2 citation and C26 to match.
  4. Precedence: add a step 0 before the listed steps: take the writer lock, refuse on a live batch journal (exit 4), run the version gate (exit 3), as 0005 §10.3 defines them.

  Human decisions (settled at sign-off, 2026-12-12; put each in the spec with a case):
  5. A6 scope: ACCEPT the wider exemption (applied rows, plus pending/approved rows with a rebind or orphaned claim). List it as a permitted child-1 R3 amendment in the spec and in build-notes.
  6. `held_match` null on a row with a live `search` match (twin entry with the same fingerprint) + `a`: ABORT with exit 5, never decode it as a create that clears the match. Add a case.
  7. Row 760 (withdrawing a repaired row): restore the pre-repair claim only when the current claim is NOT orphaned. If it is orphaned, exit 5 (no withdrawal drops an orphaned claim, §8.2). Add a case with Orphaned=yes.
  8. Pre-marking an `unverified` row: pre-mark `m` only if the row has not been re-proposed (no memo or revision change) since its last approval. Otherwise leave it unmarked, so the reapproval is fresh (0005 §18.1). Add a C130 variant.
  9. Approve as written: refuse a replay after a claim becomes orphaned; do not pre-mark applied rows (OQ 24); restore `applied` on a withdrawn repair (OQ 25, narrowed by 7); an unverified row keeps its match when its pre-mark is cleared (OQ 26). ADDITION: when the review file is written, give each pre-marked `unverified` row a `#` comment saying that clearing the `m` records nothing (the match stays until `resolve`). Add a case for it.
- Full previous attempt preserved in `iteration-v5/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).

## Iteration 6 — carry-forward (from the previous attempt)
- Sign-off rationale: Six builds (three at opus/max) and one re-plan did not converge: open items 18→18→18→27→32→32, patch 45→70 KB. The v4 re-plan's shape works — the two-stage model, the decide-table format, check-decision-table.py (59 rows, 3360 cells, exact partition) and the precedence order are sound; keep them as the base, do not rebuild them. What fails each round is cell *semantics* vs 0005: every pass surfaces a fresh handful of wrong outcomes. The slice is too big — split it in Plan (`autobook-pdca split 199`), e.g.: (a) pending/approved rows + claims: G2 must require exact-one live resolution at decide time (§8.2/§18.1); a `chosen` match when the orphan has gone (reverted edit) must exit 5 or be an Open question. (b) creates on proposed matches: `held_match: search` applies to EVERY match_existing/search match, not only trade matches (v1.md appositive at :150/:544/:853) — else ordinary matched rows abort; limit G3 to pending/approved with Edited=no (skipped/rejected and typed-over creates must not be exit 5; R3 "refuses no file"). (c) unverified rows, pre-marking and reapproval: make C145's fresh reapproval reachable (held_match vs unmarked line after re-propose), E4. Also: precedence step 0 must come after 0005 §12's handed-back-file checks (lstat/fstat/fstatfs → exit 5), not start at the writer lock.
- Sign-off session carry-forward (captured live, before §9 flattened it):
  Six builds (three at opus/max) and one re-plan did not converge: open items 18→18→18→27→32→32, patch 45→70 KB. The v4 re-plan's shape works — the two-stage model, the decide-table format, check-decision-table.py (59 rows, 3360 cells, exact partition) and the precedence order are sound; keep them as the base, do not rebuild them.
  What fails each round is cell *semantics* vs 0005: every pass surfaces a fresh handful of wrong outcomes. The slice is too big — split it in Plan (`autobook-pdca split 199`), e.g.:
   (a) pending/approved rows + claims: G2 must require exact-one live resolution at decide time (§8.2/§18.1); a `chosen` match when the orphan has gone (reverted edit) must exit 5 or be an Open question.
   (b) creates on proposed matches: `held_match: search` applies to EVERY match_existing/search match, not only trade matches (v1.md appositive at :150/:544/:853) — else ordinary matched rows abort; limit G3 to pending/approved with Edited=no (skipped/rejected and typed-over creates must not be exit 5; R3 "refuses no file").
   (c) unverified rows, pre-marking and reapproval: make C145's fresh reapproval reachable (held_match vs unmarked line after re-propose), E4.
  Also: precedence step 0 must come after 0005 §12's handed-back-file checks (lstat/fstat/fstatfs → exit 5), not start at the writer lock.
- Full previous attempt preserved in `iteration-v6/` (patch.diff, build-notes.md, SUMMARY.md, check-*).
- Address the above; do NOT re-attempt the rejected approach unchanged. Satisfy the brief's Success criterion (the end result).
