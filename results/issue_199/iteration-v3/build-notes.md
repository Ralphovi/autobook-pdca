# Build notes: #199, review-file spec, decisions over time (iteration 3)

One file changed: `docs/design/specs/review-file/v1.md`. No code. No test file, because
the brief says this is a docs-only patch. No `specs/README.md` edit, because the status
stays `draft`. The base is the folded worktree at `2fc4ad5` (#198 and #42 integrated).
Nothing was pushed, no PR was opened, and nothing was committed.

This iteration re-applies `iteration-v2/patch.diff` unchanged, then makes targeted changes
for the six findings in the Iteration 2 carry-forward. It does not re-submit the rejected
approach: v2's parser-level `m` exception for `applied` rows is **removed**, not patched
over (see *Ruled out*). Line numbers below are in the patched `v1.md` unless marked "base".

## For sign-off: read these first

1. **Criterion (P)'s grep is still not red on the base as the brief writes it.** #198
   landed the placeholder capitalised ("Specified in the next revision (#199).", base
   `v1.md:639`, `:747`). The brief's case-sensitive grep matches nothing on either tree.
   With `-i`, it matches those two base lines (exit 0) and nothing after the patch
   (exit 1). The brief's fallback applies, so the wording-independent reviewer check is
   binding: `grep -ni "next revision\|later revision"` on the patched file finds nothing.
2. **Three new v1 decisions in this iteration.** No source fixes them, so each is an open
   question for you to confirm or reverse:
   - **Q37** (`:1744`): `review-file` lists an `applied` row only when its claim is
     orphaned, for the repair. This is what makes the parser-level exception unnecessary.
   - **Q38** (`:1750`): if the user edits the entry again before apply and rebinds a
     second time, it is still one repair. `human_correction` keeps the pre-repair state,
     and withdrawing either rebind returns the row to `applied` as it was.
   - **Q39** (`:1757`): withdrawing a create over an automatic trade match leaves the row
     `pending` with no match. The claim the create released is not taken back.
3. Iteration 2's decisions still stand and still need your confirmation: Q35 (a withdrawn
   repair returns the row to `applied`), Q36 (an account typed over on an `unverified` row
   aborts), and the changes to Q25 and Q30. Iteration 1's decisions also still stand: the
   `held_match` member, and Q29, Q32 and Q34. Their earlier build-notes give the reasoning.
4. The brief says: "The human confirms at sign-off that 5–8, as narrowed, are the decisions
   they made."

## Carry-forward findings → what changed

| Finding | Resolution | Where (patched `v1.md`) | Case |
|---|---|---|---|
| **C5**: what withdrawal restores after two repairs of the same applied orphan | A repair rebound again before apply stays one repair. Normally a rebind replaces `human_correction` as a whole. On an `approved` row with `match_source` `rebound` whose `human_correction` holds an `applied_entry`, the rebind leaves `human_correction` as the repair recorded it and records only the new `matched_entry`. A withdrawal recognises a repair by the same two facts and returns the row to `applied` as before the first rebind | `:845-857` (*Orphaned rows* `m` bullet), `:800-813` (*A withdrawn `m`*, repair bullet), Q38 `:1750` | C153, C154 |
| **T5**: applied replay under `fx_confirmation` with the recorded line `fx_offered: false`. *Conventions* says exit 5, R1/R4 said no-op | One result: exit 0, a no-op. A file that lists a non-orphaned `applied` row was written before the apply. If the user chose that match in a review written later than the one the row was proposed in, the recorded line is the pre-marked one (`held_match`), which *Conventions* item 5 and R1 already accept. R1 no longer has a second, state-dependent line, so *Conventions*, R1 and R3 agree | `:323-332`, `:339-345`, `:589-590` | C151, C152 |
| An **implicit withdrawal of a create over an automatic trade match** has no defined effect on the claim, and could make two rows claim one entry | The withdrawal leaves `matched_entry`/`match_source` `NULL` and does not take the released claim back. Taking it again needs *A claim taken again*'s check, which a withdrawal does not run. A later review records `held_match` `null` for such a row, approved or withdrawn, so `a` is a create again and the entry's line is an ordinary line | `:756-780`, Q39 `:1757` | C155, C156 |
| The **`m` exception for an `applied` row reads row state at parse time**, which *Conventions* forbids | Exception removed. *Conventions* now says a mark's legality is decided by the file and its record alone (offer, `fx_offered`, `held_match`), and what a legal decision records is decided by `decide` against the row's state under the lock. R1's chosen-match bullet says its applied-row skip is `decide`'s rule, applied after the parse has accepted the `m` | `:143-148`, `:323-332`, `:356-357`, *Applied rows* item 1 `:734-745`, Q25 `:1690` | C144, C152 |
| On an **`unverified` rebound row, the pre-marked `m` saved unchanged** has two outcomes (R1 gives `chosen`, R4 keeps `rebound`) | Precedence pinned in three places: R1 (a pre-marked `m` changes neither `matched_entry` nor `match_source`, whatever the status), R4 pre-marking ("on either … stays `rebound`; R1's `chosen` is for a new `m`"), and R6's `m` cell | `:366-369`, `:826-831`, `:1018` | C157 |
| **C144's premise**: no rule said a later review lists a non-orphaned `applied` row | Now stated: `review-file` MUST NOT list an `applied` row unless its claim is orphaned (*Applied rows* `:719-731`, *Repairing* `:864-865`, Q37). C144 is rebuilt on a file that exists: C119's file retried after apply (exit 0 no-op); the same file with `m` moved (exit 5); and the next review does not list `4b7a10` | `:719-731`, `:864-865`, Q24 `:1682`, Q37 | C144 |
| C4 Verification (is docs-level evidence enough) | Not build work. It stays a sign-off judgement (see *Refuting the evidence*) | — | — |

