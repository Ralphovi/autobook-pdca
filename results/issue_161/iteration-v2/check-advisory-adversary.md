# Adversarial review — issue #161 (balance-chain-full), iteration 2

**Evidence re-run.** I ran the tests in a scratch copy of `$PDCA_TARGET`. With the patch, `tests/test_admission.py` and `tests/test_balance_chain.py` give 359 passed. With only `src/` reverted, they give 49 failed and 310 passed. That matches `gate-logs/C4-verify.log`. The red leg fails as plain assertions (split-boundary reasons such as "earlier than an admitted statement" and "periodless sources not supported yet"), not as import errors. The tests drive the real `autobook propose` path (`World.propose`), not a copy of production logic.

**Mutation attack.** I ran 19 hand-written mutants of `src/autobook/pipeline/admission.py` and `src/autobook/staging.py` against the two modules. 15 were killed. Among them were the three that survived iteration 1: `_anchors = list(self.stated)` at :580, `carrying = list(parts)` at :552, and `if True` at :564. Also killed: no retry, no all-or-none, no investment flag, no rechecks, the pair rule off, either side of `contradicting` removed, the periodless scan exclusion off, and `_same_modes` removed. Two survivors are equivalent mutants: withdrawing the statement's own holds (an admitted statement has none), and skipping the first periodless statement's `_new_keys` (nothing is staged for the source yet). The third survivor is the dead `_scan_covered` call after `withdraw` (:299, which compares nothing for the withdrawn statement's own source). The fourth survivor is below.

**Order-independence attack.** I built a consistent five-statement chain: a later as-of balance, a statement with no balance, and an anchor reached across it. I handed it over in all 120 orders, both as one call each and as repeated single-file calls (240 runs). All 240 ended in the same admitted set, the same records and no hold. I could not break the invariant with consistent data.

## Findings

- NEEDS-HUMAN [impl] — **No test pins the one-day boundary of coverage runs** (`src/autobook/pipeline/admission.py:555`). Mutating `first <= runs[-1][1] + 1` to `+ 2`, which bridges a single uncovered day, passes all 359 tests. Concrete case: admit `st("20260201","20260228","965.00", line("20260203","-20.00"))`, then `st("20260101","20260130","985.00", line("20260105","-15.00"))`, so 31 January is uncovered. Production correctly records February `not_possible`/`uncovered_day`. The mutant records `passed`, anchored on January with opening 98500, across a day no statement covers. That is the silent wrong record the brief's invariant exists to prevent. I checked both outcomes. Add this case to `tests/test_balance_chain.py`. The production code is correct today.
- NEEDS-HUMAN [human] — **The brief's invariant "the order in which statements are handed over never changes what is finally admitted" holds only for consistent statements** (`src/autobook/pipeline/admission.py:987-999`). Concrete case: `JAN` (985.00) and a February statement whose -20.00 line implies 965.00 but which states 970.00.
  - January first: JAN is admitted, and February is rejected "lines do not reconcile…" with **no hold**.
  - February first: February is admitted (`no_predecessor`), and the correct JAN is rejected "does not reconcile with an admitted statement" with 1 `balance_conflict` hold.

  This follows 0005 §5: a failed own check gives no hold, a failed pair holds. The hold blocks booking, so nothing is silently wrong. But the brief's claim and its self-test are broader than what the code (or the spec) does, and the test at `tests/test_balance_chain.py:146-158` only covers consistent data. A human should decide whether to narrow the brief's wording or keep the spec's asymmetry.
- NEEDS-HUMAN [human] — **The pair scan of a rejected file names only the nearest contradicted balance** (`src/autobook/pipeline/admission.py:627-632`). 0005 says it compares "with every admitted end-of-day closing balance" (`docs/design/proposals/draft/0005-beancount-ledger.md:584`). In the fixture at `tests/test_balance_chain.py:309`, R (80.00 on 15 February) contradicts both FIRST_TEN (expected 95.00) and NEXT_TEN (94 − 80 ≠ −1). The test at :324 pins exactly one hold, naming FIRST_TEN only. The source is held either way, so booking is not affected; the only difference is which statements the hold names for the user. The threat-model diff documents "nearest" as a deliberate choice. A human should decide whether 0005's "every" or the code gives way. Severity is low.
- **Criterion 5 note (for the PR body, not a code defect).** The patch also removes a third child-1 case, `"balance-after-period-end"` (`tests/test_admission.py:905` on the base, "closing balance after period end not supported yet"). Criterion 5 does not list it, and it says "No other child-1 assertion changes". Removing it is justified: the later-as-of rule is this child's scope, and the matching 0005 text is removed in the same diff. But T4 is deferred, so the PR body must list this case along with the two the brief names.

## Attempted, could not refute

- The retry: it stops once a pass admits nothing, and a hold a missing-statement file raises in pass 1 cannot let it in on retry, because the pair rule covers a superset.
- All-or-none withdrawal: the hold deletion is limited to holds naming the withdrawn checksum but raised by another file, and a withdrawn periodless statement has no rechecks to undo.
- `assert again is not None` at :1003: the neighbouring-pair agreement adds up across the interval, so I found no input that crashes it.
- Exit 3 with nothing written: tested, and a mutant was killed.
- The two-currency views and the per-currency line filter.
- The periodless order, early-line, link and same-date rules.

Interleaved EUR and USD months on one source can leave a EUR gap that can never be filled. That comes from D1's per-source overlap (#31) and is out of scope, so I have not filed it.

**Gates.** C4-ci, C4-verify and C4-testenv-collect pass. I reproduced C4-verify independently. T4 is deferred until publish.

<!-- pdca:leaf-complete -->
