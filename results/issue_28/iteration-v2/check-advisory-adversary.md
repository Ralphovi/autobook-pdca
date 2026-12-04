# Adversarial review: issue 28 / bill-matcher (iteration 2)

**Result:** I could not refute the fix. I tried to break the evidence, the fix and the verdict. One finding needs a human decision about the design; I found no implementation defect.

## Evidence (red→green)

- `gate-logs/C4-verify.log:2081-2137`: all 53 tests in `tests/test_bill_matcher.py` fail on the reverted tree. Each fails inside the test body with `AttributeError` (e.g. `bill_matcher.BankRow` at `tests/test_bill_matcher.py:78`), with no setup or collection errors. The 5 tests that pass in the red leg are all in `tests/test_skeleton.py`. So the "53 of 58" figure is a real red and not a partial one.
- The tests use the production code: they call `bill_matcher.match_batch` against #27's `FakePaperless`, through a delegating `RecordingReader` (`tests/test_bill_matcher.py:99-136`). I found no copy of the logic in the tests.
- The mixed-batch test asserts literal values first (`tests/test_bill_matcher.py:394-414`). It then shuffles three things over 25 seeds: the rows, the list the fake is built from, and each query's answer through the wrapper (`:418-424`). Shuffling the answer matters because the fake returns bills in id order. The chain case (`:373-374`, `:410-411`) would fail a greedy matcher.
- Two assertions could have passed for the wrong reason; neither does. The query-range assertion uses an asymmetric window (`before=3, after=7`), rows out of date order, and boundary documents one day inside and one day outside the range (`tests/test_bill_matcher.py:494-523`). So swapping `before` and `after` in `bill_matcher.py:353-354` would turn it red.

## Fix

These attempts did not break it:
- **Window bounds near the date limits.** `_shifted` (`src/autobook/pipeline/bill_matcher.py:320-327`) holds them within `date.min` and `date.max`. This closes the overflow finding from iteration 1.
- **A document retyped between the two queries.** Both forms and their checksum group are dropped (`:234-249`), which only fails to link. This closes the iteration-1 finding that one retyped document aborted the whole batch.
- **Already-linked ids.** A copy of a linked document is dropped with its group (`:247`). An id that is not an `int` is refused (`:252-257`).
- **Key collisions.** Two rows with the same key are refused (`:307`). Keys `1` and `True` count as the same key, which is harmless.
- **Currency case.** `eur` against `EUR` gives `none`, which only fails to link.
- **Correspondent with an empty association set.** This gives `weak`, as the brief requires.
- **Personal data in errors.** Error messages name the field and never a merchant token (`:58-59`).

The one finding:

- NEEDS-HUMAN [human] — **Copies of one invoice that disagree are still resolved by taking the lowest id.** `src/autobook/pipeline/bill_matcher.py:241-248` keeps the lowest document id in a checksum group without checking that the copies agree on kind, total or currency. Concrete case, which I ran against the target: doc 7 (typed as a bill) and doc 8 (the same `original_checksum`, typed as a credit note), with an `out` row and an `in` row of 40.00 EUR each. The result is `out → ("linked", 7, 1)`, `in → ("none", None, 0)`.
  - The same happens with totals. Doc 9 (4100, a misread total) and doc 10 (4000, the same checksum) let a 41.00 EUR row link the misread copy, while the corrected copy is silently dropped.
  - The patch's own reasoning for a single document returned differently by the two queries (`:232-233`: "Keeping either form would let order decide … Dropping its checksum groups can only fail to link") applies here too. The difference is that the lowest id decides rather than the order.
  - `tests/test_bill_matcher.py:497-498,524` deliberately locks in that a lower-id credit note wins over a higher-id bill copy.
  - This follows brief rule 1 to the letter ("keeping the lowest document id"), so it is not a builder slip. The question for a human is whether rule 1 should also drop a checksum group whose members disagree on kind, total or currency. That would match the invariant that a duplicate document "can only fail to link". Deferring it to #43 or to staging is also acceptable.

## Verdict

- The gates are green, and I checked them against their logs. The T2 claim "security-relevant paths touched and the threat model updated" (`gate-logs/T2-threat-model.log`) holds up. `.oss-scanner/threat_model.md` now marks the matcher as built and lists rule 1's out-of-batch residual under *Known gaps*, deferred to staging. That closes the iteration-1 T2 finding.
- I found no claim in `check-gates.json` that the evidence does not support. Against the rubric:
  - **Documents:** no amount, date or account is changed by a link, and `RowMatch` carries only the key and the three doc fields (`:172-183`).
  - **Abstention:** a weak candidate counts toward ambiguity.
  - **Money:** amounts are integer cents only.
  - **Boundary:** no `beancount` or `autobook.book` import.

  I raise nothing under any of these.
- Minor, not filed: `match_batch` checks for duplicate row keys only after both reader queries, because the check lives in `match_bills` (`:307`, `:372`). Bad input is still refused, just after the I/O, and no ledger is touched.

<!-- pdca:leaf-complete -->