### Sources behind the choices (pinned `67232fc`, `docs/design/proposals/draft/0005-beancount-ledger.md` unless named)

- §8.2: the no-op for "already applied (a retry after a run whose success the driver did
  not see)" is about the same file. The rebind keeps "the old value" in `human_correction`
  and names no second rebind. `67232fc:…0005….md:1326-1359` (worktree `:1445-1478`). This
  is the basis for Q24, Q37 and Q38.
- §10.3: a withdrawn approval "returns to `pending`", and a match recorded from an `m` is
  cleared. It says nothing about a claim a create released. Worktree `:1663-1673`. This
  is the basis for Q39.
- §18.1, *One decision per row*: an applied row changes only through undo, "except §8.2's
  orphan repair". `67232fc:…:3235-3242` (worktree `:3354-3362`). This is the basis for
  Q37: a review offers nothing else on an applied row.
- AGENTS.md *Hard rules*: "two pending rows can never select the same entry"
  (worktree `AGENTS.md:301`). This is the basis for Q39. The spec links the section
  anchor, not the line.
- No source says which rows `review-file` lists. I grepped 0005 for "lists"/"listed".
  The only hit near applied rows is undo's "is listed" (worktree `:2241`), which is about
  undo's report, not a review.

### Amendments to child-1 text (the brief asks for each to be listed)

All of iteration 1's amendments stand (table in `iteration-v1/build-notes.md`), with one
change: iteration 2's R1 "two lines" change is reverted to iteration 1's single pre-marked
line. This iteration's amendments to child-1 text:

| Patched | Base | Amendment | Required by |
|---|---|---|---|
| 143-148 | 138-140 | *Conventions*: a mark's legality comes from the file and its record alone. `decide` judges the outcome against the row's state | parse-time-state finding |
| 323-332 | ~318-320 (iteration 1's pre-mark sentence) | R1 `m`: one line, the pre-marked one named by `held_match`. An applied row's recorded `m` has no exception of its own | parse-time-state / T5 / C144 findings |
| 339-345 | 325-331 | the `no_chosen_match` / `fx_confirmation` abort bullets say "the pre-marked one" | same |
| 356-357 | 341-342 | the chosen-match bullet: the applied-row skip is `decide`'s rule, applied after the parse | parse-time-state finding |
| 366-369 | 345-347 | R1: a pre-marked `m` saved unchanged keeps `match_source` | unverified-rebound finding |
| 589-590 | ~566 | R3 `fx_offered` sentence: legal on a `true` line or the `held_match` pre-marked line | T5 finding |

R2, R5, R6-FX and every child-1 case row (C1–C115) are byte-identical to iteration 2.
Among the R4/R6 cases, only C144 is redefined. C151–C157 are new. The table runs
C1–C157, contiguous and unique, and every `C<n>` the text references is defined.

## Ruled out

- **Keeping v2's parser exception and amending *Conventions* to name it** (the reviewer's
  first option). That would still make one file's parse result depend on whether apply
  has run (C144 as v2 wrote it: exit 5 before apply, exit 0 after). It would also need a
  T5 tie-break against *Conventions* item 5, and a premise that no rule supplies. With the
  listing rule, every file that lists a non-orphaned `applied` row was written before the
  apply. Its record already allows the `m` that was recorded from it, so the exception
  serves no reachable file. Cost of the removal: the R1 `m` paragraph shrinks from 2
  bullets plus 2 lines of intro to 6 lines of prose, and the 2 abort bullets lose "those
  two". The removal adds no new mechanism.
