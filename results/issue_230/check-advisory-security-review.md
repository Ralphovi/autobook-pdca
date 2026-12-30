Attacker-reachable inputs this diff touches: **none in code**. The patch changes three design documents and `tests/test_fx_gate.py`; nothing under `src/` changes. The rule it writes down governs one untrusted input, the review file as handed back (threat model, *Where untrusted input enters*, item 5), so I checked that rule against the code already on the base.

**No finding.** No severity is assigned, and nothing needs a human decision from this lens.

What I checked, by reading the source:

- **A split cannot carry money past the FX-leg gate.** `decide` runs the gate on the saved parts of every create not yet applied, whatever account was proposed (`src/autobook/pipeline/review_parser.py:963`, `:918`, `:922`). A part into an account of another currency, or of two, refuses the whole file. A part of unknown currency that the review did not show leaves the row pending. This matches the new text in 0005 section 12, R10, L1 and C342.
- **The other checks on a written split still apply under the wider wording.** `_written_split` (`src/autobook/pipeline/review_parser.py:570-592`) requires the offer `full` or `no_chosen_match`, the source posting exactly as staged, at least two non-zero parts in integer cents that sum exactly, and accounts of the live chart that are neither the source account nor under Equity. The documents loosen none of these.
- **Double booking.** Where one entry may already be the line, `match_held` refuses the `a`, split or not (`src/autobook/pipeline/review_parser.py:959`). Where several may be, a split can be approved beside them without the review listing them. The patch documents this (`docs/design/architecture/05-building-block-view.md:1944`) and tests it but does not cause it: a single account behaves the same way, and the threat model already lists it as a limit of the FX-leg gate (`.oss-scanner/threat_model.md:644-645`, #299). Nothing can write to the ledger yet, and 0005 section 10.3 step 3 has `apply` search again for every such create and queue the row.
- **The tests cover the hostile cases, not only the friendly one.** They include a part into the account the gate named (file refused, staging unchanged), a part of unknown currency (not approved, edit kept), a split beside a shown candidate (not approved), both kinds of FX-gated row (refused) and a row waiting for its entry (refused).
- **Privacy.** The new fixtures use invented memos, accounts and amounts. No real statement data, IBAN or credential appears, and no new log or message is added.

Evidence: I could not run the tests here, because `beancount` is not installed in this sandbox. I relied on `gate-logs/C4-ci.log`, which shows 4174 passed, `tests/test_fx_gate.py` included. No finding depends on a local run.

<!-- pdca:leaf-complete -->
