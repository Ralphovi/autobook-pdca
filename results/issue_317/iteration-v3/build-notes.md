# issue 317: propose again with the typed account (round 3)

Line numbers refer to the worktree with the patch applied.

## Read these first

1. **Base.** The patch is against the worktree base `d9491b5`: #318, #319, #320 **and #128**
   stacked on `main` `57a9443`, not plain `main`. #329 (the FX-leg gate) has to merge first.
2. **NEEDS-HUMAN at sign-off (INTEGRATION §4):** this changes when `match_existing` is taken.
   An entry that fits the line but does not move the typed account is queued, not matched.
3. **One departure from the brief's wording, please confirm.** The brief says `saved` is what
   the file gives the row, "typed over or shown unedited", for `s` and `x` too. Taken
   literally, `s` on a row that has not been re-proposed yet (the review still shows
   `Expenses:Food`) drops the edit to B. The round-2 reviewer reported that as a defect, and it
   breaks the invariant and open question 1. So `s` and `x` with nothing typed over keep the
   edit. `a` is as the brief says: approving the shown account does end the edit.
4. **Still open for you, not changed: a second booking with no warning.** If an earlier line of
   the same amount takes the entry that *does* move the typed account, the row becomes a plain
   `create`. The adversary raised this and it was deferred to you. ch.5 states it as built.
5. **Two choices from round 2, please confirm.**
   - An entry that moves B still matches where B was closed after the entry (case 6 before
     case 8): the booking exists and nothing is created.
   - An entry that does not move the typed account never sets `match_held`, even where the gate
     would hold it. That is looser than #128: `a` can create beside it, with only the queue
     reason as a warning.
6. **#323** adds the exception to 0005 §8.2. The PR body should name it.

## What this round changed

Started from round 2's `patch.diff`, and fixed its four findings.

| Finding | Fix | Test (`tests/test_propose_typed_over.py`) |
|---|---|---|
| `s` on an unedited row lost the edit, and typing it again counted twice | `pipeline/decide.py:438` | `:707`, `:730` |
| A closed part of a split was hidden behind the gate's reason | `pipeline/disposition.py:594`, `:647` | `:843`, `:864` |
| `x` on a kept edit had no test | none needed, the code was right | `:692`, `:707`, `:730` (each with `s` and `x`) |
| "does not move the typed account" shown although an entry that does was free | `pipeline/disposition.py:825` (`_given_up`), called at `:768` | `:531`, `:560` |

On the last one: the loop refused every bad match of a pass at once, so a row could be judged
while an earlier line still held an entry it then gave up. Now the refusal of a kept edit
stands only if no earlier line of that amount gives up an entry in the same pass, and the lines
after it are searched again. Each pass settles at least one row of each amount, so the loop
ends. Without a kept edit among the lines, it refuses exactly what the base does.

The same fault also hit a later line that the gate holds: it was marked `match_held`, which
refuses `a`, although two entries fitted it. `:560` covers that.

For a closed account, `currency-not-allowed` is left out where the gate already holds that
account, so the user is not told twice.

ch.5 (*A kept edit*, and `human_correction` under *Review file*) says the same.

## The rest of the patch (rounds 1 and 2)

`human_correction` holds the only new state; there is no schema change.

- **`staging.py`**: `load_correction` (:584), `load_saved` (:593), `holds_typed` (:607);
  `corrected` (:1124) goes by `saved` for a row that has `kept_edit`; `classify_row` (:1395)
  writes `human_correction` without raising the revision; `pending_queue` (:1581).
- **`pipeline/decide.py`**: `_SAVES` (:108), `_edit_history` (:416), `_carried` (:425),
  `_counted` (:688).
- **`pipeline/disposition.py`**: `passed_over` (:359), `_edited` (:625), `_record_left` (:667),
  `_search` (:704), `_not_the_typed` (:856), `CLASSIFIER_VERSION` 3 to 4 (:142).
- **`pipeline/review_file.py`** (:782-816): no rule comment and no pre-mark on a typed row.
- **Docs**: ch.5, ch.9, `.oss-scanner/threat_model.md`.

Differences from the brief's wording: #128 replaced the text "account has more than one
currency" for a destination, so M queues as "possible FX leg". On an unconfigured source, a row
that still proposes a taken-back edit is classified again.

## Known limits (state in the PR)

- A second booking is possible where the user approves beside an entry of the same amount.
- Point 4 above.
- An entry that moves the typed account and that the gate holds still sets `match_held`, so `a`
  is refused until #299 lets the user confirm it. Until then: `s`, `x` or a ledger change.
- An edit on a matched row loses `rule_id`, so the rule's re-acceptance numbers miss it, and a
  further correction on that row is not counted against the rule.
- A proposed split cannot be turned back into one account.
- Where nothing was proposed, there is no old account to type back.
- Withdrawing a rebind repair (`withdraw_repair`) turns `kept_edit` back into `saved` on an
  `applied` row, so a later rebind would lose the edit. The adversary called it minor, and the
  specification calls that state unreachable. A rebind on such a row has no test.

## Ruled out

- **Searching each refused row once more after the loop** (the security review's suggestion).
  It corrects the text, but a row could then be left with one entry that does move its account,
  and matching it there needs a second place that assigns claims, after later lines have
  taken theirs. Judging in order inside the loop removes the cause in one 30-line function.
- **Settling one refusal per pass for every row.** Simpler, but it changes results for books
  without a kept edit, which the brief says see no difference.
- From earlier rounds: showing the edit over the classifier's columns; a new column (schema
  change); dropping the edit when a rule changes (breaks the invariant); giving a kept edit
  first pick of an entry (changes `correlator.py`, out of scope).

## Refuting my own test

59 cases.

- **(a) Genuine red? Yes.** `run-verify.sh`: **59 of 59 failed** with `src/` reverted, in test
  bodies, and 59 passed with it. Against round 2's `src/`, 8 cases fail, covering the three
  code fixes. Undoing each fix of this round by itself in a scratch copy, and taking `x` out of
  `_SAVES`, turned at least one test red every time.
- **(b) Production path? Yes.** `cli.main` on a real configuration, ledger, rules file and store
  under `tmp_path`, no mocks. Confirming a match uses production `decide.record`, and `shown` is
  added with SQL, both as the brief allows, since no review does either before #299.
- **(c) Fixture includes the fault? Yes.** The earlier line really takes the entry and is
  refused (by its own edit, and by the gate); the account is really closed in the ledger beside
  a part of unknown currency; `s` and `x` go through `decide` before any new `propose`. All data
  is synthetic.

## Verification

- `engine/nox.sh gate`, exit 0: fmt, lint, mypy, **4220 passed, 15 deselected**
  (`live_paperless`), licences, typos, docs. It needed PyPI, which I allowed for that command.
- `engine/scripts/run-verify.sh`, exit 0. My first run stopped before any test (exit 77),
  because the instance is read-only here and the script locks a file beside its dependency
  stamp. I re-ran it with `PDCA_DEPS_STAMP` set to a copy of the stamp in my temp directory.
- Not run: the test-environment collection. Check runs it.
- Nothing was committed or pushed. The commit needs a DCO sign-off at publish.
