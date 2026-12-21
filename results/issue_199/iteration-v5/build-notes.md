# Build notes: issue 199, iteration 5 (the v4 decide table, with the three carried-forward findings fixed)

Target: `Ralphovi/autobook` @ `main`, built on the folded base
`pdca-integration/main-r55cee063b2cf` @ `2fc4ad5` in the worktree
`/home/eddie/development/autobook/autobook.pdca-wt`. One file changed:
`docs/design/specs/review-file/v1.md`.

Line references:
- `v1.md:N` is the folded base `2fc4ad5`;
- `v1.md′:N` is the patched file of this iteration;
- `v4:N` is the file the previous attempt produced (`iteration-v4/patch.diff` applied to the base);
- `0005:N` is `2fc4ad5:docs/design/proposals/draft/0005-beancount-ledger.md`.

There is no test file in the target, as the brief says. The binding check is
the bundle script `check-decision-table.py`, run on the patched tree and left
unedited. I did not copy it into the target.

## 0. Starting point and the carry-forward

I started from the v4 patch. It applied cleanly to `2fc4ad5`, and the brief's
carry-forward asks for its three implementation-level findings to be fixed,
not for a rebuild. v4 is the first attempt under the re-plan's
decision-table shape. Its 57-row table, its cases and its amendments stand,
except where listed here. The interdiff from v4 to v5 is +14 lines in
`v1.md`. It touches only the passages below.

### C5: the applied-row refusal was not authoritative for `a` plus the proposed match's `u`

