# Build notes: issue 298, amount-independent transfer screen

Base: the integration tip in the worktree, `f1ee57c` (carries #36 and #297). Line numbers
below are post-patch unless marked "base".

## Changes

`src/autobook/pipeline/correlator.py`
- `:6-11` module docstring: the screen is built. `:19`, `:24-30` imports. `:37-44` `__all__`.
- `:473-504` result types. `ScreenFinding(occurrence, held)`, `ScreenedAccount(window,
  findings)`, `ScreenedRow(accounts)` with a derived `queue_reason`. A row that is not
  screened has no result; a screened row with nothing found has empty tuples.
- `:507-519` `screen_windows`: one window per distinct need.
- `:522-574` `screen_creates`: the signature the brief names.
- `:577-580` `_creates`: only rows with `outcome == "create"`.
- `:583-599` `_screened`: reuses `_window` (base `:376-381`, calendar clamp) and
  `_movements` (base `:384-392`, legs summed per account). Own accounts are passed as path
  tuples, as `_Chart.own` has them (`review_parser.py:402-406`).
- `:602-620` `_findings`: origin, hold and validated claim.

`src/autobook/staging.py:868-881` `validated_claims()`, next to `claims()` (`:845`).
`claims()` is unchanged.

`docs/design/architecture/05-building-block-view.md:841-844` and `:929-938`;
`09-build-order-and-roadmap.md:49`.

`tests/test_transfer_screen.py`: new, 48 cases.

## Choices to check at sign-off

1. **An `unverified` claim beats a validated one.** If an `applied` row validly claims an
   entry and an `unverified` row claims it too, the create is held (`:619`). The brief
   does not say which wins. §8.2 says no approval overrides the hard hold, so I took the
   side that queues. Test variant: `beside a validated claim`.
2. **The origin rule comes before the hold.** An entry created from a line of the searched
   account is no finding, even if its row is `unverified`, so that window does not hold
   it. The brief's *What counts as a finding* and 0005 §7 ("another account's line") read
   this way. 5b's "as the row that created it" is covered for a creator seen from any
   other account. If you want the hold to apply there too, move the `continue` below the
   `held` line and add `and not held` to it.
3. **The hold covers only what the screen finds.** An edit that moves the entry out of the
   window, or a removed ID, releases it. Marked `deferred: #302, #38` (`:560-562`), as
   #36 does for its own hold. No row can be `unverified` before #38.
4. **A window must match exactly.** A wider answered window is refused as missing.
   `Occurrence` has no date (`contracts.py`, `class Occurrence`), so the pipeline cannot
   cut a wider answer back to ±5 days, as `_in_window` does for searches.
5. **The brief's open question stands.** A second same-direction booking to an unimported
   own account within five days is always queued, as no line there can claim the first.

## Ruled out

- Screening inside `correlate_transfers`: rejected in the brief (apply needs it alone).
- Returning contract `ScreenResult` objects: they have no place for the hold mark, and a
  side set of held IDs would let the two drift apart.
- Filtering `applied_hash IS NULL` in the correlator: a NULL hash can hide nothing, so the
  read leaves it out and its rows stay typed `str`.

## Evidence

Runner: `engine/nox.sh` (`nox -s test-3.14` for the single module, `nox -s gate` for all).
- Full gate: exit 0. fmt, lint, mypy, 3519 tests, licences, typos and docs all passed.
- gitleaks over the five touched files: no leaks.
- I did not run `run-verify.sh` itself: its dependency stamp lives in the instance venv,
  which is read-only for me. I did its two legs by hand with `git apply -R` on the `src/`
  and `docs/` hunks.

### Refuting the test

**(a) Genuine red?** Yes. With `src/` and `docs/` reverted: 48 failed. Restored: 48
passed. The failures are `AttributeError` in the test bodies (on
`correlator.screen_windows`, reached just before `screen_creates`, and on
`Store.validated_claims` in the one store test).

Red only by a missing name says little about each rule, so I also broke the rules one at
a time. All of these fail at least one case: origin exclusion removed; origin compared
with the create's source; unknown origin skipped; validated claim beating the hold; copy
hidden by a claim; hold by ID only; claim ignoring hash, currency or account; zero legs
screened; source account not screened; queued rows screened; windows not deduplicated;
the staging read taking any status.

The first run had one survivor: removing the origin exclusion left everything green. A
creating row's own validated claim hid its entry in every fixture, which masked the rule.
`test_the_origin_alone_leaves_out_an_entry_of_the_searched_accounts_line` (edited entry,
and NULL hash, which is every entry until #38) closes it.

**(b) Production path?** Yes. The real `correlate_transfers`, `screen_windows` and
`screen_creates`; the `existing` and `coa` contracts from `reader.read` over a synthetic
ledger; a real staging store with `admit`, `claims`, `proposals`, `validated_claims`.
`status`, `disposition`, `matched_entry`, `applied_entry` and `applied_hash` are set with
SQL, since no method writes all of them (`applied_hash` has no writer until #38).

**(c) Fixture includes the fault?** Yes. Case 1 is the failing input itself: A's -105
booked as +105 to B, then B's +98 comes out of the real pairing pass as `create`. Each
"does not queue" case holds the entry that must be ignored, and the "does not hide" cases
hold the claim that must not count.

## Not verified

Nothing calls the screen yet (#232, #38), so there is no end-to-end run from
`autobook propose`. That is outside this slice.
