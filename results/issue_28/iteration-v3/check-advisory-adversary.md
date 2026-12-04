# Adversarial review — issue 28 / bill-matcher (iteration 3)

I found one refutation: a duplicate can create a link, which contradicts the patch's
own invariant claim. I could not refute anything else.

## Refutation

- NEEDS-HUMAN [human] — **When two copies of one invoice disagree, dropping one can create a link on another row.** This contradicts the claim at `.oss-scanner/threat_model.md:72-74` that "a duplicate … only fails to link". It also undercuts the reasoning the patch gives for conflicts at `docs/design/architecture/05-building-block-view.md:463-465`, that "dropping it would link rows it should have kept ambiguous". `_deduplicate` (`src/autobook/pipeline/bill_matcher.py:247-257`) keeps only the lowest id of a checksum group. The other copies' metadata is thrown away, even though paperless lets the user edit each copy's total, `created`, correspondent and type separately. I reproduced it with `match_bills` (probe in this sandbox, `probe_dup.py`). Setup: one `out` row `r1` at 4290 and one `r2` at 1000. Documents 3 (4290) and 9 (1000) share one checksum, and document 5 (1000) is unrelated. All are strong and in the window.
  - Result: `r1` gets `linked 3` and `r2` gets `linked 5`.
  - If 9 is treated as its own document, `r2` gets `ambiguous, 2`.
  - If the same disagreement is two forms of one id, both rows are `ambiguous`.

  So a copy that disagrees with the lowest id is handled less carefully than a document that changed between the queries. Brief rule 1 requires keeping the lowest id "with its metadata", so the builder followed the brief. Changing this is a scope decision: should copies whose `(total, currency, created, correspondent, kind)` disagree be grouped as one invoice in every form, the way `_Invoice.forms` already handles conflicts? If the rule stays, the threat-model bullet at `:72-74` needs rewording, because the invariant holds only when the copies agree.

## Attempted, could not refute

- **Red→green evidence** (`gate-logs/C4-verify.log`): the red leg fails 55 of 60 tests. Every `test_bill_matcher.py` failure is an `AttributeError` raised inside the test body, from `bill_matcher.BankRow`/`MatcherConfig` (e.g. `tests/test_bill_matcher.py:80`). It is not a collection or setup error. Module-level imports cover only modules that exist on the base (`tests/test_bill_matcher.py:25-34`). The 5 tests that pass are the skeleton tests. The tests call the production `match_batch`/`match_bills` through #27's `FakePaperless`, not a copy of the logic.
- **Order independence** (`tests/test_bill_matcher.py:348-426`):
  - The test asserts literal expected values first, including the greedy-defeating chain (`chain-a` `ambiguous,1`, `chain-b` `ambiguous,2`).
  - It then runs 25 seeds that shuffle the rows, the fake's build list and each query's result.
  - In production, `kept` is sorted (`bill_matcher.py:257`) and the claims are a `Counter` over sets, so there is no dependence on iteration order.
- **The change-between-queries fix (iteration 2)**: an invoice in two forms is never paired (`bill_matcher.py:298`) and only adds candidates and claims. Adding candidates cannot create a pair, because a pair needs exactly one candidate and a claim count of 1. So every pair in the union is also a pair in each stable snapshot. `tests/test_bill_matcher.py:643-676` checks this against both snapshots. A document retyped so that *neither* query returns it remains a risk; it is documented at `threat_model.md` Known gaps (`:255-259`) and ch.5. That is acceptable given the brief's two-query design.
- **Window and query range**:
  - `-before ≤ post−created ≤ after` (`bill_matcher.py:282`) matches the brief's inclusive, asymmetric rule.
  - The query range `[min−after, max+before]` (`:367-368`) is clamped by `_shifted` (`:336-343`), so the iteration-1 overflow is gone. `tests/test_bill_matcher.py:552-573` covers `date.min`, `date.max` and `10**9`.
- **Already linked**: a whole group is dropped if any member is linked (`bill_matcher.py:254-256`), tested for both 10 and 11 (`tests/test_bill_matcher.py:329`). `bool` and other non-`int` ids are refused (`:262-267`), so a bad id type cannot silently link a document again. The out-of-batch residual is recorded in the threat model and ch.5.
- **A link changes nothing**: `RowMatch` has exactly the four fields (`bill_matcher.py:172-183`). The module imports nothing from `autobook.book` (`:29-30`), and nothing outside the stdlib, `contracts` and `paperless`. Weak results carry `doc_id` with an explicit consumer caveat (ch.5 rule 6, `threat_model.md:68-71`). No float, ledger write or new dependency touches the money, ledger or licence rubric classes.

<!-- pdca:leaf-complete -->
