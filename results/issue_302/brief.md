# Brief — issue 302 / spec-recovery (attempt 5: to be split)

> Plan artifact. The sign-off of attempt 4 (Eduard, 2026-12-24) sent this back to Plan: "The
> slice is too big … Split it at Plan. … Reuse the current draft (patch.diff); do not start
> over." The split is drafted in `split-proposal.md` beside this file. **This brief is the
> parent's record of the whole. Do builds the two children, not this one**, unless the human
> decides against the split. `0005` means
> `docs/design/proposals/draft/0005-beancount-ledger.md`; line numbers are on `origin/main`
> at `57a9443`. The *draft* is the new file `docs/design/specs/recovery/v1.md` in
> `results/issue_302/iteration-v4/patch.diff`.

- **Slug:** spec-recovery
- **Defect:** There is no specification of what survives an interrupted batch and how it is resolved. 0005 §10.4 (`0005:2409-2416`) lists what "the recovery specification must settle", and the review-file specification waits for three of the answers (its open questions 35, 36 and 52). Without them the writer (#38) would have to invent rules for which rows a crash or an edit may release.
- **Success criterion:** `docs/design/specs/recovery/v1.md` exists, `status: draft`, with the draft's R1 to R8 and these corrections, and the specs index lists it:
  1. **Holds (R4, R6).** A row's own entry that resolves uniquely never lets another row's lost entry hold that row (`0005:3734-3738`). A test has the two rows in different source accounts and batches.
  2. **Width of a lost match (open question 6)** and **3. matched rows in an undo (open question 10)** say what the human decided (*Open questions*).
  4. **Durability (R8).** Before `resolve` commits, every ledger file its decision depends on is durable, not only the owned file. A test shows it for RS13's edit of `hand.bean`.
  5. **Versions (R8).** `resolve` names every version it records, and says when one holds a save the ledger does not contain, with `--dry-run` and for an undo too. RS24 asserts it.
  6. **Rows left out (R7.1).** Recovery follows `apply-in` R7 and R12 for each kind: a row queued for "the entry has an identical copy" keeps its status, match, claim and revision, and `match_changed` is named. Tests cover both.
  7. **An undo (R7.1, R8.2)** clears `applied_hash` with `applied_entry`; T12a-undo checks it.
  8. **M09, M11, M13 and M15** each have a test of the fallback the table requires.
  9. The rule for showing text from the ledger (R8, *Text that is shown*) binds recovery's messages too.
  10. `nox -s gate` passes on a tree in which both files are in the Git index.
- **Falsifiability:** Red on the base: `test -e docs/design/specs/recovery/v1.md` fails. Each of 1 to 9 is refuted by reading the draft, which lacks it. C4-verify reports UNVERIFIABLE (exit 77) into §6, because the patch changes `docs/` only. **C4-ci will be red for a reason that is not in the patch:** the gate's tree does not index new files, so the index's link to the new document looks broken (pdca-harness#1119). At the last sign-off the full gate passed with the file indexed.
- **Invariant to restore:** No crash, edit or lost identity lets Autobook write a second booking for a line or release a hold by itself. Source: `0005` §8.2 (`:1482-1486`) and §10.4.
- **Repo + branch target:** Ralphovi/autobook @ main
- **Depends on:** 301
- **Conflicts with:** 197, 303
- **Ordering note:** #300 and #301 are merged. #197 edits the specs index too and must not freeze the review-file specification before this one has answered its open questions 35, 36 and 52. #303 proposes to take `x` off `unverified` rows; the draft's R4 item 2, R8.4 and test CS11 describe that `x`. Whichever comes second follows the other.
- **Surfaces:** data
- **Difficulty:** high
- **Scope:** Recovery, `autobook resolve` and what they read, for v1 cash rows and S1 trade creates. / out of scope: S2 trade groups; the fields of `apply-in` and how apply queues a row (#301); code (#38, #39); any edit to 0005, to `apply-in` or to the review-file specification. What an answer changes there goes into `build-notes.md` as a follow-up to file.
- **Repro instruction:** n/a (new document)
- **External dependencies:** `nox` `typos`
- **Test file:** none (docs only; the checks are the criteria and `nox -s gate`)
- **Citations expected:** the 0005 passage for each changed rule, and `docs/design/specs/apply-in/v1.md` R4, R6 (W23), R7 (`:1047`) and R12 (`:1217`).
- **Prior-art check (triage cycles):** Four attempts are archived in `iteration-v1/` to `iteration-v4/`. No open pull request, and nothing in `src/` writes a journal.
- **Disposition hint:** new-feature

## Open questions

Both are the human's. The answers written here are the suggestions of the last sign-off's assistant.

1. **NEEDS-HUMAN: how widely does a lost match hold (open question 6)?** The draft lets it hold every match that could be the lost entry. `apply-in` W23 holds less: only the same fingerprint or the same amount. Suggested: keep the wide hold, because an edit that changed the amount would otherwise escape it. FP2, FP3 and R6's *Observable* are then marked "pending W23", and widening W23 becomes an issue.
2. **NEEDS-HUMAN: which matched rows follow an undo (open question 10)?** Suggested: only where a created row of the batch was undone, or the batch had none. So an undo that never reached the ledger releases no match (RS30 changes), and an undo does not end the hold of an unresolved match.

## STOP discipline

Draft only until Check sign-off. Pushing to a feature/draft branch and opening a
draft PR MAY happen during the cycle (useful for CI feedback). The PR MUST NOT be
marked ready before sign-off accepts.
