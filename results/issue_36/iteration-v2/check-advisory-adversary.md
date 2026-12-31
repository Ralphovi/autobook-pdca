# Adversarial review: issue 36, match-existing-search-and-claims

The red→green evidence holds, and I found no input that breaks the search as the brief specifies it. Three points need a human decision. In each, the patch follows one reading of the brief, or departs from it on purpose.

## Needs a decision

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:116-120`: **removing an `autobook-id` releases both the creator's claim and the `unverified` hold.**
  - Reproduced: line A1 has created a transfer (A −100, B +100), and the user then deletes the entry's `autobook-id`. A second −100 line of A and the +100 line of B both return `match_existing` on the entry's content hash. This happens whether A1 is `applied` or `unverified` (and passed in `unverified`).
  - The A result is the harmful one: a second real payment is taken as already booked by A1's entry.
  - Proposal 0005 §8.2 says the hold follows the write "not just its ID", that "a removed `autobook-id`" never releases it, and that every possible counterpart waits while the write cannot be located (`docs/design/proposals/draft/0005-beancount-ledger.md`, "Claims serve match selection").
  - The brief defines this hold only as `claims` joined to `unverified`, so the patch meets the brief and the gap is in the brief. The search could detect the case from its current inputs: a creator claim whose proposal ID is missing from `existing.ids`. Decide whether that check belongs here or in the recovery/writer slice (#38). No test or doc line records the gap.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:113-114`: **the multi-currency-source hold is skipped when the line's only candidate is already claimed.**
  - Reproduced: with checking in `multi_currency_sources` and its one candidate claimed by another pending row, the line returns no match and goes on to classification. The early return comes before the hold at `:119`.
  - The brief supports two readings. Its holds section says "the line is queued" when the source has more than one currency, which depends on the line and not on a candidate. Its result table says none → no match. Proposal §7 wants candidates on such accounts shown claim-blind, including claimed ones.
  - `test_a_multi_currency_source_is_not_matched_automatically` covers only a free candidate. Confirm that leaving this case to #128 is intended.

- NEEDS-HUMAN [human] — `src/autobook/staging.py:841-849`: **`claims()` is wider than the condition the brief pins.**
  - The brief gives the creator condition as `disposition IN ('create', 'create_split')`. The patch also counts `applied` or `unverified` rows of any disposition that have `approved_account` or `approved_splits`.
  - I tried to refute the widening and could not. `decide` saves the destination of a create and does not change `disposition` (`src/autobook/pipeline/decide.py`, `_changes`, case `"create" | "queued"`), so the pinned condition would miss every queued row the user turned into a create. This needs only an acknowledgement that the plan's condition was changed.

## Minor, no action required

- `tests/test_skeleton.py:27`: moving the correlator into `IMPLEMENTED` removes the only assertion that `correlate_transfers` raises `NotImplementedError`. Replacing its body with `return None` leaves all 62 tests green, so criterion 9's "unchanged" clause rests on reading the diff. The diff does leave the function unchanged, and #7 replaces it.
- `src/autobook/pipeline/correlator.py:89`: a `skipped` or `rejected` line and a later live line can both return `match_existing` with the same claim key (reproduced). This follows from "a rejected or skipped row claims nothing", but it is an exception to "two lines never select the same entry". `tests/test_match_existing.py:550` checks only the second line's result. The caller (#232) must not record a match on a released row.

## Attempted and not refuted

- **Red→green.** I re-ran it in a scratch environment (Python 3.14). With the fix, 62 tests pass. With `correlator.py` and `staging.py` reverted, 56 fail and 6 pass, the same as `gate-logs/C4-verify.log`. The 6 that pass on red are four skeleton tests, the criterion 8b guard, and the test that an unwritten create claims nothing. The tests call the production search, the real reader and the real store, with no mocks.
- **Mutations.** Of 30 single-change mutations, 27 were caught. One survivor is the `correlate_transfers` stub above. The other two do not change behaviour: extending `free` instead of returning "unclear" at `correlator.py:158` (at least two entries are always left there), and dropping `matched_entry IS NULL` in `claims()` (the first clause already selects those rows).
- **Iteration 1 findings.** I could not reproduce the ones named in the brief: a copied `autobook-id` hiding an entry, a row held by its own `unverified` claim, a row counted twice through a hash claim and an ID claim, and the unpinned post-date order. Each now has a test that fails when its fix is removed.
- **Other inputs tried.** All gave a safe result: a later row's stored claim against an earlier line, an entry that gains an ID and is then copied, trade evidence beside a claimed entry, and a created entry beside an identical hand-written one.
- **`decide` with the wider `claims()`.** Each row still yields at most one tuple, so the dict in `_check_claims` (`src/autobook/pipeline/decide.py:488-491`) loses no match claim.

<!-- pdca:leaf-complete -->
