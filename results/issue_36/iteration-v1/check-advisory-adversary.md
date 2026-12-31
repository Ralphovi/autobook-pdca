# Adversarial review: issue 36, `match_existing` search and claims

**Outcome: the red→green evidence holds. The fix has one confirmed fail-open case, which can lead to a double booking.** I re-ran everything on a scratch copy of the target (Python 3.13, beancount 3.2.3).

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:113-120`: **an entry carrying a copied `autobook-id` is reported as "no match" instead of queued.** The duplicate-ID hold (`:128`) is checked only on the one *free* candidate, after claims have removed the others. The leftover-copy check (`:117`) counts only copies inside this line's window and at this line's amount.
  - Reproduced: checking row R1 is `applied` and created an entry (day 0, −42.90, `autobook-id` = R1). The user copies that entry for a second payment on day 6 and leaves the ID in. The search for the day-6 line returns `(None, None, None)`, although `existing.ids` gives that ID a count of 2.
  - The same happens when the original has another amount (−10.00 on day 0, the copy −42.90 on day 1).
  - With the copy on day 1 at the same amount, the result is `queue`, "ambiguous match". So the outcome depends on where the *original* falls.
  - "No match" sends the line to classification, and the payment can be booked twice. Proposal 0005 `:1851-1855` states the rule for a create's screen at apply: an entry whose identity resolves to more than one ledger entry "is a candidate whatever its claim, so a copied applied entry queues … instead of hiding behind the original's claim". That later screen is not built, so nothing catches this today.
  - Suggested fix: queue when any candidate in `taken` has its claim key in `duplicated`. `tests/test_match_existing.py:470` covers only an unclaimed copy; add the claimed case.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:124`: **a row's own `unverified` claim holds the row.** `waiting` does not exclude `line.proposal_id`, while `claimed` (`:105-110`) does. Reproduced: an `unverified` row with `matched_entry` = its only candidate returns `queue`, "the entry is claimed by an unverified row", where the row is itself. The brief says "A row never excludes its own candidate" and wants the predicate reusable by the writer (#38) in recovery, where `unverified` rows are searched again; such a row could never pass. `test_a_row_never_excludes_its_own_candidate` tries only `approved`. Exclude the line's own proposal, or document that callers must.

- NEEDS-HUMAN [impl] — `tests/test_match_existing.py:443-453`: **criterion 6's "post date first" order is not pinned.** Changing the sort at `correlator.py:87` to `proposal_id` alone leaves all 41 tests in the module green. `stage()` always creates the earlier-dated line first, so ID order and date order agree. Stage the later-dated line first so that they disagree.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/correlator.py:157-161,170-173` and `src/autobook/staging.py:847`: **other branches whose removal no test notices.** Each of these mutations left all 41 tests green:
  - ignoring the bookmark's *account*, so a bookmark on Savings would hide Checking entries (a wrong "no match");
  - dropping the content hash from `_keys`, although its docstring describes a behaviour that depends on it;
  - dropping `approved_splits IS NOT NULL` from `claims()`;
  - counting zero net movements as a second currency.

- NEEDS-HUMAN [human] — `src/autobook/pipeline/correlator.py:119-127`: **should a line on a multi-currency source be queued when it has no free candidate?** Today it returns "no match" (reproduced), because the hold is reached only with exactly one free candidate. The brief's hold is on the line ("The line is queued … when … the source is configured with more than one currency"), and proposal 0005 `:1332-1342` has the user decide every such line, with claimed candidates shown. The brief's result table says "none → no match". The two readings conflict, so a decision is needed before #232 relies on this.

- NEEDS-HUMAN [human] — `src/autobook/staging.py:845-847`: **`claims()` is wider than the condition the brief pins.** The brief specifies `disposition IN ('create', 'create_split')`. The patch also accepts any `applied` or `unverified` unmatched row with a saved `approved_account` or `approved_splits`. I could not break it, and the reason is sound: `decide`'s `create` outcome saves the destination without changing `disposition` (`src/autobook/pipeline/decide.py:398-404`), so the pinned condition would miss those rows. It still departs from an agreed condition and needs explicit acceptance.

## Attempted and not refuted

- **Red→green proof.** Reproduced: 45 pass with the fix; 39 fail and 6 pass with `correlator.py` and `staging.py` reverted, matching `gate-logs/C4-verify.log`. The tests use the production `propose`, store, reader and `decide.record`. 33 of the 39 failures are only `AttributeError` on the missing `correlator.Line`, which the brief allows. That red leg shows the function was absent, not that each rule is tested, so the mutation results above matter more. The other 6 fail on the `claims()` assertion.
- **Claims already in force (criterion 8b).** No duplicate or changed tuple for a matched row.
- **Other claim and window rules.** Mutations of the ±5-day window, the claim's account, the claim's currency, the bookmark's currency, the proposal-ID tiebreak, the identical-copy check and the release of skipped or rejected lines were all caught.
- **Transfers.** The second side matches the created entry once, and a second line of the creator's account does not take it.
- **Boundary and privacy.** The correlator imports no `beancount`, and queue reasons are fixed text.

<!-- pdca:leaf-complete -->
