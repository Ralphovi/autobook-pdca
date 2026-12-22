Attacker-reachable inputs touched: OFX statement files handed to `propose` (admission rejections, balance holds, source attribution of multi-statement files). No memo text, model, ledger write or document input is touched.

Checked, no finding:
- `_scan_rejected` (`src/autobook/pipeline/admission.py:~337-362`) re-runs `_statement` on rejected files. `_statement` only reads the store (`admitted`, `staged_lines`, `line_facts`, `original_admitted`). Its writes (`store.admit`, `recheck`, `reject`) happen in `_judge`, so the re-run cannot admit a line or stage a row. A statement still can't be admitted or have lines staged by this path. Holds go through `Store.hold`, which writes once per hold_id (idempotent), so a re-run can't double a hold.
- Withdrawn files are scanned against the final admitted set, so a hold against a discarded statement is not left behind. Admission decisions (`decided`) change only in `detail`, and only when the reasons match. The rejection reason is never changed, so a statement cannot be re-admitted or flipped to `CONFLICTING` by the end scan.
- `_attributed` now returns None for a malformed multi-statement file (`Refused.malformed`, `statement_source.py` ~line 1630). This is the conservative direction: it blocks a periodless chain start and cannot start one. A crafted file can now block a periodless first call. That is the same effect any unattributable rejected file already has, and the brief and 0005 say it is intended.
- Resource use: one extra `_scan`, `_scan_covered` and `_statement` pass per rejected file. This is linear in the number of files and in line with the existing judge-time cost. I found no amplification beyond that.
- The `_chain` signature drop of `store` removes a store write from inside the judging path. Holds for pair-rule failures are now recorded only by `_scan_rejected`. A rejected file that raises `DOES_NOT_RECONCILE` still records its holds, as `test_the_holds_of_a_rejected_file_...` (the pair-rule case) asserts.
- Tests: the malformed multi-statement case (CURDEF twice) is covered, and the order-independence cases cover both the one-call and two-call paths. Both are attacker-style inputs (crafted statement files), not just the friendly path. The observed-only currency test reaches into the private `admission._parts` and `_views`. That is brittle, not a security issue.
- Docs and threat model edits match the code described. I raise no deferred items.

No finding.
<!-- pdca:leaf-complete -->
