# Issue 317: propose again with the typed account (first build of the second plan)

The slice is built, and all 13 cases of the brief are tested. The full gate passes on the final code
(4,396 tests), and all 235 cases of the new test file fail without the patch. I could not complete
`run-verify.sh` myself (see *Verification*); the driver runs it at Check.

`D` is `src/autobook/pipeline/disposition.py`, `T` is `tests/test_propose_typed_over.py`.
`decide.py`, `review_file.py` and `rule_staleness.py` are in `src/autobook/pipeline/`, `staging.py`
is in `src/autobook/`. Line numbers are those of the patched tree. *Base* marks those of `d9491b5`.

## For your sign-off

1. **NEEDS-HUMAN (INTEGRATION §4): this changes when `match_existing` is taken.** An entry that fits
   the line but does not move the account the user typed is no longer the match. You settled that on
   2026-12-26 (brief, *Open questions* 3).
2. **Merge order.** The patch is against `d9491b5`, not plain `main`. PRs #324, #325, #327 and #329
   have to merge first.

Please confirm the next six. The brief leaves them open, or two of its sentences pull in different
directions.

3. **Every reason of the pairing is told, not only one.** The brief's matrix has one transfer fact
   at a time, but two can hold at once, and the pairing gives a row only one word. Example: the user
   approved one row of B, which books X's line, and a second row of B leads to A too. The pairing
   says "ambiguous transfer" and nothing of the approved row, while `a` is accepted. I took "no fact
   hides another" literally, so X now says "ambiguous transfer; pending transfer". This is `_beside`
   (`D:1353`, 40 lines) and the loop at the end of `_pair` (`D:1341`, 9 lines). If you do not want
   it, delete both, with `_pair`'s argument `told`, and these three tests, the only ones that need
   it: `test_no_fact_of_a_transfer_hides_another` (`T:1787`),
   `test_what_is_known_of_one_part_does_not_hide_the_line_of_the_other` (`T:1856`) and
   `test_an_approved_split_that_books_the_line_is_told_of_beside_another_row` (`T:1886`).
4. **Case 13 with an entry that Autobook wrote itself.** The brief wants `create` and no reason once
   the other line's match is confirmed. That holds for an entry written by hand. For one with an
   `autobook-id`, X stays queued as "transfer amounts disagree" until the match is applied, as a row
   without an edit does. Proposal 0005 §8.2 asks for that: only the claim of an applied row hides an
   entry from the screen (`docs/design/proposals/draft/0005-beancount-ledger.md:1471`). `T:2102`
   pins it.
5. **Two entries fit, neither moves the typed account, and this run matched one of them to another
   line.** X says "ambiguous match", whichever line comes first (`T:2007`).
6. **A fault of an entry** (its ID is on two entries, an unverified row claims it, or it is trade
   evidence) stands alone where the one entry that fits has it, as round 4's test pins. Where
   another entry has it, it follows the text for the one that fits (`D:947`, `T:2029`).
7. **Under a hold of the source account the gate's own reason is not in `queue_reason`,** as on the
   base. The review shows it in the `FX gate:` comment.
8. **A source with two currencies is told of entries too.** The brief names only a source that is no
   longer configured, but `a` is accepted there as well where the typed account is an expense
   (`T:1976`).

## What changed against round 4

I applied `iteration-v4/patch.diff` and built on it. `D` differs from round 4 by +354/-101 lines.

**Why it is built this way.** The search, the pairing and the screen each give a row one word, and
in round 4 an earlier word kept the later steps from being asked at all. Rounds 1 to 4 repaired
single combinations of that. Now each of the three is asked for every row with an edit, through the
base's own functions, and the words are joined at the end. So a new combination needs no new code.
Only `_beside` restates rules of the pairing, because `correlate_transfers` returns one reason
(point 3).

