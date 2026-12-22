Review #263’s documentation of six outstanding ledger-reader risks from #137, including their acceptance rationale and follow-up owners.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines six traceable decisions, pins their placement and names the follow-up owners that keep the reader and writer work distinct (`brief.md:3`, `brief.md:11`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the §14.4 check found zero occurrences of each of the six specified terms, confirming the record gap (`brief.md:12`, `docs/design/architecture/14-threat-model.md:119`). |
| C3 Change | PASS | The changes stay within the authorized threat-model scope, including the scanner correction needed to avoid an unconditional cache assurance (`docs/design/architecture/14-threat-model.md:183`, `.oss-scanner/threat_model.md:561`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the evidence is sufficient for closing the documentation gap — the section check went from zero to one occurrence per term and docs and spelling checks passed, while the pytest oracle reported the docs-only bundle unverifiable (`docs/design/architecture/14-threat-model.md:183`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Qualify the plugin’s encrypted-file diagnostic as applying when Beancount actually parses the file — the preceding cache exception allows reuse of a cached result, so the current wording promises parse errors too broadly (`docs/design/architecture/14-threat-model.md:198`, `docs/design/architecture/14-threat-model.md:204`, `src/autobook/book/reader.py:9`). |
| T1 Structure | PASS | Six accepted entries are grouped in §14.4 with the expected #38 and #134 references, and the base comparison confirms §14.3 and §14.5 are byte-identical (`docs/design/architecture/14-threat-model.md:183`, `docs/design/architecture/14-threat-model.md:228`). |
| T2 Shape | PASS | The scanner and chapter agree on the scope of the reader’s own cache guarantee, and the threat-model touch check confirms the normative chapter is part of the change (`.oss-scanner/threat_model.md:561`, `docs/design/architecture/14-threat-model.md:198`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Both changed files are prose and collection inputs are untouched, so this patch introduces no runtime path or test environment change (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the scanner path’s merged and closed or rejected prior art was checked — the brief records the chapter search and related PRs, and the supplied one-commit target cannot corroborate the scanner path’s history (`brief.md:16`, `.oss-scanner/threat_model.md:561`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the six acceptance rationales and the #38 and #134 handoffs are sufficient to close this slice of #137 — that decision establishes which exposures remain accepted after the reader review (`brief.md:3`, `docs/design/architecture/14-threat-model.md:193`, `docs/design/architecture/14-threat-model.md:216`). |

The independent `nox -s docs typos` rerun passed, including six checker tests, 179 relative links with zero broken, and the ADR index. The frozen full gate also records 2,929 tests passed, 15 deselected, and all eight sessions successful (`gate-logs/C4-ci.log:113`, `gate-logs/C4-ci.log:143`). The red-to-green result above measures the documentation criterion.

<!-- pdca:leaf-complete -->
