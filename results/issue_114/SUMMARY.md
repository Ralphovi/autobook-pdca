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

### Advisory — adversary

# Adversarial review: issue 114, render-architecture-diagrams

**Summary: I tried to refute the evidence, the fix and the verdict, and could not.** This host has a working `mmdc` 12.2.0 and `/usr/bin/google-chrome`. The renders that were blocked in earlier rounds ran here with a real browser, so this verdict does not depend on someone else's evidence. Nothing below is a NEEDS-HUMAN item.

## The evidence: render red→green, re-run independently

- **Red reproduced on the pre-fix tree.** I rendered the `HEAD` blobs (base `80f10c1`) with `mmdc -p {executablePath:/usr/bin/google-chrome, --no-sandbox, --headless=new}`:
  - `c4-context` exits 0.
  - `c4-container` exits 0.
  - `booking-run-sequence` exits **1** with `Error: Parse error on line 15`. That is the `;` in the old `:17` message; the line number counts from the start of the diagram.
- **Green reproduced on the patched tree.** All three diagrams exit 0, with no parse error on stderr: `docs/design/architecture/diagrams/{c4-context,c4-container,booking-run-sequence}.mermaid`. The test runs the production artefact itself, the `.mermaid` files the chapters link to, not a copy.
- **Text check (criterion 1), including the `foreignObject` labels flagged in rounds 1–2.**
  - For `booking-run-sequence.mermaid:24-90`, all 55 messages and notes are present in full in the SVG's `messageText`/`noteText` elements, after the brief's normalisation (`<br/>` becomes a space, whitespace collapsed). Nothing is cut.
  - For `c4-context.mermaid` (22 labels) and `c4-container.mermaid` (36 labels), every quoted label equals the text of exactly one `foreignObject` after the same normalisation.
  - So the earlier T5 objection, that a check of `text`/`tspan` alone misses HTML labels, does not apply to this result.
- **C4-verify = 77 is not a refutation.** `gate-logs/C4-verify.log:7-10` reports UNVERIFIABLE because the patch is docs-only and ships no test. The brief's *Falsifiability* line predicts exactly this, and the render above is the red→green it names. C4-ci is green (`gate-logs/C4-ci.log`: typos, docs, links 0 broken).

## The fix: attempts to find a contradiction with 0005 or the chapters

Every claim below held when I read the source:

- **propose: argument check before the lock.** `booking-run-sequence.mermaid:26` (argument check, exit 2, before the lock) matches ch.6 `06-runtime-view.md:82-89`.
- **propose: lock, then journal, then pre-images.** `:27-29` matches 0005 `:2203-2207`: a run that cannot take the lock exits 4 and writes nothing. It also matches `:1998-2003` (journal first; `propose` refuses with exit 4 and never recovers) and `:2240-2243` (pre-images re-hashed before the ledger is read).
- **propose: each OFX file read once.** `:30` matches 0005 `:718-720`: read once, after the lock and the pre-image check, before any admission step.
- **apply: review-file check before the lock.** `:53` matches §12 `:2528-2541`: the first step, before the lock, exit 5, nothing recorded. The diagram's "no journal recovered" is also right: `:1999-2001` leaves the journal for the next run.
- **apply: strict parse and FX gate.** `:55` matches §12's second check (`:2550-2560`: a file changed since the first check is exit 5, and a recovery that ran stands) and §4.3 exit 5. The FX-leg gate on the saved review matches `:1045-1046`.
- **apply: version gate and current review.** `:56` matches `:1492-1505` (version gate and current-review header/revision, exit 3, nothing recorded), placed before any decision is recorded.
- **apply: step 1 refusals.** `:59` includes "a kept pre-image changed is exit 4". I suspected this was invented, but 0005 step 1 does require it (`:1562-1564`).
- **apply: FX gate again on the step 1 snapshot.** `:61-62` puts the FX gate on the step 1 snapshot (exit 5) before "record the decisions". That matches `:1046-1048` and ch.6 `:44`. This was the round-1 finding, and it is resolved.
- **The build-step-5 note.** `:57` now sits after the version gate and before any step 1 work, which matches `:1538` (`decide` takes the same lock and refuses while a journal exists). This was the round-2 finding, and it is resolved.
- **Criterion 2(c).** `:16-22` puts A, L and S in a `box Autobook`; D, U, F and PL are outside it. The render confirms this.
- **Criterion 2(d).** `c4-container.mermaid:41` now runs `ofx --> adm --> norm`, with no separate dedup node before admission. The staging node at `:26` lists exactly the nine tables §11 defines (`0005:2312-2438`: `statements`, `proposals`, `correction_holds`, `clearing_accounts`, `transfers_pending`, `statement_lines`, `reviews`, `operations`, `preimages`).
- **The added `resolve` command.** `c4-container.mermaid:7` adds `resolve`; 0005 names `autobook resolve` 4 times.
- **The original checksum.** `c4-context.mermaid:21` adds the original checksum; the driver hands it over (0005 §4.1/§5, the `statements.original_checksum` column).
- **Rubric classes.** None of the money, ledger-write, admission, idempotency or boundary classes applies: the diff is three `.mermaid` files and nothing else.

