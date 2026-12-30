# Build notes: issue 36, match-existing search and claims (round 5)

I applied round 4's `patch.diff` to `44d81be` (it applies cleanly) and changed only what the brief
changes. `path:line` is on `44d81be`; line numbers marked "new" are after the patch.

One point needs your eye at sign-off: two rules for identical entries that the brief does not spell
out (*Identical entries*, below).

## What this round changes

| Where | Change |
|---|---|
| `src/autobook/pipeline/correlator.py:1-16`, new `:226-238` | An entry on or before the bookmark is ruled out only if the bookmark lists neither its `claim_key` nor its `content_hash` (case 10). Uses `Bookmark.in_transit` (`src/autobook/contracts.py:591-606`), which the reader fills with identities (`src/autobook/book/reader.py:1299-1304`), and `Candidate` (`contracts.py:470-486`). |
| same file, new `:92-98` | Every line of a multi-currency source is queued before the search is looked up, so a missing search raises nothing, and it claims nothing in the call (case 11). |
| same file, new `:173-192` | Two rules for identical entries that the in-transit list tells apart. See the next section. |
| same file, new `:138-139`, `:231-232` | `# deferred: #302, #38` and `# deferred: #274` where the brief's known limits sit in the code. |
| `docs/design/architecture/05-building-block-view.md`, after `:836` | *Correlator*: both rules as built, the multi-currency hold out of the single-candidate holds, and the three limits naming #302 and #38, #274, and #38. |
| `.oss-scanner/threat_model.md:361-364` | *Correlation pass*: the same corrections. |
| `tests/test_match_existing.py` (new file) | Cases 10 and 11, the order of the answers, and the identical entries. Round 4's cases stay. |

Unchanged from round 4: `src/autobook/staging.py:436-438` and `:827-835` (`Store.claims()`, whose
create condition follows `src/autobook/pipeline/decide.py:398-404`), `tests/test_skeleton.py:26`,
`docs/design/architecture/09-build-order-and-roadmap.md:49`, `.oss-scanner/threat_model.md:87-88`,
and in ch. 5 the edits at `:1364-1365`, `:1436-1439` and `:1558-1559`.

