# Adversarial review: issue 172 (rejected-file scan order and attribution), round 3

Evidence re-run: I installed beancount, scikit-learn and pytest into a scratch venv and ran the patched `$PDCA_TARGET`. `tests/test_balance_chain.py` and `tests/test_admission.py` give 375 passed. The red leg is `gate-logs/C4-verify.log`: 7 of 69 fail with the production hunks reverted, each on the asserted outcome. The tests go through `world.propose` (the CLI), which is the production path, not a copy of it.

## What I tried that did not break it

- **Mutation testing.** I removed each part of `_scan_rejected` and of the malformed check in turn, on a copy in my scratch directory, and re-ran both test files:
  - the end-of-call `_scan`: 1 test fails (`the-same-day-admitted-after-it`);
  - the end-of-call `_scan_covered`: 11 fail;
  - the loop that writes the pair holds (`src/autobook/pipeline/admission.py:373-374`): 3 fail;
  - the detail rewrite (`admission.py:376-377`): 1 fails;
  - `not group.refused.malformed` (`admission.py:391`): 1 fails.

  So round 2's finding (the same-date half had no test) is closed. Every part has a test that goes red without it.
- **Side effects of re-judging at the end of the call.** `_scan_rejected` runs `_statement` again (`admission.py:368-370`). Every store access on that path only reads: `_dedup` uses `line_facts`, `_periodless_link` reads, and `_chain` no longer takes the store (`admission.py:1222-1256`). Nothing is staged twice.
- **Order independence, two new probes.** OPENS, UNSTATED and CLOSES are admitted first. In both probes the hold list is identical for one call and for two calls:
  - (i) a same-day `G = st("20260111","20260115","80.00", Txn(-20.00 on the 13th))` that sorts after UNRECONCILED;
  - (ii) a bridging `S = st("20260111","20260120","80.00", Txn(-20.00 on the 18th))`.

  I could not make the end-of-call scan produce different holds for different orders.
- **Attribution (b).** The malformed file still gets `"holds more than one statement"`: `reasons(world, P1, bad) == [MISSING, MULTIPLE]`. A well-formed file of two statements of one source is still attributed to that source (`admission.py:388-393`; `test_a_rejected_file_of_another_source_does_not_stop_a_periodless_chain` is green).

## Findings

- NEEDS-HUMAN [impl] — **A `DOES_NOT_RECONCILE` rejection can name a statement it holds nothing against** (`src/autobook/pipeline/admission.py:376-377`). The detail is only rewritten when the end-of-call re-judge raises the same reason with pairs. When the re-judge stops at an earlier rule, it raises no pairs, and the detail from judging is kept.
  - **Setup:** admit CLOSES, UNSTATED and OPENS. Hand over UNRECONCILED and `G = st("20260111","20260115","80.00", b.Txn(..., "20260113", "-20.00"))` in one call, with G sorting after UNRECONCILED.
  - **One call:** stderr says `rejected: does not reconcile with an admitted statement (statement <CLOSES>)`, but `holds(world) == [conflict(U, U, G)]`. There is no hold against CLOSES.
  - **Two calls (G first):** UNRECONCILED is rejected with `conflicting closing balance` and has the same single hold.
  - **Before the patch:** the detail and a hold both named CLOSES. Now the message points the user at a statement with no hold.
  - The new docs (`docs/design/proposals/draft/0005-beancount-ledger.md:651-655` and `.oss-scanner/threat_model.md:274-276`, "the rejection names them where there are any") do not cover this case, and `test_a_pair_rule_rejection_names_what_it_is_held_against_once_the_call_is_done` (`tests/test_balance_chain.py:480`) only tests the case where the reason survives.
  - **Suggested fix:** when the outcome is `DOES_NOT_RECONCILE` and the final re-judge finds no pairs, drop or replace the judge-time detail. Then add this case.
- NEEDS-HUMAN [impl] — **Criterion (d): the new 0005 sentence leaves out the same-day short-circuit in `_View.contradicting`** (`src/autobook/pipeline/admission.py:710-711`). When an admitted balance shares the rejected balance's day, `contradicting` returns None, and no covered-days comparison is made on either side. 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md:613-619`) says "the nearest earlier one if those days are covered, else the nearest later one".
  - **Concrete case (the setup above):** G covers 11 to 15 January, so OPENS (100.00 on the 10th) is the covered nearest earlier balance. UNRECONCILED's 100.00 on the 15th contradicts it (100.00 − 20.00 ≠ 100.00). 0005's sentence predicts a hold against OPENS, and none is recorded.
  - The behaviour is defensible: the same-date hold against G already covers it. But (d) asks that the sentence state what `contradicting` does. A clause like "unless an admitted balance of the same day exists, which the same-date comparison alone judges" would fix it.
- Nit, not for §6: the new `several-statements-one-malformed` case only asserts `second is not None` (`tests/test_balance_chain.py:756`). The brief pins the reason as `MULTIPLE` with its text unchanged. The behaviour is right (I checked), but this case does not pin it.

The verdict is otherwise sound: the core invariant (1), the attribution invariant (2) and the red→green proof survived every attempt to break them. The two findings above are both about wording: the rejection message and the spec sentence say slightly more than the code does.

<!-- pdca:leaf-complete -->
