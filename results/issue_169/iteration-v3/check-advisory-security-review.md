**Attacker-reachable inputs this diff touches: none.** No attacker-reachable input touched: the patch changes one architecture text and two Mermaid diagrams. No code, configuration, test or fixture changes, and the writer, correlator and disposition it describes are not built.

A later builder will follow these documents, so I also checked whether the new wording would design in an outcome the threat model rates. `P` is `docs/design/proposals/draft/0005-beancount-ledger.md`.

## Findings

No finding needs a decision, and nothing is rated on the threat model's scale.

- **Note, unrated, no action required:** `docs/design/architecture/06-runtime-view.md:401-402`. "Queued with the edit kept if only the user's edit makes the destination currency unknown" does not say that the comparison is per leg.
  - **Input and who controls it:** a destination account typed over by the user in the saved review file.
  - **Concrete input:** the review showed "destination currency unknown" for `Assets:Example:One`. The user types `Assets:Example:Two`, whose `open` also names no currency, and marks the row `a`.
  - **What could go wrong:** a hasty reader could say the edit alone did not cause the result, and book the row without the new warning being shown. `P:1241-1243` rules that out: a warning shown for one account does not cover an edit to another.
  - **Why it is only a note:** line 393 sends the reader to 0005 §7 for what each result does, and 0005 is the governing text. If the paragraph is edited again, "a result the review did not show for that account" would close it.

## What was checked

- **Approval and refusal order** (`06-runtime-view.md:367-377`, `:387-404`). Decisions are recorded only after the lock, recovery, strict parse, version gate, step 1 read and the FX-leg gate. This agrees with `P:1265-1269`, so a gate refusal (exit 5) records nothing.
- **Gate outcomes** (`06-runtime-view.md:393-402`).
  - A typed-over posting that the gate excludes aborts the file, as does an unchanged `a` on a "possible FX leg".
  - A changed result on the proposed postings leaves the row out, including a change to "currency unknown" without an exclusion. This closes the iteration 2 finding, where such a row could be read as booked.
- **Read-back** (`booking-run-sequence.mermaid:71`).
  - A matched row's identity must be on one entry in the whole ledger.
  - A chosen match must still pass the predicate, be unclaimed for its source account (and currency, where the account has several), and keep its review fingerprint.
  - This agrees with `P:1560-1564` and the threat model's *What must hold* (`.oss-scanner/threat_model.md:864-884`). An edited or duplicated entry is not accepted, and a valid second leg is not refused.
- **Double booking** (`c4-container.mermaid:16-21`, `:43`). Pairing and reservations now come after the FX-leg gate, and the early match is marked provisional, as `P:1313-1318` requires. The gate and the pairing both receive the reader's facts (`:54-55`).
- **Ledger boundary and privacy.** The mid-apply return names only the existing `coa` and `existing` contracts (`P:303-306`), and the text says the ledger's text stays in the ledger package. The only edge into the model adapter is still the classifier's, so the redaction boundary does not move.
- **Test coverage.** The patch ships no test. That is not a security finding here, because there is no behaviour to exercise. `gate-logs/C4-verify.log` reports it as unverifiable, as the brief expects.

I did not render the diagrams; that is a check for the correctness review, not a security matter.

<!-- pdca:leaf-complete -->