| Brief | Change | Where |
|---|---|---|
| Case 12, ledger facts | The entries are judged last, once every match stands, and also for a source on hold | `_entries_told` `D:890`, called at `D:863` |
| Case 12, transfer facts | A row that the base keeps out of the pairing is asked as if it alone were let in; the screen runs for every row with an edit | `_transfer_reasons` `D:1251`, `_if_let_in` `D:1395`, `_screen` `D:1447` |
| Case 12, joining | Hold or gate, engine code, ledger, transfer; no part twice | `_disposed` `D:635`, `_joined` `D:657`, the loop at `D:480` |
| Case 13 | The row is told that another line has the entry, and is paired as if it were not | `elsewhere` in `_entries_told` `D:930` |
| Case 9 | The edit is compared by net movement | `passed_over` `D:395` |
| Case 7, an edit that is over | `kept_edit` with no `saved` means over; only `?` on that approval revives it | `_edit_history` `decide.py:423`, `_carried` `decide.py:439` |
| Review comments | A row that shows the classifier's own proposal again names its rule again; the note on a waiting entry survives a longer reason | `holds_typed` `staging.py:607`, `review_file.py:827` |
| The two exceptions in the stale-rule text | Docstring only | `rule_staleness.py:39` |

**Round 4's tests.** Two expect another text now, and the brief names both:
`test_two_entries_that_earlier_lines_take` (`T:545`, three of its four cases) and
`test_a_transfer_beside_two_that_are_booked_is_paired` (`T:563`). Pairing and reservation are
unchanged there. Two more only gained steps, and what they expected still holds:
`test_an_entry_that_moves_the_typed_account_is_the_match` (`T:456`) and
`test_a_trade_rule_ends_the_edit` (`T:1117`). None was removed. The helper `Books.split` (`T:186`)
now takes a row of any amount.

## Every change, with its place

No schema change: `human_correction` holds the only new state. "After" marks an insertion.

| `src/autobook/pipeline/disposition.py` | Base | Patched |
|---|---|---|
| Docstring: a kept edit, what its row is told, the holds | `:48` | `D:48`, `D:65` |
| `CLASSIFIER_VERSION` 3 to 4 | `:124` | `D:159` |
| The three texts, and what joins them | after `:135` | `D:171` |
| `_Gated.problem`; `_Searched.elsewhere` and `.free` | after `:156`, `:171` | `D:211`, `D:234` |
| `disposition_rows`: the edit as proposal, `passed_over`, `edits`, the search, the reasons laid over the results | `:302`, `:320`, `:330`, `:332`, `:363` | `D:369`, `D:395`, `D:416`, `D:423`, `D:467` |
| `_results` gets `taken` without the edits; `_disposed` joins several reasons | `:363`, `:520` | `D:465`, `D:635` |
| New: `_joined`, `_edited`, `_record_left` | after `:538`, `:552` | `D:657`, `D:678`, `D:714` |
| `_search`: in batches, `left`, a source of two currencies | `:584`, `:613`, `:621`, `:623` | `D:751`, `D:796`, `D:810`, `D:817` |
| New: `_batches`, `_entries_told`, `_of_the_entry`, `_free` | after `:665` | `D:869`, `D:890`, `D:947`, `D:964` |
| New: `_transfer_reasons`, `_beside`, `_if_let_in` | after `:942`, `:984` | `D:1251`, `D:1353`, `D:1395` |
| `_pair`: every reason of a row that is told | `:947`, after `:981` | `D:1299`, `D:1341` |
| `_screen`: every finding but the entries told of; `_key` | `:1021`, `:1048` | `D:1447`, `D:1489`, `D:1502` |

