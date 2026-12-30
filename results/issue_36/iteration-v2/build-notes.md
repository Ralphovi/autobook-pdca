# issue_36, iteration 2: match-existing search and claims, build notes

Base: `44d81be` (the wave's folded branch; it carries `trade_evidence` and `bookmarks`).
Line numbers are in the patched tree. The parts of the previous patch nobody objected to are
kept. The claim handling in the search is rewritten and the tests are extended. I read the
previous patch, notes and check files because the brief's carry-forward cites them and one
of its findings is cut off mid-list.

## For sign-off

These were deferred to you after round 1. I did not change any of them.

1. **The creator-claim condition is wider than the brief pins** (`src/autobook/staging.py:829-850`).
   The brief pins `disposition IN ('create', 'create_split')`. The patch also accepts a saved
   `approved_account` or `approved_splits`. `decide` never writes `disposition` (its `create`
   outcome, `decide.py:398-404`), so a queued row the user gave an account keeps `queue` although
   it creates an entry. Under the pinned text that entry stays unclaimed, and a second payment
   of the same amount would match it and never be booked. To take the pinned text, delete the
   one `OR approved_account …` line and
   `test_a_row_the_user_made_a_create_claims_its_entry_too`.
2. **An `unverified` claim in the line's own account gives "no match", not a queue.** The brief
   subtracts same-account claims (criterion 3) but also names a hold for "any account". The
   patch follows the subtraction, so such a line goes to classification. §8.2 wants every create
   whose screen the entry enters queued; that screen is apply's (#38) and is not built.
3. **A multi-currency source with no free candidate gives "no match".** The brief's table and its
   hold text can be read either way. #232 must not pre-mark such lines (0005 §7).
4. **The bookmark filter has no exception for in-transit postings.** Criterion 10 and §8.2 state
   none, but §11.3 (`0005:2904-2907`) keeps an unmatched in-transit counterpart a candidate. As
   built, that transfer's second side gets "no match". Settle this before #232 calls the search.
5. #229's residue in `decide._check_claims` is untouched. The PR must say `Refs #229`.

## Findings from round 1

| Finding | Fix | Test |
|---|---|---|
| One row with a hash and an ID claim on one entry was counted twice and hid another entry's copy | Claims are counted in rows, for each content hash on its own (`correlator.py:130-159`) | `…_is_counted_once`, `…_takes_no_identical_one`, `test_a_second_claim_on_one_entry_does_not_hide_a_copy_of_another` |
| A copied `autobook-id` hid behind the original's claim ("no match") | The duplicate-ID check covers claimed candidates too (`:109-112`); proposal §10.3 has the same rule for creates | `test_a_copied_entry_does_not_hide_behind_the_originals_claim`, 3 cases: original outside the window, original with another amount, both candidates |
| A row's own `unverified` claim held the row | A line's own claims are dropped once, for both exclusion and hold (`:104`, `:116`) | `test_a_row_never_excludes_or_holds_its_own_candidate` (all 4 statuses), `test_an_unverified_creator_finds_the_entry_it_wrote` |
| "Post date first" was not pinned | Code was right. The later-dated line now has the lower proposal ID | `test_the_earlier_post_date_wins_whatever_the_proposal_ids` |
| Branches no test noticed | Code was right. Tests added | bookmark of another account; content-hash claims (selection and hold); `approved_splits`; zero net movement |

With the previous attempt's `correlator.py` put back, 8 of the 62 tests fail. They cover the
first three rows of the table.

Behaviour change: a copy with the same ID inside the window now queues as "the entry's
autobook-id is on more than one entry" instead of "ambiguous match", if it is claimed.

## What changed

- `src/autobook/pipeline/correlator.py`: `Line`, `MatchResult`, `match_existing` (`:64-91`), the
  holds (`:94-127`), claims (`:130-159`), window and bookmark (`:162-190`).
  `correlate_transfers` is unchanged (`:197-199`).
- `src/autobook/staging.py:438-440, 829-850`: creator claims, one SELECT, so at most one tuple
  per row.
- `tests/test_skeleton.py:27`: `IMPLEMENTED`. `tests/test_match_existing.py`: new.
- Docs, beyond the brief's scope list: chapter 5 (`:837-852`, plus two passages that said
  correlation is not built) and `.oss-scanner/threat_model.md`. Both called the correlator a
  stub; AGENTS.md wants them current and the T2 check asks for the threat model.

## Choices

- **Identical entries, some claimed: "ambiguous match".** Two entries with the same fields share
  one hash. If one claim covers two of them, "no match" could book a third and a match would
  give two rows one key. This is one condition more than the brief's table.
- **A replaced claim still counts within the call.** I considered letting a line's new match
  replace its stored claim. Rejected: the brief says `Store.claims()` is what is in force, and
  an approved row's stored match may not be rewritten.
- **Skipped and rejected lines claim nothing within a call** (`:89`).
- **A missing search raises `ValueError`** (`:179`). "No match" for a window nobody asked about
  would book the line twice. For #232: `ExistingSearch` refuses an amount of zero, so a
  zero-amount line, if admission stages one, must not be passed to the search.

## Red to green

Runner: `engine/scripts/run-verify.sh` with `PDCA_BUNDLE` set to the Do output directory. The
instance `.venv` is read-only here, so `PDCA_DEPS_STAMP` pointed at a copy of its stamp; the
dependencies were unchanged and nothing was installed.

- With the fix: 62 passed. With the production hunks reverted: 56 failed, 6 passed.
- `engine/nox.sh gate` on the final tree: success, 3347 tests, on Python 3.14 (the only version
  it ran). T2 threat-model check: pass. gitleaks on the changed files: clean.

## Refuting the test

**(a) Genuine red? Yes.** See above. Most of those reds are only `AttributeError` on the missing
`correlator.Line`, so I also broke each rule on its own, 37 mutations through the same runner
(each half of the sort key, window, cover check and bookmark key; each hold; each claim
condition). All 37 are caught. The first pass left 3 uncaught, and each got a test. The 6
tests that stay green on the base are non-regression guards (criterion 8b, unwritten creates).

Checking against the old code also exposed one hollow test of mine: `…_is_counted_once` first
passed on the defect because its entry lay outside the line's window. It is fixed and now fails
there.

**(b) Production path? Yes.** Lines are admitted by `cli.main(["propose", …])`, statuses set by
`Store.decide_row`, `existing` built by `reader.read(...).existing(...)`, and the refusal goes
through `decide.load_facts` and `decide.record`. Nothing is mocked. SQL is used where no store
method writes the value: `disposition`, and `currency` in one test.

**(c) Fixture includes the fault? Yes.** The ledgers hold the entry that must not be taken: the
claimed one, the copied ID, the identical twin, the one before the bookmark, the one just
outside a window the caller asked wider, and the two-currency and trade entries. The claiming
rows are real staged rows.
