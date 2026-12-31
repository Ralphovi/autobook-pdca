# issue_36, iteration 3: match-existing search and claims, build notes

Base: `44d81be`, the wave's folded branch. It carries `trade_evidence` and `bookmarks`. Line
numbers are in the patched tree. I read the iteration 2 patch, notes and check files, because
the brief's carry-forward cites them, and proposal 0005 §8.2, which the brief names as the
design. This round changes only the claim handling round 2 faulted; the rest of that patch is
kept.

## Fixed this round

Both defects returned "no match" where the line may already be in the ledger, so #232 would
have sent it on to be created.

1. **A hash claim beside an ID claim hid an identical copy** (`correlator.py:132-161`).
   - Defect: one row created an entry (claim by ID) and another held the content hash. Two
     identical entries then looked fully claimed, although both claims may be on the same one.
   - Fix: claims are no longer counted off against identical entries. A hash claim settles an
     entry only if it is alone in its content. Otherwise the line queues as "ambiguous match",
     unless every such entry is claimed by ID, or the row with the hash claim also holds one of
     them by ID.
   - Test: `test_two_rows_claims_do_not_account_for_two_identical_entries` (2 cases). The limit
     of the rule is `test_identical_entries_that_rows_claim_by_id_are_all_taken`.
   - Cost: with one created entry and one identical hand-written entry, both rightly claimed, a
     third equal payment is queued instead of classified. No field tells this from the defect.
2. **A same-account `unverified` claim removed the entry before the hold ran**
   (`correlator.py:109-116`).
   - Fix: the hold now looks at claimed candidates too, as the duplicate-ID hold already did.
     The line queues, "the entry is claimed by an unverified row". A row's own claim still
     never holds it.
   - Tests: `test_an_entry_an_unverified_row_of_the_same_account_claims_holds_the_line`
     (4 cases), and the unverified transfer test, whose expectation for account A changed from
     "no match" to queued.

The test helper `World.search` now takes the `unverified` set from staging, as the caller must.
Round 2's tests could omit it, and that hid defect 2.

## For sign-off

Open from earlier rounds and marked for you. I changed none of them.

1. **Creator claims are wider than the brief pins** (`staging.py:829-850`). They also accept a
   saved `approved_account` or `approved_splits`. `decide` saves a destination without changing
   `disposition` (`decide.py:398-404`), so under the pinned text a queued row the user turned
   into a create would leave its entry open to a second match. To take the pinned text, delete
   the `OR approved_account …` condition (`:847`) and
   `test_a_row_the_user_made_a_create_claims_its_entry_too`.
2. **Removing an entry's `autobook-id` releases its claim and the `unverified` hold.** §8.2 says
   it must not. The brief defines the hold only as `claims` joined to `unverified`. The search
   could see that a creator's ID is missing from `ids`, but not which lines should wait: a claim
   has no amount or date, so it would have to hold every line. Settle this before #232 or #38
   relies on the search. The threat model and chapter 5 now state the limit.
3. **A multi-currency source with no free candidate gives "no match".** The brief's table and its
   hold text can be read either way. #232 must not pre-mark such lines (§7).
4. **The bookmark filter has no exception for in-transit postings**, which §11.3 keeps as
   candidates. Criterion 10 and §8.2 state none. Settle this before #232.
5. **#229's residue in `decide._check_claims` is untouched.** The PR must say `Refs #229`.

New this round: **the `unverified` hold also applies when a second, free candidate exists.** The
brief's table alone would match the free one. I queue it: the unvalidated write may belong to
either entry, and §8.2 has every possible counterpart wait. To revert, use `free` instead of
`candidates` at `:115` and handle the no-free case separately; the "beside a free entry" cases
pin it.

## What changed

- `src/autobook/pipeline/correlator.py`: `Line`, `MatchResult`, `match_existing` (`:64-91`),
  holds (`:94-129`), claims (`:132-161`), window and bookmark (`:164-191`).
  `correlate_transfers` (`:199`) is unchanged.
- `src/autobook/staging.py:439-440, 829-850`: creator claims, in one SELECT, so at most one
  tuple per row.
- `tests/test_skeleton.py:27`: `IMPLEMENTED`. `tests/test_match_existing.py`: new.
- Docs, beyond the brief's scope list: chapter 5 (`:837-857` and two passages that said
  correlation is not built) and `.oss-scanner/threat_model.md`. Both called the correlator a
  stub, and the T2 check asks for the threat model.

Notes for #232: a search the contract does not answer raises `ValueError`, because "no match"
there would book the line twice. `ExistingSearch` refuses an amount of zero, so a zero-amount
line must not be passed in.

## Red to green

Runner: `engine/scripts/run-verify.sh` with `PDCA_BUNDLE` set to the Do output directory. The
instance `.venv` is read-only here, so `PDCA_DEPS_STAMP` pointed at a copy of its stamp.

- With the fix 68 passed; with the production hunks reverted 62 failed and 6 passed.
- `engine/nox.sh gate`: success (3353 tests, Python 3.14; format, lint, types, licences, typos,
  docs). T2 threat-model check: pass.
- Not run: the container collection check, which needs Docker.

## Refuting the test

**(a) Genuine red? Yes.** Most of the 62 are `AttributeError` on the missing API, so I also ran
the new tests against iteration 2's `correlator.py`: 7 of 64 fail, exactly the cases for the two
defects. I then broke the claim and hold conditions one at a time, 12 mutations in the same
runner, and each was caught. The 6 tests green on the base are non-regression guards: criterion
8b, unwritten creates and four skeleton tests.

**(b) Production path? Yes.** Lines are admitted by `cli.main(["propose", …])`, statuses set by
`Store.decide_row`, `existing` built by `reader.read(...).existing(...)`, and the refused second
claim goes through `decide.load_facts` and `decide.record`. Nothing is mocked. SQL is used where
no store method writes the value: `disposition`, and `currency` in one test.

**(c) Fixture includes the fault? Yes.** The ledgers hold the entry that must not be taken or
hidden: the identical copy beside the created entry, the unverified row's entry, the copied ID,
the entry before the bookmark, the one outside the window, and the two-currency and trade
entries. The claiming rows are real staged rows.
