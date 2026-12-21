# Adversarial review: issue 42 / rules-file-and-precedence

**Bottom line:** I could not refute the fix. I tried to break the evidence, the engine and the verdict. There is no NEEDS-HUMAN finding of either tag. Two small test gaps and one zero-amount edge case are below as plain notes, not rebuild items.

## The evidence: does red→green prove anything?

- `gate-logs/C4-verify.log`: in the red leg, all 165 `tests/test_rules.py` failures are `ModuleNotFoundError`. That is because `src/autobook/pipeline/rules.py` does not exist once the production hunks are reverted. The other 3 are the edited stub-pinning tests in `test_knn.py` and `test_skeleton.py`. So the red only shows that the module is missing. It says nothing about behaviour, which is how the brief's *Falsifiability* section designed it. To check that the tests actually pin behaviour, I mutated a scratch copy of `rules.py` (the target was not touched) and ran the suite against each mutant. I used a stand-in for scikit-learn, which my sandbox lacks. With it, 164 of 165 tests pass on the unmutated code. The 165th, `test_the_report_counts_knn_from_a_real_leave_one_out_query`, needs real scikit-learn; it is green in `gate-logs/C4-ci.log`. **28 of 30 mutants were killed**, including:
  - ignoring `priority` (`rules.py:681`);
  - letting the flag hold back tier 1 (`:647`);
  - letting a flagged kNN result be pre-marked (`:655`);
  - dropping the `not_auto` set (`:689`);
  - an exclusive close date (`:714`);
  - removing the currency check (`:717-718`), the source-account check (`:705-706`) or the clearing-account check (`:707-708`);
  - the negative-remainder check (`:763`);
  - a fixed sign for "in" lines (`:766`);
  - ignoring the flag on a trade line (`:797-798`);
  - dropping creditor-ID rules from the trade conflict check (`:642`);
  - letting split rules pass the trade conflict check (`:799`);
  - the mode mask (`:287`) and the owner check (`:285`);
  - `isinstance` for `mined_cutoff` (`:387`);
  - unsorted tier pairs and an always-true kNN comparison in the report (`:887`, `:877`).

  Both findings from the last round are now covered: split-vs-split disagreement (`tests/test_rules.py:305`) and kNN conflicts in the report (`tests/test_rules.py:578`, `:619`). The tests exercise the production module (`rules_module()` imported inside the test body), not a copy.

## Notes (not NEEDS-HUMAN)

- **Untested guard: a fixed split posting of zero cents.** `src/autobook/pipeline/rules.py:474` refuses `cents < 1`. The mutant `cents < 0`, which accepts `cents = 0`, **survives all 164 runnable tests**. The current code is correct, so this is a gap in the tests, not a wrong result. A one-line case in the criterion (6) strict-loading tests would pin it.
- **Untested: which trade rule is named when two match.** `src/autobook/pipeline/rules.py:808`: the mutant `trade[-1].id` survives. When two trade rules of one source match a line, nothing pins which one goes in `rule_id`. The docstring at `:589-590` promises the first in file order. This is cosmetic and affects no money.
- **A zero-amount remainder posting.** `src/autobook/pipeline/rules.py:761-777`: a template of a fixed 1250 plus a remainder, on a line of exactly 1250, gives the postings `[source −1250, A +1250, B 0]` with `pre_markable=True` (I checked this directly). The sum is exact and every amount is explicit, so no rubric money rule is broken, and criterion (3) only fails a *negative* remainder. Two effects follow, though:
  - a `0.00` posting gets booked;
  - if account B has since been closed, the row is queued `account-not-open` for an account that would receive nothing.

  Both are safe outcomes: a queue, or an exact zero. I am noting this, not refuting with it.

## Attacks that failed

- **Trade line vs. a lower-priority rule.** `src/autobook/pipeline/rules.py:634-643`: rule `hi` (priority 5) targets the clearing account and rule `lo` (priority 0) targets `Expenses:A`. The line is booked to clearing and `lo` is ignored. Criterion (7) does not mention priority. But 0005 §6 (`docs/design/proposals/draft/0005-beancount-ledger.md:838-840`) queues only for a rule "that would decide it otherwise", and a shadowed rule would not. So the behaviour is consistent with the design and is not a refutation.
- **Flag edge cases.** Tier 1 decides a flagged row (`rules.py:646-647`). A flagged row decided by a memo rule or by kNN is never pre-marked (`:650`, `:655`); I confirmed the kNN case directly. A flagged trade line is queued (`:797-798`). I found no route to a pre-marked flagged row below tier 1.
- **Leaking personal data.**
  - A pattern refusal names only the rule's position, id and field (I got `rule[1] (id "r"): match.pattern: does not start with ^`).
  - A TOML error gives only the line number.
  - The `repr` of `Classification` holds no account or amount.
  - A creditor ID cannot match `_SHOWN_KEY` (`:158`), so it is never quoted as an unknown key. A user-typed lower-case key name is echoed, which is the same style as `config.py`.
- **Not-a-regular-file inputs.** A FIFO with no writer, a directory or a character device is refused through `fstat` on the open descriptor (`rules.py:280-284`). The check and the read use the same descriptor, so the file cannot be swapped between them.

## The verdict

`check-gates.json` claims C4-verify proves "red without the fix, green with it". That is literally true, but the red is an import failure only. The mutation run above is what backs the claim that the tests pin behaviour, and it does back it. I found no `check-gates.json` claim that is unwarranted.

Attempted to refute: the red→green evidence, the flag and pre-mark gating, precedence and priority, split sums and signs, trade resolution and conflicts, the account checks, strict loading, the privacy refusal and the conflict report. I could not.

<!-- pdca:leaf-complete -->