## Where the verdict could be overstated (observations, not refutations)

- **Lifelines run through message text** (`booking-run-sequence.mermaid:59,64,65,73`). In the real render, the Ledger package's wrapped self-messages ("2 filter…", "3 check each row…", "7 assert…") and step 1's text are crossed by the Staging lifeline, which sits about 200 px to the right. The argument-check, admission and match-search lines (`:26,34,35`) are crossed by the Ledger package lifeline. Every word is still readable, and no label overlaps another label, which is what criterion 1 tests. So this is not a failure.
  - What it affects: the PR body's per-diagram layout statement should say "lifelines cross some message text", not "nothing crosses".
  - The comment at `:10` ("stays inside the Autobook box") is accurate as written.
- **Pre-existing tension outside this diff (follow-up only, not for this PR):**
  - `c4-container.mermaid:52` still labels the staging→writer edge `apply-in: approved rows`, while the patched sequence (`:63`) and 0005 `:296` give `apply-in` the FX-gate results and every check input.
  - The container's single chain at `:41` (`corr --> docs --> cls`) still draws pairing before classification. The Correlator label at `:12` explains this ("transfer pairing … after the FX-leg gate") instead of the edges showing it.
  - Neither line is required by criterion 2. Per the rubric's out-of-scope rule, these get a follow-up reference, not an in-PR change.

**Nothing found that refutes the fix.** I attempted to refute the red→green evidence (real Chrome render, before and after), the label fidelity (`messageText`/`noteText` and `foreignObject`), the propose and apply ordering against 0005 §4.3, §5, §7, §10.3, §10.4, §10.6, §11, §12 and ch.6, the box boundary, and the container pipeline order. I could not.
<!-- pdca:leaf-complete -->

### Advisory — security-review

# Advisory security review — issue 114 / render-architecture-diagrams

**Attacker-reachable inputs this diff touches: none.** The patch changes only three Mermaid design diagrams (`docs/design/architecture/diagrams/{booking-run-sequence,c4-container,c4-context}.mermaid`). None of the threat model's untrusted inputs reach these files: statement contents, plugin output, FITID, model output, rule packs, review-file read-back, paperless metadata and downloaded originals (`.oss-scanner/threat_model.md:137-162`). No code path parses or runs them. The T2 gate agrees: "no security-relevant path touched" (`gate-logs/T2-threat-model.log`). C4-ci passes (typos, docs lint and links included; `gate-logs/C4-ci.log`).

What I checked anyway, since a design diagram can mislead the people who build from it:

