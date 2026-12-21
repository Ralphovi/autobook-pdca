# Build notes: #199, review-file spec, decisions over time (iteration 2)

One file changed: `docs/design/specs/review-file/v1.md`. No code. No test file, because
the brief says this is a docs-only patch. No `specs/README.md` edit: the status stays
`draft`. The base is the folded worktree at `2fc4ad5`. Nothing was pushed and no PR was
opened.

This iteration starts from iteration 1's patch (`iteration-v1/patch.diff`), which is
re-applied unchanged. It then adds targeted changes for the six spec findings the
carry-forward lists. The rejected parts are not re-submitted as they were: each finding
below now has a rule and a case. Line numbers are in the patched `v1.md`.

## For sign-off: read these first

1. **Criterion (P)'s grep is still not red on the base as the brief writes it.** #198
   landed the placeholder capitalised ("Specified in the next revision (#199).", base
   `v1.md:639`, `:747`). So the brief's case-sensitive grep matches nothing on the base and
   nothing after the patch. With `-i` it matches those two lines on the base and nothing
   after. The brief's fallback applies, and the wording-independent reviewer check is the
   binding one. `grep -ni "next revision\|later revision"` on the patched file finds nothing.
2. **Four new v1 decisions come from the carry-forward, not from points 5–8.** Each is
   recorded as an open question so you can confirm or reverse it:
   - **Q35.** Withdrawing an applied row's repair returns the row to `applied`, not to
     `pending`.
   - **Q36.** An account typed over on an `unverified` row aborts.
   - **Q25, extended.** An applied row's recorded decision is a no-op and is checked first,
     even when the row's claim is orphaned.
   - **Q30, changed.** Under a pre-marked row, a `-` never ends an "unrelated" judgement.
3. From iteration 1 and still open: the `held_match` member (#198 handed it to this issue,
   base `v1.md:357-360`, `:1300-1311`), and Q29, Q32 and Q34. iteration-v1's
   build-notes give the reasoning.
4. The brief says: "The human confirms at sign-off that 5–8, as narrowed, are the decisions
   they made."

## Carry-forward findings → what changed

| Finding | Resolution | Where (patched `v1.md`) | Case |
|---|---|---|---|
| C5: applied rebound under `no_chosen_match`, hand-written `m` refused by R1 though §8.2 makes it a no-op | R1 now names **two** lines that take `m` whatever the offer: the pre-marked line, and an `applied` row's recorded `matched_entry` line, which records nothing | `:318-326`, `:579-580` (R3 `fx_offered` sentence), Q24 `:1628` | C144 |
| Applied match with edited entry, re-decided from the original file: R1 chosen-match abort vs *Applied rows* no-op | *Applied rows* becomes an ordered list. Item 1, the recorded decision as a no-op, comes first, also when the claim is orphaned. Nothing is recorded, so nothing is checked (R1 bullet `:345-350`). Item 2 is the repair, only under offer `orphan` with the claim orphaned now. An applied row that is not orphaned now and whose record says `orphan` (C32) falls under item 1 | `:709-735`, `:345-350`, Q25 `:1634` | C144, C145 (C32 unchanged) |
| Withdrawing an applied-orphan repair makes `applied` → `pending` | Withdrawal undoes the repair alone: the row returns to `applied` with its pre-repair `applied_entry`, `matched_entry` and `match_source`, and the claim is orphaned again. The repair's rebind keeps `applied_entry` in `human_correction`. `x` in such a file still rejects the row | `:742-744`, `:755-757`, `:767-775`, `:806-811`, `:817-826`; C133 text updated | C147, C148 |
| `held_match` mixes two meanings | Only a `held_match` with `match_source` `search` names a proposed automatic match: R1 trade-match paragraph, R3 table, R4 *The proposed automatic match*. A row whose `held_match` is `chosen`/`rebound`/`null` has no proposed-match line, so `a` creates and `u` is R5's judgement | `:361-376`, `:554`, `:698-707`, Q28 | C122 (unchanged, now consistent), C146 |
| `a` (or an account edit) on an `unverified` create: R3 says queue, R6 says reapprove | R6 *An account typed over*: the parser aborts on any typed-over account on an `unverified` row, whatever its row line. R3's rule does not apply to it. §10.4 leaves "which destination then governs" to the recovery spec. The R6 `a` cell now says "with the destination the review showed" | `:970`, `:982-991`, Q36 `:1681` | C150 |
| Pre-marked row hides judgements; a later `u` drops unseen coverage | Under a pre-marked row a `-` ends no coverage, and a `u` only adds to the judgement. A record is written only where at least one `u` is marked | `:910-918`, `:924-925`, `:929-930`, Q30 `:1659` | C127 (unchanged), C149 |
| C4 Verification (docs-level evidence) | Not build work. It stays a sign-off judgement (see *Refuting the evidence*) | — | — |

