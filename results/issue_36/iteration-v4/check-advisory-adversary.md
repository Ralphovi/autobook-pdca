# Adversarial review: issue 36, `match_existing` search and claims

**Result:** I could not refute the red→green evidence, and I found no implementation defect to send back. Two documented limits need a human decision, because they give wrong answers once a caller acts on the result and no tracking issue is named for them. `$PDCA_TARGET` was only read; I ran everything in scratch copies.

## For the human

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:129`: **the hold of an `unverified` row is lost when its entry loses its `autobook-id`, and the entry is then matched automatically.** Proposal 0005 §8.2 says a removed `autobook-id` "never releases" the hold.
  - Reproduced: A's row is `unverified` and created a transfer. The user removes the `autobook-id` line. B's second side then returns `match_existing` with the content hash instead of `queue`. A's own second payment of the same amount also matches that entry.
  - The code follows the brief, which defines the hold as `claims` joined to `unverified`. The limit is written down (`docs/design/architecture/05-building-block-view.md:862-865`), but without an issue number.
  - For an entry Autobook created, the loss can be seen without a contract change: the unverified proposal ID is no longer in `existing.ids`.
  - Decide whether this belongs here, or in a named issue that must land before #232 or #38 uses the result.
- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:203-207`: **a transfer's second side gets "no match" when the bookmark lists its entry as in transit.** §11.3 says such a counterpart posting "stays a candidate for this account's lines after the bookmark until one does" match it.
  - Reproduced: A's `applied` row created the transfer, dated 10 March. B's bookmark is through 10 March and names that ID in `autobook-in-transit`. B's line of 11 March returns no match and goes on to classification, which is the double booking this slice exists to prevent.
  - The same filter hides an entry held by an `unverified` row: with B's bookmark on the entry's date, B's line returned no match instead of `queue`.
  - The code follows criterion 10, which filters on `through_date` alone. The data needed is already in the contract (`Bookmark.in_transit`). The limit is documented (`05-building-block-view.md:866-868`), again without an issue number.
  - Decide whether criterion 10 was too narrow, or name the issue that must land before #232.

## Notes, no action asked

- `src/autobook/staging.py:841-849`: `claims()` is wider than the condition the brief pins. It also counts an `unverified` or `applied` row that has a saved destination but no create disposition. I think this is right: `decide` saves the destination and never sets `disposition`, so the brief's condition would miss those rows. An ID with no entry in the ledger claims nothing, so I found no harmful case.
- `src/autobook/pipeline/correlator.py:132-133`: the multi-currency-source hold applies only where a free candidate is left. Where another row claims the only candidate, the line gets no match, although the brief says a line of such a source is queued. This is documented (`05-building-block-view.md:872-874`) and matters only once a caller creates from "no match".
- The "70 of 79 failed" figure overstates what the red leg shows. 58 of the 70 are the same `AttributeError` (`correlator` has no attribute `Line`), so they show only that the function was absent. The other 12 fail on assertions. The mutation run below is the better evidence that the tests tell right from wrong.

## Attempted, could not refute

- **Red→green.** Reproduced on the host with the project's virtual environment: 79 passed with the fix; 70 failed and 9 passed with `correlator.py` and `staging.py` reverted. The tests use the production path: `propose`, the staging store, the reader's `existing` contract and `decide.record`. Nothing is mocked.
- **Weak tests.** I made 35 single mutations of the search and of `claims()`: sort order, own-claim exclusion, each part of the search key, window and bookmark bounds, each hold but the multi-currency-source one, the ambiguity branches and the SQL. 33 were caught. The two survivors do not change behaviour: the list returned beside `unclear` is never read, and `coalesce` makes the `matched_entry IS NULL` test redundant. The gaps named in iterations 1 to 3 are closed.
- **Two lines getting one entry.** I looked for a way through content-hash duplicates, an entry that gains an ID, and a row holding both a hash and an ID claim. I found none.
- **A written entry whose row is still `approved`.** The search does let another line of the account take that entry, because `claims()` leaves such a row out. By design the state is not reachable from `propose`: §10.4 makes it refuse to run while a batch journal exists.
- **Two rows that already hold the same claim.** Both get no match. I found no way for the search itself to create that state; the route through `decide` is the residue the brief leaves on #229.

<!-- pdca:leaf-complete -->
