# Adversarial review: issue 114 / render-architecture-diagrams

**Evidence re-run (mmdc 12.2.0, `/usr/bin/google-chrome`, puppeteer config from the brief).** At the pre-fix base (`HEAD` = `80f10c1`) the three renders exit 0, 0 and 1. The sequence diagram fails with the parse error the brief describes. With the patch applied, all three exit 0 and print no parse error. The red→green for criterion 1 is real: it runs the real files through the production renderer, not a copy. I also ran the text comparison from criterion 1. I decoded `#59;` and `<br/>`, collapsed whitespace and matched each label against the SVG text. All 3 files show 0 missing or cut labels. No `;` is left in any sequence-diagram message. The `;` left inside quoted flowchart labels (`c4-container.mermaid:11`, `:53`) renders correctly. C4-verify shows UNVERIFIABLE (77) because the brief designed it that way. That is not a refutation.

Things I tried to refute and could not:
- The propose order (`booking-run-sequence.mermaid:16-24`): argument check (exit 2, before the lock), then the lock, the journal refusal, the pre-image check, the single in-memory read, the ledger read and the parse. This matches 0005 `:718-720`, `:1998-2003`, `:2207-2208` and `:2240-2243`, and ch.6 `:82-89`.
- The `box Autobook` (`:6-10`) keeps D, U, F and PL outside it.
- The container staging node lists all nine §11 tables (0005 `:2312-2439`).
- Line keys are folded into admission. Context diagram `:21` gains the original checksum, which 0005 §4.1 and ch.3 `:53` support.

## Findings

- NEEDS-HUMAN [impl] — `docs/design/architecture/diagrams/booking-run-sequence.mermaid:45` (`A->>S: approve / correct / reject`) still records decisions **before** the writer's step 1 snapshot at `:47-48` (`apply-in`, `1 read, SHA-256…`). 0005 `:1044-1048` says apply runs the FX-leg gate "once more at apply on the step 1 snapshot … before any decision of the file is recorded, so a refusal there (exit 5) changes nothing in staging". ch.6 `06-runtime-view.md:44` (step 5) agrees: "…runs the FX-leg gate on the writer's step 1 snapshot … and only then records the decisions to staging". 0005 `:1492-1495` also puts a version-gate refusal there (exit 3, "nothing recorded") before any decision is recorded, and the apply branch never shows it.
  - **Failing case:** an FX-leg-gate refusal on the step 1 snapshot. The diagram shows the decisions already written to staging, but 0005 says staging is unchanged and the exit is 5.
  - **Why it is in scope:** these lines predate the patch, but the brief makes them in scope. Criterion 2(b) requires "exit codes … where 0005 §4.3 puts them". The invariant requires that each diagram "shows nothing the text of proposal 0005 and chapters … 6 contradicts". The self-test says the fix "spans … every ordering they show".
  - **What the reviewer missed:** a reviewer who checked only the items listed in 2(b) would not have caught this.
  - **Fix:** after the step 1 read, add the FX-leg gate (exit 5, nothing recorded) and the version gate (exit 3), and move the decision record after them. Mark which of these steps run before build step 5.

- NEEDS-HUMAN [impl] — The by-eye layout condition in criterion 1 is not fully met.
  - **Sequence diagram:** the patch makes `booking-run-sequence.mermaid:52` longer ("…, then load again and run steps 6 and 7 against the fresh load"). In the render, its text runs past the inner `alt` frame and through the "Ledger files" lifeline: "fresh l|oad" crosses the frame border. `:63` ("…keep the rejected batch as a pre-image") touches the same border.
  - **Container diagram:** after the patch, the `driver --> cli` edge runs through the "Autobook — one process, one virtual environment" subgraph title ("virtual e|nvironment"). Before the patch that edge ran to the left of the title.
  - **Rest of the container diagram:** edges crossing the "Ledger package" and "Ledger files" titles are pre-existing and also appear in the before render.
  - **What to do:** none of these is strictly one label overlapping another, but the PR body has to state the layout per diagram. Split `:52` with `<br/>`, and either record the edge-over-title crossings in the PR body or fix them.

- Minor, not a §6 item: the label at `booking-run-sequence.mermaid:16` says "before anything is read or locked". With `--originals-from -`, the argument check itself reads standard input (0005 §4.2). ch.6 `:89` says it more precisely: "Before any file is read". Rewording it to "before any file is read" would match.

- Reviewer verdict: the claim `overall: pass` in `check-gates.json` covers only C4-ci (typos, docs lint, links). No gate checks diagram semantics. The first finding shows that a pass on 2(a), 2(c) and 2(d) does not mean the apply ordering in 2(b) or the invariant holds.

<!-- pdca:leaf-complete -->