### Sources behind the choices (pinned `67232fc`, `docs/design/proposals/draft/0005-beancount-ledger.md` unless named)

- §8.2, "if it is already applied … it is a no-op and the rest of the file is processed":
  `67232fc:…0005….md:1355-1359` (worktree `:1473-1478`). This is the basis for C144/C145 and
  for putting item 1 first.
- §8.2, the repair clears `applied_entry` and the row is `approved`. Chosen-match conditions
  are checked "at `decide`": `:1326-1352` (worktree `:1445-1472`). v1 checks them only where
  `decide` records something.
- §18.1, *One decision per row*: an applied row changes only through undo, "except §8.2's
  orphan repair": `:3235-3242`. This is the basis for Q35 (withdrawal undoes the repair, not
  the application).
- §10.3, a withdrawn approval returns to `pending`, and a rebind's withdrawal restores the
  orphan: worktree `:1663-1673`. The source does not name a repair. Q35 records this as v1's
  reading.
- §10.4, "how a staging-only reapproval of an `unverified` row replaces its evidence and
  which destination then governs" is left to the recovery spec: worktree `:2252-2253`. This
  is the basis for Q36 and the abort.
- §18.1, a re-proposed `unverified` row needs "a fresh, staging-only reapproval": worktree
  `:3093-3098`.

### Amendments to child-1 text (the brief asks for each to be listed)

All of iteration 1's amendments stand (table in `iteration-v1/build-notes.md`). This
iteration adds:

| Patched | Base | Amendment | Required by |
|---|---|---|---|
| 318-326 | 237-ish R1 `m` paragraph (iteration 1 already amended it) | two lines take `m` whatever the offer; the second is an applied row's recorded line | C5 finding |
| 333-340 | 325-331 | the `no_chosen_match` / `fx_confirmation` abort bullets refer to "those two" lines | C5 finding |
| 345-350 | 341-342 | the chosen-match abort bullet does not check an applied row's recorded `m` | applied-edited finding |
| 361-376 | 352-360 | the automatic trade match paragraph applies only where `held_match` holds `search` | `held_match` finding |
| 554, 579-580 | 525-581 | R3: `held_match` row clarified; `fx_offered` sentence names both lines | `held_match` / C5 findings |
| 910-918, 924-925, 929-930 | 703-ish R5 *Keeping and replacing it* | pre-marked row: `-` ends no coverage, `u` adds | judgement finding |

R2, R6-FX and the existing cases C1–C132 and C134–C143 are unchanged by this iteration.
One exception: C133's outcome now says which values go to `human_correction`. The case
table runs C1–C150, contiguous, with no duplicates and no references to undefined cases.

## Ruled out

- **Pre-marking applied rows to fix C5.** This would delete the brief's explicit exclusion
  (point 5: "applied rows are deliberately not pre-marked"). The R1 exception is about 6
  lines and keeps the exclusion.
- **An abort for an applied row whose `m` fails the chosen-match check (the other reading
  of the applied-edited finding).** It would refuse a retried `apply --from` as a whole
  because one matched entry was edited since. The rubric's *Failure granularity* says a
  per-row problem must not halt the batch. The no-op records nothing, keeps the orphan and
  the pause, and the repair path (C133) stays available.