- **Finding.** R1's *An automatic trade match* still said "`decide` MUST
  then record a create, and clear `matched_entry` and release its claim"
  (`v4:360`). Yet the cell `applied / search / no / other / create / no / no`
  is exit 5 (`v4:794`). The file can be the same current review after its
  confirm was applied (`a` plus the proposed line's `u`).
- **Cause.** v4 replaced only the deferral sentence (`v1.md:356-360`). It
  kept the child-1 sentence that states the create's outcome
  unconditionally (`v1.md:354-355`).
- **Fix.** The paragraph (`v1.md′:356-366`) now says what the marks *mean*:
  - `a` is the confirmation;
  - `a` plus the `u` on the line `held_match` names with `search` is the
    create;
  - stage 1 decodes them the same way each time the file is read.

  It then points to the table as the only authority: "What `decide` records
  for either, and on which rows it refuses one, an `applied` row among them,
  is R4's decide table alone (C6, C7, C129)". Two outcome clauses moved into
  the table:
  - §18.1's "clears the proposed `matched_entry` and releases its claim"
    (`0005:3249-3255`) lives in the two *record the create* rows
    (`v1.md′:761-762`). They now cite `[§18.1]` instead of "(R1)", which
    would have been circular;
  - "`match_source` stays `search`" is in the confirm rows already.

  This is the A2 amendment ("the *automatic trade match* paragraph reads the
  proposed match from `held_match` `search`"), applied to the whole paragraph
  `v1.md:351-360`. (O) calls for exactly this where a settled decision
  contradicts a child-1 sentence: here K3 and (a) contradict `v1.md:354-355`.
- **Case.** C129 (`v1.md′:1437`) gains the reviewer's path: "C7's file read
  again, `a` with `u` on the proposed match's line" on the applied confirm →
  exit 5, the match and its claim unchanged.
- **Rejected alternative.** Keep the MUST and add an exception list. The
  exceptions would be: on an `applied` row (exit 5); on a claim orphaned
  under offer `other` (exit 5, `v1.md′:775`); and on an `unverified` row
  with Same `no` (exit 5, `v1.md′:794`). That is three clauses that copy the
  table and must track it. (O) also forbids amended prose that states an
  outcome. The pointer is shorter, at 2 lines.

### T5: destination edits that change no search

- **Finding.** On an `unverified` create, an expense-to-expense edit (no
  search changes) saved `s` reached `unverified/none/no/other/skip/no/no`,
  which is a no-op (`v4:778`). Settled decision (e) requires exit 5.
- **Cause.** v4 defined Edited as "so that the review's searches change"
  (`v4:718-720`) for every status. The brief's domain is "the file types over
  the row's account or a destination posting of its split", and (e) needs
  every edit on an `unverified` row.
- **Fix.** Edited (`v1.md′:724-729`):
  - on an `unverified` row, every such edit is `yes`;
  - on any other row, only one that changes the review's searches is `yes`,
    as R3 compares them. An edit between two accounts that are not the
    user's own is `no` there.

  R3's *A destination typed over* had to be scoped to match. Its unamended
  child-1 sentence "An edit between two accounts that are not the user's own
  changes no search, and `a` is recorded as usual" (`v1.md:619-620`) would
  otherwise contradict the `unverified` confirm with such an edit, which is
  now exit 5. So A6's scope moved from mid-paragraph (`v4:622-628`) into the
  rule's first paragraph (`v1.md′:606-611`). It now covers every sentence of
  the rule, and the second paragraph is byte-identical to the base again
  (`v1.md:600-621`). The scope reads: the rule applies to `skipped` and
  `rejected` rows, and to `pending` or `approved` rows with neither a rebind
  nor an orphaned claim. On every other row, an `unverified` or `applied`
  one included, R4 decides "also one that changes no search (C132, C140)".
- **Cell traces** (in-memory lookup against the patched table, exactly one
  row each):
  - `unverified/none/no/other/skip/no/yes` → `v1.md′:790` exit 5;
  - the `?` variant → `:789` exit 5;
  - the `a` variant → `:790` exit 5;
  - 5e6f70 edited with `m` kept → `:789` exit 5;
  - `x` → `:788` group rejection.

  The same `s` read with v4's narrow Edited (`no`) lands on `:787`, the
  no-op. That is the defect, and it is now unreachable for an edited
  `unverified` row.
- **Case.** C140 (`v1.md′:1448`) uses E4 with `0b1c2d` typed over to
  `Ausgaben:Haushalt`, which changes no search:
  - `s`, `?` and `a` → exit 5;
  - `x` → rejected with a new revision;
  - `5e6f70` with the same edit and its `m` kept → exit 5.

  The rows `:789-790` cite C140.
- **Rejected alternative: Edited = "any edit" for every status.** Rows
  `:763-764` (R3's queue) would then need two outcomes, keyed on whether the
  edit changes a search. That fact is not an axis: one outcome is "queue
  with the edit", the other is "the create as usual". A cell with two
  outcomes is the defect (O) names. Covering it would take 2 more rows per
  status group and a new axis the pinned checker cannot express.

### T1: the precedence paragraph contradicted itself

- **Finding.** "A later step never changes the outcome of an earlier one"
  (`v4:659-661`), yet step 4 can turn the file into exit 5, and G1 replaces
  an omitted member's no-op with a rejection (C135). The adversary also
  found a cell left with two outcomes: E4 with `x` on `c2d4e6` and `?` plus
  an edit on its group member `f8a0b2`. Step 3 says exit 5 for `f8a0b2`,
  while G1 "replaces their own outcome".
- **Fix** (`v1.md′:651-680` and G1 at `v1.md′:816-824`):
  - **The intro.** The table says what a decision does to a row, and only
    the file-level rules change that, as step 4 allows.
  - **Precedence.** An exit at any step ends `decide` there: no later step
    runs, and nothing is recorded. No step changes an earlier outcome except
    as step 4 says.
  - **Step 3.** Exit 5 for one row is exit 5 for the file.
  - **Step 4.** It changes step-3 outcomes in two ways only: the file becomes
    exit 5, or G1's group rejection replaces a member's own outcome. A
    member's own exit 5 is never replaced (C141).
  - **G1** now says "a `no-op` included (precedence step 4)" and "A member
    whose own outcome is exit 5 has ended `decide` before this rule (C141)".
- **Case.** C141 (`v1.md′:1449`) is the adversary's own scenario, plus the
  `s` variant → exit 5, nothing recorded, the ledger byte-identical.
- **Judgement call (D15 below).** G1 does not override a step-3 exit 5. The
  rejected alternative was to let G1 also replace a member's exit 5 with
  the rejection, since the edit is moot once the member is rejected. I
  rejected it for three reasons:
  - it turns a refusal into a recorded write, so it is less fail-safe;
  - it breaks "nothing is recorded unless every row passes steps 1 to 4";
  - (e) gives exit 5 for `?` or `s` with an edit on an `unverified` row.

  The user who wants the group rejected removes the edit or marks the member
  `x` too, which (e) records whatever the edit. The cost of that alternative
  would have been one more exception clause in step 4, plus a case for
  exit 0.

### Knock-on fix (found while scoping A6 for T5): a released claim retaken unchecked

- **The problem.** v4's row "`skipped`, `rejected` × … × Edited `yes` →
  R3's queue" (`v4:755`) made the row `pending` and kept its
  `matched_entry`. A `pending` row claims its entry (`0005:1403-1411`).
  So a claim that the skip or rejection released (`0005:1408`) would be
  taken again with no G2 re-check, contrary to K2's "re-checks the claim".
  A rejected row with Match `rebound` would also become `pending` with
  `rebound`, which `v4:799` calls unreachable.
- **The fix.**
  - The row (`v1.md′:764`) now clears a match the row holds, "since its
    skip or rejection released that claim ([§8.2])".
  - The unreachable reason for `pending` × `rebound` (`v1.md′:808`) adds
    "R3's queue clears the match of a `skipped` or `rejected` row".
  - New case C142 (`v1.md′:1450`): after C31's rejection of rebound
    `4b7a10`, C27's file with `a` and a search-changing edit → `pending`,
    queued with the edit, match cleared, no orphaned claim returned.
- **Consistency with A6.** v4's A6 scope excluded every row "holding a
  rebind", which included `skipped` and `rejected` rows with Match
  `rebound`. The table still applied R3 to them (`v4:755`). The adversary
  called this a "minor knock-on". The v5 scope names `pending`/`approved`
  for the rebind exclusion, so R3's scope and the table's R3 rows
  (`v1.md′:763-764`) are now the same set of states.

## 1. What the patch contains (v4 content, as amended above)

- **R4** (`v1.md:639` → `v1.md′:650-857`), in this order:
  - the intro;
  - **Precedence**, five steps, stated once (`:661-680`);
  - **Stage 1**: K1's `a`/`s` abort under offer `orphan`, then the decoding
    table (`:682-700`). Its header is deliberately not the pinned one;
  - **Stage 2**: the column definitions, four defined terms (*the
    approval*, *the withdrawal*, *the rebind*, *the group rejection*), the
    pause sentence, then the pinned 57-row decide table (`:753-811`);
  - **File-level rules** G1 and G2 (`:813-832`), plus the note that R1's
    two-`m` rule stays in stage 1;
  - **What `review-file` writes for a row decided before** (`:836-855`):
    `held_match`, pre-marking and the pause comment;
  - an *Observable* line pointing to the Cases column.
- **R6 `unverified`** (`v1.md:747` → `v1.md′:970-973`): one paragraph
  pointing to the table's `unverified` rows and to G1.
- **E4** inline between E3 and E5 (`v1.md′:1220-1250`), with synthetic names.
- **45 new cases**: C13, C14, C24–C34, C44–C48 and C116–C142. Each is marked
  R4 or R6, in numeric order after `v1.md:1064`, `:1073`, `:1082` and
  `:1149`.
- **Open questions**:
  - Q12 is rewritten in place (`v1.md:1190-1197` → `v1.md′:1491-1497`);
  - Q24–Q26 are added after `v1.md:1279`;
  - the left-open bullet on the proposed automatic match
    (`v1.md:1300-1311`) is removed.
- **Links**: `[s104]` and `[s182]` added, `[i199]` removed.
- `docs/design/specs/README.md` is unchanged: the status stays `draft`.

## 2. Permitted amendments made (criterion C), with base lines

| Amendment | Where (`v1.md` on `2fc4ad5`) | What |
|---|---|---|
| A1 | after `:525` (JSON), after `:536` (member table), `:579-581` | `"held_match": null`, a `held_match` member row, and the write-once sentence naming `held_match`. |
| A2 | `:134-136` (*Conventions* `fx_confirmation`), `:237` (Fields status row), `:320-321`, `:325-328`, `:330-331`, `:337-342` (the two row-state bullets become one pointer, `v1.md′:346-348`), `:351-360` (the whole *automatic trade match* paragraph, `v1.md′:356-366`), `:561-562` (R3 `fx_offered`) | `m` is legal on the line `held_match` names with `chosen`/`rebound` under `no_chosen_match` and `fx_confirmation`. The proposed match is read from `held_match` `search`. **v5:** the paragraph's outcome sentences (`:351-352` "`match_source` stays `search`", `:354-355` "`decide` MUST then record a create …") are now a pointer to the table (C5 above). |
| A3 | `:697-699`, `:712` (R5 *Keeping and replacing it*) | `review-file` writes no `u` under a pre-marked row. A `-` there ends no coverage (C139). |
| A4 | after `:147` (*Conventions*, Abort) | One sentence: the parse judges by the file and its record; live-state rules are `decide`'s, under the writer lock (R4); exit 5 too. |
| A5 | `:41-43`, `:809-811`, `:1333` | The deferrals and the `[i199]` definition are removed. |
| A6 | `:598` (R3 *A destination typed over*, the end of its first paragraph) | **v5:** one scope sentence plus a pointer sentence appended there (`v1.md′:606-611`). `:600-621` are back to the base text byte for byte. The scope is wider than the brief's literal A6: see D1. |
| A7 | `:51`, plus one sentence after `:62` | "Pre-marking with `a`"; the re-review `m` is R4's. |

Nothing else in R1, R2, R3, R5, R6-FX/no-create, *Conventions*, E1–E3, E5 or
C1–C115 changed. The zero-context hunk list of `git diff 2fc4ad5` shows only
the lines above, plus the R4, R6, E4, case, Open-question and link
insertions.

## 3. Check outputs (red → green)

**(T) checker** (`python3 -I …/issue_199/check-decision-table.py docs/design/specs/review-file/v1.md`):
- base (`git show 2fc4ad5:… | checker /dev/stdin`): `FAIL: expected exactly one table with header Status | Match | Orphaned | Offer | Decision | Same | Edited | Outcome | Cases, found 0`, exit 1;
- patched: `57 rows, 3360 cells: 0 uncovered, 0 with more than one outcome`, exit 0.

**(P)** `grep -c "#199\|i199"` gives 8 on the base and 0 when patched. A scan
for "next revision", "later revision", "not yet specif" and "come with the
next" finds nothing.

**(8) anchors** (`check-0005-anchors.py v1.md 0005.md`): base `11 fragments,
0 unresolved`; patched `13 fragments, 0 unresolved`, exit 0. The two new
fragments are `#104-idempotency` and `#182-s2-the-units-side`. 0005 is
unchanged against the base.

**(6) gate**: `PDCA_WORKTREE=<worktree> ./engine/nox.sh gate` from
autobook-pdca (the `[gates] runner` in `pdca.toml`), on the final tree. All
eight sessions succeed: `gate`, `fmt`, `lint`, `types`, `test-3.14` (2141
passed, 1 skipped, 15 deselected), `licences-3.14`, `typos` and `docs`. The
run reports "Ran 8 sessions in 50 seconds", exit 0. `docs` reports:
lint_docs OK; docs_links "178 relative links in 44 Markdown files, 0
broken"; adr_index 0 problems.

**Commit hooks.** The target's `.pre-commit-config.yaml` has two:
- `forbid-machine-local-files`: the only path is `docs/design/specs/review-file/v1.md`, which it does not match;
- gitleaks: `gitleaks stdin --no-banner --redact --ignore-gitleaks-allow -c <git-common-dir>/secret-guard-gitleaks.toml` over the patched `v1.md` and over `patch.diff` gives "no leaks found" both times.

There is no Markdown formatter hook.

**`patch.diff`** is `git diff 2fc4ad5 -- docs/design/specs/review-file/v1.md`
on the final tree, 63 706 bytes. `git apply --check -R patch.diff` on the
worktree passes, so it matches the tree byte for byte. v4's was 61 228 bytes
and v3's 64 705.

**C4-verify** is UNVERIFIABLE by design: the patch is docs-only
(`engine/scripts/run-verify.sh:149`/`:156`, autobook-pdca @ `6e6e302`).

## 4. Refuting my own test

**(a) Genuine red? Yes.**
- With the fix reverted (base `2fc4ad5` piped to the checker), it exits 1
  with "found 0".
- Four mutants of the final file, each piped through stdin with no file
  written, all exit 1:
  - drop case row C140: "case(s) ['C140'] not in the Cases table" (`:789`,
    `:790`);
  - drop C142: the same error at `:764`;
  - drop the `skipped`/`rejected` R3-queue row: "64 uncovered";
  - widen the `unverified` Edited-`yes` exit row to Edited `any`: "64 with
    more than one outcome".
- The checker binds the partition and the case links. It cannot see the
  three findings, because v4 was already green on it ("57 rows, 3360
  cells: 0 uncovered", `iteration-v4/build-notes.md` §3). So for each
  finding I also checked the exact sentence the reviewer cited:

  | Sentence | in v4's patch | in the v5 file |
  |---|---|---|
  | "MUST then record a create" | 1 | 0 |
  | "A later step" | 1 | 0 |
  | "so that the review's searches change" | 1 | 0 |
  | "On a row that is neither `unverified` nor" | 1 | 0 |

  I also ran the cell lookups in §0 against the final table. Each trace hits
  exactly one row, with the outcome given there.

**(b) Production path? Yes.** The checker, the anchor check, the cell
lookups and `nox -s docs` all read the real patched
`docs/design/specs/review-file/v1.md` in the worktree. That is the file the
patch changes, not a copy. The checker is the harness's pinned original, run
with `python3 -I`.

**(c) Fixture includes the fault? Yes.**
- The checker enumerates all 3 360 cells of the pinned domains, and nothing
  is curated out.
- The traces use the reviewer's own failing cells, including the ones v4
  resolved wrongly: `unverified/…/skip/…/no` for the edited row, and the
  `applied` create.
- The new cases build the faults into E1 and E4:
  - C140 is the expense-to-expense edit;
  - C141 is the adversary's `x` plus an edited, unmarked group member;
  - C129 is the `a`+`u` replay on the applied confirm;
  - C142 is the rejected rebound row requeued.
- Whether each outcome is *right* stays with sign-off (brief,
  *Falsifiability*).

## 5. Settled decision → table row / rule / case

Rows are given by `v1.md′` line.

- **K1**: stage 1 (`:684-687`), and the `unreachable` rows `:809-811`. Case C13.
- **K2**: G2 and the confirm/match rows for `skipped`/`rejected` (`:766`,
  `:769`), plus the queue row's match clearing (`:764`). Cases C25, C119,
  C121, C122, C142.
- **K3**: the nine `applied` rows (`:798-806`). Cases C123, C124, C127–C129.
- **K4**: the `unverified` rows (`:785-797`). Cases C130–C134, C140.
- **(a)**: `:803` (create, Same `no` → exit 5) and `:799` (confirm, Same
  `yes` → no-op). Case C129, now with the `a`+`u` path.
- **(b)**: `:770` and `:792`. Cases C32, C134.
- **(c)**: `:759`, `:775-777`, `:781-783`. Cases C33, C34.
- **(d)**: A4 and R4 stage 2. G1's conflict and the `unverified` typed-over
  rows are stage-2 aborts. Cases C132, C137, C140.
- **(e)**: `:788-790`, with Edited as now defined. Cases C132, C140.
- **(f)**: the pause sentence (`:748-750`) and step 5. Cases C46–C48.
- **5**: R4 *Pre-marking* and `held_match`. Cases C27–C30, C125, C131.
- **6**: R4 *The pause*. Cases C46–C48, C116.
- **7**: `:801-802`, plus the `repaired` rows. Cases C123–C126.
- **8**: G1. Cases C135, C136.
- **G1**: cases C135, C137, C141.
- **G2**: cases C25, C138.
- **A1–A7**: §2. Cases: A1 C14, C27; A2 C28, C31, C129; A3 C139; A6 C132,
  C140, C142; A7 C27.

## 6. Deviations and judgement calls (please look at these at sign-off)

New in v5:

- **D15. G1 never replaces a member's own exit 5.** See T1 above. One
  sentence in step 4 and one in G1, plus case C141. C141 says the edit is
  refused "by a parse check on the account typed over or by its table row".
  `0005:3702-3705` makes "another account typed over the clearing account"
  abort the parse for a trade line, and S2 may do the same for the units
  line. Either way the file is exit 5. The case pins the observable outcome
  without claiming which check fires first.
- **D16. Edited depends on Status.** On `unverified` rows it counts every
  edit, for (e). Elsewhere it counts only search-changing edits, to agree
  with R3's unamended "`a` is recorded as usual" (`v1.md:619-620`). The
  brief's domain wording is the broad one. I read its "R3 *A destination
  typed over*" pointer as R3's trigger on the rows R3 covers.
- **D17. R3's queue on a `skipped` or `rejected` row clears the row's
  match.** See the knock-on fix above. No settled decision states this
  outcome; it follows K2's "re-checks the claim".
- **D18. A2 now covers the whole *automatic trade match* paragraph**
  (`v1.md:351-360`), not only its deferral sentence. See C5.

Carried from v4 unchanged. Full text is in `iteration-v4/build-notes.md` §6.

- **D1. A6's scope is wider than briefed.** It excludes `unverified`,
  `applied`, rebound/repaired and orphaned rows, because K3 and (c) give
  those exit 5 where R3 would queue.
  - In v5 the scope sits in the rule's first paragraph.
  - The rebind exclusion is limited to `pending`/`approved` rows, matching
    the table's R3 rows `:763-764`.
  - The human still has to settle the scope. It is in
    `deferred-findings.json`, and I did not re-decide it.
- **D2–D14** are as in v4. They cover:
  - K4/(b) split by Offer;
  - the `approved` `search` row whose claim is orphaned and is withdrawn;
  - `m` on a row no longer orphaned under offer `orphan`;
  - the orphaned `unverified` `match` with Same `yes` (exit 5);
  - the orphaned `unverified` `create` (exit 5);
  - `pending` orphaned under offer `other`;
  - the rebind's `human_correction`;
  - `held_match` `search` only where its line stands alone;
  - R3EDIT on `approved` including the withdrawal;
  - G2 covering approval-only matches;
  - how C27 reads C1;
  - *Conventions* item 6 left as is;
  - the R4 *Observable* line.

## 7. Deferred findings: not addressed, by design

The carry-forward holds 13 findings needing human judgement in
`deferred-findings.json`, "not build work". I did not re-decide any of them.
Two touch text this iteration edited:

- the A6 scope (D1): only its placement and the rebind wording changed, as
  above;
- the precedence/G1 items, "Precedence step 4 / G1 lets prose override table
  cells": step 4 now names its two overrides and the exit-5 limit
  explicitly.

The rest are untouched:
- the `repaired`+orphaned withdrawal versus (c) (`v4:751`, now `v1.md′:760`);
- pre-marking `unverified` rows after a memo change (security review);
- the Plan-level items.

## 8. Filesystem note

My first attempt to compute the v4→v5 interdiff (`patch -o - <(git show …)
< iteration-v4/patch.diff`) failed and left an **untracked file `-.rej`** in
the worktree root:
- path: `/home/eddie/development/autobook/autobook.pdca-wt/-.rej`;
- size: 61 047 bytes;
- contents: v4's 28 hunks, written as rejects. Spec text only, no secrets
  and no ledger data.

It is not in `patch.diff`, which is path-limited to `v1.md`. Per the harness
rules I did not delete it. **Please remove it before anything stages the
worktree wholesale.** I then did the interdiff in memory instead.

I created nothing outside the worktree and the bundle directory.

## 9. NEEDS-HUMAN

No external dependency was missing. The base toolchain (python3, nox,
typos, gitleaks) was enough, so there is no marker. The open items are:
- the brief's own "left to judgement" (whether each cell's outcome is
  right);
- the deferred findings in §7;
- D15–D18 above.