- **Privacy rubric (synthetic data only):** the added diagram text has no memo, IBAN, payee, correspondent name, document content, account name or credential. The only new data item is "original checksum" in the driver→system label (`c4-context.mermaid:21`). A checksum is not sensitive, and it matches the threat model's own entry 8 (downloaded originals checked by checksum). No finding.
- **Boundary invariants drawn correctly:** the new step "the ledger text stays in the ledger package" (`booking-run-sequence.mermaid`, the step-1 contracts message, patch line 85) matches the rubric's *Boundary* class: ledger text is parsed only inside the ledger package. In the sequence diagram, the driver, the user, paperless and the ledger files now sit outside the `box Autobook`, which shows the trust boundary more clearly than before. The model adapter is still drawn as the "redaction boundary" (`c4-container.mermaid:19`, unchanged). No finding.
- **Ledger-write and idempotency invariants:** the patch adds the writer lock, the journal refusal ("propose never recovers one"), the kept-pre-image check before any read, and the review-file check (exit 5) before the lock. It also changes "atomic replace" to "checked atomic exchange" (`c4-container.mermaid:30`). Each change brings the diagram closer to the rubric's *Ledger writes* / *Idempotency* classes ("a replace … that is a plain rename instead of a checked exchange"; "an `apply` or `undo` that runs without the writer lock"). None of them weakens an invariant. Whether the order matches 0005 exactly (FX-leg gate, version gate, the `decide` note) is a correctness question for the reviewer and code-review lenses, not a security finding.
- **Rendering surface:** the new YAML front-matter sets only `fontFamily` / `sequence.messageFontFamily` / `messageAlign` (patch lines 6-12). It adds no `securityLevel`, `click`, `%%{init}%%` script hook or HTML beyond `<br/>`, so it opens no script or HTML-injection path when the docs host renders the diagrams. No finding.
- **Test coverage of an attacker-reachable case:** not applicable. The patch is docs-only and ships no behavioural change. C4-verify's UNVERIFIABLE (77) is expected for docs and is not a security gap.

No findings. Nothing here needs human adjudication from the security lens.

<!-- pdca:leaf-complete -->

