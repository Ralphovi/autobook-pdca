# issue 317: propose again with the typed account (round 2)

Line numbers refer to the worktree with the patch applied.

## Read these first

1. **Base.** The patch is against the worktree base `d9491b5`, the stacked integration of
   #318, #319, #320 **and #128** on `main` `57a9443`, not against plain `main`. The brief lists
   #128 as out of scope, but its gate is in the base, so a typed account goes through it.
2. **NEEDS-HUMAN at sign-off (INTEGRATION §4):** this changes when `match_existing` is taken.
   An entry that fits the line but does not move the typed account is queued, not matched.
3. **My decision, please confirm: case 6 goes before case 8.** B is typed; an entry that moves
   B is dated before B was closed; the line is dated after. The brief supports both results. I
   kept `match_existing`: the booking exists, nothing is created, and queueing the row would
   push the user to type another account and book it twice. Stated in ch.5 and tested.
4. **My decision, please confirm: a kept edit goes before the #128 hold.** An entry that does
   not move the typed account no longer sets `match_held`, even where the gate would hold it or
   it moves two currencies. This follows settled question 3 ("the user decides"), but it is
   looser than #128 for these rows: `a` can now create beside such an entry, with the queue
   reason as the only warning.
5. **#323** adds the exception to 0005 §8.2. The PR body should name it.

## What this round changed

Started from iteration 1's patch. All three findings are in `pipeline/disposition.py`.

- **An earlier line took the entry and X became `create` with no warning.** `_search` (:696) now
  searches a kept edit that is left with no entry once more, by itself, without this run's
  unconfirmed matches (:799). An entry that does not move the typed account queues the row;
  several give "ambiguous match". Once the other line's match is confirmed, the warning goes.
- **A kept edit could not be approved.** `passed_over` is now asked before `held_back` (:760,
  :809). This covers the reported case and both variants. The reason reads "destination
  currency unknown; the ledger already holds …".
- **Closed account.** Precedence as in point 3. In addition, `account-not-open` was hidden when
  a non-matching entry also fitted; both reasons are now shown (`_Gated.problem` :183, used at
  :602).

ch.5 (*A kept edit*, *FX-leg gate*), the threat model and the docstrings say the same.

## The rest of the patch (from round 1)

`human_correction` holds the only new state; there is no schema change.

- **`staging.py`**: `load_correction` (:584), `load_saved` (:593), `holds_typed` (:607);
  `corrected` (:1124) goes by `saved` for a row that has `kept_edit`; `classify_row` (:1395)
  writes `human_correction` without raising the revision; `pending_queue` (:1581) marks typed
  rows.
- **`pipeline/decide.py`**: `_SAVES` (:107), `_edit_history` (:415), `_carried` (:424),
  `_counted` (:685).
- **`pipeline/disposition.py`**: `_edited` (:624), `_record_left` (:659),
  `CLASSIFIER_VERSION` 3 to 4 (:142).
- **`pipeline/review_file.py`** (:792, :816): no rule comment and no pre-mark on a typed row.
- **Docs**: ch.5, ch.9, `.oss-scanner/threat_model.md`.

Differences from the brief's wording: the base has no "account has more than one currency" text
for a destination, because #128 replaced it, so M queues as "possible FX leg". On an
unconfigured source, a row that still proposes a taken-back edit is classified again.

## Known limits (state in the PR)

- A second booking is possible where the user approves beside an entry of the same amount.
- An entry that **does** move the typed account and that the gate holds (unknown currency, or
  a second currency) still sets `match_held`, so `a` is refused until #299 lets the user
  confirm it. Until then: `s`, `x` or a change to the ledger.
- An entry that moves the typed account goes to the first line that fits it, as for any row. A
  later line with that edit is then a `create` with no warning.
- An edit on a matched row loses `rule_id`, so the rule's re-acceptance numbers miss it, and a
  further correction on that row is not counted against the rule.
- A proposed split cannot be turned back into one account.
- Where nothing was proposed, there is no old account to type back.
- A rebind on a kept-edit row has no test of its own: nothing sets `orphaned` yet.

## Ruled out

- **Not asking `held_back` about the typed account's own leg only.** It fixes the reported case
  but leaves both variants refused, against settled question 3.
- **Giving a kept edit first pick of an entry that moves its account.** It would change the
  order `match_existing` works in (`correlator.py`, out of scope).
- **Warning about entries another line's match took, for every row.** Changes rows without a
  kept edit, which the brief says see no difference.
- From round 1: showing the edit over the classifier's columns (the rule would be charged with
  corrections it never got); a new column (schema change); dropping the edit when a rule
  changes (breaks the invariant).

## Refuting my own test

`tests/test_propose_typed_over.py`, 47 cases.

- **(a) Genuine red? Yes.** With `src/` reverted to the base: **47 failed**, in test bodies.
  Restored (checksums matched): **47 passed**. Round 1's one case that passed on the base now
  also asserts that B is proposed. With `src/` of iteration 1, 12 of the 15 new cases fail,
  so they bind this round's changes. The other three pass there and are guards: the other line
  dated after X, the booking made before the account was closed, and the held entry that moves
  the typed account.
- **(b) Production path? Yes.** The tests run `cli.main` on a real configuration, ledger, rules
  file and store under `tmp_path`, with no mocks. Confirming a match uses production
  `decide.record`, as the brief allows, since no review shows a match before #299. Where a case
  needs `shown`, it is added to the review with SQL, also as the brief says.
- **(c) Fixture includes the fault? Yes.** The other line is dated before X and takes the entry;
  the typed account or the entry's account really has an unknown currency; the entry really has
  two currencies; the account is closed in the ledger. All data is synthetic.

## Verification

- `engine/nox.sh gate`, exit 0: fmt, lint, mypy, **4208 passed, 15 deselected**
  (`live_paperless`), licences, typos, docs. Afterwards I added one assertion to the test
  module and re-ran only `fmt` and that module.
- I did not run `run-verify.sh` or the test-environment collection; Check runs them.
- Nothing was committed or pushed. The commit needs a DCO sign-off at publish.
