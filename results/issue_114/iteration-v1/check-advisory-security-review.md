# Advisory security review: issue 114, render-architecture-diagrams

**Attacker-reachable inputs this diff touches: none.** The patch changes only three Mermaid source files under `docs/design/architecture/diagrams/`. None of the eight untrusted inputs in `.oss-scanner/threat_model.md` §"Where untrusted input enters" (statement contents, plugin output, FITID, model output, rule packs, review file, paperless metadata, downloaded originals) can reach these files. No runtime code reads them, and the T2 gate also reports "no security-relevant path touched".

The threat model already covers the design properties these diagrams describe. I checked that the patch does not misstate any of them, because a wrong diagram could lead a future implementer to break one:

- **Lock, journal and pre-image order for `propose`** (`booking-run-sequence.mermaid:15-20` patched): the argument check comes before the lock, then the lock, then refusal while a journal exists (no recovery), then the kept pre-image check, and only then the ledger read and the parse. This matches ch.6 `docs/design/architecture/06-runtime-view.md:82-89`. The patch closes the old gap where the diagram showed the ledger being read with no lock; the earlier version could have taught an implementer to read the ledger unlocked. No finding.
- **Review-file check before the lock on `apply`** (`booking-run-sequence.mermaid:42`): anything other than a private regular file is exit 5, nothing is recorded and no journal is recovered. This agrees with the review-file trust rule (threat model input 6). No finding.
- **Trust boundary** (`booking-run-sequence.mermaid:6-12`): the `box Autobook` contains only the commands, staging and the ledger package. The driver, the user, paperless and the ledger files are outside it. Paperless moved out of the box, which is the correct side for threat model input 7. No finding.
- **Writer steps**: the "atomic replace" wording became "checked atomic exchange" (`c4-container.mermaid:30`), which matches the rubric's *Ledger writes* class. The read-back and assertions at steps 6 and 7 are unchanged. No finding.
- **Original checksum** on the driver→system edge (`c4-context.mermaid:21`): this agrees with ch.3 `03-context-and-scope.md:53`. The edge does not say how the checksum is passed. The rule that it comes on standard input and never on the command line, where other users can see it, is stated in ch.5 `05-building-block-view.md:1248` and ch.6 `:91`. A context diagram does not need that detail, so this is not a finding.
- **Staging node table list** (`c4-container.mermaid:26`): it names tables only. No content, correspondent or IBAN field appears in it, so the privacy class does not apply.
- **Privacy and fixtures**: the diff adds no memo, IBAN, document, correspondent name or credential. All diagram text is generic.

**Test coverage:** this is a docs-only change with no security-relevant behaviour. C4-verify UNVERIFIABLE (77) is the expected result, as the brief says, and is not a security finding.

**No security findings.** I am raising no NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->
