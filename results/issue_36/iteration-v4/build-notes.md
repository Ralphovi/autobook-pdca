# Build notes: issue 36, round 4

The `match_existing` search and the wider `Store.claims()` are built on `44d81be`. This round closes the round 3 finding. It also fixes two cases, left over from earlier rounds, where two lines of one call got the same ledger entry. The full project gate passes. Eleven points need your decision or confirmation; four of them are new.

Line numbers are for the patched tree unless marked "base". "0005" is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## What changed since round 3

**The finding: no test pinned that a line reads the answer to its own search.** I reproduced it. Making the lookup ignore the account, the currency or the amount left every test green. `test_each_line_reads_the_answer_to_its_own_search` (`tests/test_match_existing.py:355`) now searches five lines in one call. Four of them differ from the first in one thing each: amount, date, currency or account. Every line has its own entry. Each of the three mutations turns this test red. The lookup itself was right and is unchanged (`src/autobook/pipeline/correlator.py:185-196`).

**Two lines could get one entry.** Criterion 6 and the brief's *Order* rule allow no exception.

- **Skipped or rejected lines.** Round 3 let such a line keep its match without claiming the entry, so a later line got it too. 0005 §11.2 (`:2811-2815`) has every later `propose` search these lines again and propose the match as a new revision, so it is a live match. Every match now claims its entry (`correlator.py:89-101`). A skipped or rejected row's *stored* claim is still released, as the brief says.
- **Two rows already holding one entry, beside an identical entry without an ID.** Both rows were matched to the second entry. Staging can reach this state through #229. The cause was an inference in `_unclaimed` that a row with two claims holds one entry twice. I removed it: when a row matches an entry by its ID, its older hash claim on that entry is replaced (`correlator.py:97-100`).

**A 0.00 line aborted the whole call.** Staging admits such a line, but `ExistingSearch` refuses a search for zero (`src/autobook/contracts.py:834`). The line now gets no match, and the other lines are answered (`correlator.py:181`).

**Tests that were missing.** Mutation testing showed five more unpinned behaviours, now covered:

- a claim made within the call in USD;
- a repeated search keeping the match a row already has;
- a stored claim standing for the whole call;
- a queued line claiming nothing;
- an applied row that is neither matched nor a create claiming nothing.

I also added a hand-written transfer matched from both sides in one call, and a guard that `correlate_transfers` still raises (criterion 9).

**Docs.** The limits that reviewers found are now written down in chapter 5 (`docs/design/architecture/05-building-block-view.md:860-874`) and in the threat model (`.oss-scanner/threat_model.md:375`).

## For your sign-off

New in this round:

1. **`Line` has no `status` field**, although the brief's *Input* list names one. Once every match claims its entry, nothing reads it. The docstring says so (`correlator.py:40-44`).
2. **A skipped or rejected line's match takes the entry** from later lines of the same call. See above for the reason.
3. **A 0.00 line gets "no match"**, not "queue". It moves nothing, so booking it twice changes no balance.
4. **Two doc edits go beyond the brief's scope.** Chapter 5 *Disposition* said "No candidate …: the row is queued" (`:1403-1405`); it now follows the "none → no match" reading you confirmed. Chapter 9 now shows order 7 as "partly built" (`docs/design/architecture/09-build-order-and-roadmap.md:49`). `AGENTS.md` is untouched, as the brief requires.

Open from earlier rounds, behaviour unchanged:

5. **`claims()` is wider than the condition the brief pins.** It also counts an `applied` or `unverified` row with a saved destination (`src/autobook/staging.py:842-848`). Approving a create saves the destination and leaves `disposition` as it was (`src/autobook/pipeline/decide.py:398-404`), so the pinned condition would miss those rows. I recommend accepting it.
6. **An edit releases the hold of an `unverified` row.** 0005 §8.2 (`:1482-1485`) says it must not. The five fixed inputs cannot express such a hold, so it needs a decision before #232 or #38 acts on results.
7. **Postings in transit are left out at the bookmark.** The brief's predicate says so, but 0005 §11.3 (`:2904-2906`) keeps them as candidates. A transfer that straddles a bookmark could be booked twice once #232 is live.
8. **Multi-currency sources.** A line whose only entry another row claims gets "no match". 0005 §7 (`:1331-1340`) wants the user to see that entry.
9. **An `unverified` row's claim in the same account queues the line**, where the brief's predicate alone would give "no match". This is the fail-closed reading from round 2.
10. **#229 stays open.** The PR must say `Refs #229`, never `Fixes`, `Closes` or `Resolves`.
11. **#238 (PR #307) must land first.** The bookmark filter reads its section.

