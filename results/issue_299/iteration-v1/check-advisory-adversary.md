# Adversarial review: issue 299 (advisory)

Verdict: the red→green evidence holds. The fix is refuted on one narrow point, a false refusal that contradicts G2. Several criteria the brief names are implemented but have no test.

I re-ran the proof in a scratch environment (Python 3.14, beancount 3.2+). `tests/test_review_candidates.py` gives 54 passed with the patch, and 51 failed / 3 passed with the same tests on the base source. Mutants and probes ran on scratch copies, not on the target. Each mutant named below survived alone against the six most related test modules (866 tests), and all seven together survived the rest of the suite too: 4475 passed, the same as the unmodified copy (`tests/test_import_boundary.py` left out, since my copy lacked files it needs).

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/decide.py:893`, `src/autobook/pipeline/correlator.py:774-783` (cause: `:249-250`): **`decide` refuses a legal `m` or confirming `a`, and gives a false reason.** `free_entries` returns `[]` as soon as *any other* content in the window is "unclear", so a clean entry is refused because of an unrelated duplicate. Both cases below were reproduced through the commands.
  - **On M:** entries `first` and `second`, lines SHOP ONE and SHOP TWO. `m` for SHOP ONE on `second` is recorded, then the user books an identical copy of `second`. A **new** review shows `first` on its own line. `m` for SHOP TWO on `first` exits 5 with "another row already claims the matched entry".
  - **On A:** the same happens with `a` confirming a match that `propose` had recorded. The other row's entry gained a copy, not this one's.
  - **Why it is wrong:** `first` resolves to one entry, has the fingerprint shown, passes the predicate, and no row claims it. That is all G2 asks (`docs/design/specs/review-file/v1.md`, G2). G2 also says it does *not* check that a match is the row's only candidate, since `apply` does. The "unclear → none" rule suits the automatic search, not an entry the user picked.
  - **Fix:** judge "unclear" only for the content of the entry being taken, and add this case as a test.

- NEEDS-HUMAN [impl] — `tests/test_review_candidates.py:611`, `:628`: **criterion 8 is only partly tested.** It requires that a *create* over a lost match is refused, and that giving the match up with `s` raises the `revision`. The module tests only `m`, `a` as a confirm, and `?`. Two mutants survive:
  - `_check_lost` (`src/autobook/pipeline/decide.py:839`) no longer refusing creates;
  - no new revision for `skip`/`reject` (`decide.py:929`).

  The shipped code does both correctly in my probes: `a` with `Expenses:Fun` typed over a lost match is refused, and `s` and `x` raise the revision. Add those as tests.

- NEEDS-HUMAN [impl] — `tests/test_review_candidates.py:516`, `:555`: **two parts of G2's new ledger check have no test.** Making `_Ledger.fits` always true (`decide.py:281`), or removing the `ledger.free` check (`decide.py:893`), leaves every test green. No test contains the message "the matched entry no longer fits the line". Neither mutant is equivalent:
  - **`fits`:** a bookmark written after the review now accounts for the entry; the confirm must be refused.
  - **`free`:** another row claims the entry by content hash, and the entry has since gained an `autobook-id`; `m` on it must be refused.

  `test_an_entry_another_row_claimed_since_is_refused` passes through the staging check `_check_claims` alone, so it is no evidence for the ledger half.

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:967`, `:1192`, `src/autobook/pipeline/correlator.py:898`: **three rules of what `review-file` shows have no test.** Each of these mutants also survives:
  - ignoring a proposed split's postings, so its own-account legs are never searched (R3: "summed per account and currency"). With a 4.00 leg to B, the entry found in B disappears from the review;
  - passing no validated claims to the transfer screen (the brief: "only a validated claim hides an entry");
  - `copies=False`, so the offered-match comment could recommend an `m` that G2 refuses (the spec's *A copy of the entry*).

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/review_file.py:1184`: **the review says "already in the ledger" of an entry that is not there.** `in_ledger` is true whenever no `m` line holds the match, which includes a *lost* match. Reproduced: `propose` matches a line, the user deletes the entry, and `review-file` prints "already in the ledger: typing an account and marking it a would book it twice" with no candidate line. Nothing would be booked twice, and `decide` refuses that `a` by G4 with a different reason. The brief also says this interim comment "goes". The command now has the ledger loaded, so it can tell a lost match from one the bookmark hides. For a lost match it should say to run `autobook propose`.

## For the sign-off, no action asked

- `check-gates.json`, row C4-verify: "610 of 1275 failed" overstates the evidence. `gate-logs/C4-verify.log` has 556 `SystemExit: 2` lines, and the base rejects the new `--config` option that the edited older tests now pass. The meaningful red is the 51 of 54 in the new module, which fail inside the test bodies. The 3 that pass on the base are the guards for criterion 13 and for criterion 14's empty queue.
- `tests/test_propose_classify.py:260` (`before_searches`) sets a review's `baselines` to `{}` with SQL. Ten call sites in `tests/test_fx_gate.py` and `tests/test_propose_typed_over.py` use it, for example `test_fx_gate.py:2392` and `:2447`, on withdrawn and replaced approvals. Those tests now cover reviews written before the upgrade, not the ones the command writes today.

## Attempted and not refuted

- A source account the ledger no longer opens; a rule that books into the source account itself.
- Narrations that are empty, 70,000 characters long, or hold control or bidirectional characters.
- Entries with a price, a second currency or sub-cent amounts; entries that share one `autobook-id`, identical or not.
- G3's exception over an own account and over an account the FX-leg gate holds: the comment and `decide` agreed.
- Creating over candidates whose entries were edited or deleted since the review.
- The store lock held while the ledger loads: `propose` already does the same.

<!-- pdca:leaf-complete -->
