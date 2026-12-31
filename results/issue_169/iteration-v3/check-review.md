Review of issue #169, aligning Autobook’s architecture diagrams and apply documentation with Beancount proposal 0005.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines three independently observable discrepancies and a render criterion, with proposal 0005 as the authority for the documented behavior (`brief.md:12`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`, `docs/design/proposals/draft/0005-beancount-ledger.md:1951`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced all three gaps. The base made candidate uniqueness unconditional, routed classification straight to disposition, and omitted the step 1 return from the apply prose (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:389`). |
| C3 Change | PASS | The restored diff stays within the three scoped architecture files, where implementers need consistent instructions for approval, pairing, and the ledger handoff (`brief.md:27`, `docs/design/architecture/06-runtime-view.md:365`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm both SVG renders on a browser-capable host — Chrome and Chrome Headless Shell were denied at startup, so the independent comparison establishes source-level red→green. Local typos and docs passed, package installation prevented a full local nox rerun, frozen CI completed all eight sessions, and the docs-only bundle has no pytest oracle (`gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`, `gate-logs/C4-testenv-collect.log:10`). |
| C5 Causal adequacy | PASS | The documented rules now preserve a valid chosen match despite other candidates, prevent ineligible transfer sides from being selected, and require the fresh ledger snapshot before recording decisions (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:389`). |
| T1 Structure | PASS | The contract boundary remains usable for an implementer tracing both proposal and apply. The pipeline can screen ledger evidence through reader contracts while the ledger package retains the text (`docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/architecture/06-runtime-view.md:389`). |
| T2 Shape | PASS | The existing contract fields cover both documented handoffs, including file hashes and per-leg results. The threat-model gate found no security-relevant path touched (`docs/design/proposals/draft/0005-beancount-ledger.md:303`, `docs/design/proposals/draft/0005-beancount-ledger.md:307`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | This is a design-doc change with no executable behavior to exercise. The test-environment gate found no dependency, test module, or testenv changes (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The PR description is drafted after Check and the substantive contribution audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the recorded prior-art search covered merged and closed or rejected work for all three paths — the brief records the path search and merged PR #163, while the supplied one-commit target cannot corroborate older history or closed PR coverage (`brief.md:32`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered diagrams let an implementer trace the FX gate before transfer pairing and distinguish ordinary from chosen-match read-back at a glance (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`). |

The step 6 message agrees with proposal 0005’s whole-ledger identity check, chosen-match fingerprint, source-account and currency claim scope, and trade-screen counts (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/proposals/draft/0005-beancount-ledger.md:1830`, `docs/design/proposals/draft/0005-beancount-ledger.md:1560`, `docs/design/proposals/draft/0005-beancount-ledger.md:1347`, `docs/design/proposals/draft/0005-beancount-ledger.md:1955`). The proposal flow keeps the early match provisional, gets account currencies and booked transfer evidence from the reader, and performs side choice and reservations after FX eligibility (`docs/design/architecture/diagrams/c4-container.mermaid:16`, `docs/design/architecture/diagrams/c4-container.mermaid:20`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/proposals/draft/0005-beancount-ledger.md:303`, `docs/design/proposals/draft/0005-beancount-ledger.md:1249`, `docs/design/proposals/draft/0005-beancount-ledger.md:1313`, `docs/design/proposals/draft/0005-beancount-ledger.md:1361`, `docs/design/proposals/draft/0005-beancount-ledger.md:1377`). The apply prose distinguishes a row whose gate result changed, an edit that makes the destination currency unknown, and a parse refusal that aborts the file (`docs/design/architecture/06-runtime-view.md:393`, `docs/design/proposals/draft/0005-beancount-ledger.md:1233`, `docs/design/proposals/draft/0005-beancount-ledger.md:1274`, `docs/design/proposals/draft/0005-beancount-ledger.md:1293`).

For visual sign-off, run this from the review bundle on a host with Mermaid CLI and Chrome. I ran both render commands against the patched sources. Chrome failed at `setsockopt`, and the headless shell retry failed at `shutdown`, both with `Operation not permitted`.

```sh
(
  set -eu
  render_dir="$PWD/review-tmp"
  mkdir -p "$render_dir"
  printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox"]}' > "$render_dir/puppeteer.json"
  cd "${PDCA_TARGET:-target}"
  for name in booking-run-sequence c4-container; do
    mmdc -q -p "$render_dir/puppeteer.json" \
      -i "docs/design/architecture/diagrams/$name.mermaid" \
      -o "$render_dir/$name.svg"
    test -s "$render_dir/$name.svg"
  done
)
```

Open the two SVGs. Check that the step 6 label shows the chosen-match exception and trade-screen counts without clipping. Follow the main arrows through classifier, FX-leg gate, transfer pairing, disposition, batch gate, and staging, and check that the reader’s contract arrows are distinguishable from the main flow.

<!-- pdca:leaf-complete -->
