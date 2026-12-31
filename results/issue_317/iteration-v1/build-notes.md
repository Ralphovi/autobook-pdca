# issue 317: propose again with the typed account

Line numbers refer to the worktree with the patch applied.

## Read these first

1. **Base.** The patch is against the worktree base `d9491b5`, the stacked integration of #318,
   #319, #320 **and #128** on `main` `57a9443`. It is not against plain `main`. The brief lists
   #128 as out of scope, but its gate is in the base, so the typed account goes through it.
2. **NEEDS-HUMAN at sign-off (INTEGRATION §4):** this changes when `match_existing` is taken.
   An entry that fits the line but does not move the typed account is now queued, not matched.
3. **#323** adds the exception to 0005 §8.2. The PR body should name it. This patch does not
   edit 0005.
4. **A typed account of unknown currency behaves differently from #128's commit message.**
   `6506dce` says "Typed over, it stays pending until the `open` names the currency". Now the
   next `propose` proposes that account, the review shows "destination currency unknown", and
   `a` approves it unchanged. That follows 0005 §7 (`0005-beancount-ledger.md:1229-1241`: a
   new review that shows the warning can approve). `decide`'s notice
   (`pipeline/decide.py:669-673`) still only advises naming the currency on the `open`. That is
   still valid advice, but no longer the only way. I left the notice alone.

## What changed

The record on the row (`human_correction`) is the only new state. There is no schema change.

- **`staging.py`**: `load_correction` (:584), `load_saved` (:593), `holds_typed` (:607).
  `classify_row` now writes `human_correction`, outside the revision expression.
  `pending_queue` (:1581) marks typed rows (:1596). `Store.corrected` goes by the `saved`
  member for a row with `kept_edit` (:1143); other rows are as before.
- **`pipeline/decide.py`**: `_edit_history` (:415) and `_carried` (:424) carry `proposed` over,
  never from the columns, and keep `kept_edit` while the row is not a pending kept edit.
  `_SAVES` (:107) is the set of outcomes that save a destination. `_counted` (:685) counts only
  typed-over proposals whose `saved` differs from `proposed` and from the one held before.
- **`pipeline/disposition.py`**: `_edited` (:607) puts the kept edit in place of the
  classifier's result (only trade rules are asked first). `passed_over` (:353) and `_search`
  (:679) refuse an entry that does not move every typed account, match again without it, and
  queue the row with a fixed reason (:153). `_record_left` (:642) drops an ended edit.
  `CLASSIFIER_VERSION` 3 to 4 (:139).
- **`pipeline/review_file.py`** (:780-816): no `method` or `rule_id` on a typed row, so no rule
  comment and no pre-mark.
- **Docs**: ch.5 (Disposition, Review file, `human_correction`, `corrected_rows`, R3, stale-rule
  counting, Staging store), ch.9 status, `.oss-scanner/threat_model.md`, docstrings.

## Choices worth checking

- **A kept edit is `deciding=False` for the FX gate**, so it is queued and never
  `out_of_scope`. The base has no "more than one currency" destination text, because #128
  replaced it. An EUR+GBP account typed over a GBP line therefore queues as "possible FX leg".
  For the same reason an asset or liability account whose `open` disallows the currency gets
  "possible FX leg", not `currency-not-allowed` (gate precedence, as in the base).
- **An entry the gate already holds back** (`held_back`) keeps the base behaviour before the
  new `passed_over` rule applies.
- **The window between `decide` and the next `propose`.** A row whose approval was withdrawn
  would have shown the typed account under the rule's comment. I found this in self-review and
  added `holds_typed` for it.
- **One addition beyond the brief:** on an unconfigured source, a row still proposing a
  taken-back edit is reclassified (`disposition.py:334`).
- **`_record_left` leaves a record with no `proposed`, `saved` or `kept_edit` byte-identical.**
  An existing test stores `{}` and expects it untouched.

## Known limits (state in the PR)

- A second booking is still possible.
- An edit on a matched row loses `rule_id`, so the rule's re-acceptance numbers miss that case.
- A proposed split cannot be turned back into one account.
- Where nothing was proposed, there is no old account to type back.
- Records written before this change keep whatever `rule_id` a later `propose` had written.
- Rebind on a kept-edit row is not tested on its own. It takes the same branch as confirm
  (`decide.py:443-444`), and I found no way to reach it, as nothing sets `orphaned`.

## Ruled out

- **Showing the edit over the classifier's columns:** the columns would still name the rule, and
  `decide` would charge it with a correction it never made.
- **A new column:** a schema change, which the brief puts out of scope.
- **Keeping the proposal columns on matched rows:** out of scope. `kept_edit` in the existing
  record is enough.
- **Taking a single fitting entry whatever it moves:** rejected by the human in the brief. It
  would replace the typed account without the user.
- **Reclassifying when the rule changes:** breaks the invariant.

## Refuting my own test

`tests/test_propose_typed_over.py`, 32 cases, covering brief cases 1 to 11.

**(a) Genuine red? Yes.** I reverted all of `src/` with `git apply -R` and ran the module:
**31 failed, 1 passed**. The pass is `...stays_whatever_the_rules_say[nothing changed]`, a
stability guard that the base also satisfies, so it does not bind the fix. The failures are
behavioural. Most are wrong values, such as `Expenses:Food` proposed where `Assets:Savings` was
typed. The `TypeError`s come from the base keeping no record on the row. After restoring the
source (checksums matched): **32 passed**.

**(b) Production path? Yes.** The commands run through `cli.main` over a `config.toml`, ledger,
rules file and store in `tmp_path`. Match confirmation uses the production `decide.record`, and
counts are read with `Store.rule_corrected` and `decide.corrected_rows`. There are no mocks and
no copy of the logic. Some cases also read the store to check columns.

**(c) Fixture includes the fault? Yes.** The fixtures hold the failing element itself: a review
really typed over while `decide` cannot approve (the currency is removed from the source's
`open`), real ledger entries that move or miss the typed account, a closed account, a
two-currency account, a retargeted and a removed rule, and a matching trade rule. All data is
synthetic.

## Verification

- Full gate (`engine/nox.sh gate`) on the final code, exit 0: fmt, lint, mypy strict,
  **4193 passed, 15 deselected** (`live_paperless`), licences, typos, docs.
- The repo's pre-commit hooks are secret guards only. I did not run them, as nothing was staged
  or committed. Format and lint come from the gate's sessions.
- Nothing was pushed and no PR was opened. The commit still needs DCO sign-off at publish.
- No external dependency beyond the brief's `nox` and `pytest` was needed.