| Other source files | Base | Patched |
|---|---|---|
| `decide.py`: docstring, `_SAVES` | after `:16`, `:94` | `decide.py:17`, `decide.py:115` |
| `decide.py`: new `_edit_history` and `_carried`; the call in `_plan` | after `:400`, `:597` | `decide.py:423`, `decide.py:439`, `decide.py:669` |
| `decide.py`: `_counted` counts only what the file types over | `:634`, callers `:686`, `:720` | `decide.py:705` |
| `staging.py`: new `load_correction`, `load_saved`, `holds_typed` | after `:575` | `staging.py:584`, `staging.py:593`, `staging.py:607` |
| `staging.py`: `PendingProposal.typed`, `ProposalColumns.human_correction`, `open_proposals` | after `:401`, `:422`; `:898` | `staging.py:407`, `staging.py:430`, `staging.py:932` |
| `staging.py`: `corrected` goes by `saved`; `classify_row` writes the record without a new revision; `pending_queue` | `:1088`, `:1348`, `:1536` | `staging.py:1127`, `staging.py:1399`, `staging.py:1585` |
| `review_file.py`: no rule comment on a typed row; the note on a waiting entry | `:786`, `:821` | `review_file.py:791`, `review_file.py:827` |
| `rule_staleness.py`: docstring only | after `:38` | `rule_staleness.py:39` |

| Documents | Base | Patched |
|---|---|---|
| `docs/design/architecture/05-building-block-view.md`: *As built*, *A kept edit*, *What the row is told*, what is not built | `:1541`, `:1615`, `:1631` | `:1541`, `:1618`, `:1655`, `:1713` |
| The same: the FX-leg gate, *Review file* | `:1715`, `:1719`, `:1786` | `:1803`, `:1870` |
| The same: `human_correction` and `kept_edit` | `:1925`, `:1931`, `:1949` | `:2012` |
| The same: stale rules, *Staging store* | `:2073`, `:2085`, `:2574` | `:2204`, `:2698` |
| `docs/design/architecture/09-build-order-and-roadmap.md` | `:49` | `:49` |
| `.oss-scanner/threat_model.md` | `:59`, `:616`, `:628`, `:669`, `:739` | `:60`, `:630`, `:683`, `:754` |

## Cases and tests

| Case | Test (`T`) |
|---|---|
| 1, 2, 3 | `:306` |
| 4 | `:349` |
| 5 | `:393`, `:405`, `:418` |
| 6 | `:456`, `:479`, `:515`, `:678` |
| 7 | `:822`, `:850`, `:891`, `:908`, `:922`, `:936`, `:963`, `:978`, `:1001`, `:1020`, `:1034`, `:1117` |
| 8 | `:1139` |
| 9 | `:1223`, `:1256` |
| 10 | `:1323` |
| 11 | `:1360`, `:1373`, `:1456` |
| 12 | `:1602` (the matrix, 52 cells), `:1645`, `:1661` |
| 13 | `:2172` |

## Refuting my own test

- **(a) Does it fail without the fix? Yes.** With `src/` of the base, 235 of 235 fail, all inside
  the test bodies: 217 on an assertion, and 18 because the record they read is NULL there. With
  round 4's `src/`, 121 fail, among them all eight rows of the brief's table under *Falsifiability*.
  I then broke the new code on purpose: a script derived 477 breakages from the changed lines, one
  condition, argument or statement at a time. This file catches 450 of them. Of the other 27, the
  existing suites catch 11. One is in the base's own code, which the patch only moved: `_screen`
  gets the known currencies, and the whole suite passes without them. The last 15 change no result:
  they only cost time, or drop a check for a value that cannot occur.
- **(b) Does it drive production code? Yes.** Every test calls `cli.main` with a real configuration,
  ledger, rules file and store under `tmp_path`, and reads staging with plain SQL. Nothing is
  mocked. `T:587` counts the calls to `match_existing` and passes each one on. What no command can
  do yet is set as the brief says: `shown` in the review record, and the statuses `applied` and
  `unverified`, with SQL; a confirmed match and a rebind through `decide.record`.
- **(c) Is the fault in the fixture? Yes.** Each cell of the matrix sets up the second booking
  itself: the approved or pending row of B, the entry booked at another amount, the entry that fits.
  It then runs `a` and requires the row to be `approved`, which shows that the reason is the only
  warning. The expected texts are literals (`T:50`).

I also ran two explorers that are not in the patch:

- **1,926 books,** every combination of up to three facts, covers and settings that can be set up.
  No text is told twice, a second `propose` changes nothing, and no other row differs from round 4's
  result. No fact is lost but where the base's word for several takes the place of the word for one:
  two entries that fit are "ambiguous match", two possible other sides "ambiguous transfer".