- **Withdrawal of a repair → `pending` (adversary option 3).** This breaks "an applied row's
  decision changes only through undo or the repair" (§18.1). A `pending` row is also
  re-proposed, which reopens a booked line.
- **A repair withdrawable only by `x` (adversary option 2).** This would need a second
  exception to implicit withdrawal (about 4 lines), plus a rule that a removed pre-marked
  `m` on that row records nothing, like `unverified`. The restore-to-`applied` rule is
  about the same size (one bullet, plus `applied_entry` kept in `human_correction`), and it
  keeps the general principle that withdrawal returns the row to where the withdrawn
  decision found it.
- **Keeping the edit queued on an `unverified` row (R3's rule), or recording `a` with the
  typed-over destination.** The first changes an `unverified` row, which only `resolve` and
  a group `x` may do. The second decides "which destination governs", which §10.4 reserves
  for the recovery spec. Recording nothing for the row while keeping the rest of the file
  was also ruled out, because it silently drops a user edit. Aborting matches the strict
  parser idiom (§12: a trade line's clearing destination edit also aborts).
- **Limiting the `unverified` edit abort to `a` only.** With `?` or `s` the edit would be
  lost silently. With `x` it has no effect. One rule for every mark is simpler to test.

## Checks run

- `nox -s docs` and `nox -s typos` through `engine/nox.sh` (`PDCA_WORKTREE` set): success,
  178 relative links, 0 broken, 7 ADRs OK, typos clean. Re-run after the last edit.
- `nox -s gate` through `engine/nox.sh`: success. All eight sessions passed (fmt, lint,
  types, test-3.14, licences, typos, docs, gate), with 2141 passed, 1 skipped and 15
  deselected. The gate started before the last two edits to the *Applied rows* item 1
  wording, so `docs` and `typos` were re-run after them and passed.
- `check-0005-anchors.py` from #198: 13 fragments, 0 unresolved.
- No line-number citation of 0005 in the spec (`grep -nE "0005[^ ]*:[0-9]|\.md:[0-9]"`
  finds nothing). `git diff --check` is clean.
- Cases C1–C150 are contiguous and unique, with no reference to an undefined case. No link
  label is undefined or unused.
- Fixtures: only synthetic names (`MUSTERMARKT`, `ZETA MARKT`, `KAUF MUSTER ETF`), generic
  accounts and made-up IDs.
- Commit hooks: the target's pre-commit has a machine-local-file guard and gitleaks. It has
  no Markdown formatter. The patch touches one Markdown file that holds no secrets. I made
  no commit, so the hooks themselves did not run.
- Housekeeping: I wrote the gate log to `.git-gate-run.log` in the worktree root. It is
  untracked, not in `patch.diff`, and is left for the harness to reclaim.

## Refuting the evidence (the three questions)

- **(a) Genuine red?** Only for the placeholder check, and only case-insensitively (item
  1): the base matches at `v1.md:639` and `:747`, and the patched file has no match.
  Nothing executable binds the *content* of R4 or R6. C4-verify is UNVERIFIABLE for a docs
  patch, as the brief says.
- **(b) Production path?** No. There is no code yet: #32 (renderer) and #194 (parser) are
  unbuilt. Cases C1–C150 are the tests those slices must write.
- **(c) Fixture includes the fault?** This does not apply to execution. By reading, each
  new case contains the failing element its finding named:
  - C144: an applied rebound row under `no_chosen_match`, not pre-marked.
  - C145: an applied match whose entry was edited, re-read from its original file.
  - C147: a repaired row withdrawn.
  - C146: a pre-marked line that is also settlement evidence, with `u` + `x`.
  - C149: a judgement hidden under a pre-marked row, with a partial `u`.
  - C150: an `unverified` create with the account typed over to an own account and to a
    non-own one.

So whether R4 and R6-`unverified` are settled implementably still rests on the reviewers
and your sign-off. On my own re-read I found and fixed one more conflict this iteration
introduced. Item 1 of *Applied rows* first said "whatever offer, `orphan` included", which
would have made `a` legal under `orphan`. It is now limited to the `m`, and an `a` still
aborts where the offer bars it (`v1.md:716-727`).