## 6. NEEDS-HUMAN — items the human must clear before sign-off
- [x] C1 Spec — Confirm the by-path prior-art result before sign-off — the brief records the merged-history and closed/rejected-work sweep, but the supplied target has only its synthetic base commit and no remote, so the closed-work result cannot be independently corroborated from the bundle (`brief.md:45`).
- [x] C4 Verification (red→green) — Obtain real mmdc/Chrome renders before crediting full-text fidelity or layout — the sandbox denied browser startup on both trees, the independent green is grammar-only, and the frozen pytest gate returned 77 because the docs patch ships no test (`review-render/parser.log:5–11`, `review-render/multiprocess.log:1–4`, `gate-logs/C4-verify.log:7–10`).
- [x] C5 Causal adequacy — Make the container flow unambiguous about FX-gated pairing and preserve chosen matches at read-back — the flow puts a combined correlator before classification, and step 6 would wrongly reject a valid chosen match if another candidate remains (`docs/design/architecture/diagrams/c4-container.mermaid:16,41`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:71`, `docs/design/architecture/06-runtime-view.md:41,389–394`).
- [x] T5 Judgment — Provide a per-label comparison that includes SVG HTML labels — a text/tspan-only check misses the default flowchart renderer’s foreignObject content, including the changed checksum and admission labels (`brief.md:20`, `review-render/parser.log:2`, `docs/design/architecture/diagrams/c4-context.mermaid:21`, `docs/design/architecture/diagrams/c4-container.mermaid:11`).
- [x] Validation — fitness-to-purpose — Judge the three browser-rendered diagrams at reading size — sign off only if every label is intact and legible, with no overlap or clipping, and the sequence makes Autobook’s boundary and the refusal order clear (`brief.md:20–25`, `docs/design/architecture/diagrams/booking-run-sequence.mermaid:15–34,52–63`).
- [x] C4 fix verified: bundle test red pre-fix, green post-fix (pytest) unverifiable — patch ships no test (changed: docs/design/architecture/diagrams/booking-run-sequence.mermaid docs/design/architecture/di
- [x] **Criterion 2(d) cannot be met, because its sources contradict each other.** It requires the container pipeline order to "follow 0005 §3 (`0005-beancount-ledger.md:181-202`) and ch.5 §5.1/§5.2", and also says "Line keys are assigned in admission".
- [x] **Criterion 2(b) and the "peer to mirror" make the apply branch start with the lock, but 0005 puts a review-file check before the lock.** 0005 `:1490` says "`apply` first opens and checks the review file (§12), then takes the writer lock". §12 `:2528` adds "**Before the writer lock**, as the command's first step… `decide` and `apply` first inspect `--from FILE`", and a refusal there is exit 5 ("not private", §4.3 `:279`).
- [x] **The text check in Criterion 1 cannot be tested as worded.** It asks that "every message text in the source appears whole in the SVG's text". The brief itself suggests Mermaid's `#59;` escape, and with that escape the source text (`…#59; admit…`) never appears literally in the SVG, which shows `;`. If Mermaid wraps or splits text into `<tspan>`s, a literal substring check fails as well. Name the comparison instead: the source text with entities decoded, compared with the concatenated `<text>` content per message. Otherwise each Check will judge "whole" differently.
- [x] **Scope says "fix every syntax or layout error", but no criterion defines a layout error.** The brief says the c4 diagrams' "layout was not reviewed at Plan", and Criterion 1 checks only exit code and text. A layout change Do makes therefore has no criterion to test it against, and a layout defect Do misses can't be marked red. Either drop "layout" from Scope, or state an observable condition (for example, no overlapping or clipped labels in the rendered SVG, checked by eye and recorded in the PR body).
- [x] **Criterion 2(c) adds something to the diagram rather than fixing a contradiction.** It requires a new `box` labelled Autobook in the sequence diagram. The thread asks for "the driver outside the system boundary", and the sequence diagram already labels the driver "(separate project)" (`:5`). Adding the box means reordering the participants, because `PL` at `:7` sits between `A` and `S`/`L`. That is an extra visual change the success criterion depends on. This is acceptable only if the human agrees that it is what the issue means.
- [x] **The bundled `sources/0005-beancount-ledger.md` is stale compared with the target.** At its `:1998-2003` it holds recovery's exchange-back text, at `:2201-2207` "A displaced version is never deleted", and at `:2240-2243` §11 staging. All the brief's citations are correct only against `$PDCA_TARGET`/`origin/main 80f10c1`. A Do or Check leaf that reads `sources/` will find every 0005 citation pointing at the wrong text. The brief should say explicitly that line numbers refer to `origin/main 80f10c1`, not to `sources/`.
- [x] size backstop — this slice is behaving oversized: 2 round(s) already spent (threshold 2). Recommend answering `iterate-plan` at sign-off and authoring the split in the re-plan (`pdca split`), rather than `iterate-do`: a slice that is too big yields implementation-shaped findings every round, and splitting authors briefs, which is Plan's beat.
- [x] C1 Spec — Confirm the brief’s path-based prior-art disposition against upstream history and closed or rejected work — the brief records the check, but the supplied target has only a synthetic base and no PR refs or remote to corroborate it (`brief.md:45`).
- [x] T5 Judgment — Decide whether to rely on Plan’s by-path upstream search for precedent across these three files. The search is recorded, but the supplied target has only the snapshot commit and no remote or PR refs to independently corroborate merged or closed-unmerged work (`brief.md:45`, `patch.diff:1,105,151`).
- [x] **Is the by-eye layout condition met? Arrows and self-loops run through message text** (`booking-run-sequence.mermaid:35,38,53,61,64,65,72` for arrows; `:48,50,59,67` for self-loops). At 3× scale, the arrow line of every multi-line message runs through its last text line, for example:
- [x] **The diagram adds a writer→commands return mid-apply that 0005's contract does not define** (`booking-run-sequence.mermaid:54`, `L-->>A: the step 1 snapshot`, then `:58-67` where L carries on with steps 2–7 without being called again).

## 7. Proven / not proven
- Proven by which oracle: gates overall = pass (stub oracles).
- Unproven / needs manual run: anything flagged in §6.

## 8. Ready-to-ship attachments
- patch.diff
- tracker-comment.md     (ALWAYS, every tracker item)
- build-notes.md         (builder rationale — for the human, not the reviewer)

## 9. Check sign-off                     ← human completes Check here
- Disposition confirmed / overridden:
- Outcome: merged-wider
- Iteration delta (if iterating):
- By / date: Eduard Ralph / 2026-12-06

## 10. Act candidates (hints for the next Act review)
- Plan advisory: 6 finding(s); brief revised: yes (plan-advisory-*.md)
- (empty is the common case)
- Follow-up (issue_114): sequence step 6 "every matched entry still the only candidate" would reject a user-chosen match with other candidates (0005:1719-1723); container flow should show transfer pairing after the FX-leg gate rather than only in the Correlator label (c4-container.mermaid:12,41).
- Follow-up (issue_114): `L-->>A: the step 1 snapshot` return mid-apply (booking-run-sequence.mermaid:54) is not defined by 0005's writer contract — reconcile diagram or text.
