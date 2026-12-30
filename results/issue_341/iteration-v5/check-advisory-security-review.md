# Security review (advisory)

**Attacker-reachable inputs this diff touches: none in code.** The patch changes three documents only. As contract text for code still to be built (#38, #41, #46, #127), it touches the rules for the handed-back review file (threat model, input 5), other writers of the ledger (input 4) and paperless correspondents and tags (input 6).

**No finding.** I read the contract as an implementer would build it, and checked:

- **`u` on an `unverified` row (L4), `docs/design/specs/review-file/v1.md:932-955`.** The narrowed refusal could let a user judge the row's own lost entry "unrelated".
  - The new text takes possible entries from the recovery specification's table (`docs/design/specs/recovery/v1.md:625`, R6). The file rule applies to a create only, and is not applied where the evidence's `files` is not held, so a missing input refuses more, not less.
  - A line whose identity no longer resolves also refuses (C251). That closes the case of an old review that shows the entry as it was before the edit.
  - R6 says that a `u` never releases a hold, so a wrong judgement does not by itself permit a second booking.
- **Reapproval of an `unverified` create, `v1.md:1301-1352`.** The account column, gate results, searches, `shown` and *Same* all follow the booked postings, so what is shown is what `a` approves. A later proposal, which memo text can influence, cannot change the approved account. An account typed over exits 5 (C248). The reapproval writes no ledger entry.
- **Order of `decide`'s checks, `v1.md:764-797`.** The writer lock comes before the ledger load and the parse. The file is checked again under the lock. The version gate still runs before anything is recorded, so parsing first changes only the exit code. `decide --check` goes on past a journal but records nothing, which agrees with 0005 §10.4 ("a `decide` that would record a decision").
- **Document hint, `v1.md:2203-2232`.** These rules remain: no document content, names not stored, correspondent and tags treated as echoed text (R11), and nothing personal in staging, logs, errors or a model backend. The parser reads nothing from the line. The denial of service through an overlong correspondent or tag list stays on record, and the D3 document has to bound the length. No code writes names there today.
- **Personal data.** A search of the patch for IBAN-like strings and long digit runs found none. The new cases use the specification's synthetic examples.

**Test coverage.** The patch ships no executable test, so C4-verify is unverifiable, as the brief expects. The hostile or faulty paths in the new rules have conformance cases (C195, C196, C248 to C254). I checked these by reading and ran no reproducer. The code differences are recorded as open questions 62 to 65; today `decide` refuses every `u` (`src/autobook/pipeline/decide.py:1009-1016`).

<!-- pdca:leaf-complete -->
