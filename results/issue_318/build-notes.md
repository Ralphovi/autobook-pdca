# Build notes: correlator-screen-follows-bookmark (#318, also `Fixes #316`), round 4

Base: `57a9443`. "base:N" is the line on the target branch before the patch, "new:N" the line after it.

I started from the round 3 patch (`iteration-v3/patch.diff`). The bookmark rule, the staging read and the #316 fix are unchanged from it. This round changes how the `existing` contract is checked.

## What this round changes

**The finding.** The parser compared an occurrence with `ids` by the sign of one posting, not of the net movement. So all three facts of an older copy with the same ID could stand in for a later credit. That hid the finding and left the second side eligible to book.

**The cause.** The contract states some facts twice, and rounds 1 to 3 each compared a few more of them. I reproduced the finding on round 3's code, then changed every fact in ten documents the reader had built, one at a time and in pairs. Round 3's code also accepted these false documents, and each lost the finding:
- an occurrence left out (in all ten);
- a wrong count or movement of an entry in transit (in four of the ten).

**The fix** (`src/autobook/contracts.py`):
- `occurrences(ids, window)` (new:585) is now the only definition of what a screen window holds, by exact net movement. The reader builds the section with it (`reader.py` base:300, new:308), and the contract refuses any other list (base:715-718, new:822-825). The reader's own `_screen` (base:1100-1120) is gone.
- `_in_transit_as_listed` (new:848) refuses a count or a movement in transit that the entries listed in the document contradict.
- `_entry_of_each_hash` (new:832) refuses one content hash on two different entries, or two hashes for the same entry. The hash covers every field, so neither can be true.
- `exact_sum` and its context (new:1040, new:148) moved here from `reader.py` (base:977-999, base:901-916), because the contract may not import the reader. The arithmetic is unchanged.

**Result.** I ran the same changes again: 4,115 single and 41,360 paired ones. Two kinds are still accepted and lose the finding, and nothing in the document contradicts either:
- a later `through_date`, which is the directive's own statement;
- an entry missing from `ids` that is also not counted.

Those documents list each entry of the searched account a second time, under `settlement`. Without that, a few more pairs of false facts that agree with each other are accepted. The next section names what they rest on.

**The stricter contract does not refuse the reader's own answers.** In 3,000 random ledgers, half of them with numbers only a plugin can produce, the contract never refused the reader's answer. (71 requests failed on a sum of more than 100 digits, as they do on the base.) `screen` was the same as the base's code gives, and every balance and movement matched a separate exact calculation. The checks add about 0.1 s for 20,000 entries and 500 lines.

## What is still the reader's word
The threat model now says this too.
- **The content hash of an entry.** If the document lists the entry only in `ids`, a wrong hash given there and in the occurrence is accepted.
- **The ledger's balance**, since the document does not list every entry.
- **Which entries have an ID**, and an entry in transit that no section lists.

