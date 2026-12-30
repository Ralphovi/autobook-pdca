**Attacker-reachable inputs this diff touches:** none in code. No file under `src/` changes. The documents and tests describe one untrusted input: the review file as handed back (threat model, *Where untrusted input enters*, item 5), and in it a split the user writes on a row the FX-leg gate only queued.

**Verdict: no finding.** The risk to rule out was that the newly documented permission lets a booking be approved that the gate should stop. I traced the code by reading it; I did not run the tests, because `beancount` is not installed here. The frozen `gate-logs/C4-ci.log` shows 4168 passed.

What I checked:

- **A written split does not skip the gate.** For a row marked `a`, `_decision` passes the saved parts to `_gate` (`src/autobook/pipeline/review_parser.py:957-966`). A leg Autobook cannot book refuses the whole file. A leg of unknown currency that the review did not show gives no approval. A written split always counts as typed over (`review_parser.py:514`), so it cannot take the "gate result changed" path. This matches the new text in `docs/design/proposals/draft/0005-beancount-ledger.md:3045-3055`.
- **An FX-gated row still takes no split.** `_written_split` refuses every offer but `full` and `no_chosen_match` (`review_parser.py:570`). `out_of_scope` gives a no-create offer, and a candidate offered only on its own ground gives `fx_confirmation` (`src/autobook/pipeline/review_file.py`, `_offer`). The documents loosen neither.
- **Double booking.** An existing entry that may be the row's line still bars `a` (`review_parser.py:959`). The new R10 text in `docs/design/specs/review-file/v1.md` states this exception, and `tests/test_fx_gate.py:2223` covers it.
- **An edit that changes the searches is not approved.** With a recorded `shown`, `searches_changed` clears the approval (`review_parser.py:950-969`). The changed R3, *Edited* and L1 texts agree with `decide`, which records `typed_over` as `pending` with the edit kept (`src/autobook/pipeline/decide.py:299`, `:444`).
- **The tests cover the hostile cases, not only the friendly one.** They cover a part to the account the gate named (exit 5, staging unchanged), a part of unknown currency, a shown candidate, both FX-gated kinds, and a waiting ledger entry (`tests/test_fx_gate.py:2123-2231`).
- **Money and privacy.** Parts stay in integer cents and are compared exactly. The new fixtures use invented memos and accounts, with no IBAN, credential or real name. No message, log or model path changes.

The threat model's description of `decide` stays accurate, so it needs no update. The brief already gives the human its open questions on the unrecorded ruling and on the second review needed from #299 on; I do not raise them again.

<!-- pdca:leaf-complete -->
