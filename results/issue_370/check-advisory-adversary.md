# Adversarial review: issue 370

**Outcome: I could not refute the fix.** One low-severity question for the human follows. No `[impl]` findings.

- NEEDS-HUMAN [human] — **The stored format of `proposals.fx_gate` changes without a schema version bump (low severity).** `src/autobook/staging.py:591` and `src/autobook/pipeline/disposition.py:831` now store entries marked `"not_open": true` in the list of held legs, and their `result` can be `null`. `PRAGMA user_version` stays at 7, so the guard that refuses a store of an unknown version (`src/autobook/staging.py:806-808`) does not stop an older Autobook from opening it. I ran the pre-fix `review-file` on stores written by the patched `propose`, each with a kept edit into a closed `Assets:Deposit`:
  - `open` names EUR: exit 2, "the staged row … cannot be shown; nothing was recorded". One such row blocks the whole review.
  - `open` names GBP: exit 0, but the marker is read as a held leg. The review shows `FX gate: Assets:Deposit EUR: FX leg` and offers `m`.

  This only matters after a downgrade, or when two checkouts share a store. Decide whether that is supported. If it is, the change needs a version bump or a separate column. The brief's *Scope* is the choice of gate result in `review-file`, so this format change is also an addition the human should knowingly accept.

- **Known gap, already documented and tested; not a new finding.** For a kept edit queued `account-not-open` before the upgrade, an account that closes, or changes currency while closed, before the next `propose` goes unnoticed. An unchanged `a` then exits 0 instead of 5 (`src/autobook/pipeline/review_file.py:1405-1406`, pinned at `tests/test_review_candidates.py:2553-2555`). Cases 3 and 4 of the brief are therefore not met for such rows. Nothing is approved, and the next `propose` ends the state. The old store does not hold the information needed to tell these rows apart, and the round 3 rationale asked for the unchanged review to be kept.

## What I tried

- **Red to green: reproduced** in a fresh environment built in my scratch directory. With the fix, 724 tests pass (the three bundle files plus `test_fx_gate.py` and `test_review_file.py`). With the pre-fix `src`, 38 fail, the same number as `gate-logs/C4-verify.log`. The tests call the real `cli.main` for `propose`, `review-file` and `decide`, not a copy.
- **Case 6 (no change, same review): no difference found.** I ran about 3,700 random set-ups: rules, splits, kept edits and kept splits; accounts open, closed, not yet open or missing; EUR, GBP or no currency; one or two configured currencies; the source configured or not; 0 to 2 entries. Wherever a review lists the row, the pre-fix and patched `review-file` gave the same text (apart from the review ID line), baselines and gate results on the same store. That held both with the new markers and with them removed, as on a store from before the upgrade.
- **Changed chart or configuration, then an unchanged `a`.** I looked for a row left pending (exit 0) although one of its accounts had changed. The 23 hits were all kept edits with an account not open both before and after. I compared the accounts' states in all of them and traced three in full; in those the gate's result for each account was the same before and after, which is the documented exception (`src/autobook/pipeline/review_file.py:1361`).
- **Case 8 variants:** the destination also closed, two rows waiting for one entry, the entry deleted, an FX leg instead of an unknown currency, and the source's `open` losing its currency. Every comment matched what `decide` did. Where I ran `propose` again, it matched the entry as the comment promises; with two rows, one of them took it.
- **Weak tests: none found.** I made 14 single-condition mutations in `_held_now`, `_with_entries`, `_may_be`, `_edited` and the revision rule. The tests caught all 14, including the conditions that round 2 reported as untested.

Not re-run: `nox -s gate` (format, lint, types, docs). I relied on `gate-logs/C4-ci.log` for it.

<!-- pdca:leaf-complete -->