## Ruled out
- **Only replacing the sign test with a net sum.** That is about 5 lines in round 3's `_may_occur`, plus the same move of `exact_sum` (41 lines). It closes the reported case and leaves the others above open.
- **Computing the content hash again in the contract.** This needs a second version of `book/identity.py` base:64-121 (58 lines, perhaps 15 on the contract's own classes) that must stay byte-identical. It also has to join account paths, which `contracts.py` base:25-27 and ch.5 base:96-99 rule out. The base test at `tests/ledger/test_existing.py` base:1019-1034 expects an entry with a `:` inside an account component to parse with its hash unchanged.
- **Letting the screen compute the occurrences and ignore the `screen` section** (one line in `screen_creates`). A wrong section would then go unnoticed, and proposal 0005 §4.4 would describe a section nobody reads.
- **Comparing `loaded_in_transit` with `ids` only.** I built this first. A hand-written entry is not in `ids`, so a document that listed it under `settlement` could still contradict itself and hide the finding. Hence the comparison with every listed entry.

## The whole patch

| Where | base | new | What |
|---|---|---|---|
| `pipeline/correlator.py` `_in_window` | 229 | 230 | #316: the window is cut to the calendar by `_window` |
| `_bookmark` | 243 | 244 | takes account and currency, so search and screen share it (caller 154, 155) |
| `_accounted_for` | 252 | 265 | split out of `_evidenced` |
| `_unchanged` | – | 271 | the brief's three conditions; a missing fact gives False |
| `screen_creates` | 522 | 551 | required argument `unapplied`; uses the bookmark of the **searched** account (607) |
| `_findings` | 618 | 662 | `held or not (claimed or marked)` |
| `staging.py` `first_unapplied` | after 881 | 883 | the earliest line that is not `applied`, per account and currency |
| `book/reader.py` `existing` | 284, 307 | 278, 315 | content hash in `ids`; the facts per bookmark |
| `_with_loaded`, `_carriers`, `_moved_cents` | after 1318 | 1267, 1301, 1322 | balance, count and movement; `None` where not exact in cents |
| `contracts.py` version | 115 | 120 | 3 to 4 |
| `ExistingEntry.posted` | after 424 | 449 | the numbers posted to one account and currency |
| `ExistingId.content_hash` | 446 | 493 | new field |
| `Occurrence.date` | 525 | 566 | new field |
| `InTransit`, `Bookmark.loaded_*` | 591 | 653, 699 | new facts per bookmark |
| candidate's claim key | 701, 713 | 804, 817 | an ID must also have the listed entry's hash |
| wire keys, parsing, writing | 1074, 1090, 1092, 1243, 1265, 1297, 1328, 1356 | 1275, 1291, 1293, 1447, 1471, 1511, 1543, 1572 | the new fields |

Tests: `tests/test_transfer_screen.py` (the brief's), `tests/test_match_existing.py` (case 6), and the contract's own in `tests/ledger/test_existing.py` and `tests/ledger/test_existing_bookmarks.py`.

Documents:
- ch.5: base:122, 134, 140, 151, 170, 185, after 191, 204, 215, 244 and 935-938.
- `.oss-scanner/threat_model.md`: base:410-428.

## The hard hold
The specification's table (*Searches and screens*) does not name this case: an entry an `unverified` row claims stays a finding with the hard hold, whatever its date (0005 §8.2).

## Judgement calls for sign-off
1. **The balance is the account's own postings, not its sub-accounts'**, like the searches and the screen. Beancount's `balance` includes sub-accounts, and the design does not say which the bookmark means. If the writer (#274) records the other one, the entry normally counts, which is the safe side.
2. **Integer cents, `null` otherwise.** A part of a cent is reported as missing, so the entry counts.
3. **An entry named by both its ID and its hash** is summed once, under the first.
4. **A copied entry** dated on or before the bookmark is left out like any other. The specification puts the one-entry condition on claims only.
5. **An account that is no source** has no valid bookmark, so its entries always count.
6. **The contract is stricter for everyone.** It also refuses the right occurrences in another order. The reader builds every contract in this repository, so nothing else is affected.

## Residual risk, from the rule itself
- `in_transit` is believed as written. A directive whose balances agree with the ledger but that omits a counterpart posting hides that entry (#274).
- Changes that leave the balance as it was are not seen: amounts that cancel out, a `pad` that absorbs an added entry, or an entry in transit moved past the bookmark while another of the same amount is added. The threat model names the first two. I did not tighten the rule, since it is the specification's.

## Refuting the test
- **(a) Genuine red? Yes.** `run-verify.sh`: all 417 tests pass with the patch, and 71 fail with only the production code reverted, 23 of them in `tests/test_transfer_screen.py`. None is an import or setup error. On round 3's contract and reader, this round's new and changed cases fail (30), the reviewer's case among them. I also broke the new code in 53 places, one at a time. One break went unnoticed: a balance too large to add up. I added a case for it, and now every break fails a test.
- **(b) Production path? Yes.** The tests call `screen_creates`, `match_existing` and `parse_existing` on contracts the real reader builds from a synthetic ledger, with a real staging store.
- **(c) Fixture includes the fault? Yes.** `test_an_occurrence_that_the_entries_in_ids_contradict_is_refused` has the booked entry, a valid bookmark and the reviewer's older copy (net debit with a positive split). It first shows that the untouched document gives the finding.

Many of the 71 are red only because the contract gained fields. The defects themselves show in the `..._is_no_finding` cases, the destination-leg case and the two calendar cases.

`World.screen_with` passes `unapplied` only if the store has `first_unapplied`, so on the base the cases fail on what the screen finds, not on a missing method. `test_the_screen_cannot_be_asked_without_the_lines_not_applied` checks that the argument is required.

## Gate
- `./engine/nox.sh gate` is green on the final tree: fmt, lint, types, 3,607 tests on Python 3.14, licences, typos, docs. My first run this round failed on `typos` (a German word in a new test), which I fixed.
- The four changed test files and `tests/test_import_boundary.py` also pass on Python 3.11, 3.12 and 3.13.
- The 15 `live_paperless` tests are deselected there and were not run.
- `run-verify.sh` ran with `PDCA_BUNDLE` set to my output directory and `PDCA_DEPS_STAMP` to a copy in the temp directory, because the instance root is read-only for Do.
- Nothing was committed, so the target's commit hook did not run. I ran its secret scan (`gitleaks stdin`) over each of the ten files by hand: clean.

## Found on the way, not changed
- **Worth an issue** (found in round 1; this time I only read the code again): `_corpus_row` calls `_whole_cents` (`reader.py` base:884) with no size limit. A plugin posting such as `1E+999999999` in a two-posting `*` entry on a source account makes `reader.read` hang.
- **Draft proposal 0005, line 1471**, still says that in §7's screen only a validated claim hides an entry. The merged specification adds the bookmark. The brief limits the documents to ch.5 and the threat model.

## For publish
The commit message and the PR body carry `Fixes #316`. "A transfer is booked once" is a hard rule, so this is NEEDS-HUMAN at sign-off. Nothing was committed, pushed or opened.
