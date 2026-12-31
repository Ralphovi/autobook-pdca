# Build notes: correlator-screen-follows-bookmark (#318, also `Fixes #316`)

Base: `57a9443`. "base:N" is the line on the target branch before the patch, "new:N" after it.

## What changed

**Calendar ends (#316)**
- `src/autobook/pipeline/correlator.py` base:229, new:230. `_in_window` now takes its bounds from `_window`, which already cuts to the calendar.

**The rule (pipeline)**, all in `correlator.py`:
- base:243-249, new:244. `_bookmark` takes `(account, currency)`, so the screen and the search share it. The one caller is updated (base:154).
- base:252-264, new:254-268. `_accounted_for` is split out of `_evidenced`. Search and screen share "on or before the date and not listed, by ID or by hash".
- new:271. `_unchanged` is the brief's three conditions. A missing fact gives False.
- base:522-574, new:551. `screen_creates` takes a new required argument `unapplied`.
- new:607-610. The mark is that of the **window's** account and currency, so a destination leg is judged by its own.
- base:602-619, new:641-663. `held or not (claimed or marked)`.

**Facts (ledger package)**, `src/autobook/book/reader.py`:
- base:307, new:310. The bookmarks are completed by `_with_loaded`.
- base:1116-1120, new:1123. Each occurrence gets its date.
- base:1252-1262, new:1267. The directive parser leaves the load facts empty.
- new:1328-1413. `_with_loaded`, `_carriers`, `_moved_cents`. Sums go through `_exact_sum` (base:977).

**Contract**, `src/autobook/contracts.py`:
- base:115, new:117. Version 3 to 4, as earlier widenings did.
- base:525, new:533. `Occurrence.date`.
- new:595. `InTransit(identity, count, moved_cents)`.
- base:591-622, new:641-661. `Bookmark.loaded_balance_cents` and `loaded_in_transit`, plus the wire keys, parse and serialise.

**Staging**: `src/autobook/staging.py` after base:881, new:883. `first_unapplied()` gives the earliest non-`applied` line per account and currency. "Any line up to `through_date`" is the same question as "is the earliest one up to it".

**Documents**: ch.5 (contract section, table row, screen section) and `.oss-scanner/threat_model.md`. In the threat model I also had to fix the sentence just above :425, "It leaves out only ...", which the patch made false. The line-679 summary of the `bookmarks` section is still true but does not mention the new fields; I left it, since the sibling slice edits that file.

## The hard hold
The specification's table (*Searches and screens*) does not name this case: an entry an `unverified` row claims stays a finding, held, whatever its date (0005 §8.2).

## Judgement calls for sign-off
1. **The balance is the account's own postings, not its sub-accounts'.** Candidates, net movements and the screen all use the exact account. Beancount's `balance` directive includes sub-accounts, and the design does not say which the bookmark means. If the writer (#274) records the other one, the figures disagree and the entry counts, barring a coincidence. #274 should use the same definition.
2. **Integer cents, `null` otherwise.** A part of a cent is reported as missing even where two such entries in transit would add up to whole cents. That fails closed.
3. **One entry named under two identities** (ID and hash) is summed once, under the first. The specification subtracts "what these entries move", which is a set.
4. **A copied entry** dated on or before the bookmark is left out like any other. The table's one-entry condition is on claims only. A copy that moves the account also changes the balance, which ends the rule anyway.
5. **Accounts that are no source** have no valid bookmark, so their entries always count.

## Residual risk (from the rule itself, not fixed here)
- `in_transit` is believed as written. A directive whose balances agree with the ledger but that omits a counterpart posting hides that entry (#274).
- Two changes in a reconciled period that cancel out leave the balance, and so the rule, unchanged.

## Ruled out
- **Amounts as decimal text** in the new fields: the pipeline would need its own exact summing, about 20 lines copying `reader.py` base:977-999, which it cannot import because `reader` imports `beancount`. With cents it is integer subtraction.
- **A separate contract section** for the facts: it repeats each bookmark's account and currency and needs a join plus a duplicate check in `ExistingContract`.
- **Filtering in the reader:** the brief has the reader report facts only, and the reader has no staging lines.

## Found on the way, out of scope (worth an issue)
`_corpus_row` calls `_whole_cents` (`reader.py` base:884-896) with no size limit. A plugin posting such as `1E+999999999` in a two-posting `*` entry on a source account makes `reader.read` hang. My first test run hit this, so the new test flags its entry `!`. `_moved_cents` bounds the exponent itself.

## Refuting the test
- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh` on this patch: all 380 pass with it, 34 fail with only the production hunks reverted. Case 1 fails with `'transfer amounts disagree' != None` (the screen reads no bookmark). Case 6 fails with `OverflowError` at `correlator.py:229`. Case 5 fails on the missing fields.
- **(b) Production path?** Yes. Tests call `screen_creates` and `match_existing` on contracts the real reader builds from a synthetic ledger, with a real staging store. I also broke 12 conditions of the rule one at a time (staging check, `<` against `<=` twice, ledger balance, identity list, count, subtraction, bank balance, listed entry, hard hold, whole check, source's bookmark used for a leg). Each made a test fail. One survived at first (the identity-list check) until I isolated its fixture.
- **(c) Fixture includes the fault?** Yes. Each case has the booked entry and the bookmark, and each variant of case 2 adds its own broken condition. Case 6 uses dates at both ends of the calendar.

**About the test helper:** `World.screen_with` passes `unapplied` only if the store has `first_unapplied`. Without that, every old-signature case would fail on the base with `AttributeError` instead of on what the screen finds. It cannot pass vacuously: the argument is required, and `test_the_screen_cannot_be_asked_without_the_lines_not_applied` checks that.

## Gate
`./engine/nox.sh gate` on the worktree is green: fmt, lint, mypy, 3570 tests (15 `live_paperless` deselected, not run), licences, typos, docs.

## For publish
The commit message and PR body carry `Fixes #316`. "A transfer is booked once" is a hard rule, so this is NEEDS-HUMAN at sign-off. Nothing was committed, pushed or opened.
