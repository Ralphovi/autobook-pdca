# Adversarial review: issue 28 / bill-matcher (iteration 5)

**Verdict: I tried to refute the fix and could not.** None of the findings below is a production defect. I tagged no NEEDS-HUMAN `[impl]` item, because a rebuild would not change any behaviour. The residual risks in the threat model and ch.5 were already deferred to the human at sign-off, so I have not raised them again.

## What I attacked

- **The red→green evidence: it holds.**
  - I re-ran the green leg on `$PDCA_TARGET`: `tests/test_bill_matcher.py` gave 26 passed.
  - The frozen red leg (`gate-logs/C4-verify.log:916-918`) shows 26 of 26 matcher tests failing inside their bodies. Each fails with `AttributeError` at the first new name it touches, for example `tests/test_bill_matcher.py:96` `bm.BankRow`. There were no collection or setup errors. The 5 passing tests are `tests/test_skeleton.py`, as the brief predicted.
  - The tests call the production module, not a copy of it. The `Recording` and `TwoStates` wrappers (`tests/test_bill_matcher.py:202-260`) only choose which fake answers. They re-implement nothing.
  - The red leg is shallow by design: it is "the API is missing", not "the semantics are wrong". Whether the semantics are right rests on the literal per-row expectations, which I checked next.
- **The literals can catch a wrong rule.**
  - (11) asserts the query range `(2025-12-26, 2026-01-25)` at `tests/test_bill_matcher.py:690`. That range is asymmetric, so an implementation that swapped `before` and `after` would give `(12-31, 01-30)` and fail.
  - The (12a)–(12g) literals differ from the old lowest-id-per-checksum rule wherever the brief says they should.
- **Differential fuzz of the production code.**
  - I wrote my own reference of brief rules 1–6: a union-find over document ID and checksum, conflicts by form and by the five terms, the consumed-consistent/consumed-conflicting split, candidates on any form, and one-to-one pairing in both directions.
  - I ran it against `bm.match_bills` (`src/autobook/pipeline/bill_matcher.py:491-524`) on 60,000 random small worlds: duplicate document IDs, shared checksums, mixed kinds, weak/strong/elsewhere correspondents, and an already-linked ID.
  - **Results:**
    - production and reference never disagreed;
    - shuffling rows and forms never changed a result;
    - adding a copy of an existing bill never turned an unlinked row into `linked` or `weak`. The copy shared the original's checksum and disagreed on total, correspondent or kind, or agreed with it.
  - This confirms by experiment the invariant at `src/autobook/pipeline/bill_matcher.py:12-15`.
- **Edges I tried that hold:**
  - **Calendar overflow:** `_in_window` and `_created_range` work on ordinals and clamp (`src/autobook/pipeline/bill_matcher.py:367-370`, `:474-488`).
  - **Iteration order:** the order of `fits[position]` for a conflicting invoice depends on string-hash randomisation (`:394-401`). It cannot change a result, because a conflicting invoice never pairs and `doc_candidates` counts positions.
  - **Disjoint type names:** the configuration check ignores case, as paperless does (`:206-212`).
  - **Extra bills from the batch range:** a wider range can only add disagreeing copies. Any candidate bill's `created` already lies inside the range. So the dependence on the batch's other rows works only in the fail-to-link direction, and ch.5 now names it.
- **Rubric surfaces:**
  - **Money:** amounts are integer cents only, checked by exact type (`:87-91`, `:163`), and no money string is parsed.
  - **Boundary:** `bill_matcher` imports only `autobook.contracts` and `autobook.pipeline.paperless`, and neither imports `autobook.book`.
  - **Privacy:** error messages name fields and types only, never a token, a key or a configured name (`:78-79`).
  - **Documents:** `BillMatch` holds only the key and the three `doc_*` fields (`:234-247`).

## Notes (advisory only, no rebuild requested)

- `tests/test_bill_matcher.py:797-803`: the (12d) "20 seeded permutations" test proves nothing. `FakePaperless.bills` sorts by document ID (`tests/fakes/paperless.py:69`), so shuffling the fakes' build lists cannot change what the matcher receives.
  - The (9) test notices this and also shuffles the forms it gives to `match_bills` (`tests/test_bill_matcher.py:522-529`). The (12d) test does not, so its permutation check cannot fail.
  - My fuzz shows the production code does not depend on order, including across a document returned with two checksums. This is a gap in the test's strength, not a defect.
  - The test does what the brief literally asks for. The brief's own instruction ("permutations of both fakes' build lists") cannot fail against this fake. If the test is touched again, add a pure-function shuffle of the mixed forms to (12d).
- `tests/test_bill_matcher.py:187-194`, used at `:796`, `:817` and `:833`: `assert_mixed_pairs_are_stable` checks nothing in all three two-state cases.
  - The check only looks at mixed-read rows that are `linked` or `weak`. Every mixed read in (12d)–(12f) is `ambiguous`, by the brief's own literals, so it never asserts anything.
  - The literal assertions on the same lines carry the proof, so nothing is lost now. But the "generic stability" claim adds no evidence at present.
- The gate rows I could not re-run (C4-ci, C4-testenv-collect, T2) I judged from their frozen logs. All three are genuine passes: `708 passed` and all 8 nox sessions green; `728 tests collected`; T2 shows `bill_matcher.py` matched together with a threat-model edit. None looks like an environment fault.

<!-- pdca:leaf-complete -->
