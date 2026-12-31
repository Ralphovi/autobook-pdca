Review issue #169, which aligns the booking sequence, container flow, and apply narrative with proposal 0005.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines the read-back exceptions, screening order, and locked snapshot handoff precisely enough to check each against proposal 0005 (`brief.md:12`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`, `docs/design/proposals/draft/0005-beancount-ledger.md:1951`). |
| C2 Reproduction (red pre-fix) | PASS | With the patch stashed, the sequence applied the sole-candidate rule without exceptions, the flow jumped from classification to disposition, and apply step 1 described no contract return (`patch.diff:19`, `patch.diff:41`, `patch.diff:68`). |
| C3 Change | PASS | The restored patch matches the supplied diff byte for byte and changes only the three specified documents, keeping the review within issue #169's design scope (`brief.md:27`, `patch.diff:1`, `patch.diff:33`, `patch.diff:46`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm both SVG renders on a browser-capable host — Chrome was denied at startup, so the independent comparison establishes source-level changes and the frozen pytest oracle records no bundle test (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `gate-logs/C4-verify.log:10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Scope the chosen-match claim to the source account and, for a multi-currency source, its currency — “no other row claims it” reads as entry-wide exclusivity and would reject a valid second leg of the same ledger entry (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:1347`, `docs/design/proposals/draft/0005-beancount-ledger.md:1537`). |
| T1 Structure | PASS | The proposal arrows expose the gate before pairing, the ledger evidence still feeds the match search, and the apply snapshot stays behind the existing typed-contract boundary (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/architecture/06-runtime-view.md:389`). |
| T2 Shape | PASS | The three changed paths are architectural documentation, and the frozen scanner found no security-relevant path touched (`patch.diff:1`, `patch.diff:33`, `patch.diff:46`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | The booking workflow is described in documentation only, so there is no executable behavior to exercise for this row (`patch.diff:1`, `patch.diff:33`, `patch.diff:46`). |
| T4 Contribution | N/A | The PR description is drafted after Check by design, and the contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the reported search covered merged and closed or rejected work for each of the three paths — the disposable target has one synthetic commit and no remote, so the brief's prior-art result could not be corroborated (`brief.md:32`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered diagrams and chapter 6 give implementers enough detail to preserve valid chosen matches, screen before pairing, and record decisions only after checking the locked snapshot (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:369`). |

### Verification evidence

- The literal sequence grep returned `1` on both revisions. Only the patched line includes the chosen-match exception and the trade-screen count reference. The flow grep went from `1` to `0`, and tracing the patched arrows confirmed match search, bill matching, classification, FX-leg screening, transfer pairing, disposition, batch gate, then staging. The patched apply text places the `coa` and `existing` return before the FX-leg check on the writer's snapshot and before staging records decisions. These were source checks on the stashed and restored target (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:60`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:389`).
- Locally, `git diff --check`, the nox spelling session, and the nox docs session passed. The full local `nox -s gate` could not install required dependencies, including the pinned Ruff and mypy versions. The frozen run passed on retry with 3,196 tests and successful spelling and docs sessions. The first attempt failed on socketserver output in an unchanged review-file test. The test-environment gate found no dependency, test module, or testenv changes, so collection was unnecessary for this patch (`gate-logs/C4-ci.log:136`, `gate-logs/C4-ci.log:300`, `gate-logs/C4-ci.log:330`, `gate-logs/C4-testenv-collect.log:10`).
- For C4 sign-off, run the following from the patched checkout on a host where Chrome can start. Open both SVGs and check that the step 6 message is fully visible beside its arrow and that the flow clearly shows the FX-leg gate before transfer pairing (`brief.md:16`, `brief.md:64`).

  ```sh
  set -e
  out=$(mktemp -d)
  printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox"]}' > "$out/chrome.json"
  for name in booking-run-sequence c4-container; do
    mmdc -q -p "$out/chrome.json" -i "docs/design/architecture/diagrams/$name.mermaid" -o "$out/$name.svg"
  done
  printf 'SVG files are in %s\n' "$out"
  ```

<!-- pdca:leaf-complete -->