## Evidence

| Check | Result |
|---|---|
| `engine/scripts/run-verify.sh` on the delivered files | 79 of 79 pass with the fix; 70 of 79 fail with `src/` reverted |
| `engine/nox.sh gate` | all sessions pass; 3,364 tests |
| Threat-model touch, gitleaks, whitespace | clean |
| New tests against round 3's real correlator | 4 fail: the 0.00 line, `skipped`, `rejected`, the identical entry |
| Mutations of the search and the claims query | 86 of 87 caught |

The uncaught mutation changes nothing: it drops `matched_entry IS NULL`, which `coalesce` already implies.

I also compared the search with a brute-force oracle over 360,000 random scenarios. That is how the identical-entry case turned up. After the fix there were no differences, and no entry went to two lines. The oracle was a scratch probe with stand-in contract objects; it is not in the patch.

**Refuting my own tests**

- **(a) Genuine red? Yes.** With `src/` reverted, 70 of 79 fail: 58 because the new names do not exist, 12 on the missing creator claims. A missing name proves little, so the mutations and the run against round 3's code are the stronger evidence. Nine tests pass either way: four skeleton cases, and five that guard behaviour that must not change (criteria 8b and 9, and rows that claim nothing).
- **(b) Production path? Yes.** Lines go through `autobook propose`, statuses through the store, `existing` through the real reader, and the refusal through `decide.record`. One column, `disposition`, is set by SQL, because no store method writes it yet.
- **(c) Fixture includes the fault? Yes.** Each hold has its failing element in the ledger or the store: a copied ID, an `unverified` claim, a two-currency entry, a clearing account, a real bookmark directive. The USD cases now use a real two-currency source instead of an edited row.

**Not run here:** the container collection check, because Docker is not reachable from my sandbox. The test module's imports are the same as in round 3, which passed it.

## Changes by file

- `src/autobook/pipeline/correlator.py:24-207`: the search, replacing the stub module (base `:1-18`). `correlate_transfers` is unchanged (`:210-212`).
- `src/autobook/staging.py:439-440`, `:829-850`: creator claims in `claims()` (base `:827-835`).
- `tests/test_skeleton.py:27`: the correlator joins `IMPLEMENTED`.
- `tests/test_match_existing.py`: 75 cases.
- Docs: chapter 5 (`:837-874`, `:1403-1405`, `:1476`, `:1598`), chapter 9 (`:49`), threat model (`:87-88`, `:361-380`).

## Ruled out

- **Keep round 3's exception and tell callers not to record a match on a released row.** 0005 §11.2 has `propose` record exactly that.
- **Search live lines before released ones.** This breaks the fixed order in the brief.
- **Drop all of a row's stored claims when it gets a new match**, as `decide._check_claims` does. It needs no `_claim` helper (two lines), but it frees an entry that the row still refers to until the caller records the result. The brief excludes every entry another row claims.
- **Keep the two-claims inference with an extra condition.** One line (`if every entry in the group has an ID`), but it keeps the reasoning that failed. Removing it left `_unclaimed` two lines shorter.
- **Raise for a 0.00 line.** Two lines fewer, but one row would halt the batch, which the review rubric lists as a defect.

## For #232 and #38

- Leave 0.00 lines out of the `existing` request, and still pass them to the search.
- A line without a matching search raises `ValueError`. That is a caller error, not a data problem.
- Stored claims stand for the whole call, also for a row that gets another result in it.
- "No match" is not permission to create. The entry may be claimed by a row that is not validated, and the screen that catches this (0005 §10.3 step 3) is not built.
