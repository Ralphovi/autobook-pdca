# Build notes: correlator-screen-follows-bookmark (#318, also `Fixes #316`), round 2

Base: `57a9443`. "base:N" is the line on the target branch before the patch, "new:N" after it.

I started from the round 1 patch (`iteration-v1/patch.diff`), which the brief's carry-forward points at, and fixed the finding that sent it back. The rule itself is unchanged.

## What this round changes

**The finding:** the parser accepted a screen occurrence whose date was not that of the entry it stands for. An earlier date could put the entry on or before the bookmark, hide it from the screen, and let a transfer be booked twice.

**The fix**, in `src/autobook/contracts.py` (base:715-718, new:754-796). Like every check there, it runs when a document is parsed and when the object is built in Python.
- `_occurrences_in_ids` (new:763) refuses an occurrence unless `ids` holds an entry with its ID, on its date, that the window can hold. Each such entry is used once, so one copy cannot take another copy's date.
- `_may_occur` (new:785) is "the window can hold it": dated in the window, with a posting in the account and currency that moves it the window's way.
- **Same kind of conflict, also closed** (new:756-760): `loaded_in_transit.count` for an `autobook-id` must equal the count in `ids`. A document saying "one entry" where `ids` shows none or two would have made a changed period look unchanged.

Ch.5 (`screen`, `loaded_in_transit`) and the threat model say so. The threat model's list of what a screen result holds now includes the date.

**Limits of the check**
- `ids` carries no fingerprint, so two copies of one ID on different dates could still have their dates swapped with each other. That does not hide the transfer: both dates stay in the list, so a copy after the bookmark is still a finding and the row still queues.
- `_may_occur` tests the sign of a posting, not of the entry's net movement. The two differ only for an entry that moves the account both ways in one currency.
- An occurrence left out of the document altogether is not detected, as before.

**Ruled out**
- *Recomputing the content hash in `contracts.py`*, which would tie the fingerprint to the entry. `book/identity.py` imports `beancount`, which the pipeline may not. It would need a second copy of `encode`, `_posting`, `_amount`, `_cost` (about 45 lines, `identity.py`) that must stay byte-identical, or a move of that module.
- *Not letting the bookmark cover an ID on several entries.* Smaller (one condition), but `apply-in/v1.md`, *Searches and screens*, puts the one-entry condition on claims only.
- *Checking the date against `ids` by ID only.* One copy could then take another's date; the test for it fails without the counting.

## The rest of the patch (from round 1)

- **#316:** `correlator.py` base:229, new:230. `_in_window` takes its bounds from `_window`, which cuts to the calendar.
- **The rule**, `correlator.py`:
  - `_bookmark` (base:243, new:244) takes account and currency, so search and screen share it (caller base:154).
  - `_accounted_for` (new:265) is split out of `_evidenced` (base:252).
  - `_unchanged` (new:271) is the brief's three conditions; a missing fact gives False.
  - `screen_creates` (base:522, new:551) takes the new required argument `unapplied`. The bookmark is that of the **searched window's** account (new:607), so a destination leg is judged by its own.
  - `_findings` (base:602, new:641): `held or not (claimed or marked)`.
- **The reader's facts**, `book/reader.py`: `_with_loaded`, `_carriers`, `_moved_cents` (new:1328-1413), called at base:307, new:310; the occurrence's date at base:1116, new:1123; the parser's empty defaults at base:1252, new:1267. Sums go through `_exact_sum` (base:977).
- **The contract**, `contracts.py`: version 3 to 4 (base:115, new:117); `Occurrence.date` (base:525, new:533); `InTransit` (new:595); two `loaded_*` fields on `Bookmark` (base:591, new:641).
- **Staging:** `Store.first_unapplied` (`staging.py` after base:881, new:883), the earliest line that is not `applied` per account and currency.
- **Documents:** ch.5 and `.oss-scanner/threat_model.md`.

## The hard hold
The specification's table (*Searches and screens*) does not name this case: an entry an `unverified` row claims stays a finding, held, whatever its date (0005 §8.2).

## Judgement calls for sign-off
1. **The balance is the account's own postings, not its sub-accounts'**, like the searches and the screen. Beancount's `balance` includes sub-accounts, and the design does not say which the bookmark means. If the writer (#274) records the other one, the entry normally counts, which is the safe side. #274 should use the same definition.
2. **Integer cents, `null` otherwise.** A part of a cent is reported as missing, so the entry counts.
3. **One entry named by both its ID and its hash** is summed once, under the first.
4. **A copied entry** dated on or before the bookmark is left out like any other (see *Ruled out*).
5. **Accounts that are no source** have no valid bookmark, so their entries always count.

## Residual risk (from the rule itself)
- `in_transit` is believed as written. A directive whose balances agree with the ledger but that omits a counterpart posting hides that entry (#274).
- Two changes in a reconciled period that cancel out leave the balance, and so the rule, unchanged.

## Refuting the test
- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`: all 389 pass with the patch; 42 fail with only the production hunks reverted, among them cases 1, 3, 5 and 6. For this round's checks alone I also switched each off in turn: date check off, 7 fail; an entry not used up, 1 fails; in-transit count check off, 1 fails.
- **(b) Production path?** Yes. The tests call `screen_creates`, `match_existing` and `parse_existing` on contracts the real reader builds from a synthetic ledger, with a real staging store.
- **(c) Fixture includes the fault?** Yes. `test_a_wrong_date_cannot_put_an_entry_before_the_bookmark` has the booked entry, a valid bookmark the day before it, and the document with the date moved onto the bookmark's day. It first shows that the untouched contract gives the finding. The variants of case 2 each break one condition.

Several of the 42 are red only because the contract gained fields. Those that show the defects themselves are the `..._is_no_finding` cases, the destination-leg case and the two calendar cases.

`World.screen_with` passes `unapplied` only if the store has `first_unapplied`, so that on the base the cases fail on what the screen finds and not on a missing method. `test_the_screen_cannot_be_asked_without_the_lines_not_applied` checks that the argument is required.

## Gate
`./engine/nox.sh gate` is green on this patch: fmt, lint, types, 3579 tests, licences, typos, docs. The 15 `live_paperless` tests are deselected there and were not run.

`run-verify.sh` ran with `PDCA_DEPS_STAMP` set to a copy of the stamp in the temp directory, because the instance root is read-only for Do. The dependency list matched, so nothing was installed.

## Found on the way, out of scope (worth an issue)
From round 1, not re-examined: `_corpus_row` calls `_whole_cents` (`reader.py` base:884-896) with no size limit, so a plugin posting such as `1E+999999999` in a two-posting `*` entry on a source account makes `reader.read` hang. The new test flags its entry `!` to avoid it.

## For publish
The commit message and PR body carry `Fixes #316`. "A transfer is booked once" is a hard rule, so this is NEEDS-HUMAN at sign-off. Nothing was committed, pushed or opened.
