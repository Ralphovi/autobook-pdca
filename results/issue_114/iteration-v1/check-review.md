Review of issue #114 — make all three architecture diagrams render without losing text and align the booking flow with proposal 0005.

| Item | Verdict | Basis |
|------|---------|-------|
| C1 Spec | NEEDS-HUMAN | Confirm the brief’s path-based prior-art disposition against upstream history and closed or rejected work — the brief records the check, but the supplied target has only a synthetic base and no PR refs or remote to corroborate it (`brief.md:45`). |
| C2 Reproduction (red pre-fix) | PASS | The exact pre-fix sequence failed the bundled Mermaid grammar at the comma after the unescaped semicolon, and it went straight from the command to the ledger read without interlocks (`HEAD:docs/design/architecture/diagrams/booking-run-sequence.mermaid:13–17`, `review-render/parser.log:1–4`). |
| C3 Change | PASS | The restored target matches `patch.diff` byte for byte and changes only the three Mermaid sources, leaving chapters, CI, application code, and generated images out of the patch (`patch.diff:1`, `patch.diff:77`, `patch.diff:118`). |
| C4 Verification (red→green) | NEEDS-HUMAN | Obtain a real browser-backed render before accepting text fidelity or layout — the Chrome launch was blocked both before and after the patch, so the independent green is grammar-only with DOM stubs, and the frozen pytest gate reports 77, not a render (`review-render/after/booking-run-sequence.log:3–6`, `review-render/parser.log:12–21`, `gate-logs/C4-verify.log:7–10`). |
| C5 Causal adequacy | NEEDS-HUMAN [impl] | Show that `apply` rejects a stale review and checks FX eligibility on the step-1 snapshot before recording decisions — the depicted order allows staging changes on paths that must leave the review’s decisions unrecorded (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:44–48`, `docs/design/proposals/draft/0005-beancount-ledger.md:1044–1052`, `docs/design/proposals/draft/0005-beancount-ledger.md:1490–1505`). |
| T1 Structure | PASS | Admission owns line keys and dedup before the balance check, the staging label covers all nine §11 tables, and the parsed sequence box contains only commands, staging and the ledger package (`docs/design/architecture/diagrams/c4-container.mermaid:9–26`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:4–12`, `review-render/parser.log:13`). |
| T2 Shape | PASS | The docs-only scope leaves the ledger write boundary and the model redaction boundary intact, and the frozen detector found no security-relevant path (`docs/design/architecture/diagrams/c4-context.mermaid:23–28`, `gate-logs/T2-threat-model.log:10`). |
| T3 Runtime | N/A | Only diagram source changed, so there is no application runtime, dependency, ledger-write, or fixture change to exercise (`patch.diff:1`, `patch.diff:77`, `patch.diff:118`). |
| T4 Contribution | N/A | The PR and commit text are absent by design at Check, so the substantive contribution audit reruns at publish (`gate-logs/T4-contribution.log:10`). |
| T5 Judgment | NEEDS-HUMAN [impl] | Make the C4 text comparison cover real labels — the specified default CLI render uses HTML labels in `foreignObject`, so comparing only `text` and `tspan` cannot verify the changed labels (`brief.md:20`, `docs/design/architecture/diagrams/c4-context.mermaid:21`, `docs/design/architecture/diagrams/c4-container.mermaid:11`). |
| Validation — fitness-to-purpose | NEEDS-HUMAN | Decide whether the rendered diagrams are readable at normal viewing size and make the driver boundary and refusal paths clear — the parser confirms grouping, but cannot establish readability, overlap, or clipping (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:4–24`; use the steps below). |

### Evidence and review notes

- I stashed the patch, ran `mmdc` 12.2.0 on all three base diagrams, popped it, checked that the diff matched the supplied patch, and repeated all three renders. All six commands stopped at browser launch, before Mermaid processed the file. The primary Chrome error was Crashpad `setsockopt: Operation not permitted`. Chrome with Crashpad disabled also hit a sandbox socket restriction, and Firefox did not start. No reviewer SVG was produced. The bundled Mermaid 12.4.1 grammar reproduced the base sequence failure and accepted the patched sequence and both flowcharts. The patched browserless parse used minimal DOM and CSS stubs, so it only establishes grammar and parser structure.
- Fresh docs lint, the six docs-check tests, the relative-link check (153 checked, zero broken), the ADR index, and typos passed locally. The wider `nox -s gate` rerun could not install Python dependencies in this sandbox. The frozen CI log records a genuine eight-session pass, including 746 tests and clean docs and typos checks (`gate-logs/C4-ci.log:69–108`). The collection gate was a no-op because it found no changed dependency, test module or testenv file (`gate-logs/C4-testenv-collect.log:10`). Neither gate exercised Mermaid.
- The patch removes the grammar cause and adds the `propose` interlocks without a capability probe or fallback. It also correctly puts the initial private-file check before the `apply` lock and keeps checked exchange and read-back before marking rows applied. The remaining `apply` sequencing finding is concrete: diagram step 45 records decisions before step 48 loads the snapshot, while chapter 6 puts the FX check on that snapshot before recording and proposal 0005 requires the current-review check before recording (`docs/design/architecture/06-runtime-view.md:44`, `docs/design/proposals/draft/0005-beancount-ledger.md:1490–1505`).
- The brief records merged path history and reports no closed-unmerged work. An independent Git log over all three affected paths returned only `f47b421 pre-fix base 80f10c1f4861d25805ffd1cb98cec835aa978e55`. The available refs contained only `main` and `git remote -v` was empty. That limits the prior-art check, not the source grounding.
- I ran the bundled Mermaid configuration resolver with the CLI defaults and obtained effective `htmlLabels=true`. With `{"htmlLabels":false}` it returned false. The HTML label renderer puts its text in a span under `foreignObject`. Use a documented SVG-native render configuration for the brief’s literal comparison, and record which output was assessed visually. A default-output check must include the HTML label text before it can establish that no label was lost.

### Browser-backed sign-off steps

Run these from the patched checkout on a host that can launch Chrome. Use `HEAD` as `PDCA_BASE` if working in the supplied disposable copy, whose HEAD is the unpatched base.

```bash
(
  set -eu
  base=${PDCA_BASE:-80f10c1}
  dir=docs/design/architecture/diagrams
  out="$PWD/diagram-review"
  mkdir -p "$out/before" "$out/after"
  printf '%s\n' '{"executablePath":"/usr/bin/google-chrome","args":["--no-sandbox","--headless=new"]}' > "$out/puppeteer.json"
  printf '%s\n' '{"htmlLabels":false}' > "$out/svg-text.json"
  mmdc --version
  for name in c4-context c4-container booking-run-sequence; do
    git show "$base:$dir/$name.mermaid" > "$out/before/$name.mermaid"
    rc=0
    mmdc -p "$out/puppeteer.json" -c "$out/svg-text.json" -i "$out/before/$name.mermaid" -o "$out/before/$name.svg" || rc=$?
    printf 'Before %s exit %s\n' "$name" "$rc"
    mmdc -p "$out/puppeteer.json" -c "$out/svg-text.json" -i "$dir/$name.mermaid" -o "$out/after/$name.svg"
  done
)
```

Expect the base sequence to report the semicolon parse error, both base C4 diagrams to succeed, and all three patched diagrams to exit zero without parse errors. Compare each source message and label to its corresponding SVG element, decoding source entities and treating line breaks as whitespace. Open each patched SVG in a browser at readable zoom and check that no text is clipped or overlaps. In the sequence, check the long admission and exchange messages and confirm that exactly the three Autobook participants are inside the box. In the C4 diagrams, check the updated driver ingress, admission and staging labels and confirm that the driver remains outside the Autobook boundary. Record commands, version, results, and the known §3 and chapter 5 ordering discrepancy in the PR body as the brief requires.

<!-- pdca:leaf-complete -->
