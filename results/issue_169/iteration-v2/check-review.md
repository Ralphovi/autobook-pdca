Review of issue #169, aligning the booking sequence, container flow, and apply documentation with Beancount proposal 0005.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the read-back exceptions, proposal order, and apply handoff separately, with explicit render and scope checks (brief.md:12). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the sole-candidate rule had no exception, the container flow went straight from classification to disposition, and step 1 ended without returning contracts (docs/design/architecture/diagrams/booking-run-sequence.mermaid:71, docs/design/architecture/diagrams/c4-container.mermaid:43, docs/design/architecture/06-runtime-view.md:388). |
| C3 Change | PASS | The restored patch matches the supplied diff and changes exactly the three authorized documentation paths, including the step 1 handoff (brief.md:17, docs/design/architecture/06-runtime-view.md:389). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm both SVG renders on a browser-capable host — Chrome and Chrome Headless Shell were denied at startup, so the comparison reaches Mermaid source only. Local spelling and docs checks passed, frozen CI completed all eight sessions, and the bundle verifier found no pytest test (gate-logs/C4-ci.log:148, gate-logs/C4-verify.log:10). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the chosen match's recorded identity unique across the whole ledger — one predicate-passing entry can coexist with a second entry carrying the same ID outside the match window, and proposal 0005 refuses that ambiguous identity (docs/design/architecture/diagrams/booking-run-sequence.mermaid:71, docs/design/proposals/draft/0005-beancount-ledger.md:1827). |
| T1 Structure | PASS | The container diagram keeps ledger text behind the ledger package and gives the search, FX-leg gate, and transfer pairing their required reader inputs (docs/design/architecture/diagrams/c4-container.mermaid:53, docs/design/architecture/06-runtime-view.md:389). |
| T2 Shape | PASS | The proposal arrows expose gate eligibility before pairing and show both steps before disposition. The threat-model gate found no security-relevant path touched (docs/design/architecture/diagrams/c4-container.mermaid:43, gate-logs/T2-threat-model.log:10). |
| T3 Runtime | PASS | The documented apply order puts the snapshot-based gate before recording decisions and distinguishes a whole-file refusal from rows left out or queued while the batch continues (docs/design/architecture/06-runtime-view.md:369, docs/design/architecture/06-runtime-view.md:392, docs/design/proposals/draft/0005-beancount-ledger.md:1265). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check and the substantive audit runs at publish (gate-logs/T4-contribution.log:10). |
| T5 Judgment | NEEDS-HUMAN | Confirm the affected-path search covered merged and closed or rejected work — the brief records the search and merged PR #163, and the supplied synthetic target has one base commit and no PR history to corroborate it (brief.md:32). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered diagrams and chapter 6 give implementers a clear, consistent account of match read-back, pairing eligibility, and when apply may record decisions (docs/design/architecture/diagrams/booking-run-sequence.mermaid:71, docs/design/architecture/diagrams/c4-container.mermaid:43, docs/design/architecture/06-runtime-view.md:389). |

The patch was restored after the base check. The sequence grep still returns one line, now with the chosen-match exception and trade-screen counts on that same line. The old container chain went from one match to zero, and tracing the new arrows confirms that classification precedes the FX-leg gate, which precedes pairing. The prose now places the step 1 return before the gate and staging decisions. Git's whitespace and reverse-apply checks passed. The added lines are documentation and contain no capability probe.

The local full `nox -s gate` run could not install dependencies because PyPI DNS was unavailable. The frozen CI log records 3,196 passing tests, plus successful format, lint, type, licence, spelling, and docs sessions (gate-logs/C4-ci.log:118, gate-logs/C4-ci.log:148). The testenv collection gate took its no-change path because the patch touches no dependency, test module, or testenv file (gate-logs/C4-testenv-collect.log:10).

For the remaining render check, run this from the patched checkout on a host where Mermaid CLI can launch Chrome. Open both SVGs. Check that the step 6 message is fully visible and clear of the arrows, that the step 1 return precedes the gate and staging messages, and that the flow and reader edges into the FX-leg gate and transfer pairing are readable.

```bash
set -e
render_dir=$(mktemp -d ../mermaid-review.XXXXXX)
printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox"]}' > "$render_dir/chrome.json"
for name in booking-run-sequence c4-container; do
  mmdc -q -p "$render_dir/chrome.json" \
    -i "docs/design/architecture/diagrams/$name.mermaid" \
    -o "$render_dir/$name.svg"
done
printf 'SVGs written to %s\n' "$render_dir"
```

<!-- pdca:leaf-complete -->
