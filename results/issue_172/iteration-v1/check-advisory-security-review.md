Attacker-reachable inputs touched: statement (OFX) files handed to `admit_statements` (admission, hold scan, source attribution). No ledger write, money, model or paperless path is touched.

- No finding. I checked these:
  - `_scan_rejected` (`admission.py:59-75`, called at `:219`) only runs the existing `_scan` and `_scan_covered` over files whose final status is `rejected`. It writes holds only, through `Store.hold`, which dedupes by `hold_id`. It does not stage lines, admit anything or touch the ledger. Which files are admitted or withdrawn is unchanged, because the `_judge` scans that set `CONFLICTING` are kept.
  - Removing the `_scan_covered` call from `_all_or_none` loses nothing. Every withdrawn file has status `rejected` and is covered by the end scan.
  - A file that a crash or an abort (`GateRefused`) interrupts leaves nothing behind. The caller holds the store transaction, so the new holds commit with the decisions or not at all.
  - A hostile file cannot make the end scan cost much more. It adds at most one more scan per rejected file in the call, and that is the same work `_judge` already does.
  - `Refused.malformed` (`statement_source.py:463-483`, `:1630`) only narrows attribution. A multi-statement file with a misshapen element now returns `None` from `_attributed`. That is the conservative direction: it blocks a periodless chain from starting. It does not widen what is admitted. The `MULTIPLE` reason text is unchanged.
  - Tests: the new one-call and two-call cases and the "several-statements-one-malformed" case cover the adversarial inputs, meaning a rejected file sorted ahead of the file that is admitted after it, and a file with a duplicate `CURDEF`. The observed-only-currency test asserts there is no `UNCOVERED` leak and the line is not in the USD sum.
  - Minor, not a finding: the hold-independence test covers the same-date and covered-day scans only for a file that is rejected and not withdrawn. The withdrawn case is pinned by the existing `test_the_first_call_drops_the_holds_raised_only_against_what_it_discards`, which the brief says stays unchanged.

<!-- pdca:leaf-complete -->