Two sentences in ch. 5 outside *Correlator* also changed, because this change makes them false:
`:202-203` ("the pipeline's step (not built)") and `:1368-1369` ("Only entries dated after the …
bookmark are candidates").

## Identical entries

Identical entries have the same date, so until now a bookmark kept all of them or none. The
in-transit list can keep one and drop the other. With only "listed entries stay candidates" (the
*plain filter*), two states give a wrong answer. E1 and E2 are identical, E1 has the ID X, E2 has none.

1. **The list has their hash only, and another row claims X.** The plain filter matches E2. But the
   listed entry may be E1, which can have gained its ID since. Then E2 is already evidenced, and the
   line's own payment would never be booked. Now: "ambiguous match". If the list has X *and* the
   hash, E2 is matched.
2. **The list has X only, and another row claims the hash.** The plain filter says "no match". But
   that row may hold E2; then E1 is free, the line is its second side, and it would be booked twice.
   Now: "ambiguous match".

State 1 departs from the most literal reading of row 7 of the brief's table. It follows row 2
("unclear which of several identical ones is free") and case 10 ("the list holds identities, not
occurrences"). State 2 is case 5 applied to a listed entry.

To check this I enumerated every state of up to three identical entries (which have IDs, which were in
transit, how the list names them, which claims other rows hold), grouped the states by what the
program can see, and ran the production `match_existing` on each view. *Unsafe*: it answers "match" or
"no match" although a state with the same view contradicts it. *Over-cautious*: it queues although
all those states agree. Two rows may hold one entry, because #229 is open. The script is not
shipped; the smallest cases are tests.

| Variant | No row holds an entry the bookmark rules out (299 views) | A row can (416 views) |
|---|---|---|
| Plain filter | **15 unsafe**, 0 over-cautious | **37 unsafe**, 0 over-cautious |
| Rule 1 only | 0 unsafe, 3 over-cautious | **22 unsafe**, 3 over-cautious |
| Rule 2 only | **15 unsafe**, 9 over-cautious | **15 unsafe**, 0 over-cautious |
| **Both (shipped)** | 0 unsafe, 12 over-cautious | 0 unsafe, 3 over-cautious |
| A listed hash settles only an entry alone in its content | 0 unsafe, 27 over-cautious | 0 unsafe, 18 over-cautious |

For entries after the bookmark: 50 views, 0 unsafe, 0 over-cautious.

- **Rule 1 is needed either way.** It costs two short statements and one condition (`listed`,
  `named`, and the second half of `unclear`).
- **Rule 2 matters only if a row can hold an entry the bookmark rules out.** A writer that follows
  0005 §11.3 lists every such entry, so this should not happen. But that writer is not built (#274),
  and nothing the program reads can show it. The rule costs one condition and nine more queued
  views of 299, so I kept it.
- **Rejected:** the plain filter (unsafe, see the table), and the last variant. It is one line shorter
  but queues the case where the list names both identities, which the brief's table matches.

To take the literal reading of row 7 instead, delete `or (content_hash in named and …)` at new
`:186-188`. Only `test_the_identical_entry_left_is_matched_only_if_the_list_names_both[the hash only]`
then fails.

## Evidence

All test runs went through `engine/nox.sh` or `engine/scripts/run-verify.sh`.

| Run | Result |
|---|---|
| `gate` (fmt, lint, types, tests on 3.14, licences, typos, docs) | success; 3392 passed, 15 deselected |
| Touched tests, import boundary, staging and decide on 3.11, 3.12, 3.13 | 305 passed on each |
| C4-verify | pass: 107 of 107 green with the fix, 98 of 107 red without it |
| Final tests against **round 4's unchanged `correlator.py`** (blob `41205f1`) | **22 failed, 81 passed** of 103 |
| 21 mutants of the new lines and of the order of the answers | all killed |
| Commit hook: gitleaks at the pinned revision `83d9cd68`, over all seven files | no finding |

C4-verify writes a lock file beside its dependency stamp in the harness's `.venv`, which I may not
write. I ran it with the script's own `PDCA_DEPS_STAMP` pointing at a copy of that stamp in the
worktree's git-ignored `.nox/`. The declared dependencies match the stamp, so nothing was installed.

The 22 that fail against round 4 are what the brief asks for:

- **Multi-currency:** `test_every_line_of_a_multi_currency_source_is_queued` in four of five cases
  (all but "one free candidate"), a line of zero, a line with no search (round 4 raises
  `ValueError`), and `test_the_first_answer_that_applies_is_given`.
- **Listed entries:** a transfer's second side; an entry listed by its hash, as listed and with an ID
  since; one that stays with its row; one an `unverified` row claims, in its own and in another
  account; one whose ID was copied; one beside another candidate; the ±5 day window.
- **Identical entries:** hash listed once; the entry left, in both cases; a claim by hash on an
  unlisted one.
- **Lists of other bookmarks:** another account, another currency.

Round 4 mostly answers "no match" there. In one case it matches where a second candidate exists.

A mutation check late in the build found that no test failed when the holds also looked at entries the
bookmark rules out, and that rows 2 to 6 of the table were not pinned in order. I added
`test_an_entry_the_bookmark_rules_out_holds_no_line` and `test_the_first_answer_that_applies_is_given`.

## Could the tests be hollow?

**(a) Genuine red? Yes.** With the production hunks reverted, 98 of 107 fail inside their bodies: 85
because `Line` does not exist and 13 on what `Store.claims()` returns. The nine that pass on both
legs are the guards the brief names: the matched-row half of case 8 and case 9. A missing name proves
little about cases 10 and 11, which is why the run against round 4's code matters.

**(b) Production path? Yes.** The tests call `correlator.match_existing`, `Store.claims` and
`decide.record`. Lines are admitted by `autobook propose`, and the contract comes from the real reader
on a real ledger file. Nothing is mocked. One column, `disposition`, is set by SQL, because no store
method writes it yet; this is as in round 4.

**(c) Fixture includes the fault? Yes.** Bookmarks are real `autobook-reconciled` directives, and the
fixture asserts that the reader rejects none, so a malformed one cannot make a test pass. The
bookmark tests that expect "no match" also show the entry found under another bookmark, list or date.
What no fixture can show is Known limit 1: the directive is written by hand, so whether #274 will
list an unmatched counterpart is not tested.

## For sign-off

- **It needs your decision by rule:** `match_existing` with per-account claims is a hard rule
  (INTEGRATION §4).
- **Merge order:** #307 (#238) must merge before this PR.
- **PR text:** closes #36, `Refs #229` only. It must state the departure from the issue: every line of
  a multi-currency source is queued, also one with no candidate.
- **The review rubric will look at case 10.** Its *Ledger leads* class names "an entry on or before an
  account's bookmark offered as a new match candidate". This change does that for listed entries only,
  as 0005 §11.3 (`:2904-2907`) requires.
- **Three places still state the bookmark rule without that exception:** `AGENTS.md:342-344`,
  `docs/design/architecture/06-runtime-view.md:399` and `14-threat-model.md:91`. AGENTS.md is out of
  scope, and the brief's document list does not name the other two, so I left all three. #308 would be
  a natural home.

No external dependency was missing. Nothing was committed or pushed.

## Files outside the three artifacts

- Working files in the worktree's git-ignored `.nox/`, and `.c4.log` in this directory (a first
  C4 run that stopped at the lock file).
- My slip: two scratch text files in the sandbox's `$TMPDIR` (`r4_new_tests.txt`, `r4_reasons.txt`),
  outside the roots I was given. I left them, since cleanup is not mine.
- I read the titles and states of the issues the documents name from GitHub, without credentials.
