# issue 317: propose again with the typed account (round 4)

Line numbers refer to the worktree with the patch applied. `D` is
`src/autobook/pipeline/disposition.py`, `T` is `tests/test_propose_typed_over.py`.

## Read these first

1. **Base.** The patch is against the worktree base `d9491b5`: #318, #319, #320 **and #128**
   stacked on `main` `57a9443`, not plain `main`. #329 (the FX-leg gate) has to merge first.
2. **NEEDS-HUMAN at sign-off (INTEGRATION §4):** this changes when `match_existing` is taken.
   An entry that fits the line but does not move the typed account is queued, not matched.
3. **Please confirm these choices.** The brief does not settle them, or I read it differently.
   - `s` and `x` with nothing typed over keep the edit, whatever the review shows. Taken
     literally, the brief drops it where the row has not been proposed again yet. The round-2
     reviewer reported that as a defect. `a` is as the brief says: approving the shown old
     account ends the edit.
   - An entry that moves B still matches where B was closed after the entry. The booking
     exists, so nothing is created.
   - An entry that does not move the typed account never sets `match_held`, even where the
     gate would hold it. So `a` is accepted beside it, with the queue reason as the only
     warning. That is looser than #128. **New this round:** it also holds for a source account
     that is no longer configured, and the reason now says so there too.
4. **Still open for you, not changed: a second booking with no warning.** If an earlier line of
   the same amount takes the entry that *does* move the typed account, the row is a plain
   `create`, as any row would be. ch.5 states this.
5. **#323** adds the exception to 0005 §8.2. The PR body should name it.

## What this round changed

I started from round 3's `patch.diff`.

| Finding of round 3 | Cause | Fix | Test |
|---|---|---|---|
| "ambiguous match" over two entries that both move B and that earlier lines have; the transfer is not paired | The second search left out the claims of *every* match of this run | It leaves out only matches whose entry does not move the typed account (`D:767-782`) | `T:482` (4 cases), `T:500` (end to end, with the reservation) |
| Withdrawing a repair turned `kept_edit` into `saved` on an `applied` row | `withdraw_repair` was treated like `withdraw`, but it leaves the row `applied` | `src/autobook/pipeline/decide.py:434` | `T:1068`, `T:1079`, `T:1095` |
| Unconfigured source: no refusal beside an entry, and nothing said about it | The hold replaced the reason, and `match_held` is not set for a passed-over entry | The row is queued for the entry (`D:824-827`), and the reason keeps both parts (`D:590-593`) | `T:1138` (3 cases); `T:1160` guards that an entry that does move B still bars `a` |
| Searches grew with the square of the number of edits (the review's T3 FAIL) | Each edit that left an entry had all later lines searched again | `_batches` (`D:836-854`), used at `D:784` | `T:523` |

**The search was rebuilt, not patched again.** Rounds 2 and 3 judged a kept edit while the lines
before it could still change, then repaired the result. Now the lines are settled in order, and
each kept edit is searched by itself once the lines before it are final. Round 3's 31-line
`_given_up` is gone. `match_existing` is still the only search, and `correlator.py` is
unchanged. The brief says to call it "again without those rows until no match is dropped". This
gives the same outcome for its cases.

Smaller points from the same round:

- The adversary named six mutations that no test caught. Three concerned rebinds and are now
  caught. The other three were conditions with no visible effect, so I removed them.
- Between `decide` and the next `propose`, a row with a kept edit shows the old account without
  its `rule` comment. I kept that, because the brief wants no comment on such a row. The reason
  given in ch.5 was wrong and is corrected (`05-building-block-view.md:1844`).

## The whole patch

There is no schema change. `human_correction` holds the only new state.

- **`src/autobook/staging.py`**: `load_correction` (:584), `load_saved` (:593), `holds_typed`
  (:607); `corrected` (:1124) goes by `saved` for a row that has `kept_edit`; `classify_row`
  (:1395) writes `human_correction` without raising the revision; `pending_queue` (:1581).
- **`src/autobook/pipeline/decide.py`**: `_SAVES` (:108), `_edit_history` (:416), `_carried`
  (:425), `_counted` (:687).
- **`src/autobook/pipeline/disposition.py`**: `CLASSIFIER_VERSION` 3 to 4 (:143),
  `_NOT_THE_TYPED` (:157), `passed_over` (:360), `edits` (:378), `_disposed` (:590-605),
  `_edited` (:626), `_record_left` (:668), `_search` (:705), `_batches` (:836),
  `_not_the_typed` (:857).
- **`src/autobook/pipeline/review_file.py`** (:791): no rule comment and no pre-mark on a typed
  row.
- **Docs**: `docs/design/architecture/05-building-block-view.md` (:1541, *A kept edit* :1617,
  *Review file* :1844 and :1986, stale rules :2157, staging :2659),
  `09-build-order-and-roadmap.md:49`, `.oss-scanner/threat_model.md` (:59, :616, :630, :680,
  :751).

| Case in the brief | Test (`T:`) |
|---|---|
| 1, 2, 3 | 276 |
| 4 | 319 |
| 5 | 335, 347, 360 |
| 6 | 398, 416, 602 |
| 7 | 683, 711, 722, 739, 753, 767, 792, 842 |
| 8 | 857 |
| 9 | 913 |
| 10 | 983 |
| 11 | 1020, 1033, 1105 |

One text differs from the brief: #128 replaced "account has more than one currency" for a
destination, so M queues as "possible FX leg".

## Known limits (state in the PR)

- A second booking is possible where the user approves beside an entry of the same amount.
  Point 4 above is the case without a warning.
- An entry that moves the typed account and that the gate holds sets `match_held`, so `a` is
  refused until #299 lets the user confirm it. Until then: `s`, `x` or a ledger change.
- An edit on a matched row loses `rule_id`, so the rule's re-acceptance numbers miss it, and a
  further correction on that row is not counted against the rule.
- A proposed split cannot be turned back into one account. Where nothing was proposed, there is
  no old account to type back.
- While the source account itself is on hold, the reason does not name a typed account that has
  been closed. `decide` still refuses it.
- **A row without an edit can come out differently if the book has a kept edit elsewhere.** The
  one case I found: the gate refuses two lines of one amount, and a kept edit stands between
  them. The later line then says "ambiguous match" instead of being `match_held`, so `a` is not
  refused. That is the documented result where several entries fit. It hit 15 of 40,666 rows in
  13,855 random, deliberately crowded books, and no match changed. (I left out books where an
  edit takes an entry, since that entry is then gone for later lines.) Books without a kept
  edit are not affected.

## Ruled out

- **Only filtering the second search**, as the adversary suggested. It fixes the first finding
  in about 6 lines, but keeps `_given_up` (31 lines) and the repeated searches: 78 line
  searches for 12 edits of one amount, against 12 now. I took the filter and replaced the loop
  around it. Against round 3, `disposition.py` is +100/-95 lines.
- **Settling every line by itself.** It would shorten `_batches` (19 lines), but it changes rows
  in books without a kept edit, where the gate refuses two lines of one amount in one pass. The
  brief rules that out.
- **Searching kept edits first.** One line in `_batches`, but an edit would then take an entry
  that an earlier line fits, unlike any other row.
- **`match_held` on an unconfigured source.** Also about one line, but the typed account could
  then never be approved there, which was round 1's finding.
- **Naming a closed account under a hold.** `review_file.py:826` compares that reason exactly,
  so it would have to change too. On the base a hold replaces the engine's reason for every row.
- **From earlier rounds:** showing the edit over the classifier's columns (an old review would
  stay valid); a new column (schema change); dropping the edit when a rule changes (breaks the
  invariant).

