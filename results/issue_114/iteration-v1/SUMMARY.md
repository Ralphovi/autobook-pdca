# Result — issue 114 / render-architecture-diagrams

## 1. Spec (from brief.md)              ← Check verifies against THIS
- Defect / goal: The three architecture diagrams in `docs/design/architecture/diagrams/` were rewritten for the ledger design in #101 (`e9983e3`) and edited since in #152, #153 and `3a6b648` (#155). They have **never been rendered**: they were checked by reading only. They are `c4-context.mermaid`, `c4-container.mermaid` and `booking-run-sequence.mermaid`, referenced from ch.3 `:17`, ch.5 `:15` and ch.6 `:14`.

  Two problems are visible at Plan without a renderer:
  - **The propose path skips its preconditions.** In `booking-run-sequence.mermaid:13-14`, `propose` goes straight from `D->>A: autobook propose FILE…` to `A->>L: read coa, corpus, existing`. Proposal 0005 requires `propose` to do three things **before it reads the ledger or parses a file**:
    - take the writer lock (§10.6, `0005-beancount-ledger.md:2201-2207`; §17, `:2788`);
    - look for a batch journal and refuse with exit 4 while one exists, since `propose` never recovers one itself (§10.4, `:1998-2003`);
    - re-hash the kept pre-images, refusing with exit 4 while one has changed (§10.6, `:2240-2243`).
    The files are then read once, into memory (§5, `:718-720`). Before all of this, still before the lock, `propose` checks its arguments (a malformed one is exit 2; ch.6 `06-runtime-view.md:82-89`). Only the `apply` branch shows a lock (`:35`).
  - **The apply path skips its first step.** `apply` "first opens and checks the review file (§12), then takes the writer lock" (0005 `:1490`); §12 (`:2528-2534`) puts the `--from FILE` check **before the writer lock**, as the command's first step, and a refusal there is exit 5 (§4.3, "not private"). The diagram goes from `D->>A: autobook apply --from FILE` (`:34`) straight to "take the writer lock" (`:35`).
  - **The sequence diagram does not render (confirmed at Plan, `mmdc` 12.2.0 with the system Chrome, on `origin/main` `80f10c1`).** `mmdc` exits 1 with `Parse error … (identity, currencies, dedup, … got ','`. The source line is `:17`, `A->>A: parse OFX; admit each statement…`: Mermaid's sequence grammar ends a statement at `;`, so the text after it is parsed as a new statement. `:25` and `:44` also carry a `;` in message text. Mermaid's escape for a semicolon is `#59;`; rewording without one is fine too. `c4-context.mermaid` and `c4-container.mermaid` render (exit 0); their layout was not reviewed at Plan.
- Success criterion: With the patch applied:
  1. **Each diagram renders without errors.** `mmdc -i docs/design/architecture/diagrams/<name>.mermaid -o "$tmp/<name>.svg"` exits 0 for all three files and prints no parse error. No message or label is silently cut. The comparison, per message or label: take the source text, decode Mermaid entities (`#59;` → `;`, `<br/>` → a space) and collapse whitespace; take the SVG's text for that element (all its `<text>`/`<tspan>` content concatenated) and collapse whitespace the same way; the two are equal. **Layout:** on the rendered SVG, no label overlaps another or is clipped, judged by eye; the PR body states this per diagram, and a layout change Do makes is made only to meet it.
  2. **The diagrams match proposal 0005 and the chapter text that references them** (ch.3 for the context, ch.5 for the containers, ch.6 §6.1 for the run). In particular:
     - (a) **Preconditions before parsing.** The `propose` path shows, in this order: the argument check (exit 2, before the lock; ch.6 `:82-89`); the writer lock; the journal check (exit 4 while a journal exists; `propose` does not recover); the kept pre-image check (exit 4 while one changed); and only then the ledger read and the OFX parse, with each file read once.
     - (b) **The apply path.** It first shows the review-file check before the lock (§12 `:2528`; a refusal is exit 5, nothing recorded), then keeps the lock, the journal recovery and the pre-image check before the strict parse (`:35-36`), the **checked atomic exchange** (step 5), and the **read-back and assertions** (steps 6–7). Exit codes 4, 5 and 6 sit where 0005 §4.3 puts them.
     - (c) **The driver outside the system boundary.** In the sequence diagram, Autobook's participants (commands, staging, ledger package) are grouped in one `box` labelled Autobook, with the driver, the user, paperless and the ledger files outside it. The context and container diagrams keep the driver outside the `autobook` subgraph, as they already do.
     - (d) **The container diagram's pipeline order follows 0005 §5**, which governs here: dedup and the overlap rule are part of admission and run before its balance check (0005 `:519`; ch.5 §5.2 *Admission and dedup*, `05-building-block-view.md:207`), as the current diagram already draws it (`c4-container.mermaid:42`) and the sequence diagram's admission step does (`:17`). 0005's §3 sketch (`:189`, "normalise → dedup → correlate") and ch.5 `:51` contradict §5; Do does not follow them and does not edit them, and the PR body records the discrepancy as a follow-up for the text. Line keys are assigned in admission. The staging node lists the tables 0005 §11 defines, or says "§11 tables" instead of a partial list.
  3. `./engine/nox.sh gate` (C4-ci) passes: typos, the docs lint and relative links.
  4. The PR body records each diagram's render command, `mmdc` version and result, and every change made to match the text, each with the 0005 / chapter section it follows.
