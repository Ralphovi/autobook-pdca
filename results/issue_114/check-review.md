Review issue #114: make all three Autobook architecture diagrams render without losing labels and align them with proposal 0005 and the referencing chapters.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the by-path prior-art result before sign-off — the brief records the merged-history and closed/rejected-work sweep, but the supplied target has only its synthetic base commit and no remote, so the closed-work result cannot be independently corroborated from the bundle (`brief.md:45`). |
| C2 Reproduction (red pre-fix) | PASS | The exact supplied base skips the propose preconditions and independently fails the Mermaid sequence grammar at the first unescaped semicolon. Both C4 flowcharts parse on the base, so they are not syntax-red cases (`review-render/before/booking-run-sequence.mermaid:13–17`, `review-render/parser.log:3–8`). |
| C3 Change | PASS | The diff is confined to the three requested Mermaid files, with no chapter, runtime, renderer-dependency, or CI change. The new propose preflight precedes both input and ledger reads, and the apply privacy check precedes the lock (`brief.md:33–40`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:25–34,52–56`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain real mmdc/Chrome renders before crediting full-text fidelity or layout — the sandbox denied browser startup on both trees, the independent green is grammar-only, and the frozen pytest gate returned 77 because the docs patch ships no test (`review-render/parser.log:5–11`, `review-render/multiprocess.log:1–4`, `gate-logs/C4-verify.log:7–10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Make the container flow unambiguous about FX-gated pairing and preserve chosen matches at read-back — the flow puts a combined correlator before classification, and step 6 would wrongly reject a valid chosen match if another candidate remains (`docs/design/architecture/diagrams/c4-container.mermaid:16,41`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/06-runtime-view.md:41,389–394`). |
| T1 Structure | PASS | All three chapter references resolve and the reviewer’s spelling and docs reruns passed, including 153 relative links and seven ADRs. The patch preserves the separate driver boundary in all three views (`review-ci/nox-gate.log:60–76`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:15–22`, `docs/design/architecture/diagrams/c4-context.mermaid:5–9`, `docs/design/architecture/diagrams/c4-container.mermaid:4–6`). |
| T2 Shape | PASS | No security-relevant path or schema implementation changed. The staged-data label matches the nine tables in §11, and the apply path still depicts the privacy check, checked exchange, read-back and conflict handling (`gate-logs/T2-threat-model.log:7–10`, `docs/design/architecture/diagrams/c4-container.mermaid:26`, `docs/design/proposals/draft/0005-beancount-ledger.md:2311–2450`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:53,70–80`). |
| T3 Runtime | N/A | This is documentation source only. The test-environment gate found no dependency, test-module or testenv change to collect, and renderer execution is assessed under C4 (`gate-logs/C4-testenv-collect.log:7–10`). |
| T4 Contribution | N/A | The PR description is absent by design at Check. The contribution gate explicitly defers its substantive audit to publish, when the render records and proposal/chapter references are due (`gate-logs/T4-contribution.log:7–10`, `brief.md:25–27`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Provide a per-label comparison that includes SVG HTML labels — a text/tspan-only check misses the default flowchart renderer’s foreignObject content, including the changed checksum and admission labels (`brief.md:20`, `review-render/parser.log:2`, `docs/design/architecture/diagrams/c4-context.mermaid:21`, `docs/design/architecture/diagrams/c4-container.mermaid:11`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Judge the three browser-rendered diagrams at reading size — sign off only if every label is intact and legible, with no overlap or clipping, and the sequence makes Autobook’s boundary and the refusal order clear (`brief.md:20–25`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:15–34,52–63`). |

### Evidence and follow-up

- The target is not stale. Its synthetic HEAD identifies base `80f10c1` and its worktree diff matches `patch.diff` byte for byte. I used HEAD extracts for the pre-fix inputs and rendered from the patched target paths for the post-fix attempts, leaving the target unchanged. The shipped Mermaid 12.4.1 parser (with DOM/CSS stubs) reproduced the sequence’s comma parse error before the patch and accepted all three patched diagrams. It did not produce or inspect SVGs.
- Frozen `C4-ci` reports all eight sessions successful, including 746 passing tests, typos and docs (`gate-logs/C4-ci.log:68–71,83–108`). The independent `nox -s gate` reran typos and docs successfully. The other tool-backed sessions could not install their dependencies in this sandbox (`review-ci/nox-gate.log:3–34,59–85`). That local toolchain limitation is not a patch defect. Frozen `C4-verify` does not supply render evidence, and frozen `C4-testenv-collect` did not attempt collection because no relevant paths changed.
- C5 detail. The sequence now puts the snapshot FX gate before decision recording and the final `apply-in` after it, as required (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:56–63`). Keep that order. In the container view, separate the initial `match_existing` search from the post-classification FX gate and transfer pairing, or make the main flow denote the latter phase separately. In sequence step 6, distinguish an automatic match, which still needs a sole candidate, from a user-chosen match, which can retain other candidates (`docs/design/proposals/draft/0005-beancount-ledger.md:1719–1723`). No capability probe or fallback masking a load-time cause was added.

### Render and visual sign-off

From the patched repository root on a host that can launch Chrome, run the following. Use `base_ref=HEAD` instead if using the disposable target with the fix still uncommitted.

```bash
base_ref=80f10c1
render_out=$(mktemp -d)
printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox","--headless=new"]}' > "$render_out/chrome.json"
mmdc --version
for name in c4-context c4-container booking-run-sequence; do
  src="docs/design/architecture/diagrams/$name.mermaid"
  git show "$base_ref:$src" > "$render_out/$name.before.mermaid" || break
  mmdc -p "$render_out/chrome.json" -i "$render_out/$name.before.mermaid" -o "$render_out/$name.before.svg"
  printf '%s before exit %s\n' "$name" "$?"
  mmdc -p "$render_out/chrome.json" -i "$src" -o "$render_out/$name.after.svg"
  printf '%s after exit %s\n' "$name" "$?"
done
printf 'SVGs in %s\n' "$render_out"
```

Expect before exits of 0, 0 and 1 in that order, then three after exits of 0 with no parse errors. Open each after SVG at normal reading size and zoom in on the long sequence labels and C4 node and edge labels. Check that text stays clear of arrows and adjacent labels and is not clipped by its box or the SVG bounds. For each label, compare normalized source and SVG text, including HTML descendants of `foreignObject` as well as native `text` and `tspan`. Record the command, version, result and layout judgment per diagram in the PR body, along with the proposal/chapter references and the deferred prose discrepancy (`brief.md:25–27`).

<!-- pdca:leaf-complete -->