- **4,000 random books** with 6,239 edited rows, checked against a separate model of the brief:
  edits on one or both sides of a transfer, debits, credits and lines of 0.00, splits, and any
  source missing from the configuration. No fact was hidden, and none told without a cause. As a
  control, the same model finds faults in 48 of 300 books with round 4's code.

## Known limits, for the PR body

- **A second booking is still possible** where the user approves in spite of the reason. Until #299
  shows the candidates, the reason is the only warning, and apply has to search again (#38).
- A row **without** a kept edit is told less: a reason of the search can hide "pending transfer"
  there, as before.
- An entry that moves the typed account and that the FX gate holds bars `a` until #299. Until then:
  `s`, `x` or a change to the ledger.
- The warning of case 13 cannot be cleared before #299, since no review shows the other line's
  match. The user can approve the row all the same. See also point 4.
- A match clears `method` and `rule_id`, and they do not come back. The rule stays suspended, but
  its re-acceptance numbers lack this miss, and a further correction on the row is not counted.
- A trade rule that matches the row ends the edit for good, also if that rule is removed later. The
  rule's numbers lack this miss as well.
- A row proposed with a split cannot be turned back into one account, as for every proposed split.
- **A row without an edit can come out differently if another row has one,** in one known case: the
  gate refuses two lines of one amount, and a row with an edit stands between them. The later line
  then says "ambiguous match" and is not `match_held`, so `a` is not refused. Round 4 measured 15 of
  40,666 rows in deliberately crowded random books. I did not measure again, since the code of
  `_batches`, which causes it, is unchanged. Without an edit between them the two come out as before
  (`T:801`).
- Until #323 merges, `main` differs from the text of proposal 0005 §8.2 in the case of point 1. The
  PR body has to name #323.

## Ruled out

- **Keep the pairing's one word** (point 3). It saves 49 lines. Then 35 of the 36 cells of `T:1787`
  lose one of two facts while `a` is accepted.
- **Let `correlate_transfers` return every reason,** which would make `_beside` unnecessary. The
  brief rules out any change to `correlator.py`.
- **Ask the pairing once for all rows with an edit,** not once for each. That saves 2.8 s with 2,000
  open rows and 100 edits (0.07 s with 500 and 20) and hardly any code. But two edits would then
  change each other's text, and the brief says "only this row".
- **Tell all that the screen finds** (no `free`). X would read "transfer amounts disagree" about an
  entry of its own amount, which is false. Seven cases fail then, one of them round 4's `T:689`.
- **Let a confirmed match silence the screen as well** (point 4). One line: `_free(line, answered,
  [])` in `_entries_told`. X would then be a plain `create` where a row without an edit stays
  queued, against 0005 §8.2.
- The brief's own alternatives stay rejected for the reasons it gives.

## Verification

Run in the worktree with the project's own runner, `engine/nox.sh`:

- `gate`: all sessions succeed (fmt, lint, types, test, licences, typos, docs). 4,396 passed; 15 are
  deselected, as they need a live Paperless.
- The test file: 235 passed with the patch, 235 failed with the base's `src/`.
- `engine/scripts/check-threat-model-touch.sh`: exit 0, "security-relevant paths touched and the
  threat model updated".
- The commit hook's secret scan (gitleaks at the revision the hook pins), run on each changed file
  and on the patch: nothing found.
- **`engine/scripts/run-verify.sh` (C4): not completed by me.** It wants to write a lock file into
  the instance's `.venv`, which is read-only for me (exit 77). I then set its `PDCA_DEPS_STAMP` to a
  copy in the worktree, but the session's permission rules refused that, and I left it there. The
  driver runs it at Check. The two counts above show the same with the project's runner.
- `patch.diff` applies to a clean export of `d9491b5` with `--whitespace=error-all` and gives
  exactly the files I tested.

No external dependency was missing. Every statement, ledger and account in the tests is invented. My
exploration files lie in the worktree's `.nox/`, which git ignores; the patch holds none of them.
