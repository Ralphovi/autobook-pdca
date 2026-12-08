Review whether the three Autobook architecture diagrams render without losing labels and accurately show the booking flow and system boundary for issue #114.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | PASS | The brief defines separate checks for syntax, text fidelity, layout and design accuracy, and resolves which source governs admission order without widening the docs-only scope (`brief.md:19–26`, `docs/design/proposals/draft/0005-beancount-ledger.md:519`). |
| C2 Reproduction (red pre-fix) | PASS | The base sequence independently reproduced the comma parse error after the unescaped semicolon and showed a ledger read before any preconditions. Both base C4 diagrams passed the grammar check (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:13–17` at base, `review-render/parser.log:2–9`). |
| C3 Change | PASS | The applied diff is confined to the three requested Mermaid sources. It neither edits the governing docs nor adds CI machinery or generated images (`patch.diff:1`, `patch.diff:105`, `patch.diff:151`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Confirm the browser-backed renders and full label text on a Chrome-capable host. I reproduced grammar red→green, but Chrome failed before parsing on both trees, and pytest exit 77 supplies no render evidence. The text check must include the C4 `foreignObject` labels (`review-render/parser.log:6–10`, `review-render/after/booking-run-sequence.log:3–6`, `gate-logs/C4-verify.log:7–10`, `docs/design/architecture/diagrams/c4-context.mermaid:21`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Distinguish the provisional match search from FX-gated transfer pairing, and distinguish requesting the step-1 snapshot from sending the final `apply-in` contract. The sequence puts transfer correlation before the FX decision and sends a contract that requires FX results before computing them (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:31–33,52–56`, `docs/design/architecture/06-runtime-view.md:41`, `docs/design/proposals/draft/0005-beancount-ledger.md:296,1044–1048`). |
| T1 Structure | PASS | The three views keep the external driver distinct from Autobook. The sequence box encloses only commands, the ledger package and staging, and admission owns the line-key and dedup steps (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:10–18`, `docs/design/architecture/diagrams/c4-context.mermaid:5–9`, `docs/design/architecture/diagrams/c4-container.mermaid:4–12,39–41`). |
| T2 Shape | PASS | This changes design diagrams only. No executable security boundary, dependency, or data fixture changed, so the threat-model gate correctly found no relevant path (`patch.diff:1,105,151`, `gate-logs/T2-threat-model.log:7–10`). |
| T3 Runtime | N/A | No application runtime or test-environment inputs changed. The collection gate explicitly did not collect tests for this docs-only diff (`gate-logs/C4-testenv-collect.log:7–10`). |
| T4 Contribution | N/A | The contribution artifacts are drafted after Check. The substantive audit is deferred by design and reruns at publish (`gate-logs/T4-contribution.log:7–10`). |
| T5 Judgment | NEEDS-HUMAN | Decide whether to rely on Plan’s by-path upstream search for precedent across these three files. The search is recorded, but the supplied target has only the snapshot commit and no remote or PR refs to independently corroborate merged or closed-unmerged work (`brief.md:45`, `patch.diff:1,105,151`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Judge the three rendered SVGs at readable size and record the per-diagram result. Grammar alone cannot show whether labels collide, clip or obscure the system boundary (`brief.md:20,27`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:11–18,53–67`). |

The disposable base identifies itself as `80f10c1`. I stashed the patch, ran `mmdc` 12.2.0 against all three base diagrams, restored the patch and reran all three. System Chrome failed with `setsockopt: Operation not permitted` at startup on both trees. Chrome Headless Shell also failed at startup, at `shutdown`. Neither produced SVG. The separate Mermaid grammar rerun used DOM stubs. It does establish the sequence’s syntax regression and repair, but not text fidelity or layout.

The independent `nox -s typos docs` rerun passed, including six docs-check tests, 153 relative links with zero broken, and the ADR checks (`review-render/docs-and-typos.log:1–20`). The frozen full CI gate also passed, with 746 tests passed, one skipped and 15 deselected (`gate-logs/C4-ci.log:68–70,83–108`). No instance-scoped gate output claims to have rendered a Mermaid diagram.

The patched sequence now shows the pre-lock checks, the journal and pre-image ordering, the stale-review refusal and the step-1 FX check before recording decisions (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:21–30,47–56`). The remaining C5 issue is how the diagram orders and names the handoffs. Chapter 6 places transfer pairing, side choice and reservations after classification and the FX gate, whereas an early source-account match search is provisional (`docs/design/architecture/06-runtime-view.md:41,233–242`). The final `apply-in` carries the FX gate results and inputs, so showing a snapshot request first and the final handoff after the gate would preserve the distinction. The review found no new capability probe or runtime guard.

### Render and visual sign-off

From the review workspace on a host where Chrome can launch, with the disposable `PDCA_TARGET` pointing to the patched tree, run the commands below. If using a normal checkout with the fix already committed, set `PDCA_BASE` to the pre-fix commit.

```sh
dir=docs/design/architecture/diagrams
out="$PWD/review-render/signoff"
mkdir -p "$out/before" "$out/after"
printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox","--headless=new"]}' > "$out/puppeteer.json"
mmdc --version
for name in c4-context c4-container booking-run-sequence; do
  git -C "$PDCA_TARGET" show "${PDCA_BASE:-HEAD}:$dir/$name.mermaid" > "$out/before/$name.mermaid" || break
  mmdc -p "$out/puppeteer.json" -i "$out/before/$name.mermaid" -o "$out/before/$name.svg"
  printf 'before %s exit %s\n' "$name" "$?"
  mmdc -p "$out/puppeteer.json" -i "$PDCA_TARGET/$dir/$name.mermaid" -o "$out/after/$name.svg"
  printf 'after %s exit %s\n' "$name" "$?"
done
```

Expect both base C4 diagrams to render, the base sequence to report the parse error, and all three patched diagrams to exit zero without parse errors. Compare every source message and label to the corresponding SVG element, decoding Mermaid entities and treating line breaks as spaces before collapsing whitespace. Inspect content of `foreignObject` as well as SVG `text` and `tspan`, since a text-only selector misses the default HTML C4 labels. Open the three patched SVGs in a browser and inspect at full size for clipping or overlap, especially around the sequence boundary and multiline writer messages, the container’s admission and staging labels, and the context’s driver-to-Autobook label. Record the command, version, result and layout judgment per diagram in the PR body, along with the planned chapter/proposal discrepancy.

<!-- pdca:leaf-complete -->