## Refuting my own test

72 cases.

- **(a) Genuine red? Yes.** With `src/` reverted, **72 of 72 fail**, on 48 different lines of
  the module: 64 on assertions, and 8 because `human_correction` is NULL where the record
  should be. Against round 3's `src/`, 9 fail and cover all four rows of the table
  above. I also broke the code in 37 ways, one at a time. This module caught 36, and
  `tests/test_fx_gate.py` caught the other.
- **(b) Production path? Yes.** `cli.main` on a real configuration, ledger, rules file and store
  under `tmp_path`, with no mocks. `T:523` counts the calls to `match_existing` and passes each
  one on to the real function. Some things no command can do yet. Confirming a match and
  rebinding go through production `decide.record`; `shown` and the status `applied` are set
  with SQL. The brief names this way for the confirmed match and for `shown`.
- **(c) Fixture includes the fault? Yes.** Earlier lines really take both entries, and B's own
  statement is there. The source is really taken out of the configuration, beside an entry the
  gate holds. The repaired row is really `applied`, and is withdrawn and rebound twice. All data
  is synthetic.

**Beyond the module** (scratch scripts in the worktree's git-ignored `.nox/scratch`, not in the
patch), run on the final files:

- 40,000 random books without a kept edit: the search gives exactly what the base gives.
- 40,000 with kept edits: it agrees with a model I wrote from the brief. In another 40,000, where
  entries can occur twice, no entry is claimed twice, and no row is told "does not move the typed
  account" while an entry that does is free.
- 1,200 random sequences of 14 decisions and runs: record and count follow the brief.
- 1,500 lines with 300 kept edits: 0.41 s, against 0.23 s on the base.

## Verification

- `engine/nox.sh gate`, exit 0: fmt, lint, mypy, **4233 passed, 15 deselected**
  (`live_paperless`), licences, typos, docs. The licence session needed PyPI, which I allowed
  for that command.
- `engine/scripts/run-verify.sh`, exit 0: red without the fix, green with it. The instance is
  read-only here, so I pointed `PDCA_DEPS_STAMP` at a copy of the stamp inside the worktree.
- `engine/scripts/check-threat-model-touch.sh`, exit 0.
- `patch.diff` applied to a clean `d9491b5` gives the worktree's files exactly.
- Not run: the test-environment collection. Check runs it.
- Not read: round 3's `SUMMARY.md`. The permission check refused it, so I worked from the brief
  and the review files beside it.
- No external dependency was missing. Nothing was committed or pushed. The commit needs a DCO
  sign-off at publish.
