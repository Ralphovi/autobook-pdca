# Security review (advisory): issue 169

**Attacker-reachable inputs this diff touches: none.** The patch changes one architecture chapter and two Mermaid diagrams. No code, test, configuration or CI file changes, so no statement, memo, review file, paperless metadata, model output or rule pack is handled differently.

**No findings.**

The writer is not built yet, and these pages describe it. I therefore checked whether the new wording would lead an implementer to break a property in `.oss-scanner/threat_model.md`. The proposal is `docs/design/proposals/draft/0005-beancount-ledger.md`.

- **Refusals and recording** (`docs/design/architecture/06-runtime-view.md:367-377`): decisions are recorded only after the lock, recovery, strict parse, version and current-review checks, the step 1 read and the FX-leg gate. This matches proposal 0005 §7 and §10.3, and keeps "a refusal records nothing of its own in staging". The old intro could be read as recording before the read.
- **Ledger-package boundary** (`docs/design/architecture/06-runtime-view.md:389-395`): only the `coa` and `existing` contracts leave the package, and the ledger's text stays inside. This matches §4.4. The gate uses the same snapshot whose hashes are compared before the exchange, so the text adds no gap between check and use.
- **Chosen match in the read-back** (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`): other candidates may remain, but the predicate, the absence of another claim and the review fingerprint are all still required. An entry edited after the review is therefore still refused. An ordinary match must still be the only candidate.
- **Double-booking** (`docs/design/architecture/diagrams/c4-container.mermaid:16-22,43`): the FX-leg gate now stands before the transfer pairing, as §7 requires. The match search is still limited to the source account and marked provisional. The batch gate still stands before staging, and the redaction boundary at the model adapter is unchanged.

**Not a finding:** the diagram message at `booking-run-sequence.mermaid:71` does not repeat that a chosen match's identity must resolve to exactly one entry (§8.2). It is a summary, and §8.2 and the threat model both state the rule in full.

**Test coverage:** the patch ships no test. That is not a security gap here, because no behaviour changes. `C4-verify` is unverifiable for the same reason. I did not render the diagrams.

<!-- pdca:leaf-complete -->
