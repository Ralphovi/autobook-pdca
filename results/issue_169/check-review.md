Issue #169 aligns two architecture diagrams and the apply walkthrough with proposal 0005 on chosen-match read-back, FX and transfer ordering, and the step 1 ledger snapshot handoff.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines three independently observable documentation discrepancies and pins the intended match and apply behavior to proposal 0005 (`brief.md:12`, `docs/design/proposals/draft/0005-beancount-ledger.md:1265`, `docs/design/proposals/draft/0005-beancount-ledger.md:1951`). |
| C2 Reproduction (red pre-fix) | PASS | Stashing the patch reproduced the unqualified only-candidate rule, the flow that bypassed the FX and pairing nodes, and the missing return in the apply prose (base lines `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:41`, `docs/design/architecture/06-runtime-view.md:380`). |
| C3 Change | PASS | The restored diff touches exactly the two diagrams and §6.5, keeping the correction within the three files named by the brief. `git diff --check` passed (`brief.md:17`, `docs/design/architecture/06-runtime-view.md:371`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm both SVG renders on a browser-capable host — all three source checks went red→green, spelling and docs passed locally, and frozen CI passed all eight sessions. Local package installation blocked a full CI rerun, both browsers were denied at startup, and the docs-only bundle has no pytest oracle (`gate-logs/C4-ci.log:148`, `gate-logs/C4-verify.log:10`, `review-render/booking-run-sequence-headless.log:5`). |
| C5 Causal adequacy | PASS | The read-back keeps a valid chosen match with competing candidates and refuses ambiguous identity, the FX gate and pairing receive ledger evidence, and apply checks live decisions before staging while preserving per-row gate outcomes (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/architecture/06-runtime-view.md:393`, `docs/design/proposals/draft/0005-beancount-ledger.md:1274`, `docs/design/proposals/draft/0005-beancount-ledger.md:1829`). |
| T1 Structure | PASS | The normaliser-to-staging path makes the ordering visible, and the reader edges distinguish the inputs needed for matching, FX checks, and pairing (`docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/diagrams/c4-container.mermaid:53`, `docs/design/architecture/06-runtime-view.md:41`). |
| T2 Shape | PASS | `coa` and `existing` are established contracts and the ledger text stays with the ledger package. The frozen threat-model scope check found only documentation paths outside its trigger (`docs/design/architecture/06-runtime-view.md:390`, `docs/design/proposals/draft/0005-beancount-ledger.md:303`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | The patch updates design documentation only. The test-environment gate found no dependency, test module, or testenv file to check (`gate-logs/C4-testenv-collect.log:10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check, and their substantive audit runs at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN | Confirm the recorded prior-art search still covers merged and closed or rejected work on all three paths — the brief records merged PR #163 and no competing work, and the supplied path history contains only the synthetic base commit (`brief.md:32`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered diagrams and §6.5 together give implementers enough detail to preserve a valid chosen match, pair only eligible transfers, and finish live checks before decisions are recorded (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:60`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/diagrams/c4-container.mermaid:43`, `docs/design/architecture/06-runtime-view.md:390`). |

For C4 and Validation, run this from the patched checkout on a host where Chrome can start. Both commands should exit zero and produce nonempty SVGs. Open the outputs and check that the step 6 message is legible, with the chosen-match exception and the trade-screen count rule visible, and that the flow shows FX gating before transfer pairing, with ledger inputs to both.

```sh
(
  set -e
  output_dir=$(mktemp -d)
  printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox"]}' > "$output_dir/puppeteer.json"
  for name in booking-run-sequence c4-container; do
    mmdc -q -p "$output_dir/puppeteer.json" \
      -i "docs/design/architecture/diagrams/$name.mermaid" \
      -o "$output_dir/$name.svg"
    test -s "$output_dir/$name.svg"
  done
  printf '%s\n' "$output_dir"
)
```

<!-- pdca:leaf-complete -->
