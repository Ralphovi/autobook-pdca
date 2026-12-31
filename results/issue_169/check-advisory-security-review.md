**Attacker-reachable inputs this diff touches: none.** No attacker-reachable input touched: the patch changes one architecture chapter and two Mermaid diagrams. No code, configuration, fixture or dependency changes, and the text describes a writer that is designed but not built.

**No findings.** A design text can still lead a later builder into an unsafe order, so I read the changed lines against the threat model's *What must hold* and proposal 0005 (`docs/design/proposals/draft/0005-beancount-ledger.md`). By reading only; nothing here can be run.

- **Nothing recorded before the checks** (`docs/design/architecture/06-runtime-view.md:371-375`, `:390-398`). The order is strict parse, version gate and current review, step 1 read, FX-leg gate, live checks of the saved decisions, then recording. This agrees with 0005 §7 (`:1265-1269`) and §8.2 (`:1554-1557`), and leaves no path where a refused file records a decision.
- **Refuse the file, or leave out one row** (`06-runtime-view.md:398-405`). The exit 5 examples match 0005 §8.2, §12 (`:3049-3054`) and §18.1 (`:3635`). The per-row example matches §7 (`:1234-1237`): a changed gate result leaves the row out, so it is not booked on an approval that never showed it. The example is limited to rows with no typed-over account, so it does not weaken the abort for typed-over postings (`:1277-1281`).
- **Matched rows at read-back** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`). The message keeps the match predicate, the review fingerprint, the claim per source account and currency, and one entry per identity in the whole ledger. An edited entry, or a copy with the same `autobook-id`, does not pass as the approved match. It agrees with 0005 §8.2 (`:1560-1564`) and §10.3 steps 3 and 6, and with the threat model's chosen-match bullets.
- **Double booking through a transfer** (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `:53-55`). Pairing now follows the FX-leg gate, and the early match is marked provisional. Both the gate and the pairing receive `existing`, which holds the evidence for the amount-independent transfer screen.
- **Boundary and privacy** (`06-runtime-view.md:390-392`). Only the `coa` and `existing` contracts leave the ledger package, and the ledger text stays inside. No new edge leads to the model adapter, a log or paperless. The diff contains no memo, IBAN, credential or real name.
- **Tests.** There is no security-relevant code change, so a missing test is not a finding. `gate-logs/C4-verify.log` reports UNVERIFIABLE, as the brief expects for a docs-only patch.

I did not render the diagrams; that is not a security question.

<!-- pdca:leaf-complete -->
