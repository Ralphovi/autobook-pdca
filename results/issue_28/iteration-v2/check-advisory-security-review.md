# Advisory security review: issue 28, bill-matcher

**Attacker-reachable inputs this diff touches:** paperless-ngx metadata (threat model "Where untrusted input enters" item 7: totals, `created`, correspondent ids, document types and `original_checksum`, along with the document list and its duplicates), which reaches the matcher as `Bill` records from `PaperlessReader.bills`. Statement-derived values reach it as `BankRow` (item 1: amount, currency, date and the normalised token). No ledger write, model-adapter, staging, log or review-file path is touched, and nothing calls the matcher yet.

## Findings

No finding at any severity. Below is what I checked against the threat model's "What must hold" and the rubric's *Documents*, *Money*, *Privacy* and *Failure granularity* classes.

- **A link changes nothing else.** `RowMatch` (`src/autobook/pipeline/bill_matcher.py:173-185`) carries only `key`, `doc_match`, `doc_id` and `doc_candidates`. `BankRow` is frozen, and the module imports nothing from `autobook.book`. No amount, date, account or posting can flow out. The test covers this at `tests/test_bill_matcher.py:448`.
- **A hostile or wrong document can only fail to link, within a batch.** I traced these document-author inputs through `_deduplicate` / `_is_candidate` / `_row_match` (`bill_matcher.py:217-288`):
  - A planted equal-amount bill with no correspondent becomes a *weak* candidate. Weak candidates count toward ambiguity, so the real strong pair becomes `ambiguous` and does not link to the planted one (`:276-288`). Test: `:191`.
  - A planted copy with the same `original_checksum` and a lower id is the only document a checksum dedup can pick. It is still the same original file, so the link points to the same invoice. Test: `:206`.
  - A document retyped between the two queries is dropped together with its whole checksum group, whatever the order, and the batch is not stopped (`:217-249`). Tests: `:599`, `:703-731`.
  - A copy of an already-linked document is dropped whole (`:247`). Tests: `:319`, `:328`.
  - A correspondent confirmed for other tokens is no candidate (`:266-274`). Test: `:247`.
  - A wrong bill can still be linked through a forged correspondent id plus an exact amount and date. The threat model's Known gaps already cover that: no booking changes, and document-keyed rules are gated by shadow mode.
- **Order independence.** Candidates are computed for the whole batch first, and pairing needs a `Counter` claim count of 1 on both sides (`:313`, `_row_match`). Dedup sorts by document id (`:242`), and a set only reaches `next(iter(...))` when it has exactly one element (`:234-240`). The mixed-batch permutation test (`:346`) includes the greedy-defeating chain.
- **Weak results carry a `doc_id`.** The patch adds this to the threat model's *Bill matcher* bullet (`.oss-scanner/threat_model.md:69-72`), which says only `linked` is a link. That puts misuse by #41/#43 consumers in scope there, and nothing here acts on it.
- **Residual: a linked copy is missing from a later batch.** The patch adds this under Known gaps, deferred to staging (build step 3) (`threat_model.md:247-253`). I do not raise it again.
- **Money.** The comparison is integer `total_cents == amount_cents` plus a currency match (`bill_matcher.py:266-274`). No float appears, and no money string is parsed. `BankRow` requires `type(...) is int`, so a bool or str is refused (`:102`). Bill totals arrive as ints from #27's client (`src/autobook/pipeline/paperless.py:286-287` and the parse path). An int-typed `Bill` is not re-checked here, but untrusted input cannot reach that.
- **Crash and exhaustion from untrusted input.** Query bounds are clamped to `date.min`/`date.max` (`_shifted`, `bill_matcher.py:320-328`; test `:553-558`), so a far-off `post_date` cannot overflow and abort the batch. `(row.post_date - bill.created).days` is plain date arithmetic, because #27 builds `created` with `date.fromisoformat` (`paperless.py:286`). The candidate scan is O(rows × bills), and bills are bounded by the query range. Window size is user configuration, so at most Low.
- **Privacy.** Every `_fail` message names a field and never a token, correspondent or document value (`bill_matcher.py:58-59` and its callers). The module logs nothing. Associations are keyed by correspondent **id** (`:160-170`), so names never enter. Fixtures use the testenv's invented world (`Beispielmarkt GmbH` / `BEISPIELMARKT`, `EUR42.90`), with no real memo, IBAN or document.
- **Reader composition.** There is exactly one `GET`-only reader query per kind (`:360-368`), and the module does no I/O of its own. Reader errors propagate unchanged (test `:635`), which matches the brief's "explicit batch deferral" stance.
- **Test coverage of the attacker-reachable cases.** Covered: duplicates, conflicting records across queries, an already-linked copy, weak-vs-strong ambiguity, an id of the wrong type in `already_linked` (`:732-735`) and malformed rows. I found no case that is tested only on the friendly path.

Gates: C4-ci, C4-verify (red 53/58 → green) and C4-testenv-collect pass. T2 passes because the threat model is updated alongside `bill_matcher.py` (`gate-logs/T2-threat-model.log`).

<!-- pdca:leaf-complete -->
