# Adversarial review: issue 317, propose-again-with-typed-account

**Result: attempted to refute the evidence, the fix and the verdict; could not.** No
finding needs a human or another build round. Everything below ran on scratch copies of
`$PDCA_TARGET` with Python 3.14, beancount 3.2.3 and scikit-learn 1.10.0. The target was
only read.

## The evidence

- **Red to green reproduces.** On the pre-fix source all 235 tests of
  `tests/test_propose_typed_over.py` fail. With the patch all 235 pass. This agrees with
  `gate-logs/C4-verify.log`. The tests call `cli.main` and read staging with SQL, so they
  use the production path. Decisions that no review can show before #299 go through
  `decide.record` (`tests/test_propose_typed_over.py:173`), as the brief allows.
- **The red leg alone proves less than "235 of 235" suggests, but the gap is closed.** Many
  tests already fail at their first `propose`, so a full revert does not show that
  `decide.py` is tested. I reverted only that file: 40 tests fail. I also applied 31
  one-line mutations to `disposition.py`, `decide.py`, `staging.py` and `review_file.py`.
  The tests caught 30. The other one, in `_search`
  (`src/autobook/pipeline/disposition.py:825`), changes no behaviour: it only adds a
  condition that is always true there, because a matched line never has an amount of zero.
- **One small inaccuracy in the brief, no defect.** It says the cases fail "on assertions".
  In 18 of the 235 the red is a `TypeError` in the test body, for example
  `"saved" not in None` at `tests/test_propose_typed_over.py:846`. The cause is still the
  missing behaviour: the base leaves no record there.
- **Not checked:** the claim that the new cases are also red on round 4's code. That patch
  is not among my inputs. The mutations show that the new branches are tested, not what
  round 4 did.

## The fix

- **"No fact hides another" (`src/autobook/pipeline/disposition.py:1251`, `:1353`,
  `:1395`).** 6,600 random worlds: three sources in random order, approved, applied and
  pending counterparts, single accounts and splits. Adding an unrelated entry, or taking A
  out of the configuration, never removed a transfer fact. A second `propose` never changed
  anything. Switching the telling off changed no other row and no reservation.
- **A missing "pending transfer".** 5,924 more worlds against a separate check: an approved
  row that books X's line, or whose line X would book, must be named. It always was, also
  beside one or two entries, an unconfigured source and a closed account. (76 further cases
  were invalid: my own setup made a ledger that does not load.)
- **The entries told of (`src/autobook/pipeline/disposition.py:890`).** 2,000 worlds with up
  to four lines of one amount, several of them edited, and up to three entries. The reason
  was exactly what the brief's table gives, and no entry was matched twice or to an edit it
  does not move.
- **The record in `decide` (`src/autobook/pipeline/decide.py:423`, `:439`, `:705`).** 2,000
  random sequences of `a`, `s`, `x` and `?` on one review, with and without `shown`, with
  accounts typed over and typed back. `proposed`, `saved`, the count and `corrected_rows`
  were right after each step, and so was the next proposal. A proposed split that is edited
  in place and typed back also ends the edit.
- **Run time.** Each row that is told runs the pairing again
  (`src/autobook/pipeline/disposition.py:1270`). With 1,000 rows and 200 kept edits,
  `propose` takes about 1.0 s instead of 0.1 s, and the time grows linearly with the number
  of edits. No defect.

## The verdict

- **No unwarranted claim found in `check-gates.json`.** `T4-contribution` is deferred, not
  passed: `pr-description.md` does not exist yet. The known limits, and the gap to 0005
  §8.2 that #323 closes, still have to be put in the PR body.
- **Looked at and not raised, because the base does the same:** X stays a plain `create`
  where B's own line is already matched to an entry written by hand against another account.
  The pairing leaves out matched rows (`src/autobook/pipeline/correlator.py`, unchanged by
  this patch), and the brief limits the transfer facts to what the pairing and the screen
  say.
- The brief itself asks for the human's decision at sign-off on when `match_existing` is
  taken (*Impact & compatibility*). I found nothing that adds to that question.

<!-- pdca:leaf-complete -->
