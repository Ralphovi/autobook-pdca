# Advisory security review — issue 114 / render-architecture-diagrams

**Attacker-reachable inputs this diff touches: none.** The patch changes only three Mermaid diagram sources in `docs/design/architecture/diagrams/`. Nothing in `src/`, `tests/`, `noxfile.py` or `tools/` loads, parses or renders them. I grepped the target outside `docs/` for `mermaid` and `diagrams/` and found no match. None of the eight untrusted inputs in the threat model (`.oss-scanner/threat_model.md`, "Where untrusted input enters") can reach these files: statement contents, plugin output, FITID, model output, rule packs, the review file as read back, paperless metadata and downloaded originals.

What I checked:

- **Privacy and fixture rules (rubric *Privacy*).** The changed text has no memo, IBAN, correspondent name, document content, account name or credential. Every label describes behaviour (exit codes, step names, table names). No finding.
- **Whether the diagrams misstate a security property.** These are design views that implementers follow. A diagram that showed a weaker order could mislead an implementer, so I checked each security-relevant claim the patch adds against proposal 0005 and the chapters:
  - The writer lock, the journal refusal and the pre-image check come before the ledger read and the OFX parse in `propose`. This matches the invariant "nothing reads the ledger or a statement before the writer lock and the journal and pre-image checks".
  - In `apply`, the review-file privacy check (exit 5) comes before the lock.
  - The FX-leg gate runs on the step 1 snapshot before decisions are recorded.
  - The step "checked atomic exchange" replaces the old wording "atomic replace" (`c4-container.mermaid:30` after the patch). This matches the rubric's *Ledger writes* class, which rejects a plain rename.
  - The context diagram adds "original checksum" to what the driver hands over. This matches 0005 `:223` and `:234` (passed on stdin via `--originals-from -`, used only to reject a file, never to admit one) and ch.3 `03-context-and-scope.md:53`.
  
  None of these makes a guarantee look stronger or weaker than the text. Whether the orderings match 0005 is the reviewer's job (fix adequacy), not a security finding.
- **Trust boundary in the diagrams.** The new `box Autobook` in the sequence diagram puts the driver, the user, paperless-ngx and the ledger files outside the box. That matches ch.3 and the threat model, where the driver and paperless are outside Autobook's boundary. Paperless still has only a metadata arrow (`A->>PL: bill metadata for the batch window`). No arrow shows document content or a correspondent name going to staging or the model adapter. No finding.
- **The patch's own test.** It is docs only. The brief ("Falsifiability") expects C4-verify to report UNVERIFIABLE (77), and `check-gates.json` agrees. No security-relevant behaviour needs a test. The T2 threat-model gate reports "no security-relevant path touched", which agrees with this review.

No findings.

<!-- pdca:leaf-complete -->
