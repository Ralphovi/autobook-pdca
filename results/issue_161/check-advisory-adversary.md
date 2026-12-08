# Adversarial review: issue_161 (balance-chain-full), iteration 3

**Verdict: not refuted.** I tried to break the evidence, the fix and the reviewer's likely claims, and found no failing case. The findings below are notes on claims that go too far and on tests that cannot see some behaviour. None is a defect the builder can fix by rebuilding.

## The evidence
- **Green leg re-run.** `tests/test_balance_chain.py` and `tests/test_admission.py` give `361 passed` against `$PDCA_TARGET/src`.
- **Red leg re-run independently.** I extracted `git archive HEAD src` (the folded base) into the sandbox and ran the same modules against it: `51 failed, 310 passed`. This matches `gate-logs/C4-verify.log`.
  - Every failure is an ordinary assertion failure on child 1's split-boundary reasons: "earlier than an admitted statement" (11), "periodless sources not supported yet" (21), "closing balance after period end not supported yet" (2), and missing `balance_conflict` holds.
  - There are no import or collection errors.
  - The tests drive `autobook propose` through `World.propose`, which is the production path, not a re-implementation.

## The fix: mutation attack on `src/autobook/pipeline/admission.py`
I ran 24 single-point mutants against a copy in the sandbox. 20 are killed. I checked all 4 survivors and each behaves identically to the real code on every reachable input, so none is a test gap that matters:
- **`retry-once` survives** (`src/autobook/pipeline/admission.py:265-271`): the loop is cut to one pass. **`retry-reason-any`** (`:269`) also survives: it retries every rejected file instead of only "previous statement not admitted".
  - Under D1, a retry can never admit a file. The call is sorted by last covered day (`:214-228`, `statement_source.py:442-449`). A file that is sorted later and fills the gap before file X must start before X and end after X, so it covers X's whole range. X is then rejected "overlaps an admitted statement" (`:925-932`).
  - So "until a pass admits none" cannot be observed today. The only visible effect is the changed reason, and the test of criterion 2 pins that.
  - Not a defect. #31 should add a test where a retry actually admits a file once D1 is replaced.
- **`contradicting-sameday` survives** (`:625-626`). Without the early return, a same-date balance would raise the hold id `balance_conflict:R::R,X`. `_scan` (`:430-432`) already wrote that same id, and `Store.hold` uses `INSERT OR IGNORE`, so the result is identical.
- **`withdraw-scan-off` survives** (`:299`). After `_all_or_none` withdraws the statements of a periodless source that is starting its chain, that source has no admitted rows. `_scan_covered` therefore builds no views and scans nothing. The line is effectively dead unless the same identity was admitted under another source name. It is harmless.
- **`pl-newkeys-first-off` survives** (`:1062-1063`). A periodless source with no admitted statement has no staged keys: `withdraw` removes its `proposals` rows and nothing else stages lines. Harmless.
- **The 20 killed mutants** cover:
  - the pair scan over admitted coverage, for the earlier neighbour, the later one and the periodless exclusion;
  - all-or-none, including the unattributed-file case and the investment flag;
  - the missing-statement rule: its one-day boundary and that it runs per currency;
  - the periodless rules: `<=` order and early line, `coverage_start`, other currency;
  - the mode gate, the rechecks, pairs between admitted balances, own check before the pairs, and anchors dated after their period.

## Specific attacks that did not land
- **Order of `store.admit` and `store.recheck`.** Both run in the one `BEGIN IMMEDIATE` transaction (`:340-342`), and the test asserts this.
- **The `assert again is not None` at `:1022`.** It cannot fire. Every recheck pair runs from an anchor to its statement, both in `stated`. A covered interval implies that every neighbouring pair between them is covered, and agreement adds up, so if no neighbouring pair disagrees the recheck passes.
- **A passed record turning `not_possible`.** I found no input that does it. A new anchor between a passed statement and its anchor would have to lie on days that are already covered, so D1 rejects it.
- **`withdraw` leaving orphans** (`staging.py:465-478`). It deletes the `proposals`, `statement_lines` and `statements` rows. `staged_keys` reads only `proposals`, so no "bank ID already staged" rejection can follow.
- **Holds left by the first pass when a retried file is later admitted.** This cannot happen. Coverage only grows within a call, so a balance that contradicts admitted coverage in pass 1 still contradicts it in the retry.

## Claims I think are unwarranted
- NEEDS-HUMAN [human] — **The brief's invariant goes further than the code, and further than 0005.** The brief says "the order in which statements are handed over never changes what is finally admitted or how each check is recorded". That holds only for statements that agree with each other.
  - Concrete case, checked through `autobook propose`: `JAN` (985.00) and `BADFEB = st("20260201","20260228","900.00", line("20260203","-20.00"))`, handed over in separate calls.
    - In the order JAN, BADFEB: JAN is admitted, and BADFEB is rejected "lines do not reconcile with the previous statement's closing balance" with **0 holds** (`admission.py:996-998`).
    - In the order BADFEB, JAN: BADFEB is admitted, and JAN is rejected "does not reconcile with an admitted statement" with **1 `balance_conflict` hold** (`admission.py:1006-1018`).
  - 0005 allows exactly this: `docs/design/proposals/draft/0005-beancount-ledger.md:565` ("either statement may be the wrong one") and `:605` (the own check runs first, with no hold).
  - The permutation test (`tests/test_balance_chain.py:156-168`) uses only consistent data, so it cannot establish the general claim. The second half of the invariant does hold in both orders: no two contradicting balances both stand.
  - The human should not read "order-independent" into the PR. The PR text and the reviewer's verdict should limit it to consistent statements, or state the asymmetry: the source is held in one order and not in the other.
- **Criterion 5 conformance (to note at publish, not a rebuild item).** Besides the two rejection cases criterion 5 names, the patch also deletes child 1's `balance-after-period-end` case ("closing balance after period end not supported yet"). It sat at `tests/test_admission.py:904` on the base, between `balance-before-start` (`:899-903`) and `correct-action` (`:904`) in the patched file.
  - Criterion 1's "later as-of date" requires removing it, so the removal is right.
  - But the brief says "No other child-1 assertion changes". The PR body (T4 is deferred to publish) has to list this third removal along with the two named ones.

<!-- pdca:leaf-complete -->
