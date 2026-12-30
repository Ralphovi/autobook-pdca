Attacker-reachable inputs this diff touches: **none in code**, because the patch changes only documents and `tests/test_fx_gate.py`. It does make a behaviour normative for one untrusted input, the **review file as handed back** (threat model, *Where untrusted input enters*, item 5). So I checked that the code behaves as the new text says.

**No finding.**

What I checked, by reading the target source:

- **A written split cannot get past the FX-leg gate.** `_written_split` always reports the row as typed over (`src/autobook/pipeline/review_parser.py:514`). `_gate` therefore judges the saved parts and does not take the "result changed, leave it out" exit (`:916`). An excluded leg refuses the whole file (`:918-919`). A leg of unknown currency that the review did not show gives no approval (`:920-922`, `:968`), and `decide` keeps the row `pending` with the edit (`src/autobook/pipeline/decide.py:299-300`, `:444-451`). This matches L1's third result (`docs/design/specs/review-file/v1.md:851-862`) and C342 (`:2559`).
- **FX-gated rows stay closed.** A split is accepted only under `full` and `no_chosen_match` (`review_parser.py:93`, `:570-571`). `out_of_scope` rows get a no-create offer. A row held only on a candidate's own ground gets `fx_confirmation`, also when its currency is unknown (`src/autobook/pipeline/review_file.py`, `_offer`). The new definition in 0005 §12 says the same and widens nothing.
- **No silent create beside a possible existing entry.** `match_held` refuses `a` before the gate runs (`review_parser.py:959-960`). A candidate the review showed, whose search the split drops, leaves no approval (`:950-956`, `:968`). R10 states the first case as an exception, and the new tests cover both (`tests/test_fx_gate.py:2198`, `:2260`). A row with several candidates that no review can show yet is a gap the threat model already records (#299); this patch does not widen it.
- **Money and accounts.** Parts are whole cents and must sum exactly to minus the source posting (`review_parser.py:579-593`). Each account must be in the chart, not the source account and not under Equity. On `a`, it must also be open and allow the currency (`_checked_create`, `:843-868`). The patch adds no float and no new parsing path.
- **Forged structure and leaks.** The renderer, the escaping, the parser's framing and all messages are unchanged. The new tests assert only fixed-text refusals. Their memos, accounts and amounts are synthetic (`OVER ONE`, `GROCER TWO`).
- **The tests cover the harmful cases, not only the friendly path.** They cover a part into an account with two currencies (exit 5, staging unchanged, `tests/test_fx_gate.py:2164`), a part of unknown currency (not approved, `:2181`), and both kinds of FX-gated row (refused, `:2231`).

Limits: I did not run the tests, because `beancount` is not installed for the interpreter available here. That they pass comes from the frozen gate log (`gate-logs/C4-ci.log:137`, 4170 passed). `apply` is not built (#38), so the gate's repeat at apply cannot be checked yet; the threat model already says so.

<!-- pdca:leaf-complete -->
