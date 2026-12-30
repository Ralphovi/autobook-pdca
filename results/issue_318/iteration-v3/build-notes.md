# Build notes: correlator-screen-follows-bookmark (#318, also `Fixes #316`), round 3

Base: `57a9443`. "base:N" is the line on the target branch before the patch, "new:N" after it.

I started from the round 2 patch (`iteration-v2/patch.diff`), which the brief's carry-forward points at, and fixed the finding that sent it back. I also read that round's review, advisories and notes for the exact reproduction. The bookmark rule itself is unchanged.

## What this round changes

**The finding:** the parser checked an occurrence's ID and date against `ids`, but not its fingerprint, because `ids` had none. An older copy with the same ID could lend its date to a later credit. A wrong fingerprint alone could also stop the bookmark's `in_transit` from naming the entry. Either hid the finding.

**The fix** ties all three facts to one listed entry:
- `ExistingId` has a new field `content_hash` (`contracts.py` base:446, new:464). The reader fills it from the same loaded entry (`reader.py` base:285, new:296). On the wire: `_ID_KEYS` base:1074, new:1160; written at base:1297, new:1396.
- `_occurrences_in_ids` (`contracts.py` base:715-718, new:768) looks up `(ID, fingerprint, date)` together, among the entries the window can hold, and uses each entry once.
- A candidate whose claim key is an ID must now also have the content hash of the listed entry (base:701, new:744). Otherwise `ids` and a candidate could give one entry two hashes.

These are part of contract version 4, which this patch introduces, so there is no further version bump. Ch.5 (`ids`, `candidates`, `screen`) and the threat model say so. The threat model now also names a limit that both round 2 advisories asked for: later changes that leave the balance as it was.

**What the check does not do**
- `content_hash` in `ids` is the reader's statement; the contract does not recompute it. A document that changes `ids` and the occurrence consistently is still believed, as it is for the balances.
- `_may_occur` (new:795) tests the sign of a posting, not of the net movement. So an occurrence replaced in all three facts by an older copy that moves the account both ways would pass.
- An occurrence left out of the document altogether is not detected, as before this change.

**Ruled out**
- *Recomputing the hash in `contracts.py`.* `book/identity.py` imports `beancount`, which the pipeline may not. It needs a second copy of `encode`, `_posting`, `_amount`, `_cost` (about 45 lines) that must stay byte-identical.
- *Not letting the bookmark cover an ID on several entries.* One condition, but `apply-in/v1.md`, *Searches and screens*, puts the one-entry condition on claims only. It also leaves the wrong-fingerprint case open.

## The rest of the patch (rounds 1 and 2)

- **#316:** `correlator.py` base:229, new:230. `_in_window` takes its bounds from `_window`, which cuts to the calendar.
- **The rule**, `correlator.py`:
  - `_bookmark` (base:243, new:244) takes account and currency, so search and screen share it.
  - `_accounted_for` (new:265) is split out of `_evidenced` (base:252).
  - `_unchanged` (new:271) is the brief's three conditions; a missing fact gives False.
  - `screen_creates` (base:522, new:551) has the new required argument `unapplied`. The bookmark is that of the **searched window's** account (new:607), so a destination leg is judged by its own.
  - `_findings` (base:602, new:641): `held or not (claimed or marked)`.
- **The reader's facts**, `reader.py`: `_with_loaded`, `_carriers`, `_moved_cents` (new:1331, 1365, 1386), called at base:307, new:313; the occurrence's date at base:1116, new:1126. Sums go through `_exact_sum` (base:977).
- **The contract**, `contracts.py`: version 3 to 4 (base:115, new:118); `Occurrence.date` (base:525, new:537); `InTransit` (new:599); two `loaded_*` fields on `Bookmark` (base:591, new:645). `loaded_in_transit.count` for an `autobook-id` must equal the count in `ids`.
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
- Changes that leave the balance as it was are not seen: amounts that cancel out, a `pad` that absorbs an added entry, or an entry in transit moved past the bookmark while another of the same amount is added. The first two are now in the threat model. I did not tighten the rule: it is the specification's, and these findings are deferred to the human.

## Refuting the test
- **(a) Genuine red?** Yes. `engine/scripts/run-verify.sh`: all 395 pass with the patch; 49 fail with only the production hunks reverted, among them cases 1, 3, 5 and 6. For this round's checks I also switched each off in turn, with these numbers of failures: fingerprint not compared, 4; date not compared, 4; an entry not used up, 1; the candidate's hash not compared, 1.
- **(b) Production path?** Yes. The tests call `screen_creates`, `match_existing` and `parse_existing` on contracts the real reader builds from a synthetic ledger, with a real staging store.
- **(c) Fixture includes the fault?** Yes. `test_an_occurrence_with_a_fact_of_no_or_another_entry_is_refused` has the booked entry, a valid bookmark and, in half its cases, the older copy with the same ID from the reviewer's reproduction. It first shows that the untouched contract gives the finding. With the check switched off, each of its four documents parsed and the screen returned no queue reason, so each really does hide the entry.

Many of the 49 are red only because the contract gained fields. Those that show the defects themselves are the `..._is_no_finding` cases, the destination-leg case and the two calendar cases.

`World.screen_with` passes `unapplied` only if the store has `first_unapplied`, so that on the base the cases fail on what the screen finds and not on a missing method. `test_the_screen_cannot_be_asked_without_the_lines_not_applied` checks that the argument is required.

## Gate
`./engine/nox.sh gate` is green on this patch: fmt, lint, types, 3585 tests on Python 3.14, licences, typos, docs. The 15 `live_paperless` tests are deselected there and were not run. The three changed test files other than `test_match_existing.py` also ran on every interpreter of nox's `test` session, during the switch-off runs only.

My first gate run failed on `types`, `test` and `licences`, because the sandbox blocked PyPI. The green run is the same tree with PyPI allowed.

`run-verify.sh` ran with `PDCA_BUNDLE` set to my output directory and `PDCA_DEPS_STAMP` to a copy of the stamp in the temp directory, because the instance root is read-only for Do.

Nothing was committed, so the target's commit hook itself did not run. I ran its secret scan (`gitleaks stdin`, the installed version) over each changed file by hand: exit 0 for all ten.

## Found on the way, out of scope (worth an issue)
From round 1, not re-examined: `_corpus_row` calls `_whole_cents` (`reader.py` base:884-896) with no size limit, so a plugin posting such as `1E+999999999` in a two-posting `*` entry on a source account makes `reader.read` hang. The new test flags its entry `!` to avoid it.

## For publish
The commit message and PR body carry `Fixes #316`. "A transfer is booked once" is a hard rule, so this is NEEDS-HUMAN at sign-off. Nothing was committed, pushed or opened.
