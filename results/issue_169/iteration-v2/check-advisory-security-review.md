**Attacker-reachable inputs this diff touches: none.** The patch changes one architecture chapter and two Mermaid diagrams. No code, parser, configuration, fixture or dependency changes, and the writer, the FX-leg gate and the correlator they describe are designed only (`.oss-scanner/threat_model.md`: `correlator` is a stub). No finding is exploitable today.

I still read the changed text as the specification a later builder will follow. One gap came out of that.

- NEEDS-HUMAN [impl] — **No severity on the threat model's scale today (design text, nothing built).** `docs/design/architecture/06-runtime-view.md:393-399`: the new list of what the step 1 gate can do omits one per-row outcome, a gate result that **changed since the review without excluding the row**.
  - **Input and who controls it:** the ledger's `open` directives, which the user or another ledger editor can save between review and apply (threat model, untrusted input 4). No attacker is needed.
  - **What goes wrong:** the text covers a row the gate excludes (typed over: exit 5; not typed over: left out) and a row "whose edit alone" makes the currency unknown (queued), then says "the rest of the batch goes on". Read literally, a row outside those cases is booked. Proposal 0005 §7 (`docs/design/proposals/draft/0005-beancount-ledger.md:1231-1237`) says that a result differing from the one the review showed leaves the row out, reported, until a new review shows it.
  - **Concrete case (synthetic):** the review shows a EUR row to an unimported account `Assets:Other` opened with `EUR`, so there is no warning. The user marks it `a` and edits nothing. Before apply, the directive becomes `open Assets:Other EUR,GBP`. The gate now returns "destination currency unknown", which queues but does not exclude, and no edit caused it. 0005 leaves the row out; the new text would book it without the user having seen the warning.
  - **Mitigation already present:** the passage cites §7, and step 3 sends rows the gate touches back to 0005, so a careful builder would still find the rule.
  - **Suggested fix:** widen the "left out and reported" clause to "a row with no posting typed over that it now excludes, or any row whose result on the proposed postings differs from the one the review showed".

Checked, no finding:

- **Order in the §6.5 intro** (`06-runtime-view.md:367-377`): lock, recovery, pre-images, strict parse, version gate, ledger read, gate, and only then the recorded decisions. This matches 0005 §7 (`:1265-1269`) and the threat model's rule that a refusal records nothing.
- **Ledger-package boundary** (`06-runtime-view.md:389-392`): only the existing `coa` and `existing` contracts of 0005 §4.4 cross it, and ledger text stays inside. There is no new data flow to the model adapter, a log or a backend.
- **Chosen-match wording in the read-back** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`): it keeps exactly one entry, the match predicate, the claim per source account (and per currency where the account has several) and the review fingerprint. Ordinary matches still need a single candidate, so the match rule is not loosened.
- **Flow in the container diagram** (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `:53-55`): pairing now follows the FX-leg gate, both new nodes have their reader inputs, and both sit in the "never imports beancount" subgraph. The edge from the classifier to the model adapter is unchanged.
- **Tests:** the patch ships none, which fits a docs-only change. `C4-verify` is unverifiable for that reason, not because of a security gap.
- **Not checked:** I did not render the diagrams.

<!-- pdca:leaf-complete -->
