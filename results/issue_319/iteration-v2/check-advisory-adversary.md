# Adversarial review: propose-classifies-pending-rows (round 2)

**I could not refute the fix: no input I tried made the shipped code do the wrong thing.** The evidence has three gaps. In each, I broke the code on purpose in a scratch copy and the full suite still passed (3153 tests, Python 3.14).

## Findings

- NEEDS-HUMAN [impl] — `src/autobook/pipeline/disposition.py:181`: no test classifies an incoming line. Every classified line in `tests/test_propose_classify.py` has a negative amount. With `sign` fixed to `"out"`, all 3153 tests pass. With that change, a +30.00 `BUNDLE COVER` line gets splits that sum to +3000 instead of -3000, which breaks success criterion 1 ("summing to minus the line's amount"). A rule with `sign = "out"` also books a +5.00 refund, and kNN books a +4.00 line from the history of outgoing payments. The shipped code is right in all three cases (probed). Add an incoming line decided by a split rule, and one that a `sign = "out"` rule must not decide.
- NEEDS-HUMAN [impl] — `src/autobook/staging.py:860`: no test checks that only **admitted** statements add a currency, as the brief's hold 2 requires. With `status = 'admitted'` removed from the `statement_currency` query, all 3153 tests pass. Concrete case: a USD statement for the EUR account `Assets:Checking` is rejected ("currency not declared by the ledger account") and recorded with `statement_currency = USD`. With the filter removed, the EUR line `GROCER ONE` is then queued as "the source account has more than one currency". One wrong file would hold every pending row of that account. The shipped code gives `create` (probed). Add that case. The `balance_currency` query at `src/autobook/staging.py:862` has the same filter; I did not test it separately.
- NEEDS-HUMAN [impl] — `src/autobook/config.py:195`: the `[knn]` limits and the version digest are only partly tested. Each of these changes alone passes all 3153 tests: (a) accepting a negative `max_distance`; (b) refusing `min_margin = 1` at `src/autobook/config.py:197`, although it is allowed and is the documented placeholder; (c) leaving `min_margin` out of the `classifier_version` digest at `src/autobook/pipeline/disposition.py:129`, although criterion 4 says the version differs after a threshold changes. `tests/test_propose_classify.py:462` changes `max_distance` only. The shipped code is right by reading. Add a negative distance to the faulty inputs, one accepted run with `0.0` and `1.0`, and a changed `min_margin`.

## Attempted, could not refute

- **Red to green.** Reproduced: 140 passed with the fix, and 64 failed / 76 passed with `src/` reverted, the same counts as `gate-logs/C4-verify.log`. The tests run the real `cli.main` and read staging with plain SQL.
- **Round 1 findings.** The tests now cover a refused input leaving an older store byte-identical, a changed split, a changed rule ID, declared and balance currencies, the order of the holds, a target known only from staging, and vote share against margin. Replacing the share with the margin now fails a test. The `confidence` exception is stated at `src/autobook/staging.py:1251` and in the threat model.
- **Revision comparison** (`src/autobook/staging.py:1264`). Disabling the `disposition` or the `method` comparison still passes the bundle and staging tests. I do not count this as a gap: with what the engine produces today, neither changes without another compared column changing too.
- **Closed standard error** (`tests/test_propose_classify.py:919`). The guard is real on Python 3.14, the gate's version: importing `disposition` at the top of `cli.py` makes it fail. On Python 3.13 with the same change it passes, because no library is left open at descriptor 2 there. A green run on 3.13 therefore does not show that this guard holds.
- **Unusual memos with kNN on.** Digits only, punctuation only, non-ASCII, an empty narration in the history and a 0.00 line all exit 0.
- **A removed source.** Two runs with changed rules kept the old proposal, and the row's revision rose once only. A row with no proposal got its first one and stayed queued.

## Observations, no action asked

- `src/autobook/pipeline/disposition.py:220` puts every disagreeing rule ID in `queue_reason`, with no limit. With 100 matching rules whose IDs are about 200 characters long, `review-file` refuses the whole queue (exit 2, the line is over 8192 bytes). This is far from a realistic rules file.
- `tests/test_staging.py:865` and `tests/test_staging.py:895` were changed, although the brief lists only `tests/test_skeleton.py` under "Tests also changed". Both edits follow from the required behaviour (a first classification raises the revision, and `propose` now sets a disposition). They do not hide a regression.

<!-- pdca:leaf-complete -->