- **Pre-marking `applied` rows instead.** This contradicts brief point 5 ("applied rows are
  deliberately not pre-marked").
- **Two repairs: restore only the last rebind** (overwrite `human_correction`, the literal
  §8.2 reading). The second rebind would then lose the `applied_entry`, and the withdrawal
  could reach only `pending`, which is the state v2's Q35 rules out.
- **Two repairs: keep the first `human_correction` for every rebound row, repaired or
  not.** That would be broader than the finding: a non-applied rebound orphan withdrawn
  after a second rebind restores an orphaned claim either way. It would also change C27's
  semantics, and the brief asks to leave existing cases alone where possible.
- **A withdrawn create takes its claim back if it is free** (re-check under the lock). The
  result would depend on the timing of other `propose` runs, and a withdrawal is not a
  decision that runs the *claim taken again* check. Leaving the row with no match is
  deterministic, and the user can still `m` the entry in the next review, with the check.
- **Repair discriminator `human_correction` holds `applied_entry` alone** (my first
  draft). After an undo, a stale `human_correction` on a later approved chosen match
  could falsely trigger the repair rule. Adding `match_source` `rebound`, plus the rule
  that a rebind replaces `human_correction` as a whole, closes this gap.

## Checks run

- `./engine/nox.sh -s docs typos` (`PDCA_WORKTREE` set) passed: 178 relative links, 0
  broken; 7 ADRs OK; typos clean.
- `./engine/nox.sh -s gate` passed all 8 sessions: gate, fmt, lint, types, test-3.14,
  licences, typos and docs. It ran after the last edit. The log is in the worktree root at
  `.git-gate-run.log`. That file is untracked, not in `patch.diff`, and left for the
  harness to reclaim.
- `python3 -I results/issue_198/check-0005-anchors.py docs/design/specs/review-file/v1.md
  docs/design/proposals/draft/0005-beancount-ledger.md`, run from the target root: 13
  fragments, 0 unresolved, exit 0.
- Criterion (8): `grep -nE "0005[^ ]*:[0-9]|\.md:[0-9]"` on the spec finds nothing.
- `git diff --check` is clean. Cases are C1–C157, contiguous and unique, and no case
  reference is undefined.
- Fixtures are synthetic only: `MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`, generic
  accounts, round amounts (C151's new entry is `-18,50 EUR` / `15,70 GBP @@ 18,50 EUR`),
  and made-up IDs.
- Commit hooks: the target's pre-commit has a machine-local-file guard and gitleaks, but
  no Markdown formatter. The patch is one Markdown file with no secrets. I made no
  commit, so the hooks themselves did not run.

## Refuting the evidence (the three questions)

- **(a) Genuine red?** Only for the placeholder check, and only case-insensitively
  (item 1). The base matches at `v1.md:639` and `:747`; the patched file has no match.
  Nothing executable binds the *content* of R4 or R6. C4-verify is UNVERIFIABLE for a
  docs patch, as the brief says.
- **(b) Production path?** No. There is no code yet: #32 (renderer) and #194 (parser) are
  unbuilt. Cases C1–C157 are the tests those slices must write.
- **(c) Fixture includes the fault?** This cannot be checked by running anything. By
  reading, each new or redefined case contains the failing element its finding named:
  - C144: the applied rebound row's own pre-apply file, retried after apply, under
    `no_chosen_match`.
  - C151/C152: an applied replay whose offer is `fx_confirmation`, with the recorded line
    `fx_offered: false`.
  - C153/C154: two repairs of the same applied orphan, then a withdrawal.
  - C155: a withdrawn create-over while another row (`r2`) claims the released entry.
  - C156: the next review of an approved create-over.
  - C157: an `unverified` rebound row's pre-mark saved unchanged.

So whether R4 and R6-`unverified` are settled implementably still rests on the reviewers
and your sign-off. On my own re-read I found and fixed one more defect this iteration
introduced: the first discriminator for a repair (`human_correction` holds an
`applied_entry`) could be triggered by a stale value. It now also requires `match_source`
`rebound`, and a rebind replaces `human_correction` as a whole (`:845-857`, `:801-803`).
