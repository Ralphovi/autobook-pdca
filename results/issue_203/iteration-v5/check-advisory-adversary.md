# Adversarial review — issue_203 (review-file v1 R4 decide table)

Scope: `patch.diff` (docs only, `docs/design/specs/review-file/v1.md`), judged against the brief and 0005 at `$PDCA_TARGET`. Line numbers are for the patched tree.

## Attacks on the evidence (could not refute)

- `docs/design/specs/review-file/v1.md:734` — **Red→green, checked independently.** C4-verify returned exit 77, which is expected for a docs-only patch (`gate-logs/C4-verify.log:10`). I could not run the harness's three checker scripts. Instead I wrote my own stdlib parser, and it gives the same results:
  - **On `main`** (`git show HEAD:…/v1.md`): 0 decide tables, and `grep -c "#199\|i199"` prints 8. That is red.
  - **On the patched tree:** exactly 1 table, and every one of the 3,360 cells is covered exactly once (no overlaps). All 11 backticked `pin:` spans in `brief.md` hold. The interim rule holds both ways: every cell with Status `unverified`/`applied` or Match `repaired` has an Outcome containing "interim", and no other cell does. The `#199` count is 0. All 13 `[sNN]` anchors resolve to 0005 headings, including the new `#93-version-gate` and `#104-idempotency`. No link reference is left undefined or unused. That is green.
  - **Caveat:** this is a second implementation, not the harness's own scripts. So it supports the brief's (T), (I), (K), (P) and (8), but it does not replace the human's re-run from the harness root, which the brief already requires.
  - `nox -s gate` is green, including `docs` (`gate-logs/C4-ci.log`, last lines).
- **The fixes asked for at iteration 4 hold:**
  - **C142 contradiction:** row `v1.md:741` now has the "Where L1 queues the row … `pending`, with no approval" clause that C142's second variant expects (`v1.md:1441`).
  - **G2 on a rebind the row already holds:** G2 now checks a held rebind seen again like a new one (`v1.md:807-816`, row `v1.md:750`, C136).
  - **C13:** it now uses a review that is current for the row, F6 (`v1.md:1328`). The old F1 is refused with exit 3, which matches 0005 `:2229` (resolve increments the revision).
  - **C14:** it now includes the retry of the same create (`v1.md:1329`).
- **Two-save bypass of C138:** I tried to show that `x` followed by `a` or `s` on a rebound row escapes the C138 refusal (rows `v1.md:742`, `:760`). I could not make it hold up as a defect. 0005 §8.2 `:1480` releases the claim on `x`, and the §10.3 withdrawal (`:1664-1673`) applies only to `approved` rows. So a `rejected` rebound row has no orphan left to restore, and recording the create or the skip is consistent.
- **G3 over-refusing:** G3 can exit 5 on a create that a newer review really did show. Example: the row is re-reviewed while it holds no match, and then an older file confirms the search match again (C143) before the newer file is saved. That fails safe (exit 5, nothing recorded) and cannot cause a wrong booking, so I am not raising it.

## Findings

- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:741-742` and Open question 27 (`v1.md:1596-1603`): **"left out" is recorded as a state change.** 0005 §7 says a changed gate result "leaves the row out, reported, until a new review shows it" (`0005-beancount-ledger.md:1155-1157`, `:1194-1196`). §18.1 says a trade row whose untouched clearing account has closed is just "queued" (`:3103-3107`). In both cases the patch's table records the row's create anyway, only as `pending`: the `matched_entry` is cleared and its claim released.
  - **Concrete case:** a C6/C7-style trade row with an automatic match P is saved with `a` plus `u` on P's line, and its fixed clearing account has closed since the review. 0005 says only that this row is queued. The patch also releases P's claim and leaves a create the user never got accepted as the row's recorded state. Until the next review, P is unclaimed for that source account.
  - **Why it needs a human:** the brief says that where 0005 is silent, the spec should say so in an Open question instead of choosing. Here the spec chooses and lists the choice as "to confirm". The other reading, record nothing for a left-out or queued row, is just as possible and is closer to "left out".
- NEEDS-HUMAN [human] — `docs/design/specs/review-file/v1.md:1653-1661` together with rows `v1.md:747` and `:751`: **the outcome of one user sequence is undetermined.** The `match_source` a withdrawn rebind leaves is open. The table is a partition for every state, but the outcome of this sequence depends on a staging value no document fixes:
  - **Sequence:** after C135, the user reverts the edit of Q. F1 is saved with `?` on `c9e2d5`, which withdraws the rebind and restores Q (C139). Then F1 is saved with `m` on `c9e2d5.m2c8f4a6e1b97` (Q).
  - **If the writer leaves `rebound`:** the row is `pending`/`rebound`/Orphaned `no`/`match`/Same `no`, so it exits 5 (`v1.md:751`).
  - **If it writes `chosen` or `search`:** the chosen match is recorded (`v1.md:747`).
  - **Status:** the Open question discloses this, and it follows from human decision 3 (`human_correction` is not widened). It is not a build defect. It does mean the invariant "every (row state, decoded decision) pair has exactly one outcome" holds per cell but not across this sequence until 0005 or #129 settles it. The human should confirm that leaving it open is acceptable before #32/#194 build against R4.

I found no implementation-level (`[impl]`) defect. I tried to refute the partition, the pins, the interim ownership, the #199/#204/#205 bookkeeping, the anchors, the iteration-4 fixes, the C138 bypass and the scope of G2 and G3, and could not.

<!-- pdca:leaf-complete -->