- Repo + branch target: Ralphovi/autobook @ main
- Scope (one logical fix) / out of scope: Render the three `.mermaid` files with mermaid-cli and fix every syntax or layout error. Correct what contradicts proposal 0005 and the referencing chapters, as criterion 2 lists. Where a chapter's text itself contradicts 0005, follow 0005 in the diagram and name the chapter line in the PR body; do not edit the chapter. / out of scope:
  - **a Mermaid check in CI or in `nox -s gate`** (human decision at Plan, 2026-12-06). It is not cheap: the docs checks are standard-library Python (`.github/docs-check/`, `noxfile.py:127-139`), and `mmdc` needs Node and a headless Chrome. The PR body states this.
  - committing rendered SVG or PNG files: diagrams are Mermaid source, never binary (`02-constraints.md:68`);
  - editing ch.3, ch.5, ch.6 or proposal 0005;
  - new diagrams.

## 2. Disposition claimed               ← sign-off confirms or overrides
- Outcome: likely-fix
- Confidence: medium
- Recommendation: (set by Do)

## 3. Correctness (Check — chain)
- C1 Spec: none — brief.md
- C2 Reproduction (red pre-fix): none — (no gate configured)
- C3 Change: none — patch.diff
- C4 Autobook gate: nox -s gate (fmt/lint/types/test/typos/docs): pass — nox > * docs: success, took a second
- C4 fix verified: bundle test red pre-fix, green post-fix (pytest): unverifiable — patch ships no test (changed: docs/design/architecture/diagrams/booking-run-sequence.mermaid docs/design/architecture/di
- C4 test environment imports every test module (pytest --collect-only): pass — the patch changes no dependency, test module or testenv/ file — nothing to check
- C5 Causal adequacy: none — reviewer + human sign-off

## 4. Conformance (Check — stack)
- T1 Structure: none — (no gate configured)
- T2 security-relevant change also updates the threat model: pass — no security-relevant path touched
- T3 Runtime: none — (no gate configured)
- T4 PR body has a user-impact opener + tracker id in both artifacts: deferred — pr-description.md not drafted yet — the substantive T4 audit of the contribution artifacts runs at publish
- T5 Judgment: none — reviewer + human sign-off
- T5 judgment: → see §5.

## 5. Advisory review (artifact-only, decorrelated)
Reviewer ran without build-notes.md. Summary:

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

### Advisory — adversary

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

### Advisory — security-review

# Advisory security review: issue 114, render-architecture-diagrams

**Attacker-reachable inputs this diff touches: none.** The patch changes only three Mermaid source files under `docs/design/architecture/diagrams/`. None of the eight untrusted inputs in `.oss-scanner/threat_model.md` §"Where untrusted input enters" (statement contents, plugin output, FITID, model output, rule packs, review file, paperless metadata, downloaded originals) can reach these files. No runtime code reads them, and the T2 gate also reports "no security-relevant path touched".

The threat model already covers the design properties these diagrams describe. I checked that the patch does not misstate any of them, because a wrong diagram could lead a future implementer to break one:

- **Lock, journal and pre-image order for `propose`** (`booking-run-sequence.mermaid:15-20` patched): the argument check comes before the lock, then the lock, then refusal while a journal exists (no recovery), then the kept pre-image check, and only then the ledger read and the parse. This matches ch.6 `docs/design/architecture/06-runtime-view.md:82-89`. The patch closes the old gap where the diagram showed the ledger being read with no lock; the earlier version could have taught an implementer to read the ledger unlocked. No finding.
- **Review-file check before the lock on `apply`** (`booking-run-sequence.mermaid:42`): anything other than a private regular file is exit 5, nothing is recorded and no journal is recovered. This agrees with the review-file trust rule (threat model input 6). No finding.
- **Trust boundary** (`booking-run-sequence.mermaid:6-12`): the `box Autobook` contains only the commands, staging and the ledger package. The driver, the user, paperless and the ledger files are outside it. Paperless moved out of the box, which is the correct side for threat model input 7. No finding.
- **Writer steps**: the "atomic replace" wording became "checked atomic exchange" (`c4-container.mermaid:30`), which matches the rubric's *Ledger writes* class. The read-back and assertions at steps 6 and 7 are unchanged. No finding.
- **Original checksum** on the driver→system edge (`c4-context.mermaid:21`): this agrees with ch.3 `03-context-and-scope.md:53`. The edge does not say how the checksum is passed. The rule that it comes on standard input and never on the command line, where other users can see it, is stated in ch.5 `05-building-block-view.md:1248` and ch.6 `:91`. A context diagram does not need that detail, so this is not a finding.
- **Staging node table list** (`c4-container.mermaid:26`): it names tables only. No content, correspondent or IBAN field appears in it, so the privacy class does not apply.
- **Privacy and fixtures**: the diff adds no memo, IBAN, document, correspondent name or credential. All diagram text is generic.

**Test coverage:** this is a docs-only change with no security-relevant behaviour. C4-verify UNVERIFIABLE (77) is the expected result, as the brief says, and is not a security finding.

**No security findings.** I am raising no NEEDS-HUMAN items.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [ ] C1 Spec — Confirm the brief’s path-based prior-art disposition against upstream history and closed or rejected work — the brief records the check, but the supplied target has only a synthetic base and no PR refs or remote to corroborate it (`brief.md:45`).
- [ ] C4 Verification (red→green) — Obtain a real browser-backed render before accepting text fidelity or layout — the Chrome launch was blocked both before and after the patch, so the independent green is grammar-only with DOM stubs, and the frozen pytest gate reports 77, not a render (`review-render/after/booking-run-sequence.log:3–6`, `review-render/parser.log:12–21`, `gate-logs/C4-verify.log:7–10`).
- [ ] C5 Causal adequacy — Show that `apply` rejects a stale review and checks FX eligibility on the step-1 snapshot before recording decisions — the depicted order allows staging changes on paths that must leave the review’s decisions unrecorded (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:44–48`, `docs/design/proposals/draft/0005-beancount-ledger.md:1044–1052`, `docs/design/proposals/draft/0005-beancount-ledger.md:1490–1505`).
- [ ] T5 Judgment — Make the C4 text comparison cover real labels — the specified default CLI render uses HTML labels in `foreignObject`, so comparing only `text` and `tspan` cannot verify the changed labels (`brief.md:20`, `docs/design/architecture/diagrams/c4-context.mermaid:21`, `docs/design/architecture/diagrams/c4-container.mermaid:11`).
- [ ] Validation — fitness-to-purpose — Decide whether the rendered diagrams are readable at normal viewing size and make the driver boundary and refusal paths clear — the parser confirms grouping, but cannot establish readability, overlap, or clipping (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:4–24`; use the steps below).
- [ ] `docs/design/architecture/diagrams/booking-run-sequence.mermaid:45` (`A->>S: approve / correct / reject`) still records decisions **before** the writer's step 1 snapshot at `:47-48` (`apply-in`, `1 read, SHA-256…`). 0005 `:1044-1048` says apply runs the FX-leg gate "once more at apply on the step 1 snapshot … before any decision of the file is recorded, so a refusal there (exit 5) changes nothing in staging". ch.6 `06-runtime-view.md:44` (step 5) agrees: "…runs the FX-leg gate on the writer's step 1 snapshot … and only then records the decisions to staging". 0005 `:1492-1495` also puts a version-gate refusal there (exit 3, "nothing recorded") before any decision is recorded, and the apply branch never shows it.
- [ ] The by-eye layout condition in criterion 1 is not fully met.
- [ ] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/diagrams/booking-run-sequence.mermaid docs/design/architecture/di
- [ ] **Criterion 2(d) cannot be met, because its sources contradict each other.** It requires the container pipeline order to "follow 0005 §3 (`0005-beancount-ledger.md:181-202`) and ch.5 §5.1/§5.2", and also says "Line keys are assigned in admission".
- [ ] **Criterion 2(b) and the "peer to mirror" make the apply branch start with the lock, but 0005 puts a review-file check before the lock.** 0005 `:1490` says "`apply` first opens and checks the review file (§12), then takes the writer lock". §12 `:2528` adds "**Before the writer lock**, as the command's first step… `decide` and `apply` first inspect `--from FILE`", and a refusal there is exit 5 ("not private", §4.3 `:279`).
- [ ] **The text check in Criterion 1 cannot be tested as worded.** It asks that "every message text in the source appears whole in the SVG's text". The brief itself suggests Mermaid's `#59;` escape, and with that escape the source text (`…#59; admit…`) never appears literally in the SVG, which shows `;`. If Mermaid wraps or splits text into `<tspan>`s, a literal substring check fails as well. Name the comparison instead: the source text with entities decoded, compared with the concatenated `<text>` content per message. Otherwise each Check will judge "whole" differently.
- [ ] **Scope says "fix every syntax or layout error", but no criterion defines a layout error.** The brief says the c4 diagrams' "layout was not reviewed at Plan", and Criterion 1 checks only exit code and text. A layout change Do makes therefore has no criterion to test it against, and a layout defect Do misses can't be marked red. Either drop "layout" from Scope, or state an observable condition (for example, no overlapping or clipped labels in the rendered SVG, checked by eye and recorded in the PR body).
- [ ] **Criterion 2(c) adds something to the diagram rather than fixing a contradiction.** It requires a new `box` labelled Autobook in the sequence diagram. The thread asks for "the driver outside the system boundary", and the sequence diagram already labels the driver "(separate project)" (`:5`). Adding the box means reordering the participants, because `PL` at `:7` sits between `A` and `S`/`L`. That is an extra visual change the success criterion depends on. This is acceptable only if the human agrees that it is what the issue means.
- [ ] **The bundled `sources/0005-beancount-ledger.md` is stale compared with the target.** At its `:1998-2003` it holds recovery's exchange-back text, at `:2201-2207` "A displaced version is never deleted", and at `:2240-2243` §11 staging. All the brief's citations are correct only against `$PDCA_TARGET`/`origin/main 80f10c1`. A Do or Check leaf that reads `sources/` will find every 0005 citation pointing at the wrong text. The brief should say explicitly that line numbers refer to `origin/main 80f10c1`, not to `sources/`.

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: iterated-to-Do
- Iteration delta (if iterating): Auto-iterate (round 1): rebuilding for the implementation-level findings — C4 Verification (red→green) — Obtain a real browser-backed render before accepting text fidelity or layout — the Chrome launch was blocked both before and after the patch, so the independent green is grammar-only with DOM stubs, and the frozen pytest gate reports 77, not a render (`review-render/after/booking-run-sequence.log:3–6`, `review-render/parser.log:12–21`, `gate-logs/C4-verify.log:7–10`).; C5 Causal adequacy — Show that `apply` rejects a stale review and checks FX eligibility on the step-1 snapshot before recording decisions — the depicted order allows staging changes on paths that must leave the review’s decisions unrecorded (`docs/design/architecture/diagrams/booking-run-sequence.mermaid:44–48`, `docs/design/proposals/draft/0005-beancount-ledger.md:1044–1052`, `docs/design/proposals/draft/0005-beancount-ledger.md:1490–1505`).; T5 Judgment — Make the C4 text comparison cover real labels — the specified default CLI render uses HTML labels in `foreignObject`, so comparing only `text` and `tspan` cannot verify the changed labels (`brief.md:20`, `docs/design/architecture/diagrams/c4-context.mermaid:21`, `docs/design/architecture/diagrams/c4-container.mermaid:11`).; `docs/design/architecture/diagrams/booking-run-sequence.mermaid:45` (`A->>S: approve / correct / reject`) still records decisions **before** the writer's step 1 snapshot at `:47-48` (`apply-in`, `1 read, SHA-256…`). 0005 `:1044-1048` says apply runs the FX-leg gate "once more at apply on the step 1 snapshot … before any decision of the file is recorded, so a refusal there (exit 5) changes nothing in staging". ch.6 `06-runtime-view.md:44` (step 5) agrees: "…runs the FX-leg gate on the writer's step 1 snapshot … and only then records the decisions to staging". 0005 `:1492-1495` also puts a version-gate refusal there (exit 3, "nothing recorded") before any decision is recorded, and the apply branch never shows it.; The by-eye layout condition in criterion 1 is not fully met.. Deferred, not addressed here: 7 finding(s) that need human judgment, held in deferred-findings.json for the human at handover — not build work
- By / date: auto-iterate / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
